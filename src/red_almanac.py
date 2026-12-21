#!/usr/bin/env python3
"""
Red Almanac — Offline Daily Marxist Quote Machine & Desktop Widget (GTK4 / Libadwaita)
Zero network permissions required. Quotes bundled locally in /app/share/red-almanac/quotes.json.
"""

import datetime
import json
import os
import random
import sys
from pathlib import Path

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, Gio, GLib, Gtk, Pango

APP_ID = "org.redalmanac.Quotes"
DATA_PATHS = [
    Path("/app/share/red-almanac/quotes.json"),
    Path(__file__).resolve().parent.parent / "data" / "quotes.json",
]

AUTHOR_META = {
    "marx": {
        "name": "Karl Marx",
        "short": "Marx",
        "lifespan": "1818–1883",
        "bio": "Philosopher, political economist, and co-author of the Manifesto of the Communist Party and Capital.",
    },
    "engels": {
        "name": "Friedrich Engels",
        "short": "Engels",
        "lifespan": "1820–1895",
        "bio": "Social scientist, revolutionary theorist, and co-founder of historical materialism.",
    },
    "lenin": {
        "name": "Vladimir Lenin",
        "short": "Lenin",
        "lifespan": "1870–1924",
        "bio": "Bolshevik leader, Marxist theorist of imperialism, the state, and revolutionary organization.",
    },
    "stalin": {
        "name": "Joseph Stalin",
        "short": "Stalin",
        "lifespan": "1878–1953",
        "bio": "General Secretary of the CPSU and author of foundational Soviet texts on national policy and materialism.",
    },
    "mao": {
        "name": "Mao Zedong",
        "short": "Mao",
        "lifespan": "1893–1976",
        "bio": "Chinese revolutionary leader and theorist of dialectical practice, contradiction, and protracted struggle.",
    },
    "ho-chi-minh": {
        "name": "Ho Chi Minh",
        "short": "Ho Chi Minh",
        "lifespan": "1890–1969",
        "bio": "Founder of the Democratic Republic of Vietnam and pioneer of anti-colonial Marxist internationalism.",
    },
    "luxemburg": {
        "name": "Rosa Luxemburg",
        "short": "Luxemburg",
        "lifespan": "1871–1919",
        "bio": "Polish-German Marxist economist, anti-war internationalist, and theorist of mass strike and socialist democracy.",
    },
}

AUTHOR_ORDER = [
    "marx",
    "engels",
    "lenin",
    "stalin",
    "mao",
    "ho-chi-minh",
    "luxemburg",
]

APP_CSS = """
window.almanac-window {
    background-color: #F9F9F7;
    color: #141413;
    font-family: "Public Sans", "Cantarell", sans-serif;
}

window.almanac-window.dark-mode {
    background-color: #131312;
    color: #F3F3EE;
}

.almanac-headerbar {
    background-color: #F9F9F7;
    border-bottom: 1px solid #E5E4DE;
    box-shadow: none;
}

window.dark-mode .almanac-headerbar {
    background-color: #131312;
    border-bottom: 1px solid #2A2A27;
}

.almanac-brand {
    font-family: "Fraunces", "Georgia", serif;
    font-size: 18px;
    font-weight: 600;
    color: #141413;
}

window.dark-mode .almanac-brand {
    color: #F3F3EE;
}

.almanac-page-title {
    font-family: "Fraunces", "Georgia", serif;
    font-size: 26px;
    font-weight: 600;
    color: #141413;
}

window.dark-mode .almanac-page-title {
    color: #F3F3EE;
}

.almanac-section-title {
    font-family: "Fraunces", "Georgia", serif;
    font-size: 16px;
    font-weight: 600;
    color: #141413;
}

window.dark-mode .almanac-section-title {
    color: #F3F3EE;
}

.almanac-card {
    background-color: #FFFFFF;
    border: 1px solid #E5E4DE;
    border-radius: 10px;
}

window.dark-mode .almanac-card {
    background-color: #1B1B19;
    border: 1px solid #2A2A27;
}

.almanac-quote-band {
    border-top: 1px solid #ECEBE5;
    border-bottom: 1px solid #ECEBE5;
    padding-top: 26px;
    padding-bottom: 26px;
}

window.dark-mode .almanac-quote-band {
    border-top: 1px solid #2B2B28;
    border-bottom: 1px solid #2B2B28;
}

.almanac-folio-quote {
    font-family: "Fraunces", "Georgia", serif;
    font-size: 23px;
    line-height: 1.42;
    color: #141413;
}

window.dark-mode .almanac-folio-quote {
    color: #F3F3EE;
}

.almanac-archive-quote {
    font-family: "Fraunces", "Georgia", serif;
    font-size: 18px;
    line-height: 1.5;
    color: #141413;
}

window.dark-mode .almanac-archive-quote {
    color: #F3F3EE;
}

.almanac-author-heading {
    font-family: "Fraunces", "Georgia", serif;
    font-size: 19px;
    font-weight: 600;
    color: #141413;
}

window.dark-mode .almanac-author-heading {
    color: #F3F3EE;
}

.almanac-work-italic {
    font-family: "Fraunces", "Georgia", serif;
    font-style: italic;
    font-size: 13px;
    color: #4A4A46;
}

window.dark-mode .almanac-work-italic {
    color: #C5C5BC;
}

.almanac-mono {
    font-family: "IBM Plex Mono", "Monospace", monospace;
    font-size: 11px;
    color: #5C5C58;
}

window.dark-mode .almanac-mono {
    color: #A1A19A;
}

.almanac-id {
    font-family: "IBM Plex Mono", "Monospace", monospace;
    font-size: 12px;
    font-weight: 600;
    color: #991B1B;
}

window.dark-mode .almanac-id {
    color: #F87171;
}

.almanac-muted {
    font-size: 12px;
    color: #5C5C58;
}

window.dark-mode .almanac-muted {
    color: #A1A19A;
}

.almanac-utility-bar {
    border-bottom: 1px solid #E5E4DE;
    padding-bottom: 12px;
}

window.dark-mode .almanac-utility-bar {
    border-bottom: 1px solid #2A2A27;
}

.almanac-hairline-top {
    border-top: 1px solid #ECEBE5;
    padding-top: 16px;
}

window.dark-mode .almanac-hairline-top {
    border-top: 1px solid #2B2B28;
}

.almanac-provenance-row {
    border-bottom: 1px solid #E5E4DE;
    padding-top: 10px;
    padding-bottom: 10px;
}

window.dark-mode .almanac-provenance-row {
    border-bottom: 1px solid #2A2A27;
}

.almanac-btn-ink {
    background-color: #141413;
    color: #F9F9F7;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 600;
    padding: 6px 14px;
    border: 1px solid #141413;
}

.almanac-btn-ink:hover {
    background-color: #2B2B28;
}

window.dark-mode .almanac-btn-ink {
    background-color: #F3F3EE;
    color: #131312;
    border: 1px solid #F3F3EE;
}

window.dark-mode .almanac-btn-ink:hover {
    background-color: #E0E0D8;
}

.almanac-btn-crimson {
    background-color: #991B1B;
    color: #FFFFFF;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 600;
    padding: 6px 14px;
    border: 1px solid #991B1B;
}

.almanac-btn-crimson:hover {
    background-color: #7F1D1D;
}

.almanac-btn-secondary {
    background-color: #FFFFFF;
    color: #141413;
    border: 1px solid #D4D3CC;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 500;
    padding: 6px 12px;
}

.almanac-btn-secondary:hover {
    background-color: #F3F2ED;
}

window.dark-mode .almanac-btn-secondary {
    background-color: #1B1B19;
    color: #F3F3EE;
    border: 1px solid #343430;
}

window.dark-mode .almanac-btn-secondary:hover {
    background-color: #262623;
}

.almanac-btn-bookmarked {
    background-color: rgba(153, 27, 27, 0.08);
    color: #991B1B;
    border: 1px solid rgba(153, 27, 27, 0.42);
    border-radius: 6px;
    font-size: 12px;
    font-weight: 600;
    padding: 6px 12px;
}

window.dark-mode .almanac-btn-bookmarked {
    background-color: rgba(220, 38, 38, 0.16);
    color: #FCA5A5;
    border: 1px solid rgba(248, 113, 113, 0.42);
}

.almanac-btn-danger {
    background-color: transparent;
    color: #991B1B;
    border: 1px solid #D4D3CC;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 500;
    padding: 6px 12px;
}

window.dark-mode .almanac-btn-danger {
    color: #F87171;
    border: 1px solid #343430;
}

.almanac-link-btn {
    background: transparent;
    border: none;
    box-shadow: none;
    color: #991B1B;
    font-size: 12px;
    font-weight: 600;
    padding: 2px 0;
}

window.dark-mode .almanac-link-btn {
    color: #F87171;
}

.almanac-filter-strip {
    background-color: #EFECE5;
    border: 1px solid #E5E4DE;
    border-radius: 8px;
    padding: 4px;
}

window.dark-mode .almanac-filter-strip {
    background-color: #1C1C1A;
    border: 1px solid #2A2A27;
}

.almanac-filter-btn {
    background: transparent;
    border: none;
    box-shadow: none;
    border-radius: 6px;
    padding: 5px 10px;
    font-size: 12px;
    font-weight: 500;
    color: #5C5C58;
}

window.dark-mode .almanac-filter-btn {
    color: #A1A19A;
}

.almanac-filter-btn:checked {
    background-color: #FFFFFF;
    color: #141413;
    font-weight: 600;
}

window.dark-mode .almanac-filter-btn:checked {
    background-color: #2C2C28;
    color: #F3F3EE;
}

.almanac-note-frame {
    background-color: #F9F9F7;
    border: 1px solid #E0DFD8;
    border-radius: 6px;
    padding: 8px 10px;
}

window.dark-mode .almanac-note-frame {
    background-color: #141412;
    border: 1px solid #32322E;
}

.almanac-note-view {
    background: transparent;
    color: #141413;
    font-size: 13px;
}

window.dark-mode .almanac-note-view {
    color: #F3F3EE;
}

.almanac-desktop-stage {
    background-color: #EAE8E1;
    border: 1px solid #E5E4DE;
    border-radius: 10px;
}

window.dark-mode .almanac-desktop-stage {
    background-color: #191918;
    border: 1px solid #2A2A27;
}

.almanac-panel-bar {
    background-color: #1D1D1C;
    color: #D4D4CE;
    font-size: 11px;
    font-weight: 500;
    padding: 7px 14px;
    border-top-left-radius: 9px;
    border-top-right-radius: 9px;
}

.almanac-widget-card {
    border-radius: 12px;
    padding: 22px;
}

.almanac-widget-light {
    background-color: #FFFFFF;
    border: 1px solid #DFDED8;
    color: #141413;
}

.almanac-widget-dark {
    background-color: #242424;
    border: 1px solid #383838;
    color: #F4F4F0;
}

.almanac-widget-quote {
    font-family: "Fraunces", "Georgia", serif;
    font-size: 17px;
    line-height: 1.48;
}

.almanac-widget-quote-compact {
    font-family: "Fraunces", "Georgia", serif;
    font-size: 15px;
    line-height: 1.45;
}

.almanac-widget-divider-light {
    border-top: 1px solid #ECEBE5;
    padding-top: 12px;
}

.almanac-widget-divider-dark {
    border-top: 1px solid #333333;
    padding-top: 12px;
}

.almanac-widget-muted-light {
    color: #5C5C58;
    font-size: 11px;
}

.almanac-widget-muted-dark {
    color: #A6A6A0;
    font-size: 11px;
}

.almanac-spacer {
    background: transparent;
    border: none;
    box-shadow: none;
    padding: 0;
    margin: 0;
    min-width: 0;
    min-height: 0;
}
"""


