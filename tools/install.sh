#!/bin/sh
# Rebuild the Plasma style, install it, and force Plasma to reload it.
set -e
cd "$(dirname "$0")/.."
python3 tools/build_plasma_style.py >/dev/null
dst="$HOME/.local/share/plasma/desktoptheme/brutalpop"
rm -rf "$dst" && cp -r plasma-style/brutalpop "$dst"
rm -f "$HOME"/.cache/plasma_theme_brutalpop* "$HOME"/.cache/ksvg-elements* 2>/dev/null || true
plasma-apply-desktoptheme default >/dev/null
sleep 1
plasma-apply-desktoptheme brutalpop

# window decoration
python3 tools/build_aurorae.py >/dev/null
adst="$HOME/.local/share/aurorae/themes/BrutalPop"
rm -rf "$adst" && cp -r aurorae/BrutalPop "$adst"
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.kwin.aurorae
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme __aurorae__svg__BrutalPop
gdbus call --session --dest org.kde.KWin --object-path /KWin --method org.kde.KWin.reconfigure >/dev/null

# wallpaper + global theme (installed, not applied)
python3 tools/build_global.py >/dev/null
rm -rf "$HOME/.local/share/wallpapers/BrutalPop" && cp -r wallpaper/BrutalPop "$HOME/.local/share/wallpapers/"
lnf="$HOME/.local/share/plasma/look-and-feel/io.github.y0av.brutalpop.desktop"
rm -rf "$lnf" && mkdir -p "$(dirname "$lnf")" && cp -r look-and-feel/io.github.y0av.brutalpop.desktop "$lnf"

# cursors (installed, applied only if already selected)
python3 tools/build_cursors.py >/dev/null
# the cursor settings page only scans ~/.icons on this system, not ~/.local/share/icons
rm -rf "$HOME/.local/share/icons/BrutalPop" "$HOME/.icons/BrutalPop" && mkdir -p "$HOME/.icons" && cp -a cursors/BrutalPop "$HOME/.icons/"

# folder icons
python3 tools/build_icons.py >/dev/null
rm -rf "$HOME/.local/share/icons/BrutalPopFolders" && cp -r icons/BrutalPopFolders "$HOME/.local/share/icons/"
