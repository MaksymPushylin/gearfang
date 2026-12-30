"""Meshes used in flight and on the road (assets/items/fx.glb), at most 400 triangles each.

Nose, muzzle and claws look along +Y (forward in Blender, -Z in Godot). Flying things are
centred on the origin, things lying on the road stand on z = 0. Colours of the birds, the
stinger and the hook follow the cars that throw them (scripts/data/cars.gd).
"""
from kit import *
from pickups import cream, steel, dark, flame


def fwd(x):
    """Built along +Z -> looks along +Y (what was at -Y becomes the top)."""
    return put(x, rot=(-90, 0, 0))


def rocket_fly():
    red = mat("red", "#e0452f", 0.0, 0.3, coat=1.0)
    r = [lathe("hull", [(0.10, -0.42, 0), (0.15, -0.28, 0), (0.17, -0.08, 1), (0.17, 0.03, 0), (0.155, 0.20, 0), (0.115, 0.36, 0), (0.055, 0.465, 0), (0.0, 0.51, 0)], [red, cream()], 10, 50, caps=False),
         lathe("nozzle", [(0.09, -0.40, 0), (0.118, -0.48, 0), (0.06, -0.475, 1)], [dark(), flame()], 8, 40, caps=False),
         lathe("flame", [(0.07, -0.47), (0.10, -0.55), (0.0, -0.79)], flame(), 8, 60, caps=False)]
    fin = [(0.11, -0.42), (0.23, -0.54), (0.33, -0.52), (0.33, -0.36), (0.16, -0.06)]
    for i in range(4):
        r.append(put(slab("fin", fin, 0.045, cream(), bevel=0.012), rot=(0, 0, 45 + 90 * i)))
    return centre(fwd(r), 1.3)


def mine_live():
    body, belt, lamp = mat("mine", "#3f4552", 0.35, 0.42), mat("mine_g", "#ff3018", 0.0, 0.4, emit=0.3), mat("lamp", "#ff2414", 0.0, 0.25, emit=0.6)
    r = [lathe("plate", [(0.385, 0.0, 0), (0.40, 0.06, 0), (0.345, 0.125, 1), (0.285, 0.155, 0), (0.165, 0.20, 3), (0.155, 0.235, 3), (0.12, 0.24, 2), (0.10, 0.30, 2), (0.0, 0.335, 2)],
               [body, belt, lamp, steel()], 16, 48, caps=False)]
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        d = Vector((math.cos(a), math.sin(a), 0.22))
        p = Vector((0.335 * math.cos(a), 0.335 * math.sin(a), 0.055))
        r.append(aim(lathe("horn", [(0.062, 0.0, 0), (0.055, 0.075, 0), (0.038, 0.075, 1), (0.0, 0.19, 1)], [body, steel()], 4, 50, caps=False), p, p + d, 45))
    o = stand(r)
    lo, hi = bounds(o)
    return put(o, scale=1.0 / (hi.x - lo.x))


def bird():
    """A raven with a rocket motor."""
    coal, slate, beak, eye = mat("coal", "#262c40", 0.1, 0.38, coat=0.6), mat("slate", "#8fa3c8", 0.1, 0.45), mat("beak", "#ffb02e", 0.2, 0.35), mat("eye", "#ff2a1a", 0.0, 0.4, emit=0.8)
    b = lathe("body", [(0.045, -0.27, 0), (0.09, -0.13, 0), (0.108, 0.0, 0), (0.088, 0.10, 0), (0.102, 0.18, 0), (0.070, 0.255, 1), (0.036, 0.33, 1), (0.0, 0.42, 1)], [coal, beak], 8, 60, caps=False)
    r = flat(fwd([b]))
    wing = [(0.03, 0.13), (0.17, 0.20), (0.29, 0.14), (0.27, 0.02), (0.05, -0.10)]
    w = [slab("wing", wing, 0.034, coal, "XY", bevel=0.010)]
    # Long finger feathers: the raven's own silhouette.
    for x, y, L, a in ((0.285, 0.10, 0.21, -58), (0.255, 0.05, 0.22, -40), (0.19, 0.01, 0.20, -22), (0.115, -0.02, 0.17, -8)):
        f = extrude("feather", [(-0.030, 0.03), (0.030, 0.03), (0.010, -L), (-0.024, -L * 0.80)], 0.016, slate, "XY")
        w.append(put(f, at=(x, y, -0.004), rot=(0, 0, -a)))
    put(w, rot=(0, -20, 0))
    r += put(w, at=(0.04, 0, 0.02)) + flip(w)
    for a in (-24, 0, 24):
        f = extrude("tail", [(-0.03, 0.0), (0.03, 0.0), (0.038, -0.19), (-0.038, -0.19)], 0.016, slate if a else coal, "XY")
        r.append(put(f, at=(0, -0.20, 0.02 + (0.0 if a else 0.006)), rot=(0, 0, a)))
    e = lathe("eye", [(0.0, -0.026), (0.024, 0.0), (0.0, 0.026)], eye, 4, 20)
    put(e, at=(0.075, 0.20, 0.035), rot=(0, 60, 0))
    r += [e] + flip(e)
    r += flat(put(fwd([lathe("jet", [(0.035, 0.0), (0.045, -0.04), (0.0, -0.17)], flame(), 6, 60, caps=False)]), at=(0, -0.26, -0.03)))
    return centre(r, 0.8)


