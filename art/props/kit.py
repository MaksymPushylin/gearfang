"""Building blocks for the scenery (docs/ART.md, art/lib/gf.py).

Geo collects faces one by one, each with its own material, so every triangle is
under control: hidden faces are simply not made. Solids orient their faces
themselves; open pieces (panels) are told where they look.
"""
import sys; sys.path.insert(0, "/work/art/lib")
from gf import *
import gf

TAU = math.tau
OUT = "/work/art/props/out/"
DST = "/work/assets/props/"
AXES = {"+X": (1, 0, 0), "-X": (-1, 0, 0), "+Y": (0, 1, 0), "-Y": (0, -1, 0), "+Z": (0, 0, 1), "-Z": (0, 0, -1)}


def V(*a):
    return Vector(a if len(a) > 1 else a[0])


def rng(seed):
    return random.Random(seed)


def move(x=0, y=0, z=0, rz=0, rx=0, ry=0, s=1):
    """A placement matrix: scale, tilt (rx, ry), turn (rz), then shift. Degrees."""
    sc = Matrix.Diagonal((*(s if isinstance(s, (tuple, list)) else (s, s, s)), 1))
    r = Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(ry), 4, "Y") @ Matrix.Rotation(math.radians(rx), 4, "X")
    return Matrix.Translation((x, y, z)) @ r @ sc


