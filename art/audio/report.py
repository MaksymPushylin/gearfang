"""Measures the finished sounds in assets/audio/ (nobody listens in a container).

    report.py [names...]          table: length, levels, spectrum, seam of the loops
    report.py --png [names...]    also draws spectrograms into art/audio/out/
    report.py --png --cut=5-10 music_race      only that part of the file, in seconds
    report.py --near [names...]   also lists the pairs of sounds that are most alike

Columns: loud - RMS while sounding, dB (docs/ART.md has the targets); phone - the same
after a phone speaker, which plays nothing below about 250 Hz; crest - peak over loud;
attack - ms to 90% of the loudest moment; dc - constant offset, % of full scale; centre -
spectral centroid, Hz; then the share of energy per band in %. Loops: jump and bend at the
seam compared with the usual sample to sample change in the same file (1.0 = as anywhere
else), pump - unevenness of loudness.
"""
import glob, math, os, struct, sys, zlib
import numpy as np
import dsp
from dsp import OUT, todb

HERE = os.path.dirname(os.path.abspath(__file__))
WAVS = os.path.join(HERE, "..", "..", "assets", "audio")
PICS = os.path.join(HERE, "out")
BANDS = (0, 80, 300, 1000, 3000, 8000, 16001)
ROW = "{:<17}{:>6}{:>7}{:>7}{:>7}{:>6}{:>7}{:>7}{:>7}  {}{}"


def spectrum(x):
    n = x.shape[-1]
    return np.fft.rfftfreq(n, 1 / OUT), (np.abs(np.fft.rfft(x)) ** 2).sum(0)


def phone(x):
    """What a phone speaker leaves of the sound."""
    n = x.shape[-1]
    m = dsp._fast(n + 4000)
    f = np.fft.rfftfreq(m, 1 / OUT)
    h = dsp.hp(420, 0.8, 2)(f) * dsp.pk(3000, 0.8, 3)(f)
    return np.fft.irfft(np.fft.rfft(x, m) * h, m)[..., :n]


def measure(path, cut=None):
    x, rate, loop = dsp.read_wav(path)
    assert rate == OUT, f"{path}: {rate} Hz"
    if cut:
        x, loop = x[:, int(cut[0] * OUT):int(cut[1] * OUT)], None
    full = x
    if loop:
        x = x[:, :loop[1] - loop[0]]                       # one turn, without the guard sample
    f, p = spectrum(x)
    total = max(p.sum(), 1e-20)
    e = np.sqrt(dsp.frames(x, win=0.002))
    d = {
        "x": x, "loop": loop, "len": full.shape[1] / OUT, "size": os.path.getsize(path),
        "peak": float(todb(np.abs(x).max())), "loud": dsp.loud(x), "phone": dsp.loud(phone(x)),
        "dc": float(np.abs(x.mean(1)).max()), "centre": float((f * p).sum() / total),
        "bands": [float(p[(f >= a) & (f < b)].sum() / total * 100) for a, b in zip(BANDS, BANDS[1:])],
        "attack": float(np.argmax(e >= 0.9 * e.max()) * 2 + 1),
        "ends": (float(np.abs(x[:, 0]).max()), float(np.abs(x[:, -1]).max())),
    }
    if loop:
        ringed = np.concatenate([x, x[:, :3]], 1)
        one, two = np.abs(np.diff(ringed)), np.abs(np.diff(ringed, 2))
        n = x.shape[1]
        d["jump"] = float((one[:, n - 1] / np.sqrt((one ** 2).mean(1))).max())
        d["bend"] = float((two[:, n - 2:n].max(1) / np.sqrt((two ** 2).mean(1))).max())
        d["guard"] = bool((full[:, loop[1]] == full[:, loop[0]]).all() and loop == (0, full.shape[1] - 1))
        q = 10 * np.log10(dsp.frames(x, win=0.05)[:-1] + 1e-12)
        d["pump"] = float(q.std())
    return d


