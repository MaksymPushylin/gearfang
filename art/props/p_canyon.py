"""Desert canyon at noon: ochre and terracotta layers, dusty mint plants, faded teal metal."""
from rocks import *

BAKE_ALL = dict(ao_dist=1.5)
BAKE = {"rock_a": dict(ao_dist=1.2), "rock_b": dict(ao_dist=2.5), "rock_c": dict(ao_dist=3.5), "mesa": dict(ao_dist=9), "arch": dict(ao_dist=6), "cactus_a": dict(ao_dist=0.8), "cactus_b": dict(ao_dist=0.6),
        "bush": dict(ao_dist=0.5, ao_min=0.35), "skull": dict(ao_dist=0.9), "pump": dict(ao_dist=1.6), "tower": dict(ao_dist=1.8), "trailer": dict(ao_dist=1.4)}


def pal():
    M = lambda n, c, r=0.92, **k: mat("n_" + n, c, k.pop("metal", 0.0), r, **k)
    return dict(
        sand=M("sand", "#efc98a"), ochre=M("ochre", "#dda05b"), terra=M("terra", "#c96f45"), terra2=M("terra2", "#ae553a"), deep=M("deep", "#85423a"), cream=M("cream", "#f3dfb4"),
        mint=M("mint", "#93bd9f", 0.8), mint2=M("mint2", "#66977f", 0.85), mint3=M("mint3", "#47776a", 0.9), coral=M("coral", "#e8735a", 0.7), bone=M("bone", "#f1e8d2", 0.8), bone2=M("bone2", "#d9c7a2", 0.85),
        teal=M("teal", "#3f8d8f", 0.7), teal2=M("teal2", "#2f6b70", 0.7), silver=M("silver", "#d3d7d3", 0.32, metal=0.45), silver2=M("silver2", "#aab2b2", 0.4, metal=0.45), rust=M("rust", "#a4502f", 0.8),
        wood=M("wood", "#a87650", 0.9), wood2=M("wood2", "#875a3f", 0.9), ink=M("ink", "#33292c", 0.8), dark=M("dark", "#4a3434", 0.95), glass=M("glass", "#33525c", 0.18, metal=0.3), lit=M("lit", "#ffd79a", 0.5, emit=0.35))


def bands(c, layers):
    """Layer colours; what looks up is dusted with sand, what looks down is dark."""
    def pick(i, p, n):
        if n.z > 0.62: return c["sand"]
        if n.z < -0.55: return c["deep"]
        return c[layers[min(i, len(layers) - 1)]]
    return pick


def rock_a(c):
    a = chisel("ra", (2.0, 1.6, 1.55), 12, 15, (0.70, 0.95), c["terra"], base=0.12)
    b = drop(chisel("rb", (1.05, 0.95, 0.75), 5, 11, (0.72, 0.95), c["terra"], base=0.08), 1.0, -0.62, 0, 25)
    d = drop(chisel("rc", (0.55, 0.5, 0.36), 9, 9, (0.72, 0.95), c["terra"], base=0.05), 0.55, -1.0, 0, 80)
    strata(a, [0.52, 0.70, 1.18], [0, 0.035, 0, 0], bands(c, ["terra2", "cream", "terra", "ochre"]))
    strata(b, [0.34], [0, 0], bands(c, ["terra2", "terra"]))
    strata(d, [], [0], bands(c, ["terra"]))
    return [a, b, d]


def rock_b(c):
    a = chisel("ra", (4.0, 3.2, 4.0), 31, 17, (0.72, 0.95), c["terra"], base=0.3)
    b = drop(chisel("rb", (2.8, 2.3, 2.1), 44, 13, (0.72, 0.95), c["terra"], base=0.2), 2.0, -0.7, 0, 30)
    d = drop(chisel("rc", (1.5, 1.2, 0.9), 8, 8, (0.72, 0.95), c["terra"], base=0.1), -1.9, -1.3, 0, 65)
    strata(a, [1.05, 1.40, 2.5, 2.78], [0, 0.09, 0, 0, 0], bands(c, ["terra2", "cream", "terra", "deep", "ochre"]))
    strata(b, [0.80], [0, 0], bands(c, ["terra2", "terra"]))
    strata(d, [], [0], bands(c, ["terra"]))
    return [a, b, d]


def rock_c(c):
    prof = [(3.0, 0), (2.25, 1.7), (1.82, 4.4), (1.50, 7.3), (1.26, 8.6), (2.10, 10.2), (1.92, 11.4), (1.30, 12.0)]
    a = cliff("pc", 8, prof, 7, 0.15, 0.05, 0.86, 0.12, c["terra"], (0.55, 0.2))
    strata(a, [2.1, 2.55, 5.0, 5.4, 6.7, 9.0], [0, 0.14, 0, 0, 0, 0, 0], bands(c, ["terra2", "cream", "terra", "deep", "ochre", "terra", "terra2"]))
    b = drop(chisel("pb", (2.4, 1.9, 1.5), 15, 11, (0.72, 0.95), c["terra"], base=0.15), 2.3, -1.6, 0, 40)
    strata(b, [], [0], bands(c, ["terra2"]))
    return [a, b]


