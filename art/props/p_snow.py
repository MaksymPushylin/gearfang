"""Mountain pass at the blue hour: cold blues and white, warm light only in the windows."""
from rocks import *

BAKE_ALL = dict(ao_dist=1.5)
BAKE = {"pine_a": dict(ao_dist=1.5), "pine_b": dict(ao_dist=2.0), "rock_a": dict(ao_dist=1.6), "rock_b": dict(ao_dist=3.5), "peak": dict(ao_dist=20), "cabin": dict(ao_dist=2.0), "pylon": dict(ao_dist=1.6),
        "gondola": dict(ao_dist=0.9, ground=False), "fence": dict(ao_dist=0.7), "mound": dict(ao_dist=1.5), "tunnel": dict(ao_dist=5)}
CABLE = [(-2.25, 0, 11.92), (2.25, 0, 11.92)]
POINTS = {"pylon": {"cables": CABLE}, "gondola": {"grip": [(0, 0, 4.42)]}, "cabin": {"smoke": [(1.55, -0.9, 6.35)]}}


def pal():
    M = lambda n, c, r=0.85, **k: mat("s_" + n, c, k.pop("metal", 0.0), r, **k)
    return dict(
        snow=M("snow", "#f0f5fc", 0.7), snow2=M("snow2", "#c9daee", 0.75), ice=M("ice", "#9dbfe2", 0.35), rock=M("rock", "#64758f"), rock2=M("rock2", "#4c5c77"), rock3=M("rock3", "#3a4860"),
        pine=M("pine", "#2b5f63"), pine2=M("pine2", "#1e464f"), pine3=M("pine3", "#15323c"), trunk=M("trunk", "#54403b", 0.95), wood=M("wood", "#94684d", 0.9), wood2=M("wood2", "#744f3e", 0.9), wood3=M("wood3", "#553a32", 0.9),
        warm=M("warm", "#ffcc7a", 0.5, emit=1.0), warm2=M("warm2", "#ffa552", 0.5, emit=0.85), lamp=M("lamp", "#ffe2b0", 0.4, emit=1.0), red=M("red", "#cf4a38", 0.55), must=M("must", "#e8ab3e", 0.6), cream=M("cream", "#ece7da", 0.6),
        conc=M("conc", "#a3b0c3", 0.9), conc2=M("conc2", "#8391a8", 0.9), conc3=M("conc3", "#606e87", 0.9), steel=M("steel", "#93a1b3", 0.5, metal=0.4), ink=M("ink", "#232c3b", 0.7), glass=M("glass", "#33475f", 0.15, metal=0.3), stone=M("stone", "#7d8698", 0.95))


def pine(c, name, H, tiers, n, seed, r0):
    """Tiers of drooping branches; snow lies on each one, green shows at the ragged edge."""
    q = rng(seed); g = Geo(name)
    g.lathe([(.19 * H / 8, -.05), (.12 * H / 8, H * .30)], 5, c["trunk"])
    z = H * .10; lx, ly = q.uniform(-.02, .02) * H, q.uniform(-.02, .02) * H
    left = H - z; k_ = [1.0 - .062 * i for i in range(tiers)]; s = sum(k_)
    for i in range(tiers):
        dz = left * k_[i] / s
        R = r0 * (1 - i / (tiers + .35)) ** .92; top = z + dz * (1.62 if i < tiers - 1 else 1.0)
        cx, cy = lx * z / H, ly * z / H; ph = q.uniform(0, 1)
        rim, line, neck = [], [], []
        tip = V(lx * top / H, ly * top / H, top)
        for j in range(n):
            a = TAU * (j + ph + q.uniform(-.13, .13)) / n; out = j % 2 == 0
            r = R * (q.uniform(.96, 1.08) if out else q.uniform(.70, .80)); zz = z + (q.uniform(-.10, .0) if out else q.uniform(.10, .20)) * dz
            p = V(cx + r * math.cos(a), cy + r * math.sin(a), zz); rim.append(p)
            line.append(p.lerp(tip, q.uniform(.16, .24) if out else q.uniform(.34, .44)) + V(0, 0, .03 * H / 7))
            neck.append(p.lerp(tip, .86))
        u = V(cx, cy, z + dz * .30)
        for j in range(n):
            l = (j + 1) % n; o = V(rim[j].x + rim[l].x - 2 * cx, rim[j].y + rim[l].y - 2 * cy, .4)
            g.face([rim[j], rim[l], line[l], line[j]], c["pine"] if j % 2 else c["pine2"], o)
            m = c["snow"] if (j + i) % 3 else c["snow2"]
            if i < tiers - 1: g.face([line[j], line[l], neck[l], neck[j]], m, o)
            else: g.face([line[j], line[l], tip], m, o)
            g.face([rim[l], rim[j], u], c["pine3"], (0, 0, -1))
        z += dz
    return [g.done()]


