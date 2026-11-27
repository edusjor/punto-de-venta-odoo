{
    "name": "PdV - Lista de clientes compacta",
    "summary": "Ventana \"Elige un cliente\" más limpia y solo con clientes",
    "description": """
Cambia la ventana para elegir cliente en la caja:

* Filas más bajas, con la inicial del cliente en un círculo.
* Nombre arriba y, debajo en gris, teléfono, correo y dirección en una línea.
* La ventana toma el alto de la lista en vez de ocupar toda la pantalla.
* No muestra usuarios, empleados ni las empresas propias: solo clientes.
  Esos contactos no se borran; siguen en Contactos.

No modifica el código de Odoo.
""",
    "version": "19.0.1.1.0",
    "category": "Sales/Point of Sale",
    "author": "Punto de venta restaurantes",
    "license": "LGPL-3",
    "depends": ["point_of_sale"],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_lista_clientes/static/src/**/*",
        ],
    },
    "installable": True,
    "application": False,
}
