"""Body toolkit of the 16 cars.

A body is a skin() over rails: a rail is one line running along the car, x(y) and
z(y), listed from the middle of the floor out and up to the middle of the hood;
stations are the y positions where the skin has vertices. Wheel wells are cut with
arch(), fenders are flare(), the cabin is house(), panel gaps are seam() ribbons
laid on the surface by ray casting. Metres, nose +Y, right side +X, up +Z.
"""
import bisect, math, os, sys
for _p in ("/work/art/lib", "/work/art/cars"):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import bpy, bmesh
import gf
from gf import *
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
from palette import P

# u, v and the direction towards the viewer for each side a car is looked at from
AX = {
    "X": (Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0))),
    "-X": (Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((-1, 0, 0))),
    "Y": (Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0))),
    "-Y": (Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0))),
    "Z": (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))),
}


# ----------------------------------------------------------------- curves --
def curve(*pts):
    """Smooth function through (t, value) points: monotone cubic, never overshoots."""
    if len(pts) == 1:
        pts = pts[0]
    pts = sorted(pts)
    xs, vs = [p[0] for p in pts], [p[1] for p in pts]
    n = len(xs)
    if n == 1:
        return lambda t: vs[0]
    d = [(vs[i + 1] - vs[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [d[0]] + [0.0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]) for i in range(1, n - 1)] + [d[-1]]

    def f(t):
        if t <= xs[0]:
            return vs[0]
        if t >= xs[-1]:
            return vs[-1]
        i = bisect.bisect_right(xs, t) - 1
        h = xs[i + 1] - xs[i]
        s = (t - xs[i]) / h
        return ((1 + 2 * s) * (1 - s) ** 2 * vs[i] + s * (1 - s) ** 2 * h * m[i]
                + s * s * (3 - 2 * s) * vs[i + 1] + s * s * (s - 1) * h * m[i + 1])
    return f


def line(*pts):
    """Broken line through (t, value) points."""
    pts = sorted(pts)

    def f(t):
        if t <= pts[0][0]:
            return pts[0][1]
        for (a, u), (b, v) in zip(pts, pts[1:]):
            if t <= b:
                return u + (v - u) * (t - a) / (b - a)
        return pts[-1][1]
    return f


def fn(v):
    """number | [(t, value), ...] | function -> function"""
    if callable(v):
        return v
    if isinstance(v, (int, float)):
        return lambda t: v
    return curve(v)


def lerp(a, b, t):
    return a + (b - a) * t


# ------------------------------------------------------------------ meshes --
def poly(name, verts, faces, mats, idx=None, smooth=35, recalc=True):
    """Mesh with several materials: idx[i] is the material of faces[i]."""
    mats = list(mats) if isinstance(mats, (list, tuple)) else [mats]
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    for m in mats:
        me.materials.append(m)
    if idx:
        me.polygons.foreach_set("material_index", list(idx))
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
    if recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return shade(o, smooth)


def slots(mats):
    """Unique materials and a function giving the slot of each."""
    u = []
    for m in mats:
        if m not in u:
            u.append(m)
    return u, u.index


def skin(name, ys, rails, mats, ends=(0.03, 0.03), smooth=50, cap=None):
    """Closed body shell.
    ys: stations, rear to front. rails: (x, z[, chamfer]), the first and the last on x = 0.
    mats: a material per strip between neighbouring rails, or a function of y giving one.
    ends: rounding of the rear and the front edge. cap: material of the end faces."""
    R = [(fn(r[0]), fn(r[1]), r[2] if len(r) > 2 else 0.0) for r in rails]
    n = len(R)
    strips = []
    for j in range(n):
        if R[j][2] and 0 < j < n - 1:
            strips.append(mats[j])
        if j < n - 1:
            strips.append(mats[j])

    def ring(y, at=None, inset=0.0):
        p = [Vector((x(y), z(y))) for x, z, _ in R]
        h = []
        for j in range(n):
            c = R[j][2]
            if c and 0 < j < n - 1:
                for q in (p[j - 1], p[j + 1]):
                    d = q - p[j]
                    h.append(p[j] + d * (min(c, d.length * 0.45) / max(d.length, 1e-9)))
            else:
                h.append(p[j])
        if inset:
            wx = max(q.x for q in h)
            z0, z1 = min(q.y for q in h), max(q.y for q in h)
            zc, hz = (z0 + z1) / 2, (z1 - z0) / 2
            h = [Vector((q.x * (1 - inset / wx), zc + (q.y - zc) * (1 - inset / hz))) for q in h]
        y = y if at is None else at
        return [(q.x, y, q.y) for q in h] + [(-q.x, y, q.y) for q in h[-2:0:-1]]

    st = list(ys)
    st[0] += ends[0]
    st[-1] -= ends[1]
    rings = [ring(y) for y in st]
    if ends[0]:
        rings.insert(0, ring(st[0], ys[0], ends[0]))
    if ends[1]:
        rings.append(ring(st[-1], ys[-1], ends[1]))
    H = len(strips) + 1
    N = len(rings[0])
    verts = [q for r in rings for q in r]
    faces, fm = [], []
    for i in range(len(rings) - 1):
        ym = (rings[i][0][1] + rings[i + 1][0][1]) / 2
        for k in range(N):
            s = strips[k] if k < H - 1 else strips[2 * H - 3 - k]
            faces.append((i * N + k, i * N + (k + 1) % N, (i + 1) * N + (k + 1) % N, (i + 1) * N + k))
            fm.append(s(ym) if callable(s) else s)
    c = cap if isinstance(cap, (list, tuple)) else (cap, cap)
    for i, m in ((0, c[0]), (len(rings) - 1, c[1])):
        faces.append(tuple(i * N + k for k in range(N)))
        fm.append(m or P.paint)
    u, ix = slots(fm)
    return poly(name, verts, faces, u, [ix(m) for m in fm], smooth)


def hexa(name, lo, hi, m, bevel=0.0, seg=1, smooth=40):
    """A block from two quads: lo and hi are four corners each, in the same order."""
    v = list(lo) + list(hi)
    f = [(0, 1, 2, 3), (4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]
    o = poly(name, v, f, m, smooth=smooth)
    return bev(o, bevel, seg) if bevel else o


def wedge(name, size, at, m, front=(1, 1), shift=(0, 0), bevel=0.0, seg=1, rot=None):
    """A box whose front (+Y) face is scaled by `front` and moved by `shift` (x, z)."""
    sx, sy, sz = (s / 2 for s in size)
    q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    lo = [(a * sx, -sy, b * sz) for a, b in q]
    hi = [(a * sx * front[0] + shift[0], sy, b * sz * front[1] + shift[1]) for a, b in q]
    o = hexa(name, lo, hi, m, bevel, seg)
    o.location = at
    if rot:
        o.rotation_euler = rot
    return o


def aim(axis):
    """Quaternion turning +Z towards an axis name or a vector."""
    if isinstance(axis, str):
        d = AX[axis][2] if axis in AX else Vector((0, 0, -1))
    else:
        d = Vector(axis)
    return d.normalized().to_track_quat("Z", "Y")


def lathe(name, prof, mats, n=16, at=(0, 0, 0), axis="Y", smooth=40, phase=0.0, squash=1.0):
    """Surface of revolution. prof = [(radius, along the axis), ...] from the back around
    the outside to the front; mats: one material or one per band."""
    k = len(prof) - 1
    ms = mats if isinstance(mats, (list, tuple)) else [mats] * k
    q = aim(axis)
    verts, faces, fm = [], [], []
    for r, t in prof:
        for i in range(n):
            a = 2 * math.pi * (i + phase) / n
            verts.append(q @ Vector((r * math.cos(a) * squash, r * math.sin(a), t)) + Vector(at))
    for b in range(k):
        for i in range(n):
            j = (i + 1) % n
            f = [b * n + i, b * n + j, (b + 1) * n + j, (b + 1) * n + i]
            if prof[b][0] < 1e-6:
                f = [b * n, (b + 1) * n + j, (b + 1) * n + i]
            elif prof[b + 1][0] < 1e-6:
                f = [b * n + i, b * n + j, (b + 1) * n]
            faces.append(f)
            fm.append(ms[b])
    u, ix = slots(fm)
    return poly(name, verts, faces, u, [ix(m) for m in fm], smooth, recalc=False)


def path3(pts, seg):
    """Catmull-Rom through 3D points, `seg` steps per span; returns points and span parameters."""
    pts = [Vector(p) for p in pts]
    if len(pts) == 2 or seg <= 1:
        return pts, [float(i) for i in range(len(pts))]
    e = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
    out, par = [], []
    for i in range(1, len(e) - 2):
        a, b, c, d = e[i - 1:i + 3]
        for s in range(seg):
            t = s / seg
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
            par.append(i - 1 + t)
    return out + [pts[-1]], par + [float(len(pts) - 1)]


def at3(pts, t):
    """Point and direction at the share t (0..1) of a smooth line through 3D points."""
    q = path3(pts, 12)[0]
    x = t * (len(q) - 1)
    i = min(int(x), len(q) - 2)
    return q[i].lerp(q[i + 1], x - i), (q[i + 1] - q[i]).normalized()


def pipe(name, pts, r, m, n=8, seg=4, caps=True, smooth=60, squash=1.0, loop=False):
    """A bar through the points. r: number, or one radius per point. m: a material,
    or a function(ring index, ring count) -> material for ribbed and banded pipes."""
    if loop:
        seg_pts, par = path3(list(pts) + [pts[0]], seg)
    else:
        seg_pts, par = path3(pts, seg)
    rf = (lambda t: r) if isinstance(r, (int, float)) else line(*list(enumerate(r)))
    k = len(seg_pts)
    tang = [(seg_pts[min(i + 1, k - 1)] - seg_pts[max(i - 1, 0)]).normalized() for i in range(k)]
    up = Vector((0, 0, 1)) if abs(tang[0].z) < 0.9 else Vector((0, 1, 0))
    side = tang[0].cross(up).normalized()
    verts, faces, fm = [], [], []
    for i in range(k):
        side = (side - tang[i] * side.dot(tang[i])).normalized()
        nor = side.cross(tang[i]).normalized()
        rr = rf(par[i])
        for j in range(n):
            a = 2 * math.pi * (j + 0.5) / n
            verts.append(seg_pts[i] + side * (rr * math.cos(a) * squash) + nor * (rr * math.sin(a)))
    for i in range(k - 1):
        mm = m(i, k - 1) if callable(m) else m
        for j in range(n):
            faces.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
            fm.append(mm)
    if caps:
        for i, mm in ((0, fm[0]), (k - 1, fm[-1])):
            faces.append(tuple(i * n + j for j in range(n)))
            fm.append(mm)
    u, ix = slots(fm)
    return poly(name, verts, faces, u, [ix(x) for x in fm], smooth)


def sweep(name, path, prof, mats, loop=False, smooth=50, caps=True):
    """A closed profile [(out, z), ...] carried along a plan-view path [(x, y[, dz]), ...].
    'out' points to the right of the direction of travel: go right side -> nose -> left side
    for a front bumper, left -> tail -> right for a rear one."""
    n, k = len(prof), len(path)
    pts = [Vector((p[0], p[1])) for p in path]
    dz = [p[2] if len(p) > 2 else 0.0 for p in path]
    verts, faces, fm = [], [], []
    ms = mats if isinstance(mats, (list, tuple)) else [mats] * n
    for i in range(k):
        a = (pts[i] - pts[i - 1]).normalized() if (i or loop) else None
        b = (pts[(i + 1) % k] - pts[i]).normalized() if (i < k - 1 or loop) else None
        a, b = a or b, b or a
        na, nb = Vector((a.y, -a.x)), Vector((b.y, -b.x))
        mi = (na + nb).normalized()
        s = 1 / max(0.35, mi.dot(na))
        for o, z in prof:
            q = pts[i] + mi * (o * s)
            verts.append((q.x, q.y, z + dz[i]))
    for i in range(k if loop else k - 1):
        for j in range(n):
            faces.append((i * n + j, i * n + (j + 1) % n, ((i + 1) % k) * n + (j + 1) % n, ((i + 1) % k) * n + j))
            fm.append(ms[j])
    if caps and not loop:
        for i in (0, k - 1):
            faces.append(tuple(i * n + j for j in range(n)))
            fm.append(ms[0])
    u, ix = slots(fm)
    return poly(name, verts, faces, u, [ix(m) for m in fm], smooth)


def mirrored(path):
    """Completes a plan-view path given for x >= 0 with its left half."""
    return list(path) + [(-p[0], *p[1:]) for p in reversed(path) if abs(p[0]) > 1e-6]


# --------------------------------------------------------------- body work --
def carve(o, tool, keep=False):
    """Cuts `tool` out of `o`; the new inside takes the material of the tool."""
    b = o.modifiers.new("cut", "BOOLEAN")
    b.operation, b.object, b.solver, b.material_mode = "DIFFERENCE", tool, "EXACT", "TRANSFER"
    apply(o)
    if not keep:
        bpy.data.objects.remove(tool, do_unlink=True)
    return o


def arch(o, y, z, r, inner=0.45, n=24, m=None, ky=1.0):
    """Cuts both wheel wells of an axle; dark inside. inner: x of the inner wall."""
    for sx in (1, -1):
        t = cyl("arch", r, 1.0, (sx * (inner + 0.5), y, z), m or P.void, "X", n=n)
        t.scale = (1, ky, 1)
        carve(o, t)
    return o


def flare(name, y, z, r, prof, a=(-12, 192), n=14, m=None, pair=True, ky=1.0, smooth=50, inner=None):
    """A fender around a wheel arch. prof = [(d, x, p), ...] from the inner lip out to the
    body: d metres outside radius r, at x, on a superellipse of power p (2 round, 4+ boxy).
    a: from the front bottom to the rear bottom, 90 = top."""
    m = m or P.paint
    k = len(prof)
    verts, faces, fm = [], [], []
    for i in range(n + 1):
        t = math.radians(lerp(a[0], a[1], i / n))
        c, s = math.cos(t), math.sin(t)
        for d, x, p in prof:
            q = (r + d) * (abs(c) ** p + abs(s) ** p) ** (-1 / p)
            verts.append((x, y + q * c * ky, z + q * s))
    for i in range(n):
        for j in range(k - 1):
            faces.append((i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j))
            fm.append(inner if inner and j == 0 else m)
        faces.append((i * k + k - 1, i * k, (i + 1) * k, (i + 1) * k + k - 1))      # hidden back, removed below
        fm.append(None)
    for i in (0, n):
        faces.append(tuple(i * k + j for j in range(k)))
        fm.append(m)
    back = [i for i, x in enumerate(fm) if x is None]
    fm = [x or P.void for x in fm]
    u, ix = slots(fm)
    o = poly(name, verts, faces, u, [ix(x) for x in fm], smooth)
    if len(o.data.polygons) == len(fm):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in back], context="FACES_ONLY")
        bm.to_mesh(o.data)
        bm.free()
    return both(o) if pair else [o]


