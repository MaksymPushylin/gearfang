"""Materials and gestures the sounds are layered from: blows, metal, debris, fire,
electricity, rubber, liquid, bells, brass, voices. Every function returns a mono
array of n samples at dsp.SR; levels are set by whoever mixes them.
"""
from dsp import *

SOUNDS = {}                                                # name -> (function, group, dB, loop, pace)


def sound(group, gain=0.0, loop=False, pace=1.0):
    """Registers a sound. group: which loudness it is brought to (build.py); pace: dsp.begin()."""
    def add(fn):
        SOUNDS[fn.__name__] = (fn, group, gain, loop, pace)
        return fn
    return add


# ------------------------------------------------------------------- blows --
def thump(n, f1, f0, drop=0.03, tau=0.12, push=2.5):
    """Low blow: the pitch falls from f1 to f0. Never a bare sine: a second mode that is
    not in tune with the first, the slap of the surface, and saturation, whose overtones
    are all that a phone speaker leaves of it."""
    f = f0 + (f1 - f0) * np.exp(-secs(n) / drop)
    e = hit(n, tau, 0.0012)
    x = drive((sine(f, n) + 0.5 * sine(f * 1.59, n, 0.2) * hit(n, tau * 0.6)) * e, push, 0.35) * e ** 0.5
    slap = eq(noise(n), bp(f0 * 3.5 + 60, 0.6)) * hit(n, tau * 0.4, 0.0008)
    return eq(unit(x) + 0.5 * unit(slap), ls(170, -6))


def burst(n, tau, lo, hi, a=0.0004, tilt=0.0):
    """Short puff of noise between lo and hi Hz."""
    return eq(noise(n, tilt), hp(lo), lp(hi)) * hit(n, tau, a)


def crack(n, tau=0.0025, lo=900):
    """The first instant of a blast or a blow: everything at once."""
    return drive(eq(noise(n), hp(lo)) * hit(n, tau, 0.0001), 3)


def whoosh(n, top, path, q=1.4, up=2.0, tau=0.1, tilt=-1.0, rough=0.25):
    """Air: noise through a moving band. path: (second, Hz) points."""
    x = sweep(noise(n, tilt), bp, slide(n, *path), q)
    return x * swell(n, top, up, tau) * np.maximum(1 + rough * wobble(n, 45), 0.1)


# ------------------------------------------------------------------- metal --
BAR = (1, 2.756, 5.404, 8.933, 13.34)                      # wrench, bolt, link of a chain
CUP = (1, 1.53, 2.41, 3.38, 4.62, 5.95, 7.4)               # hubcap, bowl


def metal(n, f, tau, shape=BAR, soft=0.6, damp=0.75, twin=0.004):
    """Struck metal. soft: how fast overtones weaken; damp: how fast they die;
    twin: every overtone is a close pair, which makes it shimmer like real castings."""
    r = np.asarray(shape, float) * (1 + gauss(len(shape), 0.012))
    k = np.arange(1, len(r) + 1)
    a, t = k ** -soft * rnd(0.6, 1, len(r)), tau * r ** -damp
    return modal(n, np.r_[r * f, r * f * (1 + twin)], np.r_[t, t * 0.8], np.r_[a, a * 0.6])


def plate(n, f, tau, k=24, soft=0.4, spread=0.85):
    """Struck sheet: overtones at even random distances, noisy and dull or gong-like."""
    r = 1 + np.cumsum(rnd(0.3, 1.7, k)) * spread
    r[0] = 1
    return modal(n, r * f, tau * r ** -0.55 * rnd(0.6, 1.2, k), r ** -soft * rnd(0.3, 1, k))


def clank(n, f, tau=0.12, weight=0.5):
    """Heavy metal on metal: contact click, the ringing part, the dull mass behind it."""
    return mix(n, (0, -9, crack(n, 0.0015, 1500)), (0, 0, metal(n, f, tau, soft=0.35)),
               (0, -4, plate(n, f * 0.37, tau * 0.7, 16)),
               (0, todb(weight) - 4, thump(n, f * 0.5, f * 0.17, 0.012, tau * 0.5)))


def crumple(n, length, lo=260, hi=3200, count=90, power=2.2):
    """Sheet metal folding: a crowd of short dents, dense first, rare later."""
    bank = []
    for _ in range(14):
        m = T(rnd(0.02, 0.06))
        bank.append(unit(plate(m, logrnd(lo, hi), rnd(0.006, 0.024), 9)
                         + 0.5 * burst(m, 0.003, 700, 7000)))
    at = length * rnd(0, 1, count) ** power
    return grains(n, at, lambda i: bank[i % 14], rnd(0.15, 1, count) ** 1.5 * np.exp(-at / length * 1.6))


