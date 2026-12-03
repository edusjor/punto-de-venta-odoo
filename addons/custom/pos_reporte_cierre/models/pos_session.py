from collections import defaultdict

from odoo import api, fields, models
from odoo.exceptions import UserError


class PosSession(models.Model):
    _inherit = "pos.session"

    fondo_cierre = fields.Monetary(
        "Fondo que quedó en caja", readonly=True,
        help="Efectivo que se dejó en la caja al cerrar; es lo que sugiere la siguiente apertura.")
    fondo_cierre_indicado = fields.Boolean(readonly=True, copy=False)
    retiro_cierre_id = fields.Many2one(
        "account.bank.statement.line", "Retiro de ventas al cierre", readonly=True, copy=False,
        help="Salida de efectivo que se registra al cerrar: lo contado menos el fondo que queda.")

    def fijar_fondo_cierre(self, fondo):
        """La caja indica, antes de cerrar, cuánto efectivo deja de fondo."""
        self.ensure_one()
        if self.state == "closed":
            raise UserError(self.env._("Esta caja ya está cerrada."))
        fondo = float(fondo or 0)
        if fondo < 0:
            raise UserError(self.env._("El fondo no puede ser negativo."))
        self.sudo().write({"fondo_cierre": fondo, "fondo_cierre_indicado": True})
        return True

    def post_closing_cash_details(self, counted_cash):
        resultado = super().post_closing_cash_details(counted_cash)
        if resultado.get("successful") and self.fondo_cierre_indicado:
            self._registrar_retiro_cierre(counted_cash)
        return resultado

    def _registrar_retiro_cierre(self, contado):
        """Deja en la caja solo el fondo: lo demás se registra como "Retiro de ventas".

        Si el cierre se reintenta, el retiro anterior se reemplaza (no se duplica).
        Lo contado menos el retiro queda como saldo final, que es lo que sugiere la
        siguiente apertura. La diferencia (sobrante o faltante) no cambia."""
        self.ensure_one()
        sesion = self.sudo()
        moneda = sesion.currency_id
        if sesion.retiro_cierre_id:
            sesion.retiro_cierre_id.unlink()
        fondo = min(max(sesion.fondo_cierre or 0.0, 0.0), contado)
        retiro = moneda.round(contado - fondo)
        linea = self.env["account.bank.statement.line"].sudo()
        if moneda.compare_amounts(retiro, 0) > 0:
            linea = linea.with_context(no_retrieve_partner=True).create({
                "pos_session_id": sesion.id,
                "journal_id": sesion.cash_journal_id.id,
                "amount": -retiro,
                "date": fields.Date.context_today(self),
                "payment_ref": f"{sesion.name}-{self.env._('Retiro de ventas')}",
            })
        else:
            retiro = 0.0
        sesion.write({
            "retiro_cierre_id": linea.id or False,
            "fondo_cierre": fondo,
            "cash_register_balance_end_real": contado - retiro,
        })

    @api.model
    def cierres_pos(self, config_id, limit=40):
        """Cierres de caja de esta caja, del más reciente al más antiguo."""
        config = self.env["pos.config"].browse(config_id)
        config.check_access("read")
        sesiones = self.sudo().search(
            [("config_id", "=", config.id), ("state", "=", "closed")],
            order="stop_at desc, id desc", limit=limit,
        )
        resultado = []
        for sesion in sesiones:
            ordenes = sesion.order_ids.filtered(lambda o: o.state in ("paid", "done", "invoiced"))
            resultado.append({
                "id": sesion.id,
                "nombre": sesion.name,
                "apertura": self._fecha_local(sesion.start_at),
                "cierre": self._fecha_local(sesion.stop_at),
                "ordenes": len(ordenes),
                "total": sum(ordenes.mapped("amount_total")),
            })
        return resultado

    @api.model
    def datos_cierre_pos(self, session_id):
        """Datos del reporte de cierre: los "Detalles de ventas" de Odoo más el efectivo
        de apertura, las ventas por cajero y las ventas por categoría."""
        sesion = self.browse(session_id)
        sesion.config_id.check_access("read")
        sesion = sesion.sudo()
        datos = self.env["report.point_of_sale.report_saledetails"].sudo().get_sale_details(
            session_ids=[sesion.id])

        ordenes = sesion.order_ids.filtered(lambda o: o.state in ("paid", "done", "invoiced"))
        es_abono = "es_abono" in ordenes._fields
        ventas = ordenes.filtered(lambda o: not (es_abono and o.es_abono))
        abonos = ordenes - ventas

        cajeros = defaultdict(lambda: {"ordenes": 0, "total": 0.0})
        for orden in ventas:
            nombre = (orden.employee_id.name if "employee_id" in orden._fields and orden.employee_id
                      else orden.user_id.name) or "-"
            cajeros[nombre]["ordenes"] += 1
            cajeros[nombre]["total"] += orden.amount_total

        categorias = defaultdict(lambda: {"unidades": 0.0, "total": 0.0})
        for linea in ventas.lines:
            categoria = linea.product_id.pos_categ_ids[:1].name or self.env._("Sin categoría")
            categorias[categoria]["unidades"] += linea.qty
            categorias[categoria]["total"] += linea.price_subtotal_incl

        # Ventas por forma de pago (sin los abonos) y abonos recibidos por medio
        def por_metodo(pagos):
            totales = defaultdict(float)
            for pago in pagos:
                totales[pago.payment_method_id.name] += pago.amount
            return [{"nombre": k, "total": v} for k, v in totales.items() if v]

        def es_fiado(pago):
            return pago.payment_method_id.type == "pay_later"

        pagos_ventas = ventas.payment_ids
        ventas_metodo = por_metodo(pagos_ventas.filtered(lambda p: not es_fiado(p)))
        fiado = sum(pagos_ventas.filtered(es_fiado).mapped("amount"))
        abonos_metodo = por_metodo(abonos.payment_ids.filtered(lambda p: not es_fiado(p)))

        # Retiro de ventas al cerrar: Odoo lo trata como una salida y toma como contado solo
        # el fondo; en el reporte se muestra lo contado de verdad y después el retiro.
        retiro = sesion.retiro_cierre_id
        monto_retiro = -retiro.amount if retiro else 0.0
        if monto_retiro:
            for pago in datos["payments"]:
                if pago.get("cash") and pago.get("session") == sesion.id:
                    pago["final_count"] += monto_retiro
                    pago["money_counted"] += monto_retiro

        referencias = sorted(r for r in ventas.mapped("pos_reference") if r)
        movimientos = sesion.statement_line_ids.filtered(
            lambda l: l != retiro and l.payment_ref and l.payment_ref.startswith(sesion.name + "-"))
        datos.update({
            "cierre": {
                "id": sesion.id,
                "nombre": sesion.name,
                "numero": sesion.name.split("/")[-1],
                "caja": sesion.config_id.name,
                "apertura": self._fecha_local(sesion.start_at),
                "cierre": self._fecha_local(sesion.stop_at),
                "efectivo_apertura": sesion.cash_register_balance_start,
                "entradas": sum(m.amount for m in movimientos if m.amount > 0),
                "salidas": -sum(m.amount for m in movimientos if m.amount < 0),
                "primer_ticket": referencias[0] if referencias else "",
                "ultimo_ticket": referencias[-1] if referencias else "",
                "ordenes": len(ventas),
                "abonos": sum(
                    p.amount for p in abonos.payment_ids if p.payment_method_id.type != "pay_later"),
                "ventas_metodo": ventas_metodo,
                "cobrado": sum(m["total"] for m in ventas_metodo),
                "fiado": fiado,
                "total_vendido": sum(m["total"] for m in ventas_metodo) + fiado,
                "abonos_metodo": abonos_metodo,
                "retiro": monto_retiro,
                "fondo_queda": sesion.cash_register_balance_end_real,
                "cajeros": [{"nombre": k, **v} for k, v in sorted(cajeros.items())],
                "categorias": [{"nombre": k, **v} for k, v in sorted(categorias.items())],
            },
        })
        return datos

    @api.model
    def _fecha_local(self, valor):
        if not valor:
            return ""
        return fields.Datetime.context_timestamp(self, valor).strftime("%d/%m/%Y %I:%M %p")

    def _alto_reporte_cierre_mm(self):
        """Alto aproximado del PDF del cierre (mm), según cuántas líneas trae."""
        self.ensure_one()
        d = self.datos_cierre_pos(self.id)
        c = d["cierre"]
        lineas = (
            6                                                    # encabezado
            + 9                                                  # efectivo
            + sum(4 if p.get("count") else 2 for p in d["payments"]) + 2
            + len(c["ventas_metodo"]) + 4
            + len(c["cajeros"])
            + len(c["categorias"]) + 1
            + sum(1 + len(cat["products"]) for cat in d["products"])
            + sum(len(cat["products"]) for cat in d["refund_products"]) + (1 if d["refund_products"] else 0)
            + 4                                                  # resumen
        )
        titulos = 8 + (1 if d["refund_products"] else 0)
        return round(8 + lineas * 3.05 + titulos * 5.5 + 10)