def plan(z, wf, wr, yf, yr, bow=0.10, rbow=0.06, ch=(0.07, 0.07), mids=(), bulge=0.0):
    """Half outline of a cabin at one height, front centre to rear centre.
    Spans: 0, 1 windscreen | 2 front pillar | 3 ... side | then rear pillar and two of the rear window."""
    zf = fn(z)
    cf, cr = ch
    p = [(0, yf), (wf * 0.55, yf - bow * 0.30), (wf - cf * 0.75, yf - bow), (wf, yf - bow - cf)]
    ya, yb = yf - bow - cf, yr + rbow + cr
    for y in mids:
        t = (ya - y) / (ya - yb)
        p.append((lerp(wf, wr, t) + bulge * math.sin(math.pi * t), y))
    p += [(wr, yb), (wr - cr * 0.75, yr + rbow), (wr * 0.55, yr + rbow * 0.30), (0, yr)]
    return [Vector((x, y, zf(y))) for x, y in p]


def inset_plan(pts, d, h):
    """Moves a closed plan-view ring of 3D points inwards by d and up by h."""
    n = len(pts)
    c = sum((Vector((p.x, p.y)) for p in pts), Vector((0, 0))) / n
    out = []
    for i in range(n):
        p = Vector((pts[i].x, pts[i].y))
        a = (p - Vector((pts[i - 1].x, pts[i - 1].y)))
        b = (Vector((pts[(i + 1) % n].x, pts[(i + 1) % n].y)) - p)
        a, b = a.normalized(), b.normalized()
        na, nb = Vector((-a.y, a.x)), Vector((-b.y, b.x))
        if na.dot(c - p) < 0:
            na, nb = -na, -nb
        mi = (na + nb).normalized()
        q = p + mi * (d / max(0.5, mi.dot(na)))
        out.append(Vector((q.x, q.y, pts[i].z + h)))
    return out


