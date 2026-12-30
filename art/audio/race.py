"""One-shots of the race: weapons, abilities (scripts/data/abilities.gd), collisions,
race events. Musical ones are in E, the key of music_race.
"""
from kit import *


# ------------------------------------------------------ nitro and pickups --
@sound("race", pace=0.71)
def nitro_start():
    """A valve hisses, the gas catches, the jet opens up."""
    n = T(0.72)
    blast = sweep(noise(n, -2), lp, slide(n, (0, 1200), (0.05, 7500), (0.25, 3000), (0.72, 900)), 0.9)
    blast = drive(blast * swell(n, 0.045, 2, 0.13), 3)
    roar = flame(n, 130, 3600) * line(n, (0, 0), (0.05, 0.2), (0.1, 1), (0.4, 0.7), (0.72, 0))
    howl = sweep(swarm(slide(n, (0, 170), (0.1, 260), (0.72, 640)), n, 3, 18), bp, slide(n, (0, 500), (0.72, 1900)), 1.2)
    x = mix(n, (0, -9, burst(T(0.1), 0.02, 2600, 12000, 0.004)), (0.03, -2, thump(T(0.4), 210, 62, 0.03, 0.09, 4)),
            (0.012, -1, blast), (0, -3, roar), (0, -5, howl * line(n, (0, 0), (0.12, 1), (0.72, 0))))
    return room(x, 0.25, -14)


@sound("race", pace=0.72)
def boost_pad():
    """Magnetic kick: a bright zip upwards."""
    n = T(0.5)
    f = slide(n, (0, 165), (0.11, 660), (0.5, 740))
    tone = swarm(f, n, 5, 14) + 0.6 * swarm(f * 1.5, n, 3, 10)
    tone = sweep(tone, lp, slide(n, (0, 600), (0.1, 6500), (0.5, 1300)), 1.8) * swell(n, 0.05, 0.7, 0.11)
    x = mix(n, (0, -5, thump(T(0.2), 190, 80, 0.015, 0.045)), (0, 0, tone),
            (0, -5, whoosh(n, 0.08, ((0, 500), (0.12, 4800), (0.5, 2200)), 1.3, tau=0.1)),
            (0.075, -8, bell(T(0.4), note("E6"), 0.13)), (0.115, -10, bell(T(0.38), note("B6"), 0.12)))
    return room(x, 0.2, -14)


@sound("race", pace=0.85)
def pickup():
    n = T(0.26)
    x = mix(n, (0, -8, metal(T(0.05), 2300, 0.012)), (0, -3, wood(T(0.15), note("B5"), 0.05)),
            (0.055, 0, bell(T(0.2), note("E6"), 0.07)), (0.055, -9, bell(T(0.2), note("E7"), 0.05)))
    return room(x, 0.15, -15)


@sound("race", pace=0.71)
def repair():
    """Air wrench, then a warm 'done'."""
    n = T(0.62)
    x = np.zeros(n)
    for i in range(8):
        m = T(0.06)
        blow = mix(m, (0, 0, clank(m, 880 * 2 ** rnd(-0.05, 0.05), 0.014, 0.4)), (0, -9, burst(m, 0.02, 1500, 8000)))
        put(x, blow, 0.006 + i * 0.031, db(rnd(-3, 0)))
    motor = eq(saw(slide(n, (0, 210), (0.05, 520), (0.25, 430), (0.62, 120)), n), bp(1500, 1)) * gate(n, 0, 0.27, 0.01, 0.05)
    x = mix(n, (0, -2, x), (0, -13, motor), (0, -14, eq(noise(n), hp(3000)) * gate(n, 0, 0.26, 0.01, 0.06)),
            (0.27, -3, bell(T(0.35), note("G#5"), 0.12)), (0.335, -2, bell(T(0.28), note("B5"), 0.12)),
            (0.4, -1, bell(T(0.22), note("E6"), 0.13)))
    return room(x, 0.2, -13)


# --------------------------------------------------------------- weapons --
@sound("race", pace=0.71)
def rocket_launch():
    """Hollow kick of the tube, ignition, the rocket leaves and grows dull."""
    n = T(0.7)
    tube = modal(T(0.3), (148, 296, 452, 733, 1080), (0.05, 0.04, 0.032, 0.02, 0.012), (1, 0.8, 0.6, 0.4, 0.3))
    jet = flame(n, 330, 9000, 0.35) * swell(n, 0.05, 1.5, 0.19)
    jet = sweep(jet, lp, slide(n, (0, 9000), (0.12, 7000), (0.7, 750)), 0.8)
    tail = sweep(drive(swarm(slide(n, (0, 430), (0.7, 190)), n, 3, 25), 3), bp, slide(n, (0, 1900), (0.7, 700)), 1.3)
    x = mix(n, (0, -2, drive(tube, 2)), (0, -5, crack(T(0.03), 0.003)), (0.018, 0, jet),
            (0.018, -9, tail * swell(n, 0.05, 1.5, 0.17)), (0.018, -7, thump(T(0.25), 170, 70, 0.03, 0.06, 3)))
    return street(x, -14, 0.4)


def blast(n, deep, bright, metal_share):
    """Explosion: crack, fireball, push of air, pieces coming down."""
    ball = sweep(noise(n, -1.5), lp, slide(n, (0, 11000), (0.05, bright), (0.35, 800), (n / SR, 220)), 0.8)
    ball *= (hit(n, 0.13, 0.002) + 0.33 * hit(n, 0.4, 0.02)) * np.maximum(1 + 0.35 * wobble(n, 38), 0.1)
    grit = drive(eq(noise(n), bp(560, 0.7)) * hit(n, 0.1, 0.002) * np.maximum(1 + 0.5 * wobble(n, 90), 0), 5)
    rumble = eq(noise(n, -5), hp(45), lp(260)) * np.maximum(1 + 0.4 * wobble(n, 10), 0) * swell(n, 0.09, 1, 0.3)
    x = mix(n, (0, -1, crack(T(0.04), 0.005, 500)), (0, 0, drive(ball, 4.5, 0.2)), (0, -3, grit),
            (0, -3, thump(n, 180, deep, 0.05, 0.17, 5)), (0, -6, rumble),
            (0.1, -11, debris(n, 0.02, n / SR * 0.7, 34, metal_share)), (0.05, -16, crackle(n, 120) * hit(n, 0.35, 0.05)))
    return street(x, -11, 0.7)


