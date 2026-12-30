"""Icons: boosters for one race, car parts, donor bodies."""
from paint import *
from goods import inset, sm, big_nut
from boxes import gear_badge, latch
import pickups
import fx


# ------------------------------------------------------------------- wheels --
def wheel(R=1.0, W=0.62, rim_m=None, rim_e=None, stripe=None, spokes=5, slick=False, hub=None, tread=26):
    """A detailed wheel: axle along Y, the bright side looks at -Y."""
    rb, rd = rubber(), rubber("rubber_d", "#14171d")
    w = W / 2
    ri = R * 0.66
    p = [(ri, -w * 0.80), (ri + 0.02, -w * 0.96), (R * 0.80, -w * 1.06), (R * 0.90, -w * 1.02), (R * 0.965, -w * 0.86), (R, -w * 0.62)]
    p = sm(p, 5)
    prof = p + [(R * 1.003, 0.0)] + [(r, -z) for r, z in reversed(p)]
    r = [lathe("tyre", prof, rb, 96, 50, loop=True)]
    if not slick:                                      # shoulder blocks and two grooves
        for i in range(tread):
            a = 360.0 * i / tread
            for s in (-1, 1):
                b = brick("block", (0.135 * R, W * 0.34, 0.07), (0, s * W * 0.275, R * 0.995), rb, 0.018, 2, rot=(0, 0, s * 14))
                r.append(put(b, rot=(0, 0, 0)))
                b.matrix_basis = Matrix.Rotation(math.radians(a + (s > 0) * 180.0 / tread), 4, "Y") @ b.matrix_basis
        r.append(put(lathe("groove", [(R * 0.90, -0.035), (R * 1.004, -0.035), (R * 1.004, 0.035), (R * 0.90, 0.035)], rd, 72, 40, loop=True), rot=(0, 0, 0)))
    r[0].matrix_basis = Matrix.Rotation(math.radians(90), 4, "X") @ r[0].matrix_basis
    if not slick:
        r[-1].matrix_basis = Matrix.Rotation(math.radians(90), 4, "X") @ r[-1].matrix_basis
    if stripe:
        q = lathe("stripe", fillet([(R * 0.735, w * 1.00), (R * 0.735, w * 1.085), (R * 0.855, w * 1.085), (R * 0.855, w * 1.00)], 0.012, 3), stripe, 96, 50, loop=True)
        r.append(put(q, rot=(90, 0, 0)))
    m, e = rim_m or alu(), rim_e or alu_e()
    lip = lathe("lip", sm([(ri * 0.90, w * 0.55), (ri * 0.93, w * 0.86), (ri * 0.985, w * 1.00), (ri * 1.03, w * 0.99), (ri * 1.03, w * 0.80)], 4), e, 96, 50, caps=False)
    dish = lathe("dish", [(ri * 0.97, w * 0.9), (ri * 0.90, w * 0.1), (0.0, w * 0.02)], ink(), 64, 40, caps=False)
    r += put([lip, dish], rot=(90, 0, 0))
    for i in range(spokes):
        k = [(-0.055 * R, 0.0), (0.055 * R, 0.0), (0.10 * R, ri * 0.93), (-0.10 * R, ri * 0.93)]
        s = slab("spoke", fillet(k, 0.012, 2), 0.13 * R, m, bevel=0.028 * R, seg=3, edge=e, at=(0, -w * 0.70, 0))
        s.matrix_basis = Matrix.Rotation(math.radians(360.0 * i / spokes + 90), 4, "Y") @ s.matrix_basis
        r.append(s)
    r.append(put(lathe("hub", fillet([(0.0, w * 0.55), (0.19 * R, w * 0.55), (0.17 * R, w * 0.96), (0.0, w * 0.96)], [0, 0, 0.03, 0], 4), m, 40, 40), rot=(90, 0, 0)))
    r.append(put(nut("centre", 0.105 * R, 0.10, hub or red(), 0, 10), at=(0, -w * 1.0, 0), rot=(90, 0, 0)))
    return r


# ----------------------------------------------------------------- boosters --
def nos():
    """One fat blue bottle with a big pressure gauge."""
    b = enamel("nos_b", "#1c5fd6", 0.26)
    prof = [(0.0, 0.0), (0.30, 0.0), (0.44, 0.05), (0.49, 0.17), (0.49, 0.5), (0.49, 1.05), (0.475, 1.25), (0.36, 1.44), (0.20, 1.53), (0.16, 1.58)]
    lathe("bottle", sm(prof, 6), b, 72, 60, caps=False)
    for z0, z1, m in ((0.30, 0.40, paper()), (1.02, 1.12, paper())):
        lathe("band", fillet([(0.47, z0), (0.502, z0), (0.502, z1), (0.47, z1)], 0.008, 2), m, 72, 40, loop=True)
    for i in range(3):                                 # speed chevrons
        q = [(0.0, 0.12), (0.22, -0.05), (0.22, -0.16), (0.0, 0.01), (-0.22, -0.16), (-0.22, -0.05)]
        slab("chev", fillet(q, 0.012, 2), 0.16, lamp("chev", "#7fd8ff", 0.95), bevel=0.012, seg=2, at=(0, -0.45, 0.54 + i * 0.155))
    put(objs("chev"), rot=(0, 0, 10))
    lathe("neck", fillet([(0.0, 1.54), (0.20, 1.54), (0.20, 1.68), (0.0, 1.68)], [0, 0.02, 0.02, 0], 3), brass(), 6, 30)
    brick("valve", (0.30, 0.30, 0.26), (0, 0, 1.80), brass(), 0.05, 4)
    rod("outlet", 0.09, (-0.10, 0, 1.80), (-0.34, 0, 1.80), brass(), 6, bevel=0.015, seg=2)
    pipe("hose", spline([(-0.32, 0, 1.80), (-0.50, 0, 1.80), (-0.64, 0, 1.68), (-0.68, 0, 1.46), (-0.66, 0, 1.20)], 8), 0.062, chrome(), 18)
    rod("stem", 0.05, (0, 0, 1.90), (0, 0, 2.02), chrome(), 20)
    put(slab("knob", gear(0.19, 10, 0.03), 0.10, red(), "XY", bevel=0.02, seg=3, edge=red_e()), at=(0, 0, 2.05))
    # the gauge looks at the viewer
    G = []
    G.append(lathe("g", fillet([(0.0, 0.0), (0.40, 0.0), (0.40, 0.17), (0.35, 0.17), (0.35, 0.13), (0.0, 0.13)], [0, 0.03, 0.03, 0.01, 0, 0], 4), chrome(), 64, 40))
    G.append(lathe("g", [(0.35, 0.135), (0.0, 0.135)], paper(), 64, 40, caps=False))
    for i in range(9):
        a = math.radians(210 - 30 * i)
        G.append(brick("g", (0.075 if i % 2 == 0 else 0.05, 0.026, 0.012), (0.285 * math.cos(a), 0.285 * math.sin(a), 0.142), ink() if i < 6 else red(), rot=(0, 0, math.degrees(a))))
    G.append(put(extrude("g", [(-0.035, -0.06), (0.035, -0.06), (0.0, 0.27)], 0.018, red(), "XY"), at=(0, 0, 0.155), rot=(0, 0, -48)))
    G.append(lathe("g", [(0.055, 0.14), (0.055, 0.17), (0.0, 0.18)], ink(), 24, 40, caps=False))
    put(G, at=(0.48, -0.20, 1.72), rot=(76, 0, 26))
    rod("arm", 0.055, (0.10, 0, 1.80), (0.46, -0.12, 1.74), brass(), 16)
    put(objs(), rot=(0, -8, 0))
    return {"glow": 0.4}