def sting():
    """The scorpion's tail tip as a dart: armoured beads, a bulb, a curved needle with poison."""
    sand, plum, poison = mat("sand", "#d6a343", 0.1, 0.35, coat=0.6), mat("plum", "#5a3273", 0.1, 0.4), mat("poison", "#a8ff2a", 0.0, 0.4, emit=0.5)
    prof, z = [], -0.46
    for q, L in ((0.070, 0.12), (0.085, 0.13), (0.100, 0.14)):
        prof += [(q * 0.62, z, 1), (q, z + L * 0.30, 0), (q * 0.96, z + L * 0.72, 0)]
        z += L
    prof += [(0.060, z, 1), (0.125, z + 0.07, 0), (0.135, z + 0.14, 0), (0.095, z + 0.22, 0), (0.05, z + 0.27, 1)]
    r = [lathe("tail", prof, [sand, plum], 8, 50)]
    top = z + 0.255
    r.append(pipe("needle", [(0, 0, top), (0, -0.045, top + 0.09), (0, -0.05, top + 0.17)], [0.052, 0.042, 0.030], plum, 6))
    r.append(pipe("tip", [(0, -0.05, top + 0.165), (0, -0.030, top + 0.23), (0, 0.015, top + 0.31)], [0.032, 0.022, 0.002], poison, 6))
    r.append(lathe("ring", [(0.128, z + 0.085), (0.148, z + 0.105), (0.128, z + 0.125)], poison, 8, 30, caps=False))
    for i in range(3):
        r.append(put(extrude("fin", [(0.05, -0.44), (0.16, -0.49), (0.16, -0.41), (0.07, -0.31)], 0.02, plum, "XZ"), rot=(0, 0, 90 + 120 * i)))
    return centre(fwd(r), 0.9)


def hook():
    """The kraken's grapple: three claws that close ahead."""
    sea, mint = mat("sea", "#1b5a70", 0.2, 0.35, coat=0.8), mat("mint", "#5cf5c0", 0.0, 0.4, emit=0.4)
    r = [lathe("hub", [(0.045, -0.13, 1), (0.085, -0.10, 0), (0.115, -0.03, 2), (0.115, 0.015, 0), (0.095, 0.07, 1), (0.05, 0.10, 1), (0.0, 0.15, 1)], [sea, steel(), mint], 9, 45)]
    path = [(0.07, 0, 0.0), (0.19, 0, 0.02), (0.275, 0, 0.12), (0.27, 0, 0.26), (0.17, 0, 0.365), (0.075, 0, 0.40)]
    sec = [(-0.032, -0.026), (0.032, -0.026), (0.022, 0.030), (-0.022, 0.030)]
    for i in range(3):
        c = [sweep("claw", sec, path, steel(), [1.25, 1.2, 1.1, 0.95, 0.7, 0.12], up=(0, 0, 1), smooth=30),
             brick("knuckle", (0.10, 0.10, 0.10), (0.205, 0, 0.035), sea, rot=(0, -30, 0))]
        r += flat(put(c, rot=(0, 0, 120 * i + 90)))
    eye = torus("eye", 0.052, 0.020, steel(), 7, 4)
    r += flat(put(eye, at=(0, 0, -0.17), rot=(90, 0, 0)))
    return centre(fwd(r), 0.7)


def spike():
    band = mat("red", "#e0452f", 0.0, 0.3, coat=1.0)
    s = lathe("spike", [(0.115, -0.30, 1), (0.13, -0.28, 1), (0.13, -0.235, 1), (0.088, -0.215, 2), (0.080, -0.145, 0), (0.092, -0.135, 0), (0.048, 0.10, 0), (0.0, 0.30, 0)], [steel(), dark(), band], 10, 40)
    return centre(fwd([s]), 0.6)


