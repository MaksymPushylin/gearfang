"""Loops: engines, nitro, tyres, wind, missile, minigun, missile warning, crowd.
Everything here lives on a ring (dsp.py): the end flows into the start.
"""
from kit import *


# ----------------------------------------------------------------- engines --
# Playback speed 1.0 is the middle of the rev range, the game goes from 0.6 to 1.9.
# An engine is a row of pressure pulses, one per firing, no two quite equal. They run
# through the exhaust pipes, get rough in the silencer, and the intake, the valves and
# the gears are added on top. Nothing above 9 kHz: at 1.9 it would fold back as hiss.
def strokes(n, turns, order, width=0.0005, rough=0.07, shaky=0.012):
    """order: (moment 0..1 of the engine cycle, strength) of every cylinder;
    the cycle repeats `turns` times around the ring."""
    out, period, k = np.zeros(n), n / turns, T(0.03)
    for c in range(turns):
        for at, g in order:
            i = (c + at + gauss(s=shaky / len(order))) * period
            t = (np.arange(k) + math.ceil(i) - i) / SR / width
            put(out, t * np.exp(1 - t) - 0.052 * t * np.exp(1 - t / 5), math.ceil(i) / SR, g * (1 + gauss(s=rough)))
    return out


def gas(n, pulses, floor=0.25, tilt=-2.0):
    """Hiss that breathes with the pulses."""
    return noise(n, tilt) * (floor + unit(smooth(np.maximum(pulses, 0), 0.004)))


def ticks(n, turns, count, lo, hi, tau=0.0012, rough=0.3):
    """Valves, injectors: `count` clicks per engine cycle."""
    k = T(0.012)
    out = np.zeros(n)
    for i in range(turns * count):
        with straight():
            x = burst(k, tau, lo, hi)
        put(out, x, (i + rnd(-0.06, 0.06)) * n / SR / (turns * count), max(0.1, 1 + gauss(s=rough)))
    return out


def layers(*parts):
    """(dB, signal), each brought to the same RMS first: for steady sounds."""
    return sum(db(g) * x / x.std() for g, x in parts)


def motor(x):
    return flat(eq(x, lp(8200, 0.7, 2)), 0.14, 0.85)


@sound("race", loop=True)
def eng_small():
    """Four small cylinders, 4500 rpm: a busy buzz."""
    turns, n = 38, T(38 / 37.5)
    p = strokes(n, turns, ((0, 1), (0.25, 0.66), (0.5, 0.92), (0.75, 0.56)), 0.00026, 0.1, 0.02)
    pipe = eq(p + 0.06 * gas(n, p), comb(0.0041, -0.45, 3500), comb(0.0013, -0.35, 6000))
    out = drive(pipe, 3.4, 0.3)
    f = turns / (n / SR)
    whine = sum(sine(f * k, n, rnd()) * g for k, g in ((23, 1), (46, 0.6), (31, 0.35))) * (1 + 0.3 * sine(f, n))
    x = layers((0, eq(out, hp(150), pk(1400, 0.9, 7), pk(3100, 1.2, 8))),
               (-11, eq(gas(n, p, 0.3), bp(1250, 1), pk(2400, 1.5, 6))),
               (-18, ticks(n, turns, 8, 2600, 8000)), (-20, whine))
    return motor(x)


@sound("race", loop=True)
def eng_v8():
    """Cross-plane V8, 3600 rpm: the banks fire unevenly, hence the burble."""
    turns, n = 30, T(1.0)
    left = strokes(n, turns, ((0, 1), (3 / 8, 0.8), (5 / 8, 0.95), (6 / 8, 0.68)), 0.0007, 0.08)
    right = strokes(n, turns, ((1 / 8, 0.84), (2 / 8, 1), (4 / 8, 0.72), (7 / 8, 0.93)), 0.0007, 0.08)
    a = eq(left + 0.07 * gas(n, left), comb(0.0079, -0.66, 2300))
    b = eq(right + 0.07 * gas(n, right), comb(0.0064, -0.6, 2300))
    out = drive(a + 0.6 * np.roll(b, T(0.0013)), 3.4, 0.4)
    x = layers((0, eq(out, hp(55), pk(190, 1, 3), pk(540, 0.9, 8), pk(1500, 1, 5))),
               (-14, eq(gas(n, left + right, 0.35), bp(430, 1), pk(1000, 1.4, 6))),
               (-26, ticks(n, turns, 8, 1900, 6500)))
    return motor(x)


