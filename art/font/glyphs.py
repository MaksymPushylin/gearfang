"""Drawings of Gearfang Plate. Units: 1000 per em, y up, baseline 0, capital height 700.

put(name, shape, width, left, right): the shape is drawn from x = 0 to width, then the
side bearings are added. GL[name] = (shape, advance), CMAP[codepoint] = name.
"""
from math import cos, hypot, pi, radians, sin

from vec import Shape, arc, box, circle, line, path, pie, poly, rect, ring, union

CAP = 700
V, H, D = 118, 108, 113          # stem, bar, diagonal
RO, RI = 130, 46                 # corners of the bowls: outside and inside
MID = 302                        # bottom of the middle bar
SL, RL, DL, OL = 54, 44, 16, 30  # side bearings: stem, bowl, diagonal, open side
FIG, FW = 500, 412               # digits: advance and drawn width

GL, CMAP = {}, {}


def put(name, shape, w, l, r=None, codes=""):
    GL[name] = (shape.move(l, 0) if shape else None, w + l + (l if r is None else r))
    for c in codes:
        CMAP[ord(c) if isinstance(c, str) else c] = name


# ----------------------------------------------------------------- pieces --
def stem(x, y0=0, y1=CAP, w=V):
    return rect(x, y0, x + w, y1)


def bar(x0, x1, y, h=H):
    return rect(x0, y, x1, y + h)


def bowl(x0, y0, x1, y1, ro=RO, ri=RI, v=V, h=H, sq="", out="", vl=None):
    """Closed bowl. sq: corners that stay square, any of "a" (x0,y0) "b" (x1,y0) "c" (x1,y1) "d" (x0,y1).
    out: corners that are square only outside."""
    o = tuple(0 if c in sq + out else ro for c in "abcd")
    i = tuple(0 if c in sq else ri for c in "abcd")
    return rect(x0, y0, x1, y1, o) - rect(x0 + (v if vl is None else vl), y0 + h, x1 - v, y1 - h, i)


def dia(xb, xt, w, y0=0, y1=CAP):
    """Diagonal with level ends: left edge from (xb, y0) to (xt, y1), w measured level."""
    return poly([(xb, y0), (xb + w, y0), (xt + w, y1), (xt, y1)])


def lw(dx, dy, d=D):
    """Level width of a diagonal that is d thick."""
    return d * hypot(dx, dy) / abs(dy)


def bite(xt, xb, y=MID + H / 2, depth=46, up=60, dn=64):
    """Signature of the face: a straight-cut bite at the waist. xt, xb: right side of the
    upper and of the lower bowl. For the left side pass the mirrored shape."""
    ax = min(xt, xb) - depth
    ku, kd = 60 / (xt - ax), 60 / (xb - ax)
    return poly([(ax, y), (xt + (xt - ax) * ku, y + up * (1 + ku)), (max(xt, xb) + 200, y + up * (1 + ku)),
                 (max(xt, xb) + 200, y - dn * (1 + kd)), (xb + (xb - ax) * kd, y - dn * (1 + kd))])


# ---------------------------------------------------------------- letters --
def a_(w=490, a=158):
    k = (w - a) / 2
    q = lw(k, CAP, D)
    legs = dia(0, k, q) + dia(w - q, w - k - q, q)
    return legs + (bar(0, w, 140, 100) & poly([(20, 0), (k + 20, CAP), (w - k - 20, CAP), (w - 20, 0)]))


put("A", a_(), 490, DL, codes="AА")

w = 432
put("Be", stem(0) + bar(0, w - 26, CAP - H) + bowl(0, 0, w, 420, sq="ad"), w, SL, RL - 4, "Б")

w = 440
put("B", bowl(0, 0, w, MID + H, sq="ad", out="c") + bowl(0, MID, w - 14, CAP, sq="ad", out="b") - bite(w - 14, w), w, SL, RL - 4, "BВ")

w = 372
put("Ge", stem(0) + bar(0, w, CAP - H), w, SL, OL - 8, "Г")
put("Gheup", stem(0) + bar(0, w, CAP - H) + rect(w - 108, CAP - H, w, 806), w, SL, OL - 6, "Ґ")


