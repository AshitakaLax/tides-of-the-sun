"""The synthesizer: some forty voices, a drum kit, an echo and the mixer that renders a Song.

Every channel plays one note at a time, like a channel of a 16-bit console, and a new note cuts
the old one. A song has at most eight channels, so no more than eight notes ever sound at once.
"""

from __future__ import annotations

import zlib
from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

import dsp
from dsp import RATE
from score import Note, Song

TOP = 14000.0  # no partials above this
SETTLE = 2.5  # seconds after which nothing of the last pass still rings


def seeded(*what: object) -> np.random.Generator:
    return np.random.Generator(np.random.PCG64(zlib.crc32(repr(what).encode())))


def times(n: int) -> np.ndarray:
    return np.arange(n) / RATE


def rise(n: int, seconds: float) -> np.ndarray:
    """A soft start from 0 to 1."""
    return 0.5 - 0.5 * np.cos(np.pi * np.minimum(times(n) / seconds, 1.0))


def decaying(freq: float, n: int, partials: list[tuple[float, float, float]]) -> np.ndarray:
    """Struck and plucked sounds: frequency ratio, strength, seconds to fall to 1/e."""
    t, out = times(n), np.zeros(n)
    for ratio, strength, fall in partials:
        if freq * ratio < TOP:
            out += strength * np.exp(-t / fall) * np.sin(2 * np.pi * freq * ratio * t)
    return out


def noise(n: int, *filters: dsp.Filter, seed: object) -> np.ndarray:
    return dsp.shaped(seeded(seed, n).standard_normal(n), *filters)


def bend(freq: float, n: int, depth: float, rate: float, delay: float,
         scoop: float = 0.0, scoop_time: float = 0.06) -> np.ndarray:
    """The angle of a tone with late vibrato and a small slide into the note, both in cents."""
    t = times(n)
    cents = depth * np.clip((t - delay) / 0.35, 0, 1) * np.sin(2 * np.pi * rate * t)
    cents -= scoop * np.exp(-t / scoop_time)
    return 2 * np.pi * np.cumsum(freq * 2 ** (cents / 1200)) / RATE


# --- voices with a pitch: (frequency, samples, velocity) -> sound -------------------------

def steel_pan(f: float, n: int, vel: float) -> np.ndarray:
    fall = 0.75 * (440 / f) ** 0.4
    body = decaying(f, n, [(1, 1, fall), (1.002, 0.25, fall * 0.8), (3.01, 0.2 * vel, fall * 0.35),
                           (4.02, 0.13 * vel, fall * 0.25), (5.1, 0.05 * vel, fall * 0.14),
                           (6.3, 0.03 * vel, fall * 0.1)])
    # The octave blooms just after the stroke, which makes the pan sing
    octave = decaying(f, n, [(2, 0.6, fall * 0.6), (1.996, 0.2, fall * 0.5)])
    return (body + octave * (1 - 0.6 * np.exp(-times(n) / 0.025))) * rise(n, 0.003)


def nylon_guitar(f: float, n: int, vel: float) -> np.ndarray:
    fall = 1.1 * (220 / f) ** 0.45
    partials = [(k * (1 + 4e-5 * k * k), abs(np.sin(np.pi * k * 0.19)) / k ** (1.75 - 0.3 * vel),
                 fall / (1 + 0.28 * (k - 1))) for k in range(1, 15)]
    finger = noise(n, dsp.band(1700, 0.8), seed="finger") * np.exp(-times(n) / 0.004)
    return decaying(f, n, partials) * rise(n, 0.002) + 0.06 * vel * finger


def marimba(f: float, n: int, vel: float) -> np.ndarray:
    fall = 0.42 * (440 / f) ** 0.7
    bar = decaying(f, n, [(1, 1, fall), (3.94, 0.26 * vel, fall * 0.22), (9.4, 0.07 * vel, 0.02)])
    mallet = noise(n, dsp.band(900, 0.9), seed="mallet") * np.exp(-times(n) / 0.006)
    return bar * rise(n, 0.002) + 0.08 * mallet


def plucked_bass(f: float, n: int, vel: float) -> np.ndarray:
    fall = 0.95 * (110 / f) ** 0.3
    partials = [(k, abs(np.sin(np.pi * k * 0.27)) / k ** (1.35 - 0.25 * vel),
                 fall / (1 + 0.3 * (k - 1))) for k in range(1, 13)]
    thumb = noise(n, dsp.band(700, 0.7), seed="thumb") * np.exp(-times(n) / 0.007)
    return decaying(f, n, partials) * rise(n, 0.003) + 0.1 * thumb


def _bowed(f: float, n: int, attack: float, dark: float) -> np.ndarray:
    out = np.zeros(n)
    for layer, cents in enumerate((-5.0, 0.0, 6.0)):
        start = seeded("bow", layer).uniform(0, 2 * np.pi, 16)
        angle = bend(f * 2 ** (cents / 1200), n, 5.0, 4.9 + 0.3 * layer, 0.25)
        for k in range(1, 15):
            if f * k < 8000:
                out += np.sin(k * angle + start[k]) / k ** 1.15 / (1 + (f * k / dark) ** 2)
    return out * rise(n, attack)


def strings(f: float, n: int, vel: float) -> np.ndarray:
    return _bowed(f, n, 0.14, 1300 + 900 * vel)


def fiddles(f: float, n: int, vel: float) -> np.ndarray:
    """The same section playing short, clear notes."""
    return _bowed(f, n, 0.03, 1900 + 1200 * vel) * (0.7 + 0.3 * np.exp(-times(n) / 0.12))


def _blown(f: float, n: int, strengths: tuple[float, ...], air: float, attack: float,
           vibrato: float) -> np.ndarray:
    angle = bend(f, n, vibrato, 4.9, 0.3, 18, 0.03)
    tone = np.zeros(n)
    for k, strength in enumerate(strengths, 1):
        if f * k < TOP:
            tone += strength * np.sin(k * angle)
    breath = noise(n, dsp.band(f * 2, 1.2), dsp.high(300), seed=("breath", round(f)))
    late = np.clip((times(n) - 0.3) / 0.35, 0, 1)
    sway = 1 + 0.07 * late * np.sin(2 * np.pi * 4.9 * times(n) + 1.0)
    chiff = 1 + 2.5 * np.exp(-times(n) / 0.035)
    return (tone * sway + air * chiff * breath) * rise(n, attack)


def flute(f: float, n: int, vel: float) -> np.ndarray:
    return _blown(f, n, (1, 0.34 * vel, 0.17 * vel, 0.05, 0.03), 0.10, 0.05, 9)


def whistle(f: float, n: int, vel: float) -> np.ndarray:
    return _blown(f, n, (1, 0.05 * vel, 0.02), 0.05, 0.035, 16)