def glass(n, length, count=60):
    """Splinters: tiny high rings scattered over `length` seconds."""
    at = length * rnd(0, 1, count) ** 1.8
    def bit(i):
        m = T(0.09)
        f = logrnd(2300, 8500)
        return modal(m, (f, f * 2.32, f * 1.47), rnd(0.006, 0.03), (1, 0.5, 0.6)) + 0.4 * burst(m, 0.001, 3000, 12000)
    return grains(n, at, bit, rnd(0.1, 1, count) ** 1.6 * np.exp(-at / length * 1.4))


def debris(n, start, length, count=26, steel=0.5):
    """Pieces falling on the road: stones tick, steel parts ring."""
    at = start + (length - start) * rnd(0, 1, count) ** 1.3
    def bit(i):
        if rnd() < steel:
            m = T(0.14)
            return metal(m, logrnd(700, 3800), rnd(0.012, 0.05)) + 0.5 * burst(m, 0.002, 500, 6000)
        m = T(0.05)
        return unit(eq(noise(m), bp(logrnd(500, 2600), 2)) * hit(m, rnd(0.003, 0.009)))
    return grains(n, at, bit, rnd(0.15, 1, count) ** 1.3 * np.exp(-(at - start) / length * 1.8))


def spring(n, f, tau=0.25, spread=0.0016, count=9):
    """Coil: the blow runs round it again and again, high notes lagging behind."""
    def coil(fr):
        lag = 2j * np.pi * fr / f * (1 + np.minimum(fr / 4500, 2) ** 2 * spread * 900)
        return sum((-0.86) ** k * np.exp(-k * lag) for k in range(1, count + 1))
    return eq(burst(n, 0.004, 150, 5200), coil) * hit(n, tau, 0.001)


# ------------------------------------------------------- fire, electricity --
def crackle(n, rate, lo=900, hi=6000, tau=0.0025, env=None):
    """Burning wood, sparks: rare short clicks, `rate` per second."""
    count = max(1, int(rate * n / SR))
    x = np.zeros(n)
    at = _spots(count, n, env)
    x[at] = np.sign(gauss(count)) * rnd(0, 1, count) ** 2.5
    ir = noise(T(0.02)) * hit(T(0.02), tau, 0.0002)
    return eq(conv(x, ir), hp(lo), lp(hi))


def _spots(count, n, env):
    if env is None:
        return (rnd(0, 1, count) * n).astype(int)
    c = np.cumsum(np.maximum(env, 0))
    return np.minimum(np.searchsorted(c / c[-1], rnd(0, 1, count)), n - 1)


def flame(n, low=140, high=2600, rough=0.45):
    """Roar of burning gas: heavy flutter, asymmetric pressure as in a real jet."""
    x = eq(noise(n, -3.5), hp(low, 0.8), lp(high))
    x *= np.maximum(1 + rough * (0.6 * wobble(n, 16) + 0.6 * wobble(n, 60)), 0.05)
    return drive(x + 0.35 * unit(x) ** 2 * np.abs(x).max(), 2.2, 0.35)


def arc(n, hum=110.0, hard=6.0, on=0.6):
    """Electric arc: mains-like buzz torn by breaks, sizzle on every swing."""
    f = hum * (1 + 0.05 * wobble(n, 60))
    p = phase(f, n)[0] % 1.0
    teeth = np.exp(-p * hard) + 0.7 * np.exp(-((p + 0.5) % 1.0) * hard)
    torn = np.clip(wobble(n, 70) * 1.6 + on * 2 - 0.4, 0, 1)
    buzz = eq(drive(saw(f, n) + 0.6 * pulse(f * 2.01, n, 0.2), 4), hp(300), pk(2100, 1.2, 9))
    fizz = eq(noise(n), hp(1800), pk(5200, 1, 6))
    return (0.7 * unit(buzz) + unit(fizz) * teeth * 1.3) * torn + 0.5 * unit(crackle(n, 260, 1500, 11000, 0.0012))


# ------------------------------------------------------------------ rubber --
def tyre(n, f, jitter=0.035, voices=(1, 1.27, 1.61), noisy=0.5):
    """Tyre squeal: rubber sticks and slips, so the pitch trembles; several places of
    the tread sing at once. f: Hz or an array."""
    out = np.zeros(n)
    for i, r in enumerate(voices):
        w = 1 + jitter * (0.7 * wobble(n, 55) + 0.5 * wobble(n, 9))
        x = saw(np.asarray(f) * r * w, n, rnd())
        out += db(-3.5 * i) * x * np.maximum(1 + 0.5 * wobble(n, 28), 0.05)
    mid = float(np.mean(f))
    tone = eq(out, hp(mid * 0.7, 1), lp(mid * 3.4, 0.8), pk(mid * 1.3, 1.5, 5))
    hiss = eq(noise(n), bp(mid * 1.9, 0.7)) * np.maximum(1 + 0.4 * wobble(n, 80), 0)
    return unit(tone) + noisy * unit(hiss)


