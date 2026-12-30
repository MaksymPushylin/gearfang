"""Interface: enamel plates, nuts and tools, the way the screens look (docs/ART.md).
Tuned to C major / A minor, the key of music_menu.
"""
from kit import *


def run(n, names, start, step, tau, bright=1.0, swing=0.0, up=0.0):
    """Little bells one after another; up: each next one is louder by this many dB."""
    x = np.zeros(n)
    for i, k in enumerate(names):
        put(x, bell(T(tau * 5), note(k), tau, bright), start + step * i + swing * (i % 2), db(up * i))
    return x


def nut(f, tau=0.02):
    """A small steel nut dropped on a plate."""
    m = T(0.12)
    return mix(m, (0, 0, metal(m, f, tau, soft=0.3)), (0, -8, burst(m, 0.0012, 2500, 12000)), (0, -9, modal(m, f * 0.23, 0.006)))


def sparkle(n, start, length, count=16, lo=3200, hi=9000):
    at = np.sort(rnd(start, start + length, count))
    return grains(n, at, lambda i: modal(T(0.12), logrnd(lo, hi) * np.array((1, 1.503)), (0.03, 0.02), (1, 0.4)),
                  rnd(0.2, 1, count) * np.exp(-(at - start) / length * 1.5))


# ----------------------------------------------------------------- touches --
@sound("ui")
def click():
    """A fingernail on an enamel sign."""
    n = T(0.055)
    return mix(n, (0, 0, modal(n, (1720, 2610, 3890), (0.0075, 0.005, 0.0035), (1, 0.6, 0.45))), (0, -5, burst(n, 0.001, 1500, 10000)),
               (0, -5, modal(n, 510, 0.007)))


@sound("ui", -1)
def back():
    """The same plate, lower, let go."""
    n = T(0.085)
    tap = lambda f: modal(T(0.05), (f, f * 1.52, f * 2.3), (0.008, 0.005, 0.003), (1, 0.5, 0.3))
    return mix(n, (0, -3, tap(1290)), (0, -9, burst(T(0.02), 0.001, 1200, 7000)), (0.03, 0, tap(860)), (0.03, -8, modal(T(0.05), 330, 0.009)))


@sound("ui", -2)
def tab():
    """A light card flicked over."""
    n = T(0.06)
    flick = sweep(noise(n), bp, slide(n, (0, 2600), (0.012, 6200), (0.06, 5000)), 1.5) * swell(n, 0.007, 1, 0.006)
    return mix(n, (0, -2, flick), (0.007, 0, modal(T(0.05), (2350, 3580), (0.006, 0.004), (1, 0.5))))


@sound("ui", pace=0.90)
def error():
    """Two short refusals, the second lower."""
    n = T(0.25)
    def no(f):
        m = T(0.1)
        return eq(pulse(f, m, 0.35) + 0.7 * pulse(f * 1.06, m, 0.35), lp(2100, 0.8), pk(750, 1.2, 6), hp(180)) * gate(m, 0, 0.068, 0.002, 0.012)
    return room(mix(n, (0, -1, no(233)), (0.095, 0, no(196)), (0, -8, burst(T(0.03), 0.004, 300, 2000))), 0.1, -18)


@sound("ui", pace=0.90)
def chat():
    """A soft wooden 'tu-tuk'."""
    n = T(0.18)
    return room(mix(n, (0, -3, wood(T(0.1), note("E5"), 0.03)), (0.062, 0, wood(T(0.12), note("A5"), 0.038)),
                    (0.062, -12, bell(T(0.12), note("A6"), 0.03))), 0.12, -16)


# ------------------------------------------------------ money and presents --
@sound("ui", pace=0.76)
def buy():
    """A handful of nuts lands on the counter, the till answers."""
    n = T(0.42)
    x = np.zeros(n)
    for at, f, g in ((0, 3350, 0), (0.028, 4300, -3), (0.05, 3750, -2), (0.083, 4900, -5), (0.105, 4100, -4)):
        put(x, nut(f), at, db(g))
    ring = metal(T(0.3), note("C6"), 0.09, (1, 2.0, 3.0, 4.2), 0.7) + metal(T(0.3), note("G6"), 0.07, (1, 2.0, 3.0), 0.8)
    return room(mix(n, (0, -2, x), (0.12, 0, ring), (0.12, -8, clank(T(0.08), 1250, 0.012, 0.3))), 0.18, -15)


