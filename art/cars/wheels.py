"""Wheel styles: hub in the origin, axle along X, radius 1, width 1, the pretty face at +X.

The game scales y and z by the radius of the wheel and x by its width. Under 700 triangles each.
"""
from kit import *

TAU = 2 * math.pi


def W(r, a, x):
    """Point of a wheel: radius, angle (turns), x."""
    return Vector((x, r * math.cos(a * TAU), r * math.sin(a * TAU)))


def tyre(bead=0.70, n=24, base=1.0, sipes=True, wall=None, line=None):
    """Road tyre. wall: material of a wide ring on the sidewall; line: of a thin one."""
    R = P.rubber
    k = base
    prof = [(0, -0.42), (0.86 * k, -0.5), (0.972 * k, -0.43), (1.0 * k, -0.34), (1.0 * k, 0.34), (0.972 * k, 0.43)]
    ms = [P.void, R, R, P.rubber_hi, R]
    if wall:
        prof += [(0.865 * k, 0.495), (0.745 * k, 0.498), (bead, 0.46)]
        ms += [R, wall, R]
    elif line:
        prof += [(0.885 * k, 0.49), (0.852 * k, 0.495), (bead, 0.46)]
        ms += [R, line, R]
    else:
        prof += [(0.86 * k, 0.5), (bead, 0.46)]
        ms += [R, R]
    r = [lathe("tyre", prof, ms, n, axis="X", smooth=35)]
    if sipes:                                    # one slanted groove on every facet of the tread
        v, f = [], []
        q = k * math.cos(math.pi / n) + 0.003
        for i in range(n):
            s = 1 if i % 2 else -1
            a, w = (i + 0.5) / n, 0.0032
            j = len(v)
            for x, da in ((0.02, -0.010), (0.33, 0.004)):
                for e in (-w, w):
                    p = W(q / math.cos((da + e) * TAU), a + da + e, s * x)
                    v.append(p)
            f.append((j, j + 1, j + 3, j + 2) if s > 0 else (j, j + 2, j + 3, j + 1))
        o = poly("sipes", v, f, P.void, smooth=10, recalc=False)
        face_out(o)
        r.append(o)
    return r


