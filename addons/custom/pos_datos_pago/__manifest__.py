{
    "name": "PdV - Datos de SINPE y transferencia",
    "summary": "Muestra en la pantalla de pago el número de SINPE o de cuenta para dictárselo al cliente",
    "description": """
Agrega dos campos opcionales a los métodos de pago (Punto de venta -> Configuración ->
Métodos de pago): "Número o cuenta" y "A nombre de".

Al elegir ese método en la pantalla de pago, la caja muestra esos datos para dictárselos
al cliente. Si los campos quedan vacíos, no se muestra nada. Se pueden cambiar con la
caja abierta; la caja los toma al recargar (F5). No modifica el código de Odoo.
""",
    "version": "19.0.1.0.0",
    "category": "Sales/Point of Sale",
    "author": "Punto de venta restaurantes",
    "license": "LGPL-3",
    "depends": ["point_of_sale"],
    "data": [
        "views/pos_payment_method_views.xml",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_datos_pago/static/src/**/*",
        ],
    },
    "installable": True,
    "application": False,
}
