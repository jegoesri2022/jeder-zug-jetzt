"""Umstiegsdaten fuer ganz Deutschland (Regionalverkehr) aus JOSTs gtfs.de-Fahrplan (nur gelesen).

Quelle: arbeit/jost/dev/data/raw/gtfs_regional_rail_with_shapes_*.zip (gtfs.de, CC BY 4.0). Dieselbe trip_id wie im Velocity-Stream.
Ergebnis: experience/app/umstiege_de.js  ->  window.JZJ_DE = { z:[Ziele], u:{Bahnhofsname:"min|linie|zielIdx|trip;..."}, f:{trip:"stop_id:ankunft_min,..."}, tag:"20261216" }
 - u: Abfahrten je Bahnhof (Sollzeit in Minuten seit 0:00 des Betriebstags) fuer Anschluesse
 - f: geplante Ankunft je Halt einer Fahrt, damit die erwartete Ankunft am next_stop_id des Live-Zuges = Soll + delay_s berechnet werden kann
Nur Sollzeiten, keine Echtzeit der Anschlusszuege. Mindest-Umsteigezeit: gtfs.de enthaelt keine transfers.txt -> in der App Annahme (gekennzeichnet).
Aufruf: python build_umstiege_de.py [YYYYMMDD]
"""
import csv, io, json, sys, zipfile, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ZIP = sorted((ROOT / "jost" / "dev" / "data" / "raw").glob("gtfs_regional_rail_with_shapes_*.zip"))[-1]
TAG = sys.argv[1] if len(sys.argv) > 1 else "20261216"
OUT = Path(__file__).parent / "app" / "umstiege_de.js"


def lies(z, name):
    with z.open(name) as f:
        yield from csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig"))


def minuten(s):
    h, m, _ = s.split(":")
    return int(h) * 60 + int(m)


z = zipfile.ZipFile(ZIP)
wt = datetime.datetime.strptime(TAG, "%Y%m%d").weekday()
tage = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
aktiv = {r["service_id"] for r in lies(z, "calendar.txt") if r[tage[wt]] == "1" and r["start_date"] <= TAG <= r["end_date"]}
for r in lies(z, "calendar_dates.txt"):
    if r["date"] == TAG:
        (aktiv.add if r["exception_type"] == "1" else aktiv.discard)(r["service_id"])
route = {r["route_id"]: r for r in lies(z, "routes.txt")}
trips = {}
for r in lies(z, "trips.txt"):
    if r["service_id"] in aktiv:
        trips[r["trip_id"]] = r["route_id"]
stops = {r["stop_id"]: r["stop_name"] for r in lies(z, "stops.txt")}
print("aktive Fahrten:", len(trips), "Dienste:", len(aktiv))

# letzter Halt = Ziel je Fahrt
st = {}
for r in lies(z, "stop_times.txt"):
    t = r["trip_id"]
    if t in trips:
        st.setdefault(t, []).append((int(r["stop_sequence"]), r["stop_id"], r["arrival_time"], r["departure_time"], r["pickup_type"]))
ziele, zidx = [], {}
u, f = {}, {}
for t, zeilen in st.items():
    zeilen.sort()
    rt = route[trips[t]]
    linie = (rt["route_short_name"] or rt["route_long_name"] or "").strip()
    ziel = stops.get(zeilen[-1][1], "?")
    zi = zidx.setdefault(ziel, len(ziele))
    if zi == len(ziele):
        ziele.append(ziel)
    f[t] = ",".join(f"{s}:{minuten(a)}" for _, s, a, d, p in zeilen if a)
    for _, s, a, d, p in zeilen[:-1]:
        if d and p != "1":
            u.setdefault(stops.get(s, s), []).append((minuten(d), linie, zi, t))
us = {n: ";".join(f"{m}|{l}|{zi}|{t}" for m, l, zi, t in sorted(v)) for n, v in u.items()}
OUT.write_text("window.JZJ_DE = " + json.dumps({"tag": TAG, "z": ziele, "u": us, "f": f}, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
print("Bahnhoefe:", len(us), "Abfahrten:", sum(len(v) for v in u.values()), "Datei MB:", round(OUT.stat().st_size / 1e6, 1))
