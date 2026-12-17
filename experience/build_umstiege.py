"""Umstiegsmoeglichkeiten an den RE1-Halten (Sollfahrplan, VRS-Feed) -> app/umstiege.js

Aufruf (arcpy-Python von ArcGIS Pro, isolierter Modus):
    python -I build_umstiege.py [YYYYMMDD]

Je Bahnhof an der RE1: alle Abfahrten anderer Zuege (route_type 2, ohne RE1) des Betriebstags mit Linie, Ziel, Gleis
(aus dem Haltnamen) und Sollzeit, plus die Mindest-Umsteigezeit aus transfers.txt (transfer_type 2 = Mindestzeit),
sofern der Feed einen Wert fuer den Bahnhof hat; sonst null (die App nimmt dann eine gekennzeichnete Annahme).
Nur SOLLZEITEN: Echtzeit der Anschlusszuege ist nicht enthalten. Fussweg zwischen Gleisen steckt nur im Bahnhofswert.
Ergebnis: window.JZJ_UMSTIEGE = { "<Bahnhofsname>": { "min_s": 480|null, "abf": [ {"t":"15:48","linie":"RB 33","ziel":"Aachen Hbf","gleis":"3"} ] } }
"""
import collections
import csv
import datetime
import io
import json
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ZIP = ROOT / "data" / "google_transit_goR.zip"
RE1 = {"de:nrw:re1:", "de:nrw:re1:2"}
GLEIS = re.compile(r"\s*\(Gleis\s*([^)]*)\)\s*$", re.I)


def rd(z, name):
    return csv.DictReader(io.TextIOWrapper(z.open(name + ".txt"), encoding="utf-8-sig", newline=""))


def main(tag):
    wd = datetime.datetime.strptime(tag, "%Y%m%d").strftime("%A").lower()
    z = zipfile.ZipFile(ZIP)
    aktiv = {c["service_id"] for c in rd(z, "calendar") if c[wd] == "1" and c["start_date"] <= tag <= c["end_date"]}
    for c in rd(z, "calendar_dates"):
        if c["date"] == tag:
            (aktiv.add if c["exception_type"] == "1" else aktiv.discard)(c["service_id"])
    routen = {r["route_id"]: r for r in rd(z, "routes") if r["route_type"] == "2"}
    trips = {t["trip_id"]: t for t in rd(z, "trips") if t["route_id"] in routen and t["service_id"] in aktiv}
    stops = {s["stop_id"]: s for s in rd(z, "stops")}

    def bahnhof(sid):   # Elternhaltestelle (Bahnhof) eines Steigs
        s = stops.get(sid)
        return None if s is None else (s["parent_station"] or s["stop_id"])

    # Bahnhoefe der RE1-Fahrten
    re1_bf = set()
    re1_trips = {t for t, v in trips.items() if v["route_id"] in RE1}
    ziel_stops = set()
    alle = []
    for s in rd(z, "stop_times"):
        t = s["trip_id"]
        if t in trips:
            alle.append(s)
    # (ein Durchlauf; Liste enthaelt nur Fahrten des Tages auf Bahnstrecken)
    for s in alle:
        if s["trip_id"] in re1_trips:
            re1_bf.add(bahnhof(s["stop_id"]))
    out = collections.defaultdict(list)
    for s in alle:
        t = s["trip_id"]
        if t in re1_trips:
            continue
        bf = bahnhof(s["stop_id"])
        if bf not in re1_bf or not s["departure_time"]:
            continue
        name = GLEIS.sub("", stops[s["stop_id"]]["stop_name"])
        m = GLEIS.search(stops[s["stop_id"]]["stop_name"])
        r = routen[trips[t]["route_id"]]
        linie = (r["route_short_name"] or r["route_long_name"] or r["route_id"]).strip()
        out[stops[bf]["stop_name"] if bf in stops else name].append({
            "t": s["departure_time"][:5], "linie": linie, "ziel": trips[t]["trip_headsign"] or s.get("stop_headsign", ""),
            "gleis": m.group(1).strip() if m else None})
    # Mindest-Umsteigezeit je Bahnhof (transfers.txt, Typ 2, gleicher Halt auf gleichen Halt)
    mint = {}
    for tr in rd(z, "transfers"):
        if tr["transfer_type"] == "2" and tr["from_stop_id"] == tr["to_stop_id"] and tr["min_transfer_time"]:
            mint[tr["from_stop_id"]] = int(tr["min_transfer_time"])
    ergebnis = {}
    for bf_name, abf in out.items():
        bf_id = next((sid for sid, s in stops.items() if s["stop_name"] == bf_name and s["location_type"] == "1"), None)
        abf.sort(key=lambda a: a["t"])
        ergebnis[bf_name] = {"min_s": mint.get(bf_id), "abf": abf}
    ziel = HERE / "app" / "umstiege.js"
    ziel.write_text("window.JZJ_UMSTIEGE = " + json.dumps(ergebnis, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    n = sum(len(v["abf"]) for v in ergebnis.values())
    mit = sum(1 for v in ergebnis.values() if v["min_s"] is not None)
    print(f"{len(ergebnis)} Bahnhoefe, {n} Abfahrten, {mit} Bahnhoefe mit Mindest-Umsteigezeit aus transfers.txt -> {ziel} ({ziel.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "20261216")
