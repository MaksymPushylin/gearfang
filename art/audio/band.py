"""The band and the mixing desk for music.py: drums, basses, strings, keys, leads,
pads, and a stereo desk whose tracks lie on a ring, so echoes of the last bar ring
into the first one.

Instruments return one mono (n) or stereo (2, n) note; each call is a new take with its
own random phases, so repeated notes never sound copied.
"""
from functools import wraps
from kit import *
import dsp


def instrument(fn):
    @wraps(fn)
    def take(*a, **k):
        with straight():
            return fn(*a, **k)
    return take


# ------------------------------------------------------------------- drums --
@instrument
def kick(f0=50, f1=170, drop=0.018, tau=0.1, tick=-9, push=2.4):
    n = T(tau * 4.5)
    body = drive(sine(f0 + (f1 - f0) * np.exp(-secs(n) / drop), n) * hit(n, tau, 0.001), push, 0.25) * hit(n, tau * 1.6)
    return unit(body) + db(tick) * unit(burst(n, 0.0035, 1100, 7000)) + db(tick - 3) * unit(burst(n, 0.012, 250, 1100))


@instrument
def snare(f=186, ring=0.055, tail=0.09, wires=0.0, top=9000, push=2.2):
    """Shell of the drum, wires under it, a crack on top; wires: their level, dB."""
    n = T(tail * 5 + 0.03)
    f *= 2 ** rnd(-0.012, 0.012)
    shell = modal(n, (f, f * 1.48, f * 1.86, f * 2.4), (ring, ring * 0.7, ring * 0.5, ring * 0.4), (1, 0.6, 0.45, 0.25))
    hiss = eq(noise(n), hp(850), pk(2300, 0.8, 4), lp(top)) * (hit(n, tail, 0.0006) + 0.9 * hit(n, tail * 0.2, 0.0003))
    return drive(unit(shell) + db(wires) * unit(hiss), push)


@instrument
def hat(tau=0.028, lo=6200, dark=11000):
    n = T(tau * 6 + 0.01)
    k = 2 ** rnd(-0.03, 0.03)
    ringing = sum(pulse(f * k, n, 0.5, rnd()) for f in (1231, 1826, 2218, 3136, 3240, 4800))
    return unit(eq(unit(ringing) + 0.8 * unit(noise(n)), hp(lo, 0.8, 2), lp(dark)) * hit(n, tau, 0.0007))


@instrument
def shaker(tau=0.028):
    n = T(0.11)
    return unit(eq(noise(n), bp(6200, 1.1)) * swell(n, rnd(0.01, 0.016), 1.3, tau))


@instrument
def crash(tau=0.55, lo=2800):
    n = T(tau * 5)
    two = [eq(sum(pulse(f, n, 0.5, rnd()) for f in (1317, 1893, 2467, 3621)) * 0.35 + noise(n), hp(lo), pk(6500, 0.8, 3)) for _ in "lr"]
    return np.stack([unit(x * (hit(n, tau, 0.002) + 0.8 * hit(n, 0.05))) for x in two])


@instrument
def tom(f, tau=0.12):
    n = T(tau * 5)
    x = sine(f * (1 + 0.55 * np.exp(-secs(n) / 0.03)), n) + 0.4 * sine(f * 1.51 * (1 + 0.4 * np.exp(-secs(n) / 0.02)), n)
    return drive(x * hit(n, tau, 0.001), 2.5, 0.2) * hit(n, tau * 1.5) + 0.25 * unit(burst(n, 0.006, 400, 4000))


@instrument
def tool(f, tau=0.05):
    """Garage percussion: a wrench on the bench."""
    return unit(metal(T(0.35), f, tau, soft=0.5))


# ------------------------------------------------------------------ basses --
def shape(n, sec, a=0.004, r=0.03):
    """Volume of a held note: quick start, slight sag, soft end."""
    t = secs(n)
    return np.minimum(t / a, 1) * (0.72 + 0.28 * np.exp(-t / 0.12)) * np.clip((sec + r - t) / r, 0, 1) ** 1.5


@instrument
def warm_bass(f, sec, vel=1.0, start=None):
    """Round finger bass; overtones up to 900 Hz keep it present on a phone."""
    n = T(sec + 0.04)
    p = f if start is None else f * (start / f) ** np.exp(-secs(n) / 0.022)
    x = sine(p, n) + 0.55 * tri(p, n) + 0.22 * saw(p, n)
    x = eq(drive(x * shape(n, sec, 0.006, 0.035), 1.4 + 1.3 * vel, 0.35), lp(620 + 500 * vel, 0.8, 2))
    return unit(x) * vel + 0.05 * vel * unit(burst(n, 0.006, 500, 2500))


