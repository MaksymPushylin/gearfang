"""Pipeline check: docker compose run --rm blender --python art/lib/selftest.py"""
import sys; sys.path.insert(0, "/work/art/lib")
from gf import *
reset()
set_paint("#d8261c", "#f2f0e8")
paint = mat("paint", "#ffffff", 0.0, 0.3, paint=MAIN)
dark = mat("dark", "#22252c", 0.0, 0.7)
glow = mat("glow", "#ffd27a", 0.0, 0.4, emit=1.0)
steel = mat("steel", "#aab2bd", 0.9, 0.35)
b = box("body", (1.8, 3.6, 0.7), (0, 0, 0.75), paint, 0.12, 3)
for y in (-1.15, 1.15):
    cut(b, cyl("arch", 0.5, 4, (0, y, 0.45), dark, "X"))
box("cab", (1.4, 1.6, 0.6), (0, -0.2, 1.35), dark, 0.15, 3)
both(cyl("lamp", 0.14, 0.1, (0.6, 1.8, 0.8), glow, "Y", bevel=0.02))
for y in (-1.15, 1.15):
    both(cyl("wheel", 0.42, 0.3, (0.8, y, 0.42), steel, "X", bevel=0.05))
render("/work/art/lib/out/selftest.png", (480, 300), ground="#8d949c")
export({"body": objs()}, "/work/art/lib/out/selftest.glb")
