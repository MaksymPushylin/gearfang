"""The night dock where a container with a new car is opened: camera at (0, -9, 2.2), looks at +Y."""
from rocks import *

BAKE_ALL = dict(ao_dist=1.6)
BAKE = {"box": dict(ao_dist=2.2, ao_min=0.25), "door_l": dict(ao_dist=0.5, ground=False), "door_r": dict(ao_dist=0.5, ground=False), "floor": dict(ground=False), "hook": dict(ao_dist=0.5, ground=False)}
POINTS = {"box": {"door_l": [(-1.6, -3.25, 0)], "door_r": [(1.6, -3.25, 0)], "car": [(0, 0.1, 0.17)], "light": [(0, 2.6, 1.7)]}}
X, Y, Z = 1.6, 3.25, 3.2                                                  # half width, half depth, height of the box


def pal():
    M = lambda n, c, r=0.75, **k: mat("d_" + n, c, k.pop("metal", 0.0), r, **k)
    return dict(
        main=mat("d_main", "#ffffff", 0, 0.42, paint=MAIN), main2=mat("d_main2", "#cfcfcf", 0, 0.45, paint=MAIN), main3=mat("d_main3", "#a8a8a8", 0, 0.5, paint=MAIN), sec=mat("d_sec", "#ffffff", 0, 0.45, paint=SECOND),
        in1=M("in1", "#333c4a", 0.6), in2=M("in2", "#28303c", 0.6), infl=M("infl", "#232a34", 0.45), rib=M("rib", "#414c5c", 0.55), panel=M("panel", "#fff6e6", 0.5, emit=1.0), glow=M("glow", "#ffd9a0", 0.5, emit=0.8), led=M("led", "#cfe6ff", 0.4, emit=0.9),
        ink=M("ink", "#171c24", 0.6), rub=M("rub", "#1f232b", 0.95), steel=M("steel", "#98a3b0", 0.38, metal=0.6), steel2=M("steel2", "#5a6573", 0.5, metal=0.5), must=M("must", "#dda12c", 0.6), white=M("white", "#d8dade", 0.7), red=M("red", "#c23b2c", 0.5),
        wet=M("wet", "#363e4a", 0.42), wet2=M("wet2", "#313843", 0.38), joint=M("joint", "#232932", 0.8), pud=M("pud", "#27313f", 0.05, metal=0.25), line=M("line", "#b98c2e", 0.6), wline=M("wline", "#8d97a4", 0.6),
        sh1=M("sh1", "#2f3641", 0.45), sh2=M("sh2", "#272d37", 0.5), sh3=M("sh3", "#1f242d", 0.55))


