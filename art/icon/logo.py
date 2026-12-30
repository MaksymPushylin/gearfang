"""The wordmark: letters of Gearfang Plate, heavier and wider, set on a gear rack like an upper
jaw; two of the gear teeth have turned into fangs.
layers() gives [(colour, shape)] in a 640 x 160 box, y down."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "ui"))
import parts  # noqa: F401  (adds art/font to the path)
from vec import Shape, area, bbox, offset, outline, path, poly, rect, svg, union
from glyphs import GL

INK, CREAM, YELLOW = "#14181f", "#f4f2ea", "#f5b80a"
W, H = 640, 160
EDGE = 7.0                       # dark contour
CLOSE = 11.0                     # notches of the contour narrower than twice this are filled
CAP = 83.0                       # height of the letters
WIDE, FAT = 1.20, 10             # stretch and extra weight of the letters, font units
# white space between neighbours, font units (after stretching)
GAPS = {"GE": 78, "EA": 42, "AR": 38, "RF": 66, "FA": 14, "AN": 44, "NG": 78}


def letters(cap=CAP):
    """Letters with the baseline on 0: ([shape], width)."""
    k = cap / (700.0 + 2 * FAT)
    x, out = 0.0, []
    word = "GEARFANG"
    for i, c in enumerate(word):
        s = offset(GL[c][0].scale(WIDE, 1.0), FAT, "miter")
        b = bbox(s.cs)
        out.append(s.move(x - b[0], -b[1]).scale(k, -k))
        x += b[2] - b[0] + (GAPS[word[i:i + 2]] if i < 7 else 0)
    return out, x * k


def fang(m, y, b, h, lean=0.0, tip=0.8):
    """Curved canine hanging from y: m the middle of the root, b its half width, h the length,
    lean how far the point is moved sideways; the belly is on the other side."""
    k = 1 if lean <= 0 else -1
    q, out, inn = m + lean, m + k * b, m - k * b
    d = abs(out - q)
    # the two sides start from the point at these directions
    a, c = (q + k * d * 0.40, y + h * 0.76), (inn + k * b * 0.34, y + h * 0.66)
    return path("M%g %gC%g %g %g %g %g %gQ%g %g %g %gC%g %g %g %g %g %gZ" % (
        inn, y,
        inn + k * b * 0.10, y + h * 0.34, c[0], c[1], q + (c[0] - q) * 0.05, y + h - h * 0.34 * 0.05,
        q, y + h + tip * 0.2, q + (a[0] - q) * 0.10, y + h - h * 0.24 * 0.10,
        a[0], a[1], out + k * b * 0.07, y + h * 0.48, out, y))


def cog(m, y, b, t, h, r=1.2):
    return poly([(m - b, y - 3), (m - b, y), (m - t, y + h, r), (m + t, y + h, r), (m + b, y), (m + b, y - 3)])


def jaw(w, y, bar=9.0, n=17, at=(4, 12), low=12.0, mid=17.0, tall=50.0, wide=1.18):
    """Rack with the top edge on y and two fangs in place of the teeth number at: (rack, fangs)."""
    size = [wide if i in at else 1.0 for i in range(n)]
    p0 = w / sum(size)
    s, f = rect(0, y, w, y + bar), None
    x, y = 0.0, y + bar
    for i, k in enumerate(size):
        p = p0 * k
        m = x + p / 2
        near = min(abs(i - a) for a in at)
        if near == 0:
            t = fang(m, y - 6.5, p * 0.385, tall, 7 if i == at[0] else -7)
            f = t if f is None else f + t
        elif near == 1 and mid > low:
            s = s + cog(m, y, p * 0.34, p * 0.09, mid, 1.0)
        else:
            s = s + cog(m, y, p * 0.36, p * 0.21, low)
        x += p
    return s, f


def silhouette(s, edge=EDGE, close=CLOSE):
    """The shape made fatter by edge, narrow notches and all holes filled."""
    outer = lambda q: Shape([c for c in outline(q) if area([c]) < 0])
    return outer(offset(outer(offset(s, edge + close)), -close))


def layers(**kw):
    ls, w = letters()
    word = union(ls)
    k = (W - 2 * EDGE - 4) / w
    x0 = (W - w * k) / 2
    y = EDGE + 1.5 + CAP
    word = word.scale(k, 1.0).move(x0, y)
    r, f = jaw(w * k, y + 7.5, **kw)
    r, f = r.move(x0, 0), f.move(x0, 0)
    return [(INK, silhouette(word + r + f)), (CREAM, word), (YELLOW, r - offset(f, 4.0)), (CREAM, f)]


if __name__ == "__main__":
    out = os.path.join(HERE, "..", "ui", "out", "logos.html")
    h = "<body style='margin:0;background:#8a93a3;font:12px sans-serif'>"
    for bg, kws in (("#232934", dict()), ("#f4f2ea", dict(mid=12.0)), ("#1f5fb8", dict(n=15, at=(3, 11), wide=1.15)), ("#6d8f5a", dict(n=19, at=(5, 13), wide=1.35))):
        ls = layers(**kws)
        print(kws, ["%.1f %.1f %.1f %.1f" % bbox(outline(s)) for _, s in ls])
        body = "".join("<path fill='%s' d='%s'/>" % (c, svg(s)) for c, s in ls)
        h += "<div style='background:%s;padding:10px;white-space:nowrap'>" % bg
        for wd in (800, 300, 130):
            h += "<svg width=%d viewBox='0 0 640 160' style='margin-right:14px'>%s</svg>" % (wd, body)
        h += "</div>"
    open(out, "w").write(h)
