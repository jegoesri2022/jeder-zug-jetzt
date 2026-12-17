"""Holt amtliche Warnungen (Wetter: DWD, Bevoelkerungsschutz: NINA/BBK) fuer einen Korridor und schreibt sie einheitlich.

Quellen (alle oeffentlich, ohne Zugangsdaten, nur lesende Abfragen):
  DWD   WFS  https://maps.dwd.de/geoserver/dwd/ows  Ebene dwd:Warnungen_Landkreise (GeoJSON mit Flaechen)
  NINA  API  https://warnung.bund.de/api31/<anbieter>/mapData.json            Liste je Anbieter
             https://warnung.bund.de/api31/warnings/<id>.json | .geojson      Text und Flaeche je Warnung
  NINA-Anbieter: mowas, katwarn, biwapp, lhp (Hochwasser), police. Der Anbieter 'dwd' liefert dieselben Wetterwarnungen
  wie der DWD-WFS und wird nur mit --mit-nina-dwd mitgenommen.

Aufruf (Python von ArcGIS Pro, isolierter Modus):
    python -I warnungen_holen.py                      einmal holen, Korridor Hamm-Aachen
    python -I warnungen_holen.py --alle               ohne Gebietsfilter
    python -I warnungen_holen.py --bbox 50.6 5.9 51.8 8.0
    python -I warnungen_holen.py --schleife 10        alle 10 Minuten wiederholen (Strg+C beendet)

Ausgabe in out/:
    warnungen_<UTC-Zeit>.geojson   Archivstand dieses Abrufs
    warnungen_aktuell.geojson      immer der letzte Abruf (fuer Karte/Dashboard)
    warnungen_aktuell.csv          dieselben Attribute ohne Geometrie
    meta.json                      Datenstand, Zahl je Quelle, Fehler je Quelle

Regeln (CLAUDE.md §5): Jede Warnung traegt ihre Quelle und den Datenstand. Das sind amtliche Meldungen Dritter, keine
Aussagen der KI. Ein Zusammenhang mit Verspaetungen ist hier NICHT hergestellt, die Gebietsfilterung ist nur ein Rechteck
(Bounding Box) und kann Gebiete einschliessen, die die Strecke gar nicht beruehren."""
import argparse
import csv
import datetime as dt
import json
import logging
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

log = logging.getLogger("warnungen")

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
UA = {"User-Agent": "gis-client"}
TIMEOUT = 60

DWD_WFS = "https://maps.dwd.de/geoserver/dwd/ows"
DWD_LAYER = "dwd:Warnungen_Landkreise"
NINA = "https://warnung.bund.de/api31"
NINA_ANBIETER = {"mowas": "MoWaS", "katwarn": "KATWARN", "biwapp": "BIWAPP", "lhp": "Hochwasserportal", "police": "Polizei"}

DEFAULT_BBOX = (50.6, 5.9, 51.8, 8.0)  # lat_min, lon_min, lat_max, lon_max: Korridor Hamm-Aachen (wie lome)
DEFAULT_LINIE = HERE.parent / "dashboard" / "netz.js"        # Linienweg des RE1 (build_netz.py)
DEFAULT_DASHBOARD = HERE.parent / "dashboard" / "warnungen.js"  # wird vom Dashboard gelesen
SCHWERE = {"Minor": 1, "Moderate": 2, "Severe": 3, "Extreme": 4}
LIZENZ = {
    "DWD": "Deutscher Wetterdienst, Quellenangabe erforderlich (Nutzungsbedingungen DWD Open Data, zu bestaetigen)",
    "NINA": "Bundesamt fuer Bevoelkerungsschutz und Katastrophenhilfe (BBK) bzw. Warnender, Nutzungsbedingungen zu bestaetigen",
}


# ---------- Abruf ----------
def hole_json(url):
    """GET und JSON lesen. Die Dienste liefern UTF-8 ohne Zeichensatz im Header, deshalb wird explizit dekodiert."""
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return json.loads(r.read().decode("utf-8"))


