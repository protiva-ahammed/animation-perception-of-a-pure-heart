"""Makes all the sound: wind, birds, footsteps, the crowd, chimes, crickets, and mixes in the voices.

Nothing here is a recording. Every sound is calculated.
"""

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

import story

RATE = 44100
STARTS = np.cumsum([0] + [s["seconds"] for s in story.SCENES])
OPENING, RISE, SHOP, NOISY, ASKS, SORRY, AGAIN, HOME, END = (int(x) for x in STARTS)
N = RATE * END
t = np.arange(N, dtype="f4") / RATE
rng = np.random.default_rng(1)
pick = np.random.default_rng(7)


def band(x, low, high):
    return sosfilt(butter(2, [low, high], "band", fs=RATE, output="sos"), x)


def smooth(a, b):
    x = np.clip((t - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def between(a, b, fade=1.0):
    return smooth(a, a + fade) * (1 - smooth(b - fade, b))


def crowd(seconds, people, seed):
    """Many people talking at once: buzzing syllables pushed through vowel shapes."""
    q = np.random.default_rng(seed)
    n = RATE * seconds
    out = np.zeros(n)
    vowels = [(700, 1150), (450, 1900), (350, 850), (550, 1700), (600, 1000)]
    for _ in range(people):
        voice, i, x = q.uniform(95, 230), 0, np.zeros((5, n))
        while i < n:
            end = min(n, i + int(RATE * q.uniform(0.09, 0.26)))
            m = end - i
            if q.random() < 0.78:
                f = voice * q.uniform(0.85, 1.25) * (1 + 0.08 * np.sin(np.linspace(0, 3, m)))
                phase = np.cumsum(f) / RATE % 1
                x[q.integers(5), i:end] += (2 * phase - 1) * np.hanning(m) * q.uniform(0.4, 1)
            i = end + (int(RATE * q.uniform(0.2, 0.9)) if q.random() < 0.12 else 0)
        for k, (a, b) in enumerate(vowels):
            out += band(x[k], a * 0.85, a * 1.15) + 0.6 * band(x[k], b * 0.9, b * 1.1)
    return out / out.std()


def voices():
    """All spoken lines in their places, and a curve that is 1 while someone speaks."""
    out, speaking, last = np.zeros((2, N)), np.zeros(N), 0
    for start, scene in zip(STARTS, story.SCENES):
        for key, at in scene["lines"].items():
            sound, rate = sf.read(story.BUILD / "voices" / f"{key}.wav", dtype="float32")
            begin, seconds = start + at, story.voice_seconds(key)
            if begin <= last or begin + seconds >= start + scene["seconds"]:
                raise SystemExit(f'The line "{key}" does not fit in its scene. Change its time in story.py.')
            last = begin + seconds
            side = {"boy": 0.56, "shopkeeper": 0.58}.get(story.LINES[key]["speaker"], 0.5)
            k = int(begin * RATE)
            out[0, k : k + len(sound)] += sound * (1 - side) * 2
            out[1, k : k + len(sound)] += sound * side * 2
            speaking = np.maximum(speaking, between(begin - 0.3, begin + seconds + 0.4, 0.3))
    return out, speaking


def air():
    """Wind, the deep swell when the Kaaba grows, and the crowd."""
    crowds = [crowd(30, 14, seed) for seed in (3, 4)]
    far = 0.024 * (between(SHOP, NOISY, 2) + between(SORRY, AGAIN, 2)) + 0.013 * between(ASKS, SORRY)
    near = 0.085 * between(NOISY, ASKS, 1.2)
    grow = [(RISE + 1.4, RISE + 9, SHOP), (AGAIN + 0.2, AGAIN + 5.5, HOME)]
    day = 1 - smooth(HOME - 0.4, HOME + 0.6)
    gloom = between(SHOP + 15, SORRY + 10, 3)
    swell = sum(smooth(a, b) * (1 - 0.65 * smooth(b - 1, b + 2)) * (1 - smooth(e - 1, e)) for a, b, e in grow)
    rumble = 0.4 * sum(smooth(a, a + 3) * (1 - smooth(b - 1, b + 2)) for a, b, e in grow) + 0.12 * gloom
    out = []
    for ear in (0, 1):
        low, high, deep = (band(rng.normal(size=N), a, b) for a, b in ((120, 520), (600, 1900), (38, 95)))
        gusts = 0.55 + 0.45 * np.sin(t * 0.8 + ear * 0.7) * np.sin(t * 0.37 + 1)
        breeze = 0.12 * between(OPENING, SHOP, 2) * (0.6 + 0.4 * np.sin(t * 1.3 + ear))
        wind = low * (0.07 * gusts + breeze + 0.30 * swell + 0.07 * gloom) + high * (0.010 * gusts + 0.07 * swell)
        out.append(wind * (0.25 + 0.75 * day) + deep * rumble + np.resize(crowds[ear], N) * (far + near))
    return np.stack(out)


events = np.zeros((2, N))


def put(at, sound, loud=1.0, side=0.5):
    i = int(at * RATE)
    sound = sound[: N - i] * loud * 1.4
    events[0, i : i + len(sound)] += sound * (1 - side)
    events[1, i : i + len(sound)] += sound * side


def puff(seconds, low, high):
    n = int(seconds * RATE)
    return band(rng.normal(size=n + 400), low, high)[400:] * np.hanning(n)


def chirp(at, loud):
    pitch, side = pick.uniform(2600, 4300), pick.random()
    for k in range(pick.integers(2, 5)):
        u = np.arange(int(RATE * pick.uniform(0.05, 0.09))) / RATE
        put(
            at + k * 0.13,
            np.sin(2 * np.pi * (pitch * u + pick.uniform(-6000, 7000) * u * u)) * np.hanning(len(u)),
            loud,
            side,
        )


def steps(start, end, gap, loud=0.10):
    for at in np.arange(start, end, gap):
        put(at, puff(0.09, 300, 1500), loud)


def chime(pitch, seconds, parts=((1, 1), (2.0, 0.2))):
    u = np.arange(int(seconds * RATE)) / RATE
    return sum(a * np.sin(2 * np.pi * pitch * m * u) * np.exp(-u * (4 + m * 1.5) / seconds) for m, a in parts)


def small_sounds():
    birds = (
        (0.3, RISE - 0.5, 6),
        (RISE + 0.4, SHOP - 1, 7),
        (SHOP + 1, SHOP + 12, 3),
        (SORRY + 10, AGAIN - 1, 2),
        (AGAIN + 0.3, HOME - 1, 11),
    )
    for a, b, how_many in birds:
        for at in pick.uniform(a, b, how_many):
            chirp(at, 0.021 if at < RISE or at > AGAIN else 0.015)
    steps(0.3, 6.6, 0.43)
    steps(SHOP + 0.3, SHOP + 4.3, 0.36)
    steps(SHOP + 4.8, SHOP + 10, 0.42, 0.05)
    steps(SHOP + 20.5, SHOP + 24.3, 0.27)
    steps(SORRY + 0.3, SORRY + 3.4, 0.38)
    steps(NOISY + 1, ASKS - 1, 0.21, 0.07)
    for at in (6.4,):  # camel bell, far away
        put(at, chime(620, 0.7, ((1, 1), (2.76, 0.5), (5.4, 0.25))), 0.015, 0.8)
    put(SHOP + 10.3, puff(0.15, 500, 2500), 0.1)  # picking up the date
    for at in (16.8, 17.3, 17.8):  # eating it
        put(SHOP + at, puff(0.07, 900, 3500), 0.16)
    for k, pitch in enumerate((784, 988, 1175, 1568, 1976, 2349)):  # the light returns
        put(AGAIN + 0.6 + k * 0.22, chime(pitch, 2.2), 0.03, 0.3 + 0.08 * k)
    for at in np.arange(AGAIN + 1.0, AGAIN + 9.2, 0.95):  # the boy lands after each jump
        put(at, puff(0.1, 250, 1300), 0.09)
    for k, pitch in enumerate((988, 1318, 1568)):  # the heart is clean
        put(HOME + 18.6 + k * 0.2, chime(pitch, 2.4), 0.022, 0.4 + 0.1 * k)
    u = np.arange(int(0.045 * RATE)) / RATE
    for at in np.arange(HOME + 0.8, END - 1.5, 1.35):  # crickets at night
        for j in range(3):
            put(at + j * 0.07, np.sin(2 * np.pi * 4100 * u) * np.hanning(len(u)), 0.012, 0.15)


def make():
    speech, speaking = voices()
    background = air()
    small_sounds()
    n = int(1.6 * RATE)
    room = rng.normal(size=n) * np.exp(-np.arange(n) / RATE * 4)  # a soft echo
    room /= np.sqrt((room**2).sum())
    echo = lambda x: np.stack([fftconvolve(x[k], room)[:N] for k in (0, 1)])
    background = (background + events + 0.25 * echo(events)) * 1.5 * (1 - 0.55 * speaking)
    speech = speech + 0.05 * echo(speech)
    mix = (np.tanh(background) * 0.9 + speech * 1.15) * smooth(0, 1) * (1 - smooth(END - 1.6, END))
    loud = np.abs(mix)
    mix = np.where(loud > 0.8, np.sign(mix) * (0.8 + 0.18 * np.tanh((loud - 0.8) / 0.18)), mix)
    sf.write(story.BUILD / "sound.wav", np.clip(mix, -1, 1).T, RATE, subtype="PCM_16")


if __name__ == "__main__":
    make()