def make_spacer() -> Gtk.Box:
    """Plain unstyled expanding spacer with zero borders or frames."""
    spacer = Gtk.Box()
    spacer.set_hexpand(True)
    spacer.set_can_focus(False)
    spacer.set_focusable(False)
    spacer.add_css_class("almanac-spacer")
    return spacer


def data_dir() -> Path:
    base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    folder = base / "red-almanac"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def load_quotes() -> list:
    for path in DATA_PATHS:
        if path.exists():
            with path.open("r", encoding="utf-8") as fh:
                return json.load(fh)
    raise FileNotFoundError("Bundled verified quotes.json library not found.")


def load_bookmarks() -> list:
    """Load offline bookmarks with notes; seamlessly migrates legacy ID-only lists."""
    path = data_dir() / "bookmarks.json"
    if not path.exists():
        return []
    try:
        with path.open("r", encoding="utf-8") as fh:
            raw = json.load(fh)
    except (OSError, json.JSONDecodeError):
        return []
    if not isinstance(raw, list):
        return []
    entries = []
    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    for item in raw:
        if isinstance(item, str):
            entries.append({"quoteId": item, "savedAt": now_iso, "note": ""})
        elif isinstance(item, dict) and isinstance(item.get("quoteId"), str):
            entries.append(
                {
                    "quoteId": item["quoteId"],
                    "savedAt": item.get("savedAt", now_iso),
                    "note": item.get("note", "") if isinstance(item.get("note"), str) else "",
                }
            )
    return entries


def save_bookmarks(entries: list) -> None:
    path = data_dir() / "bookmarks.json"
    with path.open("w", encoding="utf-8") as fh:
        json.dump(entries, fh, indent=2, ensure_ascii=False)


def load_prefs() -> dict:
    path = data_dir() / "prefs.json"
    if not path.exists():
        return {}
    try:
        with path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
            return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def save_prefs(prefs: dict) -> None:
    path = data_dir() / "prefs.json"
    with path.open("w", encoding="utf-8") as fh:
        json.dump(prefs, fh, indent=2)


def daily_quote(quotes: list) -> dict:
    key = datetime.date.today().isoformat()
    h = 2166136261
    for ch in key:
        h ^= ord(ch)
        h = (h * 16777619) & 0xFFFFFFFF
    return quotes[h % len(quotes)]


def format_plain(quote: dict) -> str:
    return (
        f"“{quote['text']}”\n"
        f"— {quote['author']}, {quote['work']} ({quote['yearDisplay']})\n"
        f"{quote['section']} · {quote['translation']}"
    )


def format_markdown(quote: dict) -> str:
    return (
        f"> {quote['text']}\n>\n"
        f"> — **{quote['author']}**, *{quote['work']}* ({quote['yearDisplay']}), "
        f"{quote['section']}. Verified edition: {quote['translation']}."
    )


def copy_to_clipboard(text: str) -> bool:
    display = Gdk.Display.get_default()
    if display:
        display.get_clipboard().set(text)
        return True
    return False


