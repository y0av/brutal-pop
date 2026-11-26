#!/usr/bin/env python3
"""Generate the Brutal Pop window decoration (Aurorae).

Geometry (logical px, KWin scales it):
  box stroke 2, inner margin 3 (window background colour), hard shadow offset 5
  titlebar 34 tall including the top stroke and a 2px cream separator.
The shadow lives in Aurorae's right/bottom padding, so no KWin shadow is used.
"""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_plasma_style import Svg, INK, SURFACE2, CREAM, MUTED, PINK, LEMON, MINT, CYAN  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
NAME = "BrutalPop"
OUT = ROOT / "aurorae" / NAME

WINDOW_BG = "#1b1a21"
STROKE, INNER, SHADOW = 2, 3, 5
TITLE_EDGE_TOP, TITLE_HEIGHT, TITLE_EDGE_BOTTOM = 6, 22, 6
TITLE = TITLE_EDGE_TOP + TITLE_HEIGHT + TITLE_EDGE_BOTTOM  # 34
BORDER = STROKE + INNER  # 5 on left/right/bottom


def window_rule(title_fill, stroke, shadow):
    def rule(x, y, W, H):
        bx1, by1 = W - SHADOW, H - SHADOW
        if x < bx1 and y < by1:
            if x < STROKE or x >= bx1 - STROKE or y < STROKE or y >= by1 - STROKE:
                return stroke
            if y < TITLE - STROKE:
                return title_fill
            if y < TITLE:
                return stroke  # separator under the titlebar
            return WINDOW_BG
        if shadow and x >= SHADOW and y >= SHADOW:
            return shadow
        return None
    return rule


def decoration():
    svg = Svg()
    borders = (BORDER, TITLE, BORDER + SHADOW, BORDER + SHADOW)
    svg.frame("decoration", borders, window_rule(CYAN, CREAM, LEMON), (0, 0, 0, 0))
    svg.frame("decoration-inactive", borders, window_rule(SURFACE2, MUTED, None), (0, 0, 0, 0))
    # Maximized windows: no borders, only a flat titlebar
    mt = 4 + TITLE_HEIGHT + 4
    for prefix, fill, line in (("decoration-maximized", CYAN, CREAM),
                               ("decoration-maximized-inactive", SURFACE2, MUTED)):
        y = svg.cursor_y
        svg.parts.append(
            f'<g id="{prefix}-center"><rect x="0" y="{y}" width="10" height="{mt - STROKE}" style="fill:{fill}"/>'
            f'<rect x="0" y="{y + mt - STROKE}" width="10" height="{STROKE}" style="fill:{line}"/></g>')
        svg.cursor_y += mt + 6
    svg.write(OUT / "decoration.svg")


GLYPHS = {
    # 22x22 button, square 16x16 at (3,3); glyphs drawn inside, ink coloured
    "close": '<path d="M7.5 7.5 L14.5 14.5 M14.5 7.5 L7.5 14.5" style="fill:none;stroke:{g};stroke-width:2.2;stroke-linecap:square"/>',
    "maximize": '<rect x="7" y="7" width="8" height="8" style="fill:none;stroke:{g};stroke-width:2"/>',
    "restore": '<rect x="6.5" y="9" width="6.5" height="6.5" style="fill:none;stroke:{g};stroke-width:1.8"/>'
               '<path d="M9 7 H15 V13" style="fill:none;stroke:{g};stroke-width:1.8"/>',
    "minimize": '<rect x="7" y="13" width="8" height="2.2" style="fill:{g}"/>',
    "alldesktops": '<circle cx="11" cy="11" r="2.6" style="fill:{g}"/>',
    "keepabove": '<path d="M7 13 L11 8.5 L15 13" style="fill:none;stroke:{g};stroke-width:2.2"/>',
    "keepbelow": '<path d="M7 9 L11 13.5 L15 9" style="fill:none;stroke:{g};stroke-width:2.2"/>',
    "shade": '<rect x="7" y="7" width="8" height="2.2" style="fill:{g}"/>',
    "help": '<text x="11" y="15.5" text-anchor="middle" style="font:bold 11px sans-serif;fill:{g}">?</text>',
}
COLOURS = {"close": PINK, "maximize": MINT, "restore": MINT, "minimize": LEMON}


