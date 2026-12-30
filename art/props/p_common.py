"""Things that stand on every track: barriers, boards, the start gantry, the crowd."""
from kit import *

LAMPS = [(x * 1.05, -0.80, 5.42) for x in (-2, -1, 0, 1, 2)]      # where lamp_lens goes on the gantry
POINTS = {"gantry": {"lamps": LAMPS}, "lamp": {"light": [(1.95, 0, 7.72)]}}
BAKE_ALL = dict(ao_dist=0.9)
BAKE = {"gantry": dict(ao_dist=2.0), "lamp_lens": dict(ground=False, ao_min=1.0), "stand": dict(ao_dist=1.3), "lamp": dict(ao_dist=1.2),
        "ramp": dict(ao_dist=1.0), "billboard": dict(ao_dist=1.6), "drone": dict(ao_dist=0.25), "cone": dict(ao_dist=0.4), "tyres": dict(ao_dist=0.5)}


def pal():
    M = lambda n, c, r=0.75, **k: mat("c_" + n, c, k.pop("metal", 0.0), r, **k)
    return dict(
        conc=M("conc", "#c3beb1", 0.92), conc2=M("conc2", "#99958b", 0.95), red=M("red", "#cf3b2a", 0.55), white=M("white", "#f3eee2", 0.6),
        ink=M("ink", "#20242c", 0.6), yellow=M("yellow", "#f4b41a", 0.5), steel=M("steel", "#98a2ae", 0.45, metal=0.5), steel2=M("steel2", "#48515e", 0.55, metal=0.3),
        rubber=M("rubber", "#2b2d33", 0.9), orange=M("orange", "#ee6a24", 0.55), wood=M("wood", "#a98256", 0.85),
        teal=M("teal", "#2b8d8b"), navy=M("navy", "#2f4f80"), pink=M("pink", "#e07a80"), must=M("must", "#dba53c"), skin=M("skin", "#e2b48c"), skin2=M("skin2", "#9a6646"),
        lamp=M("lamp", "#ffe0a8", 0.4, emit=1.0), glowy=M("glowy", "#ffb81f", 0.45, emit=0.35), lens=M("lens", "#ffffff", 0.3, emit=1.0),
        led=M("led", "#ff5a3c", 0.4, emit=1.0), main=mat("c_main", "#ffffff", 0, 0.45, paint=MAIN), main2=mat("c_main2", "#d2d2d2", 0, 0.5, paint=MAIN))


def barrier(c):
    g = Geo("barrier")
    half = [(0.30, 0), (0.30, 0.09), (0.185, 0.31), (0.150, 0.53), (0.105, 0.86), (0.065, 0.90)]
    prof = half + [(-x, z) for x, z in reversed(half)]
    n = len(prof)
    def ringy(y, k):
        return [(x - math.copysign(k, x), y, z - (k if z > 0.5 else 0)) for x, z in prof]
    ys = [(-1.5, 0.035), (-1.455, 0), (0, 0), (1.455, 0), (1.5, 0.035)]
    def pick(i, j):
        if j == n - 1: return None                                       # underside
        if j < 0: return c["conc2"]
        z = max(prof[j][1], prof[(j + 1) % n][1])
        if z > 0.54: return c["red"] if i < 2 else c["white"]
        return c["conc2"] if z < 0.1 else c["conc"]
    g.loft([ringy(y, k) for y, k in ys], pick)
    for s in (-1, 1):                                                    # fork pockets
        for y in (-0.62, 0.62):
            nx = Vector((s * 0.22, 0, 0.115)).normalized()
            g.panel((s * 0.262, y, 0.172), 0.42, 0.10, c["ink"], (s * 0.886, 0, 0.463))
    return [g.done()]


def tyres(c):
    g = Geo("tyres", 48)
    q = rng(5); n, h = 12, 0.252
    for k in range(4):
        r = 0.43
        x, y = q.uniform(-0.022, 0.022), q.uniform(-0.022, 0.022)
        z = k * h
        col = c["red"] if k % 2 == 0 else c["white"]
        prof = [(r - 0.085, z - (0.03 if k else 0)), (r, z + 0.045), (r, z + h - 0.045), (r - 0.085, z + h)]
        ms = [c["rubber"], col, c["rubber"]]
        if k == 3:                                                       # only the top one shows its hole
            prof += [(0.235, z + h - 0.012), (0.215, z + h - 0.12), (0, z + h - 0.13)]
            ms += [c["rubber"], c["ink"], c["ink"]]
        g.lathe(prof, n, ms, at=(x, y, 0), phase=k * 0.37)
    return [g.done()]