class Geo:
    """A mesh under construction."""

    def __init__(self, name="geo", smooth=0):
        self.name, self.smooth = name, smooth
        self.v, self.f, self.m, self.mats = [], [], [], []
        self.stack = [Matrix.Identity(4)]

    # ---- placement: with g.at(move(...)): everything inside lives in local axes
    def at(self, mx):
        g = self

        class _P:
            def __enter__(_):
                g.stack.append(g.stack[-1] @ mx)

            def __exit__(_, *a):
                g.stack.pop()
        return _P()

    def _mi(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    # ---- faces
    def face(self, pts, m, look=None):
        """One polygon, counter-clockwise seen from outside, or turned towards `look`."""
        pts = [Vector(p) for p in pts]
        if look is not None and normal(pts).dot(Vector(AXES.get(look, look) if isinstance(look, str) else look)) < 0:
            pts.reverse()
        mx = self.stack[-1]
        if mx.determinant() < 0:
            pts.reverse()
        i = len(self.v)
        self.v += [tuple(mx @ p) for p in pts]
        self.f.append(tuple(range(i, i + len(pts))))
        self.m.append(self._mi(m))

    def panel(self, at, w, h, m, look="+Y", roll=0):
        """A flat w x h rectangle centred at `at` and facing `look`."""
        n = Vector(AXES[look] if isinstance(look, str) else look).normalized()
        up = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((0, 1, 0))
        r = up.cross(n).normalized(); u = n.cross(r)
        if roll:
            q = Matrix.Rotation(math.radians(roll), 3, n); r, u = q @ r, q @ u
        c = Vector(at)
        self.face([c - r * w / 2 - u * h / 2, c + r * w / 2 - u * h / 2, c + r * w / 2 + u * h / 2, c - r * w / 2 + u * h / 2], m, n)

    def solid(self, faces, mats, centre=None):
        """Faces of a convex body: every one is turned away from the centre."""
        pts = [Vector(p) for f in faces for p in f]
        c = Vector(centre) if centre is not None else sum(pts, Vector()) / len(pts)
        for f, m in zip(faces, mats if isinstance(mats, (list, tuple)) else [mats] * len(faces)):
            if m is None:
                continue
            f = [Vector(p) for p in f]
            self.face(f, m, sum(f, Vector()) / len(f) - c)

    def block(self, x0, x1, y0, y1, z0, z1, m, skip="z", b=0.0, **over):
        """A box by its limits. skip: faces left out (x y z low side, X Y Z high side).
        b: chamfer of the four upright edges and the top edge. over: Z=mat, X=mat..."""
        if b <= 0:
            P = lambda x, y, z: (x, y, z)
            fs = {"x": [P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1), P(x0, y1, z0)],
                  "X": [P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)],
                  "y": [P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)],
                  "Y": [P(x0, y1, z0), P(x0, y1, z1), P(x1, y1, z1), P(x1, y1, z0)],
                  "z": [P(x0, y0, z0), P(x0, y1, z0), P(x1, y1, z0), P(x1, y0, z0)],
                  "Z": [P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)]}
            for k, f in fs.items():
                if k not in skip:
                    self.face(f, over.get(k, m))
            return
        self.prism(chamfered(x0, x1, y0, y1, b), z0, z1, m, top=over.get("Z", m), b=b, bottom=None if "z" in skip else m)

    def prism(self, pts, z0, z1, m, top="same", bottom=None, b=0.0, k=1.0, side=None):
        """An upright prism over a counter-clockwise outline. b: chamfer of the top edge,
        k: scale of the top outline, side: list of materials, one per outline edge."""
        n = len(pts)
        cx, cy = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
        up = [(cx + (p[0] - cx) * k, cy + (p[1] - cy) * k) for p in pts]
        zt = z1 - b
        for i in range(n):
            j = (i + 1) % n
            mm = side[i] if side else m
            if mm is not None:
                self.face([(*pts[i], z0), (*pts[j], z0), (*up[j], zt), (*up[i], zt)], mm)
        cap = up
        if b > 0:
            cap = inset(up, b)
            for i in range(n):
                j = (i + 1) % n
                self.face([(*up[i], zt), (*up[j], zt), (*cap[j], z1), (*cap[i], z1)], m)
        if top is not None:
            self.face([(*p, z1) for p in cap], m if top == "same" else top)
        if bottom is not None:
            self.face([(*p, z0) for p in reversed(pts)], bottom)

    def plate(self, pts, t0, t1, m, plane="XZ", front=None, back="same", rim="same"):
        """A flat outline [(a, b)] with thickness from t0 to t1 on the third axis
        (XZ: along Y, YZ: along X). front is the t1 side; None leaves a face out."""
        def p(a, b, t):
            return Vector({"XZ": (a, t, b), "YZ": (t, a, b), "XY": (a, b, t)}[plane])
        ax = Vector({"XZ": (0, 1, 0), "YZ": (1, 0, 0), "XY": (0, 0, 1)}[plane])
        n = len(pts)
        front = m if front is None else front
        if front != "none":
            self.face([p(a, b, t1) for a, b in pts], front, ax)
        if back is not None and back != "none":
            self.face([p(a, b, t0) for a, b in pts], m if back == "same" else back, -ax)
        if rim is not None:
            area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
            for i in range(n):
                a, c = pts[i], pts[(i + 1) % n]
                d = Vector((c[1] - a[1], a[0] - c[0])) * (1 if area > 0 else -1)
                self.face([p(*a, t0), p(*c, t0), p(*c, t1), p(*a, t1)], m if rim == "same" else rim, p(d.x, d.y, 0))

    def beam(self, a, b, w, h=None, m=None, caps="", up=(0, 0, 1), w2=None, h2=None):
        """A rectangular bar from a to b. caps: 'a', 'b' or 'ab' for the ends that show."""
        a, b, h = Vector(a), Vector(b), w if h is None else h
        w2, h2 = w if w2 is None else w2, h if h2 is None else h2
        d = (b - a).normalized(); up = Vector(up)
        if abs(d.dot(up)) > 0.98:
            up = Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))
        r = d.cross(up).normalized(); u = r.cross(d)
        q = lambda c, ww, hh: [c + r * sx * ww / 2 + u * sz * hh / 2 for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        A, B = q(a, w, h), q(b, w2, h2)
        fs = [[A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]] for i in range(4)]
        if "a" in caps: fs.append(A)
        if "b" in caps: fs.append(B)
        self.solid(fs, m, (a + b) / 2)

    def rod(self, a, b, r, m, n=5, r2=None, caps=""):
        """A thin n-sided bar from a to b."""
        a, b = Vector(a), Vector(b)
        q = (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4()
        with self.at(Matrix.Translation(a) @ q):
            self.lathe([(r, 0), (r if r2 is None else r2, (b - a).length)], n, m, caps=caps)

    def lathe(self, prof, n, m, at=(0, 0, 0), axis="Z", phase=0.0, wob=None, caps="", arc=None):
        """A turned body: prof = [(radius, height), ...] from bottom to top, radius 0 closes it.
        m: one material or one per band. wob(i, j) scales the radius of one point.
        caps: 'a' / 'b' closes the first / last ring. arc: (from, to) degrees for a part."""
        ax = {"Z": Matrix.Identity(4), "X": Matrix.Rotation(math.pi / 2, 4, "Y"), "-X": Matrix.Rotation(-math.pi / 2, 4, "Y"),
              "Y": Matrix.Rotation(-math.pi / 2, 4, "X"), "-Y": Matrix.Rotation(math.pi / 2, 4, "X"),
              "-Z": Matrix.Rotation(math.pi, 4, "X")}[axis]
        with self.at(Matrix.Translation(at) @ ax):
            a0, a1 = (0, TAU) if arc is None else (math.radians(arc[0]), math.radians(arc[1]))
            k = n if arc is None else n + 1
            R = []
            for i, (r, z) in enumerate(prof):
                R.append([(r * (wob(i, j) if wob else 1) * math.cos(a0 + (a1 - a0) * (j + phase) / n),
                           r * (wob(i, j) if wob else 1) * math.sin(a0 + (a1 - a0) * (j + phase) / n), z) for j in range(k)])
            for i in range(len(prof) - 1):
                mm = m[i] if isinstance(m, (list, tuple)) else m
                if mm is None:
                    continue
                for j in range(n):
                    l = (j + 1) % k
                    if prof[i][0] == 0 and prof[i + 1][0] == 0:
                        continue
                    if prof[i][0] == 0:
                        self.face([(0, 0, prof[i][1]), R[i + 1][l], R[i + 1][j]], mm)
                    elif prof[i + 1][0] == 0:
                        self.face([R[i][j], R[i][l], (0, 0, prof[i + 1][1])], mm)
                    else:
                        self.face([R[i][j], R[i][l], R[i + 1][l], R[i + 1][j]], mm)
            ms = m if isinstance(m, (list, tuple)) else [m]
            if "a" in caps:
                self.face(list(reversed(R[0])), ms[0])
            if "b" in caps:
                self.face(R[-1], ms[-1])

    def loft(self, rings, m, caps="ab", closed=True):
        """Skin over equally long rings; turned outwards by its volume. m: one, one per band or f(i, j)."""
        n = len(rings[0]); R = [[Vector(p) for p in r] for r in rings]
        k = n if closed else n - 1
        fs, ms = [], []
        for i in range(len(R) - 1):
            for j in range(k):
                l = (j + 1) % n
                fs.append([R[i][j], R[i][l], R[i + 1][l], R[i + 1][j]])
                ms.append(m(i, j) if callable(m) else m[i] if isinstance(m, (list, tuple)) else m)
        vol = 0.0
        c = sum((p for r in R for p in r), Vector()) / (n * len(R))
        for f in fs + [list(reversed(R[0])), R[-1]]:
            for t in range(1, len(f) - 1):
                vol += (f[0] - c).dot((f[t] - c).cross(f[t + 1] - c))
        flip = vol < 0
        last = lambda i, d: (m(i, -1) if callable(m) else m[i] if isinstance(m, (list, tuple)) else m) if d is None else d
        if "a" in caps:
            fs.append(list(reversed(R[0]))); ms.append(last(0, None))
        if "b" in caps:
            fs.append(R[-1]); ms.append(last(len(R) - 2, None))
        for f, mm in zip(fs, ms):
            if mm is None:
                continue
            f2 = []
            for p in f:                                    # collapsed points make triangles
                if not f2 or (p - f2[-1]).length > 1e-5:
                    f2.append(p)
            if len(f2) > 2 and (f2[0] - f2[-1]).length < 1e-5:
                f2.pop()
            if len(f2) > 2:
                self.face(list(reversed(f2)) if flip else f2, mm)

    def add(self, o, mx=None):
        """Takes over the faces of an ordinary object (it is removed)."""
        apply(o)
        me = o.data
        with self.at(mx or Matrix.Identity(4)):
            for p in me.polygons:
                self.face([me.vertices[i].co for i in p.vertices], me.materials[p.material_index])
        bpy.data.objects.remove(o, do_unlink=True)

    def tris(self):
        return sum(len(f) - 2 for f in self.f)

    # ---- finish
    def done(self, smooth=None, weld=0.0008):
        me = bpy.data.meshes.new("_" + self.name)
        me.from_pydata(self.v, [], self.f)
        me.polygons.foreach_set("material_index", self.m)
        for mm in self.mats:
            me.materials.append(mm)
        bm = bmesh.new(); bm.from_mesh(me)
        if weld:
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld)
        bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
        bm.to_mesh(me); bm.free()
        o = gf._link("_" + self.name, me, None)
        return shade(o, self.smooth if smooth is None else smooth)


