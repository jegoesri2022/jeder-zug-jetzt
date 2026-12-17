"""Zugnummern als JavaScript fuer alle (zugnummern.js).

Quelle: arbeit/jego/experience/app/nummern.js (trip_id gtfs.de -> Nummer). Die Nummer ist das Praefix der VRS-trip_id
(z. B. "26802-1001-..."); die Zuordnung zur gtfs.de-Fahrt erfolgte ueber Abfahrtszeit + Starthalt + Ziel (45 von 51 RE1-Fahrten).
Die Bedeutung der Nummer ist UNBESTAETIGT (keine echte DB-Zugnummer belegt). Nur RE1, Betriebstag 16.12.2026.
Aufruf: python build_zugnummern.py
"""
import json, re
from pathlib import Path

HERE = Path(__file__).parent
QUELLE = HERE.parent / "experience" / "app" / "nummern.js"
nr = json.loads(re.search(r"=\s*(\{.*\})\s*;", QUELLE.read_text(encoding="utf-8"), re.S).group(1))
meta = {
    "quelle": "VRS-GTFS trip_id-Praefix, zugeordnet zu gtfs.de-trip_id (Abfahrt + Starthalt + Ziel)",
    "status": "unbestaetigt",
    "hinweis": "Kein belegter DB-Zugnummernbezug. Nur RE1, Betriebstag 2026-12-16. Fehlende trip_id -> null.",
    "betriebstag": "2026-12-16",
    "anzahl": len(nr),
}
js = f'''/* Zugnummern (UNBESTAETIGT) – gemeinsam nutzbar. Erzeugt mit build_zugnummern.py (arbeit/jego/zugnummern).
 * Einbinden:  <script src="zugnummern.js"></script>
 * Nutzen:     JZJ_ZUGNUMMERN.nummer(trip_id)  -> "26823" oder null
 *             JZJ_ZUGNUMMERN.text(trip_id)    -> "Zug 26823" bzw. Ersatztext (z. B. Linie)
 * Node/ES:    const Z = require("./zugnummern.js");
 * Hinweis:    Positionen/Nummern sind berechnet bzw. Kandidaten, keine gesicherten Betriebsdaten. */
(function (root) {{
  var META = {json.dumps(meta, ensure_ascii=False)};
  var NR = {json.dumps(nr, ensure_ascii=False)};
  var api = {{
    meta: META,
    nummern: NR,
    nummer: function (tripId) {{ return Object.prototype.hasOwnProperty.call(NR, tripId) ? NR[tripId] : null; }},
    text: function (tripId, ersatz) {{ var n = api.nummer(tripId); return n ? "Zug " + n : (ersatz || "Zug (Nr. unbekannt)"); }}
  }};
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.JZJ_ZUGNUMMERN = api;
}})(typeof window !== "undefined" ? window : globalThis);
'''
(HERE / "zugnummern.js").write_text(js, encoding="utf-8")
print(len(nr), "Nummern ->", HERE / "zugnummern.js")
