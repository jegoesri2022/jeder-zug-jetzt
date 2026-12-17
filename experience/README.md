# Vorlage: Experience Builder "Züge unterwegs" (ArcGIS Online)

Status: **VORSCHLAG / Vorlage**. Der Experience-Builder-Editor lässt sich nicht von Claude bedienen. Die Experience wird von Hand nach dieser Anleitung gebaut (ca. 15 min). Vorbereitet sind Daten, Veröffentlichung und Konfiguration. Nichts davon wurde in ArcGIS Online getestet. Der Esri-Skill stand nicht zur Verfügung, die Schritte folgen dem allgemeinen Aufbau von Experience Builder und sind vor der Demo gegen die Doku zu prüfen.

## 1. Daten (IMPLEMENTIERT, lokal erzeugt)
`python -I build_layerdaten.py` erzeugt aus `../dashboard/data.js`:
- `zuege_unterwegs.geojson` und `.csv`: **6 Züge unterwegs**, Datenstand 16.12.2026 15:49:44 (Momentaufnahme/Replay).
- Felder: `zug_nr`, `zug_nr_quelle`, `linie`, `von`, `nach`, `abfahrt_soll`, `ankunft_soll`, `ankunft_erwartet`, `status`, `verspaetung_s`, `verspaetung_min`, `verspaetung_text`, `klasse`, `letzter_halt`, `naechster_halt`, `qualitaet`, `datenstand`, `datenart`, `trip_id`.
- `zug_nr` ist der **unbestätigte** VRS-trip_id-Präfix. Position **berechnet**, keine GPS-Messung.

## 2. Als Feature Layer veröffentlichen
Variante A (von Hand): ArcGIS Online → Inhalt → Element hinzufügen → `zuege_unterwegs.geojson` → als gehosteten Feature Layer veröffentlichen, in die Team-Gruppe teilen.
Variante B (Skript, UNGETESTET): `python -I publish_zuege.py [Gruppen-ID]` (Python von ArcGIS Pro, Pro angemeldet, keine Zugangsdaten in Dateien).
Ein Aktualisieren des Layers bei neuem Datenstand geht per Überschreiben des Items oder später über Velocity/Notebook (O05).

## 3. Web-Karte
1. Neue Karte, Basiskarte **Dark Gray Canvas** (Esri).
2. Layer "RE1 Züge unterwegs" hinzufügen.
3. **Darstellung:** Stil nach Feld `verspaetung_s` in Klassen: 0–299 s `#79B8FF` · 300–599 s `#F2A541` · ab 600 s `#E5484D`. Symbolgröße ca. 14.
4. **Beschriftung:** Ausdruck `zug_nr + " · " + verspaetung_text`, weißer Text mit Halo `#10192B`.
5. **Popup** (das "Follow-me"-Popup):
   - Titel: `Zug {zug_nr} · {verspaetung_text}`
   - Inhalt (Felder): `linie`, `von` → `nach`, `abfahrt_soll`, `ankunft_erwartet`, `naechster_halt`, `letzter_halt`, `klasse`
   - Fußzeile (Text): `Position berechnet, keine GPS-Messung · Datenstand {datenstand} · {datenart}`
   - Zug-Nr.-Hinweis: `Nr. {zug_nr} ({zug_nr_quelle})`
6. Karte speichern und in die Team-Gruppe teilen.

## 4. Experience
Vorlage: leer oder "Blank fullscreen", Design dunkel (Hintergrund `#10192B`, Karten `#14233C`, Akzent `#F2A541`, Text `#FFFFFF`/`#DDE6F5`).

Aufbau (links Liste, rechts Karte, oben Kennzahlen):
| Bereich | Widget | Konfiguration |
|---|---|---|
| Kopf | Text | "Jeder Zug. **Jetzt.** · RE1" und Datenstand `{datenstand}` aus dem Layer (dynamischer Text) |
| Kennzahlen | Text (dynamisch) oder Informationsdiagramm | Anzahl Züge unterwegs (Zählung), Ø Verspätung (`verspaetung_min`), größte Verspätung (Maximum) |
| Liste "Aktuell unterwegs" | **Liste** | Datenquelle: der Layer. Sortierung `verspaetung_s` absteigend. Zeile: Titel `{zug_nr} · {verspaetung_text}`, Untertitel `{von} → {nach}`, Text `nächster Halt {naechster_halt}`. Aktion bei Klick: **Auf Feature zoomen** und auf der Karte hervorheben |
| Karte | **Karte** | die Web-Karte aus Schritt 3. Popup einschalten. Karte "hört" auf die Liste (Auswahl) |
| Filter | Filter-Widget | optional: `von`/`nach` (Richtung Aachen/Hamm), `klasse` |
| Fuß | Text | "Positionen berechnet (keine GPS-Messung), Momentaufnahme/Replay. Fahrplan: gtfs.de / DELFI (CC BY 4.0). Zugnummer unbestätigt." |

