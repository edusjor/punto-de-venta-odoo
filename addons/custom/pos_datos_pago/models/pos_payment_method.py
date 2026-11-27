from odoo import api, fields, models

CAMPOS_DATOS_PAGO = {"datos_pago_numero", "datos_pago_titular"}


class PosPaymentMethod(models.Model):
    _inherit = "pos.payment.method"

    datos_pago_numero = fields.Char(
        "Número o cuenta",
        help="Se muestra en la caja al elegir este método (p. ej. el número de SINPE o el IBAN). Vacío: no se muestra.",
    )
    datos_pago_titular = fields.Char(
        "A nombre de",
        help="Nombre que le aparece al cliente al pagar. Vacío: no se muestra.",
    )

    @api.model
    def _load_pos_data_fields(self, config):
        return super()._load_pos_data_fields(config) + list(CAMPOS_DATOS_PAGO)

    def _is_write_forbidden(self, fields):
        # Cambiar el número no afecta la contabilidad: no hace falta cerrar la caja.
        return super()._is_write_forbidden(fields - CAMPOS_DATOS_PAGO)
