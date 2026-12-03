{
    "name": "PdV - Recibo sin marca de Odoo",
    "summary": "Recibo sin \"Con la tecnología de Odoo\" con el nombre y la dirección del local al pie y sin desglose del IVA",
    "description": """
Hereda la plantilla del recibo (no modifica el código de Odoo):

* Oculta el pie "Con la tecnología de Odoo".
* Al pie sale el nombre del local (la caja) y la dirección de la empresa
  (calle, ciudad y provincia), sin correo, teléfono ni sitio web.
* Sin desglose del IVA: el recibo dice "Subtotal" (igual al total) e
  "Impuestos: No incluidos", y la caja "Impuestos: No incluidos". Es solo lo que
  se muestra: los precios y lo que Odoo registra no cambian.
""",
    "version": "19.0.1.2.0",
    "category": "Sales/Point of Sale",
    "author": "Punto de venta restaurantes",
    "license": "LGPL-3",
    "depends": ["point_of_sale"],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_recibo_limpio/static/src/**/*",
        ],
    },
    "installable": True,
    "application": False,
}