@sound("ui", pace=0.76)
def reward():
    """Something nice falls into the hands."""
    n = T(0.62)
    x = mix(n, (0, 0, run(n, ("C5", "E5", "G5", "C6", "E6"), 0, 0.052, 0.12, up=0.6)), (0.2, -14, sparkle(T(0.42), 0, 0.3, 14)),
            (0, -9, wood(T(0.15), note("C4"), 0.05)), (0.208, -7, choir(T(0.4), note("C5"), "a") * hit(T(0.4), 0.12, 0.03)))
    return room(x, 0.3, -13)


@sound("ui", pace=0.76)
def chest():
    """Two latches, the lid creaks, light comes out."""
    n = T(0.62)
    creak_ = squeak(T(0.2), ((0, 170), (0.12, 330), (0.2, 390)))
    glow = sum(choir(T(0.5), note(k), "a") for k in ("C4", "G4", "E5")) * swell(T(0.5), 0.16, 1.3, 0.11)
    x = mix(n, (0, -2, clank(T(0.1), 1150, 0.014, 0.5)), (0.055, -3, clank(T(0.1), 980, 0.014, 0.5)), (0.08, -8, creak_),
            (0.12, 0, glow), (0.25, -8, run(T(0.36), ("G5", "C6", "E6"), 0, 0.045, 0.09)), (0.25, -15, sparkle(T(0.36), 0, 0.25, 12)))
    return room(x, 0.3, -13)


def squeak(n, path, q=3.0):
    """A dry hinge: it sticks and jumps, dozens to hundreds of times a second."""
    f = slide(n, *path) * (1 + 0.07 * wobble(n, 14) + 0.05 * wobble(n, 60))
    p = phase(f, n)[0]
    x = np.zeros(n)
    x[np.nonzero(np.diff(np.floor(p)) > 0)[0]] = 1.0       # one jump per period
    x *= np.maximum(1 + 0.4 * wobble(n, 40), 0.1)
    return eq(conv(x, noise(T(0.004)) * hit(T(0.004), 0.0008, 0.0001)), para((0, bp(760, q)), (-1, bp(1480, q * 1.3)), (-4, bp(2650, q * 1.5)), (-9, bp(4300, q))), hp(280))


# ---------------------------------------------------------------- workshop --
def ratchet(n, count, first, last, f0, f1):
    """Clicks of a ratchet wrench, faster and higher with every tooth."""
    x, at = np.zeros(n), 0.0
    for i in range(count):
        u = i / max(count - 1, 1)
        m = T(0.05)
        f = f0 * (f1 / f0) ** u * 2 ** rnd(-0.03, 0.03)
        put(x, mix(m, (0, 0, metal(m, f, 0.009, soft=0.3)), (0, -4, burst(m, 0.0011, 1200, 9000)), (0, -7, modal(m, 420, 0.006)),
                   (0.007, -9, metal(m, f * 1.4, 0.005))), at, db(-3 + 3 * u))
        at += first * (last / first) ** u
    return x


@sound("ui", pace=0.78)
def upgrade():
    """Ratchet wrench, a tone climbing with it, the bolt is home."""
    n = T(0.85)
    f = slide(n, (0, note("A3")), (0.46, note("A4")), (0.85, note("A4")))
    tone = sweep(swarm(f, n, 3, 8) + 0.5 * swarm(f * 1.5, n, 3, 8), lp, slide(n, (0, 500), (0.46, 3600), (0.85, 1500)), 1.6)
    tone *= line(n, (0, 0), (0.05, 0.3), (0.45, 1), (0.5, 0.35), (0.62, 0))
    x = mix(n, (0, -1, ratchet(n, 11, 0.062, 0.027, 1500, 2700)), (0, -5, tone), (0.48, -3, clank(T(0.2), 760, 0.035, 0.7)),
            (0.485, 0, run(T(0.36), ("A5", "E6"), 0, 0.05, 0.11)))
    return room(x, 0.25, -14)