def horn(f: float, n: int, vel: float) -> np.ndarray:
    angle = bend(f, n, 6.0, 4.6, 0.45, 30, 0.04)
    swell = rise(n, 0.075) * (0.82 + 0.18 * np.exp(-times(n) / 0.3))
    out = np.zeros(n)
    for k in range(1, 13):
        if f * k < 6000:
            strength = 1 / k ** 0.9 / (1 + (f * k / (900 + 700 * vel)) ** 2)
            # High partials arrive later, as when the player leans into the note
            out += strength * swell ** (1 + 0.4 * (k - 1)) * np.sin(k * angle)
    return out


def music_box(f: float, n: int, vel: float) -> np.ndarray:
    fall = 0.8 * (880 / f) ** 0.3
    comb = decaying(f, n, [(1, 1, fall), (2.01, 0.12, fall * 0.6), (5.4, 0.16 * vel, 0.12),
                           (8.9, 0.06 * vel, 0.05)])
    tick = noise(n, dsp.band(4200, 1.5), seed="comb") * np.exp(-times(n) / 0.002)
    return comb * rise(n, 0.0015) + 0.04 * tick


def drip(f: float, n: int, vel: float) -> np.ndarray:
    """A drop falling into a pool: a short bubble whose pitch jumps up."""
    t = times(n)
    slide = f * (1 + 0.498 * (1 - np.exp(-t / 0.018)))  # up a fifth, so it stays in key
    bubble = np.sin(2 * np.pi * np.cumsum(slide) / RATE) * np.exp(-t / 0.055)
    return bubble * rise(n, 0.002) + 0.12 * decaying(f * 2.7, n, [(1, 1, 0.02)])


def trumpet(f: float, n: int, vel: float) -> np.ndarray:
    angle = bend(f, n, 10.0, 5.3, 0.24, 40, 0.022)
    push = rise(n, 0.028) * (0.8 + 0.2 * np.exp(-times(n) / 0.16))
    out = np.zeros(n)
    for k in range(1, 25):
        if f * k < 9000:
            strength = 1 / k ** 0.6 / (1 + (f * k / (1500 + 1500 * vel)) ** 2.2)
            out += strength * push ** (1 + 0.3 * (k - 1)) * np.sin(k * angle)
    lips = noise(n, dsp.band(1800, 0.8), seed="lips") * np.exp(-times(n) / 0.012)
    return dsp.shaped(out, dsp.peak(1250, 1.1, 4.0)) + 0.12 * lips


def muted_trumpet(f: float, n: int, vel: float) -> np.ndarray:
    """A cork mute takes the body away and leaves a thin, nosy tone."""
    return dsp.shaped(trumpet(f, n, vel), dsp.high(620, 0.6), dsp.peak(1750, 2.2, 8.0), dsp.peak(3400, 2.0, 4.0))


def tres(f: float, n: int, vel: float) -> np.ndarray:
    """A small Cuban guitar with pairs of steel strings that are never quite in tune."""
    fall, partials = 0.85 * (330 / f) ** 0.4, []
    for detuned, weight in ((2 ** (-4 / 1200), 1.0), (2 ** (4.5 / 1200), 0.85)):
        partials += [(detuned * k * (1 + 5e-5 * k * k),
                      weight * abs(np.sin(np.pi * k * 0.14)) / k ** (1.2 - 0.25 * vel),
                      fall / (1 + 0.22 * (k - 1))) for k in range(1, 19)]
    pick = noise(n, dsp.band(3300, 0.9), seed="pick") * np.exp(-times(n) / 0.003)
    return decaying(f, n, partials) * rise(n, 0.0015) + 0.12 * vel * pick


def accordion(f: float, n: int, vel: float) -> np.ndarray:
    """Three reeds for each key, one a little low and one a little high, so the tone trembles."""
    out, t = np.zeros(n), times(n)
    for layer, (cents, level) in enumerate(((-8.0, 0.75), (0.0, 1.0), (9.0, 0.75))):
        reed, start = f * 2 ** (cents / 1200), seeded("reed", layer).uniform(0, 2 * np.pi, 24)
        for k in range(1, 23):
            if reed * k < 9000:
                strength = (1.0 if k % 2 else 0.75) / k ** 0.8 / (1 + (reed * k / (1900 + 1500 * vel)) ** 2)
                out += level * strength * np.sin(2 * np.pi * reed * k * t + start[k])
    bellows = 0.86 + 0.14 * np.clip(t / 0.25, 0, 1) + 0.12 * np.exp(-t / 0.05)
    air = noise(n, dsp.band(2400, 0.6), seed="bellows") * np.exp(-t / 0.03)
    return (dsp.shaped(out, dsp.peak(850, 1.0, 3.0)) * bellows + 0.08 * air) * rise(n, 0.022)


def solo_fiddle(f: float, n: int, vel: float) -> np.ndarray:
    """One fiddle: a slide into the note, a bite of the bow and the hollow wooden body."""
    start = seeded("one bow").uniform(0, 2 * np.pi, 26)
    angle = bend(f, n, 11.0, 5.7, 0.2, 38, 0.02)
    tone = np.zeros(n)
    for k in range(1, 25):
        if f * k < 9500:
            tone += np.sin(k * angle + start[k]) / k ** 0.95
    body = dsp.shaped(tone, dsp.peak(290, 2.0, 4.0), dsp.peak(480, 2.0, 4.0), dsp.peak(1150, 1.6, 3.0),
                      dsp.peak(2700, 1.2, 1.0 + 2.0 * vel), dsp.low(4600))
    hair = noise(n, dsp.band(2700, 0.7), dsp.high(900), seed="bow hair")
    bite = 0.7 + 0.3 * np.exp(-times(n) / 0.08)
    return (body * bite + hair * (0.05 + 0.3 * vel * np.exp(-times(n) / 0.016))) * rise(n, 0.016)


def clarinet(f: float, n: int, vel: float) -> np.ndarray:
    """A tube closed at one end sounds hollow: mostly odd partials."""
    return _blown(f, n, (1, 0.03, 0.52 * vel, 0.04, 0.3 * vel, 0.05, 0.17 * vel, 0.04, 0.09 * vel), 0.035, 0.04, 6)


def hand_bell(f: float, n: int, vel: float) -> np.ndarray:
    """A small brass bell, like the two in Tessa's hair."""
    fall = 0.7 * (1320 / f) ** 0.4
    metal = decaying(f, n, [(1, 1, fall), (1.004, 0.4, fall), (2.0, 0.35, fall * 0.6), (2.76, 0.3 * vel, fall * 0.4),
                            (5.4, 0.2 * vel, fall * 0.16), (8.2, 0.08 * vel, 0.03)])
    return metal * rise(n, 0.0012) + 0.05 * noise(n, dsp.band(5200, 1.2), seed="tongue") * np.exp(-times(n) / 0.002)


