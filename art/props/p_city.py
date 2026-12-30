"""Night city after rain: deep blue walls, amber rooms, magenta only on signs."""
from rocks import *
from parked import car_parked

BAKE_ALL = dict(ao_dist=1.5)
BAKE = {"tower_a": dict(ao_dist=7), "tower_b": dict(ao_dist=6), "tower_c": dict(ao_dist=7), "block": dict(ao_dist=5), "shop": dict(ao_dist=3.5), "sign_v": dict(ao_dist=0.6, ground=False),
        "overpass": dict(ao_dist=5), "kiosk": dict(ao_dist=1.5), "hydrant": dict(ao_dist=0.4), "tree": dict(ao_dist=1.6), "car_parked": dict(ao_dist=0.7)}


def pal():
    M = lambda n, c, r=0.8, **k: mat("t_" + n, c, k.pop("metal", 0.0), r, **k)
    return dict(
        n1=M("n1", "#3d5479"), n2=M("n2", "#2e4263"), n3=M("n3", "#21304b"), blue=M("blue", "#5b7aa3"), teal=M("teal", "#2f6570"), teal2=M("teal2", "#234c58"), conc=M("conc", "#7d8aa2", 0.9), conc2=M("conc2", "#5f6c86", 0.9),
        brick=M("brick", "#9a5548", 0.92), brick2=M("brick2", "#7d433c", 0.92), trim=M("trim", "#c4b196", 0.85), roof=M("roof", "#2c3a52", 0.6), ink=M("ink", "#141c2c", 0.6), steel=M("steel", "#7c8ba3", 0.45, metal=0.4),
        glass=M("glass", "#1b2a45", 0.12, metal=0.35), w1=M("w1", "#ffe7b8", 0.5, emit=0.85), w2=M("w2", "#ffc878", 0.5, emit=0.80), w3=M("w3", "#ffb25e", 0.5, emit=0.65), w4=M("w4", "#c4e2ee", 0.5, emit=0.60), w5=M("w5", "#a8703f", 0.5, emit=0.45),
        amber=M("amber", "#ffb03c", 0.4, emit=1.0), mag=M("mag", "#ff4a93", 0.4, emit=1.0), cyan=M("cyan", "#5fdbe6", 0.4, emit=0.9), redl=M("redl", "#ff4436", 0.4, emit=1.0), lamp=M("lamp", "#ffe6bb", 0.4, emit=1.0),
        leaf=M("leaf", "#3a7a69", 0.9), leaf2=M("leaf2", "#2b6259", 0.9), trunk=M("trunk", "#5a4644", 0.95), red=M("red", "#c8402f", 0.5), white=M("white", "#e6e2d6", 0.7), must=M("must", "#dba23a", 0.6), wood=M("wood", "#8a6248", 0.85), sign=M("sign", "#24508f", 0.6))


SIDE = {"+Y": ((0, 1), (-1, 0)), "-Y": ((0, -1), (1, 0)), "+X": ((1, 0), (0, 1)), "-X": ((-1, 0), (0, -1))}


class Wall:
    """Coordinates on a wall: u to the right (seen from outside), z up, d outwards."""

    def __init__(self, g, side, dist, cx=0.0, cy=0.0):
        self.g, (n, r) = g, SIDE[side]
        self.n, self.r, self.o = V(*n, 0), V(*r, 0), V(cx, cy, 0) + V(*n, 0) * dist

    def p(self, u, z, d=0.0):
        return self.o + self.r * u + self.n * d + V(0, 0, z)

    def quad(self, u0, u1, z0, z1, m, d=0.0):
        self.g.face([self.p(u0, z0, d), self.p(u1, z0, d), self.p(u1, z1, d), self.p(u0, z1, d)], m, self.n)

    def poly(self, pts, m, d=0.0):
        self.g.face([self.p(u, z, d) for u, z in pts], m, self.n)

    def box(self, u0, u1, z0, z1, d0, d1, m, skip="", top=None, back=None):
        """Stands out of the wall; skip: l r t b (left, right, top, bottom); back: material of the far side."""
        q, g = self.p, self.g
        g.face([q(u0, z0, d1), q(u1, z0, d1), q(u1, z1, d1), q(u0, z1, d1)], m, self.n)
        if back: g.face([q(u0, z0, d0), q(u1, z0, d0), q(u1, z1, d0), q(u0, z1, d0)], back, -self.n)
        if "t" not in skip: g.face([q(u0, z1, d0), q(u1, z1, d0), q(u1, z1, d1), q(u0, z1, d1)], top or m, "+Z")
        if "b" not in skip: g.face([q(u0, z0, d0), q(u1, z0, d0), q(u1, z0, d1), q(u0, z0, d1)], m, "-Z")
        if "l" not in skip: g.face([q(u0, z0, d0), q(u0, z1, d0), q(u0, z1, d1), q(u0, z0, d1)], m, -self.r)
        if "r" not in skip: g.face([q(u1, z0, d0), q(u1, z1, d0), q(u1, z1, d1), q(u1, z0, d1)], m, self.r)


def rooms(w, c, q, half, z0, fh, rows, cols, ww, wh, lit=0.45, strip=True, d=0.07, cool=0.12):
    """A window grid. Light comes in runs, like rooms and offices, some floors are busy and
    some asleep; dark glass is one strip per floor (strip) or single panes."""
    pitch = 2 * half / cols
    for i in range(rows):
        z = z0 + i * fh; mood = q.choice([.25, .6, 1.0, 1.0, 1.35, 1.9]) * lit
        if strip: w.quad(-half + (pitch - ww) / 2, half - (pitch - ww) / 2, z, z + wh, c["glass"], d * .5)
        run, m = 0, None
        for j in range(cols):
            if run <= 0:
                run = q.choice([1, 1, 2, 2, 3])
                m = None if q.random() > mood else q.choice(["w1", "w2", "w2", "w3", "w5"]) if q.random() > cool else "w4"
            run -= 1
            if m or not strip:
                u = -half + (j + .5) * pitch
                w.quad(u - ww / 2, u + ww / 2, z, z + wh, c[m or "glass"], d)


