# Dokumentation der Arbeit von jego mit Claude
Zweck: Schritte von Claude in diesem Workspace nachvollziehen, nicht im Detail. Begonnen am 16.12.2026, wird bis 17.12.2026 mittags fortgeführt.
Status der Einträge nach CLAUDE.md §4 (`GETESTET` = ausgeführt und geprüft, `IMPLEMENTIERT` = gebaut, nicht getestet, `VORSCHLAG`, `OFFEN`).
Eigene Dateien liegen in `arbeit/jego/`. Fremde Bereiche (jost, lome, thpa, lku) wurden nur gelesen, nicht verändert.

## Kurzüberblick
| Nr. | Thema | Ergebnis | Status |
|---|---|---|---|
| 1 | arcpy-Umgebung | Pfad gefunden, Import funktioniert nach Anmeldung in ArcGIS Pro | GETESTET |
| 2 | GTFS-Rohdaten sichten | Aufbau, Koordinaten und Zugfilter geklärt | GETESTET |
| 3 | RE1 Münster → Aachen | gibt es im Feed nicht, RE1 fährt Hamm–Aachen | GETESTET |
| 4 | RE1-Fahrten des 16.12. | 49 Fahrten als CSV | GETESTET |
| 5 | Dashboard | Karte, Kennzahlen, Zugliste, Verlauf, Linienweg | GETESTET (headless Edge) |
| 6 | Notizen | `notizen.md` angelegt | – |
| 7 | CLAUDE.md neu gelesen | neuer Abschnitt §2a zu Esri-Skills | – |
| 8 | Fahrweg der Kollegin lome | Ursachen der Ungenauigkeit eingegrenzt, nichts geändert | VORSCHLAG |
| 9 | Velocity-Schemata | zwei Entwürfe gesichtet, Widersprüche benannt | – |
| 10 | Experience Builder | Einschätzung, Bauplan wartet auf Freigabe | OFFEN |
| 11 | Warnungen DWD und NINA | Skript holt und vereinheitlicht Warnungen, Dashboard-Anbindung offen | GETESTET (Skript), Dashboard OFFEN |

