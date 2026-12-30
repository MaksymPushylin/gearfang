"""Turtle (common, tank): old camper van — round friendly face, domed segmented shell on the roof."""
from kit import *


def build(c):
    FY, RY, R = 1.36, -1.34, 0.42
    # ---------------------------------------------------------------- shell --
    side = lambda k: [(-2.20, .74 * k), (-2.10, .88 * k), (-1.9, .955 * k), (0, .97 * k), (1.7, .955 * k), (1.98, .87 * k), (2.12, .72 * k), (2.18, .60 * k)]
    body = skin("shell", [-2.20, -2.12, -1.95, -1.34, -0.7, 0.0, 0.7, 1.36, 1.72, 1.92, 2.05, 2.13, 2.18], [
        (0, 0.30),
        (0.62, 0.31),
        (side(0.93), 0.335, 0.03),
        (side(1.0), 0.62),
        (side(1.0), 1.02, 0.018),
        (side(0.985), [(-2.2, 1.12), (1.6, 1.12), (2.18, 1.06)]),
        (side(0.90), [(-2.2, 1.17), (1.6, 1.17), (2.18, 1.13)]),
        (0, [(-2.2, 1.19), (1.6, 1.20), (2.18, 1.17)]),
    ], [P.under, P.under, P.paint, P.paint, P.second, P.paint, P.paint], ends=(0.04, 0.05), smooth=55)
    for y in (FY, RY):
        arch(body, y, R, 0.50, 0.50)
    s = Surface(body)
    fp = [(0.0, 0.84, 2), (0.0, 1.00, 2), (0.018, 1.02, 2), (0.06, 1.02, 2.2), (0.09, 0.99, 2.3), (0.13, 0.86, 2.4)]
    flare("flare", FY, R, 0.495, fp, a=(-10, 190), n=16, inner=P.void)
    flare("flare", RY, R, 0.495, fp, a=(-10, 190), n=16, inner=P.void)

    # ---------------------------------------------------------- glasshouse --
    low = plan([(-2.1, 1.13), (1.5, 1.13), (2.1, 1.13)], .925, .925, 2.06, -2.10, bow=.20, rbow=.08, ch=(.16, .13), mids=(.62, -.18, -1.0))
    top = plan(1.70, .845, .855, 1.80, -2.02, bow=.17, rbow=.07, ch=(.14, .12), mids=(.60, -.18, -.98))
    cab = house("cabin", [low, top], [([0], [0, 1], .045), ([0], [3]), ([0], [4]), ([0], [5]), ([0], [6]), ([0], [8, 9], .07)], roof=((0.03, 0.03), (0.12, 0.05)), frame=0.042, sink=0.016)
    cs = Surface(cab)
    # centre post of the split windscreen, laid on the leaning glass
    g0, g1 = (cs.hit("Y", 0.09, z)[0].y for z in (1.22, 1.66))
    q = lambda z: g0 + (g1 - g0) * (z - 1.22) / 0.44
    hexa("post", *[[(-0.028, q(z) - 0.04, z), (0.028, q(z) - 0.04, z), (0.028, q(z) + 0.034, z), (-0.028, q(z) + 0.034, z)] for z in (1.14, 1.74)], P.paint)
    for x0, x1 in ((0.10, 0.50), (-0.50, -0.10)):
        seam(cs, [(x0, 1.205), (x1, 1.26)], "Y", w=0.018, m=P.black, lift=0.012, pair=False, name="wiper")

    # --------------------------------------------------------- domed shell --
    A, Bw, H, yc, z0, p = 2.06, 0.985, 0.60, -0.13, 1.735, 2.5

    def dome(x, y, up=0.0):
        t = min(1.0, (abs(x / Bw) ** p + abs((y - yc) / A) ** p) ** (1 / p))
        return Vector((x, y, z0 + H * (1 - t ** 2.1) ** 0.62 + up))
    # dark core under the plates
    rings = []
    for k in (1.0, 0.93, 0.80, 0.60, 0.35):
        rings.append([dome(x * k, yc + y * k, -0.012) for x, y in superell(Bw, A, p, 24)])
    v = [q for r in rings for q in r]
    f = [(i * 24 + j, i * 24 + (j + 1) % 24, (i + 1) * 24 + (j + 1) % 24, (i + 1) * 24 + j) for i in range(4) for j in range(24)] + [tuple(range(96, 120))]
    poly("core", v, f, P.trim, smooth=60)
    rim = [(x, yc + y) for x, y in superell(Bw - 0.02, A - 0.02, p, 28)][::-1]
    sweep("rim", rim, [(-0.05, z0 - 0.075), (0.035, z0 - 0.065), (0.060, z0 - 0.02), (0.045, z0 + 0.04), (-0.05, z0 + 0.075)], P.paint, loop=True)

    def scute(pts, up=0.052):
        """One raised plate of the shell: outline in plan, laid on the dome."""
        pts = _ccw_(pts)
        n = len(pts)
        mid = sum((Vector(q) for q in pts), Vector((0, 0))) / n
        lay = []
        for d, h in ((0.018, -0.01), (0.026, up * 0.72), (0.062, up)):
            lay.append([])
            for q in pts:
                w = Vector(q) - mid
                w = mid + w * max(0.2, 1 - d * 1.35 / w.length)
                lay[-1].append(dome(w.x, w.y, h))
        vs = [q for l in lay for q in l] + [dome(mid.x, mid.y, up * 1.28)]
        fs = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(2) for i in range(n)]
        fs += [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]
        return poly("scute", vs, fs, P.second, smooth=38)
    ys = [1.42, 0.62, -0.18, -0.98, -1.68]                   # borders of the plates on the spine
    wa, wb, out = 0.24, 0.45, 0.93
    edge = lambda y: Bw * 0.955 * max(0.0, 1 - abs((y - yc) / A) ** p) ** (1 / p)
    for y1, y0 in zip(ys, ys[1:]):
        m = (y0 + y1) / 2
        scute([(wa, y1), (-wa, y1), (-wb, m), (-wa, y0), (wa, y0), (wb, m)])
    mids = [(a + b) / 2 for a, b in zip(ys, ys[1:])]
    for sx in (1, -1):
        for i in range(1, len(ys) - 1):
            a, b = mids[i - 1], mids[i]
            scute([(sx * wa, ys[i]), (sx * wb, a), (sx * edge(a), a), (sx * edge(ys[i]), ys[i]), (sx * edge(b), b), (sx * wb, b)])
        a = mids[0]
        scute([(sx * wa, ys[0]), (sx * wb, a), (sx * edge(a), a), (sx * edge(1.45), 1.45), (sx * edge(1.72), 1.72)])
        b = mids[-1]
        scute([(sx * wa, ys[-1]), (sx * wb, b), (sx * edge(b), b), (sx * edge(-1.72), -1.72), (sx * edge(-1.98), -1.98)])
    scute([(wa, ys[0]), (-wa, ys[0]), (-edge(1.72), 1.72), (-0.20, 1.88), (0.20, 1.88), (edge(1.72), 1.72)])
    scute([(wa, ys[-1]), (-wa, ys[-1]), (-edge(-1.98), -1.98), (-0.2, -2.12), (0.2, -2.12), (edge(-1.98), -1.98)])

    # ---------------------------------------------------------------- face --
    vee = [(0, 0.47), (0.60, 1.085), (0, 1.085)]
    repaint(body, vee, P.second, "Y", only=[P.paint, P.second])
    e, _ = on(s, "Y", 0.545, 0.80)
    lamp("eye", e + Vector((0, 0.045, 0)), 0.165, P.head, axis=(0.14, 1, 0.02), rim=P.chrome, ring=P.chrome, depth=0.20, n=18, dome=0.5)
    e, _ = on(s, "Y", 0.60, 1.01)
    lamp("blink", e + Vector((0, 0.02, 0)), 0.048, P.amber, axis=(0.30, 1, 0.05), ring=P.chrome, depth=0.10, n=8, fine=False)
    fb = mirrored([(1.0, 1.66), (0.97, 1.92), (0.84, 2.11), (0.56, 2.24), (0, 2.29)])
    bp = [(-0.03, 0.37), (0.035, 0.37), (0.055, 0.42), (0.055, 0.50), (0.035, 0.55), (-0.03, 0.55)]
    sweep("bumper", fb, bp, P.second)
    both(slab("overrider", (0.36, 0.44), (2.24, 2.37), (0.34, 0.62), P.chrome, 0.02))
    plate((0, 2.352, 0.46), "Y", w=0.46)
    lathe("badge", [(0.105, -0.02), (0.10, 0.02), (0.078, 0.02), (0.074, 0.008), (0, 0.014)], [P.chrome, P.chrome, P.paint, P.paint], 14, (0, 2.185, 0.93), "Y")

    # ---------------------------------------------------------------- side --
    seam(s, [(0.60, 1.12), (0.60, 0.40), (0.86, 0.40)], "X", name="gap")
    seam(s, [(1.63, 0.98), (1.60, 1.12)], "X", name="gap")
    seam(s, [(-0.20, 1.12), (-0.20, 0.40), (0.56, 0.40)], "X", name="gap")
    slab("rail", (0.972, 0.992), (-1.02, -0.22), (1.055, 1.08), P.steel, pair=True)
    for y in (0.66, -0.12):
        slab("handle", (0.97, 1.0), (y, y + 0.14), (0.90, 0.93), P.chrome, pair=True)
    panel("airvent", rect(0.36, 0.14), (0.955, -1.62, 1.045), P.void, P.paint, d=0.012, w=0.012, sink=0.010, axis="X", pair=True)
    both(slab("mirrorarm", (0.88, 1.10), (1.50, 1.53), (1.32, 1.35), P.chrome))
    mirrors((1.14, 1.52, 1.40), (0.13, 0.08, 0.24), m=P.second, foot=(0.92, 1.52, 1.30))
    # awning roll on the right side
    q = [(1.115, -1.72, 1.685), (1.115, 0.72, 1.685)]
    pipe("awning", q, 0.076, P.canvas, n=10)
    for i in range(6):
        y = -1.60 + i * 0.44
        lathe("awning", [(0.080, -0.06), (0.080, 0.06)], P.white, 10, (1.115, y, 1.685), "Y")
    for y in (-1.735, 0.735):
        lathe("awning", [(0.088, -0.02), (0.088, 0.02), (0, 0.02)], P.steel, 10, (1.115, y, 1.685), "Y" if y > 0 else "-Y")
    for y in (-1.2, 0.2):
        slab("bracket", (0.86, 1.115), (y - 0.025, y + 0.025), (1.60, 1.63), P.steel)
    # ladder on the left
    for y in (-0.95, -0.62):
        pipe("ladder", [(-1.03, y, 0.62), (-1.03, y, 1.60), (-0.98, y, 1.82)], 0.018, P.steel, n=5, seg=2)
    for z in (0.78, 1.00, 1.22, 1.44):
        pipe("ladder", [(-1.03, -0.95, z), (-1.03, -0.62, z)], 0.014, P.steel, n=4, caps=False)

    # ---------------------------------------------------------------- back --
    seam(s, [(0.74, 1.1), (0.76, 0.60), (0, 0.58)], "-Y", name="gap")
    lathe("spare", [(0.30, -0.10), (0.375, -0.06), (0.385, 0.05), (0.345, 0.105), (0.275, 0.115), (0.265, 0.13), (0.16, 0.15), (0.15, 0.158), (0, 0.165)],
          [P.rubber, P.rubber_hi, P.rubber, P.rubber, P.paint, P.second, P.paint, P.paint], 20, (0, -2.25, 1.02), "-Y")
    for z, m in ((0.86, P.tail), (0.72, P.amber)):
        lamp("tail", (0.745, -2.115, z), 0.066, m, axis=(0.35, -1, 0), rim=P.chrome, ring=P.chrome, depth=0.10, n=10, fine=False)
    rb = [(-1.0, -1.72), (-0.98, -2.02), (-0.86, -2.20), (-0.60, -2.29), (0, -2.31)]
    sweep("bumper", rb + [(-a, b) for a, b in rb[-2::-1]], bp, P.second)
    plate((0, -2.372, 0.46), "-Y", w=0.46)
    tip("tip", (-0.60, -2.34, 0.30), 0.05, 0.3)

    pad((0, -0.13, 2.372), 0.15, 0.03)
    c.axle("retro", FY, 0.865, R, 0.27, True)
    c.axle("retro", RY, 0.865, R, 0.27)
    c.exhaust.append((-0.60, -2.36, 0.30))
    c.spots("head", (0.575, 2.13, 0.79))
    c.spots("tail", (0.77, -2.17, 0.86))
    c.mount, c.muzzle = (0, -0.13, 2.402), (0, 2.36, 0.62)


def _ccw_(pts):
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))
    return list(pts) if a > 0 else list(reversed(pts))