def house(name, rings, windows, roof=((0.025, 0.018), (0.13, 0.042)), m=None, roof_m=None, frame=0.03,
          sink=0.014, glass=None, trim=None, spans=None, smooth=50):
    """The cabin. rings: half outlines from plan() (or any equal lists), belt first, roof edge last.
    windows: [(rows, spans[, frame]), ...] — these faces become sunken glass, the rest stays body
    colour as pillars and roof. roof: (inset, rise) of the rings above the last one.
    spans: {span: material} paints whole columns, e.g. black pillars."""
    m = m or P.paint
    mats = [m, roof_m or m, glass or P.glass, trim or P.black] + list((spans or {}).values())
    extra = {s: 4 + i for i, s in enumerate(spans or {})}
    n = len(rings[0])
    N = 2 * n - 2
    full = [list(r) + [Vector((-p.x, p.y, p.z)) for p in r[-2:0:-1]] for r in rings]
    for d, h in roof:
        full.append(inset_plan(full[len(rings) - 1], d, h))
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in full]
    F = {}
    for k in range(len(full) - 1):
        for i in range(N):
            f = bm.faces.new((vs[k][i], vs[k][(i + 1) % N], vs[k + 1][(i + 1) % N], vs[k + 1][i]))
            sp, side = (i, 0) if i < n - 1 else (N - 1 - i, 1)
            f.material_index = 1 if k >= len(rings) - 1 else extra.get(sp if sp in extra else sp - (n - 1), 0)
            F[(k, sp, side)] = f
    top = vs[-1]
    for i in range(n - 1):
        q = [top[i], top[i + 1], top[(N - i - 1) % N], top[(N - i) % N]]
        q = [v for j, v in enumerate(q) if v not in q[:j]]
        bm.faces.new(q).material_index = 1
    bottom = bm.faces.new(vs[0])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for w in windows:
        rows, sp = w[0], w[1]
        fr = w[2] if len(w) > 2 else frame
        mid = 0 in sp or n - 2 in sp
        for sides in ([(0, 1)] if mid else [(0,), (1,)]):
            reg = [F[(k, s, x)] for k in rows for s in sp for x in sides]
            if fr > 0:
                bmesh.ops.inset_region(bm, faces=reg, thickness=fr, depth=0, use_boundary=True, use_even_offset=True)
            r = bmesh.ops.inset_region(bm, faces=reg, thickness=0.008, depth=-sink, use_boundary=True, use_even_offset=True)
            for f in r["faces"]:
                f.material_index = 3
            for f in reg:
                f.material_index = 2
    bmesh.ops.delete(bm, geom=[bottom], context="FACES_ONLY")
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for x in mats:
        me.materials.append(x)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return shade(o, smooth)


# ----------------------------------------------------- on top of a surface --
class Surface:
    """What seams, studs and stickers are laid on: hit(axis, a, b) -> point, normal."""

    def __init__(self, *obs):
        v, f = [], []
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        for o in obs:
            e = o.evaluated_get(dg)
            me = e.to_mesh()
            k = len(v)
            v += [o.matrix_world @ x.co for x in me.vertices]
            f += [tuple(k + i for i in p.vertices) for p in me.polygons]
            e.to_mesh_clear()
        self.tree = BVHTree.FromPolygons(v, f, epsilon=0.0)

    def hit(self, axis, a, b):
        u, v, d = AX[axis]
        co, no, _, _ = self.tree.ray_cast(u * a + v * b + d * 9, -d)
        if co is None:
            return None
        return co, no if no.dot(d) > 0 else -no


