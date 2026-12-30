"""Vector kit for the typeface, the pictograms, the logo and the app icon. Pure Python.

A Shape is a set of closed contours made of lines and quadratic curves. Shapes combine with
+ (union), - (difference) and & (intersection). outline() returns clean contours: no overlaps,
filled area always on the right hand, so counters run against outer contours.

Segment: (x0, y0, x1, y1) is a line, (x0, y0, cx, cy, x1, y1) is a quadratic curve.
"""
import re
from math import acos, atan2, ceil, cos, degrees, hypot, pi, radians, sin, sqrt, tan

STEP = 45.0      # largest arc covered by one quadratic curve, degrees


# ------------------------------------------------------------------ shapes --
class Shape:
    __slots__ = ("op", "a", "b", "cs")

    def __init__(self, cs=None, op=None, a=None, b=None):
        self.cs, self.op, self.a, self.b = cs, op, a, b

    def __add__(self, o):
        return self if o is None else Shape(op="+", a=self, b=o)

    def __radd__(self, o):
        return self if o in (None, 0) else NotImplemented

    def __sub__(self, o):
        return self if o is None else Shape(op="-", a=self, b=o)

    def __and__(self, o):
        return Shape(op="&", a=self, b=o)

    def map(self, f):
        if self.op:
            return Shape(op=self.op, a=self.a.map(f), b=self.b.map(f))
        out = []
        for c in self.cs:
            nc = []
            for s in c:
                t = []
                for i in range(0, len(s), 2):
                    t.extend(f(s[i], s[i + 1]))
                nc.append(tuple(t))
            out.append(nc)
        return Shape(out)

    def move(self, dx=0.0, dy=0.0):
        return self.map(lambda x, y: (x + dx, y + dy))

    def scale(self, sx, sy=None, cx=0.0, cy=0.0):
        sy = sx if sy is None else sy
        return self.map(lambda x, y: (cx + (x - cx) * sx, cy + (y - cy) * sy))

    def rot(self, deg, cx=0.0, cy=0.0):
        """Turn; in y-down space a positive angle is clockwise."""
        c, s = cos(radians(deg)), sin(radians(deg))
        return self.map(lambda x, y: (cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c))

    def flipx(self, cx=0.0):
        return self.map(lambda x, y: (2 * cx - x, y))

    def flipy(self, cy=0.0):
        return self.map(lambda x, y: (x, 2 * cy - y))

    def skew(self, k, cy=0.0):
        """Lean: x moves by k per unit of y away from cy."""
        return self.map(lambda x, y: (x + k * (y - cy), y))

    def clean(self):
        return Shape(outline(self))

    def bbox(self):
        return bbox(outline(self) if self.op else self.cs)


def union(items):
    out = None
    for i in items:
        out = i if out is None else out + i
    return out


def bbox(cs):
    xs, ys = [], []
    for c in cs:
        for s in c:
            pts = [(s[0], s[1]), (s[-2], s[-1])]
            if len(s) == 6:
                for k in (0, 1):
                    d = s[k] - 2 * s[2 + k] + s[4 + k]
                    if abs(d) > 1e-12:
                        t = (s[k] - s[2 + k]) / d
                        if 0 < t < 1:
                            pts.append(at(s, t))
            for x, y in pts:
                xs.append(x)
                ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)


# -------------------------------------------------------------- primitives --
def _arc(cx, cy, r, a0, a1, step=None):
    """Quadratic curves along a circle; angles in radians."""
    step = radians(step or STEP)
    n = max(1, int(ceil(abs(a1 - a0) / step - 1e-6)))
    d = (a1 - a0) / n
    k = r / cos(d / 2)
    out = []
    for i in range(n):
        b0, b1 = a0 + d * i, a0 + d * (i + 1)
        m = (b0 + b1) / 2
        out.append((cx + r * cos(b0), cy + r * sin(b0), cx + k * cos(m), cy + k * sin(m), cx + r * cos(b1), cy + r * sin(b1)))
    return out


def _join(segs):
    """Closes gaps between consecutive segments with lines and drops empty ones."""
    out = []
    n = len(segs)
    for i, s in enumerate(segs):
        if hypot(s[-2] - s[0], s[-1] - s[1]) > 1e-9:
            out.append(s)
        t = segs[(i + 1) % n]
        if hypot(t[0] - s[-2], t[1] - s[-1]) > 1e-9:
            out.append((s[-2], s[-1], t[0], t[1]))
    fixed = []
    for i, s in enumerate(out):      # exact common end points
        t = out[(i + 1) % len(out)]
        fixed.append(s[:-2] + (t[0], t[1]))
    return fixed