# ---------- Geometrie ----------
def _koordinaten(geom):
    """Alle (lon, lat)-Punkte einer GeoJSON-Geometrie."""
    t, c = geom.get("type"), geom.get("coordinates")
    if t == "Point":
        yield c
    elif t in ("MultiPoint", "LineString"):
        yield from c
    elif t in ("MultiLineString", "Polygon"):
        for teil in c:
            yield from teil
    elif t == "MultiPolygon":
        for poly in c:
            for ring in poly:
                yield from ring
    elif t == "GeometryCollection":
        for g in geom.get("geometries", []):
            yield from _koordinaten(g)


def ausdehnung(geom):
    """(lon_min, lat_min, lon_max, lat_max) oder None."""
    pts = [p for p in _koordinaten(geom) if len(p) >= 2]
    if not pts:
        return None
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def im_rechteck(geom, bbox):
    """True, wenn die Ausdehnung der Geometrie das Rechteck (lat_min, lon_min, lat_max, lon_max) schneidet."""
    ext = ausdehnung(geom) if geom else None
    if ext is None:
        return False
    lat0, lon0, lat1, lon1 = bbox
    return not (ext[2] < lon0 or ext[0] > lon1 or ext[3] < lat0 or ext[1] > lat1)


def vereinige(features):
    """Flaechen mehrerer Features zu einer MultiPolygon-Geometrie. Andere Typen: GeometryCollection."""
    geoms = [f["geometry"] for f in features if f.get("geometry")]
    if not geoms:
        return None
    if all(g["type"] in ("Polygon", "MultiPolygon") for g in geoms):
        polys = []
        for g in geoms:
            polys += [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        return {"type": "MultiPolygon", "coordinates": polys}
    return {"type": "GeometryCollection", "geometries": geoms}


# ---------- Schnitt mit dem Linienweg ----------
def lade_linie(pfad):
    """Linienweg aus dashboard/netz.js (window.JZJ_NETZ = {...};) -> Liste von Pfaden [[lon, lat], ...]. Fehlt die Datei: None."""
    p = Path(pfad)
    if not p.exists():
        return None
    text = p.read_text(encoding="utf-8")
    daten = json.loads(text[text.index("=") + 1:].strip().rstrip(";"))
    return [l["path"] for l in daten["linien"]]


def _im_ring(x, y, ring):
    """Punkt-in-Polygon (Strahlverfahren) fuer einen Ring [[lon, lat], ...]."""
    innen = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            innen = not innen
    return innen


def _ccw(a, b, c):
    return (c[1] - a[1]) * (b[0] - a[0]) - (b[1] - a[1]) * (c[0] - a[0])


def _segmente_kreuzen(a, b, c, d):
    """Echte Kreuzung zweier Strecken a-b und c-d (Beruehrung in einem Endpunkt zaehlt nicht, das deckt der Punkttest ab)."""
    return (_ccw(a, c, d) > 0) != (_ccw(b, c, d) > 0) and (_ccw(a, b, c) > 0) != (_ccw(a, b, d) > 0)


def _polygone(geom):
    t = geom.get("type")
    if t == "Polygon":
        return [geom["coordinates"]]
    if t == "MultiPolygon":
        return geom["coordinates"]
    if t == "GeometryCollection":
        return [p for g in geom["geometries"] for p in _polygone(g)]
    return []


def beruehrt_linie(geom, linien):
    """True, wenn die Warnflaeche (Polygon/MultiPolygon) einen der Linienwege beruehrt: ein Linienpunkt liegt in der Flaeche
    oder eine Linienstrecke kreuzt den Rand. Loecher werden beachtet. Ohne Flaeche: False."""
    if not geom or not linien:
        return False
    for poly in _polygone(geom):
        aussen, loecher = poly[0], poly[1:]
        xs, ys = [p[0] for p in aussen], [p[1] for p in aussen]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        for pfad in linien:
            for i, pt in enumerate(pfad):
                if x0 <= pt[0] <= x1 and y0 <= pt[1] <= y1 and _im_ring(pt[0], pt[1], aussen) \
                        and not any(_im_ring(pt[0], pt[1], h) for h in loecher):
                    return True
                if i == 0:
                    continue
                a = pfad[i - 1]
                if max(a[0], pt[0]) < x0 or min(a[0], pt[0]) > x1 or max(a[1], pt[1]) < y0 or min(a[1], pt[1]) > y1:
                    continue
                for ring in poly:
                    if any(_segmente_kreuzen(a, pt, c, d) for c, d in zip(ring, ring[1:])):
                        return True
    return False


# ---------- Vereinheitlichen ----------
def iso_utc(text):
    """Zeitangabe mit oder ohne Offset -> ISO-Text in UTC ('...Z'). Leer bleibt leer."""
    if not text:
        return None
    d = dt.datetime.fromisoformat(text.replace("Z", "+00:00"))
    if d.tzinfo is None:
        d = d.replace(tzinfo=dt.timezone.utc)
    return d.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def eintrag(quelle, art, wid, ereignis, titel, beschreibung, empfehlung, schwere, dringlichkeit, gebiet,
            beginn, ende, gesendet, geometrie, abruf, lizenz):
    return {
        "type": "Feature",
        "geometry": geometrie,
        "properties": {
            "warn_id": wid,
            "quelle": quelle,                  # DWD | MoWaS | KATWARN | BIWAPP | Hochwasserportal | Polizei
            "art": art,                        # Wetter | Bevoelkerungsschutz | Hochwasser | Polizei
            "ereignis": ereignis,
            "titel": titel,
            "beschreibung": beschreibung,
            "handlungsempfehlung": empfehlung,
            "schwere": schwere,                # Minor | Moderate | Severe | Extreme | None
            "schwere_stufe": SCHWERE.get(schwere, 0),
            "dringlichkeit": dringlichkeit,
            "gebiet": gebiet,
            "beginn_utc": iso_utc(beginn),
            "ende_utc": iso_utc(ende),
            "gesendet_utc": iso_utc(gesendet),
            "abruf_utc": abruf,                # Datenstand dieses Abrufs
            "replay": "nein",
            "datenart": "amtliche Warnung Dritter, keine KI-Aussage, kein Bezug zu Verspaetungen",
            "lizenz": lizenz,
        },
    }


def dwd_normalisieren(feature, abruf):
    p = feature.get("properties", {})
    if p.get("STATUS") not in (None, "Actual"):   # Test- und Uebungsmeldungen nicht uebernehmen
        return None
    return eintrag("DWD", "Wetter", p.get("IDENTIFIER"), p.get("EVENT"), p.get("HEADLINE"), p.get("DESCRIPTION"),
                   p.get("INSTRUCTION"), p.get("SEVERITY"), p.get("URGENCY"), p.get("AREADESC"),
                   p.get("ONSET") or p.get("EFFECTIVE"), p.get("EXPIRES"), p.get("SENT"), feature.get("geometry"),
                   abruf, LIZENZ["DWD"])


def nina_normalisieren(anbieter, eintrag_map, detail, geo, abruf):
    """eintrag_map: Element aus mapData.json, detail: warnings/<id>.json (oder None), geo: .geojson (oder None)."""
    info = (detail or {}).get("info") or [{}]
    info = info[0]
    titel = (eintrag_map.get("i18nTitle") or {}).get("de") or info.get("headline")
    gebiet = "; ".join(a.get("areaDesc", "") for a in info.get("area", []) if a.get("areaDesc")) or None
    art = {"lhp": "Hochwasser", "police": "Polizei"}.get(anbieter, "Bevoelkerungsschutz")
    geometrie = vereinige((geo or {}).get("features", []))
    return eintrag(NINA_ANBIETER[anbieter], art, eintrag_map["id"], info.get("event"), titel, info.get("description"),
                   info.get("instruction"), eintrag_map.get("severity") or info.get("severity"),
                   eintrag_map.get("urgency") or info.get("urgency"), gebiet,
                   info.get("onset") or eintrag_map.get("startDate"), info.get("expires") or eintrag_map.get("expiresDate"),
                   (detail or {}).get("sent") or eintrag_map.get("startDate"), geometrie, abruf, LIZENZ["NINA"])


# ---------- Quellen ----------
def hole_dwd(abruf):
    url = f"{DWD_WFS}?service=WFS&version=2.0.0&request=GetFeature&typeNames={DWD_LAYER}&outputFormat=application/json"
    fc = hole_json(url)
    log.info("DWD: %s Warnungen im Dienst (numberMatched=%s)", len(fc.get("features", [])), fc.get("numberMatched"))
    return [e for e in (dwd_normalisieren(f, abruf) for f in fc.get("features", [])) if e]


def hole_nina(anbieter, abruf):
    liste = hole_json(f"{NINA}/{anbieter}/mapData.json")
    out = []
    for m in liste:
        wid = m["id"]
        detail = geo = None
        try:
            detail = hole_json(f"{NINA}/warnings/{wid}.json")
        except (urllib.error.URLError, ValueError) as e:
            log.warning("NINA %s: Text zu %s nicht lesbar: %s", anbieter, wid, e)
        try:
            geo = hole_json(f"{NINA}/warnings/{wid}.geojson")
        except (urllib.error.URLError, ValueError) as e:
            log.warning("NINA %s: Flaeche zu %s nicht lesbar: %s", anbieter, wid, e)
        out.append(nina_normalisieren(anbieter, m, detail, geo, abruf))
    log.info("NINA %s: %s Warnungen", anbieter, len(out))
    return out


# ---------- Ausgabe ----------
CSV_FELDER = ["warn_id", "quelle", "art", "ereignis", "titel", "schwere", "schwere_stufe", "dringlichkeit", "gebiet",
              "beginn_utc", "ende_utc", "gesendet_utc", "abruf_utc", "replay", "im_rechteck", "beruehrt_linie", "beschreibung", "handlungsempfehlung",
              "datenart", "lizenz"]


def schreibe(features, meta, abruf, dashboard_datei=None):
    OUT.mkdir(exist_ok=True)
    fc = {"type": "FeatureCollection", "name": "warnungen", "datenstand_utc": abruf, "features": features}
    text = json.dumps(fc, ensure_ascii=False)
    if dashboard_datei:
        # als Skriptdatei, damit das Dashboard sie ohne Server-Abruf per <script> laden kann (wie data.js)
        Path(dashboard_datei).write_text("window.JZJ_WARNUNGEN = " + json.dumps({**fc, "meta": meta}, ensure_ascii=False) + ";\n", encoding="utf-8")
    stempel = abruf.replace(":", "").replace("-", "")
    (OUT / f"warnungen_{stempel}.geojson").write_text(text, encoding="utf-8")
    (OUT / "warnungen_aktuell.geojson").write_text(text, encoding="utf-8")
    with open(OUT / "warnungen_aktuell.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FELDER, delimiter=";", extrasaction="ignore")
        w.writeheader()
        for ft in features:
            w.writerow({k: ("" if v is None else str(v).replace("\r", " ").replace("\n", " ")) for k, v in ft["properties"].items()})
    (OUT / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")


def lauf(bbox, alle, mit_nina_dwd, linie=None, dashboard_datei=None):
    """linie: Liste von Pfaden (Linienweg) oder None. Mit Linie zaehlt nur, was den Linienweg beruehrt, sonst das Rechteck."""
    abruf = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    quellen = {"DWD": hole_dwd}
    anbieter = dict(NINA_ANBIETER)
    if mit_nina_dwd:
        anbieter["dwd"] = "DWD (ueber NINA)"
    for a in anbieter:
        quellen["NINA:" + a] = (lambda ab, a=a: hole_nina(a, ab))
    gesamt, fehler, je_quelle = [], {}, {}
    for name, fn in quellen.items():
        try:
            items = fn(abruf)
            je_quelle[name] = {"gesamt": len(items)}
            gesamt += items
        except (urllib.error.URLError, ValueError, KeyError, TimeoutError) as e:
            fehler[name] = f"{type(e).__name__}: {e}"
            log.error("%s: Abruf fehlgeschlagen (%s). Die anderen Quellen laufen weiter.", name, e)
    # Stufe 1: Rechteck (billig). Stufe 2: Schnitt mit dem Linienweg, nur fuer die Treffer aus Stufe 1.
    for f in gesamt:
        p = f["properties"]
        p["im_rechteck"] = "ja" if im_rechteck(f["geometry"], bbox) else "nein"
        if p["im_rechteck"] == "ja" and linie:
            p["beruehrt_linie"] = "ja" if beruehrt_linie(f["geometry"], linie) else "nein"
        else:
            p["beruehrt_linie"] = "nicht geprueft"
    if alle:
        treffer = gesamt
    elif linie:
        treffer = [f for f in gesamt if f["properties"]["beruehrt_linie"] == "ja"]
    else:
        treffer = [f for f in gesamt if f["properties"]["im_rechteck"] == "ja"]
    ohne_geo = sum(1 for f in gesamt if not f["geometry"])
    im_rect = sum(1 for f in gesamt if f["properties"]["im_rechteck"] == "ja")
    for name in je_quelle:
        q = name.split(":")[-1] if name.startswith("NINA:") else name
        je_quelle[name]["im_gebiet"] = sum(1 for f in treffer if f["properties"]["quelle"] in (q, NINA_ANBIETER.get(q), "DWD (ueber NINA)" if q == "dwd" else None))
    meta = {
        "datenstand_utc": abruf,
        "filter": "keiner (--alle)" if alle else (
            {"typ": "Linienweg", "hinweis": "Warnflaeche beruehrt den RE1-Linienweg (Linienpunkt in der Flaeche oder Kreuzung mit dem Rand); "
                                             "Vorfilter Rechteck", "rechteck": list(bbox)} if linie else
            {"typ": "Rechteck", "lat_min": bbox[0], "lon_min": bbox[1], "lat_max": bbox[2], "lon_max": bbox[3],
             "hinweis": "Ausdehnung der Warnflaeche schneidet das Rechteck, nicht die Strecke selbst"}),
        "anzahl_gesamt": len(gesamt),
        "anzahl_im_rechteck": im_rect,
        "anzahl_im_gebiet": len(treffer),
        "ohne_geometrie": ohne_geo,
        "je_quelle": je_quelle,
        "fehler": fehler,
        "hinweis": "Amtliche Warnungen Dritter. Kein Nachweis, dass eine Warnung eine Verspaetung verursacht.",
    }
    schreibe(treffer, meta, abruf, dashboard_datei)
    log.info("Fertig: %s von %s Warnungen im Gebiet, %s Quelle(n) mit Fehler. Datenstand %s", len(treffer), len(gesamt), len(fehler), abruf)
    return meta


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--bbox", nargs=4, type=float, metavar=("LAT_MIN", "LON_MIN", "LAT_MAX", "LON_MAX"), default=DEFAULT_BBOX)
    ap.add_argument("--alle", action="store_true", help="kein Gebietsfilter")
    ap.add_argument("--mit-nina-dwd", action="store_true", help="auch den NINA-Anbieter 'dwd' holen (Duplikate zum DWD-WFS)")
    ap.add_argument("--schleife", type=float, metavar="MINUTEN", help="alle N Minuten wiederholen")
    ap.add_argument("--linie", default=str(DEFAULT_LINIE), help="netz.js mit dem Linienweg (Standard: dashboard/netz.js)")
    ap.add_argument("--nur-rechteck", action="store_true", help="nur Rechteck-Filter, kein Schnitt mit dem Linienweg")
    ap.add_argument("--dashboard-datei", default=str(DEFAULT_DASHBOARD), help="Skriptdatei fuer das Dashboard (Standard: dashboard/warnungen.js)")
    ap.add_argument("--kein-dashboard", action="store_true", help="keine Dashboard-Datei schreiben")
    a = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    linie = None if a.nur_rechteck else lade_linie(a.linie)
    if not a.nur_rechteck and linie is None:
        log.warning("Linienweg %s nicht gefunden (build_netz.py im Dashboard-Ordner ausfuehren), es gilt nur das Rechteck.", a.linie)
    while True:
        lauf(tuple(a.bbox), a.alle, a.mit_nina_dwd, linie, None if a.kein_dashboard else a.dashboard_datei)
        if not a.schleife:
            break
        time.sleep(a.schleife * 60)


if __name__ == "__main__":
    sys.exit(main())
