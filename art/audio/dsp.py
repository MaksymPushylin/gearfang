"""Synthesis toolkit for every sound of Gearfang: numpy only, no samples.

Signals are float arrays, time on the last axis, at SR = 64 kHz: twice the rate of
the files, so distortion and fast sweeps have room for their harmonics. down()
brings a finished sound to OUT = 32 kHz. Filters, echoes and rooms are applied in
the frequency domain, so there are no per-sample Python loops.

Loops are built "on a ring": after begin(name, ring=True) time wraps around, what
runs over the end continues at the start, and there is no seam to hide.
"""
import math, os, struct, zlib
from contextlib import contextmanager
from functools import lru_cache
import numpy as np

SR, OUT = 64000, 32000
_rng = np.random.default_rng(0)
_ring = False
_pace = 1.0


# ------------------------------------------------------------------ basics --
def begin(name, ring=False, pace=1.0):
    """Every sound starts here: its own repeatable randomness, its own kind of time.
    pace 0.8: all that is written in seconds happens in 80% of that time; pitches,
    vibrato and rooms stay as they are. This is how a sound is made shorter."""
    global _rng, _ring, _pace
    _rng, _ring, _pace = np.random.default_rng(zlib.crc32(name.encode())), ring, pace


@contextmanager
def straight():
    """Inside a loop: build one separate event in ordinary, not circular, time."""
    global _ring
    was, _ring = _ring, False
    try:
        yield
    finally:
        _ring = was


def T(sec):
    return int(round(sec * _pace * SR))


def secs(n):
    return np.arange(n) / (SR * _pace)


def clock(n):
    """Real seconds, whatever the pace: for vibrato and the like."""
    return np.arange(n) / SR


def rnd(lo=0.0, hi=1.0, n=None):
    return _rng.uniform(lo, hi, n)


def logrnd(lo, hi, n=None):
    """Random, evenly spread over octaves: for frequencies and times."""
    return np.exp(_rng.uniform(math.log(lo), math.log(hi), n))


def gauss(n=None, s=1.0):
    return _rng.normal(0.0, s, n)


def db(x):
    return 10 ** (np.asarray(x) / 20)


def todb(x):
    return 20 * np.log10(np.maximum(np.abs(x), 1e-9))


def unit(x):
    return x / max(np.abs(x).max(), 1e-12)


def note(name):
    """'A4' -> 440.0, 'C#5', 'Bb3'"""
    k = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[name[0]]
    k += name.count("#") - name[1:].count("b")
    return 440.0 * 2 ** ((k - 9) / 12 + int(name[-1]) - 4)


# --------------------------------------------------------------- envelopes --
def line(n, *pts):
    """Straight segments through (second, value)."""
    x, y = zip(*pts)
    return np.interp(secs(n), x, y)


def slide(n, *pts):
    """Exponential segments through (second, value > 0): pitch glides, loudness."""
    x, y = zip(*pts)
    return np.exp(np.interp(secs(n), x, np.log(y)))


def hit(n, tau, a=0.0004):
    """Struck: rises in `a` seconds, falls by e every `tau` seconds."""
    t = secs(n)
    return np.exp(-t / tau) * _rise(t / a)


def swell(n, top, up=2.0, tau=0.1):
    """Whoosh: grows to 1 at `top` seconds with power `up`, then falls with `tau`."""
    t = secs(n)
    return np.where(t < top, (t / top) ** up, np.exp(-np.maximum(t - top, 0) / tau))


def gate(n, on, off, a=0.003, r=0.01):
    """1 between `on` and `off` seconds, soft edges."""
    t = secs(n)
    return _rise((t - on) / a) * _rise((off - t) / r)


