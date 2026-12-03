# Descarga a esta computadora una copia de los datos del Punto de venta (VPS).
#
#   1. Le pide al VPS un respaldo nuevo (base de datos + archivos). Tarda segundos y
#      no interrumpe la caja.
#   2. Lo descarga a la carpeta de respaldos de esta computadora.
#   3. Guarda las últimas $Guardar copias y borra las más viejas.
#   4. Anota en registro.txt si salió bien o falló.
#
# Uso manual:
#   powershell -ExecutionPolicy Bypass -File descargar-respaldo.ps1
#   powershell -ExecutionPolicy Bypass -File descargar-respaldo.ps1 -SinRespaldoNuevo   (baja el último que ya existe)
#
# Requisitos: OpenSSH de Windows y el alias "pos" en ~/.ssh/config (llave sin contraseña).
param(
    [string]$Servidor = "pos",
    [string]$Proyecto = "/opt/odoo-restaurant",
    [string]$Destino = (Join-Path ([Environment]::GetFolderPath("MyDocuments")) "Respaldos The Club House"),
    [int]$Guardar = 60,
    [switch]$SinRespaldoNuevo
)

$ErrorActionPreference = "Stop"
New-Item -ItemType Directory -Force -Path $Destino | Out-Null
$registro = Join-Path $Destino "registro.txt"

function Anotar([string]$texto) {
    $linea = "{0}  {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $texto
    Add-Content -Path $registro -Value $linea -Encoding UTF8
    Write-Output $linea
}

function Remoto([string]$comando) {
    # Los mensajes del servidor se pasan a la salida normal ("2>&1" del lado remoto): en
    # PowerShell 5.1 cualquier línea en stderr se toma como error y corta la conexión a medias.
    # Solo se considera falla si el comando termina con error.
    $salida = & ssh -o BatchMode=yes -o ConnectTimeout=20 $Servidor "{ $comando ; } 2>&1"
    if ($LASTEXITCODE -ne 0) { throw "Falló en el servidor: $comando`n$salida" }
    return $salida
}

$temporal = "/tmp/copia-local-$PID"
try {
    if (-not $SinRespaldoNuevo) {
        Remoto "cd $Proyecto && sudo ./scripts/backup.sh >/dev/null" | Out-Null
    }
    $dump = (Remoto "sudo ls -t $Proyecto/backups/odoo_pos_*.dump | head -1" | Select-Object -Last 1).ToString().Trim()
    if (-not $dump) { throw "No hay respaldos en el servidor." }
    $base = [IO.Path]::GetFileNameWithoutExtension($dump)          # odoo_pos_AAAAMMDD_HHMMSS
    $archivos = "$base.dump", "${base}_filestore.tgz"

    if (Test-Path (Join-Path $Destino $archivos[0])) {
        Anotar "Ya estaba descargado: $base"
        return
    }

    # El servidor guarda los respaldos solo para root: se copian a una carpeta temporal del usuario
    Remoto ("mkdir -m 700 -p $temporal && cd $Proyecto/backups && " +
            "sudo install -m 600 -o `$(id -un) $($archivos -join ' ') $temporal/") | Out-Null
    foreach ($archivo in $archivos) {
        & scp -q -o BatchMode=yes "${Servidor}:$temporal/$archivo" (Join-Path $Destino $archivo)
        if ($LASTEXITCODE -ne 0) { throw "No se pudo descargar $archivo" }
    }

    $tamanos = $archivos | ForEach-Object { "{0:N1} MB" -f ((Get-Item (Join-Path $Destino $_)).Length / 1MB) }
    if ((Get-Item (Join-Path $Destino $archivos[0])).Length -lt 100KB) { throw "El respaldo descargado es demasiado pequeño." }
    Anotar ("Copia descargada: $base  (base de datos {0}, archivos {1})" -f $tamanos[0], $tamanos[1])

    # Guardar solo las últimas copias
    $viejos = Get-ChildItem -Path $Destino -Filter "odoo_pos_*.dump" | Sort-Object Name -Descending | Select-Object -Skip $Guardar
    foreach ($viejo in $viejos) {
        $nombre = [IO.Path]::GetFileNameWithoutExtension($viejo.Name)
        Remove-Item -Force $viejo.FullName, (Join-Path $Destino "${nombre}_filestore.tgz") -ErrorAction SilentlyContinue
        Anotar "Borrada copia vieja: $nombre"
    }
}
catch {
    Anotar "ERROR: $($_.Exception.Message)"
    exit 1
}
finally {
    & ssh -o BatchMode=yes -o ConnectTimeout=20 $Servidor "rm -rf $temporal" 2>$null | Out-Null
}
