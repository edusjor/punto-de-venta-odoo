from odoo import api, fields, models


class PosOrder(models.Model):
    _inherit = "pos.order"

    es_abono = fields.Boolean("Abono de cliente", readonly=True, index=True)
    # Saldo del cliente justo después de este pedido, para el recibo (también al reimprimir)
    saldo_en_recibo = fields.Boolean(readonly=True)
    saldo_cliente_recibo = fields.Float("Saldo del cliente después", readonly=True)

    @api.model
    def _process_order(self, order, existing_order):
        order_id = super()._process_order(order, existing_order)
        pedido = self.browse(order_id)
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
            movimientos.append({
                "id": pago.id,
                "fecha": fecha.strftime("%d/%m/%Y %H:%M"),
                "tipo": tipo,
                "medio": medio,
                # Positivo: entra a favor del cliente. Negativo: lo que gastó.
                "monto": -pago.amount,
            })
        return movimientos
