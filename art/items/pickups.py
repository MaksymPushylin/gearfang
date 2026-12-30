"""The eight weapon pickups floating above the road (assets/items/pickups.glb).

Colours follow scripts/data/gear.gd. Every builder returns a list of objects centred on
the origin, 1.1 m in the largest dimension. hi=True: the same object for its icon.
"""
from kit import *

SIZE = 1.1


def cream(): return mat("cream", "#f4f2ea", 0.0, 0.35, coat=0.6)
def steel(): return mat("steel", "#c4ccd8", 0.75, 0.32)
def dark(): return mat("dark", "#2b313d", 0.35, 0.45)
def flame(): return mat("flame", "#ff8a1c", 0.0, 0.5, emit=0.6)


def rocket(hi=False):
    """Fat red rocket, nose up and leaning."""
    n = 48 if hi else 14
    red, deep = mat("red", "#e0452f", 0.0, 0.3, coat=1.0), mat("red_d", "#a92818", 0.0, 0.35, coat=0.8)
    prof = [(0.125, -0.37), (0.185, -0.22), (0.215, -0.04), (0.215, 0.12), (0.196, 0.28), (0.15, 0.42), (0.08, 0.53), (0.0, 0.585)]
    if hi:
        prof = [(max(0.0, p[0]), p[1]) for p in spline([(r, z, 0) for r, z in prof], 8)]
        prof[-1] = (0.0, prof[-1][1])
    band = (0.02, 0.125)
    # The cream band is a colour of the hull itself: no extra triangles.
    if not hi:
        prof = [(0.125, -0.37, 0), (0.185, -0.22, 0), (0.217, -0.02, 1), (0.216, 0.12, 0), (0.196, 0.28, 0), (0.15, 0.42, 0), (0.08, 0.53, 0), (0.0, 0.585, 0)]
    r = [lathe("hull", prof, [red, cream()], n, 50)]
    if hi:
        r.append(lathe("band", [(0.212, band[0]), (0.225, band[0] + 0.008), (0.226, band[1] - 0.008), (0.212, band[1])], cream(), n, 40, caps=False))
        r.append(lathe("seam", [(0.19, 0.285), (0.202, 0.29), (0.199, 0.305), (0.186, 0.31)], deep, n, 40, caps=False))
        for i in range(8):
            r.append(put(rod("rivet", 0.012, (0.224, 0, 0.072), (0.232, 0, 0.072), steel(), 10, bevel=0.004), rot=(0, 0, 45 * i)))
    r.append(lathe("nozzle", [(0.11, -0.35, 0), (0.145, -0.455, 0), (0.115, -0.455, 1), (0.05, -0.40, 1)], [dark(), flame()], 32 if hi else 10, 40, caps=False))
    fl = [(0.0, -0.70), (0.045, -0.60), (0.085, -0.50), (0.10, -0.43)]
    if hi:
        fl = [(max(0, p[0]), p[1]) for p in spline([(a, b, 0) for a, b in fl], 5)]
    r.append(lathe("flame", fl if hi else [fl[0], fl[2]], flame(), 24 if hi else 8, 60, caps=False))
    fin = [(0.13, -0.385), (0.29, -0.53), (0.41, -0.51), (0.41, -0.30), (0.20, 0.02)]
    if hi:
        fin = fillet(fin, [0, 0.03, 0.04, 0.05, 0], 5)
    for i in range(4):
        r.append(put(slab("fin", fin, 0.055, cream(), bevel=0.016, seg=3 if hi else 1), rot=(0, 0, 45 + 90 * i)))
    return centre(put(r, rot=(0, 30, 0)), SIZE)


