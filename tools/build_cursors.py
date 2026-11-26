#!/usr/bin/env python3
"""Generate the Brutal Pop cursor theme.

Every cursor is cream with an ink stroke and a hard pink shadow, drawn on
Breeze's 32x32 canvas (nominal size 24). Output:
  cursors_scalable/  SVG cursors used by KWin on Wayland
  cursors/           Xcursor files for X11/XWayland apps, rasterised with headless Chrome
"""
import json
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "cursors" / "BrutalPop"
CHROME = shutil.which("google-chrome") or shutil.which("chromium")

INK, CREAM, PINK, LEMON, MINT, CYAN = "#15141a", "#f4efe6", "#ff5fa2", "#ffe14d", "#4ff0b8", "#4dc9ff"
ACCENTS = [PINK, LEMON, MINT, CYAN]
SHADOW = 2
NOMINAL = 24
XCURSOR_SIZES = [24, 30, 36, 48, 60, 72, 96]

# ---------- shapes (32x32 units) ----------
ARROW = "4,3 4,25 10,19.5 13.5,27.5 17.5,25.8 14,18 21,18"
ARROW_R = "4,13 18,13 18,7 28,16 18,25 18,19 4,19"            # single arrow pointing right
DOUBLE = "3,16 10,9 10,13 22,13 22,9 29,16 22,23 22,19 10,19 10,23"
FOURWAY = ("16,2 22,8 19,8 19,13 24,13 24,10 30,16 24,22 24,19 19,19 19,24 22,24 "
           "16,30 10,24 13,24 13,19 8,19 8,22 2,16 8,10 8,13 13,13 13,8 10,8")
IBEAM = "10,4 22,4 22,7 18,7 18,25 22,25 22,28 10,28 10,25 14,25 14,7 10,7"
CROSS_X = "6,9 9,6 16,13 23,6 26,9 19,16 26,23 23,26 16,19 9,26 6,23 13,16"
PLUS = "12,4 20,4 20,12 28,12 28,20 20,20 20,28 12,28 12,20 4,20 4,12 12,12"
POINTER = "11,3 15,3 15,13 17,13 17,11 20,11 20,14 22,14 22,12 25,12 25,22 21,28 12,28 8,22 8,15 11,15"
OPENHAND = ("8,14 8,8 11,8 11,13 13,13 13,5 16,5 16,13 18,13 18,6 21,6 21,14 23,14 23,10 "
            "26,10 26,22 22,28 12,28 8,22")
FIST = "8,12 24,12 26,14 26,22 22,28 12,28 8,22"
PENCIL = "5,27 7,20 21,6 26,11 12,25"
BRACKET = "29,12 29,29 12,29 12,25 25,25 25,12"


def poly(points, fill=CREAM, transform=""):
    t = f' transform="{transform}"' if transform else ""
    return {"kind": "polygon", "points": points, "fill": fill, "t": t}


def rect(x, y, w, h, fill=CREAM, transform=""):
    t = f' transform="{transform}"' if transform else ""
    return {"kind": "rect", "xywh": (x, y, w, h), "fill": fill, "t": t}


def circle(cx, cy, r, fill=CREAM):
    return {"kind": "circle", "c": (cx, cy, r), "fill": fill, "t": ""}


def raw(svg):
    """Ink detail drawn on top, no shadow."""
    return {"kind": "raw", "svg": svg}


def el(shape, fill, stroke, dx=0):
    k = shape["kind"]
    st = f'style="fill:{fill};stroke:{stroke};stroke-width:1.6;stroke-linejoin:miter"' if stroke else f'style="fill:{fill}"'
    wrap_open = f'<g transform="translate({dx},{dx})">' if dx else ""
    wrap_close = "</g>" if dx else ""
    if k == "polygon":
        body = f'<polygon points="{shape["points"]}"{shape["t"]} {st}/>'
    elif k == "rect":
        x, y, w, h = shape["xywh"]
        body = f'<rect x="{x}" y="{y}" width="{w}" height="{h}"{shape["t"]} {st}/>'
    else:
        cx, cy, r = shape["c"]
        body = f'<circle cx="{cx}" cy="{cy}" r="{r}" {st}/>'
    return wrap_open + body + wrap_close


def svg(shapes):
    solid = [s for s in shapes if s["kind"] != "raw"]
    out = [el(s, PINK, None, SHADOW) for s in solid]           # hard shadows first
    for s in shapes:
        out.append(s["svg"] if s["kind"] == "raw" else el(s, s["fill"], INK))
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">'
            + "".join(out) + "</svg>")


def ink_path(d, w=2.2):
    return raw(f'<path d="{d}" style="fill:none;stroke:{INK};stroke-width:{w};stroke-linecap:square"/>')