def seam(on, pts, axis="X", w=0.012, m=None, lift=0.003, loop=False, pair=True, step=0.03, name="seam"):
    """A thin ribbon on a surface: panel gaps, pinstripes, glowing lines. pts are seen from `axis`:
    (y, z) for X, (x, z) for Y and -Y, (x, y) for Z. pair: also on the other side of the car."""
    pts = list(pts) + ([pts[0]] if loop else [])
    smp = []
    for (a, b), (c, d) in zip(pts, pts[1:]):
        k = max(1, math.ceil(math.hypot(c - a, d - b) / step))
        smp += [(lerp(a, c, i / k), lerp(b, d, i / k), i == 0) for i in range(k)]
    smp.append((*pts[-1], True))
    runs, cur = [], []
    for a, b, corner in smp:
        h = on.hit(axis, a, b)
        if h is None:
            if len(cur) > 1:
                runs.append(cur)
            cur = []
        else:
            cur.append((h[0], h[1], corner))
    if len(cur) > 1:
        runs.append(cur)
    verts, faces = [], []
    for run in runs:
        keep = [0]
        while keep[-1] < len(run) - 1:
            a = keep[-1]
            b = a + 1
            while b < len(run) - 1 and not run[b][2]:
                p, q = run[a][0], run[b + 1][0]
                dv = (q - p).normalized()
                if any(((run[i][0] - p) - dv * (run[i][0] - p).dot(dv)).length > 0.0014 or run[i][1].angle(run[a][1]) > 0.12
                       for i in range(a + 1, b + 1)) or run[b + 1][1].angle(run[a][1]) > 0.12:
                    break
                b += 1
            keep.append(b)
        q = [run[i] for i in keep]
        ring = loop and len(runs) == 1
        base = len(verts)
        for i, (co, no, _) in enumerate(q):
            pa = q[i - 1][0] if i else (q[-2][0] if ring else None)
            pb = q[i + 1][0] if i < len(q) - 1 else (q[1][0] if ring else None)
            ta = (co - pa).normalized() if pa is not None else None
            tb = (pb - co).normalized() if pb is not None else None
            ta, tb = ta or tb, tb or ta
            t = (ta + tb).normalized()
            s = no.cross(t).normalized()
            k = w / 2 / max(0.6, t.dot(ta))
            verts += [co + s * k + no * lift, co - s * k + no * lift]
        for i in range(len(q) - 1):
            j = base + 2 * i
            faces.append((j + 1, j + 3, j + 2, j))
    if not faces:
        return []
    o = poly(name, verts, faces, m or P.gap, smooth=60, recalc=False)
    return both(o) if pair else [o]


def ids(me, m):
    """Slots of a mesh that hold the material (there can be several)."""
    return {i for i, x in enumerate(me.materials) if x and x.name == m.name}


def _ccw(pts):
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))
    return list(pts) if a > 0 else list(reversed(pts))


def repaint(o, outline, m, axis="X", pair=True, only=None, facing=0.15):
    """Paints the part of `o` seen from `axis` through a convex outline: new edges are cut
    into the mesh, no extra layer. pair: the other side of the car too. Seen from the front
    (Y) only the front half of the car is painted, from the back (-Y) only the rear half."""
    apply(o)
    pts = [Vector(p) for p in _ccw([tuple(p) for p in outline])]
    jobs = [(axis, pts)]
    if pair:
        jobs.append(("-X", pts) if axis == "X" else (axis, [Vector(p) for p in _ccw([(-p.x, p.y) for p in pts])]))
    me = o.data
    if m.name not in [x.name for x in me.materials if x]:
        me.materials.append(m)
    slot = [x.name for x in me.materials].index(m.name)
    bm = bmesh.new()
    bm.from_mesh(me)
    for ax, q in jobs:
        U, V, D = AX[ax]
        planes = []
        for a, b in zip(q, q[1:] + q[:1]):
            e = b - a
            planes.append((a, Vector((e.y, -e.x)).normalized()))

        def touched():
            r = []
            for f in bm.faces:
                if f.normal.dot(D) < facing or (only and me.materials[f.material_index] not in only):
                    continue
                if ax in ("Y", "-Y") and f.calc_center_median().y * D.y < 0:      # not the haunches behind
                    continue
                s = [Vector((v.co.dot(U), v.co.dot(V))) for v in f.verts]
                if not any(all((x - a).dot(n) > -1e-4 for x in s) for a, n in planes):
                    r.append(f)
            return r
        for a, n in planes:
            fs = touched()
            geom = fs + list({e for f in fs for e in f.edges}) + list({v for f in fs for v in f.verts})
            bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=U * a.x + V * a.y, plane_no=U * n.x + V * n.y)
        for f in touched():
            c = f.calc_center_median()
            c = Vector((c.dot(U), c.dot(V)))
            if all((c - a).dot(n) < 1e-4 for a, n in planes):
                f.material_index = slot
    # the cuts run across whole faces: join what is flat and of one colour again
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.8), use_dissolve_boundaries=False, verts=bm.verts[:], edges=bm.edges[:], delimit={"MATERIAL", "SHARP"})
    bm.to_mesh(me)
    bm.free()
    return o


def split_paint(obs, co, no, src, dst):
    """Two-tone: everything of material `src` on the side the normal `no` points to becomes `dst`."""
    for o in obs:
        apply(o)
        me = o.data
        names = [x.name for x in me.materials if x]
        if src.name not in names:
            continue
        if dst.name not in names:
            me.materials.append(dst)
            names.append(dst.name)
        a, b = ids(me, src), names.index(dst.name)
        bm = bmesh.new()
        bm.from_mesh(me)
        fs = [f for f in bm.faces if f.material_index in a]
        geom = fs + list({e for f in fs for e in f.edges}) + list({v for f in fs for v in f.verts})
        bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=co, plane_no=no)
        n, c = Vector(no), Vector(co)
        for f in bm.faces:
            if f.material_index in a and (f.calc_center_median() - c).dot(n) > 1e-5:
                f.material_index = b
        bm.to_mesh(me)
        bm.free()


def warp(f, *obs):
    """Bends finished parts: f(Vector) -> Vector for every vertex."""
    for o in obs:
        apply(o)
        for v in o.data.vertices:
            v.co = f(v.co.copy())


def place(obs, move=(0, 0, 0), rot=(0, 0, 0), about=(0, 0, 0), scale=1.0):
    """Moves finished parts: scale, then rotation (degrees, XYZ) about a point, then move."""
    from mathutils import Euler
    c = Vector(about)
    M = Matrix.Translation(c + Vector(move)) @ Euler([math.radians(x) for x in rot]).to_matrix().to_4x4() @ Matrix.Scale(scale, 4) @ Matrix.Translation(-c)
    for o in obs:
        apply(o)
        o.data.transform(M)
    return obs


def orient(obs, at, d, up):
    """Puts parts modelled pointing back (-Y) with their height along Z so that they point
    along `d`, height towards `up`, root in `at`."""
    y = -Vector(d).normalized()
    z = Vector(up)
    z = (z - y * z.dot(y)).normalized()
    M = Matrix((y.cross(z), y, z)).transposed().to_4x4()
    M.translation = Vector(at)
    for o in obs:
        apply(o)
        o.data.transform(M)
    return obs


# ----------------------------------------------------------------- details --
def panel(name, outline, at, m, rim=None, d=0.03, w=0.014, sink=0.010, axis="Y", smooth=30, pair=False):
    """A framed plate (lamp, grille, vent, badge): the outline [(u, v), ...] seen from `axis`
    stands d proud of depth `at`, its face is sunk inside a rim w wide."""
    U, V, D = AX[axis] if isinstance(axis, str) else axis
    pts = _ccw([tuple(p) for p in outline])
    if U.cross(V).dot(D) < 0:
        pts = pts[::-1]
    n = len(pts)
    P2 = [Vector(p) for p in pts]
    sgn = 1 if U.cross(V).dot(D) > 0 else -1
    inn = []
    for i in range(n):
        a, b = (P2[i] - P2[i - 1]).normalized(), (P2[(i + 1) % n] - P2[i]).normalized()
        na, nb = Vector((-a.y, a.x)) * sgn, Vector((-b.y, b.x)) * sgn
        mi = (na + nb).normalized()
        inn.append(P2[i] + mi * (w / max(0.45, mi.dot(na))))
    at = D * at if isinstance(at, (int, float)) else Vector(at)
    lay = [(P2, 0.0), (P2, d), (inn, d), (inn, d - sink)] if w > 0 else [(P2, 0.0), (P2, d)]
    verts = [at + U * p.x + V * p.y + D * h for q, h in lay for p in q]
    faces, fm = [], []
    for k in range(len(lay) - 1):
        for i in range(n):
            j = (i + 1) % n
            faces.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
            fm.append(rim or m)
    k = len(lay) - 1
    faces.append(tuple(k * n + i for i in range(n)))
    fm.append(m)
    u, ix = slots(fm)
    o = poly(name, verts, faces, u, [ix(x) for x in fm], smooth, recalc=False)
    return both(o) if pair else o


