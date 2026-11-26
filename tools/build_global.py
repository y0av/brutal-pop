#!/usr/bin/env python3
"""Generate the Brutal Pop global theme (look-and-feel) and wallpaper packages.

Wallpaper and previews are rendered with headless Chrome from SVG/HTML.
"""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LNF_ID = "io.github.y0av.brutalpop.desktop"
LNF = ROOT / "look-and-feel" / LNF_ID
WP = ROOT / "wallpaper" / "BrutalPop"
CHROME = shutil.which("google-chrome") or shutil.which("chromium")

INK, CREAM, PINK, LEMON, MINT, CYAN = "#15141a", "#f4efe6", "#ff5fa2", "#ffe14d", "#4ff0b8", "#4dc9ff"


def wallpaper_svg(w, h):
    s = min(w, h) / 600  # scale from the 1120x600 mockup desktop
    dot = 44 * s / 3.43
    pink = (0.80 * w, 0.26 * h, 95 * s)
    mint = (0.10 * w, 0.92 * h, 130 * s)
    # two lemon diagonal stripes, as in the mockup's 135deg gradient bands
    def band(a, b):
        # band between a and b along the w+h diagonal (fractions of the gradient length)
        L = w + h
        p0, p1 = a * L, b * L
        return f'<polygon points="{p0},0 {p1},0 0,{p1} 0,{p0}" transform="translate({w},{h}) scale(-1,-1)" style="fill:{LEMON}"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs><pattern id="d" width="{dot}" height="{dot}" patternUnits="userSpaceOnUse">
<circle cx="{dot/2}" cy="{dot/2}" r="{1.3 * s / 1.6}" style="fill:#ffffff;fill-opacity:0.09"/></pattern></defs>
<rect width="{w}" height="{h}" style="fill:{INK}"/>
<rect width="{w}" height="{h}" style="fill:url(#d)"/>
{band(0.34, 0.36)}
{band(0.38, 0.40)}
<circle cx="{pink[0]}" cy="{pink[1]}" r="{pink[2]}" style="fill:{PINK}"/>
<circle cx="{mint[0]}" cy="{mint[1]}" r="{mint[2]}" style="fill:{MINT}"/>
</svg>'''


def render(svg_or_html, out, w, h, suffix=".svg"):
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / f"src{suffix}"
        src.write_text(svg_or_html)
        png = Path(tmp) / "out.png"
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        f"--window-size={w},{h}", "--force-device-scale-factor=1",
                        f"--screenshot={png}", src.as_uri()],
                       check=True, capture_output=True, timeout=120)
        if out.suffix == ".jpg":
            subprocess.run(["python3", "-c", f"from PIL import Image; Image.open('{png}').convert('RGB').save('{out}', quality=90)"], check=True)
        else:
            shutil.copy(png, out)


def build_wallpaper():
    if WP.exists():
        shutil.rmtree(WP)
    img = WP / "contents" / "images"
    img.mkdir(parents=True)
    for w, h in ((3840, 2160), (1440, 2960)):
        render(wallpaper_svg(w, h), img / f"{w}x{h}.png", w, h)
    render(wallpaper_svg(800, 450), WP / "contents" / "screenshot.png", 800, 450)
    (WP / "metadata.json").write_text(json.dumps({"KPlugin": {
        "Authors": [{"Name": "yoav"}], "Id": "BrutalPop", "License": "CC-BY-SA-4.0", "Name": "Brutal Pop"}}, indent=4) + "\n")


LAYOUT_JS = """// Brutal Pop desktop layout: one floating panel on top.
var panel = new Panel;
panel.location = "top";
panel.height = 2 * Math.floor(gridUnit * 2.6 / 2);
panel.floating = true;

panel.addWidget("org.kde.plasma.kickoff");
panel.addWidget("org.kde.plasma.icontasks");
panel.addWidget("org.kde.plasma.marginsseparator");
panel.addWidget("org.kde.plasma.systemtray");
panel.addWidget("org.kde.plasma.digitalclock");
panel.addWidget("org.kde.plasma.showdesktop");

var desktopsArray = desktopsForActivity(currentActivity());
for (var j = 0; j < desktopsArray.length; j++) {
    desktopsArray[j].wallpaperPlugin = "org.kde.image";
}
"""

DEFAULTS = """[kdeglobals][KDE]
widgetStyle=Breeze

[kdeglobals][General]
ColorScheme=BrutalPop

[kdeglobals][Icons]
Theme=BrutalPopFolders

[plasmarc][Theme]
name=brutalpop

[Wallpaper]
Image=BrutalPop

[kcminputrc][Mouse]
cursorTheme=BrutalPop

[kwinrc][org.kde.kdecoration2]
library=org.kde.kwin.aurorae
theme=__aurorae__svg__BrutalPop

[ksplashrc][KSplash]
Theme=io.github.y0av.brutalpop.desktop
"""


STORE_DEPENDENCIES = [
    ("colorschemes.knsrc", 2382800),
    ("plasma-themes.knsrc", 2382801),
    ("aurorae.knsrc", 2382802),
    ("xcursor.knsrc", 2382803),
    ("icons.knsrc", 2382804),
    ("wallpaper.knsrc", 2382805),
]


def build_lnf():
    if LNF.exists():
        shutil.rmtree(LNF)
    (LNF / "contents" / "layouts").mkdir(parents=True)
    (LNF / "contents" / "previews").mkdir(parents=True)
    (LNF / "contents" / "defaults").write_text(DEFAULTS)
    shutil.copytree(ROOT / "src" / "splash", LNF / "contents" / "splash")
    (LNF / "contents" / "layouts" / "org.kde.plasma.desktop-layout.js").write_text(LAYOUT_JS)
    # Previews: real screenshots from src/previews (16:9 centre crop of the Dolphin shot)
    from PIL import Image
    shot = Image.open(ROOT / "src" / "previews" / "dolphin.png").convert("RGB")
    w, h = shot.size
    ch = round(w * 9 / 16)
    shot = shot.crop((0, 0, w, ch)) if ch <= h else shot
    shot.resize((1920, 1080), Image.LANCZOS).save(LNF / "contents" / "previews" / "fullscreenpreview.jpg", quality=90)
    shot.resize((600, 337), Image.LANCZOS).save(LNF / "contents" / "previews" / "preview.png")
    (LNF / "metadata.json").write_text(json.dumps({
        "KPackageStructure": "Plasma/LookAndFeel",
        "KPlugin": {
            "Authors": [{"Name": "yoav"}],
            "Category": "",
            "Description": "Neo-brutalist dark pop: cream strokes, hard offset shadows, loud accents. Looks best with a floating panel.",
            "Id": LNF_ID,
            "License": "GPL-3.0-or-later",
            "Name": "Brutal Pop",
            "Version": "0.1",
        },
        # KDE Store products this theme pulls in when installed from "Get New Global Themes"
        "X-KPackage-Dependencies": [f"kns://{knsrc}/api.kde-look.org/{pid}" for knsrc, pid in STORE_DEPENDENCIES],
    }, indent=4) + "\n")


if __name__ == "__main__":
    build_wallpaper()
    build_lnf()
    print(WP)
    print(LNF)
