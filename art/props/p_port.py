"""Cargo port at sunset: teal and rust against cream, warm light from the low sun."""
from rocks import *

BAKE_ALL = dict(ao_dist=2.5)
BAKE = {"container": dict(ao_dist=2.2), "crane": dict(ao_dist=5), "ship": dict(ao_dist=6), "warehouse": dict(ao_dist=5), "tank": dict(ao_dist=5),
        "forklift": dict(ao_dist=0.8), "pallets": dict(ao_dist=0.5), "bollard": dict(ao_dist=0.5), "buoy": dict(ao_dist=0.8)}


def pal():
    M = lambda n, c, r=0.75, **k: mat("p_" + n, c, k.pop("metal", 0.0), r, **k)
    return dict(
        teal=M("teal", "#2c6e72"), teal2=M("teal2", "#1f4f57"), mint=M("mint", "#6fa79b"), rust=M("rust", "#b5492f"), brick=M("brick", "#84402f"), cream=M("cream", "#efe0bf"), sand=M("sand", "#d8a86f"),
        must=M("must", "#e0a136", 0.6), slate=M("slate", "#435366"), slate2=M("slate2", "#2e3a49"), ink=M("ink", "#22282f"), white=M("white", "#f5ecd9"), red=M("red", "#c94a30", 0.6), steel=M("steel", "#98a1a6", 0.5, metal=0.4),
        wood=M("wood", "#b98753", 0.9), wood2=M("wood2", "#9a6d42", 0.9), rope=M("rope", "#d9c299", 0.95), rub=M("rub", "#26292e", 0.95), glass=M("glass", "#2a4652", 0.2, metal=0.3), streak=M("streak", "#d2b68c", 0.8),
        lit=M("lit", "#ffc873", 0.5, emit=0.9), lit2=M("lit2", "#f7a653", 0.5, emit=0.75), lamp=M("lamp", "#ffe3ae", 0.4, emit=1.0), beacon=M("beacon", "#ff7a30", 0.4, emit=1.0),
        main=mat("p_main", "#ffffff", 0, 0.55, paint=MAIN), main2=mat("p_main2", "#d6d6d6", 0, 0.6, paint=MAIN), main3=mat("p_main3", "#b4b4b4", 0, 0.6, paint=MAIN))


def corrugated(g, m, a, b, z0, z1, x_out, x_in, n, look, m2=None):
    """Trapezoid sheet from a to b (metres along the wall). look 'X'/'-X': wall across X, 'Y'/'-Y': across Y."""
    ax, s = look[-1], -1 if look[0] == "-" else 1
    P = (lambda t, d, z: (s * d, t, z)) if ax == "X" else (lambda t, d, z: (t, s * d, z))
    dirv = (s, 0, 0) if ax == "X" else (0, s, 0)
    p = (b - a) / n
    for i in range(n):
        t = a + i * p
        q = [(t, x_out), (t + .38 * p, x_out), (t + .5 * p, x_in), (t + .88 * p, x_in), (t + p, x_out)]
        for k in range(4):
            (t0, d0), (t1, d1) = q[k], q[k + 1]
            g.face([P(t0, d0, z0), P(t1, d1, z0), P(t1, d1, z1), P(t0, d0, z1)], (m2 or m) if k == 2 else m, dirv)


def container(c):
    g = Geo("container")
    X, Y, Z, p = 1.2, 3.0, 2.6, 0.15
    f, m = c["main2"], c["main"]
    for s in (-1, 1):
        corrugated(g, m, -Y + p, Y - p, 0.15, Z - 0.12, X - 0.02, X - 0.085, 8, "X" if s > 0 else "-X", c["main3"])
        for z0, z1 in ((0, 0.15), (Z - 0.12, Z)):                        # long rails
            g.face([(s * X, -Y, z0), (s * X, Y, z0), (s * X, Y, z1), (s * X, -Y, z1)], f, (s, 0, 0))
        g.face([(s * X, -Y, .15), (s * X, Y, .15), (s * (X - .09), Y, .15), (s * (X - .09), -Y, .15)], f, "+Z")
        g.face([(s * X, -Y, Z - .12), (s * X, Y, Z - .12), (s * (X - .09), Y, Z - .12), (s * (X - .09), -Y, Z - .12)], f, "-Z")
        for t in (-1, 1):                                                # corner posts
            g.face([(s * X, t * Y, .15), (s * X, t * (Y - p), .15), (s * X, t * (Y - p), Z - .12), (s * X, t * Y, Z - .12)], f, (s, 0, 0))
            g.face([(s * X, t * Y, .15), (s * (X - p), t * Y, .15), (s * (X - p), t * Y, Z - .12), (s * X, t * Y, Z - .12)], f, (0, t, 0))
            g.face([(s * X, t * (Y - p), .15), (s * (X - .09), t * (Y - p), .15), (s * (X - .09), t * (Y - p), Z - .12), (s * X, t * (Y - p), Z - .12)], f, (0, -t, 0)); g.face([(s * (X - p), t * Y, .15), (s * (X - p), t * (Y - .09), .15), (s * (X - p), t * (Y - .09), Z - .12), (s * (X - p), t * Y, Z - .12)], f, (-s, 0, 0))
            for z in (0.075, Z - 0.075):                                 # corner castings
                g.panel((s * (X + .012), t * (Y - .09), z), .18, .15, c["slate2"], (s, 0, 0)); g.panel((s * (X - .09), t * (Y + .012), z), .18, .15, c["slate2"], (0, t, 0))
    for t in (-1, 1):
        for z0, z1 in ((0, 0.15), (Z - 0.12, Z)):
            g.face([(-X, t * Y, z0), (X, t * Y, z0), (X, t * Y, z1), (-X, t * Y, z1)], f, (0, t, 0))
        for z, l in ((.15, "+Z"), (Z - .12, "-Z")): g.face([(-X + p, t * Y, z), (X - p, t * Y, z), (X - p, t * (Y - .09), z), (-X + p, t * (Y - .09), z)], f, l)
    corrugated(g, m, -X + p, X - p, 0.15, Z - 0.12, Y - 0.02, Y - 0.085, 3, "-Y", c["main3"])
    # doors: two leaves, four lock rods, handles
    for s in (-1, 1):
        g.face([(s * .015, Y - .05, .15), (s * (X - p), Y - .05, .15), (s * (X - p), Y - .05, Z - .12), (s * .015, Y - .05, Z - .12)], m, "+Y")
        for x in (.27, .74):
            g.block(s * x - .022, s * x + .022, Y - .05, Y - .005, .12, Z - .10, c["steel"], skip="yzZ")
            g.block(*sorted((s * x, s * (x - .24))), Y - .045, Y + .005, .98 + .1 * (x > .5), 1.03 + .1 * (x > .5), c["steel"], skip="yzxX")
    g.panel((0, Y - .06, 1.3), .05, 2.33, c["ink"], "+Y")
    g.panel((.51, Y - .046, 1.85), .26, .34, c["white"], "+Y")
    g.face([(-X, -Y, Z), (X, -Y, Z), (X, Y, Z), (-X, Y, Z)], m, "+Z"); g.face([(-X, -Y, 0), (X, -Y, 0), (X, Y, 0), (-X, Y, 0)], c["slate2"], "-Z")
    return [g.done()]