@sound("boom", pace=0.74)
def explosion_1():
    return blast(T(1.15), 40, 3400, 0.35)


@sound("boom", pace=0.76)
def explosion_2():
    """The bigger one: two charges in a row, more metal in the air."""
    n = T(1.35)
    x = put(0.6 * blast(n, 52, 4200, 0.2), blast(n, 34, 2500, 0.75), 0.075)
    return x


@sound("race", pace=0.82)
def mine_drop():
    """A heavy puck hits the asphalt and settles."""
    n = T(0.34)
    x = mix(n, (0, 0, clank(T(0.2), 610, 0.045, 0.8)), (0, -8, burst(T(0.08), 0.012, 300, 2600)),
            (0.105, -7, clank(T(0.15), 690, 0.035, 0.5)), (0.165, -13, clank(T(0.12), 720, 0.03, 0.4)),
            (0.2, -18, clank(T(0.1), 740, 0.02, 0.4)))
    return room(x, 0.18, -15)


@sound("race", pace=0.85)
def mine_arm():
    """Latch, then two tiny electronic pips: armed."""
    n = T(0.3)
    def pip(name, sec):
        m = T(sec + 0.02)
        return eq(pulse(note(name), m, 0.25), lp(5200)) * gate(m, 0, sec, 0.0015, 0.01)
    x = mix(n, (0, -3, metal(T(0.05), 1900, 0.009)), (0.022, -7, metal(T(0.05), 2700, 0.008)),
            (0.065, -4, pip("F#6", 0.045)), (0.145, 0, pip("B6", 0.085)))
    return room(x, 0.12, -17)


@sound("race", pace=0.72)
def oil_drop():
    """Thick liquid: glug and a heavy slap."""
    n = T(0.5)
    x = mix(n, (0, -2, bubbles(n, (0, 0.05, 0.11, 0.19, 0.3), 240, 480, (0.022, 0.045))),
            (0.045, 0, splat(T(0.3), 0.065, 300, 2700)), (0.05, -9, thump(T(0.15), 210, 100, 0.02, 0.035)),
            (0.12, -6, bubbles(T(0.35), np.sort(rnd(0, 0.3, 9)), 520, 1300, (0.008, 0.02))))
    return room(x, 0.2, -16)


# ---------------------------------------------------------------- shield --
@sound("race", pace=0.71)
def shield_on():
    """A dome of energy closes: an opening fifth with a shimmer."""
    n = T(0.58)
    f = slide(n, (0, 82), (0.16, 164.8), (0.58, 164.8))
    core = swarm(f, n, 5, 11) + 0.8 * swarm(f * 1.5, n, 3, 9) + 0.5 * swarm(f * 3, n, 3, 9)
    core = sweep(core, lp, slide(n, (0, 260), (0.19, 4200), (0.58, 700)), 2.2) * swell(n, 0.16, 1.2, 0.16)
    glow = fm(slide(n, (0, 659), (0.16, 1318), (0.58, 1318)), 1.41, 1.2, n) * (0.6 + 0.4 * sine(19, n)) * swell(n, 0.19, 2, 0.13)
    x = mix(n, (0, 0, core), (0, -9, glow), (0.15, -11, bell(T(0.4), note("E7"), 0.12)),
            (0, -9, whoosh(n, 0.17, ((0, 300), (0.18, 3600), (0.58, 1500)), 1.2, tau=0.1)))
    return room(x, 0.3, -12)


@sound("race", pace=0.72)
def shield_hit():
    """The blow is swallowed: a dull knock, then the dome rings and sags."""
    n = T(0.42)
    bend = slide(n, (0, 1.35), (0.05, 1.0), (0.42, 0.93))
    dome = modal(n, np.array(CUP) * 470, (0.12, 0.1, 0.09, 0.07, 0.05, 0.04, 0.03), (1, 0.7, 0.8, 0.5, 0.4, 0.3, 0.2), bend)
    dome *= 1 + 0.4 * sine(43, n)
    x = mix(n, (0, -3, thump(T(0.2), 240, 88, 0.02, 0.05, 4)), (0, 0, dome), (0, -10, crack(T(0.03), 0.003)),
            (0.01, -13, crackle(n, 420, 2500, 11000, 0.001) * hit(n, 0.08)))
    return room(x, 0.25, -14)


@sound("race", pace=0.71)
def shield_off():
    """The dome lets go: pitch and light drain away."""
    n = T(0.46)
    f = slide(n, (0, 330), (0.46, 98))
    core = swarm(f, n, 5, 16) + 0.7 * swarm(f * 1.5, n, 3, 12)
    core = sweep(core, lp, slide(n, (0, 3800), (0.46, 240)), 2) * line(n, (0, 0), (0.008, 1), (0.2, 0.55), (0.46, 0))
    fizz = crackle(n, 260, 1800, 9000, 0.0016) * line(n, (0, 1), (0.46, 0))
    return room(mix(n, (0, 0, core), (0, -9, fizz), (0, -10, burst(T(0.1), 0.015, 400, 3000))), 0.25, -13)


# ------------------------------------------------------------ electricity --
@sound("race", pace=0.71)
def emp():
    """Everything electric nearby dies: a falling howl, sparks, a stuttering tail."""
    n = T(0.85)
    f = slide(n, (0, 2600), (0.05, 700), (0.2, 150), (0.85, 48))
    fall = drive(saw(f, n) * (0.7 + 0.3 * sine(f * 1.5, n)), 2.5)
    fall = sweep(fall, lp, slide(n, (0, 9000), (0.2, 2400), (0.85, 420)), 1.5) * (hit(n, 0.16, 0.002) + 0.25 * hit(n, 0.4, 0.02))
    dying = eq(pulse(slide(n, (0, 104), (0.85, 40)), n, 0.3), lp(2300), hp(150)) * (wobble(n, 26) > 0.1)
    x = mix(n, (0, 0, fall), (0, -3, thump(n, 160, 42, 0.05, 0.16, 5)), (0, -5, crack(T(0.03), 0.004, 1500)),
            (0.01, -6, arc(T(0.4), 130, 6, 0.45) * hit(T(0.4), 0.13, 0.002)),
            (0.12, -12, smooth(dying, 0.004) * line(n, (0, 0.6), (0.2, 1), (0.7, 0))))
    return room(x, 0.35, -13)