# ------------------------------------------------------------------ liquid --
def bubble(n, f, rise=1.2, tau=0.03):
    """One bubble: a sine whose pitch climbs as it closes."""
    t = secs(n)
    return np.sin(2 * np.pi * np.cumsum(f * (1 + rise * np.minimum(t / tau, 3) ** 1.3)) / SR) * hit(n, tau, 0.003)


def bubbles(n, times, lo, hi, tau=(0.012, 0.04)):
    return grains(n, times, lambda i: bubble(T(0.2), logrnd(lo, hi), rnd(0.4, 1.3), rnd(*tau)), rnd(0.35, 1, len(times)))


def splat(n, tau=0.05, lo=250, hi=3200):
    """Wet slap: noise broken into drops."""
    wet = np.clip(wobble(n, 130), 0, None) ** 1.5 + 0.15
    return eq(noise(n, -2), hp(lo), lp(hi)) * wet * hit(n, tau, 0.001)


# --------------------------------------------------------- musical colours --
def bell(n, f, tau=0.35, bright=1.0, knock=-16.0):
    """Enamel plate tuned like a small bell: clear, slightly metallic."""
    r = np.array((1, 2.0, 2.99, 4.21, 5.43, 6.8))
    a = np.array((1, 0.42, 0.24, 0.17 * bright, 0.12 * bright, 0.08 * bright))
    x = modal(n, r * f, tau * r ** -0.8, a) + 0.5 * modal(n, r[:3] * f * 1.0015, tau * 0.9 * r[:3] ** -0.8, a[:3])
    return unit(x * _soft(n, 0.0012)) + db(knock) * unit(burst(n, 0.002, 1500, 9000))


def wood(n, f, tau=0.09):
    """Marimba-like tap: warm, short."""
    return modal(n, (f, f * 3.93, f * 9.3), (tau, tau * 0.35, tau * 0.12), (1, 0.4, 0.2)) * _soft(n, 0.0008)


def _soft(n, a):
    return np.minimum(secs(n) / a, 1)


def brass(n, f, hold, a=0.035, bright=7.0, fall=0.12, shake=1.0):
    """One horn: lips slide up to the pitch, the tone opens as it gets louder."""
    t = secs(n)
    e = np.minimum(t / a, 1) ** 0.8 * np.where(t < hold, 1 - 0.25 * np.minimum(t / max(hold, 0.01), 1), 0.75 * np.exp(-np.maximum(t - hold, 0) / fall))
    e *= 1 + 0.35 * np.exp(-((t - a) / 0.03) ** 2)
    late = np.clip((t - 0.22) / 0.2, 0, 1)
    pitch = f * 2 ** ((-55 * np.exp(-t / 0.018) + shake * late * 14 * np.sin(2 * np.pi * 5.4 * clock(n) + rnd(0, 6))) / 1200)
    x = swarm(pitch, n, 3, 7)
    x = sweep(x, lp, f * (1.1 + bright * np.clip(e, 0, 1.3) ** 1.4), 0.9)
    x = eq(x, pk(620, 1.1, 3), pk(1500, 1.2, 4), pk(2600, 1.5, 3), hp(f * 0.6))
    return x * e


def choir(n, f, vowel="a", breath=0.12):
    """Many throats on one note."""
    form = {"a": ((0, 740, 7), (-4, 1150, 9), (-14, 2700, 10)), "o": ((0, 430, 6), (-7, 830, 8), (-22, 2500, 10)),
            "u": ((0, 340, 5), (-12, 720, 8), (-26, 2300, 10))}[vowel]
    t = clock(n)
    x = sum(saw(f * 2 ** ((rnd(-13, 13) + 11 * np.sin(2 * np.pi * rnd(4.6, 5.9) * t + rnd(0, 6))) / 1200), n, rnd())
            for _ in range(5))
    x = unit(x) + breath * unit(noise(n, -3))
    return eq(x, para(*((g, bp(fr, q)) for g, fr, q in form)))


def voice(f, n, path1, path2, rough=0.05, breath=0.06):
    """One throat with a moving mouth: path1, path2 - formant frequencies over time."""
    w = 1 + 0.004 * wobble(n, 14) + rough * 0.12 * wobble(n, 70)
    src = eq(saw(np.asarray(f) * w, n), lp(1100, 0.6)) + breath * noise(n, -2)
    return (sweep(src, bp, slide(n, *path1), 5) + 0.6 * sweep(src, bp, slide(n, *path2), 7)
            + 0.12 * eq(src, bp(2700, 5)) + 0.12 * src)