def slab(g, x, y, z0, z1, m, top=None, b=0.0, skip="z", cx=0, cy=0):
    g.block(cx - x, cx + x, cy - y, cy + y, z0, z1, m, skip=skip, b=b, **({"Z": top} if top else {}))


def beacon(g, c, x, y, z, h):
    g.beam((x, y, z), (x, y, z + h), .22, .22, c["steel"], w2=.08, h2=.08); g.lathe([(0, -.22), (.2, 0), (0, .24)], 5, c["redl"], at=(x, y, z + h + .1))


def tower_a(c):
    """Glass office block with a lit hall and a slanted crown, 18 x 18 x 45 m."""
    g = Geo("tower_a"); q = rng(41)
    B = 8.1
    slab(g, 9.0, 9.0, 0, .35, c["conc2"]); slab(g, 8.6, 8.6, 5.0, 5.9, c["n1"], skip=""); slab(g, B - .9, B - .9, .35, 5.0, c["ink"], skip="zZ")
    body = chamfered(-B, B, -B, B, 1.3); g.prism(body, 5.9, 41.6, c["n2"], top=c["roof"])
    for s in SIDE:
        w = Wall(g, s, B); h = Wall(g, s, B - .9)
        rooms(w, c, q, B - 1.45, 7.0, 3.45, 10, 7, 1.55, 2.05, .46)
        for u in (-2.7, 2.7): Wall(g, s, 8.45).box(u - .35, u + .35, .35, 5.0, -.7, 0, c["conc"], "tb", back=c["conc2"])
        h.quad(-6.6, 6.6, .55, 4.4, c["w2"], .04)                        # the hall
        for k in range(5): h.quad(-5.5 + k * 2.75 - .07, -5.5 + k * 2.75 + .07, .55, 4.4, c["ink"], .06)
        h.quad(-6.6, 6.6, 3.2, 3.32, c["ink"], .06); h.quad(-1.2, 1.2, .55, 3.2, c["w1"], .055)
        for i in range(0, 11): w.box(-B + 1.3, B - 1.3, 6.1 + i * 3.45, 6.55 + i * 3.45, 0, .16, c["blue"] if i % 5 == 0 else c["n1"], "lr")
        for u in (-B + 1.38, B - 1.38): w.box(u - .16, u + .16, 5.9, 41.6, 0, .34, c["n1"], "b")
    w = Wall(g, "+Y", 8.6); w.box(-3.0, 3.0, 4.35, 4.75, 0, 1.6, c["ink"]); w.quad(-2.8, 2.8, 4.45, 4.65, c["amber"], 1.62)            # canopy
    # crown: a slanted glass wedge with a bright edge, machinery behind
    R = 6.6
    g.solid([[(-R, -R, 41.6), (R, -R, 41.6), (R, -R, 43.0), (-R, -R, 43.0)], [(-R, R, 41.6), (R, R, 41.6), (R, R, 45.0), (-R, R, 45.0)], [(-R, -R, 41.6), (-R, R, 41.6), (-R, R, 45.0), (-R, -R, 43.0)], [(R, -R, 41.6), (R, R, 41.6), (R, R, 45.0), (R, -R, 43.0)], [(-R, -R, 43.0), (R, -R, 43.0), (R, R, 45.0), (-R, R, 45.0)]], [c["n1"], c["n1"], c["n1"], c["n1"], c["roof"]], (0, 0, 42.5))
    for s in ("+Y", "-Y"):
        zt = 45.0 if s == "+Y" else 43.0; Wall(g, s, R).quad(-R, R, zt - .34, zt - .06, c["amber"], .05)
    for s in ("+X", "-X"):
        k = 1 if s == "+X" else -1; Wall(g, s, R).poly([(-R * k, 42.66), (R * k, 44.66), (R * k, 44.94), (-R * k, 42.94)], c["amber"], .05)
    beacon(g, c, 4.6, 4.6, 44.6, 5.0)
    return [g.done()]


def tower_b(c):
    """Flats with long balconies, a water tank and a blank screen on the roof, 14 x 20 x 30 m."""
    g = Geo("tower_b"); q = rng(17)
    X, Y = 6.4, 9.5
    slab(g, 7.0, 10.0, 0, .3, c["conc2"]); slab(g, X, Y, .3, 28.4, c["conc2"], c["roof"]); slab(g, X + .3, Y + .3, 28.4, 29.2, c["conc"], c["roof"], skip=""); slab(g, X + .02, Y + .02, .3, 4.2, c["n3"], skip="zZ")
    for s, h, cols in (("+Y", X, 4), ("-Y", X, 4), ("+X", Y, 6), ("-X", Y, 6)):
        w = Wall(g, s, X if s[1] == "X" else Y)
        rooms(w, c, q, h - .55, 5.35, 2.88, 8, cols, 1.55 if cols == 4 else 1.75, 1.75, .52, strip=False, cool=.08)
        if s[1] == "X":                                                  # balconies
            for i in range(8):
                z = 4.55 + i * 2.88
                for u0, u1 in ((-8.7, -3.35), (3.35, 8.7)): w.box(u0, u1, z, z + .95, 0, .85, c["teal"] if i % 3 else c["n1"], top=c["n3"]); w.quad(u0 + .08, u1 - .08, z + .02, z + .16, c["conc"], .87)
            w.box(-3.0, 3.0, 4.2, 28.4, 0, .28, c["conc"], "b"); w.quad(-.9, .9, 5.0, 27.6, c["glass"], .30)                   # stairwell with a light on some floors
            for i in range(8):
                if q.random() < .62: w.quad(-.8, .8, 5.5 + i * 2.88, 7.2 + i * 2.88, c["w5"] if i % 3 else c["w2"], .33)
        else:
            for u in (-X + .23, 0, X - .23): w.box(u - .22, u + .22, 4.2, 28.4, 0, .30, c["conc"], "b")
        # shops at the foot
        n = 3 if cols == 4 else 4; W = 2 * h / n
        for k in range(n):
            u = -h + (k + .5) * W; m = q.choice(["w1", "w2", "w4", "w2"])
            w.quad(u - W / 2 + .35, u + W / 2 - .35, .7, 3.0, c[m] if q.random() < .8 else c["glass"], .06); w.quad(u - .05, u + .05, .7, 3.0, c["ink"], .08)
            w.quad(u - W / 2 + .35, u + W / 2 - .35, 3.2, 3.85, c[q.choice(["amber", "n1", "mag", "teal", "n1"])], .08)
        w.box(-h, h, 4.05, 4.3, 0, .8, c["ink"])
    # roof: tank on legs, lift house, screen towards +Y
    slab(g, 2.2, 2.6, 29.2, 31.6, c["n1"], c["roof"], cy=-5.5); g.lathe([(1.45, 0), (1.5, 2.2), (0, 3.0)], 9, [c["wood"], c["roof"]], at=(-3.4, -1.0, 30.6), caps="a")
    for dx in (-1, 1):
        for dy in (-1, 1): g.beam((-3.4 + dx, -1.0 + dy, 29.2), (-3.4 + dx, -1.0 + dy, 30.7), .18, .18, c["ink"])
    s = Wall(g, "+Y", 8.2); s.box(-5.2, 5.2, 30.0, 33.6, -.4, 0, c["ink"]); s.quad(-4.9, 4.9, 30.3, 33.3, c["mag"], .03); s.quad(-4.6, 4.6, 30.6, 33.0, c["n3"], .05); s.quad(-4.0, 1.2, 32.0, 32.4, c["amber"], .07); s.quad(-4.0, -.6, 31.2, 31.6, c["amber"], .07); s.poly([(2.2, 31.0), (4.0, 31.8), (2.2, 32.6)], c["amber"], .07)
    g.panel((0, 7.79, 31.8), 10.4, 3.6, c["n3"], "-Y")
    for u in (-4, 0, 4): g.beam((u, 7.75, 29.2), (u, 7.75, 30.1), .25, .25, c["ink"]); g.beam((u, 5.6, 29.2), (u, 7.7, 32.4), .16, .16, c["ink"])
    return [g.done()]


