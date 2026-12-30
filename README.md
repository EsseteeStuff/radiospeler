# Radiospeler

Een mooie, eenvoudige GUI-radiospeler voor Linux, gemaakt met **Python + GTK3 + GStreamer**.

## Functies

- Vooraf ingestelde radiozenders uit **Nederland, België, Verenigd Koninkrijk, Frankrijk, VS en internationaal**
- **14 Belgische zenders** (o.a. Radio 1 BE, Studio Brussel, MNM, Klara, Radio 2-regionale zenders, Qmusic BE, JOE FM BE, Nostalgie Whatafeeling, Classic 21, La Première, Musiq'3)
- Zoeken/filteren op naam, genre of land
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
| `Esc` | Zoekveld leegmaken |
| `Ctrl+Q` | Afsluiten |

## Belgische zenders zoeken

Typ in het zoekveld bijvoorbeeld `BE` of `België`-landcode (`BE`), een zendergenre (zoals `klassiek` of `pop`) of een zendergebruikernaam zoals `Studio Brussel`.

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
python3 radiospeler.py --minimized         # geminimaliseerd starten (handig met tray)
```

## Configuratie

Instellingen, favorieten en zelf toegevoegde zenders worden opgeslagen in:

```text
~/.config/radiospeler/config.json
```

Een oude `~/.config/radiospeler/stations.json` wordt bij het opstarten automatisch gemigreerd. Nieuwe standaardzenders (zoals de Belgische zenders) worden automatisch toegevoegd aan bestaande configuraties zonder duplicaten.

## Opmerkingen

- Sommige streams kunnen afhankelijk van je locatie/netwerk niet beschikbaar zijn.
- Voor de beste compatibiliteit zijn de "good/bad/ugly" GStreamer-pluginsets aanbevolen.
