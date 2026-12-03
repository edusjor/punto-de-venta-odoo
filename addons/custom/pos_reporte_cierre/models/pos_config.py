from odoo import fields, models


class PosConfig(models.Model):
    _inherit = "pos.config"

    fondo_caja_sugerido = fields.Float(
        "Fondo de caja sugerido", default=30000,
        help="Al cerrar la caja, el campo \"Fondo que deja en caja\" viene con este monto "
             "(se puede cambiar). Lo demás del efectivo se registra como \"Retiro de ventas\".")


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    pos_fondo_caja_sugerido = fields.Float(
        related="pos_config_id.fondo_caja_sugerido", readonly=False)
