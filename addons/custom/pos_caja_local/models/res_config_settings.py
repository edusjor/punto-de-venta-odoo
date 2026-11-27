from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    pos_caja_local = fields.Boolean(related="pos_config_id.caja_local", readonly=False)
