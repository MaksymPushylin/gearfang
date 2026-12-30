"""Looks at finished .glb files the way the game does: colour, baked shade, roughness,
glow and paint come from the file, light, sky and fog from the track. A face seen
from behind is painted magenta: the phone would not draw it.
"""
from kit import *
import numpy as np, struct

# Light of each track: sky (zenith, horizon), sun (colour, power, direction), fog density.
LIGHT = {
    "common": dict(zen="#7fb0dc", hor="#e4e9e6", sun="#fff0d6", pw=3.4, dir=(-0.62, -0.5, 0.80), sky=0.75, fog=0.0007, ground="#7f8a72", road="#565b63"),
    "port":   dict(zen="#6da3b4", hor="#ffd0a2", sun="#ffcf9c", pw=3.3, dir=(0.78, -0.42, 0.48), sky=0.66, fog=0.0022, ground="#b3a28b", road="#5b5c63"),
    "canyon": dict(zen="#5aa9d6", hor="#f6dfb4", sun="#fff3d8", pw=4.2, dir=(-0.50, -0.38, 0.90), sky=0.70, fog=0.0016, ground="#d9a062", road="#6b5f5a"),
    "snow":   dict(zen="#31588f", hor="#b9c9e6", sun="#d9dcff", pw=1.5, dir=(-0.60, -0.45, 0.60), sky=0.85, fog=0.0034, ground="#cfdff0", road="#4c5a70"),
    "city":   dict(zen="#0d1730", hor="#2b3f66", sun="#7f9fdc", pw=0.7, dir=(-0.50, -0.40, 0.80), sky=0.75, fog=0.0042, ground="#262f42", road="#1f2634", wet=0.16),
    "garage": dict(zen="#a9b6c9", hor="#b3aca2", sun="#ffe2bd", pw=0.9, dir=(-0.45, -1.00, 0.75), sky=0.42, fog=0.0, ground="#6e6a68", road="#2b2f37"),
    "dock":   dict(zen="#6f86a8", hor="#7c8ea8", sun="#cfe0ff", pw=1.6, dir=(-0.45, -0.75, 1.10), sky=0.42, fog=0.006, ground="#3a4150", road="#2b2f37"),
}
BRIGHT = {"city": dict(pw=2.4, sky=2.6, ground="#4a566e"), "dock": dict(pw=2.6, sky=1.0)}      # night sets are inspected in more light
PAINTS = ["#c8432f", "#2f7f86", "#e6c88e", "#d98a34", "#3c5f86", "#8f3a2c", "#e9e2d0", "#5c8f86"]
FRONT = {k: "-Y" for k in ("chevron_r", "chevron_l", "gantry", "lamp_lens", "billboard", "ramp", "room", "box", "door_l", "door_r", "platform", "floor", "hook", "tunnel", "arch", "overpass")}


def read_glb(path):
    """{mesh name: (vertices, triangles, normals, colour, uv, uv2)} exactly as stored, Blender axes."""
    d = open(path, "rb").read()
    n = struct.unpack("<I", d[12:16])[0]
    j = json.loads(d[20:20 + n]); b = d[28 + n:]
    kinds = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
    size = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}

    def acc(i):
        a = j["accessors"][i]; bv = j["bufferViews"][a["bufferView"]]
        t, c = kinds[a["componentType"]], size[a["type"]]
        x = np.frombuffer(b, t, a["count"] * c, bv.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(a["count"], c)
        return x / np.iinfo(t).max if a.get("normalized") else x
    out = {}
    turn = lambda p: np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)
    for me in j["meshes"]:
        p = me["primitives"][0]; at = p["attributes"]
        out[me["name"]] = (turn(acc(at["POSITION"])), acc(p["indices"]).reshape(-1, 3).astype(int), turn(acc(at["NORMAL"])),
                           acc(at["COLOR_0"]).astype(float), acc(at["TEXCOORD_0"]), acc(at["TEXCOORD_1"]))
    return out


