{
    "name": "PdV - Motivo al anular productos",
    "summary": "Meseros y cajeros deben escribir un motivo al quitar productos o hacer devoluciones",
    "description": """
En cajas con inicio de sesión por empleado (pos_hr), los empleados de nivel
mínimo (meseros) y básico (cajeros) deben escribir un motivo para:

* quitar un producto del pedido o reducir su cantidad;
* cancelar un pedido completo que tenga productos;
* hacer una devolución (reembolso) de un pedido ya pagado.

El motivo queda:

* como nota interna del pedido, visible en la pantalla de la caja y en la comanda
  de cocina si la caja tiene impresora de pedidos;
* en Punto de venta -> Reportes -> Anulaciones y devoluciones (quién, qué, cuánto,
  cuándo, si ya se había enviado a cocina y por qué). Las devoluciones aparecen
  cuando quedan pagadas.

Los empleados de nivel avanzado (encargados) no tienen que escribir motivo.
No modifica el código de Odoo.
""",
    "version": "19.0.1.1.0",
    "category": "Sales/Point of Sale",
    "author": "Punto de venta restaurantes",
    "license": "LGPL-3",
    "depends": ["pos_hr"],
    "data": [
        "security/ir.model.access.csv",
        "security/security.xml",
        "views/pos_line_void_views.xml",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_motivo_anulacion/static/src/**/*",
        ],
    },
    "installable": True,
    "application": False,
}