# ------------------------------------------------------------ small geometry --
def normal(pts):
    """Newell normal of a polygon (not normalised)."""
    n = Vector()
    for i, p in enumerate(pts):
        q = pts[(i + 1) % len(pts)]
        n += Vector(((p[1] - q[1]) * (p[2] + q[2]), (p[2] - q[2]) * (p[0] + q[0]), (p[0] - q[0]) * (p[1] + q[1])))
    return n


def chamfered(x0, x1, y0, y1, c):
    """A rectangle with cut corners, counter-clockwise."""
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]


def rounded(x0, x1, y0, y1, r, k=3):
    """A rectangle with round corners of k segments, counter-clockwise."""
    o = []
    for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for i in range(k + 1):
            t = math.radians(a + 90 * i / k)
            o.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return o


def inset(pts, d):
    """Moves every edge of a counter-clockwise outline inwards by d."""
    n, o = len(pts), []
    for i in range(n):
        a, b, c = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n])
        e1, e2 = (b - a).normalized(), (c - b).normalized()
        n1, n2 = Vector((-e1.y, e1.x)), Vector((-e2.y, e2.x))
        k = n1 + n2
        o.append(tuple(b + k * (d / max(0.2, 1 + n1.dot(n2)))))
    return o


def ring(n, r, z=0.0, seed=None, jag=0.0, sy=1.0, phase=0.0, dz=0.0, at=(0, 0)):
    """n points around the Z axis, slightly irregular."""
    q = rng(seed)
    o = []
    for i in range(n):
        a = TAU * (i + phase) / n + (q.uniform(-1, 1) * jag * 1.6 / n if jag else 0)
        k = r * (1 + (q.uniform(-1, 1) * jag if jag else 0))
        o.append((at[0] + k * math.cos(a), at[1] + k * sy * math.sin(a), z + (q.uniform(-1, 1) * dz if dz else 0)))
    return o


