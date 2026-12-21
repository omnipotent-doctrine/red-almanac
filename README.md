# Red Almanac

> *Seize the means of daily reflection. No cloud, no telemetry, no compromise. All power to the local runtime.*

Offline-first daily Marxist quote reader (210 verified quotes—30 each from Karl Marx, Friedrich Engels, Vladimir Lenin, Joseph Stalin, Mao Zedong, Ho Chi Minh, and Rosa Luxemburg). Includes both a sandboxed **GTK4 / Libadwaita Flatpak app** (with compact widget mode) and a minimal **GNOME Shell 50 / 51 top-bar extension**.

## Screenshots
<img width="510" height="318" alt="Gnome Shell Top-Bar Popup" src="https://github.com/user-attachments/assets/17b1b0fb-1431-4c2e-b6b5-86eb220ea693" />
<img width="1920" height="1080" alt="red-almanac Homepage" src="https://github.com/user-attachments/assets/b5d00188-51a3-41b0-8bc0-ee1c1c7fc00a" />
<img width="980" height="962" alt="Widget window" src="https://github.com/user-attachments/assets/524dd5da-d1a2-4f91-b460-304540cffb5f" />


> **Note:** This is a personal, AI-assisted ("vibe-coded") project built with Google AI Studio for local offline use on Fedora Silverblue. It is not submitted to Flathub or extensions.gnome.org.

---

## 1. Linux Flatpak & Desktop Widget

### Quick Build & Install (Any Linux Distro)

Prerequisites: `flatpak` and `flatpak-builder` (on Fedora Silverblue, you can run `org.flatpak.Builder` via Flatpak without layering packages).

- **Fedora (Workstation)**: `sudo dnf install flatpak flatpak-builder`
- **Ubuntu / Debian / Mint**: `sudo apt install flatpak flatpak-builder`
- **Arch / Manjaro / EndeavourOS**: `sudo pacman -S flatpak flatpak-builder`
- **openSUSE**: `sudo zypper install flatpak flatpak-builder`
- **Void Linux**: `sudo xbps-install -S flatpak flatpak-builder`

Then run:

```bash
chmod +x build-flatpak.sh
./build-flatpak.sh
```

Or build directly with the Flatpak builder (no OS layering required):

```bash
flatpak install --user flathub org.gnome.Platform//50 org.gnome.Sdk//50
flatpak run org.flatpak.Builder --user --install --force-clean build-dir org.redalmanac.Quotes.json
```

### Running the App & Desktop Widget

- Standard window (Today, Archive, Bookmarks, Widget): `flatpak run org.redalmanac.Quotes`
- Compact desktop widget: `flatpak run org.redalmanac.Quotes --widget`

---

## 2. GNOME Shell Top-Bar Extension

Minimal red hammer-and-sickle indicator in the top panel with a compact popup showing the current quote, author, and year, alongside **Next**, **Copy**, and **Open App** buttons. *(Works standalone; requires the Flatpak above for the **Open App** button.)*

```bash
bash red-almanac-indicator@redalmanac.org/install.sh
```

Log out and log back in once (required on Wayland), then enable it:

```bash
gnome-extensions enable red-almanac-indicator@redalmanac.org
```

*(Supports GNOME Shell 50 and 51 via `metadata.json`.)*

---

## Sandbox & Offline Guarantee

The Flatpak manifest (`org.redalmanac.Quotes.json`) targets the supported **GNOME 50** runtime and requests **no network permission** (`--share=network` is intentionally omitted). All 210 verified quotations (30 per thinker) are bundled inside `/app/share/red-almanac/quotes.json`, and bookmarks with study notes are saved locally inside `$XDG_DATA_HOME/red-almanac/bookmarks.json`.