def crag(c, name, size, seed, cuts, base, thick, up=.52, at=None, rz=0):
    """A chiselled rock with a layer of snow on everything that looks up."""
    o = chisel(name, size, seed, cuts, (.70, .95), c["rock"], base=base)
    tint(o, lambda p, n: c["rock2"] if n.x + .4 * n.y < -.25 else c["rock3"] if n.z < -.05 else None)
    cap(o, c["snow"], up, thick, 0.05, c["snow2"])
    if at: drop(o, *at, 0, rz)
    return o


def rock_a(c):
    return [crag(c, "ra", (3.0, 2.3, 2.0), 22, 15, .15, .13), crag(c, "rb", (1.4, 1.2, 1.0), 7, 11, .1, .10, at=(1.35, -.95), rz=30)]


def rock_b(c):
    return [crag(c, "ra", (5.4, 4.6, 8.6), 41, 18, .6, .26), crag(c, "rb", (4.2, 3.6, 4.6), 13, 13, .4, .22, at=(3.0, -1.2), rz=25), crag(c, "rc", (2.4, 2.0, 1.7), 5, 10, .2, .16, at=(-2.9, -2.1), rz=70)]


def peak(c):
    """A distant mountain: ridges and gullies, rock where it is steep."""
    q = rng(31); g = Geo("peak")
    def cone(cx, cy, H, R, ridges, lv, ph):
        n = ridges * 2
        rad = [R * (q.uniform(.92, 1.08) if j % 2 == 0 else q.uniform(.60, .74)) for j in range(n)]
        ang = [TAU * (j + ph + q.uniform(-.22, .22)) / n for j in range(n)]
        rings = []
        for i, h in enumerate(lv):
            t = 1 - h; row = []
            for j in range(n):
                k = t ** (1.0 if j % 2 == 0 else 1.28) * (1 + (q.uniform(-.08, .08) if 0 < i else 0))
                row.append(V(cx + rad[j] * k * math.cos(ang[j]), cy + rad[j] * k * math.sin(ang[j]) * .72, H * (h + (q.uniform(-.03, .03) if 0 < i else 0))))
            rings.append(row)
        tip = V(cx, cy, H)
        for i in range(len(rings)):
            for j in range(n):
                l = (j + 1) % n
                ts = [[rings[i][j], rings[i][l], tip]] if i == len(rings) - 1 else ([[rings[i][j], rings[i][l], rings[i + 1][l]], [rings[i][j], rings[i + 1][l], rings[i + 1][j]]] if (i + j) % 2 else [[rings[i][j], rings[i][l], rings[i + 1][j]], [rings[i][l], rings[i + 1][l], rings[i + 1][j]]])
                for t in ts:
                    nn = normal(t).normalized(); z = sum(p.z for p in t) / 3
                    lit = nn.x * -.5 + nn.y * .2                         # snow gathers on one side of the ridges
                    if z > H * .80: m = "snow"
                    elif z < H * .13: m = "snow2" if q.random() < .6 else "snow"
                    elif lit > .10 or q.random() < .22: m = "snow" if q.random() < .7 else "snow2"
                    else: m = "rock" if q.random() < .55 else "rock2"
                    g.face(t, c[m], V(sum(p.x for p in t) / 3 - cx, (sum(p.y for p in t) / 3 - cy), 12))
    cone(-6, 0, 70, 52, 8, (0, .16, .36, .56, .76), 0.2); cone(31, -6, 43, 32, 6, (0, .22, .50, .76), .6); cone(-39, -4, 30, 24, 5, (0, .30, .64), .1)
    return [g.done()]


