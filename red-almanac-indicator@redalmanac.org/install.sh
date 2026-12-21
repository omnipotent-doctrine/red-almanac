#!/usr/bin/env bash
set -euo pipefail

UUID="red-almanac-indicator@redalmanac.org"
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
EXT_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/gnome-shell/extensions/$UUID"

mkdir -p "$EXT_DIR/icons"
install -Dm644 "$SCRIPT_DIR/metadata.json" "$EXT_DIR/metadata.json"
install -Dm644 "$SCRIPT_DIR/extension.js" "$EXT_DIR/extension.js"
install -Dm644 "$SCRIPT_DIR/stylesheet.css" "$EXT_DIR/stylesheet.css"
install -Dm644 "$SCRIPT_DIR/quotes.json" "$EXT_DIR/quotes.json"
install -Dm644 "$SCRIPT_DIR/icons/hamsic-symbolic.svg" "$EXT_DIR/icons/hamsic-symbolic.svg"

echo "Installed $UUID into $EXT_DIR"

if command -v gnome-extensions >/dev/null 2>&1; then
    if gnome-extensions enable "$UUID" 2>/dev/null; then
        echo "Enabled $UUID."
    else
        echo "Copied cleanly without modifying the OS image."
        echo "On Wayland / Fedora Silverblue, log out and back in once, then run:"
        echo "  gnome-extensions enable $UUID"
    fi
else
    echo "Copied cleanly. Log out and back in, then enable $UUID in GNOME Extensions."
fi
