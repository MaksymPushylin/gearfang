"""Shapes shared by the pickups, the fx meshes and the icons (built on art/lib/gf.py).

A builder with a `hi` argument makes the same object twice: hi=False is the light mesh
for the phone, hi=True has more segments and rounder edges and is only photographed.
"""
import sys
sys.path.insert(0, "/work/art/lib")
import gf
from gf import *
from mathutils import Euler

OUT = "/work/art/items/out/"
ASSETS = "/work/assets/items/"
RARITY = {"common": "#8f9aa8", "rare": "#2f7fe0", "epic": "#9a4be0", "legendary": "#f0a21a"}
PANEL = "#232934"
VIEW = (28.0, 22.0)                              # the icon camera: a bit from the right, a bit from above
TAU = 2 * math.pi


# ------------------------------------------------------------------ joining --
_join = gf.join


def fuse(parts, name="item"):
    """gf.join + face-weighted normals: big faces stay flat, a one-step chamfer looks round."""
    o = _join(flat(parts), name)
    w = o.modifiers.new("wn", "WEIGHTED_NORMAL")
    w.mode, w.weight, w.keep_sharp = "FACE_AREA", 70, True
    return apply(o)


gf.join = fuse                                   # export() joins through it too


def flat(x):
    """Nested lists of objects -> one list."""
    return [o for i in x for o in flat(i)] if isinstance(x, (list, tuple)) else [x]


def put(x, at=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    """Moves a group as one piece: scale, turn (degrees, XYZ), then move."""
    m = Matrix.Translation(at) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Scale(scale, 4)
    for o in flat(x):
        o.matrix_basis = m @ o.matrix_basis
    return x


def aim(x, at, to, roll=0.0):
    """Turns a group built along +Z so that +Z looks from `at` towards `to`."""
    d = Vector(to) - Vector(at)
    m = Matrix.Translation(at) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, "Z")
    for o in flat(x):
        o.matrix_basis = m @ o.matrix_basis
    return x


def clone(x):
    return [copy(o) for o in flat(x)]


def flip(x):
    """Mirror images of a group across x = 0 (the originals stay)."""
    r = []
    for o in flat(x):
        n = copy(o)
        apply(n)
        n.data.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
        n.data.flip_normals()
        r.append(n)
    return r


