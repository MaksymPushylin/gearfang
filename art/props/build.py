"""Builds the scenery: docker compose run --rm -T blender -t 4 --python art/props/build.py -- [names] [options]

names: common garage port canyon snow city dock; none = all.
--sheet   contact sheet of the finished file(s) -> art/props/out/sheet_<name>.png
--scene   composed picture(s) from the driver's height -> art/props/out/scene_<name>.png
--look    only the pictures, no rebuild
--only=a,b  contact sheet of these meshes only
--big     the contact sheet with large cells -> big_<name>.png;  --angle=x,y,z  seen from there
"""
import sys; sys.path[:0] = ["/work/art/lib", "/work/art/props"]
import importlib, time
from kit import *
import preview

ALL = ["common", "garage", "port", "canyon", "snow", "city", "dock"]


def note(track, info, points):
    """props.json: size of every mesh in Godot axes (x, up, z), triangles and useful points."""
    path = DST + "props.json"
    data = json.load(open(path)) if os.path.exists(path) else {}
    sec = {}
    for name, (v, t, *_) in preview.read_glb(DST + track + ".glb").items():
        lo, hi = v.min(0), v.max(0)
        d = {"size": [round(float(hi[i] - lo[i]), 2) for i in (0, 2, 1)], "tris": len(t)}
        if points.get(name):
            d["points"] = {k: [[round(p[0], 3), round(p[2], 3), round(-p[1], 3)] for p in ps] for k, ps in points[name].items()}
        sec[name] = d
    data[track] = sec
    lines = ['  "%s": {\n%s\n  }' % (k, ",\n".join('    "%s": %s' % (n, json.dumps(d)) for n, d in data[k].items())) for k in ALL if k in data]
    open(path, "w", newline="\n").write("{\n" + ",\n".join(lines) + "\n}\n")


def main():
    a = argv()
    names = [x for x in a if not x.startswith("-")] or ALL
    only = next((x[7:].split(",") for x in a if x.startswith("--only=")), None)
    for n in names:
        mod, t = importlib.import_module("p_" + n), time.time()
        if "--look" not in a:
            reset()
            groups = mod.build()
            export(groups, DST + n + ".glb", per=getattr(mod, "BAKE", None), **getattr(mod, "BAKE_ALL", {}))
            note(n, {}, getattr(mod, "POINTS", {}))
        if "--sheet" in a or only:
            ang = next((tuple(map(float, x[8:].split(","))) for x in a if x.startswith("--angle=")), None)
            preview.contact(n, only, angle=ang, **(dict(cell=(800, 600), cols=2, out=OUT + "big_%s.png" % n) if "--big" in a else {}))
        if "--scene" in a and hasattr(mod, "scene"):
            mod.scene(preview)
        print("GF %s %.0f s" % (n, time.time() - t))


main()