def crane(c):
    """Ship-to-shore crane: rails along X, the boom reaches over the water at +Y."""
    g = Geo("crane")
    LX, LY, ZT = 7.0, 8.0, 17.4
    R, W = c["red"], c["white"]
    for sx in (-1, 1):
        for sy in (-1, 1):                                               # legs with bogies
            g.beam((sx * LX, sy * LY, 1.34), (sx * LX, sy * LY, ZT + .6), 1.25, 1.05, R, up=(0, 1, 0), w2=1.0, h2=0.95, caps="b")
            g.block(sx * LX - .72, sx * LX + .72, sy * LY - .62, sy * LY + .62, 9.6, 11.4, W, skip="zZ")
            g.block(sx * LX - 2.5, sx * LX + 2.5, sy * LY - .45, sy * LY + .45, .75, 1.35, c["slate"], skip="", b=0.0)
            for k in range(4):
                g.lathe([(.42, -.2), (.42, .2)], 8, c["ink"], at=(sx * LX - 1.95 + k * 1.3, sy * LY, .42), axis="Y", caps="ab")
            for k in range(4): g.panel((sx * LX - 1.9 + k * 1.25 + .3, sy * (LY + .46), 1.05), .55, .58, c["must"], (0, sy, 0))
        g.beam((sx * LX, -LY, 7.2), (sx * LX, LY, 7.2), 1.0, 1.25, R)    # portal beams and bracing
        g.beam((sx * LX, -LY, ZT - .4), (sx * LX, LY, ZT - .4), .9, 1.1, R)
        g.beam((sx * LX, -LY, 16.6), (sx * LX, LY, 7.9), .55, .55, W)
    for sy in (-1, 1):
        g.beam((-LX, sy * LY, 1.95), (LX, sy * LY, 1.95), 1.0, 1.1, R)
        g.beam((-LX, sy * LY, ZT), (LX, sy * LY, ZT), 1.0, 1.4, R)
        for s in (-1, 1): g.beam((s * LX, sy * LY, 12.6), (s * 2.6, sy * LY, ZT - .5), .45, .45, W)
    # boom: twin girders, red and white towards the tip
    GX, z0, z1, y0, y1 = 2.0, 18.1, 19.6, -19.0, 34.0
    cuts = [y0, 9.0, 14.0, 19.0, 24.0, 29.0, y1]
    for s in (-1, 1):
        for i in range(len(cuts) - 1):
            t = 0 if cuts[i] < 9 else (cuts[i] - 9) / 50
            g.block(s * GX - .42, s * GX + .42, cuts[i], cuts[i + 1], z0 + t, z1, R if i % 2 == 0 else W, skip=("" if i in (0, 5) else "y") + "Y" if i != 5 else "y")
        g.beam((s * (GX + .75), y0, z1 + .95), (s * (GX + .75), y1 - 1, z1 + .95), .09, .09, W, caps="ab")
        g.block(*sorted((s * (GX + .42), s * (GX + .85))), y0, y1 - 1, z1 - .12, z1, c["slate"], skip="")
        for k in range(12):
            y = y0 + .3 + k * 4.7; g.beam((s * (GX + .75), y, z1), (s * (GX + .75), y, z1 + .95), .08, .08, W)
    for i in range(12):
        y = y0 + 1.2 + i * 4.6
        g.beam((-GX, y, z0 + .55), (GX, y, z0 + .55), .35, .5, R if i < 6 or i % 2 else W)
    # A-frame with stays
    ap = 30.0
    for s in (-1, 1):
        A = V(s * 1.5, 6.4, ap)
        g.beam((s * 5.4, LY, ZT), A, 1.0, .85, W, w2=.6, h2=.6, up=(0, 1, 0)); g.beam((s * 4.6, -1.5, ZT + .2), A, .55, .55, W, up=(0, 1, 0))
        g.beam(A, (s * GX, -17.6, z1), .26, .26, c["slate"]); g.beam(A, (s * GX, 17.5, z1), .24, .24, c["slate"]); g.beam(A, (s * GX, 31.5, z1), .24, .24, c["slate"])
        g.beam((s * 4.55, 7.55, 21.2), (s * 3.0, 2.2, 23.6), .3, .3, W)
    g.beam((-1.9, 6.4, ap), (1.9, 6.4, ap), .9, .9, R, caps="ab"); g.beam((-3.3, 7.2, 24.2), (3.3, 7.2, 24.2), .5, .5, W)
    g.lathe([(.28, 0), (.24, .32), (0, .42)], 7, c["beacon"], at=(0, 6.4, ap + .45))
    # machinery house at the back, trolley with the cab, a box on the hook
    g.block(-3.3, 3.3, -16.2, -8.0, z1 + .1, z1 + 3.6, c["cream"], skip="", b=0.35)
    g.block(-3.45, 3.45, -16.35, -7.85, z1 + 1.15, z1 + 1.6, c["teal"], skip="", b=0.0)
    for s in (-1, 1):
        for k in range(3): g.panel((s * 3.32, -14.4 + k * 2.3, z1 + 2.35), 1.3, .8, c["lit"] if k != 1 else c["glass"], (s, 0, 0))
    for k in (-1.5, 1.5): g.lathe([(.5, 0), (.5, .5), (0, .62)], 8, c["slate"], at=(k, -12, z1 + 3.6))
    ty = 20.5
    g.block(-2.9, 2.9, ty - 1.9, ty + 1.9, z1 + .05, z1 + .7, c["slate"], skip="", b=0.0)
    g.block(-1.35, 1.35, ty - 5.2, ty - 2.9, 15.2, 17.7, c["cream"], skip="", b=0.3); g.block(-1.42, 1.42, ty - 4.7, ty - 2.86, 15.75, 16.9, c["glass"], skip="", b=0.0)
    for x in (-1.0, 1.0): g.beam((x, ty - 4.0, 17.6), (x, ty - 4.0, 18.3), .3, .3, c["slate"])
    zc = 7.6
    for x in (-2.4, 2.4):
        for y in (-.8, .8): g.beam((x * .7, ty + y, z1), (x, ty + y, zc + 3.05), .07, .07, c["ink"])
    g.block(-3.0, 3.0, ty - 1.0, ty + 1.0, zc + 2.72, zc + 3.05, c["must"], skip="")
    with g.at(move(0, ty, zc, rz=90)):                                   # simple container
        g.block(-1.2, 1.2, -3, 3, 0, 2.6, c["teal"], skip="")
        for s in (-1, 1):
            for k in range(9): g.panel((s * 1.206, -2.6 + k * .65, 1.3), .30, 2.2, c["teal2"], (s, 0, 0))
        for k in range(4): g.panel((-.84 + k * .56, 3.006, 1.3), .10, 2.4, c["steel"], "+Y")
    # zigzag stairs on the land side, lamps under the boom
    P = [(LX + .95, -LY + 2.6 * (i % 2), 1.4 + i * 2.65) for i in range(7)]
    for a, b in zip(P, P[1:]): g.beam(a, b, .8, .16, c["slate"])
    for i, p in enumerate(P[1:]): g.block(p[0] - .45, p[0] + .45, p[1] - .4, p[1] + .4, p[2] - .06, p[2] + .06, c["slate"], skip="")
    for y in (-6, 2, 13, 27):
        for s in (-1, 1): g.panel((s * GX, y, z0 - .03 + (0 if y < 9 else (y - 9) / 50)), .5, 1.1, c["lamp"], "-Z")
    return [g.done()]


