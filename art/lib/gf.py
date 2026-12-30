"""Shared Blender helpers for every Gearfang model (docs/ART.md).

Model with ordinary objects, modifiers and the materials made by mat(); then
export() joins them into ONE mesh with ONE surface and writes the material into
vertex data, so the phone draws a whole car in one call:

  COLOR_0.rgb  base colour (sRGB-encoded); on painted faces — a shade multiplier
  COLOR_0.a    ambient occlusion, 1 = open sky
  TEXCOORD_0   (metallic, roughness)
  TEXCOORD_1   (emission 0..1, paint mask: 0 none, 0.5 second colour, 1 main colour)

Units: metres, Z up, the nose of a car looks at +Y, its right side is +X, wheels
stand on z = 0. In Godot this becomes nose -Z, right +X, up +Y.
"""
import bpy, bmesh, json, math, os, random, sys
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

NONE, SECOND, MAIN = 0.0, 0.5, 1.0          # paint masks


# ---------------------------------------------------------------- colours --
def lin(c):
    """'#rrggbb' (or an sRGB triple 0..1) -> linear RGB triple."""
    if isinstance(c, str):
        c = c.lstrip("#")
        c = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def enc(x):
    """linear -> sRGB (vertex colours keep only 8 bits, dark tones need them)"""
    return 12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055


_paint = {MAIN: "#d8261c", SECOND: "#f2f0e8"}


def set_paint(main, second):
    """Colours used for painted faces in previews and thumbnails."""
    _paint[MAIN], _paint[SECOND] = main, second


def mat(name, color="#808080", metal=0.0, rough=0.6, emit=0.0, paint=NONE, coat=None):
    """A material. `color` on painted faces is a shade multiplier (usually '#ffffff').
    emit: 0..1, glow with the material's own colour. coat: clear lacquer in previews."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    rgb = lin(color)
    m["gf"] = [*rgb, metal, rough, emit, paint]
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    shown = rgb
    if paint > 0:
        p = lin(_paint[paint])
        shown = tuple(a * c for a, c in zip(p, rgb))
    b.inputs["Base Color"].default_value = (*shown, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = (1.0 if paint > 0 else 0.0) if coat is None else coat
    b.inputs["Coat Roughness"].default_value = 0.06
    if emit > 0:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = 6.0 * emit
    m.diffuse_color = (*shown, 1)
    return m


# ---------------------------------------------------------------- objects --
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def _link(name, me, m):
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if m is not None:
        me.materials.append(m)
    return o


def mesh(name, verts, faces, m, smooth=35):
    """A mesh from lists. smooth: edges sharper than this angle stay hard (0 = flat)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.validate()
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = _link(name, me, m)
    shade(o, smooth)
    return o


def shade(o, angle=35):
    o["gf_smooth"] = angle
    return o


def box(name, size, at=(0, 0, 0), m=None, bevel=0.0, seg=2, rot=(0, 0, 0)):
    """A box by full size and centre, edges rounded by `bevel` metres."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = _link(name, me, m)
    o.location, o.rotation_euler = at, rot
    if bevel > 0:
        bev(o, bevel, seg)
    return shade(o, 40)


def cyl(name, r, h, at=(0, 0, 0), m=None, axis="Z", n=24, r2=None, bevel=0.0, seg=2, rot=None):
    """A cylinder (or a cone frustum with r2 at the far end) centred at `at`."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = _link(name, me, m)
    o.location = at
    o.rotation_euler = rot if rot is not None else {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (-math.pi / 2, 0, 0)}[axis]
    if bevel > 0:
        bev(o, bevel, seg)
    return shade(o, 40)


