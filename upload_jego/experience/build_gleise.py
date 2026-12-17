"""Soll-Gleise je Halt der RE1-Fahrten (VRS-Fahrplan) -> app/gleise.js

Aufruf (arcpy-Python von ArcGIS Pro, isolierter Modus):
    python -I build_gleise.py [YYYYMMDD]

Quelle: data/google_transit_goR.zip (stop_times + stops). Das Gleis steht im VRS-Feed im Haltnamen
(z. B. "Hamm (Westf) (Gleis 8)") und ist das GEPLANTE Gleis (Sollfahrplan). Echtzeit-Gleisaenderungen
sind in diesen Daten nicht enthalten. Die Zuordnung Zug -> VRS-Fahrt erfolgt ueber den (unbestaetigten)
trip_id-Praefix, siehe dashboard/build_data.py.
Ergebnis: window.JZJ_GLEISE = { "<Zugnummer-Kandidat>": [ {"halt": "...", "gleis": "8", "an": "07:09"}, ... ] }
"""
import csv
import io
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ZIP = ROOT / "data" / "google_transit_goR.zip"
FAHRTEN = HERE.parent / "re1_fahrten_{tag}.csv"
GLEIS = re.compile(r"\s*\(Gleis\s*([^)]*)\)\s*$", re.I)


def rd(z, name):
    return csv.DictReader(io.TextIOWrapper(z.open(name + ".txt"), encoding="utf-8-sig", newline=""))


def main(tag):
    with open(str(FAHRTEN).format(tag=tag), encoding="utf-8-sig", newline="") as f:
        nr_von_trip = {r["trip_id"]: r["trip_id"].split("-")[0] for r in csv.DictReader(f, delimiter=";")}
    z = zipfile.ZipFile(ZIP)
    stops = {s["stop_id"]: s["stop_name"] for s in rd(z, "stops")}
    je_nr = {}
    for s in rd(z, "stop_times"):
        nr = nr_von_trip.get(s["trip_id"])
        if nr is None:
            continue
        name = stops.get(s["stop_id"], s["stop_id"])
        m = GLEIS.search(name)
        je_nr.setdefault(nr, []).append((int(s["stop_sequence"]), {
            "halt": GLEIS.sub("", name), "gleis": m.group(1).strip() if m else None, "an": s["arrival_time"][:5]}))
    out = {nr: [h for _, h in sorted(v, key=lambda x: x[0])] for nr, v in je_nr.items()}
    ziel = HERE / "app" / "gleise.js"
    import json
    ziel.write_text("window.JZJ_GLEISE = " + json.dumps(out, ensure_ascii=False) + ";\n", encoding="utf-8")
    mit = sum(1 for v in out.values() for h in v if h["gleis"])
    ges = sum(len(v) for v in out.values())
    print(f"{len(out)} Fahrten, {ges} Halte, davon {mit} mit Gleisangabe -> {ziel}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "20261216")