def ship(c):
    """Seen from afar. z = 0 is the waterline, the bow looks at +Y."""
    g = Geo("ship", 24)
    q = rng(17)
    # y, half width at the water / knuckle / rail, deck height, how far the rail leans forward
    st = [(-39.0, 3.6, 5.3, 6.1, 6.6, -1.2), (-34, 5.4, 6.4, 6.6, 6.3, -.4), (-22, 6.5, 6.7, 6.7, 5.4, 0), (8, 6.5, 6.7, 6.7, 5.4, 0), (20, 5.6, 6.3, 6.7, 5.7, .3), (28, 3.6, 4.8, 6.2, 6.7, .9), (34, 1.5, 2.6, 4.6, 7.7, 1.8), (37.4, .12, .5, 2.0, 8.5, 3.2)]
    rings = []
    for y, a, b, d, z, l in st:
        half = [(a, y, 0), (a + (b - a) * .4, y + l * .15, 1.05), (b, y + l * .6, z - 1.3), (d, y + l, z)]
        rings.append(half + [(-p[0], p[1], p[2]) for p in reversed(half)])
    ms = [c["rust"], c["teal2"], c["cream"], c["slate"], c["cream"], c["teal2"], c["rust"], None]
    g.loft(rings, lambda i, j: (c["teal2"] if i else None) if j < 0 else ms[j], caps="ab")
    r = rings[0]
    g.face([r[1], r[2], r[3], r[4], r[5], r[6]], c["teal2"], "-Y"); g.face([r[0], r[1], r[6], r[7]], c["rust"], "-Y")
    b = Geo("above", 0)
    B = b.block
    # bow: bulwark, forecastle, windlass, mast
    B(-3.4, 3.4, 26.2, 30.0, 6.2, 8.0, c["cream"], b=.3); b.beam((0, 32.5, 7), (0, 32.5, 13.4), .5, .5, c["cream"], w2=.25, h2=.25, caps="b"); b.panel((0, 32.8, 12.6), .8, .5, c["lamp"], "+Y")
    B(-1.3, 1.3, 33.2, 34.4, 7.4, 8.6, c["slate"], b=.2)
    # deckhouse at the stern
    z = 5.9
    for i, (w, y0, y1, h) in enumerate(((5.9, -35.2, -25.6, 3.1), (5.4, -34.2, -26.0, 2.7), (5.0, -33.4, -26.4, 2.7), (4.5, -32.6, -26.8, 2.6))):
        B(-w, w, y0, y1, z, z + h, c["cream"], skip="z"); B(-w - .35, w + .35, y0 - .35, y1 + .35, z + h - .22, z + h, c["white"], skip="")
        for s in (-1, 1):
            k = 4 if i < 2 else 3
            for j in range(k):
                y = y0 + (y1 - y0) * (j + .5) / k
                b.panel((s * (w + .03), y, z + h * .52), 1.05, .95, c["lit"] if q.random() < .7 else c["glass"], (s, 0, 0))
        for j in range(5): b.panel((-w + 2 * w * (j + .5) / 5, y1 + .03, z + h * .52), 1.15, .95, c["lit"] if q.random() < .75 else c["glass"], "+Y")
        z += h
    B(-6.9, 6.9, -31.6, -27.0, z, z + 2.3, c["cream"], skip=""); B(-7.0, 7.0, -31.7, -26.9, z + .85, z + 1.75, c["glass"], skip="zZ"); B(-7.2, 7.2, -31.9, -26.6, z + 2.3, z + 2.55, c["rust"], skip="")
    for x in (-4.6, -1.5, 1.5, 4.6): b.panel((x, -26.86, z + 1.3), 2.2, .62, c["lit2"], "+Y")
    b.beam((0, -29.4, z + 2.5), (0, -29.4, z + 7.6), .5, .5, c["cream"], w2=.2, h2=.2, caps="b"); b.beam((-1.7, -29.4, z + 5.4), (1.7, -29.4, z + 5.4), .22, .22, c["cream"], caps="ab"); B(-1.5, 1.5, -29.6, -29.0, z + 6.3, z + 6.6, c["slate"], skip="")
    B(-1.7, 1.7, -38.0, -35.5, 6.2, 17.8, c["rust"], b=.4); B(-1.78, 1.78, -38.08, -35.42, 13.6, 15.4, c["cream"], skip="zZ"); B(-1.3, 1.3, -37.6, -35.9, 17.8, 18.5, c["ink"])
    for s in (-1, 1):                                                    # lifeboats
        b.lathe([(0, -1.9), (.75, -1.2), (.85, 0), (.75, 1.2), (0, 1.9)], 6, c["red"], at=(s * 6.3, -30.4, 10.4), axis="Y"); b.beam((s * 5.4, -30.4, 11.9), (s * 6.5, -30.4, 11.9), .25, .25, c["cream"], caps="ab")
    # cargo: a dark core and one coloured panel for every container side that can be seen
    cols, lay = 5, [(4, 4, 5, 5, 4), (5, 5, 5, 4, 4), (3, 5, 5, 5, 5), (5, 4, 4, 5, 5), (4, 4, 5, 5, 3), (2, 4, 4, 4, 3), (2, 3, 3, 3, 2)]
    ch = ["teal", "rust", "cream", "must", "slate", "brick", "mint", "rust", "teal"]
    bw, bh, bl, zb = 2.5, 2.6, 6.1, 6.1
    tint_ = {}
    for i, row in enumerate(lay):
        y0 = -23.6 + i * 6.75; y1 = y0 + bl
        for j, n in enumerate(row):
            x0 = (j - cols / 2) * bw; x1 = x0 + bw
            B(x0 + .05, x1 - .05, y0 + .05, y1 - .05, 5.2, zb + n * bh - .05, c["ink"], skip="z")
            for k in range(n):
                zz = zb + k * bh; m = c[q.choice(ch)]
                if j == 0 or row[j - 1] <= k: b.face([(x0, y0 + .1, zz + .1), (x0, y1 - .1, zz + .1), (x0, y1 - .1, zz + bh - .1), (x0, y0 + .1, zz + bh - .1)], m, "-X")
                if j == cols - 1 or row[j + 1] <= k: b.face([(x1, y0 + .1, zz + .1), (x1, y1 - .1, zz + .1), (x1, y1 - .1, zz + bh - .1), (x1, y0 + .1, zz + bh - .1)], m, "+X")
                if i == len(lay) - 1 or lay[i + 1][j] <= k: b.face([(x0 + .1, y1, zz + .1), (x1 - .1, y1, zz + .1), (x1 - .1, y1, zz + bh - .1), (x0 + .1, y1, zz + bh - .1)], m, "+Y")
                if i == 0 or lay[i - 1][j] <= k: b.face([(x0 + .1, y0, zz + .1), (x1 - .1, y0, zz + .1), (x1 - .1, y0, zz + bh - .1), (x0 + .1, y0, zz + bh - .1)], m, "-Y")
                if k == n - 1: b.face([(x0 + .1, y0 + .1, zz + bh), (x1 - .1, y0 + .1, zz + bh), (x1 - .1, y1 - .1, zz + bh), (x0 + .1, y1 - .1, zz + bh)], m, "+Z")
    for s in (-1, 1): b.beam((s * 6.5, -22, 6.2), (s * 6.5, 25, 6.4), .12, .12, c["white"], caps="ab")
    return [g.done(), b.done()]