def mesa(c):
    prof = [(1.0, 0), (0.86, 4.6), (0.765, 7.6), (0.745, 14.2), (0.70, 14.8), (0.665, 21.6), (0.61, 22.6), (0.585, 25.0)]
    prof = [(r * 27.5, z) for r, z in prof]
    a = cliff("me", 21, prof, 23, 0.135, 0.02, 0.62, 0.35, c["terra"])
    strata(a, [6.6, 10.2, 11.3, 14.5, 18.2, 19.0, 22.2], [0, 0, 0.5, 0, 0, 0.4, 0, 0], bands(c, ["ochre", "terra", "cream", "terra2", "terra", "deep", "terra", "ochre"]))
    b = drop(chisel("mb", (9, 7, 6), 3, 12, (0.72, 0.95), c["terra"], base=0.8), 21, -13, 0, 20); strata(b, [2.4, 3.1], [0, .25, 0], bands(c, ["terra2", "cream", "terra"]))
    d = drop(chisel("md", (6, 5, 3.6), 6, 11, (0.72, 0.95), c["terra"], base=0.5), -20, -14.5, 0, 70); strata(d, [1.5], [0, 0], bands(c, ["terra2", "terra"]))
    return [a, b, d]


def arch(c):
    """The road runs along Y: free opening 26 m wide at the ground and 13 m high."""
    q = rng(29)
    n, m = 17, 9
    rings = []
    j0 = [1 + q.uniform(-.10, .10) for _ in range(m)]
    for i in range(n):
        t = math.pi * i / (n - 1)
        ix, iz = 13.5 * math.copysign(abs(math.cos(t)) ** .82, math.cos(t)), 13.6 * math.sin(t) ** .86       # inner line
        w = abs(math.cos(t)) ** 1.6
        th = 5.6 + 4.4 * w + q.uniform(-.5, .5); dp = 3.2 + 3.4 * w + q.uniform(-.35, .35)                    # thickness, half depth
        ox, oz = ix + math.copysign(1, math.cos(t)) * th * (.35 + .65 * abs(math.cos(t))) * (1 if abs(math.cos(t)) > .05 else 0), iz + th * (.92 * math.sin(t))
        if i in (0, n - 1): iz = oz = -.05
        a, b = V(ix, 0, iz), V(ox, 0, oz)
        r = []
        for k in range(m):                                               # a flattened nine-sided section
            u = TAU * (k + .5) / m
            f, y = .5 - .5 * math.cos(u) * 1.02, math.sin(u) * dp * j0[k] * (1 + q.uniform(-.07, .07))
            p = a.lerp(b, min(1, max(0, f)) if .1 < f < .9 else f)
            r.append(p + V(0, y, q.uniform(-.25, .25) if 0 < i < n - 1 else 0))
        rings.append(r)
    g = Geo("arch"); g.loft(rings, c["terra"], caps="")
    o = g.done()
    strata(o, [2.6, 5.4, 6.3, 9.6, 12.4, 13.2, 16.2], [0, 0, .32, 0, 0, .28, 0, 0], bands(c, ["terra2", "terra", "cream", "terra2", "terra", "deep", "terra", "ochre"]))
    parts = [o]
    for x, y, s, sd, rz in ((-19.5, -6.6, (6.5, 5, 5.2), 4, 10), (19.8, -6.0, (7, 5.4, 4.2), 16, 50), (-23.5, 1.5, (6, 6.5, 7.0), 19, 0), (23.0, 2.6, (5.5, 6, 8.2), 21, 35), (16.8, 6.6, (4, 3.4, 2.6), 9, 15), (-16.9, 6.8, (3.6, 3.2, 2.2), 11, 70)):
        b = drop(chisel("ab", s, sd, 12, (.72, .95), c["terra"], base=.5), x, y, 0, rz)
        strata(b, [1.3, 1.75, 4.6], [0, .12, 0, 0], bands(c, ["terra2", "cream", "terra", "ochre"])); parts.append(b)
    return parts


