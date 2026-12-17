"""Veroeffentlicht zuege_unterwegs.geojson als gehosteten Feature Layer in ArcGIS Online. (UNGETESTET)

Aufruf (mit dem Python von ArcGIS Pro, Pro muss bei ArcGIS Online angemeldet sein):
    python -I publish_zuege.py [Gruppen-ID der Team-Gruppe]

Anmeldung: GIS("pro") nutzt die Anmeldung von ArcGIS Pro. Es werden keine Zugangsdaten in Dateien
gespeichert. Der Skriptaufbau folgt der ArcGIS API for Python (content.add / publish); der passende
Esri-Skill stand in dieser Sitzung nicht zur Verfuegung, daher vor Nutzung pruefen.
Hinweis: Vorhandenes Item gleichen Titels wird NICHT ueberschrieben, sondern das Skript bricht ab.
"""
import sys
from pathlib import Path

from arcgis.gis import GIS

HERE = Path(__file__).resolve().parent
TITEL = "RE1 Zuege unterwegs (Replay, berechnet)"


def main(gruppe=None):
    gis = GIS("pro")
    print("Angemeldet als", gis.users.me.username)

    vorhanden = gis.content.search(f'title:"{TITEL}" AND owner:{gis.users.me.username}')
    if vorhanden:
        sys.exit(f"Item '{TITEL}' existiert bereits ({vorhanden[0].id}). Bitte dort aktualisieren oder umbenennen.")

    item = gis.content.add({
        "title": TITEL,
        "type": "GeoJson",
        "tags": ["JZJ-Hackathon", "RE1", "Replay"],
        "snippet": "Berechnete Zugpositionen RE1 (keine GPS-Messung), Momentaufnahme; Zugnummer = VRS-trip_id-Praefix, unbestaetigt.",
    }, data=str(HERE / "zuege_unterwegs.geojson"))

    layer_item = item.publish()
    print("Feature Layer:", layer_item.homepage)

    if gruppe:
        layer_item.share(groups=[gruppe])
        print("Mit Gruppe geteilt:", gruppe)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