def ice():
    """Ragged crystals growing out of the road."""
    deep, mid, tip = mat("ice_d", "#3f9be0", 0.0, 0.12, coat=0.6, emit=0.05), mat("ice_m", "#8fd6fb", 0.0, 0.1, coat=0.6, emit=0.08), mat("ice_t", "#e2f7ff", 0.0, 0.1, coat=0.6, emit=0.10)
    rnd = random.Random(5)
    r = []
    spec = [(0.02, 0.03, 0.17, 0.92, 4, 60), (0.24, 0.02, 0.13, 0.66, 24, 10), (-0.22, 0.10, 0.14, 0.70, -22, 160), (0.06, -0.24, 0.12, 0.52, 25, 270),
            (-0.10, -0.20, 0.11, 0.44, 30, 235), (0.04, 0.26, 0.12, 0.56, 24, 85), (0.34, -0.17, 0.085, 0.34, 38, 330), (-0.36, -0.06, 0.09, 0.36, 40, 185), (0.28, 0.23, 0.08, 0.32, 38, 40), (-0.24, 0.29, 0.075, 0.30, 36, 130)]
    for x, y, w, h, lean, to in spec:
        k = 5
        a0 = rnd.random() * TAU
        ring = lambda s, z, j=0.0: [(w * s * math.cos(a0 + TAU * i / k), w * s * math.sin(a0 + TAU * i / k), z * (1 + j * math.sin(a0 * 3 + i * 2.1))) for i in range(k)]
        v = ring(0.85, -0.06) + ring(1.0, h * 0.42, 0.10) + ring(0.86, h * 0.70, 0.14) + [(w * 0.18 * math.cos(a0), w * 0.18 * math.sin(a0), h)]
        f, ids = [], []
        for q in range(2):
            for i in range(k):
                j = (i + 1) % k
                f.append((q * k + i, q * k + j, q * k + k + j, q * k + k + i)); ids.append(0 if q == 0 else 1)
        for i in range(k):
            f.append((2 * k + i, 2 * k + (i + 1) % k, 3 * k)); ids.append(2 if i % 2 == 0 else 1)
        c = skin("crystal", v, f, ids, [deep, mid, tip], 0)
        ax = Vector((-math.sin(math.radians(to)), math.cos(math.radians(to)), 0))
        c.matrix_basis = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(abs(lean)), 4, ax)
        r.append(c)
    for o in r:                                       # the feet are cut level with the road
        apply(o)
        for v in o.data.vertices:
            v.co.z = max(0.0, v.co.z)
    lo, hi = bounds(r)
    return put(put(r, at=(-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, 0)), scale=1.2 / max(hi - lo))


def sheet_metal(name, cols, rows, fn, m_top, m_back, t=0.018):
    """A bent plate from a grid: fn(u, v) -> point, u and v 0..1. The back has its own colour."""
    top = [Vector(fn(i / cols, j / rows)) for j in range(rows + 1) for i in range(cols + 1)]
    c = cols + 1
    q = [(j * c + i, j * c + i + 1, (j + 1) * c + i + 1, (j + 1) * c + i) for j in range(rows) for i in range(cols)]
    nrm = [Vector((0, 0, 0)) for _ in top]
    for f in q:
        n = (top[f[2]] - top[f[0]]).cross(top[f[3]] - top[f[1]])
        for i in f:
            nrm[i] += n
    back = [p - n.normalized() * t for p, n in zip(top, nrm)]
    k = len(top)
    f = list(q) + [tuple(k + i for i in reversed(x)) for x in q]
    ids = [0] * len(q) + [1] * len(q)
    rim = [i for i in range(c)] + [j * c + cols for j in range(1, rows + 1)] + [rows * c + i for i in range(cols - 1, -1, -1)] + [j * c for j in range(rows - 1, 0, -1)]
    for a, b in zip(rim, rim[1:] + rim[:1]):
        f.append((a, b, k + b, k + a)); ids.append(1)
    return skin(name, top + back, f, ids, [m_top, m_back], 30)


