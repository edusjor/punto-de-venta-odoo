from odoo import api, fields, models


class StockQuant(models.Model):
    _inherit = "stock.quant"

    # "Llegó (+)": lo que entró se suma a lo que hay (ingreso de mercadería)
    cantidad_llego = fields.Float(
        "Llegó (+)", compute="_compute_cantidad_llego", inverse="_inverse_cantidad_llego",
        digits="Product Unit", help="Escriba lo que llegó: se suma a lo que hay ahora.")

    def _compute_cantidad_llego(self):
        self.cantidad_llego = 0.0

    def _inverse_cantidad_llego(self):
        for quant in self:
            llego = quant.cantidad_llego
            if not llego or quant.location_id.usage not in ("internal", "transit"):
                continue
            usuario = quant.user_id.id or self.env.user.id
            quant = quant.with_context(inventario_simple_aplicar=False, inventory_name=self.env._("Ingreso de mercadería"))
            quant.inventory_quantity = quant.quantity + llego
            quant._apply_inventory()
            if quant.exists():
                quant.sudo().with_context(inventory_mode=False).write({"user_id": usuario})

    @api.model
    def action_view_inventory(self):
        """Inventario físico sin el filtro "Mis conteos" y aplicando cada conteo al guardarlo."""
        action = super().action_view_inventory()
        context = dict(action.get("context") or {})
        context.pop("search_default_my_count", None)
        context["inventario_simple_aplicar"] = True
        action["context"] = context
        return action

    def write(self, vals):
        res = super().write(vals)
        if (
            "inventory_quantity" in vals
            and self.env.context.get("inventario_simple_aplicar")
            and self._is_inventory_mode()
        ):
            self._inventario_simple_aplicar()
        return res

    def _inventario_simple_aplicar(self):
        """Aplica el conteo de una vez (mismo ajuste y mismo historial que el botón Aplicar).

        Odoo, al aplicar, deja la línea sin "usuario"; si la cantidad queda en cero la
        borraría sola y el producto desaparecería de la lista. Por eso se le devuelve
        su usuario.
        """
        contados = self.filtered(lambda q: q.location_id.usage in ("internal", "transit"))
        if not contados:
            return
        usuarios = {q.id: q.user_id.id or self.env.user.id for q in contados}
        contados.with_context(inventario_simple_aplicar=False)._apply_inventory()
        for quant in contados.exists():
            quant.sudo().with_context(inventory_mode=False).write({"user_id": usuarios[quant.id]})
