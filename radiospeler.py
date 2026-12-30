#!/usr/bin/env python3
"""Radiospeler - een mooie GUI-radiospeler voor Linux (GTK3 + GStreamer)."""

import json
import os
import signal
import sys
from datetime import datetime
from pathlib import Path

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("Gst", "1.0")
from gi.repository import Gdk, GLib, Gst, Gtk, Pango

# Optional integrations
APP_INDICATOR = None
for _name, _ver in (("AyatanaAppIndicator3", "0.1"), ("AppIndicator3", "0.1")):
    try:
        gi.require_version(_name, _ver)
        APP_INDICATOR = __import__(f"gi.repository.{_name}", fromlist=["Indicator"])
        break
    except Exception:
        APP_INDICATOR = None

try:
    gi.require_version("Notify", "0.7")
    from gi.repository import Notify
except Exception:
    Notify = None

APP_NAME = "Radiospeler"
APP_ID = "radiospeler"
APP_DIR = Path(__file__).resolve().parent
CONFIG_DIR = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "radiospeler"
CONFIG_FILE = CONFIG_DIR / "config.json"
LEGACY_STATIONS_FILE = CONFIG_DIR / "stations.json"

DEFAULT_STATIONS = [
    {"name": "NPO Radio 1", "url": "https://icecast.omroep.nl/radio1-bb-mp3", "genre": "Nieuws & actualiteit", "country": "NL"},
    {"name": "NPO Radio 2", "url": "https://icecast.omroep.nl/radio2-bb-mp3", "genre": "Pop & classics", "country": "NL"},
    {"name": "NPO 3FM", "url": "https://icecast.omroep.nl/3fm-bb-mp3", "genre": "Pop & alternative", "country": "NL"},
    {"name": "NPO Radio 4", "url": "https://icecast.omroep.nl/radio4-bb-mp3", "genre": "Klassiek", "country": "NL"},
    {"name": "NPO Radio 5", "url": "https://icecast.omroep.nl/radio5-bb-mp3", "genre": "Evergreens", "country": "NL"},
    {"name": "FunX", "url": "https://icecast.omroep.nl/funx-bb-mp3", "genre": "Urban", "country": "NL"},
    {"name": "Radio 538", "url": "https://playerservices.streamtheworld.com/api/livestream-redirect/RADIO538.mp3", "genre": "Pop", "country": "NL"},
    {"name": "Qmusic", "url": "https://stream.qmusic.nl/qmusic/mp3", "genre": "Pop", "country": "NL"},
    {"name": "Sky Radio", "url": "https://playerservices.streamtheworld.com/api/livestream-redirect/SKYRADIO.mp3", "genre": "Pop & hits", "country": "NL"},
    {"name": "Radio Veronica", "url": "https://playerservices.streamtheworld.com/api/livestream-redirect/VERONICA.mp3", "genre": "Pop rock", "country": "NL"},
    {"name": "Radio 10", "url": "https://playerservices.streamtheworld.com/api/livestream-redirect/RADIO10.mp3", "genre": "Hits van vroeger", "country": "NL"},
    {"name": "SLAM!", "url": "https://stream.slam.nl/slam", "genre": "Dance & pop", "country": "NL"},
    {"name": "100% NL", "url": "https://stream.100p.nl/100pctnl.mp3", "genre": "Nederlandstalig", "country": "NL"},
    {"name": "JOE", "url": "https://stream.joe.nl/joe/mp3", "genre": "Guilty pleasures", "country": "NL"},
    {"name": "KINK", "url": "https://playerservices.streamtheworld.com/api/livestream-redirect/KINK.mp3", "genre": "Alternative rock", "country": "NL"},
    {"name": "Sublime", "url": "https://playerservices.streamtheworld.com/api/livestream-redirect/SUBLIME.mp3", "genre": "Soul & funk", "country": "NL"},
    {"name": "Arrow Classic Rock", "url": "https://stream.player.arrow.nl/arrow", "genre": "Classic rock", "country": "NL"},
    {"name": "BNR Nieuwsradio", "url": "https://stream.bnr.nl/bnr_mp3_128_20", "genre": "Zakelijk nieuws", "country": "NL"},
    # Nederlandstalige Belgische zenders (Vlaams)
    {"name": "Radio 1 (BE)", "url": "https://icecast.vrtcdn.be/radio1-high.mp3", "genre": "Nieuws & cultuur", "country": "BE"},
    {"name": "Studio Brussel", "url": "https://icecast.vrtcdn.be/stubru-high.mp3", "genre": "Alternative & pop", "country": "BE"},
    {"name": "MNM", "url": "https://icecast.vrtcdn.be/mnm-high.mp3", "genre": "Pop & hits", "country": "BE"},
    {"name": "Klara", "url": "https://icecast.vrtcdn.be/klara-high.mp3", "genre": "Klassiek", "country": "BE"},
    {"name": "Radio 2 Oost-Vlaanderen", "url": "https://icecast.vrtcdn.be/ra2ovl-high.mp3", "genre": "Pop & regionaal", "country": "BE"},
    {"name": "Radio 2 West-Vlaanderen", "url": "https://icecast.vrtcdn.be/ra2wvl-high.mp3", "genre": "Pop & regionaal", "country": "BE"},
    {"name": "Radio 2 Antwerpen", "url": "https://icecast.vrtcdn.be/ra2ant-high.mp3", "genre": "Pop & regionaal", "country": "BE"},
    {"name": "Radio 2 Limburg", "url": "https://icecast.vrtcdn.be/ra2lim-high.mp3", "genre": "Pop & regionaal", "country": "BE"},
    {"name": "Qmusic BE", "url": "https://icecast-qmusicbe-cdp.triple-it.nl/qmusic.mp3", "genre": "Pop", "country": "BE"},
    {"name": "JOE FM BE", "url": "https://icecast-qmusicbe-cdp.triple-it.nl/joe.mp3", "genre": "Guilty pleasures", "country": "BE"},
    {"name": "Nostalgie Whatafeeling", "url": "https://playerservices.streamtheworld.com/api/livestream-redirect/NOSTALGIEWHATAFEELING.mp3", "genre": "Retro & hits", "country": "BE"},
]