def cactus_a(c):
    g = Geo("cactus_a")
    pr = (c["mint"], c["mint2"])
    pipe(g, [(0, 0, -.05), (0, 0, .5), (.02, 0, 1.9), (.03, .01, 3.3), (.03, .01, 4.1), (.03, .01, 4.42)], [.27, .33, .36, .34, .27, .14], 12, pr, star=.24)
    pipe(g, [(.20, 0, 1.55), (.72, .03, 1.62), (1.02, .05, 1.95), (1.05, .05, 2.7), (1.04, .05, 3.15)], [.17, .20, .22, .20, .11], 8, pr, star=.22)
    pipe(g, [(-.20, 0, 2.15), (-.62, -.05, 2.2), (-.86, -.07, 2.5), (-.88, -.07, 3.2), (-.87, -.07, 3.62)], [.15, .18, .19, .18, .10], 8, pr, star=.22)
    for x, y, z in ((.03, .01, 4.53), (1.04, .05, 3.23), (-.87, -.07, 3.69)):
        g.lathe([(.05, 0), (.11, .09), (0, .13)], 5, c["coral"], at=(x, y, z - .03))
    return [g.done()]


def cactus_b(c):
    g = Geo("cactus_b", 40)
    def pad(x, y, z, w, h, rz, tilt, m, fruit):
        with g.at(move(x, y, z, rz=rz) @ move(0, 0, 0, ry=tilt) @ move(0, 0, 0, s=(1, .24, 1))):
            g.lathe([(.05 * w, 0), (.36 * w, .24 * h), (.5 * w, .62 * h), (.34 * w, .90 * h), (0, h)], 7, m)
            for a in fruit:
                g.lathe([(.075, -.03), (0, .14)], 4, c["coral"], at=(.40 * w * math.sin(a), 0, .60 * h + .40 * h * math.cos(a)))
    pad(0, 0, -.05, .62, .82, 10, 0, c["mint2"], ())
    pad(-.14, .02, .66, .56, .70, 28, -26, c["mint"], (-.5, .4)); pad(.20, -.02, .62, .54, .66, -22, 32, c["mint"], (.3,))
    pad(-.02, .05, .74, .46, .62, 80, 6, c["mint2"], (0,)); pad(-.44, .02, 1.16, .42, .52, 60, -14, c["mint"], (-.6, .5)); pad(.50, -.05, 1.06, .40, .50, 10, 14, c["mint2"], (-.2,))
    return [g.done()]


def bush(c):
    g = Geo("bush", 20)
    q = rng(14)
    for k in range(17):
        ring_ = 0 if k < 7 else 1 if k < 13 else 2
        a = TAU * k / (7 if ring_ == 0 else 6 if ring_ == 1 else 4) + ring_ * .5 + q.uniform(-.2, .2)
        L = (.78, .62, .34)[ring_] * q.uniform(.85, 1.15); up = (.34, .66, .88)[ring_] * q.uniform(.85, 1.15)
        blade(g, (.05 * math.cos(a), .05 * math.sin(a), .02), a, L, .20 - ring_ * .02, up, c["mint"] if k % 3 else c["mint2"], c["mint3"] if k % 2 else c["mint2"])
    return [g.done()]