def tower_c(c):
    """Stepped tower with upright ribs and a lit crown, 24 x 16 x 60 m."""
    g = Geo("tower_c"); q = rng(23)
    tiers = [(12.0, 8.0, 0, 24.5), (9.4, 6.5, 24.5, 42.5), (6.4, 4.6, 42.5, 54.5)]
    cols = [(8, 5), (6, 4), (4, 3)]; rows = [5, 5, 3]
    for t, ((x, y, z0, z1), (cx, cy), r) in enumerate(zip(tiers, cols, rows)):
        slab(g, x - .35, y - .35, z0, z1, c["n1"] if t % 2 == 0 else c["blue"], c["roof"]); slab(g, x - .1, y - .1, z1 - .9, z1 + .55, c["conc"], c["roof"], skip="")
        for s in SIDE:
            h, d, n = (x, y, cx) if s[1] == "Y" else (y, x, cy)
            w = Wall(g, s, d - .35); base = 6.6 if t == 0 else z0 + 1.6
            fh = (z1 - 1.0 - base) / r
            rooms(w, c, q, h - .8, base, fh, r, n, 1.7, fh - 1.05, .48)
            for k in range(n + 1):
                u = -h + .8 + (2 * h - 1.6) * k / n; w.box(u - .24, u + .24, base - .6, z1 - .9, 0, .42 if k in (0, n) else .30, c["conc"] if k in (0, n) else c["n2"], "tb")
            if t < 2: w.quad(-h + .35, h - .35, z1 + .20, z1 + .36, c["amber"], .28)
    # street floor: tall lit arches
    for s, h, n in (("+Y", 12.0, 5), ("-Y", 12.0, 5), ("+X", 8.0, 3), ("-X", 8.0, 3)):
        w = Wall(g, s, (8.0 if s[1] == "Y" else 12.0) - .35); W = (2 * h - 1.2) / n
        w.box(-h + .35, h - .35, 5.2, 5.9, 0, .55, c["conc"]); w.box(-h + .3, h - .3, 0, .5, 0, .35, c["conc2"], "b")
        for k in range(n):
            u = -h + .6 + (k + .5) * W; a = W * .34
            m = c["w2"] if (k + n) % 2 else c["w1"]
            w.poly([(u - a, .5), (u + a, .5), (u + a, 3.7), (u + a * .72, 4.5), (u, 4.85), (u - a * .72, 4.5), (u - a, 3.7)], m, .05); w.quad(u - .06, u + .06, .5, 4.8, c["ink"], .07); w.quad(u - a, u + a, 3.0, 3.12, c["ink"], .07)
    # crown and spire
    g.prism(chamfered(-4.6, 4.6, -3.2, 3.2, .9), 55.0, 57.6, c["amber"], top=c["roof"]); g.prism(chamfered(-4.9, 4.9, -3.5, 3.5, .9), 57.6, 58.2, c["conc"], bottom=c["conc"])
    for k in range(-3, 4): g.beam((k * 1.45, 3.34, 55.0), (k * 1.45, 3.34, 57.7), .24, .3, c["n2"]); g.beam((k * 1.45, -3.34, 55.0), (k * 1.45, -3.34, 57.7), .24, .3, c["n2"])
    for k in (-1, 0, 1): g.beam((4.72, k * 1.8, 55), (4.72, k * 1.8, 57.7), .3, .24, c["n2"]); g.beam((-4.72, k * 1.8, 55), (-4.72, k * 1.8, 57.7), .3, .24, c["n2"])
    g.lathe([(2.6, 58.2), (1.5, 59.4), (.5, 60.0), (.16, 66.0)], 4, [c["n1"], c["n1"], c["steel"]], phase=.5); g.lathe([(0, -.3), (.3, 0), (0, .3)], 5, c["redl"], at=(0, 0, 66.2))
    return [g.done()]