def ball(name, r, at=(0, 0, 0), m=None, scale=(1, 1, 1), n=20):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=max(6, n // 2), radius=r)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = _link(name, me, m)
    o.location, o.scale = at, scale
    return shade(o, 80)


def tube(name, pts, r, m, n=10, r2=None, cyclic=False, caps=True):
    """A pipe through the points; r2: radius at the last point (tapered)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 1.0
    cu.bevel_resolution = max(0, (n - 4) // 2)
    cu.use_fill_caps = caps
    cu.resolution_u = 6
    sp = cu.splines.new("NURBS" if len(pts) > 2 else "POLY")
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        t = i / max(1, len(pts) - 1)
        sp.points[i].co = (*p, 1)
        sp.points[i].radius = r if r2 is None else r + (r2 - r) * t
    if len(pts) > 2:
        sp.order_u = min(4, len(pts))
        sp.use_endpoint_u = not cyclic
        sp.use_cyclic_u = cyclic
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    cu.materials.append(m)
    return shade(to_mesh(o), 60)


def loft(name, rings, m, closed=True, caps=True, smooth=35):
    """Skin over cross-sections: rings is a list of equally long lists of points."""
    n = len(rings[0])
    verts = [p for r in rings for p in r]
    faces = []
    for i in range(len(rings) - 1):
        for j in range(n if closed else n - 1):
            k = (j + 1) % n
            faces.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
    if caps and closed:
        faces.append(tuple(range(n)))
        faces.append(tuple((len(rings) - 1) * n + j for j in range(n)))
    return mesh(name, verts, faces, m, smooth)


def extrude(name, outline, depth, m, plane="YZ", at=(0, 0, 0), bevel=0.0, seg=2, smooth=35):
    """A flat outline [(a, b), ...] given thickness, centred on the third axis.
    plane 'YZ' suits side profiles of cars (a = along the car, b = up)."""
    def p(a, b, t):
        return {"YZ": (t, a, b), "XZ": (a, t, b), "XY": (a, b, t)}[plane]
    n = len(outline)
    v = [p(a, b, -depth / 2) for a, b in outline] + [p(a, b, depth / 2) for a, b in outline]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    f += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    o = mesh(name, v, f, m, smooth)
    o.location = at
    if bevel > 0:
        bev(o, bevel, seg)
    return o


# -------------------------------------------------------------- modifiers --
def bev(o, width, seg=2, angle=30):
    b = o.modifiers.new("bevel", "BEVEL")
    b.width, b.segments, b.limit_method, b.angle_limit = width, seg, "ANGLE", math.radians(angle)
    b.harden_normals = False
    return o


def subsurf(o, levels=2):
    s = o.modifiers.new("subsurf", "SUBSURF")
    s.levels = s.render_levels = levels
    return shade(o, 60)


def mirror(o, axis="X"):
    """Mirror across the world plane x = 0 (or y / z)."""
    apply(o)
    mm = o.modifiers.new("mirror", "MIRROR")
    mm.use_axis = [axis == "X", axis == "Y", axis == "Z"]
    mm.use_clip = True
    mm.merge_threshold = 0.0005
    return o


def cut(o, tool, keep=False, op="DIFFERENCE"):
    """Boolean `tool` out of `o` (or op='UNION' / 'INTERSECT') and apply it."""
    b = o.modifiers.new("cut", "BOOLEAN")
    b.operation, b.object, b.solver = op, tool, "EXACT"
    apply(o)
    if not keep:
        bpy.data.objects.remove(tool, do_unlink=True)
    return o


def apply(o):
    """Bakes location, rotation, scale and modifiers into the mesh."""
    ang = o.get("gf_smooth", 35)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    me.transform(o.matrix_world)
    if o.matrix_world.determinant() < 0:
        me.flip_normals()
    old = o.data
    o.modifiers.clear()
    o.data = me
    o.matrix_world = Matrix.Identity(4)
    if old.users == 0:
        (bpy.data.meshes if isinstance(old, bpy.types.Mesh) else bpy.data.curves).remove(old)
    return shade(o, ang)


def to_mesh(o):
    """A curve object becomes a mesh object."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    me.transform(o.matrix_world)
    n = bpy.data.objects.new(o.name, me)
    bpy.context.scene.collection.objects.link(n)
    bpy.data.objects.remove(o, do_unlink=True)
    return n


def copy(o, at=None, rot=None, scale=None, name=None):
    n = o.copy(); n.data = o.data.copy(); n.name = name or o.name
    bpy.context.scene.collection.objects.link(n)
    if at is not None: n.location = at
    if rot is not None: n.rotation_euler = rot
    if scale is not None: n.scale = scale
    return n


def both(o):
    """Keeps the object and adds its mirror image across x = 0."""
    apply(o)
    n = copy(o)
    n.data.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
    n.data.flip_normals()
    return [o, n]


def objs(*names):
    """All mesh objects, or those whose name starts with one of `names`."""
    r = [o for o in bpy.context.scene.objects if o.type in ("MESH", "CURVE")]
    return [o for o in r if not names or o.name.startswith(tuple(names))]


# ----------------------------------------------------------------- export --
def join(parts, name):
    """One mesh object from many (they stay as they are)."""
    bm = bmesh.new()
    mats = []
    for o in parts:
        c = copy(o)
        apply(c)
        me = c.data
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(max(0.5, o.get("gf_smooth", 35))))
        remap = []
        for mm in (me.materials or [None]):
            mm = mm or mat("default")
            if mm not in mats:
                mats.append(mm)
            remap.append(mats.index(mm))
        part = bmesh.new(); part.from_mesh(me)
        for f in part.faces:
            f.material_index = remap[min(f.material_index, len(remap) - 1)] if remap else 0
        tmp = bpy.data.meshes.new("tmp"); part.to_mesh(tmp); part.free()
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
        bpy.data.objects.remove(c, do_unlink=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for mm in mats:
        me.materials.append(mm)
    return _link(name, me, None)


def bake(o, ao_dist=0.9, ao_rays=40, ground=True, ao_power=1.15, ao_min=0.18):
    """Writes the GF attributes into the joined mesh `o` (AO by ray casting)."""
    me = o.data
    tree = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons], epsilon=0.0)
    rnd = random.Random(7)
    dirs = []
    for i in range(ao_rays):
        z = math.sqrt((i + 0.5) / ao_rays)                     # cosine-weighted hemisphere
        a = i * 2.399963 + rnd.random() * 0.2
        r = math.sqrt(1 - z * z)
        dirs.append((r * math.cos(a), r * math.sin(a), z))
    col = me.color_attributes.get("Col") or me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    me.color_attributes.active_color = col
    me.color_attributes.render_color_index = me.color_attributes.active_color_index
    for u in list(me.uv_layers):
        me.uv_layers.remove(u)
    u0 = me.uv_layers.new(name="mat"); u1 = me.uv_layers.new(name="fx")
    u0, u1 = me.uv_layers["mat"], me.uv_layers["fx"]
    col = me.color_attributes["Col"]                           # new layers move the old ones in memory
    normals = me.corner_normals
    cache = {}
    for p in me.polygons:
        g = me.materials[p.material_index]["gf"]
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index
            n = Vector(normals[li].vector)
            key = (vi, round(n.x, 1), round(n.y, 1), round(n.z, 1))
            ao = cache.get(key)
            if ao is None:
                co = me.vertices[vi].co + n * 0.012
                q = n.to_track_quat("Z", "Y")
                hit = 0.0
                for d in dirs:
                    w = q @ Vector(d)
                    h = tree.ray_cast(co, w, ao_dist)
                    if h[0] is not None:
                        hit += 1.0 - 0.6 * h[3] / ao_dist
                    elif ground and w.z < 0 and co.z / -w.z < ao_dist:
                        hit += 1.0 - 0.6 * (co.z / -w.z) / ao_dist
                ao = max(ao_min, (1.0 - hit / ao_rays)) ** ao_power
                cache[key] = ao
            col.data[li].color = (enc(g[0]), enc(g[1]), enc(g[2]), ao)
            u0.data[li].uv = (g[3], g[4])
            u1.data[li].uv = (g[5], g[6])
    return o


