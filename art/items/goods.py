"""Icons: currencies, upgrade materials and container keys.

Every function builds one object about 2 units large, front side towards -Y, and may return
settings for studio.shoot().
"""
from paint import *
from paint import _into


def sm(prof, k=6):
    """A profile [(r, z[, material])...] made smooth between its points."""
    p = [(max(0.0, q[0]), q[1]) for q in spline([(a[0], a[1], 0) for a in prof], k)]
    p[0], p[-1] = tuple(prof[0][:2]), tuple(prof[-1][:2])
    return p


def big_nut(r=1.0, h=0.62, hole=0.52, m=None, e=None, d=None, turns=5):
    """A hex nut with a rounded edge and a thread inside."""
    m, e, d = m or gold(), e or gold_e(), d or gold_d()
    a = soft(nut("nut", r, h, m, hole, 14, 0, 32), r * 0.035, 3, e, 28)
    rh, c = r * hole, h * 0.10
    p = [(rh + 0.01, h / 2 - c * 0.6)]
    for g in range(turns):
        z = h / 2 - c - (h - 2 * c) * g / turns
        s = (h - 2 * c) / turns
        p += [(rh - r * 0.045, z - s * 0.35), (rh - r * 0.045, z - s * 0.50), (rh + 0.005, z - s * 0.95)]
    p += [(rh + 0.01, -h / 2 + c * 0.6)]
    return [a, lathe("thread", p, d, 64, 40, caps=False)]


# --------------------------------------------------------------- currencies --
def nuts():
    h = 0.66
    put(big_nut(h=h), at=(-0.62, 0.50, h / 2), rot=(0, 0, 50))
    put(big_nut(h=h), at=(-0.50, 0.60, h * 1.5 + 0.005), rot=(0, 0, 18))
    put(big_nut(h=h), at=(0.74, -0.30, 0.90), rot=(68, 0, 24))
    return {"pitch": 25}


def volts():
    """A power cell: yellow caps, glowing cyan body, a lightning bolt on it."""
    cy = lamp("cell", "#12b6dc", 0.55, False)
    fade(cy, "#7ff4ff", 0.25, 1.35)
    glass = enamel("cell_e", "#0a4f78", 0.2)
    r = 0.66
    lathe("cap0", fillet([(0.0, 0.0), (r, 0.0), (r, 0.36), (0.0, 0.36)], [0, 0.10, 0.04, 0], 6), yellow(), 72, 40)
    lathe("cap1", fillet([(0.0, 1.50), (r, 1.50), (r, 1.86), (0.0, 1.86)], [0, 0.04, 0.12, 0], 6), yellow(), 72, 40)
    for z in (0.36, 1.44):
        lathe("ring", fillet([(r * 0.8, z), (r * 1.045, z), (r * 1.045, z + 0.07), (r * 0.8, z + 0.07)], 0.02, 3), chrome(), 72, 40, loop=True)
    lathe("cell", [(r * 0.955, 0.40), (r * 0.955, 1.47)], cy, 72, 60, caps=False)
    for i in range(12):                                # dark ribs make the glow readable
        a = TAU * i / 12
        if math.sin(a) > -0.75:
            rod("rib", 0.028, (r * 0.965 * math.cos(a), r * 0.965 * math.sin(a), 0.40), (r * 0.965 * math.cos(a), r * 0.965 * math.sin(a), 1.47), glass, 12)
    lathe("pin", fillet([(0.0, 1.84), (0.24, 1.84), (0.24, 2.04), (0.0, 2.04)], [0, 0.01, 0.05, 0], 5), chrome(), 48, 40)
    b = fillet(zap(1.02, 1.12), 0.035, 4)
    z = slab("bolt", b, 0.16, lamp("bolt", "#ffc400", 0.75), bevel=0.035, seg=3, edge=lamp("bolt_e", "#fff0a0", 1.0, False))
    put(z, at=(0.0, -r - 0.03, 0.92), rot=(0, 0, 0))
    put(objs("bolt"), rot=(0, 0, 14))
    put(objs(), rot=(0, 13, 0))
    return {"glow": 0.7}


