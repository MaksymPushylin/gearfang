"""Gearfang Plate: writes assets/fonts/GearfangPlate.ttf. Pure Python, no libraries.

  sh art/ui/py.sh art/font/build.py

Drawings are in glyphs.py, geometry in vec.py. Kerning is optical: kern() measures the white
space between the sides of two letters and closes (or opens) it to the usual distance.
"""
import os
import struct
import sys
from math import hypot

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vec
from glyphs import CAP, CMAP, GL
from vec import rect

OUT = os.path.join(HERE, "..", "..", "assets", "fonts", "GearfangPlate.ttf")
UPM, ASC, DESC = 1000, 900, -220
FAMILY, STYLE, VERSION = "Gearfang Plate", "Bold", "1.000"
STAMP = 3880000000               # seconds since 1904: fixed, so equal drawings give an equal file

CYR = "АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯЁІЇЄҐ"
LAT = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


# ---------------------------------------------------------------- outlines --
def points(contours):
    """Contours as lists of (x, y, on_curve) in whole units."""
    out = []
    for c in contours:
        p = []
        for s in c:
            a = (round(s[0]), round(s[1]), 1)
            if not p or p[-1] != a:
                p.append(a)
            if len(s) == 6:
                q, b = (round(s[2]), round(s[3])), (round(s[4]), round(s[5]))
                if q != a[:2] and q != b:
                    p.append(q + (0,))
        while len(p) > 1 and p[0] == p[-1]:
            p.pop()
        keep = []                # a point in the middle between two handles is implied
        for i, (x, y, on) in enumerate(p):
            u, v = p[i - 1], p[(i + 1) % len(p)]
            if i and on and not u[2] and not v[2] and u[0] + v[0] == 2 * x and u[1] + v[1] == 2 * y:
                continue
            if on and u[2] and v[2] and (x - u[0]) * (v[1] - y) == (y - u[1]) * (v[0] - x):
                continue
            keep.append((x, y, on))
        if len(keep) > 2:
            out.append(keep)
    return out


def curves(pts):
    """Back from points to segments: the real shape after rounding."""
    out = []
    for p in pts:
        k = next(i for i, q in enumerate(p) if q[2])
        p = p[k:] + p[:k] + [p[k]]
        c, cur, h = [], p[0], None
        for q in p[1:]:
            if q[2]:
                c.append(cur[:2] + (h[:2] if h else ()) + q[:2])
                cur, h = q, None
            else:
                if h:
                    m = ((h[0] + q[0]) / 2, (h[1] + q[1]) / 2, 1)
                    c.append(cur[:2] + h[:2] + m[:2])
                    cur = m
                h = q
        if h:
            c.append(cur[:2] + h[:2] + p[-1][:2])
        out.append(c)
    return out


def glyf(pts, box):
    if not pts:
        return b""
    data = struct.pack(">hhhhh", len(pts), *box)
    n = -1
    for c in pts:
        n += len(c)
        data += struct.pack(">H", n)
    data += struct.pack(">H", 0)
    flags, xs, ys = [], b"", b""
    px = py = 0
    for c in pts:
        for x, y, on in c:
            f = on
            dx, dy = x - px, y - py
            px, py = x, y
            if dx == 0:
                f |= 16
            elif abs(dx) < 256:
                f |= 2 | (16 if dx > 0 else 0)
                xs += bytes([abs(dx)])
            else:
                xs += struct.pack(">h", dx)
            if dy == 0:
                f |= 32
            elif abs(dy) < 256:
                f |= 4 | (32 if dy > 0 else 0)
                ys += bytes([abs(dy)])
            else:
                ys += struct.pack(">h", dy)
            flags.append(f)
    i, fb = 0, b""
    while i < len(flags):
        k = 1
        while i + k < len(flags) and flags[i + k] == flags[i] and k < 256:
            k += 1
        fb += bytes([flags[i] | 8, k - 1]) if k > 2 else bytes([flags[i]]) * k
        i += k
    data += fb + xs + ys
    return data + b"\0" * (-len(data) % 4)


