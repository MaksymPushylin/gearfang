"""22 px check: art/ui/out/tiny.html holds the pictograms at 22 px, tiny_zoom.html shows its picture magnified."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "..", "assets", "ui")
names = [f[:-4] for f in sorted(os.listdir(SRC)) if f.endswith(".svg") and f != "logo.svg"]
if len(sys.argv) > 1:
    names = [n for n in names if any(n == a or (a.endswith("*") and n.startswith(a[:-1])) for a in sys.argv[1:])]
cols = 12
h = "<body style='margin:0;background:#232934'>"
lab = "<body style='margin:0;background:#000;position:relative'><img src='tiny.png' style='width:%dpx;image-rendering:pixelated;display:block'>" % (cols * 30 * 4)
for i, n in enumerate(names):
    d = re.search(r' d="([^"]+)"', open(os.path.join(SRC, n + ".svg"), encoding="utf-8").read()).group(1)
    x, y = (i % cols) * 30, (i // cols) * 30
    h += "<svg width=22 height=22 viewBox='0 0 96 96' style='position:absolute;left:%dpx;top:%dpx'><path fill='#f4f2ea' fill-rule='evenodd' d='%s'/></svg>" % (x + 4, y + 2, d)
    lab += "<div style='position:absolute;left:%dpx;top:%dpx;font:10px sans-serif;color:#f5b80a'>%s</div>" % (x * 4 + 4, y * 4 + 106, n)
open(os.path.join(HERE, "out", "tiny.html"), "w", encoding="utf-8").write(h)
open(os.path.join(HERE, "out", "tiny_zoom.html"), "w", encoding="utf-8").write(lab)
rows = (len(names) + cols - 1) // cols
print(cols * 30, rows * 30, cols * 120, rows * 120)