def cone(c):
    g = Geo("cone", 50)
    g.block(-0.23, 0.23, -0.23, 0.23, 0, 0.055, c["rubber"], b=0.03)
    z = [0.05, 0.10, 0.27, 0.40, 0.52, 0.62, 0.72]
    r = lambda t: 0.165 - 0.128 * (t - 0.05) / 0.67
    g.lathe([(0.185, 0.05)] + [(r(t), t) for t in z[1:]] + [(0.022, 0.735)], 12, [c["orange"], c["orange"], c["white"], c["orange"], c["white"], c["orange"], c["ink"]], caps="b")
    return [g.done()]


def chevron(c, s):
    g = Geo("chev", 0)
    b = rounded(-1.3, 1.3, 0.95, 2.25, 0.13, 2)
    g.plate(b, -0.035, 0.035, c["steel2"], "XZ", front="none", back=c["yellow"])
    g.face([(x, 0.035, z) for x, z in b], c["steel"], "+Y")
    o1, o2 = inset(b, 0.045), inset(b, 0.085)                            # thin line along the edge
    for i in range(len(b)):
        j = (i + 1) % len(b)
        g.face([(o1[i][0], -0.039, o1[i][1]), (o1[j][0], -0.039, o1[j][1]), (o2[j][0], -0.039, o2[j][1]), (o2[i][0], -0.039, o2[i][1])], c["ink"], "-Y")
    w, d, z0, z1 = 0.36, 0.40, 1.10, 2.10
    for k in (-1, 0, 1):
        x = k * 0.76 - (w + d) / 2
        p = [(x, z1), (x + w, z1), (x + w + d, (z0 + z1) / 2), (x + w, z0), (x, z0), (x + d, (z0 + z1) / 2)]
        p = [(s * a, z) for a, z in p]
        for q in ([p[0], p[1], p[2], p[5]], [p[5], p[2], p[3], p[4]]):
            g.face([(a, -0.041, z) for a, z in q], c["ink"], "-Y")
    for x in (-0.92, 0.92):
        g.block(x - 0.05, x + 0.05, 0.035, 0.135, 0, 2.12, c["steel2"], skip="z")
        g.beam((x, 0.13, 1.35), (x, 0.80, 0.03), 0.07, 0.07, c["steel2"])
        g.block(x - 0.16, x + 0.16, -0.05, 0.95, 0, 0.09, c["conc"], b=0.03)
    for z in (1.25, 1.95):
        g.block(-1.18, 1.18, 0.035, 0.075, z - 0.04, z + 0.04, c["steel2"], skip="y")
    return [g.done()]


def truss(g, a, b, w, h, m, bays, r=0.10, diag=None, sides="udfb", m2=None):
    """Four chords from a to b (along X or Z) with zigzag webs."""
    a, b = Vector(a), Vector(b); d = b - a
    U, W = (Vector((0, 0, 1)), Vector((0, 1, 0))) if abs(d.x) > abs(d.z) else (Vector((1, 0, 0)), Vector((0, 1, 0)))
    P = lambda t, u, v: a + d * t + U * u * h / 2 + W * v * w / 2
    for u in (-1, 1):
        for v in (-1, 1):
            g.beam(P(0, u, v), P(1, u, v), r, r, m)
    pairs = {"u": ((1, -1), (1, 1)), "d": ((-1, -1), (-1, 1)), "f": ((-1, -1), (1, -1)), "b": ((-1, 1), (1, 1))}
    for s in sides:
        p, q = pairs[s]
        for i in range(bays):
            e, f = (p, q) if i % 2 == 0 else (q, p)
            g.beam(P(i / bays, *e), P((i + 1) / bays, *f), diag or r * 0.6, diag or r * 0.6, m2 or m)