Hinweis zum Popup: Das Popup in der Karte ist am ausgewählten Zug verankert und folgt ihm, wenn die Karte verschoben wird. Ob es auch bei Datenaktualisierung (neue Position) automatisch mitwandert, ist **OFFEN** und nach dem Bau zu prüfen.

## 5. Offen / Risiken
- Zugnummer = VRS-Präfix: Bedeutung unbestätigt (Stichprobe DB Navigator/TRAVIC).
- Livebetrieb: Der Layer ist eine Momentaufnahme. Für Live braucht es eine Aktualisierung (Velocity-Feed oder Notebook-Task, mind. 15 min, O05/O06).
- Rechte/Benutzertyp für Experience Builder und Veröffentlichen sind zu erfragen.
- Dynamischer Text und Widget-Namen können je nach Version von Experience Builder abweichen.

## Alternative: eigene App mit ArcGIS Maps SDK for JavaScript
`app/index.html` (Doppelklick, Internet noetig; Daten aus `app/zuege.js`, erzeugt von `build_layerdaten.py`). Status: IMPLEMENTIERT, nur per Headless-Screenshot geprueft (Headless-Darstellung teils flackernd).
- Liste "Aktuell unterwegs" (6 Zuege, nach Verspaetung sortiert), Kennzahlen, Karte (Esri Dark Gray Canvas) mit Marker und Beschriftung `Zugnummer · Verspaetung`.
- Popup (SDK-Popup, nicht angedockt, am Zug verankert) per Klick auf Zug oder Listeneintrag; Direktlink `index.html?zug=26822`.
- Daten sind eine Momentaufnahme (Replay); fuer Live braucht es eine Datenquelle (Feature Layer/Velocity) statt `zuege.js`. Esri-Skill stand nicht zur Verfuegung, vor der Demo pruefen.

## Live-Stream (Variante A: StreamLayer + OAuth/SSO)
Status: IMPLEMENTIERT, **Live-Teil UNGETESTET** (braucht deine SSO-Anmeldung im Browser; nur die Momentaufnahme wurde per Screenshot geprueft).
Start (lokal, die Redirect-URI der Client-ID ist `http://localhost:5173/`; ist der Port durch lkus Prototyp belegt, erst diesen beenden):
```powershell
cd arbeit\jego\experience\app
python -m http.server 5173 --bind 127.0.0.1
```
Dann http://localhost:5173/ oeffnen und **"Live-Stream verbinden (SSO)"** klicken. Ablauf: OAuth 2.0 Benutzerauthentifizierung gegen sandbox-esridech (Weiterleitung, SSO, Rueckkehr), danach verbindet die App den Velocity-Stream-Layer `JZJ_Zugpositionen_RE1_Receiver` (Fallback: Layer.fromPortalItem). Keine Passwoerter oder Tokens in Dateien; die Client-ID ist oeffentlich (von lku, Benutzerauthentifizierung ohne Secret).
- Marker/Beschriftung ueber die Stream-Layer-Darstellung (Verspaetung `delay_s`, Label per Arcade). Liste, Kennzahlen und das am Zug verankerte Popup werden aus den empfangenen Ereignissen gespeist; das Popup wird bei neuer Position nachgefuehrt.
- Der Stream hat **kein Feld fuer die Zugnummer**. `app/nummern.js` (trip_id -> VRS-Praefix) deckt nur Fahrten ab, die in `dashboard/data.js` stehen (45 von 51); alle anderen zeigen "unbekannt". Sauberer waere ein Feld `zug_nr` im Sender/Feed (Vorschlag an thpa).
- Ungeprueft: ob der Stream-Dienst das Portal-Token akzeptiert, das Ereignis-Format von `data-received` und die Werte von `replay`/`status`. Die Konsole (F12) zeigt das erste Ereignis zur Kontrolle.
