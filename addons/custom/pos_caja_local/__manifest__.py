{
    "name": "PdV - Caja de dinero conectada a la PC",
    "summary": "Abre la caja de dinero conectada a una impresora USB, sin IoT",
    "description": """
Para impresoras USB que imprimen por el navegador, donde Odoo no puede enviar la orden de
abrir la caja. Con la opción activa en Ajustes, la caja abre con las mismas reglas de Odoo
(cobros en efectivo o con vuelto, botón "Abrir caja", entradas y salidas de efectivo).

La orden la envía el programa herramientas/caja-local, que corre en la PC de la caja.
No modifica el código de Odoo.
""",
    "version": "19.0.1.0.0",
    "category": "Sales/Point of Sale",
    "author": "Punto de venta restaurantes",
    "license": "LGPL-3",
    "depends": ["point_of_sale"],
    "data": [
        "views/res_config_settings_views.xml",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_caja_local/static/src/**/*",
        ],
    },
    "installable": True,
    "application": False,
}
