"""Mammoth (legendary, tank): monster truck — tusks, trunk snorkel, shaggy fur, icicles, glowing springs."""
from kit import *


def build(c):
    FY, RY, R = 1.52, -1.52, 0.77
    # --------------------------------------------------------------- shell --
    X = lambda k: [(-2.24, .88 * k), (-2.10, .96 * k), (-1.7, 1.0 * k), (1.7, 1.0 * k), (2.02, .93 * k), (2.16, .84 * k)]
    body = skin("shell", [-2.24, -2.14, -1.90, -1.52, -0.80, 0.0, 0.80, 1.10, 1.52, 1.86, 2.06, 2.16], [
        (0, 1.10),
        (0.60, 1.11),
        (X(0.93), 1.14, 0.03),
        (X(1.0), 1.42, 0.014),
        (X(0.99), 1.60),
        (X(0.965), [(-2.24, 1.78), (-1.6, 1.86), (.8, 1.88), (1.6, 1.86), (2.16, 1.76)], 0.045),
        (X(0.84), [(-2.24, 1.82), (-1.6, 1.90), (.8, 1.93), (1.6, 1.91), (2.16, 1.80)], 0.014),
        (X(0.45), [(-2.24, 1.83), (-1.6, 1.91), (.8, 1.96), (1.6, 1.95), (2.16, 1.83)]),
        (0, [(-2.24, 1.835), (-1.6, 1.915), (.8, 1.975), (1.6, 1.965), (2.16, 1.84)]),
    ], [P.under, P.under, P.paint, P.paint, P.paint, P.paint, P.paint, P.paint], ends=(0.04, 0.05), smooth=48)
    for y in (FY, RY):
        arch(body, y, 1.06, 0.62, 0.62, n=20)
    s = Surface(body)
    fp = [(0.0, 0.92, 2), (0.0, 1.085, 2), (0.022, 1.110, 2.1), (0.075, 1.110, 2.7), (0.105, 1.080, 2.9), (0.135, 0.95, 3.1), (0.09, 0.84, 3.1)]
    flare("flare", FY, 1.06, 0.615, fp, a=(6, 174), n=14, inner=P.void)
    flare("flare", RY, 1.06, 0.615, fp, a=(6, 174), n=14, inner=P.void)

    # ----------------------------------------------- cabin: high brow, sloping back --
    low = plan([(-1.9, 1.885), (.8, 1.94)], .845, .84, .98, -2.02, bow=.13, rbow=.05, ch=(.09, .10), mids=(.06, -.92), bulge=.02)
    top = plan([(-1.7, 2.32), (-.6, 2.52), (.2, 2.58), (.6, 2.57)], .69, .64, .48, -1.62, bow=.09, rbow=.04, ch=(.07, .09), mids=(-.02, -.86), bulge=.02)
    cab = house("cabin", [low, top], [([0], [0, 1]), ([0], [3]), ([0], [4]), ([0], [5]), ([0], [7, 8], .06)], roof=((0.03, 0.045), (0.14, 0.110), (0.30, 0.150)), roof_m=P.second, frame=0.046, sink=0.022, smooth=48)
    cs = Surface(cab)
    seam(cs, [(0.10, 2.03), (0.52, 2.10)], "Y", w=0.020, m=P.black, lift=0.014, pair=False, name="wiper")
    seam(cs, [(-0.52, 2.03), (-0.10, 2.10)], "Y", w=0.020, m=P.black, lift=0.014, pair=False, name="wiper")

    # ------------------------------------------------------------- fur, ice --
    fur, dark, rnd = [], [], random.Random(5)

    def fringe(a, b, n, out, h, r=0.105):
        """Two staggered rows of hanging locks."""
        for k in range(2):
            m = n - k
            for i in range(m):
                p = Vector(a).lerp(Vector(b), (i + 0.5 * k + 0.15) / (n - 0.7))
                d = Vector((0, 0, -1)) + Vector(out) * (0.16 + 0.12 * k) + Vector(((rnd.random() - 0.5) * 0.25, (rnd.random() - 0.5) * 0.30, 0))
                (fur if k else dark).append((p + Vector(out) * 0.016 * k, d, r, h * (0.80 + 0.45 * rnd.random()) * (0.82 if k else 1.0)))
    for sx in (1, -1):
        fringe((sx * 0.955, -0.70, 1.21), (sx * 0.955, 0.70, 1.21), 8, (sx, 0, 0), 0.36, 0.115)
        fringe((sx * 0.725, -1.64, 2.37), (sx * 0.745, 0.30, 2.635), 11, (sx, 0, 0), 0.25, 0.105)
    fringe((-0.66, 0.41, 2.655), (0.66, 0.41, 2.655), 8, (0, 1, 0), 0.30, 0.105)
    fringe((-0.62, -1.68, 2.37), (0.62, -1.68, 2.37), 7, (0, -1, 0), 0.22, 0.105)
    fringe((-0.70, -2.22, 1.22), (0.70, -2.22, 1.22), 7, (0, -1, 0), 0.34, 0.115)
    for i in range(5):                                        # forelock over the roof
        k = abs(i - 2)
        fur.append((Vector(((i - 2) * 0.17, 0.20 - k * 0.05, 2.70)), Vector(((i - 2) * 0.15, 0.55, 0.7)), 0.095, 0.34 - k * 0.055))
    spikes("fur", fur, P.second, 5)
    spikes("fur", dark, P.second_lo, 4)
    ice = []
    for i in range(9):                                        # under the bumpers
        x = (i - 4) * 0.155
        ice.append((Vector((x, -2.39, 1.075)), Vector((0, 0, -1)), 0.038, (.13, .24, .16, .30, .19, .27, .14, .22, .12)[i]))
        if abs(x) > 0.2:
            ice.append((Vector((x, 2.23, 1.13)), Vector((0, 0, -1)), 0.036, (.12, .20, .15, .24, .18, .24, .13, .21, .14)[i]))
    for x in (-0.60, -0.46, -0.30, 0.30, 0.46, 0.60):         # on the tailgate
        ice.append((Vector((x, -2.275, 1.735)), Vector((0, 0, -1)), 0.034, 0.14 + 0.09 * (abs(x) == 0.46)))
    spikes("ice", ice, P.ice, 5)
    # frost crystals breaking out of the roof edge and the rear fenders
    for x, y, z, d, r, h in ((.60, -1.50, 2.36, (.55, -.45, 1), .085, .50), (.70, -1.36, 2.34, (1, -.25, .75), .070, .36), (.47, -1.62, 2.36, (.25, -.9, .9), .065, .34),
                             (.90, -1.98, 1.80, (.60, -.55, 1), .090, .46), (.80, -2.12, 1.76, (.25, -1, .75), .072, .34), (.98, -1.82, 1.76, (1, -.15, .75), .066, .32),
                             (.92, 1.62, 1.86, (.55, .10, 1), .070, .30), (.99, 1.48, 1.80, (1, .0, .75), .055, .22)):
        both(lathe("crystal", [(r * 0.8, -0.05), (r, h * 0.55), (0, h)], P.frost, 5, (x, y, z), d, smooth=0))

    # ---------------------------------------------------------------- trunk --
    tr = [Vector(p) for p in ((0, 1.02, 2.02), (0, 1.36, 2.10), (0, 1.80, 2.08), (0, 2.18, 1.96), (0, 2.40, 1.68), (0, 2.45, 1.34), (0, 2.52, 1.08), (0, 2.70, 0.96), (0, 2.86, 1.04))]
    pts, par = path3(tr, 4)
    rr = line((0, .150), (2, .165), (4, .150), (6, .115), (7, .095), (8, .080))
    pipe("trunk", pts, [rr(t) * (1.0 if i % 2 else 0.84) for i, t in enumerate(par)], lambda i, n: P.second if i % 2 else P.second_lo, n=8, seg=1, smooth=24)
    lathe("nostril", [(0.082, -0.03), (0.090, 0.0), (0.078, 0.02), (0.058, 0.02), (0.05, -0.02), (0, -0.02)], [P.second, P.second, P.second, P.void, P.ice], 10, pts[-1], tuple(pts[-1] - pts[-2]))
    for y in (1.18, 1.62):
        z = 1.96
        lathe("clamp", [(0.185, -0.035), (0.195, -0.02), (0.195, 0.02), (0.185, 0.035)], P.steel, 10, (0, y, 2.075 if y < 1.4 else 2.105), "Y")
    # tusks
    TK = [(0.44, 2.10, 1.28), (0.56, 2.40, 1.13), (0.68, 2.76, 1.06), (0.72, 3.10, 1.18), (0.63, 3.34, 1.46), (0.46, 3.42, 1.76)]
    both(pipe("tusk", TK, [0.125, 0.128, 0.112, 0.088, 0.055, 0.006], P.ivory, n=9, seg=2))
    both(lathe("socket", [(0.150, -0.10), (0.165, 0.0), (0.160, 0.07), (0.128, 0.09)], [P.iron, P.steel, P.steel], 12, (0.475, 2.19, 1.235), (0.35, 1, -0.42)))

    # ----------------------------------------------------------------- face --
    panel("grille", [(-0.62, 1.40), (0.62, 1.40), (0.66, 1.70), (-0.66, 1.70)], 2.13, P.void, P.iron, d=0.06, w=0.035, sink=0.045)
    bars("bar", 1.43, 1.67, [-0.50, -0.36, -0.22, 0.22, 0.36, 0.50], 2.14, P.steel, 0.045, 0.040, vertical=True)
    panel("eye", [(0.66, 1.505), (0.86, 1.535), (0.86, 1.665), (0.66, 1.640)], 2.105, P.ice, P.iron, d=0.075, w=0.020, sink=0.012, pair=True)
    slab("bumper", (-0.86, 0.86), (2.06, 2.26), (1.12, 1.34), P.iron, 0.03)
    for i in range(4):                                        # roof lights under the forelock
        panel("rooflamp", [(p[0] + (i - 1.5) * 0.30, p[1] + 2.60) for p in rect(0.22, 0.12)], 0.36, P.ice, P.black, d=0.10, w=0.014, sink=0.01)
    seam(s, [(0.70, 2.06), (0.76, 1.08)], "Z", w=0.016, name="gap")

    # ----------------------------------------------------------------- side --
    seam(s, [(0.02, 1.86), (0.02, 1.24), (0.86, 1.24), (0.92, 1.50), (0.90, 1.86)], "X", w=0.015, name="gap")
    seam(s, [(-0.90, 1.86), (-0.90, 1.50), (-0.80, 1.24), (-0.04, 1.24)], "X", w=0.015, name="gap")
    for y in (0.10, -0.80):
        slab("handle", (0.985, 1.025), (y, y + 0.20), (1.66, 1.70), P.steel, pair=True)
    seam(s, [(-0.90, 1.485), (0.92, 1.485)], "X", w=0.040, m=P.ice, lift=0.005, name="glow")
    # ear-like mirrors
    for o in ears((0.0, 0.0, 0.0), 0.34, 0.12, 0.42, lean=(0, 0), m=P.second, inner=P.second_lo, tipm=P.second):
        pass
    es = objs("ear")
    # the pair was made around x = 0: keep one set, lay it sideways, then mirror it
    for o in es[1::2]:
        bpy.data.objects.remove(o, do_unlink=True)
    for o in es[0::2]:
        place([o], rot=(0, 98, 0))
        place([o], move=(0.90, 0.78, 2.16))
        both(o)
    both(pipe("earfoot", [(0.80, 0.74, 2.05), (0.95, 0.75, 2.14)], 0.035, P.iron, n=5, caps=False))

    # ---------------------------------------------------------------- back --
    panel("gate", [(-0.72, 1.28), (0.72, 1.28), (0.74, 1.76), (-0.74, 1.76)], 2.225, P.paint, P.paint, d=0.035, w=0.024, sink=0.012, axis="-Y")
    slab("handle", (-0.14, 0.14), (-2.285, -2.24), (1.64, 1.68), P.steel)
    panel("lampr", [(0.755, 1.34), (0.875, 1.34), (0.875, 1.72), (0.755, 1.72)], 2.225, P.tail, P.iron, d=0.050, w=0.016, sink=0.010, axis="-Y", pair=True)
    slab("bumper", (-0.92, 0.92), (-2.42, -2.20), (1.06, 1.24), P.iron, 0.03)
    plate((0, -2.265, 1.47), "-Y", w=0.52)

    # everything so far sits on tall springs
    place(objs(), move=(0, 0, 0.15))
    # ------------------------------------------------------------- chassis --
    both(slab("rail", (0.34, 0.46), (-2.10, 2.10), (1.04, 1.20), P.iron))
    for y in (FY, RY):
        pipe("axle", [(-0.95, y, R), (0.95, y, R)], 0.085, P.gun, n=8, caps=False)
        lathe("axle", [(0.10, -0.20), (0.22, -0.10), (0.22, 0.10), (0.10, 0.20)], P.iron, 10, (0, y, R), "Y", smooth=50)
        sg = 1 if y > 0 else -1
        both(pipe("link", [(0.62, y, R - 0.04), (0.40, y - sg * 1.10, 1.02)], 0.042, P.steel, n=6, caps=False))
        both(pipe("link", [(0.20, y, R + 0.16), (0.40, y - sg * 0.70, 1.08)], 0.036, P.steel, n=6, caps=False))
        for o in spring((0.50, y - sg * 0.16, 1.62), (0.60, y - sg * 0.02, R + 0.10), 0.098, 5, m=P.ice, rod=P.steel, n=5):
            both(o)
    pipe("shaft", [(0, FY, R + 0.02), (0, 0.15, 1.02), (0, -0.15, 1.02), (0, RY, R + 0.02)], 0.045, P.gun, n=6, seg=1, caps=False)
    slab("gearbox", (-0.18, 0.18), (-0.30, 0.42), (0.84, 1.10), P.gun, 0.03)
    for x in (0.30,):
        tip("tip", (x, -2.46, 1.00), 0.080, 0.4, pair=True, n=10)

    top = Surface(*objs("cabin")).hit("Z", 0, -0.42)[0].z
    pad((0, -0.42, top - 0.004), 0.16, 0.036)
    c.axle("monster", FY, 1.02, R, 0.60, True)
    c.axle("monster", RY, 1.02, R, 0.60)
    c.spots("exhaust", (0.30, -2.48, 1.00))
    c.spots("head", (0.76, 2.19, 1.735), (0.45, 0.47, 2.75), (0.15, 0.47, 2.75))
    c.spots("tail", (0.815, -2.29, 1.68))
    c.mount, c.muzzle = (0, -0.42, top + 0.032), (0, 2.95, 1.40)
