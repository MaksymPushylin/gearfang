"""The workshop behind the player's car: camera at the -Y side looks at +Y.
Everything is darker and duller than a car; the only bright things are the lamps
and the evening behind the half open gate. The middle (radius 3.2 m) stays empty."""
from rocks import *

BAKE = {"room": dict(ao_dist=1.5, ao_rays=48, ao_power=1.0, ao_min=0.22), "platform": dict(ao_dist=0.35)}
POINTS = {"platform": {"car": [(0, 0, 0.22)]}, "room": {"lamps": [(-2.15, 0.1, 3.72), (2.15, 0.1, 3.72), (-2.15, 2.9, 3.72), (2.15, 2.9, 3.72)], "gate": [(0, 5.5, 0.9)]}}
X, Y0, Y1, H, YC = 6.0, -5.5, 5.5, 4.8, -1.9                              # inside of the room; the ceiling starts at YC


def pal():
    M = lambda n, c, r=0.8, **k: mat("g_" + n, c, k.pop("metal", 0.0), r, **k)
    return dict(
        wlo=M("wlo", "#3a4350", 0.7), whi=M("whi", "#5a626d", 0.9), wline=M("wline", "#9a6a35", 0.7), brick=M("brick", "#6a4a40", 0.95), brick2=M("brick2", "#7a564a", 0.95),
        fl=M("fl", "#464a51", 0.62), fl2=M("fl2", "#40444b", 0.62), joint=M("joint", "#2d3036", 0.9), line=M("line", "#a88e42", 0.7), stain=M("stain", "#34373d", 0.35),
        ceil=M("ceil", "#363c46", 0.95), beam=M("beam", "#2a303a", 0.6), steel=M("steel", "#8d97a2", 0.42, metal=0.6), steel2=M("steel2", "#525b67", 0.55, metal=0.4), ink=M("ink", "#1d2128", 0.6),
        wood=M("wood", "#8a6a49", 0.8), wood2=M("wood2", "#6d5239", 0.85), card=M("card", "#94784f", 0.95), card2=M("card2", "#7d6544", 0.95),
        red=M("red", "#98322b", 0.45), red2=M("red2", "#74261f", 0.5), yel=M("yel", "#b8912f", 0.55), teal=M("teal", "#35696b", 0.6), blue=M("blue", "#34566f", 0.6), cream=M("cream", "#b9b09a", 0.8),
        rub=M("rub", "#24272d", 0.92), gun=M("gun", "#6b737d", 0.38, metal=0.8), brass=M("brass", "#a5803f", 0.4, metal=0.8), peg=M("peg", "#2c4a52", 0.9), green=M("green", "#47604a", 0.8),
        tube=M("tube", "#fff3dc", 0.4, emit=1.0), neon=M("neon", "#ffab3d", 0.4, emit=0.9), dusk=M("dusk", "#6f8fb4", 0.3, emit=0.38), dusk2=M("dusk2", "#8a9cbb", 0.3, emit=0.42), led=M("led", "#6fe08a", 0.4, emit=0.9),
        sun=M("sun", "#fff2c4", 0.9, emit=1.0), s0=M("s0", "#ffdc95", 0.9, emit=0.85), s1=M("s1", "#ffc676", 0.9, emit=0.80), s2=M("s2", "#fbab5e", 0.9, emit=0.75),
        s3=M("s3", "#ee8b52", 0.9, emit=0.70), s4=M("s4", "#d36c52", 0.9, emit=0.65), s5=M("s5", "#a5545b", 0.9, emit=0.60), sil=M("sil", "#7c4249", 0.9, emit=0.45), sil2=M("sil2", "#a5524a", 0.9, emit=0.5),
        yard=M("yard", "#9a6a4c", 0.8, emit=0.22), sp0=M("sp0", "#8a6a50", 0.55, emit=0.10), sp1=M("sp1", "#6c5b4e", 0.58, emit=0.05), sp2=M("sp2", "#55504c", 0.6, emit=0.02))


def grid(g, us, vs, put, m, look):
    """A flat wall or floor split into cells: baked shade needs points near the corners."""
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            mm = m(i, j) if callable(m) else m
            if mm is not None:
                g.face([put(us[i], vs[j]), put(us[i + 1], vs[j]), put(us[i + 1], vs[j + 1]), put(us[i], vs[j + 1])], mm, look)


XS = [-6, -5.55, -5.05, -4.4, -3.6, -2.6, -1.3, 0, 1.3, 2.6, 3.6, 4.4, 5.05, 5.55, 6]
YS = [-5.5, -4.7, -3.8, -2.85, -1.9, -0.9, 0.1, 1.1, 2.1, 3.0, 3.8, 4.5, 5.05, 5.5]
ZS = [0, 0.35, 1.25, 1.36, 2.8, 4.3, 4.8]


