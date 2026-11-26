#!/usr/bin/env python3
"""Generate the Brutal Pop folder icon theme.

Only folders and a few places icons are drawn; everything else is inherited
from Breeze Dark. Flat accent folders with an ink stroke and an ink glyph, as
in the mockup's file manager.
"""
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = "BrutalPopFolders"
OUT = ROOT / "icons" / NAME
CHROME = shutil.which("google-chrome") or shutil.which("chromium")

INK, CREAM, PINK, LEMON, MINT, CYAN = "#15141a", "#f4efe6", "#ff5fa2", "#ffe14d", "#4ff0b8", "#4dc9ff"
LILAC, ORANGE = "#b18cff", "#ff8a3d"

S = f"stroke:{INK};stroke-width:3;stroke-linejoin:miter"
G = f"fill:none;stroke:{INK};stroke-width:3.5;stroke-linecap:square;stroke-linejoin:miter"


def folder(colour, glyph="", open_=False):
    back = f'<path d="M6 12 H26 L31 18 H58 V54 H6 Z" style="fill:{colour};{S}"/>'
    if open_:
        front = f'<path d="M6 54 L12 28 H62 L56 54 Z" style="fill:{colour};{S}"/>'
    else:
        front = f'<rect x="6" y="24" width="52" height="30" style="fill:{colour};{S}"/>'
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
            + back + front + glyph + "</svg>")


GLYPHS = {
    "documents": f'<path d="M24 32 H40 M24 38 H40 M24 44 H34" style="{G}"/>',
    "download": f'<path d="M32 29 V45 M25 38 L32 45 L39 38" style="{G}"/>',
    "music": f'<path d="M29 46 V31 L39 29 V43" style="{G}"/><rect x="24" y="43" width="6" height="5" style="fill:{INK}"/><rect x="34" y="41" width="6" height="5" style="fill:{INK}"/>',
    "pictures": f'<path d="M23 47 L29 38 L33 43 L36 39 L41 47 Z" style="fill:{INK}"/><rect x="34" y="30" width="5" height="5" style="fill:{INK}"/>',
    "videos": f'<path d="M28 31 V47 L41 39 Z" style="fill:{INK}"/>',
    "desktop": f'<rect x="23" y="31" width="18" height="12" style="{G}"/><path d="M28 47 H36" style="{G}"/>',
    "home": f'<path d="M23 39 L32 31 L41 39 V47 H23 Z" style="{G}"/>',
    "templates": f'<rect x="24" y="31" width="16" height="16" style="fill:none;stroke:{INK};stroke-width:3;stroke-dasharray:4 3"/>',
    "public": f'<circle cx="32" cy="39" r="8" style="{G}"/><path d="M24 39 H40" style="{G}"/>',
    "development": f'<path d="M28 33 L23 39 L28 45 M36 33 L41 39 L36 45" style="{G}"/>',
    "network": f'<circle cx="32" cy="39" r="3.5" style="fill:{INK}"/><path d="M25 35 A9 9 0 0 1 39 35" style="{G}"/>',
    "games": f'<rect x="23" y="33" width="18" height="11" style="{G}"/><path d="M28 36 V41 M25.5 38.5 H30.5" style="fill:none;stroke:{INK};stroke-width:2.2"/>',
    "cloud": f'<path d="M25 45 H40 A4 4 0 0 0 39 37 A6 6 0 0 0 27 37 A4 4 0 0 0 25 45 Z" style="{G}"/>',
    "git": f'<path d="M28 33 V45 M37 36 C37 41 33 42 28 42" style="fill:none;stroke:{INK};stroke-width:2.6"/><circle cx="28" cy="32" r="3" style="fill:{INK}"/><circle cx="28" cy="46" r="3" style="fill:{INK}"/><circle cx="37" cy="35" r="3" style="fill:{INK}"/>',
    "favorites": f'<path d="M32 30 L35 36 L41 37 L36.5 41 L38 47 L32 44 L26 47 L27.5 41 L23 37 L29 36 Z" style="fill:{INK}"/>',
    "locked": f'<rect x="25" y="37" width="14" height="10" style="fill:{INK}"/><path d="M28 37 V33 H36 V37" style="{G}"/>',
}

