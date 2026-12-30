"""Pictograms large, from the written files: art/ui/out/big.html. python art/ui/big.py size name ..."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "..", "assets", "ui")
k = int(sys.argv[1])
h = "<body style='margin:8px;background:#232934;font:11px sans-serif;color:#b9bec6'>"
for n in sys.argv[2:]:
    for f in sorted(os.listdir(SRC)):
        if f.endswith(".svg") and (f[:-4] == n or (n.endswith("*") and f.startswith(n[:-1]))):
            d = re.search(r' d="([^"]+)"', open(os.path.join(SRC, f), encoding="utf-8").read()).group(1)
            h += ("<div style='display:inline-block;margin:4px;text-align:center'><svg width=%d height=%d viewBox='0 0 96 96' style='background:#2f3745'>"
                  "<rect x=8 y=8 width=80 height=80 fill='none' stroke='#46536a' stroke-width='.4'/><path fill='#f4f2ea' fill-rule='evenodd' d='%s'/></svg><br>%s</div>" % (k, k, d, f[:-4]))
open(os.path.join(HERE, "out", "big.html"), "w", encoding="utf-8").write(h)
