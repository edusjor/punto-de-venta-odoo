{
    "name": "PdV - Impresora USB en la tablet",
    "summary": "Imprime recibos y abre la caja por USB directo desde Chrome (WebUSB), sin IoT",
    "description": """
Para tablets Android con una impresora de recibos ESC/POS conectada por USB. Chrome envía el
recibo como imagen a la impresora y abre la caja por el pin 2, con las mismas reglas de Odoo.

La tablet autoriza la impresora una vez (menú del PdV: "Conectar impresora USB") y después
se reconecta sola. En Windows requiere cambiar el controlador a WinUSB.
No modifica el código de Odoo.
""",
    "version": "19.0.1.2.0",
    "category": "Sales/Point of Sale",
    "author": "Punto de venta restaurantes",
    "license": "LGPL-3",
    "depends": ["point_of_sale"],
    "data": [
        "views/res_config_settings_views.xml",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_impresora_usb/static/src/**/*",
        ],
    },
    "installable": True,
    "application": False,
}