def cabin(c):
    g = Geo("cabin"); q = rng(12)
    X, Y, n, d = 3.0, 2.5, 7, .371
    zt = .22 + n * d
    logs = ["wood", "wood2", "wood", "wood", "wood2"]
    g.block(-X - .25, X + .25, -Y - .25, Y + .25, 0, .24, c["stone"])
    for i in range(n):                                                   # walls: every log is a two-sided bulge
        z0 = .22 + i * d; m = c[logs[(i * 3) % 5]]
        for s in (-1, 1):
            for (a, b) in (((X, z0), (X + .11, z0 + d / 2)), ((X + .11, z0 + d / 2), (X, z0 + d))):
                g.face([(s * a[0], -Y, a[1]), (s * a[0], Y, a[1]), (s * b[0], Y, b[1]), (s * b[0], -Y, b[1])], m, (s, 0, 0))
            for (a, b) in (((Y, z0), (Y + .11, z0 + d / 2)), ((Y + .11, z0 + d / 2), (Y, z0 + d))):
                g.face([(-X, s * a[0], a[1]), (X, s * a[0], a[1]), (X, s * b[0], b[1]), (-X, s * b[0], b[1])], m, (0, s, 0))
            for t in (-1, 1):                                            # crossing ends
                zc = z0 + d / 2; r = .175
                p, e = ((s * X, t * Y), (s * (X + .36), t * Y)) if i % 2 == 0 else ((s * X, t * Y), (s * X, t * (Y + .36)))
                g.beam((*p, zc), (*e, zc), r * 1.75, r * 1.75, m, caps="a")
                f = V(e[0] - p[0], e[1] - p[1], 0).normalized(); g.panel((*e, zc), r * 1.75, r * 1.75, c["cream"] if i % 3 else c["wood"], f)
    # gables of upright planks
    ridge = zt + 2.75; ov = 1.35
    for s in (-1, 1):
        k = 7
        for i in range(k):
            a, b = -X + 2 * X * i / k, -X + 2 * X * (i + 1) / k; h = lambda x: zt + (ridge - zt) * (1 - abs(x) / X)
            pts = [(a, zt - .04), (b, zt - .04), (b, h(b)), (a, h(a))] if i != k // 2 else [(a, zt - .04), (b, zt - .04), (b, h(b)), (0, ridge), (a, h(a))]
            pts = [p for j, p in enumerate(pts) if p != pts[j - 1]]
            g.face([(x, s * (Y + .006), z) for x, z in pts], c["wood2"] if i % 2 else c["wood3"], (0, s, 0))
        g.face([(-.34, s * (Y + .03), zt + .55), (.34, s * (Y + .03), zt + .55), (.34, s * (Y + .03), zt + 1.15), (-.34, s * (Y + .03), zt + 1.15)], c["warm2"], (0, s, 0)); g.panel((0, s * (Y + .05), zt + .85), .06, .60, c["wood3"], (0, s, 0)); g.panel((0, s * (Y + .05), zt + .85), .68, .06, c["wood3"], (0, s, 0))
    # roof boards, then a thick wavy blanket of snow
    ya, yb = -Y - .55, Y + ov; ex, ez = X + .62, zt - .62 * (ridge - zt) / X
    for s in (-1, 1):
        nrm = V(s * (ridge - zt), 0, X).normalized() * .13
        a, b = V(0, 0, ridge), V(s * ex, 0, ez)
        g.face([(p.x, y, p.z) for p, y in ((a, ya), (a, yb), (b, yb), (b, ya))], c["wood3"], (-s * .1, 0, -1))
        for y, t in ((ya, -1), (yb, 1)): g.face([(a.x, y, a.z), (b.x, y, b.z), (b.x + nrm.x, y, b.z + nrm.z), (0, y, a.z + .19)], c["wood"], (0, t, 0))
        g.face([(b.x, ya, b.z), (b.x, yb, b.z), (b.x + nrm.x, yb, b.z + nrm.z), (b.x + nrm.x, ya, b.z + nrm.z)], c["wood"], (s, 0, -.2))
        t = b + nrm; u = t + (a - b) * .16; g.face([(t.x, ya, t.z), (t.x, yb, t.z), (u.x, yb, u.z), (u.x, ya, u.z)], c["wood"], (s * .3, 0, 1))      # bare board where the snow has slipped
        k = 7; T, E, B, Mi = [], [], [], []
        for i in range(k + 1):
            y = ya - .10 + (yb - ya + .20) * i / k; w = q.uniform(-.14, .16)
            T.append(V(0, y, ridge + .52 + .05 * math.sin(i * 1.9))); Mi.append(V(s * ex * .5, y, (ridge + ez) / 2 + .50 + q.uniform(-.04, .05)))
            E.append(V(s * (ex + .10 + w), y, ez + .34 - w * .8)); B.append(V(s * (ex + .02 + w * .7), y, ez - .02 - w * 1.0))
        for i in range(k):
            g.face([T[i], T[i + 1], Mi[i + 1], Mi[i]], c["snow"], (s * .5, 0, 1)); g.face([Mi[i], Mi[i + 1], E[i + 1], E[i]], c["snow"], (s * .5, 0, 1)); g.face([E[i], E[i + 1], B[i + 1], B[i]], c["snow2"], (s, 0, 0)); g.face([B[i], B[i + 1], (s * (ex - .03), B[i + 1].y, ez + .03), (s * (ex - .03), B[i].y, ez + .03)], c["snow2"], (-s * .3, 0, -1))
        for i, t in ((0, -1), (k, 1)):
            g.face([T[i], Mi[i], E[i], B[i], (0, T[i].y, ridge + .12)], c["snow2"], (0, t, 0))
        for i in range(6):                                               # icicles
            y = ya + .35 + (yb - ya - .7) * i / 5 + q.uniform(-.15, .15); L = q.uniform(.22, .55)
            g.lathe([(.055, 0), (0, L)], 3, c["ice"], at=(s * (ex - .02), y, ez - .0), axis="-Z")
    # front: door, two windows, porch on posts, lantern
    y = Y + .115
    g.block(-.52, .52, Y, y + .05, .24, 2.30, c["wood3"], skip="yz"); g.block(-.42, .42, Y, y + .08, .24, 2.18, c["red"], skip="yz"); g.panel((0, y + .085, 1.66), .36, .36, c["warm"], "+Y"); g.block(.27, .33, y + .08, y + .12, 1.10, 1.16, c["must"], skip="y")
    def window(px, py, pz, look, w=.95, h=.92):
        L = Vector(AXES[look]); r = V(-L.y, L.x, 0); p = V(px, py, pz)
        bx = lambda u0, u1, z0, z1, d0, d1, m, sk="": g.solid([[p + r * u + L * k + V(0, 0, z) for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))] for k in (d1,)] + [[p + r * u + L * k + V(0, 0, z) for u, k, z in f] for f in (((u0, d0, z0), (u0, d1, z0), (u0, d1, z1), (u0, d0, z1)), ((u1, d0, z0), (u1, d1, z0), (u1, d1, z1), (u1, d0, z1)), ((u0, d0, z1), (u1, d0, z1), (u1, d1, z1), (u0, d1, z1)), ((u0, d0, z0), (u1, d0, z0), (u1, d1, z0), (u0, d1, z0)))], m, p + r * (u0 + u1) / 2 + L * (d0 + d1) / 2 + V(0, 0, (z0 + z1) / 2))
        bx(-w / 2 - .10, w / 2 + .10, -h / 2 - .11, h / 2 + .11, -.02, .07, c["cream"])     # frame, the pane lies on it
        g.panel(p + L * .082, w, h, c["warm"], look)
        g.panel(p + L * .094, .055, h, c["wood3"], look); g.panel(p + L * .094 + V(0, 0, .04), w, .055, c["wood3"], look)
        bx(-w / 2 - .14, w / 2 + .14, -h / 2 - .06, -h / 2 + .06, .03, .19, c["snow"])
    for x in (-1.78, 1.78): window(x, y, 1.45, "+Y")
    window(X + .115, -.2, 1.45, "+X", 1.1); window(-X - .115, .3, 1.45, "-X", 1.1); window(.9, -Y - .115, 1.45, "-Y")
    g.block(-X - .1, X + .1, Y + .25, Y + 1.45, 0, .20, c["wood2"], skip="zy"); g.block(-.75, .75, Y + 1.45, Y + 1.80, 0, .10, c["snow2"], skip="zy")
    for x in (-X + .1, X - .1):
        g.beam((x, Y + 1.25, .2), (x, Y + 1.25, zt - .02), .17, .17, c["wood"]); g.beam((x, Y + .2, zt - .12), (x, Y + 1.36, zt - .12), .16, .18, c["wood"], caps="b"); g.beam((x, Y + 1.25, zt - .75), (x * .72, Y + 1.25, zt - .06), .10, .10, c["wood"])
    g.beam((-X, Y + 1.25, zt - .02), (X, Y + 1.25, zt - .02), .16, .18, c["wood"], caps="ab")
    for x0, x1 in ((-X + .1, -.85), (.85, X - .1)):
        g.beam((x0, Y + 1.25, .95), (x1, Y + 1.25, .95), .09, .08, c["wood"]); g.block(x0, x1, Y + 1.19, Y + 1.31, .99, 1.06, c["snow"], skip="z")
        for i in range(3): g.beam((x0 + (x1 - x0) * (i + .5) / 3, Y + 1.25, .2), (x0 + (x1 - x0) * (i + .5) / 3, Y + 1.25, .95), .07, .07, c["wood2"])
    g.block(.66, .80, y + .02, y + .16, 1.78, 2.0, c["warm"], skip="y"); g.lathe([(.13, 0), (0, .10)], 4, c["ink"], at=(.73, y + .09, 2.0), phase=.5)
    # chimney, firewood, drifts against the walls
    g.block(1.20, 1.90, -1.25, -.55, zt + .3, 6.1, c["stone"], b=0.0); g.block(1.12, 1.98, -1.33, -.47, 6.0, 6.2, c["rock2"], skip=""); g.block(1.16, 1.94, -1.29, -.51, 6.2, 6.36, c["snow"], b=.06)
    for (x, z, w) in ((1.20, 4.6, .3), (1.55, 5.2, .34), (1.3, 5.7, .26)): g.panel((x + .15, -.545, z), w, .16, c["rock2"], "+Y")
    for r in range(2):
        for i in range(4 - r): g.lathe([(.13, 0), (.13, .62), (0, .62)], 5, [c["wood3"], c["cream"] if (i + r) % 2 else c["wood"]], at=(-X - .30 - .62 + .62, -2.1 + i * .27 + r * .135, .14 + r * .235), axis="-X")
    for s, pts in ((1, [(3.05, -2.7), (4.35, -2.2), (4.2, .3), (3.9, 2.0), (3.05, 2.4)]), (-1, [(-3.05, .1), (-4.0, .5), (-4.1, 1.7), (-3.6, 2.5), (-3.05, 2.6)])):
        top = V(s * 3.05, sum(p[1] for p in pts) / len(pts), .78)
        for a, b in zip(pts, pts[1:]): g.face([V(*a, 0), V(*b, 0), top], c["snow"], (s * .3, 0, 1))
    return [g.done()]


