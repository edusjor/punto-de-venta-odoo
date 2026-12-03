import json

from odoo import api, fields, models


class PosOrder(models.Model):
    _inherit = "pos.order"

    es_abono = fields.Boolean("Abono de cliente", readonly=True, index=True)
    # Saldo del cliente justo después de este pedido, para el recibo (también al reimprimir)
    saldo_en_recibo = fields.Boolean(readonly=True)
    saldo_cliente_recibo = fields.Float("Saldo del cliente después", readonly=True)
    # Abono: tickets que el cliente eligió pagar, como lo manda la caja:
    # [{"clave": "orden:12", "ref": "Ticket ...", "monto": 1300.0}, ...]
    abono_seleccion = fields.Text("Tickets elegidos en el abono", readonly=True)

    @api.model
    def _process_order(self, order, existing_order):
        order_id = super()._process_order(order, existing_order)
        pedido = self.browse(order_id)
        Aplicacion = self.env["pos.abono.aplicacion"].sudo()
        if pedido.es_abono and pedido.state in ("paid", "done") and not Aplicacion.search_count([("abono_id", "=", pedido.id)]):
            pedido._crear_aplicaciones_abono()
        if (
            pedido.partner_id
            and pedido.state in ("paid", "done")
            and (pedido.es_abono or pedido.payment_ids.filtered(lambda p: p.payment_method_id.type == "pay_later"))
        ):
            pedido.write({
                "saldo_en_recibo": True,
                "saldo_cliente_recibo": self.with_company(pedido.company_id).saldo_cliente_pos(pedido.partner_id.id),
            })
        return order_id

    def _crear_aplicaciones_abono(self):
        """Guarda a qué tickets se aplica el abono (lo que el cliente eligió pagar)."""
        self.ensure_one()
        try:
            seleccion = json.loads(self.abono_seleccion or "[]")
        except ValueError:
            seleccion = []
        valores = [
            {"abono_id": self.id, "clave": str(item["clave"]), "referencia": item.get("ref") or "",
             "monto": float(item["monto"])}
            for item in seleccion
            if isinstance(item, dict) and item.get("clave") and float(item.get("monto") or 0) > 0
        ]
        if valores:
            self.env["pos.abono.aplicacion"].sudo().create(valores)

    @api.model
    def _lineas_fuera_de_caja(self, cliente, company):
        """Cargos y pagos del cliente hechos fuera de la caja (saldo anterior, pagos en
        el panel). Lo de la caja (cierres, facturas de pedidos y sus pagos) no, porque
        ya está en los pedidos."""
        cuenta = cliente.with_company(company).property_account_receivable_id
        return self.env["account.move.line"].sudo().search([
            ("account_id", "=", cuenta.id),
            ("partner_id", "=", cliente.id),
            ("company_id", "=", company.id),
            ("parent_state", "=", "posted"),
            ("move_id.pos_session_ids", "=", False),
            ("move_id.pos_order_ids", "=", False),
            ("move_id.reversed_pos_order_id", "=", False),
            ("move_id.pos_payment_ids", "=", False),
        ], order="date, id")

    @api.model
    def cuenta_cliente_pos(self, partner_id):
        """Cuenta del cliente para la caja: lo que debe, ticket por ticket.

        Deudas: tickets fiados (pagos con Cuenta de cliente) y cargos hechos fuera de la
        caja (saldo anterior, facturas). Pagos: abonos, devoluciones y saldos a favor.
        Cada abono se aplica primero a los tickets que el cliente eligió; lo demás, a lo
        más viejo. Lo que sobra queda a favor. El total coincide con saldo_cliente_pos.
        """
        partner = self.env["res.partner"].browse(partner_id).exists()
        if not partner:
            return {"saldo": 0.0, "a_favor": 0.0, "deudas": []}
        partner.check_access("read")
        company = self.env.company
        currency = company.currency_id
        cliente = self.env["res.partner"]._find_accounting_partner(partner)

        deudas = {}
        creditos = []  # [restante, {clave: monto elegido}]
        Aplicacion = self.env["pos.abono.aplicacion"].sudo()

        pagos = self.env["pos.payment"].sudo().search([
            ("partner_id", "child_of", cliente.id),
            ("company_id", "=", company.id),
            ("pos_order_id.state", "in", ("paid", "done", "invoiced")),
        ]).filtered(lambda p: p.payment_method_id.type == "pay_later")
        for pedido in pagos.pos_order_id:
            monto = sum(pagos.filtered(lambda p: p.pos_order_id == pedido).mapped("amount"))
            if currency.is_zero(monto):
                continue
            if pedido.es_abono or monto < 0:
                elegidos = {}
                for aplicacion in Aplicacion.search([("abono_id", "=", pedido.id)]):
                    elegidos[aplicacion.clave] = elegidos.get(aplicacion.clave, 0.0) + aplicacion.monto
                creditos.append([-monto, elegidos])
                continue
            productos = ", ".join(
                f"{linea.qty:g} {linea.product_id.name}" for linea in pedido.lines if linea.qty
            )
            fecha = fields.Datetime.context_timestamp(self, pedido.date_order)
            deudas[f"orden:{pedido.id}"] = {
                "clave": f"orden:{pedido.id}",
                "orden": fecha.strftime("%Y%m%d%H%M%S") + f"{pedido.id:010d}",
                "fecha": fecha.strftime("%d/%m/%Y %H:%M"),
                "ref": self.env._("Ticket %s", pedido.pos_reference or pedido.name),
                "detalle": productos,
                "total": monto,
                "pendiente": monto,
            }

        # Cargos y pagos hechos fuera de la caja (saldo anterior, pagos en el panel)
        lineas = self._lineas_fuera_de_caja(cliente, company)
        for linea in lineas:
            monto = linea.debit - linea.credit
            if currency.is_zero(monto):
                continue
            if monto < 0:
                creditos.append([-monto, {}])
                continue
            deudas[f"linea:{linea.id}"] = {
                "clave": f"linea:{linea.id}",
                "orden": linea.date.strftime("%Y%m%d") + "000000" + f"{linea.id:010d}",
                "fecha": linea.date.strftime("%d/%m/%Y"),
                "ref": (linea.move_id.ref or linea.name or linea.move_id.name or "").replace(
                    "Saldo anterior: debe", "Saldo anterior"),
                "detalle": "",
                "total": monto,
                "pendiente": monto,
            }

        # 1) lo que el cliente eligió pagar
        for credito in creditos:
            for clave, monto in credito[1].items():
                deuda = deudas.get(clave)
                if not deuda:
                    continue
                aplicado = min(monto, deuda["pendiente"], credito[0])
                deuda["pendiente"] -= aplicado
                credito[0] -= aplicado
        # 2) el resto, a lo más viejo
        disponible = sum(credito[0] for credito in creditos)
        for deuda in sorted(deudas.values(), key=lambda d: d["orden"]):
            aplicado = min(disponible, deuda["pendiente"])
            deuda["pendiente"] -= aplicado
            disponible -= aplicado

        pendientes = [
            {k: v for k, v in deuda.items() if k != "orden"}
            for deuda in sorted(deudas.values(), key=lambda d: d["orden"])
            if not currency.is_zero(deuda["pendiente"])
        ]
        debe = sum(d["pendiente"] for d in pendientes)
        return {
            "saldo": currency.round(debe - disponible),
            "a_favor": currency.round(disponible),
            "deudas": pendientes,
        }

    @api.model
    def saldo_cliente_pos(self, partner_id):
        """Saldo del cliente: positivo si debe, negativo si tiene dinero a favor.

        Es lo contabilizado más lo fiado o abonado en cajas sin cerrar.
        """
        partner = self.env["res.partner"].browse(partner_id).exists()
        if not partner:
            return 0.0
        partner.check_access("read")
        accounting = self.env["res.partner"]._find_accounting_partner(partner)
        saldo = accounting.sudo().with_company(self.env.company).credit
        # Hasta cerrar la caja, lo fiado solo está en los pagos de la orden.
        # Las órdenes facturadas ya cuentan en la factura (credit).
        pendientes = self.env["pos.payment"].sudo().search([
            ("partner_id", "child_of", accounting.id),
            ("session_id.state", "!=", "closed"),
            ("pos_order_id.state", "in", ("paid", "done")),
            ("pos_order_id.account_move", "=", False),
            ("company_id", "=", self.env.company.id),
        ]).filtered(lambda p: p.payment_method_id.type == "pay_later")
        return saldo + sum(pendientes.mapped("amount"))

    @api.model
    def movimientos_cliente_pos(self, partner_id, limit=15):
        """Últimos movimientos del cliente en la caja, del más reciente al más antiguo."""
        partner = self.env["res.partner"].browse(partner_id).exists()
        if not partner:
            return []
        partner.check_access("read")
        accounting = self.env["res.partner"]._find_accounting_partner(partner)
        pagos = self.env["pos.payment"].sudo().search([
            ("partner_id", "child_of", accounting.id),
            ("payment_method_id.journal_id", "=", False),
            ("pos_order_id.state", "in", ("paid", "done")),
            ("company_id", "=", self.env.company.id),
        ], order="payment_date desc, id desc", limit=limit)
        movimientos = []
        for pago in pagos:
            if pago.es_abono:
                tipo = self.env._("Depósito o abono")
                otros = pago.pos_order_id.payment_ids - pago
                medio = ", ".join(otros.payment_method_id.mapped("name"))
            else:
                tipo = self.env._("Consumo") if pago.amount > 0 else self.env._("Devolución")
                medio = pago.payment_method_id.name
            fecha = fields.Datetime.context_timestamp(self, pago.payment_date)
            movimientos.append((pago.payment_date, {
                "id": f"pago:{pago.id}",
                "fecha": fecha.strftime("%d/%m/%Y %H:%M"),
                "tipo": tipo,
                "medio": medio,
                # Positivo: entra a favor del cliente. Negativo: lo que gastó.
                "monto": -pago.amount,
            }))
        # Saldo anterior y pagos hechos en el panel
        for linea in self._lineas_fuera_de_caja(accounting, self.env.company)[-limit:]:
            monto = linea.debit - linea.credit
            if self.env.company.currency_id.is_zero(monto):
                continue
            texto = linea.move_id.ref or linea.name or linea.move_id.name or ""
            if texto.startswith("Saldo anterior"):
                tipo = self.env._("Saldo anterior")
                medio = texto.split("(", 1)[1].rstrip(")") if "(" in texto else ""
            else:
                tipo = self.env._("Cargo") if monto > 0 else self.env._("Pago")
                medio = texto
            movimientos.append((fields.Datetime.to_datetime(linea.date), {
                "id": f"linea:{linea.id}",
                "fecha": linea.date.strftime("%d/%m/%Y"),
                "tipo": tipo,
                "medio": medio,
                "monto": -monto,
            }))
        movimientos.sort(key=lambda m: m[0], reverse=True)
        return [m[1] for m in movimientos[:limit]]