def lamp(name, at, r, lens=None, axis="Y", rim=None, ring=None, depth=0.06, n=14, dome=0.35, pair=True, fine=True):
    """A round lamp: housing, bright ring, domed glowing lens. fine=False: a cheaper one."""
    lens, rim, ring = lens or P.head, rim or P.black, ring or P.chrome
    if fine:                                               # housing, ring, silver reflector, glowing core
        prof = [(r, -depth), (r, 0), (r * 0.90, r * 0.07), (r * 0.82, -r * 0.04), (r * 0.56, r * dome * 0.16), (r * 0.50, r * dome * 0.30), (0, r * dome * 0.46)]
        ms = [rim, ring, rim, P.lens, lens, lens]
    else:
        prof = [(r, -depth), (r, 0), (r * 0.82, 0), (0, r * dome * 0.35)]
        ms = [rim, ring, lens]
    o = lathe(name, prof, ms, n, at, axis)
    return both(o) if pair else o


def tip(name, at, r, length=0.16, axis="-Y", m=None, n=12, glow=None, pair=False):
    """An exhaust tip: bright pipe, dark (or glowing) inside."""
    m = m or P.steel
    o = lathe(name, [(r * 0.92, -length), (r, -0.02), (r * 0.97, 0), (r * 0.80, 0), (r * 0.76, -0.05), (0, -0.05)],
              [m, m, m, P.void, glow or P.void], n, at, axis)
    return both(o) if pair else o


def plate(at, axis="-Y", w=0.50, h=0.115, tilt=0.0):
    """A blank white licence plate with the blue strip on its left, in a dark frame."""
    U, V, D = AX[axis]
    left = -1 if axis == "-Y" else 1                   # left for someone reading it
    at = Vector(at)
    fr = panel("plate", [(-w / 2 - .012, -h / 2 - .012), (w / 2 + .012, -h / 2 - .012), (w / 2 + .012, h / 2 + .012), (-w / 2 - .012, h / 2 + .012)],
               (0, 0, 0), P.black, d=0.014, w=0, axis=axis)
    s = 0.10 * w
    x0, x1 = left * w / 2, left * (w / 2 - s)

    def quad(nm, a, b, mt):
        a, b = min(a, b), max(a, b)
        q = [U * a - V * h / 2, U * b - V * h / 2, U * b + V * h / 2, U * a + V * h / 2]
        if U.cross(V).dot(D) < 0:
            q = q[::-1]
        return poly(nm, [p + D * 0.017 for p in q], [(0, 1, 2, 3)], mt, recalc=False)
    parts = [fr, quad("plate_w", x1, -x0, P.plate), quad("plate_b", x0, x1, P.blue)]
    for o in parts:
        o.rotation_euler = (math.radians(tilt), 0, 0)
        o.location = at
        apply(o)
    return parts


def mirrors(at, size=(0.20, 0.12, 0.13), m=None, stalk=None, foot=None):
    """Door mirrors, both sides. at: centre of the right pod; foot: where the stalk meets the body."""
    m = m or P.paint
    x, y, z = at
    sx, sy, sz = size
    pod = wedge("mirror", (sx, sy, sz), at, m, front=(0.72, 0.62), shift=(-sx * 0.05, 0), bevel=min(size) * 0.16)
    gl = panel("mirror_gl", [(-sx * .38, -sz * .36), (sx * .38, -sz * .36), (sx * .38, sz * .36), (-sx * .38, sz * .36)],
               (x, y - sy / 2 + 0.002, z), P.glass, d=0.004, w=0, axis="-Y")
    f = Vector(foot or (x - sx * 0.75, y + 0.02, z - sz * 0.5))
    e = Vector((x - sx * 0.3, y, z - sz * 0.25))
    st = pipe("mirror_st", [f, e], [0.028, 0.022], stalk or P.black, n=4, caps=False)
    r = []
    for o in (pod, gl, st):
        r += both(o)
    return r


def bars(name, x0, x1, zs, y, m, h=0.018, d=0.03, vertical=False, pair=False, axis="Y"):
    """Grille slats: open-backed thin blocks. zs: heights (or x positions when vertical, x0..x1 = z range)."""
    U, V, D = AX[axis]
    v, f = [], []
    for c in zs:
        k = len(v)
        for a, b in ((x0, c - h / 2), (x1, c - h / 2), (x1, c + h / 2), (x0, c + h / 2)):
            if vertical:
                a, b = b, a
            for t in (0, d):
                v.append(U * a + V * b + D * (y * (1 if axis in ("Y", "X") else -1) + t) if axis != "Z" else U * a + V * b + D * (y + t))
        f += [(k + 1, k + 3, k + 5, k + 7), (k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 5, k + 4), (k + 4, k + 5, k + 7, k + 6), (k + 6, k + 7, k + 1, k)]
    o = poly(name, v, f, m, smooth=30)
    # open shells: make the front face look at the viewer
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    big = max(bm.faces, key=lambda q: abs(q.normal.dot(D)) * q.calc_area())
    if big.normal.dot(D) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return both(o) if pair else o


def studs(name, items, r=0.016, h=0.012, m=None, n=6):
    """Rivets and bolts: small domes. items = [(point, normal), ...]."""
    v, f = [], []
    for co, no in items:
        co, no = Vector(co), Vector(no).normalized()
        q = no.to_track_quat("Z", "Y")
        k = len(v)
        v += [co + q @ Vector((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), -0.002)) for i in range(n)]
        v.append(co + no * h)
        f += [(k + i, k + (i + 1) % n, k + n) for i in range(n)]
    return poly(name, v, f, m or P.steel, smooth=70, recalc=False)


def spikes(name, items, m=None, n=7, base=None):
    """Cones without a bottom. items = [(point, direction, radius, height), ...]; base: collar material."""
    v, f, fm = [], [], []
    m = m or P.steel
    for co, d, r, h in items:
        co, d = Vector(co), Vector(d).normalized()
        q = d.to_track_quat("Z", "Y")
        ring = [Vector((math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n), 0)) for i in range(n)]
        k = len(v)
        if base:
            v += [co + q @ (e * r * 1.35 - Vector((0, 0, 0.012))) for e in ring] + [co + q @ (e * r + Vector((0, 0, h * 0.10))) for e in ring]
            f += [(k + i, k + (i + 1) % n, k + n + (i + 1) % n, k + n + i) for i in range(n)]
            fm += [1] * n
            k += n
        else:
            v += [co + q @ (e * r - Vector((0, 0, 0.012))) for e in ring]
        v.append(co + d * h)
        f += [(k + i, k + (i + 1) % n, k + n) for i in range(n)]
        fm += [0] * n
    return poly(name, v, f, [m, base] if base else m, fm if base else None, smooth=62, recalc=False)