def debris_a():
    """A torn painted panel, bent in the middle."""
    paint, raw = mat("paint", "#ffffff", 0.0, 0.3, paint=MAIN), mat("raw", "#5b6270", 0.6, 0.5)
    tear = [0.0, 0.05, -0.02, 0.07, 0.01]

    def f(u, v):
        x, y = (u - 0.5) * 0.50, (v - 0.5) * 0.36
        x += tear[int(round(v * 4)) % 5] * (0.9 if u > 0.9 else 0.35 if u > 0.6 else 0)
        y += tear[int(round(u * 5)) % 5] * (0.8 if v < 0.1 else 0)
        z = 0.10 * math.cos(u * 3.0 - 1.4) + (0.09 * (v - 0.55) if v > 0.5 else 0) + 0.05 * math.sin(v * 5 + u * 2)
        return x, y, z

    r = [sheet_metal("panel", 5, 4, f, paint, raw)]
    r.append(brick("rib", (0.30, 0.045, 0.03), (-0.04, 0.02, 0.045), raw, rot=(0, 8, 14)))
    return centre(r, 0.5)


def debris_b():
    """The torn-off corner of a bumper with its orange lamp."""
    plast, raw, lamp = mat("plast", "#59657a", 0.0, 0.45, coat=0.3), mat("raw", "#5b6270", 0.6, 0.5), mat("orange", "#ff8a1c", 0.0, 0.3, coat=0.8, emit=0.15)
    run = spline([(-0.27, 0.07, 0), (-0.05, 0.12, 0), (0.12, 0.07, 0), (0.19, -0.10, 0)], 4)
    prof = [(-0.09, -0.10), (0.0, -0.115), (0.03, 0.0), (0.0, 0.105), (-0.09, 0.09)]
    tear = [0.0, 0.10, 0.015, 0.09, 0.03]

    def f(u, v):
        t, j = u * (len(run) - 1), int(round(v * 4))
        i = min(int(t), len(run) - 2)
        p = Vector(run[i]).lerp(Vector(run[i + 1]), t - i)
        d = (Vector(run[i + 1]) - Vector(run[i])).normalized()
        o = Vector((-d.y, d.x, 0))
        q = p + o * prof[j][0] + d * (tear[j] if u < 0.01 else 0.0)
        return q.x, q.y, prof[j][1]

    r = [sheet_metal("bumper", 6, 4, f, plast, raw, 0.022)]
    r.append(brick("lamp", (0.12, 0.03, 0.075), (0.098, 0.128, 0.025), lamp, 0.012, rot=(0, 0, -30)))
    r.append(brick("strip", (0.17, 0.02, 0.034), (-0.10, 0.142, 0.01), cream(), 0.0, rot=(0, 0, 12)))
    return centre(r, 0.5)


def bolt(name, r, L, m, hi=False, m2=None):
    """Hex bolt standing on its thread, head up; r — corner radius of the head."""
    h = r * 0.85
    n, k = (32, 8) if hi else (7, 1)
    p = [(r * 0.50, 0.0)]
    if hi:
        z = 0.0
        while z < L * 0.62:
            p += [(r * 0.50, z), (r * 0.58, z + r * 0.07), (r * 0.50, z + r * 0.14)]
            z += r * 0.16
        p[0] = (r * 0.42, -r * 0.08)
    p.append((r * 0.52, L))
    s = lathe("shank", p, m2 or m, n, 50)
    head = nut("head", r, h, m, 0, k, 0, 28)
    head.location = (0, 0, L + h / 2)
    out = [s, head]
    if hi:
        out.append(lathe("washer", fillet([(r * 0.5, L - r * 0.14), (r * 1.12, L - r * 0.14), (r * 1.12, L), (r * 0.5, L)], r * 0.05, 3), m, 48, 40, loop=True))
    return out


def debris_c():
    """Two bolts and a nut flying out together."""
    gold = mat("gold", "#f2a71b", 0.8, 0.3)
    r = flat(put(bolt("b1", 0.105, 0.17, steel()), at=(-0.05, 0.02, -0.14), rot=(18, -32, 0)))
    r += flat(put(bolt("b2", 0.085, 0.13, mat("bolt_d", "#6b768a", 0.7, 0.35)), at=(0.13, 0.05, -0.02), rot=(-50, 58, 0)))
    r += flat(put(nut("n", 0.10, 0.075, gold, 0.55, 1), at=(0.10, -0.06, -0.12), rot=(64, 12, 20)))
    return centre(r, 0.5)


