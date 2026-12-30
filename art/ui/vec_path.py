"""Reads SVG path data back; written apart from vec.py so that it can check its output."""
import re

COUNT = {"M": 2, "L": 2, "H": 1, "V": 1, "Q": 4, "C": 6, "Z": 0}


def flat(d, n=12):
    """Closed polygons of a path, curves cut into n pieces."""
    t = re.findall(r"[A-Za-z]|-?\d*\.?\d+(?:e-?\d+)?", d)
    out, cur, i, cmd = [], [], 0, None
    x = y = 0.0
    while i < len(t):
        if t[i].isalpha():
            cmd = t[i]
            i += 1
        rel, c = cmd.islower(), cmd.upper()
        if c not in COUNT:
            raise ValueError("command %s" % cmd)
        a = [float(v) for v in t[i:i + COUNT[c]]]
        i += COUNT[c]
        if c == "Z":
            x, y = cur[0]
            out.append(cur)
            cur = [(x, y)]
            continue
        ox, oy = (x, y) if rel else (0.0, 0.0)
        if c == "H":
            p = [(a[0] + ox, y)]
        elif c == "V":
            p = [(x, a[0] + oy)]
        else:
            p = [(a[k] + ox, a[k + 1] + oy) for k in range(0, len(a), 2)]
        if c == "M":
            cur = [p[0]]
            cmd = "l" if rel else "L"
        elif c in "LHV":
            cur.append(p[0])
        else:
            q = [(x, y)] + p
            for k in range(1, n + 1):
                u = k / float(n)
                r = q
                while len(r) > 1:
                    r = [(g[0] + (h[0] - g[0]) * u, g[1] + (h[1] - g[1]) * u) for g, h in zip(r, r[1:])]
                cur.append(r[0])
        x, y = p[-1]
    return out


def bounds(d):
    """Box around the path (curves cut finely enough for 0.01 px)."""
    p = [q for c in flat(d, 48) for q in c]
    return min(q[0] for q in p), min(q[1] for q in p), max(q[0] for q in p), max(q[1] for q in p)


def raster(d, size, k):
    """size*k rows of size*k booleans, even-odd filling."""
    n = size * k
    edges = [(p, q) for c in flat(d) for p, q in zip(c, c[1:] + c[:1]) if p[1] != q[1]]
    rows = []
    for j in range(n):
        y = (j + 0.5) / k
        xs = sorted(p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1]) for p, q in edges if (p[1] <= y) != (q[1] <= y))
        r = [False] * n
        for a, b in zip(xs[::2], xs[1::2]):
            for x in range(max(0, int(a * k + 0.5)), min(n, int(b * k + 0.5))):
                r[x] = True
        rows.append(r)
    return rows
