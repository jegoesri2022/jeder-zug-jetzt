"""Baut netz.js: Linienwege (shapes.txt) der RE1 aus dem VRS-GTFS-Feed fuer das Dashboard.

Aufruf:  python -I build_netz.py

Liest data/google_transit_goR.zip direkt (nichts entpackt). Gleiche shape_ids werden nur einmal ausgegeben,
Punkte werden nur dann ausgeduennt, wenn sie praktisch auf der Linie liegen (Toleranz ~5 m).
"""
import collections
import csv
import datetime
import io
import json
import sys
import zipfile
from pathlib import Path

DAY = sys.argv[1] if len(sys.argv) > 1 else "20261216"

HERE = Path(__file__).resolve().parent
ZIP = HERE.parents[2] / "data" / "google_transit_goR.zip"
RE1_ROUTES = {"de:nrw:re1:", "de:nrw:re1:2"}
TOL = 0.00005  # Grad, ca. 5 m


def rd(z, name):
    return csv.DictReader(io.TextIOWrapper(z.open(name + ".txt"), encoding="utf-8-sig", newline=""))


def thin(pts, tol=TOL):
    """Douglas-Peucker (iterativ), damit die Datei klein bleibt."""
    if len(pts) < 3:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        (x1, y1), (x2, y2) = pts[a], pts[b]
        dx, dy = x2 - x1, y2 - y1
        n = (dx * dx + dy * dy) ** 0.5 or 1e-12
        far, idx = 0.0, -1
        for i in range(a + 1, b):
            d = abs(dy * pts[i][0] - dx * pts[i][1] + x2 * y1 - y2 * x1) / n
            if d > far:
                far, idx = d, i
        if far > tol and idx > 0:
            keep[idx] = True
            stack += [(a, idx), (idx, b)]
    return [p for p, k in zip(pts, keep) if k]


def main():
    z = zipfile.ZipFile(ZIP)
    # nur Linienwege der Fahrten des Betriebstags (sonst 855 fast gleiche Varianten ueber das ganze Fahrplanjahr)
    wd = datetime.datetime.strptime(DAY, "%Y%m%d").strftime("%A").lower()
    active = {c["service_id"] for c in rd(z, "calendar") if c[wd] == "1" and c["start_date"] <= DAY <= c["end_date"]}
    for c in rd(z, "calendar_dates"):
        if c["date"] == DAY:
            (active.add if c["exception_type"] == "1" else active.discard)(c["service_id"])
    trips = [t for t in rd(z, "trips") if t["route_id"] in RE1_ROUTES and t["shape_id"] and t["service_id"] in active]
    count = collections.Counter(t["shape_id"] for t in trips)
    ids = set(count)
    pts = collections.defaultdict(list)
    for r in rd(z, "shapes"):
        if r["shape_id"] in ids:
            pts[r["shape_id"]].append((int(r["shape_pt_sequence"]), float(r["shape_pt_lon"]), float(r["shape_pt_lat"])))
    lines = []
    for sid, p in pts.items():
        p.sort()
        path = thin([(round(x, 5), round(y, 5)) for _, x, y in p])
        lines.append({"shape_id": sid, "fahrten": count[sid], "punkte": len(p), "path": path})
    lines.sort(key=lambda l: -l["fahrten"])
    out = HERE / "netz.js"
    out.write_text("window.JZJ_NETZ = " + json.dumps({"quelle": "VRS-GTFS shapes.txt (Feed gtfs.de/VRS)", "linien": lines}) + ";\n", encoding="utf-8")
    print(f"{len(trips)} RE1-Fahrten, {len(lines)} verschiedene shape_ids, "
          f"{sum(len(l['path']) for l in lines)} Punkte (vorher {sum(l['punkte'] for l in lines)}) -> {out}")


if __name__ == "__main__":
    main()