@instrument
def sub(f, sec, vel=1.0):
    n = T(sec + 0.03)
    return sine(f, n) * shape(n, sec, 0.006, 0.03) * vel


@instrument
def growl(f, sec, vel=1.0, low=420, high=1700, top=0.4):
    """Rolling mid bass: mistuned saws through a mouth that opens and closes. Everything
    under 300 Hz is left to the sub and to the engine of the car."""
    n = T(sec + 0.03)
    x = drive(swarm(f, n, 4, 17) + 0.5 * pulse(f, n, 0.3), 3, 0.3)
    peak = max(sec * top, 0.02)
    x = sweep(x, lp, slide(n, (0, low), (peak, low * (high / low) ** (0.35 + 0.65 * vel)), (sec + 0.03, low)), 1.7)
    return unit(eq(x, hp(330, 0.8, 2))) * shape(n, sec, 0.004, 0.025) * vel


# ------------------------------------------------- strings, keys, bells, pads --
@instrument
def muted(f, sec=0.3, vel=1.0):
    """Palm-muted string."""
    n = T(sec)
    k = np.arange(1, max(2, min(24, int(8000 / f))) + 1)
    a = np.abs(np.sin(np.pi * k * rnd(0.17, 0.23))) / k * np.exp(-k * (1.15 - vel) * 0.2)
    x = modal(n, k * f * np.sqrt(1 + 0.00015 * k * k), 0.16 / (1 + 0.24 * k), a)
    return (unit(x) + 0.12 * unit(burst(n, 0.007, 220, 1300))) * vel


@instrument
def keys(f, sec, vel=0.7):
    """Electric piano, slightly different left and right."""
    n = T(sec + 0.3)
    t = secs(n)
    out = []
    for c in (-1.6, 1.6):
        p = 2 * np.pi * f * 2 ** (c / 1200) * t + rnd(0, 6)
        x = np.sin(p + (0.35 + 0.9 * vel) * np.exp(-t / 0.5) * np.sin(p)) + 0.16 * vel * np.sin(p * 14.02) * np.exp(-t / 0.045)
        out.append(x + 0.18 * np.sin(2 * p) * np.exp(-t / 0.7))
    return np.stack(out) * np.minimum(t / 0.004, 1) * np.exp(-t / 1.5) * np.clip((sec + 0.3 - t) / 0.3, 0, 1) ** 2 * vel


@instrument
def kalimba(f, sec, vel=0.8):
    """Lead of the menu: a plucked tongue with a soft sung tone behind it."""
    n = T(max(sec, 0.25) + 0.25)
    t = secs(n)
    tongue = modal(n, (f, f * 2.0, f * 5.43, f * 8.9), (0.34, 0.12, 0.05, 0.02), (1, 0.18, 0.2 * vel, 0.08 * vel))
    v = 1 + 0.0035 * np.sin(2 * np.pi * 5.1 * t) * np.clip(t * 5 - 0.8, 0, 1)
    sung = eq(tri(f * v, n) + 0.12 * pulse(f * v, n, 0.4), lp(2200)) * shape(n, sec, 0.025, 0.12)
    return (unit(tongue) * np.minimum(t / 0.001, 1) + 0.4 * unit(sung)) * vel


@instrument
def pad(f, sec, dark=900, a=0.25, r=0.35, cents=14):
    """Wide strings of mistuned saws."""
    n = T(sec + r)
    t = secs(n)
    e = np.clip(t / a, 0, 1) ** 1.3 * np.clip((sec + r - t) / r, 0, 1) ** 1.3
    return np.stack([eq(swarm(f, n, 4, cents), lp(dark, 0.7, 2), hp(f * 0.7)) * e for _ in "lr"])


@instrument
def stab(f, sec, vel=1.0, bright=9.0):
    """Short synth pluck: the filter snaps shut."""
    n = T(sec + 0.12)
    x = swarm(f, n, 3, 10)
    x = sweep(x, lp, f * (1 + bright * vel * np.exp(-secs(n) / (0.05 + 0.1 * sec))), 1.6)
    return unit(x) * np.exp(-secs(n) / (0.07 + sec * 0.5)) * np.clip((sec + 0.12 - secs(n)) / 0.12, 0, 1) * _on(n) * vel


def _on(n):
    return np.minimum(secs(n) / 0.0015, 1)


@instrument
def razor(f, sec, vel=1.0, start=None, shake=1.0):
    """Raw voice of the race lead: saws and a hollow square an octave lower. The dirt
    is added to the whole track, as an amplifier would do it."""
    n = T(sec + 0.05)
    t = secs(n)
    p = f if start is None else f * (start / f) ** np.exp(-t / 0.014)
    p = p * 2 ** (shake * 22 * np.sin(2 * np.pi * 5.8 * t) * np.clip((t - 0.13) / 0.15, 0, 1) / 1200)
    return (swarm(p, n, 3, 8) + 0.55 * pulse(p * 0.5, n, 0.35) + 0.4 * pulse(p, n, 0.25)) * shape(n, sec, 0.003, 0.03) * vel