def gantry(c):
    g = Geo("gantry")
    X = 12.82                                                            # the feet leave 24 m free
    for s in (-1, 1):
        truss(g, (s * X, 0, 0.45), (s * X, 0, 7.42), 0.9, 0.9, c["white"], 6, 0.14, 0.08, m2=c["steel"])
        g.block(s * X - 0.8, s * X + 0.8, -0.95, 0.95, 0, 0.5, c["conc"], b=0.10)
        for k in range(3):                                               # warning bands low on the legs
            z = 0.62 + k * 0.5
            g.prism(chamfered(s * X - 0.50, s * X + 0.50, -0.52, 0.52, 0.04), z, z + 0.25, c["red"] if k % 2 == 0 else c["white"], bottom=c["ink"])
        g.block(s * X - 0.62, s * X + 0.62, -0.62, 0.62, 7.30, 7.50, c["steel2"], skip="", b=0.05)
    truss(g, (-X, 0.05, 6.72), (X, 0.05, 6.72), 0.8, 1.05, c["white"], 16, 0.13, 0.08, sides="db", m2=c["steel"])
    # the banner: blank painted board, chequered ends
    L, z0, z1, y = 11.55, 5.98, 7.42, -0.62
    g.block(-L, L, y + 0.004, y + 0.14, z0, z1, c["steel2"], skip="")
    ch, sq = 4, (z1 - z0 - 0.12) / 4
    xb = L - 0.06 - ch * sq
    g.face([(-xb, y, z0 + 0.06), (xb, y, z0 + 0.06), (xb, y, z1 - 0.06), (-xb, y, z1 - 0.06)], c["main"], "-Y")
    for s in (-1, 1):
        g.panel((s * (xb + ch * sq / 2), y, (z0 + z1) / 2), ch * sq, 4 * sq, c["white"], "-Y")
        for i in range(ch):
            for j in range(4):
                if (i + j) % 2 == 0:
                    g.panel((s * (xb + (i + 0.5) * sq), y - 0.012, z0 + 0.06 + (j + 0.5) * sq), sq, sq, c["ink"], "-Y")
    for zz in (z0 + 0.03, z1 - 0.03):
        g.panel((0, y - 0.004, zz), 2 * L, 0.06, c["steel2"], "-Y")
    g.panel((0, y + 0.145, (z0 + z1) / 2), 2 * L - 0.3, 1.1, c["red"], "+Y")
    # five lamp housings on a rail
    g.block(-2.75, 2.75, -0.52, -0.40, 5.86, 5.98, c["ink"], skip="Z")
    for x, yy, z in LAMPS:
        g.plate(rounded(x - 0.41, x + 0.41, z - 0.41, z + 0.41, 0.14, 2), yy + 0.03, yy + 0.42, c["ink"], "XZ")
        g.lathe([(0.33, 0), (0.33, 0.24), (0.275, 0.25), (0.262, 0.03)], 12, [c["ink"], c["ink"], c["rubber"]], at=(x, yy + 0.05, z), axis="-Y", arc=(-20, 200))
        g.panel((x, yy + 0.02, z), 0.5, 0.5, c["rubber"], "-Y", roll=45)
        for dx in (-0.2, 0.2):
            g.block(x + dx - 0.03, x + dx + 0.03, -0.50, -0.42, z + 0.36, 5.90, c["ink"], skip="zZ")
    return [g.done()]


def lamp_lens(c):
    g = Geo("lens", 80)
    g.lathe([(0.25, 0), (0.17, 0.032), (0, 0.05)], 16, c["lens"], axis="-Y")
    return [g.done()]


