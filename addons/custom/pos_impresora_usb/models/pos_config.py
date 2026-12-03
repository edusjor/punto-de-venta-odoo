from odoo import api, fields, models


class PosConfig(models.Model):
    _inherit = "pos.config"

    impresora_usb = fields.Boolean(
        "Impresora USB en la tablet",
        help="Imprime los recibos y abre la caja por USB directo desde Chrome.",
    )

    @api.model
    def _load_pos_data_read(self, records, config):
        read_records = super()._load_pos_data_read(records, config)
        # Odoo solo muestra el botón "Abrir caja" con esta opción. Se activa únicamente en
        # lo que recibe la caja: en la base solo admite impresoras IoT o Epson de red.
        for record in read_records:
            if record.get("impresora_usb"):
                record["iface_cashdrawer"] = True
        return read_records
