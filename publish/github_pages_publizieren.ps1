<#
 Veröffentlicht den Ordner "site" per GitHub-REST-API auf GitHub Pages (ohne Git).
 STATUS: UNGETESTET (nie gegen GitHub ausgeführt). Erst mit -Trocken prüfen.
 Token: NICHT in diese Datei und nicht in den Chat schreiben. Nur in der eigenen Sitzung setzen:
     $env:GITHUB_TOKEN = Read-Host "Token"      # in der eigenen PowerShell eingeben
 Empfehlung: Repo vorher im Browser anlegen (öffentlich, leer) und ein fein granulares Token nur für dieses Repo mit
 "Contents: Read and write" und "Pages: Read and write" erzeugen. Das Skript legt das Repo sonst selbst an (dafür braucht es ein
 klassisches Token mit Bereich public_repo - nicht geprüft).
 Aufruf:  .\github_pages_publizieren.ps1 -Repo jeder-zug-jetzt            (legt an bzw. nutzt vorhandenes Repo)
          .\github_pages_publizieren.ps1 -Repo jeder-zug-jetzt -Trocken   (nur Dateiliste, keine Anfrage)
#>
param([Parameter(Mandatory)][string]$Repo, [string]$Ordner = "", [switch]$Trocken)
$ErrorActionPreference = "Stop"
if (-not $Ordner) { $Ordner = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) "site" }
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$dateien = Get-ChildItem $Ordner -Recurse -File -Force
"{0} Dateien, {1:N1} MB" -f $dateien.Count, (($dateien | Measure-Object Length -Sum).Sum / 1MB)
if ($Trocken) { $dateien | ForEach-Object { $_.FullName.Substring($Ordner.Length + 1) -replace '\\', '/' }; return }
if (-not $env:GITHUB_TOKEN) { throw "Bitte zuerst `$env:GITHUB_TOKEN in dieser Sitzung setzen (nicht in Dateien speichern)." }
$h = @{ Authorization = "Bearer $env:GITHUB_TOKEN"; Accept = "application/vnd.github+json"; "X-GitHub-Api-Version" = "2022-11-28"; "User-Agent" = "site-publisher" }
$api = "https://api.github.com"
$owner = (Invoke-RestMethod "$api/user" -Headers $h).login
"Konto: $owner (öffentliches Repo '$Repo' – alles darin ist für alle sichtbar)"
if ((Read-Host "Veröffentlichen? (ja/nein)") -ne "ja") { return }
try { Invoke-RestMethod "$api/repos/$owner/$Repo" -Headers $h | Out-Null; "Repo vorhanden." }
catch { Invoke-RestMethod "$api/user/repos" -Headers $h -Method Post -ContentType "application/json" -Body (@{ name = $Repo; private = $false; description = "Jeder Zug. Jetzt. - Esri AI-Hackathon (Replay-Momentaufnahme)" } | ConvertTo-Json) | Out-Null; "Repo angelegt." }
foreach ($d in $dateien) {
  $pfad = $d.FullName.Substring($Ordner.Length + 1) -replace '\\', '/'
  $uri = "$api/repos/$owner/$Repo/contents/$pfad"
  $body = @{ message = "Add $pfad"; content = [Convert]::ToBase64String([IO.File]::ReadAllBytes($d.FullName)) }
  try { $alt = Invoke-RestMethod $uri -Headers $h; $body.sha = $alt.sha } catch {}
  Invoke-RestMethod $uri -Headers $h -Method Put -ContentType "application/json" -Body ($body | ConvertTo-Json) | Out-Null
  "hochgeladen: $pfad"
}
try { Invoke-RestMethod "$api/repos/$owner/$Repo/pages" -Headers $h -Method Post -ContentType "application/json" -Body (@{ source = @{ branch = "main"; path = "/" } } | ConvertTo-Json) | Out-Null; "Pages aktiviert." }
catch { "Pages nicht automatisch aktiviert (evtl. schon aktiv): Settings > Pages > Branch main, Ordner / root. Meldung: $($_.Exception.Message)" }
"Adresse (nach 1-2 Minuten): https://$owner.github.io/$Repo/"
"Redirect-URI für die OAuth-App: https://$owner.github.io/$Repo/app/"

