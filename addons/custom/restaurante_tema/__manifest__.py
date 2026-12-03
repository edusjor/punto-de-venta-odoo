{
    "name": "Restaurante - Tema moderno",
    "summary": "Rediseño visual del panel y de la caja: colores de The Club House, tipografía y componentes modernos",
    "description": """
Solo estilos (SCSS): no modifica el código ni las pantallas de Odoo.

* Colores de marca antes de las variables de Odoo (botones, enlaces, menús).
* Panel: barra superior, listas, tarjetas y formularios más limpios.
* Caja: barra, productos, pedido, teclado, pago y plano de mesas.

Se quita desinstalando el módulo; Odoo vuelve a su aspecto original.
""",
    "version": "19.0.1.1.0",
    "category": "Hidden",
    "author": "Punto de venta restaurantes",
    "license": "LGPL-3",
    "depends": ["web", "point_of_sale", "pos_restaurant", "stock"],
    "assets": {
        "web._assets_primary_variables": [
            ("before", "web/static/src/scss/primary_variables.scss",
             "restaurante_tema/static/src/scss/primary_variables.scss"),
        ],
        "web.assets_backend": [
            "restaurante_tema/static/src/scss/fonts.scss",
            "restaurante_tema/static/src/scss/backend.scss",
        ],
        "web.assets_frontend": [
            "restaurante_tema/static/src/scss/fonts.scss",
            "restaurante_tema/static/src/scss/login.scss",
        ],
        "point_of_sale._assets_pos": [
            "restaurante_tema/static/src/scss/fonts.scss",
            "restaurante_tema/static/src/scss/pos.scss",
        ],
    },
    "installable": True,
    "application": False,
}