@sound("race", pace=0.72)
def zap():
    """Lightning at three targets, one after another."""
    n = T(0.5)
    x = np.zeros(n)
    for i, at in enumerate((0, 0.085, 0.18)):
        m = T(0.24)
        bolt = mix(m, (0, 0, crack(T(0.03), 0.004, 1800)), (0, 0, arc(m, 118 + 14 * i, 7, 0.75) * hit(m, 0.06, 0.0008)),
                   (0, -13, thump(T(0.1), 300, 130, 0.01, 0.018, 4)))
        put(x, bolt, at, db(-1.5 * i))
    return street(x, -13, 0.4)


@sound("race", pace=0.82)
def sting():
    """A needle: thin whip, bright prick, venom fizzing."""
    n = T(0.36)
    whip = sweep(noise(n), bp, slide(n, (0, 2500), (0.035, 8500), (0.1, 4000), (0.36, 3000)), 3) * swell(n, 0.032, 2, 0.02)
    prick = fm(slide(n, (0, 3900), (0.03, 900), (0.36, 560)), 1.37, 2.2, n) * hit(n, 0.022, 0.001)
    x = mix(n, (0, 0, whip), (0.028, -4, drive(prick, 2)), (0.028, -5, metal(T(0.25), 3050, 0.05)),
            (0.05, -8, bubbles(T(0.3), np.sort(rnd(0, 0.24, 22) ** 1.2), 900, 2600, (0.004, 0.01))),
            (0.03, -11, eq(noise(n), hp(4500)) * hit(n, 0.09, 0.01)))
    return room(x, 0.18, -15)


# ------------------------------------------------------------- collisions --
def bump(n, f, body, dirt):
    """Car against car: a dull body, bending panels, something loose inside."""
    x = mix(n, (0, -5, thump(n, f * 2.2, f * 0.85, 0.014, 0.026, 4)), (0, -1, drive(plate(n, body, 0.034, 26, 0.1), 2.5)),
            (0, 0, drive(crumple(n, 0.08, 420, 2900, 38), 1.6)), (0, -5, crack(T(0.02), 0.002, 700)),
            (0.03, dirt, debris(n, 0.01, 0.16, 9, 0.8)))
    return room(x, 0.16, -15)


@sound("race", pace=0.90)
def bump_1():
    return bump(T(0.26), 128, 235, -15)


@sound("race", pace=0.90)
def bump_2():
    return bump(T(0.32), 104, 196, -9)


@sound("race", pace=0.71)
def scrape():
    """Door along door: steel shrieks in jerks."""
    n = T(0.45)
    jerk = np.clip(0.5 + 0.55 * wobble(n, 60), 0, None) * (0.65 + 0.35 * tri(slide(n, (0, 58), (0.45, 41)), n))
    x = noise(n) * jerk
    ring = eq(x, para((0, bp(1130, 14)), (-1, bp(1790, 18)), (-2, bp(2540, 20)), (-4, bp(3620, 22)), (-6, bp(5100, 22))))
    ring = warp(ring, 1 + 0.05 * wobble(n, 7))
    y = mix(n, (0, 0, ring), (0, -5, eq(x, bp(2600, 0.6))), (0, -8, eq(x, bp(330, 1))))
    return room(y * line(n, (0, 0), (0.012, 1), (0.25, 0.8), (0.45, 0)), 0.18, -15)


@sound("boom", pace=0.78)
def wreck():
    """The car is finished: blow, folding steel, glass, a wheel cap rolling away."""
    n = T(1.5)
    cap = np.zeros(n)
    at, step = 0.55, 0.13
    while at < 1.3:                                        # wobbles faster and faster, then lies flat
        put(cap, metal(T(0.2), 830 * 2 ** rnd(-0.02, 0.02), 0.07, CUP), at, step / 0.13 * rnd(0.7, 1))
        at, step = at + step, step * 0.83
        if step < 0.018:
            break
    blow = mix(n, (0, 0, thump(n, 170, 44, 0.035, 0.13, 6)), (0, -1, crack(T(0.03), 0.005, 400)),
               (0, -3, plate(n, 120, 0.12, 30)), (0, -3, drive(burst(n, 0.06, 250, 3500, tilt=-2), 5)))
    x = mix(n, (0, 0, blow), (0.012, 0, crumple(n, 0.42, 280, 3600, 130)), (0.11, -5, drive(crumple(n, 0.3, 160, 1500, 50), 2)),
            (0.03, -6, glass(n, 0.7, 80)), (0.16, -8, debris(n, 0.02, 0.95, 30, 0.7)), (0, -12, cap))
    return street(x, -12, 0.6)


@sound("race", pace=0.72)
def respawn():
    """Back on the road: light runs together backwards, the car drops in and settles."""
    n = T(0.6)
    glass_ = mix(T(0.27), (0, 0, bell(T(0.27), note("E5"), 0.1)), (0.06, -2, bell(T(0.21), note("B5"), 0.08)), (0.12, -4, bell(T(0.15), note("E6"), 0.06)))[::-1]
    drop = mix(T(0.3), (0, 0, thump(T(0.25), 190, 84, 0.018, 0.045, 4)), (0, -4, drive(plate(T(0.25), 230, 0.04, 22, 0.15), 2)),
               (0.075, -11, plate(T(0.2), 310, 0.03, 16)), (0.01, -9, tyre(T(0.06), 1250, noisy=0.6) * line(T(0.06), (0, 0), (0.01, 1), (0.06, 0))))
    x = mix(n, (0, -2, glass_), (0, -6, whoosh(n, 0.26, ((0, 700), (0.26, 4600), (0.6, 1500)), 1.4, 2.2, 0.035)), (0.27, 0, drop),
            (0.275, -7, bell(T(0.32), note("B5"), 0.09)))
    return room(x, 0.25, -13)


