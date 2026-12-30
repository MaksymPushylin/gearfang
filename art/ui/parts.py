"""Shapes shared by the pictograms. 96 x 96, y down, live area 8..88.
House rules: stroke 8..12, gap at least 6, corner 3, one white silhouette."""
import os
import sys
from math import cos, hypot, pi, radians, sin

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "font"))
from vec import (Shape, arc, box, brush, circle, ellipse, line, offset, outline, path, pie, poly, rect, ring, smooth, spline, svg, union)

ICONS = {}


def icon(name):
    def add(f):
        ICONS[name] = f
        return f
    return add


def both(s, cx=48):
    """The shape and its mirror image."""
    return s + s.flipx(cx)


def turns(s, n, cx=48, cy=48, a0=0):
    return union(s.rot(a0 + 360.0 * i / n, cx, cy) for i in range(n))


def ngon(cx, cy, r, n, a0=0.0, rad=0.0):
    """a0: direction of the first corner, degrees clockwise from the top."""
    return poly([(cx + r * sin(radians(a0 + 360.0 * i / n)), cy - r * cos(radians(a0 + 360.0 * i / n))) for i in range(n)], rad)


def star(cx, cy, r, k=0.45, n=5, rad=3.0, a0=0.0):
    p = []
    for i in range(2 * n):
        q = r if i % 2 == 0 else r * k
        a = radians(a0 + 180.0 * i / n)
        p.append((cx + q * sin(a), cy - q * cos(a), rad if i % 2 == 0 else rad * 0.6))
    return poly(p)


def gear(cx, cy, r, teeth=8, root=0.76, top=0.34, base=0.52, hole=0.0, rad=2.0, a0=0.0):
    """r: tips. top, base: share of the tooth pitch at the tip and at the root."""
    p = []
    for i in range(teeth):
        a = a0 + 360.0 * i / teeth
        h = 180.0 / teeth
        for q, d in ((r * root, -base * h), (r, -top * h), (r, top * h), (r * root, base * h)):
            p.append((cx + q * sin(radians(a + d)), cy - q * cos(radians(a + d)), rad if q == r else rad * 0.6))
    g = poly(p) + circle(cx, cy, r * root * 0.995)
    return g - circle(cx, cy, hole) if hole else g


def nut(cx, cy, r, hole=None, a0=0.0):
    return ngon(cx, cy, r, 6, a0, 3) - circle(cx, cy, r * 0.48 if hole is None else hole)


def head(x, y, a, l=20, w=30, rad=2.0):
    """Solid arrow head with the tip in (x, y); a: direction, degrees clockwise from the right."""
    return poly([(0, 0, rad), (-l, w / 2, rad), (-l, -w / 2, rad)]).rot(a).move(x, y)


def shield(x0=12, y0=9, x1=84, y1=89, rad=4):
    c, h = (x0 + x1) / 2, y1 - y0
    k = (x1 - x0) / 2
    return path("M%g %gL%g %gL%g %gC%g %g %g %g %g %gC%g %g %g %g %g %gZ" % (
        x0, y0, x1, y0, x1, y0 + h * 0.46, x1, y0 + h * 0.76, c + k * 0.55, y0 + h * 0.90, c, y1,
        c - k * 0.55, y0 + h * 0.90, x0, y0 + h * 0.76, x0, y0 + h * 0.46)) - corner(x0, y0, rad, 1, 1) - corner(x1, y0, rad, -1, 1)


def corner(x, y, r, sx, sy):
    """What a rounded corner takes away; (sx, sy) points into the shape."""
    return poly([(x - sx, y - sy), (x + sx * r, y - sy), (x + sx * r, y), (x, y + sy * r), (x - sx, y + sy * r)]) - circle(x + sx * r, y + sy * r, r)


def car_rear(cx, cy, s=1.0):
    """Car from behind, 62 x 48, as on the no-overtaking sign."""
    b = poly([(-19, -24, 6), (19, -24, 6), (26, -3, 3), (31, 2, 5), (31, 15, 3), (-31, 15, 3), (-31, 2, 5), (-26, -3, 3)])
    b = b - poly([(-13, -17, 2), (13, -17, 2), (17.5, -4, 2), (-17.5, -4, 2)])
    b = b - rect(-25, 3, -12, 10, 2) - rect(12, 3, 25, 10, 2)
    b = b + both(rect(-28, 11, -14, 24, 3), 0)
    return b.scale(s).move(cx, cy)


def car_side(cx, cy, s=1.0, gap=5.0):
    """Coupe that goes to the right, 66 x 32."""
    b = poly([(-33, 9, 3), (-33, -7, 5), (-17, -11, 6), (-8, -19, 6), (10, -19, 8), (22, -10.5, 5), (33, -5, 6), (33, 9, 3)])
    b = b - poly([(-8, -7.5, 1.5), (-3, -13.5, 2), (9, -13.5, 3), (14.5, -7.5, 1.5)])
    for x in (-19, 19):
        b = b - circle(x, 9, 8.5 + gap)
    for x in (-19, 19):
        b = b + circle(x, 9, 8.5)
    return b.scale(s).move(cx, cy)


def flame(cx=48, base=90, w=54, h=84):
    s = path("M52 4C54 22 78 34 78 62C78 80 65 90 48 90C31 90 18 80 18 62C18 48 27 40 31 26C39 32 43 38 44 46C52 36 55 20 52 4Z")
    return s.move(-48, -90).scale(w / 60.0, h / 86.0).move(cx, base)


def bolt(cx=48, cy=48, s=1.0, rad=1.5):
    return poly([(8, -42, rad), (-28, 8, rad), (-6, 8, rad), (-14, 42, rad), (28, -12, rad), (5, -12, rad), (20, -42, rad)]).scale(s).move(cx, cy)


def drop(cx, cy, r, h):
    """Drop with the tip up; cy is the middle of the round part."""
    k = r * 1.0
    return circle(cx, cy, r) + path("M%g %gC%g %g %g %g %g %gL%g %gC%g %g %g %g %g %gZ" % (
        cx, cy - h, cx + k * 0.35, cy - h * 0.62, cx + k, cy - k * 0.75, cx + k, cy, cx - k, cy, cx - k, cy - k * 0.75, cx - k * 0.35, cy - h * 0.62, cx, cy - h))


def wrench(cx, cy, l, w=11, a=0, jaw=15, bite=11):
    """Open-end wrench, upright, jaws on top; a turns it clockwise."""
    s = rect(-w / 2, -l / 2 + jaw, w / 2, l / 2, w / 2) + circle(0, -l / 2 + jaw, jaw)
    s = s - rect(-bite / 2, -l / 2 - 5, bite / 2, -l / 2 + jaw + 1, (0, 0, 3, 3))
    return s.rot(a).move(cx, cy)


def grow(s, w):
    """The shape made fatter by w on every side (for dark gaps around overlaps)."""
    return offset(s, w)


def slash(s, x0=12, y0=14, x1=84, y1=86, w=9, gap=6):
    """Crossed out: the bar and a gap on its upper side."""
    n = hypot(x1 - x0, y1 - y0)
    ux, uy = (y1 - y0) / n, -(x1 - x0) / n
    k = (w + gap) / 2
    return s - line([(x0 + ux * k, y0 + uy * k), (x1 + ux * k, y1 + uy * k)], gap + 1.0, cap="square") \
        - line([(x0, y0), (x1, y1)], w) + line([(x0, y0), (x1, y1)], w, cap="round")