def game_mat(L):
    """The stand-in for the game's shader."""
    m = bpy.data.materials.new("game"); m.use_nodes = True
    t = m.node_tree; N = t.nodes; N.clear()
    def nd(k, **kw):
        x = N.new(k)
        for a, v in kw.items(): setattr(x, a, v)
        return x
    ln = t.links.new
    def ma(op, a, b=None):
        x = nd("ShaderNodeMath", operation=op)
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: ln(v, x.inputs[i])
        return x.outputs[0]
    def mix(f, a, b, how="MIX"):
        x = nd("ShaderNodeMix", data_type="RGBA", blend_type=how)
        for s, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, (int, float)): x.inputs[s].default_value = v
            elif isinstance(v, tuple): x.inputs[s].default_value = v
            else: ln(v, x.inputs[s])
        return x.outputs[2]
    col = nd("ShaderNodeAttribute", attribute_name="Col")
    u0, u1 = nd("ShaderNodeUVMap", uv_map="mat"), nd("ShaderNodeUVMap", uv_map="fx")
    s0, s1 = nd("ShaderNodeSeparateXYZ"), nd("ShaderNodeSeparateXYZ")
    ln(u0.outputs[0], s0.inputs[0]); ln(u1.outputs[0], s1.inputs[0])
    mask = ma("SUBTRACT", 1.0, s1.outputs[1])
    p1, p2 = nd("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="p1"), nd("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="p2")
    paint = mix(ma("GREATER_THAN", mask, 0.75), p2.outputs[0], p1.outputs[0])
    base = mix(ma("GREATER_THAN", mask, 0.25), col.outputs[0], mix(1.0, col.outputs[0], paint, "MULTIPLY"))
    ao = nd("ShaderNodeCombineColor")
    a = ma("ADD", ma("MULTIPLY", col.outputs["Alpha"], 0.75), 0.25)
    for i in range(3): ln(a, ao.inputs[i])
    b = nd("ShaderNodeBsdfPrincipled")
    ln(mix(1.0, base, ao.outputs[0], "MULTIPLY"), b.inputs["Base Color"])
    ln(s0.outputs[0], b.inputs["Metallic"]); ln(ma("SUBTRACT", 1.0, s0.outputs[1]), b.inputs["Roughness"])
    # ambient light like in the game: sky from above, ground from below, dimmed only by the baked shade
    geo, lp, cam = nd("ShaderNodeNewGeometry"), nd("ShaderNodeLightPath"), nd("ShaderNodeCameraData")
    sn = nd("ShaderNodeSeparateXYZ"); ln(geo.outputs["Normal"], sn.inputs[0])
    sky = tuple(L["sky"] * (0.55 * a + 0.45 * c) for a, c in zip(lin(L["zen"]), lin(L["hor"]))); gnd = tuple(L["sky"] * 0.75 * x for x in lin(L["ground"]))
    amb = mix(ma("ADD", ma("MULTIPLY", sn.outputs[2], 0.5), 0.5), (*gnd, 1), (*sky, 1))
    sh = nd("ShaderNodeCombineColor"); k = ma("MULTIPLY", col.outputs["Alpha"], ma("SUBTRACT", 1.0, ma("MULTIPLY", s0.outputs[0], 0.6)))
    for i in range(3): ln(k, sh.inputs[i])
    glow = nd("ShaderNodeCombineColor"); gl = ma("MULTIPLY", s1.outputs[0], 1.7)
    for i in range(3): ln(gl, glow.inputs[i])
    seen = ma("MAXIMUM", lp.outputs["Is Camera Ray"], lp.outputs["Is Glossy Ray"])
    ln(mix(1.0, mix(1.0, mix(1.0, base, amb, "MULTIPLY"), sh.outputs[0], "MULTIPLY"), mix(1.0, base, glow.outputs[0], "MULTIPLY"), "ADD"), b.inputs["Emission Color"])
    ln(seen, b.inputs["Emission Strength"])
    # wrong side -> magenta, distance -> fog
    bad, fog = nd("ShaderNodeEmission"), nd("ShaderNodeEmission")
    bad.inputs[0].default_value = (1, 0, 1, 1); fog.inputs[0].default_value = (*lin(L["hor"]), 1)
    m1, m2, o = nd("ShaderNodeMixShader"), nd("ShaderNodeMixShader"), nd("ShaderNodeOutputMaterial")
    ln(ma("MULTIPLY", geo.outputs["Backfacing"], lp.outputs["Is Camera Ray"]), m1.inputs[0]); ln(b.outputs[0], m1.inputs[1]); ln(bad.outputs[0], m1.inputs[2])
    f = ma("SUBTRACT", 1.0, ma("EXPONENT", ma("MULTIPLY", cam.outputs["View Distance"], -L["fog"])))
    ln(ma("MULTIPLY", f, lp.outputs["Is Camera Ray"]), m2.inputs[0]); ln(m1.outputs[0], m2.inputs[1]); ln(fog.outputs[0], m2.inputs[2])
    ln(m2.outputs[0], o.inputs[0])
    return m


