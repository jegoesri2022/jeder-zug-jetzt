"""RE1-Fahrten eines Betriebstags aus dem GTFS-ZIP (Sollfahrplan) als CSV.

Aufruf (arcpy-Python von ArcGIS Pro, isolierter Modus):
    python -I re1_fahrten.py [YYYYMMDD]

Liest direkt aus dem ZIP, entpackt nichts. Nur Sollzeiten, keine Echtzeit.
Zeiten > 24:00 gehoeren zum Betriebstag (27:18 = 03:18 am Folgetag).
"""
import collections
import csv
import datetime
import io
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ZIP = ROOT / "data" / "google_transit_goR.zip"
OUT_DIR = Path(__file__).resolve().parent
RE1_ROUTES = {"de:nrw:re1:", "de:nrw:re1:2"}  # route_short_name ist leer, Name steht in route_long_name


def rd(z, name):
    return csv.DictReader(io.TextIOWrapper(z.open(name + ".txt"), encoding="utf-8-sig", newline=""))


def main(day):
    wd = datetime.datetime.strptime(day, "%Y%m%d").strftime("%A").lower()
    z = zipfile.ZipFile(ZIP)
    active = {c["service_id"] for c in rd(z, "calendar")
              if c[wd] == "1" and c["start_date"] <= day <= c["end_date"]}
    for c in rd(z, "calendar_dates"):
        if c["date"] == day:
            (active.add if c["exception_type"] == "1" else active.discard)(c["service_id"])

    trips = {t["trip_id"]: t for t in rd(z, "trips")
             if t["route_id"] in RE1_ROUTES and t["service_id"] in active}
    stops = {s["stop_id"]: s["stop_name"] for s in rd(z, "stops")}
    st = collections.defaultdict(list)
    for s in rd(z, "stop_times"):
        if s["trip_id"] in trips:
            st[s["trip_id"]].append(s)

    rows = []
    for tid, srows in st.items():
        srows.sort(key=lambda r: int(r["stop_sequence"]))
        a, b = srows[0], srows[-1]
        rows.append({
            "betriebstag": day,
            "abfahrt": a["departure_time"][:5],
            "von": stops[a["stop_id"]],
            "ankunft": b["arrival_time"][:5],
            "nach": stops[b["stop_id"]],
            "anzahl_halte": len(srows),
            "route_id": trips[tid]["route_id"],
            "trip_headsign": trips[tid]["trip_headsign"],
            "service_id": trips[tid]["service_id"],
            "trip_id": tid,
            "datenart": "Sollfahrplan (GTFS), keine Echtzeit",
        })
    rows.sort(key=lambda r: (r["abfahrt"], r["trip_id"]))

    out = OUT_DIR / f"re1_fahrten_{day}.csv"
    with open(out, "w", encoding="utf-8-sig", newline="") as f:  # BOM + ; fuer deutsches Excel
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter=";")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} Fahrten -> {out}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "20261216")