def table(found):
    print(ROW.format("name", "sec", "peak", "loud", "phone", "crest", "attack", "dc", "centre",
                     "".join(f"{b:>6}" for b in ("<80", "-300", "-1k", "-3k", "-8k", "8k+")), "  loop: jump bend pump"))
    bad = []
    for name, d in found.items():
        tail = ""
        if d["loop"]:
            tail = f"  {d['jump']:.1f} {d['bend']:.1f} {d['pump']:.1f}" + ("" if d["guard"] else " NO GUARD")
            if d["jump"] > 4 or d["bend"] > 4 or not d["guard"]:
                bad.append(f"{name}: seam")
        elif max(d["ends"]) > 0.004:
            bad.append(f"{name}: click at the ends {d['ends']}")
        if d["peak"] > -0.99:
            bad.append(f"{name}: peak {d['peak']:.2f} dB")
        if d["dc"] > 0.002:
            bad.append(f"{name}: DC offset {d['dc']:.4f}")
        print(ROW.format(name, f"{d['len']:.2f}", f"{d['peak']:.1f}", f"{d['loud']:.1f}", f"{d['phone']:.1f}",
                         f"{d['peak'] - d['loud']:.0f}", f"{d['attack']:.0f}", f"{d['dc'] * 100:.3f}", f"{d['centre']:.0f}",
                         "".join(f"{b:6.0f}" for b in d["bands"]), tail))
    size = sum(d["size"] for d in found.values())
    print(f"{len(found)} files, {sum(d['len'] for d in found.values()):.1f} s, "
          f"{size / 2 ** 20:.2f} MiB ({size / 1e6:.2f} million bytes)")
    print("problems: " + ("; ".join(bad) if bad else "none"))


# ------------------------------------------------------------ similarity --
def face(x):
    """Loudness of 20 bands over the first 0.8 s, dB below the loudest spot."""
    x = np.atleast_2d(x).mean(0)[:int(0.8 * OUT)]
    x = np.pad(x, (0, int(0.8 * OUT) + 1024 - len(x)))
    s = np.lib.stride_tricks.sliding_window_view(x, 1024)[::800] * np.hanning(1024)
    p = np.abs(np.fft.rfft(s)) ** 2
    e = np.geomspace(90, 15000, 21)
    f = np.fft.rfftfreq(1024, 1 / OUT)
    b = np.stack([p[:, max(1, np.searchsorted(f, lo)):max(2, np.searchsorted(f, hi)) + 1].mean(1)
                  for lo, hi in zip(e, e[1:])])
    b = 10 * np.log10(b + 1e-12)
    return np.maximum(b - b.max(), -40)


def near(found, top=14):
    names = list(found)
    faces = [face(found[n]["x"]) for n in names]
    def gap(a, b):
        return float(np.abs(a - b)[np.maximum(a, b) > -30].mean())    # where either is heard
    pairs = sorted((gap(faces[i], faces[j]), names[i], names[j]) for i in range(len(names)) for j in range(i))
    print("most alike (mean difference in dB; below about 5 they could be confused):")
    for d, a, b in pairs[:top]:
        print(f"  {d:5.1f}  {a} - {b}")


# --------------------------------------------------------------- pictures --
_FONT = {
    "0": "3e5149453e", "1": "00427f4000", "2": "7249494946", "3": "2141494d33", "4": "1814127f10",
    "5": "2745454539", "6": "3c4a494931", "7": "4121110907", "8": "3649494936", "9": "464949291e",
    "a": "2054547840", "b": "7f28444438", "c": "3844444428", "d": "384444287f", "e": "3854545418",
    "f": "00087e0902", "g": "18a4a49c78", "h": "7f08040478", "i": "00447d4000", "j": "2040403d00",
    "k": "7f10284400", "l": "00417f4000", "m": "7c04780478", "n": "7c08040478", "o": "3844444438",
    "p": "fc18242418", "q": "18242418fc", "r": "7c08040408", "s": "4854545424", "t": "04043f4424",
    "u": "3c4040207c", "v": "1c2040201c", "w": "3c4030403c", "x": "4428102844", "y": "4c9090907c",
    "z": "4464544c44", "_": "4040404040", "-": "0808080808", ".": "0000606000",
}
_HEAT = np.array([[8, 8, 16], [48, 18, 88], [140, 36, 110], [222, 82, 60], [250, 170, 50], [255, 250, 200]], float)


def text(img, y, x, s, color=(235, 235, 235), size=2):
    for ch in s:
        for c, v in enumerate(bytes.fromhex(_FONT.get(ch, "0000000000"))):
            for r in range(8):
                if v >> r & 1:
                    img[y + r * size:y + (r + 1) * size, x + c * size:x + (c + 1) * size] = color
        x += 6 * size