def octane():
    """A pressed-steel fuel can with a glass window full of amber fuel."""
    w, h, d = 1.56, 1.86, 0.70
    out = [(-w / 2, 0), (w / 2, 0), (w / 2, h * 0.80), (w * 0.27, h), (-w / 2, h)]
    can = slab("can", fillet(out, [0.20, 0.20, 0.16, 0.16, 0.20], 8), d, red(), bevel=0.13, seg=6, edge=None)
    slab("seam", fillet([(x * 1.035, 0.94 + (z - 0.94) * 1.03) for x, z in out], [0.22, 0.22, 0.18, 0.18, 0.22], 8), 0.10, enamel("red_deep", "#a81f16"), bevel=0.03, seg=3, edge=red_e())
    # window: a cream frame, fuel up to three quarters, a bright surface line
    fx, fz, fw, fh = -0.36, 0.88, 0.40, 1.24
    fr = slab("frame", fillet(rect(fw + 0.18, fh + 0.18), 0.26, 8), 0.10, ink(), bevel=0.03, seg=3, edge=ink_e(), at=(fx, -d / 2, fz))
    fuel = lamp("fuel", "#ff7a00", 0.9)
    fade(fuel, "#ffc02a", 0.45, 1.25)
    lvl = 0.74
    o = [(x, z) for x, z in fillet(rect(fw, fh), 0.19, 8)]
    slab("fuel", [(x, min(z, -fh / 2 + fh * lvl)) for x, z in o], 0.12, fuel, bevel=0.02, seg=2, at=(fx, -d / 2 - 0.02, fz))
    slab("air", [(x, max(z, -fh / 2 + fh * lvl)) for x, z in o], 0.12, enamel("air", "#7a3a1c", 0.12), bevel=0.02, seg=2, at=(fx, -d / 2 - 0.02, fz))
    brick("line", (fw * 0.98, 0.13, 0.045), (fx, -d / 2 - 0.02, fz - fh / 2 + fh * lvl), lamp("foam", "#ffe9a8", 1.2), 0.015, 3)
    # a pressed drop on the free half
    drop = [(0.0, 0.42), (0.10, 0.22), (0.23, 0.0), (0.24, -0.16), (0.14, -0.30), (0.0, -0.34)]
    q = [(p[0], p[1]) for p in spline([(x, z, 0) for x, z in drop], 7)]
    slab("drop", q + [(-x, z) for x, z in reversed(q[1:-1])], 0.10, paper(), bevel=0.035, seg=4, at=(0.32, -d / 2, 0.74))
    # triple handle and the spout
    for y in (-0.20, 0.0, 0.20):
        pipe("handle", spline([(-0.60, y, h - 0.03), (-0.58, y, h + 0.19), (-0.38, y, h + 0.25), (0.02, y, h + 0.25), (0.20, y, h + 0.18), (0.23, y, h - 0.03)], 7), 0.065, red() if y else red_e(), 16)
    a = Vector((0.60, 0, h * 0.90)); n = Vector((0.55, 0, 0.83)).normalized()
    aim(lathe("neck", fillet([(0.0, 0.0), (0.21, 0.0), (0.21, 0.16), (0.0, 0.16)], [0, 0, 0.03, 0], 4), chrome(), 40, 40), a, a + n)
    c = gear(0.27, 14, 0.035)
    k = slab("lid", c, 0.17, ink(), "XY", bevel=0.02, seg=2, edge=ink_e())
    aim(k, a + n * 0.24, a + n)
    return {"glow": 0.5}


def crest(s=1.0, k=10):
    half = [(0.0, 1.02), (0.20, 0.93), (0.44, 0.88), (0.86, 0.98)], [(0.86, 0.98), (0.92, 0.50), (0.88, 0.0), (0.66, -0.52), (0.33, -0.86), (0.0, -1.08)]
    a, b = [spline([(x, z, 0) for x, z in h], k) for h in half]
    h = [(p[0] * s, p[1] * s) for p in a[:-1] + b]
    return h + [(-x, z) for x, z in reversed(h[1:-1])]


def inset(pts, d):
    """The outline moved inwards by d."""
    n, out = len(pts), []
    area_ = sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(n))
    sg = 1 if area_ > 0 else -1
    for i in range(n):
        a, b, c = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n])
        u, w = (b - a).normalized(), (c - b).normalized()
        nu, nw = Vector((-u.y, u.x)) * sg, Vector((-w.y, w.x)) * sg
        q = (nu + nw)
        q = q.normalized() / max(0.35, q.normalized().dot(nu)) if q.length > 1e-4 else nu
        out.append(tuple(b + q * d))
    return out