def shell(g, c):
    grid(g, XS, YS, lambda a, b: (a, b, 0), c["fl"], "+Z")
    row = lambda i, j: c["wlo"] if j < 2 else c["wline"] if j == 2 else c["whi"]
    for s in (-1, 1):
        grid(g, YS, ZS, lambda a, b: (s * X, a, b), row, (-s, 0, 0))
        g.block(min(s * X, s * (X + 0.28)), max(s * X, s * (X + 0.28)), Y0 - 0.001, YC, 0, H, c["whi"], skip="zY" + ("X" if s < 0 else "x"), y=c["beam"], Z=c["beam"])
        bx = [x for x in XS if (x <= -2.6 if s < 0 else x >= 2.6)]
        grid(g, bx, ZS, lambda a, b: (a, Y1, b), row, "-Y")
        for y in (YC, 1.6):                                              # pilasters carry the beams
            for (z0, z1), m in zip(((0, 1.25), (1.25, 1.36), (1.36, 4.4)), ("wlo", "wline", "whi")):
                g.block(*sorted((s * X, s * (X - 0.2))), y - 0.22, y + 0.22, z0, z1, c[m], skip="zZ" + ("x" if s < 0 else "X"))
    grid(g, [-2.6, 0, 2.6], [3.4, 4.3, 4.8], lambda a, b: (a, Y1, b), c["whi"], "-Y")
    grid(g, [-6, -5.5, -3.6, -1.3, 1.3, 3.6, 5.5, 6], [YC, -0.9, 0.1, 1.6, 3.0, 4.5, 5.5], lambda a, b: (a, b, H), c["ceil"], "-Z")
    # bare bricks where the plaster fell off
    q = rng(3)
    for s, y, z, k in ((-1, 0.0, 2.75, 9), (1, -3.9, 3.35, 8), (0, -5.2, 3.75, 7), (0, 3.6, 3.95, 6)):
        for i in range(k):
            a, b = (i % 3 + (0.5 if (i // 3) % 2 else 0) + q.uniform(-.05, .05)) * 0.30, (i // 3) * 0.135
            m = c["brick"] if q.random() < 0.6 else c["brick2"]
            if s: g.panel((s * (X - 0.012), y + a, z + b), 0.27, 0.11, m, (-s, 0, 0))
            else: g.panel((y + a, Y1 - 0.012, z + b), 0.27, 0.11, m, "-Y")
    # slab joints, painted bay, stains
    F = lambda x0, x1, y0, y1, m, z=0.004: g.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], c[m], "+Z")
    for x in (-3.9, 3.9): F(x - 0.02, x + 0.02, Y0, Y1, "joint")
    for y in (-3.6, 3.55): F(-X, X, y - 0.02, y + 0.02, "joint")
    for s in (-1, 1):
        F(*sorted((s * 3.52, s * 3.60)), -5.2, 4.3, "line", 0.008)
        for k in range(5): F(*sorted((s * 3.60, s * 3.84)), -4.9 + k * 0.42, -4.78 + k * 0.42, "line", 0.008)
    n = 40
    for i in range(n):                                                   # dashed ring around the turntable
        if i % 2: continue
        a, b = TAU * i / n, TAU * (i + 1) / n
        g.face([(3.20 * math.cos(a), 3.20 * math.sin(a), .008), (3.28 * math.cos(a), 3.28 * math.sin(a), .008), (3.28 * math.cos(b), 3.28 * math.sin(b), .008), (3.20 * math.cos(b), 3.20 * math.sin(b), .008)], c["line"], "+Z")
    for x, y, r, sd in ((-4.35, -4.55, 0.42, 1), (4.2, -1.1, 0.30, 2), (3.95, 3.9, 0.36, 5), (-3.95, 1.2, 0.26, 7)):
        g.face([(x + p[0], y + p[1], 0.006) for p in ring(9, r, 0, sd, 0.22, 0.7)], c["stain"], "+Z")
    # light that comes in under the gate
    for (ya, wa, yb, wb), m in zip(((5.5, 2.45, 4.75, 2.62), (4.75, 2.62, 4.0, 2.80), (4.0, 2.80, 3.25, 3.0)), ("sp0", "sp1", "sp2")):
        g.face([(-wa, ya, .010), (wa, ya, .010), (wb, yb, .010), (-wb, yb, .010)], c[m], "+Z")


def overhead(g, c):
    for y in (YC, 1.6):                                                  # I-beams
        g.block(-X, X, y - 0.15, y + 0.15, 4.40, 4.45, c["beam"], skip="xXZ" if y < 0 else "xX")
        g.block(-X, X, y - 0.035, y + 0.035, 4.45, 4.8, c["beam"], skip="zZxX")
    g.block(-X - 0.28, X + 0.28, YC - 0.17, YC - 0.03, 4.72, 5.05, c["beam"], skip="")
    for x in (-4.1, -1.35, 1.35, 4.1):
        g.block(x - 0.06, x + 0.06, YC, Y1, 4.62, 4.8, c["beam"], skip="yYZ")
    # air duct on the right, two pipes on the left
    pts = [(4.75, YC - 0.05, 4.02), (4.75, Y1, 4.02)]
    with g.at(Matrix.Translation((4.75, YC - 0.2, 4.02)) @ Matrix.Rotation(-math.pi / 2, 4, "X")):
        L = Y1 - YC + 0.2
        g.lathe([(0.20, 0.03), (0.25, 0)] + [(0.25, L)], 10, [c["ink"], c["steel2"]])
        for k in range(4):
            g.lathe([(0.25, 0.75 + k * 1.75), (0.275, 0.77 + k * 1.75), (0.275, 0.83 + k * 1.75), (0.25, 0.85 + k * 1.75)], 10, c["steel"])
        g.lathe([(0, 0.035), (0.21, 0.035)], 10, c["ink"])
    g.block(4.55, 4.95, 0.7, 1.1, 3.60, 3.86, c["steel2"], skip="Z", z=c["ink"])
    for x, z, r, m in ((-5.72, 4.22, 0.065, "steel2"), (-5.76, 4.02, 0.045, "red2"), (-5.70, 3.86, 0.03, "brass")):
        g.rod((x, Y0, z), (x, Y1, z), r, c[m], 6)
    g.rod((-5.72, 4.2, 4.22), (-5.72, 4.2, 0.0), 0.065, c["steel2"], 6)
    for y in (-4.4, -2.6, -0.4, 2.6, 4.7):
        g.block(-X, -5.62, y - 0.03, y + 0.03, 3.80, 4.30, c["ink"], skip="x")


def lamps(g, c):
    for x, y, z in POINTS["room"]["lamps"]:                              # hanging tubes over the car
        L = 0.95
        prof = [(-0.15, 0.0), (0.15, 0.0), (0.07, 0.10), (-0.07, 0.10)]
        g.plate([(x + a, z + b) for a, b in prof], y - L, y + L, c["ink"], "XZ")
        for dx in (-0.065, 0.065):
            g.loft([[(x + dx + 0.028 * math.cos(a), yy, z - 0.028 + 0.028 * math.sin(a)) for a in (math.pi, 1.33 * math.pi, 1.67 * math.pi, TAU)] for yy in (y - L + 0.06, y + L - 0.06)], c["tube"], caps="ab")
        for yy in (y - L * 0.7, y + L * 0.7):
            g.beam((x, yy, z + 0.1), (x, yy, 4.8), 0.018, 0.018, c["steel2"])
    # work lamp cable swags between the beams
    for (a, b, sag) in (((-2.15, 1.05, 3.84), (-2.15, 1.95, 3.84), 0.12), ((2.15, 1.05, 3.84), (2.15, 1.95, 3.84), 0.12), ((-5.6, 4.55, 3.1), (-2.15, 3.85, 3.84), 0.42), ((2.15, 3.85, 3.84), (4.7, 4.9, 4.0), 0.3)):
        a, b = Vector(a), Vector(b); prev = a
        for i in range(1, 6):
            t = i / 5; p = a.lerp(b, t); p.z -= sag * 4 * t * (1 - t)
            g.rod(prev, p, 0.014, c["ink"], 3); prev = p


def gate(g, c):
    W, y = 2.6, Y1
    # the evening outside: bands of light, a low sun, dark roofs
    ys = 8.3
    zs = [0, 0.24, 0.52, 0.86, 1.28, 1.80, 2.7]
    for i in range(6):
        g.face([(-5.4, ys, zs[i]), (5.4, ys, zs[i]), (5.4, ys, zs[i + 1]), (-5.4, ys, zs[i + 1])], c["s%d" % i], "-Y")
        for s in (-1, 1):
            g.face([(s * 5.4, ys, zs[i]), (s * 5.4, ys, zs[i + 1]), (s * 5.4, y, zs[i + 1]), (s * 5.4, y, zs[i])], c["s%d" % i], (-s, 0, 0))
    sun = [(1.15 + 0.52 * math.cos(a * math.pi / 9), ys - 0.03, max(0.0, 0.30 + 0.52 * math.sin(a * math.pi / 9))) for a in range(-3, 13)]
    g.face(sun, c["sun"], "-Y")
    roofs = [(-5.4, 0.30), (-4.3, 0.30), (-4.3, 0.62), (-3.5, 0.62), (-3.5, 0.34), (-2.7, 0.34), (-2.25, 0.55), (-1.8, 0.34), (-1.1, 0.34), (-1.1, 0.46), (-0.1, 0.46), (-0.1, 0.24), (1.9, 0.24), (1.9, 0.52), (2.9, 0.52), (2.9, 0.36), (3.7, 0.36), (4.1, 0.72), (4.5, 0.36), (5.4, 0.36)]
    for a, b in zip(roofs, roofs[1:]):
        if abs(a[0] - b[0]) > 1e-6:
            g.face([(a[0], ys - 0.06, 0), (b[0], ys - 0.06, 0), (b[0], ys - 0.06, b[1]), (a[0], ys - 0.06, a[1])], c["sil"], "-Y")
    for x, h in ((-3.0, 1.35), (0.35, 1.1), (3.3, 1.5)):                 # masts
        g.panel((x, ys - 0.05, h / 2), 0.035, h, c["sil"], "-Y"); g.panel((x, ys - 0.05, h - 0.12), 0.34, 0.03, c["sil"], "-Y")
    g.face([(-5.4, y, 0), (5.4, y, 0), (5.4, ys, 0), (-5.4, ys, 0)], c["yard"], "+Z")
    # reveal, posts, curtain, roll box
    for s in (-1, 1):
        g.face([(s * W, y, 0), (s * W, y + 0.3, 0), (s * W, y + 0.3, 3.4), (s * W, y, 3.4)], c["sp0"], (-s, 0, 0))
        g.block(s * W - 0.13, s * W + 0.13, y - 0.17, y, 0.75, 3.45, c["steel2"], skip="zY")
        for k in range(5):
            g.block(s * W - 0.14, s * W + 0.14, y - 0.18, y, k * 0.15, (k + 1) * 0.15, c["yel"] if k % 2 == 0 else c["ink"], skip="zYZ" if k < 4 else "zY")
    n, z0, z1 = 9, 1.80, 3.42
    for i in range(n):
        a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
        for p, q in (((y - 0.03, a), (y - 0.085, (a + b) / 2)), ((y - 0.085, (a + b) / 2), (y - 0.03, b))):
            g.face([(-W + 0.1, p[0], p[1]), (W - 0.1, p[0], p[1]), (W - 0.1, q[0], q[1]), (-W + 0.1, q[0], q[1])], c["steel2"], "-Y")
    k = 14
    for i in range(k):                                                   # striped lower edge
        a, b = -W + 0.1 + (2 * W - 0.2) * i / k, -W + 0.1 + (2 * W - 0.2) * (i + 1) / k
        g.face([(a, y - 0.10, 1.66), (b, y - 0.10, 1.66), (b, y - 0.10, 1.80), (a, y - 0.10, 1.80)], c["yel"] if i % 2 == 0 else c["ink"], "-Y")
    g.face([(-W + 0.1, y - 0.10, 1.66), (W - 0.1, y - 0.10, 1.66), (W - 0.1, y + 0.02, 1.66), (-W + 0.1, y + 0.02, 1.66)], c["sp0"], "-Z")
    g.face([(-W + 0.1, y - 0.10, 1.80), (W - 0.1, y - 0.10, 1.80), (W - 0.1, y - 0.03, 1.80), (-W + 0.1, y - 0.03, 1.80)], c["ink"], "+Z")
    g.plate([(y, 3.36), (y - 0.36, 3.36), (y - 0.50, 3.50), (y - 0.50, 3.80), (y - 0.36, 3.94), (y, 3.94)], -W - 0.2, W + 0.2, c["steel2"], "YZ")
    for x in (-1.6, 1.6): g.block(x - 0.05, x + 0.05, y - 0.53, y, 3.34, 3.97, c["ink"], skip="Y")
    g.block(W - 0.02, W + 0.34, y - 0.44, y - 0.06, 3.46, 3.80, c["red2"], skip="Y", b=0.0)      # motor
    g.rod((W + 0.24, y - 0.24, 3.46), (W + 0.24, y - 0.24, 1.2), 0.012, c["steel"], 3)


# ---- furniture: its back is at local y = 0, the front looks at -Y
def chest(g, c, w, d, h, rows, m="red", m2="red2", top=None):
    for sx in (-1, 1):
        for sy in (0.12, d - 0.12):
            g.block(sx * (w / 2 - 0.1) - .02, sx * (w / 2 - 0.1) + .02, -sy - .05, -sy + .05, 0, 0.12, c["rub"], skip="zZY")
    g.block(-w / 2, w / 2, -d, 0, 0.12, h, c[m], skip="Y", b=0.025)
    g.panel((0, -d - 0.004, (0.18 + h - 0.05) / 2), w - 0.10, h - 0.05 - 0.18, c["ink"], "-Y")
    z = 0.19; H_ = h - 0.06 - z
    for i, k in enumerate(rows):
        dz = H_ * k / sum(rows)
        g.block(-w / 2 + 0.065, w / 2 - 0.065, -d - 0.022, -d, z + 0.008, z + dz - 0.008, c[m], skip="Yz")
        g.block(-w / 2 + 0.16, w / 2 - 0.16, -d - 0.042, -d - 0.022, z + dz - 0.045, z + dz - 0.022, c["steel"], skip="Y")
        z += dz
    if top: g.block(-w / 2 + 0.02, w / 2 - 0.02, -d + 0.02, -0.02, h, h + 0.02, c[top], skip="zY")


def carton(g, c, q, x, y, z, w, d, h, m=None):
    m = m or q.choice(["card", "card2", "card", "blue", "green", "cream", "red2"])
    with g.at(move(x, y, z, q.uniform(-6, 6))):
        g.block(-w / 2, w / 2, -d / 2, d / 2, 0, h, c[m], skip="zY")
        if m.startswith("card"): g.panel((0, -d / 2 - 0.004, h / 2), w * 0.16, h, c["cream"], "-Y")
        else: g.panel((0, -d / 2 - 0.004, h * 0.55), w * 0.6, h * 0.35, c["cream"], "-Y")


def can(g, c, x, y, z, m, s=1.0):
    g.block(x - 0.075 * s, x + 0.075 * s, y - 0.05 * s, y + 0.05 * s, z, z + 0.24 * s, c[m], skip="zY")
    g.block(x + 0.015 * s, x + 0.055 * s, y - 0.02, y + 0.02, z + 0.24 * s, z + 0.28 * s, c["ink"], skip="zYX"); g.panel((x, y - .051 * s, z + .12 * s), .11 * s, .10 * s, c["cream" if m != "cream" else "wline"], "-Y")


def shelves(g, c, w, d, h, n, seed):
    q = rng(seed)
    for sx in (-1, 1):
        for y in (-0.03, -d + 0.03):
            g.beam((sx * (w / 2 - 0.025), y, 0), (sx * (w / 2 - 0.025), y, h), 0.05, 0.05, c["steel2"], caps="b")
        g.beam((sx * (w / 2 - 0.025), -0.03, h * .1), (sx * (w / 2 - 0.025), -d + 0.03, h * .45), 0.02, 0.03, c["steel2"])
    for i in range(n):
        z = 0.16 + (h - 0.24) * i / (n - 1)
        g.block(-w / 2, w / 2, -d, 0, z, z + 0.035, c["steel2"], skip="Y")
        gap = (h - 0.24) / (n - 1) - 0.08
        x = -w / 2 + 0.12
        while x < w / 2 - 0.2:
            k = q.random()
            if i == n - 1 and k < 0.35: x += 0.3; continue
            if k < 0.52:
                a, b = q.uniform(0.22, 0.42), q.uniform(0.16, max(0.18, gap * 0.85))
                if x + a > w / 2 - 0.05: break
                carton(g, c, q, x + a / 2, -d * 0.52, z + 0.035, a, d * 0.7, b); x += a + 0.05
            elif k < 0.78:
                for _ in range(q.choice([1, 2, 2])):
                    if x > w / 2 - 0.2: break
                    can(g, c, x + 0.08, -d * 0.62 + q.uniform(-.04, .04), z + 0.035, q.choice(["blue", "yel", "red", "cream", "teal"]), min(1.0, gap / 0.30)); x += 0.19
            else:
                r = 0.085
                g.lathe([(r, 0), (r, 0.15), (r * 0.8, 0.17), (0, 0.17)], 8, [c[q.choice(["yel", "blue", "gun"])], c["ink"], c["gun"]], at=(x + r, -d * 0.6, z + 0.035)); x += 0.24


def bench(g, c):
    w, d, h = 3.1, 0.78, 0.92
    for i in range(3):                                                   # thick planks
        g.block(-w / 2 + (i == 1) * 0.02, w / 2 - (i == 2) * 0.03, -d + i * d / 3 + 0.004, -d + (i + 1) * d / 3 - 0.004, h - 0.075, h, c["wood"] if i != 1 else c["wood2"], skip="z" if i else "")
    g.block(-w / 2 + 0.05, w / 2 - 0.05, -d + 0.05, -0.02, h - 0.17, h - 0.075, c["steel2"], skip="ZY")
    for x in (-w / 2 + 0.1, 0.35, w / 2 - 0.1):
        for y in (-d + 0.09, -0.08):
            g.beam((x, y, 0), (x, y, h - 0.17), 0.075, 0.075, c["steel2"])
    g.block(-w / 2 + 0.08, 0.35, -d + 0.1, -0.06, 0.22, 0.26, c["wood2"], skip="Y")
    q = rng(21)
    for x, a, b in ((-1.22, 0.42, 0.34), (-0.72, 0.36, 0.26), (-0.28, 0.30, 0.38), (0.10, 0.26, 0.2)):
        carton(g, c, q, x, -0.42, 0.26, a, 0.44, b)
    with g.at(move(0.95, -0.05, 0.02)):                                  # drawers below the right half
        g.block(-0.52, 0.52, -d + 0.12, 0, 0.0, h - 0.2, c["blue"], skip="Y")
        for i in range(3):
            z = 0.06 + i * 0.215
            g.block(-0.47, 0.47, -d + 0.10, -d + 0.12, z, z + 0.195, c["blue"], skip="Y"); g.block(-0.16, 0.16, -d + 0.07, -d + 0.10, z + 0.12, z + 0.145, c["steel"], skip="Y")
    # on top: vice, tool case, jars, a gear and a desk lamp
    with g.at(move(1.18, -d + 0.20, h, rz=14)):
        g.lathe([(0.13, 0), (0.13, 0.03), (0.08, 0.05), (0.07, 0.10)], 8, c["teal"])
        g.block(-0.085, 0.085, -0.10, 0.22, 0.10, 0.17, c["teal"], b=0.02, skip="")
        for y0, y1 in ((0.00, 0.08), (-0.20, -0.11)):
            g.block(-0.11, 0.11, y0, y1, 0.15, 0.29, c["teal"], b=0.015, skip="")
            g.block(-0.115, 0.115, y0 + (0 if y0 == 0 else 0.07), y0 + (0.02 if y0 == 0 else 0.09), 0.23, 0.295, c["steel"], skip="z")
        g.block(-0.05, 0.05, -0.20, 0.0, 0.11, 0.16, c["steel"], skip="")
        g.rod((0, -0.20, 0.135), (0, -0.34, 0.135), 0.022, c["steel"], 6, caps="b"); g.rod((-0.12, -0.32, 0.10), (0.12, -0.32, 0.17), 0.011, c["steel"], 5, caps="ab")
    with g.at(move(-1.0, -0.40, h, rz=-8)):
        g.block(-0.27, 0.27, -0.13, 0.13, 0, 0.19, c["red"], b=0.02); g.block(-0.275, 0.275, -0.135, 0.135, 0.115, 0.135, c["ink"], skip="zZ")
        g.beam((-0.13, 0, 0.19), (-0.10, 0, 0.27), .02, .02, c["ink"]); g.beam((0.13, 0, 0.19), (0.10, 0, 0.27), .02, .02, c["ink"]); g.beam((-0.11, 0, 0.27), (0.11, 0, 0.27), .03, .03, c["ink"], caps="ab")
    for x, y, r, k, m in ((-0.42, -0.24, 0.05, 0.13, "brass"), (-0.28, -0.20, 0.045, 0.17, "blue"), (0.12, -0.22, 0.06, 0.11, "cream")):
        g.lathe([(r, 0), (r, k), (0, k + .01)], 7, [c[m], c["steel"]], at=(x, y, h))
    cog(g, c["gun"], (0.02, -0.50, h), 0.16, 0.05, 7, axis="Z", hole=c["ink"])
    g.lathe([(0.08, 0), (0.08, 0.02), (0, 0.02)], 8, c["ink"], at=(0.52, -0.16, h))
    g.beam((0.52, -0.16, h), (0.44, -0.14, h + 0.34), .018, .018, c["ink"]); g.beam((0.44, -0.14, h + 0.34), (0.62, -0.34, h + 0.54), .018, .018, c["ink"])
    with g.at(move(0.64, -0.37, h + 0.51, rx=-28, ry=16)):
        g.lathe([(0.10, -0.05), (0.04, 0.06), (0, 0.07)], 8, c["yel"]); g.lathe([(0, -0.045), (0.09, -0.045)], 8, c["tube"], at=(0, 0, 0), axis="Z")


def cog(g, m, at, r, t, teeth, axis="Z", hole=None):
    """A gear wheel with trapezoid teeth."""
    pts = []
    for i in range(teeth):
        for k, rr in ((0.0, .80), (0.18, 1.0), (0.45, 1.0), (0.63, .80)):
            a = TAU * (i + k) / teeth; pts.append((r * rr * math.cos(a), r * rr * math.sin(a)))
    rot = {"Z": Matrix.Identity(4), "-Y": Matrix.Rotation(math.pi / 2, 4, "X"), "X": Matrix.Rotation(math.pi / 2, 4, "Y")}[axis]
    with g.at(Matrix.Translation(at) @ rot):
        g.plate(pts, 0, t, m, "XY", back=None)
        if hole: g.face([(0.3 * r * math.cos(TAU * i / 8), 0.3 * r * math.sin(TAU * i / 8), t + 0.003) for i in range(8)], hole, "+Z")


def tools(g, c):
    """The board above the bench: every tool has its place."""
    w, z0, z1 = 3.0, 1.38, 2.62
    g.block(-w / 2, w / 2, -0.035, 0, z0, z1, c["peg"], skip="Y")
    for a, b, p, q in ((-w / 2, w / 2, z0 - .03, z0), (-w / 2, w / 2, z1, z1 + .03), (-w / 2 - .03, -w / 2, z0 - .03, z1 + .03), (w / 2, w / 2 + .03, z0 - .03, z1 + .03)):
        g.block(a, b, -0.05, 0, p, q, c["wood2"], skip="Y")
    P = lambda pts, m, t=0.022: g.face([(a, -0.037 - t, b) for a, b in pts], c[m], "-Y")
    R = lambda x, z, w_, h_, m, t=0.022: g.block(x - w_ / 2, x + w_ / 2, -0.037 - t, -0.037, z - h_ / 2, z + h_ / 2, c[m], skip="Y")
    for i in range(6):                                                   # spanners, big to small
        x, L = -1.36 + i * 0.125, 0.52 - i * 0.05
        t = z1 - 0.10
        k = 0.052 - i * 0.004
        P([(x - k, t), (x - k * 1.1, t - .06), (x - k * .45, t - .11), (x - k * .4, t - L), (x + k * .4, t - L), (x + k * .45, t - .11), (x + k * 1.1, t - .06), (x + k, t), (x + k * .4, t), (x + k * .35, t - .045), (x - k * .35, t - .045), (x - k * .4, t)], "steel")
        g.lathe([(k * .95, .022), (0, .022)], 6, c["steel"], at=(x, -0.037, t - L), axis="-Y")
    for i, m in enumerate(("yel", "red", "yel", "red", "teal")):         # screwdrivers
        x, L = -0.50 + i * 0.10, 0.20 + 0.02 * (i % 3)
        R(x, z1 - 0.17, 0.036, 0.13, m, 0.035); R(x, z1 - 0.235 - L / 2, 0.014, L, "steel", 0.014)
    # hammer, mallet, pliers, saw, square, tape
    R(0.16, z1 - 0.33, 0.032, 0.40, "wood"); P([(0.04, z1 - .17), (0.05, z1 - .08), (0.21, z1 - .08), (0.29, z1 - .12), (0.29, z1 - .15), (0.21, z1 - .17)], "gun", 0.05)
    R(0.42, z1 - 0.36, 0.032, 0.36, "wood"); g.block(0.33, 0.51, -0.105, -0.037, z1 - 0.20, z1 - 0.08, c["rub"], skip="Y")
    for s in (-1, 1):
        P([(0.68 + s * 0.012, z1 - .22), (0.68 + s * .05, z1 - .28), (0.68 + s * .075, z1 - .46), (0.68 + s * .045, z1 - .46), (0.68 + s * .012, z1 - .30)][::s], "red")
        P([(0.68, z1 - .08), (0.68 + s * .032, z1 - .14), (0.68 + s * .03, z1 - .22), (0.68, z1 - .24)][::s], "gun")
    P([(0.86, z1 - .10), (0.90, z1 - .24), (1.38, z1 - .17), (1.38, z1 - .10)], "steel", 0.010); R(0.90, z1 - .17, 0.10, 0.17, "wood", 0.03)
    # lower row: sockets on a rail, spray cans on a small shelf, a hose reel
    g.block(-1.42, -0.35, -0.06, -0.035, z0 + 0.34, z0 + 0.37, c["ink"], skip="Y")
    for i in range(7):
        r = 0.020 + 0.0035 * i
        g.lathe([(r, 0), (r, 0.06 + .004 * i), (0, 0.06 + .004 * i)], 5, c["gun"], at=(-1.36 + i * 0.145, -0.09, z0 + 0.29 - .004 * i))
    g.block(-1.42, 0.30, -0.18, -0.035, z0 + 0.03, z0 + 0.05, c["wood2"], skip="Y")
    for i, m in enumerate(("red", "teal", "cream", "yel", "blue", "red2")):
        g.lathe([(0.038, 0), (0.038, 0.15), (0.020, 0.18), (0, 0.21)], 6, [c[m], c["steel"], c["ink"]], at=(-1.33 + i * 0.115 + (0.35 if i > 4 else 0), -0.105, z0 + 0.05))
    for k in range(2):                                                   # coiled hoses
        n, R0 = 10, 0.21 - k * 0.055
        g.lathe([(R0 + .024, .0), (R0, .024), (R0 - .024, .0)], n, c["yel"] if k == 0 else c["blue"], at=(1.12, -0.07 - k * .01, z0 + 0.34), axis="-Y")
    R(0.62, z0 + 0.34, 0.42, 0.44, "cream", 0.008); R(0.62, z0 + 0.42, 0.34, 0.16, "teal", 0.012); R(0.62, z0 + 0.24, 0.34, 0.05, "wline", 0.012)


def wheel(g, c, at, look, r=0.33, w=0.24, rim="gun", n=10, spokes=5, turn=0.0):
    """A wheel hung with its face towards `look`."""
    q = Vector(look).to_track_quat("Z", "Y").to_matrix().to_4x4()
    with g.at(Matrix.Translation(at) @ q @ Matrix.Rotation(turn, 4, "Z")):
        k = r * 0.66
        g.lathe([(r, -w / 2 + .045), (r, w / 2 - .045), (r - .045, w / 2), (k + .015, w / 2 - .008), (k - .012, w / 2 - .03), (0, w / 2 - .11)], n,
                [c["rub"], c["rub"], c["rub"], c[rim], c["ink"]], phase=0.5)
        for i in range(spokes):
            a = TAU * i / spokes; d, e = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
            z1, z2 = w / 2 - .045, w / 2 - .022
            A, B = d * .03 - e * .042, d * .03 + e * .042
            C_, D = d * (k - .005) + e * .026, d * (k - .005) - e * .026
            up = lambda p, z: p + V(0, 0, z)
            g.face([up(A, z1), up(D, z2), up(C_, z2), up(B, z1)], c[rim], "+Z")
            for p, s in ((A, -1), (B, 1)):
                o = D if s < 0 else C_
                g.face([up(p, z1), up(o, z2), up(o, z2 - .06), up(p, z1 - .06)], c["steel2"], q.to_3x3().inverted() @ (q.to_3x3() @ (e * s)))
        g.lathe([(.06, w / 2 - .05), (.05, w / 2 - .03), (0, w / 2 - .03)], 6, c["ink"])


def tyre_rack(g, c):
    """Local front is -Y: four wheels to show above, spare tyres below."""
    w, d, h = 3.3, 0.42, 2.35
    for x in (-w / 2, 0, w / 2):
        for y in (-0.03, -d):
            g.beam((x, y, 0), (x, y, h), 0.055, 0.055, c["steel2"], caps="b")
    for z in (0.20, 0.98):
        for y in (-0.09, -d + 0.02):
            g.beam((-w / 2, y, z), (w / 2, y, z), 0.05, 0.05, c["yel"] if y < -.1 else c["steel2"])
    q = rng(8)
    x = -w / 2 + 0.20
    while x < w / 2 - 0.12:                                              # standing side by side, treads to the viewer
        if abs(x) > 0.16:
            r = q.choice([0.33, 0.35, 0.36])
            with g.at(Matrix.Translation((x, -d / 2 + .01, 0.17 + r)) @ Matrix.Rotation(math.pi / 2, 4, "Y")):
                g.lathe([(r - .06, -.105), (r, -.07), (r, .07), (r - .06, .105)], 6, c["rub"], arc=(130, 335), caps="ab")
        x += 0.236
    for i in range(4):
        wheel(g, c, (-w / 2 + 0.44 + i * 0.807, -d / 2 - .06, 0.98 + 0.345), (0, -1, 0.10), 0.34, 0.24, ["gun", "brass", "steel", "red2"][i], turn=i * 0.4)
    for z in (1.78,):
        g.block(-w / 2, w / 2, -d, 0, z, z + 0.035, c["steel2"], skip="Y")
    # rims and boxes on the top shelf
    for i, m in enumerate(("steel", "gun", "brass")):
        g.lathe([(0.23, 0), (0.23, .094)] + ([(.17, .04), (0, .04)] if i == 2 else []), 9, [c[m], c[m], c["ink"]], at=(-1.25, -0.24, 1.815 + i * 0.090))
    b = rng(4)
    for x, a, k, m in ((-0.72, .42, .30, "card"), (-0.26, .34, .22, "card2"), (0.30, .46, .34, "blue"), (0.80, .34, .26, "card"), (1.26, .40, .40, "card2")):
        carton(g, c, b, x, -0.22, 1.815, a, 0.34, k, m)


def lift(g, c):
    """A two-post lift folded against the wall: posts side by side, arms up."""
    for x, s in ((-0.62, 1), (0.62, -1)):
        g.block(x - 0.30, x + 0.30, -0.58, 0, 0, 0.03, c["steel2"], skip="zY")
        g.block(x - 0.17, x + 0.17, -0.36, -0.04, 0.03, 3.05, c["teal"], skip="zY", b=0.03)
        g.panel((x, -0.364, 1.65), 0.10, 2.5, c["ink"], "-Y")
        g.block(x - 0.21, x + 0.21, -0.46, -0.30, 0.55, 1.25, c["yel"], skip="Y", b=0.0)
        for k in (-1, 1):                                                # arms folded upwards
            a = Vector((x + k * 0.12, -0.52, 0.68)); b = Vector((x + k * 0.23, -0.44, 1.85))
            g.beam(a, b, 0.11, 0.10, c["yel"], caps="ab", w2=0.075, h2=0.075); g.beam(b - (b - a) * .15, b + (b - a) * .28, 0.055, 0.055, c["steel"], caps="b")
            p = b + (b - a) * .28
            g.lathe([(.07, 0), (.07, .05), (0, .05)], 7, [c["rub"], c["rub"]], at=p - V(0, .02, .02), axis="-Y")
        for i in (0, 2):
            g.panel((x, -0.465, 0.63 + i * 0.17), 0.36, 0.07, c["ink"], "-Y")
    g.block(-0.80, 0.80, -0.30, -0.10, 3.05, 3.17, c["teal"], skip="Y")
    with g.at(move(0.62, -0.37, 1.95)):
        g.block(-0.13, 0.13, -0.10, 0, 0, 0.32, c["cream"], skip="Y"); g.panel((-.05, -.102, .22), .05, .05, c["led"], "-Y"); g.panel((.05, -.102, .22), .05, .05, c["red"], "-Y")


def engine(g, c):
    """A V8 on a wheeled stand; its front (pulleys) looks at -Y."""
    # stand
    for x in (-0.36, 0.36): g.beam((x, -0.62, 0.10), (x, 0.55, 0.10), 0.07, 0.07, c["red"], caps="ab")
    g.beam((-0.36, 0.52, 0.10), (0.36, 0.52, 0.10), 0.07, 0.07, c["red"]); g.beam((0, 0.52, 0.1), (0, 0.52, 0.98), 0.10, 0.10, c["red"], caps="b")
    g.beam((0, -0.2, 0.10), (0, 0.50, 0.62), 0.05, 0.05, c["red"]); g.beam((-0.36, -0.2, 0.10), (0.36, -0.2, 0.10), 0.06, 0.06, c["red"])
    for x in (-0.36, 0.36):
        for y in (-0.58, 0.52): g.lathe([(0.05, -.02), (.05, .02)], 7, c["rub"], at=(x, y, 0.05), axis="X", caps="ab")
    g.block(-0.20, 0.20, 0.40, 0.46, 0.68, 1.02, c["steel2"], skip="")
    with g.at(move(0, 0, 0.88)):
        ya, yb = -0.40, 0.38
        g.plate([(-0.20, -0.22), (0.20, -0.22), (0.25, 0.02), (0.36, 0.22), (0.13, 0.34), (0, 0.18), (-0.13, 0.34), (-0.36, 0.22), (-0.25, 0.02)], ya, yb, c["steel2"], "XZ")
        g.plate([(-0.19, -0.34), (0.19, -0.34), (0.23, -0.22), (-0.23, -0.22)], ya + .06, yb - .06, c["ink"], "XZ")
        for s in (-1, 1):                                                # heads, ribbed covers, headers
            with g.at(move(s * 0.275, 0, 0.30, ry=s * 45)):
                g.block(-0.12, 0.12, ya + .02, yb - .02, -0.03, 0.10, c["steel"], skip="")
                g.block(-0.095, 0.095, ya + .05, yb - .05, 0.10, 0.19, c["red"], b=0.025)
                for k in range(3): g.block(-0.06 + k * .045, -0.035 + k * .045, ya + .10, yb - .10, 0.19, 0.205, c["steel"])
            for k in range(4):
                y = ya + 0.12 + k * 0.18
                a, b, e = V(s * 0.34, y, 0.17), V(s * 0.47, y, 0.06), V(s * 0.41, y + (0.30 - k * 0.10), -0.20)
                pipe(g, [a, b, e], [.036] * 3, 4, c["brass"], tip=False, base=True)
            g.rod((s * 0.41, -0.04, -0.21), (s * 0.41, 0.46, -0.24), 0.05, c["brass"], 6, caps="ab")
        g.block(-0.12, 0.12, ya + .08, yb - .08, 0.26, 0.40, c["gun"], b=0.03)
        for k in range(4):                                               # intake trumpets
            for s in (-1, 1): g.lathe([(.026, 0), (.052, .15), (0, .11)], 5, [c["steel"], c["ink"]], at=(s * .058, ya + .16 + k * .155, .39))
        for x, z, r, m in ((0, -0.10, 0.135, "ink"), (0, 0.17, 0.10, "gun"), (0.21, 0.08, 0.075, "steel"), (-0.21, 0.10, 0.085, "gun")):
            g.lathe([(r, 0), (r, .05), (r * .7, .055), (0, .03)], 9, [c["ink"], c[m], c[m]], at=(x, ya - .01, z), axis="-Y")
        g.lathe([(0.19, 0), (0.19, .04), (0, .04)], 8, c["gun"], at=(0, yb, -0.05), axis="Y")


def barrel(g, c, x, y, m, band="cream", z=0, h=0.88, r=0.29):
    g.lathe([(r, 0), (r, h * .34), (r, h * .66), (r, h), (r - .03, h), (0, h - .02)], 10,
            [c[m], c[band], c[m], c["steel2"], c["ink"]], at=(x, y, z))


def small(g, c):
    # trolley jack
    with g.at(move(-4.05, -4.35, 0, rz=-58)):
        for s in (-1, 1):
            g.plate([(-0.34, .05), (0.30, .05), (0.34, .10), (0.05, .16), (-0.34, .15)], s * .13 - .015, s * .13 + .015, c["yel"], "YZ")
            for y, r in ((-.30, .06), (.28, .045)): g.lathe([(r, -.02), (r, .02)], 7, c["ink"], at=(s * .165, y, r), axis="X", caps="ab")
        g.beam((0, -.22, .13), (0, .20, .24), .10, .06, c["red"], caps="ab"); g.lathe([(.06, 0), (.07, .03), (0, .03)], 8, c["steel"], at=(0, .20, .25))
        g.rod((0, -.32, .14), (0, -.95, .82), .017, c["steel"], 5); g.rod((0, -.80, .66), (0, -.97, .84), .026, c["ink"], 5, caps="ab")
    # stool
    with g.at(move(-4.55, -2.55, 0, rz=20)):
        g.lathe([(.17, .60), (.19, .63), (.19, .68), (.16, .70), (0, .70)], 10, [c["red2"]] * 4); g.lathe([(0, 0), (.17, 0)], 10, c["ink"], at=(0, 0, .60), axis="-Z")
        for k in range(4):
            a = TAU * k / 4 + .4; g.rod((.08 * math.cos(a), .08 * math.sin(a), .60), (.19 * math.cos(a), .19 * math.sin(a), 0), .014, c["steel"], 4)
        g.lathe([(.130, -.008), (.146, 0), (.130, .008), (.130, -.008)], 8, c["steel"], at=(0, 0, .24))
    barrel(g, c, -5.52, 4.95, "blue"); barrel(g, c, -4.86, 5.08, "red2", "yel"); barrel(g, c, -5.42, 4.28, "teal")
    # jerrycan and a cone by the drums
    can(g, c, -4.55, 4.45, 0, "green", 1.7)
    # gas bottles on a trolley, right back corner
    for x, m in ((5.25, "green"), (5.60, "cream")):
        g.lathe([(.13, 0.04), (.13, 1.25), (.05, 1.42), (.05, 1.58), (0, 1.60)], 8, [c["steel2"] if m == "cream" else c["blue"], c[m], c["brass"], c["ink"]], at=(x, 5.10, 0))
    g.block(5.05, 5.80, 4.93, 4.96, 0.80, 0.86, c["yel"], skip="Y"); g.block(5.05, 5.80, 4.90, 5.30, 0.02, 0.05, c["ink"], skip="Y")
    # extinguisher on the left pilaster
    with g.at(move(-5.70, 1.6, 0.95)):
        g.lathe([(.075, 0), (.075, .36), (.04, .43), (.025, .47), (0, .47)], 8, [c["red"], c["red"], c["ink"], c["ink"]]); g.beam((0, 0, .47), (.12, 0, .50), .03, .025, c["ink"], caps="b")
    # hose and cables on the floor
    hose = []
    for i in range(12):
        t = i / 11; p = V(4.95 - 0.55 * math.sin(t * 5.2) - t * .15, -1.95 - t * 1.35 + .16 * math.sin(t * 11), 0.022)
        hose.append(p)
    pipe(g, hose, [.022] * 12, 4, c["yel"], base=True)


def backwall(g, c):
    # left: door with a lit pane, fuse box, neon gear; right: shelf, sheets, clock
    y = Y1
    g.block(-4.02, -2.98, y - 0.05, y, 0, 2.16, c["ink"], skip="zY"); g.block(-3.95, -3.05, y - 0.075, y - 0.05, 0.02, 2.09, c["teal"], skip="zY")
    g.panel((-3.5, y - 0.08, 1.55), 0.46, 0.56, c["ink"], "-Y")
    for a in (-1, 1):
        for b in (-1, 1): g.panel((-3.5 + a * .105, y - .083, 1.55 + b * .13), .18, .23, c["dusk"] if a * b < 0 else c["dusk2"], "-Y")
    g.panel((-3.5, y - .08, .42), .64, .50, c["blue"], "-Y"); g.block(-3.17, -3.10, y - .13, y - .075, 1.0, 1.05, c["brass"], skip="Y")
    g.block(-4.72, -4.26, y - .16, y, 1.25, 1.95, c["steel2"], skip="Y", b=0.0); g.panel((-4.49, y - .164, 1.6), .38, .60, c["wlo"], "-Y"); g.panel((-4.60, y - .168, 1.78), .05, .05, c["led"], "-Y"); g.panel((-4.49, y - .168, 1.45), .14, .12, c["yel"], "-Y")
    for x in (-4.62, -4.50, -4.38): g.rod((x, y - .06, 1.95), (x, y - .06, 4.75), .022, c["ink"], 4)
    # neon gear above the door
    with g.at(Matrix.Translation((-3.55, y - .02, 3.02)) @ Matrix.Rotation(math.pi / 2, 4, "X")):
        T = 9; out = []
        for i in range(T):
            for k, rr in ((0.0, .80), (0.16, 1.0), (0.44, 1.0), (0.60, .80)):
                a = TAU * (i + k) / T + .2; out.append((rr * .56 * math.cos(a), rr * .56 * math.sin(a)))
        n = len(out)
        g.face([(a * 1.09, b * 1.09, .006) for a, b in out], c["ink"], "+Z")
        for i in range(n):
            a, b = out[i], out[(i + 1) % n]
            g.face([(a[0], a[1], .045), (b[0], b[1], .045), (b[0] * .92, b[1] * .92, .045), (a[0] * .92, a[1] * .92, .045)], c["neon"], "+Z")
        g.lathe([(.215, .045), (.175, .045)], 14, c["neon"])
        for k in range(3):                                               # three claw marks in the middle ring
            a = V(-.085 + k * .085, .10 - abs(k - 1) * .015, .045); b = V(-.115 + k * .085, -.12 + abs(k - 1) * .02, .045)
            g.face([a + V(-.018, 0, 0), a + V(.022, 0, 0), b], c["neon"], "+Z")
    with g.at(move(4.32, y, 0)):
        shelves(g, c, 1.55, 0.42, 2.05, 4, 13)
    for x, z, w, h, m, m2 in ((3.35, 1.95, .40, .55, "cream", "teal"), (3.42, 2.68, .52, .38, "cream", "wline"), (4.10, 2.82, .44, .60, "wline", "cream"), (4.72, 2.72, .36, .48, "cream", "red2")):
        with g.at(move(x, y - .014, z, ry=(x * 7.7) % 5 - 2.5)):
            g.panel((0, 0, 0), w, h, c[m], "-Y"); g.panel((0, -.004, h * .12), w * .78, h * .5, c[m2], "-Y"); g.panel((0, -.004, -h * .33), w * .6, h * .09, c[m2], "-Y")
    with g.at(Matrix.Translation((0, y - .01, 4.33))):
        g.lathe([(.25, 0), (.25, .05), (.215, .055), (0, .045)], 16, [c["ink"], c["ink"], c["cream"]], axis="-Y")
        g.beam((0, -.058, 0), (0.10, -.058, .09), .022, .01, c["ink"], up=(0, 1, 0)); g.beam((0, -.060, 0), (-.05, -.060, .165), .016, .01, c["ink"], up=(0, 1, 0))


def windows(g, c):
    """Two factory windows high in the side walls with the blue of the evening."""
    for s, y0, y1, z0, z1 in ((-1, 2.25, 4.05, 2.35, 3.55), (1, 2.05, 3.85, 3.35, 3.72)):
        if s > 0: continue
        x = s * (X - 0.02)
        g.block(*sorted((s * X, s * (X - .06))), y0 - .07, y1 + .07, z0 - .07, z1 + .07, c["beam"], skip="x" if s < 0 else "X")
        for i in range(4):
            for j in range(3):
                a, b = y0 + (y1 - y0) * i / 4 + .025, y0 + (y1 - y0) * (i + 1) / 4 - .025
                p, q = z0 + (z1 - z0) * j / 3 + .025, z0 + (z1 - z0) * (j + 1) / 3 - .025
                g.face([(s * (X - .064), a, p), (s * (X - .064), b, p), (s * (X - .064), b, q), (s * (X - .064), a, q)], c["dusk2"] if (i * 5 + j * 3) % 4 == 0 else c["dusk"], (-s, 0, 0))


def room(c):
    g = Geo("room", 0)
    count = {}
    def part(name, f, *a):
        n = g.tris(); f(g, c, *a); count[name] = g.tris() - n
    part("shell", shell); part("overhead", overhead); part("lamps", lamps); part("gate", gate)
    L = lambda y: move(-X, y, 0, rz=90)                                  # stands at the left wall, looks at +X
    R = lambda y: move(X, y, 0, rz=-90)
    with g.at(L(-1.14)): part("chest", chest, 1.05, 0.62, 1.42, (1, 1, 1, 1.4, 1.4, 2), "red", "red2", "ink")
    with g.at(L(-3.72) @ move(0, -0.02)): part("bench", bench)
    with g.at(L(-3.72)): part("tools", tools)
    with g.at(L(0.12)): part("chest2", chest, 0.86, 0.52, 0.98, (1, 1, 1.5, 1.5), "blue", "blue", "wood2")
    with g.at(L(3.0)): part("shelves", shelves, 1.75, 0.48, 2.05, 4, 7)
    with g.at(R(-0.15)): part("tyres", tyre_rack)
    with g.at(R(3.35)): part("lift", lift)
    with g.at(move(4.72, -3.35, 0, rz=-38)): part("engine", engine)
    with g.at(R(-4.85) @ move(0.1, -0.02)): part("chest3", chest, 0.80, 0.50, 0.92, (1, 1, 1.4, 1.4), "red", "red2", "ink")
    part("small", small); part("back", backwall); part("windows", windows)
    print("GF room", g.tris(), json.dumps(count))
    return [g.done(28)]


def platform(c):
    g = Geo("platform", 25)
    n, R = 48, 3.0
    M = lambda k, col, r, **kw: mat("gp_" + k, col, kw.pop("metal", 0.0), r, **kw)
    top, top2, rim, ringm, dark = M("top", "#4a5059", 0.5), M("top2", "#3c4149", 0.6), M("rim", "#7b848f", 0.35, metal=0.6), M("ring", "#ffb554", 0.4, emit=1.0), M("dark", "#23272e", 0.7)
    g.lathe([(R - .05, 0), (R, .045), (R, .105), (R - .010, .112), (R - .010, .142), (R, .150), (R, .178), (R - .042, .22), (R - .20, .22), (R - .26, .22), (0, .22)], n,
            [dark, rim, dark, ringm, dark, rim, rim, top, dark, top2])
    g.lathe([(1.62, .2215), (1.56, .2215)], n, dark)
    for i in range(24):                                                  # degree marks, a longer one every quarter
        a = TAU * i / 24; L = 0.34 if i % 6 == 0 else 0.15; w = 0.022 if i % 6 == 0 else 0.013
        d, e = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0) * w
        A, B = d * (R - .33), d * (R - .33 - L)
        g.face([A - e + V(0, 0, .223), A + e + V(0, 0, .223), B + e + V(0, 0, .223), B - e + V(0, 0, .223)], rim, "+Z")
    return [g.done()]


