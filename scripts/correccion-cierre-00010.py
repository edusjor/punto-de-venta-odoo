# Corrección del cierre The Club House/00010 (2 de diciembre de 2026).
#
# La caja abrió con ₡30.000 de fondo pero se registró ₡0. Al cerrar se contaron ₡40.180 y
# se dejaron los mismos ₡30.000 de fondo. Esto lo deja como si se hubiera hecho bien:
#   * apertura ₡30.000 (antes ₡0);
#   * diferencia de efectivo (ganancia) ₡4.880 (antes ₡34.880): asiento y línea de caja;
#   * "Retiro de ventas" de ₡10.180 (lo contado menos el fondo), con fecha del cierre;
#   * queda ₡30.000 de fondo: la siguiente apertura sugiere ₡30.000.
# Tarjeta y SINPE no se tocan. Antes de cambiar algo, revisa que todo esté como estaba;
# si algo no coincide, se detiene sin cambiar nada.
#
# Uso (después de un respaldo):
#   odoo shell -c /tmp/odoo.conf -d odoo_pos --no-http --http-port 8079 < correccion-cierre-00010.py

from odoo import fields

FONDO = 30000.0
CONTADO = 40180.0

sesion = env["pos.session"].search([("name", "=", "The Club House/00010")])
assert len(sesion) == 1 and sesion.state == "closed", "No se encontró el cierre 00010 cerrado"
assert sesion.cash_register_balance_start == 0.0, "La apertura ya no es 0: ¿ya se corrigió?"
assert sesion.cash_register_balance_end_real == CONTADO, "Lo contado no es 40.180"
assert not sesion.retiro_cierre_id, "Ya tiene un retiro de ventas"

ventas_efectivo = sum(sesion.order_ids.payment_ids.filtered(
    lambda p: p.payment_method_id.is_cash_count).mapped("amount"))
assert ventas_efectivo == 5300.0, f"Ventas en efectivo inesperadas: {ventas_efectivo}"

diferencia = sesion.statement_line_ids.filtered(lambda l: l.amount == 34880.0)
assert len(diferencia) == 1, "No se encontró la diferencia de ₡34.880"
asiento = diferencia.move_id
caja = asiento.line_ids.filtered(lambda l: l.account_id == sesion.cash_journal_id.default_account_id)
ganancia = asiento.line_ids - caja
assert len(caja) == 1 and len(ganancia) == 1 and caja.debit == 34880.0 and ganancia.credit == 34880.0, \
    "El asiento de la diferencia no es el esperado"

nueva_diferencia = CONTADO - (FONDO + ventas_efectivo)          # 4.880
retiro = CONTADO - FONDO                                        # 10.180

# 1) Diferencia de efectivo: 34.880 -> 4.880 (mismo asiento, mismo número)
asiento.button_draft()
asiento.write({"line_ids": [
    (1, caja.id, {"balance": nueva_diferencia, "amount_currency": nueva_diferencia}),
    (1, ganancia.id, {"balance": -nueva_diferencia, "amount_currency": -nueva_diferencia}),
]})
asiento.action_post()
assert diferencia.amount == nueva_diferencia, f"La línea de caja quedó en {diferencia.amount}"

# 2) Retiro de ventas, como lo registra ahora el cierre
linea_retiro = env["account.bank.statement.line"].with_context(no_retrieve_partner=True).create({
    "pos_session_id": sesion.id,
    "journal_id": sesion.cash_journal_id.id,
    "amount": -retiro,
    "date": sesion.stop_at.date() if sesion.stop_at else fields.Date.today(),
    "payment_ref": f"{sesion.name}-Retiro de ventas",
})

# 3) Apertura, movimientos, fondo que queda
sesion.write({
    "cash_real_transaction": -retiro,
    "cash_register_balance_start": FONDO,
    "cash_register_balance_end_real": FONDO,
    "fondo_cierre": FONDO,
    "fondo_cierre_indicado": True,
    "retiro_cierre_id": linea_retiro.id,
})
sesion.message_post(body=(
    "Corrección (3/12/2026): la caja abrió con ₡30.000 de fondo (se había registrado ₡0). "
    "Contado ₡40.180; diferencia de efectivo ₡4.880 (antes ₡34.880); "
    "retiro de ventas ₡10.180; quedan ₡30.000 de fondo para la siguiente apertura."))

# 4) La apertura pendiente sugiere el fondo que quedó
pendiente = env["pos.session"].search([
    ("config_id", "=", sesion.config_id.id), ("state", "=", "opening_control")])
pendiente.write({"cash_register_balance_start": FONDO})

env.cr.commit()

datos = env["pos.session"].datos_cierre_pos(sesion.id)
ef = [p for p in datos["payments"] if p.get("cash")][0]
c = datos["cierre"]
print("CORREGIDO", sesion.name)
print("  apertura", sesion.cash_register_balance_start, "| calculado", ef["final_count"],
      "| contado", ef["money_counted"], "| diferencia", ef["money_difference"])
print("  retiro", c["retiro"], "| queda de fondo", c["fondo_queda"])
print("  apertura pendiente", pendiente.mapped("cash_register_balance_start"))
