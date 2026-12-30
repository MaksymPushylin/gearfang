"""The Gearfang mark: a gear with angry eyes, two of its teeth have turned into fangs.
mark() gives {"gear", "eyes", "fangs", "ink"}; it is about 110 units tall, y down, and its
smallest enclosing circle has the middle in (0, 0) and the radius RADIUS."""
import os
import sys
from math import hypot

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "ui"))
from parts import both
from vec import bbox, circle, offset, outline, poly, rect, svg, union
from logo import CREAM, INK, YELLOW, fang

GAP = 3.2                        # dark line around the fangs


def tooth(a, r0, r1, b, t, rad=1.2):
    return poly([(r0 - 4, -b), (r0 - 0.6, -b, rad), (r1, -t, rad), (r1, t, rad), (r0 - 0.6, b, rad), (r0 - 4, b)]).rot(a)


def points(shape, n=8):
    """Points along the contours."""
    out = []
    for c in outline(shape):
        for s in c:
            for i in range(n):
                t = i / float(n)
                if len(s) == 4:
                    out.append((s[0] + (s[2] - s[0]) * t, s[1] + (s[3] - s[1]) * t))
                else:
                    a, b, d = (1 - t) ** 2, 2 * t * (1 - t), t * t
                    out.append((a * s[0] + b * s[2] + d * s[4], a * s[1] + b * s[3] + d * s[5]))
    return out


def enclosing(shape):
    """Middle (on the axis x = 0) and radius of the smallest circle around a symmetrical shape."""
    p = points(shape)
    lo, hi = -40.0, 40.0
    f = lambda y: max(hypot(q[0], q[1] - y) for q in p)
    for _ in range(80):
        a, b = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        if f(a) < f(b):
            hi = b
        else:
            lo = a
    return (lo + hi) / 2, f((lo + hi) / 2)


def mark(cy=-12.0, r0=35.5, r1=46.5, n=10, fx=21.0, fb=10.8, top=6.5, long=48.0, lean=9.0, gap=GAP):
    g = circle(0, 0, r0)
    for i in range(n):
        a = 90 + i * 360.0 / n
        if i == 0:               # small tooth between the fangs
            g = g + tooth(a, r0, r1 - 2, 6.0, 3.9)
        elif i not in (1, n - 1):
            g = g + tooth(a, r0, r1, 8.2, 5.4)
    g = g.move(0, cy)
    f = fang(-fx, top, fb, long, lean) + fang(fx, top, fb, long, -lean)
    e = both(poly([(4.0, -14.0, 1.0), (27.0, -25.5, 1.0), (23.0, -8.5, 1.5), (8.0, -7.0, 1.5)]), 0)
    m = {"gear": g - offset(f, gap) - e, "eyes": e, "fangs": f, "ink": g + offset(f, gap + 0.8)}
    y, r = enclosing(m["ink"])
    m = {k: s.move(0, -y) for k, s in m.items()}
    m["r"] = r
    m["r_light"] = max(hypot(*q) for q in points(m["gear"] + m["fangs"]))
    return m


def beast(m, k, x, y, eyes=YELLOW):
    """Black beast for light and coloured backgrounds, scaled k times, middle in (x, y)."""
    return [(c, m[n].scale(k, k, 0, 0).move(x, y)) for c, n in ((INK, "ink"), (eyes, "eyes"), (CREAM, "fangs"))]


def chevrons(size, step, width, x=None, y=0.0):
    """Tone on tone road chevrons that point up, over a square with the side size."""
    c = size / 2.0 if x is None else x
    s, i = None, -2
    while i * step + y < size + step:
        t = i * step + y
        q = poly([(c - size, t + size * 0.6), (c, t), (c + size, t + size * 0.6), (c + size, t + size * 0.6 + width), (c, t + width), (c - size, t + size * 0.6 + width)])
        s = q if s is None else s + q
        i += 1
    return s & rect(0, 0, size, size)
