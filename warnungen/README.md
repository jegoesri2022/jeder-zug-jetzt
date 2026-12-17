# Warnungen (DWD und NINA) für das Dashboard (arbeit/jego/warnungen)

Holt amtliche Warnungen und schreibt sie in ein einheitliches Format, das das Dashboard später als Karten-Layer und Liste nutzen kann. Nur lesende Abfragen, keine Zugangsdaten.

## Starten
Im Ordner `warnungen/`, mit dem Python von ArcGIS Pro:

    python -I warnungen_holen.py                  einmal holen, nur Warnungen, die den RE1-Linienweg berühren
    python -I warnungen_holen.py --nur-rechteck   nur Rechteck-Filter (gröber, mehr Treffer)
    python -I warnungen_holen.py --alle           ohne Gebietsfilter
    python -I warnungen_holen.py --schleife 10    alle 10 Minuten wiederholen
    python -I warnungen_holen.py --kein-dashboard keine Datei für das Dashboard schreiben
    python -m unittest test_warnungen -v          Tests (ohne Netz, ohne -I)

Der Linienweg kommt aus `../dashboard/netz.js` (erzeugt von `build_netz.py`). Fehlt die Datei, gilt automatisch nur das Rechteck.

## Quellen
| Quelle | Inhalt | Abruf |
|---|---|---|
| **DWD** (Wetter) | Warnungen je Landkreis mit Fläche (Frost, Nebel, Wind, Sturm …) | WFS `maps.dwd.de/geoserver/dwd/ows`, Ebene `dwd:Warnungen_Landkreise` |
| **NINA / BBK** | MoWaS, KATWARN, BIWAPP (Bevölkerungsschutz), Hochwasserportal (LHP), Polizei | `warnung.bund.de/api31/<anbieter>/mapData.json`, Details unter `/warnings/<id>.json` und `.geojson` |

Der NINA-Anbieter `dwd` liefert dieselben Wetterwarnungen wie der DWD-WFS und ist nur mit `--mit-nina-dwd` aktiv, sonst gäbe es Dubletten.
Beide Dienste habe ich am 16.12.2026 abgerufen (Status 200, Daten gelesen). Es ist keine offizielle Esri-Quelle: Das Skript ist eine **dünne Brücke** (CLAUDE.md §2), die Daten kommen als GeoJSON in ArcGIS Online (z. B. per Drag-and-drop oder Feature-Layer-Import) oder direkt ins Dashboard.

## Ausgabe (`out/`)
| Datei | Inhalt |
|---|---|
| `warnungen_aktuell.geojson` | letzter Abruf, für Karte und Dashboard |
| `warnungen_aktuell.csv` | gleiche Attribute ohne Geometrie (Semikolon, UTF-8 mit BOM) |
| `warnungen_<UTC-Zeit>.geojson` | Archiv je Abruf |
| `meta.json` | Datenstand, Anzahl je Quelle, Fehler je Quelle, Filter |
| `../dashboard/warnungen.js` | dieselben Warnungen als Skriptdatei (`window.JZJ_WARNUNGEN`), das Dashboard lädt sie per `<script>` |

## Felder je Warnung
`warn_id`, `quelle`, `art` (Wetter · Bevoelkerungsschutz · Hochwasser · Polizei), `ereignis`, `titel`, `beschreibung`, `handlungsempfehlung`, `schwere` (Minor · Moderate · Severe · Extreme), `schwere_stufe` (0–4, 0 = unbekannt), `dringlichkeit`, `gebiet`, `beginn_utc`, `ende_utc`, `gesendet_utc`, `abruf_utc` (**Datenstand**), `replay` (immer `nein`), `im_rechteck` und `beruehrt_linie` (ja · nein · nicht geprueft), `datenart`, `lizenz`. Geometrie: Fläche (Polygon oder MultiPolygon, WGS 84, lon/lat).

