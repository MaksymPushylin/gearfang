"""Builds everything in assets/items. From the project folder:

  docker compose run --rm -T blender -t 4 --python art/items/build.py                      all
  docker compose run --rm -T blender -t 4 --python art/items/build.py -- pickups           pickups.glb
  docker compose run --rm -T blender -t 4 --python art/items/build.py -- fx                fx.glb
  docker compose run --rm -T blender -t 4 --python art/items/build.py -- icons nuts volts  some icons
  ... -- draft nuts volts               fast pictures while modelling (art/items/out/draft.png)
  ... -- big nuts volts                 finished icons at full size (art/items/out/big.png)
  ... -- sheet                          all finished icons at 96 and 48 px (art/items/out)
  ... -- check                          size, border and frame of all icons + each on its hardest tile
  ... -- look pickups|fx [names]        quick pictures of the light meshes (art/items/out)
  ... -- proof pickups|fx               the finished .glb read back and drawn from its vertex data
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *


def models(which):
    import importlib
    return importlib.import_module(which).ALL


def glb(which):
    """All meshes of a module -> one file. Only things that lie on something get shade from below."""
    reset()
    groups = {k: flat(fn()) for k, fn in models(which).items()}
    for parts in groups.values():
        for o in parts:                               # free the names for the finished meshes
            o.name = o.data.name = "part"
    low = {k: {"ground": True} for k in ("mine_live", "ice", "launcher")}
    export(groups, ASSETS + which + ".glb", per=low, ao_dist=0.45, ground=False)


def proof(which):
    """Reads the finished .glb back and draws it from its vertex data, the way the game does."""
    reset()
    bpy.ops.import_scene.gltf(filepath=ASSETS + which + ".glb")
    m = bpy.data.materials.new("proof"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    col = nt.nodes.new("ShaderNodeVertexColor"); col.layer_name = "Color"
    gam = nt.nodes.new("ShaderNodeGamma"); gam.inputs[1].default_value = 2.2
    mul = nt.nodes.new("ShaderNodeVectorMath"); mul.operation = "SCALE"
    nt.links.new(col.outputs[0], gam.inputs[0]); nt.links.new(gam.outputs[0], mul.inputs[0]); nt.links.new(col.outputs[1], mul.inputs["Scale"])
    nt.links.new(mul.outputs[0], b.inputs["Base Color"]); nt.links.new(gam.outputs[0], b.inputs["Emission Color"])
    for uv, i, sock in (("UVMap", 0, "Metallic"), ("UVMap", 1, "Roughness"), ("UVMap.001", 0, "Emission Strength")):
        u, x = nt.nodes.new("ShaderNodeUVMap"), nt.nodes.new("ShaderNodeSeparateXYZ")
        u.uv_map = uv; nt.links.new(u.outputs[0], x.inputs[0])
        if sock == "Emission Strength":
            k = nt.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 6.0
            nt.links.new(x.outputs[i], k.inputs[0]); nt.links.new(k.outputs[0], b.inputs[sock])
        else:
            nt.links.new(x.outputs[i], b.inputs[sock])
    all_ = [o for o in bpy.data.objects if o.type == "MESH"]
    print("  names:", [(o.name, o.data.name) for o in all_])
    n = 5 if len(all_) > 8 else 4
    for i, o in enumerate(all_):
        o.data.materials.clear(); o.data.materials.append(m)
        o.rotation_mode = "XYZ"
        o.location = ((i % n - (n - 1) / 2) * 1.45, -(i // n) * 1.5, 0)
        o.rotation_euler = (o.rotation_euler.x, 0, 0.5)
    rows = (len(all_) + n - 1) // n
    c = (0, -(rows - 1) * 0.75, 0)
    render(OUT + "proof_%s.png" % which, (1200, 250 * rows + 60), (0.0, c[1] - 9, 8.5), c, lens=66, samples=24, bg="#4c525c")


def tiny(paths, out, px=40, zoom=4, cols=8):
    """The same pictures as the player sees them from afar: px pixels, enlarged without smoothing."""
    import numpy as np
    small = []
    for p in paths:
        im = bpy.data.images.load(p)
        w, h = im.size
        a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, im.channels)[..., :3] ** 2.2
        n = w // px
        a = a[:px * n, :px * n].reshape(px, n, px, n, 3).mean((1, 3)) ** (1 / 2.2)
        small.append(np.repeat(np.repeat(a, zoom, 0), zoom, 1))
    while len(small) % cols:
        small.append(np.zeros_like(small[0]))
    big = np.concatenate([np.concatenate(small[i:i + cols], 1) for i in reversed(range(0, len(small), cols))], 0)
    im = bpy.data.images.new("tiny", big.shape[1], big.shape[0])
    im.pixels.foreach_set(np.dstack([big, np.ones(big.shape[:2], np.float32)]).ravel())
    im.filepath_raw = out; im.file_format = "PNG"; im.save()


def look(which, names):
    """Contact sheet: front, side and top view of every mesh + how it looks at 40 px."""
    m = models(which)
    names = names or list(m)
    shots = []
    for name in names:
        reset()
        parts = m[name]()
        o = fuse(parts, "x")
        for p in flat(parts):
            bpy.data.objects.remove(p, do_unlink=True)
        o.data.calc_loop_triangles()
        lo, hi = bounds(o)
        print("  %-10s %4d tris  %s" % (name, len(o.data.loop_triangles), " x ".join("%.2f" % a for a in hi - lo)))
        c = tuple((lo + hi) / 2)
        for i, e in enumerate(((1.6, -3.4, 1.3), (-3.6, 1.0, 1.0), (0.5, -1.2, 3.6))):
            p = OUT + "look/%s_%d.png" % (name, i)
            render(p, (240, 240), tuple(Vector(e) * 1.35 * max(hi - lo) / 1.1 + Vector(c)), c, lens=118, samples=10, bg="#4c525c")
            shots.append(p)
    sheet(shots, OUT + "look_%s.png" % which, min(6, len(shots)))
    tiny([q for q in shots if q[-5] in "01"], OUT + "tiny_%s.png" % which)


a = argv()
cmd = a[0] if a else "all"
if cmd in ("pickups", "all"):
    glb("pickups")
if cmd in ("fx", "all"):
    glb("fx")
if cmd == "proof":
    proof(a[1])
if cmd == "look":
    look(a[1], a[2:])
if cmd in ("icons", "all"):
    import icons
    icons.build(a[1:])
if cmd == "draft":                                    # fast pictures while modelling: one big sheet
    import icons, studio
    f = icons.build(a[1:], True)
    studio.board(f, OUT + "draft.png", 256, min(4, len(f)), pad=4)
    rar = list(RARITY.values())
    studio.board(f * 2, OUT + "draft_48.png", 48, len(f), zoom=3, tiles=[PANEL] * len(f) + [rar[(i * 3 + 1) % 4] for i in range(len(f))])
if cmd == "big":                                      # finished icons at full size on the panel colour
    import icons, studio
    studio.board([icons.ICONS + n + ".png" for n in a[1:]], OUT + "big.png", 256, min(4, len(a) - 1), pad=4)
if cmd in ("sheet", "all"):
    import icons
    icons.sheets(a[1:] or None)
if cmd in ("check", "all"):
    import icons
    icons.check()
