# Abre la caja de dinero conectada a una impresora de recibos (orden ESC/POS "ESC p").
# Escucha solo en esta PC (127.0.0.1) y atiende unicamente a los sitios de "origenes".
param(
    [switch]$Configurar,
    [switch]$Probar,
    [switch]$Chrome,
    [switch]$InstalarInicio,
    [switch]$QuitarInicio
)
$ErrorActionPreference = "Stop"

# Debe coincidir con URL_CAJA_LOCAL de addons/custom/pos_caja_local.
$PUERTO = 8787
$ARCHIVO_CONFIG = Join-Path $PSScriptRoot "config.json"
$ARCHIVO_LOG = Join-Path $PSScriptRoot "caja-local.log"
$ACCESO_INICIO = Join-Path ([Environment]::GetFolderPath("Startup")) "Caja local.lnk"

Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;

public static class ImpresoraRaw {
    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    public class DOC_INFO_1 {
        public string pDocName;
        public string pOutputFile;
        public string pDatatype;
    }
    [DllImport("winspool.drv", CharSet = CharSet.Unicode, SetLastError = true)]
    static extern bool OpenPrinter(string name, out IntPtr handle, IntPtr defaults);
    [DllImport("winspool.drv", SetLastError = true)]
    static extern bool ClosePrinter(IntPtr handle);
    [DllImport("winspool.drv", CharSet = CharSet.Unicode, SetLastError = true)]
    static extern int StartDocPrinter(IntPtr handle, int level, [In] DOC_INFO_1 info);
    [DllImport("winspool.drv", SetLastError = true)]
    static extern bool EndDocPrinter(IntPtr handle);
    [DllImport("winspool.drv", SetLastError = true)]
    static extern bool StartPagePrinter(IntPtr handle);
    [DllImport("winspool.drv", SetLastError = true)]
    static extern bool EndPagePrinter(IntPtr handle);
    [DllImport("winspool.drv", SetLastError = true)]
    static extern bool WritePrinter(IntPtr handle, byte[] data, int size, out int written);

    public static void Enviar(string impresora, byte[] datos) {
        IntPtr h;
        if (!OpenPrinter(impresora, out h, IntPtr.Zero))
            throw new System.ComponentModel.Win32Exception();
        try {
            DOC_INFO_1 doc = new DOC_INFO_1();
            doc.pDocName = "Abrir caja";
            doc.pDatatype = "RAW";
            if (StartDocPrinter(h, 1, doc) == 0)
                throw new System.ComponentModel.Win32Exception();
            try {
                int escritos;
                if (!StartPagePrinter(h) || !WritePrinter(h, datos, datos.Length, out escritos))
                    throw new System.ComponentModel.Win32Exception();
                EndPagePrinter(h);
            } finally {
                EndDocPrinter(h);
            }
        } finally {
            ClosePrinter(h);
        }
    }
}
"@

function Leer-Config {
    if (Test-Path $ARCHIVO_CONFIG) {
        return Get-Content $ARCHIVO_CONFIG -Raw -Encoding UTF8 | ConvertFrom-Json
    }
    return [pscustomobject]@{
        impresora = ""
        pin       = 2
        odoo_url  = "https://pos.loshinchassportbar.com/pos/ui?config_id=1"
        origenes  = @("https://pos.loshinchassportbar.com", "http://127.0.0.1:8069", "http://localhost:8069")
    }
}

function Guardar-Config($config) {
    [IO.File]::WriteAllText($ARCHIVO_CONFIG, ($config | ConvertTo-Json), (New-Object Text.UTF8Encoding($false)))
}

function Abrir-Caja($config) {
    if (-not $config.impresora) { throw "Falta elegir la impresora: ejecute 1-configurar.bat" }
    # ESC p m t1 t2: m 0 = pin 2, m 1 = pin 5; pulso de 50 ms y pausa de 500 ms.
    $pin = if ([int]$config.pin -eq 5) { [byte]1 } else { [byte]0 }
    [ImpresoraRaw]::Enviar($config.impresora, [byte[]](0x1B, 0x70, $pin, 25, 250))
}

function Escribir-Log($texto) {
    Add-Content -Path $ARCHIVO_LOG -Encoding UTF8 -Value ("{0:yyyy-MM-dd HH:mm:ss} {1}" -f (Get-Date), $texto)
}

function Responder($stream, $estado, $cuerpo, $origen) {
    $encabezados = "HTTP/1.1 $estado`r`nContent-Type: application/json`r`nConnection: close`r`nCache-Control: no-store`r`n"
    if ($origen) {
        $encabezados += "Access-Control-Allow-Origin: $origen`r`nVary: Origin`r`nAccess-Control-Allow-Methods: POST, OPTIONS`r`n"
        $encabezados += "Access-Control-Allow-Private-Network: true`r`nAccess-Control-Allow-Local-Network: true`r`n"
    }
    $datosCuerpo = [Text.Encoding]::UTF8.GetBytes($cuerpo)
    $datosEncabezados = [Text.Encoding]::ASCII.GetBytes($encabezados + "Content-Length: $($datosCuerpo.Length)`r`n`r`n")
    $datos = [byte[]]($datosEncabezados + $datosCuerpo)
    $stream.Write($datos, 0, $datos.Length)
}

