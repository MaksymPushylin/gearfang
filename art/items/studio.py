"""The photo studio of the icons: one camera, one light and one finish for all of them.

shoot() joins everything in the scene, frames it to FILL of the picture, renders the object,
its shadow and its glow separately and puts them together over transparency.
"""
import numpy as np
from kit import *

PX, SS = 256, 2                       # icon size, supersampling
(YAW, PITCH), FILL = VIEW, 0.84


# ------------------------------------------------------------------ pictures --
def load(path):
    im = bpy.data.images.load(path)
    a = np.empty(len(im.pixels), dtype=np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(im.size[1], im.size[0], im.channels)[::-1].copy()
    bpy.data.images.remove(im)
    return a


def save(path, a):
    """a: rows from the top, sRGB values, straight alpha."""
    if a.shape[2] == 3:
        a = np.dstack([a, np.ones(a.shape[:2], np.float32)])
    im = bpy.data.images.new("out", a.shape[1], a.shape[0], alpha=True)
    im.alpha_mode = "STRAIGHT"
    im.pixels.foreach_set(np.clip(a[::-1], 0, 1).astype(np.float32).ravel())
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.filepath_raw = path; im.file_format = "PNG"; im.save()
    bpy.data.images.remove(im)


def to_srgb(x):
    x = np.clip(x, 0, None)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-9), 1 / 2.4) - 0.055)


def to_lin(x):
    return np.where(x <= 0.04045, x / 12.92, np.power((x + 0.055) / 1.055, 2.4))


def shrink(a, n):
    """Area resampling to n x n (premultiplied linear values)."""
    def w(m):
        e = np.arange(n + 1) * m / n
        r = np.zeros((n, m), np.float32)
        for i in range(n):
            for j in range(int(e[i]), min(m, int(math.ceil(e[i + 1])))):
                r[i, j] = max(0.0, min(e[i + 1], j + 1) - max(e[i], j))
        return r / r.sum(1, keepdims=True)
    return np.einsum("ij,jkc,lk->ilc", w(a.shape[0]), a, w(a.shape[1]), optimize=True)


def blur(a, sigma):
    h, w = a.shape[:2]
    fy, fx = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]
    g = np.exp(-2 * (math.pi * sigma) ** 2 * (fx ** 2 + fy ** 2))[..., None]
    return np.fft.irfft2(np.fft.rfft2(a, axes=(0, 1)) * g, s=(h, w), axes=(0, 1)).astype(np.float32)


def neutral(c):
    """Khronos PBR Neutral: colours stay as painted, only highlights are rolled off."""
    s, d = 0.76, 0.15
    x = c.min(-1, keepdims=True)
    c = c - np.where(x < 0.08, x - 6.25 * x * x, 0.04)
    p = c.max(-1, keepdims=True)
    k = 1 - s
    n = 1 - k * k / np.maximum(p + k - s, 1e-6)
    g = 1 - 1 / (d * (p - n) + 1)
    return np.where(p < s, c, (c * n / np.maximum(p, 1e-6)) * (1 - g) + n * g)


# -------------------------------------------------------------------- light --
def area(name, at, look, size, power, color, R, c, basis, spread=180):
    """A soft box; `at` in units of the object's radius: right, away from the camera, up."""
    d = bpy.data.lights.new(name, "AREA")
    d.shape = "RECTANGLE"
    d.size, d.size_y = size[0] * R, size[1] * R
    d.energy, d.color, d.spread = power * R * R, color, math.radians(spread)
    o = bpy.data.objects.new(name, d)
    o.location = c + basis @ (Vector(at) * R)
    o.rotation_euler = (o.location - (c + basis @ (Vector(look) * R))).to_track_quat("Z", "Y").to_euler()
    o.visible_camera = False
    bpy.context.scene.collection.objects.link(o)
    return o