## Stand der Prüfung (16.12.2026, ca. 19:30 Uhr Ortszeit)
- 16 Tests: `GETESTET`, alle bestanden (Geometrie, Schnitt mit dem Linienweg inkl. Loch und Kreuzung ohne Eckpunkt in der Fläche, Zeit, Vereinheitlichen).
- Läufe gegen die echten Dienste: `GETESTET`. 179–181 Warnungen insgesamt (DWD 163, MoWaS 5, Hochwasser 11, KATWARN, BIWAPP, Polizei je 0). **2 liegen im Rechteck um den Korridor** (MoWaS-Entwarnungen Mettmann und Witten), **keine berührt den Linienweg**. Wetterwarnungen des DWD gab es in diesem Moment keine im Korridor (nur Frost und Nebel im Süden). Das ist ein einzelner Zeitpunkt und sagt nichts über andere.
- Dass die Koordinaten richtig herum liegen (lon, lat), habe ich an einer DWD-Fläche geprüft (Kreis Miltenberg bei 9,0° O und 49,6° N).

## Einschränkungen
- **Der Schnitt mit dem Linienweg ist genau, aber ohne Puffer:** Eine Warnfläche zählt nur, wenn sie die Linie berührt. Eine Warnung 1 km daneben fällt heraus. Der Linienweg selbst ist der Fahrplan-Verlauf (`shapes.txt`), keine Gleisgeometrie. Das Rechteck kennzeichnet `im_rechteck`.
- **Warnflächen ohne Geometrie** (bei NINA möglich, wenn die Fläche nicht abrufbar ist) berühren den Linienweg nie und fallen deshalb aus dem Filter. Im Testlauf gab es keine (`ohne_geometrie: 0` in `meta.json`).
- Die Warnungen sind **amtliche Meldungen Dritter**. Das Skript behauptet keinen Zusammenhang mit Verspätungen (CLAUDE.md §5: Ursachen nur als Vermutung). Auch „Entwarnungen“ erscheinen als eigene Einträge.
- **Lizenzen und Nutzungsbedingungen** (DWD, BBK) sind im Feld `lizenz` als „zu bestätigen“ vermerkt. Ich habe sie nicht geprüft. Vor der Demo klären (CLAUDE.md §10).
- Die NINA-API (`api31`) ist als Schnittstelle aus der Praxis bekannt und hier erfolgreich abgerufen, aber nicht in einer Esri-Doku belegt. Sie kann sich ändern. Fällt eine Quelle aus, laufen die anderen weiter (Fehler stehen in `meta.json`).
- Umlaute: Die Dienste liefern UTF-8 ohne Zeichensatz im Header, das Skript dekodiert deshalb ausdrücklich als UTF-8.
- Zeitangaben sind in UTC (`...Z`). Das Dashboard rechnet sie in Ortszeit um.

## Im Dashboard (`../dashboard/`)
Das Dashboard lädt `warnungen.js` und zeigt: eine Kachel "Warnungen entlang der Strecke" mit Datenstand (Hinweis, wenn älter als 60 Minuten), eine Liste im linken Bereich (nach Schwere sortiert, Klick zoomt auf die Fläche), Warnflächen auf der Karte (gelb leicht, orange mäßig, rot schwer, violett extrem, gestrichelt) mit Pop-up. Ohne Treffer steht dort "Keine Warnung berührt den Linienweg" mit Datenstand und der Zahl der geprüften Warnungen, damit eine leere Anzeige nicht wie ein Ausfall aussieht. Direktlink auf eine Warnung: `index.html?warnung=0`.
- `GETESTET` im headless Edge: Kachel, Liste, Leerzustand, Warnfläche Mettmann und die kleine Fläche Witten auf der Karte (dazu lief der Abruf einmal mit `--nur-rechteck`, weil im Normalbetrieb gerade keine Warnung die Linie berührt). Pop-up und Klick auf die Liste nicht getestet.
- Die Anzeige ist wie der Rest eine **Momentaufnahme**: `warnungen_holen.py` erneut laufen lassen (oder `--schleife`) und die Seite neu laden.

## Nächste Schritte (VORSCHLAG)
1. Puffer um den Linienweg (z. B. 5 km) als Option, damit Warnungen knapp neben der Strecke sichtbar bleiben.
2. Als Layer in ArcGIS Online veröffentlichen (mit lku abstimmen, der den Veröffentlichungsweg für InfraGO hat) und für den Experience Builder bereitstellen.
3. Warnungen später mit Verspätungen zusammenbringen, nur als Vermutung ("wahrscheinlich wegen ..."), z. B. durch den Ereignis-Erklärer (KI 3).