def fin(name, outline, t, m, at=(0, 0, 0), rot=(0, 0, 0), bevel=0.0, pair=False, plane="YZ", smooth=30):
    """A flat plate of thickness t: wings, ears, end plates. rot in degrees."""
    o = extrude(name, outline, t, m, plane, at, bevel, 1, smooth)
    o.rotation_euler = [math.radians(a) for a in rot]
    return both(o) if pair else o


def slab(name, x, y, z, m, bevel=0.0, seg=1, pair=False, rot=None):
    """A box given by its ranges (x0, x1), (y0, y1), (z0, z1)."""
    o = box(name, (x[1] - x[0], y[1] - y[0], z[1] - z[0]), ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2), m, bevel, seg)
    if rot:
        o.rotation_euler = [math.radians(a) for a in rot]
    return both(o) if pair else o


def pad(at, r=0.15, h=0.03, tilt=0.0):
    """The weapon socket every car carries: a steel ring with a dark centre."""
    o = lathe("pad", [(r * 1.08, -0.05), (r, h), (r * 0.70, h), (r * 0.66, h * 0.45), (0, h * 0.45)], [P.gun, P.steel, P.black, P.black], 12, at, "Z")
    if tilt:
        place([o], rot=(tilt, 0, 0), about=at)
    return o


# ------------------------------------------------------- one mesh per car --
_join = gf.join


def _smooth_join(parts, name):
    """gf.join plus normals weighted by the area of whole flat patches: panels stay
    flat however they are triangulated, thin bevels carry the light."""
    o = _join(parts, name)
    me = o.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.normal_update()
    bm.faces.ensure_lookup_table()
    n = 0
    for f in bm.faces:
        for l in f.loops:
            l.index = n
            n += 1
    patch, area = [-1] * len(bm.faces), []
    for f in bm.faces:
        if patch[f.index] >= 0:
            continue
        patch[f.index], todo, a = len(area), [f], 0.0
        while todo:
            g = todo.pop()
            a += g.calc_area()
            for e in g.edges:
                for h in e.link_faces:
                    if patch[h.index] < 0 and h.normal.dot(f.normal) > 0.9998:
                        patch[h.index] = patch[g.index]
                        todo.append(h)
        area.append(a)
    out, done = [None] * n, set()
    for v in bm.verts:
        for l0 in v.link_loops:
            if l0.index in done:
                continue
            fan, todo = [], [l0]
            done.add(l0.index)
            while todo:                      # corners joined by smooth edges share one normal
                l = todo.pop()
                fan.append(l)
                for e in (l.edge, l.link_loop_prev.edge):
                    if e.smooth and len(e.link_faces) == 2:
                        for g in e.link_faces:
                            for k in g.loops:
                                if k.vert is v and k.index not in done:
                                    done.add(k.index)
                                    todo.append(k)
            s, seen = Vector(), set()
            for l in fan:
                p = patch[l.face.index]
                if p not in seen:
                    seen.add(p)
                    s += l.face.normal * area[p]
            s = s.normalized() if s.length > 1e-12 else l0.face.normal
            for l in fan:
                out[l.index] = tuple(s)
    bm.free()
    me.normals_split_custom_set(out)
    return o


gf.join = _smooth_join


def tris(o):
    bpy.context.view_layer.update()
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    return n


def tally(top=14):
    """Where the triangles go: names of parts and their share."""
    t = {}
    for o in objs():
        k = o.name.split(".")[0].split("_")[0]
        t[k] = t.get(k, 0) + tris(o)
    s = sorted(t.items(), key=lambda x: -x[1])
    print("  tris", sum(t.values()), " ".join("%s:%d" % x for x in s[:top]))


class Car:
    """What the game needs to know about a car besides its mesh. Blender coordinates here."""

    def __init__(self, cid):
        self.id, self.wheels, self.exhaust, self.head, self.tail = cid, [], [], [], []
        self.mount = self.muzzle = None

    def axle(self, style, y, x, r, w, steer=False):
        """Two wheels; x is the middle of the right one."""
        for s in (1, -1):
            self.wheels.append({"style": style, "at": (s * x, y, r), "r": r, "w": w, "steer": steer})

    def spots(self, kind, *pts):
        """exhaust / head / tail points; those off the middle are mirrored."""
        for p in pts:
            getattr(self, kind).append(tuple(p))
            if abs(p[0]) > 0.02:
                getattr(self, kind).append((-p[0], p[1], p[2]))


def clear_wheels(car, names=("bumper", "lip", "jaw", "gum", "beam", "valance"), gap=0.045):
    """Bumpers and splitters are drawn from inside the wheel well: their ends are pushed
    out to a circle around the tyre. Prints what else reaches into a wheel."""
    left = {}
    for o in objs():
        apply(o)
        nm = o.name.split(".")[0]
        for w in car.wheels:
            x0, y0, r = w["at"][0], w["at"][1], w["r"]
            for v in o.data.vertices:
                c = v.co
                if abs(c.x - x0) > w["w"] / 2 + 0.02:
                    continue
                a, h = c.y - y0, c.z - r
                if nm.startswith(names):
                    R = r + gap
                    if a * a + h * h < R * R and abs(h) < R:
                        c.y = y0 + math.copysign(math.sqrt(R * R - h * h), a)
                elif r * 0.5 < math.hypot(a, h) < r * 0.985 and x0 > 0:
                    left.setdefault(nm, []).append(r - math.hypot(a, h))
    if left:
        print("  in the wheels:", ", ".join("%s %d (%.3f)" % (k, len(d), max(d)) for k, d in left.items()))


# -------------------------------------------------------------- animal bits --
def ears(at, w, d, h, lean=(-12, 10), m=None, inner=None, tipm=None, curl=0.0):
    """A pair of pointed ears standing on a roof. at: middle of the base of the right one;
    lean: degrees back and outwards; inner: colour of the hollow front side."""
    m = m or P.paint
    lev = [(0.0, 1.0, 1.0, 0.0), (0.52, 0.70, 0.66, 0.02), (0.78, 0.36, 0.40, 0.05), (1.0, 0.0, 0.0, 0.10)]
    v, f, fm = [], [], []
    for t, kw, kd, sh in lev[:3]:
        x = w * sh + curl * t * t
        a, b = w * kw / 2, d * kd / 2
        v += [(x - a, b * 0.4, h * t), (x + a, b * 0.4, h * t), (x + a * 0.72, -b * 1.6, h * t), (x - a * 0.72, -b * 1.6, h * t)]
    v.append((w * lev[3][3] + curl, -d * 0.25, h))
    for k in range(2):
        for i in range(4):
            f.append((4 * k + i, 4 * k + (i + 1) % 4, 4 * k + 4 + (i + 1) % 4, 4 * k + 4 + i))
            fm.append(0)
    for i in range(4):
        f.append((8 + i, 8 + (i + 1) % 4, 12))
        fm.append(1)
    f.append((3, 2, 1, 0))
    fm.append(0)
    o = poly("ear", v, f, [m, tipm or m], fm, smooth=30)
    y = d * 0.20 + 0.004
    k = 0.62
    q = [(-w * 0.5 * k, y, h * 0.05), (w * 0.5 * k, y, h * 0.05), (w * (0.02 + 0.35 * k), y * 0.70, h * 0.50), (w * 0.055, y * 0.45, h * 0.76), (w * (0.02 - 0.35 * k), y * 0.70, h * 0.50)]
    i = poly("ear", q, [(4, 3, 2, 1, 0)], inner or P.second, smooth=30, recalc=False)
    if i.data.polygons[0].normal.y < 0:
        i.data.flip_normals()
    r = []
    for p in (o, i):
        place([p], rot=(-lean[0], lean[1], 0))
        place([p], move=at)
        r += both(p)
    return r


