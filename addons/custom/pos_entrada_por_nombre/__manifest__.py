{
    "name": "PdV - Entrada eligiendo el nombre",
    "summary": "Al abrir la caja se elige primero el empleado y después se escribe su PIN",
    "description": """
En cajas con inicio de sesión por empleado (pos_hr), Odoo muestra primero un campo
para el PIN y adivina el empleado por el PIN. Este módulo:

* muestra primero la lista de empleados de la caja (un botón por nombre) y después
  pide el PIN de esa persona; un PIN de otra persona no sirve;
* oculta el botón del gafete (código de barras).

Dos empleados pueden tener el mismo PIN: se revisa solo contra la persona elegida.

No modifica el código de Odoo.
""",
    "version": "19.0.1.1.0",
    "category": "Sales/Point of Sale",
    "author": "Punto de venta restaurantes",
    "license": "LGPL-3",
    "depends": ["pos_hr"],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_entrada_por_nombre/static/src/**/*",
        ],
    },
    "installable": True,
    "application": False,
}