def bounds(x):
    """Corner points of a group in world space, modifiers included."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in flat(x):
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        for v in me.vertices:
            p = e.matrix_world @ v.co
            for i in range(3):
                lo[i], hi[i] = min(lo[i], p[i]), max(hi[i], p[i])
        e.to_mesh_clear()
    return lo, hi


def centre(x, size=None):
    """Moves the group so that its bounding box is centred on the origin (and scaled to `size`)."""
    lo, hi = bounds(x)
    k = size / max(hi - lo) if size else 1.0
    return put(x, at=-(lo + hi) / 2 * k, scale=k)


def stand(x, size=None):
    """Centres the group over the origin and stands it on z = 0."""
    lo, hi = bounds(x)
    k = size / max(hi - lo) if size else 1.0
    c = (lo + hi) / 2 * k
    return put(x, at=(-c.x, -c.y, -lo.z * k), scale=k)


# ----------------------------------------------------------------- outlines --
def ngon(r, n, start=0.0, ry=None):
    ry = r if ry is None else ry
    return [(r * math.cos(math.radians(start) + TAU * i / n), ry * math.sin(math.radians(start) + TAU * i / n)) for i in range(n)]


def rect(w, h):
    return [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]


def fillet(pts, r, k=4):
    """Rounds the corners of an outline; r: one radius or a list."""
    out, n = [], len(pts)
    for i in range(n):
        a, b, c = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n])
        rr = r[i] if isinstance(r, (list, tuple)) else r
        u, w = a - b, c - b
        lu, lw = u.length, w.length
        u.normalize(); w.normalize()
        ang = math.acos(max(-1, min(1, u.dot(w))))
        if rr <= 1e-6 or math.pi - ang < 0.05:
            out.append(tuple(b))
            continue
        t = min(rr / math.tan(ang / 2), lu * 0.48, lw * 0.48)
        rr = t * math.tan(ang / 2)
        o = b + (u + w).normalized() * rr / math.sin(ang / 2)
        p, q = b + u * t - o, b + w * t - o
        s = math.atan2(p.y, p.x)
        d = (math.atan2(q.y, q.x) - s + math.pi) % TAU - math.pi
        out += [(o.x + rr * math.cos(s + d * j / k), o.y + rr * math.sin(s + d * j / k)) for j in range(k + 1)]
    return out


def gear(r, teeth, depth, top=0.42, root=0.62):
    """Gear outline: r — tip radius, depth — tooth height."""
    p = []
    for i in range(teeth):
        a = TAU * i / teeth
        s = TAU / teeth / 2
        for da, rr in ((-root, r - depth), (-top, r), (top, r), (root, r - depth)):
            p.append((rr * math.cos(a + da * s), rr * math.sin(a + da * s)))
    return p


def star(r, r2, n=5, start=90.0):
    p = []
    for i in range(2 * n):
        a = math.radians(start) + math.pi * i / n
        q = r if i % 2 == 0 else r2
        p.append((q * math.cos(a), q * math.sin(a)))
    return p


def zap(w=1.0, h=1.6):
    """A lightning bolt outline."""
    p = [(0.18, 0.5), (-0.42, -0.06), (-0.06, -0.06), (-0.22, -0.5), (0.42, 0.10), (0.05, 0.10), (0.36, 0.5)]
    return [(x * w, y * h) for x, y in p]


def spline(pts, k=6, cyclic=False):
    """Smooth curve through the points (Catmull-Rom), k steps per span."""
    P = [Vector(p) for p in pts]
    n, out = len(P), []
    for i in range(n if cyclic else n - 1):
        p1, p2 = P[i], P[(i + 1) % n]
        p0 = P[i - 1] if (cyclic or i) else p1 * 2 - p2
        p3 = P[(i + 2) % n] if (cyclic or i + 2 < n) else p2 * 2 - p1
        for j in range(k):
            t = j / k
            out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return [tuple(p) for p in (out if cyclic else out + [P[-1]])]


# ------------------------------------------------------------------- solids --
def skin(name, verts, faces, ids, mats, smooth):
    """A mesh with several materials: ids — material number of each face."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    for m in mats:
        me.materials.append(m)
    for p, i in zip(me.polygons, ids):
        p.material_index = i
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    return shade(gf._link(name, me, None), smooth)


def lathe(name, prof, m, n=24, smooth=35, loop=False, caps=True, turn=0.0, arc=None):
    """Turned body around Z. prof: [(radius, z[, material number]), ...]; the number colours the
    band that starts at this point. loop: the profile is a closed ring (tyre, rim)."""
    mats = m if isinstance(m, (list, tuple)) else [m]
    v, f, ids, rows = [], [], [], []
    for p in prof:
        r, z = p[0], p[1]
        if r < 1e-6:
            rows.append([len(v)]); v.append((0, 0, z))
        else:
            rows.append(list(range(len(v), len(v) + n)))
            v += [(r * math.cos(turn + TAU * j / n), r * math.sin(turn + TAU * j / n), z) for j in range(n)]
    cur = 0
    for i in range(len(rows) if loop else len(rows) - 1):
        a, b = rows[i], rows[(i + 1) % len(rows)]
        cur = prof[i][2] if len(prof[i]) > 2 else cur
        for j in range(n):
            k = (j + 1) % n
            if len(a) == 1 and len(b) == 1:
                continue
            f.append((a[0], b[k], b[j]) if len(a) == 1 else (a[j], a[k], b[0]) if len(b) == 1 else (a[j], a[k], b[k], b[j]))
            ids.append(cur)
    if caps and not loop:
        for row, i in ((rows[0], 0), (rows[-1], -1)):
            if len(row) > 1:
                f.append(tuple(row)); ids.append(prof[i][2] if len(prof[i]) > 2 else (0 if i == 0 else cur))
    return skin(name, v, f, ids, mats, smooth)