def badge(colour, glyph):
    """Arrow plus a small square badge at the bottom right."""
    return [poly(ARROW), rect(18, 18, 11, 11, colour), glyph]


def rot(a):
    return f"rotate({a} 16 16)"


# name -> (frames: list of shape lists, hotspot, delay ms)
C = {}
C["default"] = ([[poly(ARROW)]], (4, 3), 0)
C["right_ptr"] = ([[poly(ARROW, transform="translate(32 0) scale(-1 1)")]], (28, 3), 0)
C["pointer"] = ([[poly(POINTER)]], (13, 3), 0)
C["text"] = ([[poly(IBEAM)]], (16, 16), 0)
C["vertical-text"] = ([[poly(IBEAM, transform=rot(90))]], (16, 16), 0)
C["crosshair"] = ([[rect(14.5, 2, 3, 10), rect(14.5, 20, 3, 10), rect(2, 14.5, 10, 3), rect(20, 14.5, 10, 3)]], (16, 16), 0)
C["cell"] = ([[poly(PLUS)]], (16, 16), 0)
C["x-cursor"] = ([[poly(CROSS_X)]], (16, 16), 0)
C["pirate"] = C["x-cursor"]
C["fleur"] = ([[poly(FOURWAY)]], (16, 16), 0)
C["all-scroll"] = C["fleur"]
C["openhand"] = ([[poly(OPENHAND)]], (16, 16), 0)
C["dnd-move"] = ([[poly(FIST), ink_path("M13 12 V16 M17 12 V16 M21 12 V16", 1.6)]], (16, 16), 0)
C["pencil"] = ([[poly(PENCIL), ink_path("M18 9 L23 14", 1.6)]], (5, 27), 0)
C["draft"] = C["pencil"]
C["color-picker"] = ([[poly(PENCIL, MINT), ink_path("M18 9 L23 14", 1.6)]], (5, 27), 0)
C["size_hor"] = ([[poly(DOUBLE)]], (16, 16), 0)
C["size_ver"] = ([[poly(DOUBLE, transform=rot(90))]], (16, 16), 0)
C["size_fdiag"] = ([[poly(DOUBLE, transform=rot(45))]], (16, 16), 0)
C["size_bdiag"] = ([[poly(DOUBLE, transform=rot(-45))]], (16, 16), 0)
C["col-resize"] = ([[poly(DOUBLE), rect(14, 5, 4, 22, LEMON)]], (16, 16), 0)
C["row-resize"] = ([[poly(DOUBLE, transform=rot(90)), rect(5, 14, 22, 4, LEMON)]], (16, 16), 0)
for name, a, hot in (("right-arrow", 0, (28, 16)), ("down-arrow", 90, (16, 28)),
                     ("left-arrow", 180, (4, 16)), ("up-arrow", 270, (16, 4))):
    C[name] = ([[poly(ARROW_R, transform=rot(a))]], hot, 0)
C["center_ptr"] = C["up-arrow"]
SIDE_ARROW = "3,13 15,13 15,8 23,16 15,24 15,19 3,19"
for name, a, hot in (("right_side", 0, (29, 16)), ("bottom_side", 90, (16, 29)),
                     ("left_side", 180, (3, 16)), ("top_side", 270, (16, 3))):
    C[name] = ([[poly(SIDE_ARROW, transform=rot(a)), rect(25, 4, 4, 24, LEMON, transform=rot(a))]], hot, 0)
DIAG_ARROW = "6,9 9,6 19,16 19,12 23,12 23,23 12,23 12,19 16,19"
for name, a, hot in (("bottom_right_corner", 0, (29, 29)), ("bottom_left_corner", 90, (3, 29)),
                     ("top_left_corner", 180, (3, 3)), ("top_right_corner", 270, (29, 3))):
    C[name] = ([[poly(DIAG_ARROW, transform=rot(a)), poly(BRACKET, LEMON, transform=rot(a))]], hot, 0)