@sound("race", pace=0.71)
def spinout():
    """All four tyres lose the road, the squeal swings as the car turns."""
    n = T(0.8)
    turn = sine(slide(n, (0, 5.2), (0.8, 2.6)), n, 0.1)
    f = slide(n, (0, 1120), (0.15, 980), (0.8, 560)) * (1 + 0.07 * turn)
    x = tyre(n, f, 0.03, noisy=0.6) * (0.68 + 0.32 * turn) * line(n, (0, 0), (0.02, 1), (0.5, 0.8), (0.8, 0))
    grind = eq(noise(n, -2), bp(380, 0.8)) * np.maximum(1 + 0.6 * wobble(n, 30), 0) * line(n, (0, 0), (0.1, 1), (0.8, 0))
    return street(mix(n, (0, 0, x), (0, -9, grind)), -15, 0.4)


@sound("race", pace=0.72)
def hop():
    """Springs let go, air rushes under the car."""
    n = T(0.42)
    f = slide(n, (0, 165), (0.1, 440), (0.42, 590))
    leap = eq(tri(f, n) + 0.4 * saw(f, n), lp(2600)) * hit(n, 0.06, 0.004)
    x = mix(n, (0, 0, spring(n, 205, 0.09)), (0, -5, drive(leap, 2, 0.3)), (0, -7, clank(T(0.1), 900, 0.02, 0.5)),
            (0.01, -6, whoosh(n, 0.09, ((0, 500), (0.15, 2600), (0.42, 3600)), 1.2, tau=0.08)))
    return room(x, 0.16, -16)


@sound("race", pace=0.90)
def land():
    """Suspension to the stops, the tyres chirp."""
    n = T(0.36)
    chirp = tyre(T(0.1), slide(T(0.1), (0, 1500), (0.1, 1050)), 0.03) * line(T(0.1), (0, 0), (0.008, 1), (0.1, 0))
    x = mix(n, (0, -2, thump(n, 200, 80, 0.018, 0.042, 5)), (0, -2, drive(plate(n, 215, 0.04, 26, 0.1), 2)), (0.012, -1, chirp),
            (0, -4, burst(T(0.1), 0.018, 240, 2200)), (0.05, -10, debris(n, 0.0, 0.2, 10, 0.9)))
    return room(x, 0.18, -15)


# -------------------------------------------------------------- abilities --
@sound("race", pace=0.82)
def spikes():
    """A volley of steel needles leaves the body all at once."""
    n = T(0.5)
    x = np.zeros(n)
    for i, at in enumerate(np.linspace(0, 0.115, 11) + rnd(0, 0.008, 11)):
        m = T(0.3)
        shing = sweep(noise(m), bp, slide(m, (0, 1700), (0.05, 5600), (0.3, 4200)), 4) * swell(m, 0.022, 1.5, 0.016)
        put(x, mix(m, (0, 0, shing), (0.016, -4, metal(T(0.28), logrnd(1500, 3300), 0.05, soft=0.7))), at, db(rnd(-5, 0)))
    return room(mix(n, (0, -7, clank(T(0.1), 640, 0.02, 0.5)), (0, -6, burst(T(0.12), 0.025, 700, 6000)), (0.008, 0, x)), 0.2, -14)


@sound("race", pace=0.68)
def smoke():
    """Soft 'foof' and a cloud pouring out."""
    n = T(0.72)
    puff = eq(noise(n, -3), lp(520), hp(90)) * hit(n, 0.06, 0.006)
    pour = sweep(noise(n, -1), bp, slide(n, (0, 900), (0.06, 3100), (0.72, 1150)), 0.8)
    pour *= swell(n, 0.06, 1.2, 0.22) * np.maximum(1 + 0.3 * wobble(n, 18), 0.1)
    return room(mix(n, (0, -1, puff), (0.01, 0, pour), (0, -9, thump(T(0.2), 140, 70, 0.02, 0.05))), 0.3, -13)


@sound("race", pace=0.71)
def charge():
    """The ram locks into place, the beast leans on it."""
    n = T(0.75)
    f = slide(n, (0, 58), (0.12, 62), (0.6, 124), (0.75, 128))
    growl = drive(swarm(f, n, 3, 14) * (1 + 0.5 * sine(f * 0.5, n)) + 0.2 * noise(n, -3), 5, 0.4)
    growl = eq(sweep(growl, lp, slide(n, (0, 500), (0.5, 3300), (0.75, 1500)), 1.6), pk(420, 1.2, 5), pk(980, 1.5, 6))
    x = mix(n, (0, 0, clank(T(0.4), 430, 0.09, 1.0)), (0.085, -4, clank(T(0.3), 560, 0.06, 0.8)),
            (0.03, -1, growl * line(n, (0, 0), (0.1, 0.7), (0.42, 1), (0.72, 0))),
            (0.1, -9, whoosh(n, 0.38, ((0, 350), (0.4, 1900), (0.75, 900)), 1, tau=0.09)))
    return room(x, 0.22, -14)


@sound("race", pace=0.70)
def flock():
    """Three birds of prey made of metal: a flap of wings, a croak, off they go."""
    n = T(0.72)
    x = np.zeros(n)
    for i, at in enumerate((0, 0.13, 0.25)):
        m = T(0.42)
        wings = eq(noise(m, -2), bp(760 + 130 * i, 0.9)) * np.clip(sine(19 + 2 * i, m, 0.02), 0, 1) ** 0.7 * hit(m, 0.14, 0.004)
        k = 1 + 0.13 * i
        f = slide(m, (0, 760 * k), (0.03, 980 * k), (0.15, 700 * k)) * (1 + 0.05 * wobble(m, 90))
        caw = drive(saw(f, m) * (1 + 0.8 * sine(74, m)), 2)
        caw = eq(caw, para((0, bp(1450 * k, 4)), (-2, bp(2500 * k, 5)), (-9, bp(3900, 4)))) * gate(m, 0.012, 0.15, 0.012, 0.05)
        put(x, mix(m, (0, -3, wings), (0, 0, caw), (0.02, -10, metal(T(0.2), 1900 * k, 0.03))), at, db(-1.2 * i))
    away = whoosh(n, 0.3, ((0, 700), (0.3, 2800), (0.72, 1200)), 1.2, tau=0.12)
    return street(mix(n, (0, 0, x), (0, -9, away)), -14, 0.4)