def de():
    w, foot = 540, 104
    top, right = 158, w - 62
    q = lw(98, CAP - H)
    s = poly([(60, 0), (top, CAP), (right, CAP), (right, 0)])
    ins = poly([(60 + 98 * H / CAP + q, H), (top - 98 * H / CAP + q, CAP - H), (right - V, CAP - H), (right - V, H)])
    return s - ins + bar(0, w, 0) + rect(0, -126, foot, H) + rect(w - foot, -126, w, H)


put("De", de(), 540, 22, codes="Д")

w = 384
E = stem(0) + bar(0, w, 0) + bar(0, w - 26, MID) + bar(0, w, CAP - H)
put("E", E, w, SL, OL, "EЕ")
DOT = 108


def dots(cx, gap=74, w=DOT):
    return rect(cx - gap / 2 - w, 770, cx - gap / 2, 770 + DOT) + rect(cx + gap / 2, 770, cx + gap / 2 + w, 770 + DOT)


put("Io", E + dots(w / 2 + 6), w, SL, OL, "Ё")


def arms(x, reach, k, d=D, ym=CAP / 2):
    """Two diagonals to the right of a stem whose right side is x; k: run over rise."""
    q = lw(k, 1, d)
    xr = x + reach
    up = dia(xr - q - k * (CAP - ym), xr - q, q, ym, CAP)
    dn = dia(xr - q, xr - q - k * ym, q, 0, ym)
    keep = rect(x, -1, xr + 1, CAP + 1)
    return (up + dn) & keep


w = 664
r = (w - V) / 2
put("Zhe", stem(r) + arms(r + V, r, 0.50, 106) + arms(r + V, r, 0.50, 106).flipx(w / 2), w, DL - 2, codes="Ж")


def ze(w, up=12):
    m = w / 2
    t = bowl(up * 0.6, MID, w - up, CAP, out="b") - rect(-1, MID - 1, m, 498)
    b = bowl(0, 0, w, MID + H, out="c") - rect(-1, 204, m, MID + H + 1)
    return t + b + bar(116, m + 1, MID) - bite(w - up, w)


put("Ze", ze(404), 404, 34, RL - 4, codes="З")

w = 444


def en(w, d=112):
    """N: stems and a falling diagonal that reaches both corners."""
    lo, hi = 1.2, 6.0
    a = V + 12
    for _ in range(60):
        m = (lo + hi) / 2
        t = (CAP - m * (w - 2 * a)) / hypot(1, m)
        lo, hi = (m, hi) if t > d else (lo, m)
    m = lo
    return stem(0) + stem(w - V) + poly([(V - 1, CAP), (a, CAP), (w - V, CAP - m * (w - V - a)), (w - V, 0), (w - a, 0), (V, m * (w - V - a)), (V - 1, m * (w - V - a))])


put("N", en(w), w, SL, codes="N")
put("I_", en(w).flipx(w / 2), w, SL, codes="И")
BREVE = arc(0, 0, 84, 180, 360, 84)
put("Short", en(w).flipx(w / 2) + BREVE.move(w / 2, 886), w, SL, codes="Й")

w = 452
put("K", stem(0) + arms(V, w - V, 0.66), w, SL, DL - 4, "KК")


def el():
    w, run = 500, 132
    q = lw(run, CAP)
    return poly([(0, 0), (run, CAP), (w, CAP), (w, 0), (w - V, 0), (w - V, CAP - H), (run * (CAP - H) / CAP + q, CAP - H), (q, 0)])


put("El", el(), 500, DL, SL, "Л")


def em(w=568, v=114, flat=96, low=176, top=132):
    c = w / 2
    m = (CAP - low - 158) / (c - top)
    s = rect(0, 0, w, CAP)
    s = s - poly([(top, CAP + 1), (top, CAP), (c, low + 158), (w - top, CAP), (w - top, CAP + 1)])
    y = low + m * (c - flat / 2 - v)
    return s - poly([(v, -1), (v, y), (c - flat / 2, low), (c + flat / 2, low), (w - v, y), (w - v, -1)])


put("M", em(), 568, SL - 2, codes="MМ")