def block(c):
    """An old brick house with shops below and a fire escape on the front (+Y), 24 x 14 x 14 m."""
    g = Geo("block"); q = rng(8)
    X, Y, E = 11.7, 6.6, 11.2
    slab(g, X, Y, 0, E, c["brick"], skip="zZ"); slab(g, X + .25, Y + .25, 3.55, 3.95, c["trim"], skip=""); slab(g, X + .35, Y + .35, E, E + .5, c["trim"], skip=""); slab(g, X + .03, Y + .03, 0, 3.55, c["n3"], skip="zZ")
    # mansard roof with dormers and chimneys
    R = [[(-X - .1, -Y - .1), (X + .1, -Y - .1), (X + .1, Y + .1), (-X - .1, Y + .1)], [(-X + 1.3, -Y + 1.4), (X - 1.3, -Y + 1.4), (X - 1.3, Y - 1.4), (-X + 1.3, Y - 1.4)]]
    g.loft([[(x, y, E + .5) for x, y in R[0]], [(x, y, 13.6) for x, y in R[1]]], c["roof"], caps="b"); slab(g, X - 1.15, Y - 1.25, 13.5, 13.75, c["trim"], c["roof"], skip="")
    for s, hs in (("+Y", (-8, -4, 0, 4, 8)), ("-Y", (-8, 0, 8))):
        w = Wall(g, s, Y - .55)
        for u in hs:
            w.box(u - .75, u + .75, E + .45, 13.0, -1.0, .30, c["trim"], "t"); w.quad(u - .5, u + .5, E + .75, 12.75, c[q.choice(["w2", "glass", "w3", "w1"])], .33)
            w.g.face([w.p(u - .95, 12.95, .45), w.p(u, 13.65, .45), w.p(u + .95, 12.95, .45)], c["trim"], w.n)
            for t in (-1, 1):
                for dz, m, o in ((0, "roof", 1), (-.0009, "n3", -1)): w.g.face([w.p(u + t * .95, 12.95 + dz, .45), w.p(u, 13.65 + dz, .45), w.p(u, 13.65 + dz, -1.1), w.p(u + t * .95, 12.95 + dz, -1.1)], c[m], (w.r * t + V(0, 0, 1)) * o)
    for x, y in ((-9.0, -2.0), (3.5, 1.2), (9.4, -1.0)): slab(g, .55, .8, 13.6, 15.2, c["brick2"], c["ink"], cx=x, cy=y); slab(g, .68, .93, 14.9, 15.1, c["trim"], skip="", cx=x, cy=y)
    # three floors of tall windows with stone heads and sills
    for s, half, n in (("+Y", X, 8), ("-Y", X, 8), ("+X", Y, 4), ("-X", Y, 4)):
        w = Wall(g, s, Y if s[1] == "Y" else X); P = (2 * half - 1.2) / n
        for i in range(3):
            z = 4.55 + i * 2.3
            for k in range(n):
                u = -half + .6 + (k + .5) * P
                m = q.choice(["w1", "w2", "w2", "w3", "w5"]) if q.random() < .50 else "glass"
                w.quad(u - .52, u + .52, z, z + 1.55, c[m], .05)
                if s != "-Y": w.quad(u - .52, u + .52, z + .78, z + .86, c["trim"], .065)
                if s == "+Y": w.box(u - .66, u + .66, z - .16, z, 0, .16, c["trim"], "b")
                else: w.quad(u - .66, u + .66, z - .16, z, c["trim"], .045)
                if s != "-Y": w.quad(u - .66, u + .66, z + 1.55, z + 1.76, c["trim"], .045)
        for u in (-half + .2, half - .2): w.box(u - .22, u + .22, 3.95, E, 0, .12, c["brick2"], "tb")
        # shops: warm glass, awnings, blank signs
        n2 = 4 if s[1] == "Y" else 2; W = (2 * half - .8) / n2
        for k in range(n2):
            u = -half + .4 + (k + .5) * W; a, b = u - W / 2 + .3, u + W / 2 - .3
            on = q.random() < .85 or s == "+Y"
            w.quad(a, b, .55, 2.65, c[["w1", "w2", "w4", "w2"][k % 4]] if on else c["glass"], .06)
            w.quad(u + W * .16, u + W * .16 + .9, .1, 2.35, c["w3"] if on else c["ink"], .075)
            for t in range(1, 4): w.quad(a + (b - a) * t / 4 - .04, a + (b - a) * t / 4 + .04, .55, 2.65, c["ink"], .08)
            w.quad(a, b, 2.80, 3.38, c[["amber", "teal", "mag", "n1"][k % 4]] if s == "+Y" else c["n2"], .08)
            if s == "+Y" and k in (0, 3):                                # striped awnings
                for t in range(6):
                    a0, a1 = a + (b - a) * t / 6, a + (b - a) * (t + 1) / 6; m = c["red" if k == 0 else "teal"] if t % 2 == 0 else c["white"]
                    g.face([w.p(a0, 2.78, .1), w.p(a1, 2.78, .1), w.p(a1, 2.25, 1.15), w.p(a0, 2.25, 1.15)], m, "+Z"); w.quad(a0, a1, 2.03, 2.25, m, 1.15)
                g.face([w.p(a, 2.74, .1), w.p(b, 2.74, .1), w.p(b, 2.22, 1.13), w.p(a, 2.22, 1.13)], c["n3"], "-Z")
    # fire escape
    w = Wall(g, "+Y", Y)
    u0, u1 = -2.6, 2.6
    for i in range(3):
        z = 4.35 + i * 2.3
        w.box(u0, u1, z - .08, z, 0, 1.15, c["ink"]); w.box(u0, u1, z + .86, z + .93, 1.08, 1.15, c["ink"], "lr")
        for k in range(8): w.quad(u0 + .05 + (u1 - u0 - .1) * k / 7 - .025, u0 + .05 + (u1 - u0 - .1) * k / 7 + .025, z, z + .88, c["ink"], 1.14)
        if i < 2:
            t = 1 if i % 2 == 0 else -1
            for dd in (.35, .85): g.beam(w.p(-1.9 * t, z, dd), w.p(1.7 * t, z + 2.28, dd), .06, .14, c["ink"])
            for k in range(6): g.beam(w.p((-1.9 + 3.6 * (k + .6) / 6) * t, z + 2.28 * (k + .6) / 6, .35), w.p((-1.9 + 3.6 * (k + .6) / 6) * t, z + 2.28 * (k + .6) / 6, .85), .20, .04, c["ink"])
    for dd in (-.2, .2): g.beam(w.p(2.1 + dd, 2.3, .9), w.p(2.1 + dd, 4.35, .9), .05, .05, c["ink"])
    for k in range(5): g.beam(w.p(1.9, 2.5 + k * .4, .9), w.p(2.3, 2.5 + k * .4, .9), .04, .04, c["ink"])
    return [g.done()]


