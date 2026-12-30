"""Materials of the icons: the same enamel, metals, rubber and lamps on every object."""
from kit import *


def P(m):
    return m.node_tree.nodes["Principled BSDF"]


def fresh(name):
    return bpy.data.materials.get(name) is None


# ------------------------------------------------------------------- layers --
def _into(m, sock, value, mask):
    """Mixes `value` into an input of the shader by a mask, keeping what was there."""
    nt, b = m.node_tree, P(m)
    s = b.inputs[sock]
    mx = nt.nodes.new("ShaderNodeMix")
    rgba = s.type == "RGBA"
    mx.data_type = "RGBA" if rgba else "FLOAT"
    A, B, F = (mx.inputs[6], mx.inputs[7], mx.outputs[2]) if rgba else (mx.inputs[2], mx.inputs[3], mx.outputs[0])
    if s.links:
        nt.links.new(s.links[0].from_socket, A)
    else:
        A.default_value = s.default_value
    if hasattr(value, "is_output"):
        nt.links.new(value, B)
    else:
        B.default_value = (*lin(value), 1) if rgba else value
    nt.links.new(mask, mx.inputs[0])
    nt.links.new(F, s)


def noise(m, scale=4.0, lo=0.45, hi=0.6, stretch=(1, 1, 1), detail=5.0, seed=0.0, kind="noise"):
    """A soft-edged mask 0..1 from noise in metres of the model."""
    nt = m.node_tree
    tc, mp, mr = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping"), nt.nodes.new("ShaderNodeMapRange")
    mp.inputs["Scale"].default_value = stretch
    mp.inputs["Location"].default_value = (seed, seed * 1.7, seed * 0.6)
    if kind == "noise":
        t = nt.nodes.new("ShaderNodeTexNoise")
        t.inputs["Detail"].default_value = detail
        src = 0
    else:
        t = nt.nodes.new("ShaderNodeTexVoronoi")
        src = 0
    t.inputs["Scale"].default_value = scale
    mr.inputs[1].default_value, mr.inputs[2].default_value = lo, hi
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs["Vector"])
    nt.links.new(t.outputs[src], mr.inputs[0])
    return mr.outputs[0]


def bump(m, height, strength=0.2, dist=0.02):
    nt, b = m.node_tree, P(m)
    n = nt.nodes.new("ShaderNodeBump")
    n.inputs["Strength"].default_value, n.inputs["Distance"].default_value = strength, dist
    nt.links.new(height, n.inputs["Height"])
    if b.inputs["Normal"].links:
        nt.links.new(b.inputs["Normal"].links[0].from_socket, n.inputs["Normal"])
    nt.links.new(n.outputs[0], b.inputs["Normal"])
    return m


def stain(m, color, scale=4.0, lo=0.48, hi=0.62, rough=None, metal=None, bump_=0.0, **kw):
    """Patches of another colour: rust, dirt, chipped paint."""
    k = noise(m, scale, lo, hi, **kw)
    _into(m, "Base Color", color, k)
    if rough is not None:
        _into(m, "Roughness", rough, k)
    if metal is not None:
        _into(m, "Metallic", metal, k)
    if bump_:
        bump(m, k, bump_)
    return m


def fade(m, color, z0, z1, axis=2):
    """The colour changes along an axis from z0 to z1 (metres)."""
    nt = m.node_tree
    tc, sp, mr = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeMapRange")
    mr.inputs[1].default_value, mr.inputs[2].default_value = z0, z1
    nt.links.new(tc.outputs["Object"], sp.inputs[0]); nt.links.new(sp.outputs[axis], mr.inputs[0])
    _into(m, "Base Color", color, mr.outputs[0])
    b = P(m)
    if b.inputs["Emission Strength"].default_value > 0:
        _into(m, "Emission Color", color, mr.outputs[0])
    return m


def edge_light(m, color="#9fc4ff", power=0.35, sharp=3.0):
    """A light contour on dark things: without it they drown in the asphalt panel."""
    nt, b = m.node_tree, P(m)
    lw, pw, ml = nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMath")
    lw.inputs[0].default_value = 0.5
    pw.operation, pw.inputs[1].default_value = "POWER", sharp
    ml.operation, ml.inputs[1].default_value = "MULTIPLY", power
    nt.links.new(lw.outputs["Facing"], pw.inputs[0]); nt.links.new(pw.outputs[0], ml.inputs[0])
    b.inputs["Emission Color"].default_value = (*lin(color), 1)
    nt.links.new(ml.outputs[0], b.inputs["Emission Strength"])
    return m


# ---------------------------------------------------------------- materials --
def lamp(name, color, power=2.2, glow=True):
    """Something that shines. power is the brightness itself, 1 = as bright as a lit white wall
    (much more burns the hue out to white); glow is the strength of the halo around it, 0 = none."""
    if not fresh(name):
        return mat(name)
    m = mat(name, color, 0.0, 0.35, coat=0.6)
    P(m).inputs["Emission Color"].default_value = (*lin(color), 1)
    P(m).inputs["Emission Strength"].default_value = power
    m["glow"] = float(glow)
    return m


