# Copia de los datos en esta computadora

`descargar-respaldo.ps1` le pide al VPS un respaldo nuevo y lo descarga a
**Documentos\Respaldos The Club House**. Guarda las últimas 60 copias (unas 6 semanas) y anota
cada intento en `registro.txt` de esa carpeta.

Cada copia son dos archivos:

- `odoo_pos_AAAAMMDD_HHMMSS.dump`: la base de datos (ventas, clientes, inventario, configuración).
- `odoo_pos_AAAAMMDD_HHMMSS_filestore.tgz`: los archivos (logos, imágenes de productos, adjuntos).

## Horario

Tarea de Windows **"Respaldo The Club House"**, de lunes a viernes a las **11:00 a.m.** y a las
**5:00 p.m.** Si la computadora estaba apagada o sin internet, la copia se hace apenas vuelva a
estar disponible. La tarea corre con la sesión de Windows iniciada.

- Ver o cambiar el horario: **Programador de tareas → Respaldo The Club House**.
- Hacer una copia ahora: clic derecho en la tarea → **Ejecutar**, o:
  `powershell -ExecutionPolicy Bypass -File descargar-respaldo.ps1`

## Requisitos

- OpenSSH de Windows (viene con Windows 10/11).
- El alias `pos` en `~/.ssh/config`, con la llave del servidor sin contraseña.

## Cuidado

Las copias tienen datos de clientes y ventas: no las ponga en carpetas compartidas ni las envíe
por correo. Para recuperar el sistema a partir de una copia se usan los mismos pasos de DEPLOY.md
con los que se cargó la base al instalar el servidor (copiar los dos archivos a `backups/` y
restaurarlos), o pedirlo a soporte.