def shop(c):
    """A small shop, all its light goes to +Y. 12 x 8 x 6 m."""
    g = Geo("shop"); q = rng(5)
    X, Y = 5.8, 3.7
    slab(g, 6.0, 4.0, 0, .22, c["conc2"]); slab(g, X, Y, .22, 5.2, c["n2"], c["roof"]); slab(g, X + .15, Y + .15, 5.0, 5.55, c["blue"], c["roof"], skip="")
    w = Wall(g, "+Y", Y)
    # shop window: warm room, dark shelves with goods as plain shapes
    w.quad(-5.3, 2.3, .85, 3.35, c["w1"], .04); w.quad(-5.3, 2.3, .85, 1.35, c["w3"], .05)
    for k, (u, a, b, m) in enumerate(((-4.9, .5, 1.1, "teal2"), (-4.2, .7, .7, "brick2"), (-3.2, .4, 1.45, "n1"), (-2.5, .55, .85, "brick2"), (-1.3, .9, .6, "teal2"), (-.2, .45, 1.25, "n1"), (.7, .7, .9, "brick2"), (1.6, .4, 1.3, "teal2"))): w.quad(u - a / 2, u + a / 2, .9, .9 + b, c[m], .06)
    w.quad(-5.3, 2.3, 2.62, 2.70, c["wood"], .06)
    for k in range(9): u = -5.0 + k * .85; h = .22 + .14 * ((k * 5) % 3); w.quad(u - .16, u + .16, 2.70, 2.70 + h, c[["brick2", "teal2", "n1"][k % 3]], .06)
    for u in (-5.36, -2.8, -.25, 2.3): w.box(u - .07, u + .07, .8, 3.42, 0, .16, c["ink"], "tb")
    w.box(-5.43, 2.37, 3.35, 3.5, 0, .16, c["ink"], "lr"); w.box(-5.5, 2.45, .22, .85, 0, .22, c["teal"], "b")
    # door with a round lamp
    w.quad(3.0, 4.7, .22, 2.9, c["ink"], .05); w.quad(3.14, 3.80, .45, 2.72, c["w2"], .07); w.quad(3.90, 4.56, .45, 2.72, c["w2"], .07); w.box(3.72, 3.78, 1.2, 1.7, .07, .14, c["steel"]); w.box(2.8, 4.9, .22, .30, 0, .9, c["conc"], "b")
    g.lathe([(0, -.2), (.2, 0), (0, .2)], 7, c["lamp"], at=w.p(5.2, 2.75, .32)); g.beam(w.p(5.2, 3.0, 0), w.p(5.2, 2.95, .32), .06, .06, c["ink"])
    # awning
    k = 9
    for t in range(k):
        a0, a1 = -5.6 + 8.1 * t / k, -5.6 + 8.1 * (t + 1) / k; m = c["red"] if t % 2 == 0 else c["white"]
        g.face([w.p(a0, 3.75, .05), w.p(a1, 3.75, .05), w.p(a1, 3.20, 1.35), w.p(a0, 3.20, 1.35)], m, "+Z"); w.quad(a0, a1, 2.95, 3.20, m, 1.35)
    g.face([w.p(-5.6, 3.72, .05), w.p(2.5, 3.72, .05), w.p(2.5, 3.17, 1.33), w.p(-5.6, 3.17, 1.33)], c["n3"], "-Z")
    for a in (-5.6, 2.5):
        for t in (1, -1): g.face([w.p(a, 3.75, .05), w.p(a, 3.20, 1.35), w.p(a, 2.95, 1.35), w.p(a, 3.2, .05)], c["red" if t > 0 else "n3"], w.r * (t if a > 0 else -t))
    g.face([w.p(-5.6, 2.95, 1.34), w.p(2.5, 2.95, 1.34), w.p(2.5, 3.18, 1.34), w.p(-5.6, 3.18, 1.34)], c["n3"], "-Y")
    # the sign: blank glowing board in a neon frame, on the parapet
    w.box(-4.4, 4.4, 4.05, 5.95, .10, .42, c["ink"]); w.quad(-4.2, 4.2, 4.25, 5.75, c["mag"], .43); w.quad(-4.02, 4.02, 4.43, 5.57, c["n3"], .445); w.quad(-3.75, 1.9, 4.70, 5.30, c["amber"], .46); w.poly([(2.55 + .42 * math.cos(TAU * i / 10), 5.0 + .42 * math.sin(TAU * i / 10)) for i in range(10)], c["amber"], .46); w.poly([(3.50 + .28 * math.cos(TAU * i / 8), 5.0 + .28 * math.sin(TAU * i / 8)) for i in range(8)], c["mag"], .46)
    Wall(g, "-Y", -Y - .10).quad(-4.4, 4.4, 5.2, 5.95, c["ink"])
    # sides, back, roof things
    for s in ("+X", "-X"):
        v = Wall(g, s, X)
        for u in (-1.9, 1.5): v.quad(u - .75, u + .75, 1.7, 3.1, c["w3"] if u > 0 else c["glass"], .05); v.box(u - .85, u + .85, 1.55, 1.70, 0, .14, c["conc"], "b"); v.quad(u - .04, u + .04, 1.7, 3.1, c["ink"], .06)
        v.box(-Y, Y, .22, 1.0, 0, .08, c["teal2"], "b")
    b = Wall(g, "-Y", Y); b.quad(-1.0, .3, .22, 2.5, c["ink"], .04); b.quad(2.2, 3.8, 2.1, 3.0, c["w5"], .04); b.quad(-4.4, -2.8, 2.1, 3.0, c["glass"], .04)
    slab(g, .9, .7, 5.5, 6.6, c["conc"], cx=-3.6, cy=-1.4); g.lathe([(.42, 0), (.42, .06), (0, .06)], 8, c["ink"], at=(-3.6, -1.4, 6.6)); g.lathe([(.25, 0), (.25, .8), (.4, .85), (.4, 1.05), (0, 1.2)], 7, c["steel"], at=(2.6, -2.0, 5.5)); slab(g, .6, .5, 5.5, 6.1, c["conc2"], cx=4.3, cy=-.6)
    return [g.done()]


