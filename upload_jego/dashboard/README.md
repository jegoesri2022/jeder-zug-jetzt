# RE1 · Zug-Dashboard (arbeit/jego/dashboard)

Zeigt die von jost berechneten Zugpositionen und Verspätungen als Dashboard: KPI-Kacheln, Zugliste, Karte (ArcGIS Maps SDK for JavaScript 5.2 per CDN), Verspätungsverlauf je Halt.

## Starten
1. Daten bauen (liest `arbeit/jost/dev/result/`, ändert dort nichts):

       python -I build_data.py 2026-12-16

2. Seite über HTTP öffnen (nicht per Doppelklick, die Karte braucht Internet für das SDK):

       python -I -m http.server 8777 --bind 127.0.0.1 --directory "<Pfad>\arbeit\jego\dashboard"

   `http://127.0.0.1:8777/index.html` – Direktlink auf einen Zug: `index.html?zug=<trip_id>`

## RE1-Linienweg
`python -I build_netz.py 20261216` liest `shapes.txt` aus dem VRS-GTFS-Feed (`data/google_transit_goR.zip`) und schreibt `netz.js` (nur die 29 Linienwege der 49 RE1-Fahrten des Tages, auf ca. 5 m ausgedünnt, 196 KB). Das ist der Streckenverlauf aus dem Fahrplan, **keine** Gleisgeometrie der InfraGO und **nicht** das grafische VRS-Netzplan-Schema.

## Warnungen (DWD, NINA)
Optional: `warnungen.js` wird von `../warnungen/warnungen_holen.py` erzeugt. Das Dashboard zeigt Kachel, Liste und Warnflächen (siehe `../warnungen/README.md`). Fehlt die Datei, steht in der Kachel "keine Warndaten geladen". Direktlinks: `index.html?zug=<trip_id>`, `index.html?warnung=<Nummer ab 0>`.

## Basemap
- Standard: Esri „Dark Gray Canvas“ (öffentliche Kachelkarte, kein Key nötig). `GETESTET`: Abruf der Dienste und Darstellung im headless Edge.
- Optional: Button „Vektorkarte: API-Key eintragen“ schaltet auf `arcgis/dark-gray` um. Der Key liegt nur im Browser (localStorage), nie in einer Datei. `IMPLEMENTIERT`, **nicht getestet** (kein Key vorhanden).
- Hinweis: Laut Esri-Beschreibung deckt der Dienst Europa mindestens bis Maßstab 1:577k ab. Beim starken Hineinzoomen kann die Karte dünner werden, Kacheln bis Stufe 12 liefert er für den Raum Köln.

## Status
- Aufbau und Darstellung: `GETESTET` im headless Edge (Screenshots, Zugauswahl per Link). Kein Test in einem normalen Browser, kein Klick-Test auf der Karte.
- Datenstand ist eine **Momentaufnahme** (Snapshot von jost, nicht live). Neuer Stand: jost-Pipeline laufen lassen, dann `build_data.py` erneut.
- Positionen **berechnet, keine GPS-Messung**. Linien zwischen den Halten sind gerade Verbindungen.
- Schwelle „auffällig“ 5 min / „stark“ 10 min: Vorschlag, in `index.html` (`klasse`) änderbar.
- „fortgeschrieben“ = Quelle `carried_forward` aus josts Daten, Deutung ist eine Annahme.