def hex_bolt(at, to, r=0.10, h=0.08, m=None, e=None):
    """A bolt head with a washer sitting on a surface."""
    m = m or alu()
    w = lathe("bw", fillet([(0.0, 0.0), (r * 1.35, 0.0), (r * 1.35, h * 0.35), (0.0, h * 0.35)], [0, 0, h * 0.15, 0], 2), m, 32, 40)
    n = nut("bh", r, h, e or alu_e(), 0, 8)
    n.location = (0, 0, h * 0.35 + h / 2)
    return aim([w, n], at, Vector(at) + Vector(to))


def plate():
    """A thick armour plate folded in the middle, bolts along the edges, a hazard strip."""
    st, se = metal("ap", "#a3b0c4", 0.32, body=0.25), metal("ap_e", "#e4ecf6", 0.24, body=0.2)
    stain(st, "#8593a9", 1.8, 0.45, 0.65, 0.45)
    hz = [enamel("hz_y", "#ffc21a", 0.36), enamel("hz_k", "#1c2028", 0.4)]
    H, L, t = 1.62, 1.12, 0.15
    side = []
    for s, ang in ((-1, 34), (1, -34)):
        o = [(0.0, 0.0), (L * 0.86, 0.0), (L, 0.16), (L, H - 0.42), (L * 0.70, H), (0.0, H)]
        o = fillet([(x * s, z) for x, z in o], [0.001, 0.05, 0.05, 0.05, 0.05, 0.001], 4)
        g = [slab("leaf", o, t, st, bevel=0.035, seg=4, edge=se)]
        for x, z in ((0.20, H - 0.20), (0.62, H - 0.20), (L - 0.17, H - 0.55), (L - 0.17, 0.62), (0.20, 0.62)):
            g.append(hex_bolt((x * s, -t / 2, z), (0, -1, 0), 0.085, 0.075))
        # hazard strip along the lower edge
        n, z0, z1 = 7, 0.10, 0.42
        w = (L * 0.92) / n
        for i in range(n):
            a = [(0.03 + w * i, z0), (0.03 + w * (i + 1), z0), (0.03 + w * (i + 1) + 0.10, z1), (0.03 + w * i + 0.10, z1)]
            a = [(min(x, L - 0.06) * s, z) for x, z in a]
            g.append(slab("hz", a, 0.03, hz[i % 2], at=(0, -t / 2, 0)))
        put(g, rot=(0, 0, -ang * s * s))
        side += g
    rod("fold", 0.115, (0, 0.025, 0.02), (0, 0.025, H - 0.02), se, 32, bevel=0.03, seg=3)
    return {"yaw": 12, "pitch": 20}


def ammo():
    """An open ammunition box with a rocket and a mine in it."""
    ol, ole, old_ = enamel("olive", "#6d8a35", 0.42, 0.5), enamel("olive_e", "#c3dd84", 0.4, 0.5), enamel("olive_d", "#42551f", 0.5, 0.4)
    W, D, H, t = 1.70, 1.10, 0.74, 0.08
    brick("floor", (W - t, D - t, t), (0, 0, t), ink())
    for y in (-1, 1):
        brick("wall", (W, t, H), (0, y * (D / 2 - t / 2), H / 2), ol, 0.03, 3, ole)
    for x in (-1, 1):
        brick("wall", (t, D - t, H), (x * (W / 2 - t / 2), 0, H / 2), ol, 0.03, 3, ole)
    for z in (0.13, H - 0.10):
        brick("rail", (W + 0.06, 0.07, 0.11), (0, -D / 2 - 0.01, z), old_, 0.025, 3, ol)
        brick("rail", (0.07, D + 0.06, 0.11), (W / 2 + 0.01, 0, z), old_, 0.025, 3, ol)
    for x in (-0.60, 0.60):
        brick("post", (0.11, 0.06, H), (x, -D / 2 - 0.015, H / 2), old_, 0.02, 3, ol)
        latch((x, -D / 2 - 0.05, H - 0.12), alu(), chrome(), 0.8)
    q = extrude("mark", fillet(zap(0.36, 0.42), 0.012, 2), 0.04, yellow(), "XZ")
    put(q, at=(0, -D / 2 - 0.015, 0.385))
    # lid leans back
    l = [brick("lid", (W, D, t), (0, -D / 2, 0), ol, 0.03, 3, ole), brick("lid", (W - 0.2, D - 0.2, t), (0, -D / 2, 0.03), old_, 0.02, 2)]
    put(l, at=(0, D / 2 + 0.02, H), rot=(-112, 0, 0))
    r = dress(pickups.rocket(True))
    put(r, rot=(0, -30, 0)); put(r, rot=(0, 20, 0), scale=1.22); put(r, at=(0.30, 0.02, 0.98))
    m = dress(pickups.mine(True))
    put(m, at=(-0.40, -0.02, 0.72), rot=(8, -10, 20), scale=0.86)
    return {"glow": 0.6, "pitch": 24, "yaw": 26, "rim": 1.2}