# Vroeger standaard ingestelde niet-Nederlandstalige zenders die verwijderd zijn.
# Worden bij het opstarten ook uit bestaande config.json verwijderd.
REMOVED_DEFAULT_URLS = {
    "http://stream.live.vc.bbcmedia.co.uk/bbc_radio_one",
    "http://stream.live.vc.bbcmedia.co.uk/bbc_radio_two",
    "https://icecast.radiofrance.fr/franceinter-midfi.mp3",
    "https://icecast.radiofrance.fr/fip-midfi.mp3",
    "https://kexp-mp3-128.streamguys1.com/kexp128.mp3",
    "https://stream.nightride.fm/nightride.m4a",
    "https://ice1.somafm.com/groovesalad-128-mp3",
    "https://radios.rtbf.be/classic21-128.mp3",
    "https://radios.rtbf.be/laprem1ere-128.mp3",
    "https://radios.rtbf.be/musiq3-128.mp3",
}

CSS = """
window, .main-window {
    background: #0f1720;
}
.header-bar {
    background: linear-gradient(to bottom, #182633, #14212c);
    color: #f3f6f8;
    border-bottom: 1px solid #243447;
    padding: 10px 14px;
}
.app-title {
    font-size: 20px;
    font-weight: 700;
    color: #f3f6f8;
}
.app-subtitle {
    font-size: 11px;
    color: #8ea3b5;
}
.sidebar {
    background: #111a22;
    border-right: 1px solid #243447;
}
.search-entry {
    margin: 10px 10px 6px 10px;
    padding: 8px 10px;
    border-radius: 8px;
    background: #1a2732;
    color: #f3f6f8;
    border: 1px solid #2b3d4d;
    caret-color: #66c2ff;
}
.search-entry:focus {
    border-color: #3ea6ff;
}
.filter-box {
    margin: 0 10px 8px 10px;
}
.filter-btn {
    background: #18242f;
    color: #b7c8d6;
    border: 1px solid #2a3b49;
    border-radius: 6px;
    padding: 4px 8px;
    font-size: 11px;
}
.filter-btn:checked, .filter-btn.active-filter {
    background: #21445f;
    color: #f2f8fb;
    border-color: #3a7ca8;
}
.station-list {
    background: #111a22;
}
.station-list row {
    padding: 0;
    border-bottom: 1px solid #1b2833;
}
.station-list row:selected {
    background: #1e3a52;
}
.station-row {
    padding: 9px 10px;
}
.station-name {
    color: #eef4f8;
    font-size: 13px;
    font-weight: 600;
}
.station-meta {
    color: #8ea3b5;
    font-size: 11px;
}
.star-btn {
    background: transparent;
    border: none;
    color: #6f8596;
    padding: 2px 6px;
    font-size: 15px;
    min-width: 28px;
}
.star-btn:hover {
    color: #ffd36a;
    background: rgba(255,255,255,0.03);
}
.star-btn.fav {
    color: #ffcc4d;
}
.now-playing-card {
    background: #15202b;
    border: 1px solid #243447;
    border-radius: 14px;
    margin: 18px;
    padding: 22px;
}
.np-label {
    color: #7fd0a5;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1px;
}
.np-station {
    color: #f5f8fa;
    font-size: 30px;
    font-weight: 700;
    margin-top: 6px;
}
.np-meta {
    color: #9bb0c1;
    font-size: 13px;
    margin-top: 4px;
}
.np-track {
    color: #d7e6f2;
    font-size: 13px;
    margin-top: 14px;
    padding: 10px 12px;
    background: #101920;
    border-radius: 8px;
    border: 1px solid #223242;
}
.control-bar {
    background: #15202b;
    border-top: 1px solid #243447;
    padding: 10px 14px;
}
.play-button {
    min-width: 48px;
    min-height: 48px;
    border-radius: 24px;
    background: #2ea86a;
    color: white;
    border: none;
    font-size: 16px;
    font-weight: 700;
    padding: 0;
}
.play-button:hover {
    background: #38bd78;
}
.play-button:disabled {
    background: #3a4a56;
    color: #97a8b5;
}
.stop-button, .icon-button {
    min-width: 38px;
    min-height: 38px;
    border-radius: 19px;
    background: #243447;
    color: #e8eef2;
    border: 1px solid #34495b;
    padding: 0;
}
.stop-button:hover, .icon-button:hover {
    background: #2d4156;
}
.minimize-button {
    min-width: 34px;
    min-height: 34px;
    border-radius: 17px;
    background: #1e2d3a;
    color: #d7e6f2;
    border: 1px solid #34495b;
    padding: 0;
    font-size: 14px;
    font-weight: 700;
}
.minimize-button:hover {
    background: #2b4256;
}
.status-label {
    color: #9bb0c1;
    font-size: 12px;
}
.volume-label {
    color: #9bb0c1;
    font-size: 12px;
}
.action-button {
    background: #243447;
    color: #e8eef2;
    border: 1px solid #34495b;
    border-radius: 8px;
    padding: 6px 10px;
}
.action-button:hover {
    background: #2d4156;
}
.danger-button {
    background: #5a2a2a;
    color: #ffecec;
    border: 1px solid #7a3a3a;
    border-radius: 8px;
    padding: 6px 10px;
}
.danger-button:hover {
    background: #6a3333;
}
.hint {
    color: #7f95a8;
    font-size: 11px;
    padding: 8px 12px;
}
.pill {
    background: #1b2a36;
    color: #a9c0d1;
    border-radius: 10px;
    padding: 3px 8px;
    font-size: 10px;
    border: 1px solid #2a3b49;
}
scrolledwindow {
    background: #111a22;
}
"""


def station_key(station):
    return f"{station.get('name','').strip()}|||{station.get('url','').strip()}"


def station_meta(station):
    parts = [p for p in [station.get("genre", ""), station.get("country", "")] if p]
    return " · ".join(parts) if parts else "Radiozender"


def clean_station(item):
    if not isinstance(item, dict):
        return None
    name = str(item.get("name", "")).strip()
    url = str(item.get("url", "")).strip()
    if not name or not url:
        return None
    return {
        "name": name,
        "url": url,
        "genre": str(item.get("genre", "")).strip(),
        "country": str(item.get("country", "")).strip(),
    }