def tile(name, d, w=460, h=300, wave=60):
    """Waveform on top, spectrogram below: 40 Hz..16 kHz, 72 dB from dark to light."""
    x, n = d["x"].mean(0), d["x"].shape[1]
    img = np.full((h, w, 3), 20.0)
    m = 512 if n < 0.2 * OUT else 1024 if n < 3 * OUT else 4096
    zoom = 4096 if m < 4096 else 8192
    at = np.linspace(0, n, w).astype(int)
    pad = np.pad(x, m, mode="wrap" if d["loop"] else "constant")
    s = np.stack([pad[m + i - m // 2:m + i + m // 2] for i in at]) * np.hanning(m)
    p = 20 * np.log10(np.abs(np.fft.rfft(s, zoom)) + 1e-9)
    rows = np.geomspace(16000, 40, h - wave - 20)
    f = np.fft.rfftfreq(zoom, 1 / OUT)
    v = np.stack([np.interp(rows, f, q) for q in p], 1)
    v = np.clip((v - v.max()) / 72 + 1, 0, 1) * (len(_HEAT) - 1)
    i = np.minimum(v.astype(int), len(_HEAT) - 2)
    img[wave + 20:] = _HEAT[i] + (_HEAT[i + 1] - _HEAT[i]) * (v - i)[..., None]
    for hz, label in ((100, "100"), (300, "300"), (1000, "1k"), (3000, "3k"), (8000, "8k")):
        r = wave + 20 + int(np.argmin(np.abs(rows - hz)))
        img[r, ::4] = 120
        text(img, r - 8, 2, label, (170, 170, 170), 1)
    step = next(s for s in (0.02, 0.05, 0.1, 0.2, 0.5, 5, 10) if n / OUT / s < 12)
    for k in range(1, int(n / OUT / step) + 1):
        img[wave + 20::6, min(w - 1, int(k * step * OUT / n * w))] = 110
    for c in range(w):
        a = x[at[c]:max(at[c] + 1, at[min(c + 1, w - 1)])]
        if len(a):
            lo, hi = (int(wave / 2 * (1 - u)) for u in (a.max(), a.min()))
            img[20 + lo:20 + hi + 1, c] = (120, 200, 160)
    text(img, 2, 2, f"{name} {n / OUT:.2f}s {d['loud']:.0f}db grid {step}s".replace("0.", "."))
    img[:, -2:] = img[-2:] = 0
    return img


def png(path, img):
    h, w, _ = img.shape
    raw = np.concatenate([np.zeros((h, 1), np.uint8), img.clip(0, 255).astype(np.uint8).reshape(h, -1)], 1)
    out = b"\x89PNG\r\n\x1a\n"
    for k, d in ((b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)), (b"IDAT", zlib.compress(raw.tobytes(), 6)),
                 (b"IEND", b"")):
        out += struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d))
    with open(path, "wb") as f:
        f.write(out)


def sheets(found, cols=3, rows=4):
    """Twelve spectrograms per picture; one or two names get a big picture each."""
    os.makedirs(PICS, exist_ok=True)
    names = list(found)
    if len(names) <= 2:
        for n in names:
            png(os.path.join(PICS, n + ".png"), tile(n, found[n], 1400, 700, 140))
            print("art/audio/out/" + n + ".png")
        return
    for k in range(0, len(names), cols * rows):
        part = [tile(n, found[n]) for n in names[k:k + cols * rows]]
        part += [np.zeros_like(part[0])] * (-len(part) % cols)
        img = np.concatenate([np.concatenate(part[i:i + cols], 1) for i in range(0, len(part), cols)], 0)
        name = f"sheet_{names[k]}.png"
        png(os.path.join(PICS, name), img)
        print(f"art/audio/out/{name}: " + ", ".join(names[k:k + cols * rows]))


if __name__ == "__main__":
    args = sys.argv[1:]
    flags, names = [a for a in args if a[:2] == "--"], [a for a in args if a[:2] != "--"]
    have = sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(WAVS, "*.wav")))
    cut = next((tuple(float(v) for v in f[6:].split("-")) for f in flags if f[:6] == "--cut="), None)
    picked = {n: measure(os.path.join(WAVS, n + ".wav"), cut) for n in (names or have)}
    table(picked)
    if "--near" in flags:
        near(picked)
    if "--png" in flags:
        sheets(picked)