def badge():
    """Alliance badge: gold crest, red and cream enamel, a gear in the middle."""
    o = crest()
    slab("back", o, 0.24, gold(), bevel=0.07, seg=5, edge=gold_e())
    f = inset(o, 0.135)
    put(slab("groove", inset(o, 0.115), 0.26, gold_d(), bevel=0.0), at=(0, -0.002, 0))
    left = [p for p in f if p[0] <= 1e-6]
    right = [p for p in f if p[0] >= -1e-6]
    slab("fieldL", left, 0.29, red(), bevel=0.02, seg=3)
    slab("fieldR", right, 0.29, enamel("wine", "#8e1a1a"), bevel=0.02, seg=3)
    g = slab("gear", gear(0.56, 8, 0.15, 0.40, 0.62), 0.44, gold(), bevel=0.035, seg=3, edge=gold_e(), at=(0, 0, 0.02))
    cut(g, rod("hole", 0.25, (0, -1, 0.02), (0, 1, 0.02), gold_d(), 48))
    put(lathe("disc", fillet([(0.0, 0.0), (0.27, 0.0), (0.27, 0.05), (0.0, 0.05)], [0, 0, 0.02, 0], 3), paper(), 48, 40), at=(0, -0.145, 0.02), rot=(90, 0, 0))
    put(nut("core", 0.15, 0.10, red(), 0, 10), at=(0, -0.22, 0.02), rot=(90, 0, 0))
    for x, z in ((-0.72, 0.80), (0.72, 0.80), (0.0, -0.90)):
        rivet(0.055, gold_e(), (x * 1.06, -0.125, z * 1.035), (0, -1, 0))
    put(objs(), rot=(-12, 0, 10))
    return {"shadow": 0.5}


def blueprint():
    """A drawing half unrolled: a gear and dimension lines in white."""
    W = 1.62
    deep = enamel("bp", "#1c62c4", 0.42, 0.5)
    back = enamel("bp_b", "#1a4c97", 0.5, 0.3)
    line = lamp("bp_l", "#eaf4ff", 0.55, False)
    # profile of the sheet: a flat part standing at an angle, its top curls into a roll
    slope = math.radians(64)
    n = Vector((0, -math.sin(slope), math.cos(slope)))         # out of the paper, to the viewer
    up = Vector((0, math.cos(slope), math.sin(slope)))
    L = 1.62
    path = [up * (L * i / 10) for i in range(11)]
    turns, r0, r1 = 2.35, 0.25, 0.10
    c = path[-1] - n * r0
    for i in range(1, 90):
        a = TAU * turns * i / 90
        r = r0 + (r1 - r0) * i / 90
        path.append(c + n * (r * math.cos(a)) + up * (r * math.sin(a)))
    # a small curl at the bottom
    low = []
    for i in range(1, 16):
        a = math.radians(105) * i / 15
        low.append(n * (0.20 - 0.20 * math.cos(a)) - up * (0.20 * math.sin(a)))
    path = list(reversed(low)) + path
    t = 0.016
    ps, v, f = path, [], []
    for i, p in enumerate(ps):
        a, b = ps[max(0, i - 1)], ps[min(len(ps) - 1, i + 1)]
        d = (b - a).normalized()
        q = Vector((0, -d.z, d.y))
        for x, s in ((-W / 2, 1), (W / 2, 1), (W / 2, -1), (-W / 2, -1)):
            v.append(Vector((x, 0, 0)) + p + q * (t * s))
    ids = []
    for i in range(len(ps) - 1):
        for j in range(4):
            f.append((i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) * 4 + (j + 1) % 4, (i + 1) * 4 + j)); ids.append(1 if j == 2 else 0)
    f += [(0, 1, 2, 3), tuple((len(ps) - 1) * 4 + j for j in range(4))]; ids += [0, 0]
    skin("sheet", v, f, ids, [deep, back], 40)

    def at(x, y):                                              # drawing coordinates -> on the paper
        return up * y + Vector((x, 0, 0)) + n * (t + 0.004)

    def stroke(pts, w=0.030, closed=False):
        sweep("ln", [(-w / 2, -0.004), (w / 2, -0.004), (w / 2, 0.006), (-w / 2, 0.006)], [at(*p) for p in pts], line, 1.0, up=tuple(n), cyclic=closed, smooth=10)

    m = W / 2 - 0.10
    stroke([(-m, 0.10), (m, 0.10)]); stroke([(-m, 1.46), (m, 1.46)]); stroke([(-m, 0.09), (-m, 1.47)]); stroke([(m, 0.09), (m, 1.47)])
    cx, cy = -0.10, 0.80
    stroke([(cx + x, cy + y) for x, y in gear(0.50, 9, 0.12, 0.36, 0.62)], 0.045, True)
    stroke([(cx + x, cy + y) for x, y in ngon(0.20, 40)], 0.045, True)
    stroke([(cx - 0.60, cy), (cx + 0.86, cy)], 0.018); stroke([(cx, cy - 0.60), (cx, cy + 0.60)], 0.018)
    stroke([(0.58, 0.30), (0.58, 1.30)], 0.022)
    for y in (0.30, 1.30):
        stroke([(0.52, y), (0.64, y)], 0.022)
    # a red elastic band on the roll
    e = [c + Vector((0.42, 0, 0)) + n * ((r0 + 0.035) * math.cos(a)) + up * ((r0 + 0.035) * math.sin(a)) for a in [TAU * i / 40 for i in range(40)]]
    sweep("band", rect(0.10, 0.03), e, red(), 1.0, up=(1, 0, 0), cyclic=True, smooth=40)
    put(objs(), rot=(0, -9, 0))
    return {"pitch": 20}


