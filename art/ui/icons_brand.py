"""Emblems of the five part brands (set_<id>) and the league signs (league_1 .. league_6)."""
from parts import *


@icon("set_hornet")
def hornet():
    """Hornet from above: jaws, swept wings, striped sting."""
    head_ = path("M48 6C56 6 61 11 61 18C61 25 55 29 48 29C41 29 35 25 35 18C35 11 40 6 48 6Z") - both(poly([(51, 15, 1), (56.5, 12, 1), (56.5, 20, 2), (52.5, 21.5, 1)]))
    jaw = both(line([(54, 9), (62, 4), (68, 9)], 6, join="round"))
    chest = poly([(38, 32, 3), (58, 32, 3), (60, 42, 4), (54, 48, 3), (42, 48, 3), (36, 42, 4)])
    wing = path("M65 35C74 27 87 24 95 30C95 44 86 58 68 62C64 56 63 50 65 35Z")
    tail = path("M37 54H59C64 62 62 74 48 94C34 74 32 62 37 54Z")
    tail = tail - rect(20, 60, 76, 66) - rect(20, 72, 76, 78)
    return head_ + jaw + chest + both(wing) + tail


@icon("set_basalt")
def basalt():
    """Tight bundle of six-sided basalt columns."""
    s = None
    w = 18.7
    for x, y, b in ((2.4, 36, 80), (26.6, 5, 88), (50.8, 19, 88), (75.0, 46, 80)):
        m, e = x + w / 2, x + w
        q = poly([(x, y + 4), (m, y), (e, y + 4), (e, y + 9.5), (m, y + 13.5), (x, y + 9.5)], 1)
        q = q + poly([(x, y + 15.5, 1), (m, y + 19.5), (e, y + 15.5, 1), (e, b, 1), (m, b + 5, 1), (x, b, 1)])
        s = q if s is None else s + q
    return s


@icon("set_volta")
def volta():
    """Coil around a spark."""
    b = bolt(48, 48, 0.76, 1)
    s = None
    for a in (30, 210):
        for r, w in ((40, 9),):
            q = arc(48, 48, r, a + 4, a + 126, w)
            s = q if s is None else s + q
    for a in (30, 210):
        s = s + circle(48 + 40 * cos(radians(a + 4)), 48 + 40 * sin(radians(a + 4)), 7.5)
    return s - grow(b, 6) + b


def rocket(l=56, w=16):
    """Rocket that flies up; the middle is in (0, 0)."""
    h = w / 2
    b = path("M0 %gC%g %g %g %g %g %gV%gH%gV%gC%g %g %g %g 0 %gZ" % (-l / 2, h * 0.8, -l / 2 + 7, h, -l / 2 + 14, h, -l / 2 + 20, l / 2 - 10, -h, -l / 2 + 20, -h, -l / 2 + 14, -h * 0.8, -l / 2 + 7, -l / 2))
    f = both(poly([(h - 1, l / 2 - 22), (h + 7, l / 2 - 12, 1), (h + 7, l / 2 - 2, 1), (h - 1, l / 2 - 10)]), 0)
    return b + f - rect(-w, -l / 2 + 21, w, -l / 2 + 26.5)


@icon("set_salvo")
def salvo():
    """Three rockets leave together."""
    s = None
    for x, y, l in ((20, 50, 56), (48, 37, 62), (76, 50, 56)):
        q = rocket(l, 15).move(x, y) + poly([(x - 5, y + l / 2 - 4, 1), (x + 5, y + l / 2 - 4, 1), (x, y + l / 2 + 17, 1)])
        s = q if s is None else s + q
    return s


@icon("set_gekko")
def gekko():
    """Gecko on a wall."""
    b = brush([(60, 20), (52, 34), (46, 48), (52, 62), (50, 76), (36, 86), (22, 80), (24, 68), (33, 70)], [13, 15, 17, 14, 10, 8, 7, 6, 5], 8, cap1="round")
    h = path("M66 3C75 5 78 14 73 22C69 29 60 32 55 28C50 24 50 15 55 9C58 5 62 2 66 3Z") - circle(68.6, 13.6, 3.1) - circle(59, 11, 3.1)

    def leg(p, a):
        s = line(p, 8, join="round", cap="round")
        x, y = p[-1]
        for d in (-52, 0, 52):
            c, n = cos(radians(a + d)), sin(radians(a + d))
            s = s + line([(x, y), (x + c * 9, y + n * 9)], 5, cap="round") + circle(x + c * 10, y + n * 10, 4)
        return s

    return b + h + leg([(52, 34), (72, 40), (80, 32)], -40) + leg([(50, 40), (32, 34), (24, 22)], -120) + leg([(50, 60), (68, 66), (74, 78)], 55) + leg([(48, 58), (30, 54), (18, 48)], 200)


# --------------------------------------------------------------- leagues --
@icon("league_1")
def lid():
    """Lid of a tin can."""
    s = circle(48, 48, 43) - ring(48, 48, 31, 6)
    t = rect(39, 32, 57, 64, 9)
    return s - grow(t, 5.5) + t - circle(48, 42.5, 4.8)


@icon("league_2")
def hexnut():
    """Steel nut."""
    s = ngon(48, 48, 45, 6, 0, 3)
    return s - (circle(48, 48, 31) - circle(48, 48, 25)) - circle(48, 48, 15)


@icon("league_3")
def wing():
    """Chrome wings with a nut in the middle."""
    r = path("M52 40L95 14C95 26 91 33 86 37H92C90 46 85 51 79 52H84C82 61 75 68 62 70L52 60Z")
    return both(r) - grow(ngon(48, 54, 20, 6, 30, 3), 5.5) + nut(48, 54, 20, 8.5, 30)


@icon("league_4")
def crystal():
    """Cluster of titanium crystals."""
    def one(w, h, k=0.6):
        s = poly([(0, -h, 1), (w / 2, -h + w * 0.62, 1), (w / 2, 30), (-w / 2, 30), (-w / 2, -h + w * 0.62, 1)])
        m = -w / 2 + w * k
        return s - line([(-w / 2 - 4, -h + w * 0.62 - 1), (m, -h + w * 1.02), (w / 2 + 4, -h + w * 0.62 - 1)], 5.5) - rect(m - 2.75, -h + w, m + 2.75, 40)
    c = one(34, 86, 0.62).move(48, 91)
    l = one(25, 62, 0.42).rot(-27).move(33, 93)
    r = one(25, 54, 0.6).rot(30).move(62, 93)
    big = grow(poly([(48, 5), (65, 26), (65, 121), (31, 121), (31, 26)]), 5)
    return ((l + r) - big + c) & rect(0, 0, 96, 91)


@icon("league_5")
def carbon():
    """Rhombus woven of carbon ribbons."""
    s = None
    p = 21.0                     # pitch of the weave
    for i in range(3):
        for j in range(3):
            x, y = (i - 1) * p, (j - 1) * p
            q = box(x, y, p + 0.6, p - 10.2, 1.5) if (i + j) % 2 else box(x, y, p - 10.2, p + 0.6, 1.5)
            s = q if s is None else s + q
    return s.rot(45).move(48, 48)


@icon("league_6")
def fang():
    """Crowned fang."""
    f = path("M26 38H70C72 58 64 78 44 94C46 80 42 70 36 62C30 54 26 48 26 38Z")
    c = poly([(18, 6, 2), (33, 17, 1), (48, 3, 2), (63, 17, 1), (78, 6, 2), (74, 31, 2), (22, 31, 2)])
    return f + c
