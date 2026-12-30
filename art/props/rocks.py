"""Rock and plant shapes shared by the canyon and the mountain pass."""
from kit import *


def cliff(name, n, prof, seed, jag=0.12, drift=0.035, sy=1.0, dz=0.0, m=None, lean=(0, 0), phase=0.0, angles=0.30):
    """A rock column or table: prof = [(radius, z), ...] from the ground up. Every direction keeps
    its own bulge on all levels, so the walls break into upright facets."""
    q = rng(seed)
    bulge = [1 + q.uniform(-jag, jag) for _ in range(n)]
    ang = [TAU * (i + phase + q.uniform(-angles, angles)) / n for i in range(n)]
    top = max(p[1] for p in prof)
    verts, faces = [], []
    for r, z in prof:
        for b, a in zip(bulge, ang):
            k = r * b * (1 + q.uniform(-drift, drift))
            zz = z + (q.uniform(-dz, dz) if 0 < z < top else 0)
            verts.append((k * math.cos(a) + lean[0] * z / top, k * sy * math.sin(a) + lean[1] * z / top, zz))
    for i in range(len(prof) - 1):
        for j in range(n):
            l = (j + 1) % n
            faces.append((i * n + j, i * n + l, (i + 1) * n + l, (i + 1) * n + j))
    faces.append(tuple((len(prof) - 1) * n + j for j in range(n)))
    me = bpy.data.meshes.new("_" + name); me.from_pydata(verts, [], faces)
    return shade(gf._link("_" + name, me, m), 0)


def strata(o, zs, out, pick):
    """Cuts a rock into level layers (zs: borders). out[i] > 0: layer i stands out by that many
    metres as a ledge. pick(layer, centre, normal) -> material."""
    slices(o, zs)
    me = o.data
    bm = bmesh.new(); bm.from_mesh(me)
    layer = lambda z: sum(z > b for b in zs)
    for i, d in enumerate(out):
        if not d:
            continue
        bm.normal_update()
        fs = [f for f in bm.faces if layer(f.calc_center_median().z) == i and abs(f.normal.z) < 0.92]
        if not fs:
            continue
        # sideways direction of every point of this layer
        way = {}
        for f in fs:
            for v in f.verts:
                way[v.co.copy().freeze()] = way.get(v.co.copy().freeze(), Vector()) + Vector((f.normal.x, f.normal.y, 0))
        r = bmesh.ops.extrude_face_region(bm, geom=fs)
        nv = [v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)]
        for v in nv:
            w = way.get(v.co.copy().freeze(), Vector((v.co.x, v.co.y, 0)))
            if w.length > 1e-6:
                v.co += w.normalized() * d
        bmesh.ops.delete(bm, geom=[f for f in fs if f.is_valid], context="FACES_ONLY")
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.98 and f.calc_center_median().z < 0.01], context="FACES_ONLY")
    bm.to_mesh(me); bm.free()
    # layer of a ledge face lies exactly on a border: decide by the side it looks to
    def mat_of(c, n):
        z = c.z - 0.02 if n.z > 0.9 else c.z + 0.02 if n.z < -0.9 else c.z
        return pick(layer(z), c, n)
    return tint(o, mat_of)


def pipe(g, pts, radii, n, m, tip=True, star=0.0, base=False, phase=0.0):
    """A bent tapering body through the points. star > 0: ribs (every second edge is drawn in);
    m: one material or a pair for the ribs. tip: closed by a small cone."""
    pts = [Vector(p) for p in pts]
    up = None; rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if up is None:
            up = Vector((1, 0, 0)) if abs(d.x) < 0.8 else Vector((0, 1, 0))
        side = d.cross(up).normalized(); up = side.cross(d).normalized()
        rings.append([p + (side * math.cos(TAU * (j + phase) / n) + up * math.sin(TAU * (j + phase) / n)) * radii[i] * (1 - (star if j % 2 else 0)) for j in range(n)])
    pair = m if isinstance(m, (list, tuple)) else (m, m)
    for i in range(len(rings) - 1):
        for j in range(n):
            l = (j + 1) % n
            f = [rings[i][j], rings[i][l], rings[i + 1][l], rings[i + 1][j]]
            mid = (f[0] + f[1] + f[2] + f[3]) / 4 - (pts[i] + pts[i + 1]) / 2
            g.face(f, pair[j % 2], mid)
    d = (pts[-1] - pts[-2]).normalized()
    if tip:
        t = pts[-1] + d * radii[-1] * 0.75
        for j in range(n):
            f = [rings[-1][j], rings[-1][(j + 1) % n], t]
            g.face(f, pair[j % 2], (f[0] + f[1]) / 2 - pts[-1] + d * radii[-1])
    if base:
        g.face(rings[0], pair[0], pts[0] - pts[1])


def blade(g, at, a, length, width, rise, m, m2=None, bend=0.5, fold=0.25):
    """A pointed leaf, folded along the middle: a thin closed shell seen from both sides."""
    at = Vector(at); d = V(math.cos(a), math.sin(a), 0); e = V(-d.y, d.x, 0)
    mid = at + d * length * 0.5 + V(0, 0, rise * (0.5 + bend * 0.5)); tip = at + d * length + V(0, 0, rise)
    f = V(0, 0, -width * fold); low = V(0, 0, -.012)
    for s in (-1, 1):
        k = m if s > 0 or m2 is None else m2
        a0, a1 = at + e * s * width * 0.32 + f * .5, mid + e * s * width * 0.5 + f
        up = (e * s * .3 + V(0, 0, 1) - d * rise / length * .8)
        g.face([at, a0, a1, mid], k, up); g.face([mid, a1, tip], k, up)
        g.face([at + low, a0, a1, mid + low], m2 or m, -up); g.face([mid + low, a1, tip], m2 or m, -up)
