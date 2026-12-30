"""Builds the cars (docs/ART.md):

  docker compose run --rm -T blender -t 4 --python art/cars/build.py -- fox bison

No names = all cars and the wheels ("wheels" is a name too). Writes assets/cars/<id>.glb,
thumbs/<id>.png and the entry in cars.json. Flags:
  --look      only a contact sheet in art/cars/out/<id>.png, nothing is exported
  --big=NAME  only one large picture: front, rear, side, nose, back, top, chase, low
  --fast      export without the thumbnail
  --thumb     only the thumbnail; leaves the .glb and cars.json alone, so two can run at once
"""
import importlib, json, os, sys, time
sys.path[:0] = ["/work/art/lib", "/work/art/cars", "/work/art/cars/models"]
from kit import *
import wheels
import numpy as np

ROOT, OUT = "/work/assets/cars", "/work/art/cars/out"
# id: (paint, paint2), the factory colours of scripts/data/cars.gd
PAINT = {
    "bee": ("f3b61f", "1d1f26"), "turtle": ("5d8a4a", "e8dfc4"), "hopper": ("7ac142", "f4f1e6"), "hedgehog": ("a8693f", "2a2d35"),
    "swift": ("2b6fd6", "f4f6fa"), "bison": ("7b3a26", "e3c28a"), "fox": ("f0641e", "f6f2e8"), "raven": ("23283a", "8fa3c8"),
    "ray": ("18b5b0", "0e2a3d"), "rhino": ("7d8791", "f2c230"), "widow": ("17171c", "d3202f"), "scorpion": ("d6a343", "4a2a5e"),
    "phoenix": ("d8261c", "f7b32b"), "mammoth": ("e9eef2", "6b4a35"), "fenrir": ("39424f", "a9e4ff"), "kraken": ("123f4f", "7ff0c8"),
}
# the thumbnail light and camera, the same for every car
CAM = Vector((5.9, 5.6, 2.75)).normalized()
LIGHT = dict(sun=2.7, sun_dir=(0.10, 0.62, 0.95), fill=0.80)
VIEWS = {
    "front": (CAM, 50), "rear": (Vector((-4.3, -6.4, 3.1)).normalized(), 50), "side": (Vector((1, 0.001, 0.12)).normalized(), 85),
    "nose": (Vector((0.10, 1, 0.22)).normalized(), 70), "back": (Vector((-0.02, -1, 0.30)).normalized(), 70),
    "top": (Vector((0.02, -0.25, 1)).normalized(), 70), "chase": (Vector((0.02, -1, 0.42)).normalized(), 50),
    "low": (Vector((3.2, 6.2, 0.75)).normalized(), 50),
}


def frame(obs, d, lens, size, fill):
    """Eye and target so that the objects fill `fill` (width, height) of the picture, centred."""
    P3 = np.array([tuple(o.matrix_world @ v.co) for o in obs for v in o.data.vertices])
    right = Vector((-d.y, d.x, 0)).normalized()
    up = d.cross(right).normalized()
    f = lens / 36.0 * 2                                   # half width = 1 at this focal length
    asp = size[0] / size[1]
    c, dist = Vector(P3.mean(axis=0)), 8.0
    for _ in range(12):
        q = P3 - np.array(c)
        z = dist - q @ np.array(d)
        x, y = f * (q @ np.array(right)) / z, f * asp * (q @ np.array(up)) / z
        c += right * float((x.max() + x.min()) / 2 * dist / f) + up * float((y.max() + y.min()) / 2 * dist / f / asp)
        k = max((x.max() - x.min()) / 2 / fill[0], (y.max() - y.min()) / 2 / fill[1])
        dist *= k ** 0.9
    return c + d * dist, c


def load(cid):
    """Models a car into an empty scene; returns its Car record. What the module made is the body."""
    reset()
    a, b = PAINT[cid]
    set_paint("#" + a, "#" + b)
    car = Car(cid)
    importlib.import_module(cid).build(car)
    clear_wheels(car)
    return car