def tire():
    """A torn-off wheel, its axle along X like on the car."""
    rub, rim = mat("rubber", "#2a2e37", 0.0, 0.75), steel()
    r = [lathe("tyre", [(0.215, -0.10), (0.30, -0.125), (0.345, -0.09), (0.35, 0.0), (0.345, 0.09), (0.30, 0.125), (0.215, 0.10)], rub, 16, 42, loop=True)]
    r.append(lathe("rim", [(0.225, 0.095, 0), (0.205, 0.105, 0), (0.185, 0.02, 1), (0.0, 0.0, 1)], [rim, dark()], 10, 40, caps=False))
    r.append(lathe("back", [(0.225, -0.100, 0), (0.17, -0.085, 1), (0.0, -0.05, 1)], [rim, dark()], 10, 30, caps=False))
    for i in range(5):
        r.append(put(brick("spoke", (0.20, 0.062, 0.05), (0.105, 0, 0.055), rim), rot=(0, 0, 72 * i + 90)))
    r.append(lathe("hub", [(0.065, 0.05), (0.055, 0.105), (0.0, 0.11)], mat("red", "#e0452f", 0.0, 0.3, coat=1.0), 6, 40, caps=False))
    return centre(put(r, rot=(0, 90, 0)), 0.7)


def bolt_nut():
    """The reward: a golden nut."""
    return centre([nut("nut", 0.2, 0.15, mat("gold_n", "#ffb21a", 0.75, 0.28, emit=0.05), 0.56, 2, 0, m2=mat("gold_d", "#b86e0c", 0.7, 0.35))], 0.4)


def launcher(hi=False):
    """Twin-tube roof launcher, muzzle +Y, standing on its plate."""
    s = 3 if hi else 1
    shell, edge, amber = mat("shell", "#4b5567", 0.45, 0.38, coat=0.4), mat("shell_e", "#8d9ab0", 0.5, 0.35), mat("amber", "#f0a21a", 0.0, 0.3, coat=1.0)
    red = mat("red", "#e0452f", 0.0, 0.3, coat=1.0)
    n = 40 if hi else 8
    r = []
    for x in (-0.112, 0.112):
        if hi:
            p = [(0.05, -0.40, 2), (0.075, -0.40, 2), (0.084, -0.33, 0), (0.092, -0.33, 0), (0.096, -0.32, 0), (0.096, -0.12, 1), (0.099, -0.118, 1), (0.099, -0.05, 1), (0.096, -0.048, 0), (0.096, 0.28, 0), (0.108, 0.29, 0), (0.111, 0.30, 0), (0.111, 0.385, 0), (0.107, 0.395, 0), (0.088, 0.395, 2), (0.083, 0.39, 2), (0.083, 0.20, 2)]
            q = [lathe("tube", p, [shell, amber, dark()], n, 40, caps=False, turn=0)]
            nose = [(0.0, 0.42), (0.024, 0.405), (0.048, 0.365), (0.066, 0.305), (0.072, 0.24), (0.072, 0.2)]
            nose = [(max(0.0, a[0]), a[1]) for a in spline([(a, b, 0) for a, b in nose], 5)]
            nose[0] = (0.0, nose[0][1])
            q.append(lathe("nose", nose, red, 32, 60, caps=False))
        else:
            q = [lathe("tube", [(0.07, -0.40, 0), (0.096, -0.33, 0), (0.096, 0.28, 1), (0.112, 0.30, 1), (0.112, 0.40, 1), (0.082, 0.40, 2), (0.080, 0.30, 2)], [shell, amber, dark()], n, 46, turn=TAU / 16),
                 lathe("nose", [(0.072, 0.30), (0.05, 0.375), (0.0, 0.43)], red, 6, 60, caps=False)]
        r += put(q, at=(x, 0, 0.27), rot=(-90, 0, 0))
    r.append(brick("yoke", (0.42, 0.16, 0.115), (0, -0.02, 0.25), dark(), 0.022, s, edge if hi else None))
    r.append(brick("neck", (0.17, 0.17, 0.14), (0, -0.02, 0.12), shell, 0.03 if hi else 0, s))
    r.append(brick("plate", (0.38, 0.42, 0.055), (0, -0.02, 0.0275), dark(), 0.02, s, edge if hi else None))
    r.append(brick("sight", (0.075, 0.17, 0.075), (0, -0.02, 0.385), amber, 0.018, s))
    if hi:
        for x in (-0.15, 0.15):
            for y in (-0.18, 0.14):
                r += put(bolt("b", 0.026, 0.01, steel(), True), at=(x, y, 0.048))
        r.append(rod("lens", 0.024, (0, 0.066, 0.387), (0, 0.075, 0.387), mat("lens", "#59e0ff", 0.0, 0.2, emit=0.5), 24))
    return stand(r, 0.8)


ALL = {"rocket_fly": rocket_fly, "mine_live": mine_live, "bird": bird, "sting": sting, "hook": hook, "spike": spike, "ice": ice,
       "debris_a": debris_a, "debris_b": debris_b, "debris_c": debris_c, "tire": tire, "bolt_nut": bolt_nut, "launcher": launcher}