def pylon(c):
    g = Geo("pylon", 30)
    g.lathe([(1.15, 0), (1.05, .22), (.62, .50), (0, .54)], 9, [c["snow2"], c["snow"], c["snow"]], wob=lambda i, j: 1 + .12 * math.sin(j * 2.3))
    g.block(-.55, .55, -.55, .55, 0, .85, c["conc2"], b=.10)
    g.lathe([(.46, .85), (.46, .95), (.33, .97), (.21, 11.3)], 9, [c["ink"], c["ink"], c["steel"]])
    for z0, z1 in ((2.2, 2.9), (3.6, 4.3)): g.lathe([(.336 - .0116 * (z0 - .97), z0), (.336 - .0116 * (z1 - .97), z1)], 9, c["red"])
    g.block(-2.45, 2.45, -.17, .17, 11.05, 11.42, c["red"], skip=""); g.block(-2.40, 2.40, -.15, .15, 11.42, 11.52, c["snow"], skip="z")
    for s in (-1, 1):
        g.beam((s * .22, 0, 10.1), (s * 1.35, 0, 11.08), .16, .16, c["red"])
        x = s * 2.25
        g.beam((x, -1.15, 11.62), (x, 1.15, 11.62), .10, .16, c["ink"], caps="ab"); g.beam((x, 0, 11.4), (x, 0, 11.6), .16, .2, c["ink"])
        for k in range(4): g.lathe([(.05, -.05), (.17, -.045), (.17, .045), (.05, .05)], 9, [c["must"], c["ink"], c["must"]], at=(x, -.96 + k * .64, 11.745), axis="X")
        g.block(*sorted((s * 1.62, s * 2.02)), -1.1, 1.1, 11.0, 11.05, c["steel"], skip="")          # catwalk
        for y in (-1.05, 1.05): g.beam((s * 1.66, y, 11.05), (s * 1.66, y, 11.95), .05, .05, c["steel"])
        g.beam((s * 1.66, -1.05, 11.93), (s * 1.66, 1.05, 11.93), .05, .05, c["steel"], caps="ab")
        g.beam((s * .55, 0, 11.4), (s * .55, 0, 12.75), .10, .10, c["steel"])                         # lifting frame
    g.beam((-2.35, 0, 12.75), (2.35, 0, 12.75), .12, .14, c["steel"], caps="ab"); g.block(-2.35, 2.35, -.06, .06, 12.82, 12.88, c["snow"], skip="z")
    for s in (-1, 1): g.beam((s * .17, .42, 1.0), (s * .17, .30, 11.1), .04, .04, c["ink"])
    for i in range(16): g.beam((-.17, .415 - i * .0075, 1.3 + i * .62), (.17, .415 - i * .0075, 1.3 + i * .62), .035, .035, c["ink"])
    g.block(-.22, .22, -.37, -.335, 3.03, 3.47, c["cream"], skip=""); g.panel((0, -.375, 3.25), .30, .30, c["ink"], "-Y")
    return [g.done()]


