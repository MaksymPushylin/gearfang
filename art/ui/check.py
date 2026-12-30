"""Checks every SVG of assets/ui against the rules for the game: names, size, elements, colour.
sh art/ui/py.sh art/ui/check.py"""
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from vec_path import bounds

SRC = os.path.join(HERE, "..", "..", "assets", "ui")
WANT = ["ab_" + n for n in "boost guard hop spikes smoke ram draft flock sting storm reflect bolt glide web ghost fire rebirth stomp ice hook ink howl hunt".split()]
WANT += ["ui_" + n for n in """garage parts container alliance quests rating shop settings mail chat back close plus minus check lock unlock
star star_empty info play flag users user crown trash dismantle upgrade refresh sound sound_off music music_off vibration arrow_left arrow_right
drift brake nitro clock gift medal edit search send eye eye_off report link key bolt speed accel handling armor power sort filter exit bot wifi
wifi_off donate paint camera phone copy skull home map trophy_up trophy_down sprint tank drift_class gun_class""".split()]
WANT += ["set_" + n for n in "hornet basalt volta salvo gekko".split()]
WANT += ["league_%d" % i for i in range(1, 7)] + ["em_%d" % i for i in range(1, 13)]
have = sorted(f[:-4] for f in os.listdir(SRC) if f.endswith(".svg"))
print("wanted %d, found %d and the logo" % (len(WANT), len([n for n in have if n != "logo"])))
print("missing:", sorted(set(WANT) - set(have)) or "none", " extra:", sorted(set(have) - set(WANT) - {"logo"}) or "none")
OK = {"path", "rect", "circle", "polygon", "g"}
bad = 0
small = []
for n in have:
    p = os.path.join(SRC, n + ".svg")
    root = ET.parse(p).getroot()
    ns = "{http://www.w3.org/2000/svg}"
    kinds = {e.tag.replace(ns, "") for e in root.iter()} - {"svg"}
    fills = {e.get("fill") for e in root.iter() if e.get("fill")}
    size = (root.get("width"), root.get("height"), root.get("viewBox"))
    want = ("640", "160", "0 0 640 160") if n == "logo" else ("96", "96", "0 0 96 96")
    cols = {"#f4f2ea", "#f5b80a", "#14181f"} if n == "logo" else {"#ffffff"}
    x0, y0, x1, y1 = bounds(" ".join(e.get("d") for e in root.iter(ns + "path")))
    note = []
    if not kinds <= OK:
        note.append("elements %s" % kinds)
    if size != want:
        note.append("size %s" % (size,))
    if not fills <= cols:
        note.append("colours %s" % fills)
    if min(x0, y0) < 0 or x1 > float(want[0]) or y1 > float(want[1]):
        note.append("sticks out %s" % ((x0, y0, x1, y1),))
    if n != "logo" and max(x1 - x0, y1 - y0) < 66:
        small.append("%s %.0fx%.0f" % (n, x1 - x0, y1 - y0))
    if note:
        bad += 1
        print("BAD", n, note)
print("smaller than 66 px:", small or "none")
print("largest file %d bytes, all together %d" % (max(os.path.getsize(os.path.join(SRC, n + ".svg")) for n in have), sum(os.path.getsize(os.path.join(SRC, n + ".svg")) for n in have)))
print("ALL OK" if not bad and set(WANT) <= set(have) else "PROBLEMS")