function Atender($cliente) {
    $stream = $cliente.GetStream()
    $stream.ReadTimeout = 2000
    $lector = New-Object IO.StreamReader($stream, [Text.Encoding]::ASCII)
    $pedido = $lector.ReadLine()
    $origen = $null
    while ($true) {
        $linea = $lector.ReadLine()
        if (-not $linea) { break }
        if ($linea -match '^Origin:\s*(.+)$') { $origen = $Matches[1].Trim() }
    }
    $metodo, $ruta = $pedido -split ' '

    # Se relee en cada pedido para aplicar cambios sin reiniciar el programa.
    $config = Leer-Config
    if ($origen -notin $config.origenes) {
        Escribir-Log "RECHAZADO $metodo $ruta origen=$origen"
        Responder $stream "403 Forbidden" '{"ok":false,"error":"Sitio no autorizado"}' $null
        return
    }
    if ($metodo -eq "OPTIONS") {
        Responder $stream "204 No Content" "" $origen
    } elseif ($metodo -eq "POST" -and $ruta -eq "/abrir") {
        try {
            Abrir-Caja $config
            Escribir-Log "ABRIR impresora=$($config.impresora) pin=$($config.pin) origen=$origen"
            Responder $stream "200 OK" '{"ok":true}' $origen
        } catch {
            Escribir-Log "ERROR $($_.Exception.Message)"
            $cuerpo = @{ ok = $false; error = $_.Exception.Message } | ConvertTo-Json -Compress
            Responder $stream "200 OK" $cuerpo $origen
        }
    } else {
        Responder $stream "404 Not Found" '{"ok":false,"error":"Ruta desconocida"}' $origen
    }
}

function Iniciar-Servidor {
    $servidor = New-Object Net.Sockets.TcpListener([Net.IPAddress]::Loopback, $PUERTO)
    try {
        $servidor.Start()
    } catch {
        Write-Host "El puerto $PUERTO ya esta en uso: el programa probablemente ya esta abierto."
        return
    }
    Write-Host "Caja local escuchando en 127.0.0.1:$PUERTO. Deje esta ventana abierta."
    while ($true) {
        $cliente = $servidor.AcceptTcpClient()
        try {
            Atender $cliente
        } catch {
            Escribir-Log "ERROR $($_.Exception.Message)"
        } finally {
            $cliente.Close()
        }
    }
}

function Probar-Caja($config) {
    Write-Host "Enviando la orden a '$($config.impresora)' por el pin $($config.pin)..."
    Abrir-Caja $config
    return (Read-Host "Se abrio la caja? (s/n)") -eq "s"
}

function Configurar-Caja {
    $config = Leer-Config
    $impresoras = @(Get-Printer | Select-Object -ExpandProperty Name)
    for ($i = 0; $i -lt $impresoras.Count; $i++) {
        Write-Host ("{0,3}. {1}" -f ($i + 1), $impresoras[$i])
    }
    $config.impresora = $impresoras[[int](Read-Host "Numero de la impresora de recibos") - 1]
    Guardar-Config $config

    foreach ($pin in 2, 5) {
        $config.pin = $pin
        if (Probar-Caja $config) {
            Guardar-Config $config
            Write-Host "Listo: la caja abre por el pin $pin. Configuracion guardada."
            return
        }
    }
    Write-Host "La caja no abrio con ninguno de los dos pines. Revise cable, driver y que la impresora este encendida."
}

function Abrir-Chrome($config) {
    $rutas = @(
        "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
        "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
        "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe"
    )
    $exe = $rutas | Where-Object { Test-Path $_ } | Select-Object -First 1
    if (-not $exe) { throw "No se encontro Google Chrome." }
    # Perfil propio: la opcion de imprimir sin dialogo no aplica si Chrome ya esta abierto.
    $perfil = "$env:LOCALAPPDATA\CajaLocalChrome"
    Start-Process $exe -ArgumentList "--kiosk-printing", "--no-first-run", "--user-data-dir=`"$perfil`"", "`"$($config.odoo_url)`""
}

function Instalar-Inicio {
    $shell = New-Object -ComObject WScript.Shell
    $acceso = $shell.CreateShortcut($ACCESO_INICIO)
    $acceso.TargetPath = "powershell.exe"
    $acceso.Arguments = "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$PSCommandPath`""
    $acceso.WorkingDirectory = $PSScriptRoot
    $acceso.Save()
    Write-Host "Listo: el programa arrancara al iniciar sesion en Windows."
}

if ($Configurar) { Configurar-Caja }
elseif ($Probar) { [void](Probar-Caja (Leer-Config)) }
elseif ($Chrome) { Abrir-Chrome (Leer-Config) }
elseif ($InstalarInicio) { Instalar-Inicio }
elseif ($QuitarInicio) { Remove-Item $ACCESO_INICIO -ErrorAction SilentlyContinue; Write-Host "Quitado del inicio de Windows." }
else { Iniciar-Servidor }