class ConfigStore:
    def __init__(self):
        self.data = {
            "volume": 80,
            "last_station": None,
            "favorites": [],
            "stations": list(DEFAULT_STATIONS),
            "show_favorites_only": False,
        }

    def load(self):
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        source = None
        if CONFIG_FILE.exists():
            source = CONFIG_FILE
        elif LEGACY_STATIONS_FILE.exists():
            source = LEGACY_STATIONS_FILE

        if source:
            try:
                raw = json.loads(source.read_text(encoding="utf-8"))
                if isinstance(raw, list):
                    # legacy format: just stations list
                    stations = [s for s in (clean_station(x) for x in raw) if s]
                    if stations:
                        self.data["stations"] = stations
                elif isinstance(raw, dict):
                    stations = raw.get("stations", self.data["stations"])
                    if isinstance(stations, list):
                        cleaned = [s for s in (clean_station(x) for x in stations) if s]
                        if cleaned:
                            self.data["stations"] = cleaned
                    vol = raw.get("volume", self.data["volume"])
                    if isinstance(vol, (int, float)):
                        self.data["volume"] = max(0, min(100, int(vol)))
                    last = raw.get("last_station")
                    if isinstance(last, str) and last.strip():
                        self.data["last_station"] = last.strip()
                    favs = raw.get("favorites", [])
                    if isinstance(favs, list):
                        self.data["favorites"] = [str(x) for x in favs if isinstance(x, str)]
                    self.data["show_favorites_only"] = bool(raw.get("show_favorites_only", False))
            except Exception:
                pass

        # Verwijder eerder verwijderde niet-Nederlandstalige standaardzenders uit bestaande configs
        self.data["stations"] = [
            s for s in self.data["stations"] if s.get("url") not in REMOVED_DEFAULT_URLS
        ]

        # Voeg nieuwe standaardzenders toe aan bestaande gebruikersconfiguraties (zonder duplicaten)
        existing_urls = {s.get("url") for s in self.data["stations"]}
        existing_names = {s.get("name") for s in self.data["stations"]}
        for default in DEFAULT_STATIONS:
            if default["url"] not in existing_urls and default["name"] not in existing_names:
                self.data["stations"].append(dict(default))
                existing_urls.add(default["url"])
                existing_names.add(default["name"])

        # Ruim favorieten op die naar niet-bestaande zenders verwijzen
        valid_keys = {station_key(s) for s in self.data["stations"]}
        self.data["favorites"] = [k for k in self.data.get("favorites", []) if k in valid_keys]

        self.save()
        return self

    def save(self):
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        CONFIG_FILE.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")

    @property
    def stations(self):
        return self.data["stations"]

    @stations.setter
    def stations(self, value):
        self.data["stations"] = value

    @property
    def favorites(self):
        return set(self.data.get("favorites", []))

    def is_favorite(self, station):
        return station_key(station) in self.favorites

    def toggle_favorite(self, station):
        favs = set(self.data.get("favorites", []))
        key = station_key(station)
        if key in favs:
            favs.remove(key)
        else:
            favs.add(key)
        self.data["favorites"] = sorted(favs)
        self.save()
        return key in favs

    def set_volume(self, volume):
        self.data["volume"] = max(0, min(100, int(volume)))
        self.save()

    def set_last_station(self, station):
        self.data["last_station"] = station_key(station) if station else None
        self.save()

    def set_show_favorites_only(self, value):
        self.data["show_favorites_only"] = bool(value)
        self.save()


class AddStationDialog(Gtk.Dialog):
    def __init__(self, parent):
        super().__init__(title="Zender toevoegen", transient_for=parent, flags=0)
        self.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL, Gtk.STOCK_ADD, Gtk.ResponseType.OK)
        self.set_default_size(460, 240)
        self.set_modal(True)

        box = self.get_content_area()
        box.set_spacing(8)
        box.set_margin_top(12)
        box.set_margin_bottom(12)
        box.set_margin_start(12)
        box.set_margin_end(12)

        grid = Gtk.Grid(column_spacing=10, row_spacing=10)
        box.add(grid)

        labels = ["Naam", "Stream-URL", "Genre (optioneel)", "Land (optioneel)"]
        self.entries = []
        for i, text in enumerate(labels):
            lbl = Gtk.Label(label=text, xalign=0)
            entry = Gtk.Entry()
            entry.set_hexpand(True)
            if i == 1:
                entry.set_placeholder_text("https://...")
            grid.attach(lbl, 0, i, 1, 1)
            grid.attach(entry, 1, i, 1, 1)
            self.entries.append(entry)

        hint = Gtk.Label(label="Tip: gebruik een directe stream-URL (mp3/aac).", xalign=0)
        hint.get_style_context().add_class("station-meta")
        box.pack_start(hint, False, False, 4)
        self.show_all()

    def get_station(self):
        name, url, genre, country = [e.get_text().strip() for e in self.entries]
        if not name or not url:
            return None
        return {"name": name, "url": url, "genre": genre, "country": country}