@sound("ui", pace=0.73)
def star_up():
    """A star is riveted on and catches the light."""
    n = T(0.78)
    x = mix(n, (0, -3, whoosh(n, 0.13, ((0, 900), (0.13, 6500), (0.78, 3000)), 1.6, 1.8, 0.05)), (0.13, -4, clank(T(0.2), 1050, 0.03, 0.5)),
            (0.135, 0, run(T(0.62), ("A5", "C6", "E6", "A6", "C7"), 0, 0.034, 0.14, 1.3)), (0.15, -11, sparkle(T(0.6), 0, 0.42, 22)),
            (0.13, -7, (choir(T(0.6), note("A4"), "a") + choir(T(0.6), note("E5"), "a")) * swell(T(0.6), 0.07, 1, 0.15)))
    return room(x, 0.4, -12)


@sound("ui", pace=0.90)
def equip():
    """A part slides in and clicks home."""
    n = T(0.27)
    rail = eq(noise(T(0.075)), bp(2300, 1.2)) * np.maximum(1 + 0.6 * wobble(T(0.075), 90), 0) * line(T(0.075), (0, 0), (0.06, 1), (0.075, 0.2))
    x = mix(n, (0, -9, rail), (0, -12, metal(T(0.05), 1900, 0.006)), (0.066, 0, clank(T(0.18), 690, 0.03, 0.8)), (0.112, -4, metal(T(0.12), 1880, 0.016)),
            (0.112, -8, burst(T(0.03), 0.0015, 1500, 9000)))
    return room(x, 0.16, -16)


@sound("ui", pace=0.76)
def dismantle():
    """A bolt spins out, the thing comes apart, a nut keeps rolling."""
    n = T(0.95)
    x = np.zeros(n)
    for at, f, tau, g in ((0.17, 540, 0.05, 0), (0.215, 1250, 0.05, -4), (0.25, 820, 0.06, -2), (0.315, 1900, 0.04, -6), (0.345, 640, 0.04, -4),
                          (0.42, 2350, 0.05, -8), (0.45, 1050, 0.05, -6), (0.53, 1580, 0.04, -9)):
        put(x, clank(T(0.25), f * 2 ** rnd(-0.04, 0.04), tau, 0.5), at, db(g))
    at, step = 0.5, 0.075
    while step > 0.009 and at < 0.9:
        put(x, nut(4200 * 2 ** rnd(-0.03, 0.03), 0.025), at, db(-9) * (step / 0.075) ** 0.4)
        at, step = at + step, step * 0.86
    return room(mix(n, (0, -7, ratchet(T(0.2), 6, 0.026, 0.022, 1900, 1500)), (0, 0, x)), 0.25, -14)


@sound("ui", 2, pace=0.77)
def container_drop():
    """A steel container comes off the crane: the slam, the hollow box rings, one bounce."""
    n = T(1.1)
    box = (1, 1.47, 2.09, 2.83, 3.71, 4.95, 6.4)
    def land(k, tau):
        return mix(T(0.95), (0, -3, thump(T(0.6), 175 * k, 60, 0.035, 0.1, 6)), (0, -4, drive(plate(T(0.95), 131 * k, tau * 0.8, 44, 0.05, 0.6), 2.2)),
                   (0, 0, drive(metal(T(0.95), 296 * k, tau * 1.2, box, 0.1, 0.5), 2)), (0, -4, crumple(T(0.4), 0.16, 340, 2900, 46)),
                   (0, -5, crack(T(0.03), 0.004, 700)), (0, -5, clank(T(0.5), 470 * k, 0.1, 0.3)))
    x = mix(n, (0, 0, land(1, 0.24)), (0.135, -7, land(1.12, 0.14)), (0.21, -14, land(1.2, 0.08)),
            (0.05, -13, debris(n, 0.02, 0.7, 26, 0.6)), (0.02, -15, eq(noise(n, -2), bp(900, 0.6)) * swell(n, 0.06, 1, 0.2)))
    return room(x, 0.5, -10, 0.68)


