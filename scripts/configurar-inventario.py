# Ejecutar con: odoo shell -d <base> --no-http < configurar-inventario.py
# Variables de entorno (opcionales):
#   COMPANY_NAME           empresa (por defecto The Club House)
#   INVENTARIO_CATEGORIAS  categorías del PdV con conteo (por defecto PULPERIA,REFRESCOS)
#   INVENTARIO_EXCLUIR     productos de esas categorías sin conteo (por defecto FRESCO LECHE)
#   INVENTARIO_USUARIO     usuario que lleva el inventario (por defecto clubhouse)
# Inventario nivel 1: los productos que se compran y se revenden llevan conteo
# y cada venta del PdV los descuenta. El almacén toma el nombre de la empresa,
# el usuario queda como Inventario / Usuario y el administrador como
# Inventario / Administrador. Las cantidades iniciales se cargan con un conteo
# físico. Volver a ejecutarlo no duplica nada. Con el módulo inventario_simple
# el usuario solo ve Inventario físico y Productos.
import os


def lista(var, defecto):
    return [x.strip() for x in (os.environ.get(var) or defecto).split(",") if x.strip()]


company = env["res.company"].search([("name", "=", os.environ.get("COMPANY_NAME") or "The Club House")])
assert len(company) == 1, "empresa no encontrada"
categorias = lista("INVENTARIO_CATEGORIAS", "PULPERIA,REFRESCOS")
excluir = lista("INVENTARIO_EXCLUIR", "FRESCO LECHE")

warehouse = env["stock.warehouse"].search([("company_id", "=", company.id)], limit=1)
if warehouse:
    warehouse.name = company.name

productos = env["product.template"].search([
    ("available_in_pos", "=", True),
    ("company_id", "in", [company.id, False]),
    ("pos_categ_ids.name", "in", categorias),
    ("name", "not in", excluir),
])
productos.filtered(lambda p: not p.is_storable).write({"is_storable": True})

usuario = env["res.users"].search([("login", "=", os.environ.get("INVENTARIO_USUARIO") or "clubhouse")])
if usuario:
    usuario.write({"group_ids": [(4, env.ref("stock.group_stock_user").id)]})
env.ref("base.user_admin").write({"group_ids": [(4, env.ref("stock.group_stock_manager").id)]})

# Cada producto con conteo tiene su línea en Inventario físico, aunque esté en cero
# (Odoo borra las líneas en cero que no tienen a nadie asignado para contar).
if warehouse:
    Quant = env["stock.quant"].with_context(inventory_mode=True)
    for variante in productos.product_variant_ids:
        if not Quant.search_count([("product_id", "=", variante.id), ("location_id", "=", warehouse.lot_stock_id.id)]):
            linea = Quant.create({"product_id": variante.id, "location_id": warehouse.lot_stock_id.id})
            # create() ignora user_id; sin él la línea en cero se borra sola
            linea.write({"user_id": (usuario or env.ref("base.user_admin")).id})

env.cr.commit()
print("Almacén:", warehouse.name or "-", "| descuento:", company.point_of_sale_update_stock_quantities)
print("Con conteo (%d):" % len(productos), ", ".join(productos.mapped("name")))
print("Inventario / Usuario:", usuario.login or "- (no existe)",
      "| Administrador:", env.ref("base.user_admin").login)
