"""Own abilities of the cars: ab_<icon> of scripts/data/abilities.gd."""
from parts import *


@icon("ab_boost")
def boost():
    s = car_side(56, 54, 1.0)
    return s + rect(8, 24, 42, 32, 4) + rect(4, 39, 26, 47, 4) + rect(8, 54, 18, 62, 4)


@icon("ab_guard")
def guard():
    s = shield()
    c = (48, 46)
    s = s - (ngon(*c, 25, 6, 30, 2) - ngon(*c, 18, 6, 30, 2))
    for a in range(30, 390, 60):
        s = s - rect(c[0] - 3.2, c[1] - 70, c[0] + 3.2, c[1] - 21).rot(a, *c)
    return s


@icon("ab_hop")
def hop():
    """Over a road cone."""
    s = arc(43, 54, 33, 180, 368, 12) + head(76, 78, 90, 24, 36)
    c = poly([(39, 50, 2), (47, 50, 2), (57, 80, 1), (29, 80, 1)]) - poly([(20, 63), (66, 63), (66, 69), (20, 69)])
    return s + c + rect(22, 79, 64, 88, 2)


@icon("ab_spikes")
def spikes():
    """Hedgehog."""
    p, n = [(12, 80, 2)], 7
    for i in range(n):
        a = 180 + 142.0 * i / (n - 1)
        for d, r in ((-11, 27), (0, 45)):
            p.append((46 + r * cos(radians(a + d)), 60 + r * sin(radians(a + d)), 1.2 if r > 30 else 0.5))
    p += [(66, 48), (60, 84, 2), (16, 84, 3)]
    back = poly(p)
    face = poly([(60, 40, 2), (72, 47, 6), (90, 65, 3), (91, 71, 3), (80, 84, 5), (54, 84, 2)])
    cut = brush([(72, 34), (62, 56), (58, 92)], [6.5, 6.5], 6)
    return back - brush([(80, 34), (70, 56), (66, 92)], [22, 22], 6) + (face - cut) - circle(73, 61, 4)


@icon("ab_smoke")
def smoke():
    """Exhaust pipe and a plume."""
    c = circle(47, 68, 9) + circle(58, 58, 14) + circle(70, 38, 20) + circle(49, 37, 13) + circle(81, 58, 10) + circle(68, 64, 8) + circle(44, 52, 7)
    c = c - arc(69, 40, 9.5, 120, 340, 6.5, "round")
    return c + rect(4, 68, 30, 82, 2) + rect(24, 64, 33, 86, 2)


@icon("ab_ram")
def ram():
    f = poly([(37, 26, 6), (59, 26, 6), (62, 46, 5), (56, 80, 5), (48, 88, 6), (40, 80, 5), (34, 46, 5)])
    f = f - both(poly([(51, 50, 1), (57.5, 45.5, 1), (56.5, 54, 1), (52, 56.5, 1)]))
    h = brush([(52, 24), (70, 14), (85, 26), (87, 46), (76, 58), (66, 50)], [16, 17, 16, 13, 10, 5], cap1="round")
    return f + both(h)


@icon("ab_draft")
def draft():
    a = rect(8, 24, 56, 33) + arc(56, 18, 10.5, -170, 90, 9)
    b = rect(16, 63, 50, 72) + arc(50, 78, 10.5, -90, 170, 9)
    m = rect(4, 43.5, 70, 52.5) + head(92, 48, 0, 26, 36)
    return a + b + m


def bird(cx, cy, s, a=0):
    """Swallow from above, flies up."""
    r = path("M0 -25C5 -24 6.5 -18 6.5 -12C20 -13 32 -3 38 16C27 7 17 5 7.5 8L7 14L12 29L0 19Z")
    return (r + r.flipx(0)).rot(a).scale(s).move(cx, cy)


@icon("ab_flock")
def flock():
    return bird(48, 32, 0.96) + bird(25, 70, 0.58) + bird(71, 70, 0.58)


