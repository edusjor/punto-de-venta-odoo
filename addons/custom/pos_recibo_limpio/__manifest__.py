{
    "name": "PdV - Recibo sin marca de Odoo",
    "summary": "Quita \"Con la tecnología de Odoo\" del recibo y ordena la dirección",
    "description": """
Hereda la plantilla del recibo (no modifica el código de Odoo):

* Quita el pie "Con la tecnología de Odoo".
* Dirección de la empresa sin coma suelta cuando no hay calle (", San José").
""",
    "version": "19.0.1.0.0",
    "category": "Sales/Point of Sale",
    "author": "Punto de venta restaurantes",
    "license": "LGPL-3",
    "depends": ["point_of_sale"],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_recibo_limpio/static/src/**/*",
        ],
    },
    "installable": True,
    "application": False,
}