@sound("ui", 1, pace=0.77)
def container_open():
    """Bolt, bolt, the bar slides, heavy doors complain and swing."""
    n = T(1.3)
    bar = eq(noise(T(0.16)), para((0, bp(870, 7)), (-2, bp(1530, 9)), (-3, bp(2480, 9)))) * np.maximum(0.6 + 0.6 * wobble(T(0.16), 70), 0)
    door = squeak(T(0.62), ((0, 62), (0.15, 120), (0.3, 96), (0.45, 185), (0.62, 260)), 2.4) * line(T(0.62), (0, 0), (0.05, 1), (0.4, 0.8), (0.62, 0))
    second = squeak(T(0.45), ((0, 210), (0.2, 330), (0.45, 270)), 4) * swell(T(0.45), 0.2, 1, 0.09)
    x = mix(n, (0, -2, clank(T(0.4), 560, 0.05, 0.5)), (0.05, -9, metal(T(0.2), 1750, 0.02)), (0.17, -3, clank(T(0.4), 480, 0.055, 0.5)),
            (0.27, -7, bar * line(T(0.16), (0, 0), (0.03, 1), (0.16, 0.3))), (0.42, -4, clank(T(0.3), 640, 0.035, 0.4)),
            (0.46, 3, door), (0.62, -4, second), (1.03, -5, thump(T(0.27), 170, 74, 0.03, 0.06, 5)), (1.03, -3, drive(plate(T(0.27), 215, 0.07, 30, 0.1), 2)))
    return room(x, 0.45, -11, 0.68)


# ---------------------------------------------------------------- big news --
@sound("ui", pace=0.76)
def match_found():
    """Rivals are here: a riser, two calls of the horns, a blow."""
    n = T(0.85)
    call = np.zeros(n)
    for at, names, hold in ((0.1, ("A3", "E4", "A4"), 0.09), (0.26, ("A3", "E4", "A4", "C5", "E5"), 0.3)):
        for k in names:
            put(call, brass(T(hold + 0.28), note(k), hold, 0.012, 7, 0.08), at + rnd(0, 0.006))
    x = mix(n, (0, -8, whoosh(n, 0.1, ((0, 700), (0.1, 4200), (0.85, 2000)), 1.2, 1.5, 0.03)), (0, 0, call),
            (0.1, -6, thump(T(0.2), 180, 80, 0.02, 0.05, 4)), (0.26, -3, thump(T(0.45), 180, 62, 0.03, 0.11, 5)), (0.265, -9, bell(T(0.5), note("A6"), 0.14)))
    return room(x, 0.35, -12)


@sound("ui", pace=0.78)
def level_up():
    """Four quick steps up and a bright chord."""
    n = T(0.95)
    x = np.zeros(n)
    for i, k in enumerate(("G4", "C5", "E5")):
        put(x, brass(T(0.2), note(k), 0.055, 0.01, 7, 0.04), 0.075 * i, 0.8)
    for k in ("C4", "G4", "C5", "E5", "G5"):
        put(x, brass(T(0.7), note(k), 0.3, 0.014, 7, 0.11), 0.225 + rnd(0, 0.006))
    y = mix(n, (0, -2, x), (0, -4, run(n, ("G5", "C6", "E6", "G6"), 0, 0.075, 0.14)), (0.3, -9, run(T(0.6), ("C7", "E7"), 0, 0.06, 0.12)),
            (0.225, -5, thump(T(0.4), 180, 70, 0.03, 0.09, 4)), (0.225, -12, sparkle(T(0.7), 0, 0.4, 18)))
    return room(y, 0.4, -12)


# Four rarities, one idea: the same two notes, every time in richer company.
@sound("ui", pace=0.81)
def reveal_common():
    n = T(0.42)
    x = mix(n, (0, -4, clank(T(0.15), 830, 0.022, 0.6)), (0.012, 0, run(T(0.4), ("A5", "E6"), 0, 0.06, 0.09, 0.8)))
    return room(x, 0.2, -14)