def sign_v(c):
    """Upright neon sign 1.5 x 6 m seen from both sides (+Y and -Y); brackets at -X."""
    g = Geo("sign_v"); T = .17
    o = rounded(-.75, .75, 0, 6.0, .28, 2); n = len(o)
    g.plate(o, -T, T, c["n3"], "XZ", rim=c["ink"])
    a, b = inset(o, .09), inset(o, .16)
    ring_ = lambda cx, cz, r0, r1, k: [(cx + r0 * math.cos(TAU * i / k), cz + r0 * math.sin(TAU * i / k), cx + r1 * math.cos(TAU * i / k), cz + r1 * math.sin(TAU * i / k)) for i in range(k)]
    for s in (-1, 1):
        y = s * (T + .03)
        F = lambda pts, m: g.face([(x, y, z) for x, z in pts], c[m], (0, s, 0))
        for i in range(n): j = (i + 1) % n; F([a[i], a[j], b[j], b[i]], "mag")
        bar = lambda x0, x1, z0, z1, m="amber": F([(x0 * s, z0), (x1 * s, z0), (x1 * s, z1), (x0 * s, z1)], m)
        sl = lambda x0, z0, x1, z1, w, m="amber": F([(x0 * s, z0), ((x0 + w) * s, z0), ((x1 + w) * s, z1), (x1 * s, z1)], m)
        bar(-.42, .42, 5.36, 5.48); bar(-.42, .10, 5.10, 5.22); bar(.24, .42, 5.10, 5.22); bar(-.42, .42, 4.84, 4.96)                    # 1: broken lines
        sl(-.42, 4.05, -.06, 4.52, .14); sl(.28, 4.05, -.08, 4.52, .14); bar(-.42, .42, 3.82, 3.94)                                        # 2: a peak over a line
        R = ring_(0, 3.12, .40, .28, 10)
        for i in range(10): p, r = R[i], R[(i + 1) % 10]; F([p[:2], r[:2], r[2:], p[2:]], "amber")
        bar(-.09, .09, 3.03, 3.21, "cyan")                                                                                                  # 3: an eye
        bar(-.42, -.29, 1.72, 2.46); bar(-.13, 0, 1.96, 2.46); bar(.16, .29, 1.72, 2.22); bar(-.42, .42, 1.50, 1.60)                       # 4: steps
        for i, w in enumerate((.42, .28, .14)): bar(-w, w, 1.12 - i * .22, 1.22 - i * .22, "mag" if i == 1 else "amber")                   # 5: a drop
    for z in (1.2, 4.8): g.block(-1.15, -.72, -.05, .05, z - .06, z + .06, c["steel"], skip="X"); g.block(-1.19, -1.13, -.16, .16, z - .22, z + .22, c["ink"], skip="")
    return [g.done()]


def overpass(c):
    """A road bridge along X over our road (Y): 30 m free between the piers, 8 m high."""
    g = Geo("overpass")
    L, W, z0, z1 = 21.0, 4.7, 8.0, 9.55
    for y in (-3.6, -1.2, 1.2, 3.6): g.block(-L, L, y - .28, y + .28, z0, z0 + 1.0, c["n1"], skip="Z", z=c["n2"])
    for k in range(9): x = -16 + k * 4.0; g.block(x - .16, x + .16, -3.6, 3.6, z0 + .28, z0 + 1.0, c["n2"], skip="ZyY")
    g.block(-L, L, -W, W, z0 + 1.0, z1, c["conc2"], skip="", Z=c["ink"])
    for s in ("+Y", "-Y"):                                               # parapet, light line, rail
        w = Wall(g, s, W)
        w.box(-L, L, z0 + .92, z1 + .75, -.30, .12, c["conc"], back=c["conc2"]); w.quad(-L, L, z0 + 1.12, z0 + 1.24, c["amber"], .135); w.quad(-L, L, z1 + .28, z1 + .5, c["blue"], .13)
        for k in range(12): u = -20.2 + k * 3.67; w.box(u - .05, u + .05, z1 + .75, z1 + 1.35, -.14, -.06, c["steel"], "tb", back=c["steel"])
        w.box(-L, L, z1 + 1.30, z1 + 1.40, -.16, -.04, c["steel"], back=c["steel"])
        # a blank road sign with an arrow
        w.box(-7.6, -1.2, z1 + .1, z1 + 2.9, .16, .30, c["ink"], back=c["conc2"]); w.quad(-7.45, -1.35, z1 + .25, z1 + 2.75, c["white"], .31); w.quad(-7.33, -1.47, z1 + .37, z1 + 2.63, c["sign"], .32)
        w.quad(-6.9, -4.0, z1 + 1.75, z1 + 2.15, c["white"], .33); w.quad(-6.9, -4.8, z1 + .95, z1 + 1.30, c["white"], .33); w.poly([(-2.9, z1 + .65), (-2.5, z1 + .65), (-2.5, z1 + 1.5), (-2.1, z1 + 1.5), (-2.7, z1 + 2.3), (-3.3, z1 + 1.5), (-2.9, z1 + 1.5)], c["white"], .33)
    for y in (-2.2, 2.2): g.panel((0, y, z1 + .012), 2 * L, .14, c["white"], "+Z")
    for s in (-1, 1):                                                    # hammerhead piers
        x = s * 16.0; a = .72
        o = chamfered(x - a, x + a, -1.9, 1.9, .3); g.prism(o, .0, 6.3, c["conc"], top=None)
        g.loft([[(px, py, 6.3) for px, py in o], [(px, py * (2.25 if abs(py) > 1.7 else 2.4), 7.45) for px, py in o], [(px, py * (2.25 if abs(py) > 1.7 else 2.4), 8.02) for px, py in o]], c["conc"], caps="b")
        o2 = chamfered(x - a - .015, x + a + .015, -1.915, 1.915, .3)
        for k in range(5): g.prism(o2, .5 + k * .42, .5 + (k + 1) * .42, c["must"] if k % 2 == 0 else c["ink"], top=None)
        g.block(*sorted((s * 15.05, s * 17.2)), -2.5, 2.5, 0, .4, c["conc2"], b=.15)
        g.block(*sorted((s * L, s * (L - .02))), -W, W, z0 + 1.0, z1, c["conc2"], skip="yYzZ" + ("x" if s > 0 else "X"))
        for y in (-3.4, 3.4): g.beam((s * 11.5, y, z1), (s * 11.5, y, z1 + 5.6), .16, .16, c["steel"], w2=.1, h2=.1); g.beam((s * 11.5, y, z1 + 5.6), (s * 11.5, y * .55, z1 + 5.9), .1, .1, c["steel"]); g.block(s * 11.5 - .2, s * 11.5 + .2, y * .55 - .6, y * .55 + .3, z1 + 5.82, z1 + 5.96, c["ink"], skip="z"); g.panel((s * 11.5, y * .55 - .15, z1 + 5.82), .36, .85, c["lamp"], "-Z")
    for x in (-8, 0, 8):                                                 # light for the road below
        g.block(x - 1.1, x + 1.1, -.35, .35, z0 + .80, z0 + 1.0, c["ink"], skip="zZ"); g.panel((x, 0, z0 + .80), 2.1, .6, c["lamp"], "-Z")
    return [g.done()]


