"""Pictograms: writes assets/ui/*.svg and the contact sheet art/ui/out/sheet_*.html.

  sh art/ui/py.sh art/ui/build.py [prefix ...]      only the names that start so
"""
import os
import sys
import time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from parts import ICONS, svg
import vec
import icons_ab
for m in ("icons_ui", "icons_brand", "icons_em"):
    if os.path.exists(os.path.join(HERE, m + ".py")):
        __import__(m)

DST = os.path.join(HERE, "..", "..", "assets", "ui")
OUT = os.path.join(HERE, "out")
HEAD = '<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 96 96"><path fill="#ffffff" fill-rule="evenodd" d="%s"/></svg>\n'
SIGN = ["#1f5fb8", "#1e9e5a", "#f5b80a", "#d5342b"]


def make(name):
    vec.WARN.clear()
    s = ICONS[name]()
    cs = vec.outline(s)
    b = vec.bbox(cs)
    return name, svg(cs, 2), b, list(vec.WARN)


def sheet(rows, title):
    h = ["<meta charset=utf-8><style>body{margin:0;padding:8px;background:#232934;color:#b9bec6;font:11px sans-serif}"
         ".c{display:inline-block;width:206px;margin:3px;background:#2a313d;border-radius:6px;vertical-align:top;padding:6px;white-space:nowrap}"
         ".s{display:inline-block;padding:4px;border-radius:5px;line-height:0;margin-left:4px}</style>"]
    for i, (n, d) in enumerate(rows):
        g = lambda k, c="#fff": "<svg width=%d height=%d viewBox='0 0 96 96'><path fill='%s' fill-rule='evenodd' d='%s'/></svg>" % (k, k, c, d)
        c = SIGN[i % 4]
        ink = "#14181f" if c == "#f5b80a" else "#f4f2ea"
        h.append("<div class=c>%s %s <span style='display:inline-block;width:44px;text-align:center'>%s<br><span class=s style='background:%s;margin:0'>%s</span></span><br>%s</div>"
                 % (g(96), g(44), g(22), c, g(28, ink), n))
    open(os.path.join(OUT, "sheet_%s.html" % title), "w", encoding="utf-8").write("".join(h))


if __name__ == "__main__":
    t0 = time.time()
    pre = tuple(sys.argv[1:]) or ("",)
    todo = [n for n in ICONS if n.startswith(pre)]
    os.makedirs(DST, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    with Pool(6) as pool:
        done = pool.map(make, todo, chunksize=2)
    for n, d, b, w in done:
        with open(os.path.join(DST, n + ".svg"), "w", encoding="utf-8", newline="\n") as f:
            f.write(HEAD % d)
        if w or b[0] < 1 or b[1] < 1 or b[2] > 95 or b[3] > 95:
            print("look at", n, [round(v, 1) for v in b], w)
    sheet([(n, d) for n, d, _, _ in done], (pre[0] or "all").strip("_"))
    print(len(done), "pictograms, %.1f s" % (time.time() - t0))
