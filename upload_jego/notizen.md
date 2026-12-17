# Notizen jego

## Learnings
- Mit sehr genauen Daten der Verkehrsverbünde kann sehr viel angestellt werden.
- Die CLAUDE.md überschreibt keinen Skill: Bei Esri-Technischem haben die Skills Vorrang (CLAUDE.md §2a), die CLAUDE.md ergänzt nur Projektkontext. Ursprünglich stand hier das Gegenteil, die CLAUDE.md wurde entsprechend angepasst.
- Änderungen an der CLAUDE.md liest Claude nicht von selbst mit: neue Session starten oder "lies die CLAUDE.md neu" sagen.
- Skills hängen an der Claude-Code-Umgebung, nicht am Ordner. In dieser Session fehlten die sechs Esri-Skills aus §2a.

## Datenquellen zu Baustellen und Störungen (ergänzt von lome, 16.12.2026)
Frage: Gibt es verwendbare Daten zu Baustellen, Unfällen oder Störungen auf Bahnstrecken, die für Verspätungen relevant sein könnten? Status je Quelle: GETESTET = selbst ausgewertet, sonst nur aus der Doku bzw. Websuche (VORSCHLAG/OFFEN).

| Quelle | Inhalt | Zugang, Lizenz | Status |
|---|---|---|---|
| **gtfs.de GTFS-RT ServiceAlerts** (`https://realtime.gtfs.de/realtime-free.pb`, im selben Feed wie die TripUpdates) | Störungs-, Bau- und Infomeldungen als Freitext | kostenlos, CC BY-SA 4.0, Abruf etwa alle 10 s, ohne Gewähr | GETESTET an der Aufzeichnung vom 16.12., 14:49 UTC |
| **BauFplo-API** der DB InfraGO (DB API Marketplace) | digitale Dienste zur Baufahrplanung | Registrierung und Anwendung auf dem Marketplace, Anleitung richtet sich an EVU; Kosten und Lizenz nicht gefunden | OFFEN (Inhalt nicht gelesen) |
| **strecken.info** (DB InfraGO) | Karte der Baustellen, laut Suchtreffer auf Basis der 20-Wochen-Vorschau | keine maschinenlesbare Schnittstelle gefunden | OFFEN |
| **DB Fernverkehr/Regio GTFS-RT** (`gtfsrt_service_alerts.proto`) | Service Alerts der DB | Zugang mit `DB-Api-Key` | OFFEN (nicht geprüft) |
| ISR Data Service, OpenStation (DB InfraGO) | Infrastruktur- bzw. Anlagendaten, **keine** Baustellen | ISR kostenpflichtig, nur für Zugangsberechtigte nach ERegG | nicht relevant für Störungen |

### Aufbau der ServiceAlerts (gtfs.de, Aufzeichnung vom 16.12.)
- 119.001 Einträge im Feed, davon 118.618 TripUpdates und **383 Alerts**.
- `header_text`, `description_text`: Freitext (376 von 383 mit Beschreibung). Ort und Zeitraum stehen nur im Text („zwischen Vaihingen (Enz) und Karlsruhe“, „Nächte 14./15. bis 17./18. Dezember“).
- `cause`: bei 349 von 383 `UNKNOWN_CAUSE`, sonst `OTHER_CAUSE` (17), `TECHNICAL_PROBLEM` (9), `CONSTRUCTION` (5), `POLICE_ACTIVITY` (2), `MEDICAL_EMERGENCY` (1).
- `effect`: alle 383 `UNKNOWN_EFFECT`.
- `active_period`: bei **keinem** Alert gesetzt. `url`: bei keinem gesetzt.
- `informed_entity`: nur `trip` (131.550 Einträge) und `stop_id` (1.018), keine `route_id`, keine Geometrie.
- Banner-Alerts („Echtzeitdaten aufbereitet von GTFS.de, bereitgestellt von VBN/DELFI“) nennen bis zu 93.957 Fahrten und sind keine Störungen. Viele weitere Alerts sind Alltagshinweise (WLAN, Klimaanlage, Fahrradmitnahme).
- **Achtung Namensgleichheit:** „RE1“ im Text meint in dieser Aufzeichnung den RE1 in Baden-Württemberg (Stuttgart–Karlsruhe), nicht den NRW-RE1. Für den NRW-RE1 gab es im Schnappschuss keine Störungs- oder Baumeldung. Ein einzelner Zeitpunkt sagt nichts über andere Zeitpunkte.

### Verbindung mit den Streckensegmenten (VORSCHLAG, nicht umgesetzt)
1. Über `trip_id`: Fahrt, Halte-Muster, Fahrweg aus InfraGO-Links. Funktioniert nur, wenn Fahrplan und Echtzeit aus derselben Quelle stammen (gtfs.de).
2. Über `stop_id`: Haltestellenkoordinate, nächster InfraGO-Bahnhofsknoten, Strecke. Liefert einen Ort, keinen Abschnitt.
3. Über den Freitext: Ortsnamen extrahieren (Sprachmodell nur für die Orte, KI-Baustein 2), über die Bahnhofsknoten-Namen des InfraGO-WFS auflösen, Weg zwischen den Bahnhöfen berechnen. Die Zuordnung bleibt eine Vermutung mit Konfidenz.
- Ursachen immer nur als Vermutung formulieren („wahrscheinlich wegen …“).
- Ablage lome: `arbeit/lome/alerts_pruefen.py`, `arbeit/lome/out/alerts_2026-12-16_15-49-44.csv`, Fahrwege in `arbeit/lome/re1_strecke_infrago.py`.

## Zusammenarbeit
- Lars Kuhlmann hat die md-Dateien angelegt (CLAUDE.md, docs/ usw.), die das Projektwissen für alle bündeln.
- Wir arbeiten in unserem eigenen, "unechten" Git-Projekt: ein gemeinsamer, synchronisierter Ordner ohne Git, mit eigenen Bereichen je Person (`arbeit/<name>/`).
- Claude vereinfacht die interaktive Zusammenarbeit sehr stark.
