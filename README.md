# Radiospeler

Een eenvoudige, mooie GUI-radiospeler voor Linux, gemaakt met **Python + GTK3 + GStreamer**.

## Functies

- Vooraf ingestelde populaire radiozenders (NL/UK/FR/US/INT)
- Zoeken/filteren in de zenderlijst
- Afspelen / pauzeren / stoppen
- Volumeregeling
- Toont zendernaam, genre/land en (waar beschikbaar) huidige track-info uit de streammetadata
- Eigen zenders toevoegen en verwijderen (opgeslagen lokaal)
- Donker, modern uiterlijk

## Vereisten

- Python 3
- GTK 3 + PyGObject (`python3-gi`)
- GStreamer 1.0 met `playbin` en plugins voor streams (meestal `gstreamer1.0-plugins-base/good/bad/ugly` afhankelijk van distro)

Op Debian/Ubuntu zijn deze meestal al aanwezig of te installeren met:

```bash
sudo apt install python3-gi gir1.2-gtk-3.0 gir1.2-gstreamer-1.0 \
  gstreamer1.0-plugins-base gstreamer1.0-plugins-good gstreamer1.0-plugins-bad gstreamer1.0-plugins-ugly gstreamer1.0-libav
```

## Starten

```bash
python3 /home/serge/radiospeler/radiospeler.py
```

of direct uitvoerbaar:

```bash
/home/serge/radiospeler/radiospeler.py
```

## Configuratie

Zelf toegevoegde/verwijderde zenders worden opgeslagen in:

```text
~/.config/radiospeler/stations.json
```

Bij de eerste start wordt deze automatisch aangemaakt met de standaardzenders.

## Opmerkingen

- Sommige streams kunnen afhankelijk van je locatie/netwerk niet beschikbaar zijn.
- Voor de beste compatibiliteit zijn de "good/bad/ugly" GStreamer-pluginsets aanbevolen.