@sound("race", pace=0.71)
def storm():
    """Sand rises and swirls round the car."""
    n = T(1.05)
    swirl = 0.62 + 0.38 * sine(slide(n, (0, 2.4), (1.05, 4.2)), n, -0.2)
    wind = sweep(noise(n, -2), bp, slide(n, (0, 260), (0.3, 950), (0.5, 520), (0.75, 1150), (1.05, 420)), 1.6)
    sand = eq(noise(n), hp(3800), lp(11000)) * np.clip(0.6 + 0.6 * wobble(n, 120), 0, None)
    moan = sweep(noise(n), bp, slide(n, (0, 300), (0.35, 620), (0.6, 430), (0.85, 700), (1.05, 380)), 11)
    e = line(n, (0, 0), (0.17, 1), (0.65, 0.85), (1.05, 0))
    return street(mix(n, (0, 0, wind * swirl), (0, -5, sand * swirl ** 2), (0, -5, moan)) * e, -12, 0.5)


@sound("race", pace=0.71)
def reflect():
    """Armour takes it and sends it back: a deep knock and a whining ricochet."""
    n = T(0.55)
    f = slide(n, (0, 3300), (0.06, 2900), (0.55, 1150))
    whine = (sine(f, n) + 0.5 * sine(f * 1.52, n)) * (0.6 + 0.4 * sine(slide(n, (0, 70), (0.55, 34)), n)) * hit(n, 0.13, 0.003)
    x = mix(n, (0, 0, clank(T(0.35), 370, 0.08, 1.0)), (0.012, -3, whine), (0, -6, crack(T(0.03), 0.002, 2000)),
            (0.012, -11, sweep(noise(n), bp, f, 6) * hit(n, 0.1, 0.003)))
    return street(x, -14, 0.4)


@sound("race", pace=0.69)
def glide():
    """Wings open, the road falls away."""
    n = T(0.78)
    lift = slide(n, (0, 0.75), (0.28, 1.0), (0.78, 1.0))
    e = swell(n, 0.24, 1.4, 0.2)
    pad = choir(n, note("E4") * lift, "u", 0.2) + 0.8 * choir(n, note("B4") * lift, "u", 0.2)
    hum = sum(sine(note(k) * lift, n) for k in ("E5", "B5", "F#6"))
    x = mix(n, (0, -3, pad * e), (0, -4, hum * e * (0.8 + 0.2 * sine(7, n))),
            (0, 0, whoosh(n, 0.2, ((0, 350), (0.25, 1700), (0.78, 2600)), 1, tau=0.16)),
            (0, -11, eq(noise(n), bp(700, 1)) * hit(n, 0.03, 0.004)))
    return room(x, 0.4, -10)


@sound("race", pace=0.71)
def web():
    """Sticky thread: thwip, stretch, splat."""
    n = T(0.46)
    zip_ = sweep(noise(n), bp, slide(n, (0, 1100), (0.07, 5600), (0.46, 5000)), 3) * swell(n, 0.065, 1.6, 0.012)
    f = slide(n, (0, 205), (0.12, 415), (0.2, 330), (0.46, 300)) * (1 + 0.03 * sine(23, n))
    band = sweep(pulse(f, n, 0.18), lp, slide(n, (0, 4200), (0.46, 500)), 3) * hit(n, 0.09, 0.002)
    x = mix(n, (0, -1, zip_), (0.055, 0, band), (0.075, -4, splat(T(0.2), 0.03, 500, 4500)))
    return room(x, 0.18, -15)


@sound("race", pace=0.69)
def ghost():
    """The car dissolves: a breath drawn in backwards, two notes that do not agree."""
    n = T(0.8)
    fade = slide(n, (0, 1.0), (0.5, 0.94), (0.8, 0.84))
    e = line(n, (0, 0), (0.42, 1), (0.52, 0.7), (0.8, 0)) ** 1.6
    pad = choir(n, note("B4") * fade, "o", 0.3) + choir(n, note("C5") * fade, "o", 0.3)
    breath = sweep(noise(n, -1), bp, slide(n, (0, 2600), (0.45, 900), (0.8, 2200)), 3)
    glassy = (sine(note("B5") * fade, n) + sine(note("C6") * fade, n)) * (0.7 + 0.3 * sine(9, n))
    return room(eq(mix(n, (0, 0, pad * e), (0, -3, breath * e), (0, -9, glassy * e)), hp(260)), 0.5, -7)


@sound("race", pace=0.69)
def fire():
    """Petrol on the road catches."""
    n = T(0.78)
    e = swell(n, 0.09, 1.6, 0.24)
    woof = sweep(noise(n, -3), lp, slide(n, (0, 240), (0.09, 1500), (0.78, 420)), 0.9) * swell(n, 0.09, 2, 0.11)
    pops = drive(crackle(n, 85, 700, 5200, 0.0045) * line(n, (0, 0), (0.07, 0.6), (0.2, 1), (0.78, 0.25)), 2.5)
    x = mix(n, (0, 0, drive(woof, 3, 0.2)), (0, -6, flame(n, 170, 1300, 0.8) * e), (0, -1, pops),
            (0.03, -7, thump(T(0.3), 120, 58, 0.04, 0.08, 3)))
    return room(x, 0.25, -14)