class DesktopWidgetCard(Gtk.Box):
    """Shared compact desktop widget used identically by the Widget tab and --widget CLI mode."""

    def __init__(
        self,
        quotes: list,
        get_quote_cb,
        is_today_cb,
        is_bookmarked_cb,
        on_toggle_bookmark,
        on_today,
        on_random,
        on_author_change,
        on_toast,
        dark_surface: bool = True,
        compact: bool = False,
        show_edition: bool = True,
    ):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.quotes = quotes
        self.get_quote_cb = get_quote_cb
        self.is_today_cb = is_today_cb
        self.is_bookmarked_cb = is_bookmarked_cb
        self.on_toggle_bookmark = on_toggle_bookmark
        self.on_today = on_today
        self.on_random = on_random
        self.on_author_change = on_author_change
        self.on_toast = on_toast
        self.dark_surface = dark_surface
        self.compact = compact
        self.show_edition = show_edition
        self._syncing_dropdown = False

        self.add_css_class("almanac-widget-card")
        self.set_valign(Gtk.Align.CENTER)
        self.set_halign(Gtk.Align.CENTER)

        # Top row
        top_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        brand = Gtk.Label(label="Red Almanac")
        brand.add_css_class("almanac-id")
        top_row.append(brand)

        dot = Gtk.Label(label="·")
        self.mode_label = Gtk.Label(xalign=0)
        self.top_meta_labels = [dot, self.mode_label]
        top_row.append(dot)
        top_row.append(self.mode_label)
        top_row.append(make_spacer())

        self.bookmark_btn = Gtk.Button(icon_name="non-starred-symbolic")
        self.bookmark_btn.add_css_class("flat")
        self.bookmark_btn.set_tooltip_text("Bookmark quote")
        self.bookmark_btn.connect("clicked", lambda _b: self.on_toggle_bookmark(self.get_quote_cb()["id"]))
        top_row.append(self.bookmark_btn)

        copy_btn = Gtk.Button(icon_name="edit-copy-symbolic")
        copy_btn.add_css_class("flat")
        copy_btn.set_tooltip_text("Copy quote & verified citation")
        copy_btn.connect("clicked", self._on_copy_plain)
        top_row.append(copy_btn)

        md_btn = Gtk.Button(icon_name="emblem-shared-symbolic")
        md_btn.add_css_class("flat")
        md_btn.set_tooltip_text("Copy Markdown citation for sharing")
        md_btn.connect("clicked", self._on_copy_markdown)
        top_row.append(md_btn)
        self.append(top_row)

        # Quote body
        self.quote_label = Gtk.Label(xalign=0, wrap=True)
        self.quote_label.set_selectable(True)
        self.quote_label.set_wrap_mode(Pango.WrapMode.WORD_CHAR)
        self.quote_label.set_vexpand(True)
        self.append(self.quote_label)

        # Attribution block
        self.attr_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        author_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.author_label = Gtk.Label(xalign=0)
        self.author_label.add_css_class("heading")
        author_row.append(self.author_label)
        author_row.append(make_spacer())
        self.year_label = Gtk.Label(xalign=1)
        self.year_label.add_css_class("almanac-mono")
        author_row.append(self.year_label)
        self.attr_box.append(author_row)

        self.work_label = Gtk.Label(xalign=0, wrap=True)
        self.work_label.add_css_class("almanac-work-italic")
        self.attr_box.append(self.work_label)

        self.edition_label = Gtk.Label(xalign=0, wrap=True)
        self.edition_label.add_css_class("almanac-mono")
        self.attr_box.append(self.edition_label)
        self.append(self.attr_box)

        # Controls footer (Author dropdown + plain unstyled hexpand spacer + Today/Random)
        self.controls_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.author_options = ["All Thinkers"] + [AUTHOR_META[aid]["name"] for aid in AUTHOR_ORDER]
        self.author_dropdown = Gtk.DropDown.new_from_strings(self.author_options)
        self.author_dropdown.connect("notify::selected", self._handle_dropdown)
        self.controls_row.append(self.author_dropdown)

        # Plain unstyled spacer with hexpand=True (no empty bordered box)
        self.controls_row.append(make_spacer())

        self.today_btn = Gtk.Button(label="Today")
        self.today_btn.add_css_class("flat")
        self.today_btn.connect("clicked", lambda _b: self.on_today())
        self.controls_row.append(self.today_btn)

        next_btn = Gtk.Button(label="Random")
        next_btn.add_css_class("almanac-btn-crimson")
        next_btn.connect("clicked", lambda _b: self.on_random())
        self.controls_row.append(next_btn)

        self.append(self.controls_row)
        self.apply_appearance(dark_surface, compact, show_edition)
        self.refresh()

    def apply_appearance(self, dark_surface: bool, compact: bool, show_edition: bool):
        self.dark_surface = dark_surface
        self.compact = compact
        self.show_edition = show_edition

        self.remove_css_class("almanac-widget-dark")
        self.remove_css_class("almanac-widget-light")
        self.add_css_class("almanac-widget-dark" if dark_surface else "almanac-widget-light")

        self.set_size_request(380 if compact else 480, -1)

        self.quote_label.remove_css_class("almanac-widget-quote")
        self.quote_label.remove_css_class("almanac-widget-quote-compact")
        self.quote_label.add_css_class(
            "almanac-widget-quote-compact" if compact else "almanac-widget-quote"
        )

        div_add = "almanac-widget-divider-dark" if dark_surface else "almanac-widget-divider-light"
        div_rem = "almanac-widget-divider-light" if dark_surface else "almanac-widget-divider-dark"
        for box in (self.attr_box, self.controls_row):
            box.remove_css_class(div_rem)
            box.add_css_class(div_add)

        muted_add = "almanac-widget-muted-dark" if dark_surface else "almanac-widget-muted-light"
        muted_rem = "almanac-widget-muted-light" if dark_surface else "almanac-widget-muted-dark"
        for lbl in self.top_meta_labels:
            lbl.remove_css_class(muted_rem)
            lbl.add_css_class(muted_add)

        self.edition_label.set_visible(show_edition)

    def sync_author_dropdown(self, author_filter: str):
        self._syncing_dropdown = True
        if author_filter == "all":
            self.author_dropdown.set_selected(0)
        else:
            name = AUTHOR_META.get(author_filter, {}).get("name", "All Thinkers")
            if name in self.author_options:
                self.author_dropdown.set_selected(self.author_options.index(name))
        self._syncing_dropdown = False

    def _handle_dropdown(self, dropdown, _param):
        if self._syncing_dropdown:
            return
        idx = dropdown.get_selected()
        if idx == 0:
            self.on_author_change("all")
        elif 1 <= idx <= len(AUTHOR_ORDER):
            self.on_author_change(AUTHOR_ORDER[idx - 1])

    def _on_copy_plain(self, _btn):
        if copy_to_clipboard(format_plain(self.get_quote_cb())):
            self.on_toast("Quote & verified citation copied")

    def _on_copy_markdown(self, _btn):
        if copy_to_clipboard(format_markdown(self.get_quote_cb())):
            self.on_toast("Markdown citation copied")

    def refresh(self):
        q = self.get_quote_cb()
        saved = self.is_bookmarked_cb(q["id"])
        self.mode_label.set_text("Daily Quote" if self.is_today_cb() else f"Random · {q['id']}")
        self.quote_label.set_text(f"“{q['text']}”")
        self.author_label.set_text(f"— {q['author']}")
        self.year_label.set_text(q["yearDisplay"])
        self.work_label.set_text(f"{q['work']} — {q['section']}")
        self.edition_label.set_text(q["translation"])
        self.bookmark_btn.set_icon_name("starred-symbolic" if saved else "non-starred-symbolic")
        self.today_btn.set_visible(not self.is_today_cb())


class RedAlmanacWidgetWindow(Adw.ApplicationWindow):
    """Compact standalone desktop widget window launched via --widget or Widget tab."""

    def __init__(self, app, state, standalone_cli: bool = False):
        super().__init__(application=app, title="Red Almanac Widget")
        self.state = state
        self.standalone_cli = standalone_cli
        self.add_css_class("almanac-window")
        self.set_default_size(440, 380)
        self.set_resizable(True)

        toolbar_view = Adw.ToolbarView()
        header = Adw.HeaderBar()
        header.add_css_class("almanac-headerbar")
        title_lbl = Gtk.Label(label="Red Almanac")
        title_lbl.add_css_class("almanac-brand")
        header.set_title_widget(title_lbl)

        theme_btn = Gtk.Button(icon_name="weather-clear-night-symbolic")
        theme_btn.set_tooltip_text("Toggle Light / Dark appearance")
        theme_btn.connect("clicked", lambda _b: self.state.toggle_theme())
        header.pack_end(theme_btn)
        toolbar_view.add_top_bar(header)

        self.toast_overlay = Adw.ToastOverlay()
        wrapper = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        wrapper.set_margin_top(16)
        wrapper.set_margin_bottom(16)
        wrapper.set_margin_start(16)
        wrapper.set_margin_end(16)
        wrapper.set_vexpand(True)

        self.widget_card = DesktopWidgetCard(
            quotes=self.state.quotes,
            get_quote_cb=lambda: self.state.current_quote,
            is_today_cb=lambda: self.state.is_today(),
            is_bookmarked_cb=self.state.is_bookmarked,
            on_toggle_bookmark=self.state.toggle_bookmark,
            on_today=self.state.reset_to_today,
            on_random=self.state.next_random,
            on_author_change=self.state.set_author_filter,
            on_toast=self.show_toast,
            dark_surface=self.state.is_dark(),
            compact=True,
            show_edition=True,
        )
        self.widget_card.set_hexpand(True)
        self.widget_card.set_vexpand(True)
        self.widget_card.set_halign(Gtk.Align.FILL)
        self.widget_card.set_size_request(-1, -1)
        wrapper.append(self.widget_card)

        self.toast_overlay.set_child(wrapper)
        toolbar_view.set_content(self.toast_overlay)
        self.set_content(toolbar_view)

        self.state.subscribe(self._on_state_changed)
        self.connect("close-request", self._on_close)
        self._sync_dark_class()

    def _on_close(self, _win):
        self.state.unsubscribe(self._on_state_changed)
        return False

    def _sync_dark_class(self):
        dark = self.state.is_dark()
        if dark:
            self.add_css_class("dark-mode")
        else:
            self.remove_css_class("dark-mode")
        self.widget_card.apply_appearance(dark_surface=dark, compact=True, show_edition=True)

    def _on_state_changed(self):
        self._sync_dark_class()
        self.widget_card.sync_author_dropdown(self.state.author_filter)
        self.widget_card.refresh()

    def show_toast(self, message: str):
        self.toast_overlay.add_toast(Adw.Toast(title=message))