@sound("race", loop=True)
def eng_diesel():
    """Six-cylinder truck diesel, 2000 rpm: knock, rumble, turbo whistle."""
    turns, n = 17, T(1.02)
    order = tuple((k / 6, g) for k, g in enumerate((1, 0.88, 0.96, 0.82, 0.93, 0.86)))
    p = strokes(n, turns, order, 0.0009, 0.09, 0.02)
    out = drive(eq(p + 0.05 * gas(n, p), comb(0.0108, -0.6, 1300), pk(170, 1, 4)), 2.8, 0.35)
    knock = np.zeros(n)
    for c in range(turns):
        for at, g in order:
            with straight():
                m = T(0.02)
                k = eq(noise(m), para((0, bp(1450, 2.2)), (-2, bp(2900, 2.5)), (-9, bp(5200, 2)))) * hit(m, 0.0021, 0.0002)
            put(knock, k, (c + at + gauss(s=0.003)) / turns * n / SR, g * max(0.3, 1 + gauss(s=0.22)))
    f = 2310 * (1 + 0.004 * wobble(n, 6))
    turbo = sine(f, n) + 0.3 * sine(f * 1.5, n) + 0.25 * eq(noise(n), bp(2310, 9))
    x = layers((0, eq(out, hp(45), pk(420, 1, 5), pk(1000, 1, 6))), (-6, knock),
               (-15, eq(gas(n, p, 0.5), bp(640, 0.8))), (-25, turbo))
    return motor(x)


@sound("race", loop=True)
def eng_electric():
    """Electric motor: magnetic hum, a stack of whines from the poles and the gears."""
    n, f = T(1.0), 104.0
    t = 2 * np.pi * sine(f / 4, n) * 0.02
    amps = {1: 0.3, 2: 0.55, 3: 0.14, 4: 0.6, 6: 0.2, 8: 1.0, 9: 0.26, 10: 0.14, 12: 0.9, 16: 0.55,
            17: 0.26, 23: 0.18, 24: 0.55, 25: 0.22, 36: 0.24, 47: 0.08, 48: 0.18, 49: 0.08}
    p = phase(f, n)[0]
    tone = sum(a * np.sin(2 * np.pi * k * p + k * t + rnd(0, 6)) for k, a in amps.items())
    tone *= 1 + 0.22 * sine(f / 2, n) + 0.12 * sine(f / 4, n, 0.3)
    grit = drive(tone, 1.1, 0.12)
    air = noise(n, -2) * (1 + 0.35 * sine(f / 4, n))
    x = layers((0, grit), (-13, eq(air, bp(1500, 0.6))), (-20, eq(noise(n), bp(832, 14))))
    return motor(x)


# -------------------------------------------------------- nitro, tyres, air --
@sound("race", loop=True)
def nitro_loop():
    n = T(0.8)
    roar = eq(flame(n, 120, 3000), comb(0.0043, 0.45, 3500), pk(520, 1, 4))
    hiss = eq(noise(n), hp(2600), lp(11000)) * np.maximum(1 + 0.35 * wobble(n, 70), 0.1)
    f = 312 * (1 + 0.012 * wobble(n, 30))
    howl = eq(swarm(f, n, 3, 16) + 0.6 * swarm(f * 1.5, n, 3, 20), bp(900, 0.8))
    return flat(eq(layers((0, roar), (-7, hiss), (-12, howl)), hp(90), pk(1500, 0.9, 3)), 0.09, 0.8)


@sound("race", loop=True)
def skid_loop():
    n = T(0.8)
    x = tyre(n, 790, 0.03, noisy=0.55)
    grind = eq(noise(n, -2), bp(420, 0.9)) * np.maximum(1 + 0.6 * wobble(n, 34), 0)
    return flat(eq(layers((0, x), (-10, grind)), hp(260), lp(9000)), 0.09, 0.8)


@sound("calm", loop=True)
def wind_loop():
    n = T(1.02)
    t = 2 * np.pi * np.arange(n) / n
    body = sweep(noise(n, -3), bp, 430 * 2 ** (0.45 * np.sin(t) + 0.2 * np.sin(2 * t + 1)), 1.1)
    whistle = sweep(noise(n), bp, 1350 * 2 ** (0.3 * np.sin(t + 2)), 9)
    rush = eq(noise(n, -2), hp(1500), lp(7000))
    x = layers((0, body), (-15, whistle), (-13, rush)) * np.maximum(1 + 0.16 * wobble(n, 7), 0.2)
    return flat(x, 0.4, 0.7)


