{
    "name": "PdV - Abonos y saldo a favor de clientes",
    "summary": "Recibir en la caja abonos y depósitos, y consultar lo que el cliente debe o tiene a favor",
    "description": """
Odoo Community no permite que el cliente abone su deuda ni deje dinero desde la caja.
Con este módulo, en el menú de la caja aparecen:

* "Abono o depósito de cliente":
  1. se elige el cliente y se ve cuánto debe o tiene a favor (incluye cajas abiertas);
  2. se escribe el monto: si pasa de la deuda, el resto queda a favor;
  3. se cobra con Efectivo, SINPE, Transferencia o Tarjeta (no con Cuenta de cliente).
* "Saldo de cliente": saldo y últimos movimientos en la caja, para informar al cliente.

El abono es una orden sin productos con dos pagos: el medio de pago (+) y
"Cuenta de cliente" (-). Así el efectivo entra en el cierre de la caja y el saldo del
cliente cambia. Para gastar el saldo se cobra con "Cuenta de cliente"; la pantalla de
pago muestra cómo queda. Al cerrar la caja, el dinero a favor se aplica a las facturas
o fiados pendientes del cliente. El saldo es por empresa: no se comparte entre restaurantes.

Cada depósito queda registrado en Punto de venta -> Reportes -> Abonos y depósitos de
clientes: fecha, cliente, medio de pago, monto y cajero.

Recibo: el del abono dice "ABONO A CUENTA DE CLIENTE", el monto abonado y el medio
de pago (sin el total en cero ni la línea negativa). El de un abono o de una venta
fiada termina con el saldo de la cuenta del cliente en ese momento (debe, a favor o
sin saldo), que se guarda en el pedido para que salga igual al reimprimir.

Solo cajeros y encargados (no los meseros). No modifica el código de Odoo.
""",
    "version": "19.0.1.2.0",
    "category": "Sales/Point of Sale",
    "author": "Punto de venta restaurantes",
    "license": "LGPL-3",
    "depends": ["pos_hr"],
    "data": [
        "views/pos_order_views.xml",
        "views/pos_payment_views.xml",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_abonos/static/src/**/*",
        ],
    },
    "installable": True,
    "application": False,
}