w = 430
put("H", stem(0) + stem(w - V) + bar(0, w, MID), w, SL, codes="HН")
w = 448
put("O", bowl(0, 0, w, CAP, ro=158, ri=66), w, RL - 2, codes="OО")
w = 430
put("Pe", stem(0) + stem(w - V) + bar(0, w, CAP - H), w, SL, codes="П")
w = 426
put("P", stem(0) + bowl(0, 258, w, CAP, sq="ad"), w, SL, RL - 18, "PР")
w = 424
put("C", bowl(0, 0, w, CAP) - rect(w / 2, 220, w + 1, 480), w, RL, 34, "CС")
ie = bowl(0, 0, w, CAP) - rect(w / 2, 206, w + 1, 496) + bar(V - 1, w - 92, MID)
put("Ie", ie, w, RL, 32, "Є")
put("Ereversed", ie.flipx(w / 2), w, 32, RL, "Э")
w = 424
put("T", bar(0, w, CAP - H) + stem((w - V) / 2), w, 22, codes="TТ")


def u_():
    w = 466
    run = 226
    q = lw(run, CAP)
    right = dia(w - q - run, w - q, q)
    # left arm: from the top left corner to the long stroke
    k = 0.40
    qa = lw(k, 1)
    arm = dia(0 + k * 500, 0, qa, 200, CAP)
    clip = poly([(-1, CAP + 1), (w - q + 2, CAP + 1), (w - q - run + 40, -1), (-1, -1)])
    low = 196
    return right + (arm & clip & rect(-1, low, w, CAP + 1))


put("U_", u_(), 466, DL - 2, codes="У")

w = 616
put("Ef", stem((w - V) / 2) + bowl(0, 108, w, 600, ro=128, ri=44, h=100), w, RL - 4, codes="Ф")


def ex(w=476, a=0.0):
    q = lw(w - 126, CAP)
    return dia(0, w - q, q) + dia(w - q, 0, q)


put("X", ex(), 476, DL - 2, codes="XХ")
w, tail = 430, 62
put("Tse", stem(0) + stem(w - V) + bar(0, w + tail, 0) + rect(w + tail - 104, -126, w + tail, H), w + tail, SL, 18, "Ц")
w = 416
put("Che", stem(w - V) + rect(0, 258, w, CAP, (RO, 0, 0, 0)) - rect(V, 258 + H, w - V, CAP + 1, (RI, 0, 0, 0)) - rect(-1, CAP, w - V, CAP + 2), w, SL - 18, SL, "Ч")
w = 644
sha = stem(0) + stem((w - V) / 2) + stem(w - V) + bar(0, w, 0)
put("Sha", sha, w, SL, codes="Ш")
put("Shcha", sha + bar(0, w + tail, 0) + rect(w + tail - 104, -126, w + tail, H), w + tail, SL, 18, "Щ")
w = 426
soft = stem(0) + bowl(0, 0, w, 424, sq="ad")
put("Soft", soft, w, SL, RL - 20, "Ь")
put("Hard", soft.move(108) + bar(0, 200, CAP - H), w + 108, 20, RL - 20, "Ъ")
w = 392
put("Yeru", stem(0) + bowl(0, 0, w, 424, sq="ad") + stem(w + 74), w + 74 + V, SL, codes="Ы")
put("Yu", stem(0) + bar(0, 220, MID) + bowl(V + 66, 0, V + 66 + 436, CAP, ro=150, ri=60), V + 66 + 436, SL, RL - 2, "Ю")


def ar(w=440, y=276, run=126):
    q = lw(run, y)
    return stem(0) + bowl(0, y, w - 4, CAP, sq="ad") + dia(w - q, w - q - run * (y + 40) / y, q, 0, y + 40)


put("R", ar(), 440, SL, 26, "R")
put("Ya", ar().flipx(220), 440, 26, SL, "Я")
put("I", stem(0), V, SL + 4, codes="IІ")
# narrow dots: the letter keeps the spacing of I without help from kerning, which is lost at 14 px
put("Yi", stem(0) + dots(V / 2, 58, 78), V, SL + 4, codes="Ї")

# ---- Latin only ----
w = 436
put("D", stem(0) + bowl(0, 0, w, CAP, ro=150, ri=60, sq="ad"), w, SL, RL - 2, "D")
w = 372
put("F", stem(0) + bar(0, w - 22, MID - 14) + bar(0, w, CAP - H), w, SL, OL - 8, "F")


def ge(w=436):
    s = bowl(0, 0, w, CAP) - rect(w / 2, 300, w + 1, 486)
    return s + poly([(196, 366), (w, 366), (w, 200), (w - V, 200), (w - V, 258), (252, 258)])