# ------------------------------------------------------------ work clothes --
def tilt(n, up=(0, 0, 1)):
    """Axes for panel() on a sloping surface with normal n: u level, v up the slope."""
    n = Vector(n).normalized()
    u = Vector(up).cross(n)
    u = Vector((1, 0, 0)) if u.length < 1e-4 else u.normalized()
    return u, n.cross(u).normalized(), n


def rect(w, h, cut=0.0):
    """A centred w x h outline; cut: 45 degree corners."""
    a, b, c = w / 2, h / 2, cut
    if not c:
        return [(-a, -b), (a, -b), (a, b), (-a, b)]
    return [(-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c)]


def hazard(name, a, b, up, n, out, m1=None, m2=None, slant=1.0, lift=0.004, pair=False):
    """Slanted warning stripes on a flat strip from a to b, `up` high, looking along `out`."""
    a, b, up, out = Vector(a), Vector(b), Vector(up), Vector(out).normalized()
    v, f, fm = [], [], []
    cl = lambda t: min(1.0, max(0.0, t))
    for i in range(-1, n + 1):
        q = [(cl(i / n), 0), (cl((i + 1) / n), 0), (cl((i + 1 + slant) / n), 1), (cl((i + slant) / n), 1)]
        # corners cut by the ends of the strip
        q = [p for j, p in enumerate(q) if p not in q[:j]]
        if len(q) < 3 or max(p[0] for p in q) - min(p[0] for p in q) < 1e-6:
            continue
        k = len(v)
        v += [a.lerp(b, t) + up * h + out * lift for t, h in q]
        f.append(tuple(range(k, len(v))))
        fm.append(i % 2)
    o = poly(name, v, f, [m1 or P.second, m2 or P.black], fm, smooth=10, recalc=False)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for g in bm.faces:
        if g.normal.dot(out) < 0:
            g.normal_flip()
    bm.to_mesh(o.data)
    bm.free()
    return both(o) if pair else o


def row(a, b, n):
    """n evenly spaced points from a to b, ends included."""
    a, b = Vector(a), Vector(b)
    return [a.lerp(b, i / max(1, n - 1)) for i in range(n)]


def band(obs, y0, y1, dst, src=None, axis=1):
    """A hoop: everything of material `src` between two cross planes (axis 1 = along the car) becomes `dst`."""
    src = src or P.paint
    n = Vector([1.0 if i == axis else 0.0 for i in range(3)])
    for o in obs:
        apply(o)
        me = o.data
        names = [x.name for x in me.materials if x]
        if src.name not in names:
            continue
        a = ids(me, src)
        bm = bmesh.new()
        bm.from_mesh(me)
        for y in (y0, y1):
            fs = [f for f in bm.faces if f.material_index in a]
            geom = fs + list({e for f in fs for e in f.edges}) + list({v for f in fs for v in f.verts})
            bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=n * y, plane_no=n)
        hit = [f for f in bm.faces if f.material_index in a and min(y0, y1) < f.calc_center_median()[axis] < max(y0, y1)]
        if hit:
            if dst.name not in names:
                me.materials.append(dst)
                names.append(dst.name)
            for f in hit:
                f.material_index = names.index(dst.name)
        bm.to_mesh(me)
        bm.free()


def cockpit(o, outline, z, m=None, at=0.0):
    """Opens a hole in a shell from above: outline [(x, y), ...] down to height z; dark inside."""
    n = len(outline)
    v = [(x, y, z) for x, y in outline] + [(x * 1.03, y, 3.0) for x, y in outline]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return carve(o, poly("hole", v, f, m or P.void))


def seat(x, y, z, w=0.42, m=None, side=None, tall=0.62, lean=14, head=True):
    """A bucket seat: cushion, back with wings, head rest."""
    m, side = m or P.leather, side or P.black
    a = math.radians(lean)
    r = [wedge("seat", (w, 0.46, 0.13), (x, y, z + 0.06), side, bevel=0.02),
         wedge("seat", (w * 0.96, 0.10, tall), (x, y - 0.24 - math.sin(a) * tall * 0.4, z + 0.10 + tall * 0.46), side, front=(0.92, 0.94), bevel=0.02, rot=(a, 0, 0)),
         wedge("seat", (w * 0.60, 0.05, tall * 0.70), (x, y - 0.18 - math.sin(a) * tall * 0.4, z + 0.10 + tall * 0.46), m, rot=(a, 0, 0))]
    if head:
        r.append(wedge("seat", (w * 0.50, 0.09, 0.15), (x, y - 0.26 - math.sin(a) * tall * 0.95, z + 0.16 + tall * 0.98), m, bevel=0.015, rot=(a, 0, 0)))
    return r


def steering(x, y, z, r=0.16):
    """Steering wheel with a column."""
    a = [(x + r * math.cos(t), y + r * math.sin(t) * 0.42, z + r * math.sin(t) * 0.90) for t in [i * TAU / 10 for i in range(10)]]
    return [pipe("wheelrim", a, 0.014, P.black, n=4, seg=1, loop=True), pipe("wheelrim", [(x, y, z), (x, y + 0.30, z - 0.14)], 0.022, P.gun, n=4, caps=False),
            slab("wheelrim", (x - r, x + r), (y - 0.008, y + 0.008), (z - 0.018, z + 0.018), P.gun)]


TAU = 2 * math.pi


def superell(a, b, p, n=16, half=False):
    """Points of a superellipse with semi-axes a, b and power p."""
    out = []
    for i in range(n + 1 if half else n):
        t = i / n * (math.pi if half else TAU)
        c, s = math.cos(t), math.sin(t)
        k = (abs(c) ** p + abs(s) ** p) ** (-1 / p)
        out.append((a * k * c, b * k * s))
    return out


def on(surf, axis, a, b, out=0.0):
    """Point and normal of the surface seen from `axis` at (a, b), `out` metres above it."""
    h = surf.hit(axis, a, b)
    if h is None:
        raise ValueError("nothing under %s %s %s" % (axis, a, b))
    return h[0] + h[1] * out, h[1]


