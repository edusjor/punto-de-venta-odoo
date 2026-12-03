{
    "name": "PdV - Saldo anterior del cliente",
    "summary": "Cargar en la cuenta del cliente lo que ya debía o tenía a favor antes de usar el sistema",
    "description": """
En la ficha del cliente aparece el botón "Saldo anterior": se elige si el cliente
Debe o tiene A favor, el monto y una nota (por ejemplo "cuaderno de noviembre").

El saldo se registra como un asiento contable de saldo inicial (cuenta por cobrar
del cliente contra Ganancias no distribuidas), así que suma al saldo que muestran la
caja, los abonos y el recibo, pero no toca la caja ni las ventas del día.
Lo pueden usar los usuarios del Punto de venta. Queda anotado en la ficha del cliente
(fecha, monto, nota y quién lo registró).

Además, Punto de venta → Órdenes → Clientes abre con todos los clientes (sin el
filtro "Facturas de cliente") y los nuevos se crean como Persona. Esa lista y la de
clientes de la caja muestran solo clientes: sin usuarios, empleados ni las empresas.
No modifica el código de Odoo.
""",
    "version": "19.0.1.2.0",
    "category": "Sales/Point of Sale",
    "author": "Punto de venta restaurantes",
    "license": "LGPL-3",
    "depends": ["point_of_sale", "account", "hr"],
    "data": [
        "security/ir.model.access.csv",
        "views/saldo_anterior_views.xml",
        "views/clientes.xml",
    ],
    "installable": True,
    "application": False,
}