def button(name):
    fill = COLOURS.get(name, CYAN)
    glyph = GLYPHS[name]

    def state(sid, x0, sq_fill, sq_stroke, g, lift=0, shadow=None):
        # lift: square moves up-left by `lift` px and casts a hard shadow of the same size
        parts = [f'<g id="{sid}" transform="translate({x0},0)">',
                 '<rect x="0" y="0" width="22" height="22" style="fill:#000;fill-opacity:0"/>']
        if shadow:
            parts.append(f'<rect x="3" y="3" width="16" height="16" style="fill:{shadow}"/>')
        parts.append(f'<g transform="translate({-lift},{-lift})">'
                     f'<rect x="4" y="4" width="14" height="14" style="fill:{sq_fill};stroke:{sq_stroke};stroke-width:2"/>'
                     + glyph.format(g=g) + "</g></g>")
        return "".join(parts)

    states = [
        state("active-center", 0, fill, INK, INK),
        state("hover-center", 30, fill, INK, INK, lift=1.5, shadow=INK),
        state("pressed-center", 60, fill, INK, INK),
        state("deactivated-center", 90, SURFACE2, MUTED, MUTED),
        state("inactive-center", 120, SURFACE2, MUTED, MUTED),
        state("hover-inactive-center", 150, fill, INK, INK, lift=1.5, shadow=INK),
        state("pressed-inactive-center", 180, fill, INK, INK),
    ]
    (OUT / f"{name}.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="210" height="22">\n' + "\n".join(states) + "\n</svg>\n")


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    decoration()
    for name in GLYPHS:
        button(name)
    (OUT / f"{NAME}rc").write_text(f"""[General]
ActiveTextColor=21,20,26
InactiveTextColor=154,149,163
TitleAlignment=Center
TitleVerticalAlignment=Center
UseTextShadow=false
Shadow=false
Animation=0

[Layout]
BorderLeft={BORDER}
BorderRight={BORDER}
BorderBottom={BORDER}
PaddingTop=0
PaddingLeft=0
PaddingRight={SHADOW}
PaddingBottom={SHADOW}
TitleEdgeTop={TITLE_EDGE_TOP}
TitleEdgeBottom={TITLE_EDGE_BOTTOM}
TitleEdgeLeft=8
TitleEdgeRight=8
TitleEdgeTopMaximized=4
TitleEdgeBottomMaximized=4
TitleEdgeLeftMaximized=8
TitleEdgeRightMaximized=8
TitleBorderLeft=8
TitleBorderRight=8
TitleHeight={TITLE_HEIGHT}
ButtonWidth=22
ButtonHeight=22
ButtonSpacing=4
ButtonMarginTop=0
ExplicitButtonSpacer=8
""")
    meta = {"KPlugin": {"Authors": [{"Name": "yoav"}], "Category": "", "EnabledByDefault": True,
                        "Id": NAME, "License": "GPL-3.0-or-later", "Name": "Brutal Pop", "Version": "0.1",
                        "Description": "Cyan titlebar, cream strokes, hard lemon shadow"}}
    (OUT / "metadata.json").write_text(json.dumps(meta, indent=4) + "\n")
    (OUT / "metadata.desktop").write_text(
        f"[Desktop Entry]\nName=Brutal Pop\nComment=Cyan titlebar, cream strokes, hard lemon shadow\n"
        f"X-KDE-PluginInfo-Author=yoav\nX-KDE-PluginInfo-Name={NAME}\nX-KDE-PluginInfo-Version=0.1\n"
        f"X-KDE-PluginInfo-License=GPL-3.0-or-later\nX-KDE-PluginInfo-EnabledByDefault=true\n")


if __name__ == "__main__":
    build()
    print(OUT)
