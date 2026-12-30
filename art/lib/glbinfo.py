"""Prints what is inside a .glb: python art/lib/glbinfo.py file.glb"""
import json, struct, sys
for path in sys.argv[1:]:
    d = open(path, "rb").read()
    n = struct.unpack("<I", d[12:16])[0]
    j = json.loads(d[20:20 + n])
    print(path)
    for me in j["meshes"]:
        p = me["primitives"][0]
        acc = j["accessors"]
        tri = acc[p["indices"]]["count"] // 3
        pos = acc[p["attributes"]["POSITION"]]
        print("  %-12s %6d tris %6d verts  min %s max %s" % (me["name"], tri, pos["count"],
              [round(x, 2) for x in pos["min"]], [round(x, 2) for x in pos["max"]]))
        for a, i in p["attributes"].items():
            print("     %-11s %s %s%s" % (a, acc[i]["type"], acc[i]["componentType"], " norm" if acc[i].get("normalized") else ""))