def poly(pts, r=0.0, step=None):
    """Polygon with rounded corners. A point is (x, y) or (x, y, radius)."""
    p = [(q[0], q[1], q[2] if len(q) > 2 else r) for q in pts]
    p = [q for i, q in enumerate(p) if hypot(q[0] - p[i - 1][0], q[1] - p[i - 1][1]) > 1e-9]
    n = len(p)
    info = []
    for i in range(n):
        x, y, rad = p[i]
        ax, ay = x - p[i - 1][0], y - p[i - 1][1]
        bx, by = p[(i + 1) % n][0] - x, p[(i + 1) % n][1] - y
        la, lb = hypot(ax, ay), hypot(bx, by)
        ax, ay, bx, by = ax / la, ay / la, bx / lb, by / lb
        turn = atan2(ax * by - ay * bx, ax * bx + ay * by)
        t = rad * tan(min(abs(turn), pi - 1e-6) / 2) if abs(turn) > 1e-6 else 0.0
        info.append([x, y, rad, ax, ay, bx, by, la, lb, turn, t])
    for i in range(n):               # corners that share an edge share its length
        a, b = info[i], info[(i + 1) % n]
        if a[10] + b[10] > a[8] + 1e-9:
            k = a[8] / (a[10] + b[10])
            for q in (a, b):
                q[2] *= k
                q[10] *= k
    segs = []
    for x, y, rad, ax, ay, bx, by, la, lb, turn, t in info:
        if t < 1e-9:
            segs.append((x, y, x, y))
            continue
        sx, sy = x - ax * t, y - ay * t
        s = 1 if turn > 0 else -1
        cx, cy = sx - ay * rad * s, sy + ax * rad * s
        a0 = atan2(sy - cy, sx - cx)
        arc = _arc(cx, cy, rad, a0, a0 + turn, step)
        arc[0] = (sx, sy) + arc[0][2:]
        arc[-1] = arc[-1][:4] + (x + bx * t, y + by * t)
        segs.extend(arc)
    return Shape([_join_points(segs)])


def _join_points(segs):
    out = []
    n = len(segs)
    for i, s in enumerate(segs):
        if len(s) == 6:
            out.append(s)
        t = segs[(i + 1) % n]
        if hypot(t[0] - s[-2], t[1] - s[-1]) > 1e-9:
            out.append((s[-2], s[-1], t[0], t[1]))
    fixed = []
    for i, s in enumerate(out):
        t = out[(i + 1) % len(out)]
        fixed.append(s[:-2] + (t[0], t[1]))
    return fixed


def rect(x0, y0, x1, y1, r=0.0, step=None):
    """r: one radius, or four: corners (x0,y0) (x1,y0) (x1,y1) (x0,y1)."""
    q = r if isinstance(r, (tuple, list)) else (r,) * 4
    return poly([(x0, y0, q[0]), (x1, y0, q[1]), (x1, y1, q[2]), (x0, y1, q[3])], step=step)


def box(cx, cy, w, h, r=0.0):
    return rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, r)


def circle(cx, cy, r, step=None):
    return Shape([_arc(cx, cy, r, 0, 2 * pi, step)]) if r > 0 else None


def ellipse(cx, cy, rx, ry):
    return circle(0, 0, 1).scale(rx, ry).move(cx, cy)


def ring(cx, cy, r, w):
    """Circle line: r is the middle of the line."""
    return circle(cx, cy, r + w / 2) - circle(cx, cy, r - w / 2)


def pie(cx, cy, r, a0, a1):
    """Sector; degrees, in y-down space clockwise from the right."""
    segs = _arc(cx, cy, r, radians(a0), radians(a1))
    return Shape([_join([(cx, cy, segs[0][0], segs[0][1])] + segs)])


def arc(cx, cy, r, a0, a1, w, cap="butt"):
    """Part of a circle line with flat or round ends; degrees."""
    a0, a1 = radians(a0), radians(a1)
    o = _arc(cx, cy, r + w / 2, a0, a1)
    i = _arc(cx, cy, r - w / 2, a1, a0)
    s = Shape([_join(o + i)])
    if cap == "round":
        s = s + circle(cx + r * cos(a0), cy + r * sin(a0), w / 2) + circle(cx + r * cos(a1), cy + r * sin(a1), w / 2)
    return s


