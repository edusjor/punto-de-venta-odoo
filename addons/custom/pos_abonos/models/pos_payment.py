from odoo import fields, models


class PosPayment(models.Model):
    _inherit = "pos.payment"

    es_abono = fields.Boolean(related="pos_order_id.es_abono", store=True, string="Abono de cliente")
    cajero_id = fields.Many2one(related="pos_order_id.employee_id", string="Cajero")
