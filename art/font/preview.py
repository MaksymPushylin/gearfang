"""Outlines of the glyphs with guides, before the font is built: art/font/out/glyphs.html.
python art/font/preview.py [letters] [columns] [scale]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vec
from glyphs import CMAP, GL

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)
want = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != "-" else None
scale = float(sys.argv[2]) if len(sys.argv) > 2 else 0.2
nodes = len(sys.argv) > 3
names = [CMAP[ord(c)] for c in want] if want else list(GL)
h = ["<body style='margin:10px;background:#f4f2ea;font:11px sans-serif;color:#666'>"]
for n in names:
    s, adv = GL[n]
    if s is None:
        continue
    cs = vec.outline(s)
    d = vec.svg(cs, 1)
    dots = ""
    if nodes:
        for c in cs:
            for q in c:
                dots += "<circle cx='%g' cy='%g' r='9' fill='#d5342b'/>" % (q[0], q[1])
                if len(q) == 6:
                    dots += "<circle cx='%g' cy='%g' r='6' fill='#1f5fb8'/>" % (q[2], q[3])
    w, hh = adv * scale, 1120 * scale
    h.append("<div style='display:inline-block;margin:3px;text-align:center'><svg width='%g' height='%g' viewBox='0 -930 %g 1120' style='background:#fff'>"
             "<path d='M0 0H%g M0 -700H%g' stroke='#1f5fb8' stroke-width='3'/><g transform='scale(1 -1)'><path d='%s' fill='#14181f' fill-rule='evenodd'/>%s</g></svg><br>%s %d</div>"
             % (w, hh, adv, adv, adv, d, dots, n, adv))
open(os.path.join(OUT, "glyphs.html"), "w", encoding="utf-8").write("".join(h))
print(len(names), "glyphs", vec.WARN)