def line(pts, w, r=0.0, cap="butt", join="miter", closed=False):
    """Stroke of constant width along a polyline. A point may carry the radius of the middle line."""
    p = [(q[0], q[1], q[2] if len(q) > 2 else r) for q in pts]
    n = len(p)
    h = w / 2
    m = n if closed else n - 1
    dirs = []
    for i in range(m):
        a, b = p[i], p[(i + 1) % n]
        d = hypot(b[0] - a[0], b[1] - a[1])
        dirs.append(((b[0] - a[0]) / d, (b[1] - a[1]) / d))
    left, right = [], []
    for i in range(n):
        x, y, rad = p[i]
        if not closed and i in (0, n - 1):
            dx, dy = dirs[0] if i == 0 else dirs[-1]
            if cap == "square":
                k = -h if i == 0 else h
                x, y = x + dx * k, y + dy * k
            c = h if cap == "round" else 0
            k = 0.0
            if cap == "round":
                k = -h if i == 0 else h
            left.append((x - dy * h + dx * k, y + dx * h + dy * k, c))
            right.append((x + dy * h + dx * k, y - dx * h + dy * k, c))
            continue
        d0, d1 = dirs[i - 1], dirs[i % m]
        cr = d0[0] * d1[1] - d0[1] * d1[0]
        dt = d0[0] * d1[0] + d0[1] * d1[1]
        t = tan(atan2(cr, dt) / 2)
        lx, ly = x - d0[1] * h - d0[0] * h * t, y + d0[0] * h - d0[1] * h * t
        rx, ry = x + d0[1] * h + d0[0] * h * t, y - d0[0] * h + d0[1] * h * t
        rnd = rad > 0 or join == "round"
        outer, inner = (rad + h if rnd else 0), max(0.0, rad - h)
        left.append((lx, ly, inner if cr > 0 else outer))
        right.append((rx, ry, outer if cr > 0 else inner))
    if closed:
        a, b = poly(left), poly(right)
        big, small = (a, b) if _span(a) > _span(b) else (b, a)
        return big - small
    return poly(left + right[::-1])


def _span(s):
    b = bbox(s.cs)
    return (b[2] - b[0]) * (b[3] - b[1])


def spline(pts, closed=False, n=8):
    """Points along a smooth curve through the given ones (centripetal Catmull-Rom)."""
    p = list(pts)
    k = len(p)
    if k < 3 and not closed:
        return [(p[0][0] + (p[1][0] - p[0][0]) * i / n, p[0][1] + (p[1][1] - p[0][1]) * i / n) for i in range(n + 1)]
    out = []
    for i in range(k if closed else k - 1):
        p1, p2 = p[i], p[(i + 1) % k]
        p0 = p[i - 1] if closed or i > 0 else (2 * p1[0] - p2[0], 2 * p1[1] - p2[1])
        p3 = p[(i + 2) % k] if closed or i + 2 < k else (2 * p2[0] - p1[0], 2 * p2[1] - p1[1])
        t0 = 0.0
        t1 = t0 + max(1e-6, hypot(p1[0] - p0[0], p1[1] - p0[1]) ** 0.5)
        t2 = t1 + max(1e-6, hypot(p2[0] - p1[0], p2[1] - p1[1]) ** 0.5)
        t3 = t2 + max(1e-6, hypot(p3[0] - p2[0], p3[1] - p2[1]) ** 0.5)
        for j in range(n):
            t = t1 + (t2 - t1) * j / n
            q = []
            for c in (0, 1):
                a1 = (t1 - t) / (t1 - t0) * p0[c] + (t - t0) / (t1 - t0) * p1[c]
                a2 = (t2 - t) / (t2 - t1) * p1[c] + (t - t1) / (t2 - t1) * p2[c]
                a3 = (t3 - t) / (t3 - t2) * p2[c] + (t - t2) / (t3 - t2) * p3[c]
                b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2
                b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
                q.append((t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2)
            out.append(tuple(q))
    if not closed:
        out.append(tuple(p[-1][:2]))
    return out


def smooth(pts):
    """Closed soft contour: the points are handles, the curve touches the middles between them."""
    n = len(pts)
    segs = []
    for i in range(n):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        segs.append(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, b[0], b[1], (b[0] + c[0]) / 2, (b[1] + c[1]) / 2))
    return Shape([segs])


def brush(pts, widths, n=8, cap0="butt", cap1="butt"):
    """Stroke of changing width along a smooth curve through the points."""
    p = spline(pts, n=n)
    m = len(p)
    k = len(widths) - 1
    left, right = [], []
    for i, (x, y) in enumerate(p):
        a, b = p[max(0, i - 1)], p[min(m - 1, i + 1)]
        d = hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        dx, dy = (b[0] - a[0]) / d, (b[1] - a[1]) / d
        u = i / (m - 1) * k
        j = min(k - 1, int(u)) if k else 0
        w = widths[0] if not k else widths[j] + (widths[j + 1] - widths[j]) * (u - j)
        left.append((x - dy * w / 2, y + dx * w / 2))
        right.append((x + dy * w / 2, y - dx * w / 2))
    segs = _through(left) + _through(right[::-1])
    s = Shape([_join(segs)])
    if cap0 == "round" and widths[0] > 0:
        s = s + circle(p[0][0], p[0][1], widths[0] / 2)
    if cap1 == "round" and widths[-1] > 0:
        s = s + circle(p[-1][0], p[-1][1], widths[-1] / 2)
    return s


