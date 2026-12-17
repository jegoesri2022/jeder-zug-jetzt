"""Baustellen/Stoerungen auf dem Schienennetz -> app/baustellen.js (Kartenlayer "Baustellen und Sperrungen").

Quelle: arbeit/lome/out/stoerungsabschnitte.geojson (lome, nur GELESEN, Prototyp). Dort werden gtfs.de-ServiceAlerts
(CC BY-SA 4.0) per Ortsnamen im Meldungstext Abschnitten des DB-InfraGO-Netzes (CC BY 4.0) zugeordnet = Vermutung.
Es gibt keine offene, maschinenlesbare Baustellen-/Sperrungsliste der DB InfraGO (strecken.info hat keine freigegebene API; siehe arbeit/jego/notizen.md).
Deshalb: nur Meldungen, die gtfs.de als ServiceAlert liefert -> nicht vollstaendig, kein amtlicher Sperrungsstand.
Aufruf: python build_baustellen.py
"""
import json
from pathlib import Path

QUELLE = Path(__file__).resolve().parents[2] / "lome" / "out" / "stoerungsabschnitte.geojson"
OUT = Path(__file__).parent / "app" / "baustellen.js"

g = json.loads(QUELLE.read_text(encoding="utf-8"))
feats = []
for f in g["features"]:
    p = f["properties"]
    feats.append({"type": "Feature", "geometry": f["geometry"], "properties": {
        k: p.get(k) for k in ("art", "status", "von", "nach", "laenge_km", "meldung", "beschreibung", "beginn_text", "datenstand_utc", "quelle", "hinweis")}})
stand = max((x["properties"]["datenstand_utc"] or "" for x in feats), default="")
OUT.write_text("window.JZJ_BAU = " + json.dumps({"datenstand_utc": stand, "features": feats}, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
print(len(feats), "Abschnitte, Datenstand", stand, "->", OUT)
