from odoo import api, fields, models


class PosLineVoid(models.Model):
    _name = "pos.line.void"
    _description = "Producto anulado en el PdV"
    _order = "date desc, id desc"

    kind = fields.Selection(
        [("void", "Anulación"), ("refund", "Devolución")],
        "Tipo", default="void", required=True, readonly=True, index=True,
        help="Anulación: se quitó antes de cobrar. Devolución: se devolvió dinero de un pedido pagado.",
    )
    date = fields.Datetime("Fecha", default=fields.Datetime.now, required=True, readonly=True)
    config_id = fields.Many2one("pos.config", "Punto de venta", required=True, readonly=True, index=True)
    session_id = fields.Many2one("pos.session", "Sesión", readonly=True)
    company_id = fields.Many2one(related="config_id.company_id", store=True, index=True)
    currency_id = fields.Many2one(related="config_id.currency_id")
    employee_id = fields.Many2one("hr.employee", "Empleado", readonly=True)
    user_id = fields.Many2one("res.users", "Usuario", default=lambda self: self.env.user, readonly=True)
    order_ref = fields.Char("Pedido", readonly=True)
    order_id = fields.Many2one("pos.order", "Pedido de devolución", readonly=True, index="btree_not_null")
    table_name = fields.Char("Mesa", readonly=True)
    product_id = fields.Many2one("product.product", "Producto", readonly=True)
    qty = fields.Float("Cantidad", readonly=True)
    price_unit = fields.Float("Precio unitario", readonly=True)
    amount = fields.Monetary("Importe", currency_field="currency_id", readonly=True)
    sent_to_kitchen = fields.Boolean("Ya enviado a cocina", readonly=True)
    whole_order = fields.Boolean("Pedido cancelado", readonly=True)
    reason = fields.Text("Motivo", required=True, readonly=True)

    @api.model
    def register_from_pos(self, config_id, lines):
        """Registra las anulaciones enviadas por la caja."""
        config = self.env["pos.config"].browse(config_id).exists()
        if not config:
            return False
        config.check_access("read")
        employees = self.env["hr.employee"].sudo().browse(
            [line["employee_id"] for line in lines if line.get("employee_id")]
        ).exists().filtered(lambda e: e.company_id == config.company_id)
        self.create([{
            "config_id": config.id,
            "session_id": config.current_session_id.id,
            "employee_id": line.get("employee_id") if line.get("employee_id") in employees.ids else False,
            "order_ref": line.get("order_ref"),
            "table_name": line.get("table_name"),
            "product_id": line.get("product_id"),
            "qty": line.get("qty", 0),
            "price_unit": line.get("price_unit", 0),
            "amount": line.get("amount", 0),
            "sent_to_kitchen": bool(line.get("sent_to_kitchen")),
            "whole_order": bool(line.get("whole_order")),
            "reason": line["reason"],
        } for line in lines])
        return True