def box_(c):
    g = Geo("box")
    m, f, k3 = c["main"], c["main2"], c["main3"]
    p, t = .17, .10                                                      # post width, wall thickness
    def corr(s, n):                                                      # long sides, corrugated
        w = (2 * Y - 2 * p) / n
        for i in range(n):
            y = -Y + p + i * w; q = [(y, X - .02), (y + .40 * w, X - .02), (y + .52 * w, X - .09), (y + .88 * w, X - .09), (y + w, X - .02)]
            for a, b in zip(q, q[1:]):
                mm = k3 if a[1] < X - .05 and b[1] < X - .05 else m
                g.face([(s * a[1], a[0], .18), (s * b[1], b[0], .18), (s * b[1], b[0], 1.05), (s * a[1], a[0], 1.05)], mm, (s, 0, 0))
                g.face([(s * a[1], a[0], 1.05), (s * b[1], b[0], 1.05), (s * b[1], b[0], 1.35), (s * a[1], a[0], 1.35)], c["sec"], (s, 0, 0))
                g.face([(s * a[1], a[0], 1.35), (s * b[1], b[0], 1.35), (s * b[1], b[0], Z - .16), (s * a[1], a[0], Z - .16)], mm, (s, 0, 0))
    for s in (-1, 1):
        corr(s, 9)
        for z0, z1 in ((0, .18), (Z - .16, Z)): g.block(*sorted((s * X, s * (X - .12))), -Y, Y, z0, z1, f, skip="yY" + ("x" if s > 0 else "X"))
        for e in (-1, 1): g.block(*sorted((s * X, s * (X - p))), *sorted((e * Y, e * (Y - p))), .18, Z - .16, f, skip="zZ")
        for e in (-1, 1):
            for z in (.09, Z - .09): g.block(*sorted((s * (X + .015), s * (X - .19))), *sorted((e * (Y + .015), e * (Y - .19))), z - .09, z + .09, c["steel2"], skip="", b=0)
    # back wall, roof with shallow ribs, belly
    n = 5; w = (2 * X - 2 * p) / n
    for i in range(n):
        x = -X + p + i * w; q = [(x, Y - .02), (x + .4 * w, Y - .02), (x + .52 * w, Y - .09), (x + .88 * w, Y - .09), (x + w, Y - .02)]
        for a, b in zip(q, q[1:]): g.face([(a[0], a[1], .18), (b[0], b[1], .18), (b[0], b[1], Z - .16), (a[0], a[1], Z - .16)], k3 if a[1] < Y - .05 and b[1] < Y - .05 else m, "+Y")
    for z0, z1 in ((0, .18), (Z - .16, Z)): g.block(-X, X, Y - .12, Y, z0, z1, f, skip="xXy")
    g.face([(-X, -Y, Z), (X, -Y, Z), (X, Y, Z), (-X, Y, Z)], m, "+Z")
    for i in range(6): y = -Y + .55 + i * 1.08; g.block(-X + .2, X - .2, y - .10, y + .10, Z, Z + .025, f, skip="z")
    g.face([(-X, -Y, .02), (X, -Y, .02), (X, Y, .02), (-X, Y, .02)], c["ink"], "-Z")
    # front frame with a rubber lip
    g.block(-X, X, -Y, -Y + p, 0, .16, f, skip="xXz", Z=c["steel2"]); g.block(-X, X, -Y, -Y + p, Z - .18, Z, f, skip="xX")
    for s in (-1, 1): g.block(*sorted((s * (X - p), s * (X - p - .03))), -Y + .03, -Y + .12, .16, Z - .18, c["rub"], skip="zZ")
    g.block(-X + p, X - p, -Y + .03, -Y + .12, Z - .21, Z - .18, c["rub"], skip="Z")
    # inside: panels between ribs, clean floor, light at the far wall
    xi, zi, zf, yb = X - p - .03, Z - .21, .16, Y - .16
    ys = [-Y + .1 + (yb + Y - .1) * i / 6 for i in range(7)]
    for a, b in zip(ys, ys[1:]):
        i = ys.index(a)
        for s in (-1, 1):
            for z0, z1, mm in ((zf, 1.05, "in2"), (1.05, zi, "in1")): g.face([(s * xi, a, z0), (s * xi, b, z0), (s * xi, b, z1), (s * xi, a, z1)], c[mm], (-s, 0, 0))
            g.block(*sorted((s * xi, s * (xi - .05))), a - .045 if i else a, a + .045, zf, zi, c["rib"], skip="zZ" + ("X" if s > 0 else "x"))
            g.panel((s * (xi - .012), (a + b) / 2, zf + .06), b - a - .12, .035, c["led"], (-s, 0, 0))                                # guide lights by the floor
        g.face([(-xi, a, zf), (0, a, zf), (0, b, zf), (-xi, b, zf)], c["infl"], "+Z"); g.face([(0, a, zf), (xi, a, zf), (xi, b, zf), (0, b, zf)], c["infl"], "+Z")
        g.face([(-xi, a, zi), (xi, a, zi), (xi, b, zi), (-xi, b, zi)], c["in2"], "-Z"); g.block(-xi, xi, a - .045 if i else a, a + .045, zi - .05, zi, c["rib"], skip="xXZ")
    g.face([(-xi, yb, zf), (xi, yb, zf), (xi, yb, zi), (-xi, yb, zi)], c["in2"], "-Y")
    g.plate(rounded(-1.12, 1.12, .62, 2.62, .22, 3), yb - .07, yb, c["rib"], "XZ", front="none", back=None)
    o = rounded(-1.12, 1.12, .62, 2.62, .22, 3); i1, i2, i3 = inset(o, .07), inset(o, .13), rounded(-.84, .84, .90, 2.34, .06, 3)
    def ringf(a, b, mm, y):
        for i in range(len(a)): j = (i + 1) % len(a); g.face([(a[i][0], y, a[i][1]), (a[j][0], y, a[j][1]), (b[j][0], y, b[j][1]), (b[i][0], y, b[i][1])], mm, "-Y")
    ringf(o, i1, c["rib"], yb - .07); ringf(i1, i2, c["ink"], yb - .07); ringf(i2, i3, c["glow"], yb - .072); g.face([(x, yb - .074, z) for x, z in i3], c["panel"], "-Y")
    g.panel((0, (ys[0] + yb) / 2, zi - .055), .10, yb - ys[0] - .3, c["glow"], "-Z")                                                      # one lamp line above
    for x in (-.55, .55): g.panel((x, (-Y + yb) / 2, zf + .004), .06, 6.0, c["steel2"], "+Z")
    # a caged lamp over the doors
    g.block(-.16, .16, -Y - .10, -Y, Z - .02, Z + .12, c["steel2"], skip="Y"); g.panel((0, -Y - .102, Z + .05), .24, .08, c["glow"], "-Y")
    return [g.done()]


