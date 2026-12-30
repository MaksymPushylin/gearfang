"""Writes the vector sources: assets/ui/logo.svg and art/icon/*.svg. The PNGs are made by render.sh."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import logo
from logo import CREAM, INK, YELLOW
from mark import beast, chevrons, mark
from vec import rect, svg

ROOT = os.path.join(HERE, "..", "..")


def write(path, w, h, layers, box=None):
    """layers: [(colour, shape)] or ready strings."""
    s = '<svg xmlns="http://www.w3.org/2000/svg" width="%g" height="%g" viewBox="%s">\n' % (w, h, box or "0 0 %g %g" % (w, h))
    for q in layers:
        s += q if isinstance(q, str) else '<path fill="%s" fill-rule="evenodd" d="%s"/>\n' % (q[0], svg(q[1]))
    s += "</svg>\n"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print(os.path.relpath(path, ROOT), len(s), "bytes")


DARKER = "#ecad06"               # chevrons, a little darker than the sign yellow
STORE, LAYER = 512, 432          # sides of icon.png and of the adaptive layers
FILL = 125.0                     # radius of the mark in the layers; no launcher cuts inside 132

if __name__ == "__main__":
    write(os.path.join(ROOT, "assets", "ui", "logo.svg"), logo.W, logo.H, logo.layers())

    m = mark()
    c = STORE / 2.0
    # the same picture in both icons: the pattern keeps its size relative to the mark
    k1, k2 = 212.0 / m["r"], FILL / m["r"]
    step, width = 176.0, 88.0
    r = k2 / k1
    write(os.path.join(HERE, "icon.svg"), STORE, STORE,
          [(YELLOW, rect(0, 0, STORE, STORE)), (DARKER, chevrons(STORE, step, width, y=-36.0))] + beast(m, k1, c, c))
    d = LAYER / 2.0
    write(os.path.join(HERE, "adaptive_background.svg"), LAYER, LAYER,
          [(YELLOW, rect(0, 0, LAYER, LAYER)), (DARKER, chevrons(LAYER, step * r, width * r, y=d + (-36.0 - c) * r))])
    write(os.path.join(HERE, "adaptive_foreground.svg"), LAYER, LAYER, beast(m, k2, d, d))
    w = mark(gap=4.2)
    k3 = FILL / w["r_light"]
    write(os.path.join(HERE, "adaptive_monochrome.svg"), LAYER, LAYER,
          [("#ffffff", (w["gear"] + w["fangs"]).scale(k3, k3, 0, 0).move(d, d))])
