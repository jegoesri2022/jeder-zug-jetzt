"""Redirect-URI der eigenen OAuth-App (Sandbox) ergaenzen, damit die Anmeldung auch von GitHub Pages funktioniert.
STATUS: UNGETESTET (item.register() mit erweiterter Liste; ob das bestehende Item sauber aktualisiert wird, ist nicht geprueft).
Sicherer Weg: im Portal: Item "JZJ Zuege-App localhost:5173 (jego)" > Einstellungen > Anwendung > Redirect-URIs > hinzufuegen.
Voraussetzung: ArcGIS Pro mit Anmeldung an der Sandbox (SSO). Keine Zugangsdaten in dieser Datei.
Aufruf: python redirect_uri_ergaenzen.py https://<benutzer>.github.io/<repo>/app/
"""
import sys
from arcgis.gis import GIS

ITEM_ID = "2fe1200f56c94ef589a5ca2e23cbcd3f"
neu = sys.argv[1].rstrip() if len(sys.argv) > 1 else None
if not neu or not neu.startswith("https://") or not neu.endswith("/app/"):
    sys.exit("Bitte die Seiten-URL der App angeben, z. B. https://<benutzer>.github.io/<repo>/app/")
gis = GIS("pro")
item = gis.content.get(ITEM_ID)
alt = list((item.app_info or {}).get("redirect_uris", []))
liste = alt + [u for u in (neu, neu.rstrip("/")) if u not in alt]
print("bisher:", alt, "\nneu:", liste)
if input("Eintragen? (ja/nein) ").strip().lower() == "ja":
    r = item.register(app_type="browser", redirect_uris=liste)
    print("redirect_uris jetzt:", r.get("redirect_uris"))
