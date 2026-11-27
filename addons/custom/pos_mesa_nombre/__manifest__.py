{
    "name": "PdV - Nombre de mesas",
    "summary": "Permite nombrar las mesas (p. ej. \"Barra 2\", \"VIP\") además del número",
    "description": """
Agrega un nombre opcional a las mesas del restaurante. No modifica el código de Odoo:

* En la caja: Mesas -> Editar mapa -> seleccionar la mesa -> botón de renombrar.
  Si se escribe solo un número se cambia el número; si se escribe texto, el nombre.
* El nombre se muestra en el plano, en la barra superior, en la lista de órdenes,
  en el recibo y en la comanda. Las mesas sin nombre siguen mostrando su número.
* También se edita en Punto de venta -> Configuración -> Mapas del piso.
""",
    "version": "19.0.1.0.0",
    "category": "Sales/Point of Sale",
    "author": "Punto de venta restaurantes",
    "license": "LGPL-3",
    "depends": ["pos_restaurant"],
    "data": [
        "views/restaurant_views.xml",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_mesa_nombre/static/src/**/*",
        ],
    },
    "installable": True,
    "application": False,
}