def rating():
    """Winner's cup made of a piston on its rod."""
    r = 0.62
    g = [(0.0, 1.62), (r * 0.50, 1.62), (r * 0.80, 1.70), (r * 0.93, 1.78), (r, 1.76), (r, 1.60), (r, 1.585)]
    for i in range(3):
        z = 1.54 - i * 0.13
        g += [(r, z + 0.035), (r * 0.93, z + 0.03), (r * 0.93, z - 0.03), (r, z - 0.035)]
    g += [(r, 1.16), (r, 0.98), (r * 0.98, 0.90), (r * 0.86, 0.80), (r * 0.55, 0.72), (0.0, 0.70)]
    p = lathe("piston", g, gold(), 72, 32, caps=False)
    for i in range(3):
        z = 1.54 - i * 0.13
        lathe("ring", fillet([(r * 0.9, z - 0.026), (r * 0.985, z - 0.026), (r * 0.985, z + 0.026), (r * 0.9, z + 0.026)], 0.008, 2), ink(), 72, 40, loop=True)
    # boss of the wrist pin faces the viewer
    rod("pin", 0.165, (0, -0.50, 0.99), (0, -r - 0.004, 0.99), chrome(), 48, bevel=0.022, seg=3)
    put(torus("clip", 0.185, 0.024, gold_e(), 56, 12), at=(0, -r + 0.020, 0.99), rot=(90, 0, 0))
    for s in (-1, 1):                                 # cup handles
        pipe("ear", spline([(s * 0.56, 0, 1.62), (s * 0.82, 0, 1.68), (s * 1.02, 0, 1.50), (s * 0.98, 0, 1.20), (s * 0.78, 0, 0.98), (s * 0.55, 0, 0.92)], 8), lambda t: 0.075 - 0.02 * abs(t - 0.4), gold(), 18)
    # connecting rod is the stem
    st = [(-0.15, 0.84), (0.15, 0.84), (0.115, 0.52), (0.20, 0.30), (-0.20, 0.30), (-0.115, 0.52)]
    slab("rod", st, 0.24, alu(), bevel=0.035, seg=3, edge=alu_e())
    slab("rib", [(-0.055, 0.78), (0.055, 0.78), (0.04, 0.42), (-0.04, 0.42)], 0.27, iron(), bevel=0.01, seg=2)
    lathe("foot", sm([(0.0, 0.36), (0.20, 0.36), (0.26, 0.30), (0.34, 0.26)], 5) + [(0.34, 0.22)], gold(), 60, 40)
    lathe("base", fillet([(0.0, 0.0), (0.60, 0.0), (0.52, 0.24), (0.0, 0.24)], [0, 0.04, 0.05, 0], 5), ink(), 8, 30, turn=TAU / 16)
    brick("plate", (0.34, 0.03, 0.115), (0, -0.535, 0.115), gold_e(), 0.012, 3, rot=(-14, 0, 0))