def world(level):
    """What polished metal sees: a dark floor, a bright horizon, a calm sky, a white ceiling."""
    w = bpy.data.worlds.new("studio"); w.use_nodes = True
    nt = w.node_tree
    tc, sp, mr = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeMapRange")
    rmp, bg = nt.nodes.new("ShaderNodeValToRGB"), nt.nodes["Background"]
    mr.inputs[1].default_value, mr.inputs[2].default_value = -1, 1
    el = rmp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (*lin("#30353f"), 1)
    el[1].position, el[1].color = 1.0, (*lin("#ffffff"), 1)
    for pos, col in ((0.24, "#4a515e"), (0.40, "#8b94a4"), (0.475, "#e9e6df"), (0.53, "#b4c2d6"), (0.62, "#5f6d84"), (0.80, "#8d9db6")):
        e = el.new(pos); e.color = (*lin(col), 1)
    nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], mr.inputs[0])
    nt.links.new(mr.outputs[0], rmp.inputs[0]); nt.links.new(rmp.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = level
    bpy.context.scene.world = w
    return w


# ------------------------------------------------------------------- camera --
def camera(o, fill, lift):
    """The camera always looks from YAW, PITCH; lens and shift are picked so that the object
    fills the frame exactly."""
    n = len(o.data.vertices)
    v = np.empty(n * 3, np.float32); o.data.vertices.foreach_get("co", v)
    M = np.array(o.matrix_basis)
    v = v.reshape(n, 3) @ M[:3, :3].T + M[:3, 3]
    lo, hi = v.min(0), v.max(0)
    c, R = Vector((lo + hi) / 2), float(np.linalg.norm(hi - lo)) / 2
    a, b = math.radians(YAW), math.radians(PITCH)
    d = Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)))
    cd = bpy.data.cameras.new("cam"); co = bpy.data.objects.new("cam", cd)
    bpy.context.scene.collection.objects.link(co)
    co.location = c + d * R * 8
    co.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    m = co.rotation_euler.to_matrix()
    p = (v - np.array(co.location)) @ np.array(m)
    x, y = p[:, 0] / -p[:, 2], p[:, 1] / -p[:, 2]
    w, h = x.max() - x.min(), y.max() - y.min()
    T = max(w, h) / fill
    cd.sensor_width, cd.lens = 36, 36 / T
    cd.shift_x, cd.shift_y = float((x.max() + x.min()) / 2 / T), float((y.max() + y.min()) / 2 / T) - lift
    cd.clip_end = R * 40
    bpy.context.scene.camera = co
    return c, R, Matrix.Rotation(a, 3, "Z"), float(lo[2])


# ------------------------------------------------------------------ picture --
def finish_materials(o):
    """Metals get two white cards to mirror (one low in front, one around the camera) — only they
    see them, enamel keeps its colour. Lamps write their light into the "glow" pass.
    -> True if anything shines."""
    a, b = math.radians(YAW), math.radians(PITCH)
    eye = Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)))
    low = Vector((0.297, -0.857, -0.42)).normalized()
    shines = False
    for m in o.data.materials:
        if not m:
            continue
        nt = m.node_tree
        p = nt.nodes["Principled BSDF"]

        def new(kind, op=None):
            n = nt.nodes.new(kind)
            if op:
                n.operation = op
            return n

        def feed(sock, dst):                           # the same source (or value) as another input has
            if sock.links:
                nt.links.new(sock.links[0].from_socket, dst)
            else:
                dst.default_value = sock.default_value
        if m.get("card"):
            tc, add = new("ShaderNodeTexCoord"), new("ShaderNodeMath", "ADD")
            for i, (d, lo, hi, k) in enumerate(((low, 0.74, 0.98, 0.62), (eye, 0.80, 1.0, 0.40))):
                dot, mr = new("ShaderNodeVectorMath", "DOT_PRODUCT"), new("ShaderNodeMapRange")
                mr.interpolation_type = "SMOOTHSTEP"
                dot.inputs[1].default_value = d
                mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[4].default_value = lo, hi, k * m["card"]
                nt.links.new(tc.outputs["Reflection"], dot.inputs[0]); nt.links.new(dot.outputs["Value"], mr.inputs[0])
                nt.links.new(mr.outputs[0], add.inputs[i])
            feed(p.inputs["Base Color"], p.inputs["Emission Color"])
            nt.links.new(add.outputs[0], p.inputs["Emission Strength"])
        if m.get("glow"):
            shines = True
            mul, out = new("ShaderNodeVectorMath", "SCALE"), new("ShaderNodeOutputAOV")
            out.aov_name = "glow"
            c = p.inputs["Emission Color"]
            if c.links:
                nt.links.new(c.links[0].from_socket, mul.inputs[0])
            else:
                mul.inputs[0].default_value = c.default_value[:3]
            k = new("ShaderNodeMath", "MULTIPLY")
            k.inputs[1].default_value = m["glow"]
            feed(p.inputs["Emission Strength"], k.inputs[0])
            nt.links.new(k.outputs[0], mul.inputs["Scale"])
            nt.links.new(mul.outputs[0], out.inputs["Color"])
    return shines