def door(c, s):
    """s = 1: the left leaf, it runs from the hinge at x = 0 to x = +1.59; s = -1: its mirror."""
    g = Geo("door")
    W, z0, z1, T = 1.585, .14, Z - .10, .095
    m, f, k3 = c["main"], c["main2"], c["main3"]
    S = lambda a, b: sorted((s * a, s * b))
    # frame and five pressed panels with sloping edges
    fr, h = .13, (z1 - z0 - .13 * 2) / 5
    g.block(*S(.03, fr), -T, 0, z0, z1, f, skip=""); g.block(*S(W - fr, W), -T, 0, z0, z1, f, skip="")
    g.block(*S(fr, W - fr), -T, 0, z0, z0 + fr, f, skip="xX"); g.block(*S(fr, W - fr), -T, 0, z1 - fr, z1, f, skip="xX")
    for i in range(5):
        a, b = z0 + fr + i * h, z0 + fr + (i + 1) * h; mm = c["sec"] if i == 1 else m
        prof = [(a, -T + .01), (a + h * .16, -T + .055), (b - h * .16, -T + .055), (b, -T + .01)]
        for (za, ya), (zb, yb_) in zip(prof, prof[1:]):
            g.face([(s * fr, ya, za), (s * (W - fr), ya, za), (s * (W - fr), yb_, zb), (s * fr, yb_, zb)], (k3 if ya > -T + .05 and yb_ > -T + .05 else m) if mm is m else mm, (0, -1, 0))
        for x, d in ((fr, 1), (W - fr, -1)): g.face([(s * x, -T + .01, a), (s * x, -T + .055, a + h * .16), (s * x, -T + .055, b - h * .16), (s * x, -T + .01, b)], f, (s * d, 0, 0))
    # inner side: dark lining with ribs and a rubber lip
    g.face([(s * .16, -.004 + .008, z0 + .10), (s * (W - .10), .004, z0 + .10), (s * (W - .10), .004, z1 - .10), (s * .16, .004, z1 - .10)], c["in1"], "+Y")
    for i in range(1, 4): z = z0 + (z1 - z0) * i / 4; g.block(*S(.18, W - .12), 0, .028, z - .035, z + .035, c["rib"], skip="y")
    for x0, x1, a, b in ((.13, .17, z0 + .05, z1 - .05), (W - .10, W - .06, z0 + .05, z1 - .05)): g.block(*S(x0, x1), 0, .03, a, b, c["rub"], skip="y")
    # two lock bars with cams, guides and handles
    for x, hx in ((.52, 1), (1.14, -1)):
        g.lathe([(.030, z0 - .10), (.030, z1 + .06)], 7, c["steel"], at=(s * x, -T - .035, 0), caps="ab")
        for z in (z0 + .22, (z0 + z1) / 2 + .32, z1 - .22): g.block(*S(x - .065, x + .065), -T - .075, -T, z - .04, z + .04, c["steel2"], skip="Y")
        for z, d in ((z0 - .07, 1), (z1 + .03, -1)): g.block(*S(x - .05, x + .05), -T - .09, -T + .02, z - .035, z + .035, c["steel2"], skip="")
        zz = 1.22 + (.10 if hx < 0 else 0)
        g.block(*S(x, x + hx * .40) if hx > 0 else S(x - .40, x), -T - .075, -T - .045, zz - .022, zz + .022, c["steel"], skip="")
        g.block(*S(x + hx * .36 - .045, x + hx * .36 + .045), -T - .09, -T, zz - .06, zz + .06, c["must"], skip="Y")
    for z in (z0 + .30, z0 + 1.10, z1 - 1.05, z1 - .28):                 # hinges
        g.lathe([(.036, -.10), (.036, .10)], 6, c["steel2"], at=(s * .012, -T * .5 - .03, z), caps="ab"); g.block(*S(.02, .20), -T - .018, -T, z - .055, z + .055, c["steel2"], skip="Y")
    if s < 0: g.panel((s * .33, -T + .049, 2.18), .24, .30, c["white"], "-Y"); g.panel((s * .33, -T + .046, 2.24), .16, .05, c["ink"], "-Y"); g.panel((s * .33, -T + .046, 2.13), .16, .10, c["steel2"], "-Y")
    else: g.face([(s * .33 + .15 * math.cos(TAU * i / 3 + math.pi / 2), -T + .049, 2.16 + .15 * math.sin(TAU * i / 3 + math.pi / 2)) for i in range(3)], c["must"], "-Y"); g.panel((s * .33, -T + .046, 2.17), .025, .10, c["ink"], "-Y")
    g.block(*S(W - .012, W + .012), -T + .012, -.02, z0, z1, c["rub"], skip="")
    return [g.done()]