def warehouse(c):
    g = Geo("warehouse")
    X, Y, E, R = 10.0, 6.0, 5.9, 8.0
    ov = .55
    xs = [-X, -5, 0, 5, X]
    for s in (-1, 1):                                                    # long walls in three rows
        for a, b in zip(xs, xs[1:]):
            for z0, z1, m in ((0, 1.1, "brick"), (1.1, 3.4, "cream"), (3.4, E, "cream")):
                g.face([(a, s * Y, z0), (b, s * Y, z0), (b, s * Y, z1), (a, s * Y, z1)], c[m], (0, s, 0))
        for z0, z1, m in ((0, 1.1, "brick"), (1.1, 3.4, "cream"), (3.4, E, "cream")):
            for a, b in ((-Y, 0), (0, Y)): g.face([(s * X, a, z0), (s * X, b, z0), (s * X, b, z1), (s * X, a, z1)], c[m], (s, 0, 0))
        for y in (-Y, Y): g.face([(s * X, y, E), (s * X, 0, E), (s * X, 0, R - .12)], c["teal"], (s, 0, 0))
        g.lathe([(.85, 0), (.62, .05)], 12, c["cream"], at=(s * (X + .02), 0, 6.75), axis="X" if s > 0 else "-X"); g.lathe([(.62, .05), (0, .02)], 12, c["glass"], at=(s * (X + .02), 0, 6.75), axis="X" if s > 0 else "-X")
        for k in range(9):                                               # wall ribs, the front skips the gates
            x = -X + .06 + k * (2 * X - .12) / 8
            if s < 0 or k in (0, 4, 8): g.block(x - .10, x + .10, *sorted((s * Y, s * (Y + .10))), 1.1, E, c["sand"], skip="zZ" + ("y" if s > 0 else "Y"))
        for k in range(5):
            y = -Y + .1 + k * (2 * Y - .2) / 4
            g.block(*sorted((s * X, s * (X + .10))), y - .1, y + .1, 1.1, E, c["sand"], skip="zZ" + ("x" if s > 0 else "X"))
    # roof: two slabs with standing seams, skylights, vents
    ta = lambda y: R + .16 - (R - E) * abs(y) / Y
    for s in (-1, 1):
        a, b = 0, s * (Y + ov)
        g.face([(-X - ov, a, ta(a)), (X + ov, a, ta(a)), (X + ov, b, ta(b)), (-X - ov, b, ta(b))], c["rust"], "+Z")
        g.face([(-X - ov, a, ta(a) - .22), (X + ov, a, ta(a) - .22), (X + ov, b, ta(b) - .22), (-X - ov, b, ta(b) - .22)], c["brick"], "-Z")
        g.face([(-X - ov, b, ta(b) - .22), (X + ov, b, ta(b) - .22), (X + ov, b, ta(b)), (-X - ov, b, ta(b))], c["white"], (0, s, 0))
        for e in (-1, 1): g.face([(e * (X + ov), a, ta(a) - .22), (e * (X + ov), b, ta(b) - .22), (e * (X + ov), b, ta(b)), (e * (X + ov), a, ta(a))], c["white"], (e, 0, 0))
        for k in range(11):
            x = -X - ov + .12 + k * (2 * (X + ov) - .24) / 10
            g.beam((x, a, ta(a) + .03), (x, b, ta(b) + .03), .12, .10, c["brick"], caps="b")
        for x in (-6.3, 0, 6.3):
            P = lambda xx, yy: (xx, s * yy, ta(yy) + .09)
            g.face([P(x - .95, 1.7), P(x + .95, 1.7), P(x + .95, 4.2), P(x - .95, 4.2)], c["glass"], "+Z")
            for w, z in ((.95, 0), ):
                for u0, u1, v0, v1 in ((-1.05, -.95, 1.6, 4.3), (.95, 1.05, 1.6, 4.3), (-.95, .95, 1.6, 1.7), (-.95, .95, 4.2, 4.3), (-.95, .95, 2.9, 3.0)):
                    g.face([P(x + u0, v0), P(x + u1, v0), P(x + u1, v1), P(x + u0, v1)], c["cream"], "+Z")
    g.block(-X - ov, X + ov, -.28, .28, R + .10, R + .26, c["brick"])
    for x in (-5, 5): g.lathe([(.32, 0), (.32, .3), (.52, .38), (.46, .72), (0, .85)], 9, [c["steel"], c["steel"], c["cream"], c["cream"]], at=(x, 0, R + .2))
    # front: two gates, the right one stands open and warm light falls out
    y = Y
    g.block(-9.2, 9.2, y, y + .22, 4.72, 4.98, c["slate2"], skip="y")
    def door(x, w, dy):
        g.block(x - w / 2, x + w / 2, y + dy, y + dy + .12, .06, 4.72, c["teal"], skip="yz")
        t = y + dy + .13
        for a, b in (((x - w / 2 + .14, .2), (x - w / 2 + .14, 4.6)), ((x + w / 2 - .14, .2), (x + w / 2 - .14, 4.6))): g.panel((a[0], t, 2.4), .28, 4.5, c["mint"], "+Y")
        for z in (.2, 2.4, 4.55): g.panel((x, t + .004, z), w - .56, .28, c["mint"], "+Y")
        for z in (.34, 2.54):
            L = math.hypot(w - .56, 1.9); a = math.degrees(math.atan2(1.9, w - .56))
            g.panel((x, t, z + .95), L - .1, .24, c["mint"], "+Y", roll=a if z < 1 else -a)
    g.panel((-5.0, y + .01, 2.36), 4.6, 4.7, c["ink"], "+Y"); door(-6.15, 2.3, .06); door(-3.85, 2.3, .06)
    g.panel((5.0, y + .01, 2.36), 4.4, 4.7, c["lit2"], "+Y"); g.panel((5.0, y + .02, 3.5), 4.2, 2.2, c["lit"], "+Y"); door(8.1, 2.3, .06); door(1.9, 2.3, .06)
    for x, w, h in ((3.6, 1.1, 1.3), (4.6, .9, .8), (6.2, 1.3, 1.9)): g.panel((x, y + .03, h / 2), w, h, c["brick"], "+Y")   # cargo silhouettes inside
    for x in (-5.0, 5.0):                                                # lamps over the gates
        g.beam((x, y, 5.45), (x, y + .75, 5.55), .08, .08, c["ink"]); g.lathe([(.36, 0), (.12, .26), (0, .28)], 8, c["ink"], at=(x, y + .8, 5.28)); g.lathe([(.30, 0), (.18, -.12), (0, -.16)][::-1], 8, c["lamp"], at=(x, y + .8, 5.33))
    # sides and back: windows, a door, gutters, bumpers
    for s in (-1, 1):
        for yy in (-3.4, 3.4):
            g.panel((s * (X + .03), yy, 3.9), 2.1, 1.25, c["white"], (s, 0, 0))
            for a in (-.5, .5): g.panel((s * (X + .05), yy + a, 3.9), .88, 1.02, c["lit"] if a * s * yy > 0 else c["glass"], (s, 0, 0))
        g.rod((s * (X + .16), Y + .2, 0), (s * (X + .16), Y + .2, E - .2), .09, c["steel"], 5, caps="b")
    for x in (-7.5, -2.5, 2.5, 7.5):
        g.panel((x, -Y - .03, 4.3), 2.2, 1.0, c["white"], "-Y"); g.panel((x - .53, -Y - .05, 4.3), .92, .78, c["lit"] if x < 0 else c["glass"], "-Y"); g.panel((x + .53, -Y - .05, 4.3), .92, .78, c["glass"], "-Y")
    for k in range(6):
        g.panel((-9.6 + (0 if k < 3 else 9.35), y + .115, .2 + (k % 3) * .36), .2, .18, c["must"], "+Y")
    return [g.done()]


