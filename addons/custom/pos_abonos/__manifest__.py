{
    "name": "PdV - Abonos y saldo a favor de clientes",
    "summary": "Recibir en la caja abonos y depósitos, y consultar lo que el cliente debe o tiene a favor",
    "description": """
Odoo Community no permite que el cliente abone su deuda ni deje dinero desde la caja.
Con este módulo, en el menú de la caja aparecen:

* "Saldo y abonos de cliente": se elige el cliente y en una sola ventana se ve

  1. el saldo (debe, a favor o sin saldo);
  2. lo que debe ticket por ticket (fiados y cargos como el saldo anterior), con el
     detalle y lo que falta de cada uno;
  3. los últimos movimientos (consumos, abonos, devoluciones).

  Para pagar: "Pagar todo", marcar tickets o escribir un monto. Lo marcado se aplica a
  esos tickets, el resto a lo más viejo, y lo que sobre de la deuda queda a favor. Se
  cobra con Efectivo, SINPE, Transferencia o Tarjeta (no con Cuenta de cliente).
  Si solo se consulta, "Cerrar".

El abono es una orden sin productos con dos pagos: el medio de pago (+) y
"Cuenta de cliente" (-). Así el efectivo entra en el cierre de la caja y el saldo del
cliente cambia. Para gastar el saldo se cobra con "Cuenta de cliente"; la pantalla de
pago muestra cómo queda. Al cerrar la caja, el dinero a favor se aplica a las facturas
o fiados pendientes del cliente. El saldo es por empresa: no se comparte entre restaurantes.

Cada depósito queda registrado en Punto de venta -> Reportes -> Abonos y depósitos de
clientes: fecha, cliente, medio de pago, monto y cajero.

Recibo: el del abono dice "ABONO A CUENTA DE CLIENTE", el monto abonado, a qué
tickets se aplicó y el medio de pago (sin el total en cero ni la línea negativa). El de un abono o de una venta
fiada termina con el saldo de la cuenta del cliente en ese momento (debe, a favor o
sin saldo), que se guarda en el pedido para que salga igual al reimprimir.

Solo cajeros y encargados (no los meseros). No modifica el código de Odoo.
""",
    "version": "19.0.1.4.0",
    "category": "Sales/Point of Sale",
    "author": "Punto de venta restaurantes",
    "license": "LGPL-3",
    "depends": ["pos_hr"],
    "data": [
        "security/ir.model.access.csv",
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