put("G", ge(), 436, RL, SL - 8, "G")
w = 384
put("J", rect(0, 0, w, CAP, (RO, RO, 0, 0)) - rect(V, H, w - V, CAP + 1, (RI, RI, 0, 0)) - rect(-1, 214, V + 1, CAP + 1) - rect(-1, CAP, w - V + 1, CAP + 2), w, 26, SL, "J")
w = 372
put("L", stem(0) + bar(0, w, 0), w, SL, OL - 10, "L")
w = 448
put("Q", bowl(0, 0, w, CAP, ro=158, ri=66) + dia(w - 96, 226, 134, 0, 196), w, RL - 2, 14, "Q")


def es(w=416):
    m = w / 2
    t = bowl(4, MID, w - 6, CAP, ro=126) - rect(m, MID - 1, w + 1, 494)
    b = bowl(0, 0, w, MID + H) - rect(-1, 206, m, MID + H + 1)
    return t + b


put("S", es(), 416, RL - 8, codes="S")
w = 430
put("U", rect(0, 0, w, CAP, (RO, RO, 0, 0)) - rect(V, H, w - V, CAP + 1, (RI, RI, 0, 0)), w, SL - 2, codes="U")


def ve(w=486, a=150):
    k = (w - a) / 2
    q = lw(k, CAP)
    return dia(k, 0, q) + dia(w - k - q, w - q, q)


put("V", ve(), 486, DL - 4, codes="V")


def we(w=704, a=146, top=400):
    k = 128
    q = lw(k, CAP, 106)
    c = w / 2
    s = dia(k, 0, q) + dia(k + q - 34, c - 60, q - 6)
    return s + s.flipx(c)


put("W", we(), 704, DL - 4, codes="W")


def wy(w=476, y=258):
    k = (w - V) / 2
    q = lw(k, CAP - y)
    arms_ = dia(k - (q - V) / 2, 0, q, y - 30, CAP)
    return stem(k, 0, y + 40) + ((arms_ + arms_.flipx(w / 2)) & rect(-1, y - 30, w + 1, CAP + 1) & poly([(k, 0), (k + V, 0), (k + V, y), (w + 1, CAP + 1), (-1, CAP + 1), (k, y)]))


put("Y", wy(), 476, DL - 6, codes="Y")


def zed(w=416):
    k = w - 140
    q = lw(k, CAP - 2 * H + 90)
    return bar(0, w, 0) + bar(0, w, CAP - H) + poly([(0, H - 1), (q, H - 1), (w, CAP - H + 1), (w - q, CAP - H + 1)])


put("Z", zed(), 416, 30, codes="Z")


# ----------------------------------------------------------------- digits --
def fig(ch, name, shape, w=FW):
    put(name, shape, w, (FIG - w) / 2, codes=ch)


fig("0", "zero", bowl(0, 0, FW, CAP, ro=132, ri=48))


def one():
    x = 146
    return stem(x) + poly([(x + 6, CAP), (x + 1, CAP), (0, 588), (0, 446), (x + 1, 558)])


fig("1", "one", one(), 264)


def two(w=FW):
    x2, y1 = 152, 392
    dx, dy = w - x2, y1 - H
    n = hypot(dx, dy)
    ux, uy = dx / n, dy / n
    ox, oy = w - uy * D, y1 + ux * D
    return poly([(0, 490), (0, CAP, RO), (w, CAP, RO), (w, y1, 190), (x2, H), (w, H), (w, 0), (0, 0),
                 (0, oy - ox * uy / ux), (w - V, oy - (ox - w + V) * uy / ux, 84), (w - V, CAP - H, RI), (V, CAP - H, RI), (V, 490)])


fig("2", "two", two())
fig("3", "three", ze(FW, 10))


def four(w=436):
    y0, y1 = 126, 126 + H
    top = 196
    q = lw(top, CAP - y1)
    s = poly([(0, y0), (0, y1), (top, CAP), (top + q, CAP), (q, y1), (w, y1), (w, y0)])
    return s + rect(w - 48 - V, 0, w - 48, 400)


fig("4", "four", four(), 436)


def five(w=FW):
    m = w / 2
    b = bowl(0, 0, w, 436) - rect(-1, 200, m, 437)
    return rect(0, 328, V, CAP) + bar(0, w - 18, CAP - H) + b + bar(V - 1, m + 1, 328)