def stand(c):
    q = rng(11)
    g = Geo("stand")
    W, rows, dp, st, base = 7.0, 5, 0.86, 0.46, 0.95
    y0 = 2.35                                                            # front edge, the crowd looks at +Y
    for i in range(rows):
        y, z = y0 - i * dp, base + i * st
        col = c["conc"] if i % 2 == 0 else c["conc2"]
        g.face([(-W, y, z), (W, y, z), (W, y - dp, z), (-W, y - dp, z)], col, "+Z")
        g.face([(-W, y, z - (st if i else base)), (W, y, z - (st if i else base)), (W, y, z), (-W, y, z)], c["conc2"], "+Y")
        if i: g.block(-W + 0.35, W - 0.35, y - 0.30, y - 0.02, z, z + 0.07, c["teal"] if i % 2 else c["must"], skip="zy")
    yb, zt = y0 - rows * dp, base + rows * st
    # sides and back
    for s in (-1, 1):
        pts = [(y0, 0), (y0, base + 0.35)]
        for i in range(rows):
            pts += [(y0 - (i + 1) * dp, base + 0.35 + min(i + 1, rows) * st)]
        pts += [(yb, 0)]
        g.plate(pts, s * W, s * (W + 0.18), c["white"], "YZ", rim=c["red"]) if s > 0 else g.plate(pts, -W - 0.18, -W, c["white"], "YZ", rim=c["red"])
    g.block(-W - 0.18, W + 0.18, yb - 0.18, yb, 0, zt + 1.35, c["white"], Y=c["conc"], Z=c["red"])
    # front parapet with blank colour boards
    g.block(-W - 0.18, W + 0.18, y0 + 0.55, y0 + 0.70, 0, 1.12, c["ink"], b=0.0)
    for i, k in enumerate(("red", "white", "teal", "must", "white", "red")):
        w = (2 * W) / 6
        g.panel((-W + (i + 0.5) * w, y0 + 0.712, 0.56), w - 0.08, 0.86, c[k], "+Y")
    g.face([(-W, y0 + 0.55, 0.02), (W, y0 + 0.55, 0.02), (W, y0, 0.02), (-W, y0, 0.02)], c["ink"], "+Z")
    # roof: a striped wing on raked posts
    ra, rb = (yb - 0.75, zt + 1.55), (y0 + 0.75, zt + 2.55)
    n = 7
    for i in range(n):
        xa, xb = -W - 0.5 + i * (2 * W + 1) / n, -W - 0.5 + (i + 1) * (2 * W + 1) / n
        k = c["red"] if i % 2 == 0 else c["white"]
        g.face([(xa, ra[0], ra[1] + .16), (xb, ra[0], ra[1] + .16), (xb, rb[0], rb[1] + .16), (xa, rb[0], rb[1] + .16)], k, "+Z")
        g.face([(xa, rb[0], rb[1] - .12), (xb, rb[0], rb[1] - .12), (xb, rb[0], rb[1] + .16), (xa, rb[0], rb[1] + .16)], k, "+Y")
    e = W + 0.5
    g.face([(-e, ra[0], ra[1]), (e, ra[0], ra[1]), (e, rb[0], rb[1] - .12), (-e, rb[0], rb[1] - .12)], c["conc2"], "-Z")
    g.face([(-e, ra[0], ra[1]), (e, ra[0], ra[1]), (e, ra[0], ra[1] + .16), (-e, ra[0], ra[1] + .16)], c["red"], "-Y")
    for s in (-1, 1):
        g.face([(s * e, ra[0], ra[1]), (s * e, ra[0], ra[1] + .16), (s * e, rb[0], rb[1] + .16), (s * e, rb[0], rb[1] - .12)], c["white"], (s, 0, 0))
    for x in (-W, -W / 3, W / 3, W):
        g.beam((x, yb - 0.35, 0), (x, yb - 0.35, ra[1] + 0.02), 0.22, 0.26, c["steel2"])
        g.beam((x, yb - 0.35, zt + 0.5), (x, rb[0] - 1.3, rb[1] - 0.40), 0.14, 0.20, c["steel2"], caps="b")
    # the crowd: pegs with heads, coats of the track's own colours
    p = Geo("crowd", 70)
    coats = ["red", "teal", "must", "white", "navy", "pink", "orange", "white", "teal", "red"]
    for i in range(rows):
        k = 13 if i % 2 else 12
        for j in range(k):
            if q.random() < 0.06: continue
            x = -W + 0.65 + (2 * W - 1.3) * (j + 0.5) / k + q.uniform(-0.16, 0.16)
            up = q.random() < 0.3
            with p.at(move(x, y0 - i * dp - 0.36 + q.uniform(-0.05, 0.05), base + i * st + (0.16 if up else 0), q.uniform(0, 72), q.uniform(-7, 7), 0, q.uniform(1.10, 1.32))):
                m = c[q.choice(coats)]
                p.lathe([(0.25, 0), (0.215, 0.46), (0, 0.66)], 5, m)
                p.lathe([(0, 0.52), (0.155, 0.71), (0, 0.92)], 5, c["skin"] if q.random() < 0.7 else c["skin2"])
    return [g.done(), p.done()]