def sweep(name, sect, pts, m, size=1.0, up=(0, 0, 1), cyclic=False, caps=True, smooth=40, twist=0.0):
    """A cross-section [(side, up), ...] carried along a path. size: number, function of
    t 0..1, or a list with one number per point (tapering)."""
    P = [Vector(p) for p in pts]
    n, k = len(P), len(sect)
    T = []
    for i in range(n):
        a = P[i - 1] if (i or cyclic) else P[i]
        b = P[(i + 1) % n] if (i + 1 < n or cyclic) else P[i]
        T.append((b - a).normalized())
    u = Vector(up)
    u = (u - T[0] * u.dot(T[0])).normalized() if abs(T[0].dot(u.normalized())) < 0.99 else T[0].orthogonal().normalized()
    v = []
    for i in range(n):
        if i:
            u = (T[i - 1].rotation_difference(T[i]) @ u)
            u = (u - T[i] * u.dot(T[i])).normalized()
        t = i / max(1, n - 1)
        s = size(t) if callable(size) else size[i] if isinstance(size, (list, tuple)) else size
        q = Matrix.Rotation(math.radians(twist) * t, 3, T[i]) @ u if twist else u
        w = T[i].cross(q)
        v += [P[i] + w * (a * s) + q * (b * s) for a, b in sect]
    f = []
    for i in range(n if cyclic else n - 1):
        for j in range(k):
            a, b, c, d = i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j
            f.append((a, b, c, d))
    if caps and not cyclic:
        f += [tuple(range(k)), tuple((n - 1) * k + j for j in range(k))]
    return mesh(name, v, f, m, smooth)


def pipe(name, pts, r, m, n=8, **kw):
    """A round pipe exactly through the points."""
    return sweep(name, ngon(1, n), pts, m, size=(lambda t: r) if not callable(r) and not isinstance(r, (list, tuple)) else r, smooth=kw.pop("smooth", 60), **kw)


def nut(name, r, h, m, hole=0.56, k=2, thread=0, slope=30, r0=0.90, m2=None, smooth=35):
    """Hex nut along Z, r — corner radius; hole=0 — a bolt head. The corners are cut by a cone, as on a real nut.
    k: points per side (2 is enough for the phone), thread: grooves in the hole, m2: hole colour."""
    N = 6 * k
    hexa, circ, hole_r = [], [], r * hole
    for i in range(N):
        s, t = divmod(i, k)
        a, b = math.radians(60 * s), math.radians(60 * s + 60)
        p = Vector((math.cos(a), math.sin(a))).lerp(Vector((math.cos(b), math.sin(b))), t / k) * r
        hexa.append(p); circ.append(p.normalized())
    flat_r = r * math.cos(math.pi / 6) * r0 / 0.90
    top = [h / 2 - max(0.0, p.length - flat_r * 0.97) * math.tan(math.radians(slope)) for p in hexa]
    if hole <= 0:                                # a closed head of a bolt
        rows = [[(p.x, p.y, -h / 2) for p in hexa], [(p.x, p.y, z) for p, z in zip(hexa, top)], [(q.x * flat_r * 0.97, q.y * flat_r * 0.97, h / 2) for q in circ]]
        v = [p for row in rows for p in row]
        f = [(i * N + j, i * N + (j + 1) % N, i * N + N + (j + 1) % N, i * N + N + j) for i in range(2) for j in range(N)]
        return skin(name, v, f + [tuple(range(N)), tuple(range(2 * N, 3 * N))], [0] * (2 * N + 2), [m], smooth)
    c = min(r * 0.05, h * 0.12)
    rows = [([(p.x, p.y, -z) for p, z in zip(hexa, top)], 0), ([(p.x, p.y, z) for p, z in zip(hexa, top)], 0),
            ([(q.x * flat_r * 0.97, q.y * flat_r * 0.97, h / 2) for q in circ], 0),
            ([(q.x * (hole_r + c), q.y * (hole_r + c), h / 2) for q in circ], 0)]
    ring = [(hole_r, h / 2 - c)]
    for g in range(thread):
        z = h / 2 - c - (h - 2 * c) * (g + 0.5) / thread
        ring += [(hole_r + r * 0.045, z), (hole_r, z - (h - 2 * c) * 0.5 / thread)]
    if not thread:
        ring.append((hole_r, -h / 2 + c))
    rows += [([(q.x * rr, q.y * rr, z) for q in circ], 1) for rr, z in ring]
    rows += [([(q.x * (hole_r + c), q.y * (hole_r + c), -h / 2) for q in circ], 0), ([(q.x * flat_r * 0.97, q.y * flat_r * 0.97, -h / 2) for q in circ], 0)]
    v = [p for row, _ in rows for p in row]
    f, ids = [], []
    for i in range(len(rows)):
        a, b = i * N, ((i + 1) % len(rows)) * N
        for j in range(N):
            f.append((a + j, a + (j + 1) % N, b + (j + 1) % N, b + j))
            ids.append(1 if m2 and rows[i][1] == 1 else 0)
    return skin(name, v, f, ids, [m, m2] if m2 else [m], smooth)