def tank(c):
    g = Geo("tank", 32)
    n, R, H = 20, 5.0, 8.3
    g.lathe([(R + .30, 0), (R + .30, .28), (R, .28), (R, 5.4), (R, 6.5), (R, H), (R + .16, H), (R + .16, H + .16), (R - .1, H + .2), (2.4, H + .95), (0, H + 1.25)], n,
            [c["slate"], c["slate"], c["cream"], c["teal"], c["cream"], c["white"], c["white"], c["cream"], c["cream"], c["cream"]])
    q = rng(9)
    f = Geo("details", 0)
    pol = lambda a, r, z: (r * math.cos(a), r * math.sin(a), z)
    for i in range(9):                                                   # weather streaks below the rim, on flat facets
        k = q.randrange(n); a0, a1 = TAU * k / n, TAU * (k + 1) / n
        t0 = q.uniform(.15, .5); t1 = t0 + q.uniform(.18, .32)
        P = lambda t, z: tuple(V(*pol(a0, R + .012, z)).lerp(V(*pol(a1, R + .012, z)), t))
        z1 = q.choice([H - .02, 5.38]); z0 = z1 - q.uniform(.9, 2.3)
        f.face([P(t0 + .06, z0), P(t1 - .05, z0 + .2), P(t1, z1), P(t0, z1)], c["streak"], (math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0))
    # winding stairs with a rail
    m = 16; a0, span = math.radians(35), math.radians(150)
    prev = None
    for i in range(m):
        a = a0 + span * i / m; b = a + span / m; z = .10 + (H - .35) * (i + 1) / m
        w = [pol(a, R + .02, z), pol(b, R + .02, z), pol(b, R + .95, z), pol(a, R + .95, z)]; z_ = z - (H - .35) / m; d_ = (math.cos((a + b) / 2), math.sin((a + b) / 2), 0)
        f.face(w, c["slate"], "+Z"); f.face([pol(a, R + .02, z), pol(a, R + .95, z), pol(a, R + .95, z_), pol(a, R + .02, z_)], c["slate2"], (math.sin(a), -math.cos(a), 0))
        f.face([pol(a, R + .95, z), pol(b, R + .95, z), pol(b, R + .95, z - .16), pol(a, R + .95, z_ - .16)], c["slate"], d_); f.face([pol(a, R + .02, z_ - .16), pol(b, R + .02, z - .16), pol(b, R + .95, z - .16), pol(a, R + .95, z_ - .16)], c["slate2"], "-Z")
        p = V(*pol(a, R + .93, z + 1.0))
        if i % 2 == 0: f.beam(pol(a, R + .93, z), p, .07, .07, c["must"])
        if prev: f.beam(prev, p, .07, .07, c["must"])
        prev = p
    for i in range(n):                                                   # rail on the roof edge
        a, b = TAU * i / n, TAU * (i + 1) / n
        f.beam(pol(a, R, H + 1.1), pol(b, R, H + 1.1), .07, .07, c["must"])
        if i % 2 == 0: f.beam(pol(a, R, H + .1), pol(a, R, H + 1.1), .07, .07, c["must"])
    # pipes, valve wheel, hatch
    for x, z in ((-1.1, .75), (.1, .75)):
        pipe(f, [(x, R - .1, z), (x, R + 1.2, z), (x, R + 1.55, z - .12), (x, R + 1.65, z - .45), (x, R + 1.65, 0)], [.24] * 5, 7, c["rust"], tip=False); f.lathe([(.36, 0), (.36, .14)], 8, c["steel"], at=(x, R + .75, z), axis="Y", caps="ab")
    f.lathe([(.30, 0), (.38, .05), (0, .07)], 8, c["red"], at=(-1.1, R + 1.0, 1.25)); f.beam((-1.1, R + 1.0, .95), (-1.1, R + 1.0, 1.3), .08, .08, c["steel"])
    f.lathe([(.5, 0), (.5, .45), (0, .55)], 8, c["slate"], at=(1.2, -1.0, H + .95))
    return [g.done(), f.done()]


