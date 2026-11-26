#!/usr/bin/env python3
"""Generate the Brutal Pop Plasma style.

Every frame is defined as a pixel rule on a tiny logical canvas
(left + 1 + right) x (top + 1 + bottom). The single middle row/column is the
part Plasma stretches. Pieces are emitted as runs of 1px rects, so corners are
square and edges are pixel-exact, which suits the hard-stroke look.
"""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "plasma-style" / "brutalpop"

INK = "#15141a"
SURFACE = "#1f1d26"
SURFACE2 = "#2a2733"
CREAM = "#f4efe6"
MUTED = "#9a95a3"
PINK = "#ff5fa2"
LEMON = "#ffe14d"
MINT = "#4ff0b8"
CYAN = "#4dc9ff"

PIECES = ["topleft", "top", "topright", "left", "center", "right",
          "bottomleft", "bottom", "bottomright"]


def box_rule(w, s, fill, stroke, shadow, pressed=False, stroke_only=False):
    """A box with a `w` px stroke and a hard shadow offset by `s` px (down-right).

    pressed: box moves into the shadow's place and the shadow disappears.
    stroke_only: draw only the stroke (for hover/focus overlays).
    """
    def rule(x, y, W, H):
        if pressed:
            bx0, by0, bx1, by1 = s, s, W, H
        else:
            bx0, by0, bx1, by1 = 0, 0, W - s, H - s
        if bx0 <= x < bx1 and by0 <= y < by1:
            edge = x < bx0 + w or x >= bx1 - w or y < by0 + w or y >= by1 - w
            if edge:
                return stroke
            return None if stroke_only else fill
        if not pressed and not stroke_only and shadow and s <= x < W and s <= y < H:
            return shadow
        return None
    return rule


def edge_rule(fill, color, w, sides):
    """Fill plus a `w` px line on the given sides (used for task states)."""
    def rule(x, y, W, H):
        if ("bottom" in sides and y >= H - w) or ("top" in sides and y < w) \
           or ("left" in sides and x < w) or ("right" in sides and x >= W - w):
            return color
        return fill
    return rule


PANEL_BAND = 6  # panel stroke (2) + panel shadow (4)


def panel_item_rule(fill, line, lw, edge):
    """Fill + indicator line on `edge`, leaving the panel-border band transparent."""
    band_side = {"top": "bottom", "bottom": "top", "left": "right", "right": "left"}[edge]

    def dist(side, x, y, W, H):
        return {"top": y, "bottom": H - 1 - y, "left": x, "right": W - 1 - x}[side]

    def rule(x, y, W, H):
        if dist(band_side, x, y, W, H) < PANEL_BAND + 1:
            return None
        if line and dist(edge, x, y, W, H) < lw:
            return line
        return fill
    return rule


