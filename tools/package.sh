#!/bin/sh
# Build every part and write one store-ready archive per KDE Store product into dist/.
set -e
cd "$(dirname "$0")/.."
python3 tools/build_plasma_style.py >/dev/null
python3 tools/build_aurorae.py >/dev/null
python3 tools/build_global.py >/dev/null
rm -rf dist && mkdir dist
cp color-schemes/BrutalPop.colors dist/
tar -czf dist/BrutalPop-plasma-style.tar.gz -C plasma-style brutalpop
tar -czf dist/BrutalPop-window-decoration.tar.gz -C aurorae BrutalPop
tar -czf dist/BrutalPop-wallpaper.tar.gz -C wallpaper BrutalPop
python3 tools/build_cursors.py >/dev/null
tar -czf dist/BrutalPop-cursors.tar.gz -C cursors BrutalPop
python3 tools/build_icons.py >/dev/null
tar -czf dist/BrutalPop-folder-icons.tar.gz -C icons BrutalPopFolders
tar -czf dist/BrutalPop-global-theme.tar.gz -C look-and-feel io.github.y0av.brutalpop.desktop
ls -la dist