@sound("ui", pace=0.76)
def reveal_rare():
    n = T(0.72)
    x = mix(n, (0, -8, whoosh(n, 0.09, ((0, 700), (0.1, 4200), (0.72, 1600)), 1.3, 2, 0.05)), (0.09, -6, thump(T(0.3), 210, 84, 0.025, 0.06, 5)),
            (0.09, -6, clank(T(0.2), 730, 0.035, 0.5)), (0.095, 0, run(T(0.6), ("A4", "E5", "A5", "E6"), 0, 0.03, 0.15, 1.1, up=0.4)),
            (0.09, -5, sum(choir(T(0.5), note(k), "a") for k in ("A3", "E4", "C5")) * swell(T(0.5), 0.06, 1, 0.14)),
            (0.24, -13, sparkle(T(0.45), 0, 0.3, 14)))
    return room(x, 0.4, -11)


@sound("ui", 1, pace=0.76)
def reveal_epic():
    n = T(1.1)
    x = mix(n, (0, -5, whoosh(n, 0.16, ((0, 500), (0.17, 5200), (1.1, 1500)), 1.3, 2, 0.06)), (0.17, -3, thump(T(0.5), 190, 66, 0.03, 0.11, 5)),
            (0.17, -5, clank(T(0.3), 640, 0.05, 0.5)),
            (0.175, 0, run(T(0.9), ("F4", "A4", "C5", "E5", "A5", "C6", "E6"), 0, 0.042, 0.19, 1.2, up=0.3)),
            (0.17, -3, sum(choir(T(0.9), note(k), "a") for k in ("F3", "C4", "A4", "E5")) * swell(T(0.9), 0.09, 1, 0.26)),
            (0.45, -11, sparkle(T(0.65), 0, 0.5, 26)))
    return room(x, 0.55, -10)


@sound("ui", 2, pace=0.79)
def reveal_legendary():
    """The light gathers, bursts, and the whole workshop sings in A major."""
    n = T(1.75)
    gather = mix(T(0.5), (0, 0, whoosh(T(0.5), 0.4, ((0, 240), (0.4, 6800), (0.5, 5000)), 1.1, 2.4, 0.02)),
                 (0, -3, sweep(swarm(slide(T(0.5), (0, 110), (0.4, 440), (0.5, 440)), T(0.5), 5, 14), lp, slide(T(0.5), (0, 300), (0.4, 5200), (0.5, 5200)), 2) * swell(T(0.5), 0.4, 2, 0.01)),
                 (0.05, -6, run(T(0.45), ("A4", "C#5", "E5", "A5", "C#6", "E6", "A6"), 0, 0.048, 0.06, up=1.2)))
    horns = np.zeros(n)
    for k, g in (("A2", -5), ("A3", -1), ("E4", 0), ("A4", 0), ("C#5", 0), ("E5", -1), ("A5", -3)):
        put(horns, brass(T(1.2), note(k), 0.55, 0.018, 7, 0.17), 0.42 + rnd(0, 0.008), db(g))
    voices = sum(choir(T(1.3), note(k), "a") for k in ("A3", "E4", "B4", "C#5", "A5")) * swell(T(1.3), 0.12, 1, 0.4)
    x = mix(n, (0, -3, gather), (0.42, -1, thump(T(0.8), 200, 58, 0.04, 0.16, 6)), (0, 0, horns), (0.42, -3, voices),
            (0.42, -8, eq(noise(T(1.2)), hp(3800), pk(7000, 1, 4)) * hit(T(1.2), 0.3, 0.002)),
            (0.5, -4, run(T(1.2), ("E6", "A6", "C#7", "E7", "C#7", "A6", "E7", "A7"), 0, 0.07, 0.22, 1.2, up=-0.4)), (0.6, -9, sparkle(T(1.1), 0, 0.9, 44)))
    return room(x, 0.8, -9)
