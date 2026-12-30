"""Rhino (epic, tank): armoured cash-in-transit truck — flat plates, slit windows, steel horn, plough."""
from kit import *


def build(c):
    FY, RY, R = 1.42, -1.42, 0.52
    ang = math.atan2(0.21, 0.70)                              # lean of the upper walls
    WN = Vector((math.cos(ang), 0, math.sin(ang)))
    # ---------------------------------------------------------------- shell --
    shell = skin("shell", [-2.28, -2.16, -1.42, -0.6, 0.30, 0.64, 1.02, 1.42, 1.95, 2.12, 2.24], [
        (0, 0.46),
        (0.80, 0.47),
        (line((-2.28, .90), (-2.1, .96), (1.9, .96), (2.24, .84)), 0.56, 0.02),
        (line((-2.28, .935), (-2.1, .99), (1.65, .99), (2.24, .865)), 0.80, 0.012),
        (line((-2.28, 1.00), (-2.1, 1.05), (1.4, 1.05), (2.24, .90)), line((-2.28, 1.30), (1.02, 1.30), (2.24, 1.06)), 0.035),
        (line((-2.28, .80), (-2.1, .84), (.64, .84), (1.02, .93), (2.24, .76)), line((-2.28, 1.97), (-2.1, 2.00), (.64, 2.00), (1.02, 1.40), (2.24, 1.13)), 0.045),
        (0, line((-2.28, 2.00), (-2.1, 2.045), (.64, 2.045), (1.02, 1.445), (2.24, 1.175))),
    ], [P.under, P.under, P.paint_lo, P.paint, P.paint, P.paint], ends=(0.035, 0.04), smooth=24)
    # warning belt: yellow between two black lines, diving to the lamps
    for z0, z1, m in ((1.145, 1.275, P.black), (1.162, 1.258, P.second)):
        repaint(shell, [(-2.4, z0), (0.98, z0), (0.98, z1), (-2.4, z1)], m, "X", only=[P.paint, P.black])
        repaint(shell, [(0.98, z0), (2.4, z0 - 0.20), (2.4, z1 - 0.20), (0.98, z1)], m, "X", only=[P.paint, P.black])
    for y in (FY, RY):
        arch(shell, y, R, 0.60, 0.52)
    s = Surface(shell)

    # angular fenders
    fp = [(0.0, 0.92, 2), (0.0, 1.085, 2), (0.02, 1.10, 2.3), (0.085, 1.10, 4.5), (0.115, 1.075, 5), (0.140, 0.93, 6), (0.10, 0.80, 6), (-0.02, 0.76, 5)]
    flare("flare", FY, R, 0.595, fp, a=(-8, 188), n=12, inner=P.void, smooth=24)
    flare("flare", RY, R, 0.595, fp, a=(-8, 188), n=12, inner=P.void, smooth=24)

    # ------------------------------------------------- cargo box and roof --
    hexa("box", [(-0.80, -2.10, 2.02), (0.80, -2.10, 2.02), (0.80, 0.24, 2.02), (-0.80, 0.24, 2.02)],
         [(-0.72, -2.02, 2.15), (0.72, -2.02, 2.15), (0.72, 0.08, 2.15), (-0.72, 0.08, 2.15)], P.paint, 0.022)
    pad((0, -0.80, 2.15), 0.30, 0.06)
    studs("rivet", [(Vector((0.40 * math.cos(a), -0.80 + 0.40 * math.sin(a), 2.15)), (0, 0, 1)) for a in [i * math.pi / 5 for i in range(10)]], 0.020, 0.014)
    both(lathe("beacon", [(0.055, 0), (0.05, 0.075), (0, 0.095)], [P.amber, P.amber], 10, (0.60, 0.40, 2.045), "Z"))
    lathe("ring", [(0.43, 0.0), (0.425, 0.022), (0.345, 0.022)], [P.second, P.second], 20, (0, -0.80, 2.148), "Z", smooth=30)
    hazard("stripe", (-0.755, -2.06, 2.085), (0.755, -2.06, 2.085), (0, 0.047, 0.076), 14, (0, -0.8, 0.5), lift=0.005)
    hazard("stripe", (-0.62, -1.86, 2.150), (0.62, -1.86, 2.150), (0, 0.16, 0), 10, (0, 0, 1), lift=0.005)
    for x in (-0.42, 0.42):
        slab("roofrib", (x - 0.03, x + 0.03), (-1.60, -1.30), (2.14, 2.165), P.paint_lo)

    # ------------------------------------------------------------- windows --
    wa = math.atan2(0.38, 0.60)                               # the windscreen leans back
    F = tilt((0, math.cos(wa), math.sin(wa)))
    mid = Vector((0, 0.83, 1.72))
    panel("screen", [(-0.80, -0.27), (0.80, -0.27), (0.72, 0.27), (-0.72, 0.27)], mid - F[2] * 0.01, P.paint, P.paint, d=0.045, w=0.0, axis=F, smooth=24)
    for sx in (1, -1):
        panel("glass", [(sx * x, z) for x, z in ((0.07, -0.13), (0.68, -0.13), (0.62, 0.12), (0.07, 0.12))], mid + F[2] * 0.025, P.glass, P.black, d=0.03, w=0.03, sink=0.022, axis=F)
    studs("rivet", [(mid + F[0] * u + F[1] * v + F[2] * 0.035, F[2]) for v in (-0.21, 0.20) for u in (-0.70, -0.42, -0.14, 0.14, 0.42, 0.70)], 0.018, 0.013)
    slab("sill", (-0.80, 0.80), (0.60, 0.70), (1.985, 2.035), P.paint_lo, 0.012)
    S = (Vector((0, 1, 0)), Vector((-WN.z, 0, WN.x)), WN)
    wall = lambda y, z: Vector((1.05 - (z - 1.30) * 0.21 / 0.70, y, z))
    # armour sheets on the walls: door, two cargo plates
    for y0, y1 in ((-0.42, 0.52), (-1.26, -0.50), (-2.06, -1.34)):
        ym, hw = (y0 + y1) / 2, (y1 - y0) / 2
        top = 0.29
        ol = [(-hw, -0.30), (hw, -0.30), (hw - (0.16 if y1 > 0 else 0), top), (-hw, top)]
        panel("sheet", ol, wall(ym, 1.655) - WN * 0.004, P.paint, P.paint, d=0.042, w=0.014, sink=-0.006, axis=S, pair=True, smooth=24)
        rv = [(-hw + .05, -.25), (0, -.25), (hw - .05, -.25), (-hw + .05, top - .05), (0, top - .05), (hw - (.20 if y1 > 0 else .05), top - .05)]
        both(studs("rivet", [(wall(ym, 1.655) + S[0] * u + S[1] * v + WN * 0.042, WN) for u, v in rv], 0.018, 0.013))
    panel("glass", [(-0.27, -0.09), (0.25, -0.09), (0.19, 0.10), (-0.27, 0.10)], wall(0.05, 1.70) + WN * 0.034, P.glass, P.black, d=0.03, w=0.028, sink=0.020, axis=S, pair=True)
    panel("glass", rect(0.34, 0.12), wall(-0.88, 1.74) + WN * 0.034, P.glass, P.black, d=0.03, w=0.026, sink=0.020, axis=S, pair=True)
    for y in (-0.88, 0.05):                                   # gun ports
        both(lathe("port", [(0.06, -0.01), (0.052, 0.03), (0.028, 0.03), (0, 0.02)], [P.steel, P.steel, P.void], 8, wall(y, 1.475) + WN * 0.036, tuple(WN)))
    # grilled intake on the last plate
    panel("vent", rect(0.40, 0.26), wall(-1.70, 1.68) + WN * 0.036, P.void, P.black, d=0.02, w=0.02, sink=0.016, axis=S, pair=True)
    for i in range(4):
        q = wall(-1.70, 1.68) + S[1] * (-0.082 + i * 0.055) + WN * 0.05
        o = box("slat", (0.012, 0.37, 0.03), q, P.paint_lo)
        o.rotation_euler = (0, -ang + 0.5, 0)
        both(o)

    # ---------------------------------------------------------- lower side --
    seam(s, [(0.46, 1.27), (0.46, 0.60), (-0.44, 0.60), (-0.44, 1.27)], "X", w=0.016, name="gap")
    slab("handle", (1.035, 1.075), (-0.36, -0.14), (1.10, 1.145), P.black, 0.008, pair=True)
    for z in (0.78, 1.12):
        slab("hinge", (1.00, 1.055), (0.42, 0.52), (z, z + 0.09), P.steel, pair=True)
    hexa_step = hexa("step", [(0.80, -0.74, 0.34), (1.06, -0.74, 0.34), (1.06, 0.74, 0.34), (0.80, 0.74, 0.34)],
                     [(0.80, -0.74, 0.50), (1.09, -0.74, 0.47), (1.09, 0.74, 0.47), (0.80, 0.74, 0.50)], P.iron, 0.014)
    both(hexa_step)
    hazard("stripe", (1.083, -0.72, 0.355), (1.083, 0.72, 0.355), (0.022, 0, 0.10), 14, (1, 0, -0.2), pair=True)
    both(slab("mirrorarm", (0.98, 1.22), (0.66, 0.69), (1.50, 1.53), P.black))
    mirrors((1.22, 0.68, 1.62), (0.10, 0.10, 0.30), m=P.paint_lo, foot=(1.0, 0.72, 1.46))

    # --------------------------------------------------------------- nose --
    ha = math.atan2(0.27, 1.22)                               # slope of the hood
    H = tilt((0, math.sin(ha), math.cos(ha)), (0, 1, 0))
    hz = lambda y: 1.445 - (y - 1.02) * 0.27 / 1.22
    panel("hood", [(-0.66, -0.44), (0.66, -0.44), (0.58, 0.44), (-0.58, 0.44)], (0, 1.60, hz(1.60) - 0.02), P.paint, P.paint, d=0.05, w=0.016, sink=-0.006, axis=(Vector((1, 0, 0)), Vector((0, math.cos(ha), -math.sin(ha))), Vector((0, math.sin(ha), math.cos(ha)))), smooth=24)
    studs("rivet", [((x, y, hz(y) + 0.036), (0, 0.2, 1)) for x in (-0.55, 0.55) for y in (1.24, 1.48, 1.72, 1.96)], 0.018, 0.013)
    for sx in (1, -1):
        for i in range(3):
            y = 1.28 + i * 0.09
            wedge("louvre", (0.24, 0.07, 0.014), (sx * 0.32, y, hz(y) + 0.052), P.paint_lo, rot=(0.12, 0, 0))
    # the horns
    pipe("horn", [(0, 1.98, 1.14), (0, 2.10, 1.40), (0, 2.27, 1.66), (0, 2.52, 1.93), (0, 2.62, 2.16)], [0.185, 0.155, 0.115, 0.055, 0.006], lambda i, k: P.gun if i < 3 else P.bright, n=12, seg=3)
    lathe("collar", [(0.26, -0.08), (0.25, 0.015), (0.20, 0.05), (0.17, 0.05)], [P.iron, P.iron, P.iron], 12, (0, 1.99, 1.235), (0, 0.30, 1))
    pipe("horn", [(0, 1.50, 1.26), (0, 1.55, 1.46), (0, 1.66, 1.66), (0, 1.76, 1.80)], [0.115, 0.090, 0.050, 0.005], lambda i, k: P.gun if i < 2 else P.bright, n=10, seg=3)
    lathe("collar", [(0.165, -0.05), (0.155, 0.02), (0.11, 0.045)], [P.iron, P.iron], 10, (0, 1.50, 1.365), (0, 0.22, 1))
    # face
    panel("grille", [(-0.50, 0.82), (0.50, 0.82), (0.56, 1.06), (-0.56, 1.06)], 2.215, P.void, P.iron, d=0.05, w=0.03, sink=0.03)
    bars("bar", 0.85, 1.03, [-0.40, -0.24, -0.08, 0.08, 0.24, 0.40], 2.23, P.steel, 0.045, 0.045, vertical=True)
    panel("eye", [(0.60, 0.86), (0.83, 0.86), (0.83, 1.00), (0.60, 1.05)], 2.20, P.head, P.iron, d=0.06, w=0.022, sink=0.012, pair=True)
    # plough
    pl = mirrored([(1.12, 2.16), (0.10, 2.56), (0, 2.56)])
    sweep("plough", pl, [(0.0, 0.16), (0.16, 0.14), (0.06, 0.34), (0.035, 0.52), (0.09, 0.72), (0.0, 0.76), (-0.04, 0.5)], [P.steel, P.steel, P.steel, P.steel, P.iron, P.iron, P.iron], smooth=30)
    d = Vector((1.02, -0.40, 0)).normalized()
    nn = Vector((0.40, 1.02, 0)).normalized()
    a, b = Vector((0.10, 2.56, 0)) + nn * 0.052, Vector((1.12, 2.16, 0)) + nn * 0.052
    hazard("stripe", a + Vector((0, 0, 0.555)), b + Vector((0, 0, 0.555)), nn * 0.036 + Vector((0, 0, 0.145)), 9, nn, pair=True, lift=0.008)
    both(slab("arm", (0.52, 0.64), (1.95, 2.40), (0.44, 0.54), P.iron))

    # ---------------------------------------------------------------- rear --
    B = lambda x, z: Vector((x, -2.28, z))
    for sx in (1, -1):
        panel("door", [(sx * x, z) for x, z in ((0.025, 0.66), (0.80, 0.66), (0.86, 1.28), (0.70, 1.90), (0.025, 1.90))], 2.27, P.paint, P.paint, d=0.045, w=0.014, sink=-0.006, axis="-Y", smooth=24)
        panel("glass", [(sx * x, z) for x, z in ((0.14, 1.58), (0.58, 1.58), (0.55, 1.72), (0.14, 1.72))], 2.31, P.glass, P.black, d=0.03, w=0.028, sink=0.02, axis="-Y")
        for z in (0.80, 1.62):
            slab("hinge", (sx * 0.80 - 0.07, sx * 0.80 + 0.07), (-2.345, -2.30), (z, z + 0.09), P.steel)
        slab("bolt", (sx * 0.10 - 0.018, sx * 0.10 + 0.018), (-2.365, -2.31), (0.84, 1.50), P.steel)
        slab("bolt", (sx * 0.10 - 0.05, sx * 0.10 + 0.05), (-2.385, -2.33), (1.12, 1.18), P.iron)
        panel("lampr", [(sx * x, z) for x, z in ((0.66, 0.98), (0.80, 0.98), (0.83, 1.22), (0.66, 1.22))], 2.32, P.tail, P.iron, d=0.05, w=0.02, sink=0.014, axis="-Y")
        slab("cage", (sx * 0.74 - 0.10, sx * 0.74 + 0.10), (-2.385, -2.365), (1.06, 1.08), P.iron)
        slab("cage", (sx * 0.74 - 0.10, sx * 0.74 + 0.10), (-2.385, -2.365), (1.135, 1.155), P.iron)
    studs("rivet", [(B(sx * x, z) + Vector((0, -0.05, 0)), (0, -1, 0)) for sx in (1, -1) for x, z in ((.25, .72), (.5, .72), (.25, 1.84), (.5, 1.84), (.74, .74), (.25, 1.36), (.50, 1.36))], 0.018, 0.013)
    slab("bumper", (-1.02, 1.02), (-2.52, -2.24), (0.40, 0.60), P.iron, 0.025)
    hazard("stripe", (-1.0, -2.52, 0.425), (1.0, -2.52, 0.425), (0, 0, 0.15), 16, (0, -1, 0))
    plate((0, -2.325, 0.760), w=0.44)
    tip("tip", (0.72, -2.46, 0.37), 0.065, 0.3, pair=True)

    c.axle("armor", FY, 0.905, R, 0.38, True)
    c.axle("armor", RY, 0.905, R, 0.38)
    c.spots("exhaust", (0.72, -2.48, 0.37))
    c.spots("head", (0.715, 2.27, 0.94))
    c.spots("tail", (0.74, -2.38, 1.10))
    c.mount, c.muzzle = (0, -0.80, 2.21), (0, 2.66, 0.90)