# Mistwood Isle: a hollow log, frogs, people who sing, a stone that hums, and Kate's band.

def log_drum(f: float, n: int, vel: float) -> np.ndarray:
    """A hollow log with a tongue cut into it: a dark, short tone and the knock of a soft stick."""
    fall = 0.27 * (150 / f) ** 0.5
    low = min(1.0, (150 / f) ** 0.7)  # a big log speaks with its overtones, or a phone could not play it
    tongue = decaying(f, n, [(1, 1, fall), (2.0, 0.25 + 0.4 * low, fall * 0.6),
                             (2.99, (0.25 + 0.4 * low) * vel, fall * 0.45),
                             (5.2, (0.1 + 0.4 * low) * vel, fall * 0.2), (8.1, 0.2 * low * vel, fall * 0.1)])
    stick = noise(n, dsp.band(640, 1.1), seed="log stick") * np.exp(-times(n) / 0.009)
    return tongue * rise(n, 0.002) + 0.22 * stick


def frog(f: float, n: int, vel: float) -> np.ndarray:
    """Low notes are a fat frog, whose throat rattles. High notes are the peep of a tree frog.

    A frog keeps to its own length, however long the note is written.
    """
    t = times(n)
    if f < 600:
        rattle = (0.5 + 0.5 * np.cos(2 * np.pi * np.cumsum(58 + 90 * t) / RATE)) ** 2.5
        turn = 2 * np.pi * np.cumsum(f * (1 - 0.14 * np.exp(-t / 0.025))) / RATE
        throat = np.sin(turn) + 0.55 * np.sin(2 * turn) + 0.4 * np.sin(3 * turn) + 0.16 * np.sin(5 * turn)
        return throat * rattle * rise(n, 0.012) / (1 + np.exp((t - 0.17) / 0.014))
    turn = 2 * np.pi * np.cumsum(f * (1 - 0.13 * np.exp(-t / 0.014))) / RATE
    return (np.sin(turn) + 0.1 * np.sin(2 * turn)) * rise(n, 0.012) / (1 + np.exp((t - 0.1) / 0.012))


Mouth = tuple[tuple[float, float, float], ...]  # the hollows of a mouth: frequency, narrowness, strength