# -------------------------------------------------------------------- desk --
class Desk:
    """Tracks of a loop. Time is given as (bar, step), 16 steps in a bar. A step is
    rounded to a number made of 2, 3, 5 and 7: the tempo moves by a hair, and filters over
    the whole track become many times faster."""

    def __init__(self, bpm, bars, swing=0.5, loose=0.003):
        easy = [a * b * c * d for a in (2 ** k for k in range(14)) for b in (1, 3, 9, 27, 81) for c in (1, 5, 25, 125, 625) for d in (1, 7)]
        self.step = min(easy, key=lambda s: abs(s - 15 / bpm * SR)) / SR
        self.bars, self.swing, self.loose = bars, swing, loose
        self.n = T(bars * 16 * self.step)
        self.tracks, self.hits, self.ears = {}, [], {}

    def when(self, bar, step):
        s = bar * 16 + step
        late = (self.swing - 0.5) * 2 if s == int(s) and int(s) % 2 else 0.0
        return (s + late) * self.step

    def play(self, track, x, bar, step, g=1.0, pan=0.0, tight=False):
        """pan: -1 left .. 1 right. Every note is a little early or late unless tight."""
        if track not in self.tracks:
            self.tracks[track] = np.zeros((2, self.n))
        at = self.when(bar, step) + (0 if tight else float(np.clip(gauss(s=self.loose), -2 * self.loose, 2 * self.loose)))
        at %= self.n / SR
        a = (pan + 1) * math.pi / 4
        side = np.array([[math.cos(a)], [math.sin(a)]]) * math.sqrt(2)
        put(self.tracks[track], np.atleast_2d(x) * side, at, g)

    def beat(self, make, track, bar, pattern, g=1.0, pan=0.0, swayed=0.08):
        """pattern: 16 characters, 1..9 - how hard, anything else - silence."""
        for i, c in enumerate(pattern.replace(" ", "")):
            if c.isdigit():
                v = int(c) / 9
                self.play(track, make(v), bar, i, g * v ** 1.3 * (1 + gauss(s=swayed)), pan)

    def kicks(self, make, bar, pattern, g=1.0):
        """Like beat(), and remembers the blows for duck()."""
        for i, c in enumerate(pattern.replace(" ", "")):
            if c.isdigit():
                v = int(c) / 9
                self.play("kick", make(v), bar, i, g * v ** 1.2, tight=True)
                self.hits.append((self.when(bar, i), v))

    def duck(self, depth=0.5, back=0.11):
        """Volume curve that dips under every kick: the mix breathes."""
        dip = np.zeros(self.n)
        k = T(back * 6)
        for at, v in self.hits:
            one = v * depth * np.exp(-secs(k) / back) * np.minimum(secs(k) / 0.004, 1)
            i = (T(at) + np.arange(k)) % self.n
            dip[i] = np.maximum(dip[i], one)
        return 1 - dip

    def mix(self, **levels):
        """Adds the tracks up; levels are loudness in dB as the ear weighs it."""
        out = np.zeros((2, self.n))
        for k, g in levels.items():
            if k not in self.ears:
                self.ears[k] = ear(self.tracks[k])
            out += self.tracks[k] * db(g - self.ears[k])
        return out


def ear(x):
    """Loudness of a track while it plays: lows count less, the 2-5 kHz range more."""
    y = eq(x.mean(0) + 0.5 * (x[0] - x[1]), hp(70), hs(1700, 4))[::2]
    return loud(y)


def echo(x, desk, steps=3, fb=0.45, taps=4, cut=3200):
    """Delay in time with the music that jumps from side to side."""
    out, y = np.zeros_like(x), x.mean(0, keepdims=True)
    y = eq(y, lp(cut), hp(250))
    for i in range(1, taps + 1):
        side = np.array([[1.0], [0.25]]) if i % 2 else np.array([[0.25], [1.0]])
        out += np.roll(y, T(desk.step * steps * i), -1) * side * fb ** i
    return out


def hall(x, rt=1.2, dark=0.62, seed=11):
    """Reverberation only (add it to the dry sound); left and right differ."""
    return conv(eq(x, hp(220)), dsp._ir(rt, dark, seed, True))


def widen(x, amount=1.3):
    m, s = x.mean(0), (x[0] - x[1]) / 2
    return np.stack([m + s * amount, m - s * amount])