# ---------------------------------------------------------------- materials --
def plate_bent(name, W, L, fn, t, m, edge, cols=14, rows=28, jag=0.0, seed=1):
    """A strip of metal bent by fn(u, v) -> point, with ragged short ends."""
    rnd = random.Random(seed)
    k = [rnd.uniform(-1, 1) for _ in range(cols + 2)]
    k2 = [rnd.uniform(-1, 1) for _ in range(cols + 2)]
    P_ = []
    for j in range(rows + 1):
        for i in range(cols + 1):
            u, v = i / cols - 0.5, j / rows
            if j == 0:
                v += jag * k[i]
            if j == rows:
                v += jag * k2[i]
            P_.append(Vector(fn(u * W, (v - 0.5) * L)))
    c = cols + 1
    f = [(j * c + i, j * c + i + 1, (j + 1) * c + i + 1, (j + 1) * c + i) for j in range(rows) for i in range(cols)]
    o = mesh(name, P_, f, m, 50)
    s = o.modifiers.new("solid", "SOLIDIFY"); s.thickness, s.offset, s.use_even_offset = t, 0, True
    if edge:
        o.data.materials.append(edge); s.material_offset_rim = 1
    bev(o, t * 0.25, 2, 40)
    return o


def scrap():
    """A big broken gear leaning on torn sheet metal, a bolt in front."""
    st = metal("scrap_a", "#8793a8", 0.38); stain(st, "#8a4a22", 2.6, 0.50, 0.66, 0.75, 0.2, 0.15)
    pt = enamel("scrap_b", "#e4572b", 0.4, 0.6); stain(pt, "#8d97a6", 3.0, 0.57, 0.62, 0.4, 0.9, 0.2, seed=3)
    gm = metal("scrap_g", "#94a4bd", 0.34, brushed=0.05); stain(gm, "#a35a28", 1.9, 0.56, 0.70, 0.7, 0.2, 0.1, seed=8)
    e = metal("scrap_e", "#eef3f9", 0.25)
    st["card"], gm["card"] = 0.8, 0.45

    def wave(x, y):                                   # a twisted strip at the back
        a = y * 0.8
        return x * math.cos(a), x * math.sin(a) * 0.9 + 0.14 * math.sin(y * 3), y
    put(plate_bent("p1", 0.86, 1.9, wave, 0.085, st, e, jag=0.05), at=(-0.50, 0.50, 1.10), rot=(6, -20, 22))

    def fold(x, y):                                   # a torn piece of an orange wing
        return x, y, 0.40 * abs(y) ** 1.4 + 0.07 * math.sin(x * 4)
    put(plate_bent("p2", 1.15, 1.8, fold, 0.085, pt, e, jag=0.06, seed=4), at=(0.70, 0.30, 0.78), rot=(66, 16, 30))
    # the gear lost a tooth with a piece of the rim, the next one is chipped
    o, s = gear(0.92, 10, 0.21, 0.40, 0.60), math.pi / 10
    at = lambda i, da, r: (r * math.cos(TAU * i / 10 + da * s), r * math.sin(TAU * i / 10 + da * s))
    o[8:12] = [at(2, -0.6, 0.71), at(2, -0.42, 0.79), at(2, -0.10, 0.75), at(2, 0.12, 0.90), at(2, 0.4, 0.92), at(2, 0.6, 0.71)]
    o[4:8] = [at(1, -0.75, 0.70), at(1, -0.45, 0.55), at(1, -0.10, 0.62), at(1, 0.25, 0.49), at(1, 0.62, 0.60), at(1, 0.85, 0.70)]
    g = slab("gear", o, 0.32, gm, bevel=0.030, seg=3, edge=e)
    cut(g, rod("h", 0.29, (0, -1, 0), (0, 1, 0), gm, 56))
    put(g, at=(-0.14, -0.50, 0.90), rot=(-20, 0, 10))
    from fx import bolt
    put(bolt("b", 0.29, 0.74, alu(), True), at=(0.62, -0.86, 0.20), rot=(0, 82, -28))
    return {"pitch": 18}