def grip():
    """A sticky slick with a glossy raspberry compound that melts onto the road."""
    pk = mat("goo", "#ff2f62", 0.0, 0.10, coat=1.0)
    P(pk).inputs["Subsurface Weight"].default_value = 0.25
    P(pk).inputs["Subsurface Radius"].default_value = (0.12, 0.03, 0.04)
    edge_light(pk, "#ff9ab4", 0.35, 2.5)
    w = wheel(1.0, 0.86, stripe=pk, slick=True, hub=red())
    # a ring of compound around the tread with drips
    n = 96
    rnd = random.Random(3)
    v, f = [], []
    W = 0.86
    for i in range(n):
        a = TAU * i / n
        wob = 0.05 * math.sin(a * 5 + 1) + 0.04 * math.sin(a * 11)
        for y, h in ((-0.20 - wob, 0.98), (-0.17 - wob, 1.035), (-0.08, 1.055), (0.08, 1.055), (0.17 + wob, 1.035), (0.20 + wob, 0.98)):
            v.append((h * math.sin(a), y, h * math.cos(a)))
    k = 6
    for i in range(n):
        for j in range(k):
            f.append((i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j))
    w.append(mesh("goo", v, f, pk, 60))
    put(w, rot=(0, 0, 34))
    put(w, at=(0, 0, 1.03))
    # the puddle
    o = [(1.0 + 0.16 * math.sin(3 * a + 0.6) + 0.10 * math.sin(5 * a), a) for a in [TAU * i / 72 for i in range(72)]]
    rings = []
    for s, z in ((1.0, 0.0), (1.0, 0.03), (0.96, 0.065), (0.86, 0.085), (0.5, 0.09)):
        rings.append([(0.10 + 0.80 * r * s * math.cos(a), -0.05 + 0.50 * r * s * math.sin(a), z) for r, a in o])
    loft("puddle", rings, pk, smooth=60)
    for x, y, h in ((-0.40, -0.22, 0.20), (0.32, -0.30, 0.26), (0.02, -0.36, 0.17)):
        lathe("string", sm([(0.0, 0.0), (0.12, 0.02), (0.05, h * 0.5), (0.07, h), (0.0, h + 0.05)], 5), pk, 20, 70, caps=False).location = (x, y, 0.04)
    return {"yaw": 24, "pitch": 18, "rim": 1.5}


def magnet():
    """A horseshoe magnet pulling golden nuts."""
    R = 0.62
    sec = fillet(rect(0.50, 0.42), 0.09, 5)
    arc = [(R * math.cos(math.radians(t)), 0, -R * math.sin(math.radians(t))) for t in range(0, 181, 6)]
    path = [(R, 0, 0.60), (R, 0, 0.30)] + arc + [(-R, 0, 0.30), (-R, 0, 0.60)]
    sweep("shoe", [(y, x) for x, y in sec], path, red(), 1.0, up=(0, 1, 0), smooth=40)
    sweep("line", [(x * 0.56, z) for x, z in [(-0.5, -0.02), (0.5, -0.02), (0.5, 0.02), (-0.5, 0.02)]], [(p[0], -0.245, p[2]) for p in path[1:-1]], red_e(), 0.16, up=(0, 1, 0), smooth=40)
    for x in (-R, R):
        slab("tip", fillet(rect(0.44, 0.50), 0.08, 5), 0.42, alu(), "XY", bevel=0.045, seg=4, edge=alu_e(), at=(x, 0, 0.80))
        slab("collar", fillet(rect(0.47, 0.53), 0.09, 5), 0.06, ink(), "XY", bevel=0.01, seg=2, at=(x, 0, 0.60))
    # field: glowing arcs over the poles
    gl = lamp("field", "#5fd2ff", 1.6)
    for k, (h, r_) in enumerate(((0.30, 0.030), (0.52, 0.024))):
        q = [((R - 0.10 + 0.12 * k) * math.cos(math.radians(t)), 0.02, 1.10 + h * math.sin(math.radians(t))) for t in range(14, 167, 8)]
        pipe("arc", q, lambda t: r_ * (0.25 + math.sin(math.pi * t)), gl, 10)
    put(big_nut(0.27, 0.18), at=(0.02, -0.04, 1.17), rot=(72, 12, 0))
    put(big_nut(0.21, 0.14), at=(-0.62, -0.10, 1.22), rot=(52, -24, 0))
    put(big_nut(0.21, 0.14), at=(0.66, -0.08, 1.20), rot=(48, 30, 0))
    put(objs(), rot=(0, 24, 0))
    return {"yaw": 22, "pitch": 18, "glow": 0.8}


def toy_car(m, e, s=1.0):
    """A tiny rounded car for the insurance icon; nose towards -X."""
    g = enamel("toy_g", "#9fd8ff", 0.12)
    body = fillet([(-0.62, 0.12), (0.62, 0.12), (0.64, 0.36), (0.40, 0.42), (-0.30, 0.42), (-0.62, 0.34)], [0.05, 0.05, 0.08, 0.06, 0.06, 0.10], 6)
    r = [slab("toy", body, 0.62, m, bevel=0.07, seg=5, edge=e)]
    cab = fillet([(-0.30, 0.38), (0.46, 0.38), (0.32, 0.68), (-0.12, 0.68)], [0.0, 0.0, 0.10, 0.10], 6)
    r.append(slab("toy", cab, 0.52, m, bevel=0.06, seg=5, edge=e))
    r.append(slab("toy", inset(cab, 0.055), 0.545, g, bevel=0.01, seg=2))
    r.append(brick("toy", (0.05, 0.56, 0.24), (0.10, 0, 0.52), m, 0.01, 2))
    r.append(put(brick("toy", (0.03, 0.40, 0.21), (0, 0, 0), g, 0.01, 2), at=(-0.232, 0, 0.53), rot=(0, 31, 0)))
    for x in (-0.36, 0.38):
        for y in (-0.30, 0.30):
            r.append(rod("toy", 0.155, (x, y - 0.07, 0.155), (x, y + 0.07, 0.155), rubber(), 32, bevel=0.035, seg=3))
            r.append(rod("toy", 0.075, (x, y - 0.085, 0.155), (x, y + 0.085, 0.155), alu_e(), 24, bevel=0.015, seg=2))
    for y in (-0.19, 0.19):
        r.append(ball("toy", 0.062, (-0.615, y, 0.27), lamp("toy_l", "#fff0b0", 1.0, False), n=20))
    return put(r, scale=s)