## Schritte
### 1. arcpy-Umgebung (`config.yaml`)
- ArcGIS Pro 3.7.0.1901 liegt in `C:\Program Files\ArcGIS\Pro\`. Der Interpreter ist `...\bin\Python\envs\arcgispro-py3\python.exe`.
- Die Umgebung wurde nicht kopiert (mehrere GB, Pfade fest eingetragen). `config.yaml` verweist nur darauf.
- Erster Test schlug fehl: `The Product License has not been initialized`, weil ArcGIS Pro nicht angemeldet war. Nach der Anmeldung: Python 3.13.13, arcpy 3.7, Lizenzstufe `ArcInfo`. Es wurde nur der Import getestet, keine Geoverarbeitung.

### 2. GTFS-Rohdaten (`data/google_transit_goR.zip`)
- VRS-Feed, gültig 02.09.2026–31.08.2027. Gelesen direkt aus dem ZIP, nichts entpackt.
- Bahn nur über `route_type = 2` (35 Linien, 23.096 Fahrten). Bus (914), Tram (19) und Fähre (1) bleiben außen vor.
- Koordinaten stehen in `stops.txt` (Halte) und `shapes.txt` (Linienverlauf), nicht in `stop_times.txt`.
- Der Feed enthält nur Sollzeiten. Zeiten können über 24:00 gehen (27:18 = 03:18 am Folgetag).

### 3. RE1 Münster → Aachen
- Der RE1 hat `route_id` `de:nrw:re1:` und `de:nrw:re1:2`, `route_short_name` ist leer, der Name steht in `route_long_name` ("RE1 (RRX)").
- Sein Laufweg endet in Hamm. Münster kommt in keiner der 1.349 RE1-Fahrten vor, es wird vom RE7 bedient. Auf Wunsch wurde stattdessen Hamm → Aachen genommen.

### 4. RE1-Fahrten des 16.12.2026 (`re1_fahrten.py`, `re1_fahrten_20261216.csv`)
- Annahme: Betriebstag = heute, weil kein Datum genannt wurde. Aktive Fahrten über `calendar.txt` und `calendar_dates.txt`.
- 49 Fahrten: 20 Hamm → Aachen, 20 Aachen → Hamm, 9 Teilfahrten. CSV mit Semikolon und UTF-8-BOM für deutsches Excel.
- josts Übersicht zählt 51 Fahrten. Der Unterschied ist nicht geklärt.

### 5. Dashboard (`dashboard/`)
- Datenbasis sind die Ergebnisse von jost (`arbeit/jost/dev/result/`). Es wurde nichts neu berechnet, `build_data.py` formt nur um.
- Seite `index.html` mit ArcGIS Maps SDK for JavaScript 5.2: KPI-Kacheln, Zugliste mit Richtungsfilter, Karte, Verspätungsverlauf je Halt mit Haltetabelle.
- Basemap: zuerst OpenStreetMap, die lief beim Nutzer nicht. Jetzt Esri "Dark Gray Canvas" (öffentlich, ohne Key). Optional API-Key für die Vektorkarte, er liegt nur im Browser (localStorage), nicht in Dateien. Der Key-Weg ist nicht getestet.
- `build_netz.py` zeichnet den RE1-Linienweg aus `shapes.txt` (29 Linienwege, 196 KB). Das ist der Fahrplan-Verlauf, keine Gleisgeometrie und nicht das grafische VRS-Netzschema.
- Behoben: Zugmarker erschienen in der Startansicht nicht, weil sie zu früh gezeichnet wurden.
- Es ist eine Momentaufnahme (Datenstand 16.12.2026, 14:57:44), nicht live. Positionen sind berechnet, keine GPS-Messung. Schwellen 5 und 10 min sind ein Vorschlag.
- Der Test lief nur im headless Edge, nicht in einem normalen Browser und ohne Klick-Test auf der Karte.

### 6. Notizen (`notizen.md`)
- Persönliche Learnings und Hinweise zur Zusammenarbeit. lome hat dort einen Abschnitt zu Störungs- und Baustellendaten ergänzt.

### 7. CLAUDE.md neu gelesen
- Neu: §2a "Esri-Skills haben Vorrang". Die CLAUDE.md überschreibt keinen Skill, sie ergänzt nur Projektkontext.
- Die sechs Esri-Skills aus §2a waren in dieser Session nicht verfügbar. Das Dashboard entstand deshalb ohne sie. **Vor der Demo prüfen**, besonders die Authentifizierung.

### 8. Fahrweg der Kollegin lome (nur gelesen)
- `arbeit/lome/re1_strecke_infrago.py` berechnet Fahrwege als kürzesten Weg im InfraGO-Netz. In der Prüfdatei liegt der Umwegfaktor (Fahrweg durch Luftlinie) im Median bei 1,21, aber bei einigen Teilstrecken über 2 (z. B. Mülheim–Essen 2,53, Köln Hbf–Deutz 2,88).
- Vermutete Ursache: fehlende Verbindungen im Netz (Knoten aus Link-Enden mit 15 m Radius), Güter- und Anschlussgleise nicht ausgeschlossen. Nicht nachgerechnet.
- Vorschläge (Entscheidung liegt bei lome): Snap-Radius testen, Links filtern, Kontrolle mit `shape_dist_traveled` aus dem Fahrplan, Rückfall auf den Feed-Linienverlauf bei Faktor über 1,35, Genauigkeit gegen TRAVIC messen.

### 9. Velocity-Schemata (nur gelesen)
- jost: `train_positions.schema.json`, REST-Antwort, die Velocity abfragt (21 Pflichtfelder, Zeiten als Epoch-ms).
- thpa: `velocity-http-receiver/`, HTTP-POST an einen Receiver-Feed, mit sieben offenen Punkten.
- Widersprüche: Zeitformat (Epoch-ms oder ISO) und Richtung (abfragen oder pushen). Beides berührt die Teamentscheidung O05.

### 10. Experience Builder
- Einschätzung: Claude kann den Editor nicht bedienen, aber Layer, Bauplan, Arcade-Ausdrücke und Gestaltung vorbereiten. Eigene Widgets brauchen vermutlich die Developer Edition, nicht geprüft.
- Nach CLAUDE.md §2 wäre der Experience Builder gegenüber eigenem Code vorzuziehen. Der Bauplan wartet auf die Freigabe von jego.

### 11. Warnungen von DWD und NINA (`warnungen/`, 16.12.2026 ca. 18:00)
- Wunsch: Meldungen von NINA und Wetterwarnungen holen und für das Dashboard nutzbar machen.
- Vor dem Bauen die Schnittstellen abgerufen und die Antworten gelesen (nichts angenommen): NINA-API `warnung.bund.de/api31` (mapData je Anbieter, Details als JSON und GeoJSON) und DWD-WFS `dwd:Warnungen_Landkreise` (GeoJSON mit Flächen).
- `warnungen_holen.py` vereinheitlicht beide Quellen in ein Schema (Quelle, Art, Schwere, Gebiet, Beginn/Ende in UTC, **Datenstand**, Lizenz) und schreibt GeoJSON, CSV und `meta.json` nach `out/`. Fällt eine Quelle aus, laufen die anderen weiter. Optional Wiederholung alle N Minuten.
- `test_warnungen.py`: 10 Tests ohne Netz bestanden. Ein Lauf gegen die echten Dienste (18:02 Uhr): 179 Warnungen, davon 2 im Korridor Hamm–Aachen (beides MoWaS-Entwarnungen in Mettmann und Witten), keine DWD-Wetterwarnung im Korridor. Einzelner Zeitpunkt.
- Einschränkungen: Lizenzen nicht geprüft, NINA-API nicht in der Esri-Doku belegt. Details in `warnungen/README.md`.
- **Fortsetzung (16.12. ca. 19:30):** Gebietsfilter auf den RE1-Linienweg umgestellt (Schnitt Warnfläche mit Linie, Vorfilter Rechteck, `--nur-rechteck` als Rückfall), jetzt 16 Tests bestanden. Ergebnis aktuell: 2 Warnungen im Rechteck (MoWaS Mettmann und Witten), keine berührt die Strecke.
- Dashboard erweitert: Kachel, Liste und Warnflächen auf der Karte, Leerzustand mit Datenstand, Datei `dashboard/warnungen.js` (vom Skript erzeugt). Im headless Edge geprüft. Der erste Versuch mit einem GeoJSON-Layer wurde in der Karte nicht gezeichnet, deshalb stattdessen Grafiken (wie bei den Zügen). Pop-up und Klick in der Liste nicht getestet.

## Arbeit der anderen im Workspace (nur gelesen, Stand 16.12.2026 ca. 17:20)
Quelle: Dateien, Skriptköpfe und Änderungszeiten in `arbeit/`. Ich habe diese Skripte **nicht ausgeführt** und die Aussagen der Autoren **nicht nachgeprüft**. Uhrzeiten sind die letzten Änderungszeiten der Dateien. `docs/STATUS.md` ist noch auf dem Stand von 11:15 (alles `OFFEN`), `docs/log/` enthält noch keine Übergabenotiz. Die Einträge unten sind deshalb nicht im Team-Status abgebildet.

### jost: Positionsberechnung (`arbeit/jost/dev/`)
Der Kern der Echtzeit-Positionen. Zwei Varianten:
1. **Mit GeoAnalytics Engine** (ca. 14:20–15:50), vier Schritte (`run_line_pipeline.py`):
   - `download_gtfs_feeds.py`: Fahrplan (regional, mit `shapes.txt`) und Echtzeit-Snapshots von gtfs.de laden (Aufzeichnungen 14:45, 14:57 und 15:49).
   - `prepare_line_timetable.py`: Fahrten, Linienverläufe und Halte der Linie für einen Betriebstag (H3-Index, Meter auf der Linie).
   - `match_line_realtime.py`: Echtzeit mit dem Fahrplan verbinden, Verspätungen je Halt und Zugpositionen. Interpolation: Position = Start + (Ende − Start) × (jetzt − Abfahrt) / (Ankunft − Abfahrt).
   - `plot_line_maps.py`: Karten und Bilder in `result/` (Route, aktuelle Verspätungen, H3-Auflösung, ein Beispielzug).
   - Ergebnisse: `re1_2026-12-16_trip_overview.csv`, `_stop_delays.csv`, `_trip_stops.csv`. Das Dashboard in Schritt 5 nutzt sie.
2. **Ohne GeoAnalytics Engine** (ca. 16:23–17:17), Ordner `without_geoanalytics_engine/`:
   - `prepare_static_tables.py` schreibt Parquet-Tabellen. Das Paket `interpolation_engine` (Fahrplan, Echtzeit, Interpolation, GeoJSON-Ausgabe) ist unabhängig von der Konfiguration und könnte auf einen Server (z. B. Azure) verlegt werden.
   - `run_interpolation.py`: berechnet die Positionen, wahlweise alle 10 s wiederholt (`--cycles`) oder als **Replay** aus einem aufgezeichneten Snapshot. Ergebnisse `re1_train_positions.geojson` und `_replay.geojson`.
   - `run_rest_service.py`: kleiner HTTP-Dienst (`GET /train-positions`, Basic-Authentifizierung) als Ersatz für Azure, damit ArcGIS Velocity die Positionen abfragen kann. Dafür muss ein Port öffentlich weitergeleitet werden.
   - `train_positions.schema.json`: Beschreibung der Antwort (siehe Schritt 9) und `test_interpolation_engine.py`.
   - Offen: ob Tests und Dienst laufen, habe ich nicht geprüft.

### lome: Fahrplan-Aufbereitung und InfraGO-Netz (`arbeit/lome/`)
- 14:11–14:39: `config.yaml`, arcpy-Import-Test, `gtfs_vorschau.py`, `gtfs_zuege_tag.py` (alle Züge eines Tages mit Haltepunkten und Zeiten als CSV, ca. 8,8 MB, und File-Geodatabase-Feature-Class) und `gtfs_re1_bahnhoefe.py` (RE1-Fahrten mit Bahnhöfen und `fahrt_id`). Das ist nahe an meinem Schritt 4, aber mit Bahnhöfen statt Gleisen.
- 16:06–16:09: `streckennetz_fetch.py` und `streckennetz_vergleich.py` vergleichen den AGOL-Layer `DB_Geo_Streckennetz` (laut Beschreibung Stand 2020) mit dem InfraGO-WFS (`tn-ra`). `out/streckennetz_attribute.md` listet die Felder beider Quellen.
- 16:42–16:44: `re1_strecke_infrago.py` legt die Bahnhöfe auf das InfraGO-Netz und berechnet den kürzesten Weg als Fahrweg (Ausgabe: Segmente, Halte, Prüfdatei, Prüfbild). Die Ungenauigkeit dazu steht in Schritt 8.
- 17:03: `alerts_pruefen.py` liest die ServiceAlerts aus josts Aufzeichnung (eigener Mini-Decoder für das Protobuf-Format). Kernaussagen stehen in `arbeit/jego/notizen.md`: 383 Alerts, Ursache fast immer unbekannt, `active_period` nie gesetzt, kein Treffer zum NRW-RE1 im Schnappschuss.

### thpa: Velocity-Receiver (`arbeit/thpa/`)
- `velocity-http-receiver/` (ca. 17:18–17:21): Entwurf, wie Positionen per HTTP POST an einen Velocity-HTTP-Receiver gehen. Enthält `README.md` mit **sieben offenen Punkten**, `beispiel_nachricht.geojson` (**synthetische Testdaten**), `feed_anlegen.py` (Trockenlauf, `--create` legt an, `NICHT GETESTET`) und eine `train_positions.schema.json`. Ob diese mit josts Schema übereinstimmt, habe ich nicht verglichen.
- `config.yaml` (14:10): Projektkonfiguration im Stil von jost (Pfade, GeoAnalytics Engine, H3-Auflösung 8).
- `gtfs/Sequenze Matching Speyer.ipynb`: älteres Notebook vom 23.02., nicht aus dieser Session und nicht gelesen.

### lku: InfraGO-Daten für ArcGIS Online (`arbeit/lku/infrago/`)
- `infrago_aufbereiten.py` (17:00): macht aus dem InfraGO-GeoPackage (Mobilithek/GovData) eine bereinigte File Geodatabase für ArcGIS Online (ASCII-Feldnamen, WGS 84, Zusatzfelder für Quelle und Datenstand, nur lesend auf der Quelle).
- `infrago_publizieren.py` (17:05): veröffentlicht sie als gehosteten Feature Layer, in Stufen: Trockenlauf, `--pruefen` (Login, Rechte, Namenskollision, nur lesend), `--ausfuehren` (hochladen, publizieren, Team-Gruppe). Zugangsdaten nur aus Umgebungsvariablen oder lokaler `.env`. Ob es ausgeführt wurde, ist nicht belegt.
- **Beobachtung:** Um 14:40–15:16 gab es in `arbeit/lku/` noch `tools/` (GTFS-Aufbereitung, Test), `out/` (u. a. `re1_halte.geojson`, `re1_linien.geojson`) und `web/` (Lagekarte). Das ist jetzt nicht mehr im Workspace, ich habe es nicht verschoben oder gelöscht. Wohin es gekommen ist, weiß ich nicht.

### Zusammenhang
- jost liefert die berechneten Positionen. lome liefert den realen Fahrweg auf dem InfraGO-Netz, der die Linie aus `shapes.txt` ersetzen könnte, wenn die Ungenauigkeit behoben ist. thpa und jost beschreiben beide den Weg zu Velocity. lku bringt die InfraGO-Daten als Layer in ArcGIS Online.
- Überschneidungen: GTFS-Aufbereitung (lome, ich, früher lku), Velocity-Schema (jost, thpa), Dashboard bzw. Karte (ich, früher lku).

## Offene Punkte
- Teamentscheidung: Experience Builder als Hauptweg für das Frontend? (O05/O06, STATUS: Layer in ArcGIS Online noch `OFFEN`)
- Dashboard vor der Demo mit den Esri-Skills prüfen.
- Unterschied 49 gegenüber 51 Fahrten klären.
- Genauigkeit des InfraGO-Fahrwegs (lome) und Abstimmung der Velocity-Schemata (jost/thpa) im Team besprechen.
- Am Ende der Session `/uebergabe` ausführen (CLAUDE.md §7).

## Fortschreibung
Neue Einträge kommen unten an, mit Datum. Letzter Stand: 17.12.2026, 09:09 Uhr.

## Aktualisierung 16.12.2026 19:35
- **jego (eigene Arbeit seit dem letzten Stand):** Das Warnungs-Skript (`warnungen/`) filtert jetzt mit dem RE1-Linienweg statt mit einem Rechteck, 16 Tests laufen durch (`GETESTET`, von mir ausgeführt). Das Dashboard zeigt Warnungen als Kachel, Liste und Warnflächen auf der Karte (`GETESTET` im headless Edge, Pop-up und Listenklick nicht getestet). Details in Schritt 11 und in `warnungen/README.md`. `dashboard/warnungen.js` enthält im Moment 0 Warnungen.
- **lku (nur gelesen):** `arbeit/lku/web/` ist wieder da, aber neu aufgebaut (ca. 17:41–18:05): "Netz-Prototyp" mit Maps SDK for JavaScript, zeigt den Layer "DB InfraGO Infrastrukturdaten (aufbereitet)" aus der Sandbox-Organisation, Anmeldung per OAuth (SSO) für die Team-Gruppe, drei Design-Varianten A (Lagezentrum), B (Hero zur Karte), C (Netz-Fokus) mit Bildern in `assets/` und `themes/`. Laut README `VORSCHLAG`: die Karte mit Daten hat lku im Browser gesehen, die Design-Varianten noch nicht im angemeldeten Browser. Das erklärt, dass der Ordner kurz weg war, nicht aber wohin die frühere Version (`tools/`, `out/` mit GeoJSON) gegangen ist. Der Ordner `infrago/` ist unverändert.
- **jost, lome, thpa (nur gelesen):** keine Dateiänderungen in den letzten 90 Minuten.
- **Team:** `docs/STATUS.md` steht weiter auf 11:15 ("vor dem Start", alles `OFFEN`), `docs/log/` enthält nur das README, `komponenten/` nur das README. Der tatsächliche Stand (Positionsberechnung, InfraGO-Layer, Dashboards) ist dort nicht abgebildet. Auffällig: lkus `web/` und mein Dashboard sind zwei getrennte Karten-Oberflächen.
- **Hinweis zum Job:** Dieser Eintrag ist der erste automatische Lauf. Der geplante Start um 18:08 fand nicht statt, weil der Job nur im Leerlauf läuft und ich bis eben beschäftigt war.

## Zugnummer / db-rest (16.12.2026)
- Frage: Zugnummer in den Rohdaten? gtfs.de-Feed (jost) und VRS-Feed haben kein trip_short_name; GTFS-RT-Aufzeichnung enthaelt keine Zugnummer. VRS-trip_id-Praefix nur Kandidat, unbestaetigt (OFFEN).
- Anbindung an db-rest (v6.db.transport.rest, Profil dbnav) versucht: Host ist von diesem Rechner nicht aufloesbar (DNS; transport.rest selbst erreichbar, auch 8.8.8.8/1.1.1.1 per DNS blockiert). Nichts angebunden, nichts getestet. Status: BLOCKIERT durch Netzwerk.

## Zugnummer im Dashboard (16.12.2026, Abend)
- Entscheidung jego: VRS-trip_id-Praefix als Zugnummer-Kandidat nutzen (db-rest nicht erreichbar). Status: IMPLEMENTIERT, Bedeutung der Nummer OFFEN/unbestaetigt.
- dashboard/build_data.py: Feld nr in data.js. Zuordnung jost-Fahrt zu VRS-Fahrt ueber Abfahrtszeit + Starthalt + Zielhalt (re1_fahrten_20261216.csv), nur eindeutige Treffer: 45 von 51 Fahrten; 6 ohne Treffer (v. a. Nachtfahrten 00:45-03:20, 23:18 und Teilfahrt 06:41) zeigen 'Nr. unbekannt'.
- dashboard/index.html: Zugnummer im Karten-Label (Nr. + Verspaetigung) und Follow-me-Karte (HTML-Karte, haengt per view.toScreen am gewaehlten Zug, folgt bei Pan/Zoom, Schliessen-Kreuz). Zeigt Nr. (als 'VRS-Fahrt-Nr., unbestaetigt'), Strecke, Verspaetung, naechster Halt, Hinweis 'berechnet, keine GPS-Messung' und Datenstand. GETESTET nur per Headless-Screenshot (Karte, Karte-Position); Pan/Zoom-Mitlaufen nicht interaktiv getestet.

## Experience-Builder-Vorlage (16.12.2026, Abend)
- Anfrage jego: Vorlage fuer Experience in ArcGIS Online mit Zugnummer und Verspaetung im Follow-me-Popup plus Liste der aktuell fahrenden Zuege. Editor nicht von Claude bedienbar -> Vorbereitung in arbeit/jego/experience/: build_layerdaten.py (GeoJSON/CSV, 6 Zuege unterwegs, Datenstand 15:49:44, IMPLEMENTIERT und lokal gelaufen), publish_zuege.py (Veroeffentlichung via GIS('pro'), UNGETESTET), README.md (Web-Karte, Popup, Widgets; VORSCHLAG). Esri-Skills standen nicht zur Verfuegung, Nichts in ArcGIS Online getestet.


## Aktualisierung 16.12.2026 20:10
**Eigene Schritte (jego):**
- Zugnummer im Dashboard: VRS-trip_id-Praefix als Kandidat, 45 von 51 Fahrten zugeordnet; Follow-me-Karte und Nr. im Kartenlabel (IMPLEMENTIERT, nur per Headless-Screenshot geprueft, Bedeutung der Nummer OFFEN). db-rest/dbnav nicht erreichbar (DNS), daher nicht angebunden.
- Neu `arbeit/jego/experience/`: Layerdaten (GeoJSON/CSV, 6 Zuege unterwegs, Datenstand 15:49:44), publish_zuege.py (UNGETESTET) und README mit Experience-Builder-Anleitung (VORSCHLAG, nichts in ArcGIS Online getestet).
**Andere (nur gelesen):**
- lome: neuer Ordner `app/` (index.html, app.js, serve.py): "Lagebild RE1 (Prototyp)", lokaler Server liefert Stoerungsabschnitte aus `out/`, Token aus der Pro-Sitzung nur im Arbeitsspeicher (VORSCHLAG).
- lku: `web/` weiter ueberarbeitet (README, config.js, index.html bis 20:05); Netz-Prototyp mit OAuth, laut README noch nicht im Browser gesehen (VORSCHLAG).
- thpa: `sender_schleife.py` sendet laut Log 6 Zuege pro Zyklus an den Velocity-HTTP-Receiver (HTTP 200 im Log bis 19:47); Skript selbst als NICHT GETESTET gekennzeichnet. Rueckmeldung der Velocity-Seite unbekannt.
- jost: keine Aenderungen in der letzten Stunde.
**Auffaelligkeiten:** docs/STATUS.md weiterhin Stand 11:12 (veraltet); docs/log enthaelt nur README.md; `komponenten/` existiert, keine Aenderungen. Datenstand im Log von thpa (18:46 UTC) entspricht dem Stand 19:46 lokal, der Snapshot im Dashboard ist 15:49 - die Datenstaende der Teile laufen auseinander.

- (16.12. 20:20) Alternative zur Experience: eigene JS-App arbeit/jego/experience/app/index.html (Maps SDK 5.2): Liste der fahrenden Zuege, Marker mit Zugnummer + Verspaetung, am Zug verankertes Popup. IMPLEMENTIERT, nur Headless-Screenshot; Live-Anbindung OFFEN.

- (16.12. 20:50) Livedaten: Sandbox-Item JZJ_Zugpositionen_RE1_Receiver ist ein Velocity-Feed/Stream-Layer (Felder u. a. trip_id, delay_s, next_stop, replay; KEINE Zugnummer). Zugang per SSO ueber ArcGIS-Pro-Sitzung (nur lesen, nichts gespeichert). App experience/app/index.html um StreamLayer + OAuth (oeffentliche Client-ID von lku) erweitert: IMPLEMENTIERT, Live-Teil UNGETESTET (SSO-Anmeldung im Browser noetig); Momentaufnahme per Screenshot geprueft.

- (16.12. 21:00) Eigene OAuth-App angelegt: Anwendungs-Item 'JZJ Zuege-App localhost:5173 (jego)' (Item 2fe1200f56c94ef589a5ca2e23cbcd3f) in der Sandbox, Typ Browser, Redirect-URIs http://localhost:5173/ und http://localhost:5173, Client-ID XiEUB3ND2fBJMAsh (oeffentlich, kein Secret). Ersetzt in experience/app die Client-ID von lku (dort invalid_redirect_uri). Anmeldung selbst UNGETESTET.

- (16.12. 21:10) experience/app: Layer 'DB Netz' (Sandbox-Item von lku, FeatureServer mit streckennetz und betriebsstellen) nach der Anmeldung unter die Zuege gelegt (Strecken als helle Linien mit Popup, Betriebsstellen ab Massstab 1:600.000, Beschriftung ab 1:250.000). Nur gelesen; IMPLEMENTIERT, UNGETESTET (Laden braucht SSO-Anmeldung).

- (16.12. 21:25) experience/app: Popups auf Wunsch von jego entfernt (view.popupEnabled=false, auch DB-Netz-Popups). Zugnummer und Verspaetigung bleiben in Karten-Label und Liste. Start nur per Screenshot geprueft (Headless-Karte flackert teils).

- (16.12. 21:45) experience/app: Warnungen (DWD/NINA) eingebaut: Panel 'Warnungen entlang der Strecke' links (Datenstand, Alter, Schwere, Gebiet, Klick zoomt) und Warnflaechen unter den Zuegen, ohne Popup. Quelle warnungen.js wird von build_layerdaten.py aus dashboard/warnungen.js kopiert (nach jedem Abruf von warnungen_holen.py erneut starten). Aktuell 0 Warnungen entlang der Linie (Stand 19:30 lokal, 85 min alt). IMPLEMENTIERT; Panel per Screenshot gesehen, Warnflaechen auf der Karte in dieser App nicht geprueft.

- (16.12. 22:00) experience/app: Zuege als Richtungspfeile (Dreieck, gedreht) mit Label 'Nr · Verspaetigung → Ziel'. Momentaufnahme: Richtung = berechnet aus Position zum naechsten Halt (build_layerdaten.py, Feld richtung_grad, Berechnung von mir, keine Messung). Live: Feld bearing des Streams (Rotation) und destination im Label, UNGETESTET. Momentaufnahme per Screenshot geprueft.

- (16.12. 22:15) experience/app: Gleis am naechsten Halt in der Zugliste ('Ankunft Gleis N (Plan)'). Quelle: VRS-Fahrplan, Gleis steht im Haltnamen (build_gleise.py -> app/gleise.js, 49 Fahrten, 1153 Halte). Es ist das GEPLANTE Gleis, keine Echtzeit-Aenderung; Zuordnung ueber den unbestaetigten Zugnummer-Praefix. IMPLEMENTIERT, Momentaufnahme per Screenshot geprueft, Live ungetestet.


## Aktualisierung 16.12.2026 21:15
**Eigene Schritte (jego), seit 20:10:** Zugnummer (VRS-Praefix) im Dashboard und Follow-me-Karte; Experience-Builder-Vorlage; eigene JS-App `experience/app/` (Liste fahrender Zuege, Richtungspfeile mit Ziel, Gleis am naechsten Halt (Plan), Warnungen, DB-Netz-Layer, kein Popup); Live-Anbindung an den Velocity-Stream per OAuth/SSO mit eigener Browser-App-Item-Client-ID (Item in der Sandbox angelegt). Live-Teil und Anmeldung im Browser UNGETESTET; Momentaufnahme nur per Screenshot geprueft. Hinweis: Uhrzeiten in einigen Zwischeneintraegen (bis "22:15") sind ungenau, die echte Uhrzeit liegt um 21:00.
**Andere (nur gelesen):**
- jost: `CHANGELOG.md` (Fahrplan aller Linien aufbereitet, `--all-routes`, Halteposition nie rueckwaerts), neue `alle_linien_train_positions(_replay).geojson` in `result/` (21:11), Tests und `run_interpolation.py` geaendert (VORSCHLAG/Entwicklung).
- lome: `app/` weiterentwickelt, neue `design_dark_mobility_intelligence.md` (Design-Prompt fuer Experience Builder, VORSCHLAG), Hilfsskripte `_cdp*.py`.
- lku: `web/` (layerstil.js, style.css, index.html, config.js) und `infrago/webmap_bauen.py` (baut WebMap "JZJ Netz-Lagebild" in der Sandbox, OAuth mit PKCE) geaendert (VORSCHLAG).
- thpa: `sender_schleife` laeuft laut Log weiter (Zyklus 898, 6 Zuege, HTTP 200, Datenstand 20:00 UTC); Sender selbst als NICHT GETESTET gekennzeichnet, Gegenseite unbekannt.
**Auffaelligkeiten:** docs/STATUS.md weiterhin Stand 11:12 (veraltet); docs/log enthaelt nur README.md; komponenten/ nur README. Der Sandbox-Layer liefert jetzt Zuege, mein Dashboard und die App zeigen noch die Momentaufnahme von 15:49 (Datenstaende laufen auseinander). Mehrere Teams bauen parallel Lagebild-Apps (lome, lku, jego): Abstimmung noetig.

- (16.12. ca. 21:20) Wasserfalldiagramm der Beitraege je Person: arbeit/jego/dokumentation_wasserfall.html (Zeitachse je Person, Uebergaben, Detailtabelle mit Beleg). Zeiten bei anderen nur aus Dateizeiten (ungefaehr, fremde Arbeit nur gelesen); dokumentation.md bleibt unveraendert die Quelle. Per headless Screenshot geprueft; die Daten sind im HTML von Hand uebertragen und werden nicht automatisch aus der Doku erzeugt.

- (16.12. ca. 21:40) experience/app: umschaltbare Darstellung 'DB' (hell, DB-Rot als Kopfleiste/Akzent, Esri Light Gray Canvas, Verspaetungsfarben gruen/orange/rot mit Schwellen 6 und 15 min, Schrift Arial als Ersatz fuer DB Sans, ohne DB-Logo); Standard bleibt 'Dunkel' (Dark Mobility Intelligence, CLAUDE.md §8). Schwellen und Farben an DB angelehnt, NICHT gegen Vorgaben der DB geprueft. IMPLEMENTIERT; DB-Darstellung per Screenshot gesehen (Momentaufnahme), Umschaltknopf, Dunkel-Darstellung nach der Aenderung und Live nicht geprueft. Aufruf ?thema=db.

- (16.12. ca. 22:00) experience/app: Linien-Symbol je Zug (eigene neutrale SVG: Zug-Piktogramm + Liniennummer, Farbe nach Verspaetung, bleibt aufrecht) zusaetzlich zum Richtungspfeil, Momentaufnahme und Live (Badge-Layer aus den Stream-Ereignissen). Keine geschuetzten DB-Logos. IMPLEMENTIERT; Momentaufnahme in beiden Darstellungen per Screenshot gesehen, Live ungetestet. Bei kleinem Massstab ueberlappen die Symbole.

- (16.12. ca. 22:10) experience/app: Kartenbeschriftung der Zuege auf die Zugnummer reduziert (Verspaetung und Ziel nur noch in der Liste); Linien-Symbol RE1 und Richtungspfeil bleiben. Momentaufnahme per Screenshot gesehen, Live (Arcade-Label) ungetestet.

- (16.12. ca. 22:15) experience/app: auch die Zugnummer an den Kartenpunkten entfernt; an den Punkten bleiben nur Richtungspfeil und Linien-Symbol RE1. Zugnummer steht nur noch in der Liste. Momentaufnahme per Screenshot gesehen, Live ungetestet.

- (16.12. ca. 22:30) experience/app: Klick auf einen Zug (Karte oder Liste) zoomt auf die Position (Zoomstufe 11) und folgt ihm: bei jedem neuen Live-Ereignis wird die Karte auf die neue Position zentriert; Verschieben der Karte oder 'Folgen beenden' stoppt das Folgen; Hinweisleiste oben in der Karte. Testlink ?zug=<Nr>&folgen=1. Zoom und Leiste per Screenshot (Momentaufnahme) gesehen; Mitwandern bei Live-Daten, Verschieben-stoppt und Klick in der Karte NICHT getestet.

- (16.12. ca. 23:00) experience/app: Assistent fuer Fragen zu Verspaetungen (Knopf 'Assistent', Chat unten rechts in der Karte). REGELBASIERT aus den Daten, kein Sprachmodell: Verspaetung je Halt (app/halte.js aus build_layerdaten.py) -> wo sie entstand/zunahm, Startverspaetung, fortgeschriebene Werte als unsicher; Warnungen (DWD/NINA); Lage; Gleis. Jede Antwort mit Datenstand, Ursachen nur als Vermutung, keine Ursache ohne Beleg (CLAUDE.md §5). Optionaler Sprachmodell-Anschluss ueber CFG.assistentUrl (leer, UNGETESTET, keine Schluessel in der Datei). Frage 'Warum ist der Zug verspaetet?' per Headless-Screenshot geprueft; weitere Fragen, Eingabe per Tastatur und Live-Daten (dort evtl. keine Halte-Daten) NICHT getestet. Testlink ?zug=<Nr>&frage=<Text>.

- (16.12. ca. 23:20) experience/app: Startansicht ganz NRW (Zoomstufe 8, Zentrum 7,65/51,45). Strecken-Netz: RE1-Linienweg aus dem VRS-Fahrplan (app/netz.js, Kopie von dashboard/netz.js) ist ohne Anmeldung sichtbar, das gesamte DB-Netz (InfraGO-Layer) erst nach der SSO-Anmeldung. Per Headless-Screenshot (Momentaufnahme) geprueft; DB-Netz im Live-Betrieb ungetestet. Symbole ueberlappen im Rhein-Ruhr-Gebiet.

### (16.12. spät) Umstiege am nächsten Halt mit Mindest-Umsteigezeit – IMPLEMENTIERT (nur Momentaufnahme per Screenshot geprüft)
- `experience/build_umstiege.py` liest das VRS-GTFS (Betriebstag 16.12.), sammelt Abfahrten anderer Bahnlinien (ohne RE1) an den 31 RE1-Bahnhöfen (7.718 Abfahrten) und schreibt `app/umstiege.js`.
- Mindest-Umsteigezeit aus `transfers.txt` (Typ 2) für 27 von 31 Bahnhöfen (z. B. Düsseldorf Hbf 8 min, Köln Messe/Deutz 10 min). Für die übrigen gilt eine **Annahme von 5 min**, in der App als solche gekennzeichnet.
- App: Bereich „Umstiege am nächsten Halt“ für den gewählten Zug (erwartete Ankunft = Echtzeit bzw. Plan + Verspätung) mit Status erreichbar / knapp / nicht erreichbar; Assistent versteht „Umstieg/Anschluss“.
- Grenzen: Anschlusszüge nur mit **Sollzeiten**, keine Echtzeit; Namensabgleich der Bahnhöfe per Normalisierung (Stichprobe Düsseldorf-Benrath ok); Live-Pfad ungetestet.

### (16.12. spät) Umstiege: Darstellung überarbeitet – IMPLEMENTIERT (Screenshot der Momentaufnahme geprüft)
- Der Bereich „Umstiege am nächsten Halt“ ist aus dem linken Panel in eine **schwebende Karte oben rechts auf der Karte** gewandert. Sie erscheint nur bei gewähltem Zug, ist per × schließbar und zeigt je Abfahrt Zeit, Linie → Ziel, Gleis, Umstiegszeit und ein Status-Badge (erreichbar / knapp / zu knapp). Daten und Annahmen unverändert (siehe voriger Eintrag).


## Aktualisierung 16.12.2026 22:08
- **jego (eigene Arbeit):** Umstiege am nächsten Halt (`experience/build_umstiege.py`, `app/umstiege.js`, schwebende Karte in `app/index.html`) – IMPLEMENTIERT, nur per Screenshot der Momentaufnahme geprüft, Live-Pfad (SSO) ungetestet. Mindest-Umsteigezeit aus transfers.txt, sonst Annahme 5 min; Anschlusszüge nur Sollzeiten. Siehe die beiden Einträge „Umstiege“ oben.
- **jost:** (nur gelesen) neue/geänderte Dateien `dev/dev/without_geoanalytics_engine/` (`plot_live_trains.py`, `train_figures.py`, `test_train_figures.py`, 22:07). Inhalt nicht geprüft.
- **lku:** (nur gelesen) `web/` (index.html, style.css, config.js, layerstil.js) und `infrago/webmap_bauen.py` bis 21:38 geändert.
- **thpa:** (nur gelesen) `velocity-http-receiver/sender_schleife.py` (21:48), Messung `messung_skalierung_alle_linien_2026-12-14.md` (21:37); `sender_schleife.log` läuft weiter (22:07).
- **lome, docs/log, komponenten:** keine Änderungen in den letzten 80 min gefunden. `docs/STATUS.md` weiter ohne Update (Stand 11:12) – veraltet.

### (16.12. ca. 22:30) App für ganz Deutschland: Zoom, Darstellung, Umstiege bundesweit – IMPLEMENTIERT, Live-Pfad UNGETESTET
- Anlass: Der Stream liefert laut thpa-Log ~1.600 Züge (alle Linien, Replay/berechnet). Die App startete bisher mit Ausschnitt NRW und zeigte höchstens 300 Züge.
- Startansicht jetzt **ganz Deutschland** (Zoom 6,3). `purgeOptions.displayCount` von 300 auf 4000 erhöht. Symbole werden nach Maßstab skaliert (Größenvariable `$view.scale`, UNGETESTET im Live-Betrieb); die Linien-Piktogramme erscheinen erst ab ca. 1:1,5 Mio, die Symbol-Zeichnung ist zwischengespeichert. Die Zugliste zeigt die 80 größten Verspätungen (plus den gewählten Zug); Züge ohne VRS-Nummer werden mit der Linie bezeichnet.
- Umstiege-Karte bundesweit: neues `experience/build_umstiege_de.py` liest JOSTs gtfs.de-Fahrplan (nur gelesen, Betriebstag 16.12.) und schreibt `app/umstiege_de.js` (16 MB: 7.774 Bahnhöfe, 574.455 Abfahrten, Fahrten mit Soll-Ankunft je Halt). Die App findet über `trip_id` + `next_stop_id` des Streams die Soll-Ankunft (+ `delay_s`) und listet die Abfahrten am Halt. Die Mindest-Umsteigezeit ist hier eine **Annahme von 5 min** (gtfs.de hat keine transfers.txt), in der Karte gekennzeichnet. Nur Sollzeiten der Anschlusszüge, kein Gleis.
- Geprüft: Screenshot der Momentaufnahme (Deutschlandansicht) sowie ein **simulierter** Zug mit gtfs.de-Fahrt (Testseite, danach gelöscht) – die Karte listet Abfahrten und Status. Mit dem echten Stream nicht getestet (SSO). Fahrplan gilt nur für den 16.12.; für den 17.12. `build_umstiege_de.py 20261217` ausführen.

### (16.12. spät) Startansicht wieder ganz NRW (Zoom 8) auf Wunsch von jego – IMPLEMENTIERT (nicht erneut per Screenshot geprüft). Umstiege-Karte, Maßstabs-Darstellung und bundesweite Umstiegsdaten bleiben unverändert.

### (16.12. spät) Zugliste nach Kartenausschnitt + Zugart-Filter – IMPLEMENTIERT (Screenshot der Momentaufnahme, nur Standardansicht geprüft)
- Liste und Kennzahlen zeigen nur Züge im sichtbaren Kartenausschnitt („im Ausschnitt (von n)“), aktualisiert, sobald die Karte zur Ruhe kommt. Der gewählte Zug bleibt immer in der Liste.
- Filter „Alle / Regio (RE/RB) / S-Bahn / Fern“ über der Liste; Zuordnung anhand des Linienkürzels (S… = S-Bahn, ICE/IC/EC/FLX… = Fern, sonst Regio) – Heuristik, nicht gegen Fahrplan-Routentypen geprüft. Die Karte selbst zeigt weiter alle Züge. Umstiege-Karte etwas nach unten gerückt, damit sie die Folgen-Leiste nicht verdeckt.

### (16.12. spät) Layer „Baustellen und Sperrungen“ – IMPLEMENTIERT (Screenshot der Momentaufnahme), Datenlage eingeschränkt
- Recherche (Websuche, nur gelesen): Es gibt **keine offene, maschinenlesbare Liste** der Baustellen/Sperrungen der DB InfraGO. Das Portal strecken.info zeigt sie, nennt aber keine freigegebene API; OpenStation/ISR betreffen Anlagendaten. Das deckt sich mit `arbeit/jego/notizen.md` (lome).
- Verfügbar: gtfs.de-ServiceAlerts (Freitext). lome hat daraus `arbeit/lome/out/stoerungsabschnitte.geojson` gebaut (7 Abschnitte: 6 Störung, 1 Bau/Sperrung; Datenstand 16.12. 17:04 UTC; Abschnitt per Ortsnamen im Text zugeordnet = Vermutung). Das habe ich nur gelesen und mit `experience/build_baustellen.py` nach `app/baustellen.js` kopiert.
- App: eigener Kartenlayer (orange = Bau/Sperrung, rot = Störung, dunkle Kontur), Liste „Baustellen & Sperrungen“ mit Datenstand und Hinweis „Vermutung, unvollständig, kein amtlicher Sperrungsstand“, Klick zoomt, Schalter „Layer“ blendet ein/aus. Die Daten sind eine Momentaufnahme und werden nicht automatisch aktualisiert.

### (16.12. spät) Baustellen als eigenes Widget, Warnungen nur bei Treffer – IMPLEMENTIERT (Screenshot der Momentaufnahme, Ansicht NRW)
- Die Baustellen-Liste ist aus dem linken Panel in ein **eigenes Widget unten links auf der Karte** gewandert. Es zeigt nur Meldungen im sichtbaren Kartenausschnitt (Anzahl im Titel) und erscheint nur, wenn es welche gibt; Schalter „Layer“ im Widget. Linien im Layer dicker (6 px) mit weißer Kontur.
- Das Panel „Warnungen entlang der Strecke“ erscheint nur noch, wenn eine Warnung (DWD/NINA) den Kartenausschnitt berührt. Beide Listen aktualisieren sich, wenn die Karte zur Ruhe kommt. Region = sichtbarer Ausschnitt (Bounding-Box-Vergleich, grobe Näherung). Der Fall „Warnung vorhanden“ wurde nicht visuell geprüft (aktuell keine Warnung am Linienweg).

### (16.12. spät) Zugnummern als gemeinsames JavaScript – IMPLEMENTIERT (Skript lief, JS-Datei nicht im Browser getestet)
- arbeit/jego/zugnummern/zugnummern.js (erzeugt mit build_zugnummern.py): window.JZJ_ZUGNUMMERN mit nummer(trip_id) und text(trip_id), auch per require nutzbar. Inhalt: 45 RE1-Fahrten (trip_id gtfs.de -> VRS-Praefix), Betriebstag 16.12., Status unbestätigt.

### (16.12. 23:00) Wasserfall aktualisiert – IMPLEMENTIERT (Screenshot geprüft)
- dokumentation_wasserfall.html: Zeitachse bis 23:00 (scrollbar, startet bei den neuesten Beiträgen), neue Balken für jego (21:15–23:00, Zeiten ca.), jost, lku, thpa (nur aus Dateizeiten/Log, nur gelesen), vier neue Übergaben; lome ohne Änderungen seit ca. 20:50. Hinweis zu STATUS/docs-log angepasst.


## Aktualisierung 16.12.2026 23:13
- **jego (eigene Arbeit):** seit 22:08 dokumentiert: Zugnummern-JS (`zugnummern/`), Baustellen-Layer/-Widget, Ausschnittsliste, Übergabenotiz (`docs/log/2026-12-16_2246_jego.md`) mit STATUS-Zeile KI 6, `uebergabe_2026-12-16.html`, Wasserfall aktualisiert – IMPLEMENTIERT, nur Momentaufnahme per Screenshot; Live-Pfad ungetestet. Keine weiteren undokumentierten Änderungen.
- **lku:** (nur gelesen) neuer Ordner `web/../app2-lagezentrum/` (index.html, mockup.html, style.css, config.js, `tools/felder_lesen.py`), 23:05–23:11. Inhalt nicht geprüft. Damit entsteht eine weitere parallele Lagebild-Oberfläche.
- **thpa:** (nur gelesen) neuer Ordner `zugpositionen-sender-1.0/` (app.py, test_app.py, bauen.py, README, ZIP), 22:59–23:10. Inhalt und Tests nicht geprüft.
- **jost, lome:** keine Änderungen seit 22:55.
- **Team:** `docs/STATUS.md` weiter nur mit meiner Zeile (22:46) aktualisiert, alle anderen Zeilen auf 11:15; `docs/log/` nur meine Notiz; `komponenten/` unverändert. Mehrere Lagebild-Apps parallel (jego, lome, lku `web/` und `app2-lagezentrum/`): Abstimmung weiter offen.

### (16.12. 23:15) Wasserfall aus der Doku (Eintrag 23:13) aktualisiert – IMPLEMENTIERT: neue Balken lku app2-lagezentrum und thpa zugpositionen-sender-1.0 (nur Dateizeiten, nur gelesen), zwei Übergabezeilen, Achse bis 23:25.

### (16.12. spät) Präsentation für den 17.12. – IMPLEMENTIERT (Screenshots von Folie 1, 5, 6)
- arbeit/jego/praesentation/index.html: 7 Folien (Titel mit animierter Vibecoding-Szene, Idee/Kreislauf, App, Umstiege+Baustellen, eingebetteter Wasserfall, Doku-Status, Entscheidungen/Nächste Schritte). Steuerung mit Pfeiltasten, Konfetti mit Taste k. Folien 2, 3, 4 und 7 nicht per Screenshot gesehen. Der Kreislauf Velocity→KI→Layer wird ehrlich als nicht vorgeführt ausgewiesen; Screenshots sind Replay-Momentaufnahme.

### (16.12. spät) Präsentation Folie 1 verspielter – IMPLEMENTIERT (Screenshot): wechselnde Sprechblasen, schwebende Kaffeetassen, Scope-Balken über dem Mindestziel (Selbstironie, Inhalte aus unserer tatsächlichen Arbeit; der fehlende KI-Kreislauf wird im Balken benannt).

### (16.12. spät) Mobil-first (iPhone) – IMPLEMENTIERT, nur im Desktop-Browser bei 390 px Breite (iframe) per Screenshot geprüft; NICHT auf einem iPhone, NICHT deployt
- `experience/app/index.html`: iOS-Meta (viewport-fit, Web-App-fähig), `manifest.webmanifest`, `apple-touch-icon.png` (eigenes Symbol). Ab 820 px Breite: Karte vollflächig, Zugliste als Bottom-Sheet mit Griff (startet eingeklappt), Umstiege-Karte und Assistent als Karten über die volle Breite, Baustellen-Widget eingeklappt (antippen), Eingabefeld ≥16 px gegen iOS-Zoom, Safe-Area-Abstände.
- Die 16-MB-Datei `umstiege_de.js` wird nicht mehr beim Start geladen, sondern erst, wenn für einen Live-Zug Umstiege gebraucht werden (Ladehinweis; Nachladepfad nicht getestet).
- Offen: Hosting (HTTPS) für das iPhone, Redirect-URI der OAuth-App für die neue Adresse, Leistung mit bis zu 4000 Live-Zügen auf dem iPhone ungetestet.

### (16.12. spät) Sperrbildschirm-Bild – IMPLEMENTIERT: arbeit/jego/sperrbildschirm/sperrbildschirm_1920x1080.png (Quelle sperrbildschirm.html, Dark-Mobility-Stil, rein grafisch, keine Daten). Als Windows-Sperrbildschirm noch nicht eingestellt (Systemeinstellung, macht der Nutzer selbst).


## Aktualisierung 17.12.2026 08:57
- **jego (eigene Arbeit seit 23:13):** alle Schritte sind in den Einträgen darüber dokumentiert: Präsentation (`praesentation/`, Folie 1 verspielter), Mobil-first/iPhone-Fassung der App (Manifest, Icon, Bottom-Sheet, Nachladen von `umstiege_de.js`), Sperrbildschirm-Bild. Alles IMPLEMENTIERT, nur per Screenshot geprüft (Mobil bei 390 px im Desktop-Browser, nicht auf einem iPhone); nicht deployt. Keine weiteren undokumentierten Änderungen.
- **jost:** (nur gelesen) neuer Ordner `dev/sdk/` mit `serve_sdk.py`, `test_serve_sdk.py`, README und `public/` (authentication.js, train_highlight.js, settings.js, `skills/zuglage.md`), 23:31–23:47. Inhalt und Tests nicht geprüft.
- **lku:** (nur gelesen) weitere Apps `app3-karte-ki/`, `app4-dashboard/`, `app5-leitstand/`, gemeinsame Teile `apps-gemeinsam/` (config.js, Start-Skripte) und `startseite/`, dazu Änderungen in `app2-lagezentrum/`, bis 00:01. Inhalt nicht geprüft.
- **thpa:** (nur gelesen) `zugpositionen-sender-1.0.zip` um 23:40 neu gepackt.
- **lome:** keine Änderungen seit 23:13.
- **Team:** `docs/STATUS.md` und `docs/log/` unverändert gegenüber gestern 22:46 (nur meine Zeile/Notiz); alle anderen Statuszeilen weiter auf 11:15. Auffällig: bei lku inzwischen fünf parallele Apps (app2–app5, `web/`) neben meiner JS-App und lomes Prototyp – die Frage nach einer gemeinsamen Hauptapp für die Demo ist weiter offen.


## Aktualisierung 17.12.2026 09:02
Keine Änderungen


## Aktualisierung 17.12.2026 09:09
Keine Änderungen

### (17.12.) GitHub-Pages-Paket vorbereitet – IMPLEMENTIERT (lokal geprüft), NICHT veröffentlicht
- arbeit/jego/publish/site/ (17 MB): Startseite, Präsentation, App (Momentaufnahme), Wasserfall; README mit Upload-Schritten (neues Repo, Browser-Upload, ohne Git). Übergabe-HTML bewusst nicht enthalten (interne Namen). Offene Punkte vor dem Veröffentlichen: VRS-Lizenz, Sandbox-Adresse/App-ID in der App, Zustimmung des Team, Öffentlichkeit des Repos. Veröffentlichung durch jego, Entscheidung beim Nutzer.

### (17.12.) Live-Betrieb auf GitHub Pages vorbereitet – IMPLEMENTIERT (nicht ausgeführt)
- App entfernt auf http(s) ein angehängtes index.html aus der Adresse (passende Redirect-URI). publish/README.md um die Live-Schritte ergänzt (Redirect-URI in der OAuth-App eintragen, Anmeldung nur für Team-Konten, keine Tokens in der Seite). publish/redirect_uri_ergaenzen.py: UNGETESTET, nicht ausgeführt, weil die GitHub-Adresse noch fehlt. Live-Pfad (SSO, Stream) weiter ungetestet.

### (17.12.) Skript für die GitHub-Veröffentlichung – UNGETESTET: publish/github_pages_publizieren.ps1 (REST-API, ohne Git; Token nur in der eigenen Sitzung). Nur der Trockenlauf (Dateiliste) wurde ausgeführt. Auf GitHub ist nichts angelegt, weil auf diesem Rechner weder git noch gh vorhanden sind und kein Token vorliegt.

### (17.12.) Skript für die GitHub-Veröffentlichung – UNGETESTET: publish/github_pages_publizieren.ps1 (REST-API, ohne Git; Token nur in der eigenen Sitzung). Nur der Trockenlauf (Dateiliste) wurde ausgeführt. Auf GitHub ist nichts angelegt, weil auf diesem Rechner weder git noch gh vorhanden sind und kein Token vorliegt.