def mine(hi=False):
    """Round horned mine with a red lamp."""
    n = 48 if hi else 14
    body, belt, lamp = mat("mine", "#3f4552", 0.35, 0.42), mat("mine_g", "#ff3018", 0.0, 0.4, emit=0.3), mat("lamp", "#ff2414", 0.0, 0.25, emit=0.6)
    rows = 24 if hi else 6
    prof = []
    for i in range(rows + 1):
        a = -math.pi / 2 + math.pi * i / rows
        prof.append((0.345 * math.cos(a) if 0 < i < rows else 0.0, 0.345 * math.sin(a)))
    r = [lathe("ball", prof, body, n, 80)]
    b = 0.030
    if hi:
        r.append(lathe("belt", [(0.33, -b - 0.012, 0), (0.362, -b - 0.008, 0), (0.366, -b, 1), (0.352, -b * 0.7, 1), (0.352, b * 0.7, 1), (0.366, b, 0), (0.362, b + 0.008, 0), (0.33, b + 0.012, 0)], [steel(), belt], n, 40, caps=False))
    else:
        r.append(lathe("belt", [(0.335, -b - 0.012), (0.36, -b), (0.36, b), (0.335, b + 0.012)], belt, n, 40, caps=False))
    dirs = [(0, 0, -1)]
    for i in range(5):
        for z, t in ((1, 0), (-1, 36)):
            a, e = math.radians(72 * i + t + 18), math.atan(0.5)
            dirs.append((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), z * math.sin(e)))
    horn = [(0.115, 0.29, 0), (0.10, 0.355, 0), (0.07, 0.362, 1), (0.0, 0.56, 1)]
    if hi:
        horn = [(0.12, 0.29, 0), (0.118, 0.335, 0), (0.11, 0.352, 0), (0.09, 0.36, 0), (0.072, 0.362, 1), (0.066, 0.378, 1), (0.018, 0.535, 1), (0.011, 0.55, 1), (0.0, 0.555, 1)]
    for d in dirs:
        r.append(aim(lathe("horn", horn, [body, steel()], 24 if hi else 6, 50, caps=False), (0, 0, 0), d))
    dome = [(0.135, 0.30, 0), (0.128, 0.365, 0), (0.092, 0.372, 1), (0.078, 0.425, 1), (0.0, 0.465, 1)]
    if hi:
        dome = [(0.14, 0.29, 0), (0.138, 0.35, 0), (0.128, 0.366, 0), (0.102, 0.37, 0), (0.098, 0.362, 0), (0.095, 0.37, 1)] + \
               [(0.095 * math.cos(a), 0.375 + 0.095 * math.sin(a), 1) for a in [math.pi / 2 * i / 10 for i in range(10)]] + [(0.0, 0.47, 1)]
    r.append(lathe("lamp", dome, [steel(), lamp], 32 if hi else 10, 50, caps=False))
    return centre(r, SIZE)


def repair(hi=False):
    """A big green spanner through a steel nut."""
    k, s = (12, 3) if hi else (4, 1)
    green, lite, glow = mat("green", "#36a862", 0.0, 0.3, coat=1.0), mat("green_e", "#7fe3a6", 0.0, 0.3, coat=1.0), mat("green_g", "#5dffa0", 0.0, 0.5, emit=0.5)
    c, R, j = 0.42, 0.255, 0.105
    # Open jaw at the top: the gap is wide so that it stays open at 40 pixels.
    head = [(R * math.cos(math.radians(a)), c + R * math.sin(math.radians(a))) for a in [-66 + 130 * i / k for i in range(k + 1)]]
    side = [(0.096, -0.30), (0.096, 0.12)] + head + [(j, c + 0.17), (j, c - 0.01)]
    out = side + [(0.0, c - 0.085)] + [(-x, z) for x, z in reversed(side)]
    if hi:
        out = fillet(out, 0.018, 3)
    r = [slab("spanner", out, 0.20, green, bevel=0.03, seg=s, edge=lite)]
    ring = [(0.20, -0.07), (0.20, 0.07), (0.17, 0.10), (0.115, 0.10), (0.092, 0.075), (0.092, -0.075), (0.115, -0.10), (0.17, -0.10)]
    if hi:
        ring = fillet([(0.20, -0.10), (0.20, 0.10), (0.092, 0.10), (0.092, -0.10)], 0.028, 5)
    r.append(put(lathe("eye", ring, green, 48 if hi else 12, 50, loop=True), at=(0, 0, -0.42), rot=(90, 0, 0)))
    r.append(put(nut("nut", 0.31, 0.16, cream(), 0.62, 10 if hi else 2, 5 if hi else 0, smooth=40), rot=(90, 8, 0)))
    for y in (-1, 1):
        r.append(brick("inlay", (0.06, 0.02, 0.30), (0, y * 0.099, -0.05), glow, 0.012 if hi else 0, 3))
    return centre(put(r, rot=(0, 40, 0)), SIZE)