def kiosk(c):
    """A coffee stand; the counter looks at +Y."""
    g = Geo("kiosk"); q = rng(2)
    o = chamfered(-1.5, 1.5, -1.1, 1.1, .35)
    g.prism(o, 0, .16, c["ink"]); g.prism(inset(o, .05), .16, 1.05, c["teal"], top=None); g.prism(inset(o, .05), 2.25, 2.55, c["teal2"], top=None)
    side = [c["teal"], c["teal"], c["teal"], c["teal"], None, c["teal"], c["teal"], c["teal"]]
    g.prism(inset(o, .05), 1.05, 2.25, c["teal"], top=None, side=side)
    # inside, visible through the counter window
    g.panel((0, -.9, 1.65), 2.4, 1.2, c["w1"], "+Y"); q = chamfered(-1.42, 1.42, -.92, 1.02, .32); g.face([(x, y, 1.05) for x, y in q], c["w3"], "+Z"); g.face([(x, y, 2.25) for x, y in q], c["w2"], "-Z")
    for s in (-1, 1):
        for a, b in (((1.42, -.69), (1.42, .70)), ((1.19, -.91), (1.42, -.69)), ((1.42, .70), (1.128, 1.049))): g.face([(s * a[0], a[1], 1.05), (s * b[0], b[1], 1.05), (s * b[0], b[1], 2.25), (s * a[0], a[1], 2.25)], c["w2"], (-s, -.2 if a[1] > .5 else .2, 0))
    g.block(-1.0, 1.0, -.88, -.70, 1.62, 1.66, c["wood"], skip="y")
    for k in range(7): x = -.85 + k * .28; h = .16 + .07 * (k % 3); g.block(x - .07, x + .07, -.86, -.74, 1.66, 1.66 + h, c[["brick", "teal2", "white", "must"][k % 4]], skip="zy")
    g.block(-.75, -.15, -.35, .10, 1.05, 1.48, c["steel"], skip="z"); g.block(-.70, -.20, -.30, .05, 1.48, 1.54, c["ink"], skip="z"); g.lathe([(.10, 0), (.12, .2), (0, .2)], 7, c["white"], at=(.55, .3, 1.05))
    g.block(-1.25, 1.25, .98, 1.38, 1.00, 1.07, c["wood"], skip="")
    for k in range(8):                                                   # awning
        a, b = -1.3 + 2.6 * k / 8, -1.3 + 2.6 * (k + 1) / 8; m = c["red"] if k % 2 == 0 else c["white"]
        g.face([(a, 1.05, 2.48), (b, 1.05, 2.48), (b, 1.85, 2.16), (a, 1.85, 2.16)], m, "+Z"); g.face([(a, 1.85, 2.02), (b, 1.85, 2.02), (b, 1.85, 2.16), (a, 1.85, 2.16)], m, "+Y")
    g.face([(-1.3, 1.05, 2.46), (1.3, 1.05, 2.46), (1.3, 1.83, 2.14), (-1.3, 1.83, 2.14)], c["ink"], "-Z"); g.face([(-1.3, 1.84, 2.02), (1.3, 1.84, 2.02), (1.3, 1.84, 2.15), (-1.3, 1.84, 2.15)], c["ink"], "-Y")
    for a in (-1.3, 1.3):
        for t in (1, -1): g.face([(a, 1.05, 2.48), (a, 1.85, 2.16), (a, 1.85, 2.02), (a, 1.05, 2.30)], c["red" if t > 0 else "ink"], (t if a > 0 else -t, 0, 0))
    r = inset(o, -.12); g.prism(r, 2.55, 2.78, c["ink"], bottom=c["ink"], b=.06); g.prism(inset(o, -.128), 2.61, 2.67, c["amber"], top=None)
    # a glowing cup on the roof
    g.lathe([(.26, 2.86), (.40, 3.42), (.34, 3.42), (0, 3.36)], 9, [c["w1"], c["w1"], c["wood"]]); g.lathe([(.42, 2.78), (.42, 2.86), (0, 2.86)], 9, c["w2"])
    pipe(g, [(.34, 0, 3.32), (.56, 0, 3.28), (.55, 0, 3.05), (.31, 0, 3.0)], [.04] * 4, 4, c["w1"], tip=False)
    for i, x in enumerate((-.84, .84)): g.block(x - .28, x + .28, 1.06, 1.12, .28, .92, c["white"] if i else c["must"], skip="y"); g.panel((x, 1.125, .66), .40, .30, c["brick"] if i else c["teal2"], "+Y")
    return [g.done()]


