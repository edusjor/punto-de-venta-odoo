{
    "name": "PdV - Botones de la caja más claros",
    "summary": "Deja en la barra solo lo de uso diario y pasa el resto a Acciones",
    "description": """
Hereda las plantillas de la caja (no modifica el código de Odoo):

* Cliente: solo el ícono de persona (o el nombre del cliente elegido).
* "Guardar para más tarde", "Tiempo" y "Comer en el local / Para llevar" pasan
  de la barra al menú Acciones.
* El botón de tres puntos dice "Acciones".
* Pedido sin mesa: "Asignar mesa" se llama "Mesa" y "Asignar cuenta", "Nombre".
* "Mesa" abre una cuadrícula con las mesas registradas (nombre o número, libre
  u ocupada) para elegirla tocándola, en vez de escribir el número.
* Teclado de pago sin +10 / +20 / +50 ni +/-: solo números, coma y borrar.
* Pago: la casilla "Recibo/Factura" está escondida (de momento no se factura
  desde la caja) y el botón Cliente ocupa todo el ancho.
""",
    "version": "19.0.1.2.0",
    "category": "Sales/Point of Sale",
    "author": "Punto de venta restaurantes",
    "license": "LGPL-3",
    "depends": ["pos_restaurant"],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_botones_caja/static/src/**/*",
        ],
    },
    "installable": True,
    "application": False,
}
