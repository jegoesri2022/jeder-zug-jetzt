# ArcGIS Enterprise 3-Maschinen-Deployment mit PowerShell DSC for ArcGIS

Status: **VORSCHLAG** – nichts davon wurde ausgeführt oder getestet.
**Achtung:** Das ist **ArcGIS Enterprise**, nicht ArcGIS Online (E01). Es gehört nicht zum Hackathon-Kreislauf, solange das Team nichts anderes beschließt.

## Topologie (nach Esri-Vorlage `SampleConfigs/v5/v5.2.x/Base Deployment/ThreeMachine.json`)
| Maschine | Rollen |
|---|---|
| 1 | ArcGIS Data Store (relational) |
| 2 | Portal for ArcGIS + IIS Web Adaptor (`/portal`) |
| 3 | ArcGIS Server (Hosting, GeneralPurpose) + IIS Web Adaptor (`/server`) |

## Ablauf
1. Auf **allen drei Maschinen** (und der Steuermaschine): `.\00-Vorbereitung.ps1` (Admin-PowerShell).
2. Installer, Lizenzdateien (Server `.prvc`, Portal `.json`) auf eine **UNC-Freigabe** legen, die alle Knoten lesen können.
3. Trockenlauf: `.\01-Deploy.ps1 ... -WhatIfOnly` (siehe Beispiel im Skriptkopf).
4. Ohne `-WhatIfOnly` ausführen. Passwörter werden abgefragt, nie gespeichert.

## Zu prüfen, bevor es losgeht (nicht angenommen)
- **Ziel: ArcGIS Enterprise 12.1** (ENTSCHIEDEN von jego für diesen Sidequest). Modul `ArcGIS` 5.1.0 oder neuer (12.1-Support seit 5.1.0); `00-Vorbereitung.ps1` installiert standardmäßig 5.1.2. Modul 5.2.0 zielt auf 12.2 und ist für 12.1 nicht geprüft. In der Konfiguration heißt die Version `"12.1"` (Schema-Enum, nicht `12.1.0`). Betriebssystem laut Release: Windows Server 2019/2022/2025.
- **Installpfade** (Server, Portal, Data Store, Web Adaptor, Lizenzen): stehen noch aus, sind Pflichtparameter von `01-Deploy.ps1`. Beschaffung der 12.1-Installer und Lizenzdateien (My Esri) ist eure Aufgabe.
- Das Skript bricht ab, wenn `Invoke-ArcGISConfiguration` die Parameter `-ConfigurationParametersFile`/`-Mode` nicht kennt.
- Dienstkonto: Vorlage setzt `IsDomainAccount: false` (lokales Konto). Bei Domänenkonto Vorlage anpassen.
- Zertifikate: Es sind selbstsignierte Standardzertifikate. Für Produktion die Vorlage `ThreeMachine-PerNodeSSL.json` ansehen.
- `PortalLicenseUserTypeId` (z. B. Creator) passend zur Portal-Lizenzdatei.
- Hostnamen (FQDN), DNS, Firewall-Ports (u. a. 6443, 7443, 2443, 5985 WinRM) und Windows-Updates/Neustarts.
- Datenstand der Vorlage: Stand der Doku-Abfrage 16.12.2026; Platzhalter-Defaults (Pfade, Benutzernamen) sind Vorschläge.