def lamp(c):
    g = Geo("lamp", 40)
    g.lathe([(0.24, 0), (0.24, 0.10), (0.15, 0.22), (0.14, 0.85), (0.10, 0.92), (0.068, 7.1)], 8, [c["conc2"], c["conc2"], c["steel2"], c["steel2"], c["steel2"]])
    pts = [(0, 0, 7.05), (0.06, 0, 7.45), (0.30, 0, 7.74), (0.72, 0, 7.86), (1.45, 0, 7.90)]
    for a, b in zip(pts, pts[1:]):
        g.beam(a, b, 0.11, 0.11, c["steel2"], up=(0, 1, 0))
    # flat head, glowing underneath
    top = [(1.30, -0.10), (2.45, -0.17), (2.62, -0.10), (2.62, 0.10), (2.45, 0.17), (1.30, 0.10)]
    g.prism([(x, y * 1.25) for x, y in top], 7.82, 7.99, c["steel2"], b=0.05, bottom=c["steel2"])
    g.face([(1.52, -0.13, 7.812), (2.50, -0.16, 7.812), (2.50, 0.16, 7.812), (1.52, 0.13, 7.812)], c["lamp"], "-Z")
    for s in (-1, 1):                                                    # a lit edge, so the lamp reads from the car
        g.face([(1.50, s * 0.155, 7.83), (2.45, s * 0.219, 7.83), (2.45, s * 0.219, 7.885), (1.50, s * 0.155, 7.885)], c["lamp"], (0, s, 0))
    return [g.done()]


def flag(c):
    g = Geo("flag", 40)
    g.lathe([(0.20, 0), (0.20, 0.07), (0.055, 0.12), (0.032, 5.5), (0.07, 5.56), (0, 5.68)], 6, [c["conc2"], c["conc2"], c["white"], c["must"], c["must"]])
    f = Geo("cloth", 60)
    n = 7; L = 1.95
    P = []
    for i in range(n + 1):
        t = i / n
        y = 0.17 * math.sin(t * 7.4) * t ** 0.6
        h = 0.50 * (1 - t) ** 0.9 + 0.03
        zc = 4.86 - 0.22 * t * t + 0.03 * math.sin(t * 6)
        P.append(((0.035 + L * t, y, zc - h), (0.035 + L * t, y, zc + h)))
    for i in range(n):
        q = [P[i][0], P[i + 1][0], P[i + 1][1], P[i][1]]
        m = c["main"] if i > 0 else c["white"]
        f.face(q, m, "-Y"); f.face([(a, b + 0.0009, z) for a, b, z in q], m, "+Y")
    return [g.done(), f.done()]


def ramp(c):
    g = Geo("ramp")
    W, y0, y1, h = 3.0, -2.5, 2.5, 1.0
    z = lambda y: 0.015 + (h - 0.015) * (y - y0) / (y1 - y0)
    up = Vector((0, -(h - 0.015), y1 - y0)).normalized()
    def deck(x0, x1, ya, yb, m, k=0.0):
        g.face([Vector((x, y, z(y))) + up * k for x, y in ((x0, ya), (x1, ya), (x1, yb), (x0, yb))], m, "+Z")
    lip = 1.86
    deck(-W + 0.22, W - 0.22, y0, lip, c["steel2"])
    n = 12                                                               # slanted hazard stripes on the lip
    for i in range(n):
        a, b = -W + 2 * W * i / n, -W + 2 * W * (i + 1) / n
        s = 0.25
        cl = lambda x: max(-W, min(W, x))
        m = c["yellow"] if i % 2 == 0 else c["ink"]
        g.face([(cl(a - s), lip, z(lip)), (cl(b - s), lip, z(lip)), (cl(b + s), y1, h), (cl(a + s), y1, h)], m, "+Z")
        g.face([(cl(a + s), y1, h), (cl(b + s), y1, h), (cl(b + s), y1, h - 0.24), (cl(a + s), y1, h - 0.24)], m, "+Y")
    g.face([(-W, lip, z(lip)), (-W + s, y1, h), (-W, y1, h)], c["ink"], "+Z")
    g.face([(-W, y1, h), (-W + s, y1, h), (-W + s, y1, h - 0.24), (-W, y1, h - 0.24)], c["ink"], "+Y")
    g.face([(W - s, lip, z(lip)), (W, lip, z(lip)), (W, y1, h)], c["yellow"], "+Z")
    g.face([(-W, y0, 0), (W, y0, 0), (W, y0, 0.016), (-W, y0, 0.016)], c["ink"], "-Y")
    for s in (-1, 1):                                                    # kerbs along the sides
        for i in range(6):
            a, b = y0 + (lip - y0) * i / 6, y0 + (lip - y0) * (i + 1) / 6
            deck(min(s * W, s * (W - 0.22)), max(s * W, s * (W - 0.22)), a, b, c["red"] if i % 2 == 0 else c["white"])
        g.face([(s * W, y0, 0), (s * W, y1, h - 0.16), (s * W, y1, h), (s * W, y0, 0.015)], c["white"], (s, 0, 0))
        g.beam((s * (W - 0.09), y1 - 0.09, 0), (s * (W - 0.09), y1 - 0.09, h - 0.02), 0.16, 0.16, c["steel"])
        g.beam((s * (W - 0.09), 0.3, 0), (s * (W - 0.09), 0.3, z(0.3)), 0.13, 0.13, c["steel"])
        g.beam((s * (W - 0.09), 0.3, 0.05), (s * (W - 0.09), y1 - 0.09, h - 0.22), 0.09, 0.09, c["steel"])
        g.beam((s * (W - 0.09), y0 + 0.5, 0.05), (s * (W - 0.09), y1, 0.05), 0.12, 0.10, c["steel"], caps="b")
    for x in (-1, 1):
        g.beam((x, y1 - 0.09, 0), (x, y1 - 0.09, h - 0.02), 0.14, 0.14, c["steel"])
    g.face([(-W, y1 - 0.2, h - 0.194), (W, y1 - 0.2, h - 0.194), (W, y0, 0), (-W, y0, 0)], c["ink"], "-Z")
    for k in range(2):                                                   # two arrows: go up here
        a, w, t = -1.55 + k * 1.45, 1.35, 0.55
        for s in (-1, 1):
            g.face([Vector((x, y, z(y))) + up * 0.012 for x, y in ((0, a + 0.75), (s * w, a), (s * w, a + t), (0, a + 0.75 + t))], c["glowy"], "+Z")
    return [g.done()]


