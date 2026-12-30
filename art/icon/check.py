"""Reads the PNGs back and checks what Android needs: size, opacity, the safe circle, plain white in the
monochrome layer. Also writes art/ui/out/icons.html: the icon behind launcher masks.
sh art/ui/py.sh art/icon/check.py"""
import os
import struct
import zlib
from math import hypot

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, "..", "..", "assets", "icon")


def read(path):
    """(width, height, [rows of (r, g, b, a) bytes])"""
    d = open(path, "rb").read()
    assert d[:8] == b"\x89PNG\r\n\x1a\n", path
    i, idat = 8, b""
    while i < len(d):
        n, t = struct.unpack(">I4s", d[i:i + 8])
        body = d[i + 8:i + 8 + n]
        assert zlib.crc32(t + body) == struct.unpack(">I", d[i + 8 + n:i + 12 + n])[0], "crc " + path
        if t == b"IHDR":
            w, h, depth, kind, _, _, lace = struct.unpack(">IIBBBBB", body)
            assert depth == 8 and kind in (2, 6) and lace == 0, (depth, kind, lace)
        elif t == b"IDAT":
            idat += body
        i += 12 + n
    b = 4 if kind == 6 else 3
    raw, rows, prev = zlib.decompress(idat), [], bytearray(w * b)
    for y in range(h):
        f, cur = raw[y * (w * b + 1)], bytearray(raw[y * (w * b + 1) + 1:(y + 1) * (w * b + 1)])
        for x in range(w * b):
            l = cur[x - b] if x >= b else 0
            u, c = prev[x], prev[x - b] if x >= b else 0
            if f == 1:
                cur[x] = (cur[x] + l) & 255
            elif f == 2:
                cur[x] = (cur[x] + u) & 255
            elif f == 3:
                cur[x] = (cur[x] + (l + u) // 2) & 255
            elif f == 4:
                p = l + u - c
                q = min((abs(p - l), 0, l), (abs(p - u), 1, u), (abs(p - c), 2, c))[2]
                cur[x] = (cur[x] + q) & 255
        prev = cur
        rows.append([tuple(cur[x * b:x * b + b]) + (() if b == 4 else (255,)) for x in range(w)])
    return w, h, rows


bad = 0
for name, size, solid in (("icon", 512, True), ("adaptive_background", 432, True), ("adaptive_foreground", 432, False), ("adaptive_monochrome", 432, False)):
    w, h, rows = read(os.path.join(DIR, name + ".png"))
    alpha = [p[3] for r in rows for p in r]
    note = ["%dx%d" % (w, h), "alpha %d..%d" % (min(alpha), max(alpha))]
    ok = (w, h) == (size, size) and max(alpha) == 255
    if solid:
        ok = ok and min(alpha) == 255
    else:
        c = size / 2.0
        far = max(hypot(x + 0.5 - c, y + 0.5 - c) for y, r in enumerate(rows) for x, p in enumerate(r) if p[3] > 0)
        xs = [x for r in rows for x, p in enumerate(r) if p[3] > 127]
        ys = [y for y, r in enumerate(rows) for p in r if p[3] > 127]
        note.append("reaches %.1f px from the middle (132 allowed), box %d..%d x %d..%d, filled %.0f%%" % (
            far, min(xs), max(xs), min(ys), max(ys), 100.0 * sum(a > 127 for a in alpha) / len(alpha)))
        ok = ok and far <= 132 and min(alpha) == 0
    if name == "adaptive_monochrome":
        cols = {p[:3] for r in rows for p in r if p[3] > 8}
        note.append("colours %s" % (sorted(cols)[:3],))
        ok = ok and all(min(c) >= 250 for c in cols)
    bad += not ok
    print("ok  " if ok else "BAD ", name, ", ".join(note))
print("ALL OK" if not bad else "%d BAD" % bad)

I = "../../../assets/icon/"
h = "<body style='margin:0;font:12px sans-serif;color:#fff;background:linear-gradient(90deg,#dfe5ee 33%,#3b5876 33%,#3b5876 66%,#0d1117 66%)'>"


def layered(k, radius, mono=None):
    """108dp layers, the launcher shows the middle 72dp: k is that visible side in px."""
    f = k * 1.5
    s = "<div style='display:inline-block;position:relative;overflow:hidden;width:%gpx;height:%gpx;border-radius:%s;margin:7px;%s'>" % (k, k, radius, "background:" + mono[0] if mono else "")
    im = "<img src='%s%s.png' style='position:absolute;left:%gpx;top:%gpx;width:%gpx;height:%gpx'>"
    if mono:
        s += "<div style='position:absolute;left:%gpx;top:%gpx;width:%gpx;height:%gpx;background:%s;-webkit-mask:url(%sadaptive_monochrome.svg) 0 0/100%% 100%%;mask-size:100%% 100%%'></div>" % (-k / 4, -k / 4, f, f, mono[1], "../../icon/")
    else:
        for n in ("adaptive_background", "adaptive_foreground"):
            s += im % (I, n, -k / 4, -k / 4, f, f)
    return s + "</div>"


for k in (144, 96, 48):
    h += "<div style='white-space:nowrap'>"
    for col in range(3):
        h += "<div style='display:inline-block;width:480px;vertical-align:top'>"
        h += layered(k, "50%") + layered(k, "28%") + layered(k, "50%", (("#cfe0f5", "#1d3a5c"), ("#23405e", "#cfe4ff"), ("#2a2d33", "#f0d9a0"))[col])
        h += "</div>"
    h += "</div>"
h += "<div style='white-space:nowrap'>" + "".join("<img src='%sicon.png' width=%d style='margin:8px;border-radius:%dpx'>" % (I, k, k // 5) for k in (512, 256, 128, 96, 72, 48, 36, 24)) + "</div>"
open(os.path.join(HERE, "..", "ui", "out", "icons.html"), "w").write(h)
