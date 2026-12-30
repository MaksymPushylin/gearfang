"""The two tunes. Notes are written out bar by bar; band.py plays them.

Drum bars are 16 characters, 1..9 - how hard. Melodies: (step, note, length in steps).
"""
from band import *

N = note


def words(text):
    return [t.split() for t in text.strip().splitlines()]


def bars(text):
    """One line per bar, '0 E5 2, 4 G5 3' -> [[(0, 'E5', 2), (4, 'G5', 3)], ...]; '-' is a rest."""
    out = []
    for row in text.strip().splitlines():
        out.append([(float(s), k, float(l)) for s, k, l in (p.split() for p in row.split(",") if p.strip() != "-")])
    return out


def sing(desk, make, track, bar, phrase, g=1.0, pan=0.0, legato=False, shift=0):
    """Plays a phrase; long notes and the first of the bar are a little stronger."""
    last = None
    for s, k, l in phrase:
        f = N(k) * 2 ** (shift / 12)
        v = float(np.clip(0.76 + 0.04 * min(l, 4) + 0.05 * (s % 4 == 0) + gauss(s=0.04), 0.5, 1))
        tied = legato and last and abs(last[1] - s) < 0.01
        extra = {"start": last[0]} if tied else {}
        desk.play(track, make(f, l * desk.step * 0.94, v, **extra), bar, s, g, pan)
        last = (f, s + l)


def glue(x, push=1.25, how=0.35):
    """Bus: slow levelling, then soft clipping that rounds off the drum peaks. The loop
    begins 8 ms before the first beat, so the seam lies in the quietest place."""
    e = level(x.mean(0), 0.25)
    x = np.roll(x * (e.mean() / e) ** how, T(0.008), -1)
    return np.tanh(x / x.std() * 0.24 * push)