class RadioPlayerWindow(Gtk.Window):
    def __init__(self, config):
        super().__init__(title=APP_NAME)
        self.config = config
        self.set_default_size(1020, 680)
        self.set_position(Gtk.WindowPosition.CENTER)

        self.stations = list(config.stations)
        self.filtered = list(self.stations)
        self.current_station = None
        self.current_track = None
        self.playing = False
        self.user_stop = False
        self._reconnect_source = None
        self._suppress_volume_save = False

        self._build_ui()
        self._build_player()
        self._apply_css()
        self._setup_indicator()
        self._populate_stations()
        self._restore_last_station()
        self._update_now_playing(self.current_station)

        if self.current_station is None and self.filtered:
            self.station_list.select_row(self.station_list.get_row_at_index(0))

        # Handle Ctrl+C gracefully
        signal.signal(signal.SIGINT, signal.SIG_DFL)

    def _apply_css(self):
        provider = Gtk.CssProvider()
        provider.load_from_data(CSS.encode("utf-8"))
        screen = Gdk.Screen.get_default()
        Gtk.StyleContext.add_provider_for_screen(
            screen, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

    def _build_ui(self):
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        root.get_style_context().add_class("main-window")
        self.add(root)

        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        header.get_style_context().add_class("header-bar")
        root.pack_start(header, False, False, 0)

        title_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        title = Gtk.Label(label="📻  Radiospeler", xalign=0)
        title.get_style_context().add_class("app-title")
        subtitle = Gtk.Label(label="Je favoriete radiozenders, één klik verwijderd", xalign=0)
        subtitle.get_style_context().add_class("app-subtitle")
        title_box.pack_start(title, False, False, 0)
        title_box.pack_start(subtitle, False, False, 0)
        header.pack_start(title_box, True, True, 0)

        self.count_label = Gtk.Label(label="")
        self.count_label.get_style_context().add_class("pill")
        header.pack_end(self.count_label, False, False, 0)

        self.clock_label = Gtk.Label(label="")
        self.clock_label.get_style_context().add_class("app-subtitle")
        header.pack_end(self.clock_label, False, False, 8)
        self._tick_clock()
        GLib.timeout_add_seconds(30, self._tick_clock)

        self.minimize_btn = Gtk.Button(label="—")
        self.minimize_btn.get_style_context().add_class("minimize-button")
        self.minimize_btn.set_tooltip_text("Minimaliseer naar het systeemvak / tray (Ctrl+M)")
        self.minimize_btn.connect("clicked", self.on_minimize)
        header.pack_end(self.minimize_btn, False, False, 0)

        self._iconified = False
        self.connect("window-state-event", self._on_window_state)

        paned = Gtk.Paned(orientation=Gtk.Orientation.HORIZONTAL)
        paned.set_position(340)
        root.pack_start(paned, True, True, 0)

        # Sidebar
        sidebar = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        sidebar.get_style_context().add_class("sidebar")
        paned.pack1(sidebar, False, False)

        self.search_entry = Gtk.SearchEntry()
        self.search_entry.set_placeholder_text("Zoek zender, genre of land...")
        self.search_entry.get_style_context().add_class("search-entry")
        self.search_entry.connect("search-changed", self.on_search_changed)
        sidebar.pack_start(self.search_entry, False, False, 0)

        filter_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        filter_box.get_style_context().add_class("filter-box")
        sidebar.pack_start(filter_box, False, False, 0)

        self.filter_all_btn = Gtk.ToggleButton(label="Alle")
        self.filter_all_btn.get_style_context().add_class("filter-btn")
        self.filter_all_btn.set_active(not self.config.data.get("show_favorites_only", False))
        self.filter_all_btn.connect("toggled", self.on_filter_toggled, "all")
        filter_box.pack_start(self.filter_all_btn, True, True, 0)

        self.filter_fav_btn = Gtk.ToggleButton(label="★ Favorieten")
        self.filter_fav_btn.get_style_context().add_class("filter-btn")
        self.filter_fav_btn.set_active(bool(self.config.data.get("show_favorites_only", False)))
        self.filter_fav_btn.connect("toggled", self.on_filter_toggled, "fav")
        filter_box.pack_start(self.filter_fav_btn, True, True, 0)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scrolled.set_vexpand(True)
        sidebar.pack_start(scrolled, True, True, 0)

        self.station_list = Gtk.ListBox()
        self.station_list.get_style_context().add_class("station-list")
        self.station_list.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.station_list.connect("row-activated", self.on_row_activated)
        self.station_list.connect("row-selected", self.on_row_selected)
        scrolled.add(self.station_list)

        actions = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        actions.set_margin_top(8)
        actions.set_margin_bottom(10)
        actions.set_margin_start(10)
        actions.set_margin_end(10)
        sidebar.pack_start(actions, False, False, 0)

        add_btn = Gtk.Button(label="＋ Toevoegen")
        add_btn.get_style_context().add_class("action-button")
        add_btn.connect("clicked", self.on_add_station)
        actions.pack_start(add_btn, True, True, 0)

        remove_btn = Gtk.Button(label="Verwijder")
        remove_btn.get_style_context().add_class("danger-button")
        remove_btn.connect("clicked", self.on_remove_station)
        actions.pack_start(remove_btn, False, False, 0)

        hint = Gtk.Label(label="Tip: dubbelklik om af te spelen • klik op ★ voor favoriet • spatie = play/pauze.", xalign=0)
        hint.get_style_context().add_class("hint")
        hint.set_line_wrap(True)
        sidebar.pack_start(hint, False, False, 0)

        # Main area
        main = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        paned.pack2(main, True, False)

        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        card.get_style_context().add_class("now-playing-card")
        main.pack_start(card, False, False, 0)

        top_line = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        card.pack_start(top_line, False, False, 0)

        np_label = Gtk.Label(label="NU AAN HET AFSPELEN", xalign=0)
        np_label.get_style_context().add_class("np-label")
        top_line.pack_start(np_label, True, True, 0)

        self.fav_toggle_btn = Gtk.Button(label="☆")
        self.fav_toggle_btn.get_style_context().add_class("star-btn")
        self.fav_toggle_btn.set_tooltip_text("Markeer als favoriet")
        self.fav_toggle_btn.connect("clicked", self.on_toggle_favorite_current)
        top_line.pack_end(self.fav_toggle_btn, False, False, 0)

        self.np_station = Gtk.Label(label="Geen zender geselecteerd", xalign=0)
        self.np_station.get_style_context().add_class("np-station")
        self.np_station.set_ellipsize(Pango.EllipsizeMode.END)
        card.pack_start(self.np_station, False, False, 0)

        self.np_meta = Gtk.Label(label="Kies een zender uit de lijst", xalign=0)
        self.np_meta.get_style_context().add_class("np-meta")
        self.np_meta.set_ellipsize(Pango.EllipsizeMode.END)
        card.pack_start(self.np_meta, False, False, 0)

        self.np_track = Gtk.Label(label="🎵  Wacht op zenderinformatie...", xalign=0)
        self.np_track.get_style_context().add_class("np-track")
        self.np_track.set_ellipsize(Pango.EllipsizeMode.END)
        self.np_track.set_selectable(True)
        card.pack_start(self.np_track, False, False, 0)

        # Quick actions
        quick = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        quick.set_margin_start(18)
        quick.set_margin_end(18)
        main.pack_start(quick, False, False, 0)

        self.play_selected_btn = Gtk.Button(label="Speel geselecteerde zender")
        self.play_selected_btn.get_style_context().add_class("action-button")
        self.play_selected_btn.connect("clicked", self.on_play_selected)
        quick.pack_start(self.play_selected_btn, False, False, 0)

        copy_btn = Gtk.Button(label="Kopieer stream-URL")
        copy_btn.get_style_context().add_class("action-button")
        copy_btn.connect("clicked", self.on_copy_url)
        quick.pack_start(copy_btn, False, False, 0)

        spacer = Gtk.Box()
        main.pack_start(spacer, True, True, 0)

        info = Gtk.Label(
            label="Ondersteunt MP3/AAC-streams via GStreamer. Favorieten en volume worden automatisch onthouden.",
            xalign=0,
        )
        info.set_margin_start(22)
        info.set_margin_end(22)
        info.set_margin_bottom(12)
        info.set_line_wrap(True)
        info.get_style_context().add_class("station-meta")
        main.pack_start(info, False, False, 0)

        # Control bar
        controls = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        controls.get_style_context().add_class("control-bar")
        root.pack_start(controls, False, False, 0)

        self.play_btn = Gtk.Button(label="▶")
        self.play_btn.get_style_context().add_class("play-button")
        self.play_btn.set_tooltip_text("Afspelen / pauzeren (Spatie)")
        self.play_btn.connect("clicked", self.on_play_pause)
        controls.pack_start(self.play_btn, False, False, 0)

        self.stop_btn = Gtk.Button(label="■")
        self.stop_btn.get_style_context().add_class("stop-button")
        self.stop_btn.set_tooltip_text("Stoppen")
        self.stop_btn.connect("clicked", self.on_stop)
        controls.pack_start(self.stop_btn, False, False, 0)

        self.prev_btn = Gtk.Button(label="⏮")
        self.prev_btn.get_style_context().add_class("icon-button")
        self.prev_btn.set_tooltip_text("Vorige zender")
        self.prev_btn.connect("clicked", self.on_prev_station)
        controls.pack_start(self.prev_btn, False, False, 0)

        self.next_btn = Gtk.Button(label="⏭")
        self.next_btn.get_style_context().add_class("icon-button")
        self.next_btn.set_tooltip_text("Volgende zender")
        self.next_btn.connect("clicked", self.on_next_station)
        controls.pack_start(self.next_btn, False, False, 0)

        self.status_label = Gtk.Label(label="Gereed", xalign=0)
        self.status_label.get_style_context().add_class("status-label")
        self.status_label.set_ellipsize(Pango.EllipsizeMode.END)
        controls.pack_start(self.status_label, True, True, 0)

        self.vol_icon = Gtk.Label(label="🔊")
        self.vol_icon.get_style_context().add_class("volume-label")
        controls.pack_start(self.vol_icon, False, False, 0)

        self.volume = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
        self.volume.set_value(self.config.data.get("volume", 80))
        self.volume.set_draw_value(False)
        self.volume.set_size_request(170, -1)
        self.volume.connect("value-changed", self.on_volume_changed)
        controls.pack_start(self.volume, False, False, 0)

        # Keyboard shortcuts
        self.connect("key-press-event", self.on_key_press)

    def _build_player(self):
        Gst.init(None)
        self.player = Gst.ElementFactory.make("playbin", "player")
        if self.player is None:
            return
        self.player.set_property("volume", self.config.data.get("volume", 80) / 100.0)

        bus = self.player.get_bus()
        bus.add_signal_watch()
        bus.connect("message::error", self.on_bus_error)
        bus.connect("message::eos", self.on_bus_eos)
        bus.connect("message::state-changed", self.on_bus_state_changed)
        bus.connect("message::tag", self.on_bus_tag)
        bus.connect("message::buffering", self.on_bus_buffering)

    def _setup_indicator(self):
        self.indicator = None
        self._show_menu_item = None
        if not APP_INDICATOR:
            return
        try:
            icon_path = APP_DIR / "radiospeler.svg"
            icon_name = "radiospeler" if icon_path.exists() else "audio-x-generic"
            self.indicator = APP_INDICATOR.Indicator.new(
                APP_ID, icon_name, APP_INDICATOR.IndicatorCategory.APPLICATION_STATUS
            )
            try:
                self.indicator.set_icon_theme_path(str(APP_DIR))
                self.indicator.set_icon_full(icon_name, APP_NAME)
            except Exception:
                self.indicator.set_icon_full("audio-x-generic", APP_NAME)
            self.indicator.set_status(APP_INDICATOR.IndicatorStatus.ACTIVE)
            menu = Gtk.Menu()

            self._show_menu_item = Gtk.MenuItem(label="Minimaliseren naar systeemvak")
            self._show_menu_item.connect("activate", lambda *_: self.toggle_window_visibility())
            menu.append(self._show_menu_item)

            # Linker/middle-click op het tray-icoon activeert direct het tonen/verbergen van het venster
            try:
                self.indicator.set_secondary_activate_target(self._show_menu_item)
            except Exception:
                pass

            item_play = Gtk.MenuItem(label="Afspelen/pauzeren")
            item_play.connect("activate", lambda *_: self.on_play_pause(None))
            menu.append(item_play)

            item_stop = Gtk.MenuItem(label="Stop")
            item_stop.connect("activate", lambda *_: self.on_stop(None))
            menu.append(item_stop)

            menu.append(Gtk.SeparatorMenuItem())

            item_quit = Gtk.MenuItem(label="Afsluiten")
            item_quit.connect("activate", lambda *_: self.quit_app())
            menu.append(item_quit)

            menu.show_all()
            self.indicator.set_menu(menu)

            self.connect("notify::visible", self._on_window_visibility_changed)
            self._update_tray_menu_label()
        except Exception:
            self.indicator = None

    def _update_tray_menu_label(self):
        if self._show_menu_item is not None:
            if self.get_visible() and not self._iconified:
                self._show_menu_item.set_label("Minimaliseren naar systeemvak")
            else:
                self._show_menu_item.set_label("Venster tonen")

    def _on_window_visibility_changed(self, *_args):
        self._update_tray_menu_label()

    def _notify(self, title, body):
        if not Notify:
            return
        try:
            if not Notify.is_initted():
                Notify.init(APP_NAME)
            n = Notify.Notification.new(title, body, "audio-x-generic")
            n.show()
        except Exception:
            pass

    def _tick_clock(self):
        self.clock_label.set_text(datetime.now().strftime("%H:%M"))
        return True

    def _station_visible(self, station):
        query = self.search_entry.get_text().strip().lower()
        if self.filter_fav_btn.get_active() and not self.config.is_favorite(station):
            return False
        if not query:
            return True
        hay = " ".join([station.get("name", ""), station.get("genre", ""), station.get("country", "")]).lower()
        return query in hay

    def _populate_stations(self):
        selected_key = station_key(self.current_station) if self.current_station else None
        for child in self.station_list.get_children():
            self.station_list.remove(child)

        self.filtered = [s for s in self.stations if self._station_visible(s)]
        # Favorites first when showing all, keep stable otherwise
        if not self.filter_fav_btn.get_active():
            self.filtered.sort(key=lambda s: (0 if self.config.is_favorite(s) else 1, s.get("name", "").lower()))

        for station in self.filtered:
            row = Gtk.ListBoxRow()
            row.station = station

            hbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
            hbox.get_style_context().add_class("station-row")

            text_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
            text_box.set_hexpand(True)
            name = Gtk.Label(label=station["name"], xalign=0)
            name.get_style_context().add_class("station-name")
            name.set_ellipsize(Pango.EllipsizeMode.END)
            text_box.pack_start(name, False, False, 0)

            meta = Gtk.Label(label=station_meta(station), xalign=0)
            meta.get_style_context().add_class("station-meta")
            meta.set_ellipsize(Pango.EllipsizeMode.END)
            text_box.pack_start(meta, False, False, 0)
            hbox.pack_start(text_box, True, True, 0)

            star = Gtk.Button(label="★" if self.config.is_favorite(station) else "☆")
            star.get_style_context().add_class("star-btn")
            if self.config.is_favorite(station):
                star.get_style_context().add_class("fav")
            star.set_tooltip_text("Favoriet aan/uit")
            star.connect("clicked", self.on_toggle_favorite_row, station)
            hbox.pack_start(star, False, False, 0)

            row.add(hbox)
            self.station_list.add(row)

        self.station_list.show_all()
        self.count_label.set_text(f"{len(self.filtered)} zenders")

        # Reselect current station if present
        if selected_key:
            for row in self.station_list.get_children():
                if station_key(row.station) == selected_key:
                    self.station_list.select_row(row)
                    break

        if not self.filtered:
            self.status_label.set_text("Geen zenders gevonden")

    def _restore_last_station(self):
        last_key = self.config.data.get("last_station")
        if not last_key:
            return
        for s in self.stations:
            if station_key(s) == last_key:
                self.current_station = s
                # Select in list if visible
                for row in self.station_list.get_children():
                    if station_key(row.station) == last_key:
                        self.station_list.select_row(row)
                        break
                return

    def _update_now_playing(self, station, track=None):
        if station is None:
            self.np_station.set_text("Geen zender geselecteerd")
            self.np_meta.set_text("Kies een zender uit de lijst")
            self.np_track.set_text("🎵  Wacht op zenderinformatie...")
            self.fav_toggle_btn.set_label("☆")
            return
        self.np_station.set_text(station["name"])
        self.np_meta.set_text(station_meta(station) + f"  •  {station['url']}")
        self.fav_toggle_btn.set_label("★" if self.config.is_favorite(station) else "☆")
        if track:
            self.np_track.set_text(f"🎵  {track}")
        elif self.playing:
            self.np_track.set_text("🎵  Bezig met afspelen...")
        else:
            self.np_track.set_text("🎵  Druk op afspelen om te luisteren")

    def _set_status(self, text):
        self.status_label.set_text(text)

    def _selected_station_from_list(self):
        row = self.station_list.get_selected_row()
        if row is not None:
            return row.station
        return None

    def _select_station(self, station, notify_selection=False):
        self.current_station = station
        self.current_track = None
        self._update_now_playing(station)
        self.config.set_last_station(station)
        if notify_selection:
            self._set_status(f"Geselecteerd: {station['name']}")

    def on_search_changed(self, _entry):
        self._populate_stations()

    def on_filter_toggled(self, button, which):
        # keep toggles mutually exclusive
        if not button.get_active():
            # prevent both off
            if which == "all" and not self.filter_fav_btn.get_active():
                button.handler_block_by_func(self.on_filter_toggled)
                button.set_active(True)
                button.handler_unblock_by_func(self.on_filter_toggled)
            elif which == "fav" and not self.filter_all_btn.get_active():
                button.handler_block_by_func(self.on_filter_toggled)
                button.set_active(True)
                button.handler_unblock_by_func(self.on_filter_toggled)
            return

        if which == "all":
            self.filter_fav_btn.handler_block_by_func(self.on_filter_toggled)
            self.filter_fav_btn.set_active(False)
            self.filter_fav_btn.handler_unblock_by_func(self.on_filter_toggled)
            self.config.set_show_favorites_only(False)
        else:
            self.filter_all_btn.handler_block_by_func(self.on_filter_toggled)
            self.filter_all_btn.set_active(False)
            self.filter_all_btn.handler_unblock_by_func(self.on_filter_toggled)
            self.config.set_show_favorites_only(True)
        self._populate_stations()

    def on_row_selected(self, _listbox, row):
        if row is None:
            return
        self._select_station(row.station)

    def on_row_activated(self, _listbox, row):
        if row is None:
            return
        self._select_station(row.station)
        self.play_station(row.station)

    def on_play_selected(self, _button):
        station = self._selected_station_from_list() or self.current_station
        if not station:
            self._set_status("Selecteer eerst een zender")
            return
        self.play_station(station)

    def on_play_pause(self, _button):
        if not self.player:
            self._show_error("GStreamer playbin is niet beschikbaar op dit systeem.")
            return

        if self.playing:
            self.pause()
            return

        state = self.player.get_state(0).state
        if self.current_station and state == Gst.State.PAUSED:
            self.player.set_state(Gst.State.PLAYING)
            self.playing = True
            self.play_btn.set_label("❚❚")
            self._set_status(f"Speelt: {self.current_station['name']}")
            return

        station = self.current_station or self._selected_station_from_list()
        if not station:
            self._set_status("Selecteer eerst een zender")
            return
        self.play_station(station)

    def play_station(self, station):
        if not self.player:
            self._show_error("GStreamer playbin is niet beschikbaar op dit systeem.")
            return
        self._select_station(station)
        self.user_stop = False
        self.current_track = None
        self._set_status(f"Verbinden met {station['name']}...")
        self.np_track.set_text("🎵  Verbinden...")
        self.player.set_state(Gst.State.NULL)
        self.player.set_property("uri", station["url"])
        ret = self.player.set_state(Gst.State.PLAYING)
        if ret == Gst.StateChangeReturn.FAILURE:
            self._set_status("Kon de stream niet starten")
            self.playing = False
            self.play_btn.set_label("▶")
            return
        self.playing = True
        self.play_btn.set_label("❚❚")
        self._update_now_playing(station)
        self._notify("Radio speelt", station["name"])

    def pause(self):
        if not self.player:
            return
        self.player.set_state(Gst.State.PAUSED)
        self.playing = False
        self.play_btn.set_label("▶")
        if self.current_station:
            self._set_status(f"Gepauzeerd: {self.current_station['name']}")

    def on_stop(self, _button):
        if not self.player:
            return
        self.user_stop = True
        self.player.set_state(Gst.State.NULL)
        self.playing = False
        self.play_btn.set_label("▶")
        self._set_status("Gestopt")
        if self.current_station:
            self.np_track.set_text("🎵  Gestopt")

    def on_prev_station(self, _button):
        self._play_relative_station(-1)

    def on_next_station(self, _button):
        self._play_relative_station(1)

    def _play_relative_station(self, delta):
        if not self.filtered:
            self._populate_stations()
        stations = self.filtered if self.filtered else self.stations
        if not stations:
            return
        current_key = station_key(self.current_station) if self.current_station else None
        idx = 0
        for i, s in enumerate(stations):
            if station_key(s) == current_key:
                idx = i
                break
        else:
            # if current not in filtered, start at beginning/end
            idx = 0 if delta > 0 else len(stations) - 1
            if current_key is None:
                idx = 0
            station = stations[idx]
            self._select_and_scroll_to(station)
            self.play_station(station)
            return

        idx = (idx + delta) % len(stations)
        station = stations[idx]
        self._select_and_scroll_to(station)
        self.play_station(station)

    def _select_and_scroll_to(self, station):
        key = station_key(station)
        for row in self.station_list.get_children():
            if station_key(row.station) == key:
                self.station_list.select_row(row)
                # scroll to row
                adj = self.station_list.get_parent().get_vadjustment() if self.station_list.get_parent() else None
                if adj:
                    alloc = row.get_allocation()
                    adj.set_value(max(0, alloc.y - 40))
                break

    def on_volume_changed(self, scale):
        value = scale.get_value()
        if self.player:
            self.player.set_property("volume", value / 100.0)
        if value == 0:
            self.vol_icon.set_text("🔇")
        elif value < 35:
            self.vol_icon.set_text("🔈")
        elif value < 70:
            self.vol_icon.set_text("🔉")
        else:
            self.vol_icon.set_text("🔊")
        # Save volume (avoid too-frequent writes; simple approach is fine)
        self.config.data["volume"] = int(value)
        # Debounce save
        if hasattr(self, "_volume_save_timeout") and self._volume_save_timeout:
            GLib.source_remove(self._volume_save_timeout)
        self._volume_save_timeout = GLib.timeout_add(400, self._save_volume)

    def _save_volume(self):
        self._volume_save_timeout = None
        self.config.save()
        return False

    def on_toggle_favorite_current(self, _button):
        station = self.current_station or self._selected_station_from_list()
        if not station:
            self._set_status("Selecteer eerst een zender")
            return
        self.config.toggle_favorite(station)
        self._populate_stations()
        self._update_now_playing(self.current_station)
        state = "toegevoegd aan" if self.config.is_favorite(station) else "verwijderd uit"
        self._set_status(f"'{station['name']}' {state} favorieten")

    def on_toggle_favorite_row(self, _button, station):
        self.config.toggle_favorite(station)
        # Keep current station reference intact
        self._populate_stations()
        if self.current_station and station_key(self.current_station) == station_key(station):
            self._update_now_playing(self.current_station, self.current_track)

    def on_copy_url(self, _button):
        station = self.current_station or self._selected_station_from_list()
        if not station:
            self._set_status("Geen zender geselecteerd")
            return
        clipboard = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
        clipboard.set_text(station["url"], -1)
        clipboard.store()
        self._set_status(f"Stream-URL gekopieerd: {station['name']}")

    def on_key_press(self, _widget, event):
        key = Gdk.keyval_name(event.keyval)
        ctrl = bool(event.state & Gdk.ModifierType.CONTROL_MASK)

        # Don't hijack when typing in search/add dialog fields
        focus = self.get_focus()
        if isinstance(focus, Gtk.Entry) and key in ("space", "BackSpace"):
            return False

        if ctrl:
            if key in ("f", "F"):
                self.search_entry.grab_focus()
                return True
            if key in ("m", "M"):
                self.on_minimize(None)
                return True
            if key in ("q", "Q"):
                self.quit_app()
                return True
            return False

        if key == "space":
            self.on_play_pause(None)
            return True
        if key in ("n", "N", "Next"):
            self.on_next_station(None)
            return True
        if key in ("p", "P", "Prior"):
            self.on_prev_station(None)
            return True
        if key in ("m", "M"):
            self._toggle_mute()
            return True
        if key == "Escape":
            if self.search_entry.get_text():
                self.search_entry.set_text("")
                return True
        return False

    def _toggle_mute(self):
        if not hasattr(self, "_saved_volume"):
            self._saved_volume = self.volume.get_value() or 80
        if self.volume.get_value() > 0:
            self._saved_volume = self.volume.get_value()
            self.volume.set_value(0)
            self._set_status("Geluid uit")
        else:
            self.volume.set_value(self._saved_volume or 80)
            self._set_status("Geluid aan")

    def on_bus_error(self, _bus, message):
        err, debug = message.parse_error()
        if self.user_stop:
            return
        if self.player:
            self.player.set_state(Gst.State.NULL)
        self.playing = False
        self.play_btn.set_label("▶")
        name = self.current_station["name"] if self.current_station else "zender"
        self._set_status(f"Fout: {err.message}")
        self.np_track.set_text("🎵  Stream niet beschikbaar")
        print(f"[radiospeler] GStreamer error for {name}: {err.message}", file=sys.stderr)
        if debug:
            print(debug, file=sys.stderr)
        # Auto-reconnect once after a short delay
        self._schedule_reconnect()

    def on_bus_eos(self, _bus, _message):
        if self.user_stop:
            return
        self._schedule_reconnect()

    def _schedule_reconnect(self):
        if not self.current_station or not self.player or self.user_stop:
            return
        if self._reconnect_source:
            GLib.source_remove(self._reconnect_source)
            self._reconnect_source = None
        station = self.current_station
        self._set_status("Verbinding weggevallen, opnieuw verbinden...")

        def _reconnect():
            self._reconnect_source = None
            if self.current_station and station_key(self.current_station) == station_key(station) and not self.user_stop:
                self.play_station(station)
            return False

        self._reconnect_source = GLib.timeout_add(2000, _reconnect)

    def on_bus_state_changed(self, _bus, message):
        if not self.player or message.src != self.player:
            return
        _old, new, _pending = message.parse_state_changed()
        if new == Gst.State.PLAYING:
            self.playing = True
            self.play_btn.set_label("❚❚")
            if self.current_station:
                self._set_status(f"Speelt: {self.current_station['name']}")
        elif new == Gst.State.NULL:
            pass

    def on_bus_tag(self, _bus, message):
        tag_list = message.parse_tag()
        title = None
        artist = None
        ok, value = tag_list.get_string("title")
        if ok and value:
            title = value.strip()
        ok, value = tag_list.get_string("artist")
        if ok and value:
            artist = value.strip()

        # Some streams put station name in 'organization' or 'location'; ignore as track
        text = None
        if artist and title:
            text = f"{artist} - {title}"
        elif title:
            text = title
        elif artist:
            text = artist

        if text and self.current_station:
            # avoid noisy updates
            if text != self.current_track:
                self.current_track = text
                self.np_track.set_text(f"🎵  {text}")
                # Update window title subtly
                self.set_title(f"{APP_NAME} — {self.current_station['name']}")

    def on_bus_buffering(self, _bus, message):
        percent = message.parse_buffering()
        if percent < 100:
            self._set_status(f"Bufferen... {percent}%")
        elif self.current_station and self.playing:
            self._set_status(f"Speelt: {self.current_station['name']}")

    def on_add_station(self, _button):
        dialog = AddStationDialog(self)
        response = dialog.run()
        station = dialog.get_station() if response == Gtk.ResponseType.OK else None
        dialog.destroy()
        if not station:
            if response == Gtk.ResponseType.OK:
                self._set_status("Naam en stream-URL zijn verplicht")
            return
        # Prevent exact duplicates
        for s in self.stations:
            if s["url"] == station["url"]:
                self._set_status("Deze stream-URL bestaat al")
                return
        self.stations.append(station)
        self.config.stations = self.stations
        self.config.save()
        self.search_entry.set_text("")
        self._populate_stations()
        for row in self.station_list.get_children():
            if station_key(row.station) == station_key(station):
                self.station_list.select_row(row)
                break
        self._set_status(f"Zender toegevoegd: {station['name']}")

    def on_remove_station(self, _button):
        row = self.station_list.get_selected_row()
        station = row.station if row else self.current_station
        if not station:
            self._set_status("Selecteer een zender om te verwijderen")
            return

        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.OK_CANCEL,
            text="Zender verwijderen?",
        )
        dialog.format_secondary_text(f"Weet je zeker dat je '{station['name']}' wilt verwijderen?")
        response = dialog.run()
        dialog.destroy()
        if response != Gtk.ResponseType.OK:
            return

        key = station_key(station)
        self.stations = [s for s in self.stations if station_key(s) != key]
        self.config.stations = self.stations
        # also remove from favorites
        self.config.data["favorites"] = [k for k in self.config.data.get("favorites", []) if k != key]
        self.config.save()

        if self.current_station and station_key(self.current_station) == key:
            self.on_stop(None)
            self.current_station = None
            self.current_track = None
            self._update_now_playing(None)

        self._populate_stations()
        self._set_status(f"Zender verwijderd: {station['name']}")

    def _show_error(self, message):
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.ERROR,
            buttons=Gtk.ButtonsType.OK,
            text="Fout",
        )
        dialog.format_secondary_text(message)
        dialog.run()
        dialog.destroy()

    def on_minimize(self, _button):
        """Minimaliseer naar het systeemvak (tray) zodat het venster niet op de taakbalk staat."""
        if self.indicator is not None:
            self.hide()
            self._set_status("Gemminimaliseerd naar systeemvak (radio speelt verder)")
            if not getattr(self, "_tray_hint_shown", False):
                self._tray_hint_shown = True
                self._notify(
                    "Radiospeler in het systeemvak",
                    "De radio speelt gewoon verder. Klik op het tray-icoon om het venster weer te tonen.",
                )
        else:
            # Fallback als er geen systeemvak-ondersteuning is
            self.iconify()

    def _on_window_state(self, _widget, event):
        self._iconified = bool(event.new_window_state & Gdk.WindowState.ICONIFIED)
        return False

    def toggle_window_visibility(self):
        if self.get_visible() and not self._iconified:
            if self.indicator is not None:
                self.hide()
            else:
                self.iconify()
        else:
            self.deiconify()
            self.show_all()
            self.present()

    def quit_app(self):
        # Save state
        self.config.data["volume"] = int(self.volume.get_value())
        self.config.set_last_station(self.current_station)
        try:
            if self.player:
                self.player.set_state(Gst.State.NULL)
        except Exception:
            pass
        Gtk.main_quit()