fig("5", "five", five())


def six(w=FW):
    f = bowl(0, 0, w, CAP) - rect(w / 2, 300, w + 1, 512)
    return f + bowl(0, 0, w, 424, sq="d")


fig("6", "six", six())


def seven(w=FW):
    run = 186
    q = lw(run, CAP - H)
    return poly([(0, CAP), (w, CAP), (w, CAP - H), (w - run, 0), (w - run - q, 0), (w - q, CAP - H), (0, CAP - H)])


fig("7", "seven", seven())
fig("8", "eight", bowl(0, 0, FW, MID + H, out="cd") + bowl(10, MID, FW - 10, CAP, out="ab") - bite(FW - 10, FW, depth=40) - bite(FW - 10, FW, depth=40).flipx(FW / 2))
fig("9", "nine", six().rot(180, FW / 2, CAP / 2))


# ------------------------------------------------------------ punctuation --
DT = 122                         # full stop, square
CM = [(0, DT), (DT, DT), (DT, 6), (52, -118), (-24, -118), (18, 0), (0, 0)]     # comma: a fang
put("space", None, 220, 0, codes=" ")
CMAP[0xA0] = "space"
put("thinspace", None, 110, 0, codes=[0x2009, 0x202F])
CMAP[0x2007] = "figspace"
put("figspace", None, FIG, 0)
CMAP[0xAD] = "hyphen"

dot = rect(0, 0, DT, DT)
comma = poly(CM)
put("period", dot, DT, 50, codes=".")
put("comma", comma, DT, 50, codes=",")
put("colon", dot.move(0, 98) + dot.move(0, 480), DT, 54, codes=":")
put("semicolon", comma.move(0, 98) + dot.move(0, 480), DT, 54, codes=";")
put("ellipsis", dot + dot.move(204) + dot.move(408), 408 + DT, 50, codes="…")
put("periodcentered", dot.move(0, 350 - DT / 2), DT, 50, codes="·")
put("bullet", circle(105, 350, 105), 210, 46, codes="•")
put("exclam", poly([(0, CAP), (DT, CAP), (DT - 8, 206), (8, 206)]) + dot, DT, 58, codes="!")


def ask(w=392):
    x = 122
    return poly([(0, 494), (0, CAP, RO), (w, CAP, RO), (w, 288, RO), (x + V, 288), (x + V, 206), (x, 206), (x, 288 + H, 40),
                 (w - V, 288 + H, RI), (w - V, CAP - H, RI), (V, CAP - H, RI), (V, 494)]) + dot.move(x - 2)


put("question", ask(), 392, 32, codes="?")
tick = poly([(0, CAP), (108, CAP), (92, 452), (16, 452)])
put("quotesingle", tick, 108, 46, codes="'")
put("quotedbl", tick + tick.move(166), 274, 46, codes='"')
cm = poly([(0, 0), (114, 0), (114, -112), (54, -232), (-18, -232), (22, -112), (0, -112)])     # raised comma, hangs from 0
put("quoteright", cm.move(18, CAP), 132, 38, codes=["’", 0x02BC])
put("quoteleft", cm.rot(180).move(114, CAP - 232), 132, 38, codes="‘")
put("quotedblright", cm.move(18, CAP) + cm.move(186, CAP), 300, 38, codes="”")
put("quotedblleft", cm.rot(180).move(114, CAP - 232) + cm.rot(180).move(282, CAP - 232), 300, 38, codes="“")
put("quotedblbase", cm.move(18, 114) + cm.move(186, 114), 300, 38, codes="„")


def chev(w, h, d):
    """Chevron that points left; ends are cut level."""
    q = d * hypot(w, h / 2) / (h / 2)
    return poly([(0, h / 2), (w, h), (w + q, h), (q, h / 2), (w + q, 0), (w, 0)]), w + q


g, gw = chev(132, 420, 92)
put("guillemetleft", g.move(0, 140) + g.move(172, 140), gw + 172, 34, codes="«")
put("guillemetright", (g.move(0, 140) + g.move(172, 140)).flipx((gw + 172) / 2), gw + 172, 34, codes="»")
g, gw = chev(236, 500, 104)
put("less", g.move(0, 100), gw, (FIG - gw) / 2, codes="<")
put("greater", g.move(0, 100).flipx(gw / 2), gw, (FIG - gw) / 2, codes=">")