class AlmanacState:
    """Shared offline reactive store for quotes, bookmarks, study notes, and theme."""

    def __init__(self, quotes: list):
        self.quotes = quotes
        self.quote_by_id = {q["id"]: q for q in quotes}
        self.daily = daily_quote(quotes)
        self.current_quote = self.daily
        self.author_filter = "all"
        self.bookmarks = load_bookmarks()
        self.prefs = load_prefs()
        self._listeners = []

        style_mgr = Adw.StyleManager.get_default()
        saved_theme = self.prefs.get("theme")
        if saved_theme == "dark":
            style_mgr.set_color_scheme(Adw.ColorScheme.FORCE_DARK)
        elif saved_theme == "light":
            style_mgr.set_color_scheme(Adw.ColorScheme.FORCE_LIGHT)
        style_mgr.connect("notify::dark", lambda _m, _p: self._notify())

    def subscribe(self, fn):
        if fn not in self._listeners:
            self._listeners.append(fn)

    def unsubscribe(self, fn):
        if fn in self._listeners:
            self._listeners.remove(fn)

    def _notify(self):
        for fn in list(self._listeners):
            fn()

    def is_dark(self) -> bool:
        return Adw.StyleManager.get_default().get_dark()

    def toggle_theme(self):
        style_mgr = Adw.StyleManager.get_default()
        if style_mgr.get_dark():
            style_mgr.set_color_scheme(Adw.ColorScheme.FORCE_LIGHT)
            self.prefs["theme"] = "light"
        else:
            style_mgr.set_color_scheme(Adw.ColorScheme.FORCE_DARK)
            self.prefs["theme"] = "dark"
        save_prefs(self.prefs)
        self._notify()

    def is_today(self) -> bool:
        return self.current_quote["id"] == self.daily["id"]

    def is_bookmarked(self, quote_id: str) -> bool:
        return any(b["quoteId"] == quote_id for b in self.bookmarks)

    def toggle_bookmark(self, quote_id: str) -> bool:
        if self.is_bookmarked(quote_id):
            self.bookmarks = [b for b in self.bookmarks if b["quoteId"] != quote_id]
            added = False
        else:
            self.bookmarks.insert(
                0,
                {
                    "quoteId": quote_id,
                    "savedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                    "note": "",
                },
            )
            added = True
        save_bookmarks(self.bookmarks)
        self._notify()
        return added

    def remove_bookmark(self, quote_id: str):
        self.bookmarks = [b for b in self.bookmarks if b["quoteId"] != quote_id]
        save_bookmarks(self.bookmarks)
        self._notify()

    def update_note(self, quote_id: str, note: str):
        for entry in self.bookmarks:
            if entry["quoteId"] == quote_id:
                entry["note"] = note
                break
        save_bookmarks(self.bookmarks)

    def set_current_quote(self, quote: dict):
        self.current_quote = quote
        self._notify()

    def set_author_filter(self, author_id: str):
        self.author_filter = author_id
        self.next_random()

    def reset_to_today(self):
        self.author_filter = "all"
        self.current_quote = self.daily
        self._notify()

    def next_random(self):
        pool = [
            q
            for q in self.quotes
            if (self.author_filter == "all" or q["authorId"] == self.author_filter)
            and q["id"] != self.current_quote["id"]
        ]
        if not pool:
            pool = [
                q
                for q in self.quotes
                if self.author_filter == "all" or q["authorId"] == self.author_filter
            ]
        if pool:
            self.current_quote = random.choice(pool)
            self._notify()


