from odoo import api, fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    pos_es_interno = fields.Boolean(
        "Interno (no es cliente)",
        compute="_compute_pos_es_interno",
        help="Usuario, empleado o empresa propia: no se muestra en la lista de clientes de la caja.",
    )

    @api.depends_context("uid")
    def _compute_pos_es_interno(self):
        partners = self.with_context(active_test=False)
        empresas = set(self.env["res.company"].sudo().search([]).partner_id.ids)
        tiene_empleados = "employee_ids" in self._fields
        for partner, p in zip(self, partners):
            partner.pos_es_interno = bool(
                partner.id in empresas
                or p.sudo().user_ids
                or (tiene_empleados and p.sudo().employee_ids)
            )

    @api.model
    def _load_pos_data_fields(self, config):
        return super()._load_pos_data_fields(config) + ["pos_es_interno"]
