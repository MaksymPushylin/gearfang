"""Icons: crates with car parts, the gift, five daily-quest chests.

The boxes differ in shape as well as in colour: planks / ribbed steel box / faceted race case,
and tin / toolbox / briefcase / flight case / open golden case.
"""
from paint import *
from paint import _into
from goods import big_nut


# ----------------------------------------------------------------- hardware --
def corner_plates(W, D, H, m, e, s=0.36, t=0.035, z0=0.0):
    """Riveted metal corners on the three visible sides of a box standing on z0."""
    o = fillet([(0, 0), (s, 0), (s, s * 0.34), (s * 0.34, s), (0, s)], [0, 0.03, 0.06, 0.03, 0], 3)
    r = []
    for x in (-1, 1):
        for z in (0, 1):
            q = [(x * (W / 2 + t / 2 - a), z0 + (z * (H + t) - t / 2) + (1 - 2 * z) * b) for a, b in o]
            r.append(slab("corner", q, t, m, bevel=0.010, seg=2, edge=e, at=(0, -D / 2 - t / 2, 0)))
            r.append(rivet(0.032, e, (x * (W / 2 - s * 0.62), -D / 2 - t, z0 + z * H + (1 - 2 * z) * s * 0.16), (0, -1, 0)))
            r.append(rivet(0.032, e, (x * (W / 2 - s * 0.16), -D / 2 - t, z0 + z * H + (1 - 2 * z) * s * 0.62), (0, -1, 0)))
    for y in (-1, 1):
        for z in (0, 1):
            q = [(y * (D / 2 + t / 2 - a), z0 + (z * (H + t) - t / 2) + (1 - 2 * z) * b) for a, b in o]
            r.append(slab("corner", q, t, m, "YZ", bevel=0.010, seg=2, edge=e, at=(W / 2 + t / 2, 0, 0)))
            r.append(rivet(0.032, e, (W / 2 + t, y * (D / 2 - s * 0.62), z0 + z * H + (1 - 2 * z) * s * 0.16), (1, 0, 0)))
            r.append(rivet(0.032, e, (W / 2 + t, y * (D / 2 - s * 0.16), z0 + z * H + (1 - 2 * z) * s * 0.62), (1, 0, 0)))
    for x in (-1, 1):
        for y in (-1, 1):
            q = [(x * (W / 2 + t / 2 - a), y * (D / 2 + t / 2 - b)) for a, b in o]
            r.append(slab("corner", q, t, m, "XY", bevel=0.010, seg=2, edge=e, at=(0, 0, z0 + H + t / 2)))
            r.append(brick("corner", (s * 0.5, s * 0.5, 0.16), (x * (W / 2 - s * 0.25 + t * 0.4), y * (D / 2 - s * 0.25 + t * 0.4), z0 + H - 0.06), m, 0.012, 2, e))
    return r


def latch(at, m, e, s=1.0, side=False):
    """A toggle latch on the front (or on the right side) of a case."""
    r = [brick("lt", (0.24 * s, 0.05, 0.36 * s), (0, -0.02, 0), m, 0.018, 3, e),
         brick("lt", (0.16 * s, 0.07, 0.17 * s), (0, -0.045, -0.05 * s), e, 0.02, 3),
         rod("lt", 0.028 * s, (-0.10 * s, -0.055, 0.07 * s), (0.10 * s, -0.055, 0.07 * s), e, 16, bevel=0.006)]
    return put(r, at=at, rot=(0, 0, 90 if side else 0))


def grip(w, h, r, at, m, me, rot=(0, 0, 0)):
    """A carrying handle: a bow of steel with a thick rubber sleeve."""
    p = spline([(-w / 2, 0, 0), (-w / 2, 0, h * 0.72), (-w / 2 + h * 0.3, 0, h), (w / 2 - h * 0.3, 0, h), (w / 2, 0, h * 0.72), (w / 2, 0, 0)], 7)
    q = [pipe("grip", p, r, m, 14), rod("grip", r * 1.75, (-w * 0.27, 0, h), (w * 0.27, 0, h), me, 24, bevel=r * 0.5, seg=3)]
    for x in (-1, 1):
        q.append(brick("grip", (0.16, 0.12, 0.09), (x * w / 2, 0, 0.02), m, 0.02, 3))
    return put(q, at=at, rot=rot)


