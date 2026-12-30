# Radiospeler

Een mooie, eenvoudige GUI-radiospeler voor Linux, gemaakt met **Python + GTK3 + GStreamer**.

## Functies

- **Uitsluitend Nederlandstalige zenders** uit **Nederland (NL)** en **Nederlandstalig België / Vlaanderen (BE)**:
  - **Nederland (18):** NPO Radio 1, NPO Radio 2, NPO 3FM, NPO Radio 4, NPO Radio 5, FunX, Radio 538, Qmusic, Sky Radio, Radio Veronica, Radio 10, SLAM!, 100% NL, JOE, KINK, Sublime, Arrow Classic Rock, BNR Nieuwsradio
  - **Vlaanderen / Nederlandstalig België (11):** Radio 1 (BE), Studio Brussel, MNM, Klara, Radio 2 Oost-Vlaanderen, Radio 2 West-Vlaanderen, Radio 2 Antwerpen, Radio 2 Limburg, Qmusic BE, JOE FM BE, Nostalgie Whatafeeling
- Zoeken/filteren op naam, genre of land (typ `NL` of `BE`)
- **Favorieten** (★ per zender) en filter “Alle / ★ Favorieten”
- Afspelen / pauzeren / stoppen, vorige/volgende zender
- Volumeregeling + mute-toggle (volume wordt onthouden)
- Toont zendernaam, genre/land en (waar beschikbaar) huidige track-info uit de streammetadata
- Automatische reconnect bij wegvallende verbinding
- Eigen zenders toevoegen en verwijderen (met bevestiging)
- Stream-URL kopiëren naar klembord
- Desktop-launcher (`.desktop`) installeren
- Systeemtray/appindicator en meldingen (indien beschikbaar op het systeem)
- Donker, modern uiterlijk

## Sneltoetsen

| Toets | Actie |
| --- | --- |
| `Spatie` | Afspelen / pauzeren |
| `N` | Volgende zender |
| `P` | Vorige zender |
| `M` | Geluid aan/uit (mute) |
| `Ctrl+F` | Focus op zoekveld |
| `Ctrl+M` | Minimaliseer naar het systeemvak / tray (ook met de `—`-knop rechtsboven) |
| `Esc` | Zoekveld leegmaken |
| `Ctrl+Q` | Afsluiten |

## Minimaliseren naar het systeemvak (tray)

- Klik op de **`—`-knop rechtsboven** (of druk op **`Ctrl+M`**): het venster verdwijnt van de taakbalk, maar **de radio blijft gewoon spelen**.
- Het radio-icoon verschijnt in het **systeemvak / systeem tray** (rechtsboven/rechtsonder je bureaublad, afhankelijk van je desktop).
- Klik op het **tray-icoon** (of kies in het menu van dat icoon **“Venster tonen”**) om het venster weer terug te halen.
- In het tray-menu kun je ook direct **Afspelen/pauzeren**, **Stop** of **Afsluiten** kiezen.
- Als je desktop omgeving geen AppIndicator ondersteunt, valt de knop automatisch terug op normaal minimaliseren naar de taakbalk.

## Zoeken op land

- Typ **`BE`** in het zoekveld om alleen Nederlandstalige Belgische (Vlaamse) zenders te zien.
- Typ **`NL`** om alleen Nederlandse zenders te zien.

## Vereisten

- Python 3
- GTK 3 + PyGObject (`python3-gi`)
- GStreamer 1.0 met `playbin` en plugins voor streams (meestal `gstreamer1.0-plugins-base/good/bad/ugly` afhankelijk van distro)
- Optioneel voor tray & meldingen: `gir1.2-ayatanaappindicator3-0.1` (of `gir1.2-appindicator3-0.1`) en `gir1.2-notify-0.7`

Op Debian/Ubuntu te installeren met:

```bash
sudo apt install python3-gi gir1.2-gtk-3.0 gir1.2-gstreamer-1.0 \
  gir1.2-notify-0.7 gir1.2-ayatanaappindicator3-0.1 \
  gstreamer1.0-plugins-base gstreamer1.0-plugins-good gstreamer1.0-plugins-bad \
  gstreamer1.0-plugins-ugly gstreamer1.0-libav
```

## Starten

```bash
python3 radiospeler.py
```

Opties:

```bash
python3 radiospeler.py --install-desktop   # desktop-launcher installeren
python3 radiospeler.py --minimized         # direct starten in het systeemvak (zonder venster te tonen)
```

## Configuratie

Instellingen, favorieten en zelf toegevoegde zenders worden opgeslagen in:

```text
~/.config/radiospeler/config.json
```

Een oude `~/.config/radiospeler/stations.json` wordt bij het opstarten automatisch gemigreerd. Nieuw toegevoegde standaardzenders worden automatisch aan bestaande configuraties toegevoegd zonder duplicaten. De eerder meegeleverde niet-Nederlandstalige standaardzenders (UK/FR/US/INT en Franstalige RTBF-zenders) worden automatisch verwijderd uit bestaande configuraties; zelf toegevoegde zenders blijven ongemoeid.

## Opmerkingen

- Sommige streams kunnen afhankelijk van je locatie/netwerk niet beschikbaar zijn.
- Voor de beste compatibiliteit zijn de "good/bad/ugly" GStreamer-pluginsets aanbevolen.