def shoot(path, yaw=YAW, pitch=PITCH, fill=FILL, lift=0.012, shadow=0.55, glow=1.0, expo=1.12, sat=1.08, key=1.0, rim=1.0, samples=48, ss=SS, floor=True):
    # samples are per rendered pixel: with ss=2 every pixel of the icon gets 4 x 48 = 192
    import time
    t = [time.time()]
    sc = bpy.context.scene
    src = objs()
    o = fuse(src, "icon")
    for x in src:
        bpy.data.objects.remove(x, do_unlink=True)
    t.append(time.time())
    # yaw, pitch: from where the object should be seen; the object turns, the camera stays
    ax = Vector((math.cos(math.radians(YAW)), math.sin(math.radians(YAW)), 0))
    o.matrix_basis = Matrix.Rotation(math.radians(pitch - PITCH), 4, ax) @ Matrix.Rotation(math.radians(YAW - yaw), 4, "Z")
    c, R, B, z0 = camera(o, fill, lift)
    world(0.72)
    area("key", (-2.7, -2.6, 3.4), (0, 0, 0), (2.6, 2.6), 190 * key, (1.0, 0.95, 0.88), R, c, B)
    area("top", (0.3, 0.9, 4.2), (0, 0, 0), (2.4, 1.6), 80 * key, (1.0, 0.98, 0.95), R, c, B)
    area("fill", (3.4, -2.6, 0.7), (0, 0, 0), (2.4, 2.4), 34, (0.72, 0.84, 1.0), R, c, B)
    area("rimR", (3.0, 2.6, 1.3), (0, 0, 0), (0.9, 3.0), 190 * rim, (0.66, 0.83, 1.0), R, c, B)
    area("rimL", (-3.1, 2.4, 1.9), (0, 0, 0), (0.8, 2.6), 120 * rim, (0.90, 0.95, 1.0), R, c, B)

    sc.render.engine = "CYCLES"
    cy = sc.cycles
    cy.device, cy.samples, cy.use_adaptive_sampling = "CPU", samples, True
    cy.adaptive_threshold = 0.012
    cy.use_denoising, cy.denoiser = True, "OPENIMAGEDENOISE"
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 7, 3, 4, 6
    cy.caustics_reflective = cy.caustics_refractive = False
    cy.sample_clamp_indirect = 6.0
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = PX * ss
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "OPEN_EXR"
    sc.render.image_settings.color_mode, sc.render.image_settings.color_depth = "RGBA", "32"
    tmp = "/tmp/shoot/"
    os.makedirs(tmp, exist_ok=True)

    vl = bpy.context.view_layer
    shines = finish_materials(o)
    if shines and glow > 0:                            # the light of lamps goes to its own picture
        vl.aovs.add().name = "glow"
        sc.use_nodes = True
        nt = sc.node_tree; nt.nodes.clear()
        rl, cp, fo = nt.nodes.new("CompositorNodeRLayers"), nt.nodes.new("CompositorNodeComposite"), nt.nodes.new("CompositorNodeOutputFile")
        fo.base_path = tmp
        fo.format.file_format, fo.format.color_mode, fo.format.color_depth = "OPEN_EXR", "RGB", "32"
        fo.file_slots[0].path = "emit_"
        nt.links.new(rl.outputs["Image"], cp.inputs[0]); nt.links.new(rl.outputs["glow"], fo.inputs[0])
    sc.render.filepath = tmp + "body.exr"
    bpy.ops.render.render(write_still=True)
    t.append(time.time())
    body = load(tmp + "body.exr")
    emit = load(tmp + "emit_%04d.exr" % sc.frame_current)[..., :3] if shines and glow > 0 else None

    a = np.clip(body[..., 3:4], 0, 1)
    rgb = neutral(np.clip(body[..., :3] / np.maximum(a, 1e-4), 0, 60) * expo)
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    rgb = np.clip(lum[..., None] + (rgb - lum[..., None]) * sat, 0, 1)
    out, oa = rgb * a, a

    if shadow > 0 and floor:
        sc.use_nodes = False
        o.visible_camera = False
        g = box("floor", (R * 30, R * 30, 0.01), (c.x, c.y, z0 - 0.005), mat("floor", "#8a8f98", rough=1.0))
        g.is_shadow_catcher = True
        for l in ("rimR", "rimL", "fill"):
            bpy.data.objects[l].hide_render = True
        sc.render.resolution_x = sc.render.resolution_y = PX // 2     # it is blurred anyway
        cy.samples = 40
        sc.render.filepath = tmp + "shade.exr"
        bpy.ops.render.render(write_still=True)
        sh = np.repeat(np.repeat(np.clip(load(tmp + "shade.exr")[..., 3:4], 0, 1), ss * 2, 0), ss * 2, 1)
        n = sh.shape[0]
        e = np.minimum(np.arange(n), n - 1 - np.arange(n)) / n
        e = np.clip(e / 0.09, 0, 1); e = e * e * (3 - 2 * e)
        sh = blur(sh, ss * 1.6) * (e[:, None] * e[None])[..., None] * shadow      # never touches the border
        dark_ = np.array(lin("#06080c"), np.float32)
        out, oa = out + dark_ * sh * (1 - oa), oa + sh * (1 - oa)

    if emit is not None:
        g = np.minimum(emit, 6.0)
        n = g.shape[0]
        g = (blur(g, n * 0.012) * 0.20 + blur(g, n * 0.040) * 0.26) * glow
        g = g / (1 + g.max(-1, keepdims=True) * 0.55)
        ga = np.clip(g.max(-1, keepdims=True), 0, 1)
        oa2 = 1 - (1 - oa) * (1 - ga)
        out, oa = np.minimum(out + g * (1 - out * 0.7), oa2), oa2

    pic = np.dstack([out, oa])
    if ss > 1:
        pic = pic.reshape(PX, ss, PX, ss, 4).mean((1, 3))
    al = np.clip(pic[..., 3:4], 0, 1)
    col = to_srgb(pic[..., :3] / np.maximum(al, 1e-4))
    soft_ = blur(np.dstack([col * al, al]), 1.0)                                      # a touch of sharpness
    ref = soft_[..., :3] / np.maximum(soft_[..., 3:4], 1e-3)
    col = np.clip(col + (col - ref) * 0.35 * (al > 0.95), 0, 1)
    save(path, np.dstack([np.where(al > 0.004, col, 0.05), np.where(al > 0.004, al, 0)]))
    t.append(time.time())
    print("   %d faces: join %.1f, picture %.1f, shadow and finish %.1f s" % (len(o.data.polygons), t[1] - t[0], t[2] - t[1], t[3] - t[2]), flush=True)