def build_desktop_file():
    """Create a local .desktop launcher for the current user."""
    desktop_dir = Path.home() / ".local" / "share" / "applications"
    desktop_dir.mkdir(parents=True, exist_ok=True)
    desktop_file = desktop_dir / "radiospeler.desktop"
    exec_path = str(Path(__file__).resolve())
    icon_path = APP_DIR / "radiospeler.svg"
    icon_value = str(icon_path) if icon_path.exists() else "audio-x-generic"
    content = f"""[Desktop Entry]
Type=Application
Name=Radiospeler
Comment=Luister naar online radiozenders
Exec=python3 {exec_path}
Terminal=false
Categories=AudioVideo;Audio;Player;
Keywords=radio;music;stream;audio;
Icon={icon_value}
"""
    desktop_file.write_text(content, encoding="utf-8")
    return desktop_file


def main():
    config = ConfigStore().load()

    # Convenience flag to (re)install desktop launcher
    if "--install-desktop" in sys.argv:
        path = build_desktop_file()
        print(f"Desktop launcher installed: {path}")
        return

    win = RadioPlayerWindow(config)
    win.connect("destroy", lambda *_: win.quit_app())
    win.connect("delete-event", lambda *_: (win.quit_app(), True)[1])

    # Optional: start geminimaliseerd (naar systeemvak als tray beschikbaar is)
    if "--minimized" not in sys.argv or win.indicator is None:
        win.show_all()
    else:
        # Start verborgen in het systeemvak
        win.hide()

    # Ctrl+C in terminal
    GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, signal.SIGINT, lambda: (win.quit_app(), True)[1])

    Gtk.main()


if __name__ == "__main__":
    main()