put("parenleft", rect(0, -94, 320, 794, (150, 0, 0, 150)) - rect(110, -94 + 92, 330, 794 - 92, (66, 0, 0, 66)) - rect(214, -100, 330, 800), 214, 52, 26, "(")
put("parenright", GL["parenleft"][0].flipx(146), 214, 26, 52, ")")
br = rect(0, -94, 206, 794) - rect(110, -94 + 92, 207, 794 - 92)
put("bracketleft", br, 206, 56, 26, "[")
put("bracketright", br.flipx(103), 206, 26, 56, "]")
br = poly([(290, 794), (100, 794, 110), (100, 424, 40), (24, 350), (100, 276, 40), (100, -94, 110), (290, -94), (290, -4),
           (206, -4, 30), (206, 306, 50), (152, 350), (206, 394, 50), (206, 704, 30), (290, 704)]).move(-24)
put("braceleft", br, 266, 30, 26, "{")
put("braceright", br.flipx(133), 266, 26, 30, "}")
put("grave", poly([(0, CAP), (120, CAP), (190, 560), (96, 560)]), 190, 40, codes="`")
put("slash", dia(0, 258, 116, -60, 760), 374, 14, codes="/")
put("backslash", dia(258, 0, 116, -60, 760), 374, 14, codes="\\")
put("bar", rect(0, -120, 100, 820), 100, 70, codes="|")
put("hyphen", bar(0, 236, 298, 104), 236, 40, codes=["-", 0x2010, 0x2011])
put("endash", bar(0, 420, 298, 104), 420, 40, codes="–")
put("emdash", bar(0, 760, 298, 104), 760, 40, codes="—")
put("underscore", bar(0, 500, -160, 90), 500, 0, codes="_")

# ------------------------------------------------------------------ maths --
MY = 350                         # middle line of the signs
SG = 408


def sign(name, s, codes):
    put(name, s, SG, (FIG - SG) / 2, codes=codes)


sign("minus", bar(0, SG, MY - 52, 104), "−")
sign("plus", bar(0, SG, MY - 52, 104) + rect(SG / 2 - 54, MY - SG / 2, SG / 2 + 54, MY + SG / 2), "+")
sign("equal", bar(0, SG, MY + 48, 100) + bar(0, SG, MY - 148, 100), "=")
cross = bar(-222, 222, -54, 108) + rect(-54, -222, 54, 222)
sign("multiply", cross.rot(45).scale(0.98).move(SG / 2, MY), "×")
star6 = union(rect(-41, 0, 41, 178).rot(60 * i) for i in range(6))
put("asterisk", star6.move(154, 520), 308, 34, codes="*")
put("numbersign", dia(76, 128, 96) + dia(286, 338, 96) + bar(18, 510, 414, 92) + bar(0, 492, 194, 92), 510, 28, codes="#")
put("asciicircum", poly([(0, 420), (142, CAP), (258, CAP), (400, 420), (276, 420), (200, 578), (124, 420)]), 400, 50, codes="^")
put("asciitilde", line([(30, 250), (104, 428), (316, 272), (390, 450)], 98, r=70), 420, 40, codes="~")
put("degree", bowl(0, 0, 250, 250, ro=125, ri=49, v=76, h=76).move(0, CAP - 250), 250, 36, codes="°")
small = bowl(0, 0, 270, 330, ro=104, ri=34, v=88, h=82)
put("percent", small.move(0, CAP - 330) + small.move(384) + dia(120, 420, lw(300, CAP, 92)), 654, 34, codes="%")
put("numero", en(436) + bowl(0, 0, 268, 330, ro=104, ri=34, v=90, h=84).move(496, CAP - 330) + bar(496, 764, 222, 86), 764, SL, 40, "№")


def amp(w=528):
    """The loop, a long diagonal to the lower right, and a bowl that opens into an arm."""
    loop = rect(62, 360, 366, CAP, 124) - rect(168, 452, 260, CAP - 96, 42)
    leg = poly([(66, 470), (170, 520), (w, 0), (w - 142, 0)])
    back = poly([(262, 470), (366, 500), (150, 250), (40, 290)])
    low = rect(0, 0, 440, 400, (RO, 150, 0, RO)) - rect(114, 100, 330, 300, (42, 60, 0, 40)) - poly([(200, 401), (441, 401), (441, -1), (400, -1), (400, 150), (330, 150), (200, 312)])
    arm = poly([(300, 130), (386, 316), (504, 316), (420, 134), (380, 110)])
    return loop + leg + (low + arm - poly([(170, 452), (260, 452), (260, 420), (214, 380)]))


