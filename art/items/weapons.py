"""Icons of the weapon buttons: the very models of pickups.py, with round edges, posed for a picture."""
from paint import *
import pickups


def pose(name, rot=(0, 0, 0), **opt):
    put(dress(pickups.ALL[name](True)), rot=rot, scale=1.8)
    return opt


def w_rocket(): return pose("rocket", (0, 6, 20), glow=0.8)
def w_mine():
    o = pose("mine", (14, 0, 12), glow=0.8, rim=1.5)
    edge_light(mat("mine"), "#8fb0e6", 0.30, 3.0)
    return o
def w_repair(): return pose("repair", (0, 0, 14), glow=0.5)
def w_shield(): return pose("shield", (-8, 0, 12), glow=0.4)
def w_nitro(): return pose("nitro", (0, 0, 14), glow=0.7)
def w_emp():
    o = pose("emp", (4, 0, 22), glow=1.0)
    for c in objs("cap"):                              # the pole cap would hide the core from this side
        bpy.data.objects.remove(c, do_unlink=True)
    m = mat("core"); nt, b = m.node_tree, P(m)         # white-hot in the middle, violet at the rim
    lw, rmp = nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeValToRGB")
    lw.inputs[0].default_value = 0.42
    e = rmp.color_ramp.elements
    e[0].position, e[0].color = 0.02, (*lin("#fff3ff"), 1)
    e[1].position, e[1].color = 0.62, (*lin("#6a12e6"), 1)
    k = e.new(0.26); k.color = (*lin("#c274ff"), 1)
    nt.links.new(lw.outputs["Facing"], rmp.inputs[0]); nt.links.new(rmp.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value, m["glow"] = 1.0, 1.0
    b.inputs["Base Color"].default_value = (*lin("#2a0a55"), 1)
    return o


def w_gun():
    o = pose("gun", (22, 0, 122), glow=0.8, rim=1.4, key=1.1)
    P(mat("gunmetal")).inputs["Base Color"].default_value = (*lin("#a3afc4"), 1)
    edge_light(mat("dark"), "#9db8e6", 0.22, 3.0)
    return o
def w_oil():
    o = pose("oil", (0, 0, 16), glow=0.3, rim=1.7)
    edge_light(mat("oil"), "#a9b8ff", 0.45, 2.2)
    P(mat("oilcan")).inputs["Base Color"].default_value = (*lin("#8a6c33"), 1)
    return o


ALL = {f.__name__: f for f in (w_rocket, w_mine, w_repair, w_shield, w_nitro, w_emp, w_gun, w_oil)}