def skull(c):
    """A huge horned beast, lying on its lower jaw and looking at +Y."""
    st = [(-1.28, .50, .98, 1.40, 1.92), (-1.02, .70, .84, 1.36, 2.16), (-.55, .80, .82, 1.40, 2.22), (-.05, .74, .84, 1.42, 2.04), (.34, .53, .84, 1.24, 1.74), (.85, .42, .78, 1.08, 1.44), (1.28, .44, .74, .98, 1.20), (1.54, .38, .74, .92, 1.02), (1.68, .20, .80, .88, .92)]
    rings = []
    for y, w, z0, zm, z1 in st:                                          # half: jaw edge, cheek, temple, crown
        h = [(w * .60, y, z0), (w * .95, y, z0 + .10), (w, y, zm), (w * .82, y, zm + (z1 - zm) * .66), (w * .36, y, z1)]
        rings.append(h + [(-a, b, z) for a, b, z in reversed(h)])
    g = Geo("skull", 18); g.loft(rings, lambda i, j: c["bone2"] if j in (0, 8, 9) else c["bone"], caps="ab")
    o = g.done(); apply(o)
    holes = []
    def carve(name, r, at, sc, n):
        t = ball(name, r, at, c["dark"], sc, n); holes.append((Vector(at), Vector([r * k for k in sc]))); cut(o, t)
    for s in (-1, 1):
        carve("eye", .28, (s * .74, .02, 1.54), (1.1, 1.0, .92), 10); carve("nose", .15, (s * .15, 1.46, 1.13), (.60, 1.25, .95), 8)
    def pick(p, n):                                                      # only faces that lie on a carving ball
        for a, r in holes:
            d = p - a; k = (d.x / r.x) ** 2 + (d.y / r.y) ** 2 + (d.z / r.z) ** 2
            if .72 < k < 1.05 and n.dot(d) < 0: return c["dark"]
        return None
    tint(o, pick)
    h = Geo("horns", 40)
    for s in (-1, 1):
        P = lambda *a: [(s * x, y, z) for x, y, z in a]
        pipe(h, P((.50, -.74, 1.90), (1.08, -.92, 2.22), (1.64, -.82, 2.26), (2.06, -.38, 2.04), (2.18, .20, 1.90), (2.04, .74, 2.08)), [.30, .27, .22, .165, .10, .035], 7, c["bone2"])
        pipe(h, P((.60, -.79, 1.955), (.76, -.835, 2.045)), [.335, .325], 7, c["wood2"], base=True)
        # rim of the eye socket, cheekbone, teeth
        q = Vector((s, .30, .12)).to_track_quat("Z", "Y").to_matrix().to_4x4()
        with h.at(Matrix.Translation((s * .74, .02, 1.54)) @ q): h.lathe([(.36, -.12), (.355, .03), (.265, .02), (.26, -.06)], 9, [c["bone"], c["bone"], c["bone2"]])
        for a, b, w in (((.60, .36, 1.12), (.82, -.05, 1.12), .20), ((.82, -.05, 1.12), (.80, -.72, 1.06), .17)): h.beam((s * a[0], *a[1:]), (s * b[0], *b[1:]), .12, w, c["bone"], caps="ab")
        for k in range(7):
            y = .30 + k * .185; w = .44 - .015 * k if k < 5 else .34 - .06 * (k - 5)
            h.lathe([(.066, 0), (0, .38 if k == 5 else .25 + .03 * (k % 2))], 4, c["bone"], at=(s * w, y, .94 - .02 * k), axis="-Z", phase=.5)
        # lower jaw
        jaw = [(.70, -.86, 1.02), (.74, -.70, .44), (.64, .05, .17), (.42, .92, .13), (.20, 1.42, .15), (0, 1.50, .16)]
        for i, (a, b) in enumerate(zip(jaw, jaw[1:])): h.beam((s * a[0], *a[1:]), (s * b[0], *b[1:]), .16, .30 - .02 * i, c["bone2"], caps="ab", h2=.28 - .02 * i)
        for k in range(5): h.lathe([(.055, 0), (0, .22 if k == 4 else .17)], 4, c["bone"], at=(s * (.55 - k * .078), .40 + k * .235, .27), phase=.5)
    A = [(-.05, .30), (.05, .05), (-.02, -.16), (.06, -.42)]; Z = lambda y: 1.74 + (.34 - y) / .39 * .30 if y > -.05 else 2.04 + (-.05 - y) / .50 * .18
    for a, b, w0, w1 in zip(A, A[1:], (.012, .035, .03), (.035, .03, .008)):                                                              # a crack over the forehead
        h.face([(a[0] - w0, a[1], Z(a[1]) + .012), (a[0] + w0, a[1], Z(a[1]) + .012), (b[0] + w1, b[1], Z(b[1]) + .012), (b[0] - w1, b[1], Z(b[1]) + .012)], c["dark"], "+Z")
    return [o, h.done()]