def gondola(c):
    """The floor of the cab is at z = 0; the grip that holds the cable is at the point 'grip'."""
    g = Geo("gondola", 32)
    lv = [(.70, .60, 0, None), (.92, .82, .12, "ink"), (1.00, .90, .55, "red"), (1.02, .92, .92, "red"), (1.02, .92, 1.0, "cream"), (.98, .88, 1.78, "glass"), (.93, .83, 1.92, "red"), (.70, .60, 2.10, "red")]
    rings = [[(x, y, z) for x, y in rounded(-a, a, -b, b, .26, 2)] for a, b, z, _ in lv]
    for i in range(len(rings) - 1):
        m = lv[i + 1][3]
        for j in range(12):
            l = (j + 1) % 12; f = [V(*rings[i][j]), V(*rings[i][l]), V(*rings[i + 1][l]), V(*rings[i + 1][j])]
            o = (f[0] + f[1]) / 2; o.z = 0
            k = m
            if m == "glass" and j % 3 != 2: k = "red"                    # corner posts between the panes
            g.face(f, c[k], (o.x, o.y, -.8 if i == 0 else .6 if i > 5 else 0))
    g.face([(x, y, 2.10) for x, y, _ in rings[-1]], c["snow"], "+Z"); g.face([(x, y, 0) for x, y, _ in rings[0]], c["ink"], "-Z")
    for s in (-1, 1):
        for zz, w in ((1.40, .5), ):                                     # warm lamp inside
            g.panel((s * 1.012, 0, 1.70), 1.1, .07, c["warm"], (s, 0, .05)); g.panel((0, s * .912, 1.70), 1.2, .07, c["warm"], (0, s, .05))
        g.panel((s * 1.018, 0, .74), .05, 1.05, c["ink"], (s, 0, 0)); g.panel((s * 1.014, 0, 1.42), .06, .66, c["red"], (s, 0, .05))
        for y in (-.42, .42):                                            # ski racks with two pairs of skis
            g.block(*sorted((s * 1.02, s * 1.14)), y - .17, y + .17, .34, .40, c["steel"], skip="x" if s > 0 else "X")
            for t in (-.07, .06): g.beam((s * 1.09, y + t, .40), (s * 1.09, y + t, 1.36), .055, .03, c["must"] if t < 0 else c["ice"], caps="b", up=(s, 0, 0))
    g.block(-.78, .78, -.68, .68, 2.10, 2.22, c["snow"], b=.10, skip="")
    g.beam((-.62, 0, 2.2), (0, 0, 2.52), .09, .09, c["ink"]); g.beam((.62, 0, 2.2), (0, 0, 2.52), .09, .09, c["ink"])
    pts = [(0, 0, 2.48), (.30, 0, 2.95), (.32, 0, 3.7), (.24, 0, 4.12), (.05, 0, 4.28)]
    pipe(g, pts, [.082] * 5, 4, c["ink"], tip=False, phase=.5)
    g.block(-.09, .13, -.26, .26, 4.26, 4.40, c["must"], skip="", b=0); g.block(-.07, .07, -.32, .32, 4.38, 4.50, c["ink"], skip="")
    return [g.done()]