def _through(p):
    """Open quadratic B-spline that starts and ends exactly in the end points."""
    if len(p) < 3:
        return [(p[0][0], p[0][1], p[-1][0], p[-1][1])]
    out = []
    cur = p[0]
    for i in range(1, len(p) - 1):
        end = p[-1] if i == len(p) - 2 else ((p[i][0] + p[i + 1][0]) / 2, (p[i][1] + p[i + 1][1]) / 2)
        out.append((cur[0], cur[1], p[i][0], p[i][1], end[0], end[1]))
        cur = end
    return out


_NUM = re.compile(r"[MmLlHhVvQqTtCcSsAaZz]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")


def path(d):
    """Reads an SVG path string: M L H V Q T C S Z, small letters are relative."""
    tok = _NUM.findall(d)
    i, cmd = 0, None
    x = y = sx = sy = 0.0
    lc = None
    cs, cur = [], []

    def num():
        nonlocal i
        i += 1
        return float(tok[i - 1])

    def close():
        nonlocal cur
        if cur:
            cs.append(_join(cur))
        cur = []

    while i < len(tok):
        if tok[i].isalpha():
            cmd = tok[i]
            i += 1
            if cmd in "Zz":
                close()
                x, y = sx, sy
                continue
        rel = cmd.islower()
        c = cmd.upper()
        bx, by = (x, y) if rel else (0.0, 0.0)
        if c == "M":
            close()
            x, y = bx + num(), by + num()
            sx, sy = x, y
            cmd = "l" if rel else "L"
            lc = None
        elif c in "LHV":
            nx = bx + num() if c in "LH" else x
            ny = by + num() if c in "LV" else y
            if hypot(nx - x, ny - y) > 1e-9:
                cur.append((x, y, nx, ny))
            x, y, lc = nx, ny, None
        elif c in "QT":
            if c == "Q":
                qx, qy = bx + num(), by + num()
            else:
                qx, qy = (2 * x - lc[0], 2 * y - lc[1]) if lc else (x, y)
            nx, ny = bx + num(), by + num()
            cur.append((x, y, qx, qy, nx, ny))
            x, y, lc = nx, ny, (qx, qy)
        elif c in "CS":
            if c == "C":
                ax, ay = bx + num(), by + num()
            else:
                ax, ay = (2 * x - lc[0], 2 * y - lc[1]) if lc else (x, y)
            ex, ey = bx + num(), by + num()
            nx, ny = bx + num(), by + num()
            cur.extend(_cubic((x, y), (ax, ay), (ex, ey), (nx, ny)))
            x, y, lc = nx, ny, (ex, ey)
        else:
            raise ValueError("path command " + cmd)
    close()
    return Shape(cs)


def _cubic(p0, p1, p2, p3, parts=4):
    """A cubic curve as quadratic ones."""
    out = []

    def pt(t):
        u = 1 - t
        return tuple(u * u * u * p0[k] + 3 * u * u * t * p1[k] + 3 * u * t * t * p2[k] + t * t * t * p3[k] for k in (0, 1))

    def der(t):
        u = 1 - t
        return tuple(3 * (u * u * (p1[k] - p0[k]) + 2 * u * t * (p2[k] - p1[k]) + t * t * (p3[k] - p2[k])) for k in (0, 1))

    h = 1.0 / parts
    for i in range(parts):
        a, b = pt(i * h), pt((i + 1) * h)
        da, db = der(i * h), der((i + 1) * h)
        c = ((a[0] + b[0]) / 2 + (da[0] - db[0]) * h / 8 * 1.0, (a[1] + b[1]) / 2 + (da[1] - db[1]) * h / 8 * 1.0)
        # control from both tangents: average of the two one-sided estimates
        c = ((a[0] + da[0] * h / 2 + b[0] - db[0] * h / 2) / 2, (a[1] + da[1] * h / 2 + b[1] - db[1] * h / 2) / 2)
        out.append(a + c + b)
    return out


# ------------------------------------------------------------------ curves --
def at(s, t):
    if len(s) == 4:
        return s[0] + (s[2] - s[0]) * t, s[1] + (s[3] - s[1]) * t
    u = 1 - t
    return (u * u * s[0] + 2 * u * t * s[2] + t * t * s[4], u * u * s[1] + 2 * u * t * s[3] + t * t * s[5])


def _tan(s, t):
    if len(s) == 4:
        return s[2] - s[0], s[3] - s[1]
    u = 1 - t
    dx, dy = u * (s[2] - s[0]) + t * (s[4] - s[2]), u * (s[3] - s[1]) + t * (s[5] - s[3])
    if abs(dx) + abs(dy) < 1e-12:
        return s[4] - s[0], s[5] - s[1]
    return dx, dy


