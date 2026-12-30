"""Measures the finished pictograms: strokes and gaps thinner than LIM px (tips of claws and flames are left out).
sh art/ui/py.sh art/ui/thin.py [limit] [name ...]"""
import os
import re
import sys
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from vec_path import raster

SRC = os.path.join(HERE, "..", "..", "assets", "ui")
K, PAD = 3, 10                   # pixels per unit, margin so that the outside is open
FAR = 1e12


def edt(grid):
    """Squared distance of every pixel to the nearest True."""
    n, m = len(grid), len(grid[0])

    def line(f):
        v, z, q = [], [], []
        for i, g in enumerate(f):
            if g >= FAR:
                continue
            while v:
                s = ((g + i * i) - (f[v[-1]] + v[-1] * v[-1])) / (2.0 * (i - v[-1]))
                if s <= z[-1]:
                    v.pop()
                    z.pop()
                else:
                    break
            z.append(s if v else -FAR)
            v.append(i)
        if not v:
            return [FAR] * len(f)
        j = 0
        for i in range(len(f)):
            while j + 1 < len(v) and z[j + 1] < i:
                j += 1
            q.append((i - v[j]) ** 2 + f[v[j]])
        return q

    cols = []
    for x in range(m):
        cols.append(line([0.0 if grid[y][x] else FAR for y in range(n)]))
    return [line([cols[x][y] for x in range(m)]) for y in range(n)]


def thin(grid, lims):
    """The thinnest feature: (limit it is under, place) or None."""
    n, m = len(grid), len(grid[0])
    inside = edt([[not v for v in r] for r in grid])
    found = None
    for lim in reversed(lims):   # the widest first: most pictograms are done after it
        r = lim * K / 2.0
        core = [[inside[y][x] >= (r - 0.2) ** 2 for x in range(m)] for y in range(n)]
        back = edt(core)
        rest = {(x, y) for y in range(n) for x in range(m) if grid[y][x] and back[y][x] > (r + 0.9) ** 2}
        best = None
        while rest:
            stack, comp = [rest.pop()], []
            while stack:
                x, y = stack.pop()
                comp.append((x, y))
                for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if q in rest:
                        rest.discard(q)
                        stack.append(q)
            xs, ys = [c[0] for c in comp], [c[1] for c in comp]
            w, h = (max(xs) - min(xs) + 1) / K, (max(ys) - min(ys) + 1) / K
            if len(comp) / K / K >= 14 and max(w, h) >= 8 and (best is None or len(comp) > best[0]):
                best = (len(comp), "%.0f,%.0f %.0fx%.0f" % (min(xs) / K - PAD, min(ys) / K - PAD, w, h))
        if not best:
            break
        found = lim, best[1]
    return found


def look(name):
    d = re.search(r' d="([^"]+)"', open(os.path.join(SRC, name + ".svg"), encoding="utf-8").read()).group(1)
    g = raster(d, 96, K)
    e = [False] * (PAD * K)
    g = [e + r + e for r in g]
    blank = [[False] * len(g[0]) for _ in range(PAD * K)]
    g = blank + g + blank
    return name, thin(g, LIMS), thin([[not v for v in r] for r in g], LIMS)


args = sys.argv[1:]
top = float(args.pop(0)) if args and args[0].replace(".", "").isdigit() else 5.5
LIMS = [v for v in (3.0, 4.0, 4.6, 5.5, 6.0) if v <= top]
if __name__ == "__main__":
    names = args or sorted(f[:-4] for f in os.listdir(SRC) if f.endswith(".svg") and f != "logo.svg")
    rows = []
    with Pool() as pool:
        for n, s, g in pool.imap_unordered(look, names):
            if s or g:
                rows.append((min(v[0] for v in (s, g) if v), n, s, g))
    for v, n, s, g in sorted(rows):
        print("%-15s %s %s" % (n, "stroke < %.1f at %s;" % s if s else "", "gap < %.1f at %s" % g if g else ""))
    print("measured %d, thinner than %.1f px: %d" % (len(names), top, len(rows)))