class Stage:
    """A place with the light of one track."""

    def __init__(self, track, **light):
        reset()
        self.L = {**LIGHT[track], **light}
        self.mat = game_mat(self.L)
        self.lib = {}
        self.n = 0

    def load(self, *files):
        for f in files:
            for name, (v, t, no, c, u0, u1) in read_glb(f if "/" in f else DST + f + ".glb").items():
                self.lib[name] = self._mesh(name, v, t, no, c, u0, u1)
        return self

    def _mesh(self, name, v, t, no, c, u0, u1):
        me = bpy.data.meshes.new(name)
        me.from_pydata(v.tolist(), [], t.tolist())
        x = c[:, :3]
        rgb = np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
        a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.concatenate([rgb, c[:, 3:4]], 1).astype(np.float32).ravel())
        idx = t.ravel()
        for nm, u in (("mat", u0), ("fx", u1)):
            me.uv_layers.new(name=nm).data.foreach_set("uv", u[idx].astype(np.float32).ravel())   # as stored: (metal, 1 - rough), (glow, 1 - mask)
        for p in me.polygons: p.use_smooth = True
        me.normals_split_custom_set_from_vertices(no.tolist())
        me.materials.append(self.mat)
        return me

    def put(self, name, x=0, y=0, rz=0, s=1, z=0, c=None, c2="#f2f0e8"):
        o = bpy.data.objects.new("i%d" % self.n, self.lib[name]); self.n += 1
        bpy.context.scene.collection.objects.link(o)
        o.location = (x, y, z); o.rotation_euler = (0, 0, math.radians(rz)); o.scale = s if isinstance(s, tuple) else (s,) * 3
        o["p1"] = [*lin(c or PAINTS[self.n % len(PAINTS)])]; o["p2"] = [*lin(c2)]
        return o

    def slab(self, x0, x1, y0, y1, color, z=0.0, rough=0.9):
        """A flat piece of ground."""
        me = bpy.data.meshes.new("slab"); me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
        a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        for d in a.data: d.color = (*lin(color), 1)
        for nm, uv in (("mat", (0, 1 - rough)), ("fx", (0, 1))):
            for d in me.uv_layers.new(name=nm).data: d.uv = uv
        me.materials.append(self.mat)
        o = bpy.data.objects.new("slab", me); bpy.context.scene.collection.objects.link(o)
        return o

    def road(self, half=9.5, y0=-30, y1=500, verge=1.7, far=900):
        """Straight grey road along Y with a shoulder and broken centre line."""
        L = self.L
        self.slab(-far, far, y0 - 100, y1 + far, L["ground"], -0.04)
        self.slab(-half - verge, half + verge, y0, y1, mixc(L["ground"], L["road"], 0.45), -0.02)
        self.slab(-half, half, y0, y1, L["road"], 0, L.get("wet", 0.55))
        for s in (-1, 1):
            self.slab(s * half - 0.35 * s - 0.09, s * half - 0.35 * s + 0.09, y0, y1, "#e9e6da", 0.012)
        for i in range(int((y1 - y0) / 12)):
            self.slab(-0.09, 0.09, y0 + i * 12, y0 + i * 12 + 5, "#e9e6da", 0.012)

    def lamp(self, x, y, z, color="#fff0d8", power=60, r=0.3):
        """A local light (the game has a few of them in the garage)."""
        d = bpy.data.lights.new("lamp", "POINT"); d.energy, d.color, d.shadow_soft_size = power, lin(color), r
        o = bpy.data.objects.new("lamp", d); o.location = (x, y, z); bpy.context.scene.collection.objects.link(o)

    def shot(self, path, size=(960, 540), eye=(0, -8, 3.2), look=(0, 14, 1.2), lens=24, samples=20, clip_end=3000):
        L, sc = self.L, bpy.context.scene
        sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
        sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces, sc.cycles.diffuse_bounces = samples, True, 2, 0
        sc.render.resolution_x, sc.render.resolution_y = size; sc.render.resolution_percentage = 100
        sc.view_settings.view_transform = "Standard"
        sc.render.image_settings.file_format, sc.render.image_settings.color_mode = "PNG", "RGB"
        if not sc.world:
            w = bpy.data.worlds.new("sky"); w.use_nodes = True; sc.world = w; w.cycles_visibility.diffuse = False   # its diffuse part is in the material
            nt = w.node_tree
            tc, sp, rp = (nt.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB"))
            nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], rp.inputs[0]); nt.links.new(rp.outputs[0], nt.nodes["Background"].inputs[0])
            e = rp.color_ramp.elements
            e[0].position, e[0].color = 0.02, (*lin(L["hor"]), 1); e[1].position, e[1].color = 0.55, (*lin(L["zen"]), 1)
            lp, mx = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMix"); mx.data_type = "FLOAT"
            mx.inputs[2].default_value, mx.inputs[3].default_value = L["sky"], 1.0
            nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); nt.links.new(mx.outputs[0], nt.nodes["Background"].inputs[1])
            sd = bpy.data.lights.new("sun", "SUN"); sd.energy, sd.angle, sd.color = L["pw"], 0.03, lin(L["sun"])
            so = bpy.data.objects.new("sun", sd); so.rotation_euler = Vector(L["dir"]).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(so)
        cd = bpy.data.cameras.new("cam"); cd.lens, cd.clip_end = lens, clip_end
        co = bpy.data.objects.new("cam", cd); co.location = eye
        co.rotation_euler = (Vector(eye) - Vector(look)).to_track_quat("Z", "Y").to_euler()
        sc.collection.objects.link(co); sc.camera = co
        os.makedirs(os.path.dirname(path), exist_ok=True)
        sc.render.filepath = path
        so_, fd = quiet()
        bpy.ops.render.render(write_still=True)
        loud(so_, fd)
        bpy.data.objects.remove(co, do_unlink=True)