def face_out(o):
    """Flips faces that look at the axle."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for f in bm.faces:
        c = f.calc_center_median()
        if f.normal.dot(Vector((0, c.y, c.z))) < 0:
            f.normal_flip()
    bm.to_mesh(o.data)
    bm.free()


def lugs(count, r0, r1, x0, x1, w, skew=0.0, m=None, side=(1, -1), shift=0.5, taper=0.8):
    """Tread blocks from x0 to x1 on both halves; w and skew in turns."""
    v, f = [], []
    for s in side:
        for i in range(count):
            a = (i + (shift if s < 0 else 0)) / count
            j = len(v)
            for r, k in ((r0, 1.0), (r1, taper)):
                for x, da in ((x0, 0.0), (x1, skew)):
                    xx = lerp((x0 + x1) / 2, x, k) if x == x1 else x
                    v += [W(r, a + da - w * k / 2, s * xx), W(r, a + da + w * k / 2, s * xx)]
            q = [(4, 5, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3), (0, 4, 5, 1), (2, 3, 7, 6)]
            f += [tuple(j + t for t in (e if s > 0 else e[::-1])) for e in q]
    o = poly("lugs", v, f, m or P.rubber_hi, smooth=20, recalc=False)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    # every block is an open shell: its top must look away from the axle
    seen = set()
    for f0 in bm.faces:
        if f0 in seen:
            continue
        isle, todo = [], [f0]
        seen.add(f0)
        while todo:
            g = todo.pop()
            isle.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen:
                        seen.add(h)
                        todo.append(h)
        t = max(isle, key=lambda g: Vector((0, g.calc_center_median().y, g.calc_center_median().z)).length)
        c = t.calc_center_median()
        if t.normal.dot(Vector((0, c.y, c.z))) < 0:
            for g in isle:
                g.normal_flip()
    bm.to_mesh(o.data)
    bm.free()
    return o


def spokes(count, r0, r1, w0, w1, x0, x1, deep, m, ridge=0.0, phase=0.0, side=None, twist=0.0, bend=None):
    """Spokes from the hub to the rim: w = width in metres of the unit wheel, x = height of the
    face, ridge = how much the middle line stands proud, bend: (radius, x) of a knee."""
    v, f, fm = [], [], []
    st = [(r0, w0, x0)] + ([(bend[0], lerp(w0, w1, 0.5), bend[1])] if bend else []) + [(r1, w1, x1)]
    for i in range(count):
        a = (i + phase) / count
        j = len(v)
        for q, (r, w, x) in enumerate(st):
            t = a + twist * (r - r0) / (r1 - r0)
            c, d = Vector((0, math.cos(t * TAU), math.sin(t * TAU))), Vector((0, -math.sin(t * TAU), math.cos(t * TAU)))
            X = Vector((1, 0, 0))
            v += [c * r - d * w * 0.66 + X * (x - deep), c * r - d * w / 2 + X * x, c * r + X * (x + ridge), c * r + d * w / 2 + X * x, c * r + d * w * 0.66 + X * (x - deep)]
        for q in range(len(st) - 1):
            b = j + 5 * q
            for t in range(4):
                f.append((b + t, b + 5 + t, b + 6 + t, b + 1 + t))
                fm.append(1 if t in (0, 3) else 0)
    o = poly("spokes", v, f, [m, side or m], fm, smooth=24, recalc=False)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    if sum(g.normal.x * g.calc_area() for g in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


def holes(count, r, rr, x, slope, m=None, n=6, stretch=1.0, phase=0.5):
    """Dark openings on a dished disc; slope = dx/dr of the disc at that radius."""
    v, f = [], []
    for i in range(count):
        a = (i + phase) / count * TAU
        c, d = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
        j = len(v)
        for q in range(n):
            t = (q + 0.5) / n * TAU
            u = rr * math.cos(t)
            v.append(c * (r + u) + d * (rr * stretch * math.sin(t)) + Vector((x + slope * u + 0.006, 0, 0)))
        f.append(tuple(range(j, j + n)))
    o = poly("holes", v, f, m or P.void, smooth=10, recalc=False)
    if o.data.polygons[0].normal.x < 0:
        o.data.flip_normals()
    return o


def nuts(count, r, x, m=None, rr=0.03, phase=0.0, n=5, h=0.03):
    return studs("nuts", [(W(r, (i + phase) / count, x), (1, 0, 0)) for i in range(count)], rr, h, m or P.chrome, n)


# ----------------------------------------------------------------- styles --
def steel():
    """Plain pressed-steel wheel with a small hub cap."""
    return tyre(0.66) + [
        lathe("rim", [(0.66, .46), (0.625, .475), (0.59, .20), (0.36, .27), (0, .27)], [P.steel, P.steel, P.grey, P.grey], 24, axis="X", smooth=30),
        holes(8, 0.475, 0.052, 0.235, -0.30, stretch=1.25),
        lathe("cap", [(0.25, .26), (0.24, .35), (0.13, .41), (0, .42)], P.chrome, 12, axis="X", smooth=50)]


def retro():
    """White-wall tyre, painted disc, big chrome cap: the friendly old cars."""
    return tyre(0.62, wall=P.white, sipes=False) + [
        lathe("rim", [(0.62, .46), (0.585, .475), (0.55, .24), (0.34, .30), (0, .30)], [P.chrome, P.chrome, P.white, P.white], 24, axis="X", smooth=30),
        lathe("cap", [(0.36, .285), (0.34, .37), (0.22, .44), (0.10, .465), (0, .47)], P.chrome, 14, axis="X", smooth=50)]


def alloy():
    """Five clean spokes."""
    return tyre(0.72) + [
        lathe("rim", [(0.72, .46), (0.69, .48), (0.655, .42), (0.62, .06), (0, .06)], [P.chrome, P.chrome, P.gun, P.void], 24, axis="X", smooth=30),
        spokes(5, 0.10, 0.67, 0.25, 0.17, 0.33, 0.43, 0.20, P.steel, ridge=0.02, side=P.gun),
        lathe("hub", [(0.17, .25), (0.16, .38), (0.12, .40), (0, .39)], [P.steel, P.steel, P.gun], 10, axis="X")]


def rally():
    """White dished gravel wheel with many flat spokes."""
    return tyre(0.70, n=22) + [
        lathe("rim", [(0.70, .46), (0.665, .48), (0.63, .44), (0.60, .02), (0, .02)], [P.white, P.white, P.white, P.void], 22, axis="X", smooth=30),
        spokes(8, 0.16, 0.645, 0.145, 0.165, 0.18, 0.41, 0.13, P.white, bend=(0.36, 0.20)),
        lathe("hub", [(0.23, .10), (0.215, .215), (0.12, .225), (0.10, .30), (0, .30)], [P.white, P.white, P.gun, P.gun], 12, axis="X")]


def offroad():
    """Chunky blocks, steel rim with a dark dish."""
    return [
        lathe("tyre", [(0, -0.40), (0.80, -0.47), (0.93, -0.42), (0.93, 0.42), (0.80, 0.48), (0.58, 0.44)], [P.void, P.rubber, P.rubber, P.rubber, P.rubber], 16, axis="X", smooth=40),
        lugs(14, 0.90, 1.0, 0.05, 0.50, 0.040, 0.012),
        lathe("rim", [(0.58, .44), (0.545, .47), (0.50, .40), (0.46, .16), (0.22, .20), (0.19, .36), (0, .38)], [P.steel, P.steel, P.gun, P.gun, P.steel, P.steel], 16, axis="X", smooth=30),
        holes(6, 0.34, 0.055, 0.182, -0.16, stretch=1.3)]


def closed():
    """Aero disc with a glowing ring."""
    return tyre(0.76) + [
        lathe("rim", [(0.76, .46), (0.73, .485), (0.70, .46), (0.645, .46), (0.62, .485), (0.20, .50), (0, .50)],
              [P.gun, P.gun, P.teal, P.iron, P.iron, P.gun], 24, axis="X", smooth=25),
        spokes(5, 0.21, 0.60, 0.05, 0.13, 0.500, 0.489, 0.01, P.steel, twist=0.05)]


def muscle():
    """Deep chrome dish with five broad spokes far inside."""
    return tyre(0.74) + [
        lathe("rim", [(0.74, .46), (0.71, .485), (0.67, .44), (0.585, .02), (0, .02)], [P.chrome, P.chrome, P.chrome, P.void], 24, axis="X", smooth=30),
        spokes(5, 0.10, 0.60, 0.22, 0.24, 0.20, 0.13, 0.12, P.gun, ridge=0.03, side=P.iron),
        lathe("hub", [(0.17, .12), (0.16, .27), (0.09, .33), (0, .34)], P.chrome, 10, axis="X", smooth=50)]


def monster():
    """Tractor lugs, bead-lock ring with bolts."""
    return [
        lathe("tyre", [(0, -0.36), (0.72, -0.46), (0.88, -0.42), (0.88, 0.42), (0.72, 0.47), (0.52, 0.42)], [P.void, P.rubber, P.rubber, P.rubber, P.rubber], 16, axis="X", smooth=40),
        lugs(12, 0.84, 1.0, 0.03, 0.50, 0.040, 0.030, taper=0.78),
        lathe("rim", [(0.52, .42), (0.50, .47), (0.42, .47), (0.40, .20), (0.18, .14), (0.16, .34), (0, .36)], [P.steel, P.steel, P.steel, P.gun, P.iron, P.steel], 16, axis="X", smooth=30),
        nuts(8, 0.46, 0.47, P.gun, 0.028, n=5),
        spokes(4, 0.12, 0.41, 0.12, 0.16, 0.24, 0.28, 0.10, P.steel)]


def hotrod():
    """Polished drag wheel with round windows and a mint line on the tyre."""
    return tyre(0.66, line=P.mint) + [
        lathe("rim", [(0.66, .46), (0.625, .485), (0.585, .40), (0.53, .10), (0.22, .20), (0, .20)], [P.chrome, P.chrome, P.gun, P.steel, P.steel], 24, axis="X", smooth=30),
        holes(6, 0.385, 0.095, 0.147, -0.32, n=7, stretch=1.0),
        lathe("hub", [(0.17, .18), (0.155, .33), (0.07, .37), (0, .38)], P.chrome, 8, axis="X", smooth=50)]


def armor():
    """Run-flat wheel of the armoured truck: solid disc, ring of bolts."""
    return [
        lathe("tyre", [(0, -0.40), (0.82, -0.48), (0.94, -0.42), (0.94, 0.42), (0.82, 0.49), (0.62, 0.45)], [P.void, P.rubber, P.rubber, P.rubber, P.rubber], 16, axis="X", smooth=40),
        lugs(14, 0.91, 1.0, 0.10, 0.50, 0.046, 0.0),
        lathe("rim", [(0.62, .45), (0.59, .485), (0.53, .485), (0.49, .22), (0.24, .30), (0.20, .44), (0, .46)], [P.steel, P.yellow, P.gun, P.gun, P.steel, P.steel], 16, axis="X", smooth=28),
        nuts(8, 0.36, 0.27, P.steel, 0.036, n=5)]


def paddle():
    """Sand tyre with tall paddles, small polished rim."""
    return [
        lathe("tyre", [(0, -0.40), (0.72, -0.47), (0.86, -0.44), (0.86, 0.44), (0.72, 0.48), (0.50, 0.42)], [P.void, P.rubber, P.rubber, P.rubber, P.rubber], 20, axis="X", smooth=40),
        lugs(14, 0.80, 1.0, 0.0, 0.50, 0.018, -0.022, side=(1, -1), shift=0.0, taper=0.7),
        lathe("rim", [(0.50, .42), (0.47, .46), (0.43, .40), (0.38, .05), (0, .05)], [P.steel, P.steel, P.gun, P.void], 16, axis="X", smooth=30),
        spokes(4, 0.06, 0.42, 0.15, 0.13, 0.30, 0.34, 0.16, P.gold, ridge=0.02, side=P.copper)]


def rib():
    """Narrow front tyre of the buggies: one steering rib, spun-steel rim."""
    return [
        lathe("tyre", [(0, -0.40), (0.76, -0.50), (0.93, -0.36), (0.94, -0.12), (1.0, -0.08), (1.0, 0.08), (0.94, 0.12), (0.93, 0.36), (0.76, 0.50), (0.60, 0.44)],
              [P.void, P.rubber, P.rubber_hi, P.rubber, P.rubber_hi, P.rubber, P.rubber_hi, P.rubber, P.rubber], 20, axis="X", smooth=30),
        lathe("rim", [(0.60, .44), (0.565, .47), (0.52, .12), (0.18, .22), (0.15, .38), (0, .40)], [P.steel, P.steel, P.steel, P.gun, P.gun], 16, axis="X", smooth=30),
        holes(6, 0.35, 0.07, 0.17, -0.29)]


def mesh_():
    """Fine dark spokes: grand tourers."""
    return tyre(0.75, sipes=False) + [
        lathe("rim", [(0.75, .46), (0.72, .485), (0.69, .44), (0.65, .08), (0, .08)], [P.steel, P.steel, P.iron, P.void], 24, axis="X", smooth=30),
        spokes(12, 0.13, 0.71, 0.055, 0.085, 0.30, 0.43, 0.10, P.gun, side=P.iron),
        lathe("hub", [(0.17, .22), (0.155, .34), (0.10, .36), (0, .35)], [P.gun, P.gun, P.steel], 10, axis="X")]


def gold():
    """Centre-lock wheel with split gold spokes: legendary sprinters."""
    a = spokes(5, 0.12, 0.70, 0.13, 0.075, 0.27, 0.44, 0.13, P.gold, twist=0.045, side=P.copper)
    b = spokes(5, 0.12, 0.70, 0.13, 0.075, 0.27, 0.44, 0.13, P.gold, twist=-0.045, side=P.copper)
    return tyre(0.76) + [
        lathe("rim", [(0.76, .46), (0.73, .485), (0.70, .44), (0.66, .06), (0, .06)], [P.gold, P.gold, P.iron, P.void], 24, axis="X", smooth=30), a, b,
        lathe("hub", [(0.15, .22), (0.14, .36), (0.06, .37), (0.05, .43), (0, .43)], [P.gold, P.gold, P.fire, P.fire], 8, axis="X")]


def blade():
    """Dark turbine blades with an ice-blue ring: Fenrir."""
    return tyre(0.75, sipes=False) + [
        lathe("rim", [(0.75, .46), (0.715, .485), (0.69, .475), (0.655, .42), (0.62, .06), (0, .06)], [P.iron, P.ice, P.iron, P.iron, P.void], 24, axis="X", smooth=25),
        spokes(9, 0.13, 0.67, 0.07, 0.15, 0.27, 0.42, 0.12, P.gun, twist=0.07, side=P.iron),
        lathe("hub", [(0.16, .20), (0.14, .32), (0.05, .37), (0, .37)], [P.gun, P.gun, P.steel], 8, axis="X")]


STYLES = {"steel": steel, "retro": retro, "alloy": alloy, "rally": rally, "offroad": offroad, "closed": closed,
          "muscle": muscle, "monster": monster, "hotrod": hotrod, "armor": armor, "paddle": paddle, "rib": rib,
          "mesh": mesh_, "gold": gold, "blade": blade}


def fit(parts):
    """Exact unit size: radius 1 and width 1, centred on the hub."""
    r = x0 = x1 = 0.0
    for o in parts:
        apply(o)
        for v in o.data.vertices:
            r = max(r, math.hypot(v.co.y, v.co.z))
            x0, x1 = min(x0, v.co.x), max(x1, v.co.x)
    warp(lambda c: Vector(((c.x - (x0 + x1) / 2) / (x1 - x0), c.y / r, c.z / r)), *parts)
    return parts


def template(style):
    """One joined mesh of a style for pictures, hidden; reused by every wheel."""
    nm = "whl_" + style
    if nm in bpy.data.objects:
        return bpy.data.objects[nm]
    parts = fit(STYLES[style]())
    o = gf.join(parts, nm)
    for x in parts:
        bpy.data.objects.remove(x, do_unlink=True)
    o.name = nm
    o.hide_render = True
    return o


def mount(car):
    """Puts the wheels of a car into the scene, as the game does."""
    out = []
    for w in car.wheels:
        t = template(w["style"])
        o = bpy.data.objects.new("wheel", t.data)
        bpy.context.scene.collection.objects.link(o)
        o.location = w["at"]
        o.scale = (w["w"], w["r"], w["r"])
        o.rotation_euler = (0, 0, 0 if w["at"][0] > 0 else math.pi)
        out.append(o)
    return out
