{
    "name": "Inventario simple",
    "summary": "Inventario solo para saber cuánto hay: contar y ver existencias, sin recepciones ni entregas",
    "description": """
Para locales que solo quieren controlar cuánto hay de los productos de reventa.
Las ventas de la caja descuentan solas y la cantidad se corrige contando.

Para el usuario de inventario (Inventario / Usuario):

* el menú de Inventario queda en Inventario físico y Productos; Información
  general, Recepciones, Entregas, Interno y Desechar quedan solo para el
  administrador (Inventario / Administrador);
* Inventario físico abre con todos los productos, sin el filtro "Mis conteos" y
  sin las columnas Planeado y Usuario; Enter guarda y sale de la línea (no pasa
  al producto siguiente, para no escribir en otro por error);
* el Contado se aplica al guardarlo, sin tocar "Aplicar" (mismo ajuste e
  historial que el botón);
* columna "Llegó (+)": lo que llega se suma a lo que hay (queda en el historial
  como "Ingreso de mercadería");
* puede crear y editar productos (nombre, precio, categoría de la caja, si lleva
  conteo), pero no borrarlos.

Para que todos los productos con conteo salgan en Inventario físico aunque estén
en cero, scripts/configurar-inventario.py les crea su línea de existencia.
No modifica el código de Odoo.
""",
    "version": "19.0.1.4.0",
    "category": "Inventory/Inventory",
    "author": "Punto de venta restaurantes",
    "license": "LGPL-3",
    "depends": ["stock"],
    "data": [
        "security/ir.model.access.csv",
        "views/menus.xml",
        "views/stock_quant_views.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "inventario_simple/static/src/**/*",
        ],
    },
    "installable": True,
    "application": False,
}
