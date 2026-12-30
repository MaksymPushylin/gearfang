"""Looks at the finished files the way the game does (docs/ART.md):

  docker compose run --rm -T blender -t 4 --python art/cars/check.py -- fox bison

Reads assets/cars/*.glb and cars.json, tests the numbers (one mesh, budget, wheels on the
ground and free of the body, symmetry, lamps on the surface) and renders every car from
its vertex data into art/cars/out/check_<id>.png. Flags:
  --test   only the numbers
  --where  lists the points that touch the wheels or have no twin on the other side
  --thumbs only a sheet of the garage pictures on the dark of the menus, out/check_thumbs.png
  --all    one picture with all cars in a grid, art/cars/out/check_all.png
"""
import json, os, sys
sys.path[:0] = ["/work/art/lib", "/work/art/cars"]
from kit import *
import numpy as np

ROOT, OUT = "/work/assets/cars", "/work/art/cars/out"
src = open("/work/art/cars/build.py", encoding="utf-8").read().replace("\nmain()\n", "\n")
B = {}
exec(compile(src, "build.py", "exec"), B)          # frame(), VIEWS, PAINT


def B3(p):
    """Godot -> Blender coordinates."""
    return Vector((p[0], -p[2], p[1]))


def load(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    for o in new:
        o.data.transform(o.matrix_world)
        o.parent, o.matrix_world = None, Matrix.Identity(4)
    return {o.name.split(".")[0]: o for o in new}


def shader(name, a, b, shade=0.65):
    """Reads what bake() stored: colour, AO, metal, roughness, emission, paint mask."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t, L = m.node_tree.nodes, m.node_tree.links
    bs = t.get("Principled BSDF")
    col = t.new("ShaderNodeVertexColor")
    gam = t.new("ShaderNodeGamma"); gam.inputs[1].default_value = 2.2
    L.new(col.outputs[0], gam.inputs[0])
    uv0, uv1 = t.new("ShaderNodeUVMap"), t.new("ShaderNodeUVMap")
    s0, s1 = t.new("ShaderNodeSeparateXYZ"), t.new("ShaderNodeSeparateXYZ")
    L.new(uv0.outputs[0], s0.inputs[0]); L.new(uv1.outputs[0], s1.inputs[0])

    def math_(op, x, y, z=None):
        n = t.new("ShaderNodeMath"); n.operation = op
        for i, q in enumerate((x, y) + ((z,) if z is not None else ())):
            if isinstance(q, (int, float)):
                n.inputs[i].default_value = q
            else:
                L.new(q, n.inputs[i])
        return n.outputs[0]

    def mix(f, x, y, mode="MIX"):
        n = t.new("ShaderNodeMix"); n.data_type, n.blend_type = "RGBA", mode
        for i, q in ((0, f), (6, x), (7, y)):
            if isinstance(q, (int, float)):
                n.inputs[i].default_value = q
            elif isinstance(q, tuple):
                n.inputs[i].default_value = q
            else:
                L.new(q, n.inputs[i])
        return n.outputs[2]
    mask = s1.outputs[1]
    second, main = math_("GREATER_THAN", mask, 0.25), math_("GREATER_THAN", mask, 0.75)
    tint = mix(second, (1, 1, 1, 1), (*lin("#" + b), 1))
    tint = mix(main, tint, (*lin("#" + a), 1))
    base = mix(1.0, gam.outputs[0], tint, "MULTIPLY")
    ao = math_("ADD", math_("MULTIPLY", col.outputs[1], shade), 1 - shade)
    cmb = t.new("ShaderNodeCombineColor")
    for i in range(3):
        L.new(ao, cmb.inputs[i])
    L.new(mix(1.0, base, cmb.outputs[0], "MULTIPLY"), bs.inputs["Base Color"])
    L.new(s0.outputs[0], bs.inputs["Metallic"]); L.new(s0.outputs[1], bs.inputs["Roughness"])
    L.new(second, bs.inputs["Coat Weight"])
    bs.inputs["Coat Roughness"].default_value = 0.06
    L.new(base, bs.inputs["Emission Color"]); L.new(math_("MULTIPLY", s1.outputs[0], 6.0), bs.inputs["Emission Strength"])
    return m, col, uv0, uv1


def dress(o, m):
    mat_, col, uv0, uv1 = m
    col.layer_name = o.data.color_attributes[0].name
    uv0.uv_map, uv1.uv_map = o.data.uv_layers[0].name, o.data.uv_layers[1].name
    o.data.materials.clear()
    o.data.materials.append(mat_)


def verts(o):
    return np.array([tuple(v.co) for v in o.data.vertices])


def test(cid, body, wh, rec):
    """Prints what is wrong with a car."""
    v, bad = verts(body), []
    n = len(body.data.polygons)
    if n > 6000:
        bad.append("%d triangles" % n)
    if v[:, 2].min() < 0.02:
        bad.append("body touches the ground: %.3f" % v[:, 2].min())
    # left and right: every vertex has a twin
    from mathutils.kdtree import KDTree
    kd = KDTree(len(v))
    for i, p in enumerate(v):
        kd.insert(p, i)
    kd.balance()
    odd = [p for p in v if kd.find((-p[0], p[1], p[2]))[2] > 0.012]
    if "--where" in sys.argv and odd:
        far = [p for p in odd if kd.find((-p[0], p[1], p[2]))[2] > 0.04]
        print("      %s: %d points without a twin nearer than 4 cm" % (cid, len(far)), [tuple(round(float(t), 2) for t in p) for p in far[:: max(1, len(far) // 8)]][:8])
    tree = BVHTree.FromPolygons([tuple(p) for p in v], [tuple(p.vertices) for p in body.data.polygons])
    for w in rec["wheels"]:
        c = B3(w["pos"])
        if abs(c.z - w["r"]) > 0.002:
            bad.append("wheel off the ground")
        for ang in ((0, 22, -22) if w["steer"] else (0,)):
            q = v - np.array(c)
            a = math.radians(ang)
            x, y = q[:, 0] * math.cos(a) + q[:, 1] * math.sin(a), -q[:, 0] * math.sin(a) + q[:, 1] * math.cos(a)
            r = np.hypot(y, q[:, 2])
            ins = (np.abs(x) < w["w"] / 2 * 0.97) & (r < w["r"] * 0.985) & (r > w["r"] * 0.55)
            if ins.sum() and c.x > 0 and "--where" in sys.argv:
                for p in v[ins][:12]:
                    print("      %s %+3d deg  x %.3f y %.3f z %.3f   from hub: r %.3f of %.3f, side %.3f" % (cid, ang, p[0], p[1], p[2], math.hypot(p[1] - c.y, p[2] - c.z), w["r"], p[0] - c.x))
            if ins.sum() and c.x > 0:
                bad.append("%s wheel%s cuts %d body points (deepest %.3f)" % ("front" if c.y > 0 else "rear", " at %+d deg" % ang if ang else "", ins.sum(), (w["r"] - r[ins]).max()))
    for k in ("head", "tail", "exhaust"):
        for p in rec[k]:
            d = tree.find_nearest(B3(p))[3]
            if d > 0.09:
                bad.append("%s %s is %.2f m off the body" % (k, p, d))
    m = B3(rec["mount"])
    h = tree.ray_cast(m + Vector((0, 0, 0.5)), Vector((0, 0, -1)))
    if h[0] is None or abs(h[0].z - m.z) > 0.03:
        bad.append("mount floats: %s" % ("nothing below" if h[0] is None else "%.3f" % (h[0].z - m.z)))
    # what stands above the mount, where the weapon will be (0.8 m long, 0.3 m wide)
    q = v - np.array(m)
    up = (np.abs(q[:, 0]) < 0.15) & (np.abs(q[:, 1]) < 0.42) & (q[:, 2] > 0.05)
    note = " | above the mount: %d points" % up.sum() if up.sum() else ""
    s = rec["size"]
    print("%-9s %5d tris  %.2f x %.2f x %.2f  odd %3d%s%s" % (cid, n, s[0], s[1], s[2], len(odd), note, ("  !! " + "; ".join(bad)) if bad else "  ok"))


def assemble(cid, body, wh, rec, at=(0, 0, 0)):
    a, b = B["PAINT"][cid]
    m = shader(cid, a, b)
    dress(body, m)
    out = [body]
    for w in rec["wheels"]:
        t = wh[w["style"]].copy()
        t.data = t.data.copy()
        bpy.context.scene.collection.objects.link(t)
        dress(t, m)
        c = B3(w["pos"])
        t.location, t.scale = c, (w["w"], w["r"], w["r"])
        t.rotation_mode, t.rotation_euler = "XYZ", (0, 0, 0 if c.x > 0 else math.pi)
        out.append(t)
    for o in out:
        o.location = Vector(o.location) + Vector(at)
    return out


def main():
    a = gf.argv()
    flags = [x for x in a if x.startswith("--")]
    rec = json.load(open(ROOT + "/cars.json", encoding="utf-8"))
    names = [x for x in a if not x.startswith("--")] or list(rec)
    if "--thumbs" in flags:
        reset()
        sheet = np.ones((4 * 320, 4 * 512, 3), dtype=np.float32) * np.array((0.137, 0.161, 0.204), dtype=np.float32)
        for i, cid in enumerate(names):
            p = "%s/thumbs/%s.png" % (ROOT, cid)
            if os.path.exists(p):
                a = B["pixels"](p)
                y, x = (i // 4) * 320, (i % 4) * 512
                k = a[:, :, 3:4]
                sheet[y:y + 320, x:x + 512] = sheet[y:y + 320, x:x + 512] * (1 - k) + a[:, :, :3] * k
        B["save"](sheet, OUT + "/check_thumbs.png")
        return
    if "--all" in flags:
        reset()
        wh = load(ROOT + "/wheels.glb")
        obs = []
        for i, cid in enumerate(names):
            body = load("%s/%s.glb" % (ROOT, cid))["body"]
            obs += assemble(cid, body, wh, rec[cid], ((i % 4 - 1.5) * 3.6 + (i // 4) * 1.0, (1.5 - i // 4) * -5.4, 0))
        for o in wh.values():
            o.hide_render = True
        bpy.context.view_layer.update()
        d = Vector((3.0, 6.4, 5.2)).normalized()
        eye, look = B["frame"](obs, d, 60, (1500, 1050), (0.93, 0.93))
        gf.render(OUT + "/check_all.png", (1500, 1050), eye, look, 60, 24, ground="#8b929a", **B["LIGHT"])
        return
    for cid in names:
        reset()
        wh = load(ROOT + "/wheels.glb")
        d = load("%s/%s.glb" % (ROOT, cid))
        if list(d) != ["body"]:
            print("!!", cid, "meshes", list(d))
        test(cid, d["body"], wh, rec[cid])
        if "--test" in flags:
            continue
        obs = assemble(cid, d["body"], wh, rec[cid])
        for o in wh.values():
            o.hide_render = True
        bpy.context.view_layer.update()
        ims = []
        for v in ("front", "rear"):
            p = "%s/_c_%s_%s.png" % (OUT, cid, v)
            B["picture"](obs, v, p, (700, 440), 20)
            ims.append(B["pixels"](p)[:, :, :3])
            os.remove(p)
        B["save"](np.concatenate(ims, axis=1), "%s/check_%s.png" % (OUT, cid))


main()
