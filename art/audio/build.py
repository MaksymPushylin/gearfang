"""Builds every sound of the game into assets/audio/*.wav (docs/ART.md).

    build.py              everything, one process per core
    build.py boost_pad    only the named files; an unknown name prints the list
    build.py --race       one module: --loops, --race, --ui, --music

dsp.py is the toolkit, kit.py the materials (metal, fire, rubber, brass...), loops.py,
race.py, ui.py and music.py the sounds themselves. Check the result with report.py.
Each file is written as soon as it is ready, so an interrupted build loses nothing.
"""
import os, sys, time, traceback
sys.dont_write_bytecode = True
for v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ.setdefault(v, "1")
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import dsp
from dsp import OUT
from kit import SOUNDS

WAVS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "audio")
MODULES = ("loops", "race", "ui", "music")
## Loudness while sounding, dB RMS. A sound may ask for a few dB more or less.
LOUD = {"ui": -20.0, "race": -15.0, "boom": -12.5, "calm": -20.0, "music": -18.0}
TOP = 0.88                                                 # -1.1 dBFS


def finish(x, group, gain, loop):
    """Removes what cannot be heard, cuts the silent tail, sets the loudness."""
    x = dsp.down(dsp.eq(x, dsp.hp(28 if group in ("boom", "music") else 45)))
    if not loop:
        p = dsp.frames(x, win=0.005)
        last = np.nonzero(p > p.max() * 10 ** -4.4)[0][-1] + 1
        x = x[..., :int(last * 0.005 * OUT)].copy()
        n = x.shape[-1]
        a, r = int(0.0004 * OUT), int(min(0.045 * OUT, n / 4))
        if (x[..., -2 * r:-r] ** 2).mean() > p.max() * 0.01:                # still ringing: let it go slowly
            r = int(min(0.11 * OUT, n / 3))
        x[..., :a] *= np.linspace(0, 1, a)
        x[..., n - r:] *= np.cos(np.linspace(0, np.pi / 2, r)) ** 2
        w = np.hanning(n)                                  # cutting a short sound leaves a trace of DC
        x -= w * (x.sum(-1, keepdims=True) / w.sum())
    want = LOUD[group] + gain
    for _ in range(6):                                     # the limiter eats loudness: go again
        x = dsp.limit(x * 10 ** ((want - dsp.loud(x)) / 20), TOP)
        if abs(want - dsp.loud(x)) < 0.15:
            break
    return x


def build(name):
    t = time.time()
    fn, group, gain, loop, pace = SOUNDS[name]
    dsp.begin(name, loop, pace)
    x = finish(np.asarray(fn(), float), group, gain, loop)
    dsp.write_wav(os.path.join(WAVS, name + ".wav"), x, loop)
    return name, x.shape[-1] / OUT, dsp.loud(x), time.time() - t


def main(args):
    for m in MODULES:
        if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), m + ".py")):
            __import__(m)
    of = lambda n: SOUNDS[n][0].__module__
    names = [n for n in SOUNDS if not args or n in args or "--" + of(n) in args]
    unknown = [a for a in args if a not in SOUNDS and a[2:] not in MODULES]
    if unknown:
        sys.exit(f"no such sound: {', '.join(unknown)}\nthere are: {' '.join(SOUNDS)}")
    os.makedirs(WAVS, exist_ok=True)
    names.sort(key=lambda n: of(n) != "music")             # the long ones first
    t, failed = time.time(), []
    with ProcessPoolExecutor(min(8, os.cpu_count() or 1)) as pool:
        jobs = {pool.submit(build, n): n for n in names}
        for job in as_completed(jobs):
            if job.exception():
                failed.append(jobs[job])
                traceback.print_exception(job.exception())
                continue
            name, sec, rms, took = job.result()
            print(f"{name:<18}{sec:6.2f} s {rms:6.1f} dB   {took:5.1f} s to build", flush=True)
    print(f"{len(names) - len(failed)} files in {time.time() - t:.0f} s")
    if failed:
        sys.exit("not built: " + " ".join(failed))


if __name__ == "__main__":
    main(sys.argv[1:])
