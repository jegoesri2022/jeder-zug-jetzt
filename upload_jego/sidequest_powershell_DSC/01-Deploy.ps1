#Requires -RunAsAdministrator
<#
.SYNOPSIS
  Rollt ein klassisches 3-Maschinen-ArcGIS-Enterprise aus (Esri-Vorlage "ThreeMachine.json"):
    Maschine 1: ArcGIS Data Store (relational)
    Maschine 2: Portal for ArcGIS + Web Adaptor (IIS)
    Maschine 3: ArcGIS Server (Hosting) + Web Adaptor (IIS)
.DESCRIPTION
  Läuft auf einer Steuermaschine (oder einer der drei) mit Modul ArcGIS und WinRM-Zugriff
  auf alle Knoten. Die Vorlage enthält KEINE Geheimnisse; Passwörter werden hier abgefragt,
  in eine temporäre Datei geschrieben und danach gelöscht.
  Installer/Lizenzdateien müssen von ALLEN Knoten erreichbar sein (z. B. UNC-Pfad).
.EXAMPLE
  .\01-Deploy.ps1 -DataStoreHost ds01 -PortalHost portal01 -ServerHost gis01 `
    -AdminEmail admin@example.org -PortalUserTypeId creatorUT `
    -ServerInstaller \\fs\arcgis\Server.exe -PortalInstaller \\fs\arcgis\Portal.exe `
    -DataStoreInstaller \\fs\arcgis\DataStore.exe -WebAdaptorInstaller \\fs\arcgis\WebAdaptorIIS.exe `
    -ServerLicense \\fs\arcgis\server.prvc -PortalLicense \\fs\arcgis\portal.json `
    -ServiceUser svc_arcgis -WhatIfOnly
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$DataStoreHost,
    [Parameter(Mandatory)][string]$PortalHost,
    [Parameter(Mandatory)][string]$ServerHost,
    [ValidateSet('12.1')][string]$EnterpriseVersion = '12.1',   # Schema-Format: "12.1", nicht "12.1.0"
    [Parameter(Mandatory)][string]$AdminEmail,
    [Parameter(Mandatory)][string]$PortalUserTypeId,
    [Parameter(Mandatory)][string]$ServerInstaller,
    [Parameter(Mandatory)][string]$PortalInstaller,
    [Parameter(Mandatory)][string]$DataStoreInstaller,
    [Parameter(Mandatory)][string]$WebAdaptorInstaller,
    [Parameter(Mandatory)][string]$ServerLicense,
    [Parameter(Mandatory)][string]$PortalLicense,
    [Parameter(Mandatory)][string]$ServiceUser,
    [ValidateSet('Install', 'InstallLicense', 'InstallLicenseConfigure')]
    [string]$Mode = 'InstallLicenseConfigure',
    [string]$Template = (Join-Path $PSScriptRoot 'config\ThreeMachine.template.json'),
    [switch]$WhatIfOnly   # erzeugt/prüft die Konfiguration, ruft aber Invoke-ArcGISConfiguration nicht auf
)
$ErrorActionPreference = 'Stop'

function ConvertTo-Plain([securestring]$s) {
    [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s))
}
function Read-Secret([string]$prompt) { ConvertTo-Plain (Read-Host -AsSecureString $prompt) }

# --- Vorprüfungen -----------------------------------------------------------
Import-Module ArcGIS -ErrorAction Stop
$mod = Get-Module ArcGIS
if ($mod.Version -lt [version]'5.1.0') { throw "ArcGIS-Modul $($mod.Version) unterstützt Enterprise 12.1 nicht (ab 5.1.0). 00-Vorbereitung.ps1 ausführen." }
Write-Host "ArcGIS-Modul $($mod.Version), Ziel: Enterprise $EnterpriseVersion"
$cmd = Get-Command Invoke-ArcGISConfiguration -ErrorAction Stop
foreach ($pn in 'ConfigurationParametersFile', 'Mode') {
    if (-not $cmd.Parameters.ContainsKey($pn)) {
        throw "Invoke-ArcGISConfiguration kennt den Parameter '$pn' nicht (Modulversion $($cmd.Version)). Doku des installierten Moduls prüfen."
    }
}
foreach ($n in $DataStoreHost, $PortalHost, $ServerHost) {
    if (-not (Test-WSMan -ComputerName $n -ErrorAction SilentlyContinue)) { throw "WinRM zu '$n' nicht erreichbar (00-Vorbereitung.ps1 gelaufen? Firewall?)" }
}
foreach ($f in $ServerInstaller, $PortalInstaller, $DataStoreInstaller, $WebAdaptorInstaller, $ServerLicense, $PortalLicense) {
    if (-not (Test-Path $f)) { throw "Datei nicht gefunden: $f" }
}

# --- Geheimnisse abfragen ---------------------------------------------------
$secrets = @{
    '__SERVICE_PASSWORD__'     = Read-Secret "Passwort Dienstkonto $ServiceUser"
    '__SITEADMIN_PASSWORD__'   = Read-Secret 'Passwort ArcGIS-Server-Siteadmin (min. 8 Zeichen)'
    '__PORTALADMIN_PASSWORD__' = Read-Secret 'Passwort Portal-Administrator (min. 8 Zeichen)'
    '__SECURITY_ANSWER__'      = Read-Secret 'Antwort auf Sicherheitsfrage (Portal)'
}

$values = @{
    '__DATASTORE_HOST__' = $DataStoreHost;  '__PORTAL_HOST__' = $PortalHost; '__SERVER_HOST__' = $ServerHost
    '__ENTERPRISE_VERSION__' = $EnterpriseVersion; '__SERVICE_USER__' = $ServiceUser
    '__ADMIN_EMAIL__' = $AdminEmail; '__PORTAL_USERTYPE_ID__' = $PortalUserTypeId
    '__SERVER_INSTALLER__' = $ServerInstaller; '__PORTAL_INSTALLER__' = $PortalInstaller
    '__DATASTORE_INSTALLER__' = $DataStoreInstaller; '__WEBADAPTOR_INSTALLER__' = $WebAdaptorInstaller
    '__SERVER_LICENSE__' = $ServerLicense; '__PORTAL_LICENSE__' = $PortalLicense
} + $secrets

# JSON-sicher einsetzen (Backslashes/Anführungszeichen escapen)
$json = Get-Content -Raw -Path $Template
foreach ($k in $values.Keys) {
    $escaped = ($values[$k] -replace '\\', '\\' -replace '"', '\"')
    $json = $json.Replace($k, $escaped)
}
if ($json -match '__[A-Z_]+__') { throw "Unersetzte Platzhalter in der Konfiguration: $($Matches[0])" }
$null = $json | ConvertFrom-Json   # Syntaxprüfung

# --- Ausführen --------------------------------------------------------------
$tmp = Join-Path $env:TEMP ("arcgis-3m-{0}.json" -f ([guid]::NewGuid().ToString('N')))
try {
    Set-Content -Path $tmp -Value $json -Encoding UTF8
    # Zugriff nur für den aktuellen Benutzer
    icacls $tmp /inheritance:r /grant:r "$($env:USERNAME):(R,W,D)" | Out-Null

    if ($WhatIfOnly) { Write-Host "Konfiguration ist syntaktisch gültig und vollständig. Kein Aufruf (WhatIfOnly)."; return }

    Write-Host "Starte Invoke-ArcGISConfiguration -Mode $Mode ..."
    Invoke-ArcGISConfiguration -ConfigurationParametersFile $tmp -Mode $Mode
}
finally {
    if (Test-Path $tmp) { Remove-Item $tmp -Force }
}