def gear_badge(at, r, m, e, core, depth=0.09, rot=(0, 0, 0)):
    """The game's sign: a gear with a round enamel middle."""
    g = slab("sign", gear(r, 8, r * 0.26, 0.40, 0.62), depth, m, bevel=depth * 0.25, seg=3, edge=e)
    q = put(lathe("sign", fillet([(0.0, 0.0), (r * 0.45, 0.0), (r * 0.45, 0.03), (0.0, 0.03)], [0, 0, 0.012, 0], 3), core, 40, 40), at=(0, -depth / 2, 0), rot=(90, 0, 0))
    return put([g, q], at=at, rot=rot)


# ------------------------------------------------------------------- crates --
def wood(name, color, dark_, stretch, seed=0.0):
    if not fresh(name):
        return mat(name)
    m = mat(name, color, 0.0, 0.62, coat=0.05)
    k = noise(m, 5.0, 0.35, 0.68, stretch=stretch, detail=6, seed=seed)
    _into(m, "Base Color", dark_, k)
    return bump(m, k, 0.35, 0.012)


def crate1():
    """Battered wooden crate: planks, a brace, riveted corners, one board is broken."""
    W, D, H = 1.72, 1.36, 1.40
    rnd = random.Random(11)
    tone = ["#c98a4c", "#b97a40", "#d59a5c"]
    X = [wood("wx%d" % i, c, "#7d4a24", (0.5, 7, 7), i * 3.1) for i, c in enumerate(tone)]
    Y = [wood("wy%d" % i, c, "#74441f", (7, 0.5, 7), i * 2.3) for i, c in enumerate(tone)]
    Z = [wood("wz%d" % i, c, "#7d4a24", (7, 7, 0.5), i * 4.7) for i, c in enumerate(tone)]
    ed = enamel("wood_e", "#e9bd85", 0.55, 0.05)
    brick("inside", (W - 0.16, D - 0.16, H - 0.10), (0, 0, H / 2), enamel("hole", "#1a120c", 0.9, 0.0))
    n = 4
    h = H / n
    for i in range(n):
        z = h * (i + 0.5)
        j = lambda: rnd.uniform(-0.6, 0.6)
        if i == 2:                                     # the broken board of the front
            a = [(-W / 2 + 0.04, -h * 0.46), (-0.50, -h * 0.46), (-0.58, -h * 0.25), (-0.44, -h * 0.05), (-0.60, h * 0.12), (-0.50, h * 0.46), (-W / 2 + 0.04, h * 0.46)]
            b = [(0.06, -h * 0.46), (W / 2 - 0.04, -h * 0.46), (W / 2 - 0.04, h * 0.46), (-0.10, h * 0.46), (0.03, h * 0.18), (-0.12, h * 0.02), (0.10, -h * 0.2)]
            for q in (a, b):
                put(slab("plank", q, 0.07, X[1], bevel=0.012, seg=2, edge=ed), at=(0, -D / 2 + 0.05, z))
        else:
            brick("plank", (W - 0.06, 0.07, h * 0.93), (0, -D / 2 + 0.05, z), X[i % 3], 0.014, 2, ed, rot=(0, j(), 0))
        brick("plank", (0.07, D - 0.06, h * 0.93), (W / 2 - 0.05, 0, z), Y[(i + 1) % 3], 0.014, 2, ed, rot=(j(), 0, 0))
    for i in range(4):
        w = D / 4
        brick("plank", (W - 0.06, w * 0.93, 0.07), (0, -D / 2 + w * (i + 0.5), H - 0.04), X[(i + 2) % 3], 0.014, 2, ed, rot=(0, 0, rnd.uniform(-0.6, 0.6)))
    f, t = 0.21, 0.075                                  # frames
    for x in (-1, 1):
        brick("frame", (f, t, H), (x * (W / 2 - f / 2), -D / 2 - 0.01, H / 2), Z[(x + 1) // 2], 0.018, 2, ed)
        brick("frame", (W - 0.02, f, t), (0, x * (D / 2 - f / 2), H + 0.01), X[(x + 1) // 2], 0.018, 2, ed)
        brick("frame", (t, f, H), (W / 2 + 0.01, x * (D / 2 - f / 2), H / 2), Z[(x + 3) // 2], 0.018, 2, ed)
    for z in (f / 2, H - f / 2):
        brick("frame", (W - f * 2, t, f), (0, -D / 2 - 0.01, z), X[0], 0.018, 2, ed)
        brick("frame", (t, D - f * 2, f), (W / 2 + 0.01, 0, z), Y[1], 0.018, 2, ed)
    L = math.hypot(W - f * 2, H - f * 2)
    brick("brace", (L * 1.0, t * 0.9, f * 0.86), (0, -D / 2 - 0.004, H / 2), X[2], 0.018, 2, ed, rot=(0, -math.degrees(math.atan2(H - f * 2, W - f * 2)), 0))
    st = metal("band", "#8d98a8", 0.38); stain(st, "#7a4020", 4.0, 0.52, 0.68, 0.8, 0.1, 0.15)
    corner_plates(W + 0.10, D + 0.10, H + 0.05, st, iron_e(), 0.42)
    return {"pitch": 24, "yaw": 32}


def crate2():
    """Factory crate: blue pressed steel with ribs, steel corner posts and two latches."""
    W, D, H = 1.80, 1.30, 1.22
    b, be, bd = enamel("steel_b", "#2566c4"), enamel("steel_be", "#8fc0ff"), enamel("steel_bd", "#17427f", 0.4)
    brick("base", (W, D, H * 0.66), (0, 0, H * 0.33 + 0.07), b, 0.07, 4, be)
    brick("lid", (W, D, H * 0.30), (0, 0, H * 0.83 + 0.10), b, 0.07, 4, be)
    brick("gap", (W - 0.06, D - 0.06, 0.12), (0, 0, H * 0.68 + 0.06), ink())
    for i in range(3):                                 # pressed ribs
        x = -0.36 + 0.36 * i
        brick("rib", (0.16, 0.08, H * 0.42), (x, -D / 2 - 0.005, H * 0.33 + 0.05), bd, 0.03, 3, b)
    for i in range(2):
        brick("rib", (0.08, 0.17, H * 0.42), (W / 2 + 0.005, -0.18 + 0.36 * i, H * 0.33 + 0.05), bd, 0.03, 3, b)
    for i in range(3):
        brick("rib", (W * 0.62, 0.15, 0.07), (0, -0.33 + 0.33 * i, H * 0.98 + 0.105), bd, 0.03, 3, b)
    # steel corner posts of a shipping container
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (0.12, H + 0.02):
                c = brick("post", (0.27, 0.27, 0.27), (x * (W / 2 - 0.09), y * (D / 2 - 0.09), z), alu(), 0.05, 4, alu_e())
                if y < 0:
                    apply(c); cut(c, put(slab("slot", fillet(rect(0.15, 0.085), 0.04, 4), 0.2, alu()), at=(x * (W / 2 - 0.09), -D / 2 - 0.05, z)))
                    brick("dk", (0.18, 0.02, 0.11), (x * (W / 2 - 0.09), -D / 2 + 0.05, z), ink())
    for x in (-0.62, 0.62):
        latch((x, -D / 2 - 0.02, H * 0.70), alu(), chrome(), 0.95)
    # a cream stripe with the gear sign
    brick("stripe", (W * 0.30, 0.03, H * 0.24), (0, -D / 2 - 0.004, H * 0.84 + 0.10), paper(), 0.012, 3)
    gear_badge((0, -D / 2 - 0.05, H * 0.84 + 0.10), 0.13, red(), red_e(), paper(), 0.05)
    return {"pitch": 24, "yaw": 32}


def crate3():
    """Race case: faceted black body in a gold frame, light comes out of the seams."""
    W = 1.86
    k = mat("lacquer", "#12151d", 0.1, 0.22, coat=1.0)
    ke = enamel("lacquer_e", "#3f4a60", 0.25)
    gl = lamp("seam", "#ff8c0a", 1.5, 2.2)
    prof = [(-0.56, 0.06), (0.56, 0.06), (0.72, 0.26), (0.72, 0.80), (0.50, 1.26), (-0.50, 1.26), (-0.72, 0.80), (-0.72, 0.26)]
    core = [(y * 0.94, 0.66 + (z - 0.66) * 0.94) for y, z in prof]
    slab("glowcore", core, W * 0.98, gl, "YZ")
    # shell: a lower and an upper half in three sections, seams between them
    lo = [(-0.56, 0.06), (0.56, 0.06), (0.72, 0.26), (0.72, 0.68), (-0.72, 0.68), (-0.72, 0.26)]
    up = [(-0.72, 0.745), (0.72, 0.745), (0.72, 0.80), (0.50, 1.26), (-0.50, 1.26), (-0.72, 0.80)]
    for x0, x1 in ((-W / 2, -0.40), (-0.355, 0.355), (0.40, W / 2)):
        for q in (lo, up):
            slab("shell", q, x1 - x0, k, "YZ", bevel=0.028, seg=3, edge=ke, at=((x0 + x1) / 2, 0, 0))
    # gold end frames
    for x in (-W / 2 + 0.02, W / 2 - 0.02):
        f = slab("frame", [(y * 1.06, 0.66 + (z - 0.66) * 1.07) for y, z in prof], 0.13, gold(), "YZ", bevel=0.025, seg=3, edge=gold_e(), at=(x, 0, 0))
        apply(f)
        cut(f, slab("t", [(y * 0.86, 0.66 + (z - 0.66) * 0.84) for y, z in prof], 0.6, gold(), "YZ", at=(x, 0, 0)))
        slab("cap", [(y * 0.88, 0.66 + (z - 0.66) * 0.86) for y, z in prof], 0.09, k, "YZ", bevel=0.02, seg=2, edge=ke, at=(x, 0, 0))
        for y in (-0.25, 0.0, 0.25):                   # racing stripes, all parallel: nothing that reads as a letter
            put(slab("capglow", rect(0.10, 0.50), 0.12, gl, "YZ"), at=(x, y, 0.67), rot=(-26, 0, 0))
    # gold ribs on both middle seams' sides, the lock with the gear
    for x in (-0.62, 0.62):
        q = [(y * 1.035, 0.66 + (z - 0.66) * 1.04) for y, z in prof]
        slab("rib", q, 0.10, gold(), "YZ", bevel=0.02, seg=3, edge=gold_e(), at=(x, 0, 0))
    brick("lockplate", (0.56, 0.08, 0.46), (0, -0.73, 0.60), k, 0.05, 4, gold_e())
    gear_badge((0, -0.80, 0.60), 0.25, gold(), gold_e(), lamp("lock", "#ffb52e", 1.1, False), 0.11)
    for x in (-0.80, 0.80):
        for y in (-0.42, 0.42):
            brick("foot", (0.22, 0.20, 0.10), (x, y, 0.05), gold_d(), 0.02, 3)
    grip(0.72, 0.20, 0.045, (0, 0, 1.26), gold(), ink())
    return {"pitch": 23, "yaw": 32, "glow": 0.9, "rim": 1.35}


# --------------------------------------------------------------------- gift --
def flag_tape(name, path, width, normal, cells=2, t=0.03):
    """A chequered ribbon along a path; every cell is a face of its own colour."""
    P_ = [Vector(p) for p in path]
    L = [0.0]
    for a, b in zip(P_, P_[1:]):
        L.append(L[-1] + (b - a).length)
    c = width / cells
    n = max(1, round(L[-1] / c))
    pts, k = [], 0
    for i in range(n + 1):                             # even steps, so that the cells are square
        s = L[-1] * i / n
        while k < len(P_) - 2 and L[k + 1] < s:
            k += 1
        pts.append(P_[k].lerp(P_[k + 1], (s - L[k]) / max(1e-6, L[k + 1] - L[k])))
    v, f, ids = [], [], []
    for i, p in enumerate(pts):
        d = (pts[min(n, i + 1)] - pts[max(0, i - 1)]).normalized()
        nn = Vector(normal(p, i / n)) if callable(normal) else Vector(normal)
        w = d.cross(nn).normalized()
        q = w.cross(d).normalized()
        for s in (1, -1):
            for j in range(cells + 1):
                v.append(p + w * (width * (j / cells - 0.5)) + q * (t / 2 * s))
    m = 2 * (cells + 1)
    for i in range(n):
        for j in range(cells):
            f.append((i * m + j, i * m + j + 1, i * m + m + j + 1, i * m + m + j)); ids.append((i + j) % 2)
            b = cells + 1
            f.append((i * m + b + j, i * m + m + b + j, i * m + m + b + j + 1, i * m + b + j + 1)); ids.append((i + j) % 2)
        f.append((i * m, i * m + m, i * m + m + cells + 1, i * m + cells + 1)); ids.append(0)
        f.append((i * m + cells, i * m + 2 * cells + 1, i * m + m + 2 * cells + 1, i * m + m + cells)); ids.append(0)
    o = skin(name, v, f, ids, [paper(), enamel("tape_k", "#1b1f28", 0.35, 0.8)], 50)
    return o


def gift():
    """A present tied with chequered racing tape."""
    S, H = 1.50, 1.12
    r, rl = enamel("wrap", "#e23a2a", 0.36, 0.7), enamel("wrap_e", "#ff9c86", 0.36, 0.7)
    brick("box", (S, S, H), (0, 0, H / 2), r, 0.05, 4, rl)
    brick("lid", (S + 0.14, S + 0.14, 0.32), (0, 0, H + 0.02), r, 0.05, 4, rl)
    w, a, b = 0.42, S / 2 + 0.012, S / 2 + 0.085
    zt = H + 0.19
    for rot in (0, 90):
        p = [(-a, 0, 0.0), (-a, 0, H - 0.16)]
        q = [(-b, 0, H - 0.14), (-b, 0, zt - 0.01), (-b + 0.012, 0, zt), (b - 0.012, 0, zt), (b, 0, zt - 0.01), (b, 0, H - 0.14)]
        s = [(a, 0, H - 0.16), (a, 0, 0.0)]
        for path in (p, s):
            put(flag_tape("tape", path, w, (-1, 0, 0) if path is p else (1, 0, 0)), rot=(0, 0, rot))
        put(flag_tape("tape", [q[0], q[1]], w, (-1, 0, 0)), rot=(0, 0, rot))
        put(flag_tape("tape", [q[4], q[5]], w, (1, 0, 0)), rot=(0, 0, rot))
        put(flag_tape("tape", [q[2], q[3]], w, (0, 0, 1)), rot=(0, 0, rot))
    # the bow: four loops and a knot
    for k, (ang, tilt_, sz) in enumerate(((20, 24, 1.0), (200, 24, 1.0), (110, 40, 0.86), (290, 40, 0.86))):
        loop = spline([(0.02, 0, 0.0), (0.34, 0, 0.27), (0.72, 0, 0.36), (0.88, 0, 0.18), (0.70, 0, 0.02), (0.34, 0, -0.01), (0.02, 0, 0.0)], 8)
        loop = [(x * sz, y, z * sz) for x, y, z in loop]
        c = Vector((0.52 * sz, 0, 0.17 * sz))
        o = flag_tape("bow", loop, 0.36, lambda p, t, c=c: (Vector(p) - c) if (Vector(p) - c).length > 0.02 else (0, 0, 1), 2, 0.026)
        put(o, at=(0, 0, zt + 0.03), rot=(0, -tilt_ + 12, ang))
    ball("knot", 0.19, (0, 0, zt + 0.12), yellow(), (1.0, 1.0, 0.8), 32)
    return {"pitch": 26, "yaw": 34}


# ------------------------------------------------------------- quest chests --
def chest_1():
    """A dented tin box with a loose lid."""
    tin = metal("tin", "#b4bdc8", 0.46, body=0.40); tin["card"] = 0.6; stain(tin, "#8b5a34", 2.2, 0.55, 0.70, 0.8, 0.1, 0.1); stain(tin, "#727d8b", 1.4, 0.45, 0.65, 0.5, seed=9)
    te = metal("tin_e", "#e3e9f0", 0.28, body=0.15)
    out = fillet(rect(1.80, 1.20), 0.24, 9)
    b = soft(loft("tin", [[(x, y, z) for x, y in out] for z in [0.86 * i / 8 for i in range(9)]], tin, smooth=50), 0.03, 3, te, 60)
    l = [(x * 1.035, y * 1.05) for x, y in out]
    lid = loft("lid", [[(x * s, y * s, z) for x, y in l] for s, z in ((1.0, 0.0), (1.0, 0.24), (0.985, 0.275), (0.94, 0.30), (0.80, 0.33), (0.4, 0.35))], tin, smooth=50)
    # dents
    for o, hits in ((b, ((-0.35, -0.62, 0.42, 0.34, 0.16), (0.93, 0.10, 0.35, 0.36, 0.17), (0.52, -0.62, 0.20, 0.22, 0.08))), (lid, ((0.30, -0.18, 0.36, 0.42, 0.13),))):
        apply(o)
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.12], cuts=5, use_grid_fill=True)
        for v in bm.verts:
            for x, y, z, r, d in hits:
                q = (v.co - Vector((x, y, z))).length / r
                if q < 1:
                    k = (1 - q * q) ** 2 * d
                    v.co += (Vector((0, 0, -k)) if o is lid else Vector((-k if x > 0.8 else 0, k if x <= 0.8 else 0, 0)))
        bm.to_mesh(o.data); bm.free()
        shade(o, 60)
    for z in (0.10, 0.70):
        sweep("bead", ngon(0.028, 10), [(x * 1.004, y * 1.006, z) for x, y in out], te, 1.0, cyclic=True, smooth=60)
    paint_ = enamel("tin_p", "#4f8f7d", 0.5, 0.3); stain(paint_, "#a9b2bd", 3.0, 0.50, 0.56, 0.4, 0.8)
    loft("stripe", [[(x * 1.004, y * 1.006, z) for x, y in out] for z in (0.22, 0.34)], paint_, caps=False, smooth=50)
    put([lid] + [sweep("bead", ngon(0.026, 10), [(x * 1.004, y * 1.004, 0.03) for x, y in l], te, 1.0, cyclic=True, smooth=60)], at=(0.06, -0.03, 0.86), rot=(3, 9, -9))
    brick("dark", (1.62, 1.02, 0.05), (0, 0, 0.84), ink())
    # faded stripe and a bent clasp
    cl = [brick("band", (0.24, 0.05, 0.36), (0.0, 0.0, 0.0), metal("clasp", "#d9a24c", 0.36, body=0.3), 0.02, 3), brick("band", (0.15, 0.06, 0.12), (0.0, -0.02, -0.09), metal("clasp_e", "#f3d08f", 0.32, body=0.3), 0.02, 3)]
    put(cl, at=(0.05, -0.70, 0.86), rot=(-16, 9, -9))
    brick("band", (0.20, 0.06, 0.16), (0.0, -0.61, 0.58), metal("clasp", "#d9a24c"), 0.02, 3)
    return {"pitch": 25, "yaw": 30}


def chest_2():
    """A mechanic's green toolbox with a gabled lid."""
    g, ge, gd = enamel("tool", "#23995a"), enamel("tool_e", "#8fe8b4"), enamel("tool_d", "#14643a", 0.4)
    L = 1.90
    base = [(-0.52, 0.0), (0.52, 0.0), (0.52, 0.62), (-0.52, 0.62)]
    lid = [(-0.56, 0.66), (0.56, 0.66), (0.56, 0.80), (0.24, 1.10), (-0.24, 1.10), (-0.56, 0.80)]
    slab("base", base, L, g, "YZ", bevel=0.045, seg=4, edge=ge)
    slab("lid", lid, L + 0.06, g, "YZ", bevel=0.040, seg=4, edge=ge)
    brick("gap", (L - 0.05, 0.98, 0.10), (0, 0, 0.64), ink())
    for x in (-0.76, 0.76):                             # straps over the lid
        q = [(y * 1.05, 0.88 + (z - 0.88) * 1.06) for y, z in lid]
        slab("strap", q, 0.13, gd, "YZ", bevel=0.018, seg=3, edge=g, at=(x, 0, 0))
        brick("strap", (0.13, 1.09, 0.58), (x, 0, 0.31), gd, 0.018, 3, g)
    for x in (-0.42, 0.42):
        latch((x, -0.54, 0.62), alu(), chrome(), 0.95)
    brick("label", (0.42, 0.03, 0.24), (0, -0.53, 0.28), paper(), 0.012, 3)
    gear_badge((0, -0.555, 0.28), 0.10, gd, g, paper(), 0.03)
    grip(0.94, 0.30, 0.045, (0, 0, 1.08), alu(), red())
    return {"pitch": 23, "yaw": 32}


def chest_3():
    """A blue hard case standing upright, with a carrying handle."""
    b, be, bd = enamel("hard", "#1d62d2", 0.38), enamel("hard_e", "#8fc2ff"), enamel("hard_d", "#123c86", 0.42)
    W, H = 1.90, 1.36
    o = fillet(rect(W, H), 0.17, 8)
    for y, s in ((-0.185, 1), (0.185, -1)):
        slab("half", o, 0.34, b, bevel=0.07, seg=5, edge=be, at=(0, y, H / 2 + 0.04))
    slab("gasket", [(x * 1.015, z * 1.02) for x, z in o], 0.075, ink(), bevel=0.015, seg=2, edge=ink_e(), at=(0, 0, H / 2 + 0.04))
    # raised panels and corner bumpers
    p = fillet(rect(W * 0.66, H * 0.58), 0.10, 6)
    slab("panel", p, 0.06, bd, bevel=0.025, seg=3, edge=b, at=(0, -0.365, H / 2 + 0.02))
    for x in (-0.36, 0.0, 0.36):
        if x:
            brick("bar", (0.10, 0.06, H * 0.46), (x * 1.25, -0.40, H / 2 + 0.02), b, 0.025, 3, be)
    for x in (-1, 1):
        for z in (0, 1):
            c = [(x * (W / 2 + 0.03 - a), (z * H) + (1 - 2 * z) * (q - 0.03) + 0.04) for a, q in fillet([(0, 0), (0.36, 0), (0.36, 0.15), (0.15, 0.36), (0, 0.36)], [0.15, 0.03, 0.08, 0.03, 0.03], 5)]
            slab("bumper", c, 0.80, ink(), bevel=0.05, seg=4, edge=ink_e())
    gear_badge((0, -0.43, H / 2 + 0.02), 0.25, paper(), paper(), red(), 0.07)
    for x in (-0.52, 0.52):
        put(latch((0, 0, 0), alu(), chrome(), 0.8), at=(x, -0.06, H + 0.055), rot=(-90, 0, 0))
    grip(0.66, 0.24, 0.05, (0, 0, H + 0.04), ink(), ink_e())
    return {"pitch": 20, "yaw": 30}


def flight_case(W, D, H, z0, panel, pe, m, me, ball_r=0.105, t=0.10):
    """Panels in metal angle profiles with ball corners."""
    brick("panel", (W, D, H), (0, 0, z0 + H / 2), panel, 0.01, 1)
    for y in (-1, 1):
        for z in (0, 1):
            brick("angle", (W, t, t), (0, y * (D / 2 - t * 0.36), z0 + z * H + (1 - 2 * z) * t * 0.36), m, 0.018, 3, me)
        for x in (-1, 1):
            brick("angle", (t, t, H), (x * (W / 2 - t * 0.36), y * (D / 2 - t * 0.36), z0 + H / 2), m, 0.018, 3, me)
    for x in (-1, 1):
        for z in (0, 1):
            brick("angle", (t, D, t), (x * (W / 2 - t * 0.36), 0, z0 + z * H + (1 - 2 * z) * t * 0.36), m, 0.018, 3, me)


def balls(W, D, zs, r, m):
    for x in (-1, 1):
        for y in (-1, 1):
            for z in zs:
                ball("ball", r, (x * (W / 2 - r * 0.30), y * (D / 2 - r * 0.30), z), m, n=28)


def chest_4():
    """A roadie's flight case: violet panels, aluminium edges, ball corners, wheels."""
    v, ve = enamel("tour", "#7a35cf", 0.36), enamel("tour_e", "#cfa6ff")
    W, D, H = 1.70, 1.20, 1.36
    flight_case(W, D, H * 0.62, 0.22, v, ve, alu(), alu_e())
    flight_case(W, D, H * 0.34, 0.22 + H * 0.64, v, ve, alu(), alu_e())
    balls(W, D, (0.22 + 0.03, 0.22 + H * 0.98 - 0.03), 0.125, chrome())
    for x in (-0.52, 0.52):
        latch((x, -D / 2 - 0.01, 0.22 + H * 0.63), alu(), chrome(), 1.05)
    latch((W / 2 + 0.01, 0.0, 0.22 + H * 0.63), alu(), chrome(), 1.05, True)
    # sunk handle and the sign
    slab("dish", fillet(rect(0.62, 0.34), 0.06, 5), 0.05, alu(), bevel=0.015, seg=3, edge=alu_e(), at=(0, -D / 2 - 0.01, 0.22 + H * 0.30))
    slab("dish", fillet(rect(0.50, 0.22), 0.04, 5), 0.06, ink(), at=(0, -D / 2 - 0.012, 0.22 + H * 0.30))
    rod("bar", 0.045, (-0.23, -D / 2 - 0.06, 0.22 + H * 0.33), (0.23, -D / 2 - 0.06, 0.22 + H * 0.33), chrome(), 20, bevel=0.015, seg=3)
    put(gear_badge((0, 0, 0), 0.26, alu(), alu_e(), yellow(), 0.05), at=(0.0, 0.0, 0.22 + H * 0.98 + 0.01), rot=(-90, 0, 0))
    for x in (-0.62, 0.62):
        for y in (-0.40, 0.40):
            brick("fork", (0.14, 0.16, 0.10), (x, y, 0.19), alu(), 0.015, 2)
            rod("wheel", 0.115, (x - 0.05, y, 0.115), (x + 0.05, y, 0.115), rubber(), 28, bevel=0.03, seg=3)
    return {"pitch": 23, "yaw": 32}


def chest_5():
    """The golden flight case, half open, light pours out."""
    W, D, H = 1.78, 1.20, 0.92
    cream_ = enamel("ivory", "#fff3d6", 0.3)
    red_p = metal("panel_g", "#f0a010", 0.36, body=0.45)       # gold panels, brighter gold profiles
    gl = lamp("treasure", "#ffb728", 1.15, 2.4)
    flight_case(W, D, H, 0.12, red_p, red_e(), gold_e(), paper(), t=0.12)
    brick("light", (W - 0.22, D - 0.22, 0.05), (0, 0, 0.12 + H - 0.02), gl)
    # lid tilted back on its hinge
    before = set(o.name for o in objs())
    flight_case(W, D, 0.40, 0.0, red_p, red_e(), gold_e(), paper(), t=0.12)
    brick("light", (W - 0.22, D - 0.22, 0.05), (0, 0, 0.0), gl)
    for x in (-1, 1):
        for y in (-1, 1):
            ball("ball", 0.13, (x * (W / 2 - 0.04), y * (D / 2 - 0.04), 0.37), gold_e(), n=28)
    put(gear_badge((0, 0, 0), 0.36, gold(), gold_e(), gl, 0.08), at=(0, 0, 0.42), rot=(-90, 0, 0))
    lid = [o for o in objs() if o.name not in before]
    put(put(lid, at=(0, -D / 2, 0)), rot=(-38, 0, 0))
    put(lid, at=(0, D / 2, 0.12 + H + 0.03))
    for x in (-1, 1):
        for y in (-1, 1):
            ball("ball", 0.13, (x * (W / 2 - 0.04), y * (D / 2 - 0.04), 0.15), gold_e(), n=28)
    # nuts and a gear peep out of the light
    put(big_nut(0.24, 0.16), at=(-0.42, -0.16, 1.16), rot=(48, 14, 10))
    put(big_nut(0.24, 0.16), at=(0.40, -0.10, 1.15), rot=(30, -26, 0))
    put(slab("g", gear(0.30, 9, 0.08), 0.10, chrome(), bevel=0.015, seg=3), at=(0.0, 0.06, 1.20), rot=(-20, 0, 0))
    slab("shield", fillet(rect(0.62, 0.62), 0.12, 6), 0.06, red(), bevel=0.02, seg=3, edge=red_e(), at=(0, -D / 2 - 0.01, 0.12 + H * 0.48))
    gear_badge((0, -D / 2 - 0.08, 0.12 + H * 0.48), 0.25, gold_e(), paper(), cream_, 0.10)
    for x in (-0.58, 0.58):
        latch((x, -D / 2 - 0.02, 0.12 + H * 0.80), red(), red_e(), 1.0)
    for x in (-0.66, 0.66):
        for y in (-0.40, 0.40):
            brick("foot", (0.26, 0.22, 0.12), (x, y, 0.06), gold_d(), 0.02, 3)
    return {"pitch": 22, "yaw": 30, "glow": 1.0}


ALL = {f.__name__: f for f in (crate1, crate2, crate3, gift, chest_1, chest_2, chest_3, chest_4, chest_5)}