@icon("ab_sting")
def sting():
    """Tail of a scorpion with a drop of poison."""
    s = None
    for a, w, l in ((62, 27, 17), (24, 25, 17), (-14, 23, 16), (-52, 20, 14)):
        q = poly([(-l / 2, -w * 0.42, 4), (l / 2, -w / 2, 5), (l / 2, w / 2, 5), (-l / 2, w * 0.42, 4)])
        q = q.rot(a + 90).move(50 + 32 * cos(radians(a)), 52 + 32 * sin(radians(a)))
        s = q if s is None else s + q
    b = path("M52 9C38 4 22 12 18 28C16 40 20 50 29 63C31 53 33 46 39 42C50 41 58 35 59 25C59 18 57 12 52 9Z")
    return s + b + drop(29, 83, 7, 14)


@icon("ab_storm")
def storm():
    f = path("M8 14C8 5 88 5 88 14C88 28 72 36 66 48C60 60 64 76 50 92C48 80 38 72 35 58C32 44 8 32 8 14Z")
    for y in (20, 37, 53, 69):
        f = f - brush([(0, y), (48, y + 8), (96, y)], [6.5, 6.5], 6)
    return f + circle(14, 54, 5) + circle(83, 58, 5) + circle(22, 74, 4) + circle(76, 78, 4)


@icon("ab_reflect")
def reflect():
    v = line([(91, 12), (66, 42), (81, 66)], 10)
    return shield(6, 16, 56, 82) + v + head(91, 82, 54, 24, 32)


@icon("ab_bolt")
def ab_bolt():
    m = poly([(56, 4, 1), (24, 46, 1), (44, 46, 1), (34, 92, 1), (76, 36, 1), (55, 36, 1), (68, 4, 1)])
    l = poly([(20, 50, 1), (6, 70, 1), (15, 71, 1), (10, 88, 1), (29, 64, 1), (19, 63, 1)])
    r = poly([(80, 44, 1), (66, 64, 1), (75, 65, 1), (70, 82, 1), (90, 58, 1), (80, 57, 1)])
    return m + l + r


@icon("ab_glide")
def glide():
    """Stingray from above, swims to the upper right."""
    b = path("M48 6C56 6 60 14 68 24C76 33 90 36 93 44C88 54 68 58 57 68C53 71 50 73 48 73C46 73 43 71 39 68C28 58 8 54 3 44C6 36 20 33 28 24C36 14 40 6 48 6Z")
    b = b - circle(40, 25, 3.6) - circle(56, 25, 3.6)
    t = brush([(48, 66), (49, 80), (44, 92), (34, 100)], [9, 7, 6, 3], 8)
    return (b + t).scale(0.90, 0.90, 48, 48).rot(40, 48, 48).move(-1, 3)


@icon("ab_web")
def web():
    """Six threads and two sagging rounds."""
    s = turns(rect(44.5, 3, 51.5, 48), 6)
    for r, k, w in ((25.5, 0.90, 6.5), (43, 0.90, 7)):
        for i in range(6):
            a, b = radians(60 * i), radians(60 * (i + 1))
            m, q = (a + b) / 2, r * k * cos(pi / 6)
            s = s + brush([(48 + r * sin(a), 48 - r * cos(a)), (48 + q * sin(m), 48 - q * cos(m)), (48 + r * sin(b), 48 - r * cos(b))], [w, w], 8)
    return s


@icon("ab_ghost")
def ghost():
    s = path("M16 42C16 22 30 8 48 8C66 8 80 22 80 42V84C80 88 76 90 73 87L66 79L57 87C55 89 52 89 50 87L48 85L46 87C44 89 41 89 39 87L30 79L23 87C20 90 16 88 16 84Z")
    return s - both(ellipse(60, 42, 7, 9)) - ellipse(48, 62, 7, 6)


@icon("ab_fire")
def fire():
    s = flame(70, 76, 36, 70) + flame(36, 76, 24, 45) + flame(12.3, 76, 16.5, 28)
    s = s - flame(70, 77, 16, 28)
    return s + rect(4, 81, 26, 89, 3) + rect(33, 81, 57, 89, 3) + rect(64, 81, 92, 89, 3)


@icon("ab_rebirth")
def rebirth():
    """Phoenix: raised wings, tail of flames."""
    wing = path("M54 46C66 42 80 28 87 5C93 10 95 18 94 26L88 26C93 30 94 38 92 45L85 43C88 48 87 55 83 61L76 57C76 64 68 70 57 71Z")
    body = path("M47 12C40 12 36 17 36 23C36 29 41 32 41 37C37 44 38 57 43 66L48 71L53 66C58 57 59 44 55 37C55 32 59 29 59 23L68 19L57 15C54 13 51 12 47 12Z")
    tail = path("M48 74C53 80 55 86 48 95C41 86 43 80 48 74Z") + both(path("M57 75C66 78 71 83 73 92C63 91 57 85 57 75Z"))
    return both(wing) - grow(body, 4.5) + body + tail


