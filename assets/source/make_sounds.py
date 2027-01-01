"""Makes the sounds we could not find: level-up chime, explosions and fountain loop.
Run from the project folder: python3 assets/source/make_sounds.py  (needs: pip install soundfile)"""
import math, os, random
import numpy, soundfile

RATE = 44100
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def save(samples, path):
    top = max(abs(s) for s in samples)
    soundfile.write(ROOT + path, numpy.array(samples, "float32") / top * .7, RATE, format="OGG", subtype="VORBIS")


def level_up():
    """Rising bell notes: C E G C E, the last one ringing."""
    out = [0.0] * int(RATE * 1.9)
    for i, (note, length) in enumerate([(523.25, .5), (659.25, .5), (783.99, .5), (1046.5, 1.2), (1318.5, 1.3)]):
        start = int(RATE * i * .09)
        for n in range(int(RATE * length)):
            t = n / RATE
            fade = min(1, t / .004) * math.exp(-t * 4.5 / length)
            out[start + n] += fade * sum(a * math.sin(math.tau * note * h * t) * math.exp(-t * h) for h, a in ((1, 1), (2, .45), (3, .2), (4.2, .12)))
    save(out, "/audio/sfx/level_up.ogg")


def fountain(seconds=8, blend=1):
    """Falling water: soft noise with many small drops. The end blends into the start."""
    rng = random.Random(7)
    n = RATE * (seconds + blend)
    out, low, slow = [], 0.0, 0.0
    for _ in range(n):
        x = rng.uniform(-1, 1)
        low += .22 * (x - low)
        slow += .015 * (low - slow)
        out.append((low - slow) * .5)
    for _ in range((seconds + blend) * 45):
        at, f, a = rng.randrange(n - 2500), rng.uniform(700, 2600), rng.uniform(.03, .13)
        for i in range(2400):
            t = i / RATE
            out[at + i] += a * math.sin(math.tau * (f + 5000 * t) * t) * math.exp(-t * 110)
    size, k = RATE * seconds, RATE * blend
    for i in range(k):
        q = i / k
        out[i] = out[i] * math.sqrt(q) + out[size + i] * math.sqrt(1 - q)
    save(out[:size], "/audio/ambience/fountain.ogg")


def blast(name, seconds, deep, seed):
    """An explosion: a crack, a boom that falls in pitch and a rumble that gets duller."""
    rng = numpy.random.default_rng(seed)
    n = int(RATE * seconds)
    t = numpy.arange(n) / RATE
    out = numpy.zeros(n)
    hiss = numpy.fft.rfft(rng.normal(size=n))
    f = numpy.fft.rfftfreq(n, 1 / RATE)
    for cut, fade, loud in ((6000, 28, .5), (1400, 9, .9), (350, 4.5, 1.6), (110, 2.6, 2.4)):  # the high parts die first
        part = numpy.fft.irfft(hiss / (1 + (f / cut) ** 4), n)
        out += part / abs(part).max() * loud * numpy.exp(-t * fade / seconds)
    pitch = deep * (1 + 3 * numpy.exp(-t * 18))
    out += 2.2 * numpy.sin(math.tau * numpy.cumsum(pitch) / RATE) * numpy.exp(-t * 5 / seconds)
    save(numpy.tanh(out * .9) * numpy.minimum(1, t / .002) * numpy.minimum(1, (seconds - t) / .1), f"/audio/sfx/{name}.ogg")


level_up()
blast("blast", .8, 62, 3)
blast("blast_great", 1.9, 42, 5)
fountain()