def pump(c):
    """An oil pumpjack: the horse head and the well are at +Y."""
    g = Geo("pump", 25)
    T, R, K, S = c["teal"], c["rust"], c["ink"], c["silver2"]
    g.block(-1.25, 1.25, -4.1, 1.75, 0, .16, c["bone2"], b=.06)
    for x in (-.62, .62): g.block(x - .11, x + .11, -3.95, 1.6, .16, .44, T, skip="z")
    for y in (-3.8, -1.2, 1.45): g.block(-.62, .62, y - .09, y + .09, .18, .40, T, skip="zxX")
    P = V(0, .25, 4.25)                                                  # pivot
    for s in (-1, 1):
        g.beam((s * .975, 1.42, .15), P + V(s * .16, .10, -.1), .20, .20, T); g.beam((s * .975, -.92, .15), P + V(s * .16, -.10, -.1), .20, .20, T)
        g.beam((s * .72, .92, 1.45), (s * .72, -.50, 1.45), .10, .10, T); g.beam((s * .46, .62, 2.75), (s * .46, -.24, 2.75), .10, .10, T)
        g.lathe([(.24, 0), (.24, .12), (0, .14)], 8, K, at=P + V(s * .14, 0, .02), axis="X" if s > 0 else "-X")
    for z, y0, w in ((1.45, .92, .72), (2.75, .62, .46)): g.beam((-w, y0, z), (w, y0, z), .09, .09, T)
    for i in range(7): g.beam((-.70 + i * .055, 1.42 - i * .165, .75 + i * .46), (-.28 + i * .02, 1.42 - i * .165, .75 + i * .46), .05, .05, S)      # ladder
    with g.at(Matrix.Translation(P + V(0, 0, .22)) @ Matrix.Rotation(math.radians(-9), 4, "X")):
        g.block(-.15, .15, -2.85, 2.25, -.05, .38, T, skip=""); g.block(-.21, .21, -2.85, 2.25, .38, .44, T, skip="", b=0); g.block(-.21, .21, -2.85, 2.25, -.11, -.05, T, skip="")
        arc_ = [(2.86 * math.cos(math.radians(a)), 2.86 * math.sin(math.radians(a)) + .12) for a in (-30, -20, -10, 0, 10, 19, 27)]
        head = arc_ + [(2.10, .86), (2.06, .10), (2.22, -.62)]
        g.plate(head, -.17, .17, R, "YZ", rim=c["ochre"])
        for s in (-1, 1): g.face([(s * .176, 2.22, -.12), (s * .176, 2.62, -.62), (s * .176, 2.66, .02), (s * .176, 2.26, .32)], c["ochre"], (s, 0, 0))
        g.beam((-.55, -2.6, -.12), (.55, -2.6, -.12), .22, .22, T, caps="ab")
    tail = P + V(0, 0, .22) + Matrix.Rotation(math.radians(-9), 3, "X") @ V(0, -2.6, -.12)
    hub = V(0, -2.35, 1.95)
    g.block(-.42, .42, -3.0, -1.75, .44, 1.75, T, b=.10); g.block(-.34, .34, -2.75, -1.95, 1.75, 2.28, T, b=.12); g.beam((-.86, *hub[1:]), (.86, *hub[1:]), .20, .20, S, caps="ab")
    ca = math.radians(205)
    cd, ce = V(0, math.cos(ca), math.sin(ca)), V(0, -math.sin(ca), math.cos(ca))
    for s in (-1, 1):                                                    # cranks with weights, pitman rods
        x0, x1 = s * .60, s * .78
        q = lambda u, v: hub + cd * u + ce * v
        prof = [(-.28, -.18), (.55, -.24), (.62, -.58), (1.42, -.56), (1.62, -.26), (1.62, .26), (1.42, .56), (.62, .58), (.55, .24), (-.28, .18)]
        pts = [(q(u, v).y, q(u, v).z) for u, v in prof]
        g.plate(pts, min(x0, x1), max(x0, x1), R, "YZ"); g.lathe([(.12, 0), (.12, .16), (0, .17)], 7, S, at=(s * .78, *q(.92, 0)[1:]), axis="X" if s > 0 else "-X")
        g.beam((s * .90, *q(.92, 0)[1:]), (s * .50, tail.y, tail.z), .10, .12, S, caps="ab")
    g.lathe([(.34, -.5), (.34, .42), (.26, .50), (0, .52)], 9, c["ochre"], at=(0, -3.42, .86), axis="X", caps="a"); g.block(.46, .60, -3.75, -2.0, .55, 1.60, K, skip="", b=0)      # motor and belt guard
    # well: casing, valves, polished rod on two cables
    wy = P.y + 2.86 * math.cos(math.radians(9)) + .0
    g.lathe([(.36, 0), (.36, .12), (.17, .14), (.17, .62), (.27, .64), (.27, .76), (.13, .78), (.13, 1.32), (.06, 1.36)], 8, [K, K, R, R, K, K, R, R], at=(0, wy, 0))
    g.beam((-.62, wy, .45), (.62, wy, .45), .14, .14, R, caps="ab")
    for s in (-1, 1): g.lathe([(.17, -.03), (.17, .03)], 7, c["ochre"], at=(s * .62, wy, .45), axis="X", caps="ab")
    g.rod((0, wy, 1.3), (0, wy, 2.35), .03, S, 5); g.block(-.17, .17, wy - .07, wy + .07, 2.30, 2.44, K, skip="")
    for s in (-1, 1): g.rod((s * .12, wy, 2.42), (s * .12, wy - .01, 4.05), .018, K, 3)
    return [g.done()]