# -------------------------------------------------------------------- menu --
# 104 BPM, swung, A minor with a bright D: a garage at night, the radio is on.
# Bars: 0-3 groove and first call, 4-7 the tune, 8-11 a softer second part,
# 12-15 the tune in two voices, 16-17 the band stops for breath and turns back.
MENU_CHORDS = """Am9 D9 Fmaj9 Em7  Am9 D9 Fmaj9 E7+  Dm9 G13 Cmaj9 F/E  Am9 D9 Fmaj9 Em7  Dm9 E7""".split()
VOICES = {                                                 # strings; keys
    "Am9": ("G3 B3 C4 E4", "C4 E4 G4 B4"), "D9": ("F#3 A3 C4 E4", "C4 E4 F#4 A4"), "Fmaj9": ("G3 A3 C4 E4", "C4 E4 G4 A4"),
    "Em7": ("G3 B3 D4 E4", "B3 D4 E4 G4"), "E7+": ("G#3 B3 D4 G4", "G#3 D4 G4 B4"), "Dm9": ("F3 A3 C4 E4", "C4 E4 F4 A4"),
    "G13": ("F3 A3 B3 E4", "B3 E4 F4 A4"), "Cmaj9": ("E3 G3 B3 D4", "B3 D4 E4 G4"), "F": ("F3 A3 C4 E4", "A3 C4 E4 G4"),
    "E7": ("G#3 B3 D4 F4", "G#3 D4 F4 B4"),
}
MENU_BASS = bars("""
    0 A1 3, 6 A1 1.5, 10 G1 1.5, 12 A1 2, 15 C2 1
    0 D2 3, 5 D2 1, 7 A1 1, 10 C2 2, 12 D2 2, 14 E2 1.5
    0 F1 3, 3 F1 1, 8 C2 2, 10 F2 1.5, 13 E2 1, 14 F1 2
    0 E2 2.5, 4 B1 1, 6 D2 2, 8 E2 3, 12 G1 1.5, 14 G#1 2
    0 A1 2, 3 A1 1, 6 C2 1, 7 E2 1, 8 A1 3, 13 G1 1, 14 A1 1.5
    0 D2 3, 6 D2 1.5, 8 A1 2, 10 C2 1.5, 12 D2 1.5, 15 C2 1
    0 F1 3, 5 F1 1, 8 C2 2, 10 A1 1.5, 12 F1 2, 15 F1 1
    0 E2 2, 3 E2 1, 6 D2 1.5, 8 B1 2, 10 G#1 1.5, 12 E1 3
    0 D2 5, 6 D2 1.5, 8 F2 2, 10 E2 1.5, 12 D2 2, 14 A1 2
    0 G1 5, 6 G1 1.5, 8 B1 2, 10 D2 1.5, 12 F2 1.5, 14 D2 2
    0 C2 5, 6 C2 1.5, 8 E2 2, 10 G1 2, 12 C2 2, 14 B1 1.5
    0 F1 4, 4 C2 2, 6 F1 2, 8 E2 2.5, 11 B1 1, 12 G#1 2, 14 E1 2
    0 A1 3, 5 A1 1, 7 E2 1, 8 A1 2, 11 G1 1, 12 A1 2, 14 C2 1.5
    0 D2 2, 3 D2 1, 6 A1 1.5, 8 D2 2, 11 C2 1, 12 D2 1.5, 14 F#2 1.5
    0 F2 2, 3 F1 2, 6 C2 1.5, 8 F1 3, 12 A1 1.5, 14 C2 2
    0 E2 3, 4 E2 1, 7 B1 1, 8 G1 2, 11 A1 1, 12 B1 2, 14 D2 1.5
    0 D2 8, 10 A1 2, 12 F1 3
    0 E2 6, 8 E1 2, 10 G#1 1.5, 12 B1 1.5, 14 D2 1, 15 E2 1
""")
MENU_TUNE = bars("""
    -
    -
    2 C5 2, 4 E5 2, 6 G5 4, 11 E5 1, 12 C5 3
    2 B4 2, 4 D5 2, 6 E5 6
    2 E5 2, 4 G5 2, 6 A5 4, 11 G5 1, 12 E5 3
    2 D5 2, 4 E5 1, 5 F#5 1, 6 E5 3, 10 D5 1, 11 C5 1, 12 A4 3
    2 C5 2, 4 E5 2, 6 G5 4, 11 E5 1, 12 C5 3
    2 B4 2, 4 D5 2, 6 G5 2, 8 E5 5
    0 A5 5, 6 G5 2, 8 F5 3, 11 E5 1, 12 F5 3
    0 E5 6, 8 D5 3, 11 E5 1, 12 B4 4
    0 D5 5, 6 E5 2, 8 G5 6
    0 A4 3, 3 C5 1, 4 E5 4, 8 D5 2, 10 B4 2, 12 G#4 3
    2 E5 2, 4 G5 2, 6 A5 4, 11 G5 1, 12 E5 3
    2 D5 2, 4 E5 2, 6 C5 3, 10 C5 1, 11 B4 1, 12 A4 3
    2 C5 2, 4 E5 2, 6 G5 3, 10 A5 1, 11 G5 1, 12 E5 3
    2 B4 2, 4 D5 2, 6 E5 7
    2 A5 2, 4 F5 2, 6 E5 4
    0 D5 3, 4 B4 3, 8 F5 2, 10 D5 2, 12 B4 2, 14 G#4 2
""")
MENU_SECOND = {12: "2 C5 2, 4 E5 2, 6 E5 4, 11 E5 1, 12 C5 3", 13: "2 A4 2, 4 C5 2, 6 A4 3, 12 F#4 3",
               14: "2 A4 2, 4 C5 2, 6 E5 3, 10 E5 1, 11 E5 1, 12 C5 3", 15: "2 G4 2, 4 B4 2, 6 B4 7"}
MENU_DRUMS = words("""
    9......5..8.....  ....9..2....9..2  7.5.7.5.7.5.7.53
    9..4....6.8..5..  ....9....2..9.1.  7.5.735.7.5.7...
    9......5..8....4  ....9..2.1..9..2  7.537.5.7.5.7.5.
    9..4..7...8.....  ....9..2.3..9.46  7.5.7.5.7.537...
    9......5..8..4..  ....9..2....9..3  7.5.7.5.735.7.5.
    9..5....5.8.....  ....9.1..2..9..1  7.5.7.537.5.7...
    9......5..8....5  ....9..2.1..9..2  7.5.7.5.7.5.735.
    9..4..6...8..7..  ....9..3.2..7357  7.5.735.7.5.....
    9.....5...8.....  ....8..2....8..1  6...6...6...6...
    9..4..5...8..4..  ....8....2..8.2.  6...6...6...6.4.
    9.....5...8....5  ....8..2.1..8..2  6...6...6...6...
    9..4....7..7....  ....8..3..4.8.68  6...6...6.4.....
    9......5..8.....  ....9..2.1..9..2  7.537.5.7.5.7.5.
    9..5...5..8..4..  ....9.1..2..9..3  7.5.7.5.7.537...
    9......5..8....5  ....9..2....9.1.  735.7.5.7.5.7.53
    9..4..7...8..5..  ....9..2.3..9.35  7.5.7.5.735.7...
    9...............  ....6...........  5...5...5...5...
    8.....6...7..5.7  ....8..3.5.76789  5...5...5.......
""")