def _rise(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


def wobble(n, rate, power=0.0):
    """Smooth random movement up to `rate` Hz, about -2.5..2.5 (deviation 1)."""
    X = np.fft.rfft(_rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    X *= np.exp(-(f / rate) ** 2) * np.maximum(f, SR / n) ** power
    X[0] = 0
    y = np.fft.irfft(X, n)
    return y / max(y.std(), 1e-12)


# ----------------------------------------------------------------- filters --
# Each maker returns a function: frequencies -> complex response (analogue
# prototypes, so transients stay causal). `k` cascades the same stage.
def lp(f0, q=0.707, k=1):
    return lambda f: (1 / (1 + 1j * f / f0 / q - (f / f0) ** 2)) ** k


def hp(f0, q=0.707, k=1):
    return lambda f: (-(f / f0) ** 2 / (1 + 1j * f / f0 / q - (f / f0) ** 2)) ** k


def bp(f0, q=1.0, k=1):
    return lambda f: (1j * f / f0 / q / (1 + 1j * f / f0 / q - (f / f0) ** 2)) ** k


def pk(f0, q, gain):
    a = 10 ** (gain / 40)
    return lambda f: (1 + 1j * f / f0 * a / q - (f / f0) ** 2) / (1 + 1j * f / f0 / a / q - (f / f0) ** 2)


def ls(f0, gain):
    """Low shelf: `gain` dB below f0."""
    a = 10 ** (gain / 20)
    return lambda f: (1j * f / f0 + a) / (1j * f / f0 + 1)


def hs(f0, gain):
    """High shelf: `gain` dB above f0."""
    a = 10 ** (gain / 20)
    return lambda f: (1j * f / f0 * a + 1) / (1j * f / f0 + 1)


def comb(delay, g, damp=6000.0):
    """Echo of an echo: a pipe or a bottle. Negative g: a pipe open at one end."""
    return lambda f: 1 / (1 - g * np.exp(-2j * np.pi * f * delay) / (1 + 1j * f / damp))


def para(*stages):
    """Stages side by side, each (dB, response): formants of a voice or a body."""
    return lambda f: sum(db(g) * h(f) for g, h in stages)


def curve(*pts):
    """Any loudness curve through (Hz, dB); no phase shift, for noise."""
    x, y = zip(*pts)
    return lambda f: db(np.interp(np.log(np.maximum(f, 1.0)), np.log(x), y))


@lru_cache(64)
def _freqs(m):
    return np.fft.rfftfreq(m, 1 / SR)


@lru_cache(256)
def _fast(n):
    return min(b << max(0, math.ceil(math.log2(n / b))) for b in (1, 3, 5, 9, 15, 25, 27, 45, 75))


def _room_for(n, tail):
    return n if _ring else _fast(n + int(tail * SR))


def eq(x, *stages, tail=0.3):
    """Run x through the filter stages. `tail`: how long the filters may ring."""
    n = x.shape[-1]
    m = _room_for(n, tail)
    X, f = np.fft.rfft(x, m), _freqs(m)
    for s in stages:
        X = X * s(f)
    return np.fft.irfft(X, m)[..., :n]


def sweep(x, kind, f0, q=0.707, tail=0.1):
    """Filter `kind` (lp, hp, bp) whose frequency follows the array f0: a crossfade
    along a row of fixed filters, close enough for the ear to hear one moving."""
    n = x.shape[-1]
    lf = np.log2(np.broadcast_to(f0, n))
    lo, hi = lf.min(), lf.max()
    k = max(1, math.ceil((hi - lo) / min(0.33, 0.3 / q)))
    pos = (lf - lo) / max(hi - lo, 1e-9) * k
    m = _room_for(n, tail)
    X, f, out = np.fft.rfft(x, m), _freqs(m), np.zeros_like(x)
    for i in range(k + 1):
        w = 1 - np.abs(pos - i)
        on = w > 0
        if on.any():
            y = np.fft.irfft(X * kind(2 ** (lo + (hi - lo) * i / k), q)(f), m)[..., :n]
            out[..., on] += y[..., on] * w[on]
    return out


def conv(x, ir):
    n = x.shape[-1]
    m = _room_for(n, ir.shape[-1] / SR)
    if ir.shape[-1] > m:                                   # a ring shorter than the echo
        k = -(-ir.shape[-1] // m)
        ir = np.pad(ir, [(0, 0)] * (ir.ndim - 1) + [(0, k * m - ir.shape[-1])])
        ir = ir.reshape(*ir.shape[:-1], k, m).sum(-2)
    return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[..., :n]


# ----------------------------------------------------------------- sources --
def noise(n, tilt=0.0):
    """Gaussian noise of deviation 1; tilt in dB per octave (-3 pink, -6 brown)."""
    X, f = np.fft.rfft(_rng.standard_normal(n)), _freqs(n)
    X = X * (np.maximum(f, 25.0) / 1000) ** (tilt / 6.02)
    X[0] = 0
    y = np.fft.irfft(X, n)
    return y / y.std()


def phase(f, n, ph=0.0):
    """Running phase in turns, and the phase step. On a ring the pitch is nudged so
    that a whole number of turns fits."""
    f = np.broadcast_to(np.asarray(f, float), (n,))
    if _ring:
        turns = f.sum() / SR
        f = f * max(1, round(turns)) / turns
    return ph + np.cumsum(f) / SR, f / SR


def sine(f, n, ph=0.0):
    return np.sin(2 * np.pi * phase(f, n, ph)[0])


def fm(f, ratio, index, n, ph=0.0):
    """Sine bent by another sine: bells, growls, electric things."""
    p = phase(f, n)[0]
    m = phase(np.asarray(f) * ratio, n)[0]
    return np.sin(2 * np.pi * (p + ph) + index * np.sin(2 * np.pi * m))


def _saw(p, dt):
    p = p % 1.0
    y = 2 * p - 1
    a = p < dt                                             # round off the jump (polyBLEP)
    u = p[a] / dt[a]
    y[a] -= 2 * u - u * u - 1
    a = p > 1 - dt
    u = (p[a] - 1) / dt[a]
    y[a] -= u * u + 2 * u + 1
    return y


def saw(f, n, ph=0.0):
    return _saw(*phase(f, n, ph))


def pulse(f, n, w=0.5, ph=0.0):
    """Rectangle wave; w is the share of the period it stays up."""
    p, dt = phase(f, n, ph)
    return (_saw(p, dt) - _saw(p + w, dt)) * 0.5


def tri(f, n, ph=0.0):
    return 1 - 4 * np.abs(phase(f, n, ph)[0] % 1.0 - 0.5)


def swarm(f, n, voices=5, cents=12.0, wave=saw):
    """Several slightly mistuned oscillators: one fat voice."""
    k = np.linspace(-1, 1, voices)
    return sum(wave(np.asarray(f) * 2 ** (c * cents / 1200), n, rnd()) for c in k) / math.sqrt(voices)


def modal(n, freqs, taus, amps=None, bend=None):
    """A struck body: a sum of fading sines. bend: array that scales every pitch."""
    freqs = np.atleast_1d(freqs)
    taus = np.broadcast_to(taus, freqs.shape)
    amps = np.broadcast_to(1.0 if amps is None else amps, freqs.shape)
    run = np.arange(n) / SR if bend is None else np.cumsum(np.broadcast_to(bend, n)) / SR
    t, out = secs(n), np.zeros(n)
    for f, tau, a in zip(freqs, taus, amps):
        if f > SR * 0.45:
            continue
        k = min(n, T(tau * 8) + 1)
        out[:k] += a * np.exp(-t[:k] / tau) * np.sin(2 * np.pi * f * run[:k] + rnd(0, 0.6))
    return out


def grains(n, times, make, gains=None):
    """Many small sounds: make(i) -> array, placed at times[i] seconds."""
    out = np.zeros(n)
    for i, at in enumerate(times):
        put(out, make(i), at, 1.0 if gains is None else gains[i])
    return out


# ------------------------------------------------------------------ mixing --
def put(buf, x, at=0.0, g=1.0):
    """Add x to buf at `at` seconds; on a ring the end wraps to the start."""
    n, i = buf.shape[-1], T(at)
    if _ring:
        i %= n
        while x.shape[-1]:
            k = min(n - i, x.shape[-1])
            buf[..., i:i + k] += g * x[..., :k]
            x, i = x[..., k:], 0
        return buf
    if i < 0:
        x, i = x[..., -i:], 0
    k = min(n - i, x.shape[-1])
    if k > 0:
        buf[..., i:i + k] += g * x[..., :k]
    return buf


def mix(n, *layers):
    """Layers (at seconds, dB, signal); every signal is first brought to peak 1."""
    out = np.zeros(n)
    for at, g, x in layers:
        put(out, unit(x), at, db(g))
    return out


def drive(x, g=2.0, bias=0.0):
    """Saturation: g is how far the peaks are pushed, bias adds even harmonics."""
    y = np.tanh(unit(x) * g + bias) - math.tanh(bias)
    return unit(y)


def smooth(x, win):
    """Moving average with a soft (Hann) window of `win` seconds, no delay."""
    n, k = x.shape[-1], max(3, T(win) | 1)
    w = np.hanning(k + 2)[1:-1]
    w /= w.sum()
    m = n if _ring else _fast(n + k)
    if k > m:
        return np.full_like(x, x.mean())
    W = np.fft.rfft(np.roll(np.pad(w, (0, m - k)), -(k // 2)))
    return np.fft.irfft(np.fft.rfft(x, m) * W, m)[..., :n]


def level(x, win=0.02):
    return np.sqrt(np.maximum(smooth(x * x, win), 1e-12))


def squash(x, ratio=3.0, win=0.02, floor=-40.0):
    """Compressor: loud and quiet parts come closer together, density rises."""
    e = level(x, win)
    e = np.maximum(e / e.max(), db(floor))
    return x * e ** (1 / ratio - 1)


def flat(x, win=0.12, how=0.8):
    """Even out slow loudness changes of a loop, so its repeat is not heard."""
    e = level(x, win)
    return x * (e.mean() / e) ** how


def warp(x, rate):
    """Play x at a changing speed (array `rate`, 1 = as is): Doppler, tape stops."""
    n = len(rate)
    pos = np.cumsum(rate)
    if _ring:
        pos = pos * len(x) / pos[-1]
        return np.interp(pos, np.arange(len(x) + 1), np.append(x, x[0]))
    return np.interp(pos, np.arange(len(x)), x, right=0.0)[:n]


# ------------------------------------------------------------------- rooms --
@lru_cache(32)
def _ir(rt, dark, seed, wide=False):
    """Echo of a room: early reflections, then a tail whose highs die first."""
    r = np.random.default_rng(seed)
    n = int(rt * 1.1 * SR)
    t = clock(n)
    out = np.zeros((2 if wide else 1, n))
    f = np.fft.rfftfreq(n, 1 / SR)
    edges = (120, 500, 1800, 6000, 20000)
    for ch in out:
        X = np.fft.rfft(r.standard_normal(n))
        for i in range(4):
            lo, hi = edges[i], edges[i + 1]
            band = np.exp(-np.maximum(0, np.log2(lo / np.maximum(f, 1)) * 3) ** 2
                          - np.maximum(0, np.log2(np.maximum(f, 1) / hi) * 3) ** 2)
            ch += np.fft.irfft(X * band, n) * np.exp(-6.9 * t / (rt * dark ** i)) * dark ** (i * 0.5)
        ch *= np.minimum(1, t / 0.004)
        for at in r.uniform(0.003, 0.028, 7):
            ch[int(at * SR)] += r.choice([-1, 1]) * 6 * math.exp(-at / 0.015)
    out /= np.sqrt((out ** 2).sum(-1, keepdims=True))
    return out if wide else out[0]


def room(x, rt=0.25, wet=-12.0, dark=0.72, seed=1):
    """A small garage around the sound; wet: loudness of the echo in dB."""
    return x + db(wet) * conv(x, _ir(rt, dark, seed))


def street(x, wet=-14.0, rt=0.6):
    """Outdoors: a dull slap from the barriers, then a thin tail."""
    e = np.zeros(int(0.12 * SR))
    for at, g in ((0.031, 0.7), (0.047, -0.5), (0.071, 0.45), (0.103, -0.3)):
        e[int(at * SR)] = g
    return x + db(wet) * (eq(conv(x, e), lp(2600), hp(150)) + 0.8 * conv(x, _ir(rt, 0.62, 5)))


# --------------------------------------------------------------- finishing --
def down(x):
    """64 kHz -> 32 kHz, nothing audible folds back."""
    n = x.shape[-1] // 2 * 2
    m = n if _ring else _fast(n + 2048)
    m += m % 2
    X = np.fft.rfft(x[..., :n], m)[..., :m // 2 // 2 + 1]
    f = np.arange(X.shape[-1]) * SR / m
    X = X * (0.5 + 0.5 * np.cos(np.pi * np.clip((f - 14300) / 1500, 0, 1)))
    return np.fft.irfft(X, m // 2)[..., :n // 2] * 0.5


def frames(x, rate=OUT, win=0.02):
    """Power of consecutive 20 ms frames (a stereo file: mean of both sides)."""
    p = np.atleast_2d(x * x).mean(0)
    k = max(1, int(rate * win))
    m = -(-len(p) // k)
    return np.pad(p, (0, m * k - len(p))).reshape(m, k).sum(1) / k


def loud(x, rate=OUT):
    """RMS in dB while the sound is sounding: frames within 20 dB of the loudest."""
    k = min(0.02, x.shape[-1] / rate / 3)
    p = frames(x, rate, k)
    return 10 * math.log10(max(p[p > p.max() * 0.01].mean(), 1e-12))


def limit(x, top=0.88, win=0.0025):
    """Look-ahead limiter: peaks are turned down smoothly before they arrive."""
    a = np.abs(np.atleast_2d(x)).max(0)
    if a.max() <= top:
        return x
    k = max(3, int(win * OUT) | 1)
    h = k // 2
    p = np.pad(a, (k, 2 * k), mode="wrap" if _ring else "constant")
    p = p[:len(p) // k * k].reshape(-1, k)
    left = np.maximum.accumulate(p, 1).ravel()             # sliding maximum over k samples
    right = np.maximum.accumulate(p[:, ::-1], 1)[:, ::-1].ravel()
    m = np.maximum(left[k - 1:], right[:len(right) - k + 1])
    g = np.minimum(1, top / np.maximum(m, 1e-9))
    w = np.hanning(k + 2)[1:-1]
    g = np.convolve(g, w / w.sum(), "same")
    g = g[k - h:k - h + a.size]
    y = x * g
    return y * min(1.0, top / np.abs(y).max())


def write_wav(path, x, loop=False):
    """16-bit PCM. A loop gets one guard sample equal to the first: Godot jumps back
    on reaching the end point and blends towards the sample that stands there."""
    x = np.atleast_2d(x)
    if loop:
        x = np.concatenate([x, x[:, :1]], 1)
    ch, n = x.shape
    pcm = np.round(np.clip(x, -1, 1) * 32767).astype("<i2").T.tobytes()
    chunks = [(b"fmt ", struct.pack("<HHIIHH", 1, ch, OUT, OUT * 2 * ch, 2 * ch, 16)), (b"data", pcm)]
    if loop:
        chunks.append((b"smpl", struct.pack("<15I", 0, 0, 10 ** 9 // OUT, 60, 0, 0, 0, 1, 0, 0, 0, 0, n - 1, 0, 0)))
    body = b"WAVE" + b"".join(k + struct.pack("<I", len(d)) + d for k, d in chunks)
    tmp = path + ".tmp"                                    # a blackout must not leave half a file
    with open(tmp, "wb") as f:
        f.write(b"RIFF" + struct.pack("<I", len(body)) + body)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def read_wav(path):
    """-> (samples as channels x time, rate, loop as (start, end) or None)"""
    b = open(path, "rb").read()
    assert b[:4] == b"RIFF" and b[8:12] == b"WAVE", path
    i, loop = 12, None
    while i + 8 <= len(b):
        k, size = b[i:i + 4], struct.unpack("<I", b[i + 4:i + 8])[0]
        d = b[i + 8:i + 8 + size]
        if k == b"fmt ":
            tag, ch, rate, _, _, bits = struct.unpack("<HHIIHH", d[:16])
            assert (tag, bits) == (1, 16), path
        elif k == b"data":
            x = np.frombuffer(d, "<i2").reshape(-1, ch).T / 32767
        elif k == b"smpl" and struct.unpack("<I", d[28:32])[0]:
            loop = struct.unpack("<II", d[44:52])
        i += 8 + size + size % 2
    return x, rate, loop
