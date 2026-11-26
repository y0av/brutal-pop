#!/usr/bin/env python3
"""Compose every frame in the built style at a test size, to check the 9-slice output."""
import re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent / "plasma-style" / "brutalpop"
P = ["topleft","top","topright","left","center","right","bottomleft","bottom","bottomright"]
out, y = [], 10
for f in ["dialogs/background.svg","widgets/panel-background.svg","widgets/background.svg","widgets/tooltip.svg","widgets/button.svg","widgets/viewitem.svg","widgets/lineedit.svg","widgets/tasks.svg"]:
    s = (ROOT/f).read_text()
    groups = dict(re.findall(r'<g id="([^"]+)">(.*?)</g>', s))
    prefixes = sorted({k.rsplit("-",1)[0] if "-" in k and k.rsplit("-",1)[1] in P else "" for k in groups}, key=lambda p: list(groups).index((p+"-" if p else "")+"center"))
    out.append(f'<text x="10" y="{y+12}" fill="#999" font-size="12" font-family="sans-serif">{f}</text>'); y += 20
    x = 10
    for p in prefixes:
        pid = p+"-" if p else ""
        geo = {}
        for n in P:
            m = re.match(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"', groups[pid+n])
            geo[n] = tuple(map(float, m.groups()))
        L, T = geo["topleft"][2], geo["topleft"][3]; R, B = geo["bottomright"][2], geo["bottomright"][3]
        W, H = 150, 54
        cols = {"left":(0,L),"mid":(L,W-L-R),"right":(W-R,R)}; rows={"top":(0,T),"mid":(T,H-T-B),"bottom":(H-B,B)}
        lay = {"topleft":("left","top"),"top":("mid","top"),"topright":("right","top"),"left":("left","mid"),"center":("mid","mid"),"right":("right","mid"),"bottomleft":("left","bottom"),"bottom":("mid","bottom"),"bottomright":("right","bottom")}
        for n in P:
            gx, gy, gw, gh = geo[n]; (dx, dw), (dy, dh) = cols[lay[n][0]], rows[lay[n][1]]
            out.append(f'<g transform="translate({x+dx},{y+dy}) scale({dw/gw},{dh/gh}) translate({-gx},{-gy})">{groups[pid+n]}</g>')
        out.append(f'<text x="{x}" y="{y+H+14}" fill="#777" font-size="11" font-family="sans-serif">{p or "(base)"}</text>')
        x += W + 20
    y += 54 + 30
Path(sys.argv[1]).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{y}" style="background:#26232e">{"".join(out)}</svg>')