class Svg:
    def __init__(self):
        self.parts = []
        self.cursor_y = 0

    def frame(self, prefix, borders, rule, margins, opacity=None):
        L, T, R, B = borders
        W, H = L + 1 + R, T + 1 + B
        xs = {"left": (0, L), "mid": (L, L + 1), "right": (L + 1, W)}
        ys = {"top": (0, T), "mid": (T, T + 1), "bottom": (T + 1, H)}
        layout = {
            "topleft": ("left", "top"), "top": ("mid", "top"), "topright": ("right", "top"),
            "left": ("left", "mid"), "center": ("mid", "mid"), "right": ("right", "mid"),
            "bottomleft": ("left", "bottom"), "bottom": ("mid", "bottom"),
            "bottomright": ("right", "bottom"),
        }
        pid = (prefix + "-") if prefix else ""
        ox, oy = 0, self.cursor_y
        fo = f";fill-opacity:{opacity}" if opacity is not None else ""
        for i, name in enumerate(PIECES):
            (x0, x1), (y0, y1) = xs[layout[name][0]], ys[layout[name][1]]
            px, py = ox + i * (W + 4), oy  # spread pieces out so they never touch
            g = [f'<g id="{pid}{name}">',
                 # invisible rect pins the element's bounds to the full piece size
                 f'<rect x="{px}" y="{py}" width="{x1 - x0}" height="{y1 - y0}" style="fill:#000;fill-opacity:0"/>']
            # collect horizontal runs, then merge identical runs on consecutive
            # rows into one rect: 1px-tall rects leave hairline seams when
            # Plasma scales the pieces (e.g. 150% display scaling)
            open_runs = {}  # (x, width, colour) -> start row
            rects = []
            for y in range(y0, y1 + 1):
                row = set()
                x = x0
                while y < y1 and x < x1:
                    c = rule(x, y, W, H)
                    run = x
                    while run < x1 and rule(run, y, W, H) == c:
                        run += 1
                    if c:
                        row.add((x, run - x, c))
                    x = run
                for key in list(open_runs):
                    if key not in row:
                        rects.append((key, open_runs.pop(key), y))
                for key in row:
                    open_runs.setdefault(key, y)
            for (x, w, c), r0, r1 in rects:
                g.append(f'<rect x="{px + x - x0}" y="{py + r0 - y0}" width="{w}" height="{r1 - r0}" style="fill:{c}{fo}"/>')
            g.append("</g>")
            self.parts.append("".join(g))
        mt, ml, mr, mb = margins
        hx = ox + 9 * (W + 4) + 4
        self.parts.append(
            f'<rect id="{pid}hint-top-margin" x="{hx}" y="{oy}" width="1" height="{mt}" style="fill:#f0f;fill-opacity:0"/>'
            f'<rect id="{pid}hint-bottom-margin" x="{hx + 2}" y="{oy}" width="1" height="{mb}" style="fill:#f0f;fill-opacity:0"/>'
            f'<rect id="{pid}hint-left-margin" x="{hx + 4}" y="{oy}" width="{ml}" height="1" style="fill:#f0f;fill-opacity:0"/>'
            f'<rect id="{pid}hint-right-margin" x="{hx + 4}" y="{oy + 2}" width="{mr}" height="1" style="fill:#f0f;fill-opacity:0"/>')
        self.cursor_y += max(H, mt, mb) + 6

    def write(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        body = "\n".join(self.parts)
        path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="{self.cursor_y + 10}">\n{body}\n</svg>\n')


def bordered(w, s):
    """Border sizes for a box with stroke w and offset shadow s."""
    a = max(w, s)
    return (a, a, w + s, w + s)


def pad(w, s, p_h, p_v):
    """Content margins (top, left, right, bottom): stroke + padding, shadow side gets s extra."""
    return (w + p_v, w + p_h, w + s + p_h, w + s + p_v)


def build():
    if OUT.exists():
        shutil.rmtree(OUT)

    # popups: launcher, calendar, tray popups, notifications
    svg = Svg()
    svg.frame("", bordered(2, 5), box_rule(2, 5, SURFACE, CREAM, PINK), pad(2, 5, 8, 8))
    # Plasma draws a separate "shadow" frame behind tooltips and panels; when the
    # prefix is missing it falls back to the main frame and you get a box in a box.
    # Our shadow is baked into the frame, so ship an empty one.
    svg.frame("shadow", (1, 1, 1, 1), lambda *a: None, (1, 1, 1, 1))
    svg.write(OUT / "dialogs" / "background.svg")

    # panel: lemon shadow
    svg = Svg()
    svg.frame("", bordered(2, 4), box_rule(2, 4, INK, CREAM, LEMON), pad(2, 4, 4, 2))
    # Plasma uses the "thick" margins on normal-height panels. Without them it falls
    # back to the small ones above and the clock/icons grow too big. Breeze uses 8
    # all round; ours add the 6px stroke + shadow band on the shadow sides.
    svg.frame("thick", bordered(2, 4), box_rule(2, 4, INK, CREAM, LEMON), (8, 8, 12, 12))
    svg.frame("shadow", (1, 1, 1, 1), lambda *a: None, (1, 1, 1, 1))
    svg.write(OUT / "widgets" / "panel-background.svg")

    # desktop widgets: mint shadow
    svg = Svg()
    svg.frame("", bordered(2, 5), box_rule(2, 5, SURFACE, CREAM, MINT), pad(2, 5, 8, 8))
    svg.frame("shadow", (1, 1, 1, 1), lambda *a: None, (1, 1, 1, 1))
    svg.write(OUT / "widgets" / "background.svg")

    # tooltips: cyan shadow, tighter
    svg = Svg()
    svg.frame("", bordered(2, 3), box_rule(2, 3, SURFACE, CREAM, CYAN), pad(2, 3, 6, 4))
    svg.frame("shadow", (1, 1, 1, 1), lambda *a: None, (1, 1, 1, 1))
    svg.write(OUT / "widgets" / "tooltip.svg")

    # buttons: press moves the box into its shadow
    b = (5, 5, 5, 5)  # pressed state shifts the box 3px, so every side needs stroke + shift
    m = pad(2, 3, 8, 4)
    svg = Svg()
    svg.frame("normal", b, box_rule(2, 3, SURFACE2, CREAM, PINK), m)
    svg.frame("pressed", b, box_rule(2, 3, SURFACE2, CREAM, None, pressed=True), m)
    svg.frame("hover", b, box_rule(2, 3, None, CYAN, None, stroke_only=True), m)
    svg.frame("focus", b, box_rule(2, 3, None, PINK, None, stroke_only=True), m)
    svg.frame("toolbutton-hover", b, box_rule(2, 3, SURFACE2, CYAN, None), m)
    svg.frame("toolbutton-pressed", b, box_rule(2, 3, SURFACE2, CREAM, None, pressed=True), m)
    svg.frame("toolbutton-focus", b, box_rule(2, 3, None, PINK, None, stroke_only=True), m)
    svg.write(OUT / "widgets" / "button.svg")

    # list/grid highlights (launcher, tray, menus)
    svg = Svg()
    vm = pad(2, 3, 6, 4)
    svg.frame("normal", b, lambda *a: None, vm)
    svg.frame("hover", b, box_rule(2, 3, SURFACE2, CYAN, None), vm)
    svg.frame("selected", b, box_rule(2, 3, SURFACE2, PINK, PINK), vm)
    svg.frame("selected+hover", b, box_rule(2, 3, SURFACE2, PINK, CYAN), vm)
    svg.write(OUT / "widgets" / "viewitem.svg")

    # text fields
    lb = (2, 2, 2, 2)
    lm = (6, 8, 8, 6)
    svg = Svg()
    svg.frame("base", lb, box_rule(2, 0, INK, CREAM, None), lm)
    svg.frame("hover", lb, box_rule(2, 0, None, CYAN, None, stroke_only=True), lm)
    svg.frame("focus", lb, box_rule(2, 0, None, PINK, None, stroke_only=True), lm)
    svg.frame("focusframe", lb, box_rule(2, 0, None, PINK, None, stroke_only=True), lm)
    svg.write(OUT / "widgets" / "lineedit.svg")

    # Panel items (task buttons, the "popup open" indicator) are drawn over the
    # panel's full thickness, including its stroke + shadow. So each location
    # variant keeps a transparent band on the side facing the panel's border and
    # puts its indicator line on the screen-edge side.
    svg_tasks, svg_tabs = Svg(), Svg()
    for loc in ("north", "south", "west", "east", ""):
        side = loc or "north"
        edge = {"north": "top", "south": "bottom", "west": "left", "east": "right"}[side]
        b = {"top": "bottom", "bottom": "top", "left": "right", "right": "left"}[edge]
        tb = {s: (PANEL_BAND + 1 if s == b else 3) for s in ("left", "top", "right", "bottom")}
        tb = (tb["left"], tb["top"], tb["right"], tb["bottom"])
        tm = (4, 8, 8, 4)
        p = (loc + "-") if loc else ""
        svg_tasks.frame(p + "normal", tb, lambda *a: None, tm)
        svg_tasks.frame(p + "hover", tb, panel_item_rule(SURFACE, CREAM, 3, edge), tm)
        svg_tasks.frame(p + "focus", tb, panel_item_rule(SURFACE2, PINK, 3, edge), tm)
        svg_tasks.frame(p + "attention", tb, panel_item_rule(SURFACE, LEMON, 3, edge), tm)
        svg_tasks.frame(p + "minimized", tb, panel_item_rule(None, MUTED, 1, edge), tm)
        svg_tasks.frame(p + "progress", tb, panel_item_rule(MINT, None, 0, edge), tm, opacity=0.35)
        if loc:
            svg_tabs.frame(f"{loc}-active-tab", tb, panel_item_rule(None, PINK, 3, edge), (2, 2, 2, 2))
    svg_tasks.write(OUT / "widgets" / "tasks.svg")
    svg_tabs.write(OUT / "widgets" / "tabbar.svg")

    # Plasma picks translucent/ or solid/ variants first; keep them identical so
    # the default theme's blurred versions never leak in.
    for variant in ("translucent", "solid", "opaque"):
        for rel in ("dialogs/background.svg", "widgets/panel-background.svg",
                    "widgets/background.svg", "widgets/tooltip.svg"):
            dst = OUT / variant / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(OUT / rel, dst)

    shutil.copy(ROOT / "color-schemes" / "BrutalPop.colors", OUT / "colors")
    (OUT / "plasmarc").write_text(
        "[AdaptiveTransparency]\nenabled=false\n\n"
        "[ContrastEffect]\nenabled=false\n\n"
        "[BlurBehindEffect]\nenabled=false\n")
    (OUT / "metadata.json").write_text(json.dumps({
        "KPlugin": {
            "Authors": [{"Name": "yoav"}],
            "Category": "",
            "Description": "Neo-brutalist dark pop: cream strokes, hard offset shadows, loud accents",
            "Id": "brutalpop",
            "License": "GPL-3.0-or-later",
            "Name": "Brutal Pop",
            "Version": "0.1",
        },
        "X-Plasma-API": "5.0",
    }, indent=4) + "\n")


if __name__ == "__main__":
    build()
    print(OUT)
