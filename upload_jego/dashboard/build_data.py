"""Baut data.js fuer das Dashboard aus den Ergebnis-CSVs der Positionsberechnung (arbeit/jost/dev/result).

Aufruf:
    python -I build_data.py [YYYY-MM-DD]      (Standard: 2026-12-16)

Liest nur (jost-Ordner wird nicht veraendert) und schreibt data.js neben dieses Skript.
Die Positionen kommen unveraendert aus der Berechnung von jost. Hier wird nichts neu gerechnet,
nur umgeformt (Zeiten als HH:MM, Verspaetung je Halt, Datenstand).
"""
import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE.parents[1] / "jost" / "dev" / "result"


def rd(day, name):
    with open(RESULT / f"re1_{day}_{name}.csv", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def num(text):
    return None if text in ("", None) else float(text)


def hhmm(iso):
    return iso[11:16] if iso else None  # ISO-Zeit mit Offset, bereits lokale Zeit (+01:00)


def norm(name):
    """Haltname vergleichbar machen: ohne Gleis, (Westf), Hbf/Bf, Sonderzeichen."""
    s = re.sub(r"\(gleis[^)]*\)", "", (name or "").lower())
    return re.sub(r"\(westf\)|\bhbf\b|\bbf\b|[^a-zäöüß]", "", s)


def vrs_nummern(day):
    """Zugnummer-Kandidat aus dem VRS-trip_id-Praefix (z. B. 26802-1001-... -> 26802).

    ANNAHME (OFFEN, unbestaetigt): Ob das Praefix die echte Zugnummer ist, ist nicht belegt.
    Zuordnung zu josts Fahrten (andere IDs) ueber Abfahrtszeit + Starthalt + Zielhalt.
    Nur eindeutige Treffer zaehlen; sonst bleibt das Feld leer.
    """
    pfad = HERE.parent / ("re1_fahrten_" + day.replace("-", "") + ".csv")
    if not pfad.exists():
        return {}
    with open(pfad, encoding="utf-8-sig", newline="") as f:
        zeilen = list(csv.DictReader(f, delimiter=";"))
    idx = {}
    for z in zeilen:
        idx.setdefault((z["abfahrt"], norm(z["von"]), norm(z["nach"])), []).append(z["trip_id"].split("-")[0])
    return {k: v[0] for k, v in idx.items() if len(v) == 1}


def main(day):
    nummern = vrs_nummern(day)
    overview = rd(day, "trip_overview")
    stop_delays = rd(day, "stop_delays")

    stops_by_trip = {}
    for r in stop_delays:
        delay = num(r["arrival_delay_in_seconds"])
        if delay is None:
            delay = num(r["departure_delay_in_seconds"])
        stops_by_trip.setdefault(r["trip_id"], []).append({
            "n": int(r["stop_sequence"]),
            "name": r["stop_name"],
            "soll": hhmm(r["planned_arrival"]) if r["stop_sequence"] != "0" else hhmm(r["planned_departure"]),
            "erwartet": hhmm(r["expected_arrival"]) if r["stop_sequence"] != "0" else hhmm(r["expected_departure"]),
            "delay": delay,
            "quelle": r["delay_source"],   # reported | carried_forward | none
            "lon": num(r["longitude"]),
            "lat": num(r["latitude"]),
        })
    for stops in stops_by_trip.values():
        stops.sort(key=lambda s: s["n"])

    trains = []
    for r in overview:
        trains.append({
            "id": r["trip_id"],
            "von": r["first_stop_name"],
            "nach": r["last_stop_name"],
            "start": hhmm(r["planned_start"]),
            "ende": hhmm(r["planned_end"]),
            "ende_erwartet": hhmm(r["expected_end"]),
            "zustand": r["trip_state"],          # beendet | fährt | noch nicht gestartet
            "echtzeit": r["has_realtime"] == "True",
            "delay": num(r["current_delay_in_seconds"]),
            "letzter": r["latest_stop_name"] or None,
            "naechster": r["next_stop_name"] or None,
            "qualitaet": r["position_quality"] or None,
            "lon": num(r["longitude"]),
            "lat": num(r["latitude"]),
            "nr": nummern.get((hhmm(r["planned_start"]), norm(r["first_stop_name"]), norm(r["last_stop_name"]))),
        })
    trains.sort(key=lambda t: (t["start"] or "", t["id"]))

    states = sorted({r["realtime_state"] for r in overview if r["realtime_state"]})
    data = {
        "tag": day,
        "datenstand": states[-1] if states else None,  # Zeitstempel des Echtzeit-Snapshots
        "quelle": "Berechnung von jost (arbeit/jost/dev/result), Fahrplan und Echtzeit: gtfs.de",
        "zuege": trains,
        "halte": {t["id"]: stops_by_trip.get(t["id"], []) for t in trains if t["zustand"] == "fährt"},
    }
    out = HERE / "data.js"
    out.write_text("window.JZJ_DATA = " + json.dumps(data, ensure_ascii=False) + ";\n", encoding="utf-8")
    running = sum(1 for t in trains if t["zustand"] == "fährt")
    print(f"Zugnummer-Kandidat (VRS-Praefix) zugeordnet: {sum(1 for t in trains if t['nr'])} von {len(trains)}")
    print(f"{len(trains)} Fahrten, {running} unterwegs, Datenstand {data['datenstand']} -> {out}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "2026-12-16")