def forklift(c):
    g = Geo("forklift", 30)
    Yl, K, S = c["must"], c["ink"], c["slate"]
    # chassis, counterweight, bonnet, seat
    g.plate([(-1.02, .30), (.62, .30), (.72, .42), (.72, .66), (.30, .66), (.12, .56), (-.18, .56), (-.18, .98), (-1.0, .98), (-1.12, .86), (-1.12, .42)], -.50, .50, Yl, "YZ")
    g.plate([(-1.22, .36), (-.86, .30), (-.86, 1.06), (-1.12, 1.06), (-1.26, .86)], -.53, .53, S, "YZ")
    for z in (.55, .72): g.panel((0, -1.262, z), .7, .06, K, (0, -1, 0))
    g.block(-.25, .25, -.62, -.10, .98, 1.10, K, b=.04); g.block(-.24, .24, -.70, -.56, 1.05, 1.52, K, b=.04)
    g.beam((0, .44, .60), (0, .24, 1.12), .06, .06, K); g.lathe([(.17, 0), (.17, .03), (0, .03)], 9, K, at=(0, .22, 1.13))
    # overhead guard
    for s in (-1, 1):
        g.beam((s * .46, -.92, 1.0), (s * .46, -.72, 2.05), .07, .07, K); g.beam((s * .46, .62, .62), (s * .46, .40, 2.05), .07, .07, K); g.beam((s * .46, -.80, 2.06), (s * .46, .46, 2.06), .08, .07, K, caps="ab")
    for i in range(6): g.beam((-.46, -.74 + i * .225, 2.07), (.46, -.74 + i * .225, 2.07), .07, .05, K)
    g.lathe([(.065, 0), (.06, .10), (0, .13)], 7, c["beacon"], at=(.30, -.76, 2.10))
    # mast, carriage, forks
    for s in (-1, 1):
        g.beam((s * .34, .80, .10), (s * .34, .80, 2.18), .09, .13, S, caps="b", up=(0, 1, 0)); g.beam((s * .235, .84, .2), (s * .235, .84, 2.0), .06, .08, c["steel"], up=(0, 1, 0), caps="b")
        g.block(s * .24 - .06, s * .24 + .06, .92, .97, .10, .74, c["steel"], skip="z"); g.beam((s * .24, .94, .12), (s * .24, 2.02, .09), .12, .05, c["steel"], caps="b", h2=.02)
        g.rod((s * .12, .80, .2), (s * .12, .80, 1.75), .035, c["steel"], 5, caps="b")
    for z in (.42, .68): g.block(-.42, .42, .87, .93, z - .05, z + .05, K, skip="")
    g.beam((-.38, .80, 2.12), (.38, .80, 2.12), .08, .10, S); g.beam((-.38, .80, 1.1), (.38, .80, 1.1), .06, .08, S)
    for s in (-1, 1):                                                    # wheels and lamps
        for y, r, w in ((.46, .33, .23), (-.80, .26, .19)):
            g.lathe([(r - .04, 0), (r, .03), (r, w - .03), (r - .05, w), (r * .58, w - .01), (r * .5, w - .05), (0, w - .05)], 11, [c["rub"], c["rub"], c["rub"], c["rub"], Yl, Yl], at=(s * (.57 - w * .55), y, r), axis="X" if s > 0 else "-X", caps="a")
        g.block(s * .40 - .07, s * .40 + .07, .58, .66, 1.52, 1.66, K, skip=""); g.panel((s * .40, .664, 1.59), .10, .10, c["lamp"], "+Y")
        g.panel((s * .506, -.55, .80), .62, .08, K, (s, 0, 0))
    return [g.done()]