@icon("ab_stomp")
def stomp():
    """Mammoth foot breaks the ground."""
    f = poly([(28, 4, 3), (68, 4, 3), (68, 32, 8), (77, 50, 8), (76, 66, 4), (20, 66, 4), (19, 50, 8), (28, 32, 8)])
    for x in (31, 48, 65):
        f = f - circle(x, 67, 12.5)
    for x in (31, 48, 65):
        f = f + pie(x, 66, 7, 180, 360)
    g = poly([(4, 71, 2), (44, 77, 1), (38, 91, 2), (4, 85, 2)])
    return f + both(g) + both(poly([(6, 60, 1), (14, 52, 1), (15, 62, 1)]))


@icon("ab_ice")
def ice():
    a = rect(44, 6, 52, 48, 2) + line([(35, 14), (48, 27), (61, 14)], 8)
    return turns(a, 6)


@icon("ab_hook")
def hook():
    p = [(20, 92), (22, 66), (42, 50), (66, 48), (78, 32), (68, 14), (50, 15), (48.5, 28), (57.5, 30.5)]
    s = brush(p, [28, 26, 23, 20, 17, 14, 11, 9, 6], cap1="round")
    for x, y, r in ((32, 70, 4.5), (44, 59, 4.2), (60, 56, 3.8)):
        s = s - circle(x, y, r)
    return s


@icon("ab_ink")
def ink():
    """Blot with blunt splashes."""
    p = []
    rays = [(-104, 34, 8), (-60, 27, 10), (-12, 37, 7), (26, 25, 9), (68, 35, 9), (118, 28, 8), (160, 36, 7), (208, 27, 10)]
    for i, (a, r, w) in enumerate(rays):
        b = rays[(i + 1) % len(rays)][0] + (360 if i == len(rays) - 1 else 0)
        ca, sa = cos(radians(a)), sin(radians(a))
        for d, k in ((r * 0.8, -0.72 * w), (r + 3, -1.15 * w), (r + 8, 0), (r + 3, 1.15 * w), (r * 0.8, 0.72 * w)):
            p.append((47 + ca * d - sa * k, 47 + sa * d + ca * k))
        m = radians((a + b) / 2)
        p.append((47 + 22 * cos(m), 47 + 22 * sin(m)))
    return smooth(p) + circle(82, 81, 7) + circle(15, 85, 5) + circle(80, 14, 5.5)


@icon("ab_howl")
def howl():
    """Wolf with the head thrown back."""
    h = poly([(41, 0, 2.5), (38, -6, 2), (14, -11, 5), (4, -18, 3), (-3, -19, 1), (-20, -37, 1.5), (-19, -16, 2), (-30, -4, 4), (-22, 30, 4), (0, 24, 4), (6, 20, 3), (31, 22, 3), (33, 17, 2.5), (13, 8, 1.5), (39, 6, 2)])
    h = h - circle(6, -6, 3.5)
    h = h.rot(-54).move(42, 42)
    n = poly([(16, 40, 2), (12, 58, 1), (5, 62, 1), (11, 68, 1), (5, 78, 1), (12, 80, 1), (8, 91, 2), (74, 91, 2), (66, 78, 1), (72, 76, 1), (60, 66, 1), (66, 62, 1), (54, 52, 3), (40, 36, 2)])
    w = (h + n).scale(0.92, 0.92, 4, 91)
    return w + arc(62, 30, 14, -62, 16, 7) + arc(62, 30, 27, -62, 16, 7)


@icon("ab_hunt")
def hunt():
    """Three claw marks."""
    s = None
    for x, y0, y1 in ((26, 20, 80), (50, 7, 90), (74, 13, 83)):
        q = brush([(x + 13, y0), (x + 4, (y0 * 2 + y1) / 3), (x - 3, (y0 + y1 * 2) / 3), (x - 15, y1)], [1, 9, 13, 14, 12, 8, 1], 8)
        s = q if s is None else s + q
    return s