def billboard(c):
    g = Geo("billboard")
    z0, z1 = 2.35, 5.35
    g.block(-3.0, 3.0, -0.10, 0.10, z0, z1, c["steel2"], skip="yz")
    g.face([(-3, -0.1, z0), (3, -0.1, z0), (3, 0.1, z0), (-3, 0.1, z0)], c["steel2"], "-Z")
    f = 0.11
    g.panel((0, -0.10, (z0 + z1) / 2), 6 - 2 * f, 3 - 2 * f, c["main"], "-Y")
    for a, b, w, h in ((0, z0 + f / 2, 6, f), (0, z1 - f / 2, 6, f), (-3 + f / 2, (z0 + z1) / 2, f, 3 - 2 * f), (3 - f / 2, (z0 + z1) / 2, f, 3 - 2 * f)):
        g.block(a - w / 2, a + w / 2, -0.15, -0.10, b - h / 2, b + h / 2, c["steel2"], skip="Y")
    for x in (-1.9, 1.9):
        g.block(x - 0.16, x + 0.16, 0.10, 0.42, 0, 5.1, c["steel"], skip="z", b=0.03)
        g.block(x - 0.42, x + 0.42, -0.16, 0.68, 0, 0.28, c["conc"], b=0.07)
        g.beam((x, 0.40, 1.9), (x, 1.55, 0.06), 0.14, 0.14, c["steel"])
        g.block(x - 0.24, x + 0.24, 1.32, 1.80, 0, 0.16, c["conc"], b=0.04)
    for z in (2.95, 4.75):
        g.block(-2.75, 2.75, 0.10, 0.22, z - 0.07, z + 0.07, c["steel"], skip="y")
    # a catwalk below and three lamps reaching over the top edge
    g.block(-2.9, 2.9, -0.82, -0.12, z0 - 0.10, z0 - 0.04, c["steel"], skip="Y")
    g.beam((-2.86, -0.80, z0 + 0.42), (2.86, -0.80, z0 + 0.42), 0.05, 0.05, c["steel"], caps="ab")
    for x in (-2.86, -0.95, 0.95, 2.86):
        g.beam((x, -0.80, z0 - 0.05), (x, -0.80, z0 + 0.42), 0.05, 0.05, c["steel"])
    for x in (-1.9, 0, 1.9):
        g.beam((x, 0, z1), (x, -0.92, z1 + 0.42), 0.06, 0.06, c["steel2"])
        with g.at(move(x, -1.02, z1 + 0.42, rx=-28)):
            g.block(-0.24, 0.24, -0.15, 0.15, -0.05, 0.07, c["steel2"], skip="z")
            g.panel((0, 0, -0.05), 0.48, 0.30, c["lamp"], "-Z")
    return [g.done()]


