"""A simple parked car (city.glb), also the stand-in for the player's car in previews."""
from kit import *


def side(st, y, z):
    """Half width of the body at a point of its flank, from the cross-sections."""
    i = next((k for k in range(len(st) - 2) if y <= st[k + 1][0]), len(st) - 2)
    a, b = st[i], st[i + 1]; t = min(1, max(0, (y - a[0]) / (b[0] - a[0])))
    _, sill, waist, sh, _, z0, z3 = [p + (q - p) * t for p, q in zip(a, b)]
    zw = z0 + (z3 - z0) * .38
    return sill + (waist - sill) * min(1, max(0, (z - z0) / (zw - z0))) if z <= zw else waist + (sh - waist) * min(1, (z - zw) / (z3 - .10 - zw))


def car_parked():
    """Nose at +Y, about 4.3 x 1.8 x 1.4 m."""
    M = lambda n, c, r=0.6, **k: mat("cp_" + n, c, k.pop("metal", 0.0), r, **k)
    P, P2 = mat("cp_main", "#ffffff", 0, 0.3, paint=MAIN), mat("cp_main2", "#c4c4c4", 0, 0.35, paint=MAIN)
    K, G, R, H, L, T = M("ink", "#1b1f26"), M("glass", "#26333f", 0.12, metal=0.3), M("rub", "#24262b", 0.9), M("rim", "#a9b1b9", 0.35, metal=0.6), M("front", "#f4eeda", 0.3, emit=0.25), M("tail", "#c9302a", 0.35, emit=0.30)
    g = Geo("car", 34)
    # body: cross-sections along Y (x, z) for one side: sill, waist, shoulder, deck
    st = [(-2.14, .74, .80, .72, .60, .42, .80), (-2.02, .80, .87, .83, .70, .30, .88), (-1.30, .82, .90, .87, .76, .24, .93), (0.10, .82, .90, .87, .78, .24, .91), (1.05, .82, .90, .86, .74, .24, .88), (1.80, .80, .87, .80, .62, .28, .78), (2.08, .72, .79, .70, .50, .36, .69)]
    rings = []
    for y, sill, waist, sh, deck, z0, z3 in st:
        h = [(sill, y, z0), (waist, y, z0 + (z3 - z0) * .38), (sh, y, z3 - .10), (deck, y, z3)]
        rings.append(h + [(-a, b, c) for a, b, c in reversed(h)])
    g.loft(rings, lambda i, j: P if j < 0 else K if j == 7 else P2 if j in (0, 6) else P)
    # glass house, roof, pillars
    lo = [(.74, 1.02), (.76, -.35), (.70, -1.62)]; hi = [(.60, .30), (.61, -.40), (.57, -1.18)]
    zl, zh = [.885, .915, .915], [1.345, 1.375, 1.345]
    for s in (-1, 1):
        for k in range(2):
            g.face([(s * lo[k][0], lo[k][1], zl[k]), (s * lo[k + 1][0], lo[k + 1][1], zl[k + 1]), (s * hi[k + 1][0], hi[k + 1][1], zh[k + 1]), (s * hi[k][0], hi[k][1], zh[k])], G, (s, 0, .3))
        for k, w in ((0, .07), (1, .06), (2, .09)):                      # pillars
            a, b = V(s * lo[k][0], lo[k][1], zl[k]), V(s * hi[k][0], hi[k][1], zh[k]); e = V(s * .004, 0, .002); d = V(0, w, 0)
            f, r = V(0, .0045 if k == 0 else w, 0) + e, e - V(0, .0045 if k == 2 else w, 0)      # the outer edge overlaps the front / rear face
            q = [a + r, a + f, b + f, b + r]
            g.face(q, P, (s, 0, .3))
    for k, n in ((0, 1), (2, -1)):
        g.face([(-lo[k][0], lo[k][1], zl[k]), (lo[k][0], lo[k][1], zl[k]), (hi[k][0], hi[k][1], zh[k]), (-hi[k][0], hi[k][1], zh[k])], G, (0, n, .5))
    for s in (-1, 1):                                                    # the same pillars seen from the front and the back
        for k, n in ((0, 1), (2, -1)):
            a, b = V(s * lo[k][0], lo[k][1] + n * .004, zl[k]), V(s * hi[k][0], hi[k][1] + n * .004, zh[k])
            o = V(s * .0045, 0, 0); g.face([a + o, a - V(s * .06, 0, 0), b - V(s * .05, 0, 0), b + o], P, (0, n, .5))
    R3 = [[(-hi[k][0] - .02, hi[k][1] + d, zh[k]), (-hi[k][0] + .05, hi[k][1] + d * .4, zh[k] + .055), (hi[k][0] - .05, hi[k][1] + d * .4, zh[k] + .055), (hi[k][0] + .02, hi[k][1] + d, zh[k])] for k, d in ((0, .05), (1, 0), (2, -.05))]
    g.loft(R3, lambda i, j: P if 0 <= j < 3 else P, caps="ab")
    # bumpers, grille, lamps, plates, mirrors
    g.plate([(-.80, .34), (.80, .34), (.80, .52), (-.80, .52)], 1.90, 2.15, K, "XZ", back="none"); g.plate([(-.82, .36), (.82, .36), (.82, .54), (-.82, .54)], -2.20, -1.96, K, "XZ", front="none")
    for s in (-1, 1):
        g.face([(s * .40, 2.105, .56), (s * .70, 2.095, .56), (s * .68, 2.095, .67), (s * .40, 2.105, .665)], L, "+Y"); g.face([(s * .44, -2.15, .62), (s * .73, -2.145, .62), (s * .70, -2.145, .76), (s * .44, -2.15, .76)], T, "-Y")
        g.block(*sorted((s * .84, s * 1.0)), .66, .78, .90, 1.02, P, skip="z")
        g.panel((s * .905, .32, .66), .16, .03, K, (s, 0, .1))
    g.panel((0, 2.152, .43), .44, .11, H, "+Y"); g.panel((0, -2.202, .45), .44, .11, H, "-Y"); g.panel((0, 2.106, .61), .72, .07, K, "+Y")
    # wheels in dark arches
    for y in (-1.32, 1.32):
        for s in (-1, 1):
            r = .325
            arch = [V(0, y + .40 * math.cos(a * math.pi / 7), .30 + .40 * math.sin(a * math.pi / 7)) for a in range(8)]
            for p in arch: p.x = s * (side(st, p.y, p.z) + .006)          # the dark arch lies on the bent flank
            m = V(s * (side(st, y, .42) + .006), y, .42)
            for a, b in zip(arch, arch[1:] + arch[:1]):
                for t in (1, -1): d = V(s * .0009 * (t < 0), 0, 0); g.face([m - d, a - d, b - d], K, (s * t, 0, 0))      # both sides
            g.lathe([(r - .02, 0), (r, .16), (r - .04, .20), (r * .66, .195), (r * .60, .16), (0, .17)], 12, [R, R, R, H, H], at=(s * .735, y, r), axis="X" if s > 0 else "-X", caps="a")
            for k in range(5):
                a = TAU * k / 5 + .3; p = V(s * .915, y + .14 * math.cos(a), r + .14 * math.sin(a)); g.panel(p, .045, .11, K, (s, 0, 0), roll=-math.degrees(a) * s + 90)

    return [g.done()]