def shield(hi=False):
    """Thick heater shield with a bright rim, the same from both sides."""
    blue, rim = mat("blue", "#2f7fe0", 0.0, 0.28, coat=1.0), mat("rim", "#a9d4ff", 0.2, 0.3, emit=0.10)
    half = [(0.0, 0.47), (0.24, 0.45), (0.45, 0.50), (0.475, 0.20), (0.43, -0.06), (0.33, -0.28), (0.18, -0.46), (0.0, -0.58)]
    if hi:
        a = spline([(x, z, 0) for x, z in half[:3]], 8)
        b = spline([(x, z, 0) for x, z in half[2:]], 8)
        half = [(p[0], p[1]) for p in a[:-1] + b]
    out = half + [(-x, z) for x, z in reversed(half[1:-1])]
    n = len(out)
    lay = [(1.0, 0.055, 0), (0.955, 0.10, 0), (0.83, 0.10, 0), (0.80, 0.055, 1), (0.45, 0.125, 1), (0.0, 0.15, 1)]
    if hi:
        lay = [(1.0, 0.05, 0), (0.995, 0.08, 0), (0.975, 0.10, 0), (0.95, 0.106, 0), (0.85, 0.106, 0), (0.828, 0.10, 0), (0.815, 0.085, 0), (0.81, 0.06, 1)] + \
              [(0.81 * (1 - t), 0.06 + 0.10 * math.sin(math.pi / 2 * t), 1) for t in [i / 8 for i in range(1, 8)]] + [(0.0, 0.16, 1)]
    v, f, ids, rows = [], [], [], []
    for sy in (-1, 1):
        rr = []
        for s, y, i in lay:
            if s == 0:
                rr.append([len(v)]); v.append((0, sy * y, -0.02))
            else:
                rr.append(list(range(len(v), len(v) + n)))
                # the rim keeps its width: inner outlines shrink towards the middle
                v += [(x * s, sy * y, -0.02 + (z + 0.02) * s) for x, z in out]
        rows.append(rr)
        for (a, b), (_, _, i) in zip(zip(rr, rr[1:]), lay):
            for q in range(n):
                w = (q + 1) % n
                f.append((a[q], a[w], b[0]) if len(b) == 1 else (a[q], a[w], b[w], b[q])); ids.append(i)
    for q in range(n):
        w = (q + 1) % n
        f.append((rows[0][0][q], rows[0][0][w], rows[1][0][w], rows[1][0][q])); ids.append(0)
    r = [skin("shield", v, f, ids, [rim, blue], 38)]
    # A raised chevron: reads as "protection" from both sides.
    ch = [(0.0, -0.27), (0.23, 0.0), (0.23, 0.19), (0.0, -0.06), (-0.23, 0.19), (-0.23, 0.0)]
    if hi:
        ch = fillet(ch, 0.012, 3)
    r.append(slab("chevron", ch, 0.36, cream(), bevel=0.022, seg=3 if hi else 1, at=(0, 0, 0.04)))
    return centre(r, SIZE)