# ----------------------------------------------------------------- kerning --
STEP, Y0, Y1 = 10, -130, 830
ROWS = range(0, (Y1 - Y0) // STEP + 1)
FAR = 270                        # deeper white than this does not count
CONE = 0.62                      # how fast the reach of an edge fades with height
NEAR = 66                        # closest that two letters may come
TARGET = 116
PUNCT = ["period", "comma", "colon", "semicolon", "ellipsis", "hyphen", "endash", "emdash", "quoteright", "quoteleft",
         "quotedblright", "quotedblleft", "quotedblbase", "quotesingle", "quotedbl", "guillemetleft", "guillemetright",
         "parenleft", "parenright", "bracketleft", "bracketright", "slash", "exclam", "question", "ampersand"]


def sides(contours, adv):
    """White space on the left and on the right of a glyph, row by row."""
    lo, hi = [None] * len(ROWS), [None] * len(ROWS)

    def mark(x, y):
        i = int(round((y - Y0) / STEP))
        if 0 <= i < len(lo):
            lo[i] = x if lo[i] is None else min(lo[i], x)
            hi[i] = x if hi[i] is None else max(hi[i], x)

    for c in contours:
        for s in c:
            ln = hypot(s[-2] - s[0], s[-1] - s[1])
            n = max(1, int(ln / 5))
            for k in range(n + 1):
                mark(*vec.at(s, k / n))
    out = []
    for edge in ([None if v is None else v for v in lo], [None if v is None else adv - v for v in hi]):
        reach = []
        for i in ROWS:
            best = 9999.0
            for j in ROWS:
                if edge[j] is not None:
                    best = min(best, edge[j] + CONE * abs(i - j) * STEP)
            reach.append(best)
        out.append(reach)
    return out


def kern(side, names):
    a0, a1 = (0 - Y0) // STEP, (CAP - Y0) // STEP
    pairs = {}
    for a in names:
        for b in names:
            if a in PUNCT and b in PUNCT:
                continue
            gap = [p + q for p, q in zip(side[a][1], side[b][0])]
            mean = sum(min(g, FAR) for g in gap[a0:a1 + 1]) / (a1 - a0 + 1)
            k = (TARGET - mean) * (0.80 if mean > TARGET else 0.5)
            k = max(k, NEAR - min(gap))
            if a in PUNCT or b in PUNCT:
                k = max(-120, min(0, k + 22))
            k = max(-130, min(24, k))
            k = int(round(k / 2.0)) * 2
            if abs(k) >= 10:
                pairs[a, b] = k
    return pairs


# ------------------------------------------------------------------ tables --
def search(n, size):
    e = n.bit_length() - 1
    r = (1 << e) * size
    return r, e, n * size - r


def cmap(codes):
    segs, run = [], []
    for c in sorted(codes):
        if run and c != run[-1] + 1:
            segs.append(run)
            run = []
        run.append(c)
    segs += [run, [0xFFFF]]
    n = len(segs)
    ends, starts, deltas, offsets, ids = [], [], [], [], []
    for i, r in enumerate(segs):
        ends.append(r[-1])
        starts.append(r[0])
        g = [codes.get(c, 0) for c in r]
        if all(b - a == 1 for a, b in zip(g, g[1:])):
            deltas.append((g[0] - r[0]) & 0xFFFF)
            offsets.append(0)
        else:
            deltas.append(0)
            offsets.append(2 * (n - i + len(ids)))
            ids += g
    sr, es, rs = search(n, 2)
    body = struct.pack(">HHHH", n * 2, sr, es, rs)
    body += struct.pack(">%dH" % n, *ends) + b"\0\0" + struct.pack(">%dH" % n, *starts)
    body += struct.pack(">%dH" % n, *deltas) + struct.pack(">%dH" % n, *offsets) + struct.pack(">%dH" % len(ids), *ids)
    sub = struct.pack(">HHH", 4, len(body) + 6, 0) + body
    return struct.pack(">HHHHIHHI", 0, 2, 0, 3, 20, 3, 1, 20) + sub


def names():
    rows = {0: "Copyright 2026 Gearfang", 1: FAMILY, 2: STYLE, 3: "%s;GearfangPlate-Bold" % VERSION, 4: "%s %s" % (FAMILY, STYLE),
            5: "Version " + VERSION, 6: "GearfangPlate-Bold", 10: "Plate and road-sign typeface of the game Gearfang"}
    rec, data = b"", b""
    for plat, enc, lang, code in ((1, 0, 0, "mac_roman"), (3, 1, 0x409, "utf-16-be")):
        for i, t in rows.items():
            b = t.encode(code)
            rec += struct.pack(">HHHHHH", plat, enc, lang, i, len(b), len(data))
            data += b
    n = len(rows) * 2
    return struct.pack(">HHH", 0, n, 6 + 12 * n) + rec + data


def build():
    notdef = rect(0, 0, 420, CAP) - rect(70, 70, 350, CAP - 70)
    order = [(".notdef", notdef.move(50), 520)] + [(n, s, round(a)) for n, (s, a) in GL.items()]
    gid = {n: i for i, (n, _, _) in enumerate(order)}
    codes = {}
    for c, n in CMAP.items():
        codes[c] = gid[n]
        low = chr(c).lower()
        if len(low) == 1 and low != chr(c):
            codes[ord(low)] = gid[n]

    data, loca, metrics, boxes, side = b"", [0], [], [], {}
    most_pts = most_cont = 0
    for n, s, adv in order:
        pts = points(vec.outline(s)) if s else []
        cs = curves(pts)
        if vec.area(cs) > 0:
            raise SystemExit("wrong direction: " + n)
        if pts:
            b = vec.bbox(cs)
            b = (int(b[0] // 1), int(b[1] // 1), int(-(-b[2] // 1)), int(-(-b[3] // 1)))
            if b[1] < DESC or b[3] > ASC:
                print("too tall:", n, b)
        else:
            b = (0, 0, 0, 0)
        boxes.append(b if pts else None)
        data += glyf(pts, b)
        loca.append(len(data))
        metrics.append((adv, b[0]))
        most_pts, most_cont = max(most_pts, sum(map(len, pts))), max(most_cont, len(pts))
        side[n] = sides(cs, adv)
    if vec.WARN:
        print("geometry:", vec.WARN)

    letters = sorted({CMAP[ord(c)] for c in CYR + LAT}, key=gid.get)
    pairs = kern(side, letters + PUNCT)
    kr = b"".join(struct.pack(">HHh", l, r, k) for l, r, k in sorted((gid[a], gid[b], k) for (a, b), k in pairs.items()))
    sr, es, rs = search(len(pairs), 6)
    kerntab = struct.pack(">HHHHH", 0, 1, 0, 14 + len(kr), 1) + struct.pack(">HHHH", len(pairs), sr & 0xFFFF, es, rs & 0xFFFF) + kr

    real = [b for b in boxes if b]
    xmin, ymin = min(b[0] for b in real), min(b[1] for b in real)
    xmax, ymax = max(b[2] for b in real), max(b[3] for b in real)
    n = len(order)
    head = struct.pack(">IIIIHHqqhhhhHHhhh", 0x00010000, 0x00010000, 0, 0x5F0F3CF5, 0x0003, UPM, STAMP, STAMP,
                       xmin, ymin, xmax, ymax, 1, 7, 2, 1, 0)
    hhea = struct.pack(">IhhhHhhhhhhhhhhhH", 0x00010000, ASC, DESC, 0, max(a for a, _ in metrics), min(b[0] for b in real),
                       min(a - b[2] for (a, _), b in zip(metrics, boxes) if b), xmax, 1, 0, 0, 0, 0, 0, 0, 0, n)
    maxp = struct.pack(">IHHHHHHHHHHHHHH", 0x00010000, n, most_pts, most_cont, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0)
    wide = [a for a, _ in metrics if a]
    bits = lambda *b: sum(1 << i for i in b)
    ranges = (bits(0, 1, 9, 31), bits(33 - 32, 35 - 32, 37 - 32, 38 - 32, 45 - 32, 46 - 32, 47 - 32), 0, 0)
    os2 = struct.pack(">HhHHHhhhhhhhhhhh", 4, round(sum(wide) / len(wide)), 700, 3, 0, 650, 600, 0, 75, 650, 600, 0, 350, 100, 300, 0x0800)
    os2 += bytes([2, 11, 8, 6, 3, 0, 0, 2, 0, 4]) + struct.pack(">IIII", *ranges) + b"GFNG"
    os2 += struct.pack(">HHHhhhHHIIhhHHH", 0x00A0, min(codes), min(0xFFFF, max(codes)), ASC, DESC, 0, ASC, -DESC, bits(0, 2), 0, CAP, CAP, 0, 32, 2)
    post = struct.pack(">IIhhIIIII", 0x00020000, 0, -150, 90, 0, 0, 0, 0, 0) + struct.pack(">H", n)
    post += struct.pack(">%dH" % n, 0, *[258 + i for i in range(n - 1)])
    post += b"".join(bytes([len(g)]) + g.encode() for g, _, _ in order[1:])
    tables = {
        b"OS/2": os2, b"cmap": cmap(codes), b"gasp": struct.pack(">HHHH", 1, 1, 0xFFFF, 0x000A), b"glyf": data, b"head": head,
        b"hhea": hhea, b"hmtx": b"".join(struct.pack(">Hh", a, l) for a, l in metrics), b"kern": kerntab,
        b"loca": struct.pack(">%dI" % len(loca), *loca), b"maxp": maxp, b"name": names(), b"post": post,
    }

    def total(b):
        b += b"\0" * (-len(b) % 4)
        return sum(struct.unpack(">%dI" % (len(b) // 4), b)) & 0xFFFFFFFF

    k = len(tables)
    sr, es, rs = search(k, 16)
    top = struct.pack(">IHHHH", 0x00010000, k, sr, es, rs)
    at, body = 12 + 16 * k, b""
    where = {}
    for tag in sorted(tables):
        t = tables[tag]
        top += tag + struct.pack(">III", total(t), at + len(body), len(t))
        where[tag] = at + len(body)
        body += t + b"\0" * (-len(t) % 4)
    font = bytearray(top + body)
    font[where[b"head"] + 8:where[b"head"] + 12] = struct.pack(">I", (0xB1B0AFBA - total(bytes(font))) & 0xFFFFFFFF)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "wb") as f:
        f.write(font)
    print("GearfangPlate.ttf: %d bytes, %d glyphs, %d characters, %d kerning pairs, box %s" % (len(font), n, len(codes), len(pairs), (xmin, ymin, xmax, ymax)))
    return pairs


if __name__ == "__main__":
    pairs = build()
    if len(sys.argv) > 1:
        for t in sys.argv[1].split(","):
            print(t, pairs.get((CMAP[ord(t[0])], CMAP[ord(t[1])]), 0))