def cut(s, a, b):
    """Part of a segment between two parameters; b < a turns it around."""
    if len(s) == 4:
        return at(s, a) + at(s, b)

    def bl(p, q):
        k0, k1, k2 = (1 - p) * (1 - q), (1 - p) * q + p * (1 - q), p * q
        return k0 * s[0] + k1 * s[2] + k2 * s[4], k0 * s[1] + k1 * s[3] + k2 * s[5]

    return bl(a, a) + bl(a, b) + bl(b, b)


def _roots(a, b, c):
    if abs(a) < 1e-12 * (abs(b) + abs(c) + 1e-30):
        return [-c / b] if abs(b) > 1e-30 else []
    d = b * b - 4 * a * c
    if d < 0:
        return [-b / (2 * a)] if d > -1e-9 * (b * b + abs(4 * a * c)) else []
    q = -(b + (sqrt(d) if b >= 0 else -sqrt(d))) / 2
    out = [q / a]
    if abs(q) > 1e-30:
        out.append(c / q)
    return out


def _cross_ll(a, b, tol):
    rx, ry, sx, sy = a[2] - a[0], a[3] - a[1], b[2] - b[0], b[3] - b[1]
    qx, qy = b[0] - a[0], b[1] - a[1]
    la, lb = hypot(rx, ry), hypot(sx, sy)
    cr = rx * sy - ry * sx
    if abs(cr) < 1e-9 * la * lb:
        if abs(qx * ry - qy * rx) / la > tol:
            return []
        out = []
        for (px, py), u in (((b[0], b[1]), 0.0), ((b[2], b[3]), 1.0)):
            t = ((px - a[0]) * rx + (py - a[1]) * ry) / (la * la)
            if -tol / la < t < 1 + tol / la:
                out.append((t, u))
        for (px, py), t in (((a[0], a[1]), 0.0), ((a[2], a[3]), 1.0)):
            u = ((px - b[0]) * sx + (py - b[1]) * sy) / (lb * lb)
            if -tol / lb < u < 1 + tol / lb:
                out.append((t, u))
        return out
    t = (qx * sy - qy * sx) / cr
    u = (qx * ry - qy * rx) / cr
    if -tol / la < t < 1 + tol / la and -tol / lb < u < 1 + tol / lb:
        return [(t, u)]
    return []


