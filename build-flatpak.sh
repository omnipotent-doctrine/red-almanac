#!/usr/bin/env bash
set -euo pipefail

echo "==> Ensuring Flathub remote and GNOME 50 runtime are available..."
flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
flatpak install --user -y flathub org.gnome.Platform//50 org.gnome.Sdk//50

echo "==> Building and installing org.redalmanac.Quotes Flatpak..."
flatpak-builder --user --install --force-clean build-dir org.redalmanac.Quotes.json

echo "==> Exporting portable single-file red-almanac.flatpak bundle..."
flatpak-builder --repo=repo --force-clean build-dir org.redalmanac.Quotes.json
flatpak build-bundle repo red-almanac.flatpak org.redalmanac.Quotes

echo ""
echo "Done! Launch with:"
echo "  flatpak run org.redalmanac.Quotes"
echo "Or compact desktop widget mode:"
echo "  flatpak run org.redalmanac.Quotes --widget"
