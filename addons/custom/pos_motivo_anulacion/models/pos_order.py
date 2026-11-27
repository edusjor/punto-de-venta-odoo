from odoo import fields, models


class PosOrder(models.Model):
    _inherit = "pos.order"

    motivo_devolucion = fields.Text("Motivo de la devolución", readonly=True)

    def _process_saved_order(self, draft):
        order_id = super()._process_saved_order(draft)
        if not draft:
            self._register_refund_reason()
        return order_id

    def _register_refund_reason(self):
        """Pasa las devoluciones pagadas con motivo al reporte de anulaciones."""
        Void = self.env["pos.line.void"].sudo()
        for order in self:
            if (
                not order.is_refund
                or not order.motivo_devolucion
                or order.state not in ("paid", "done", "invoiced")
                or Void.search_count([("order_id", "=", order.id)], limit=1)
            ):
                continue
            original = order.refunded_order_id
            Void.create([{
                "kind": "refund",
                "order_id": order.id,
                "date": order.date_order,
                "config_id": order.config_id.id,
                "session_id": order.session_id.id,
                "employee_id": order.employee_id.id,
                "user_id": order.user_id.id,
                "order_ref": original.pos_reference or original.name or "",
                "product_id": line.product_id.id,
                "qty": abs(line.qty),
                "price_unit": line.price_unit,
                "amount": abs(line.price_subtotal_incl),
                "reason": order.motivo_devolucion,
            } for line in order.lines.filtered(lambda l: not l.combo_parent_id)])