def pallets(c):
    g = Geo("pallets")
    q = rng(6)
    def pallet(top, under=False):
        for x in (-.55, 0, .55): g.block(x - .045, x + .045, -.48, .48, .022, .122, c["wood2"], skip="" if under else "zZ")

        for a, b in ((-.50, -.38), (.38, .50)): g.block(-.60, .60, a, b, 0, .022, c["wood"], skip="" if under else "z")
        if top:
            if not under: g.panel((0, 0, .1195), 1.18, .98, c["wood2"], "-Z"); g.panel((0, 0, .1210), 1.18, .98, c["wood2"], "+Z")      # seen through the gaps
            for i in range(5): g.block(-.60 - (i == 3) * .03, .60 + (i == 1) * .04, -.50 + i * .206, -.50 + i * .206 + .176, .122, .147, c["wood"] if i % 2 == 0 else c["wood2"], skip="" if under else "z")
        else:
            g.block(-.60, .60, -.50, .50, .122, .147, c["wood"], skip="")
    for k in range(4):
        with g.at(move(q.uniform(-.05, .05), q.uniform(-.05, .05), k * .147, q.uniform(-7, 7))): pallet(k == 3)
    with g.at(move(1.02, .05, .02, rz=4) @ move(0, 0, 0, ry=-112) @ move(.60, 0, 0, s=(1, 1, -1))):      # one leans against the pile
        pallet(True, True)
    return [g.done()]