def tower(c):
    g = Geo("tower", 0)
    A, B, h = 1.95, 1.32, 5.5
    leg = lambda sx, sy, z: V(sx * (A + (B - A) * z / h), sy * (A + (B - A) * z / h), z)
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.beam(leg(sx, sy, 0), leg(sx, sy, h), .26, .26, c["wood2"], up=(0, 1, 0)); g.block(sx * A - .28, sx * A + .28, sy * A - .28, sy * A + .28, 0, .22, c["bone2"], b=.05)
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for i in range(4):
        p, q = corners[i], corners[(i + 1) % 4]
        for z in (2.45, 4.9): g.beam(leg(*p, z), leg(*q, z), .17, .20, c["wood"])
        g.beam(leg(*p, .35), leg(*q, 2.35), .10, .14, c["wood"]); g.beam(leg(*q, 2.6), leg(*p, 4.75), .10, .14, c["wood"])
    # deck of planks, uneven at the ends
    q = rng(4)
    for i in range(9):
        x = -1.93 + i * .432; e = 1.95 + q.uniform(-.10, .10)
        g.block(x, x + .40, -e, e, h, h + .13, c["wood"] if i % 2 else c["wood2"], skip="")
    for y in (-1.2, 1.2): g.beam((-1.95, y, h - .1), (1.95, y, h - .1), .2, .22, c["wood2"], caps="ab")
    # barrel of staves, hoops, patched cone roof
    n = 18; z0, z1 = h + .13, h + 3.35
    R = lambda t: 1.58 + .13 * math.sin(math.pi * t)
    tones = [q.choice(["wood", "wood", "wood2", "ochre"]) for _ in range(n)]
    pt = lambda j, r, z: (r * math.cos(TAU * j / n), r * math.sin(TAU * j / n), z)
    for j in range(n):
        for k in range(3):
            t0, t1 = k / 3, (k + 1) / 3
            m_ = V(math.cos(TAU * (j + .5) / n), math.sin(TAU * (j + .5) / n), 0)
            g.face([pt(j, R(t0), z0 + (z1 - z0) * t0), pt(j + 1, R(t0), z0 + (z1 - z0) * t0), pt(j + 1, R(t1), z0 + (z1 - z0) * t1), pt(j, R(t1), z0 + (z1 - z0) * t1)], c[tones[j]], m_)
    for t in (.10, .5, .90): g.lathe([(R(t) + .02, z0 + (z1 - z0) * t - .06), (R(t) + .045, z0 + (z1 - z0) * t - .05), (R(t) + .045, z0 + (z1 - z0) * t + .05), (R(t) + .02, z0 + (z1 - z0) * t + .06)], n, c["dark"])
    ap = V(.04, 0, z1 + 1.35); m = 12
    for j in range(m):
        a0, a1 = TAU * j / m, TAU * (j + 1) / m; r, r2 = 1.98 + (.08 if j % 2 else 0), 1.98 + (.08 if (j + 1) % 2 else 0)
        P0, P1 = V(r * math.cos(a0), r * math.sin(a0), z1 - .06 - r * .02), V(r2 * math.cos(a1), r2 * math.sin(a1), z1 - .06 - r2 * .02)
        d = V(math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 1)
        g.face([P0, P1, ap], c[("rust", "terra2", "rust", "deep")[j % 4]], d); g.face([P0, P1, V(0, 0, z1 - .02)], c["dark"], (0, 0, -1))
    g.lathe([(.16, 0), (.16, .12), (0, .34)], 6, c["dark"], at=ap - V(0, 0, .12))
    # ladder, spout with a chain
    for s in (-.22, .22): g.beam((s, -1.98, 0), (s, -1.74, z1 - .1), .07, .07, c["wood2"])
    for i in range(14): g.beam((-.22, -1.96 + i * .018, .35 + i * .6), (.22, -1.96 + i * .018, .35 + i * .6), .05, .05, c["wood"])
    pipe(g, [(1.5, 0, h + .45), (2.36, 0, h + .36), (2.62, 0, h - 1.05)], [.12, .12, .15], 7, c["teal2"]); g.rod((2.5, 0, h - .5), (1.62, 0, h + 1.9), .018, c["dark"], 3)
    for s in (-1, 1):                                                    # a rail in front
        g.beam((s * 1.88, -1.88, h + .1), (s * 1.88, -1.88, h + 1.0), .09, .09, c["wood2"], caps="b"); g.beam((s * 1.88, -1.88, h + .92), (s * .30, -1.88, h + .92), .08, .10, c["wood"], caps="b"); g.beam((s * 1.88, -1.88, h + .52), (s * .30, -1.88, h + .52), .06, .08, c["wood"], caps="b")
    return [g.done()]