# --------------------------------------------------------------------- rocks --
def chisel(name, size, seed, cuts=16, deep=(0.74, 0.96), m=None, base=0.0, sub=None, bevel=0.0):
    """A boulder: a block with corners struck off by random planes, so the facets are
    few, big and clean. Stands on z = 0, sunk by `base` metres."""
    q = rng(seed)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    hx, hy, hz = (s / 2 for s in size)
    for i in range(cuts):
        z = q.uniform(-0.35, 0.95); a = q.uniform(0, TAU) if i > 7 else TAU * (i + q.uniform(-0.3, 0.3)) / 8
        r = math.sqrt(max(0, 1 - z * z))
        nrm = Vector((r * math.cos(a), r * math.sin(a), z))
        # distance of the plane: a share of how far the ellipsoid / block reaches that way
        reach = Vector((nrm.x * hx, nrm.y * hy, nrm.z * hz)).length * 1.16
        clip(bm, nrm * reach * q.uniform(*deep), nrm)
    zmin = min(v.co.z for v in bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, -zmin - base), verts=bm.verts)
    if base > 0:
        clip(bm, (0, 0, 0), (0, 0, -1))
    # drop the face that lies on the ground
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.98], context="FACES_ONLY")
    if bevel > 0:
        es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle() > math.radians(18)]
        bmesh.ops.bevel(bm, geom=es, offset=bevel, segments=1, profile=0.5, affect="EDGES", clamp_overlap=True)
    me = bpy.data.meshes.new("_" + name); bm.to_mesh(me); bm.free()
    return shade(gf._link("_" + name, me, m), 0)