def bollard(c):
    g = Geo("bollard", 40)
    g.lathe([(.44, 0), (.44, .07), (.38, .10), (.23, .17), (.19, .30), (.20, .52), (.24, .60), (0, .64)], 10, [c["slate2"]] * 5 + [c["must"]] * 2)
    g.lathe([(0, -.45), (.12, -.42), (.165, -.32), (.145, 0), (.165, .32), (.12, .42), (0, .45)], 8, c["must"], at=(0, 0, .66), axis="X")
    for k in range(2):                                                   # two turns of rope and a loose end
        g.lathe([(.195, .28 + k * .085), (.265, .322 + k * .085), (.195, .365 + k * .085)], 9, c["rope"], phase=k * .5)
    pipe(g, [(.17, .16, .33), (.13, .42, .24), (.04, .66, .08), (-.10, .92, .04), (-.22, 1.18, .04), (-.12, 1.42, .04)], [.042] * 6, 5, c["rope"], base=True)

    for i in range(6):
        a = TAU * (i + .5) / 6; g.lathe([(.04, 0), (0, .035)], 4, c["steel"], at=(.385 * math.cos(a), .385 * math.sin(a), .085))
    return [g.done()]


def buoy(c):
    """z = 0 is the water line."""
    g = Geo("buoy", 34)
    with g.at(move(0, 0, 0, rx=4, ry=-5)):
        g.lathe([(1.02, -.35), (1.22, -.05), (1.22, .28), (1.02, .50), (.42, .62), (0, .62)], 12, [c["teal2"], c["red"], c["red"], c["red"], c["slate"]])
        for i in range(4):
            a = TAU * (i + .5) / 4; b = TAU * (i + 1.5) / 4
            p = lambda t, k, z: (k * math.cos(t), k * math.sin(t), z)
            g.beam(p(a, .72, .55), p(a, .26, 2.75), .11, .11, c["red"]); g.beam(p(a, .55, 1.35), p(b, .55, 1.35), .07, .07, c["white"]); g.beam(p(a, .56, 1.35), p(b, .36, 2.3), .06, .06, c["red"])
        g.lathe([(0, 1.64), (.60, 1.62), (.44, 2.36), (0, 2.34)], 8, [c["ink"], c["white"], c["ink"]], phase=.5)
        g.lathe([(0, 2.72), (.50, 2.72), (.50, 2.84), (.18, 2.86)], 8, [c["ink"], c["red"], c["red"]], phase=.5)
        g.lathe([(.16, 2.84), (.18, 3.14), (.12, 3.22), (0, 3.26)], 8, [c["beacon"], c["ink"], c["ink"]])
    return [g.done()]


def build():
    c = pal()
    return {"container": container(c), "crane": crane(c), "ship": ship(c), "warehouse": warehouse(c), "tank": tank(c), "forklift": forklift(c), "pallets": pallets(c), "bollard": bollard(c), "buoy": buoy(c)}


BOXES = ["#2c6e72", "#b5492f", "#efe0bf", "#e0a136", "#435366", "#84402f", "#6fa79b", "#c96f3c"]


def scene(pv):
    s = pv.Stage("port").load("common", "port")
    s.road()
    q = rng(2)
    s.slab(33, 900, -200, 1500, "#2e6c74", 0.02, 0.15)                   # the harbour
    s.slab(31.6, 33, -200, 1500, "#c9b38f", 0.06)
    for i in range(46):
        for d in (-11.55, 11.55): s.put("barrier", d, 1 + i * 3.0)
    for i in range(9):                                                   # container walls
        for j in range(2):
            h = q.choice([2, 3, 3, 4]) if j else q.choice([1, 2, 3])
            for k in range(h): s.put("container", -15.2 - j * 2.7 + q.uniform(-.1, .1), 13 + i * 6.5, rz=q.choice([0, 180]) + q.uniform(-1, 1), z=k * 2.6, c=q.choice(BOXES))
    for i in range(4):
        for k in range(q.choice([1, 2, 2])): s.put("container", 16 + q.uniform(-.1, .1), 34 + i * 6.8, rz=q.choice([0, 180]), z=k * 2.6, c=q.choice(BOXES))
    s.put("crane", 24, 96, rz=-90); s.put("crane", 24, 150, rz=-90); s.put("ship", 58, 120, z=-.4)
    s.put("warehouse", -33, 96, rz=-78); s.put("tank", -30, 128); s.put("tank", -27, 142); s.put("tank", 20, 200)
    s.put("forklift", 14.6, 24, rz=140); s.put("pallets", 14.3, 17.5, rz=25); s.put("pallets", 15.9, 19.2, rz=-15)
    for i in range(7): s.put("bollard", 31, 14 + i * 12)
    s.put("buoy", 42, 52, z=0); s.put("lamp", -12.7, 22); s.put("lamp", -12.7, 58); s.put("lamp", 12.7, 40, rz=180); s.put("lamp", 12.7, 76, rz=180)
    s.shot(OUT + "scene_port.png")
