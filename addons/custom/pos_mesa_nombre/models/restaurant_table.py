from odoo import api, fields, models


class RestaurantTable(models.Model):
    _inherit = "restaurant.table"

    name = fields.Char(
        "Nombre",
        help="Nombre que se muestra en lugar del número (p. ej. \"Barra 2\"). Vacío: se muestra el número.",
    )

    @api.depends("table_number", "floor_id", "name")
    def _compute_display_name(self):
        super()._compute_display_name()
        for table in self.filtered("name"):
            table.display_name = f"{table.floor_id.name}, {table.name}"

    @api.model
    def _load_pos_data_fields(self, config):
        return super()._load_pos_data_fields(config) + ["name"]