def clip(bm, co, no):
    """Keeps the part of a closed mesh behind the plane and closes the cut."""
    r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=co, plane_no=no, clear_outer=True)
    es = [e for e in bm.edges if e.is_boundary]
    if es:
        bmesh.ops.holes_fill(bm, edges=es, sides=0)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges)
    bm.normal_update()


def slices(o, zs):
    """Cuts a mesh by horizontal planes, so that colour layers get clean borders."""
    apply(o)
    bm = bmesh.new(); bm.from_mesh(o.data)
    for z in zs:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-4, plane_co=(0, 0, z), plane_no=(0, 0, 1))
    bm.to_mesh(o.data); bm.free()
    return o


def tint(o, pick):
    """Gives every face the material pick(centre, normal) returns (None keeps the old one)."""
    apply(o)
    me = o.data
    for p in me.polygons:
        m = pick(p.center.copy(), p.normal.copy())
        if m is None:
            continue
        i = me.materials.find(m.name)
        if i < 0:
            me.materials.append(m); i = len(me.materials) - 1
        p.material_index = i
    return o


def cap(o, m, up=0.55, thick=0.15, zmin=0.0, side=None, shrink=0.0):
    """Snow (or moss) lying on the upward faces of `o`: they are lifted by `thick`
    together with a visible edge."""
    apply(o)
    me = o.data
    mats = [m] + ([side] if side else [])
    idx = []
    for x in mats:
        if me.materials.find(x.name) < 0:
            me.materials.append(x)
        idx.append(me.materials.find(x.name))
    bm = bmesh.new(); bm.from_mesh(me); bm.normal_update()
    top = [f for f in bm.faces if f.normal.z > up and f.calc_center_median().z > zmin]
    if top:
        r = bmesh.ops.extrude_face_region(bm, geom=top)
        nf = [f for f in r["geom"] if isinstance(f, bmesh.types.BMFace)]
        vs = {v for f in nf for v in f.verts}
        old = set(top)
        bmesh.ops.delete(bm, geom=[f for f in old if f.is_valid], context="FACES_ONLY")
        for v in vs:
            v.co.z += thick
        for f in nf:
            f.material_index = idx[0]
            for e in f.edges:
                for g in e.link_faces:
                    if g not in nf:
                        g.material_index = idx[-1]
    bm.normal_update()
    bm.to_mesh(me); bm.free()
    return o


def drop(o, x=0, y=0, z=0, rz=0, rx=0, ry=0, s=1):
    """Moves a finished object (applied at once)."""
    apply(o)
    mx = move(x, y, z, rz, rx, ry, s)
    o.data.transform(mx)
    if mx.determinant() < 0:
        o.data.flip_normals()
    return o


def tri_count(objs_):
    n = 0
    for o in objs_:
        o.data.calc_loop_triangles(); n += len(o.data.loop_triangles)
    return n