def trailer(c):
    """An old silver trailer; the door and the awning look at +Y, the hitch is at +X."""
    g = Geo("trailer", 32)
    S, S2 = c["silver"], c["silver2"]
    # sections along X: half width, belly, roof
    st = [(-3.02, .30, .98, 1.72), (-2.95, .66, .72, 2.16), (-2.66, .94, .56, 2.50), (-2.15, 1.08, .48, 2.68), (-.75, 1.10, .46, 2.72), (.75, 1.10, .46, 2.72), (2.05, 1.08, .48, 2.68), (2.60, .94, .58, 2.48), (2.93, .64, .80, 2.12), (3.02, .28, 1.05, 1.66)]
    rings = []
    for x, w, z0, z1 in st:
        h = z1 - z0
        half = [(w * .62, z0), (w * .97, z0 + h * .10), (w, z0 + h * .42), (w * .97, z0 + h * .68), (w * .78, z0 + h * .90), (w * .34, z1)]
        rings.append([(x, y, z) for y, z in half] + [(x, -y, z) for y, z in reversed(half)])
    g.loft(rings, lambda i, j: S2 if j in (0, 10, 11) or j < 0 else c["teal"] if j in (1, 9) else S)
    for x in (-1.45, 1.42):                                         # seams between the sheets
        w, z0, z1 = 1.10, .46, 2.72; h = z1 - z0
        half = [(w * .97, z0 + h * .10), (w, z0 + h * .42), (w * .97, z0 + h * .68), (w * .78, z0 + h * .90), (w * .34, z1)]
        P = half + [(-y, z) for y, z in reversed(half)]
        for a, b in zip(P, P[1:]): g.face([(x - .018, a[0] * 1.004, a[1] + .003), (x + .018, a[0] * 1.004, a[1] + .003), (x + .018, b[0] * 1.004, b[1] + .003), (x - .018, b[0] * 1.004, b[1] + .003)], S2, (0, (a[0] + b[0]) / 2, a[1] + b[1] - 3.2 + .2))
    # door and windows
    y = 1.115
    def window(x, z, w, h, side, m):
        yy = side * y
        g.plate(rounded(x - w / 2 - .06, x + w / 2 + .06, z - h / 2 - .06, z + h / 2 + .06, .12, 1), min(yy, yy - side * .06), max(yy, yy - side * .06), S2, "XZ", back=None) if side > 0 else g.plate(rounded(x - w / 2 - .06, x + w / 2 + .06, z - h / 2 - .06, z + h / 2 + .06, .12, 1), yy, yy + .06, S2, "XZ", front="none")
        g.face([(a, yy + side * .006, b) for a, b in rounded(x - w / 2, x + w / 2, z - h / 2, z + h / 2, .10, 1)], m, (0, side, 0))
        g.panel((x, yy + side * .010, z), .04, h, S2, (0, side, 0))
    g.plate(rounded(.33, 1.13, .56, 2.32, .14, 2), y - .05, y + .012, c["teal"], "XZ", back=None); g.face([(a, y + .018, b) for a, b in rounded(.51, .95, 1.52, 2.05, .09, 2)], c["lit"], "+Y"); g.block(.98, 1.05, y + .01, y + .05, 1.32, 1.36, c["ink"], skip="y")
    window(-.72, 1.70, 1.05, .62, 1, c["lit"]); window(-2.02, 1.70, .72, .56, 1, c["glass"]); window(1.86, 1.70, .72, .56, 1, c["glass"])
    window(-1.35, 1.70, 1.05, .62, -1, c["glass"]); window(.95, 1.70, 1.05, .62, -1, c["lit"])
    # striped awning on two poles
    x0, x1, k = -1.62, 1.42, 8
    for i in range(k):
        a, b = x0 + (x1 - x0) * i / k, x0 + (x1 - x0) * (i + 1) / k
        m = c["terra"] if i % 2 == 0 else c["cream"]
        P = [(1.06, 2.42), (1.95, 2.33), (2.75, 2.10)]
        for p, q in zip(P, P[1:]):
            g.face([(a, p[0], p[1]), (b, p[0], p[1]), (b, q[0], q[1]), (a, q[0], q[1])], m, "+Z"); g.face([(a, p[0], p[1] - .012), (b, p[0], p[1] - .012), (b, q[0], q[1] - .012), (a, q[0], q[1] - .012)], c["terra2"] if i % 2 == 0 else c["bone2"], "-Z")
        g.face([(a, 2.75, 2.10), (b, 2.75, 2.10), ((a + b) / 2, 2.77, 1.90)], m, "+Y"); g.face([(a, 2.745, 2.10), (b, 2.745, 2.10), ((a + b) / 2, 2.765, 1.90)], m, "-Y")
    for x in (x0 + .06, x1 - .06): g.rod((x, 2.70, 0), (x, 2.70, 2.12), .035, S2, 5)
    # steps, wheels, hitch with bottles, roof boxes, chair and cooler
    g.block(.40, 1.06, 1.12, 1.44, .28, .36, c["wood"], skip=""); g.block(.40, 1.06, 1.44, 1.76, .06, .14, c["wood"], skip="z"); g.beam((.46, 1.16, .30), (.46, 1.7, .04), .05, .05, c["ink"]); g.beam((1.0, 1.16, .30), (1.0, 1.7, .04), .05, .05, c["ink"])
    for s in (-1, 1):
        for t in (1, -1): g.face([(-.55 + .47 * math.cos(math.pi * a / 7), s * (1.104 - (t < 0) * .0009), .50 + .42 * math.sin(math.pi * a / 7)) for a in range(8)], c["ink"], (0, s * t, 0))
        g.lathe([(.36, .02), (.34, .20), (.22, .21), (0, .17)], 10, [c["ink"], c["ink"], S], at=(-.55, s * .90, .36), axis="Y" if s > 0 else "-Y", caps="a")
        g.beam((2.7, s * .62, .60), (4.0, 0, .56), .10, .12, c["ink"], caps="b")
    g.beam((3.55, 0, 0), (3.55, 0, .92), .08, .08, S2, caps="b"); g.block(3.43, 3.67, -.12, .12, 0, .04, c["ink"])
    for s, m in ((-1, "mint"), (1, "coral")): g.lathe([(.16, 0), (.17, .50), (.06, .66), (0, .68)], 7, [c[m], c[m], c["ink"]], at=(3.22, s * .19, .62))
    for x in (-2.35, 2.30): g.beam((x, .55, .5), (x, .55, 0), .09, .09, c["ink"]); g.beam((x, -.55, .5), (x, -.55, 0), .09, .09, c["ink"])
    g.block(-.95, -.05, -.42, .42, 2.66, 2.96, c["cream"], b=.08); g.block(1.15, 1.65, -.28, .28, 2.66, 2.82, S2, b=.05)
    g.rod((-2.1, -.5, 2.6), (-2.1, -.5, 3.75), .02, c["ink"], 4)
    for i in range(3): g.beam((-2.1 - .34 + i * .05, -.5, 3.70 - i * .16), (-2.1 + .34 - i * .05, -.5, 3.70 - i * .16), .025, .025, c["ink"], caps="ab")
    with g.at(move(-1.05, 2.05, 0, rz=18)):
        g.block(-.26, .26, -.24, .24, .40, .45, c["teal"], skip=""); g.beam((0, -.25, .42), (0, -.42, .98), .50, .035, c["teal"], caps="ab", up=(0, 1, .3))
        for sx in (-1, 1): g.beam((sx * .24, .22, 0), (sx * .24, -.26, .44), .03, .03, S2); g.beam((sx * .24, -.24, 0), (sx * .24, .22, .44), .03, .03, S2)
    g.block(-.42, .02, 1.85, 2.15, 0, .30, c["coral"], b=.03); g.block(-.44, .04, 1.83, 2.17, .30, .38, c["cream"], b=.02)
    return [g.done()]