def nitro(hi=False):
    """Twin teal bottles under one valve."""
    n = 40 if hi else 12
    teal, glow = mat("teal", "#18b5b0", 0.0, 0.25, coat=1.0), mat("teal_g", "#4dfff0", 0.0, 0.5, emit=0.35)
    prof = [(0.10, -0.50, 0), (0.17, -0.47, 0), (0.198, -0.40, 0), (0.198, -0.10, 2), (0.198, 0.0, 0), (0.198, 0.13, 0), (0.17, 0.25, 0), (0.085, 0.33, 1), (0.07, 0.40, 1)]
    r = []
    for x in (-0.205, 0.205):
        if hi:
            p = [(q[0], q[1]) for q in spline([(0.0, -0.515, 0), (0.10, -0.51, 0), (0.175, -0.475, 0), (0.198, -0.40, 0), (0.199, -0.2, 0), (0.198, 0.10, 0), (0.18, 0.225, 0), (0.12, 0.305, 0), (0.078, 0.33, 0)], 6)]
            p[0] = (0.0, p[0][1])
            b = [lathe("bottle", p, teal, n, 60, caps=False),
                 lathe("neck", [(0.082, 0.31), (0.092, 0.335), (0.092, 0.36), (0.075, 0.37), (0.07, 0.42)], steel(), n, 40),
                 lathe("belt", [(0.195, -0.115), (0.207, -0.108), (0.207, 0.008), (0.195, 0.015)], glow, n, 40, caps=False)]
        else:
            b = [lathe("bottle", prof, [teal, steel(), glow], n, 50)]
        r += put(b, at=(x, 0, 0))
    r.append(brick("bridge", (0.60, 0.15, 0.11), (0, 0, 0.43), steel(), 0.03, 4 if hi else 1))
    r.append(rod("stem", 0.035, (0, 0, 0.45), (0, 0, 0.56), dark(), 16 if hi else 6))
    red = mat("knob", "#e0452f", 0.0, 0.35, coat=0.8)
    if hi:
        r.append(put(torus("wheel", 0.105, 0.026, red, 40, 14), at=(0, 0, 0.56)))
        for i in range(3):
            r.append(put(rod("spoke", 0.016, (-0.1, 0, 0), (0.1, 0, 0), red, 10), at=(0, 0, 0.56), rot=(0, 0, 60 * i)))
        r.append(put(torus("nip", 0.03, 0.02, steel(), 24, 10), at=(0, 0, 0.565)))
    else:
        r.append(lathe("wheel", [(0.08, 0.525), (0.13, 0.545), (0.13, 0.575), (0.08, 0.60)], red, 8, 50))
    for z in (-0.30, 0.10):
        o = fillet(rect(0.86, 0.45), 0.215, 8 if hi else 3)
        s = slab("strap", o, 0.05, dark(), "XY", at=(0, 0, z), bevel=0.012 if hi else 0, seg=2)
        r.append(s)
    return centre(put(r, rot=(0, 14, 0)), SIZE)


def emp(hi=False):
    """A coil ring around a glowing violet core, sparks jump between them."""
    violet, clamp, core = mat("violet", "#8a4be0", 0.0, 0.28, coat=1.0), mat("violet_d", "#3b2a63", 0.4, 0.4), mat("core", "#8f35ff", 0.0, 0.4, emit=0.5)
    spark = mat("spark", "#d9a8ff", 0.0, 0.4, emit=0.8)
    n = 56 if hi else 16
    r = [torus("ring", 0.44, 0.088, violet, n, 18 if hi else 6)]
    for i in range(4):
        if hi:
            c = [lathe("clamp", fillet([(0.10, -0.075), (0.132, -0.075), (0.132, 0.075), (0.10, 0.075)], 0.014, 3), clamp, 40, 40, loop=True)]
            for z in (-0.095, 0.095):
                c.append(put(torus("wire", 0.104, 0.014, steel(), 32, 10), at=(0, 0, z)))
        else:
            c = [lathe("clamp", [(0.112, -0.095), (0.135, -0.055), (0.135, 0.055), (0.112, 0.095)], clamp, 7, 50, caps=False)]
        r += flat(put(put(c, at=(0.44, 0, 0), rot=(90, 0, 0)), rot=(0, 0, 45 + 90 * i)))
        z = [(0.21, 0, 0), (0.275, 0.05, 0.02), (0.29, -0.035, -0.02), (0.38, 0.01, 0)]
        w = [0.030, 0.024, 0.024, 0.012]
        r.append(put(pipe("spark", z, w, spark, 8 if hi else 4, smooth=20), rot=(0, 0, 90 * i + 8)))
    r.append(ball("core", 0.225, m=core, n=40 if hi else 12))
    # Two dark pole caps keep the core from being a plain ball.
    for q in (0, 180):
        cap = [(0.15, 0.172), (0.15, 0.20), (0.115, 0.235), (0.06, 0.235), (0.05, 0.225)] if not hi else fillet([(0.10, 0.17), (0.155, 0.165), (0.15, 0.21), (0.10, 0.25), (0.05, 0.25), (0.05, 0.2)], 0.012, 3)
        r.append(put(lathe("cap", cap if hi else [(0.155, 0.165), (0.12, 0.235), (0.05, 0.245), (0.0, 0.225)], clamp, 32 if hi else 8, 40, loop=hi, caps=False), rot=(q, 0, 0)))
    return centre(put(r, rot=(28, -14, 0)), SIZE)


