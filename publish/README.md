# Veröffentlichung auf GitHub Pages (ohne Git, Upload im Browser)
Ordner `site/` ist die komplette Website (17 MB, größte Datei `app/umstiege_de.js` 15,7 MB – unter dem Browser-Upload-Limit von 25 MB je Datei).

1. Auf github.com: **New repository** (z. B. `jeder-zug-jetzt`). Sichtbarkeit beachten: GitHub Pages ist bei kostenlosen Konten nur für **öffentliche** Repos möglich.
2. Im leeren Repo: **uploading an existing file** → den **Inhalt** von `site/` hineinziehen (inkl. der versteckten Datei `.nojekyll`, notfalls nach dem Upload per „Add file → Create new file“ mit dem Namen `.nojekyll` anlegen). Ordnerstruktur bleibt erhalten, **Commit changes**.
3. **Settings → Pages → Build and deployment**: Source *Deploy from a branch*, Branch `main`, Ordner `/ (root)` → Save.
4. Nach 1–2 Minuten: `https://<benutzer>.github.io/<repo>/`.
5. Test auf dem iPhone: Seite öffnen, in Safari „Zum Home-Bildschirm“.

Vor dem Veröffentlichen klären (siehe Chat / Doku): VRS-Lizenz, interne Namen in der App (Sandbox-Adresse, App-ID), Zustimmung des Teams.

## Live-Daten (Anmeldung per SSO)
Die App liest den Velocity-Stream der Sandbox. Das geht **nur mit Anmeldung** an der ArcGIS-Online-Organisation (Team-Konten); Außenstehende sehen weiter nur die Momentaufnahme. Es werden **keine Tokens oder Passwörter** in die Seite geschrieben, die Anmeldung läuft im Browser per OAuth.
1. Nach dem ersten Veröffentlichen die Adresse `https://<benutzer>.github.io/<repo>/app/` in der OAuth-App eintragen: Portal → Item „JZJ Zuege-App localhost:5173 (jego)“ → Einstellungen → Anwendung → Redirect-URIs (mit und ohne `/` am Ende). Alternativ `redirect_uri_ergaenzen.py` (UNGETESTET).
2. App immer über `.../app/` öffnen (die App entfernt `index.html` selbst aus der Adresse, damit die Redirect-URI passt).
3. Auf der Seite „Live-Stream verbinden (SSO)“ → anmelden. Nicht getestet: SSO-Weiterleitung, Stream-Ereignisse, DB-Netz-Layer; der erste Test findet auf der veröffentlichten Seite statt.
Hinweis: Das Stream-Layer-Item muss für die angemeldeten Nutzer freigegeben sein (Team-Gruppe).