@sound("race", pace=0.72)
def rebirth():
    """Out of the ashes: fire rises up a major chord and bursts open."""
    n = T(1.45)
    x = np.zeros(n)
    for i, k in enumerate(("E4", "G#4", "B4", "E5", "G#5", "B5")):
        put(x, mix(T(0.4), (0, 0, bell(T(0.4), note(k), 0.16)), (0, -2, brass(T(0.3), note(k), 0.09, 0.012, 5))), 0.06 + 0.085 * i, db(-7 + i))
    top = np.zeros(n)
    for k, g in (("E3", -4), ("B3", -3), ("E4", 0), ("G#4", 0), ("B4", 0), ("E5", -1)):
        put(top, brass(T(0.85), note(k), 0.36, 0.02, 6, 0.16), 0.58, db(g))
    voices = sum(choir(T(0.85), note(k), "a") for k in ("E4", "B4", "G#5")) * line(T(0.85), (0, 0), (0.06, 1), (0.4, 0.8), (0.85, 0))
    up = whoosh(n, 0.58, ((0, 260), (0.58, 5200), (1.45, 1200)), 1.0, 2.2, 0.16)
    x = mix(n, (0, -5, x), (0, -1, top), (0.58, -7, voices), (0, -5, up), (0.57, -5, thump(T(0.5), 170, 52, 0.04, 0.12, 4)),
            (0.05, -9, flame(n, 200, 3000) * swell(n, 0.56, 1.5, 0.15)), (0.6, -9, bell(T(0.8), note("E7"), 0.22)),
            (0.66, -11, bell(T(0.75), note("B6"), 0.22)))
    return room(x, 0.5, -11)


@sound("boom", pace=0.72)
def stomp():
    """Tons of mammoth come down: the ground jumps."""
    n = T(1.0)
    x = mix(n, (0, 0, thump(n, 165, 46, 0.045, 0.19, 7)), (0, -1, drive(burst(n, 0.055, 170, 1700, tilt=-3), 4)),
            (0, -2, drive(plate(n, 118, 0.1, 30, 0.15), 2)), (0, -8, crack(T(0.03), 0.004, 500)),
            (0.03, -8, eq(noise(n, -4), hp(60), lp(420)) * np.maximum(1 + 0.6 * wobble(n, 14), 0) * swell(n, 0.06, 1, 0.24)),
            (0.05, -12, debris(n, 0.02, 0.6, 30, 0.05)))
    return street(x, -12, 0.5)


@sound("race", pace=0.69)
def ice():
    """Frost runs along the road: crystals grow faster and faster, then snap."""
    n = T(0.9)
    at = 0.44 * np.sort(rnd(0, 1, 46)) ** 0.62
    def crystal(i):
        m = T(0.16)
        f = 1450 * 2 ** (1.5 * at[i] / 0.44 + rnd(-0.35, 0.35))
        return modal(m, (f, f * 2.31, f * 1.51), (0.03, 0.012, 0.02), (1, 0.5, 0.5)) + 0.25 * burst(m, 0.0012, 2500, 12000)
    grow = grains(n, at, crystal, rnd(0.3, 1, 46) * (0.4 + at))
    creak = crackle(n, 420, 900, 5200, 0.003, line(n, (0, 0.2), (0.44, 1), (0.47, 0), (0.9, 0)))
    snap = mix(T(0.45), (0, 0, crack(T(0.03), 0.004, 900)), (0, -3, glass(T(0.45), 0.22, 40)),
               (0, -4, modal(T(0.45), (1244, 1865, 2960, 4190), (0.11, 0.09, 0.07, 0.05), (1, 0.8, 0.7, 0.5))),
               (0, -5, thump(T(0.2), 260, 110, 0.015, 0.035, 3)))
    cold = eq(noise(n), hp(2400), lp(9000)) * swell(n, 0.4, 1.8, 0.14)
    return room(mix(n, (0, -2, grow), (0, -6, creak), (0.45, 0, snap), (0, -11, cold)), 0.4, -10)


@sound("race", pace=0.71)
def hook():
    """A chain runs out link by link, the hook bites."""
    n = T(0.72)
    links = np.zeros(n)
    at, i = 0.0, 0
    while at < 0.33:
        m = T(0.12)
        link = metal(m, 1350 * 2 ** rnd(-0.25, 0.45), 0.022) + 0.7 * metal(m, 2900 * 2 ** rnd(-0.2, 0.3), 0.012) + burst(m, 0.002, 1500, 8000)
        put(links, link, at, rnd(0.55, 1))
        at, i = at + max(0.02, 0.043 - 0.002 * i) * rnd(0.75, 1.25), i + 1
    f = slide(n, (0, 150), (0.36, 160), (0.72, 235))
    creak = eq(saw(f * (1 + 0.04 * wobble(n, 30)), n), bp(900, 2), hp(300)) * line(n, (0, 0), (0.37, 0), (0.42, 1), (0.7, 0))
    x = mix(n, (0, -3, links), (0.35, 0, clank(T(0.37), 505, 0.1, 0.9)), (0.35, -6, crack(T(0.02), 0.002, 900)),
            (0.372, -8, clank(T(0.3), 730, 0.06, 0.4)), (0, -14, creak))
    return room(x, 0.22, -14)


@sound("race", pace=0.73)
def ink():
    """Squirt, and three blots on the road."""
    n = T(0.58)
    jet = sweep(noise(n, -1), bp, slide(n, (0, 420), (0.05, 1500), (0.14, 900), (0.3, 1700), (0.58, 500)), 2.4)
    jet *= (np.clip(0.4 + 0.6 * wobble(n, 95), 0, None)) * line(n, (0, 0), (0.015, 1), (0.28, 0.7), (0.4, 0))
    x = mix(n, (0, -2, jet))
    for i, at in enumerate((0.09, 0.21, 0.34)):
        put(x, mix(T(0.22), (0, 0, bubble(T(0.2), 330 - 45 * i, 1.5, 0.028)), (0.012, -3, splat(T(0.18), 0.028, 350, 2600)),
                   (0.03, -9, bubble(T(0.15), 760, 0.8, 0.012))), at, db(-i))
    return room(x, 0.2, -15)