def export(groups, path, per=None, **kw):
    """groups: {"mesh name": [objects]}. Writes one .glb and prints triangle counts.
    kw goes to bake(); per: {"mesh name": {bake settings of that mesh only}}."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out, info = [], {}
    for name, parts in groups.items():
        for old in [x for x in bpy.data.objects if x.name == name]:
            old.name = name + "_src"
        o = join(parts, name)
        bake(o, **{**kw, **(per or {}).get(name, {})})
        o.name = o.data.name = name
        o.data.calc_loop_triangles()
        info[name] = len(o.data.loop_triangles)
        out.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in out:
        o.select_set(True)
    bpy.context.view_layer.objects.active = out[0]
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_apply=False,
        export_texcoords=True, export_normals=True, export_tangents=False, export_materials="NONE",
        export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True,
        export_animations=False, export_skins=False, export_morph=False, export_extras=False)
    for o in out:
        bpy.data.objects.remove(o, do_unlink=True)
    check(path)
    print("GF export", os.path.basename(path), json.dumps(info), "%.0f KB" % (os.path.getsize(path) / 1024))
    return info


def check(path):
    """Fails if a mesh in the file lacks one of the attributes the game's shader reads."""
    import struct
    with open(path, "rb") as f:
        d = f.read()
    n = struct.unpack("<I", d[12:16])[0]
    j = json.loads(d[20:20 + n])
    for me in j["meshes"]:
        if len(me["primitives"]) != 1:
            raise SystemExit("%s: mesh %s has %d surfaces, must be 1" % (path, me["name"], len(me["primitives"])))
        a = me["primitives"][0]["attributes"]
        for need in ("POSITION", "NORMAL", "COLOR_0", "TEXCOORD_0", "TEXCOORD_1"):
            if need not in a:
                raise SystemExit("%s: mesh %s has no %s" % (path, me["name"], need))


