from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    pos_impresora_usb = fields.Boolean(related="pos_config_id.impresora_usb", readonly=False)