def _sung(f: float, n: int, vel: float, who: str, mouth: Mouth, air: float, attack: float,
          vibrato: float) -> np.ndarray:
    """A voice: a buzz with the pitch of the note, shaped by the mouth, and never quite steady."""
    drift = dsp.shaped(seeded(who, round(f)).standard_normal(n + RATE), dsp.low(3.0))[RATE // 2:][:n]
    line = bend(f, n, vibrato, 5.1, 0.3, 45, 0.045) + 2 * np.pi * np.cumsum(f * 0.1 * drift) / RATE
    buzz = np.zeros(n)
    for k in range(1, 40):
        if f * k < 7000:
            buzz += np.sin(k * line + 0.7 * k * k) / k ** (1.45 - 0.2 * vel)
    breath = noise(n, dsp.band(2600, 0.6), seed=(who, "breath")) * (1 + 3 * np.exp(-times(n) / 0.05))
    shaped = sum(g * dsp.shaped(buzz + air * breath, dsp.band(at, q)) for at, q, g in mouth)
    swell = 0.86 + 0.14 * np.clip(times(n) / 0.3, 0, 1)
    return shaped * swell * rise(n, attack)


def hum(f: float, n: int, vel: float) -> np.ndarray:
    """Somebody hums with closed lips, so most of the sound comes through the nose."""
    return _sung(f, n, vel, "hum", ((270, 1.0, 1.0), (560, 1.6, 0.5), (1050, 3.0, 0.3), (2300, 3.0, 0.24)),
                 0.03, 0.055, 13)


def child_voice(f: float, n: int, vel: float) -> np.ndarray:
    return _sung(f, n, vel, "child", ((560, 1.5, 1.0), (1080, 2.6, 0.55), (3150, 4.0, 0.3), (4200, 4.0, 0.14)),
                 0.05, 0.06, 9)


def woman_voice(f: float, n: int, vel: float) -> np.ndarray:
    return _sung(f, n, vel, "woman", ((470, 1.5, 1.0), (900, 2.6, 0.6), (2750, 4.0, 0.26), (3600, 4.0, 0.12)),
                 0.035, 0.07, 17)


def man_voice(f: float, n: int, vel: float) -> np.ndarray:
    return _sung(f, n, vel, "man", ((410, 1.6, 1.0), (790, 2.8, 0.7), (2400, 4.0, 0.3), (3000, 4.0, 0.16)),
                 0.03, 0.07, 14)


def stone_hum(f: float, n: int, vel: float) -> np.ndarray:
    """Old cables in old stone still carry sunlight. A tone that comes and goes without an edge."""
    t, out = times(n), np.zeros(n)
    for cents, level in ((-3.5, 0.35), (1.0, 1.0)):
        base = f * 2 ** (cents / 1200)
        for k, strength in enumerate((1, 0.5, 0.3, 0.12, 0.1, 0.03, 0.04), 1):
            if f * k < 5000:
                slow = 1 + 0.35 * np.sin(2 * np.pi * (0.13 + 0.05 * k) * t + k + cents)
                out += level * strength * slow * np.sin(2 * np.pi * base * k * t + k * k)
    return out * rise(n, 1.5)


def tuba(f: float, n: int, vel: float) -> np.ndarray:
    angle = bend(f, n, 4.0, 4.4, 0.5, 50, 0.025)
    push = rise(n, 0.03) * (0.72 + 0.28 * np.exp(-times(n) / 0.14))
    out = np.zeros(n)
    for k in range(1, 18):
        if f * k < 4000:
            strength = 1 / k ** 0.55 / (1 + (f * k / (420 + 420 * vel)) ** 2)
            out += strength * push ** (1 + 0.25 * (k - 1)) * np.sin(k * angle)
    puff = noise(n, dsp.band(480, 0.8), seed="tuba") * np.exp(-times(n) / 0.016)
    return out + 0.14 * puff


def trombone(f: float, n: int, vel: float) -> np.ndarray:
    """The slide always arrives a little late."""
    angle = bend(f, n, 8.0, 5.0, 0.3, 130, 0.035)
    push = rise(n, 0.03) * (0.8 + 0.2 * np.exp(-times(n) / 0.18))
    out = np.zeros(n)
    for k in range(1, 25):
        if f * k < 8000:
            strength = 1 / k ** 0.55 / (1 + (f * k / (950 + 1150 * vel)) ** 2.2)
            out += strength * push ** (1 + 0.3 * (k - 1)) * np.sin(k * angle)
    return dsp.shaped(out, dsp.peak(620, 1.0, 3.0))


def kazoo(f: float, n: int, vel: float) -> np.ndarray:
    """A child sings into a tin pipe, and a bit of paper rattles along."""
    t = times(n)
    angle = bend(f, n, 24.0, 6.1, 0.16, 210, 0.03)
    voice = np.zeros(n)
    for k in range(1, 30):
        if f * k < 9500:
            voice += np.sin(k * angle + 0.4 * k * k) / k ** 0.35
    paper = np.tanh(0.55 * voice) * (0.82 + 0.18 * np.sin(2 * np.pi * 87 * t))
    paper += 0.16 * noise(n, dsp.band(3800, 0.8), seed="paper")
    tin = dsp.shaped(paper, dsp.high(480), dsp.peak(980, 1.6, 7.0), dsp.peak(2500, 1.8, 9.0), dsp.low(5200))
    return tin * rise(n, 0.018)


# Crownhaven Atoll: a brass band in a garden, glass that sings under a wet finger, a harp, low strings,
# and an old concertina.

def cornet(f: float, n: int, vel: float) -> np.ndarray:
    """Rounder than a trumpet, with the quick, wide shake that brass bands love."""
    angle = bend(f, n, 13.0, 5.6, 0.3, 32, 0.03)
    push = rise(n, 0.035) * (0.82 + 0.18 * np.exp(-times(n) / 0.2))
    out = np.zeros(n)
    for k in range(1, 21):
        if f * k < 8000:
            strength = 1 / k ** 0.72 / (1 + (f * k / (1050 + 1050 * vel)) ** 2.1)
            out += strength * push ** (1 + 0.32 * (k - 1)) * np.sin(k * angle)
    lips = noise(n, dsp.band(1500, 0.8), seed="cornet") * np.exp(-times(n) / 0.012)
    return dsp.shaped(out, dsp.peak(980, 1.0, 3.5)) + 0.08 * lips


def euphonium(f: float, n: int, vel: float) -> np.ndarray:
    """The tenor of the band, and the warmest voice in it."""
    angle = bend(f, n, 10.0, 5.1, 0.35, 45, 0.035)
    push = rise(n, 0.05) * (0.84 + 0.16 * np.exp(-times(n) / 0.25))
    out = np.zeros(n)
    for k in range(1, 19):
        if f * k < 5500:
            strength = 1 / k ** 0.7 / (1 + (f * k / (640 + 620 * vel)) ** 2)
            out += strength * push ** (1 + 0.3 * (k - 1)) * np.sin(k * angle)
    return dsp.shaped(out, dsp.peak(480, 0.9, 3.0))


def glass_harmonica(f: float, n: int, vel: float) -> np.ndarray:
    """A wet finger on the rim of a turning glass. The tone wakes slowly and trembles with the turning."""
    t = times(n)
    line = bend(f, n, 4.0, 4.3, 0.4)
    turning = 1 + 0.13 * np.sin(2 * np.pi * 4.3 * t + 0.6) * np.clip((t - 0.1) / 0.4, 0, 1)
    tone = np.sin(line) * turning
    for k, strength, late in ((2, 0.24 * vel, 0.09), (3, 0.13 * vel, 0.14), (4, 0.05, 0.18), (5, 0.025, 0.2)):
        if f * k < TOP:
            tone += strength * rise(n, late) * np.sin(k * line + k) * (2 - turning)
    finger = noise(n, dsp.band(min(f * 2.3, 6000), 2.5), seed=("wet finger", round(f)))
    return (tone + finger * (0.02 + 0.1 * np.exp(-t / 0.05))) * rise(n, 0.075)


def glass_bell(f: float, n: int, vel: float) -> np.ndarray:
    """A thin glass, struck. Its overtones lie as in a wine glass, not as in a string."""
    fall = 0.62 * (1320 / f) ** 0.45
    glass = decaying(f, n, [(1, 1, fall), (1.003, 0.3, fall * 1.1), (2.32, 0.26 * vel, fall * 0.4), (4.25, 0.17 * vel, fall * 0.17),
                            (6.63, 0.07 * vel, 0.04)])
    return glass * rise(n, 0.0012) + 0.05 * noise(n, dsp.band(6200, 1.4), seed="glass stick") * np.exp(-times(n) / 0.0018)


def harp(f: float, n: int, vel: float) -> np.ndarray:
    """A gut string, plucked near its middle, in a big soft body."""
    fall = 1.35 * (220 / f) ** 0.5
    partials = [(k * (1 + 2e-5 * k * k), abs(np.sin(np.pi * k * 0.38)) / k ** (1.6 - 0.35 * vel),
                 fall / (1 + 0.35 * (k - 1))) for k in range(1, 17)]
    finger = noise(n, dsp.band(950, 0.8), seed="harp finger") * np.exp(-times(n) / 0.005)
    body = dsp.shaped(decaying(f, n, partials), dsp.peak(240, 0.9, 2.5))
    return body * rise(n, 0.0025) + 0.05 * finger


def low_strings(f: float, n: int, vel: float) -> np.ndarray:
    """Cellos and basses, slowly. Every note swells a little and sinks again, like somebody who breathes."""
    out, t = np.zeros(n), times(n)
    for layer, cents in enumerate((-4.0, 0.0, 5.0)):
        start = seeded("low bow", layer).uniform(0, 2 * np.pi, 60)
        angle = bend(f * 2 ** (cents / 1200), n, 5.0, 4.0 + 0.25 * layer, 0.6)
        for k in range(1, 50):
            if f * k < 3200:
                out += np.sin(k * angle + start[k]) / k ** 0.85 / (1 + (f * k / (820 + 480 * vel)) ** 2)
    hair = noise(n, dsp.band(1100, 0.7), dsp.low(2400), seed="low hair")
    breath = 0.72 + 0.28 * np.sin(np.pi * np.minimum(t / (n / RATE), 1.0) ** 0.7)
    body = dsp.shaped(out, dsp.peak(410, 1.2, 4.0), dsp.peak(760, 1.2, 3.0))
    return (body + 0.08 * hair) * breath * rise(n, 0.28)


def concertina(f: float, n: int, vel: float) -> np.ndarray:
    """One steel reed for each button, hollow and a little nosy. The bellows push and give way."""
    t, out = times(n), np.zeros(n)
    start = seeded("steel reed").uniform(0, 2 * np.pi, 28)
    for k in range(1, 27):
        if f * k < 7500:
            strength = (1.0 if k % 2 else 0.42) / k ** 0.75 / (1 + (f * k / (1700 + 1300 * vel)) ** 2)
            out += strength * np.sin(2 * np.pi * f * k * t + start[k])
    bellows = (0.8 + 0.2 * np.clip(t / 0.18, 0, 1)) * (1 + 0.05 * np.sin(2 * np.pi * 3.1 * t))
    return dsp.shaped(out, dsp.peak(1150, 1.2, 4.0)) * bellows * rise(n, 0.03)


# Starlight Shoals: one cello, a music box that lies at the bottom of the sea, and somebody who breathes.

def cello(f: float, n: int, vel: float) -> np.ndarray:
    """One cello, close by. The finger slides into the note, and the vibrato comes when the note has settled."""
    start = seeded("one cello").uniform(0, 2 * np.pi, 48)
    angle = bend(f, n, 12.0, 5.1, 0.28, 28, 0.035)
    tone = np.zeros(n)
    for k in range(1, 46):
        if f * k < 6500:
            tone += np.sin(k * angle + start[k]) / k ** 0.9 / (1 + (f * k / (1350 + 950 * vel)) ** 2)
    body = dsp.shaped(tone, dsp.peak(120, 1.2, 2.0), dsp.peak(235, 1.6, 3.5), dsp.peak(440, 1.5, 3.0),
                      dsp.peak(1000, 1.3, 3.0), dsp.low(4300))
    hair = noise(n, dsp.band(1500, 0.7), dsp.high(500), seed="cello hair")
    swell = 0.8 + 0.2 * np.clip(times(n) / 0.4, 0, 1)
    return (body * swell + hair * (0.03 + 0.14 * vel * np.exp(-times(n) / 0.03))) * rise(n, 0.05)


def sunken_box(f: float, n: int, vel: float) -> np.ndarray:
    """A music box under water: the comb still rings, longer than in air, but its ticks do not reach us."""
    fall = 1.35 * (660 / f) ** 0.3
    comb = decaying(f, n, [(1, 1, fall), (1.0025, 0.45, fall * 1.1), (2.01, 0.26, fall * 0.55), (3.02, 0.12, fall * 0.3),
                           (5.4, 0.07 * vel, 0.1)])
    return comb * rise(n, 0.01)


def breath(f: float, n: int, vel: float) -> np.ndarray:
    """A chord that breathes in and out: a soft tone, and the air around it."""
    t, tone = times(n), np.zeros(n)
    x = np.minimum(t / (n / RATE), 1.0)
    for layer, cents in enumerate((-6.0, 6.0)):
        line = bend(f * 2 ** (cents / 1200), n, 4.0, 0.7 + 0.2 * layer, 0.0)
        for k, strength in enumerate((1, 0.5, 0.34, 0.2, 0.12, 0.07), 1):
            if f * k < 4000:
                tone += strength * np.sin(k * line + k * k + 2 * layer)
    air = noise(n, dsp.band(min(f * 3, 1500), 2.0), dsp.low(2400), seed=("breath pad", round(f)))
    return (tone + 0.8 * air * np.sin(np.pi * x) ** 2) * (0.15 + 0.85 * np.sin(np.pi * x ** 0.75) ** 1.2) * rise(n, 0.35)


@dataclass(frozen=True)
class Voice:
    make: Callable[[float, int, float], np.ndarray]
    release: float  # seconds to fall to 1/e after the note ends


VOICES = {
    "steel_pan": Voice(steel_pan, 0.22), "nylon_guitar": Voice(nylon_guitar, 0.15),
    "marimba": Voice(marimba, 0.25), "plucked_bass": Voice(plucked_bass, 0.07),
    "strings": Voice(strings, 0.16), "fiddles": Voice(fiddles, 0.07),
    "flute": Voice(flute, 0.07), "whistle": Voice(whistle, 0.06), "horn": Voice(horn, 0.09),
    "music_box": Voice(music_box, 0.35), "drip": Voice(drip, 0.2),
    "trumpet": Voice(trumpet, 0.05), "muted_trumpet": Voice(muted_trumpet, 0.05), "tres": Voice(tres, 0.11),
    "accordion": Voice(accordion, 0.045), "solo_fiddle": Voice(solo_fiddle, 0.06),
    "clarinet": Voice(clarinet, 0.06), "hand_bell": Voice(hand_bell, 0.4),
    "log_drum": Voice(log_drum, 0.12), "frog": Voice(frog, 0.05), "hum": Voice(hum, 0.09),
    "child_voice": Voice(child_voice, 0.1), "woman_voice": Voice(woman_voice, 0.11),
    "man_voice": Voice(man_voice, 0.11), "stone_hum": Voice(stone_hum, 0.9), "tuba": Voice(tuba, 0.06),
    "trombone": Voice(trombone, 0.05), "kazoo": Voice(kazoo, 0.03),
    "cornet": Voice(cornet, 0.06), "euphonium": Voice(euphonium, 0.08), "glass_harmonica": Voice(glass_harmonica, 0.3),
    "glass_bell": Voice(glass_bell, 0.4), "harp": Voice(harp, 0.45), "low_strings": Voice(low_strings, 0.3),
    "concertina": Voice(concertina, 0.05),
    "cello": Voice(cello, 0.13), "sunken_box": Voice(sunken_box, 0.7), "breath": Voice(breath, 0.35),
}


# --- drums: samples -> sound --------------------------------------------------------------

def _skin(n: int, f: float, fall: float, drop: float, slap: float, slap_at: float) -> np.ndarray:
    """A drum head: a tone that sinks a little, two overtones and the hand."""
    t = times(n)
    angle = 2 * np.pi * np.cumsum(f * (1 + drop * np.exp(-t / 0.03))) / RATE
    head = np.sin(angle) * np.exp(-t / fall)
    head += 0.4 * np.sin(1.59 * angle) * np.exp(-t / (fall * 0.45))
    head += 0.22 * np.sin(2.3 * angle) * np.exp(-t / (fall * 0.3))
    hand = noise(n, dsp.band(slap_at, 0.8), seed=("hand", f)) * np.exp(-t / 0.009)
    return head * rise(n, 0.002) + slap * hand


def _rattle(n: int, f: float, attack: float, fall: float) -> np.ndarray:
    late = np.maximum(times(n) - attack, 0)
    return noise(n, dsp.band(f, 0.9), dsp.high(f / 2), seed=("rattle", f)) \
        * rise(n, attack) * np.exp(-late / fall)


def _boom(n: int) -> np.ndarray:
    """The upper head keeps the drum audible on a phone speaker."""
    return _skin(n, 62, 0.3, 0.7, 0.9, 420) + 0.5 * _skin(n, 124, 0.1, 0.4, 0, 400)


def _snare(n: int) -> np.ndarray:
    return 0.6 * _skin(n, 188, 0.07, 0.15, 0.8, 1800) + 1.1 * _rattle(n, 3300, 0.001, 0.075)


def _clap(n: int) -> np.ndarray:
    second = np.zeros(n)
    second[480:] = _rattle(n, 1700, 0.001, 0.012)[:-480]
    return _rattle(n, 1500, 0.001, 0.05) + 0.8 * second


def _clank(n: int) -> np.ndarray:
    """Old machinery: a struck iron plate."""
    plate = decaying(410, n, [(1, 1, 0.16), (1.73, 0.8, 0.12), (2.41, 0.7, 0.2), (3.17, 0.5, 0.09),
                              (4.6, 0.4, 0.06), (6.13, 0.25, 0.04)])
    return plate * rise(n, 0.001) + 0.8 * _rattle(n, 3200, 0.001, 0.02)


def _block(n: int) -> np.ndarray:
    return decaying(820, n, [(1, 1, 0.035), (1.52, 0.7, 0.025), (2.7, 0.3, 0.01)])


def _tick(n: int) -> np.ndarray:
    return decaying(1900, n, [(1, 1, 0.012), (1.47, 0.6, 0.01)]) + 0.3 * _rattle(n, 5000, 0.001, 0.004)


def _crash(n: int) -> np.ndarray:
    return _rattle(n, 5200, 0.002, 0.45) + 0.5 * _rattle(n, 2900, 0.004, 0.25)


def _clock(n: int, f: float, case: float) -> np.ndarray:
    """One beat of a wall clock: a pallet falls on a tooth, and the wooden case answers."""
    tooth = decaying(f, n, [(1, 1, 0.012), (1.53, 0.7, 0.008), (2.31, 0.4, 0.005)])
    box = decaying(case, n, [(1, 1, 0.03), (2.2, 0.5, 0.018)])
    return tooth * rise(n, 0.0005) + 0.7 * box * rise(n, 0.002) + 0.2 * _rattle(n, 4600, 0.001, 0.004)


def _clave(n: int) -> np.ndarray:
    return decaying(2480, n, [(1, 1, 0.032), (1.006, 0.5, 0.03), (2.7, 0.15, 0.008)]) * rise(n, 0.0006)


def _cowbell(n: int, fall: float) -> np.ndarray:
    side = decaying(587, n, [(1, 1, fall), (1.503, 0.95, fall * 0.8), (2.71, 0.45, fall * 0.45),
                             (3.9, 0.35, fall * 0.3), (5.6, 0.2, fall * 0.2)])
    return side * rise(n, 0.001) + 0.3 * _rattle(n, 3000, 0.001, 0.006)


def _foot(n: int) -> np.ndarray:
    """A boot on a pub floor."""
    return _skin(n, 88, 0.07, 0.35, 0.7, 520) + 0.35 * _skin(n, 205, 0.04, 0.1, 0, 400)


def _claps(n: int) -> np.ndarray:
    """Three people clap, not quite together."""
    out = np.zeros(n)
    for late, f, level in ((0, 1350, 1.0), (350, 1750, 0.8), (820, 1150, 0.7)):
        out[late:] += level * _rattle(n, f, 0.001, 0.032)[:n - late]
    return out


def _cog(n: int, f: float, fall: float) -> np.ndarray:
    """An iron tooth drops into its gap: a dull knock, then a little ring."""
    iron = decaying(f * 4.3, n, [(1, 1, fall), (1.47, 0.7, fall * 0.8), (2.09, 0.5, fall * 0.5),
                                 (3.4, 0.25, fall * 0.25)])
    return _skin(n, f, fall * 0.6, 0.25, 0.8, f * 5) + 0.45 * iron * rise(n, 0.001)


def _ratchet(n: int) -> np.ndarray:
    """A catch slides over three teeth."""
    out = np.zeros(n)
    for i in range(3):
        at = i * RATE // 24
        if at < n:
            out[at:] += (0.6 + 0.2 * i) * _clock(n - at, 1700 + 160 * i, 520)
    return out


def _steam(n: int) -> np.ndarray:
    return _rattle(n, 4300, 0.05, 0.16) + 0.4 * _rattle(n, 2000, 0.03, 0.1)


def _tom(n: int, f: float, fall: float) -> np.ndarray:
    """A big tom, hit by somebody small who means it. The upper head keeps it audible on a phone."""
    return _skin(n, f, fall, 0.35, 0.9, f * 5) + 0.5 * _skin(n, f * 2, fall * 0.4, 0.2, 0, 400)


def _gull(n: int) -> np.ndarray:
    """Three cries of a gull. Songs keep it far away."""
    out = np.zeros(n)
    for at, seconds, high in ((0.0, 0.34, 1.0), (0.42, 0.3, 0.94), (0.78, 0.42, 0.88)):
        first, size = int(at * RATE), int(seconds * RATE)
        if first + size > n:
            break
        x = np.linspace(0, 1, size)
        cry = high * (980 + 620 * np.sin(np.pi * np.minimum(x * 1.7, 1) ** 0.7) - 120 * x)
        angle = 2 * np.pi * np.cumsum(cry) / RATE
        throat = sum(np.sin(k * angle) / k ** 0.7 for k in range(1, 6))
        out[first:first + size] += throat * np.sin(np.pi * x) ** 0.6 * (1 - 0.4 * x)
    return dsp.shaped(out, dsp.band(2100, 0.7))


def _wash(n: int) -> np.ndarray:
    """A small wave under a pier."""
    x = np.linspace(0, 1, n)
    return noise(n, dsp.band(700, 0.5), dsp.low(2600), seed="pier") * np.sin(np.pi * x ** 0.6) ** 2


def _gear(n: int, f: float, fall: float) -> np.ndarray:
    """A brass wheel no bigger than a coin: one tooth, and the thin ring of the plate behind it."""
    plate = decaying(f, n, [(1, 1, fall), (1.41, 0.6, fall * 0.7), (2.23, 0.35, fall * 0.4)])
    return plate * rise(n, 0.0005) + 0.25 * _rattle(n, 5600, 0.0006, 0.003)


def _spring(n: int) -> np.ndarray:
    """A coil jumps out of its place and shivers."""
    t = times(n)
    turn = 2 * np.pi * np.cumsum(640 * (1 + 0.5 * np.exp(-t / 0.05)) * (1 + 0.09 * np.sin(2 * np.pi * 27 * t))) / RATE
    return (np.sin(turn) + 0.5 * np.sin(2.7 * turn) + 0.3 * np.sin(4.1 * turn)) * np.exp(-t / 0.09) * rise(n, 0.001)


def _ping(n: int) -> np.ndarray:
    """The little bell of a kitchen timer."""
    return decaying(2489, n, [(1, 1, 0.24), (1.003, 0.5, 0.22), (2.41, 0.4, 0.09), (4.1, 0.2, 0.03)]) * rise(n, 0.0006)


def _pulley(n: int) -> np.ndarray:
    """A small wheel runs over a rope: its spokes click, faster and faster, and it sings a little."""
    out, at, gap = np.zeros(n), 0.0, 0.03
    while int(at * RATE) < min(n, RATE * 3 // 10):
        first = int(at * RATE)
        out[first:] += (0.35 + 1.4 * at) * _gear(n - first, 1750 + 1500 * at, 0.012)
        at, gap = at + gap, max(gap * 0.93, 0.013)
    return out / (1 + np.exp((times(n) - 0.29) / 0.012))


def _deep(n: int) -> np.ndarray:
    """A slow pulse from far below, like a heart. Its overtones keep it audible on a phone."""
    t = times(n)
    turn = 2 * np.pi * np.cumsum(73.4 * (1 + 0.25 * np.exp(-t / 0.05))) / RATE
    tone = sum(level * np.sin(k * turn) * np.exp(-t / fall)
               for k, level, fall in ((1, 1, 0.38), (2, 0.6, 0.3), (3, 0.4, 0.22), (5, 0.12, 0.1)))
    return tone * rise(n, 0.022)


def _bubbles(n: int) -> np.ndarray:
    """A few bubbles on their way up."""
    out, hand = np.zeros(n), seeded("bubbles")
    for i in range(6):
        first, m = int((0.11 * i + hand.uniform(0, 0.05)) * RATE), int(hand.uniform(0.05, 0.09) * RATE)
        if first + m > n:
            break
        f = hand.uniform(420, 760) * (1 + 0.05 * i)
        x = np.linspace(0, 1, m)
        out[first:first + m] += hand.uniform(0.4, 1) * np.sin(2 * np.pi * np.cumsum(f * (1 + 0.6 * x)) / RATE) * np.sin(np.pi * x) ** 2
    return out


DRUMS: dict[str, Callable[[int], np.ndarray]] = {
    "low": lambda n: _skin(n, 98, 0.26, 0.10, 0.35, 900),
    "open": lambda n: _skin(n, 196, 0.17, 0.05, 0.4, 1500),
    "tap": lambda n: 0.7 * _skin(n, 236, 0.04, 0.03, 0.5, 1900),
    "slap": lambda n: _skin(n, 310, 0.06, 0.03, 1.5, 2300),
    "shake": lambda n: _rattle(n, 6000, 0.018, 0.03),
    "brush": lambda n: _rattle(n, 4800, 0.03, 0.03),
    "boom": _boom, "snare": _snare, "clap": _clap, "clank": _clank, "block": _block,
    "tick": _tick, "crash": _crash,
    "clock_tick": lambda n: _clock(n, 2750, 610), "clock_tock": lambda n: _clock(n, 2050, 455),
    "clave": _clave, "cowbell": lambda n: _cowbell(n, 0.09), "cowbell_short": lambda n: 0.7 * _cowbell(n, 0.03),
    "foot": _foot, "claps": _claps, "ratchet": _ratchet, "steam": _steam, "gull": _gull, "wash": _wash,
    "cog": lambda n: _cog(n, 104, 0.16), "cog_small": lambda n: 0.8 * _cog(n, 236, 0.07),
    "tom_big": lambda n: _tom(n, 87, 0.3), "tom": lambda n: _tom(n, 117, 0.24),
    "tom_small": lambda n: _tom(n, 175, 0.18),
    "gear": lambda n: _gear(n, 3100, 0.018), "gear_low": lambda n: _gear(n, 2150, 0.026), "spring": _spring, "ping": _ping,
    "pulley": _pulley, "deep": _deep, "bubbles": _bubbles,
    "block_high": lambda n: decaying(1290, n, [(1, 1, 0.028), (1.49, 0.6, 0.02), (2.6, 0.3, 0.008)]),
}


# --- the mixer ----------------------------------------------------------------------------

@lru_cache(maxsize=4096)
def _sound(voice: str, drum: str, pitch: float, held: int, velocity: float) -> np.ndarray:
    if voice == "drums":
        n = min(held + RATE // 5, RATE * 3 // 2)
        out, fade = DRUMS[drum](n), min(n, RATE // 20)
    else:
        kind = VOICES[voice]
        n, fade = held + int(kind.release * 5 * RATE), RATE // 50
        out = kind.make(440 * 2 ** ((pitch - 69) / 12), n, min(velocity, 1.3))
        out[held:] *= np.exp(-times(n - held) / kind.release)
    out[-fade:] *= np.linspace(1, 0, fade)
    return out * velocity


def play(song: Song, name: str, body: int, total: int) -> np.ndarray:
    """One channel, mono. A looping body starts again until `total` samples are full."""
    channel, starts = song.channels[name], []
    missed: dict[Note, float] = {}
    for note in song.notes.get(name, []):
        first = round(song.seconds(note.start) * RATE)
        held = round(song.seconds(note.start + note.length) * RATE) - first
        if channel.loose or channel.wander:  # the same note comes the same way in every pass
            hand = seeded(song.name, name, str(note.start))
            first = max(first + round(hand.uniform(-0.25, 1) * channel.loose * RATE), 0)
            missed[note] = round(hand.uniform(-1, 1) * channel.wander)
        starts.append((first, held, note))
        if song.loops and note.start >= song.intro and first + body < total:
            starts.append((first + body, held, note))
    starts.sort(key=lambda s: s[0])
    out = np.zeros(total)
    cut = RATE // 100  # a new note fades the old one out in 10 ms
    for i, (first, held, note) in enumerate(starts):
        pitch = note.pitch + song.key if note.pitch else 0
        if note.pitch and (channel.cents or channel.wander):
            pitch += (channel.cents + missed.get(note, 0.0)) / 100
        sound = _sound(channel.voice, note.drum, pitch, held, round(note.velocity, 3))
        end = min(starts[i + 1][0] + cut if i + 1 < len(starts) else total, total)
        size = min(len(sound), end - first)
        piece = sound[:size].copy()
        if size < len(sound):
            tail = min(cut, size)
            piece[-tail:] *= np.linspace(1, 0, tail)
        out[first:first + size] += piece
    return out


def echoed(send: np.ndarray, delay: float, feedback: float = 0.42) -> np.ndarray:
    """A short echo that jumps from side to side and gets duller each time."""
    n = len(send)
    size = dsp.fft_size(n + RATE * 2)
    bins = np.fft.rfftfreq(size, 1 / RATE)
    once = feedback * dsp.response((dsp.low(3400), dsp.high(180)), bins) \
        * np.exp(-2j * np.pi * bins * delay)
    same, across = np.zeros(len(bins), complex), np.zeros(len(bins), complex)
    power = np.ones(len(bins), complex)
    for k in range(1, 7):
        power = power * once
        if k % 2:
            across += power
        else:
            same += power
    left, right = np.fft.rfft(send[:, 0], size), np.fft.rfft(send[:, 1], size)
    return np.stack([np.fft.irfft(left * same + right * across, size)[:n],
                     np.fft.irfft(right * same + left * across, size)[:n]], axis=1)


def roomed(send: np.ndarray, seconds: float) -> np.ndarray:
    """A room around the players. `seconds` is the time in which it falls by 60 dB."""
    n, size = int(seconds * 1.1 * RATE), dsp.fft_size(len(send) + RATE * 3)
    fades = np.exp(-6.9 * times(n) / seconds) * rise(n, 0.012) * np.minimum(1, (n - np.arange(n)) / (0.1 * n))
    walls = np.stack([noise(n, dsp.low(3000), dsp.high(250), seed=("wall", side)) * fades for side in range(2)], axis=1)
    walls /= np.sqrt((walls ** 2).sum(axis=0))
    both = np.fft.rfft(send, size, axis=0) * np.fft.rfft(walls, size, axis=0)
    return np.fft.irfft(both, size, axis=0)[:len(send)]


CYLINDER_TURN = 60 / 160  # seconds: a wax cylinder makes 160 turns a minute
CYLINDER_NOISE = -25.0  # dB, the wear of the wax against the music


def through_horn(x: np.ndarray) -> np.ndarray:
    """A small tin horn: no bottom, no top, and a nose in the middle."""
    x = np.tanh(1.3 * x / np.abs(x).max())
    return dsp.shaped(x, dsp.high(360), dsp.high(300), dsp.peak(870, 1.6, 6.0), dsp.peak(1900, 2.0, 5.0),
                      dsp.low(3300), dsp.low(3600))


def wax(n: int, turns: int, seed: str) -> np.ndarray:
    """What a needle finds on old wax: a faint hiss, dust, and one scratch that comes round with every turn.

    `n` samples hold `turns` turns, and the end runs on into the start.
    """
    rng = seeded("wax", seed, n)
    hiss = dsp.shaped(rng.standard_normal(n), dsp.band(2300, 0.6), wrap=True)
    out = 0.5 * hiss / hiss.std()
    specks = [(int(rng.integers(0, n)), 5 * rng.pareto(2.6)) for _ in range(9 * turns)]
    specks += [(int((i + 0.31) * n / turns), rng.uniform(5, 9)) for i in range(turns)]
    m = RATE // 160
    for at, level in specks:
        speck = min(level, 14) * np.sin(2 * np.pi * rng.uniform(900, 2600) * times(m)) * np.exp(-times(m) / 0.0011)
        np.add.at(out, (at + np.arange(m)) % n, speck)
    return dsp.shaped(out, dsp.high(420), dsp.low(3600), wrap=True)


def on_cylinder(mix: np.ndarray, head: int, body: int) -> np.ndarray:
    """Plays a mix from an old cylinder. The speed wavers and the wax repeats with the loop, so it stays seamless."""
    turns = round(body / RATE / CYLINDER_TURN)
    around = 2 * np.pi * (np.arange(len(mix)) - head) / body
    drift = max(round(body / RATE * 0.37), 1)
    late = 0.00016 * np.sin(turns * around) + 0.0009 * np.sin(drift * around + 1.0)
    mono = np.interp(np.arange(len(mix)) - late * RATE, np.arange(len(mix)), mix.mean(axis=1))
    out = through_horn(mono)
    worn = wax(body, turns, "cylinder")
    worn *= dsp.db(dsp.lufs(out) + CYLINDER_NOISE - dsp.lufs(worn))
    out = dsp.shaped(out + worn[(np.arange(len(out)) - head) % body], dsp.low(4600), dsp.low(5000))
    return np.stack([out, out], axis=1)


def through_water(mix: np.ndarray, head: int, body: int) -> np.ndarray:
    """Everything as one hears it from inside the sea: no edges, a soft hollow in the middle, and it all sways a
    little, on each side in its own way. The swaying repeats with the loop, so the loop stays seamless."""
    around = 2 * np.pi * (np.arange(len(mix)) - head) / body
    slow, slower = max(round(body / RATE * 0.31), 1), max(round(body / RATE * 0.11), 1)
    out = np.zeros_like(mix)
    for side in range(2):
        late = 0.0007 * np.sin(slow * around + 1.9 * side) + 0.0016 * np.sin(slower * around + 0.8 * side)
        out[:, side] = np.interp(np.arange(len(mix)) - late * RATE, np.arange(len(mix)), mix[:, side])
    return dsp.shaped(out, dsp.peak(520, 0.7, 3.0), dsp.low(1500, 0.6), dsp.low(2300, 0.6))


def render(song: Song) -> tuple[np.ndarray, int]:
    """The finished stereo sound, and the sample where the loop starts."""
    assert len(song.channels) <= 8, f"{song.name} has more than eight channels"
    whole = round(song.seconds(song.length) * RATE)
    head = round(song.seconds(song.intro) * RATE)
    body = whole - head
    loop_start, end = 0, whole + int(SETTLE * RATE)
    if song.loops:
        # The file runs on into the second pass until the first pass has died away, and jumps
        # back to the same moment in the first pass. The seam sits just before a bar line.
        bar = song.beats * 60 / song.bpm
        loop_start = head + round((int(np.ceil(SETTLE / bar)) + song.seam) * bar * RATE) - RATE // 40
        end = loop_start + body
    total = end + RATE  # the limiter must see past the seam
    dry, send = np.zeros((total, 2)), np.zeros((total, 2))
    for name, channel in song.channels.items():
        stem = play(song, name, body, total)
        # Levels go by measured loudness, so it does not matter how strong a voice is
        stem *= dsp.db(-24 + channel.level - dsp.lufs(stem[:end]))
        angle = (channel.pan + 1) * np.pi / 4
        sides = np.outer(stem, [np.cos(angle), np.sin(angle)])
        dry += sides
        send += sides * channel.echo
    wet = echoed(send, song.echo_time)
    if song.room:
        wet = wet + 0.6 * roomed(send, song.room)
    # A little presence, then the soft top of an old console
    mix = dsp.shaped(dry + wet, dsp.high(35), dsp.peak(4200, 0.6, 5.0),
                     dsp.low(11000))
    if song.cylinder:
        mix = on_cylinder(mix, head, body)
    if song.sunken:
        mix = through_water(mix, head, body)
    if not song.loops:
        mix = mix[:end]
        mix[-RATE:] *= np.linspace(1, 0, RATE)[:, None] ** 2
    return dsp.leveled(mix, dsp.MUSIC_LOUDNESS)[:end], loop_start