C["not-allowed"] = ([[circle(16, 16, 11, PINK), rect(14, 5, 4, 22, CREAM, transform=rot(45))]], (16, 16), 0)
C["no-drop"] = ([badge(PINK, ink_path("M21 21 L26 26 M26 21 L21 26"))], (4, 3), 0)
C["dnd-no-drop"] = C["no-drop"]
C["copy"] = ([badge(MINT, ink_path("M23.5 20.5 V26.5 M20.5 23.5 H26.5"))], (4, 3), 0)
C["alias"] = ([badge(CYAN, ink_path("M21 26 L26 21 M22 21 H26 V25", 2))], (4, 3), 0)
C["context-menu"] = ([badge(LEMON, ink_path("M21 21 H26 M21 23.5 H26 M21 26 H26", 1.4))], (4, 3), 0)
C["help"] = ([badge(LEMON, raw(f'<text x="23.5" y="27.3" text-anchor="middle" style="font:bold 9px sans-serif;fill:{INK}">?</text>'))], (4, 3), 0)
C["zoom-in"] = ([[poly("19,22 22,19 29,26 26,29"), circle(13, 13, 9), ink_path("M13 9 V17 M9 13 H17")]], (13, 13), 0)
C["zoom-out"] = ([[poly("19,22 22,19 29,26 26,29"), circle(13, 13, 9), ink_path("M9 13 H17")]], (13, 13), 0)
C["wait"] = ([[rect(9, 9, 14, 14, ACCENTS[i], transform=rot(i * 22.5))] for i in range(4)], (16, 16), 150)
C["progress"] = ([[poly(ARROW), rect(19, 19, 9, 9, ACCENTS[i], transform=f"rotate({i * 22.5} 23.5 23.5)")] for i in range(4)], (4, 3), 150)
C["wayland-cursor"] = C["default"]

# Aliases: every name Breeze ships, pointed at our shapes (taken from breeze_cursors)
ALIASES = {
    "00000000000000020006000e7e9ffc3f": "progress", "00008160000006810000408080010102": "size_ver",
    "03b6e0fcb3499374a867c041f52298f0": "not-allowed", "08e8e1c95fe2fc01f976f1e063a24ccd": "progress",
    "1081e37283d90000800003c07f3ef6bf": "copy", "3085a0e285430894940527032f8b26df": "alias",
    "3ecb610c1bf2410f44200f48c40d3599": "progress", "4498f0e0c1937ffe01fd06f973665830": "dnd-move",
    "5c6cd98b3f3ebcb1f9c7f1c204630408": "help", "6407b0e94181790501fd1e167b474872": "copy",
    "640fb0e74195791501fd1ed57b41487f": "alias", "9081237383d90e509aa00f00170e968f": "dnd-move",
    "9d800788f1b08800ae810202380a0822": "pointer", "a2a266d0498c3104214a47bd64ab0fc8": "alias",
    "b66166c04f8c3109214a4fbd64a50fc8": "copy", "d9ce0ab605698f320427677b458ad60b": "help",
    "e29285e634086352946a0e7090d73106": "pointer", "fcf21c00b30f7e3f83fe0dfd12e71cff": "dnd-move",
    "arrow": "default", "circle": "not-allowed", "closedhand": "dnd-move", "cross": "crosshair",
    "crossed_circle": "not-allowed", "dnd-copy": "copy", "dnd-none": "dnd-move", "e-resize": "size_hor",
    "ew-resize": "size_hor", "forbidden": "no-drop", "grab": "openhand", "grabbing": "dnd-move",
    "h_double_arrow": "size_hor", "half-busy": "progress", "hand1": "pointer", "hand2": "pointer",
    "ibeam": "text", "left_ptr": "default", "left_ptr_help": "help", "left_ptr_watch": "progress",
    "link": "alias", "move": "dnd-move", "n-resize": "size_ver", "ne-resize": "size_bdiag",
    "nesw-resize": "size_bdiag", "ns-resize": "size_ver", "nw-resize": "size_fdiag",
    "nwse-resize": "size_fdiag", "plus": "cell", "pointing_hand": "pointer", "question_arrow": "help",
    "s-resize": "size_ver", "sb_h_double_arrow": "size_hor", "sb_v_double_arrow": "size_ver",
    "se-resize": "size_fdiag", "size-bdiag": "size_bdiag", "size-fdiag": "size_fdiag",
    "size-hor": "size_hor", "size-ver": "size_ver", "size_all": "fleur", "split_h": "col-resize",
    "split_v": "row-resize", "sw-resize": "size_bdiag", "tcross": "crosshair", "top_left_arrow": "default",
    "v_double_arrow": "size_ver", "w-resize": "size_hor", "watch": "wait", "whats_this": "help",
    "xterm": "text",
}


def write_scalable():
    base = OUT / "cursors_scalable"
    for name, (frames, (hx, hy), delay) in C.items():
        d = base / name
        d.mkdir(parents=True)
        meta = []
        for i, shapes in enumerate(frames):
            fn = f"{name}.svg" if len(frames) == 1 else f"{name}-{i + 1:02d}.svg"
            (d / fn).write_text(svg(shapes))
            m = {"filename": fn, "hotspot_x": hx, "hotspot_y": hy, "nominal_size": NOMINAL}
            if delay:
                m["delay"] = delay
            meta.append(m)
        (d / "metadata.json").write_text(json.dumps(meta, indent=4) + "\n")
    for alias, target in ALIASES.items():
        (base / alias).symlink_to(target)