def enamel(name, color, rough=0.32, coat=1.0, grain=0.0):
    if not fresh(name):
        return mat(name)
    m = mat(name, color, 0.0, rough, coat=coat)
    if grain:
        bump(m, noise(m, 60, 0.3, 0.7), grain, 0.004)
    return m


def metal(name, color, rough=0.25, brushed=0.0, coat=0.0, body=0.0):
    """body: share of plain colour under the shine, keeps gold yellow where it reflects the floor."""
    if not fresh(name):
        return mat(name)
    m = mat(name, color, 1.0 - body, rough, coat=coat)
    m["card"] = 1.0                                    # see studio.finish_materials()
    _into(m, "Roughness", min(1.0, rough * 1.25), noise(m, 3, 0.35, 0.7, detail=1))
    if brushed:
        bump(m, noise(m, 26, 0.2, 0.8, stretch=(1, 1, 14), detail=2), brushed, 0.006)
    return m


def gold(): return metal("gold", "#ffbe2e", 0.22, body=0.14)
def gold_e(): return metal("gold_e", "#ffe9a6", 0.18, body=0.15)
def gold_d(): return metal("gold_d", "#d0830f", 0.34, body=0.2)
def chrome(): return metal("chrome", "#dfe6ef", 0.12)
def alu(): return metal("alu", "#c2cad6", 0.30)
def alu_e(): return metal("alu_e", "#eef3f9", 0.22)
def iron(): return metal("iron", "#737e90", 0.36)
def iron_e(): return metal("iron_e", "#b9c5d6", 0.26)
def brass(): return metal("brass", "#e0a045", 0.26)
def copper(): return metal("copper_i", "#e88a52", 0.26)
def ink(): return enamel("ink", "#232a36", 0.38, 0.7)
def ink_e(): return enamel("ink_e", "#66758e", 0.35, 0.7)
def paper(): return enamel("paper", "#f4f2ea", 0.34, 0.8)
def red(): return enamel("red_i", "#dd3324")
def red_e(): return enamel("red_ie", "#ff8f78")
def blue(): return enamel("blue_i", "#1f66cc")
def blue_e(): return enamel("blue_ie", "#86bcff")
def yellow(): return enamel("yellow_i", "#ffc61a")
def yellow_e(): return enamel("yellow_ie", "#ffe58a")


def rubber(name="rubber_i", color="#262a33"):
    if not fresh(name):
        return mat(name)
    m = mat(name, color, 0.0, 0.62, coat=0.12)
    P(m).inputs["Sheen Weight"].default_value = 0.35
    P(m).inputs["Sheen Tint"].default_value = (*lin("#a9c4ea"), 1)
    P(m).inputs["Sheen Roughness"].default_value = 0.4
    return bump(m, noise(m, 80, 0.3, 0.7), 0.12, 0.004)


def dress(parts):
    """The models of pickups.py have simple materials; in a picture they get the metal and the
    lamps of the other icons."""
    for m in {m for o in flat(parts) for m in o.data.materials if m and m.get("gf")}:
        g, b = m["gf"], P(m)
        if g[5] > 0:                                   # lamps: keep the hue, glow around
            c = b.inputs["Base Color"].default_value
            b.inputs["Base Color"].default_value = (c[0] * 0.55, c[1] * 0.55, c[2] * 0.55, 1)
            b.inputs["Emission Strength"].default_value = 0.35 + 0.75 * g[5]
            m["glow"] = 2.6 if g[5] > 0.25 else 0.0
        elif g[3] > 0.5:
            b.inputs["Metallic"].default_value = 1.0
            b.inputs["Roughness"].default_value = 0.26
            m["card"] = 0.8
    return parts


# ------------------------------------------------------------- small details --
def screw(r=0.05, h=0.03, m=None):
    """A dome-head hex socket screw standing on z = 0."""
    m = m or alu()
    p = [(r, 0.0), (r, h * 0.45), (r * 0.86, h * 0.85), (r * 0.55, h), (r * 0.5, h)]
    s = lathe("screw", p, m, 24, 50, caps=False)
    q = lathe("socket", [(r * 0.5, h), (r * 0.46, h * 0.45), (0.0, h * 0.35)], ink(), 6, 30, caps=False)
    return [s, q]


def rivet(r=0.05, m=None, at=(0, 0, 0), to=(0, 0, 1)):
    m = m or alu()
    p = [(r * math.cos(a), r * 0.55 * math.sin(a)) for a in [math.pi / 2 * i / 6 for i in range(6)]] + [(0.0, r * 0.55)]
    return aim(lathe("rivet", p, m, 20, 70, caps=False), at, Vector(at) + Vector(to))
