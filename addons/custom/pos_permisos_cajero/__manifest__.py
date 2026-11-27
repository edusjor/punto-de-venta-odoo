{
    "name": "PdV - Permisos del cajero",
    "summary": "Los cajeros (Permisos básicos) también pueden cerrar la caja",
    "description": """
En Odoo, con inicio de sesión por empleado (pos_hr), solo los empleados de nivel
avanzado (o el vinculado al usuario que abrió la sesión) ven "Cerrar caja".

Este módulo muestra "Cerrar caja" también a los empleados de Permisos básicos
(cajeros). Los meseros (Permisos mínimos) siguen sin poder cerrarla.
Si la caja tiene "diferencia máxima permitida", cerrar con una diferencia mayor
sigue requiriendo un administrador. No modifica el código de Odoo.
""",
    "version": "19.0.1.0.0",
    "category": "Sales/Point of Sale",
    "author": "Punto de venta restaurantes",
    "license": "LGPL-3",
    "depends": ["pos_hr"],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_permisos_cajero/static/src/**/*",
        ],
    },
    "installable": True,
    "application": False,
}