def fence(c):
    g = Geo("fence"); q = rng(3)
    for y in (-1.45, .05):
        g.beam((.02, y, -.1), (.02, y, 1.78 + q.uniform(-.06, .06)), .11, .11, c["wood2"], caps="b"); g.beam((.05, y, 1.25), (.78, y, .0), .08, .08, c["wood3"]); g.block(-.05, .09, y - .07, y + .07, 1.76, 1.84, c["snow"], skip="z")
    for i in range(5):
        z = .34 + i * .31; a, b = q.uniform(-.045, .045), q.uniform(-.045, .045); m = c["wood"] if i % 2 else c["wood2"]
        y1 = 1.5 if i != 3 else .92
        g.beam((-.065, -1.5, z + a), (-.065, y1, z + b), .035, .19, m, caps="ab")
        g.face([(-.09, -1.5, z + a + .098), (-.04, -1.5, z + a + .098), (-.04, y1, z + b + .098), (-.09, y1, z + b + .098)], c["snow"], "+Z")
        g.face([(-.088, -1.5, z + a + .06), (-.088, y1, z + b + .06), (-.09, y1, z + b + .099), (-.09, -1.5, z + a + .099)], c["snow"], "-X")
    n = 6; A, B, C_ = [], [], []                                          # drift behind the wind
    for i in range(n + 1):
        y = -1.5 + 3.0 * i / n; e = 0 if i in (0, n) else 1
        A.append(V(-.62 - .12 * math.sin(i * 1.3) * e, y, 0)); B.append(V(.10, y, .40 + .09 * math.sin(i * 2.1) * e)); C_.append(V(1.0 + .15 * math.sin(i * 1.7) * e, y, 0))
    for i in range(n):
        g.face([A[i], A[i + 1], B[i + 1], B[i]], c["snow2"], (-1, 0, 1)); g.face([B[i], B[i + 1], C_[i + 1], C_[i]], c["snow"], (1, 0, 1))
    for i, t in ((0, -1), (n, 1)): g.face([A[i], B[i], C_[i]], c["snow2"], (0, t, 0))
    return [g.done()]


def mound(c):
    """A drift with a wind-cut crest, 5 m long."""
    nx, ny = 12, 7; P = []
    for i in range(nx + 1):
        row = []; u = i / nx * 2 - 1; w = max(0, 1 - u * u) ** .95 * (1 + .10 * math.sin(i * 1.7)); crest = .18 + .22 * math.sin(i * .8)
        for j in range(ny + 1):
            v = j / ny * 2 - 1; vv = v - crest
            h = max(0, 1 - (vv / (1 - crest if vv > 0 else 1 + crest)) ** 2) ** (.62 if vv > 0 else 1.25)
            row.append(V(2.5 * u, 1.25 * v * (.25 + .75 * w) + .12 * math.sin(i * .9), 1.05 * h * w * (.82 + .18 * math.sin(i * 1.1 + 1))))
        P.append(row)
    g = Geo("mound", 42)
    for i in range(nx):
        for j in range(ny):
            f = [P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]]; f2 = []
            for p in f:
                if all((p - o).length > 1e-3 for o in f2): f2.append(p)
            if len(f2) > 2: g.face(f2, c["snow2"] if j >= ny - 2 else c["snow"], (0, 0, 1))
    return [g.done()]