class RedAlmanacWindow(Adw.ApplicationWindow):
    """Full Red Almanac application window with Today, Archive, Bookmarks, and Widget tabs."""

    def __init__(self, app, state: AlmanacState):
        super().__init__(application=app, title="Red Almanac")
        self.app = app
        self.state = state
        self.archive_author = "all"
        self.archive_query = ""
        self.archive_sort = "author"
        self.widget_preview_dark = True
        self.widget_preview_compact = False
        self.widget_preview_edition = True
        self._syncing_today_dropdown = False

        self.add_css_class("almanac-window")
        self.set_default_size(1100, 760)
        self.set_size_request(520, 480)

        self._build_ui()
        self.state.subscribe(self._on_state_changed)
        self.connect("close-request", self._on_close)
        self._on_state_changed()

    def _on_close(self, _win):
        self.state.unsubscribe(self._on_state_changed)
        return False

    def _build_ui(self):
        toolbar_view = Adw.ToolbarView()

        # HeaderBar with brand wordmark, Adw.ViewSwitcher tabs, and Light/Dark toggle (no Download Flatpak button)
        header = Adw.HeaderBar()
        header.add_css_class("almanac-headerbar")

        brand = Gtk.Label(label="Red Almanac")
        brand.add_css_class("almanac-brand")
        brand.set_margin_start(6)
        header.pack_start(brand)

        self.stack = Adw.ViewStack()
        self.switcher = Adw.ViewSwitcher()
        self.switcher.set_stack(self.stack)
        self.switcher.set_policy(Adw.ViewSwitcherPolicy.WIDE)
        header.set_title_widget(self.switcher)

        self.theme_btn = Gtk.Button()
        self.theme_btn.set_tooltip_text("Toggle Light / Dark theme")
        self.theme_btn.connect("clicked", lambda _b: self.state.toggle_theme())
        header.pack_end(self.theme_btn)

        toolbar_view.add_top_bar(header)

        # Build the 4 pages: Today, Archive, Bookmarks, Widget
        today_page = self._build_today_page()
        archive_page = self._build_archive_page()
        bookmarks_page = self._build_bookmarks_page()
        widget_page = self._build_widget_page()

        self.stack.add_titled_with_icon(
            today_page, "today", "Today", "x-office-calendar-symbolic"
        )
        self.stack.add_titled_with_icon(
            archive_page, "archive", "Archive", "edit-find-symbolic"
        )
        self.bookmarks_stack_page = self.stack.add_titled_with_icon(
            bookmarks_page, "bookmarks", "Bookmarks", "user-bookmarks-symbolic"
        )
        self.stack.add_titled_with_icon(
            widget_page, "widget", "Widget", "preferences-desktop-display-symbolic"
        )

        self.toast_overlay = Adw.ToastOverlay()
        self.toast_overlay.set_child(self.stack)
        toolbar_view.set_content(self.toast_overlay)

        # Responsive bottom switcher bar when narrow
        switcher_bar = Adw.ViewSwitcherBar()
        switcher_bar.set_stack(self.stack)
        toolbar_view.add_bottom_bar(switcher_bar)

        self.set_content(toolbar_view)

    def show_toast(self, message: str):
        self.toast_overlay.add_toast(Adw.Toast(title=message))

    # -------------------------------------------------------------------------
    # PAGE 1: TODAY FOLIO + PROVENANCE RAIL
    # -------------------------------------------------------------------------
    def _build_today_page(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        clamp = Adw.Clamp(maximum_size=1120, tightening_threshold=900)
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=24)
        outer.set_margin_top(24)
        outer.set_margin_bottom(32)
        outer.set_margin_start(24)
        outer.set_margin_end(24)

        # Operational utility strip
        util_bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        util_bar.add_css_class("almanac-utility-bar")
        self.today_date_label = Gtk.Label(xalign=0)
        self.today_date_label.add_css_class("heading")
        util_bar.append(self.today_date_label)

        self.today_edition_meta = Gtk.Label(xalign=0)
        self.today_edition_meta.add_css_class("almanac-muted")
        util_bar.append(self.today_edition_meta)

        util_bar.append(make_spacer())

        count_lbl = Gtk.Label(label=f"{len(self.state.quotes)} verified passages offline")
        count_lbl.add_css_class("almanac-mono")
        util_bar.append(count_lbl)
        outer.append(util_bar)

        # Asymmetric 2-column reading canvas
        columns = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=32)
        columns.set_homogeneous(False)

        # Left Folio Card
        folio = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        folio.add_css_class("almanac-card")
        folio.set_hexpand(True)
        folio.set_valign(Gtk.Align.START)
        folio.set_margin_bottom(8)
        folio.set_size_request(520, -1)

        folio_inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=22)
        folio_inner.set_margin_top(30)
        folio_inner.set_margin_bottom(30)
        folio_inner.set_margin_start(34)
        folio_inner.set_margin_end(34)

        folio_top = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.today_id_label = Gtk.Label(xalign=0)
        self.today_id_label.add_css_class("almanac-id")
        folio_top.append(self.today_id_label)

        slash = Gtk.Label(label="/")
        slash.add_css_class("almanac-muted")
        folio_top.append(slash)

        self.today_theme_label = Gtk.Label(xalign=0)
        self.today_theme_label.add_css_class("almanac-muted")
        folio_top.append(self.today_theme_label)
        folio_top.append(make_spacer())

        self.return_today_btn = Gtk.Button(label="Return to Today")
        self.return_today_btn.add_css_class("flat")
        self.return_today_btn.connect("clicked", lambda _b: self.state.reset_to_today())
        folio_top.append(self.return_today_btn)
        folio_inner.append(folio_top)

        # Hairline-framed editorial quotation (no thick left border)
        quote_band = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        quote_band.add_css_class("almanac-quote-band")
        self.today_quote_label = Gtk.Label(xalign=0, wrap=True)
        self.today_quote_label.set_selectable(True)
        self.today_quote_label.set_wrap_mode(Pango.WrapMode.WORD_CHAR)
        self.today_quote_label.add_css_class("almanac-folio-quote")
        quote_band.append(self.today_quote_label)
        folio_inner.append(quote_band)

        # Author & primary source
        attr_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        author_line = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        self.today_author_label = Gtk.Label(xalign=0)
        self.today_author_label.add_css_class("almanac-author-heading")
        author_line.append(self.today_author_label)

        self.today_lifespan_label = Gtk.Label(xalign=0)
        self.today_lifespan_label.add_css_class("almanac-mono")
        self.today_lifespan_label.set_valign(Gtk.Align.BASELINE)
        author_line.append(self.today_lifespan_label)
        attr_box.append(author_line)

        self.today_work_label = Gtk.Label(xalign=0, wrap=True)
        self.today_work_label.add_css_class("almanac-work-italic")
        attr_box.append(self.today_work_label)
        folio_inner.append(attr_box)

        # Controls bar (with plain unstyled hexpand spacer — zero double borders)
        controls = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        controls.add_css_class("almanac-hairline-top")

        random_btn = Gtk.Button(label="Random Quote")
        random_btn.add_css_class("almanac-btn-ink")
        random_btn.connect("clicked", lambda _b: self.state.next_random())
        controls.append(random_btn)

        self.today_bookmark_btn = Gtk.Button(label="Bookmark")
        self.today_bookmark_btn.connect("clicked", self._on_today_toggle_bookmark)
        controls.append(self.today_bookmark_btn)

        copy_btn = Gtk.Button(label="Copy")
        copy_btn.add_css_class("almanac-btn-secondary")
        copy_btn.connect("clicked", self._on_today_copy_plain)
        controls.append(copy_btn)

        md_btn = Gtk.Button(label="Share MD")
        md_btn.add_css_class("almanac-btn-secondary")
        md_btn.connect("clicked", self._on_today_copy_md)
        controls.append(md_btn)

        # Plain unstyled spacer
        controls.append(make_spacer())

        draw_lbl = Gtk.Label(label="Draw from")
        draw_lbl.add_css_class("almanac-muted")
        controls.append(draw_lbl)

        self.today_author_names = ["All 7 Thinkers"] + [
            AUTHOR_META[aid]["name"] for aid in AUTHOR_ORDER
        ]
        self.today_author_dropdown = Gtk.DropDown.new_from_strings(self.today_author_names)
        self.today_author_dropdown.connect("notify::selected", self._on_today_author_dropdown)
        controls.append(self.today_author_dropdown)

        folio_inner.append(controls)
        folio.append(folio_inner)
        columns.append(folio)

        # Right Provenance Rail
        rail = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        rail.set_size_request(290, -1)
        rail.set_valign(Gtk.Align.START)

        rail_title = Gtk.Label(label="Bibliographic Provenance", xalign=0)
        rail_title.add_css_class("almanac-section-title")
        rail.append(rail_title)

        rail_desc = Gtk.Label(
            label="Bundled directly inside the offline dependency library from official, verified editions.",
            xalign=0,
            wrap=True,
        )
        rail_desc.add_css_class("almanac-muted")
        rail.append(rail_desc)

        prov_list = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        prov_list.add_css_class("almanac-hairline-top")
        self.prov_values = {}
        for key, title in (
            ("id", "Catalogue ID"),
            ("translation", "Verified Edition"),
            ("translator", "Translator"),
            ("yearDisplay", "Original Date"),
            ("theme", "Subject"),
        ):
            row = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
            row.add_css_class("almanac-provenance-row")
            dt = Gtk.Label(label=title, xalign=0)
            dt.add_css_class("almanac-muted")
            dd = Gtk.Label(xalign=0, wrap=True)
            dd.set_selectable(True)
            if key in ("id", "yearDisplay"):
                dd.add_css_class("almanac-mono")
            row.append(dt)
            row.append(dd)
            prov_list.append(row)
            self.prov_values[key] = dd
        rail.append(prov_list)

        self.prov_bio_label = Gtk.Label(xalign=0, wrap=True)
        self.prov_bio_label.add_css_class("almanac-muted")
        rail.append(self.prov_bio_label)

        self.browse_author_btn = Gtk.Button()
        self.browse_author_btn.add_css_class("almanac-link-btn")
        self.browse_author_btn.set_halign(Gtk.Align.START)
        self.browse_author_btn.connect("clicked", self._on_browse_current_author)
        rail.append(self.browse_author_btn)

        columns.append(rail)
        outer.append(columns)

        clamp.set_child(outer)
        scroll.set_child(clamp)
        return scroll

    def _on_today_toggle_bookmark(self, _btn):
        added = self.state.toggle_bookmark(self.state.current_quote["id"])
        self.show_toast("Saved to offline bookmarks" if added else "Removed from bookmarks")

    def _on_today_copy_plain(self, _btn):
        if copy_to_clipboard(format_plain(self.state.current_quote)):
            self.show_toast("Quote & verified citation copied")

    def _on_today_copy_md(self, _btn):
        if copy_to_clipboard(format_markdown(self.state.current_quote)):
            self.show_toast("Markdown citation copied")

    def _on_today_author_dropdown(self, dropdown, _param):
        if self._syncing_today_dropdown:
            return
        idx = dropdown.get_selected()
        if idx == 0:
            self.state.set_author_filter("all")
        elif 1 <= idx <= len(AUTHOR_ORDER):
            self.state.set_author_filter(AUTHOR_ORDER[idx - 1])

    def _on_browse_current_author(self, _btn):
        aid = self.state.current_quote["authorId"]
        self._select_archive_author(aid)
        self.stack.set_visible_child_name("archive")

    def _refresh_today(self):
        q = self.state.current_quote
        meta = AUTHOR_META.get(q["authorId"], {"lifespan": "", "bio": "", "name": q["author"]})
        today_str = datetime.date.today().strftime("%A, %-d %B %Y")
        self.today_date_label.set_text(today_str)
        self.today_edition_meta.set_text(
            "·  Daily Edition" if self.state.is_today() else "·  Random Draw"
        )
        self.today_id_label.set_text(q["id"])
        self.today_theme_label.set_text(q["theme"])
        self.return_today_btn.set_visible(not self.state.is_today())
        self.today_quote_label.set_text(f"“{q['text']}”")
        self.today_author_label.set_text(q["author"])
        self.today_lifespan_label.set_text(meta["lifespan"])
        self.today_work_label.set_text(
            f"{q['work']} ({q['yearDisplay']})  ·  {q['section']}"
        )

        saved = self.state.is_bookmarked(q["id"])
        self.today_bookmark_btn.set_label("Bookmarked" if saved else "Bookmark")
        self.today_bookmark_btn.remove_css_class("almanac-btn-secondary")
        self.today_bookmark_btn.remove_css_class("almanac-btn-bookmarked")
        self.today_bookmark_btn.add_css_class(
            "almanac-btn-bookmarked" if saved else "almanac-btn-secondary"
        )

        for key, lbl in self.prov_values.items():
            lbl.set_text(str(q.get(key, "")))
        self.prov_bio_label.set_text(meta["bio"])
        author_count = sum(1 for item in self.state.quotes if item["authorId"] == q["authorId"])
        self.browse_author_btn.set_label(
            f"Browse all {author_count} works by {q['author']} →"
        )

        self._syncing_today_dropdown = True
        if self.state.author_filter == "all":
            self.today_author_dropdown.set_selected(0)
        elif self.state.author_filter in AUTHOR_ORDER:
            self.today_author_dropdown.set_selected(
                AUTHOR_ORDER.index(self.state.author_filter) + 1
            )
        self._syncing_today_dropdown = False

    # -------------------------------------------------------------------------
    # PAGE 2: SEARCHABLE & FILTERABLE ARCHIVE VIEW
    # -------------------------------------------------------------------------
    def _build_archive_page(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        clamp = Adw.Clamp(maximum_size=1120, tightening_threshold=900)
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        outer.set_margin_top(24)
        outer.set_margin_bottom(32)
        outer.set_margin_start(24)
        outer.set_margin_end(24)

        # Header
        header_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        header_row.add_css_class("almanac-utility-bar")
        title_col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        title = Gtk.Label(label="Verified Quotation Archive", xalign=0)
        title.add_css_class("almanac-page-title")
        subtitle = Gtk.Label(
            label=f"Complete built-in offline library of {len(self.state.quotes)} passages sourced from official collected works across seven Marxist theorists.",
            xalign=0,
            wrap=True,
        )
        subtitle.add_css_class("almanac-muted")
        title_col.append(title)
        title_col.append(subtitle)
        header_row.append(title_col)
        header_row.append(make_spacer())

        self.archive_count_label = Gtk.Label(xalign=1)
        self.archive_count_label.add_css_class("almanac-mono")
        self.archive_count_label.set_valign(Gtk.Align.END)
        header_row.append(self.archive_count_label)
        outer.append(header_row)

        # Author segmented filter bar
        filter_strip = Gtk.FlowBox()
        filter_strip.set_selection_mode(Gtk.SelectionMode.NONE)
        filter_strip.set_max_children_per_line(8)
        filter_strip.set_column_spacing(4)
        filter_strip.set_row_spacing(4)
        filter_strip.add_css_class("almanac-filter-strip")

        self.archive_filter_buttons = {}
        first_group = None
        filter_specs = [("all", f"All Thinkers ({len(self.state.quotes)})")]
        for aid in AUTHOR_ORDER:
            cnt = sum(1 for q in self.state.quotes if q["authorId"] == aid)
            filter_specs.append((aid, f"{AUTHOR_META[aid]['short']} ({cnt})"))

        for aid, label in filter_specs:
            btn = Gtk.ToggleButton(label=label)
            btn.add_css_class("almanac-filter-btn")
            if first_group is None:
                first_group = btn
                btn.set_active(True)
            else:
                btn.set_group(first_group)
            btn.connect("toggled", self._on_archive_author_toggled, aid)
            filter_strip.append(btn)
            self.archive_filter_buttons[aid] = btn
        outer.append(filter_strip)

        # Search + Sort bar
        search_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        self.archive_search_entry = Gtk.SearchEntry()
        self.archive_search_entry.set_placeholder_text(
            "Search passages, works, themes, or editions..."
        )
        self.archive_search_entry.set_hexpand(True)
        self.archive_search_entry.connect("search-changed", self._on_archive_search)
        search_row.append(self.archive_search_entry)

        sort_lbl = Gtk.Label(label="Sort by")
        sort_lbl.add_css_class("almanac-muted")
        search_row.append(sort_lbl)

        self.archive_sort_dropdown = Gtk.DropDown.new_from_strings(
            [
                "Author Catalogue",
                "Chronological (Oldest First)",
                "Chronological (Newest First)",
            ]
        )
        self.archive_sort_dropdown.connect("notify::selected", self._on_archive_sort)
        search_row.append(self.archive_sort_dropdown)
        outer.append(search_row)

        # Results container
        self.archive_list_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        outer.append(self.archive_list_box)

        clamp.set_child(outer)
        scroll.set_child(clamp)
        return scroll

    def _select_archive_author(self, aid: str):
        self.archive_author = aid
        btn = self.archive_filter_buttons.get(aid)
        if btn and not btn.get_active():
            btn.set_active(True)
        else:
            self._refresh_archive()

    def _on_archive_author_toggled(self, btn, aid: str):
        if btn.get_active():
            self.archive_author = aid
            self._refresh_archive()

    def _on_archive_search(self, entry):
        self.archive_query = entry.get_text().strip().lower()
        self._refresh_archive()

    def _on_archive_sort(self, dropdown, _param):
        idx = dropdown.get_selected()
        self.archive_sort = ["author", "year-asc", "year-desc"][idx]
        self._refresh_archive()

    def _clear_box(self, box: Gtk.Box):
        child = box.get_first_child()
        while child is not None:
            nxt = child.get_next_sibling()
            box.remove(child)
            child = nxt

    def _refresh_archive(self):
        self._clear_box(self.archive_list_box)
        q_text = self.archive_query

        filtered = []
        for item in self.state.quotes:
            if self.archive_author != "all" and item["authorId"] != self.archive_author:
                continue
            if q_text:
                haystack = " ".join(
                    [
                        item["text"],
                        item["author"],
                        item["work"],
                        item["theme"],
                        item["translation"],
                        item["yearDisplay"],
                        item["id"],
                    ]
                ).lower()
                if q_text not in haystack:
                    continue
            filtered.append(item)

        if self.archive_sort == "year-asc":
            filtered.sort(key=lambda x: x["year"])
        elif self.archive_sort == "year-desc":
            filtered.sort(key=lambda x: x["year"], reverse=True)

        self.archive_count_label.set_text(
            f"Showing {len(filtered)} of {len(self.state.quotes)}"
        )

        if not filtered:
            empty = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
            empty.add_css_class("almanac-card")
            empty.set_margin_top(8)
            inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
            inner.set_margin_top(36)
            inner.set_margin_bottom(36)
            inner.set_halign(Gtk.Align.CENTER)

            h = Gtk.Label(label="No passages match your filter.")
            h.add_css_class("almanac-section-title")
            p = Gtk.Label(label="Try clearing your search query or switching to All Thinkers.")
            p.add_css_class("almanac-muted")
            reset = Gtk.Button(label="Reset Filters")
            reset.add_css_class("almanac-btn-secondary")
            reset.set_halign(Gtk.Align.CENTER)
            reset.connect("clicked", self._reset_archive_filters)
            inner.append(h)
            inner.append(p)
            inner.append(reset)
            empty.append(inner)
            self.archive_list_box.append(empty)
            return

        for quote in filtered:
            self.archive_list_box.append(self._make_archive_row(quote))

    def _reset_archive_filters(self, _btn):
        self.archive_search_entry.set_text("")
        self.archive_query = ""
        self._select_archive_author("all")

    def _make_archive_row(self, quote: dict) -> Gtk.Widget:
        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        card.add_css_class("almanac-card")

        inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        inner.set_margin_top(20)
        inner.set_margin_bottom(20)
        inner.set_margin_start(24)
        inner.set_margin_end(24)

        top = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        qid = Gtk.Label(label=quote["id"])
        qid.add_css_class("almanac-id")
        top.append(qid)

        meta = Gtk.Label(
            label=f"·  {quote['author']}  ·  {quote['yearDisplay']}  ·  {quote['theme']}",
            xalign=0,
        )
        meta.add_css_class("almanac-muted")
        top.append(meta)
        top.append(make_spacer())

        open_btn = Gtk.Button(label="Open in Folio")
        open_btn.add_css_class("almanac-link-btn")
        open_btn.connect("clicked", self._on_open_in_folio, quote)
        top.append(open_btn)
        inner.append(top)

        q_lbl = Gtk.Label(label=f"“{quote['text']}”", xalign=0, wrap=True)
        q_lbl.set_selectable(True)
        q_lbl.set_wrap_mode(Pango.WrapMode.WORD_CHAR)
        q_lbl.add_css_class("almanac-archive-quote")
        inner.append(q_lbl)

        footer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        src_col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        src_col.set_hexpand(True)
        work_lbl = Gtk.Label(
            label=f"{quote['work']} — {quote['section']}", xalign=0, wrap=True
        )
        work_lbl.add_css_class("almanac-work-italic")
        ed_lbl = Gtk.Label(label=quote["translation"], xalign=0, wrap=True)
        ed_lbl.add_css_class("almanac-mono")
        src_col.append(work_lbl)
        src_col.append(ed_lbl)
        footer.append(src_col)

        actions = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        actions.set_valign(Gtk.Align.END)
        saved = self.state.is_bookmarked(quote["id"])
        save_btn = Gtk.Button(label="Saved" if saved else "Save")
        save_btn.add_css_class(
            "almanac-btn-bookmarked" if saved else "almanac-btn-secondary"
        )
        save_btn.connect("clicked", self._on_archive_bookmark, quote["id"])
        actions.append(save_btn)

        copy_btn = Gtk.Button(label="Copy")
        copy_btn.add_css_class("almanac-btn-secondary")
        copy_btn.connect("clicked", self._on_copy_quote, quote)
        actions.append(copy_btn)

        md_btn = Gtk.Button(label="MD")
        md_btn.add_css_class("almanac-btn-secondary")
        md_btn.set_tooltip_text("Copy Markdown citation")
        md_btn.connect("clicked", self._on_copy_quote_md, quote)
        actions.append(md_btn)

        footer.append(actions)
        inner.append(footer)
        card.append(inner)
        return card

    def _on_open_in_folio(self, _btn, quote: dict):
        self.state.set_current_quote(quote)
        self.stack.set_visible_child_name("today")

    def _on_archive_bookmark(self, _btn, quote_id: str):
        added = self.state.toggle_bookmark(quote_id)
        self.show_toast("Saved to offline bookmarks" if added else "Removed from bookmarks")

    def _on_copy_quote(self, _btn, quote: dict):
        if copy_to_clipboard(format_plain(quote)):
            self.show_toast("Quote & verified citation copied")

    def _on_copy_quote_md(self, _btn, quote: dict):
        if copy_to_clipboard(format_markdown(quote)):
            self.show_toast("Markdown citation copied")

    # -------------------------------------------------------------------------
    # PAGE 3: BOOKMARKS VIEW (SAVED QUOTES & PERSONAL STUDY NOTES)
    # -------------------------------------------------------------------------
    def _build_bookmarks_page(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        clamp = Adw.Clamp(maximum_size=1120, tightening_threshold=900)
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        outer.set_margin_top(24)
        outer.set_margin_bottom(32)
        outer.set_margin_start(24)
        outer.set_margin_end(24)

        header_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        header_row.add_css_class("almanac-utility-bar")

        title_col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        title = Gtk.Label(label="Saved Bookmarks", xalign=0)
        title.add_css_class("almanac-page-title")
        subtitle = Gtk.Label(
            label="Stored locally on this device for offline reading and personal study annotations.",
            xalign=0,
            wrap=True,
        )
        subtitle.add_css_class("almanac-muted")
        title_col.append(title)
        title_col.append(subtitle)
        header_row.append(title_col)
        header_row.append(make_spacer())

        self.bookmarks_export_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.bookmarks_export_box.set_valign(Gtk.Align.END)

        exp_md = Gtk.Button(label="Export Markdown")
        exp_md.add_css_class("almanac-btn-secondary")
        exp_md.connect("clicked", self._on_export_bookmarks_md)
        self.bookmarks_export_box.append(exp_md)

        exp_json = Gtk.Button(label="Export JSON")
        exp_json.add_css_class("almanac-btn-secondary")
        exp_json.connect("clicked", self._on_export_bookmarks_json)
        self.bookmarks_export_box.append(exp_json)
        header_row.append(self.bookmarks_export_box)
        outer.append(header_row)

        self.bookmarks_list_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        outer.append(self.bookmarks_list_box)

        clamp.set_child(outer)
        scroll.set_child(clamp)
        return scroll

    def _refresh_bookmarks(self):
        self._clear_box(self.bookmarks_list_box)
        self.bookmarks_stack_page.set_badge_number(len(self.state.bookmarks))

        resolved = []
        for entry in self.state.bookmarks:
            quote = self.state.quote_by_id.get(entry["quoteId"])
            if quote:
                resolved.append((entry, quote))

        self.bookmarks_export_box.set_visible(len(resolved) > 0)

        if not resolved:
            card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
            card.add_css_class("almanac-card")
            inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
            inner.set_margin_top(42)
            inner.set_margin_bottom(42)
            inner.set_margin_start(24)
            inner.set_margin_end(24)
            inner.set_halign(Gtk.Align.CENTER)

            h = Gtk.Label(label="No bookmarked passages yet")
            h.add_css_class("almanac-section-title")
            p = Gtk.Label(
                label=f"Bookmark today’s passage or browse the {len(self.state.quotes)}-quote archive to keep a personal study collection offline.",
                wrap=True,
                justify=Gtk.Justification.CENTER,
            )
            p.add_css_class("almanac-muted")
            btn = Gtk.Button(label="Explore Verified Archive")
            btn.add_css_class("almanac-btn-crimson")
            btn.set_halign(Gtk.Align.CENTER)
            btn.set_margin_top(6)
            btn.connect("clicked", lambda _b: self.stack.set_visible_child_name("archive"))

            inner.append(h)
            inner.append(p)
            inner.append(btn)
            card.append(inner)
            self.bookmarks_list_box.append(card)
            return

        for entry, quote in resolved:
            self.bookmarks_list_box.append(self._make_bookmark_card(entry, quote))

    def _make_bookmark_card(self, entry: dict, quote: dict) -> Gtk.Widget:
        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        card.add_css_class("almanac-card")

        inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        inner.set_margin_top(22)
        inner.set_margin_bottom(22)
        inner.set_margin_start(26)
        inner.set_margin_end(26)

        top = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        qid = Gtk.Label(label=quote["id"])
        qid.add_css_class("almanac-id")
        top.append(qid)

        saved_display = entry.get("savedAt", "")[:10]
        meta = Gtk.Label(label=f"·  {quote['author']}  ·  Saved {saved_display}", xalign=0)
        meta.add_css_class("almanac-muted")
        top.append(meta)
        top.append(make_spacer())

        copy_btn = Gtk.Button(label="Copy")
        copy_btn.add_css_class("almanac-btn-secondary")
        copy_btn.connect("clicked", self._on_copy_quote, quote)
        top.append(copy_btn)

        md_btn = Gtk.Button(label="MD")
        md_btn.add_css_class("almanac-btn-secondary")
        md_btn.connect("clicked", self._on_copy_quote_md, quote)
        top.append(md_btn)

        remove_btn = Gtk.Button(label="Remove")
        remove_btn.add_css_class("almanac-btn-danger")
        remove_btn.connect("clicked", self._on_remove_bookmark, quote["id"])
        top.append(remove_btn)
        inner.append(top)

        q_lbl = Gtk.Label(label=f"“{quote['text']}”", xalign=0, wrap=True)
        q_lbl.set_selectable(True)
        q_lbl.set_wrap_mode(Pango.WrapMode.WORD_CHAR)
        q_lbl.add_css_class("almanac-archive-quote")
        inner.append(q_lbl)

        src_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        work_lbl = Gtk.Label(
            label=f"{quote['work']} ({quote['yearDisplay']}) — {quote['section']}",
            xalign=0,
            wrap=True,
        )
        work_lbl.add_css_class("almanac-work-italic")
        ed_lbl = Gtk.Label(label=quote["translation"], xalign=0, wrap=True)
        ed_lbl.add_css_class("almanac-mono")
        src_box.append(work_lbl)
        src_box.append(ed_lbl)
        inner.append(src_box)

        # Editable offline personal study note
        note_section = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        note_section.add_css_class("almanac-hairline-top")
        note_lbl = Gtk.Label(label="Personal Study Note (stored offline)", xalign=0)
        note_lbl.add_css_class("almanac-muted")
        note_section.append(note_lbl)

        note_frame = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        note_frame.add_css_class("almanac-note-frame")

        tv = Gtk.TextView()
        tv.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        tv.set_size_request(-1, 56)
        tv.add_css_class("almanac-note-view")
        buf = tv.get_buffer()
        buf.set_text(entry.get("note", ""))
        buf.connect("changed", self._on_note_changed, quote["id"])
        note_frame.append(tv)
        note_section.append(note_frame)

        inner.append(note_section)
        card.append(inner)
        return card

    def _on_note_changed(self, buf, quote_id: str):
        start, end = buf.get_bounds()
        self.state.update_note(quote_id, buf.get_text(start, end, True))

    def _on_remove_bookmark(self, _btn, quote_id: str):
        self.state.remove_bookmark(quote_id)
        self.show_toast("Removed from bookmarks")

    def _on_export_bookmarks_md(self, _btn):
        lines = [
            "# Red Almanac — Saved Bookmarks",
            "",
            f"Exported offline on {datetime.date.today().isoformat()}",
            "",
        ]
        for entry in self.state.bookmarks:
            q = self.state.quote_by_id.get(entry["quoteId"])
            if not q:
                continue
            lines.append(format_markdown(q))
            if entry.get("note", "").strip():
                lines.append("")
                lines.append(f"*Study Note:* {entry['note'].strip()}")
            lines.extend(["", "---", ""])
        out_path = data_dir() / "red-almanac-bookmarks.md"
        out_path.write_text("\n".join(lines), encoding="utf-8")
        copy_to_clipboard("\n".join(lines))
        self.show_toast(f"Exported Markdown to {out_path.name} (and copied)")

    def _on_export_bookmarks_json(self, _btn):
        payload = []
        for entry in self.state.bookmarks:
            q = self.state.quote_by_id.get(entry["quoteId"])
            if q:
                item = dict(q)
                item["savedAt"] = entry.get("savedAt", "")
                item["note"] = entry.get("note", "")
                payload.append(item)
        out_path = data_dir() / "red-almanac-bookmarks.json"
        out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        self.show_toast(f"Exported JSON to {out_path.name}")

    # -------------------------------------------------------------------------
    # PAGE 4: WIDGET TAB (MATCHES --widget CLI MODE)
    # -------------------------------------------------------------------------
    def _build_widget_page(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        clamp = Adw.Clamp(maximum_size=1120, tightening_threshold=900)
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=24)
        outer.set_margin_top(24)
        outer.set_margin_bottom(32)
        outer.set_margin_start(24)
        outer.set_margin_end(24)

        # Header
        header_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        header_row.add_css_class("almanac-utility-bar")
        title_col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        title = Gtk.Label(label="Linux Desktop Widget", xalign=0)
        title.add_css_class("almanac-page-title")
        subtitle = Gtk.Label(
            label="Minimal, zero-distraction widget matching compact --widget CLI mode.",
            xalign=0,
            wrap=True,
        )
        subtitle.add_css_class("almanac-muted")
        title_col.append(title)
        title_col.append(subtitle)
        header_row.append(title_col)
        header_row.append(make_spacer())

        launch_btn = Gtk.Button(label="Open Standalone Widget Window")
        launch_btn.add_css_class("almanac-btn-secondary")
        launch_btn.set_valign(Gtk.Align.END)
        launch_btn.connect("clicked", self._on_launch_standalone_widget)
        header_row.append(launch_btn)
        outer.append(header_row)

        # 2-column stage + configuration rail
        columns = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=24)

        stage = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        stage.add_css_class("almanac-desktop-stage")
        stage.set_hexpand(True)

        panel = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        panel.add_css_class("almanac-panel-bar")
        panel.append(Gtk.Label(label="Activities"))
        panel.append(make_spacer())
        panel.append(Gtk.Label(label=datetime.date.today().strftime("%a %-d %b")))
        panel.append(make_spacer())
        panel.append(Gtk.Label(label="Wayland · Offline"))
        stage.append(panel)

        stage_center = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        stage_center.set_margin_top(36)
        stage_center.set_margin_bottom(36)
        stage_center.set_margin_start(24)
        stage_center.set_margin_end(24)
        stage_center.set_vexpand(True)

        self.tab_widget_card = DesktopWidgetCard(
            quotes=self.state.quotes,
            get_quote_cb=lambda: self.state.current_quote,
            is_today_cb=lambda: self.state.is_today(),
            is_bookmarked_cb=self.state.is_bookmarked,
            on_toggle_bookmark=self.state.toggle_bookmark,
            on_today=self.state.reset_to_today,
            on_random=self.state.next_random,
            on_author_change=self.state.set_author_filter,
            on_toast=self.show_toast,
            dark_surface=self.widget_preview_dark,
            compact=self.widget_preview_compact,
            show_edition=self.widget_preview_edition,
        )
        stage_center.append(self.tab_widget_card)
        stage.append(stage_center)
        columns.append(stage)

        # Right Configuration Rail
        rail = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        rail.add_css_class("almanac-card")
        rail.set_size_request(290, -1)
        rail.set_valign(Gtk.Align.START)

        rail_inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        rail_inner.set_margin_top(22)
        rail_inner.set_margin_bottom(22)
        rail_inner.set_margin_start(22)
        rail_inner.set_margin_end(22)

        r_title = Gtk.Label(label="Widget Appearance", xalign=0)
        r_title.add_css_class("almanac-section-title")
        r_sub = Gtk.Label(
            label="Customize the widget preview or launch compact mode with --widget.",
            xalign=0,
            wrap=True,
        )
        r_sub.add_css_class("almanac-muted")
        rail_inner.append(r_title)
        rail_inner.append(r_sub)

        # Theme switcher
        surf_lbl = Gtk.Label(label="Desktop Theme", xalign=0)
        surf_lbl.add_css_class("almanac-muted")
        rail_inner.append(surf_lbl)

        surf_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        surf_row.set_homogeneous(True)
        dark_btn = Gtk.ToggleButton(label="Adwaita Dark")
        dark_btn.add_css_class("almanac-btn-secondary")
        dark_btn.set_active(True)
        light_btn = Gtk.ToggleButton(label="Paper Light")
        light_btn.add_css_class("almanac-btn-secondary")
        light_btn.set_group(dark_btn)
        dark_btn.connect("toggled", self._on_widget_surface_toggled, True)
        light_btn.connect("toggled", self._on_widget_surface_toggled, False)
        surf_row.append(dark_btn)
        surf_row.append(light_btn)
        rail_inner.append(surf_row)

        # Footprint switcher
        size_lbl = Gtk.Label(label="Widget Footprint", xalign=0)
        size_lbl.add_css_class("almanac-muted")
        rail_inner.append(size_lbl)

        size_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        size_row.set_homogeneous(True)
        compact_btn = Gtk.ToggleButton(label="Compact (380px)")
        compact_btn.add_css_class("almanac-btn-secondary")
        std_btn = Gtk.ToggleButton(label="Standard (480px)")
        std_btn.add_css_class("almanac-btn-secondary")
        std_btn.set_group(compact_btn)
        std_btn.set_active(True)
        compact_btn.connect("toggled", self._on_widget_size_toggled, True)
        std_btn.connect("toggled", self._on_widget_size_toggled, False)
        size_row.append(compact_btn)
        size_row.append(std_btn)
        rail_inner.append(size_row)

        # Show edition toggle
        ed_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        ed_row.add_css_class("almanac-hairline-top")
        ed_lbl = Gtk.Label(label="Show verified edition line", xalign=0)
        ed_row.append(ed_lbl)
        ed_row.append(make_spacer())
        ed_switch = Gtk.Switch()
        ed_switch.set_active(True)
        ed_switch.connect("state-set", self._on_widget_edition_toggled)
        ed_row.append(ed_switch)
        rail_inner.append(ed_row)

        # CLI launch hint
        cli_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        cli_box.add_css_class("almanac-hairline-top")
        cli_lbl = Gtk.Label(label="CLI Compact Widget Command", xalign=0)
        cli_lbl.add_css_class("almanac-muted")
        cli_cmd = Gtk.Label(label="flatpak run org.redalmanac.Quotes --widget", xalign=0, wrap=True)
        cli_cmd.set_selectable(True)
        cli_cmd.add_css_class("almanac-mono")
        cli_box.append(cli_lbl)
        cli_box.append(cli_cmd)
        rail_inner.append(cli_box)

        rail.append(rail_inner)
        columns.append(rail)
        outer.append(columns)

        clamp.set_child(outer)
        scroll.set_child(clamp)
        return scroll

    def _on_widget_surface_toggled(self, btn, dark: bool):
        if btn.get_active():
            self.widget_preview_dark = dark
            self.tab_widget_card.apply_appearance(
                self.widget_preview_dark,
                self.widget_preview_compact,
                self.widget_preview_edition,
            )

    def _on_widget_size_toggled(self, btn, compact: bool):
        if btn.get_active():
            self.widget_preview_compact = compact
            self.tab_widget_card.apply_appearance(
                self.widget_preview_dark,
                self.widget_preview_compact,
                self.widget_preview_edition,
            )

    def _on_widget_edition_toggled(self, _switch, active: bool):
        self.widget_preview_edition = active
        self.tab_widget_card.apply_appearance(
            self.widget_preview_dark,
            self.widget_preview_compact,
            self.widget_preview_edition,
        )
        return False

    def _on_launch_standalone_widget(self, _btn):
        win = RedAlmanacWidgetWindow(self.app, self.state, standalone_cli=False)
        win.present()

    # -------------------------------------------------------------------------
    # GLOBAL STATE SYNC
    # -------------------------------------------------------------------------
    def _on_state_changed(self):
        dark = self.state.is_dark()
        if dark:
            self.add_css_class("dark-mode")
            self.theme_btn.set_icon_name("weather-clear-symbolic")
        else:
            self.remove_css_class("dark-mode")
            self.theme_btn.set_icon_name("weather-clear-night-symbolic")

        self._refresh_today()
        self._refresh_archive()
        self._refresh_bookmarks()
        self.tab_widget_card.sync_author_dropdown(self.state.author_filter)
        self.tab_widget_card.refresh()


class RedAlmanacApp(Adw.Application):
    def __init__(self, widget_mode: bool = False):
        super().__init__(application_id=APP_ID, flags=Gio.ApplicationFlags.FLAGS_NONE)
        self.widget_mode = widget_mode
        self.quotes = load_quotes()
        self.state = None
        self._css_loaded = False

    def _load_css(self):
        if self._css_loaded:
            return
        display = Gdk.Display.get_default()
        if not display:
            return
        provider = Gtk.CssProvider()
        if hasattr(provider, "load_from_string"):
            provider.load_from_string(APP_CSS)
        else:
            provider.load_from_data(APP_CSS.encode("utf-8"))
        Gtk.StyleContext.add_provider_for_display(
            display, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )
        self._css_loaded = True

    def do_activate(self):
        self._load_css()
        if self.state is None:
            self.state = AlmanacState(self.quotes)

        win = self.props.active_window
        if not win:
            if self.widget_mode:
                win = RedAlmanacWidgetWindow(self, self.state, standalone_cli=True)
            else:
                win = RedAlmanacWindow(self, self.state)
        win.present()


def main():
    widget_mode = "--widget" in sys.argv
    app = RedAlmanacApp(widget_mode=widget_mode)
    clean_args = [arg for arg in sys.argv if arg != "--widget"]
    return app.run(clean_args)


if __name__ == "__main__":
    sys.exit(main())