def build():
    c = pal()
    return {"rock_a": rock_a(c), "rock_b": rock_b(c), "rock_c": rock_c(c), "mesa": mesa(c), "arch": arch(c), "cactus_a": cactus_a(c), "cactus_b": cactus_b(c), "bush": bush(c), "skull": skull(c), "pump": pump(c), "tower": tower(c), "trailer": trailer(c)}


def scene(pv):
    s = pv.Stage("canyon").load("common", "canyon")
    s.road(half=9.0)
    q = rng(5)
    for i in range(50):
        for d in (-11.1, 11.1): s.put("barrier", d, 1 + i * 3.0)
    s.put("arch", 0, 88)
    for x, y, k, rz in ((-62, 150, 1.0, 100), (70, 170, 1.1, 60), (-120, 250, 1.6, 10), (120, 330, 1.7, 200), (20, 470, 2.0, 30), (-54, 60, .7, 40)): s.put("mesa", x, y, rz, k)
    for x, y, n, rz, k in ((-15.5, 17, "rock_b", 30, 1), (-14.2, 30, "rock_a", 80, 1), (-17, 44, "rock_c", 0, 1), (15.4, 34, "rock_b", 200, 1.1), (14.0, 22, "rock_a", 10, .9), (18, 60, "rock_c", 120, 1.15), (-19, 62, "rock_b", 100, 1.4), (24, 96, "rock_c", 10, 1.2)): s.put(n, x, y, rz, k)
    for i in range(26):
        d = q.choice([-1, 1]); s.put(q.choice(["cactus_a", "cactus_b", "bush", "bush", "bush"]), d * q.uniform(13, 27), 10 + i * 4.2 + q.uniform(-2, 2), q.uniform(0, 360), q.uniform(.85, 1.25))
    s.put("cactus_a", -12.9, 14, 10, 1.1); s.put("bush", -12.6, 11.5); s.put("bush", 12.7, 13, 50, 1.2); s.put("cactus_b", 13.2, 17, 20, 1.3)
    s.put("trailer", 20.5, 27, 90 + 35); s.put("tower", 25, 44, 20); s.put("pump", -26, 40, 215); s.put("skull", -13.6, 23.5, -120 + 180); s.put("chevron_l", 9.8, 60)
    s.shot(OUT + "scene_canyon.png", eye=(0, -8, 3.2), look=(0, 14, 1.9))