def tunnel(c):
    """Avalanche gallery: 26 m free inside, 10 m long, pieces join end to end at y = -5 / +5."""
    g = Geo("tunnel"); q = rng(6)
    Y, XL, XR = 5.0, -13.0, 13.0
    under = lambda x: 7.75 - .55 * (x - XL) / (XR - XL); over = lambda x: under(x) + .75
    ys = [-Y, -2.5, 0, 2.5, Y]
    # wall with painted bands and buttress ribs
    for a, b in zip(ys, ys[1:]):
        for z0, z1, m in ((0, .9, "conc3"), (.9, 1.25, "must"), (1.25, 4.2, "conc2"), (4.2, under(XL), "conc")):
            g.face([(XL, a, z0), (XL, b, z0), (XL, b, z1), (XL, a, z1)], c[m], "+X")
    for y in (-2.5, 2.5):
        g.block(XL, XL + .45, y - .4, y + .4, 0, 7.3, c["conc2"], skip="zxZ"); g.block(XL, XL + .46, y - .41, y + .41, .9, 1.25, c["must"], skip="zxZ")
        # ceiling beam and round-cornered column with a warning collar
        g.solid([[(XL, y - .38, under(XL) - .62), (XR + .9, y - .38, under(XR) - .62), (XR + .9, y + .38, under(XR) - .62), (XL, y + .38, under(XL) - .62)]] + [[(XL, y + t, under(XL) - .62), (XR + .9, y + t, under(XR) - .62), (XR + .9, y + t, under(XR + .9) + .02), (XL, y + t, under(XL) + .02)] for t in (-.38, .38)], c["conc3"], (0, y, 7.4))
        x0, x1 = XR, XR + .95
        o = chamfered(x0, x1, y - .48, y + .48, .16); g.prism(o, 0, 6.6, c["conc"], top=None)
        o2 = chamfered(x0 - .012, x1 + .012, y - .492, y + .492, .16)
        for k in range(4): g.prism(o2, .92 + k * .32, .92 + (k + 1) * .32, c["must"] if k % 2 == 0 else c["ink"], top=None)
        g.solid([[(x0 - .0, y - .48, 6.6), (x0 - .55, y - .48, 7.05), (x0 - .55, y + .48, 7.05), (x0, y + .48, 6.6)]] , c["conc"], (x0 + .4, y, 7.5))
    ex = XR + 1.15
    for a, b in zip(ys, ys[1:]):                                         # ceiling and roof in strips
        for x0, x1 in ((XL, -4.5), (-4.5, 4.5), (4.5, XR + .1)):
            g.face([(x0, a, under(x0)), (x1, a, under(x1)), (x1, b, under(x1)), (x0, b, under(x0))], c["conc2"], "-Z")
    # edge beam over the columns, parapet between them
    g.block(XR + .05, ex, -Y, Y, 6.6, 7.80, c["conc"], skip="yYZ"); g.panel((ex + .006, 0, 7.62), 10, .16, c["must"], "+X"); g.panel((XR + .044, 0, 6.72), 10, .14, c["must"], "-X")
    g.block(XR + .22, XR + .72, -Y, Y, 0, .82, c["conc3"], skip="zyY", b=0.0); g.block(XR + .16, XR + .78, -Y, Y, .82, .95, c["snow"], skip="")
    # thick snow on the roof, lower at the open side; the edge is wavy but equal at both ends
    n = 8; w = [0, .10, -.06, .12, .02, -.09, .08, -.04, 0]
    A = [V(XL - 1.3, -Y + 10 * i / n, 8.98) for i in range(n + 1)]; M_ = [V(0, -Y + 10 * i / n, 8.55 + .6 * w[i]) for i in range(n + 1)]; E = [V(ex + .12 + w[i], -Y + 10 * i / n, 7.90 + .3 * w[i]) for i in range(n + 1)]; F = [V(ex + .02 + w[i] * .6, -Y + 10 * i / n, 7.52 - .4 * w[i]) for i in range(n + 1)]
    for i in range(n):
        g.face([A[i], A[i + 1], M_[i + 1], M_[i]], c["snow"], "+Z"); g.face([M_[i], M_[i + 1], E[i + 1], E[i]], c["snow"], "+Z"); g.face([E[i], E[i + 1], F[i + 1], F[i]], c["snow2"], "+X")
        g.face([F[i], F[i + 1], (ex, F[i + 1].y, F[i + 1].z), (ex, F[i].y, F[i].z)], c["snow2"], "-Z")
    for i in range(9):                                                   # icicles
        y = -4.6 + i * 1.12 + q.uniform(-.2, .2); L = q.uniform(.35, 1.0)
        g.lathe([(.09, 0), (0, L)], 4, c["ice"], at=(ex + .0, y, 7.50), axis="-Z")
    # section faces for the first and the last piece; the hill side
    for y, t in ((-Y, -1), (Y, 1)):
        g.face([(XL - 1.3, y, 0), (XL, y, 0), (XL, y, under(XL)), (XL - 1.3, y, over(XL))], c["conc"], (0, t, 0))
        g.face([(XL - 1.3, y, over(XL) - .1), (XL, y, under(XL)), (0, y, under(0)), (XR + .1, y, under(XR + .1)), (XR + .1, y, over(XR)), (0, y, over(0)), (XL - 1.3, y, over(XL))], c["conc"], (0, t, 0))
        g.face([(XR + .05, y, 6.6), (ex, y, 6.6), (ex, y, 7.52), (XR + .1, y, over(XR)), (XR + .05, y, over(XR))], c["conc"], (0, t, 0)); g.face([(XR + .22, y, 0), (XR + .72, y, 0), (XR + .72, y, .82), (XR + .22, y, .82)], c["conc3"], (0, t, 0))
        k = 0 if t < 0 else n
        g.face([(XL - 1.3, y, over(XL)), (0, y, over(0)), (XR + .1, y, over(XR)), (ex, y, 7.52), F[k], E[k], M_[k], A[k]], c["snow2"], (0, t, 0))
    g.face([(XL - 1.3, -Y, 0), (XL - 1.3, Y, 0), (XL - 1.3, Y, 8.98), (XL - 1.3, -Y, 8.98)], c["conc3"], "-X")
    # lamps: two under the roof, a warm line along the wall
    for x in (-5.2, 5.2):
        z = under(x); g.block(x - .28, x + .28, -1.3, 1.3, z - .20, z, c["ink"], skip="Zz"); g.panel((x, 0, z - .20), .44, 2.45, c["lamp"], "-Z")
        for s in (-1, 1): g.panel((x + s * .286, 0, z - .15), 2.4, .08, c["lamp"], (s, 0, 0))
    for y in (-3.75, 0, 3.75):
        L = 1.5 if y == 0 else 1.1
        g.block(XL, XL + .14, y - L / 2 - .05, y + L / 2 + .05, 4.12, 4.36, c["ink"], skip="x"); g.panel((XL + .145, y, 4.24), L, .13, c["warm"], "+X")
    return [g.done()]