def carbon():
    """Woven plates with a blue sheen."""
    m = mat("weave", "#161c29", 0.0, 0.30, coat=1.0)
    nt, b = m.node_tree, P(m)
    # twill weave: strands take turns lying along x and y
    tc, sp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sp.inputs[0])

    def op(kind, a, c=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = kind
        for i, x in enumerate((a, c)):
            if x is None:
                continue
            if hasattr(x, "is_output"):
                nt.links.new(x, n.inputs[i])
            else:
                n.inputs[i].default_value = x
        return n.outputs[0]
    N = 7.0
    x, y = op("MULTIPLY", sp.outputs[0], N), op("MULTIPLY", sp.outputs[1], N)
    s = op("FLOORED_MODULO", op("ADD", op("FLOOR", x), op("FLOOR", y)), 4.0)
    warp = op("LESS_THAN", s, 1.5)
    fx_, fy_ = op("FRACT", x), op("FRACT", y)
    hx = op("SINE", op("MULTIPLY", fx_, math.pi)); hy = op("SINE", op("MULTIPLY", fy_, math.pi))
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "FLOAT"
    nt.links.new(warp, mix.inputs[0]); nt.links.new(hx, mix.inputs[2]); nt.links.new(hy, mix.inputs[3])
    _into(m, "Base Color", "#37609f", op("MULTIPLY", warp, 0.80))
    _into(m, "Base Color", "#070a11", op("SUBTRACT", 1.0, op("POWER", mix.outputs[0], 0.5)))
    _into(m, "Roughness", 0.5, warp)
    bump(m, mix.outputs[0], 0.35, 0.02)
    e = lamp("carbon_e", "#5b97f2", 0.20, False)
    shape = fillet([(-1, -0.72), (-0.72, -1), (0.72, -1), (1, -0.72), (1, 0.72), (0.72, 1), (-0.72, 1), (-1, 0.72)], 0.10, 5)
    for i, (dx, dy, a) in enumerate(((-0.02, 0.04, 6), (0.06, -0.04, -9), (-0.04, 0.02, 14))):
        o = slab("ply", shape, 0.17, m, "XY", bevel=0.032, seg=3, edge=e)
        apply(o)
        uv = o.data.uv_layers.new(name="UVMap")
        for l in o.data.loops:
            c = o.data.vertices[l.vertex_index].co
            uv.data[l.index].uv = (c.x + c.z * 0.5, c.y + c.z * 0.5)
        put(o, at=(dx, dy, 0.10 + i * 0.30), rot=(0, 0, a))
        for sx in (-1, 1):                             # spacers between the plates
            for sy in (-1, 1):
                if i:
                    put(rod("spacer", 0.10, (sx * 0.62, sy * 0.62, -0.13), (sx * 0.62, sy * 0.62, 0.09), alu(), 24), at=(dx, dy, 0.10 + i * 0.30), rot=(0, 0, a))
    for sx in (-1, 1):                                 # screws on the top one
        for sy in (-1, 1):
            put(put(screw(0.13, 0.08), at=(sx * 0.62, sy * 0.62, 0)), at=(-0.04, 0.02, 0.785), rot=(0, 0, 14))
    return {"pitch": 34, "rim": 1.3}


def ingot(L=1.0, W=0.50, H=0.34, m=None, e=None, d=None):
    """A cast bar: sloping sides, a stamped recess on top."""
    def ring(s, z):
        return [(x, y, z) for x, y in fillet(rect(L * 2 * s[0], W * 2 * s[1]), 0.07, 5)]
    a, b = (1.0, 1.0), (0.86, 0.72)
    rows = [ring(a, 0), ring(a, H * 0.12), ring(b, H * 2)]
    o = soft(loft("ingot", rows, m, smooth=40), 0.045, 4, e, 40)
    rec = loft("rec", [[(x, y, H * 2 - 0.07) for x, y in fillet(rect(L * 1.16, W * 0.86), 0.06, 5)], [(x, y, H * 2 + 0.1) for x, y in fillet(rect(L * 1.44, W * 1.10), 0.08, 5)]], d, smooth=40)
    return [o, rec]


def titan():
    """Three anodised titanium bars in a stack."""
    m = metal("titan", "#8f8cff", 0.27, brushed=0.10, body=0.12)
    fade(m, "#5b8dff", -0.15, -1.05, axis=0)           # heat tint: blue at one end, violet-pink at the other
    fade(m, "#c98bff", 0.20, 1.10, axis=0)
    e, d = metal("titan_e", "#e9e8ff", 0.20, body=0.2), metal("titan_d", "#4a41b8", 0.4, body=0.2)
    m["card"], d["card"] = 0.40, 0.25                  # big flat faces: a whole card in them looks like plastic
    H = 0.30
    for x, y, z, a in ((-0.02, -0.52, 0.0, 0), (0.05, 0.58, 0.0, 3), (0.03, 0.02, H * 2 + 0.005, -4)):
        o, rec = ingot(1.04, 0.49, H, m, e, d)
        apply(o)
        cut(o, rec)
        put(o, at=(x, y, z), rot=(0, 0, a))
        put(nut("mark", 0.17, 0.06, e, 0.5, 8), at=(x, y, z + H * 2 - 0.055), rot=(0, 0, a))
    put(objs(), rot=(0, 0, -14))
    return {"pitch": 27}


# --------------------------------------------------------------------- keys --
def key_rust():
    """An old skeleton key: a clover bow, a long thin shank, a toothed bit."""
    m = metal("rust", "#a08468", 0.46); stain(m, "#8a3f17", 2.4, 0.42, 0.58, 0.85, 0.05, 0.25); stain(m, "#4c2413", 5.0, 0.56, 0.70, 0.9, 0.0, 0.2, seed=4)
    e = metal("rust_e", "#d9b48c", 0.36); stain(e, "#b4622a", 3.0, 0.45, 0.6, 0.7, 0.2)
    t = 0.125
    for a in (90, 210 - 25, 330 + 25):                # three loops of the bow
        x, z = 0.30 * math.cos(math.radians(a)), 0.30 * math.sin(math.radians(a))
        put(torus("loop", 0.265, t, m, 56, 18), at=(x, 0, 1.42 + z), rot=(90, 0, 0))
    ball("knot", 0.20, (0, 0, 1.40), m, n=32)
    pr = [(0.0, 1.16), (0.13, 1.16), (0.20, 1.10), (0.20, 1.03), (0.13, 0.98), (0.11, 0.94), (0.16, 0.88), (0.16, 0.82), (0.105, 0.76), (0.095, 0.40), (0.095, -0.55), (0.13, -0.60), (0.13, -0.66), (0.095, -0.71), (0.095, -0.98), (0.07, -1.02), (0.0, -1.03)]
    lathe("shank", [(r * 1.35, z) for r, z in pr], m, 40, 32, caps=False)
    bit = [(0.05, -0.40), (0.64, -0.40), (0.64, -0.55), (0.50, -0.55), (0.50, -0.63), (0.64, -0.63), (0.64, -0.92), (0.46, -0.92), (0.46, -0.80), (0.34, -0.80), (0.34, -0.92), (0.05, -0.92)]
    slab("bit", [(x * 1.12, (z + 0.66) * 1.2 - 0.66) for x, z in bit], 0.19, m, bevel=0.026, seg=2, edge=e)
    put(objs(), rot=(0, 42, 0))
    return {"yaw": 16, "shadow": 0.45}


def tag(outline, m, e, t=0.10):
    return slab("tag", outline, t, m, bevel=0.03, seg=3, edge=e)


def key_port():
    """Heavy container key: a square grip, a thick hexagonal shank, blocks for teeth, a blue tag."""
    g = fillet(rect(0.98, 0.84), 0.20, 8)
    bow = slab("bow", g, 0.30, iron(), bevel=0.05, seg=4, edge=iron_e(), at=(0, 0, 1.30))
    h = slab("hole", fillet(rect(0.52, 0.38), 0.12, 6), 1.0, iron(), at=(0, 0, 1.32))
    apply(bow); cut(bow, h)
    put(slab("collar", fillet(rect(0.62, 0.20), 0.05, 4), 0.42, enamel("steelblue", "#3a4658", 0.35), bevel=0.03, seg=3, edge=ink_e()), at=(0, 0, 0.82))
    put(lathe("shank", [(0.165, -1.02), (0.185, -0.98), (0.185, 0.80)], alu(), 6, 30), rot=(0, 0, 0))
    for z in (0.62, 0.50):
        lathe("rib", fillet([(0.1, z - 0.035), (0.235, z - 0.035), (0.235, z + 0.035), (0.1, z + 0.035)], 0.015, 3), iron(), 40, 40, loop=True)
    for z, w1, w2, hh in ((-0.86, 0.52, 0.36, 0.20), (-0.55, 0.36, 0.52, 0.20), (-0.24, 0.52, 0.52, 0.16)):
        slab("tooth", fillet([(-w2, -hh / 2), (w1, -hh / 2), (w1, hh / 2), (-w2, hh / 2)], 0.03, 3), 0.26, alu(), bevel=0.025, seg=3, edge=alu_e(), at=(0, 0, z))
    put(objs(), rot=(0, 40, 0))
    # the tag hangs straight down from the grip
    p = Vector((0.98, 0, 0.72))
    put(torus("wire", 0.20, 0.028, chrome(), 48, 12), at=(1.10, -0.02, 0.80), rot=(90, 0, 24))
    o = fillet([(-0.36, -0.50), (0.36, -0.50), (0.36, 0.28), (0.16, 0.48), (-0.16, 0.48), (-0.36, 0.28)], 0.08, 5)
    q = [tag(o, blue(), blue_e(), 0.12)]
    apply(q[0]); cut(q[0], rod("h", 0.085, (0, -1, 0.33), (0, 1, 0.33), blue(), 32))
    for z in (-0.30, -0.10):
        q.append(brick("mark", (0.44, 0.03, 0.10), (0, -0.066, z), paper(), 0.012, 3))
    put(q, at=(1.12, -0.14, 0.26), rot=(0, -8, 14))
    return {"yaw": 16, "shadow": 0.45}


def key_named():
    """The champion's key: a gear-shaped gold bow with a red enamel star."""
    b = slab("bow", gear(0.70, 10, 0.11, 0.44, 0.66), 0.26, gold(), bevel=0.035, seg=3, edge=gold_e(), at=(0, 0, 1.18))
    apply(b); cut(b, rod("h", 0.47, (0, -1, 1.18), (0, 1, 1.18), gold(), 72))
    put(torus("lip", 0.485, 0.04, gold_e(), 72, 12), at=(0, -0.13, 1.18), rot=(90, 0, 0))
    put(lathe("disc", [(0.0, 0.0), (0.48, 0.0)], enamel("wine", "#8e1a1a"), 60, 40, caps=False), at=(0, -0.03, 1.18), rot=(90, 0, 0))
    slab("star", fillet(star(0.46, 0.20), 0.025, 4), 0.30, red(), bevel=0.05, seg=4, edge=red_e(), at=(0, -0.02, 1.16))
    pr = [(0.0, 0.54), (0.20, 0.54), (0.24, 0.48), (0.24, 0.40), (0.17, 0.35), (0.14, 0.30), (0.19, 0.24), (0.19, 0.18), (0.13, 0.12), (0.125, -0.95), (0.19, -1.00), (0.19, -1.06), (0.10, -1.14), (0.0, -1.17)]
    lathe("shank", pr, gold(), 48, 32, caps=False)
    bit = [(0.05, -0.36), (0.34, -0.36), (0.42, -0.28), (0.54, -0.28), (0.54, -0.42), (0.66, -0.42), (0.66, -0.56), (0.48, -0.56), (0.48, -0.66), (0.66, -0.66), (0.66, -0.80), (0.54, -0.80), (0.54, -0.94), (0.42, -0.94), (0.34, -0.86), (0.05, -0.86)]
    slab("bit", bit, 0.20, gold(), bevel=0.028, seg=3, edge=gold_e())
    slab("gem", fillet(rect(0.15, 0.15), 0.02, 2), 0.24, red(), bevel=0.03, seg=2, edge=red_e(), at=(0.27, 0, -0.61))
    # small wings under the bow: the outline differs from the other two keys
    w = [(0.10, 0.46), (0.62, 0.60), (0.56, 0.46), (0.44, 0.42), (0.44, 0.32), (0.30, 0.30), (0.28, 0.20), (0.10, 0.20)]
    for q in (w, [(-x, z) for x, z in w]):
        slab("wing", fillet(q, 0.03, 3), 0.15, gold(), bevel=0.025, seg=3, edge=gold_e())
    put(objs(), rot=(0, 40, 0))
    return {"yaw": 14, "shadow": 0.45}


ALL = {f.__name__: f for f in (nuts, volts, octane, badge, blueprint, rating, scrap, carbon, titan, key_rust, key_port, key_named)}