def _cross_lq(a, q, tol):
    dx, dy = a[2] - a[0], a[3] - a[1]
    la = hypot(dx, dy)
    nx, ny = -dy / la, dx / la
    f = [(q[i] - a[0]) * nx + (q[i + 1] - a[1]) * ny for i in (0, 2, 4)]
    lq = hypot(q[4] - q[0], q[5] - q[1]) or 1.0
    out = []
    for t in _roots(f[0] - 2 * f[1] + f[2], 2 * (f[1] - f[0]), f[0]):
        if -tol / lq < t < 1 + tol / lq:
            x, y = at(q, t)
            u = ((x - a[0]) * dx + (y - a[1]) * dy) / (la * la)
            if -tol / la < u < 1 + tol / la:
                out.append((u, t))
    for t, k in ((0.0, 0), (1.0, 4)):     # the end of the curve lies on the line
        if abs(f[k // 2]) < tol:
            u = ((q[k] - a[0]) * dx + (q[k + 1] - a[1]) * dy) / (la * la)
            if -tol / la < u < 1 + tol / la:
                out.append((u, t))
    return out


def _box(s):
    xs, ys = s[0::2], s[1::2]
    return min(xs), min(ys), max(xs), max(ys)


def _cross_qq(a, b, tol):
    same = max(abs(a[i] - b[i]) for i in range(6)) < tol
    back = max(abs(a[i] - b[j]) for i, j in ((0, 4), (1, 5), (2, 2), (3, 3), (4, 0), (5, 1))) < tol
    if same or back:
        return []
    out = []
    stack = [(0.0, 1.0, 0.0, 1.0)]
    guard = 0
    while stack and guard < 4000:
        guard += 1
        a0, a1, b0, b1 = stack.pop()
        sa, sb = cut(a, a0, a1), cut(b, b0, b1)
        ba, bb = _box(sa), _box(sb)
        if ba[0] > bb[2] + tol or bb[0] > ba[2] + tol or ba[1] > bb[3] + tol or bb[1] > ba[3] + tol:
            continue
        if a1 - a0 < 1.0 / 32 and b1 - b0 < 1.0 / 32:
            t, u = (a0 + a1) / 2, (b0 + b1) / 2
            for _ in range(12):
                pa, pb = at(a, t), at(b, u)
                ex, ey = pa[0] - pb[0], pa[1] - pb[1]
                da, db = _tan(a, t), _tan(b, u)
                da, db = (2 * da[0], 2 * da[1]), (2 * db[0], 2 * db[1])
                det = -da[0] * db[1] + db[0] * da[1]
                if abs(det) < 1e-12:
                    break
                dt = (ex * db[1] - db[0] * ey) / det
                du = (da[1] * ex - da[0] * ey) / det
                t, u = t + dt, u + du
                if abs(dt) + abs(du) < 1e-13:
                    break
            pa, pb = at(a, t), at(b, u)
            if hypot(pa[0] - pb[0], pa[1] - pb[1]) < tol and a0 - 0.05 <= t <= a1 + 0.05 and b0 - 0.05 <= u <= b1 + 0.05:
                if -1e-6 < t < 1 + 1e-6 and -1e-6 < u < 1 + 1e-6:
                    out.append((t, u))
            continue
        am, bm = (a0 + a1) / 2, (b0 + b1) / 2
        stack += [(a0, am, b0, bm), (a0, am, bm, b1), (am, a1, b0, bm), (am, a1, bm, b1)]
    for k, t in ((0, 0.0), (4, 1.0)):     # common end points
        for m, u in ((0, 0.0), (4, 1.0)):
            if hypot(a[k] - b[m], a[k + 1] - b[m + 1]) < tol:
                out.append((t, u))
    return out


# ---------------------------------------------------------------- booleans --
def _collect(s, leaves):
    if s.op:
        return s.op, _collect(s.a, leaves), _collect(s.b, leaves)
    leaves.append(s.cs)
    return len(leaves) - 1


def _inside(tree, w):
    if isinstance(tree, int):
        return w[tree] != 0
    a = _inside(tree[1], w)
    if tree[0] == "+":
        return a or _inside(tree[2], w)
    if not a:
        return False
    b = _inside(tree[2], w)
    return b if tree[0] == "&" else not b


WARN = []


def offset(shape, w, join="round", limit=3.0):
    """The shape made fatter by w on every side (thinner when w < 0). join: "round" or "miter"."""
    raw = []
    for c in outline(shape):
        parts = []
        for s in c:              # a curve that turns a lot is halved first
            q = [s]
            if len(s) == 6:
                for _ in range(2):
                    n = []
                    for g in q:
                        a, b = _tan(g, 0.0), _tan(g, 1.0)
                        t = abs(atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1]))
                        n += [cut(g, 0, 0.5), cut(g, 0.5, 1)] if t > 0.6 else [g]
                    q = n
            parts += q
        segs = []
        m = len(parts)
        for i, g in enumerate(parts):
            a, b = _tan(g, 0.0), _tan(g, 1.0)
            la, lb = hypot(*a), hypot(*b)
            ax, ay, bx, by = a[0] / la, a[1] / la, b[0] / lb, b[1] / lb
            p0, p1 = (g[0] - ay * w, g[1] + ax * w), (g[-2] - by * w, g[-1] + bx * w)
            cr = ax * by - ay * bx
            if len(g) == 4 or abs(cr) < 1e-6:
                segs.append(p0 + p1)
            else:
                t = ((p1[0] - p0[0]) * by - (p1[1] - p0[1]) * bx) / cr
                segs.append(p0 + (p0[0] + ax * t, p0[1] + ay * t) + p1)
            h = parts[(i + 1) % m]
            c0 = _tan(h, 0.0)
            lc = hypot(*c0)
            cx, cy = c0[0] / lc, c0[1] / lc
            turn = atan2(bx * cy - by * cx, bx * cx + by * cy)
            x, y = g[-2], g[-1]
            p2 = (x - cy * w, y + cx * w)
            if abs(turn) < 1e-5:
                continue
            if turn * w < 0:     # the gap on the outer side of a corner
                if join == "miter" and 1 / max(1e-6, cos(turn / 2)) <= limit:
                    k = abs(w) * tan(abs(turn) / 2)
                    q = (p1[0] + bx * k, p1[1] + by * k)
                    segs += [p1 + q, q + p2]
                else:
                    a0 = atan2(p1[1] - y, p1[0] - x)
                    segs += _arc(x, y, abs(w), a0, a0 + turn)
            else:
                segs += [p1 + (x, y), (x, y) + p2]
        raw.append(_join(segs))
    return Shape(outline(Shape(raw), True))


def outline(shape, neg=False):
    """Clean contours of a shape. neg: only what runs clockwise (y up) counts as filled."""
    leaves = []
    tree = _collect(shape, leaves)
    for tk, ek, jig in ((1e-8, 2e-7, 0), (1e-6, 2e-5, 0), (1e-7, 3e-6, 0), (1e-8, 2e-7, 1), (1e-8, 2e-7, 2), (1e-8, 2e-7, 3)):
        use = leaves
        if jig:                  # edges that almost coincide: shift the parts by a hair
            use = [Shape(cs).move(sin(k * 7.3 + jig) * 2e-3, cos(k * 5.1 + jig) * 2e-3).cs for k, cs in enumerate(leaves)]
        out, bad = _solve(tree, use, tk, ek, neg)
        if not bad:
            return out
    WARN.append("open contour")
    return out