def floor(c):
    """40 x 40 m of wet concrete; the box stands at the origin and has its shade painted in."""
    g = Geo("floor")
    q = rng(12)
    F = lambda x0, x1, y0, y1, m, z=.004: g.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], c[m], "+Z")
    for i in range(8):
        for j in range(8): F(-20 + i * 5, -15 + i * 5, -20 + j * 5, -15 + j * 5, "wet" if (i + j) % 2 else "wet2", 0)
    for i in range(1, 8): F(-20 + i * 5 - .025, -20 + i * 5 + .025, -20, 20, "joint", .003); F(-20, 20, -20 + i * 5 - .025, -20 + i * 5 + .025, "joint", .003)
    for x, y, r, sd, k in ((-4.6, -4.9, 1.25, 3, .6), (3.6, -5.6, 1.6, 5, .5), (6.9, -1.2, 1.3, 8, .8), (-7.8, 1.5, 1.7, 11, .7), (.6, -7.7, .9, 14, .45), (9.6, 6.0, 2.0, 17, .6), (-3.6, 7.8, 1.5, 20, .6), (-11.5, -5.5, 1.8, 23, .7)):
        g.face([(x + p[0], y + p[1], .006) for p in ring(12, r, 0, sd, .20, k)], c["pud"], "+Z")
    # shade under the box, three soft steps
    for d, m, z in ((.75, "sh1", .0075), (.42, "sh2", .0085), (.16, "sh3", .0095)):
        o = chamfered(-X - d, X + d, -Y - d, Y + d, d * .8 + .05); g.face([(x, y, z) for x, y in o], c[m], "+Z")
    # parking frame: corner brackets, hazard strip at the mouth, arrows towards the camera
    for s in (-1, 1):
        for e in (-1, 1): x, y = s * 2.75, e * 4.35; F(*sorted((x, x - s * 1.1)), *sorted((y, y - e * .14)), "line", .011); F(*sorted((x, x - s * .14)), *sorted((y, y - e * 1.1)), "line", .011)
        F(*sorted((s * 4.6, s * 4.72)), -20, 20, "wline", .011)
        for k in range(8): F(*sorted((s * 4.85, s * 5.25)), -8.6 + k * 1.1, -8.05 + k * 1.1, "wline", .011)
    n = 14
    for i in range(n):
        x = -2.55 + 5.1 * i / n; g.face([(x, -5.15, .011), (x + .19, -5.15, .011), (x + .19 + .20, -4.72, .011), (x + .20, -4.72, .011)], c["line"], "+Z")
    for k in range(2):
        y = -6.0 - k * 1.0
        for s in (-1, 1): g.face([(0, y - .55, .011), (s * .62, y, .011), (s * .62, y + .30, .011), (0, y - .25, .011)], c["line"], "+Z")
    # crane rails behind, a drain in front
    for y in (9.2, 13.4): F(-20, 20, y - .16, y + .16, "joint", .011); g.block(-20, 20, y - .035, y + .035, 0, .06, c["steel"], skip="z")
    F(-2.9, 2.9, -8.75, -8.45, "ink", .011)
    for i in range(20): F(-2.85 + i * .29, -2.72 + i * .29, -8.72, -8.48, "steel2", .014)
    for s in (-1, 1): g.face([(s * 20, -20, 0), (s * 20, 20, 0), (s * 20, 20, -.6), (s * 20, -20, -.6)], c["joint"], (s, 0, 0)); g.face([(-20, s * 20, 0), (20, s * 20, 0), (20, s * 20, -.6), (-20, s * 20, -.6)], c["joint"], (0, s, 0))
    return [g.done()]


