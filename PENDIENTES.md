# Pendientes

Lista de lo que falta hacer en el sistema de The Club House (VPS pos.loshinchassportbar.com).
**Regla:** no se toca el VPS mientras el local está atendiendo; los cambios se hacen de noche,
después del cierre, y siempre con un respaldo antes.

## Para hacer después del cierre

- [ ] **Respaldo fuera del servidor (Backblaze B2, gratis).** Hoy los respaldos diarios (3:00 a.m.)
      quedan en el mismo VPS: si el VPS se daña, se pierden con él. Falta: crear la cuenta de B2,
      copiar los respaldos allá automáticamente (cifrados) y probar una restauración.
- [x] **Copia diaria a la computadora de la oficina:** hecha el 2 de diciembre. De lunes a viernes
      a las 11:00 a.m. y a las 5:00 p.m. (ver `herramientas/copia-local/LEEME.md`).
- [ ] **Anulaciones de prueba:** hay 29 registros de productos quitados o pedidos cancelados de las
      pruebas anteriores al 2 de diciembre (ya sin orden). Decidir si se borran para que el reporte
      de anulaciones arranque desde cero.
- [ ] **Subir a GitHub** los cambios del 2 de diciembre (módulos nuevos y actualizados).

## Opcionales

- [ ] **Cuentas por persona dentro de una mesa:** al tocar la mesa, elegir la cuenta de cada persona
      o crear una nueva en esa misma mesa (hoy cada mesa tiene una sola cuenta).
- [ ] **Nombres de las mesas:** cambiar "Mesa 1" y "Mesa 2" por "1" y "2" para que en la lista de
      órdenes no salga "T Mesa 1" / "Mesa Mesa 1".
- [ ] **SINPE Móvil:** agregar "A nombre de" (titular) al número 7290 3280, si se quiere mostrar.

## Seguridad del servidor (pendiente desde la instalación)

- [ ] Cerrar el ingreso por contraseña al servidor (SSH), cuando la llave esté respaldada.
- [ ] Activar Livepatch.
- [ ] Revisión de seguridad inicial del servidor.

## Hecho el 2 de diciembre de 2026

- Arranque desde cero: sin órdenes ni sesiones de prueba; clientes KASSANDRA y Camila Chi.
  Respaldo de antes del borrado: `backups/ANTES_DE_EMPEZAR_DE_CERO_20261202_1314.dump` (en el VPS).
- Inventario en cero, con conteo ("Contado"), ingresos ("Llegó (+)") y Enter que guarda y sale.
- Productos nuevos con conteo de inventario por defecto.
- SINPE Móvil como método de pago, con el número 7290 3280.
- Saldo y abonos de cliente en una sola ventana, con pago por tickets.
- Recibo con el nombre y la dirección del local, sin "Odoo" y sin desglose del IVA.
- Diseño nuevo publicado.
- Sin IVA: el 13% se quitó de todos los productos y no viene por defecto en los nuevos.
- Reportes de cierre (módulo pos_reporte_cierre): en la pantalla de inicio de la caja y en ☰,
  ver e imprimir el reporte de cualquier cierre, aunque la caja esté cerrada.

## Hecho el 3 de diciembre de 2026 (madrugada, con respaldo `odoo_pos_20261203_002458`)

- Reporte de cierre más corto: sin el detalle de cuentas por cliente ni el desglose de billetes
  y monedas; quedan los totales de fiado y de abonos recibidos.
- Fondo de caja: al cerrar, "Fondo que deja en caja" (sugerido ₡30.000, se puede cambiar en
  Ajustes del Punto de venta -> Fondo de caja). Lo demás se registra como "Retiro de ventas" y la
  siguiente apertura sugiere el fondo (quien abre lo cuenta y lo confirma o corrige).
- Cierre 00010 corregido (`scripts/correccion-cierre-00010.py`): apertura ₡30.000 (estaba en ₡0),
  diferencia de efectivo ₡4.880 (antes ₡34.880), retiro de ventas ₡10.180, quedan ₡30.000.
- Nombre del cliente al revés en la tablet Android ("TOMAS" -> "SAMOT"): el nombre ya no usa el
  buscador de empresas de partner_autocomplete (pos_saldo_anterior, res_partner._get_view).
  Subido a las 8:23 a.m. con respaldo `odoo_pos_20261203_082315`. Confirmar en la tablet.
- Copia local: arreglado el error de las 5:00 p.m. (el script cortaba la conexión con un
  mensaje normal del servidor). Revisar el 3/12 que la copia de las 11:00 baje bien.

## Para revisar con el equipo

- [ ] **Cierre del 2 de diciembre (The Club House/00010):** en Tarjeta y SINPE se contó mucho más de
      lo vendido en el sistema (Tarjeta +₡40.950, SINPE +₡113.050; el efectivo ya quedó en +₡4.880
      con el fondo corregido). Probablemente se contaron ventas de todo el día, incluidas las
      hechas antes de empezar con este sistema.