def rasterise():
    """Render every frame at every Xcursor size with one Chrome screenshot per size."""
    items = [(name, i, shapes) for name, (frames, _, _) in C.items() for i, shapes in enumerate(frames)]
    cols = 12
    rows = -(-len(items) // cols)
    images = {}
    with tempfile.TemporaryDirectory() as tmp:
        for size in XCURSOR_SIZES:
            px = round(size * 32 / NOMINAL)
            cells = []
            for k, (_, _, shapes) in enumerate(items):
                x, y = (k % cols) * px, (k // cols) * px
                inner = svg(shapes).replace('<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">', "")[:-6]
                cells.append(f'<svg x="{x}" y="{y}" width="{px}" height="{px}" viewBox="0 0 32 32">{inner}</svg>')
            W, H = cols * px, rows * px
            src = Path(tmp) / f"s{size}.svg"
            src.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{"".join(cells)}</svg>')
            png = Path(tmp) / f"s{size}.png"
            subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                            "--default-background-color=00000000", "--force-device-scale-factor=1",
                            f"--window-size={W},{H}", f"--screenshot={png}", src.as_uri()],
                           check=True, capture_output=True, timeout=120)
            sheet = Image.open(png).convert("RGBA")
            for k, (name, i, _) in enumerate(items):
                x, y = (k % cols) * px, (k // cols) * px
                images[(name, i, size)] = sheet.crop((x, y, x + px, y + px))
    return images


def xcursor_bytes(chunks):
    """chunks: list of (nominal, image, xhot, yhot, delay). Xcursor file format."""
    ntoc = len(chunks)
    header = struct.pack("<4sIII", b"Xcur", 16, 0x10000, ntoc)
    pos = 16 + ntoc * 12
    toc, data = b"", b""
    for nominal, img, xh, yh, delay in chunks:
        w, h = img.size
        toc += struct.pack("<III", 0xFFFD0002, nominal, pos)
        px = bytearray()
        for r, g, b, a in (img.get_flattened_data() if hasattr(img, "get_flattened_data") else img.getdata()):
            px += struct.pack("<I", (a << 24) | ((r * a // 255) << 16) | ((g * a // 255) << 8) | (b * a // 255))
        chunk = struct.pack("<IIIIIIIII", 36, 0xFFFD0002, nominal, 1, w, h, xh, yh, delay) + bytes(px)
        data += chunk
        pos += len(chunk)
    return header + toc + data


def write_xcursors(images):
    base = OUT / "cursors"
    base.mkdir(parents=True)
    for name, (frames, (hx, hy), delay) in C.items():
        chunks = []
        for size in XCURSOR_SIZES:
            s = size / NOMINAL
            for i in range(len(frames)):
                chunks.append((size, images[(name, i, size)], round(hx * s), round(hy * s), delay))
        (base / name).write_bytes(xcursor_bytes(chunks))
    for alias, target in ALIASES.items():
        (base / alias).symlink_to(target)


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    write_scalable()
    write_xcursors(rasterise())
    (OUT / "index.theme").write_text(
        "[Icon Theme]\nName=Brutal Pop\nComment=Cream cursors with a hard pink shadow\nInherits=breeze_cursors\n")
    # previews for the store and for checking
    big = rasterise_preview()
    big.save(ROOT / "cursors" / "preview.png")


def rasterise_preview():
    names = [n for n in C if n not in ("pirate", "all-scroll", "draft", "dnd-no-drop", "center_ptr", "wayland-cursor")]
    cols, px = 10, 64
    rows = -(-len(names) // cols)
    with tempfile.TemporaryDirectory() as tmp:
        cells = []
        for k, n in enumerate(names):
            inner = svg(C[n][0][0]).replace('<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">', "")[:-6]
            cells.append(f'<svg x="{(k % cols) * (px + 16) + 16}" y="{(k // cols) * (px + 16) + 16}" width="{px}" height="{px}" viewBox="0 0 32 32">{inner}</svg>')
        W, H = cols * (px + 16) + 16, rows * (px + 16) + 16
        src = Path(tmp) / "p.svg"
        src.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="{INK}"/>{"".join(cells)}</svg>')
        png = Path(tmp) / "p.png"
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                        f"--window-size={W},{H}", f"--screenshot={png}", src.as_uri()], check=True, capture_output=True, timeout=120)
        return Image.open(png).copy()


if __name__ == "__main__":
    build()
    print(OUT)
