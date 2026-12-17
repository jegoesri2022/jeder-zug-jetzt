"""Kleine Tests ohne Netzzugriff, im Ordner warnungen/ ausfuehren:  python -m unittest test_warnungen -v
(ohne -I, sonst findet Python das Modul warnungen_holen im selben Ordner nicht)."""
import unittest

import warnungen_holen as w

POLY_KOELN = {"type": "Polygon", "coordinates": [[[6.8, 50.8], [7.1, 50.8], [7.1, 51.0], [6.8, 51.0], [6.8, 50.8]]]}
POLY_HARZ = {"type": "Polygon", "coordinates": [[[10.5, 51.7], [10.9, 51.7], [10.9, 51.9], [10.5, 51.9], [10.5, 51.7]]]}


class Geometrie(unittest.TestCase):
    def test_rechteck_schnitt(self):
        self.assertTrue(w.im_rechteck(POLY_KOELN, w.DEFAULT_BBOX))
        self.assertFalse(w.im_rechteck(POLY_HARZ, w.DEFAULT_BBOX))

    def test_ohne_geometrie_ist_nicht_im_gebiet(self):
        self.assertFalse(w.im_rechteck(None, w.DEFAULT_BBOX))

    def test_vereinigen_zu_multipolygon(self):
        g = w.vereinige([{"geometry": POLY_KOELN}, {"geometry": POLY_HARZ}])
        self.assertEqual(g["type"], "MultiPolygon")
        self.assertEqual(len(g["coordinates"]), 2)


class Linienschnitt(unittest.TestCase):
    # Quadrat 0..10 mit Loch 4..6
    QUADRAT = {"type": "Polygon", "coordinates": [[[0, 0], [10, 0], [10, 10], [0, 10], [0, 0]], [[4, 4], [6, 4], [6, 6], [4, 6], [4, 4]]]}

    def test_punkt_in_flaeche(self):
        self.assertTrue(w.beruehrt_linie(self.QUADRAT, [[[1, 1], [2, 2]]]))

    def test_linie_ausserhalb(self):
        self.assertFalse(w.beruehrt_linie(self.QUADRAT, [[[20, 20], [30, 30]]]))

    def test_kreuzung_ohne_punkt_in_flaeche(self):
        # beide Endpunkte ausserhalb, die Strecke quert das Quadrat
        self.assertTrue(w.beruehrt_linie(self.QUADRAT, [[[-5, 2], [15, 2]]]))

    def test_linie_nur_im_loch(self):
        self.assertFalse(w.beruehrt_linie(self.QUADRAT, [[[4.5, 4.5], [5.5, 5.5]]]))

    def test_ohne_flaeche_oder_linie(self):
        self.assertFalse(w.beruehrt_linie(None, [[[0, 0], [1, 1]]]))
        self.assertFalse(w.beruehrt_linie(self.QUADRAT, None))

    def test_multipolygon(self):
        mp = {"type": "MultiPolygon", "coordinates": [self.QUADRAT["coordinates"], [[[20, 20], [30, 20], [30, 30], [20, 30], [20, 20]]]]}
        self.assertTrue(w.beruehrt_linie(mp, [[[25, 25], [26, 26]]]))


class Zeit(unittest.TestCase):
    def test_offset_wird_utc(self):
        self.assertEqual(w.iso_utc("2026-12-16T19:04:00+01:00"), "2026-12-16T18:04:00Z")

    def test_z_bleibt_utc(self):
        self.assertEqual(w.iso_utc("2026-12-16T16:56:00Z"), "2026-12-16T16:56:00Z")

    def test_leer(self):
        self.assertIsNone(w.iso_utc(None))


class Vereinheitlichen(unittest.TestCase):
    def test_dwd(self):
        f = {"geometry": POLY_KOELN, "properties": {"STATUS": "Actual", "IDENTIFIER": "x", "EVENT": "FROST", "HEADLINE": "Amtliche WARNUNG vor FROST",
             "SEVERITY": "Minor", "URGENCY": "Immediate", "AREADESC": "Stadt Koeln", "ONSET": "2026-12-16T19:00:00Z",
             "EXPIRES": "2026-12-17T09:00:00Z", "SENT": "2026-12-16T16:56:00Z"}}
        e = w.dwd_normalisieren(f, "2026-12-16T17:00:00Z")["properties"]
        self.assertEqual((e["quelle"], e["art"], e["schwere_stufe"], e["replay"]), ("DWD", "Wetter", 1, "nein"))
        self.assertEqual(e["abruf_utc"], "2026-12-16T17:00:00Z")

    def test_dwd_testmeldung_wird_verworfen(self):
        self.assertIsNone(w.dwd_normalisieren({"geometry": None, "properties": {"STATUS": "Test"}}, "x"))

    def test_nina_ohne_detail_bleibt_sichtbar(self):
        e = w.nina_normalisieren("mowas", {"id": "mow.1", "severity": "Severe", "startDate": "2026-12-16T10:00:00+01:00",
                                           "i18nTitle": {"de": "Titel"}}, None, None, "2026-12-16T17:00:00Z")["properties"]
        self.assertEqual((e["titel"], e["schwere_stufe"], e["art"]), ("Titel", 3, "Bevoelkerungsschutz"))
        self.assertIsNone(w.nina_normalisieren("mowas", {"id": "mow.1"}, None, None, "x")["geometry"])

    def test_unbekannte_schwere_ist_null(self):
        self.assertEqual(w.eintrag("A", "B", "i", None, None, None, None, None, None, None, None, None, None, None, "x", "y")["properties"]["schwere_stufe"], 0)


if __name__ == "__main__":
    unittest.main()