def gun(hi=False):
    """Stubby twin-barrel minigun: amber body, brass cartridge belts."""
    n, s = (40, 3) if hi else (9, 1)
    amber, lite = mat("amber", "#f0a21a", 0.0, 0.3, coat=1.0), mat("amber_e", "#ffcf6b", 0.0, 0.3, coat=1.0)
    gm = mat("gunmetal", "#7a869b", 0.7, 0.36)
    r = [brick("body", (0.40, 0.46, 0.30), (0, -0.28, 0.02), amber, 0.05, s, lite)]
    for x in (-0.105, 0.105):
        if hi:
            p = [(0.078, -0.08), (0.078, 0.06)]
            for i in range(4):
                y = 0.08 + 0.065 * i
                p += [(0.078, y), (0.096, y + 0.008), (0.096, y + 0.036), (0.078, y + 0.044)]
            p += [(0.078, 0.40), (0.104, 0.41), (0.108, 0.42), (0.108, 0.545), (0.102, 0.555), (0.066, 0.555), (0.06, 0.55), (0.06, 0.42)]
            q = [lathe("barrel", p, gm, n, 40, caps=False), lathe("hot", [(0.0, 0.47), (0.0602, 0.47)], flame(), n, 30, caps=False)]
        else:
            q = [lathe("barrel", [(0.078, -0.06, 0), (0.078, 0.40, 0), (0.112, 0.40, 0), (0.112, 0.555, 0), (0.066, 0.555, 1), (0.0, 0.50, 1)], [gm, flame()], n, 40, caps=False)]
        r += put(q, at=(x, 0, 0.06), rot=(-90, 0, 0))
    r.append(brick("clamp", (0.42, 0.09, 0.22), (0, 0.20, 0.06), amber, 0.035, s, lite))
    r.append(brick("magazine", (0.26, 0.30, 0.26), (0, -0.27, -0.24), dark(), 0.035, s))
    # belts of brass cartridges on both sides: from the magazine up into the body
    brass_, tip = mat("brass_p", "#ffc23a", 0.6, 0.3), mat("tip", "#e0452f", 0.2, 0.35)
    way = [(0.165, -0.300), (0.245, -0.262), (0.290, -0.185), (0.295, -0.100), (0.255, -0.030)]
    if hi:
        way = spline(way, 2)[:-1] + [way[-1]]
    for x, z in way:
        k = 0.030 if hi else 0.037
        c = [(k, -0.135, 0), (k, 0.045, 0), (k * 0.72, 0.065, 1), (0.0, 0.150, 1)]
        if hi:
            c = [(0.0, -0.135, 0), (k * 0.9, -0.135, 0), (k, -0.128, 0), (k, -0.112, 0), (k * 0.86, -0.106, 0), (k * 0.94, -0.095, 0), (k * 0.94, 0.040, 0), (k * 0.72, 0.062, 1), (k * 0.62, 0.105, 1), (k * 0.30, 0.138, 1), (0.0, 0.150, 1)]
        for q in (-1, 1):
            r.append(put(lathe("round", c, [brass_, tip], 20 if hi else 5, 50, caps=not hi), at=(q * x, -0.27, z), rot=(-90, 0, 0)))
    r.append(brick("rail", (0.12, 0.42, 0.07), (0, -0.25, 0.20), dark(), 0.02, s))
    r.append(brick("sight", (0.06, 0.07, 0.10), (0, -0.10, 0.26), dark(), 0.015 if hi else 0, s))
    for x in (-0.13, 0.13):
        r.append(rod("grip", 0.035, (x, -0.52, 0.10), (x, -0.52, -0.14), dark(), 20 if hi else 5))
    r.append(brick("bar", (0.34, 0.06, 0.05), (0, -0.52, 0.11), gm, 0.015 if hi else 0, s))
    return centre(put(r, rot=(16, 0, 0)), SIZE)


