# Brutal Pop: build notes

## Status (2026-11-26)
1. Colour scheme: done (`color-schemes/BrutalPop.colors`)
2. Plasma style: done, applied on the dev machine (`tools/install.sh` rebuilds + reloads)
3. Window decoration (Aurorae): done (`tools/build_aurorae.py`, installed by `tools/install.sh`)
4. Global theme package: built + installed, not applied (`tools/build_global.py`). `tools/package.sh` writes store archives to `dist/`.

## Decisions
- Global theme layout script sets `panel.floating = true` (popups only float off a floating panel).
  Docked panel stays the primary design target, since most users won't apply the theme's layout.
  Store description: "Looks best with a floating panel".

## Plasma style gotchas learned
- Panel items (tasks, popup-open indicator in `tabbar.svg`) draw over the panel's full thickness,
  so their location variants keep a transparent band over the panel border.
- Tooltips/panels draw a separate `shadow` frame; if missing Plasma reuses the main frame
  (box in a box). Ship an empty `shadow` frame.
- 1px-tall rects leave seams at 150% scaling; the generator merges runs into larger rects.
- Popups touching a screen edge or docked panel lose that side's border. Theme can't add a gap.

## Unchecked live
Calendar, system tray popups, pressed buttons, floating panel frame, titlebar button hover/pressed, maximized active titlebar.

## Before publishing
- Replace `contents/previews/*` (currently rendered from the mockup) with real screenshots of a clean desktop.
- Upload order: colour scheme, Plasma style, window decoration, wallpaper, then global theme.
- Then add their store IDs to the global theme's metadata.json as
  `"X-KPackage-Dependencies": ["kns://<knsrc>/api.kde-look.org/<content id>", ...]` so installing the
  global theme pulls the parts in. Test one install from the store end to end.
- Wallpaper and previews need a license line in the store description (CC-BY-SA-4.0 set in wallpaper metadata).

## Add-ons (2026-11-26)
- Splash screen (`src/splash/Splash.qml`), cursors (`tools/build_cursors.py`), folder icons (`tools/build_icons.py`): done, applied on the dev machine.
- Kvantum (in-app widgets): skipped for v1. Users must install it themselves and the store/global theme can't pull it in. Revisit if users ask.
- Cursor themes must live in ~/.icons here; the cursor settings page doesn't scan ~/.local/share/icons.

## Published (2026-11-26)
- GitHub: https://github.com/y0av/brutal-pop (public)
- KDE Store, all v0.1 under y0av: global theme 2382806; colors 2382800, plasma style 2382801, decoration 2382802, cursors 2382803, folder icons 2382804, wallpaper 2382805.
- Global theme's X-KPackage-Dependencies point at the six IDs (STORE_DEPENDENCIES in tools/build_global.py). Updating a part: upload the new archive to that product's Files step; IDs stay.
- store/products.json holds titles, categories, descriptions and screenshots used for the listings. Uploaded through Firefox Marionette.