def stage(car):
    """Swaps the parts for the joined body as the game will see it and puts the wheels on."""
    parts = objs()
    body = gf.join(parts, "body_view")
    for o in parts:
        bpy.data.objects.remove(o, do_unlink=True)
    ws = wheels.mount(car)
    bpy.context.view_layer.update()
    return [body] + ws


def picture(obs, view, path, size=(500, 312), samples=12, fill=(0.86, 0.84), **kw):
    d, lens = VIEWS[view]
    eye, look = frame(obs, d, lens, size, fill)
    k = dict(LIGHT)
    if view in ("rear", "back", "chase"):
        k["sun_dir"] = (-0.25, -0.45, 1.0)
    elif view == "side":
        k["sun_dir"] = (0.8, 0.35, 0.9)
    gf.render(path, size, eye, look, lens, samples, ground=kw.pop("ground", "#8b929a"), **k, **kw)


def pixels(path):
    im = bpy.data.images.load(path)
    a = np.empty(len(im.pixels), dtype=np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(im.size[1], im.size[0], im.channels)[::-1].copy()
    bpy.data.images.remove(im)
    return a


def save(a, path):
    h, w = a.shape[:2]
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[:, :, :a.shape[2]] = a
    im = bpy.data.images.new("sheet", w, h)
    im.pixels.foreach_set(rgba[::-1].ravel())
    im.filepath_raw, im.file_format = path, "PNG"
    im.save()
    bpy.data.images.remove(im)


def shrink(a, w):
    """Box filter down to w pixels wide."""
    h = round(a.shape[0] * w / a.shape[1])
    ys, xs = np.linspace(0, a.shape[0], h + 1).astype(int), np.linspace(0, a.shape[1], w + 1).astype(int)
    r = np.add.reduceat(np.add.reduceat(a, ys[:-1], axis=0), xs[:-1], axis=1)
    return r / (np.diff(ys)[:, None, None] * np.diff(xs)[None, :, None])


def look(car, samples=10):
    """Contact sheet: front and rear three-quarter, side, nose, and tiny ones for the silhouette."""
    obs = stage(car)
    names = ["front", "rear", "side", "nose"]
    ims = []
    for v in names:
        p = "%s/_%s_%s.png" % (OUT, car.id, v)
        picture(obs, v, p, samples=samples)
        ims.append(pixels(p)[:, :, :3])
        os.remove(p)
    h, w = ims[0].shape[:2]
    big = np.ones((2 * h, 2 * w, 3), dtype=np.float32)
    for i, a in enumerate(ims):
        big[(i // 2) * h:(i // 2 + 1) * h, (i % 2) * w:(i % 2 + 1) * w] = a
    for i, a in enumerate((shrink(ims[1], 90), shrink(ims[0], 90))):
        y, x = 2 * h - a.shape[0] - 6, 6 + i * 96
        big[y:y + a.shape[0], x:x + 90] = a
    save(big, "%s/%s.png" % (OUT, car.id))


def thumb(car):
    obs = stage(car)
    d, lens = VIEWS["front"]
    pts = np.array([tuple(o.matrix_world @ v.co) for o in obs for v in o.data.vertices])
    right = np.array((-d.y, d.x, 0)) / math.hypot(d.x, d.y)
    wide = np.ptp(pts @ right)
    f = 0.86 * min(1.0, (wide / 4.6)) ** 0.35            # small cars look a little smaller
    picture(obs, "front", "%s/thumbs/%s.png" % (ROOT, car.id), (512, 320), 96, (f, 0.90), ground="shadow", transparent=True)


def g3(p):
    """Blender -> Godot coordinates."""
    return [round(p[0], 3), round(p[2], 3), round(-p[1], 3)]


def record(car, obs):
    p = np.array([tuple(o.matrix_world @ v.co) for o in obs for v in o.data.vertices])
    s = np.ptp(p, axis=0)
    return {
        "size": [round(float(s[0]), 3), round(float(p[:, 2].max()), 3), round(float(s[1]), 3)],
        "wheels": [{"style": w["style"], "pos": g3(w["at"]), "r": w["r"], "w": w["w"], "steer": w["steer"]} for w in car.wheels],
        "exhaust": [g3(q) for q in car.exhaust], "mount": g3(car.mount), "muzzle": g3(car.muzzle),
        "head": [g3(q) for q in car.head], "tail": [g3(q) for q in car.tail],
    }


def write_json(cid, rec):
    path = ROOT + "/cars.json"
    d = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
    d[cid] = rec
    d = {k: d[k] for k in PAINT if k in d}
    rows = []
    for k, v in d.items():
        w = ",\n    ".join(json.dumps(x) for x in v["wheels"])
        rest = ",\n   ".join('"%s": %s' % (a, json.dumps(b)) for a, b in v.items() if a != "wheels")
        rows.append(' "%s": {\n   %s,\n   "wheels": [\n    %s]}' % (k, rest, w))
    with open(path + ".tmp", "w", encoding="utf-8", newline="\n") as f:
        f.write("{\n" + ",\n".join(rows) + "\n}\n")
    os.replace(path + ".tmp", path)


def build_wheels(pic_only=False):
    reset()
    groups = {}
    for s, make in wheels.STYLES.items():
        groups[s] = wheels.fit(make())
    if not pic_only:
        info = gf.export(groups, ROOT + "/wheels.glb", ground=False, ao_dist=0.6)
        over = {k: v for k, v in info.items() if v > 700}
        if over:
            raise SystemExit("wheels over 700 triangles: %s" % over)
    for ps in groups.values():
        for o in ps:
            bpy.data.objects.remove(o, do_unlink=True)
    n = len(wheels.STYLES)
    obs = []
    for i, s in enumerate(wheels.STYLES):
        o = bpy.data.objects.new("w", wheels.template(s).data)
        bpy.context.scene.collection.objects.link(o)
        o.location = ((i % 5) * 1.0, 0, 0.40 + (n - 1 - i) // 5 * 0.95)
        o.scale, o.rotation_euler = (0.27, 0.38, 0.38), (0, 0, math.radians(62))
        obs.append(o)
    gf.render(OUT + "/wheels.png", (1250, 780), (2.0, 7.5, 1.6), (2.0, 0, 1.33), 58, 20, ground="#8b929a", sun=3.4, sun_dir=(0.3, 0.8, 0.8), fill=0.95)


def main():
    a = gf.argv()
    flags = {x.split("=")[0]: (x.split("=") + [""])[1] for x in a if x.startswith("--")}
    names = [x for x in a if not x.startswith("--")] or ["wheels"] + list(PAINT)
    bad = []
    for cid in names:
        t = time.time()
        if cid == "wheels":
            build_wheels("--look" in flags)
            continue
        car = load(cid)
        if "--look" in flags or "--big" in flags:
            tally()
            if "--big" in flags:
                obs = stage(car)
                for v in flags["--big"].split(","):
                    picture(obs, v, "%s/%s_%s.png" % (OUT, cid, v), (1100, 690), 24)
            else:
                look(car)
        elif "--thumb" in flags:
            thumb(car)
        else:
            info = gf.export({"body": objs()}, "%s/%s.glb" % (ROOT, cid))
            if info["body"] > 6000:
                bad.append("%s has %d triangles, 6000 allowed" % (cid, info["body"]))
            obs = stage(car)
            write_json(cid, record(car, obs))
            if "--fast" not in flags:
                car = load(cid)
                thumb(car)
        print("== %s %.0f s" % (cid, time.time() - t))
    if bad:
        raise SystemExit("OVER BUDGET: " + "; ".join(bad))


main()
