{
    "name": "PdV - Reportes de cierre",
    "summary": "Ver e imprimir el reporte de cada cierre de caja, también con la caja cerrada",
    "description": """
En la pantalla de inicio de la caja (junto a "Backend", aunque la caja esté cerrada) y en
el menú ☰ aparece "Reportes de cierre": la lista de los cierres de esa caja. Al elegir uno
se ve el reporte y se puede imprimir en la impresora de tickets (o en el navegador si no
hay impresora).

El reporte usa los "Detalles de ventas" de Odoo y agrega lo de un arqueo:

* control de efectivo: apertura, ventas en efectivo, entradas, salidas, calculado,
  contado, diferencia, retiro de ventas y el fondo que queda;
* resumen por método de pago: calculado, contado y diferencia;
* ventas por forma de pago: cobrado (efectivo, SINPE, tarjeta), fiado (Cuenta de
  cliente), total vendido y abonos de clientes recibidos (solo totales, sin detalle
  por cliente);
* ventas por cajero y por categoría, detalle de productos y devoluciones;
* resumen: órdenes, descuentos y total vendido.

Fondo de caja: al cerrar, "Fondo que deja en caja" viene con el fondo sugerido de la
caja (Ajustes del Punto de venta -> Fondo de caja; por defecto 30.000) y se puede
cambiar. Lo contado menos el fondo se registra como "Retiro de ventas" y la siguiente
apertura sugiere el fondo que quedó (quien abre lo cuenta y lo confirma o lo corrige).

"Descargar" baja el mismo reporte en PDF tamaño ticket (también en el panel:
Sesiones -> Imprimir -> Reporte de cierre).

Se arma con lo guardado en cada cierre, así que siempre se puede volver a imprimir.
No modifica el código de Odoo.
""",
    "version": "19.0.1.5.0",
    "category": "Sales/Point of Sale",
    "author": "Punto de venta restaurantes",
    "license": "LGPL-3",
    "depends": ["point_of_sale"],
    "data": [
        "report/reporte_cierre_pdf.xml",
        "views/res_config_settings_views.xml",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_reporte_cierre/static/src/**/*",
        ],
    },
    "installable": True,
    "application": False,
}