def oil(hi=False):
    """A tipped barrel with a thick black drip."""
    n = 48 if hi else 14
    brown, lite, black, warn = mat("oilcan", "#6e5729", 0.1, 0.4, coat=0.5), mat("oil_rim", "#c9a55a", 0.5, 0.35), mat("oil", "#0d0b12", 0.0, 0.06, coat=1.0), mat("oil_g", "#ffb020", 0.0, 0.5, emit=0.2)
    if hi:
        p = [(0.0, -0.375, 0), (0.235, -0.375, 1), (0.24, -0.395, 1), (0.262, -0.40, 1), (0.275, -0.39, 1), (0.275, -0.37, 1), (0.262, -0.355, 0)]
        for z in (-0.13, 0.13):
            p += [(0.262, z - 0.035, 0), (0.268, z - 0.028, 0), (0.284, z, 0), (0.268, z + 0.028, 0), (0.262, z + 0.035, 0)]
        p += [(0.262, 0.355, 1), (0.275, 0.37, 1), (0.275, 0.39, 1), (0.262, 0.40, 1), (0.24, 0.395, 1), (0.235, 0.365, 0), (0.0, 0.365, 0)]
    else:
        p = [(0.235, -0.39, 1), (0.278, -0.39, 1), (0.278, -0.345, 0), (0.262, -0.32, 0), (0.262, -0.02, 2), (0.262, 0.10, 0), (0.262, 0.32, 1), (0.278, 0.345, 1), (0.278, 0.39, 1), (0.235, 0.39, 1), (0.23, 0.36, 0), (0.0, 0.36, 0)]
    r = [lathe("barrel", p, [brown, lite, warn], n, 42, caps=not hi)]
    if hi:
        r.append(lathe("stripe", [(0.262, -0.075), (0.2645, -0.075), (0.2645, 0.075), (0.262, 0.075)], warn, n, 30, caps=False))
        r.append(put(rod("bung", 0.05, (0, 0, 0.36), (0, 0, 0.385), lite, 6, bevel=0.008), at=(-0.12, 0.05, 0)))
    # mouth of the barrel looks right and down; the oil runs out of it
    r = flat(put(r, at=(-0.10, 0, 0.16), rot=(0, 112, 0)))
    k = 10 if hi else 6
    path = [(0.12, 0, 0.09), (0.27, 0, 0.055), (0.365, 0, -0.03), (0.395, 0, -0.15), (0.395, 0, -0.24)]
    rad = [0.15, 0.135, 0.11, 0.08, 0.035]
    if hi:
        path = spline(path, 6)
        rr = spline([(a, 0, 0) for a in rad], 6)
        rad = [a[0] for a in rr]
    r.append(pipe("pour", path, rad, black, 24 if hi else k, up=(0, 1, 0), smooth=70))
    d = [(0.0, 0.0), (0.05, 0.06), (0.105, 0.145), (0.12, 0.215), (0.092, 0.285), (0.04, 0.325), (0.0, 0.335)]
    d = [(a, -b) for a, b in d]
    if hi:
        d = [(max(0.0, q[0]), q[1]) for q in spline([(a, b, 0) for a, b in d], 6)]
        d[0], d[-1] = (0.0, d[0][1]), (0.0, d[-1][1])
    r.append(put(lathe("drop", d, black, 32 if hi else 8, 70), at=(0.395, 0, -0.235)))
    return centre(r, SIZE)


ALL = {"rocket": rocket, "mine": mine, "repair": repair, "shield": shield, "nitro": nitro, "emp": emp, "gun": gun, "oil": oil}