@sound("music", loop=True)
def music_menu():
    d = Desk(104, 18, swing=0.575, loose=0.0045)
    drum = lambda v: snare(165, 0.05, 0.045 + 0.045 * v, 1 if v > 0.5 else -4, 3600 + 6000 * v)
    for b, name in enumerate(MENU_CHORDS):
        k, s, h = MENU_DRUMS[b]
        d.kicks(lambda v: kick(55, 160, 0.018, 0.08, -8 - 6 * (1 - v)), b, k)
        d.beat(drum, "snare", b, s, pan=0.05)
        d.beat(lambda v: hat(0.014 + 0.016 * v, 5600, 9500), "hat", b, h, pan=-0.28)
        if h[14] == "." and b < 16:
            d.play("open", hat(0.11, 5200, 9000), b, 14, rnd(0.8, 1), -0.28)
        if 8 <= b < 12 or b in (6, 7, 14, 15):
            d.beat(lambda v: shaker(), "shaker", b, "5364536453645364", pan=0.42)
        sing(d, warm_bass, "bass", b, MENU_BASS[b], legato=True)
        # two halves of bar 11 have different chords
        for c, lo, hi in ((name, 0, 16),) if name != "F/E" else (("F", 0, 8), ("E7+", 8, 16)):
            strings, hands = (v.split() for v in VOICES[c])
            chop = ((3, 6, 11, 14), (2, 5, 10, 13), (3, 6, 10, 14), (2, 5, 7, 11, 14))[(b * 3 + b // 4) % 4]
            for i, s_ in enumerate(chop if b != 16 else (6,)):
                if lo <= s_ < hi:
                    v = rnd(0.55, 0.85) + 0.12 * (i % 2)
                    order = strings if i % 2 == 0 else strings[::-1]
                    for j, k_ in enumerate(order[:3 if i % 2 else 4]):
                        d.play("chops", muted(N(k_), 0.26, v), b, s_ + j * 0.055, 0.8, -0.48)
            if b != 17:
                riff = ((0, 0), (3, 1), (6, 3), (10, 2), (11, 1), (13, 0)) if b % 2 == 0 else ((0, 0), (3, 1), (5, 2), (8, 3), (11, 2), (14, 1))
                for s_, j in riff:
                    if lo <= s_ < hi:
                        d.play("riff", muted(N(strings[j]) * (2 if b in (6, 7, 14, 15) and s_ > 8 else 1), 0.32, rnd(0.65, 1)), b, s_, 1, 0.46)
            for s_, l, v in ((0, 7, 0.62), (10, 5, 0.42)) if hi - lo == 16 and b % 2 else ((lo, min(hi - lo, 12), 0.6),):
                for j, k_ in enumerate(hands):
                    d.play("keys", keys(N(k_), l * d.step, v * rnd(0.85, 1.1)), b, s_ + j * 0.05, 1, 0.12 * (j - 1.5))
            if 8 <= b < 12 or b >= 16:
                for k_ in strings[-3:]:
                    d.play("pad", pad(N(k_) * 2, (hi - lo) * d.step, 1100, 0.3, 0.5), b, lo, tight=True)
        sing(d, kalimba, "lead", b, MENU_TUNE[b])
        if b in MENU_SECOND:
            sing(d, kalimba, "second", b, bars(MENU_SECOND[b])[0], pan=0.3)
    for b, s_, f in ((1, 13, 1480), (3, 6, 1110), (5, 15, 1480), (7, 10, 990), (9, 7, 1660), (11, 6, 1110), (13, 13, 1480), (15, 7, 990), (17, 2, 1110), (17, 6, 1480)):
        d.play("tool", tool(f), b, s_, rnd(0.6, 1), rnd(-0.7, 0.7))
    t = d.tracks
    t["dust"] = np.stack([crackle(d.n, 9, 700, 6000, 0.0008) + 0.012 * eq(noise(d.n, -2), lp(5000)) * 0.1 for _ in "lr"])
    air = d.duck(0.42, 0.12)
    for k in ("bass", "keys", "pad", "chops", "riff"):
        t[k] = t[k] * (air if k in ("bass", "pad") else 0.5 + 0.5 * air)
    t["tail"] = echo(t["lead"], d, 3, 0.42, 5, 2600)
    x = d.mix(kick=-6, snare=-5, hat=-14, open=-16.5, shaker=-20, bass=-7, chops=-13, riff=-12, keys=-15.5, pad=-18.5,
              lead=-7.5, second=-12.5, tail=-18, tool=-20, dust=-36)
    wet = hall(d.mix(snare=-18, lead=-17, second=-20, keys=-20, chops=-22, riff=-22, tool=-26, pad=-24), 1.0, 0.55)
    x = eq(x + wet, hp(32), pk(330, 0.7, -3), hs(1300, 4.5), lp(12500))
    return glue(widen(x, 1.05), 0.8, 0.2)


# -------------------------------------------------------------------- race --
# 172 BPM, E minor. Bars: 0-7 the riff, 8-15 the riff with arpeggios on top, 16-23 half
# speed: wide chords, a lonely melody, a riser; 24-31 full speed, the soaring second theme.
# The bass is split: a sub under 80 Hz and a growl over 330 Hz, the engine lives between.
RACE_CHORDS = "Em Em C D Em G Am B  Em Em C D G D Am B  C C G D Am Am B B  Em C G D Em C Am B".split()
TRIADS = {"Em": "E4 G4 B4", "C": "E4 G4 C5", "D": "D4 F#4 A4", "G": "D4 G4 B4", "Am": "E4 A4 C5", "B": "D#4 F#4 B4"}
ROOTS = {"Em": "E1", "C": "C2", "D": "D2", "G": "G1", "Am": "A1", "B": "B1"}
RACE_RIFF = bars("""
    0 E5 3, 3 G5 3, 6 A5 2, 8 B5 3, 11 A5 1, 12 G5 2, 14 E5 2
    0 D5 3, 3 E5 5, 10 B4 2, 12 D5 2, 14 E5 2
    0 E5 3, 3 G5 3, 6 E5 2, 8 D5 3, 11 C5 1, 12 D5 2, 14 E5 2
    0 F#5 6, 6 A5 4, 10 F#5 2, 12 D5 3
    0 E5 3, 3 G5 3, 6 A5 2, 8 B5 3, 11 A5 1, 12 G5 2, 14 A5 2
    0 B5 3, 3 D6 3, 6 B5 2, 8 A5 3, 11 G5 1, 12 A5 4
    0 C6 3, 3 B5 3, 6 A5 2, 8 E5 4, 12 G5 2, 14 A5 2
    0 B5 6, 6 A5 2, 8 F#5 4, 12 D#5 3
    0 E5 3, 3 G5 3, 6 A5 2, 8 B5 3, 11 D6 1, 12 B5 2, 14 A5 2
    0 G5 3, 3 E5 5, 8 E5 1, 9 G5 1, 10 A5 2, 12 G5 2, 14 E5 2
    0 E5 3, 3 G5 3, 6 C6 2, 8 B5 3, 11 A5 1, 12 G5 2, 14 E5 2
    0 F#5 6, 6 A5 4, 10 D6 2, 12 A5 3
    0 B5 3, 3 D6 3, 6 E6 2, 8 D6 3, 11 B5 1, 12 A5 2, 14 G5 2
    0 A5 3, 3 F#5 3, 6 D5 2, 8 F#5 3, 11 A5 1, 12 F#5 4
    0 C6 3, 3 B5 3, 6 A5 2, 8 C6 4, 12 E6 4
    0 D#6 8, 8 B5 2, 10 F#5 2, 12 D#5 2
""")
RACE_LONELY = bars("""
    0 G5 11, 12 E5 4
    0 E5 14
    0 D5 11, 12 B4 4
    0 A4 14
    0 C5 11, 12 E5 4
    0 A5 14
    0 B5 8, 8 A5 4, 12 F#5 4
    0 D#5 8
""")
RACE_THEME = bars("""
    0 B5 6, 6 G5 2, 8 B5 4, 12 E6 4
    0 D6 6, 6 C6 2, 8 B5 4, 12 G5 4
    0 B5 6, 6 D6 2, 8 B5 4, 12 A5 4
    0 A5 6, 6 F#5 2, 8 A5 7
    0 B5 6, 6 G5 2, 8 B5 4, 12 E6 4
    0 G6 4, 4 E6 4, 8 D6 4, 12 C6 4
    0 C6 4, 4 B5 4, 8 A5 4, 12 C6 4
    0 B5 6, 6 D#6 2, 8 F#6 4
""")
ROLLS = (                                                  # (step, length, octave, strength)
    ((0, 2.5, 0, 1), (3, 1.5, 0, 0.7), (6, 1.8, 0, 0.9), (8, 1.4, 0, 0.65), (10, 2.5, 0, 1), (13, 0.9, 1, 0.75), (14, 1.8, 0, 0.8)),
    ((0, 2.5, 0, 1), (3, 1.8, 0, 0.8), (6, 1.2, 1, 0.75), (8, 1.8, 0, 0.8), (10, 1.8, 0, 1), (12, 1, 0, 0.6), (14, 0.9, 1, 0.8), (15, 0.9, 0, 0.7)),
    ((0, 1.8, 0, 1), (2, 0.9, 0, 0.6), (3, 1.8, 0, 0.85), (6, 1.8, 0, 0.8), (9, 0.9, 1, 0.7), (10, 2.5, 0, 1), (13, 1.8, 0, 0.75), (15, 0.9, 1, 0.7)),
    ((0, 2.8, 0, 1), (4, 1, 0, 0.6), (6, 1.8, 0, 0.85), (8, 0.9, 1, 0.7), (9, 0.9, 0, 0.6), (10, 1.8, 0, 1), (12, 1.8, 0, 0.7), (14, 1.8, 0, 0.85)),
)
RACE_DRUMS = words("""
    9.........9.....  ....9..2....9..3  7.5.7.5.7.5.7.5.
    9.........9..5..  ....9.2..3..9...  7.5.7.547.5.7.5.
    9.....5...9.....  ....9..3.2..9..3  7.5.7.5.7.5.7.54
    9..5......9...6.  ....9..2.3..9.3.  7.5.7.547.5.7...
    9.........9.....  ....9..2.3..9..2  7.5.7.5.7.547.5.
    9.........9..6..  ....9.3..2..9..3  7.547.5.7.5.7.5.
    9.....6...9.....  ....9..2.3..9...  7.5.7.5.7.5.7.54
    9..5......9.....  ....9..3.4..9668  7.5.7.5.7.......
    9.........9..5..  ....9..2.3..9..3  7465746574657465
    9.....5...9.....  ....9.2..3..9.2.  7465746574657465
    9..4......9...5.  ....9..3.2..9..3  7465746574657465
    9.........9..6..  ....9..2.3..9.33  746574657465746.
    9.....5...9.....  ....9.2..3..9..2  7465746574657465
    9.........9..5..  ....9..3.2..9..3  7465746574657465
    9..5..5...9.....  ....9..2.3..9.3.  7465746574657465
    9.....7...7.....  ....9..4.6.67789  7465746.........
    9...............  ........9.......  ................
    9.........5.....  ........9......2  ....5.......5...
    9..............4  ........9.......  ....5.......5...
    9.....5.........  ........9..2...3  ....5...5...5...
    9...............  ........9.......  ..5...5...5...5.
    9.........5..5..  ........9....2.3  ..5...5...5...5.
    9...9...9...9...  ....3...4...5...  5.5.5.5.5.5.5.5.
    9...9...9.......  4.4.5.5.66667789  5.5.5.5.........
    9.........9.....  ....9..2.3..9..3  8.6.8.6.8.6.8.6.
    9.....5...9..5..  ....9.2..3..9..2  8.6.8.6.8.6.8.6.
    9.........9...5.  ....9..3.2..9.3.  8.6.8.6.8.6.8.6.
    9..5......9.....  ....9..2.3..9.35  8.6.8.6.8.6.8...
    9.........9..5..  ....9..2.3..9..3  8.6.8.6.8.6.8.6.
    9.....6...9.....  ....9.3..2..9..3  8.6.8.6.8.6.8.6.
    9..4......9..6..  ....9..3.3..9.3.  8.6.8.6.8.6.8.6.
    9.....7...9.....  ....9..5..6.7899  8.6.8.6.8.......
""")


def third(k):
    """The note two steps higher in E minor."""
    scale = "C D E F# G A B".split()
    i = scale.index(k[:-1].replace("D#", "D")) + 2
    return scale[i % 7] + str(int(k[-1]) + i // 7)


@sound("music", loop=True)
def music_race():
    d = Desk(172, 32, loose=0.0016)
    boom = lambda v: kick(61.7, 220, 0.012, 0.058, -5, 3)
    smack = lambda v: snare(196, 0.045, 0.035 + 0.05 * v, 1 if v > 0.5 else -4, 5000 + 7000 * v, 2.8)
    for b, name in enumerate(RACE_CHORDS):
        half, theme = 16 <= b < 24, b >= 24
        k, s, h = RACE_DRUMS[b]
        d.kicks(boom, b, k)
        d.beat(smack, "snare", b, s)
        if theme:
            d.beat(lambda v: 0.6 * hat(0.05, 5200) + 0.4 * unit(metal(T(0.31), 2650, 0.05, CUP))[:T(0.31)], "ride", b, h, pan=0.3)
            d.beat(lambda v: hat(0.02), "hat", b, "..5...5...5...5.", pan=-0.3)
        else:
            d.beat(lambda v: hat(0.012 + 0.018 * v), "hat", b, h, pan=-0.25)
        if not half and b % 2:
            d.play("open", hat(0.075), b, 14, 0.8, -0.25)
        triad = [N(x) for x in TRIADS[name].split()]
        root = N(ROOTS[name])
        if half:                                           # long notes, the mouth opens slowly
            if b != 23:
                d.play("sub", sub(root, 13 * d.step, 1), b, 0, tight=True)
                d.play("growl", growl(root * 2, 14 * d.step, 0.75, 360, 1000 + 160 * (b - 16), 0.6), b, 0, 0.8)
        else:
            for s_, l, o, v in ROLLS[(b * 5 + b // 4) % 4]:
                if b == 31 and s_ >= 12:
                    continue
                d.play("sub", sub(root * (1 + o), l * d.step, v), b, s_, tight=True)
                d.play("growl", growl(root * 2 * (1 + o), l * d.step, v * rnd(0.9, 1.05), 380, 1500 + 700 * (b % 4 == 3)), b, s_)
        for i, f in enumerate(triad + ([triad[0] * 2] if half or theme else [])):
            long = 15.5 if half else 14
            d.play("pad", pad(f, long * d.step, 1500 if half else 2300, 0.12 if half else 0.03, 0.3), b, 0, tight=True)
        ladder = triad + [2 * f for f in triad]            # running sixteenths
        if 8 <= b < 16 or theme or 20 <= b < 23:
            path = ((0, 3, 1, 4, 2, 3, 1, 2, 0, 3, 2, 4, 1, 3, 2, 5), (0, 2, 4, 1, 3, 5, 2, 4, 0, 2, 4, 3, 1, 2, 3, 4),
                    (3, 1, 0, 4, 1, 2, 5, 1, 3, 2, 0, 4, 2, 3, 1, 5))[b % 3]
            for i, j in enumerate(path):
                accent = 1.0 if i in (0, 3, 6, 8, 11, 14) else 0.62
                open_ = 0.35 + 0.65 * (b - 20 + i / 16) / 3 if half else 0.75 + 0.25 * math.sin(2 * math.pi * (b + i / 16) / 8)
                d.play("arp", stab(ladder[j], d.step * 0.8, accent * rnd(0.88, 1), 3 + 9 * open_), b, i, accent, 0.55 if i % 2 else -0.55)
        if b < 16:
            sing(d, razor, "lead", b, RACE_RIFF[b], legato=True)
            if b >= 8 and b % 4 != 3:                      # a second guitar in thirds above
                sing(d, razor, "under", b, [(s_, third(k_), l) for s_, k_, l in RACE_RIFF[b]], legato=True, pan=-0.35)
        elif half:
            sing(d, kalimba, "lonely", b, RACE_LONELY[b - 16])
        else:
            sing(d, razor, "lead", b, RACE_THEME[b - 24], legato=True)
            sing(d, razor, "under", b, RACE_THEME[b - 24], legato=True, shift=-12, pan=0.3)
    for b, g in ((0, 1), (8, 0.8), (16, 1), (24, 1.1), (12, 0.45), (28, 0.55)):
        d.play("crash", crash(), b, 0, g, tight=True)
    for b, s_, f, p in ((7, 13, 180, -0.4), (7, 15, 140, 0.4), (15, 10, 210, -0.5), (15, 12, 170, 0), (15, 14, 130, 0.5), (19, 12, 150, -0.3), (19, 14, 120, 0.3),
                        (22, 14, 150, 0.4), (23, 12, 200, -0.5), (23, 13, 170, 0), (23, 14, 150, 0.3), (31, 12, 210, -0.5), (31, 13, 180, -0.1), (31, 14, 150, 0.2), (31, 15, 125, 0.5)):
        d.play("tom", tom(f), b, s_, rnd(0.8, 1), p)
    for b, l, top in ((14, 32, 5200), (20, 64, 9000), (30, 32, 7000)):      # risers up to a new part
        with straight():
            m = T(l * d.step)
            air_ = sweep(noise(m), bp, slide(m, (0, 420), (m / SR, top)), 2.6) * line(m, (0, 0), (m / SR * 0.97, 1), (m / SR, 0)) ** 1.7
            tone = sweep(swarm(slide(m, (0, N("E3")), (m / SR, N("E5"))), m, 4, 20), lp, slide(m, (0, 400), (m / SR, top * 0.7)), 1.5)
            up = np.stack([air_, np.roll(air_, 211)]) + 0.35 * unit(tone) * line(m, (0, 0), (m / SR * 0.97, 1), (m / SR, 0)) ** 2.2 * np.abs(air_).max()
        d.play("riser", up, b, 0, 1, tight=True)
    for b in (16, 24):                                     # the weight falls down after the change
        with straight():
            fall = whoosh(T(1.6), 0.02, ((0, 5200), (1.6, 260)), 1.3, tau=0.5)
        d.play("fall", fall, b, 0, 1, tight=True)

    t = d.tracks
    air = d.duck(0.6, 0.085)
    for k in ("sub", "growl", "pad", "arp"):
        t[k] = t[k] * (air if k in ("sub", "pad") else 0.4 + 0.6 * air)
    amp = lambda x, g: eq(np.tanh(eq(x, hp(260), pk(900, 0.8, 5)) / x.std() * g), pk(1300, 0.9, 4), pk(2900, 1.1, 4), lp(6800, 0.8, 2), hp(300))
    t["lead"], t["under"] = amp(t["lead"], 0.9), amp(t["under"], 0.8)
    t["growl"] = eq(np.tanh(t["growl"] / t["growl"].std() * 0.8), hp(320, 0.8, 2), lp(5000))
    t["tail"] = echo(t["lead"], d, 3, 0.4, 5, 3600)
    t["far"] = echo(t["lonely"], d, 6, 0.6, 6, 3400)
    x = d.mix(kick=-3.5, snare=-2.5, hat=-14, open=-16, ride=-14.5, tom=-7, crash=-12, sub=-14, growl=-11.5, pad=-18, arp=-15, lead=-4.5, under=-12.5,
              tail=-18, lonely=-8, far=-13, riser=-13, fall=-15)
    wet = hall(d.mix(snare=-17, lead=-19, lonely=-13, pad=-20, arp=-22, tom=-17, crash=-22, fall=-20), 1.3, 0.6)
    x = eq(x + wet, hp(34), pk(170, 0.7, -3.5), pk(4500, 0.7, 1.5))
    return glue(widen(x, 1.2), 0.85, 0.1)