def smile(w, h, bend, n=6):
    """A crescent outline: w wide, h high in the middle, its ends lifted by `bend`."""
    top, low = [], []
    for i in range(n + 1):
        t = -1 + 2 * i / n
        z = bend * t * t
        k = h / 2 * max(0.0, 1 - abs(t) ** 2.4) ** 0.5
        top.append((w / 2 * t, z + k))
        if 0 < i < n:
            low.append((w / 2 * t, z - k))
    return low + top[::-1]


# ------------------------------------------------------- engines, suspension --
def spring(a, b, r=0.05, turns=6, m=None, rod=None, n=6):
    """A coil-over between two points."""
    a, b = Vector(a), Vector(b)
    k = turns * 2
    pts = [a.lerp(b, i / k) for i in range(k + 1)]
    o = pipe("spring", pts, [r if i % 2 else r * 0.68 for i in range(k + 1)], m or P.yellow, n=n, seg=1, smooth=25)
    e = (b - a) * 0.16
    return [o, pipe("spring", [a - e, a], r * 0.60, rod or P.steel, n=5, caps=True), pipe("spring", [b, b + e], r * 0.42, rod or P.steel, n=5, caps=True)]


def mudguard(name, y, z, r, x0, x1, a, m=None, t=0.022, n=8, pair=True):
    """A curved plate over a wheel, angles as in flare()."""
    return flare(name, y, z, r, [(0, x0, 2), (0, x1, 2), (t, x1 - 0.004, 2), (t, x0, 2)], a=a, n=n, m=m or P.paint, pair=pair, smooth=40, inner=P.under)


def finned(name, a, b, r, k, m=None, n=8, dip=0.72):
    """A cylinder with cooling fins between two points."""
    a, b = Vector(a), Vector(b)
    pts = [a.lerp(b, i / (2 * k)) for i in range(2 * k + 1)]
    return pipe(name, pts, [r if i % 2 else r * dip for i in range(2 * k + 1)], m or P.gun, n=n, seg=1, smooth=20)


def sheet_of(name, low, top, m, t=0.014, smooth=50, frame=None, fw=0.012):
    """A curved pane between two equal lines of points (windscreens, fins); frame: material of its edge bars."""
    low, top = [Vector(p) for p in low], [Vector(p) for p in top]
    n = len(low)
    v, f = [], []
    for i in range(n):
        a = low[min(i + 1, n - 1)] - low[max(i - 1, 0)]
        no = a.cross(top[i] - low[i]).normalized() * (t / 2)
        v += [low[i] + no, top[i] + no, top[i] - no, low[i] - no]
    for i in range(n - 1):
        for j in range(4):
            f.append((4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j))
    f += [(0, 1, 2, 3), (4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1)]
    r = [poly(name, v, f, m, smooth=smooth)]
    if frame:
        for q in (low, top):
            r.append(pipe(name, q, fw, frame, n=4, seg=1, caps=True))
    return r


def foil(name, secs, m, smooth=50, tipm=None, tipk=0):
    """A wing lofted across the car. secs = [(x, y of the leading edge, z, chord, thickness, pitch degrees), ...]
    from the left tip to the right one. tipm: material of the outer `tipk` spans."""
    ring = [(0.0, 0.0), (0.12, 0.62), (0.40, 1.0), (1.0, 0.10), (1.0, -0.10), (0.45, -0.30), (0.12, -0.38)]
    v, f, fm = [], [], []
    for x, y, z, c, t, p in secs:
        a = math.radians(p)
        for u, w in ring:
            dy, dz = -u * c, w * t
            v.append((x, y + dy * math.cos(a) + dz * math.sin(a), z - dy * math.sin(a) + dz * math.cos(a)))
    n, k = len(ring), len(secs)
    for i in range(k - 1):
        for j in range(n):
            f.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
            fm.append(1 if tipm and (i < tipk or i >= k - 1 - tipk) else 0)
    for i in (0, k - 1):
        f.append(tuple(i * n + j for j in range(n)))
        fm.append(1 if tipm else 0)
    return poly(name, v, f, [m, tipm or m], fm, smooth)


def hump(name, x, stations, m, n=8, smooth=60):
    """A streamlined blister along the car: stations = [(y, base z, half width, height), ...]."""
    v, f = [], []
    for y, z, w, h in stations:
        for i in range(n + 1):
            a = math.pi * i / n
            v.append((x + w * math.cos(a), y, z + h * max(0.0, math.sin(a)) ** 0.8))
    k = n + 1
    for i in range(len(stations) - 1):
        for j in range(n):
            f.append((i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j))
    for i in (0, len(stations) - 1):
        f.append(tuple(i * k + j for j in range(k)))
    o = poly(name, v, f, m, smooth=smooth)
    top = max(o.data.polygons, key=lambda p: p.center.z)
    if top.normal.z < 0:
        o.data.flip_normals()
    return o


def feather(name, at, l, h, t=0.022, rot=(0, 0, 0), m=None, edge=None, w=0.022, pair=True, spine=None):
    """A blade shaped like a flight feather, pointing back from its root `at`.
    edge: colour of the upper and rear rim; spine: colour of the middle line."""
    ol = [(0, -h * .10), (-l * .02, h * .16), (-l * .30, h * .44), (-l * .62, h * .56), (-l * .86, h * .50), (-l, h * .30), (-l * .90, h * .04), (-l * .60, -h * .26), (-l * .28, -h * .30)]
    m = m or P.paint
    r = [fin(name, ol, t, m, at, rot)]
    if edge:
        k = 1 - w / h
        up = ol[1:7]
        c = (-l * 0.5, h * 0.12)
        inn = [(c[0] + (a - c[0]) * (1 - w * 1.6 / l), c[1] + (b - c[1]) * k - w * 0.35) for a, b in up]
        n = len(up)
        v, f = [], []
        for s in (-1, 1):
            v += [(s * (t / 2 + 0.003), a, b) for a, b in up] + [(s * (t / 2 + 0.003), a, b) for a, b in inn]
        for s in (0, 1):
            for i in range(n - 1):
                q = (2 * n * s + i, 2 * n * s + i + 1, 2 * n * s + n + i + 1, 2 * n * s + n + i)
                f.append(q if s == 0 else q[::-1])
        for i in range(n - 1):
            f.append((i, 2 * n + i, 2 * n + i + 1, i + 1))
        e = poly(name + "e", v, f, edge, smooth=30, recalc=False)
        bm = bmesh.new()
        bm.from_mesh(e.data)
        bm.normal_update()
        for g in bm.faces:
            q = g.calc_center_median()
            out = Vector((q.x, 0, 0)) if abs(g.normal.x) > 0.7 else Vector((0, q.y - c[0], q.z - c[1]))
            if g.normal.dot(out) < 0:
                g.normal_flip()
        bm.to_mesh(e.data)
        bm.free()
        e.location = at
        e.rotation_euler = [math.radians(a) for a in rot]
        r.append(e)
    if spine:
        e = extrude(name + "s", [(-l * .04, h * .02), (-l * .90, h * .235), (-l * .90, h * .27), (-l * .04, h * .08)], t + 0.006, spine, "YZ", at)
        e.rotation_euler = [math.radians(a) for a in rot]
        r.append(e)
    out = []
    for o in r:
        out += both(o) if pair else [o]
    return out