@sound("race", pace=0.74)
def howl():
    """A wolf made of steel; a second one answers under it."""
    n = T(1.35)
    def wolf(k, lag):
        t = np.maximum(secs(n) - lag, 0)
        f = k * slide(n, (0, 250), (lag + 0.02, 255), (lag + 0.2, 505), (lag + 0.3, 540), (lag + 0.75, 520), (1.35, 330))
        f = f * (1 + 0.010 * np.sin(2 * np.pi * 5.6 * clock(n)) * np.clip(t * 4 - 1, 0, 1))
        x = voice(f, n, ((0, 330), (lag + 0.2, 620), (lag + 0.55, 720), (1.35, 400)),
                  ((0, 760), (lag + 0.25, 1250), (lag + 0.6, 1100), (1.35, 700)), 0.05, 0.09)
        x = x + 0.25 * unit(sine(f * 2, n)) * x.std() * 2
        return x * line(n, (0, 0), (lag, 0), (lag + 0.07, 0.75), (lag + 0.28, 1), (lag + 0.75, 0.8), (1.33, 0))
    steel = eq(swarm(slide(n, (0, 125), (0.22, 252), (0.8, 260), (1.35, 165)), n, 3, 12), bp(1500, 1.5)) * swell(n, 0.3, 1.5, 0.4)
    return street(mix(n, (0, 0, wolf(1, 0)), (0, -6, wolf(0.749, 0.16)), (0, -17, steel)), -7, 1.0)


@sound("race", pace=0.71)
def hunt():
    """Two heartbeats, then a low growl right behind you."""
    n = T(0.8)
    f = slide(n, (0, 66), (0.25, 70), (0.6, 96), (0.8, 78))
    growl = drive((saw(f, n) + 0.3 * noise(n, -2)) * (1 + 0.85 * sine(27, n)), 4, 0.4)
    growl = sweep(growl, bp, slide(n, (0, 330), (0.5, 780), (0.8, 420)), 1.6) + 0.5 * sweep(growl, bp, slide(n, (0, 1100), (0.5, 1900), (0.8, 1200)), 3)
    beat = lambda f1: mix(T(0.2), (0, 0, thump(T(0.2), f1, 52, 0.02, 0.05, 6)), (0, -12, burst(T(0.05), 0.008, 300, 1600)))
    x = mix(n, (0, -3, beat(150)), (0.15, -5, beat(125)), (0.2, 0, growl[:T(0.6)] * line(T(0.6), (0, 0), (0.12, 0.8), (0.33, 1), (0.6, 0))),
            (0.2, -14, metal(T(0.5), 2750, 0.12)))
    return room(x, 0.25, -14)


# ------------------------------------------------------------ race events --
def lamp(n, name, sec):
    """Start light: a full round tone with a relay click."""
    f = note(name)
    x = sine(f, n) + 0.45 * sine(2 * f, n) + 0.3 * eq(pulse(f, n, 0.5), lp(3600))
    return unit(x * gate(n, 0, sec, 0.002, 0.03)) + db(-9) * unit(burst(n, 0.0015, 1500, 9000))


@sound("race", pace=0.90)
def count():
    n = T(0.24)
    return room(mix(n, (0, 0, lamp(n, "E5", 0.13)), (0, -9, thump(T(0.1), 200, 110, 0.01, 0.03))), 0.16, -15)


@sound("race", pace=0.85)
def go():
    n = T(0.62)
    e = line(n, (0, 1), (0.3, 0.8), (0.62, 0))
    x = mix(n, (0, 0, lamp(n, "E6", 0.36) * e), (0, -4, lamp(n, "B5", 0.36) * e), (0, -5, lamp(n, "E5", 0.36) * e),
            (0, -3, thump(T(0.3), 210, 66, 0.03, 0.07, 4)), (0, -8, whoosh(n, 0.05, ((0, 1500), (0.1, 6000), (0.62, 1500)), 0.8, tau=0.13)))
    return room(x, 0.3, -12)


@sound("race", pace=0.71)
def lap():
    """Through the gate: ding-ding."""
    n = T(0.55)
    x = mix(n, (0, -1, bell(n, note("E6"), 0.12, 1.4)), (0.1, 0, bell(n, note("B6"), 0.16, 1.4)),
            (0, -8, whoosh(n, 0.06, ((0, 900), (0.08, 3600), (0.55, 900)), 1, tau=0.09)))
    return room(x, 0.3, -12)


@sound("race", pace=0.72)
def final_lap():
    """The last-lap bell is rung hard, horns join in."""
    n = T(1.0)
    x = np.zeros(n)
    for i in range(5):
        put(x, metal(T(0.6), 1318, 0.2, (1, 2.0, 2.41, 3.01, 4.17, 5.43), 0.5) + 0.3 * burst(T(0.6), 0.002, 1500, 9000), 0.085 * i, db(-3 + 0.6 * i))
    horns = np.zeros(n)
    for at, notes, hold in ((0.0, ("E4", "B4"), 0.09), (0.17, ("G4", "D5"), 0.09), (0.34, ("A4", "E5"), 0.09), (0.44, ("B4", "F#5", "B5"), 0.3)):
        for k in notes:
            put(horns, brass(T(hold + 0.2), note(k), hold, 0.012, 8, 0.06), at)
    return room(mix(n, (0, -4, x), (0, 0, horns), (0.44, -6, thump(T(0.3), 180, 62, 0.03, 0.08, 4))), 0.35, -12)


@sound("race", pace=0.72)
def overtake():
    """Past him: air sweeps up, two quick steps up."""
    n = T(0.38)
    x = mix(n, (0, 0, whoosh(n, 0.1, ((0, 500), (0.12, 2600), (0.38, 3400)), 1.6, tau=0.06)),
            (0.04, -2, wood(T(0.2), note("B5"), 0.05)), (0.105, 0, wood(T(0.25), note("E6"), 0.07)),
            (0.105, -9, bell(T(0.25), note("E6"), 0.08)))
    return room(x, 0.2, -14)