def mixc(a, b, t):
    """Mix of two '#rrggbb' colours."""
    f = lambda c: [int(c.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join("%02x" % round(x + (y - x) * t) for x, y in zip(f(a), f(b)))


def quiet():
    """Blender prints every render sample; the log is not needed."""
    sys.stdout.flush()
    fd = os.dup(1); nul = os.open(os.devnull, os.O_WRONLY); os.dup2(nul, 1); os.close(nul)
    return None, fd


def loud(_, fd):
    sys.stdout.flush(); os.dup2(fd, 1); os.close(fd)


def contact(track, only=None, out=None, cell=(400, 300), cols=4, samples=12, angle=None):
    """Every mesh of a file on its own, from its front side; one PNG for all."""
    names = [n for n in read_glb(DST + track + ".glb") if not only or n in only]
    shots = []
    for n in names:
        f = -1 if FRONT.get(n) == "-Y" else 1
        dx, dy, dz = LIGHT[track]["dir"]
        st = Stage(track, **{"dir": (dx, abs(dy) * f, dz), "fog": 0, **BRIGHT.get(track, {})}).load(track)
        me = st.lib[n]
        P = np.array([v.co[:] for v in me.vertices]); lo, hi = P.min(0), P.max(0)
        c, r = Vector((lo + hi) / 2), float(np.linalg.norm(hi - lo)) / 2
        st.slab(-r * 9, r * 9, -r * 9, r * 9, st.L["ground"], min(0.0, lo[2]) - 0.002)
        st.put(n, c=PAINTS[len(shots) % 6])
        f = -1 if FRONT.get(n) == "-Y" else 1
        d = Vector(angle or (0.62 * f, 0.90 * f, 0.38)).normalized()
        e = c + d * r / math.sin(math.atan(12 * cell[1] / cell[0] * 1.5 / 50)) * 0.98
        p = OUT + "cell_%s_%s.png" % (track, n)
        st.shot(p, cell, e, c, 50, samples, clip_end=max(3000, r * 40))
        shots.append(p)
    sheet(shots, out or OUT + "sheet_%s.png" % track, cols)
    for p in shots: os.remove(p)
    print("GF sheet", track, " ".join(names))
