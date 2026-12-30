"""Reads assets/fonts/GearfangPlate.ttf back and checks it: checksums, tables, outlines, coverage, digits, kerning."""
import os
import struct

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", "GearfangPlate.ttf")
d = open(P, "rb").read()
u16 = lambda o: struct.unpack_from(">H", d, o)[0]
i16 = lambda o: struct.unpack_from(">h", d, o)[0]
u32 = lambda o: struct.unpack_from(">I", d, o)[0]
total = lambda b: sum(struct.unpack(">%dI" % ((len(b) + 3) // 4), b + b"\0" * (-len(b) % 4))) & 0xFFFFFFFF

T = {}
for i in range(u16(4)):
    r = 12 + 16 * i
    T[d[r:r + 4].decode()] = (u32(r + 8), u32(r + 12), u32(r + 4))
assert list(T) == sorted(T), "tables are not sorted"
for t, (o, n, c) in T.items():
    b = bytearray(d[o:o + n])
    if t == "head":
        b[8:12] = b"\0\0\0\0"
    assert o % 4 == 0 and total(bytes(b)) == c, "checksum of " + t
assert total(d) == 0xB1B0AFBA, "checksum of the file"
need = {"OS/2", "cmap", "glyf", "head", "hhea", "hmtx", "kern", "loca", "maxp", "name", "post"}
assert need <= set(T), need - set(T)

h, hh, o2, mx = T["head"][0], T["hhea"][0], T["OS/2"][0], T["maxp"][0]
n = u16(mx + 4)
assert u16(h + 18) == 1000 and u32(h + 12) == 0x5F0F3CF5 and i16(h + 50) == 1
assert (i16(hh + 4), i16(hh + 6), i16(hh + 8)) == (900, -220, 0)
assert u16(o2 + 4) == 700 and u16(o2 + 62) & 0x20 and (i16(o2 + 68), i16(o2 + 70), i16(o2 + 72)) == (900, -220, 0)
assert T["loca"][1] == 4 * (n + 1) and T["hmtx"][1] == 4 * n == 4 * u16(hh + 34)
loca = [u32(T["loca"][0] + 4 * i) for i in range(n + 1)]
assert loca == sorted(loca) and loca[-1] == T["glyf"][1]
adv = [u16(T["hmtx"][0] + 4 * i) for i in range(n)]
lsb = [i16(T["hmtx"][0] + 4 * i + 2) for i in range(n)]

pts = 0
for g in range(n):
    if loca[g] == loca[g + 1]:
        continue
    o = T["glyf"][0] + loca[g]
    c, box = i16(o), [i16(o + 2 + 2 * k) for k in range(4)]
    ends = [u16(o + 10 + 2 * k) for k in range(c)]
    m = ends[-1] + 1
    p = o + 10 + 2 * c + 2 + u16(o + 10 + 2 * c)
    fl = []
    while len(fl) < m:
        f = d[p]
        p += 1
        fl.append(f)
        if f & 8:
            fl += [f] * d[p]
            p += 1
    assert len(fl) == m
    xy = []
    for short, same in ((2, 16), (4, 32)):
        v, out = 0, []
        for f in fl:
            if f & short:
                v += d[p] if f & same else -d[p]
                p += 1
            elif not f & same:
                v += i16(p)
                p += 2
            out.append(v)
        xy.append(out)
    assert p <= T["glyf"][0] + loca[g + 1] <= p + 3, "length of glyph %d" % g
    on = [i for i in range(m) if fl[i] & 1]
    assert min(xy[0][i] for i in on) >= box[0] - 1 and max(xy[0][i] for i in on) <= box[2] + 1
    assert min(xy[1][i] for i in on) >= box[1] - 1 and max(xy[1][i] for i in on) <= box[3] + 1
    assert lsb[g] == box[0] and box[1] >= -220 and box[3] <= 900
    pts += m

cm = T["cmap"][0]
s = cm + u32(cm + 4 + 8 + 4)
assert u16(s) == 4 and (u16(cm + 12), u16(cm + 14)) == (3, 1)
k = u16(s + 6) // 2


def gid(c):
    for i in range(k):
        if u16(s + 14 + 2 * i) >= c:
            a, dl, ro = s + 16 + 2 * k + 2 * i, s + 16 + 4 * k + 2 * i, s + 16 + 6 * k + 2 * i
            if u16(a) > c:
                return 0
            if u16(ro) == 0:
                return (c + u16(dl)) & 0xFFFF
            return u16(ro + u16(ro) + 2 * (c - u16(a)))
    return 0


NEED = ("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzАБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯЁабвгдежзийклмнопрстуфхцчшщъыьэюяё"
        "ІЇЄҐіїєґ \u00a0.,:;!?'\"«»„“”’()[]/\\|-–—_+−=×*#№%&@°•·…<>~^←→↑↓▲▼◀▶★☆✓✕₴$€")
miss = [c for c in NEED if not gid(ord(c))]
assert not miss, miss
assert all(gid(ord(c)) == gid(ord(c.upper())) for c in NEED if c.isalpha())
assert {adv[gid(ord(c))] for c in "0123456789"} == {500}, "digits are not tabular"

kn = T["kern"][0]
np = u16(kn + 10)
assert u16(kn + 2) == 1 and u16(kn + 6) == 14 + 6 * np and u16(kn + 8) == 1
pr = {}
last = -1
for i in range(np):
    q = kn + 18 + 6 * i
    assert u32(q) > last
    last = u32(q)
    pr[u16(q), u16(q + 2)] = i16(q + 4)
kv = {t: pr.get((gid(ord(t[0])), gid(ord(t[1]))), 0) for t in ("ГА", "ТА", "АУ", "РА", "LA", "AV", "TO", "HH", "ОО")}
print("OK: %d bytes, %d glyphs, %d points, %d kerning pairs, %s" % (len(d), n, pts, np, kv))