# icon name -> (colour, glyph key or None)
FOLDERS = {
    "folder": (CYAN, None), "inode-directory": (CYAN, None),
    "folder-documents": (LEMON, "documents"), "folder-text": (LEMON, "documents"),
    "folder-download": (MINT, "download"), "folder-downloads": (MINT, "download"),
    "folder-music": (PINK, "music"), "folder-sound": (PINK, "music"),
    "folder-pictures": (LILAC, "pictures"), "folder-images": (LILAC, "pictures"), "folder-image": (LILAC, "pictures"),
    "folder-videos": (ORANGE, "videos"), "folder-video": (ORANGE, "videos"),
    "folder-desktop": (CYAN, "desktop"), "user-desktop": (CYAN, "desktop"),
    "user-home": (PINK, "home"), "folder-home": (PINK, "home"),
    "folder-templates": (MINT, "templates"),
    "folder-publicshare": (CYAN, "public"), "folder-public": (CYAN, "public"),
    "folder-development": (LILAC, "development"), "folder-script": (LILAC, "development"),
    "folder-network": (CYAN, "network"), "folder-remote": (CYAN, "network"),
    "folder-games": (ORANGE, "games"), "folder-cloud": (CYAN, "cloud"),
    "folder-git": (ORANGE, "git"), "folder-favorites": (LEMON, "favorites"), "folder-bookmark": (LEMON, "favorites"),
    "folder-locked": (PINK, "locked"), "folder-encrypted": (PINK, "locked"),
    "folder-red": (PINK, None), "folder-yellow": (LEMON, None), "folder-green": (MINT, None),
    "folder-blue": (CYAN, None), "folder-cyan": (CYAN, None), "folder-violet": (LILAC, None),
    "folder-orange": (ORANGE, None), "folder-magenta": (PINK, None),
}


def trash(full):
    lid = f'<rect x="14" y="12" width="36" height="7" style="fill:{CREAM};{S}"/><rect x="27" y="7" width="10" height="5" style="fill:{CREAM};{S}"/>'
    body = f'<path d="M17 19 H47 L44 56 H20 Z" style="fill:{PINK if full else CREAM};{S}"/>'
    lines = f'<path d="M27 27 V48 M37 27 V48" style="{G}"/>'
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
            + body + lid + lines + "</svg>")


def launcher_icon():
    """Four sticker blocks, as on the splash screen, each with a hard cream shadow."""
    blocks = [(5, 5, PINK), (35, 5, LEMON), (5, 35, MINT), (35, 35, CYAN)]
    shadows = "".join(f'<rect x="{x + 3}" y="{y + 3}" width="24" height="24" style="fill:{CREAM}"/>' for x, y, _ in blocks)
    faces = "".join(f'<rect x="{x}" y="{y}" width="24" height="24" style="fill:{c};{S}"/>' for x, y, c in blocks)
    return '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">' + shadows + faces + "</svg>"


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    d = OUT / "places" / "scalable"
    d.mkdir(parents=True)
    for name, (colour, glyph) in FOLDERS.items():
        (d / f"{name}.svg").write_text(folder(colour, GLYPHS[glyph] if glyph else ""))
    (d / "folder-open.svg").write_text(folder(CYAN, open_=True))
    (d / "user-trash.svg").write_text(trash(False))
    (d / "user-trash-full.svg").write_text(trash(True))
    # KDE's default launcher icon names; a distro logo the user picked is left alone
    for n in ("start-here-kde", "start-here-kde-symbolic", "start-here-kde-plasma", "start-here-kde-plasma-symbolic"):
        (d / f"{n}.svg").write_text(launcher_icon())
    (OUT / "index.theme").write_text(f"""[Icon Theme]
Name=Brutal Pop Folders
Comment=Flat accent folders with ink strokes; everything else from Breeze Dark
Inherits=breeze-dark,hicolor
Directories=places/scalable

[places/scalable]
Size=64
MinSize=8
MaxSize=512
Context=Places
Type=Scalable
""")
    preview()


def preview():
    names = ["folder", "folder-documents", "folder-download", "folder-music", "folder-pictures",
             "folder-videos", "folder-desktop", "user-home", "folder-templates", "folder-publicshare",
             "folder-development", "folder-network", "folder-games", "folder-cloud", "folder-git",
             "folder-favorites", "folder-locked", "folder-open", "user-trash", "user-trash-full", "start-here-kde"]
    px, gap, cols = 96, 24, 10
    rows = -(-len(names) // cols)
    W, H = cols * (px + gap) + gap, rows * (px + gap) + gap
    cells = []
    for k, n in enumerate(names):
        inner = (OUT / "places" / "scalable" / f"{n}.svg").read_text()
        inner = inner.replace('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">', "")[:-6]
        cells.append(f'<svg x="{gap + (k % cols) * (px + gap)}" y="{gap + (k // cols) * (px + gap)}" width="{px}" height="{px}" viewBox="0 0 64 64">{inner}</svg>')
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "p.svg"
        src.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="#1b1a21"/>{"".join(cells)}</svg>')
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                        f"--window-size={W},{H}", f"--screenshot={ROOT / 'icons' / 'preview.png'}", src.as_uri()],
                       check=True, capture_output=True, timeout=120)


if __name__ == "__main__":
    build()
    print(OUT)