put("ampersand", amp(), 528, 34, 18, "&")


def at_(w=730):
    y0, y1, t = -116, CAP, 90
    o = rect(0, y0, w, y1, (200, 0, 200, 200)) - rect(t + 4, y0 + t, w - t - 4, y1 - t, (112, 0, 112, 112)) - rect(590, y0 - 1, w + 1, 96)
    a = rect(204, 96, 530, 494, (116, 0, 0, 116)) - rect(300, 96 + t, 436, 494 - t, (34, 0, 0, 34))
    return o + a + (rect(436, 96, w, 96 + t + 40, (0, 120, 0, 0)) - rect(529, 96 + t, w - t - 4, 400, (0, 34, 0, 0)))


put("at", at_(), 720, 44, codes="@")
# ----------------------------------------------------------------- money --
sd = es()
put("dollar", sd + rect(208 - 50, CAP - 20, 208 + 50, CAP + 96) + rect(208 - 50, -96, 208 + 50, 20), 416, (FIG - 416) / 2, codes="$")
e = (bowl(60, 0, 452, CAP) - rect(256, 206, 453, 496)) + bar(0, 350, 384, 84) + bar(0, 330, 236, 84)
put("Euro", e, 452, 20, 28, "€")


def hryvnia(w=468):
    """Mirrored S in two halves; the bars keep a clear slit between them."""
    x0, x1, v, h = 36, w - 36, 112, 98
    top = rect(x0, 400, x1, CAP, (0, 0, RO, RO)) - rect(x0 + v, 300, x1 - v, CAP - h, (0, 0, RI, RI)) - rect(x0 - 1, 300, x0 + v + 1, 522)
    low = top.rot(180, w / 2, CAP / 2)
    return top + low + bar(0, w, 374, 78) + bar(0, w, 248, 78) + poly([(w / 2 - 88, 300), (w / 2 + 44, 300), (w / 2 + 88, 400), (w / 2 - 44, 400)])


put("hryvnia", hryvnia(), 468, 16, codes="₴")
# ---------------------------------------------------------------- arrows --


def arrow(w=600):
    """Road arrow to the right, middle on y = 0."""
    k, h, d = 236, 250, 118
    q = d * hypot(k, h) / h
    head = poly([(w, 0), (w - k, h), (w - k - q, h), (w - q, 0), (w - k - q, -h), (w - k, -h)])
    return head + rect(0, -57, w - 60, 57)


ar_ = arrow()
put("arrowright", ar_.move(0, MY), 600, 40, codes="→")
put("arrowleft", ar_.flipx(300).move(0, MY), 600, 40, codes="←")
put("arrowup", ar_.rot(90).move(250, MY - 300), 500, 40, codes="↑")
put("arrowdown", ar_.rot(-90).move(250, MY + 300), 500, 40, codes="↓")
t = 540
put("triangleup", poly([(0, 90), (t, 90), (t / 2, 600)], 20), t, 34, codes="▲")
put("triangledown", poly([(0, 610), (t, 610), (t / 2, 100)], 20), t, 34, codes="▼")
put("triangleright", poly([(0, MY - t / 2), (0, MY + t / 2), (510, MY)], 20), 510, 40, codes="▶")
put("triangleleft", poly([(510, MY - t / 2), (510, MY + t / 2), (0, MY)], 20), 510, 40, codes="◀")


def star(r, k=0.47):
    return [(r * (1 if i % 2 == 0 else k) * sin(pi * i / 5), r * (1 if i % 2 == 0 else k) * cos(pi * i / 5)) for i in range(10)]


R = 372
put("star", poly(star(R), 10).move(354, 334), 708, 26, codes="★")
put("staroutline", (poly(star(R), 10) - poly(star(R - 128))).move(354, 334), 708, 26, codes="☆")
put("check", line([(40, 330), (232, 138), (600, 560)], 128), 690, 24, codes="✓")
put("ballotx", cross.scale(1.12).rot(45).move(262, MY), 524, 40, codes="✕")