def build():
    c = pal()
    return {"room": room(c), "platform": platform(c)}


def scene(pv):
    for i, (eye, look, lens) in enumerate((((0, -8.6, 1.9), (0, 0, 1.25), 28), ((-4.4, -7.4, 1.7), (0.6, 0, 1.1), 27), ((4.4, -7.4, 1.7), (-0.6, 0, 1.1), 27))):
        s = pv.Stage("garage").load("garage")
        s.put("room"); s.put("platform")
        car = sorted(x for x in (os.listdir("/work/assets/cars") if os.path.isdir("/work/assets/cars") else []) if x.endswith(".glb"))
        stand_in(s, car)
        for x, y, z in POINTS["room"]["lamps"]: s.lamp(x, y, z - .25, "#ffeeda", 55, .4)
        s.lamp(0, 5.0, 0.9, "#ff9a54", 60, .8); s.lamp(-1.5, -5.5, 3.6, "#dfe8ff", 90, .6)
        s.shot(OUT + "scene_garage_%d.png" % i, (1120, 540), eye, look, lens, 24)
    sheet([OUT + "scene_garage_%d.png" % i for i in range(3)], OUT + "scene_garage.png", 1)


def stand_in(s, cars, at=(0, 0, 0.22), rz=205):
    """A real car if the car artist has one ready, the parked car otherwise."""
    for f in cars:
        try:
            s.load("/work/assets/cars/" + f)
            nm = next((k for k in ("car", "body") if k in s.lib), None)
            if nm:
                s.put(nm, *at[:2], rz, z=at[2], c="#d8261c"); return
        except Exception as e:
            print("GF skip", f, e)
    from parked import car_parked
    export({"parked": car_parked()}, OUT + "parked.glb")
    for o in [x for x in bpy.data.objects if x.name.startswith("_")]: bpy.data.objects.remove(o)
    s.load(OUT + "parked.glb"); s.put("parked", *at[:2], rz, z=at[2], c="#d8261c")