# ----------------------------------------------------------------- weapons --
@sound("race", loop=True)
def rocket_loop():
    """A missile closing in: burning, fluttering, with a nagging whistle."""
    n = T(0.64)
    beat = 0.55 + 0.45 * sine(21.9, n)
    jet = eq(flame(n, 300, 5200, 0.3), pk(1700, 0.8, 5)) * (0.45 + 0.55 * beat)
    f = 1190 * (1 + 0.035 * sine(10.95, n))
    whistle = (sine(f, n) + 0.45 * sine(2 * f, n) + 0.2 * sine(3 * f, n)) * (0.6 + 0.4 * beat)
    buzz = eq(drive(swarm(97, n, 3, 14), 3, 0.3), hp(200), pk(1100, 1, 5), lp(3800)) * beat
    return flat(layers((0, jet), (-6, whistle), (-6, buzz)), 0.1, 0.7)


@sound("race", loop=True)
def gun_loop():
    """Minigun: ten shots a second, spinning barrels, falling cartridges."""
    n = T(0.6)
    out = np.zeros(n)
    for i in range(6):
        with straight():
            m = T(0.16)
            k = 2 ** rnd(-0.06, 0.06)
            shot = mix(m, (0, 0, crack(m, 0.004, 700)), (0, -5, thump(m, 330 * k, 125, 0.01, 0.016, 3.5)),
                       (0, -1, drive(burst(m, 0.019, 380, 4600, tilt=-2), 3)),
                       (0.034, -15, metal(m, 1650 * k, 0.012)), (0.052, -17, metal(m, 1210 * k, 0.014)))
        put(out, shot, 0.004 + 0.1 * i + rnd(-0.0015, 0.0015), db(rnd(-1.5, 0)))
    spin = eq(pulse(380, n, 0.3) + 0.6 * saw(570, n), bp(1200, 0.8)) + 0.5 * eq(noise(n), bp(2400, 2))
    brass_ = np.zeros(n)
    for _ in range(10):
        with straight():
            c = metal(T(0.06), logrnd(3100, 5600), 0.014)
        put(brass_, c, rnd(0, 0.6), rnd(0.2, 1))
    x = unit(out) + db(-23) * unit(spin) + db(-19) * unit(brass_)
    return room(drive(x, 1.6), 0.18, -13)


@sound("race", -2, loop=True)
def alarm_loop():
    """Missile lock: a tight two-tone pip, no shrill frequencies."""
    n = T(0.5)
    out = np.zeros(n)
    for i, name in enumerate(("B5", "C6", "B5", "C6")):
        with straight():
            m = T(0.1)
            f = note(name)
            x = eq(pulse(f, m, 0.42) + 0.8 * sine(f, m) + 0.35 * sine(f / 2, m), lp(3400, 0.7, 2), hp(300))
            x *= gate(m, 0, 0.074, 0.004, 0.012)
        put(out, x, i * 0.125)
    return room(out, 0.12, -17)


@sound("calm", loop=True)
def crowd_loop():
    """A stadium far away: dozens of throats, no single voice stands out."""
    n = T(1.2)
    out = np.zeros(n)
    for form in (((0, 690, 5), (-5, 1120, 6), (-13, 2600, 6)), ((0, 480, 5), (-6, 900, 6), (-15, 2500, 6)),
                 ((0, 560, 5), (-7, 1500, 6), (-12, 2450, 6))):
        part = np.zeros(n)
        for _ in range(14):
            f = logrnd(140, 430) * (1 + 0.05 * wobble(n, 2.2) + 0.008 * wobble(n, 30))
            part += saw(f, n, rnd()) * np.clip(0.5 + 0.7 * wobble(n, 3.5), 0, None)
        out += eq(part, *[para(*((g, bp(h, q)) for g, h, q in form))])
    air = eq(noise(n, -2), curve((60, -30), (300, -5), (700, 0), (1600, -4), (4000, -14), (12000, -34)))
    x = layers((0, out), (0, air * np.maximum(1 + 0.2 * wobble(n, 5), 0)))
    return flat(room(eq(x, lp(4200), hp(180)), 0.9, -3, 0.6), 0.3, 0.8)