# ---------------------------------------------------------------- preview --
def render(path, size=(640, 400), eye=(4.6, 6.2, 2.7), look=(0, 0, 0.6), lens=50, samples=24,
           transparent=False, ground=None, bg="#c9d3dc", sun=3.2, sun_dir=(-0.5, 0.45, 0.9), fill=0.75, ortho=None):
    """A Cycles picture of the scene. ground: None, a colour, or 'shadow' (only the shadow)."""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 5
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = transparent
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    tmp = []
    w = bpy.data.worlds.new("gfw"); w.use_nodes = True
    nt = w.node_tree
    # Sky gradient: bright above, warm low, dark ground — gives lacquer a clean horizon line.
    tc, mp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    el = rmp.color_ramp.elements
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1
    el[0].position, el[0].color = 0.0, (*lin("#4a4d55"), 1)
    el[1].position, el[1].color = 1.0, (*lin("#dfeaf5"), 1)
    for pos, c in ((0.49, "#6a6c72"), (0.52, "#fff4e2"), (0.70, "#bcd0e6")):
        e = el.new(pos); e.color = (*lin(c), 1)
    nt.links.new(tc.outputs["Generated"], mp.inputs[0]); nt.links.new(mp.outputs[2], mr.inputs[0])
    nt.links.new(mr.outputs[0], rmp.inputs[0]); nt.links.new(rmp.outputs[0], nt.nodes["Background"].inputs[0])
    nt.nodes["Background"].inputs[1].default_value = fill
    sc.world = w
    sd = bpy.data.lights.new("sun", "SUN"); sd.energy = sun; sd.angle = 0.12; sd.color = (1, 0.95, 0.87)
    so = bpy.data.objects.new("sun", sd); so.rotation_euler = Vector(sun_dir).to_track_quat("Z", "Y").to_euler()
    sc.collection.objects.link(so); tmp.append(so)
    if ground is not None:
        g = box("gf_ground", (60, 60, 0.02), (0, 0, -0.011), mat("gf_ground_" + str(ground), ground if ground != "shadow" else "#888888", rough=0.9))
        g.is_shadow_catcher = ground == "shadow"
        tmp.append(g)
    cd = bpy.data.cameras.new("cam"); cd.lens = lens
    if ortho:
        cd.type, cd.ortho_scale = "ORTHO", ortho
    co = bpy.data.objects.new("cam", cd); co.location = eye
    co.rotation_euler = (Vector(eye) - Vector(look)).to_track_quat("Z", "Y").to_euler()
    sc.collection.objects.link(co); tmp.append(co); sc.camera = co
    if not transparent:
        # Flat background behind the object: a camera-visible colour, the sky only lights.
        lp, mix, flat = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeBackground")
        flat.inputs[0].default_value = (*lin(bg), 1)
        nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0]); nt.links.new(nt.nodes["Background"].outputs[0], mix.inputs[1])
        nt.links.new(flat.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], nt.nodes["World Output"].inputs[0])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    for o in tmp:
        bpy.data.objects.remove(o, do_unlink=True)
    sc.world = None
    bpy.data.worlds.remove(w)


def sheet(paths, out, cols):
    """Glues equally sized PNGs into one contact sheet (cheap to look at)."""
    import numpy as np
    ims = []
    for p in paths:
        im = bpy.data.images.load(p)
        a = np.empty(len(im.pixels), dtype=np.float32); im.pixels.foreach_get(a)
        ims.append(a.reshape(im.size[1], im.size[0], im.channels)[::-1, :, :3] if im.channels >= 3 else a)
        bpy.data.images.remove(im)
    h, w = ims[0].shape[:2]
    rows = (len(ims) + cols - 1) // cols
    big = np.ones((rows * h, cols * w, 4), dtype=np.float32)
    for i, a in enumerate(ims):
        y, x = divmod(i, cols)
        big[y * h:(y + 1) * h, x * w:(x + 1) * w, :3] = a
    im = bpy.data.images.new("sheet", cols * w, rows * h)
    im.pixels.foreach_set(big[::-1].ravel())
    im.filepath_raw = out; im.file_format = "PNG"; im.save()


def argv():
    """Arguments after '--' on the command line."""
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
