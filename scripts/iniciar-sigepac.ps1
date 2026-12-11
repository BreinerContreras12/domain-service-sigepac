<#
  SIGEPAC - arranque local de todo el sistema con un solo comando.

  Abre tres ventanas de PowerShell:
    1. AuthCore        (puerto 8081)  login y usuarios     -> base MySQL authcore_db
    2. Domain Service  (puerto 8082)  negocios, deudas...  -> base MySQL sigepac_db
    3. Frontend        (puerto 5173)  interfaz web
  y abre el navegador cuando los servicios responden.

  Los datos quedan guardados en MySQL: no se pierden al cerrar y volver a abrir.
  Las bases se crean solas la primera vez (createDatabaseIfNotExist) y las tablas
  las crea Hibernate (ddl-auto: update), sin modificar el codigo del backend.

  Uso (desde la carpeta domain-service-sigepac):
    powershell -ExecutionPolicy Bypass -File scripts\iniciar-sigepac.ps1

  Si su MySQL usa otro usuario o clave:
    powershell -ExecutionPolicy Bypass -File scripts\iniciar-sigepac.ps1 -MySqlUsuario root -MySqlClave MiClave
#>
param(
    [string]$MySqlUsuario = "root",
    [string]$MySqlClave = "admin",
    [string]$RutaAuthCore = "$HOME\Desktop\authcore"
)

$ErrorActionPreference = "Stop"
$RutaDomain   = Split-Path -Parent $PSScriptRoot
$RutaFrontend = Join-Path $RutaDomain "frontend"

# Misma clave JWT para los dos backends: AuthCore firma el token y el Domain Service lo valida.
# El Domain Service la recibe en Base64 para que los bytes sean exactamente los mismos.
$ClaveJwt       = "sigepac-clave-compartida-desarrollo-local-grupo4-2026-xyz"
$ClaveJwtBase64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($ClaveJwt))

$UrlAuthCore = "jdbc:mysql://localhost:3306/authcore_db?useSSL=false&serverTimezone=UTC&allowPublicKeyRetrieval=true&createDatabaseIfNotExist=true"
$UrlDomain   = "jdbc:mysql://localhost:3306/sigepac_db?useSSL=false&serverTimezone=America/Bogota&allowPublicKeyRetrieval=true&createDatabaseIfNotExist=true"

function Puerto-Abierto([int]$puerto) {
    $cliente = New-Object System.Net.Sockets.TcpClient
    try {
        $intento = $cliente.BeginConnect("127.0.0.1", $puerto, $null, $null)
        return ($intento.AsyncWaitHandle.WaitOne(500) -and $cliente.Connected)
    } catch { return $false } finally { $cliente.Close() }
}

# Abre una ventana nueva de PowerShell que ejecuta $comandos dentro de $ruta.
# Se usa -EncodedCommand para evitar problemas con comillas, espacios y caracteres como & en las URL.
function Abrir-Ventana([string]$titulo, [string]$ruta, [string]$comandos) {
    $script = "`$Host.UI.RawUI.WindowTitle = '$titulo'; Set-Location -LiteralPath '$ruta'; $comandos"
    $codificado = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($script))
    Start-Process powershell -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-EncodedCommand", $codificado | Out-Null
}

Write-Host ""
Write-Host "=== SIGEPAC: arranque local ===" -ForegroundColor Cyan

# --- Verificaciones previas -------------------------------------------------
if (-not (Puerto-Abierto 3306)) {
    Write-Host "MySQL no responde en el puerto 3306. Inicielo primero (servicio MySQL80 en 'Servicios' de Windows)." -ForegroundColor Red
    exit 1
}
if (-not (Test-Path (Join-Path $RutaAuthCore "gradlew.bat"))) {
    Write-Host "No se encontro AuthCore en '$RutaAuthCore'. Use -RutaAuthCore 'C:\ruta\a\authcore'." -ForegroundColor Red
    exit 1
}
foreach ($p in 8081, 8082, 5173) {
    if (Puerto-Abierto $p) {
        Write-Host "El puerto $p ya esta en uso: probablemente SIGEPAC ya esta corriendo. Cierre esas ventanas antes de volver a iniciar." -ForegroundColor Yellow
        exit 1
    }
}

# --- 1. AuthCore -------------------------------------------------------------
Abrir-Ventana "SIGEPAC - AuthCore (8081)" $RutaAuthCore (
    "`$env:JWT_SECRET='$ClaveJwt'; " +
    "`$env:SPRING_DATASOURCE_URL='$UrlAuthCore'; " +
    "`$env:SPRING_DATASOURCE_USERNAME='$MySqlUsuario'; " +
    "`$env:SPRING_DATASOURCE_PASSWORD='$MySqlClave'; " +
    ".\gradlew.bat bootRun")
Write-Host "[1/3] AuthCore iniciando...           (ventana 'SIGEPAC - AuthCore')"

# --- 2. Domain Service -------------------------------------------------------
Abrir-Ventana "SIGEPAC - Domain Service (8082)" $RutaDomain (
    "Remove-Item Env:SPRING_PROFILES_ACTIVE -ErrorAction SilentlyContinue; " +
    "`$env:JWT_SECRET_BASE64='$ClaveJwtBase64'; " +
    "`$env:SPRING_DATASOURCE_URL='$UrlDomain'; " +
    "`$env:SPRING_DATASOURCE_USERNAME='$MySqlUsuario'; " +
    "`$env:SPRING_DATASOURCE_PASSWORD='$MySqlClave'; " +
    ".\mvnw.cmd spring-boot:run")
Write-Host "[2/3] Domain Service iniciando...     (ventana 'SIGEPAC - Domain Service')"

# --- 3. Frontend -------------------------------------------------------------
Abrir-Ventana "SIGEPAC - Frontend (5173)" $RutaFrontend (
    "if (-not (Test-Path node_modules)) { npm install }; npm run dev")
Write-Host "[3/3] Frontend iniciando...           (ventana 'SIGEPAC - Frontend')"

# --- Esperar y abrir el navegador -------------------------------------------
Write-Host ""
Write-Host "Esperando a que los servicios respondan (puede tardar 1-2 minutos)..." -ForegroundColor Cyan
$limite = (Get-Date).AddMinutes(4)
$listos = @{ 8081 = $false; 8082 = $false; 5173 = $false }
$nombres = @{ 8081 = "AuthCore"; 8082 = "Domain Service"; 5173 = "Frontend" }
while ((Get-Date) -lt $limite -and ($listos.Values -contains $false)) {
    foreach ($p in @($listos.Keys)) {
        if (-not $listos[$p] -and (Puerto-Abierto $p)) {
            $listos[$p] = $true
            Write-Host ("  OK  {0} (puerto {1})" -f $nombres[$p], $p) -ForegroundColor Green
        }
    }
    Start-Sleep -Seconds 2
}

if ($listos.Values -contains $false) {
    $faltan = ($listos.Keys | Where-Object { -not $listos[$_] } | ForEach-Object { $nombres[$_] }) -join ", "
    Write-Host "No respondio a tiempo: $faltan. Revise el error en su ventana." -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "SIGEPAC esta listo: http://localhost:5173   (usuario: admin / clave: admin123)" -ForegroundColor Green
Start-Process "http://localhost:5173"