def hook(c):
    """The lowest point of the hook is at z = 0, the chains end at z = 10."""
    g = Geo("hook", 34)
    # J-shaped hook with a safety latch
    pts = [(-.30, 0, .43), (-.315, 0, .30), (-.25, 0, .17), (-.10, 0, .085), (.07, 0, .10), (.20, 0, .22), (.225, 0, .38), (.14, 0, .53), (.0, 0, .64), (0, 0, .86)]
    pipe(g, pts, [.035, .06, .085, .10, .105, .10, .085, .07, .065, .065], 7, c["must"], tip=False, base=True)
    g.beam((.045, 0, .60), (-.285, 0, .42), .05, .025, c["steel"], up=(0, 1, 0), caps="ab"); g.lathe([(.10, .80), (.13, .83), (.13, .93), (.09, .96)], 9, c["steel2"], caps="ab")
    # block: two cheeks with warning stripes around the pulleys
    o = [(-.34, 1.02), (.34, 1.02), (.40, 1.14), (.40, 1.62), (.26, 1.80), (-.26, 1.80), (-.40, 1.62), (-.40, 1.14)]
    for y0, y1 in ((-.24, -.17), (.17, .24)): g.plate(o, y0, y1, c["red"], "XZ")
    g.block(-.30, .30, -.17, .17, .94, 1.12, c["red"], skip="", b=0)
    for s in (-1, 1):
        for k in range(4):
            x = -.36 + k * .19; g.face([(x, s * .243, 1.16), (x + .095, s * .243, 1.16), (x + .175, s * .243, 1.34), (x + .08, s * .243, 1.34)], c["must"], (0, s, 0))
        g.lathe([(.11, 0), (.11, .035), (0, .045)], 8, c["steel"], at=(0, s * .24, 1.50), axis="Y" if s > 0 else "-Y")
    for y in (-.08, .08): g.lathe([(.33, -.05), (.28, 0), (.33, .05)], 12, c["ink"], at=(0, y, 1.50), axis="Y", caps="ab")
    # chains: every link is turned by a quarter; real rings near the hook, plain bars high above
    for x in (-.29, .29):
        z, i, L, w, t = 1.62, 0, .46, .062, .038
        while z < 9.99:
            d, e = (V(1, 0, 0), V(0, 1, 0)) if i % 2 == 0 else (V(0, 1, 0), V(1, 0, 0))
            a, b = V(x, 0, z), V(x, 0, min(10.0, z + L)); u = V(0, 0, t / 2)
            if i < 5:
                for s in (-1, 1): g.beam(a + d * s * w, b + d * s * w, t, t, c["steel"], up=e)
                for p in (a + u, b - u): g.beam(p - d * (w + t / 2), p + d * (w + t / 2), t, t, c["steel"], caps="ab")
            else: g.beam(a, b, w * 2 + t, t, c["steel"], up=e, caps="b" if b.z > 9.99 else "")
            z += L - .06; i += 1
    return [g.done()]


def build():
    c = pal()
    return {"box": box_(c), "door_l": door(c, 1), "door_r": door(c, -1), "floor": floor(c), "hook": hook(c)}


def scene(pv):
    from p_garage import stand_in
    shots = []
    for i, a in enumerate((0, 118)):
        s = pv.Stage("dock").load("dock")
        s.put("floor"); s.put("box", c="#2f7fe0"); s.put("hook", .0, 0, z=3.9 if i else 3.55)
        s.put("door_l", -1.6, -3.25, -a, c="#2f7fe0"); s.put("door_r", 1.6, -3.25, a, c="#2f7fe0")
        if i:
            stand_in(s, [], (0, .2, .17), 180)
            s.lamp(0, 2.2, 2.4, "#fff0d8", 120, .5); s.lamp(0, -2.4, 2.9, "#fff0d8", 60, .4)
        s.lamp(-7, -7, 6, "#9fc0ff", 500, .5); s.lamp(6, -9, 5, "#ffd2a0", 260, .5)
        p = OUT + "scene_dock_%d.png" % i; shots.append(p)
        s.shot(p, (960, 540), (0, -9, 2.2), (0, 0, 1.75), 26, 24)
    sheet(shots, OUT + "scene_dock.png", 1)
