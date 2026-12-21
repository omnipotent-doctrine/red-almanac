import Clutter from 'gi://Clutter';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import Pango from 'gi://Pango';
import St from 'gi://St';

import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as PanelMenu from 'resource:///org/gnome/shell/ui/panelMenu.js';
import * as PopupMenu from 'resource:///org/gnome/shell/ui/popupMenu.js';

const FLATPAK_APP_ID = 'org.redalmanac.Quotes';

function getDailyQuote(quotes) {
    const now = GLib.DateTime.new_now_local();
    const key = now.format('%Y-%m-%d');
    let hash = 2166136261;
    for (let i = 0; i < key.length; i++) {
        hash ^= key.charCodeAt(i);
        hash = Math.imul(hash, 16777619);
    }
    return quotes[Math.abs(hash) % quotes.length];
}

export default class RedAlmanacIndicatorExtension extends Extension {
    enable() {
        this._quotes = this._loadQuotes();
        this._currentQuote = this._quotes.length > 0
            ? getDailyQuote(this._quotes)
            : null;
        this._copyTimeoutId = 0;

        this._indicator = new PanelMenu.Button(0.5, this.metadata.name, false);
        this._indicator.add_style_class_name('red-almanac-button');

        const iconFile = Gio.File.new_for_path(
            GLib.build_filenamev([this.path, 'icons', 'hamsic-symbolic.svg'])
        );
        const icon = new St.Icon({
            gicon: Gio.FileIcon.new(iconFile),
            style_class: 'system-status-icon red-almanac-panel-icon',
            icon_size: 16,
        });
        this._indicator.add_child(icon);

        this._buildMenu();
        this._renderQuote();

        Main.panel.addToStatusArea(this.uuid, this._indicator);
    }

    disable() {
        if (this._copyTimeoutId) {
            GLib.Source.remove(this._copyTimeoutId);
            this._copyTimeoutId = 0;
        }

        if (this._indicator) {
            this._indicator.destroy();
            this._indicator = null;
        }

        this._quoteLabel = null;
        this._metaLabel = null;
        this._copyButton = null;
        this._quotes = null;
        this._currentQuote = null;
    }

    _loadQuotes() {
        try {
            const file = Gio.File.new_for_path(
                GLib.build_filenamev([this.path, 'quotes.json'])
            );
            const [ok, bytes] = file.load_contents(null);
            if (!ok)
                return [];
            const decoded = new TextDecoder('utf-8').decode(bytes);
            const parsed = JSON.parse(decoded);
            return Array.isArray(parsed) ? parsed : [];
        } catch (err) {
            console.error(`[${this.uuid}] Failed to read quotes.json:`, err);
            return [];
        }
    }

    _buildMenu() {
        const item = new PopupMenu.PopupBaseMenuItem({
            reactive: false,
            can_focus: false,
            style_class: 'red-almanac-menu-item',
        });
        item.setOrnament(PopupMenu.Ornament.HIDDEN);

        const container = new St.BoxLayout({
            orientation: Clutter.Orientation.VERTICAL,
            style_class: 'red-almanac-popup',
            x_expand: true,
        });

        this._quoteLabel = new St.Label({
            style_class: 'red-almanac-quote',
            x_expand: true,
        });
        this._quoteLabel.clutter_text.set_line_wrap(true);
        this._quoteLabel.clutter_text.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR);
        this._quoteLabel.clutter_text.set_ellipsize(Pango.EllipsizeMode.NONE);
        container.add_child(this._quoteLabel);

        this._metaLabel = new St.Label({
            style_class: 'red-almanac-meta',
            x_expand: true,
        });
        this._metaLabel.clutter_text.set_line_wrap(true);
        container.add_child(this._metaLabel);

        const actions = new St.BoxLayout({
            orientation: Clutter.Orientation.HORIZONTAL,
            style_class: 'red-almanac-actions',
            x_expand: true,
        });

        const nextButton = new St.Button({
            label: 'Next',
            style_class: 'red-almanac-action-btn red-almanac-action-primary',
            can_focus: true,
            x_expand: true,
        });
        nextButton.connect('clicked', () => this._nextRandomQuote());

        this._copyButton = new St.Button({
            label: 'Copy',
            style_class: 'red-almanac-action-btn',
            can_focus: true,
            x_expand: true,
        });
        this._copyButton.connect('clicked', () => this._copyCurrentQuote());

        const openButton = new St.Button({
            label: 'Open App',
            style_class: 'red-almanac-action-btn',
            can_focus: true,
            x_expand: true,
        });
        openButton.connect('clicked', () => this._openFlatpakApp());

        actions.add_child(nextButton);
        actions.add_child(this._copyButton);
        actions.add_child(openButton);
        container.add_child(actions);

        item.add_child(container);
        this._indicator.menu.addMenuItem(item);
    }

    _renderQuote() {
        if (!this._quoteLabel || !this._metaLabel)
            return;

        if (!this._currentQuote) {
            this._quoteLabel.text = 'No bundled quotes found.';
            this._metaLabel.text = '';
            return;
        }

        const year = this._currentQuote.yearDisplay ?? String(this._currentQuote.year);
        this._quoteLabel.text = `“${this._currentQuote.text}”`;
        this._metaLabel.text = `— ${this._currentQuote.author}, ${year}`;
    }

    _nextRandomQuote() {
        if (!this._quotes || this._quotes.length === 0)
            return;

        if (this._quotes.length === 1) {
            this._currentQuote = this._quotes[0];
            this._renderQuote();
            return;
        }

        let next = this._currentQuote;
        while (next === this._currentQuote) {
            const idx = Math.floor(Math.random() * this._quotes.length);
            next = this._quotes[idx];
        }

        this._currentQuote = next;
        this._renderQuote();
    }

    _copyCurrentQuote() {
        if (!this._currentQuote)
            return;

        const year = this._currentQuote.yearDisplay ?? String(this._currentQuote.year);
        const text = `“${this._currentQuote.text}” — ${this._currentQuote.author} (${year})`;
        St.Clipboard.get_default().set_text(St.ClipboardType.CLIPBOARD, text);

        if (this._copyTimeoutId) {
            GLib.Source.remove(this._copyTimeoutId);
            this._copyTimeoutId = 0;
        }

        if (this._copyButton)
            this._copyButton.label = 'Copied';

        this._copyTimeoutId = GLib.timeout_add(GLib.PRIORITY_DEFAULT, 1500, () => {
            if (this._copyButton)
                this._copyButton.label = 'Copy';
            this._copyTimeoutId = 0;
            return GLib.SOURCE_REMOVE;
        });
    }

    _openFlatpakApp() {
        this._indicator?.menu.close();
        try {
            Gio.Subprocess.new(
                ['flatpak', 'run', FLATPAK_APP_ID],
                Gio.SubprocessFlags.NONE
            );
        } catch (err) {
            console.error(`[${this.uuid}] Failed to launch ${FLATPAK_APP_ID}:`, err);
        }
    }
}