def slab(name, outline, depth, m, plane="XZ", bevel=0.0, seg=1, edge=None, smooth=50, at=(0, 0, 0)):
    """An extruded outline with chamfered edges; edge: a lighter material for the chamfer."""
    o = extrude(name, outline, depth, m, plane, at, 0, 1, smooth)
    return soft(o, bevel, seg, edge) if bevel else o


def soft(o, width, seg=1, edge=None, angle=30, smooth=50):
    """Chamfer (seg=1) or rounding of the edges, optionally in its own colour."""
    b = bev(o, width, seg, angle).modifiers[-1]
    b.miter_outer = "MITER_ARC" if seg > 1 else "MITER_SHARP"
    if edge:
        o.data.materials.append(edge)
        b.material = len(o.data.materials) - 1
    return shade(o, smooth)


def brick(name, size, at=(0, 0, 0), m=None, bevel=0.0, seg=1, edge=None, rot=(0, 0, 0), smooth=50):
    """gf.box with my chamfer settings; rot in degrees."""
    o = box(name, size, at, m, 0, 1, [math.radians(a) for a in rot])
    return soft(o, bevel, seg, edge, smooth=smooth) if bevel else o


def rod(name, r, a, b, m, n=12, r2=None, bevel=0.0, seg=1, smooth=50, caps=True):
    """A cylinder or cone between two points."""
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    r2 = r if r2 is None else r2
    c = min(bevel, L * 0.45)
    prof = [(r, 0), (r2, L)] if c <= 0 else [(max(1e-7, r - c), 0), (r, c), (r2, L - c), (max(1e-7, r2 - c), L)]
    if c > 0 and seg > 1:
        prof = [(r - c + c * math.sin(math.pi / 2 * i / seg), c - c * math.cos(math.pi / 2 * i / seg)) for i in range(seg + 1)] + \
               [(r2 - c + c * math.cos(math.pi / 2 * i / seg), L - c + c * math.sin(math.pi / 2 * i / seg)) for i in range(seg + 1)]
    return aim(lathe(name, prof, m, n, smooth, caps=caps), a, b)


def torus(name, R, r, m, n=32, k=12, sect=None, smooth=60):
    """A ring around Z with a round (or given) section."""
    s = sect or ngon(r, k)
    return lathe(name, [(R + a, b) for a, b in s], m, n, smooth, loop=True)