@sound("race", pace=0.72)
def overtaken():
    """He is gone: the same move downwards, dull."""
    n = T(0.42)
    low = lambda k: eq(pulse(note(k), T(0.2), 0.3), lp(1500)) * hit(T(0.2), 0.05, 0.003)
    x = mix(n, (0, 0, whoosh(n, 0.07, ((0, 2300), (0.1, 1200), (0.42, 330)), 1.5, tau=0.09)),
            (0.05, -3, low("E5")), (0.13, -2, low("Bb4")))
    return room(x, 0.2, -14)


# ----------------------------------------------------------------- finish --
def cheer(n, top, tau):
    """People: throats and claps."""
    t = secs(n)
    x = sum(eq(sum(saw(logrnd(190, 520) * (1 + 0.12 * wobble(n, 3)) * slide(n, (0, 0.8), (top, 1.15), (n / SR, 0.95)), n, rnd())
                   * np.clip(0.6 + 0.6 * wobble(n, 5), 0, None) for _ in range(8)), para(*form))
            for form in (((0, bp(760, 4)), (-5, bp(1250, 5)), (-11, bp(2700, 5))), ((0, bp(560, 4)), (-5, bp(1750, 5)), (-10, bp(2600, 5)))))
    claps = eq(crackle(n, 900, 900, 5000, 0.0035), pk(1500, 1, 5))
    return (unit(x) + 0.5 * unit(claps) + 0.35 * unit(eq(noise(n, -2), bp(1100, 0.6)))) * swell(n, top, 1, tau)


def chord(n, at, names, hold, bright=7.0, g=0.0, fall=0.12, shake=1.0):
    """Horns together, each a few milliseconds early or late."""
    x = np.zeros(n)
    for k in names:
        put(x, brass(T(hold + fall * 4), note(k), hold, rnd(0.014, 0.024), bright, fall, shake), at + rnd(0, 0.008), db(rnd(-1.5, 0)))
    return x * db(g)


@sound("race", pace=0.86)
def win():
    """First place: three quick steps, a climb, a wide major chord over drums."""
    n = T(2.36)
    x = np.zeros(n)
    beat = 0.115
    for i in range(3):
        x += chord(n, i * beat, ("B3", "B4"), 0.06, 6, -4)
    x += chord(n, 3 * beat, ("E3", "E4", "B4", "E5", "G#5"), 0.3, 7)
    x += chord(n, 6.4 * beat, ("A3", "E4", "A4", "C#5", "A5"), 0.12, 7, -1)
    x += chord(n, 8 * beat, ("B3", "F#4", "B4", "D#5", "B5"), 0.12, 7.5, -1)
    x += chord(n, 9.6 * beat, ("E3", "B3", "E4", "G#4", "B4", "E5", "G#5", "B5"), 0.72, 7, 1, 0.13)
    drums = np.zeros(n)
    for i in range(17):                                    # a roll leading into the last chord
        put(drums, burst(T(0.12), 0.022, 700, 8000) + 0.6 * unit(modal(T(0.12), (188, 331), (0.03, 0.02))), 3 * beat + i * 0.046, db(-14 + 0.75 * i))
    for at, g in ((3 * beat, -2), (6.4 * beat, -5), (8 * beat, -4), (9.6 * beat, 0)):
        put(drums, thump(T(0.6), 150, 82, 0.03, 0.14, 4), at, 2.2 * db(g))
    bells = np.zeros(n)
    for i, k in enumerate(("E6", "G#6", "B6", "E7", "B6", "G#6", "E7")):
        put(bells, bell(T(0.7), note(k), 0.2), 9.6 * beat + 0.02 + 0.075 * i, db(-0.8 * i))
    splash = eq(noise(n), hp(3500), pk(6500, 1, 4)) * hit(n, 0.33, 0.002)
    return room(mix(n, (0, 0, x), (0, -5, drums), (0, -10, bells), (9.6 * beat, -9, splash), (9.4 * beat, -13, cheer(T(1.35), 0.3, 0.5))), 0.7, -10)


@sound("race", pace=0.68)
def podium():
    """Second or third: warm, proud, people clap."""
    n = T(1.75)
    x = chord(n, 0, ("A3", "E4", "A4", "C#5"), 0.17, 4.5, -2) + chord(n, 0.23, ("B3", "F#4", "B4", "D#5"), 0.17, 4.5, -1)
    x += chord(n, 0.46, ("E3", "B3", "G#4", "B4", "E5"), 0.62, 5, 0, 0.13)
    bells = np.zeros(n)
    for i, k in enumerate(("B5", "E6", "G#6")):
        put(bells, bell(T(0.7), note(k), 0.2), 0.48 + 0.09 * i)
    return room(mix(n, (0, 0, x), (0, -9, bells), (0.44, -7, thump(T(0.5), 140, 78, 0.03, 0.12, 4)), (0.1, -6, cheer(T(1.65), 0.65, 0.42))), 0.5, -11)


@sound("race", pace=0.71)
def lose():
    """Three muted steps down, the engine gives up."""
    n = T(1.3)
    x = np.zeros(n)
    for at, a, b, hold in ((0, "B4", "B4", 0.13), (0.2, "G4", "G4", 0.13), (0.4, "E4", "D#4", 0.5)):
        m = T(hold + 0.35)
        f = slide(m, (0, note(a)), (hold * 0.45, note(a)), (hold + 0.2, note(b)))
        wah = sweep(swarm(f, m, 3, 8), bp, slide(m, (0, 420), (0.06, 1250), (hold, 600), (hold + 0.35, 380)), 1.8)
        put(x, wah * gate(m, 0, hold + 0.1, 0.018, 0.12), at)
    stall = drive(saw(slide(n, (0, 82), (1.3, 26)), n) * (1 + 0.6 * wobble(n, 18)), 3)
    stall = sweep(stall, lp, slide(n, (0, 1500), (1.3, 220)), 1) * line(n, (0, 0), (0.42, 0), (0.5, 1), (1.25, 0))
    return room(mix(n, (0, 0, x), (0, -10, stall), (0.4, -6, thump(T(0.4), 130, 55, 0.03, 0.1, 4))), 0.5, -11)
