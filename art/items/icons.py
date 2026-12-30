"""All icons: who builds what, the order of the sheets, the shooting itself."""
import importlib, time
import numpy as np
from kit import *
import studio

ORDER = ["nuts", "volts", "octane", "badge", "blueprint", "rating", "scrap", "carbon", "titan", "key_rust", "key_port", "key_named",
         "donor_common", "donor_rare", "donor_epic", "donor_legendary", "crate1", "crate2", "crate3",
         "nos", "plate", "ammo", "grip", "magnet", "insure", "engine", "turbo", "tires", "armor", "launcher", "chip",
         "w_rocket", "w_mine", "w_repair", "w_shield", "w_nitro", "w_emp", "w_gun", "w_oil",
         "gift", "chest_1", "chest_2", "chest_3", "chest_4", "chest_5"]
ICONS = ASSETS + "icons/"


def makers():
    m = {}
    for f in ("goods", "boxes", "tuning", "weapons"):
        if os.path.exists("/work/art/items/%s.py" % f):
            m.update(importlib.import_module(f).ALL)
    return m


def build(names, draft=False):
    """Shoots icons. draft: fast and grainy, into art/items/out/draft."""
    m = makers()
    names = names or [n for n in ORDER if n in m]
    out = OUT + "draft/" if draft else ICONS
    for n in names:
        t = time.time()
        reset()
        opt = m[n]() or {}
        if draft:
            opt.update(samples=20, ss=1)
        studio.shoot(out + n + ".png", **opt)
        print("ICON %-16s %.1f s" % (n, time.time() - t), flush=True)
    return [out + n + ".png" for n in names]


def sheets(names=None, draft=False, tag="icons"):
    """art/items/out: 96 px on the panel colour, 48 px on the panel and on the four rarity colours."""
    src = OUT + "draft/" if draft else ICONS
    names = [n for n in (names or ORDER) if os.path.exists(src + n + ".png")]
    f = [src + n + ".png" for n in names]
    studio.board(f, OUT + tag + "_96.png", 96, 9)
    studio.board(f, OUT + tag + "_48.png", 48, 15)
    studio.board(f, OUT + tag + "_48_rarity.png", 48, 15, tiles=list(RARITY.values()))


def check():
    """Every finished icon: size, clear border, how much of the frame it fills. The sheet shows each one
    at 48 px on the rarity tile closest to its own colour, the hardest background it can get."""
    f, tiles, bad = [], [], [n for n in ORDER if not os.path.exists(ICONS + n + ".png")]
    for n in ORDER:
        if n in bad:
            continue
        a = studio.load(ICONS + n + ".png")
        al = a[..., 3]
        ys, xs = np.where(al > 0.6)
        fill = max(np.ptp(xs), np.ptp(ys)) / studio.PX
        edge = max(al[0].max(), al[-1].max(), al[:, 0].max(), al[:, -1].max())
        if a.shape != (studio.PX, studio.PX, 4) or edge > 0.02 or abs(fill - studio.FILL) > 0.02:
            bad.append("%s %s border %.2f fill %.2f" % (n, a.shape, edge, fill))
        c = studio.to_srgb((studio.to_lin(a[..., :3]) * al[..., None]).sum((0, 1)) / al.sum())
        f.append(ICONS + n + ".png")
        tiles.append(min(RARITY.values(), key=lambda t: float(np.linalg.norm(c - studio.to_srgb(np.array(lin(t)))))))
    studio.board(f, OUT + "icons_48_hard.png", 48, 15, tiles=tiles, zoom=2)
    print("CHECK %d icons, problems: %s" % (len(f), bad or "none"))
