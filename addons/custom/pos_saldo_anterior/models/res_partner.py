from odoo import api, fields, models
from odoo.fields import Domain


class ResPartner(models.Model):
    _inherit = "res.partner"

    # Para las listas de clientes: los contactos de trabajo de los empleados no son
    # clientes. Se busca con sudo porque los usuarios del PdV no leen empleados.
    es_personal = fields.Boolean(
        "Es del personal", compute="_compute_es_personal", search="_search_es_personal")

    @api.model
    def _get_view(self, view_id=None, view_type="form", **options):
        # partner_autocomplete pone en el nombre un buscador de empresas (servicio de pago
        # que no se usa). En tablets Android ese campo devuelve el cursor al inicio con cada
        # letra y el nombre queda al revés ("TOMAS" -> "SAMOT"). Se deja como texto normal.
        arch, view = super()._get_view(view_id, view_type, **options)
        if view_type == "form":
            for nodo in arch.xpath("//field[@widget='field_partner_autocomplete']"):
                del nodo.attrib["widget"]
        return arch, view

    def _ids_personal(self):
        empleados = self.env["hr.employee"].sudo().with_context(active_test=False).search([])
        return set(empleados.work_contact_id.ids)

    def _compute_es_personal(self):
        personal = self._ids_personal()
        for partner in self:
            partner.es_personal = partner.id in personal

    def _search_es_personal(self, operator, value):
        if operator not in ("=", "!=") or not isinstance(value, bool):
            return NotImplemented
        buscar_personal = (operator == "=") == value
        return [("id", "in" if buscar_personal else "not in", list(self._ids_personal()))]

    @api.model
    def _dominio_solo_clientes(self):
        """Ni usuarios, ni personal, ni las empresas mismas."""
        return [("user_ids", "=", False), ("es_personal", "=", False), ("ref_company_ids", "=", False)]

    # Lista de clientes de la caja: solo clientes (salvo los que ya están en un pedido cargado)
    @api.model
    def _load_pos_data_domain(self, data, config):
        dominio = super()._load_pos_data_domain(data, config)
        en_pedidos = [o["partner_id"] for o in data.get("pos.order", []) if o.get("partner_id")]
        return Domain.OR([
            Domain.AND([Domain(dominio), Domain(self._dominio_solo_clientes())]),
            Domain("id", "in", en_pedidos),
        ])

    @api.model
    def get_new_partner(self, config_id, domain, offset):
        resultado = super().get_new_partner(config_id, domain, offset)
        ids = [p["id"] for p in resultado.get("res.partner", [])]
        permitidos = set(self.browse(ids).filtered_domain(self._dominio_solo_clientes()).ids)
        resultado["res.partner"] = [p for p in resultado["res.partner"] if p["id"] in permitidos]
        return resultado