def hydrant(c):
    g = Geo("hydrant", 38)
    R, S = c["red"], c["steel"]
    g.lathe([(.20, 0), (.20, .05), (.135, .07), (.125, .50), (.165, .52), (.165, .57), (.14, .60), (.09, .70), (0, .74)], 9, [c["ink"], c["ink"], R, R, S, R, R, R])
    g.lathe([(.04, 0), (.04, .07), (0, .07)], 5, S, at=(0, 0, .72))
    for ax, r, l in (("X", .065, .20), ("-X", .065, .20), ("Y", .085, .21)): g.lathe([(r, .10), (r, l - .04), (r * 1.22, l - .035), (r * 1.22, l), (0, l + .015)], 7, [R, S, S, S], at=(0, 0, .40), axis=ax)
    return [g.done()]


def tree(c):
    g = Geo("tree", 0); q = rng(19)
    slab(g, .72, .72, 0, .42, c["conc2"], c["trunk"], b=.0); slab(g, .80, .80, .34, .46, c["conc"], c["trunk"], skip="z")
    pipe(g, [(0, 0, .4), (.03, .02, 1.3), (-.02, .05, 2.2), (.04, .02, 3.1)], [.13, .10, .09, .06], 5, c["trunk"], tip=False)
    crown = [(-.55, .1, 3.05, 1.05, .85), (.60, -.15, 3.35, 1.10, .92), (.05, .25, 4.25, 1.15, 1.0)]
    for i, (x, y, z, r, h) in enumerate(crown):
        k = [[q.uniform(.86, 1.12) for _ in range(7)] for _ in range(5)]
        m = c["leaf"] if i != 1 else c["leaf2"]
        g.lathe([(0, -h), (r * .72, -h * .62), (r, -.02), (r * .74, h * .62), (0, h)], 7, [c["leaf2"], c["leaf2"], m, m], at=(x, y, z), phase=i * .37, wob=lambda a, b, k=k: k[a][b % 7])
    for t in range(13):                                                  # a garland wound around the crown
        a, z, far = t * 1.02, 2.62 + t * .19, .2; d = V(math.cos(a), math.sin(a), 0)
        for x, y, zc, r, h in crown:                                     # how far the leaves reach in this direction
            k = 1 - ((z - zc) / h) ** 2; o = V(x - .05, y - .08, 0); e = o.dot(d) ** 2 - o.dot(o) + r * r * .90 * k
            if k > 0 and e > 0: far = max(far, o.dot(d) + math.sqrt(e))
        g.lathe([(0, -.085), (.075, 0), (0, .085)], 4, c[("w1", "amber", "w1", "mag")[t % 4]], at=V(.05, .08, z) + d * (far + .02))
    return [g.done()]


def build():
    c = pal()
    return {"tower_a": tower_a(c), "tower_b": tower_b(c), "tower_c": tower_c(c), "block": block(c), "shop": shop(c), "sign_v": sign_v(c), "overpass": overpass(c), "kiosk": kiosk(c), "hydrant": hydrant(c), "tree": tree(c), "car_parked": car_parked()}


def scene(pv):
    s = pv.Stage("city").load("common", "city")
    s.road(half=9.2)
    q = rng(4)
    for d in (-1, 1): s.slab(*sorted((d * 11.2, d * 70)), -40, 420, "#39445c", .14)
    for i in range(60):
        for d in (-10.9, 10.9): s.put("barrier", d, 1 + i * 3.0)
    L = [("block", 27, 0), ("shop", 47, 0), ("tower_b", 63, 0), ("tower_a", 86, 1), ("block", 112, 0), ("tower_c", 140, 0), ("tower_a", 168, 2)]
    R = [("shop", 21, 0), ("tower_a", 38, 0), ("shop", 56, 0), ("block", 74, 0), ("tower_c", 99, 0), ("tower_b", 124, 0), ("tower_a", 146, 1), ("block", 172, 0)]
    dep = {"block": 7.2, "shop": 4.2, "tower_a": 9.2, "tower_b": 10.2, "tower_c": 8.2}
    for d, row in ((-1, L), (1, R)):
        for n, y, k in row: s.put(n, d * (17.5 + dep[n]), y, -90 if d < 0 else 90, z=.14)
    for i in range(26): s.put(q.choice(["tower_a", "tower_b", "tower_c"]), q.choice([-1, 1]) * q.uniform(48, 150), 60 + i * 11, q.choice([0, 90, 180, 270]), q.uniform(.9, 1.5))
    s.put("overpass", 0, 92)
    for d, y in ((-1, 38), (-1, 55), (1, 29), (1, 66), (1, 48)): s.put("sign_v", d * 16.4, y, 0 if d > 0 else 180, z=5.2)
    for i in range(7): s.put("tree", -13.6, 16 + i * 13, q.uniform(0, 360), z=.14); s.put("tree", 13.6, 12 + i * 13, q.uniform(0, 360), z=.14)
    for i in range(5): s.put("lamp", -12.0, 10 + i * 26, z=.14); s.put("lamp", 12.0, 22 + i * 26, 180, z=.14)
    s.put("kiosk", 15.0, 18.5, 100, z=.14); s.put("hydrant", 12.6, 14.5, 120, z=.14); s.put("hydrant", -12.6, 31, -90, z=.14)
    for d, y, col in ((-1, 22, "#c8432f"), (-1, 45, "#e6d9b8"), (1, 27, "#2f7f86"), (1, 35, "#d98a34")): s.put("car_parked", d * 14.9, y, 0 if d > 0 else 180, z=.14, c=col)
    s.put("chevron_r", -7.5, 60)
    for d, y in ((-11.0, 10), (11.0, 22), (-11.0, 36), (11.0, 48)): s.lamp(d + (1.8 if d < 0 else -1.8), y, 7.6, "#ffcf8e", 900, .3)
    s.lamp(-14.5, 47, 4.5, "#ff5a9c", 700, .8); s.lamp(14.5, 21, 4.5, "#ff5a9c", 700, .8)
    s.shot(OUT + "scene_city.png", eye=(0, -8, 3.2), look=(0, 14, 2.4))