def build():
    c = pal()
    return {"pine_a": pine(c, "pine_a", 7.0, 4, 10, 3, 2.05), "pine_b": pine(c, "pine_b", 11.0, 6, 10, 8, 2.75), "rock_a": rock_a(c), "rock_b": rock_b(c), "peak": peak(c), "cabin": cabin(c), "pylon": pylon(c),
            "gondola": gondola(c), "fence": fence(c), "mound": mound(c), "tunnel": tunnel(c)}


def scene(pv):
    s = pv.Stage("snow").load("common", "snow")
    s.road(half=9.5)
    q = rng(9)
    for i in range(48):
        for d in (-11.55, 11.55): s.put("barrier", d, 1 + i * 3.0)
    for i in range(4): s.put("tunnel", 0, 105 + i * 10)
    for x, y, k, rz in ((-170, 420, 1.6, 20), (60, 560, 2.2, 140), (210, 420, 1.7, 80), (-40, 760, 2.6, 250), (-300, 300, 1.8, 60), (330, 300, 1.6, 10)): s.put("peak", x, y, rz, k)
    for i in range(120):
        d = q.choice([-1, 1]); y = 8 + i * 1.5; x = d * (15.5 + abs(q.gauss(0, 14)))
        if d < 0 and 24 < y < 50 and -36 < x: continue
        if d > 0 and 15 < x < 25: continue
        s.put(q.choice(["pine_a", "pine_b", "pine_b"]), x, y, q.uniform(0, 360), q.uniform(.8, 1.25))
    s.put("cabin", -21.5, 35, -62); s.put("rock_b", 15.5, 88, 40); s.put("rock_a", -14.2, 15, 10); s.put("rock_a", 14.5, 27, 200, 1.2); s.put("rock_b", -17.5, 78, 120, 1.1)
    for i in range(6): s.put("mound", -13.4, 22 + i * 13, 88 + q.uniform(-14, 14), q.uniform(.8, 1.2)); s.put("mound", 13.6, 17 + i * 12, 92 + q.uniform(-14, 14), q.uniform(.8, 1.2))
    for i in range(5): s.put("fence", 13.3, 40 + i * 3.0)
    for i in range(3): s.put("pylon", 20, 26 + i * 44)
    from kit import Geo
    g = Geo("cable"); m = mat("cable", "#232c3b")
    for sx in (-1, 1):                                                   # sagging cables between the pylons
        for k in range(3):
            for t in range(8):
                f = lambda u: V(20 + sx * 2.25, 26 + (k + u) * 44, 11.92 - 2.0 * 4 * u * (1 - u)); g.rod(f(t / 8), f((t + 1) / 8), .035, m, 3)
    export({"cable": [g.done()]}, OUT + "cable.glb"); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith("_")]
    s.load(OUT + "cable.glb"); s.put("cable")
    s.put("gondola", 17.75, 26 + 15, z=11.92 - 2.0 * 4 * .34 * .66 - 4.42); s.put("gondola", 22.25, 26 + 31, z=11.92 - 2.0 * 4 * .70 * .30 - 4.42); s.put("gondola", 17.75, 26 + 66, z=11.92 - 2 - 4.42)
    s.put("lamp", -12.7, 52); s.put("lamp", 12.7, 70, 180)
    s.shot(OUT + "scene_snow.png", eye=(0, -8, 3.2), look=(0, 14, 1.9))