def _solve(tree, leaves, tk, ek, neg=False):
    src, seg = [], []                    # seg: [src, t0, t1, geometry, leaf]
    for li, cs in enumerate(leaves):
        for c in cs:
            for s in c:
                src.append(s)
                k = len(src) - 1
                ts = [0.0, 1.0]
                if len(s) == 6:
                    d = s[1] - 2 * s[3] + s[5]
                    if abs(d) > 1e-12 and 1e-9 < (s[1] - s[3]) / d < 1 - 1e-9:
                        ts.insert(1, (s[1] - s[3]) / d)
                for a, b in zip(ts, ts[1:]):
                    seg.append([k, a, b, cut(s, a, b) if len(ts) > 2 else s, li])
    if not seg:
        return [], 0
    bb = [_box(s[3]) for s in seg]
    size = max(max(b[2] for b in bb) - min(b[0] for b in bb), max(b[3] for b in bb) - min(b[1] for b in bb))
    tol, eps = size * tk, size * ek
    n = len(seg)
    cuts = [[0.0, 1.0] for _ in seg]
    for i in range(n):
        a, ba = seg[i][3], bb[i]
        for j in range(i + 1, n):
            b, bo = seg[j][3], bb[j]
            if ba[0] > bo[2] + tol or bo[0] > ba[2] + tol or ba[1] > bo[3] + tol or bo[1] > ba[3] + tol:
                continue
            if len(a) == 4 and len(b) == 4:
                hits = _cross_ll(a, b, tol)
            elif len(a) == 4:
                hits = _cross_lq(a, b, tol)
            elif len(b) == 4:
                hits = [(t, u) for u, t in _cross_lq(b, a, tol)]
            else:
                hits = _cross_qq(a, b, tol)
            for t, u in hits:
                cuts[i].append(min(1.0, max(0.0, t)))
                cuts[j].append(min(1.0, max(0.0, u)))

    # ---- shared corners ----
    grid, pts = {}, []

    def pid(x, y):
        gx, gy = int(round(x / (tol * 8))), int(round(y / (tol * 8)))
        for ix in (gx - 1, gx, gx + 1):
            for iy in (gy - 1, gy, gy + 1):
                for k in grid.get((ix, iy), ()):
                    if hypot(pts[k][0] - x, pts[k][1] - y) < tol * 6:
                        return k
        pts.append((x, y))
        grid.setdefault((gx, gy), []).append(len(pts) - 1)
        return len(pts) - 1

    # ---- winding numbers ----
    flat = [(s[3], s[4], b) for s, b in zip(seg, bb)]

    def wind(x, y):
        w = [0] * len(leaves)
        for s, li, b in flat:
            if not (b[1] <= y < b[3]) or b[2] < x:
                continue
            up = s[-1] > s[1]
            if b[0] > x:
                w[li] += 1 if up else -1
                continue
            if len(s) == 4:
                px = s[0] + (s[2] - s[0]) * (y - s[1]) / (s[3] - s[1])
            else:
                best = None
                for t in _roots(s[1] - 2 * s[3] + s[5], 2 * (s[3] - s[1]), s[1] - y):
                    d = 0 if 0 <= t <= 1 else min(abs(t), abs(t - 1))
                    if best is None or d < best[0]:
                        best = (d, t)
                px = at(s, min(1.0, max(0.0, best[1])))[0] if best else s[0]
            if px > x:
                w[li] += 1 if up else -1
        return [min(0, v) for v in w] if neg else w

    edges, seen = [], {}
    for i in range(n):
        k, t0, t1, g, li = seg[i]
        ts = sorted(cuts[i])
        use = [ts[0]]
        ln = hypot(g[-2] - g[0], g[-1] - g[1]) + (hypot(g[2] - g[0], g[3] - g[1]) if len(g) == 6 else 0)
        for t in ts[1:]:
            if (t - use[-1]) * ln > tol * 4:
                use.append(t)
        if use[-1] != 1.0:
            if len(use) > 1:
                use[-1] = 1.0
            else:
                continue
        for a, b in zip(use, use[1:]):
            m = (a + b) / 2
            x, y = at(g, m)
            dx, dy = _tan(g, m)
            d = hypot(dx, dy)
            if d < 1e-15:
                continue
            nx, ny = -dy / d * eps, dx / d * eps
            il, ir = _inside(tree, wind(x + nx, y + ny)), _inside(tree, wind(x - nx, y - ny))
            if il == ir:
                continue
            pa, pb = pid(*at(g, a)), pid(*at(g, b))
            if pa == pb:
                continue
            ga, gb = t0 + (t1 - t0) * a, t0 + (t1 - t0) * b
            if il:
                pa, pb, ga, gb = pb, pa, gb, ga
            key = (min(pa, pb), max(pa, pb))
            if any(hypot(x - q[0], y - q[1]) < tol * 40 for q in seen.get(key, ())):
                continue
            seen.setdefault(key, []).append((x, y))
            edges.append((pa, pb, k, ga, gb))

    # ---- chains ----
    out_at = {}
    for i, e in enumerate(edges):
        out_at.setdefault(e[0], []).append(i)
    used = [False] * len(edges)
    contours, bad = [], 0
    for i in range(len(edges)):
        if used[i]:
            continue
        chain, j = [], i
        while True:
            used[j] = True
            chain.append(edges[j])
            e = edges[j]
            if e[1] == edges[i][0]:
                break
            opts = [q for q in out_at.get(e[1], ()) if not used[q]]
            if not opts:
                chain = None
                break
            if len(opts) > 1:
                g = cut(src[e[2]], e[3], e[4])
                ix, iy = _tan(g, 1.0)

                def turn(q):
                    gq = cut(src[edges[q][2]], edges[q][3], edges[q][4])
                    ox, oy = _tan(gq, 0.0)
                    return atan2(ix * oy - iy * ox, ix * ox + iy * oy)

                opts.sort(key=turn)
            j = opts[0]
        if chain is None:
            bad += 1
            continue
        contours.append(chain)
    return [c for c in (_tidy(ch, src, pts, size * 1e-6) for ch in contours) if c], bad


