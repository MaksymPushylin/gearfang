"""Checks the finished scenery: docker compose run --rm -T blender -t 4 --python art/props/check.py -- [names]

Per mesh: triangles against the budget, height of the lowest point, free road under
arches and bridges, and holes: rays from all around count the faces that are hit from
behind (the phone does not draw them, so one sees through the prop there).
"""
import sys; sys.path[:0] = ["/work/art/lib", "/work/art/props"]
from kit import *
from preview import read_glb
from mathutils.bvhtree import BVHTree

FILES = {"common": "barrier tyres cone chevron_r chevron_l gantry lamp_lens stand lamp flag ramp billboard drone", "garage": "room platform",
         "port": "container crane ship warehouse tank forklift pallets bollard buoy", "canyon": "rock_a rock_b rock_c mesa arch cactus_a cactus_b bush skull pump tower trailer",
         "snow": "pine_a pine_b rock_a rock_b peak cabin pylon gondola fence mound tunnel", "city": "tower_a tower_b tower_c block shop sign_v overpass kiosk hydrant tree car_parked", "dock": "box door_l door_r floor hook"}
MANY = "barrier tyres cone container rock_a rock_b rock_c cactus_a cactus_b bush pine_a pine_b fence mound tree".split()       # placed by the hundred
BIG = "gantry stand crane ship mesa arch peak tunnel tower_a tower_b tower_c block overpass cabin warehouse".split()             # set pieces
HIGH = "gantry lamp flag billboard drone crane ship arch tower pylon gondola tunnel tower_a tower_b tower_c block sign_v overpass hook warehouse".split()   # also seen from below
LOW = {"buoy": -.36, "lamp_lens": -.25, "drone": None, "floor": -.6, "gondola": 0, "hook": 0}
# free space: (half width, height) that a ray along Y must cross
FREE = {("common", "gantry"): [(11.9, 5.0)], ("canyon", "arch"): [(12.9, 1.0), (11.5, 5.0), (4.0, 12.9)], ("snow", "tunnel"): [(12.4, 6.5)], ("city", "overpass"): [(14.9, 6.2), (12.0, 7.9)]}


def look_at(f, name, v, t):
    """Shares of rays that meet a face from behind, and where."""
    tree = BVHTree.FromPolygons(v.tolist(), t.tolist())
    lo, hi = Vector(v.min(0)), Vector(v.max(0)); c, r = (lo + hi) / 2, (hi - lo).length / 2
    q, hits, bad = rng(1), 0, {}
    for i in range(9000):
        if name == "room":                                               # from the places where the menu camera stands
            a = V(q.uniform(-4.8, 4.8), q.uniform(-9, -6.2), q.uniform(1.0, 2.6)); b = V(q.uniform(-6, 6), q.uniform(-5, 8), q.uniform(0, 4.8)); d = (b - a).normalized()
        elif name == "box":
            a = V(q.uniform(-7, 7), q.uniform(-11, -6), q.uniform(.6, 4)); b = V(q.uniform(-1.6, 1.6), q.uniform(-3.2, 3.2), q.uniform(0, 3.2)); d = (b - a).normalized()
        else:
            az, el = q.uniform(0, TAU), math.radians(q.uniform(-35 if name in HIGH else -3, 38))
            d = -V(math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))
            x = d.cross(V(0, 0, 1)).normalized(); y = x.cross(d); k, g = r * math.sqrt(q.random()), q.uniform(0, TAU)
            a = c + x * k * math.cos(g) + y * k * math.sin(g) - d * r * 2.2
            if a.z < .5 and name not in ("hook", "gondola", "lamp_lens", "sign_v"):    # nobody looks up through the ground
                if d.z <= 0: continue
                a += d * ((.5 - a.z) / d.z)
                if all(lo[k] - .3 < a[k] < hi[k] + .3 for k in range(3)): continue
        p, n, _, _ = tree.ray_cast(a, d)
        if p is None: continue
        hits += 1
        if n.dot(d) > 1e-4:
            s = max(.05, r / 12); key = tuple(round(k / s) for k in p); bad.setdefault(key, []).append(p)
    n = sum(len(b) for b in bad.values())
    top = sorted(bad.values(), key=len, reverse=True)[:4]
    return n / max(1, hits), ["(%.2f %.2f %.2f)x%d" % (*(sum(ps, Vector()) / len(ps)), len(ps)) for ps in top if len(ps) > 1 or n > 3]


def main():
    names = [x for x in argv() if not x.startswith("-")] or list(FILES); fails = 0
    for f in names:
        M = read_glb(DST + f + ".glb"); want = FILES[f].split()
        if sorted(M) != sorted(want): fails += 1; print("GF FAIL %s: missing %s, extra %s" % (f, set(want) - set(M), set(M) - set(want)))
        for name in want:
            if name not in M: continue
            v, t, no, col, u0, u1 = M[name]; w = []
            lim = 9000 if name == "room" else 350 if name in MANY else 2500 if name in BIG else 1200
            if len(t) > lim: w.append("%d triangles, limit %d" % (len(t), lim))
            z = LOW.get(name, 0)
            if z is not None and not -.12 <= v[:, 2].min() - z <= .06: w.append("lowest point (%.2f %.2f %.2f)" % tuple(v[v[:, 2].argmin()]))
            a, b, c = (v[t[:, k]] for k in range(3))
            area = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
            if (area < 1e-9).sum(): w.append("empty triangle at (%.2f %.2f %.2f)" % tuple(a[area.argmin()]))
            if not np.isfinite(v).all() or abs(np.linalg.norm(no, axis=1) - 1).max() > .05: w.append("bad normals")
            if col.shape[1] != 4 or len(u1) != len(v): w.append("vertex data incomplete")
            if (f, name) in FREE:
                tree = BVHTree.FromPolygons(v.tolist(), t.tolist())
                for hw, h in FREE[f, name]:
                    for i in range(41):
                        for j in range(12):
                            p = tree.ray_cast(V(-hw + 2 * hw * i / 40, -200, .3 + (h - .3) * j / 11), V(0, 1, 0))[0]
                            if p: w.append("road blocked at (%.1f %.1f %.1f)" % tuple(p)); break
                        else: continue
                        break
            s, where = look_at(f, name, v, t) if name != "lamp_lens" else (0, [])      # the lens is a one-sided disc
            ok = "FAIL" if w else "hole" if s > .004 else "ok  "
            fails += bool(w)
            print("GF %s %-7s %-10s %5d tris  behind %.2f%% %s %s" % (ok, f, name, len(t), s * 100, "; ".join(w), " ".join(where) if s > .001 else ""))
    print("GF check done, failures: %d" % fails)


import numpy as np
main()
