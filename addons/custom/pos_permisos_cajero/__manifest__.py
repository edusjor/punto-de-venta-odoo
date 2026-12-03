{
    "name": "PdV - Permisos del cajero",
    "summary": "Los cajeros (Permisos básicos) también pueden cerrar la caja y editar el mapa de mesas",
    "description": """
En Odoo, con inicio de sesión por empleado (pos_hr), solo los empleados de nivel
avanzado (o el vinculado al usuario que abrió la sesión) ven "Cerrar caja" y "Editar mapa".

Este módulo muestra ambas opciones también a los empleados de Permisos básicos
(cajeros). Los meseros (Permisos mínimos) siguen sin verlas.
Si la caja tiene "diferencia máxima permitida", cerrar con una diferencia mayor
sigue requiriendo un administrador. No modifica el código de Odoo.

Para guardar el mapa, los usuarios de Punto de venta reciben permiso de crear y modificar
pisos y mesas. Eliminar en el mapa las archiva; no se borran de la base.
""",
    "version": "19.0.1.1.0",
    "category": "Sales/Point of Sale",
    "author": "Punto de venta restaurantes",
    "license": "LGPL-3",
    "depends": ["pos_hr", "pos_hr_restaurant"],
    "data": [
        "security/ir.model.access.csv",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_permisos_cajero/static/src/**/*",
        ],
    },
    "installable": True,
    "application": False,
}
