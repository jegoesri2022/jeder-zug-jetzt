"""Erzeugt die Layerdaten fuer die ArcGIS-Online-Experience "Zuege unterwegs" aus dashboard/data.js.

Aufruf:
    python -I build_layerdaten.py

Schreibt neben dieses Skript:
    zuege_unterwegs.geojson   Punkte (WGS84), ein Zug pro Feature, nur Zuege mit berechneter Position
    zuege_unterwegs.csv       gleiche Daten, Semikolon, UTF-8 (Alternative zum Hochladen)

Die Positionen sind BERECHNET (Interpolation von jost), keine GPS-Messung. Die Daten sind eine
aufgezeichnete Momentaufnahme (Replay), kein Livestrom. Die Zugnummer ist der unbestaetigte
VRS-trip_id-Praefix (siehe dashboard/build_data.py).
"""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "dashboard" / "data.js"

FELDER = ["zug_nr", "zug_nr_quelle", "linie", "von", "nach", "abfahrt_soll", "ankunft_soll", "ankunft_erwartet",
          "status", "verspaetung_s", "verspaetung_min", "verspaetung_text", "klasse",
          "letzter_halt", "naechster_halt", "qualitaet", "datenstand", "datenart", "trip_id", "richtung_grad"]


def lade():
    text = DATA.read_text(encoding="utf-8")
    return json.loads(text[text.index("{"): text.rindex("}") + 1])


def klasse(s):
    if s is None:
        return "keine Angabe"
    return "pünktlich (unter 5 min)" if s < 300 else "auffällig (ab 5 min)" if s < 600 else "stark verspätet (ab 10 min)"


def verspaetung_text(s):
    if s is None:
        return "keine Angabe"
    m = round(s / 60)
    return "pünktlich" if m == 0 else f"{m:+d} min".replace("+", "+")


def peilung(z, halte):
    """Fahrtrichtung in Grad (0 = Nord, im Uhrzeigersinn): von der berechneten Position zum naechsten Halt."""
    import math
    ziel = next((h for h in halte if h["name"] == z["naechster"] and h["lon"] is not None), None)
    if not ziel:
        return None
    dx = (ziel["lon"] - z["lon"]) * math.cos(math.radians(z["lat"]))
    dy = ziel["lat"] - z["lat"]
    return round(math.degrees(math.atan2(dx, dy)) % 360)


def main():
    d = lade()
    zeilen = []
    for z in d["zuege"]:
        if z["zustand"] != "fährt" or z["lon"] is None:
            continue
        s = None if z["delay"] is None else int(round(z["delay"]))
        zeilen.append({
            "zug_nr": z.get("nr") or "unbekannt",
            "zug_nr_quelle": "VRS-trip_id-Präfix, unbestätigt" if z.get("nr") else "keine Zuordnung",
            "linie": "RE1",
            "von": z["von"], "nach": z["nach"],
            "abfahrt_soll": z["start"], "ankunft_soll": z["ende"], "ankunft_erwartet": z["ende_erwartet"],
            "status": z["zustand"],
            "verspaetung_s": s,
            "verspaetung_min": None if s is None else round(s / 60, 1),
            "verspaetung_text": verspaetung_text(s),
            "klasse": klasse(s),
            "letzter_halt": z["letzter"], "naechster_halt": z["naechster"],
            "qualitaet": z["qualitaet"],
            "datenstand": d["datenstand"],
            "datenart": "Replay/Momentaufnahme, Position berechnet (keine GPS-Messung)",
            "trip_id": z["id"],
            "richtung_grad": peilung(z, d["halte"].get(z["id"], [])),
            "_lon": z["lon"], "_lat": z["lat"],
        })

    features = [{"type": "Feature",
                 "geometry": {"type": "Point", "coordinates": [r["_lon"], r["_lat"]]},
                 "properties": {k: r[k] for k in FELDER}} for r in zeilen]
    (HERE / "zuege_unterwegs.geojson").write_text(
        json.dumps({"type": "FeatureCollection", "features": features}, ensure_ascii=False, indent=1), encoding="utf-8")

    # Fuer die lokale JS-App (file:// kann keine GeoJSON-Datei per fetch laden): als Skriptdatei
    app = HERE / "app"
    app.mkdir(exist_ok=True)
    (app / "zuege.js").write_text("window.JZJ_ZUEGE = " + json.dumps(
        {"type": "FeatureCollection", "features": features}, ensure_ascii=False) + ";\n", encoding="utf-8")

    # trip_id (gtfs.de-Hash) -> Zugnummer-Kandidat fuer ALLE zugeordneten Fahrten (fuer den Live-Stream)
    nr_map = {z["id"]: z["nr"] for z in d["zuege"] if z.get("nr")}
    (app / "nummern.js").write_text("window.JZJ_NR = " + json.dumps(nr_map, ensure_ascii=False) + ";\n", encoding="utf-8")

    # RE1-Linienweg (VRS shapes.txt) aus dashboard/netz.js
    netz_quelle = HERE.parent / "dashboard" / "netz.js"
    if netz_quelle.exists():
        (app / "netz.js").write_bytes(netz_quelle.read_bytes())

    # Verspaetung je Halt der fahrenden Zuege (fuer den Assistenten: wo entsteht die Verspaetung)
    halte = {tid: [{"name": h["name"], "soll": h["soll"], "erwartet": h["erwartet"], "delay": h["delay"], "quelle": h["quelle"]} for h in hs]
             for tid, hs in d["halte"].items()}
    (app / "halte.js").write_text("window.JZJ_HALTE = " + json.dumps(halte, ensure_ascii=False) + ";\n", encoding="utf-8")

    # Warnungen (DWD/NINA) aus warnungen/warnungen_holen.py: Kopie fuer die App (nach jedem Abruf dieses Skript erneut starten)
    warn_quelle = HERE.parent / "dashboard" / "warnungen.js"
    if warn_quelle.exists():
        (app / "warnungen.js").write_bytes(warn_quelle.read_bytes())

    with open(HERE / "zuege_unterwegs.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FELDER + ["longitude", "latitude"], delimiter=";")
        w.writeheader()
        for r in zeilen:
            w.writerow({**{k: r[k] for k in FELDER}, "longitude": r["_lon"], "latitude": r["_lat"]})

    print(f"{len(zeilen)} Zuege unterwegs, Datenstand {d['datenstand']}")
    for r in zeilen:
        print(f"  {r['zug_nr']:>7}  {r['verspaetung_text']:>9}  {r['von']} -> {r['nach']}  (naechster Halt: {r['naechster_halt']})")


if __name__ == "__main__":
    main()



