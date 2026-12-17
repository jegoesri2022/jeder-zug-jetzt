#Requires -RunAsAdministrator
<#
.SYNOPSIS
  Bereitet EINE Maschine für ArcGIS-DSC vor. Auf allen drei Maschinen
  (Portal, Server, Data Store) und auf der Steuermaschine ausführen.
.DESCRIPTION
  - aktiviert PowerShell-Remoting (WinRM)
  - installiert das Modul "ArcGIS" aus der PowerShell Gallery
  - installiert IIS-Grundlagen NICHT selbst: das übernimmt das Modul beim Web Adaptor
.PARAMETER ModuleVersion
  Standard 5.1.2: letztes 5.1.x-Release; die Unterstützung für ArcGIS Enterprise 12.1
  kam mit 5.1.0 (Esri-Releases, Stand der Abfrage 16.12.2026). 5.2.0 zielt auf 12.2.
#>
[CmdletBinding()]
param(
    [string]$ModuleVersion = '5.1.2'
)
$ErrorActionPreference = 'Stop'

Write-Host '== WinRM / PSRemoting =='
Enable-PSRemoting -Force -SkipNetworkProfileCheck

Write-Host '== NuGet / PSGallery =='
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
Install-PackageProvider -Name NuGet -MinimumVersion 2.8.5.201 -Force | Out-Null

Write-Host '== Modul ArcGIS =='
$p = @{ Name = 'ArcGIS'; Force = $true; AllowClobber = $true; Scope = 'AllUsers' }
if ($ModuleVersion) { $p.RequiredVersion = $ModuleVersion }
Install-Module @p

$m = Get-Module -ListAvailable -Name ArcGIS | Sort-Object Version -Descending | Select-Object -First 1
Write-Host "Installiert: ArcGIS $($m.Version)"
Write-Host "Cmdlet vorhanden: $([bool](Get-Command Invoke-ArcGISConfiguration -ErrorAction SilentlyContinue))"