# ------------------------------------------------------------ contact sheets --
def over(icon, px, bg):
    """An icon shrunk to px on a flat colour, as the game shows it -> sRGB."""
    a = np.dstack([to_lin(icon[..., :3]) * icon[..., 3:4], icon[..., 3:4]])
    a = shrink(a, px)
    b = np.array(lin(bg), np.float32)
    return to_srgb(a[..., :3] + b * (1 - a[..., 3:4]))


def board(files, out, px=96, cols=8, bg=PANEL, pad=6, zoom=1, tiles=None):
    """Many icons on one sheet. tiles: background of every icon (rarity colours)."""
    ims = [load(f) for f in files]
    rows = (len(ims) + cols - 1) // cols
    s = (px + pad * 2)
    big = np.ones((rows * s, cols * s, 3), np.float32) * to_srgb(np.array(lin(bg), np.float32))
    for i, a in enumerate(ims):
        y, x = divmod(i, cols)
        t = tiles[i % len(tiles)] if tiles else bg
        big[y * s + 1:(y + 1) * s - 1, x * s + 1:(x + 1) * s - 1] = to_srgb(np.array(lin(t), np.float32))
        big[y * s + pad:y * s + pad + px, x * s + pad:x * s + pad + px] = over(a, px, t)
    if zoom > 1:
        big = np.repeat(np.repeat(big, zoom, 0), zoom, 1)
    save(out, big)