def drone(c):
    g = Geo("drone", 30)
    z = 0.20
    body = rounded(-0.115, 0.115, -0.17, 0.17, 0.05, 2)
    g.prism(body, z, z + 0.095, c["white"], b=0.03, bottom=c["ink"])
    g.prism(rounded(-0.055, 0.055, -0.13, 0.10, 0.03, 1), z + 0.093, z + 0.12, c["red"], b=0.012)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = Vector((sx * 0.265, sy * 0.265, z + 0.075))
            g.beam((sx * 0.07, sy * 0.10, z + 0.05), p, 0.045, 0.03, c["ink"])
            g.lathe([(0.032, -0.045), (0.032, 0.045), (0, 0.055)], 6, c["ink"], at=p, caps="a")
            n, R = 12, 0.135                                             # rotor guard and two blades
            g.lathe([(R - 0.014, 0.014), (R, 0.0), (R, 0.028), (R - 0.014, 0.014)], n, c["red"] if sy > 0 else c["ink"], at=p)
            a = 0.6 + sx + sy * 2
            for k in (0, math.pi):
                d = Vector((math.cos(a + k), math.sin(a + k), 0)); e = Vector((-d.y, d.x, 0)) * 0.014
                q = [p + d * 0.02 - e * .5 + V(0, 0, .05), p + d * (R - 0.018) - e + V(0, 0, .046), p + d * (R - 0.018) + e + V(0, 0, .056), p + d * 0.02 + e * .5 + V(0, 0, .054)]
                g.face(q, c["steel"], "+Z"); g.face([v - V(0, 0, .0009) for v in q], c["steel"], "-Z")
        # skids
        g.beam((sx * 0.08, 0.09, z), (sx * 0.15, 0.09, 0.012), 0.018, 0.018, c["ink"])
        g.beam((sx * 0.08, -0.09, z), (sx * 0.15, -0.09, 0.012), 0.018, 0.018, c["ink"])
        g.beam((sx * 0.15, -0.17, 0.012), (sx * 0.15, 0.17, 0.012), 0.024, 0.024, c["ink"], caps="ab")
    g.lathe([(0, -0.062), (0.05, -0.034), (0.062, 0), (0.05, 0.034), (0, 0.062)], 8, c["ink"], at=(0, 0.115, z - 0.05), axis="Y")
    g.lathe([(0.034, 0), (0.030, 0.022), (0, 0.022)], 8, [c["steel2"], c["led"]], at=(0, 0.165, z - 0.05), axis="Y")
    for s in (-1, 1):
        g.panel((s * 0.07, 0.1701, z + 0.035), 0.04, 0.022, c["led"], "+Y")
    return [g.done()]


def build():
    c = pal()
    return {"barrier": barrier(c), "tyres": tyres(c), "cone": cone(c), "chevron_r": chevron(c, 1), "chevron_l": chevron(c, -1), "gantry": gantry(c),
            "lamp_lens": lamp_lens(c), "stand": stand(c), "lamp": lamp(c), "flag": flag(c), "ramp": ramp(c), "billboard": billboard(c), "drone": drone(c)}


def scene(pv):
    s = pv.Stage("common").load("common")
    s.road()
    for i in range(40):
        for d in (-11.55, 11.55):
            s.put("barrier", d, 2 + i * 3.0)
    s.put("gantry", 0, 42, c="#1f5fb8")
    for x, y, z in LAMPS:
        s.put("lamp_lens", x, 42 + y, z=z)
    s.put("stand", -17.5, 27, rz=-90); s.put("stand", -17.5, 44, rz=-90); s.put("stand", 17.5, 60, rz=90)
    s.put("billboard", 16.5, 26, rz=-24, c="#e9a13a"); s.put("ramp", 3.2, 24)
    for i in range(5):
        s.put("lamp", -12.6, 14 + i * 26); s.put("lamp", 12.6, 14 + i * 26, rz=180); s.put("flag", 12.8, 20 + i * 9, c=["#cf3b2a", "#2b8d8b", "#f4b41a"][i % 3])
    for i in range(4):
        s.put("cone", -6.5 + i * 0.9, 13 + i * 2.4); s.put("tyres", 10.6, 8 + i * 0.95)
    s.put("chevron_r", -8.6, 19, rz=0); s.put("drone", 1.2, 6, z=3.2)
    s.shot(OUT + "scene_common.png")