def _tidy(chain, src, pts, tol):
    """Glues pieces of one curve and lines that go straight on."""
    items = [list(e) for e in chain]

    def glue(a, b):
        if a[2] == b[2] and abs(a[4] - b[3]) < 1e-7 and (a[4] - a[3]) * (b[4] - b[3]) > 0:
            return [a[0], b[1], a[2], a[3], b[4]]
        return None

    changed = True
    while changed and len(items) > 1:
        changed = False
        for i in range(len(items)):
            j = (i + 1) % len(items)
            g = glue(items[i], items[j]) if i != j else None
            if g:
                items[i] = g
                items.pop(j)
                changed = True
                break
    segs = []
    for a, b, k, t0, t1 in items:
        g = cut(src[k], t0, t1)
        segs.append(pts[a] + g[2:-2] + pts[b])
    i = 0
    while i < len(segs) and len(segs) > 2:       # crumbs
        a = segs[i]
        if hypot(a[-2] - a[0], a[-1] - a[1]) < tol * 60 and (len(a) == 4 or hypot(a[2] - a[0], a[3] - a[1]) < tol * 60):
            j = (i + 1) % len(segs)
            segs[j] = (a[0], a[1]) + segs[j][2:]
            segs.pop(i)
        else:
            i += 1
    changed = True
    while changed and len(segs) > 2:
        changed = False
        for i in range(len(segs)):
            j = (i + 1) % len(segs)
            a, b = segs[i], segs[j]
            if len(a) == 4 and len(b) == 4:
                ax, ay, bx, by = a[2] - a[0], a[3] - a[1], b[2] - b[0], b[3] - b[1]
                if abs(ax * by - ay * bx) < tol * 4 * (hypot(ax, ay) + hypot(bx, by)) and ax * bx + ay * by > 0:
                    segs[i] = (a[0], a[1], b[2], b[3])
                    segs.pop(j)
                    changed = True
                    break
    if len(segs) < 2 or abs(area([segs])) < tol * 100:
        return None
    return segs


def area(cs):
    """Signed area; positive when counter-clockwise in y-up space."""
    a = 0.0
    for c in cs:
        for s in c:
            if len(s) == 4:
                a += (s[0] * s[3] - s[2] * s[1]) / 2
            else:
                x0, y0, x1, y1, x2, y2 = s
                a += (2 * (x0 * y1 - x1 * y0) + 2 * (x1 * y2 - x2 * y1) + (x0 * y2 - x2 * y0)) / 6
    return a


# ------------------------------------------------------------------ output --
def _f(v, nd):
    s = "%.*f" % (nd, v)
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def svg(shape, nd=2):
    """Path data for SVG."""
    cs = outline(shape) if isinstance(shape, Shape) else shape
    out = []
    for c in cs:
        out.append("M%s %s" % (_f(c[0][0], nd), _f(c[0][1], nd)))
        for i, s in enumerate(c):
            if len(s) == 4:
                if i < len(c) - 1:
                    out.append("L%s %s" % (_f(s[2], nd), _f(s[3], nd)))
            else:
                out.append("Q%s %s %s %s" % tuple(_f(v, nd) for v in s[2:]))
        out.append("Z")
    return "".join(out)
