{
    "name": "PdV - Cobrar sin aviso de cocina",
    "summary": "No pregunta \"¿enviar a preparación?\" al cobrar en cajas sin impresora de cocina",
    "description": """
En las cajas de restaurante, Odoo pregunta "Parece que la orden no se envió.
¿Quiere enviarla para preparación?" cada vez que se cobra un pedido con productos
sin enviar, aunque la caja no tenga impresora de cocina.

Este módulo quita esa pregunta solo en las cajas sin impresora de pedidos (sin
categorías de cocina). Las cajas que sí tienen impresora la siguen viendo.
No modifica el código de Odoo.
""",
    "version": "19.0.1.0.0",
    "category": "Sales/Point of Sale",
    "author": "Punto de venta restaurantes",
    "license": "LGPL-3",
    "depends": ["pos_restaurant"],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_sin_cocina/static/src/**/*",
        ],
    },
    "installable": True,
    "application": False,
}
