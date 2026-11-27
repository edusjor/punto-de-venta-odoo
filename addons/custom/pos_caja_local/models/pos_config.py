from odoo import api, fields, models


class PosConfig(models.Model):
    _inherit = "pos.config"

    caja_local = fields.Boolean(
        "Caja de dinero conectada a la PC",
        help="Abre la caja con el programa caja-local instalado en la PC de la caja.",
    )

    @api.model
    def _load_pos_data_read(self, records, config):
        read_records = super()._load_pos_data_read(records, config)
        # Odoo solo muestra el botón "Abrir caja" con esta opción. Se activa únicamente en
        # lo que recibe la caja: en la base solo admite impresoras IoT o Epson de red.
        for record in read_records:
            if record.get("caja_local"):
                record["iface_cashdrawer"] = True
        return read_records
