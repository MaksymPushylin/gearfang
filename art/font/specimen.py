"""Test pages of the built font in art/font/out: text.html (strings at real sizes) and grid.html (all characters)."""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from glyphs import CMAP

OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
CSS = """<meta charset=utf-8><style>
@font-face{font-family:GP;src:url(../../../assets/fonts/GearfangPlate.ttf?%d)}
*{box-sizing:border-box}body{margin:0;padding:14px;font-family:GP;background:#232934;color:#f4f2ea}
.r{display:flex;align-items:baseline;gap:22px;white-space:nowrap;margin:0 0 6px}.g{display:inline-block;width:64px;height:78px;text-align:center;background:#313947;margin:2px;font-size:40px;line-height:54px}
.g i{display:block;font:10px/10px sans-serif;color:#b9bec6}.p{display:inline-block;padding:4px 14px;border-radius:7px;background:#f4f2ea;color:#14181f;margin:0 8px 8px 0;border:3px solid #14181f}
</style>""" % time.time()

LINES = ["В ГОНКУ", "ФЕНИКС ★★★★☆", "УРОВЕНЬ 24", "287 КМ/Ч", "1 250 ГАЕК", "ОТКРЫТЬ КОНТЕЙНЕР", "ЩЁГОЛЬ ЪЫЬЭЮЯ", "ЇЖАК ҐАВА ЄНОТ", "SALVO BASALT",
         "ЭКИПИРОВКА", "ЖЁЛТЫЙ ФАРФОР", "№ 7 · 100 %", "ОБЪЁМ ЦЕХА", "МАМОНТ ДРИФТ", "+15 % УРОНА", "00:45.87", "HORNET VOLTA GEKKO", "АУДИТ ТАТУ ГРУЗ", "З’ЇЗД ₴ 1 990", "→ ← ↑ ↓ ▲ ▼ ◀ ▶ ✓ ✕"]
h = [CSS]
for size in (14, 18, 28):
    h.append("<div style='font-size:%dpx;margin-bottom:12px;line-height:1.5'>%s</div>" % (size, " &nbsp; ".join(LINES)))
h.append("<div style='font-size:64px;line-height:1.16'>%s</div>" % "<br>".join("%s &nbsp; %s" % (LINES[i], LINES[i + 1]) for i in range(0, 10, 2)))
h.append("<div style='font-size:34px;margin-top:10px'>" + "".join("<span class=p>%s</span>" % t for t in ("ШМЕЛЬ", "ФЕНИКС", "КРАКЕН", "Вдова", "Їжак_7", "NITRO-88", "А 777 КЕ")) + "</div>")
open(os.path.join(OUT, "text.html"), "w", encoding="utf-8").write("".join(h))
g = [CSS]
for c in sorted(CMAP):
    if c > 0x20 and c not in (0xA0, 0xAD, 0x2007, 0x2009, 0x202F):
        g.append("<div class=g>&#%d;<i>%04X</i></div>" % (c, c))
open(os.path.join(OUT, "grid.html"), "w", encoding="utf-8").write("".join(g))
