/* Zugnummern (UNBESTAETIGT) – gemeinsam nutzbar. Erzeugt mit build_zugnummern.py (arbeit/jego/zugnummern).
 * Einbinden:  <script src="zugnummern.js"></script>
 * Nutzen:     JZJ_ZUGNUMMERN.nummer(trip_id)  -> "26823" oder null
 *             JZJ_ZUGNUMMERN.text(trip_id)    -> "Zug 26823" bzw. Ersatztext (z. B. Linie)
 * Node/ES:    const Z = require("./zugnummern.js");
 * Hinweis:    Positionen/Nummern sind berechnet bzw. Kandidaten, keine gesicherten Betriebsdaten. */
(function (root) {
  var META = {"quelle": "VRS-GTFS trip_id-Praefix, zugeordnet zu gtfs.de-trip_id (Abfahrt + Starthalt + Ziel)", "status": "unbestaetigt", "hinweis": "Kein belegter DB-Zugnummernbezug. Nur RE1, Betriebstag 2026-12-16. Fehlende trip_id -> null.", "betriebstag": "2026-12-16", "anzahl": 45};
  var NR = {"y3dj": "26802", "hzcj": "26803", "uiz0": "26805", "f6te": "26804", "174z5": "26807", "fqm3": "26850", "4pky": "26806", "175cx": "26855", "gjx5": "26857", "viuo": "26809", "5lz4": "26808", "wzio": "26811", "a0j8": "26810", "10jjj": "26813", "68d6": "26812", "1aif9": "26815", "nyve": "26814", "1afmj": "26817", "17xa6": "26816", "wb85": "26819", "17nqc": "26818", "idh9": "26821", "h9l": "26820", "yinw": "26823", "860": "26822", "1158q": "26825", "793s": "26824", "1a44q": "26854", "8kua": "26827", "8dd": "26826", "4q5c": "26829", "15iy1": "26856", "pqi5": "26828", "18xqp": "26831", "17wr7": "26830", "izo9": "26833", "pts3": "26832", "nyg4": "26835", "wd6g": "26834", "jz3y": "26837", "pyyr": "26836", "qle9": "26839", "zti4": "26838", "14mft": "26841", "vk3l": "26843"};
  var api = {
    meta: META,
    nummern: NR,
    nummer: function (tripId) { return Object.prototype.hasOwnProperty.call(NR, tripId) ? NR[tripId] : null; },
    text: function (tripId, ersatz) { var n = api.nummer(tripId); return n ? "Zug " + n : (ersatz || "Zug (Nr. unbekannt)"); }
  };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.JZJ_ZUGNUMMERN = api;
})(typeof window !== "undefined" ? window : globalThis);