def insure():
    """An umbrella that shelters a toy car."""
    a, b = enamel("um_b", "#1f6fe0", 0.34, 0.8), paper()
    n, R, H = 8, 1.06, 0.62
    v, f, ids = [], [], []
    per, rows = 8, 12
    N = n * per
    for j in range(rows + 1):
        t = j / rows
        for i in range(N):
            u = (i % per) / per
            sag = 0.10 * t ** 2 * math.sin(math.pi * u)      # cloth hangs between the ribs
            ang = TAU * i / N + math.radians(11)
            rr = R * math.sin(t * math.pi / 2) * (1 - 0.075 * t * math.sin(math.pi * u))
            v.append((rr * math.cos(ang), rr * math.sin(ang), H * math.cos(t * math.pi / 2) ** 0.9 + sag * 0.9))
    for j in range(rows):
        for i in range(N):
            f.append((j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i)); ids.append((i // per) % 2)
    can = skin("canopy", v, f, ids, [a, b], 50)
    s = can.modifiers.new("solid", "SOLIDIFY"); s.thickness = 0.035
    before = [can]
    for i in range(n):                                  # ribs show as seams with round tips
        ang = TAU * i / n + math.radians(11)
        q = [(R * 1.005 * math.sin(t * math.pi / 2) * math.cos(ang), R * 1.005 * math.sin(t * math.pi / 2) * math.sin(ang), H * math.cos(t * math.pi / 2) ** 0.9 + 0.012) for t in [k / 10 for k in range(11)]]
        before.append(pipe("rib", q, 0.017, chrome(), 8))
        before.append(ball("tip", 0.045, q[-1], yellow(), n=16))
    before.append(lathe("top", sm([(0.0, H + 0.24), (0.035, H + 0.20), (0.05, H + 0.06), (0.10, H - 0.01)], 5), yellow(), 28, 60, caps=False))
    before.append(rod("stick", 0.036, (0, 0, -1.28), (0, 0, H), chrome(), 20))
    before.append(pipe("hook", spline([(0, 0, -1.02), (0, 0, -1.30), (0.05, 0, -1.44), (0.17, 0, -1.48), (0.27, 0, -1.40), (0.28, 0, -1.28)], 7), 0.068, red(), 18))
    put(before, at=(0.10, 0.18, 1.42), rot=(6, -11, 0))
    c = toy_car(red(), red_e(), 0.98)
    put(c, at=(-0.12, -0.30, -0.04), rot=(0, 0, 16))
    return {"yaw": 24, "pitch": 15}


# --------------------------------------------------------------- car parts --
def belt(points, m, w=0.16):
    """A drive belt around pulleys [(x, z, r), ...] given in order (outer side)."""
    out = []
    n = len(points)
    for i in range(n):
        (x0, z0, r0), (x1, z1, r1), (x2, z2, r2) = points[i - 1], points[i], points[(i + 1) % n]
        a0, a1 = math.atan2(z1 - z0, x1 - x0) - math.pi / 2, math.atan2(z2 - z1, x2 - x1) - math.pi / 2
        d = (a1 - a0) % TAU
        for k in range(9):
            a = a0 + d * k / 8
            out.append((x1 + r1 * math.cos(a), 0, z1 + r1 * math.sin(a)))
    return sweep("belt", rect(w, 0.035), out, m, 1.0, up=(0, 0, 1), cyclic=True, smooth=40)


def engine():
    """V8 with blue valve covers, four throats on top, pulleys in front."""
    b, be = enamel("cover", "#1f66d6", 0.28), enamel("cover_e", "#93c2ff")
    cast, caste = metal("cast", "#8f99a9", 0.42, body=0.35), metal("cast_e", "#d5dde8", 0.3, body=0.3)
    L = 1.36
    blk = [(-0.40, 0.18), (0.40, 0.18), (0.50, 0.50), (0.74, 0.76), (0.46, 1.08), (0.18, 0.86), (-0.18, 0.86), (-0.46, 1.08), (-0.74, 0.76), (-0.50, 0.50)]
    slab("block", blk, L, cast, bevel=0.035, seg=3, edge=caste, at=(0, 0, 0))
    slab("pan", fillet([(-0.36, -0.04), (0.36, -0.04), (0.42, 0.20), (-0.42, 0.20)], 0.05, 4), L * 0.92, ink(), bevel=0.03, seg=3, edge=ink_e())
    for s in (-1, 1):
        g = [brick("cover", (0.44, L * 1.02, 0.25), (0, 0, 0.12), b, 0.085, 5, be), brick("gask", (0.50, L * 1.05, 0.06), (0, 0, -0.03), caste, 0.015, 2)]
        for i in range(5):
            g.append(brick("fin", (0.30, 0.055, 0.05), (0, -0.48 + 0.24 * i, 0.255), b, 0.018, 3, be))
        for y in (-0.60, 0.60):
            g.append(rivet(0.045, chrome(), (0.0, y, 0.245), (0, 0, 1)))
        put(g, at=(s * 0.655, 0, 0.965), rot=(0, s * 41, 0))
        # exhaust pipes run down each side
        for i in range(4):
            y = -0.50 + 0.333 * i
            pipe("exh", spline([(s * 0.68, y, 0.66), (s * 0.90, y, 0.62), (s * 0.99, y + 0.03, 0.44), (s * 0.95, y + 0.08, 0.22), (s * 0.86, y + 0.12, 0.10)], 6), 0.078, copper(), 16)
        rod("coll", 0.105, (s * 0.86, -0.50, 0.10), (s * 0.86, 0.72, 0.10), copper(), 28, bevel=0.03, seg=3)
    brick("valley", (0.36, L * 0.94, 0.20), (0, 0, 0.93), cast, 0.04, 3, caste)
    for i in range(4):                                  # intake throats
        for s in (-1, 1):
            p = [(0.070, 0.0), (0.070, 0.20), (0.085, 0.28), (0.125, 0.335), (0.135, 0.33), (0.128, 0.345), (0.10, 0.325), (0.055, 0.22), (0.055, 0.05), (0.0, 0.05)]
            put(lathe("horn", p, chrome(), 36, 50, caps=False), at=(s * 0.115, -0.48 + 0.32 * i, 1.02), rot=(0, s * 14, 0))
    # front: pulleys and the belt
    y = -L / 2 - 0.12
    P_ = [(0.0, 0.18, 0.24), (0.42, 0.56, 0.15), (0.0, 0.76, 0.17), (-0.42, 0.56, 0.15)]
    for x, z, r in P_:
        put(lathe("pulley", fillet([(0.0, -0.09), (r - 0.02, -0.09), (r - 0.02, 0.09), (r * 0.72, 0.09), (r * 0.66, 0.05), (r * 0.34, 0.05), (r * 0.30, 0.11), (0.0, 0.11)], [0, 0, 0.015, 0.01, 0.01, 0.01, 0.02, 0], 3), chrome() if r > 0.16 else yellow(), 44, 40), at=(x, y, z), rot=(90, 0, 0))
        rod("axle", r * 0.4, (x, y, z), (x, -L / 2 + 0.05, z), cast, 24)
    put(belt(P_, rubber(), 0.13), at=(0, y, 0))
    return {"yaw": 34, "pitch": 24, "rim": 1.2}


def turbo():
    """A snail turbocharger: bright compressor in front, hot copper turbine behind."""
    v, ve = metal("snail", "#b9c3d1", 0.27, body=0.12), alu_e()
    # the volute grows along the spiral and leaves upwards
    n, path, rad = 60, [], []
    for i in range(n + 1):
        t = i / n
        a = math.radians(-60 - 330 * t)                 # clockwise, ends at the right going up
        R = 0.50 + 0.16 * t
        path.append((R * math.cos(a), 0, R * math.sin(a))); rad.append(0.13 + 0.17 * t)
    e = Vector(path[-1]); d = (Vector(path[-1]) - Vector(path[-2])).normalized()
    for i in range(1, 9):
        path.append(tuple(e + d * 0.085 * i)); rad.append(0.30 + 0.004 * i)
    pipe("volute", path, rad, v, 36, up=(0, 1, 0), smooth=70)
    q = Vector(path[-1])
    aim(lathe("flange", fillet([(0.20, -0.04), (0.42, -0.04), (0.42, 0.06), (0.20, 0.06)], 0.02, 3), v, 48, 40, loop=True), q, q + d)
    aim(lathe("mouth", [(0.0, 0.0), (0.30, 0.0)], ink(), 48, 40, caps=False), q + d * 0.02, q + d)
    for i in range(6):
        a = TAU * i / 6
        w = d.orthogonal().normalized(); u = d.cross(w)
        c = q + (w * math.cos(a) + u * math.sin(a)) * 0.35
        aim(nut("bolt", 0.05, 0.05, ve, 0, 6), c + d * 0.08, c + d)
    # inlet with the compressor wheel
    fr = [(0.44, -0.10), (0.44, -0.30), (0.47, -0.42), (0.52, -0.46), (0.52, -0.52), (0.47, -0.54), (0.42, -0.51), (0.38, -0.42), (0.365, -0.20), (0.365, -0.05)]
    put(lathe("inlet", [(r, -z) for r, z in fr], v, 72, 45, caps=False), rot=(90, 0, 0))
    put(lathe("back", [(0.37, 0.10), (0.0, 0.10)], ink(), 48, 40, caps=False), rot=(90, 0, 0))
    bl = enamel("blade", "#dfe8f3", 0.25)
    for i in range(9):
        q_ = []
        for r0 in (0.10, 0.19, 0.28, 0.355):
            for z in (0, 1):
                a = TAU * i / 9 + (r0 - 0.1) * 1.9 + z * 0.55
                q_.append((r0 * math.cos(a), -(0.14 + 0.20 * z * (1.0 if r0 < 0.3 else 0.75)), r0 * math.sin(a)))
        b = mesh("blade", q_, [(k * 2, k * 2 + 1, k * 2 + 3, k * 2 + 2) for k in range(3)], bl, 60)
        s = b.modifiers.new("s", "SOLIDIFY"); s.thickness, s.offset = 0.028, 0
    put(lathe("cone", sm([(0.13, 0.12), (0.12, 0.26), (0.075, 0.36), (0.0, 0.40)], 5), gold(), 32, 60, caps=False), rot=(90, 0, 0))
    # centre section and the turbine
    rod("mid", 0.36, (0, 0.12, 0), (0, 0.50, 0), iron(), 40, bevel=0.04, seg=3)
    for y in (0.20, 0.32, 0.44):
        put(torus("rib", 0.37, 0.028, iron_e(), 56, 10), at=(0, y, 0), rot=(90, 0, 0))
    hot = metal("hot", "#d9743a", 0.36, body=0.2); stain(hot, "#7d3bb0", 1.6, 0.50, 0.75); stain(hot, "#5b4a45", 2.4, 0.52, 0.7, 0.5, seed=4)
    p2, r2 = [], []
    for i in range(41):
        a = math.radians(-200 - 330 * i / 40)
        R = 0.46 + 0.10 * i / 40
        p2.append((R * math.cos(a), 0.72, R * math.sin(a))); r2.append(0.14 + 0.12 * i / 40)
    e2 = Vector(p2[-1]); d2 = (Vector(p2[-1]) - Vector(p2[-2])).normalized()
    for i in range(1, 7):
        p2.append(tuple(e2 + d2 * 0.09 * i)); r2.append(0.26)
    pipe("hotsnail", p2, r2, hot, 32, up=(0, 1, 0), smooth=70)
    k = Vector(p2[-1])
    aim(slab("hf", fillet(rect(0.70, 0.60), 0.08, 5), 0.10, hot, "XY", bevel=0.02, seg=3), k, k + d2)
    rod("hmid", 0.42, (0, 0.52, 0), (0, 0.96, 0), hot, 40, bevel=0.05, seg=3)
    # clamp in signal red
    put(lathe("clamp", fillet([(0.36, -0.05), (0.415, -0.05), (0.415, 0.05), (0.36, 0.05)], 0.015, 3), red(), 56, 40, loop=True), at=(0, 0.12, 0), rot=(90, 0, 0))
    return {"yaw": 34, "pitch": 16}


def tires():
    """A pair of treaded tyres on alloy rims: one shows its rim, the other its tread."""
    a = wheel(1.0, 0.64, spokes=5, hub=yellow())
    put(a, rot=(0, 0, 6)); put(a, at=(0.46, -0.50, 1.03))
    b = wheel(1.0, 0.64, spokes=5, hub=yellow())
    put(b, rot=(0, -8, 64)); put(b, at=(-0.86, 0.46, 1.05))
    return {"yaw": 24, "rim": 1.7, "key": 1.15}


def armor():
    """Three curved plates lapped over one another like the scales of a beast."""
    tones = [("#dfe6f0", "#ffffff"), ("#a4b1c5", "#e2eaf6"), ("#76849b", "#bccadf")]
    Rc = 1.75                                          # the plates bend around this radius

    def bend(q):
        for o in flat(q):
            apply(o)
            for v in o.data.vertices:
                x, y, z = v.co
                a, r = x / Rc, Rc - y
                v.co = (r * math.sin(a), Rc - r * math.cos(a), z)
        return q
    for i, (c, e) in enumerate(tones):
        m, me = metal("sc%d" % i, c, 0.30, brushed=0.06, body=0.2), metal("sce%d" % i, e, 0.24, body=0.3)
        m["card"] = 0.45
        w, h = 1.02 - 0.09 * i, 0.80
        o = [(-w, h * 0.5), (-w * 0.98, -h * 0.18), (-w * 0.80, -h * 0.42), (-0.20, -h * 0.42), (0.0, -h * 0.60), (0.20, -h * 0.42), (w * 0.80, -h * 0.42), (w * 0.98, -h * 0.18), (w, h * 0.5)]
        # long edges need points in between, otherwise they cannot bend
        pts = []
        f = fillet(o, 0.05, 4)
        for (x0, z0), (x1, z1) in zip(f, f[1:] + f[:1]):
            n = max(1, int(abs(x1 - x0) / 0.10))
            pts += [(x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n) for k in range(n)]
        base = extrude("scale", pts, 0.13, m, "XZ")
        bm = bmesh.new(); bm.from_mesh(base.data)
        for k in range(-9, 10):                        # cuts across for a smooth bend
            g = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=g, plane_co=(k * 0.105, 0, 0), plane_no=(1, 0, 0))
        bm.to_mesh(base.data); bm.free()
        g = [soft(base, 0.035, 3, me, 40)]
        g.append(slab("ridge", [(0.0, -h * 0.52), (0.11, -h * 0.36), (0.085, h * 0.5), (-0.085, h * 0.5), (-0.11, -h * 0.36)], 0.22, m, bevel=0.045, seg=3, edge=me))
        for s in (-1, 1):
            g += [hex_bolt((s * w * 0.84, -0.065, 0.13), (0, -1, 0), 0.070, 0.06, None, yellow()), hex_bolt((s * w * 0.42, -0.065, -0.14), (0, -1, 0), 0.055, 0.05)]
            if i == 0:
                g += [slab("mark", [(s * x, z + 0.15 * k) for x, z in [(0.22, -0.16), (0.60, 0.04), (0.60, 0.14), (0.22, -0.06)]], 0.16, red(), at=(0, 0, 0.02)) for k in (0, 1)]
        bend(g)
        put(g, rot=(-17, 0, 0))
        put(g, at=(0, -0.10 + 0.13 * i, 1.75 - 0.50 * i))
    return {"yaw": 20}


def launcher():
    """The twin-tube launcher from fx.py, muzzles towards the viewer."""
    r = dress(fx.launcher(True))
    P(mat("shell")).inputs["Base Color"].default_value = (*lin("#7f93b8"), 1)      # lighter than on the car: the panel is dark
    edge_light(mat("dark"), "#9db8e6", 0.22, 3.0)
    put(r, rot=(0, 0, 158), scale=2.4)
    return {"yaw": 24, "pitch": 24, "glow": 0.5, "rim": 1.3}


def chip():
    """Engine computer: finned aluminium case, a plug, a glowing processor."""
    pcb = enamel("pcb", "#0f7d5b", 0.4, 0.8)
    cy = lamp("cpu", "#1fe8b6", 1.25, 1.9)
    W, D, H = 1.86, 1.50, 0.42
    brick("case", (W, D, H), (0, 0, H / 2), alu(), 0.06, 4, alu_e())
    for i in range(7):                                  # cooling fins along the sides
        x = -0.72 + 0.24 * i
        brick("fin", (0.11, 0.10, H * 0.72), (x, -D / 2 - 0.02, H / 2), alu(), 0.025, 3, alu_e()) if abs(x) > 0.5 else None
        brick("fin", (0.10, 0.11, H * 0.72), (W / 2 + 0.02, -0.60 + 0.20 * i, H / 2), alu(), 0.025, 3, alu_e())
    brick("board", (W * 0.86, D * 0.84, 0.06), (0, 0, H + 0.01), pcb, 0.02, 3, enamel("pcb_e", "#58d8ae", 0.4))
    z = H + 0.055
    tr = lamp("trace", "#7dffdf", 0.9, False)
    for i in range(6):                                  # tracks from the processor to the edges
        o = -0.30 + 0.12 * i
        for s in (-1, 1):
            q = [(s * 0.36, o * 0.9), (s * 0.52, o * 0.9), (s * (0.60 + 0.02 * i), o * 1.25), (s * 0.76, o * 1.25)]
            sweep("tr", rect(0.026, 0.02), [(x, y, z - 0.008) for x, y in q], tr, 1.0, smooth=20)
            q = [(o * 0.9, s * 0.36), (o * 0.9, s * 0.46), (o * 1.35, s * 0.52), (o * 1.35, s * 0.60)]
            sweep("tr", rect(0.026, 0.02), [(x, y, z - 0.008) for x, y in q], tr, 1.0, smooth=20)
    brick("sock", (0.84, 0.84, 0.10), (0, 0, z + 0.03), gold(), 0.02, 3, gold_e())
    brick("cpu", (0.72, 0.72, 0.17), (0, 0, z + 0.09), ink(), 0.045, 4, ink_e())
    slab("core", ngon(0.25, 6, 30), 0.06, cy, "XY", bevel=0.012, seg=2, at=(0, 0, z + 0.17))
    put(lathe("coreline", [(0.288, 0.0), (0.288, 0.014), (0.332, 0.014), (0.332, 0.0)], cy, 6, 20, loop=True, turn=math.radians(30)), at=(0, 0, z + 0.172))
    for x, y in ((-0.66, 0.44), (0.66, 0.44), (-0.66, -0.44), (0.66, -0.44)):
        put(screw(0.075, 0.045), at=(x, y, z - 0.01))
    # the plug
    pl = enamel("plug", "#ff7a1c", 0.35)
    brick("plug", (0.86, 0.26, 0.32), (0, -D / 2 - 0.06, H / 2), pl, 0.05, 4, enamel("plug_e", "#ffc08a", 0.35))
    brick("plugd", (0.70, 0.04, 0.18), (0, -D / 2 - 0.185, H / 2), ink(), 0.01, 2)
    for i in range(6):
        brick("pin", (0.045, 0.06, 0.08), (-0.275 + 0.11 * i, -D / 2 - 0.20, H / 2), gold_e(), 0.008, 2)
    return {"yaw": 34, "pitch": 38, "glow": 0.9}


# -------------------------------------------------------------- donor cars --
def smooth_line(pts, x):
    """A curve through [(x, value), ...], monotone in x (smooth steps between the points)."""
    if x <= pts[0][0]:
        return pts[0][1]
    for (x0, a), (x1, b) in zip(pts, pts[1:]):
        if x <= x1:
            t = (x - x0) / (x1 - x0)
            return a + (b - a) * (t * t * (3 - 2 * t) * 0.5 + t * 0.5)
    return pts[-1][1]


CARS = {
    # top line of the lower body, half width, cabin (rear and front at the belt, rear and front of the roof), roof height
    "common": dict(top=[(-1.0, 0.66), (-0.9, 0.74), (0.20, 0.74), (0.85, 0.62), (1.0, 0.50)], w=0.52, cab=(-0.96, 0.42, -0.84, 0.12), roof=1.16, arch=(-0.60, 0.62), low=0.20),
    "rare": dict(top=[(-1.1, 0.58), (-1.0, 0.68), (-0.4, 0.70), (0.25, 0.66), (0.95, 0.54), (1.12, 0.40)], w=0.54, cab=(-0.98, 0.40, -0.42, 0.02), roof=1.03, arch=(-0.68, 0.68), low=0.17),
    "epic": dict(top=[(-1.15, 0.62), (-1.05, 0.74), (-0.55, 0.75), (0.10, 0.72), (1.02, 0.66), (1.15, 0.50)], w=0.58, cab=(-0.80, 0.12, -0.52, -0.16), roof=1.08, arch=(-0.70, 0.74), low=0.18),
    "legendary": dict(top=[(-1.12, 0.62), (-1.05, 0.72), (-0.50, 0.74), (0.10, 0.62), (0.80, 0.44), (1.18, 0.26)], w=0.61, cab=(-0.70, 0.52, -0.30, -0.02), roof=0.98, arch=(-0.70, 0.74), low=0.14),
}


def donor(kind):
    """A bare body shell on a workshop stand; every rarity has its own body."""
    c = CARS[kind]
    col = {"common": ("#97a3b3", "#dde5ee"), "rare": ("#2a78e4", "#9ccbff"), "epic": ("#9440e0", "#d9b2ff"), "legendary": ("#f5a312", "#ffe08a")}[kind]
    m, e = enamel("shell_m", col[0], 0.28), enamel("shell_e", col[1], 0.28)
    x0, x1 = c["top"][0][0], c["top"][-1][0]
    n, k, W, low = 44, 48, c["w"], c["low"]
    rings = []
    for i in range(n + 1):
        t = i / n
        x = x0 + (x1 - x0) * (0.5 - 0.5 * math.cos(math.pi * t))
        top = smooth_line(c["top"], x)
        end = min(1.0, (x - x0) / 0.16, (x1 - x) / 0.22)
        w = W * (0.86 + 0.14 * math.sqrt(max(0.0, 1 - (1 - max(0.0, end)) ** 2)))
        w += 0.022 * sum(math.exp(-((x - a) / 0.24) ** 2) for a in c["arch"])      # fenders
        zb = low + 0.05 * (1 - min(1.0, max(0.0, end)))
        zc, h = (top + zb) / 2, (top - zb) / 2
        r = []
        for j in range(k):
            a = TAU * j / k
            q = 0.40
            y = w * math.copysign(abs(math.cos(a)) ** q, math.cos(a))
            z = zc + h * math.copysign(abs(math.sin(a)) ** q, math.sin(a))
            y *= 1.0 - 0.07 * max(0.0, (z - zc) / h) ** 2                          # sides lean in at the top
            r.append((x, y, z))
        rings.append(r)
    body = loft("body", rings, m, smooth=50)
    dk = enamel("inner", "#1a1e27", 0.6, 0.2)
    for a in c["arch"]:
        cut(body, rod("arch", 0.225, (a, -2, low + 0.05), (a, 2, low + 0.05), dk, 48))
        for y in (-1, 1):
            q = [(a + 0.235 * math.cos(math.radians(t)), y * (W + 0.018), low + 0.05 + 0.235 * math.sin(math.radians(t))) for t in range(-6, 187, 8)]
            pipe("lip", q, 0.022, e, 10)
        rod("tub", 0.22, (a, -W + 0.12, low + 0.05), (a, W - 0.12, low + 0.05), dk, 32)
    # cabin: a solid block, window openings are cut right through it
    ra, rb, ta, tb = c["cab"]
    zb, zt = smooth_line(c["top"], (ra + rb) / 2) - 0.05, c["roof"]
    rows = []
    for t in [i / 10 for i in range(11)]:
        s = t ** 0.92
        a, b = ra + (ta - ra) * s, rb + (tb - rb) * s
        w = W * (0.90 - 0.20 * t)
        rows.append([(x, y, zb + (zt - zb) * t) for x, y in fillet([(a, -w), (b, -w), (b, w), (a, w)], 0.10, 5)])
    a, b = ta, tb
    for s, dz in ((0.97, 0.022), (0.88, 0.040), (0.6, 0.052)):
        w = W * 0.70
        rows.append([((x - (a + b) / 2) * s + (a + b) / 2, y * s, zt + dz) for x, y in fillet([(a, -w), (b, -w), (b, w), (a, w)], 0.10, 5)])
    cab = loft("cab", rows, m, smooth=50)
    p = 0.085
    g = lambda z: (z - zb) / (zt - zb)
    zl, zh = smooth_line(c["top"], (ra + rb) / 2) + 0.035, zt - 0.055
    la, lb = ra + (ta - ra) * g(zl), rb + (tb - rb) * g(zl)
    ha, hb = ra + (ta - ra) * g(zh), rb + (tb - rb) * g(zh)
    mid = (ha + hb) / 2 + (0.02 if kind != "legendary" else -0.12)
    win = [[(la + p * 1.2, zl), (mid - 0.03, zl), (mid - 0.03, zh), (max(ha + p, la + p * 1.2) if ha > la else ha + p, zh)], [(mid + 0.03, zl), (lb - p * 1.25, zl), (hb - p * 0.75, zh), (mid + 0.03, zh)]]
    if win[0][3][0] > mid - 0.08:                       # a raked pillar leaves a three-cornered window
        k_ = (mid - 0.03 - p * 1.1 - la) / (ha - la)
        win[0] = [(la + p * 1.2, zl), (mid - 0.03, zl), (mid - 0.03, zl + (zh - zl) * min(0.95, k_))]
    for q in win:
        if q[1][0] - q[0][0] > 0.05:
            cut(cab, slab("w", fillet(q, 0.030, 4), 3.0, m))
    wy = W * 0.70 - 0.075
    cut(cab, slab("w", fillet([(-wy - 0.07, zl), (wy + 0.07, zl), (wy, zh), (-wy, zh)], 0.04, 4), 6.0, m, "YZ"))
    # dark inside: with a view right through it the car melts into a tile of its own colour
    inner = []
    for z in (zl - 0.03, zh + 0.01):
        q = g(z)
        a, b, w = ra + (ta - ra) * q + 0.055, rb + (tb - rb) * q - 0.055, W * (0.90 - 0.20 * q) - 0.045
        inner.append([(x, y, z) for x, y in fillet([(a, -w), (b, -w), (b, w), (a, w)], 0.08, 5)])
    loft("inside", inner, dk, smooth=50)
    # sockets of the lamps, a dark grille, door lines, sill
    zf = smooth_line(c["top"], x1 - 0.10)
    for y in (-1, 1):
        put(brick("eye", (0.20, 0.19, 0.115), (0, 0, 0), dk, 0.045, 4), at=(x1 - 0.075, y * W * 0.62, zf - 0.115), rot=(0, 0, y * -16))
        put(torus("ring", 0.050, 0.016, e, 24, 8), at=(x1 + 0.025, y * W * 0.62, zf - 0.115), rot=(0, 90, y * -16))
        q = [(mid - 0.02, low + 0.13), (mid - 0.02, zl - 0.10), (min(lb - 0.02, c["arch"][1] - 0.28), zl - 0.10), (min(lb - 0.02, c["arch"][1] - 0.28), low + 0.20), (min(lb - 0.02, c["arch"][1] - 0.28) - 0.05, low + 0.13)]
        sweep("door", rect(0.014, 0.014), [(x, y * (W + 0.002), z) for x, z in q], dk, 1.0, up=(0, 1, 0), cyclic=True, smooth=20)
        brick("handle", (0.10, 0.02, 0.026), (mid + 0.09, y * (W + 0.006), zl - 0.165), e, 0.008, 2)
        brick("sill", (c["arch"][1] - c["arch"][0] - 0.50, 0.05, 0.06), ((c["arch"][0] + c["arch"][1]) / 2, y * (W - 0.005), low + 0.045), dk, 0.015, 2)
    brick("grille", (0.10, W * 0.72, 0.10), (x1 - 0.045, 0, zf - 0.13), dk, 0.03, 3)
    if kind == "epic":                                  # hood scoop
        brick("scoop", (0.36, 0.34, 0.10), (0.46, 0, 0.75), m, 0.04, 4, e); brick("scoop", (0.05, 0.27, 0.055), (0.645, 0, 0.755), dk, 0.012, 2)
        brick("lipspoiler", (0.16, W * 1.56, 0.08), (-1.035, 0, 0.765), m, 0.025, 3, e, rot=(0, 10, 0))
    if kind == "legendary":                             # wing and side intakes
        for y in (-1, 1):
            brick("pylon", (0.13, 0.035, 0.26), (-0.94, y * W * 0.60, 0.84), dk, 0.01, 2, rot=(0, -12, 0))
            brick("intake", (0.26, 0.05, 0.14), (-0.36, y * (W + 0.005), 0.52), dk, 0.03, 3, rot=(0, -14, 0))
            brick("plate", (0.30, 0.035, 0.15), (-0.99, y * (W * 1.02), 0.99), m, 0.012, 3, e)
        brick("wing", (0.27, W * 2.02, 0.045), (-0.99, 0, 0.985), m, 0.018, 3, e, rot=(0, -7, 0))
    if kind == "rare":
        brick("duck", (0.16, W * 1.50, 0.07), (-0.985, 0, 0.705), m, 0.025, 3, e, rot=(0, 12, 0))
    car = objs()
    put(car, at=(0, 0, 0.20))
    # the stand: a frame on castors with four padded posts
    st, sy = ink(), yellow()
    for y in (-0.38, 0.38):
        brick("rail", (1.72, 0.10, 0.10), (0, y, 0.17), st, 0.02, 3, ink_e())
        for x in (-0.36, 0.40):
            brick("post", (0.12, 0.12, 0.20), (x, y, 0.28), sy, 0.02, 3, yellow_e())
        for x in (-0.80, 0.80):
            rod("castor", 0.085, (x, y - 0.035, 0.085), (x, y + 0.035, 0.085), rubber(), 24, bevel=0.02, seg=2)
            rod("castor", 0.035, (x, y - 0.045, 0.085), (x, y + 0.045, 0.085), alu_e(), 16)
    for x in (-0.62, 0.62):
        brick("cross", (0.10, 0.84, 0.09), (x, 0, 0.17), st, 0.02, 3, ink_e())
    put(objs(), rot=(0, 0, -14))
    return {"yaw": 24, "pitch": 20, "shadow": 0.7}


def donor_common(): return donor("common")
def donor_rare(): return donor("rare")
def donor_epic(): return donor("epic")
def donor_legendary(): return donor("legendary")


ALL = {f.__name__: f for f in (nos, plate, ammo, grip, magnet, insure, engine, turbo, tires, armor, launcher, chip,
                               donor_common, donor_rare, donor_epic, donor_legendary)}
