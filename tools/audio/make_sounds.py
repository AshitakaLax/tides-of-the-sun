"""Makes every sound effect: assets/sounds/*.ogg, and assets/sounds/loops.json for the loops.

    python tools/audio/make_sounds.py                every sound
    python tools/audio/make_sounds.py coin kitten    only these; the others stay as they are

Each function below is one sound, named like its file. Tuned effects use the notes of D major,
the home key of the game, so that they sit inside most of the music.
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import dsp
import synth
from dsp import RATE
from motifs import KINGS_REFRAIN
from score import pitch, tune
from synth import decaying, noise, rise, seeded, times


def size(seconds: float) -> int:
    return round(seconds * RATE)


def hz(name: str) -> float:
    return 440 * 2 ** ((pitch(name) - 69) / 12)


def fall(n: int, seconds: float) -> np.ndarray:
    return np.exp(-times(n) / seconds)


def hump(n: int, top: float = 0.5) -> np.ndarray:
    """Rises to 1 at the fraction `top` of the length and sinks back to 0."""
    x = np.linspace(0, 1, n)
    return np.sin(np.pi * np.where(x < top, x / top / 2, 0.5 + (x - top) / (1 - top) / 2)) ** 2


def closing(n: int) -> np.ndarray:
    """Fades the last part, so that a layer never stops with a click."""
    return np.minimum(1, (n - np.arange(n)) / (0.3 * n))


def curve(n: int, *points: float) -> np.ndarray:
    """A smooth line through evenly spaced values."""
    at = np.linspace(0, len(points) - 1, n)
    low = np.minimum(at.astype(int), len(points) - 2)
    part = 0.5 - 0.5 * np.cos(np.pi * (at - low))
    values = np.array(points, dtype=float)
    return values[low] + (values[low + 1] - values[low]) * part


def angle(freq: np.ndarray) -> np.ndarray:
    return 2 * np.pi * np.cumsum(freq) / RATE


def glide(n: int, *freqs: float) -> np.ndarray:
    return np.sin(angle(curve(n, *freqs)))


def mix(*parts: tuple[float, np.ndarray]) -> np.ndarray:
    """Lays sounds over each other. Each part is (start in seconds, sound)."""
    out = np.zeros(max(size(at) + len(sound) for at, sound in parts))
    for at, sound in parts:
        out[size(at):size(at) + len(sound)] += sound
    return out


def strike(voice: str, note: str, seconds: float, strength: float = 1.0) -> np.ndarray:
    """One note of a voice of the synthesizer, ending softly."""
    n = size(seconds)
    sound = synth.VOICES[voice].make(hz(note), n, 1.0)
    return strength * sound / np.abs(sound).max() * closing(n)


def sweep(n: int, *freqs: float, width: float = 1.5, seed: str) -> np.ndarray:
    """Noise whose pitch moves: a few fixed bands, faded from one to the next."""
    line = np.log2(curve(n, *freqs))
    centers = np.arange(np.floor(line.min() * 2) / 2, line.max() + 0.5, 0.5)
    out, raw = np.zeros(n), seeded(seed, n).standard_normal(n)
    for c in centers:
        out += dsp.shaped(raw, dsp.band(2.0 ** c, width)) * np.maximum(0, 1 - np.abs(line - c) * 2) ** 0.5
    return out


def grains(n: int, count: int, low: float, high: float, seconds: float, seed: str) -> np.ndarray:
    """Many tiny clicks at random moments: sand, leaves, sparks."""
    rng, out = seeded(seed), np.zeros(n)
    for _ in range(count):
        at, f = rng.integers(0, max(n - size(0.02), 1)), low * (high / low) ** rng.random()
        m = min(size(0.02), n - at)
        out[at:at + m] += rng.uniform(0.3, 1) * np.sin(2 * np.pi * f * times(m) + rng.uniform(0, 6)) \
            * fall(m, seconds) * rise(m, 0.0004)
    return out


def creak(n: int, start: float, end: float, seed: str) -> np.ndarray:
    """Wood that sticks and slips: small knocks, faster or slower, inside a hollow board."""
    rate = curve(n, start, end) * (1 + 0.12 * dsp.shaped(seeded(seed).standard_normal(n), dsp.low(12)) * 40)
    knocks = np.diff(np.floor(np.cumsum(np.maximum(rate, 5)) / RATE), prepend=0.0)
    board = sum(g * dsp.shaped(knocks, dsp.band(f, q)) for f, q, g in
                ((420, 9, 1), (910, 12, 0.9), (1650, 14, 0.5), (2600, 10, 0.25)))
    return board / np.abs(board).max()


def thump(seconds: float, start: float, end: float, length: float, knock: float = 0.45) -> np.ndarray:
    """A blow: a low tone that drops quickly. `knock` is a shorter tone two octaves up, because
    a phone speaker plays almost nothing below 300 Hz."""
    n = size(seconds)
    turn = angle(end + (start - end) * fall(n, length * 0.3))
    body = np.sin(turn) * fall(n, length) + knock * np.sin(4.1 * turn) * fall(n, length * 0.4)
    return body * rise(n, 0.001) * closing(n)


def burst(seconds: float, freq: float, q: float, length: float, seed: str) -> np.ndarray:
    n = size(seconds)
    sound = noise(n, dsp.band(freq, q), seed=seed) * fall(n, length) * rise(n, 0.001)
    return sound / np.abs(sound).max() * closing(n)


def ring(n: int, *parts: tuple[float, np.ndarray]) -> np.ndarray:
    """Lays sounds on a loop. What passes the end goes on at the start."""
    out = np.zeros(n)
    for at, sound in parts:
        np.add.at(out, (size(at) + np.arange(len(sound))) % n, sound)
    return out


def ring_noise(n: int, *filters: dsp.Filter, seed: str) -> np.ndarray:
    """Noise that runs on across the loop point, at a level of about 1."""
    sound = dsp.shaped(seeded(seed, n).standard_normal(n), *filters, wrap=True)
    return sound / sound.std()


def wave(n: int, turns: int, shift: float = 0.0) -> np.ndarray:
    """A slow swell from 0 to 1 that fits the loop a whole number of times."""
    return 0.5 - 0.5 * np.cos(2 * np.pi * (turns * np.arange(n) / n + shift))


# --- menus --------------------------------------------------------------------------------

def menu_move() -> np.ndarray:
    return strike("marimba", "D6", 0.07)


def menu_confirm() -> np.ndarray:
    return mix((0, strike("steel_pan", "D5", 0.09, 0.7)), (0.06, strike("steel_pan", "A5", 0.28)))


def menu_cancel() -> np.ndarray:
    return mix((0, strike("steel_pan", "A4", 0.08, 0.7)), (0.055, strike("marimba", "D4", 0.22)))


def menu_error() -> np.ndarray:
    # Two low knocks a half tone apart: clearly a no, but a polite one
    low = strike("marimba", "G4", 0.12) + 0.8 * strike("marimba", "Ab4", 0.12)
    return mix((0, low), (0.11, low), (0, burst(0.05, 500, 1, 0.01, "no") * 0.2))


def text_tick() -> np.ndarray:
    n = size(0.022)
    return np.sin(2 * np.pi * 1250 * times(n)) * fall(n, 0.004) * rise(n, 0.0006)


def _bell(note: str, seconds: float, bright: float) -> np.ndarray:
    n = size(seconds)
    body = decaying(hz(note), n, [
        (0.5, 0.35, seconds * 0.5), (1, 1, seconds * 0.35), (1.19, 0.45, seconds * 0.25),
        (1.5, 0.3, seconds * 0.2), (2.0, 0.7 * bright, seconds * 0.17), (2.51, 0.3 * bright, seconds * 0.1),
        (3.01, 0.3 * bright, seconds * 0.07), (4.17, 0.2 * bright, seconds * 0.04), (5.43, 0.12 * bright, 0.05)])
    return body * rise(n, 0.001) * closing(n) + 0.5 * burst(seconds, 2600, 1, 0.004, "clapper")


def save_bell() -> np.ndarray:
    return mix((0, _bell("D5", 1.9, 0.8)), (0.28, 0.6 * _bell("A5", 1.5, 0.7)))


def door() -> np.ndarray:
    n = size(0.42)
    return mix((0, 0.5 * burst(0.05, 1900, 2, 0.006, "latch")), (0.05, 0.4 * creak(n, 34, 62, "door") * hump(n, 0.6)),
               (0.44, 0.7 * thump(0.25, 190, 95, 0.05)), (0.44, 0.9 * burst(0.2, 600, 1, 0.035, "door close")))


def chest_open() -> np.ndarray:
    n = size(0.3)
    return mix((0, 0.5 * burst(0.05, 2300, 3, 0.005, "lock")), (0.04, 0.4 * creak(n, 40, 90, "chest") * hump(n, 0.7)),
               (0.32, 0.8 * thump(0.2, 210, 120, 0.04)), (0.32, 0.7 * burst(0.1, 800, 1, 0.025, "lid")),
               (0.38, 0.35 * strike("music_box", "A5", 0.5)), (0.45, 0.35 * strike("music_box", "D6", 0.5)),
               (0.52, 0.4 * strike("music_box", "F#6", 0.6)))


def item_get() -> np.ndarray:
    return mix((0, strike("steel_pan", "A5", 0.2, 0.7)), (0.08, strike("steel_pan", "B5", 0.2, 0.8)),
               (0.16, strike("steel_pan", "D6", 0.7)), (0.16, strike("music_box", "F#6", 0.7, 0.5)))


def level_up() -> np.ndarray:
    # Ellie's four notes at speed, and the chord they were looking for
    notes = [("F#5", 0), ("E5", 0.13), ("A5", 0.2), ("B5", 0.38)]
    parts = [(at, strike("steel_pan", note, 0.4, 0.8)) for note, at in notes]
    parts += [(0.56, strike("steel_pan", "D6", 1.1)), (0.56, strike("horn", "F#4", 0.9, 0.5)),
              (0.56, strike("horn", "A4", 0.9, 0.5)), (0.56, strike("horn", "D4", 0.9, 0.5)),
              (0.62, strike("music_box", "F#6", 1.0, 0.4)), (0.70, strike("music_box", "A6", 1.0, 0.4))]
    return mix(*parts)


# --- footsteps ----------------------------------------------------------------------------

def step_sand() -> np.ndarray:
    n = size(0.15)
    return noise(n, dsp.band(1700, 0.8), dsp.low(4500), seed="sand") * hump(n, 0.25) \
        + 0.12 * grains(n, 60, 2000, 5000, 0.0015, "sand grains") * hump(n, 0.4)


def step_grass() -> np.ndarray:
    n = size(0.17)
    leaves = grains(n, 45, 2800, 8000, 0.003, "grass") * hump(n, 0.35)
    return 0.5 * leaves + 0.35 * noise(n, dsp.band(5200, 1), seed="blades") * hump(n, 0.3) \
        + 0.18 * thump(0.17, 140, 90, 0.02)


def step_stone() -> np.ndarray:
    n = size(0.11)
    return decaying(1450, n, [(1, 0.6, 0.007), (1.83, 0.5, 0.005), (2.9, 0.3, 0.003)]) * rise(n, 0.0005) \
        + 0.6 * thump(0.11, 260, 170, 0.014) + 0.25 * burst(0.11, 3600, 1, 0.012, "stone")


def step_wood() -> np.ndarray:
    n = size(0.14)
    return decaying(205, n, [(1, 1, 0.03), (2.3, 0.6, 0.02), (3.9, 0.35, 0.012), (6.1, 0.15, 0.006)]) \
        * rise(n, 0.0008) + 0.2 * burst(0.14, 1300, 1, 0.006, "plank")


def step_water() -> np.ndarray:
    n = size(0.26)
    wash = sweep(n, 700, 1900, 1100, width=0.9, seed="step water") * hump(n, 0.2)
    return mix((0, wash), (0.04, strike("drip", "D5", 0.12)), (0.11, 0.7 * strike("drip", "A5", 0.12)))


# --- battle -------------------------------------------------------------------------------

def hit_light() -> np.ndarray:
    return mix((0, 0.8 * thump(0.14, 330, 130, 0.035)), (0, burst(0.12, 1700, 0.7, 0.024, "light hit")),
               (0, 0.6 * burst(0.12, 700, 1, 0.03, "slap")))


def hit_heavy() -> np.ndarray:
    return mix((0, thump(0.36, 210, 62, 0.08, 0.7)), (0, 1.3 * burst(0.25, 800, 0.6, 0.05, "heavy hit")),
               (0.025, 0.5 * burst(0.25, 2400, 0.8, 0.055, "crunch")))


def hit_critical() -> np.ndarray:
    n = size(0.5)
    plate = decaying(880, n, [(1, 0.5, 0.12), (1.51, 0.4, 0.1), (2.76, 0.35, 0.07), (4.1, 0.2, 0.04)])
    return mix((0, 0.8 * hit_light()), (0.055, hit_heavy()), (0.055, 0.5 * plate * rise(n, 0.001) * closing(n)),
               (0.055, 0.4 * burst(0.4, 4200, 0.7, 0.07, "critical")))


def miss() -> np.ndarray:
    n = size(0.24)
    return sweep(n, 700, 2600, 900, width=1.6, seed="miss") * hump(n, 0.45)


def heal() -> np.ndarray:
    notes = ("D5", "F#5", "A5", "D6", "F#6")
    parts = [(i * 0.075, strike("music_box", note, 0.75, 0.6)) for i, note in enumerate(notes)]
    n = size(0.9)
    glow = (np.sin(2 * np.pi * hz("D5") * times(n)) + np.sin(2 * np.pi * hz("A5") * times(n))) * hump(n, 0.4)
    return mix((0, 0.16 * glow), *parts)


def revive() -> np.ndarray:
    chord = sum(strike("strings", note, 1.6) for note in ("D4", "A4", "F#5"))
    parts = [(0.35 + i * 0.11, strike("music_box", note, 0.9, 0.5))
             for i, note in enumerate(("A5", "B5", "D6", "F#6", "A6"))]
    return mix((0, 0.3 * chord * hump(len(chord), 0.55)), (0, 0.35 * thump(0.5, 90, 70, 0.12)),
               (0.3, 0.35 * thump(0.5, 90, 70, 0.12)), *parts)


def defeat_enemy() -> np.ndarray:
    n = size(0.45)
    puff = sweep(n, 1800, 900, 350, width=0.8, seed="puff") * hump(n, 0.15)
    return mix(*[(i * 0.055, strike("marimba", note, 0.16, 0.8)) for i, note in enumerate(("D6", "A5", "F5", "D5"))],
               (0.2, 0.8 * puff))


def flee() -> np.ndarray:
    pat = mix((0, thump(0.06, 240, 150, 0.014)), (0, 0.5 * burst(0.05, 1800, 0.8, 0.01, "pat")))
    n = size(0.5)
    away = sweep(n, 900, 1700, 2400, width=1.4, seed="flee") * hump(n, 0.3)
    return mix((0, 0.35 * away), *[(i * 0.075, pat * 0.86 ** i) for i in range(7)])


# --- dogs ---------------------------------------------------------------------------------

def _throat(freq: np.ndarray, rough: float, mouth: tuple[tuple[float, float, float], ...],
            air: float, seed: str) -> np.ndarray:
    """A voice: a buzzing tone and some breath, shaped by the hollows of throat and mouth."""
    n = len(freq)
    wobble = dsp.shaped(seeded(seed, n).standard_normal(n), dsp.low(70)) * 18
    turn = angle(freq * (1 + 0.05 * rough * wobble))
    buzz = sum(np.sin(k * turn) / k ** 0.8 for k in range(1, int(7000 / freq.max()) + 1))
    buzz = buzz * (1 + 0.6 * rough * np.sin(turn / 2)) + air * noise(n, dsp.high(200), seed=(seed, "air")) * 3
    out = sum(g * dsp.shaped(buzz, dsp.band(f, q)) for f, q, g in mouth)
    return out / np.abs(out).max()


def champ_bark() -> np.ndarray:
    n = size(0.2)
    voice = _throat(curve(n, 230, 430, 380, 250, 190), 0.5,
                    ((760, 2.5, 1), (1350, 3.5, 0.9), (2700, 4, 0.45), (400, 2, 0.4)), 0.3, "champ")
    return mix((0, voice * hump(n, 0.22) ** 0.7), (0, 0.25 * thump(0.1, 190, 120, 0.03)))


def champ_sniff() -> np.ndarray:
    parts = []
    for i in range(5):
        n = size(0.085)
        inward = i % 2 == 0
        breath = noise(n, dsp.band(3000 if inward else 1900, 0.9), dsp.high(700), seed=f"sniff {i}")
        parts.append((i * 0.115, breath * hump(n, 0.6 if inward else 0.25) * (1 if inward else 0.55)))
    return mix(*parts)


def champ_whine() -> np.ndarray:
    n = size(0.95)
    shake = 1 + 0.018 * np.sin(angle(curve(n, 5.5, 8.5)))
    voice = _throat(curve(n, 560, 900, 1010, 860, 930, 700, 480) * shake, 0.08,
                    ((900, 1.5, 1), (1900, 3, 0.35), (3100, 4, 0.12)), 0.05, "whine")
    return voice * curve(n, 0, 0.7, 1, 0.5, 0.85, 0.5, 0)


def sophie_bark() -> np.ndarray:
    n = size(0.34)
    voice = _throat(curve(n, 95, 168, 150, 108, 78), 0.6,
                    ((390, 2, 1), (780, 3, 0.7), (1500, 3, 0.3), (2400, 3, 0.12)), 0.25, "sophie")
    return mix((0, voice * hump(n, 0.2) ** 0.7), (0, 0.4 * thump(0.2, 130, 75, 0.05)))


def sophie_growl() -> np.ndarray:
    n = size(1.35)
    voice = _throat(curve(n, 62, 70, 66, 74, 64), 0.9,
                    ((280, 2, 1), (620, 3, 0.8), (1300, 3, 0.35), (2300, 3, 0.12)), 0.5, "growl")
    flutter = 0.6 + 0.4 * np.sin(angle(curve(n, 24, 28, 25)))
    return voice * flutter * curve(n, 0, 0.8, 1, 0.9, 0.7, 0)


def sophie_huff() -> np.ndarray:
    n = size(0.55)
    out = noise(n, dsp.band(750, 0.7), dsp.low(2600), seed="huff") * hump(n, 0.13)
    low = _throat(curve(n, 100, 84, 70), 0.7, ((330, 2, 1), (700, 3, 0.4)), 0.4, "huff voice")
    return out + 0.25 * low * hump(n, 0.13) * np.abs(out).max()


def dogs_snore() -> np.ndarray:
    """Sophie, low and slow, and Champ, lighter and a little faster. A 6 s loop."""
    def breath(seconds: float, rattle: float, top: float, seed: str) -> np.ndarray:
        n = size(seconds)
        flap = np.abs(np.sin(angle(curve(n, rattle, rattle * 1.15, rattle * 0.9)) / 2)) ** 6
        air = seeded(seed, n).standard_normal(n)
        snort = sum(g * dsp.shaped(air * flap + 0.12 * air, dsp.band(f, q)) for f, q, g in
                    ((top, 2, 1), (top * 2.4, 3, 0.6), (top * 4.5, 3, 0.25)))
        return np.tanh(1.2 * snort / snort.std()) * hump(n, 0.6)

    def sigh(seconds: float, freq: float, seed: str) -> np.ndarray:
        n = size(seconds)
        out = noise(n, dsp.band(freq, 1.1), seed=seed) * hump(n, 0.25)
        return out / np.abs(out).max()

    parts = []
    for i in range(2):
        parts += [(3 * i + 0.1, breath(1.25, 36, 230, f"sophie {i}")), (3 * i + 1.6, 0.35 * sigh(1.2, 620, f"out {i}"))]
    for i in range(3):
        parts += [(2 * i + 1.3, 0.45 * breath(0.75, 52, 380, f"champ {i}")),
                  (2 * i + 2.2, 0.16 * sigh(0.8, 1150, f"champ out {i}"))]
    return ring(size(6), *parts)


# --- water, air and machines --------------------------------------------------------------

def water_splash() -> np.ndarray:
    n = size(0.75)
    body = sweep(n, 500, 1700, 1300, 900, width=0.7, seed="splash") * rise(n, 0.004) \
        * curve(n, 0.9, 0.8, 0.35, 0.12, 0.03, 0)
    drops = [(0.18 + 0.075 * i, (0.55 - 0.05 * i) * strike("drip", note, 0.12))
             for i, note in enumerate(("A4", "F#5", "D5", "B5", "A5", "D6", "E5"))]
    return mix((0, body), (0, 0.7 * thump(0.2, 230, 90, 0.05)), *drops)


def water_drip() -> np.ndarray:
    """Drops in a cave, at uneven moments. An 8 s loop."""
    drops = ((0.35, "D6", 0.9), (1.55, "A5", 0.6), (2.05, "E6", 0.4), (3.60, "B5", 1.0), (4.45, "F#6", 0.35),
             (5.70, "D6", 0.7), (6.05, "A6", 0.3), (7.10, "F#5", 0.8))
    parts = []
    for at, note, strength in drops:
        drop = strike("drip", note, 0.25, strength)
        for k in range(6):  # the cave answers, duller each time
            parts.append((at + 0.19 * k, drop * 0.42 ** k))
            drop = dsp.shaped(drop, dsp.low(3200))
    return ring(size(8), *parts)


def surf() -> np.ndarray:
    """Two waves of different length roll in and draw back. A 12 s loop."""
    n = size(12)
    def swell(at: float, seconds: float, top: float) -> np.ndarray:
        return ring(n, (at, hump(size(seconds), top)))

    deep = ring_noise(n, dsp.band(260, 0.5), dsp.low(700), seed="deep")
    roll = ring_noise(n, dsp.band(750, 0.6), dsp.low(2200), seed="roll")
    foam = ring_noise(n, dsp.band(3300, 0.6), dsp.low(7000), seed="foam")
    first, second = swell(0.2, 6.2, 0.45), swell(6.0, 6.6, 0.4)
    foam_line = swell(1.8, 5.2, 0.25) + 0.75 * swell(7.7, 5.0, 0.25)
    return deep * (0.35 + 0.5 * first + 0.45 * second) + roll * (0.08 + 0.75 * first + 0.6 * second) \
        + foam * (0.03 + 0.4 * foam_line)


def wind() -> np.ndarray:
    """A steady trade wind with gusts. A 10 s loop."""
    n = size(10)
    out = ring_noise(n, dsp.band(280, 0.6), dsp.low(900), seed="wind low") * (0.2 + 0.4 * wave(n, 2, 0.15))
    for freq, turns, shift, level in ((430, 2, 0.1, 0.5), (620, 3, 0.45, 0.4), (900, 2, 0.7, 0.28),
                                      (1350, 3, 0.2, 0.14)):
        out += level * ring_noise(n, dsp.band(freq, 5), seed=f"wind {freq}") * (0.05 + 1.6 * wave(n, turns, shift) ** 2)
    return out


def windmill() -> np.ndarray:
    """Four cloth sails pass, and the axle complains twice a turn. An 8 s loop."""
    n = size(8)
    parts = []
    for i in range(4):
        m = size(1.5)
        sail = sweep(m, 260, 620, 330, width=0.9, seed=f"sail {i}") * hump(m, 0.45)
        parts.append((2 * i + 0.2, (5.4 if i % 2 else 6.0) * sail))
    for at, a, b, seed in ((1.55, 16, 27, "axle"), (5.6, 22, 14, "axle back")):
        m = size(0.8)
        parts.append((at, 2.6 * creak(m, a, b, seed) * hump(m, 0.5)))
    for i in range(8):  # wooden teeth below
        parts.append((i + 0.5, 0.7 * step_wood()))
    return ring(n, *parts) + 0.25 * ring_noise(n, dsp.band(130, 1), seed="axle rumble")


def bell_harbor() -> np.ndarray:
    # The big bell on the pier, touched a second time by the swell
    return mix((0, _bell("D4", 3.4, 1.0)), (1.15, 0.3 * _bell("D4", 2.2, 0.6)))


def static_hum() -> np.ndarray:
    """The Static: tones that beat against each other, a thin hiss, small dry cracks. A 4 s loop."""
    n = size(4)
    t = times(n)  # every tone fits the loop a whole number of times
    hum = sum(g * np.sin(2 * np.pi * f * t + k) for k, (f, g) in enumerate(
        ((58, 0.8), (61.5, 0.8), (116.5, 0.5), (123, 0.5), (174, 0.35), (246.25, 0.45), (261, 0.45),
         (522.5, 0.2), (553.75, 0.2), (1107, 0.09), (1172.25, 0.09))))
    hiss = ring_noise(n, dsp.band(3800, 1.2), seed="hiss") * (0.05 + 0.08 * wave(n, 7) ** 3)
    cracks = ring(n, *[(at, 0.5 * burst(0.03, 2900, 1.5, 0.004, f"crack {at}"))
                       for at in (0.31, 0.94, 1.02, 1.87, 2.6, 2.66, 3.41)])
    return hum * (0.75 + 0.25 * wave(n, 5)) + hiss + cracks


def core_wake() -> np.ndarray:
    """A crystal that slept wakes up: a low hum, a chord that opens, and light on top."""
    n = size(3.2)
    chord = np.zeros(n)
    for i, note in enumerate(("D3", "A3", "D4", "F#4", "A4", "E5")):
        opens = np.clip((times(n) - 0.28 * i) / 1.1, 0, 1) ** 2
        beat = 1 + 0.12 * np.sin(2 * np.pi * (3.1 + 0.4 * i) * times(n))
        chord += (np.sin(2 * np.pi * hz(note) * times(n)) + 0.3 * np.sin(4 * np.pi * hz(note) * times(n))) \
            * opens * beat * (0.9 - 0.08 * i)
    chord *= curve(n, 0.7, 0.8, 1, 1, 0.7, 0.3, 0)
    lights = [(1.0 + 0.16 * i, 0.55 * strike("music_box", note, 1.1))
              for i, note in enumerate(("F#6", "E6", "A6", "B6", "D7"))]
    return mix((0, 0.4 * chord * rise(n, 0.03)), (0, 0.6 * thump(0.6, 85, 60, 0.2)), *lights)


# --- elements -----------------------------------------------------------------------------

def element_physical() -> np.ndarray:
    n = size(0.13)
    swing = sweep(n, 600, 1500, 2300, width=1.4, seed="swing") * hump(n, 0.75)
    return mix((0, 1.2 * swing), (0.12, hit_heavy()), (0.12, 0.6 * burst(0.12, 2100, 0.8, 0.02, "knuckles")))


def element_nature() -> np.ndarray:
    n = size(0.7)
    leaves = grains(n, 170, 2500, 7500, 0.003, "leaves") * hump(n, 0.35)
    return mix((0, 0.3 * leaves), (0, 0.25 * creak(size(0.35), 45, 110, "vine") * hump(size(0.35), 0.6)),
               *[(0.08 * i, 0.8 * strike("marimba", note, 0.4)) for i, note in enumerate(("D4", "A4", "B4", "E5"))])


def element_water() -> np.ndarray:
    n = size(0.75)
    wash = sweep(n, 500, 1600, 1000, 500, width=0.8, seed="wash") * hump(n, 0.35)
    notes = ("D4", "A4", "F#4", "B4", "D5", "A5", "F#5", "D6")
    return mix((0, wash), *[(0.05 * i + 0.02, 0.7 * strike("drip", note, 0.16)) for i, note in enumerate(notes)])


def element_wind() -> np.ndarray:
    n = size(0.75)
    gust = sweep(n, 450, 1300, 2100, 1100, 500, width=1.0, seed="gust") * hump(n, 0.45)
    whistling = sweep(n, 700, 1500, 1150, 1900, 900, width=9.0, seed="whistling") * hump(n, 0.5)
    return gust + 3.5 * whistling


def element_fire() -> np.ndarray:
    n = size(0.85)
    roar = sweep(n, 250, 700, 420, 260, width=0.6, seed="roar") * curve(n, 0.4, 1, 0.75, 0.4, 0) * rise(n, 0.01)
    flicker = 0.7 + 0.3 * np.sin(angle(curve(n, 17, 11, 14)))
    sparks = grains(n, 90, 1500, 6000, 0.0022, "sparks") * curve(n, 0.3, 1, 0.8, 0.5, 0)
    return mix((0, 1.6 * roar * flicker), (0, 0.55 * sparks), (0, 0.6 * thump(0.35, 170, 60, 0.09)))


def element_light() -> np.ndarray:
    n = size(0.95)
    beam = sum(np.sin(2 * np.pi * hz(note) * times(n)) for note in ("D6", "A6")) \
        * hump(n, 0.3) * (0.75 + 0.25 * np.sin(2 * np.pi * 13 * times(n)))
    return mix((0, 0.18 * beam), *[(0.045 * i, 0.6 * strike("music_box", note, 0.8))
                                   for i, note in enumerate(("D6", "A6", "D7", "F#7", "A6", "D7"))])


def element_time() -> np.ndarray:
    # A clock that slows down while a bell runs backwards into its own stroke
    ticks = [(at, (0.9 if i % 2 else 0.7) * strike("marimba", "D6" if i % 2 else "A5", 0.05)
              + 0.4 * burst(0.05, 3000, 3, 0.004, "tick")) for i, at in enumerate((0.0, 0.1, 0.22, 0.38, 0.6))]
    return mix((0, 0.6 * _bell("B4", 0.62, 0.7)[::-1]), *ticks, (0.62, 0.7 * _bell("B4", 0.55, 0.7)))


def element_static() -> np.ndarray:
    n = size(0.7)
    buzz = np.tanh(3 * (glide(n, 236, 180, 92) + glide(n, 250, 192, 97)))
    gate = np.repeat(seeded("gate").random(n // size(0.02) + 1) > 0.3, size(0.02))[:n].astype(float)
    gate = dsp.shaped(gate, dsp.low(300))
    hiss = noise(n, dsp.band(3500, 0.8), seed="static hiss")
    return dsp.shaped((0.5 * buzz + 1.5 * hiss) * gate, dsp.low(6500)) * curve(n, 1, 0.9, 0.7, 0) * rise(n, 0.003)


# --- statuses -----------------------------------------------------------------------------

def status_stun() -> np.ndarray:
    # Little birds around the head
    n = size(0.62)
    spin = np.sin(angle(1150 + 260 * np.sin(2 * np.pi * 9 * times(n)))) * hump(n, 0.3)
    return mix((0, 0.5 * hit_light()), (0.03, 0.4 * spin), (0.03, 0.3 * strike("music_box", "F#6", 0.5)))


def status_slow() -> np.ndarray:
    parts, at = [], 0.0
    for i in range(6):
        gap = 0.07 * 1.35 ** i
        n = size(gap * 1.2 + 0.05)
        f = 760 * 0.86 ** i
        parts.append((at, glide(n, f, f * 0.9) * hump(n, 0.2)))
        at += gap
    return mix(*parts)


def status_haste() -> np.ndarray:
    parts, at = [], 0.0
    for i, note in enumerate(("D5", "E5", "F#5", "A5", "B5", "D6", "E6", "F#6", "A6")):
        parts.append((at, (0.5 + 0.06 * i) * strike("marimba", note, 0.1)))
        at += 0.085 * 0.86 ** i
    n = size(0.45)
    return mix((0, 0.5 * sweep(n, 900, 2000, 3600, width=1.6, seed="haste") * hump(n, 0.75)), *parts)


def status_regen() -> np.ndarray:
    # Three soft pulses, like a calm heart that gets warmer
    parts = []
    for i, (low, top) in enumerate((("D4", "A5"), ("D4", "B5"), ("D4", "D6"))):
        parts += [(0.24 * i, 0.8 * strike("steel_pan", low, 0.4)),
                  (0.24 * i + 0.03, 0.45 * strike("music_box", top, 0.5))]
    return mix(*parts)


def status_shielded() -> np.ndarray:
    n = size(0.75)
    plate = decaying(hz("D5"), n, [(1, 0.8, 0.25), (1.5, 0.7, 0.22), (2.0, 0.4, 0.2), (3.0, 0.3, 0.14),
                                   (4.52, 0.25, 0.1), (6.8, 0.15, 0.07)])
    return mix((0, plate * rise(n, 0.012) * closing(n)), (0, 0.5 * thump(0.3, 200, 145, 0.08)),
               (0, 0.3 * sweep(size(0.2), 2500, 5200, width=2, seed="shing") * hump(size(0.2), 0.7)))


def status_guard_break() -> np.ndarray:
    n = size(0.6)
    shards = [(at, 0.25 * decaying(f, n - size(at), [(1, 1, 0.05), (1.63, 0.6, 0.03)])) for f, at in (
        (2300, 0.02), (1750, 0.07), (2900, 0.11), (1320, 0.17), (2050, 0.24), (990, 0.31))]
    return mix(*shards, (0, 1.1 * burst(0.2, 1500, 0.6, 0.035, "break")), (0, 0.7 * thump(0.25, 260, 80, 0.06)))


def status_blind() -> np.ndarray:
    # A tone that sinks behind a curtain
    n = size(0.6)
    clear = sum(glide(n, f, f * 0.94, f * 0.7) / k for k, f in enumerate((440, 880, 1320, 1760, 2200), 1))
    muffled = glide(n, 440, 414, 308)
    shut = curve(n, 0, 0.8, 1, 1)
    cloth = sweep(n, 2400, 900, 260, width=0.8, seed="curtain") * hump(n, 0.25)
    return (clear * (1 - shut) + muffled * shut) * curve(n, 0.8, 0.8, 0.5, 0) * rise(n, 0.005) + 1.3 * cloth


def status_sleep() -> np.ndarray:
    return mix((0, strike("music_box", "A5", 0.6, 0.8)), (0.24, strike("music_box", "F#5", 0.7, 0.8)),
               (0.52, strike("music_box", "D5", 0.9)), (0.1, 0.25 * strike("flute", "D4", 1.2) * hump(size(1.2), 0.4)))


def status_bound() -> np.ndarray:
    n = size(0.38)
    rope = creak(n, 50, 170, "rope") * hump(n, 0.8)
    return mix((0, 0.8 * rope), (0.02, 0.5 * sweep(n, 700, 1500, width=1.6, seed="wrap") * hump(n, 0.6)),
               (0.36, 0.7 * thump(0.2, 230, 130, 0.045)), (0.36, 0.7 * burst(0.1, 900, 1, 0.025, "knot")))


# --- Port Brass: iron and clockwork -------------------------------------------------------

def _iron(freq: float, seconds: float, ringing: float) -> np.ndarray:
    """A struck piece of iron. Its partials do not belong to any chord."""
    n = size(seconds)
    bar = decaying(freq, n, [(1, 1, ringing), (1.58, 0.7, ringing * 0.8), (2.24, 0.6, ringing * 0.7),
                             (2.92, 0.4, ringing * 0.5), (4.16, 0.35, ringing * 0.35), (5.43, 0.2, ringing * 0.2)])
    return bar * rise(n, 0.0008) * closing(n)


def _tooth(freq: float, strength: float) -> np.ndarray:
    """One tooth of a wheel falls into its gap."""
    return strength * mix((0, thump(0.16, freq * 1.5, freq, 0.035, 0.6)), (0, 0.4 * _iron(freq * 4.1, 0.16, 0.035)),
                          (0, 0.5 * burst(0.08, 1500, 0.8, 0.008, f"tooth {freq}")))


def step_metal() -> np.ndarray:
    # A grating: it rings a little and rattles in its frame
    return mix((0, 0.5 * _iron(540, 0.15, 0.03)), (0, 0.8 * thump(0.12, 230, 150, 0.018)),
               (0, 0.3 * burst(0.05, 3300, 1, 0.005, "sole")), (0.035, 0.16 * _iron(830, 0.09, 0.016)))


def gears() -> np.ndarray:
    """A wheel as big as a house turns by a quarter: teeth, a groan, and the stop."""
    n = size(0.48)
    groan = np.tanh(2 * (glide(n, 72, 98, 90, 66) + 0.7 * glide(n, 109, 148, 135, 100)))
    groan = dsp.shaped(groan, dsp.high(160), dsp.band(560, 0.6), dsp.low(1900)) * curve(n, 0, 0.9, 1, 0.8, 0.3)
    teeth = [(at, _tooth(142 - 6 * i, 0.45 + 0.05 * i)) for i, at in enumerate((0.0, 0.115, 0.215, 0.31, 0.4))]
    return mix((0, 1.2 * groan), (0.02, 0.5 * creak(n, 22, 34, "big axle") * hump(n, 0.5)), *teeth,
               (0.49, thump(0.21, 170, 84, 0.05, 0.9)), (0.49, 0.6 * _iron(390, 0.21, 0.06)),
               (0.49, 0.6 * burst(0.12, 900, 0.8, 0.03, "stop")))


def winch() -> np.ndarray:
    """A drum with a catch winds up a rope that would rather stay where it is."""
    n = size(1.25)
    clicks = [(0.012 + 0.103 * i, (0.8 if i % 2 else 1.0) * mix(
        (0, 0.6 * _iron(1180 + 22 * i, 0.07, 0.014)), (0, 0.5 * thump(0.06, 330, 220, 0.012)))) for i in range(12)]
    rope = creak(n, 30, 48, "winch rope") * curve(n, 0.2, 1, 0.7, 1, 0.4)
    drum = ring_noise(n, dsp.band(240, 0.9), seed="winch drum") * curve(n, 0, 1, 1, 0.9, 0)
    return mix((0, 0.35 * rope), (0, 0.13 * drum), *clicks)


def neon_buzz() -> np.ndarray:
    """A tube flickers twice, catches and hums. Short, so that a sign may repeat it."""
    n = size(1.0)
    t = times(n)
    hum = sum(np.sin(2 * np.pi * 120 * k * t + k * k) / k ** 0.75 * (1.0 if k % 2 else 0.45) for k in range(1, 34))
    gas = noise(n, dsp.band(5200, 1.2), seed="gas") * (0.5 + 0.5 * np.sin(2 * np.pi * 120 * t))
    lit = np.zeros(n)
    for start, end in ((0.0, 0.045), (0.11, 0.17), (0.25, 1.0)):
        lit[size(start):size(end)] = 1
    lit = np.convolve(lit, np.hanning(260) / np.hanning(260).sum(), mode="same")
    tube = dsp.shaped(hum + 0.5 * gas, dsp.high(200), dsp.peak(2400, 1.0, 6)) * lit * curve(n, 1, 1, 0.8, 0.55, 0)
    pings = [(at, level * _iron(2650, 0.12, 0.02)) for at, level in ((0.0, 0.9), (0.11, 0.7), (0.25, 1.1))]
    return mix((0, 0.32 * tube), *pings)


def lever() -> np.ndarray:
    n = size(0.2)
    return mix((0, 0.3 * burst(0.05, 2100, 2, 0.006, "grip")), (0.01, 0.4 * creak(n, 44, 85, "lever") * hump(n, 0.6)),
               (0.21, thump(0.22, 220, 105, 0.05, 0.7)), (0.21, 0.55 * _iron(610, 0.28, 0.06)),
               (0.21, 0.5 * burst(0.08, 1700, 0.8, 0.012, "clack")), (0.29, 0.25 * _iron(860, 0.12, 0.025)))


def valve() -> np.ndarray:
    """A stiff hand wheel gives way in two turns, and water starts to hiss in the pipe."""
    n, m = size(0.3), size(0.85)
    squeal = sum(glide(n, f * 0.94, f, f * 1.05, f * 0.97) * g for f, g in ((910, 1), (1385, 0.7), (2290, 0.4)))
    turn = squeal * (0.6 + 0.4 * np.sin(angle(curve(n, 30, 42)))) * hump(n, 0.55) + 0.8 * creak(n, 38, 60,
                                                                                                "valve") * hump(n, 0.5)
    pipe = sweep(m, 900, 2100, 2600, 1900, width=1.0, seed="pipe") * curve(m, 0, 0.5, 1, 0.5, 0)
    return mix((0, 0.45 * turn), (0.31, 0.5 * turn), (0.1, 0.9 * pipe), (0.62, 0.4 * _iron(470, 0.25, 0.05)))


def race_tick() -> np.ndarray:
    return mix((0, _iron(1900, 0.055, 0.011)), (0, 0.5 * strike("marimba", "D6", 0.055)))


def coin() -> np.ndarray:
    """A coin comes down on a counter, dances and lies still."""
    def tink(strength: float, seconds: float) -> np.ndarray:
        n = size(seconds)
        disc = decaying(3150, n, [(1, 1, 0.09), (1.007, 0.6, 0.08), (1.62, 0.6, 0.05), (2.41, 0.3, 0.03)])
        return strength * disc * rise(n, 0.0006) * closing(n) + 0.25 * strength * burst(seconds, 1500, 1, 0.004,
                                                                                        "counter")
    dance = [(at, tink(0.75 - 0.08 * i, 0.12)) for i, at in enumerate((0.17, 0.28, 0.35, 0.4, 0.435, 0.462))]
    return mix((0, tink(1.0, 0.3)), *dance)


def tram() -> np.ndarray:
    """The hill tram rolls past: two strokes on its bell, wheels over the joints of the rail."""
    n = size(2.0)
    passing = curve(n, 0.15, 0.6, 1, 0.7, 0.25, 0)
    rails = ring_noise(n, dsp.band(210, 0.8), seed="rails") + 0.35 * ring_noise(n, dsp.band(850, 1.2), seed="flange")
    whine = np.sin(angle(curve(n, 300, 345, 330, 290))) + 0.6 * np.sin(angle(curve(n, 604, 690, 655, 577)))
    joints = [(at + gap, 0.8 * level * _tooth(125, 1.0)) for at, level in ((0.35, 0.6), (0.8, 1.0), (1.25, 0.8))
              for gap in (0.0, 0.1)]
    return mix((0, (0.28 * rails + 0.12 * whine) * passing), *joints,
               (0.02, 0.6 * _bell("A5", 0.7, 0.8)), (0.24, 0.6 * _bell("A5", 0.9, 0.8)))


def crane_hook() -> np.ndarray:
    """A chain runs out, link by link, and the hook closes."""
    links, at = [], 0.0
    rng = seeded("chain")
    for i in range(20):
        links.append((at, rng.uniform(0.5, 1) * 0.55 * _iron(rng.uniform(1250, 2300), 0.09, 0.016)))
        at += 0.052 * 0.965 ** i
    n = size(at)
    fall_down = sweep(n, 500, 900, 1500, width=1.0, seed="hook falls") * hump(n, 0.85)
    grab = mix((0, thump(0.35, 190, 74, 0.08, 0.7)), (0, 0.9 * _iron(440, 0.5, 0.13)),
               (0.03, 0.5 * _iron(660, 0.45, 0.1)),
               (0, 0.8 * burst(0.12, 2000, 0.7, 0.02, "jaw")))
    return mix((0, 0.5 * fall_down), *links, (at + 0.03, 1.3 * grab))


# --- Port Brass: the harbor ---------------------------------------------------------------

def cargo() -> np.ndarray:
    """Crates come down. The biggest one is first, and one plank is late."""
    def crate(low: float, seed: str) -> np.ndarray:
        n = size(0.4)
        boards = decaying(low, n, [(1, 1, 0.05), (1.83, 0.7, 0.04), (2.9, 0.5, 0.03), (4.4, 0.3, 0.02)]) * rise(n,
                                                                                                                0.001)
        return mix((0, 0.8 * thump(0.3, low * 1.1, low * 0.6, 0.06, 0.8)), (0, 0.9 * boards * closing(n)),
                   (0, 1.6 * burst(0.35, 1100, 0.5, 0.06, seed)),
                   (0.02, 0.7 * burst(0.3, 2700, 0.7, 0.07, seed + " splinters")))
    n = size(0.7)
    splinters = grains(n, 60, 1200, 4200, 0.004, "splinters") * curve(n, 1, 0.6, 0.2, 0)
    return mix((0, 1.2 * crate(190, "crate 1")), (0.17, 0.75 * crate(265, "crate 2")),
               (0.31, 0.95 * crate(220, "crate 3")),
               (0.2, 0.4 * splinters), (0.7, 0.6 * step_wood()), (0.83, 0.4 * step_wood()), (0.92, 0.25 * step_wood()))


def sails() -> np.ndarray:
    """Heavy cloth falls, flaps and fills with wind."""
    def flap(level: float, seed: str) -> np.ndarray:
        return level * mix((0, 0.7 * thump(0.2, 210, 95, 0.04)), (0, burst(0.2, 900, 0.6, 0.03, seed)),
                           (0.01, 0.4 * burst(0.15, 2600, 0.8, 0.02, seed + " edge")))
    n, m = size(1.5), size(0.7)
    gust = sweep(n, 350, 700, 1200, 700, 420, width=0.8, seed="sail wind") * curve(n, 0.1, 0.5, 1, 0.6, 0.3, 0)
    ropes = creak(m, 26, 44, "sail ropes") * hump(m, 0.5)
    return mix((0, 0.9 * gust), (0.05, flap(0.5, "flap 1")), (0.21, flap(0.7, "flap 2")), (0.36, flap(0.55, "flap 3")),
               (0.56, flap(1.3, "full")), (0.56, 0.7 * thump(0.45, 130, 70, 0.12)), (0.62, 0.25 * ropes))


def bells() -> np.ndarray:
    """The tower wakes up. The bells ring the first notes of the city's own tune, on its own
    rhythm (PORT_BRASS_TUNE), and then all of them at once."""
    beat = 60 / 118
    hook = [(at * beat, 0.62 * _bell(note, 2.6, 0.9)) for at, note in
            ((0, "F#5"), (0.75, "A5"), (1.5, "F#5"), (2.5, "D5"), (3, "B5"))]
    under = [(0, 0.55 * _bell("D4", 2.4, 0.8)), (3 * beat, 0.5 * _bell("G4", 2.0, 0.8))]
    peal = [(4 * beat + late, level * _bell(note, 2.75 - late, 1.0)) for late, note, level in
            ((0, "D4", 0.95), (0, "D3", 0.7), (0.02, "A4", 0.6), (0.05, "D5", 0.6), (0.09, "F#5", 0.5),
             (0.13, "A5", 0.45), (0.75 * beat, "D6", 0.35), (1.5 * beat, "A5", 0.35), (2.5 * beat, "F#5", 0.3),
             (3 * beat, "D5", 0.3))]
    return mix(*under, *hook, *peal)


def ship_horn() -> np.ndarray:
    """A steam horn across the harbor, and the hills give it back."""
    n = size(1.5)
    t = times(n)
    tone = np.zeros(n)
    for note, level in (("D3", 1.0), ("A3", 0.7)):
        for cents in (-5, 6):
            turn = angle(hz(note) * 2 ** (cents / 1200) * (1 - 0.04 * np.exp(-t / 0.07)) * np.ones(n))
            tone += level * sum(np.sin(k * turn + k) / k ** 0.7 / (1 + (k * hz(note) / 1700) ** 2) for k in range(1,
                                                                                                                  18))
    tone = dsp.shaped(tone, dsp.peak(620, 0.8, 6))
    steam = noise(n, dsp.band(1900, 0.7), seed="steam") * 0.9
    horn = (tone + steam * (0.12 + 0.5 * np.exp(-t / 0.05))) * rise(n, 0.07) * np.clip((1.5 - t) / 0.22, 0, 1)
    far = dsp.shaped(horn, dsp.low(900))
    return mix((0, horn), (0.42, 0.2 * far), (0.93, 0.1 * far))


def water_level() -> np.ndarray:
    """A lock fills or empties: a deep gurgle that swells and dies down, the same in both directions."""
    n = size(1.15)
    rush = sweep(n, 380, 760, 900, 700, 360, width=0.7, seed="lock") * curve(n, 0.2, 0.9, 1, 0.7, 0)
    deep = ring_noise(n, dsp.band(170, 1.0), seed="lock deep") * curve(n, 0, 1, 1, 0.6, 0)
    rng = seeded("gurgle")
    bubbles = []
    for i in range(17):
        m = size(rng.uniform(0.05, 0.1))
        f = rng.uniform(260, 720)
        bubbles.append((0.03 + 0.058 * i + rng.uniform(0, 0.02),
                        rng.uniform(0.35, 0.8) * glide(m, f, f * 1.7) * hump(m, 0.25)))
    return mix((0, rush), (0, 0.14 * deep), *bubbles)


def fountain() -> np.ndarray:
    """A whole Warden falls into a stone basin, and it rains for a moment."""
    n = size(1.45)
    body = sweep(n, 380, 1300, 1700, 1100, 700, width=0.6, seed="fountain") * rise(n, 0.004) \
        * curve(n, 1, 0.9, 0.5, 0.22, 0.08, 0.02, 0)
    spray = noise(n, dsp.band(4300, 0.7), seed="spray") * curve(n, 0.3, 0.9, 0.5, 0.2, 0.08, 0)
    rng = seeded("fountain drops")
    drops = [(0.3 + 0.95 * (i / 22) ** 1.3 + rng.uniform(0, 0.02), rng.uniform(0.2, 0.55) * (1 - i / 34)
              * strike("drip", ("A4", "D5", "F#5", "B5", "A5", "D6", "E5", "F#4")[i % 8], 0.11)) for i in range(22)]
    slosh = sweep(size(0.6), 300, 620, 340, width=0.8, seed="slosh") * hump(size(0.6), 0.45)
    return mix((0, 1.2 * body), (0.03, 0.4 * spray), (0, thump(0.35, 170, 60, 0.09, 0.6)), (0.55, 0.5 * slosh), *drops)


# --- Port Brass: animals and people -------------------------------------------------------

def kitten() -> np.ndarray:
    """A mew: the mouth opens from m to ee and closes on ow."""
    n = size(0.42)
    line = curve(n, 610, 900, 930, 860, 760, 650, 540)
    closed = _throat(line, 0.05, ((700, 2, 1), (1300, 3, 0.3)), 0.04, "mew")
    wide = _throat(line, 0.05, ((950, 2.5, 0.7), (2700, 3, 1), (3600, 4, 0.5)), 0.08, "mew")
    mouth = curve(n, 0, 0.9, 1, 0.45, 0)
    return (closed * (1 - mouth) + wide * mouth) * curve(n, 0, 0.9, 1, 0.8, 0.6, 0.35, 0)


def parrot() -> np.ndarray:
    """A clockwork parrot: the spring clicks, then a squawk through a brass throat."""
    n = size(0.36)
    line = curve(n, 620, 1050, 940, 700, 760, 520) * (1 + 0.05 * np.sin(angle(curve(n, 38, 52))))
    squawk = _throat(line, 0.7, ((1150, 3, 1), (2350, 4, 0.9), (3900, 4, 0.4)), 0.25, "parrot")
    brass = squawk * (0.65 + 0.35 * np.sin(2 * np.pi * 173 * times(n)))
    clicks = [(0.028 * i, 0.3 * _iron(1650 + 60 * i, 0.04, 0.007)) for i in range(4)]
    return mix(*clicks, (0.1, brass * curve(n, 0, 1, 0.8, 0.9, 0.6, 0)), (0.47, 0.3 * _iron(1900, 0.08, 0.014)))


def _chirps(notes: tuple[tuple[float, float, float], ...], scoop: float, partials: tuple[float, ...],
            shiver: float, glow: float, slide: float = 0.022) -> np.ndarray:
    """A glowing bird: (start, pitch, seconds) for each chirp, and a bell that stays in the air."""
    parts = []
    for at, f, seconds in notes:
        n = size(seconds)
        line = f * (1 - scoop * np.exp(-times(n) / slide)) * (1 + 0.012 * np.sin(2 * np.pi * 7 * times(n)))
        turn = angle(line)
        tone = sum(g * np.sin(k * turn) for k, g in enumerate(partials, 1))
        beat = 1 - shiver * (0.5 - 0.5 * np.cos(2 * np.pi * 21 * times(n)))
        parts.append((at, tone * beat * np.minimum(1, times(n) / 0.008) * closing(n) * fall(n, seconds)))
        m = size(seconds + 0.16)
        parts.append((at, glow * decaying(f * 2, m, [(1, 1, 0.11), (1.5, 0.35, 0.07)]) * rise(m, 0.004) * closing(m)))
    return mix(*parts)


# The three lost notes of the bell tower. Together, D, B and F sharp, they go up like a question that
# gets its answer. Bird one sings once, bird two twice and bird three three times, and each has a voice
# of its own: a round hoot, a shivering reed, a glass whistle.

def note_1() -> np.ndarray:
    return _chirps(((0, hz("D5"), 0.5),), 0.2, (1, 0.22, 0.05), 0.0, 0.08, 0.05)


def note_2() -> np.ndarray:
    return _chirps(((0, hz("B5"), 0.17), (0.2, hz("B5"), 0.34)), -0.05, (1, 0.12, 0.62, 0.08, 0.34, 0.05, 0.16), 0.75,
                   0.06, 0.012)


def note_3() -> np.ndarray:
    return _chirps(((0, hz("F#6"), 0.09), (0.115, hz("F#6"), 0.09), (0.23, hz("F#6"), 0.3)), 0.3, (1, 0.03), 0.0, 0.4,
                   0.012)


def cheer() -> np.ndarray:
    """A dozen people who are happy for somebody: "hey!", some late, some high, and a few hands."""
    rng, parts = seeded("cheer"), []
    vowels = (((560, 2.5, 1), (1750, 4, 0.7), (2550, 5, 0.35)),   # hey
              ((690, 2.5, 1), (1150, 3, 0.8), (2500, 5, 0.3)),    # ah
              ((420, 2.5, 1), (900, 3, 0.7), (2400, 5, 0.2)))     # oh
    for i in range(14):
        base = (118, 150, 196, 220, 262, 294, 330)[i % 7] * rng.uniform(0.95, 1.06)
        n = size(rng.uniform(1.0, 1.55))
        line = curve(n, base * 0.88, base * 1.32, base * 1.38, base * 1.2, base * 0.92)
        line = line * (1 + 0.012 * np.sin(2 * np.pi * rng.uniform(4.5, 6) * times(n) + i))
        voice = _throat(line, 0.18, vowels[i % 3], 0.22, f"person {i}")
        parts.append((0.02 + 0.03 * (i % 5) + rng.uniform(0, 0.09),
                      rng.uniform(0.55, 1) * voice * curve(n, 0, 1, 0.95, 0.7, 0.35, 0)))
    for i in range(34):
        at = 0.35 + 1.4 * rng.random()
        hand = burst(0.05, rng.uniform(1100, 1900), 1.0, 0.009, f"hand {i}")
        parts.append((at, rng.uniform(0.35, 0.8) * (1.15 - 0.5 * at) * hand))
    return mix(*parts)


# --- Port Brass: ribbons, parcels and roofs -----------------------------------------------

def sea_sync() -> np.ndarray:
    """Two partners join: two lines run up side by side, a wave lifts them, and they land together."""
    one, two = ("D5", "F#5", "A5", "D6"), ("A4", "D5", "F#5", "A5")
    runs = [(0.075 * i, 0.7 * strike("steel_pan", note, 0.3)) for i, note in enumerate(one)]
    runs += [(0.075 * i + 0.0375, 0.6 * strike("marimba", note, 0.25)) for i, note in enumerate(two)]
    n = size(0.42)
    lift = sweep(n, 500, 1200, 2900, width=1.0, seed="sync wave") * hump(n, 0.85)
    chord = [(0.36, 0.42 * strike("trumpet", "D5", 0.75)), (0.36, 0.38 * strike("trumpet", "A4", 0.75)),
             (0.36, 0.4 * strike("horn", "F#4", 0.75)), (0.36, 0.8 * strike("steel_pan", "D6", 0.95)),
             (0.42, 0.4 * strike("hand_bell", "F#6", 0.8)), (0.49, 0.4 * strike("hand_bell", "A6", 0.8)),
             (0.56, 0.35 * strike("hand_bell", "D7", 0.7))]
    return mix((0, 0.5 * lift), *runs, *chord, (0.36, 0.9 * thump(0.4, 170, 73, 0.1, 0.6)),
               (0.36, 0.5 * burst(0.8, 5200, 0.6, 0.22, "sync spray")))


def vault() -> np.ndarray:
    """A jump in an arc. The ribbon follows and snaps, and the bells in her hair ring once."""
    n, m = size(0.36), size(0.2)
    arc = sweep(n, 500, 1100, 1900, 1500, 800, width=1.4, seed="vault") * hump(n, 0.45)
    ribbon = sweep(m, 1800, 4200, 6000, width=2.2, seed="ribbon") * hump(m, 0.8)
    return mix((0, 0.5 * thump(0.1, 200, 330, 0.03)), (0.01, arc), (0.17, 0.8 * ribbon),
               (0.345, 0.55 * burst(0.05, 3700, 0.9, 0.007, "ribbon snaps")),
               (0.06, 0.22 * strike("hand_bell", "A6", 0.25)), (0.2, 0.26 * strike("hand_bell", "D7", 0.3)))


def awning_bounce() -> np.ndarray:
    """Tight cloth throws her up again."""
    n = size(0.38)
    turn = angle(curve(n, 235, 270, 400, 640) * (1 + 0.1 * np.sin(2 * np.pi * 17 * times(n)) * fall(n, 0.12)))
    spring = (np.sin(turn) + 0.45 * np.sin(2 * turn) + 0.25 * np.sin(3.4 * turn)) * curve(n, 0.9, 1, 0.55, 0)
    return mix((0, 0.8 * spring * rise(n, 0.004)), (0, 0.8 * burst(0.15, 750, 0.7, 0.025, "cloth")),
               (0, 0.6 * thump(0.15, 210, 140, 0.03)))


def awning_tear() -> np.ndarray:
    """Cloth rips: thread after thread, faster and faster."""
    n = size(0.5)
    rate = curve(n, 26, 60, 190)
    threads = np.diff(np.floor(np.cumsum(rate) / RATE), prepend=0.0) * (0.5 + 0.5 * seeded("thread", n).random(n))
    snaps = sum(g * dsp.shaped(threads, dsp.band(f, q)) for f, q, g in ((1300, 2, 1), (2600, 2, 1), (4600, 1.5, 0.8)))
    air = sweep(n, 1500, 2500, 4200, width=1.0, seed="rip") * curve(n, 0.3, 0.7, 1, 0)
    return mix((0, 0.8 * snaps / np.abs(snaps).max() * curve(n, 0.8, 1, 1, 0.4)), (0, 0.13 * air),
               (0.47, 0.5 * burst(0.12, 700, 0.7, 0.025, "falls open")))


def parcel() -> np.ndarray:
    # Paper and string land in two hands, and all is well
    return mix((0, 0.8 * thump(0.16, 240, 130, 0.032)), (0, 0.9 * burst(0.12, 850, 0.8, 0.02, "box")),
               (0.004, 0.35 * grains(size(0.14), 26, 2200, 6500, 0.002, "paper") * hump(size(0.14), 0.25)),
               (0.09, 0.45 * strike("marimba", "A5", 0.16)), (0.15, 0.5 * strike("marimba", "D6", 0.22)))


def stamp() -> np.ndarray:
    # The ink pad, and then the paper: delivered
    return mix((0, 0.35 * thump(0.08, 260, 190, 0.012)), (0, 0.4 * burst(0.06, 900, 1, 0.01, "pad")),
               (0.17, 0.8 * thump(0.18, 260, 125, 0.032, 0.9)), (0.17, 1.1 * burst(0.12, 1250, 0.8, 0.016, "stamp")),
               (0.17, 0.8 * decaying(390, size(0.18), [(1, 1, 0.032), (2.4, 0.5, 0.018)]) * closing(size(0.18))),
               (0.25, 0.12 * grains(size(0.09), 14, 2500, 6000, 0.002, "slip")))


# --- Mistwood Isle: weather ---------------------------------------------------------------

def rain() -> np.ndarray:
    """A warm shower on broad leaves: a soft wash, drops that pat on leaves, and a few that gather
    on a tip before they fall. A 6 s loop."""
    n = size(6)
    wash = ring_noise(n, dsp.band(1500, 0.45), dsp.low(4200), seed="rain far") * (0.85 + 0.3 * wave(n, 1, 0.2))
    warm = ring_noise(n, dsp.band(520, 0.6), dsp.low(1200), seed="rain warm") * (0.85 + 0.3 * wave(n, 2, 0.55))
    rng, pats = seeded("rain leaves"), []
    for _ in range(420):
        m = size(0.06)
        f = 380 * (1500 / 380) ** rng.random()
        leaf = np.sin(2 * np.pi * f * times(m) * (1 + 0.15 * fall(m, 0.004))) * fall(m, 0.004 + 3.5 / f) * rise(m, 0.0012)
        pats.append((6 * rng.random(), 0.25 * rng.pareto(3.2) * leaf))
    drops = [(at, level * strike("drip", note, 0.16)) for at, note, level in
             ((0.55, "A4", 0.8), (1.35, "D5", 0.5), (2.6, "F#4", 0.9), (3.15, "B4", 0.45), (4.3, "A4", 0.6),
              (5.2, "E5", 0.4))]
    patter = np.tanh(ring(n, *pats) * 1.4)
    return 0.085 * wash + 0.075 * warm + 1.1 * patter + 0.5 * ring(n, *drops)


def crickets() -> np.ndarray:
    """An evening in the ferns: two crickets who do not agree on the time, and a third far away. A 3 s loop."""
    def chirp(f: float, pulses: int, gap: float, level: float) -> np.ndarray:
        m = size(0.017)
        wing = np.sin(2 * np.pi * f * times(m)) * hump(m, 0.35)
        return level * mix(*[(gap * i, (0.6 + 0.4 * i / pulses) * wing) for i in range(pulses)])

    near = [(0.05 + 0.6 * i, chirp(4350, 3, 0.027, 1.0)) for i in range(5)]
    other = [(0.33 + 0.75 * i, chirp(3820, 4, 0.031, 0.6)) for i in range(4)]
    far = [(0.2 + 0.5 * i, chirp(4900, 2, 0.022, 0.22)) for i in range(6)]
    leaves = ring_noise(size(3), dsp.band(5300, 7), seed="many crickets") * (0.6 + 0.4 * wave(size(3), 2, 0.3))
    return ring(size(3), *near, *other, *far) + 0.035 * leaves


# --- Mistwood Isle: animals and people ----------------------------------------------------

def frogs() -> np.ndarray:
    """One phrase of the frog choir. It is over before the game begins it again, 1.1 s later."""
    fat = [(at, level * strike("frog", note, 0.24)) for at, note, level in
           ((0.0, "D4", 1.0), (0.27, "A4", 0.55), (0.54, "D4", 0.8), (0.72, "F#4", 0.6))]
    small = [(at, level * strike("frog", note, 0.16)) for at, note, level in
             ((0.13, "A6", 0.3), (0.26, "D7", 0.42), (0.45, "B6", 0.18), (0.67, "A6", 0.22), (0.8, "D7", 0.34))]
    return mix(*fat, *small)


def kids_cheer() -> np.ndarray:
    """Eleven children, all at once: "yaaay!" Somebody at the back is a bit late and does not mind."""
    rng, parts = seeded("kids"), []
    closed = ((430, 2.5, 1), (2700, 4, 0.8), (3500, 5, 0.4))   # y
    wide = ((900, 2.2, 1), (1650, 3, 0.8), (3300, 5, 0.4))     # aa
    for i in range(11):
        base = (330, 392, 440, 494, 294, 523, 415, 466, 349, 554, 370)[i] * rng.uniform(0.96, 1.05)
        n = size(rng.uniform(0.8, 1.25))
        top, end = rng.uniform(1.15, 1.5), rng.uniform(0.75, 1.1)
        line = curve(n, base * 0.8, base * top, base * top * 1.03, base * (top + end) / 2, base * end)
        line = line * (1 + 0.015 * np.sin(2 * np.pi * rng.uniform(5, 6.5) * times(n) + i))
        mouth = curve(n, 0, 1, 1, 1, 0.5)
        voice = _throat(line, 0.12, closed, 0.12, f"kid {i}") * (1 - mouth) \
            + _throat(line, 0.16, wide, 0.12, f"kid {i}") * mouth
        parts.append((0.26 if i == 5 else rng.uniform(0, 0.12), rng.uniform(0.6, 1.0)
                      * voice * curve(n, 0, 1, 1, 1, 0.9, 0.75, 0.55, 0.3, 0)))
    for i in range(16):
        at = 0.3 + 1.0 * rng.random()
        parts.append((at, rng.uniform(0.25, 0.5) * burst(0.045, rng.uniform(1500, 2500), 1.0, 0.007, f"small hand {i}")))
    return mix(*parts)


def dino_roar() -> np.ndarray:
    """As big as a house and very glad to see you. The end goes up, as when a dog yawns."""
    n = size(1.5)
    line = curve(n, 82, 128, 142, 134, 118, 112, 150, 176)
    chest = _throat(line, 0.95, ((260, 1.8, 0.8), (560, 2.2, 1), (1100, 2.6, 0.85), (2400, 3, 0.35)), 0.4, "roar")
    head = _throat(line * 2.01, 0.5, ((620, 2.2, 1), (1400, 3, 0.7), (2700, 3, 0.3)), 0.25, "roar head")
    flutter = 0.72 + 0.28 * np.sin(angle(curve(n, 30, 24, 21, 26)))
    body = chest * flutter * curve(n, 0, 1, 1, 0.9, 0.7, 0.55, 0.5, 0)
    n2 = size(0.45)
    return mix((0, body), (0.05, 0.8 * (head * curve(n, 0, 0.7, 1, 0.8, 0.5, 0.6, 0.8, 0))[:n]),
               (0, 0.3 * thump(0.6, 95, 58, 0.2, 0.3)),
               (1.42, 0.22 * noise(n2, dsp.band(700, 0.7), seed="warm breath") * hump(n2, 0.25)))


def raptor() -> np.ndarray:
    """Biscuit wants to know something: a purr in the throat, and then up."""
    n, m = size(0.1), size(0.24)
    purr = _throat(curve(n, 520, 640, 700), 0.6, ((900, 2, 1), (1900, 3, 0.6)), 0.15, "biscuit") \
        * (0.5 + 0.5 * np.sin(2 * np.pi * 42 * times(n))) * hump(n, 0.6)
    up = curve(m, 1050, 1180, 1500, 2080, 2320)
    ask = (np.sin(angle(up)) + 0.35 * np.sin(2 * angle(up)) + 0.12 * np.sin(3 * angle(up))) * curve(m, 0, 0.8, 1, 0.9, 0)
    return mix((0, 0.7 * purr), (0.085, 0.75 * ask), (0.085, 0.1 * noise(m, dsp.band(3200, 1.2), seed="biscuit air") * hump(m)))


def munch() -> np.ndarray:
    """Three bites and a swallow."""
    def bite(level: float, seed: str) -> np.ndarray:
        n = size(0.13)
        crisp = grains(n, 34, 900, 3600, 0.0035, seed) * curve(n, 1, 0.7, 0.25, 0)
        return level * mix((0, 0.7 * crisp), (0, 0.5 * burst(0.09, 760, 1.2, 0.02, seed + " jaw")),
                           (0, 0.4 * thump(0.08, 210, 130, 0.02)))

    n = size(0.16)
    swallow = glide(n, 330, 190, 210, 390) * hump(n, 0.45)
    return mix((0, bite(1.0, "bite 1")), (0.17, bite(0.8, "bite 2")), (0.33, bite(0.65, "bite 3")), (0.52, 0.5 * swallow))


def kazoo() -> np.ndarray:
    # "Hi! I'm Kate!": the first three notes of KATE_HOOK, at the speed of her theme
    beat = 60 / 144
    return mix((0, 0.9 * strike("kazoo", "F#5", 0.52 * beat)), (0.5 * beat, 0.9 * strike("kazoo", "A5", 0.52 * beat)),
               (beat, strike("kazoo", "E6", 1.5 * beat)))


# --- Mistwood Isle: vines, stone and light ------------------------------------------------

def vines() -> np.ndarray:
    """Green wood stretches, leaves unfold, and a last shoot jumps into its place."""
    n = size(1.15)
    wood = creak(n, 13, 27, "vines") * curve(n, 0.3, 0.8, 1, 0.9, 0.3) \
        + 0.6 * creak(n, 21, 48, "thin vines") * curve(n, 0, 0.3, 0.8, 1, 0.2)
    leaves = grains(n, 260, 1800, 6500, 0.0035, "vine leaves") * curve(n, 0.1, 0.4, 0.8, 1, 0.3)
    pull = sweep(n, 260, 420, 700, 1150, width=1.6, seed="vines pull") * curve(n, 0.2, 0.7, 1, 0.8, 0)
    return mix((0, 0.6 * wood), (0, 0.3 * leaves), (0, 0.45 * pull), (1.08, 0.5 * strike("marimba", "D5", 0.22)),
               (1.08, 0.5 * thump(0.14, 200, 300, 0.03)), (1.17, 0.35 * strike("marimba", "A5", 0.25)))


def dust_puff() -> np.ndarray:
    """A small stone nose blows dust at whoever comes too close. It is as rude as it sounds."""
    n, m = size(0.3), size(0.4)
    lips = np.abs(np.sin(angle(curve(n, 74, 66, 52, 38)) / 2)) ** 5
    air = seeded("dust", n).standard_normal(n)
    raspberry = sum(g * dsp.shaped(air * lips, dsp.band(f, q)) for f, q, g in ((360, 1.4, 0.8), (950, 1.6, 1), (2200, 1.5, 0.6)))
    buzz = np.tanh(2 * glide(n, 148, 132, 104, 76)) * lips
    cloud = noise(m, dsp.band(2600, 0.6), dsp.low(5200), seed="dust cloud") * hump(m, 0.2)
    return mix((0, raspberry / np.abs(raspberry).max() * curve(n, 0.8, 1, 0.8, 0)), (0, 0.4 * buzz * curve(n, 0.7, 1, 0.6, 0)),
               (0.03, 0.4 * cloud), (0.12, 0.12 * grains(m, 40, 2400, 6500, 0.002, "dust grains") * hump(m, 0.3)))


def water_wheel() -> np.ndarray:
    """A wooden wheel turns by a quarter. Three buckets tip over, one after another."""
    n = size(1.45)
    axle = creak(n, 11, 23, "wheel axle") * curve(n, 0.5, 1, 0.9, 0.7, 0.3)
    stream = sweep(n, 700, 1300, 1600, 1100, 600, width=0.8, seed="wheel stream") * curve(n, 0, 0.5, 1, 0.8, 0.3, 0)
    rng, parts = seeded("buckets"), []
    for i, at in enumerate((0.01, 0.45, 0.89)):
        m = size(0.4)
        parts += [(at, 0.55 * mix((0, thump(0.2, 150, 92, 0.045, 0.7)), (0, 0.7 * step_wood()))),
                  (at + 0.06, 0.5 * sweep(m, 1500, 1000, 520, width=0.8, seed=f"bucket {i}") * hump(m, 0.25))]
        for k in range(5):
            f, w = rng.uniform(300, 680), size(0.07)
            parts.append((at + 0.1 + 0.055 * k + rng.uniform(0, 0.02), 0.4 * glide(w, f, f * 1.6) * hump(w, 0.25)))
    return mix((0, 0.5 * axle), (0, 0.4 * stream), *parts, (1.4, 0.7 * thump(0.25, 130, 78, 0.06, 0.8)), (1.4, 0.4 * step_wood()))


def mirror_turn() -> np.ndarray:
    """A stone table with a bronze mirror on it grinds round and drops into its notch."""
    n = size(0.95)
    rough = np.abs(dsp.shaped(seeded("grind", n).standard_normal(n), dsp.low(55)))
    grind = sum(g * noise(n, dsp.band(f, q), seed=f"grind {f}") for f, q, g in ((240, 0.9, 1), (610, 1.2, 0.8), (1500, 1.0, 0.35)))
    grind = grind * (0.25 + 0.75 * rough / rough.max()) * curve(n, 0.2, 0.9, 1, 0.9, 0.7)
    rumble = np.tanh(2 * (glide(n, 58, 74, 70) + 0.7 * glide(n, 117, 149, 141))) * curve(n, 0, 0.8, 1, 0.8)
    glint = decaying(hz("A6"), size(0.6), [(1, 1, 0.16), (1.51, 0.5, 0.1), (2.76, 0.25, 0.05)]) * rise(size(0.6), 0.002)
    return mix((0, 0.8 * grind / np.abs(grind).max()), (0, 0.18 * dsp.shaped(rumble, dsp.low(900))),
               (0.95, thump(0.4, 140, 66, 0.09, 0.9)), (0.95, 0.6 * burst(0.2, 620, 0.8, 0.03, "stone notch")),
               (0.97, 0.13 * glint * closing(size(0.6))))


def light_beam() -> np.ndarray:
    """Light arrives and stays. One clear chord opens upward and shimmers."""
    n = size(1.7)
    t, beam = times(n), np.zeros(n)
    for i, (note, level) in enumerate((("D5", 0.8), ("A5", 0.8), ("D6", 1.0), ("E6", 0.35), ("A6", 0.55), ("F#7", 0.16))):
        opens = np.clip((t - 0.045 * i) / 0.16, 0, 1) ** 1.5
        shimmer = 1 + 0.32 * np.sin(2 * np.pi * (5.3 + 1.1 * i) * t + 1.7 * i)
        beam += level * opens * shimmer * np.sin(2 * np.pi * hz(note) * t * (1 + 0.0008 * (i % 2)) + i)
    up = sweep(size(0.28), 1500, 3200, 6400, width=2.5, seed="light comes") * hump(size(0.28), 0.8)
    stars = [(0.2 + 0.13 * i, 0.3 * strike("music_box", note, 0.7)) for i, note in enumerate(("A6", "D7", "E7", "A7"))]
    return mix((0, 0.2 * beam * curve(n, 1, 1, 0.75, 0.45, 0.2, 0) * rise(n, 0.01)), (0, 0.25 * up), *stars)


def pod_open() -> np.ndarray:
    """A pod goes pop. Then a bridge rolls out of it, plank by plank."""
    n = size(0.09)
    pop = glide(n, 300, 720, 1150) * hump(n, 0.35)
    m = size(1.0)
    runner = creak(m, 34, 64, "bridge") * curve(m, 0.4, 0.9, 1, 0.3) \
        + 0.4 * grains(m, 110, 2000, 6000, 0.003, "bridge leaves") * hump(m, 0.5)
    planks = []
    for i, note in enumerate(("D4", "E4", "F#4", "A4", "B4", "D5", "F#5")):
        planks += [(0.24 + 0.125 * i, (0.5 + 0.05 * i) * strike("marimba", note, 0.3)), (0.24 + 0.125 * i, 0.4 * step_wood())]
    return mix((0, 1.1 * pop), (0, 0.5 * burst(0.12, 1500, 0.8, 0.018, "husk")), (0.16, 0.4 * runner), *planks,
               (1.16, 0.55 * strike("marimba", "A5", 0.45)), (1.16, 0.5 * thump(0.2, 190, 110, 0.05)))


def basket_lift() -> np.ndarray:
    """The brake lets go, the wheel sings, the rope complains, and then there is only wind."""
    n = size(1.95)
    wheel = (np.sin(angle(curve(n, 240, 330, 372, 366, 380))) + 0.5 * np.sin(angle(curve(n, 487, 668, 752, 741, 768)))) \
        * curve(n, 0, 0.7, 1, 0.7, 0.35, 0) * (0.7 + 0.3 * np.sin(angle(curve(n, 5, 8, 9))))
    rope = creak(n, 16, 34, "lift rope") * curve(n, 0.8, 1, 0.6, 0.35, 0)
    air = sweep(n, 320, 520, 900, 1250, 900, width=0.9, seed="lift wind") * curve(n, 0, 0.3, 0.8, 1, 0)
    turns = [(0.16 + at, level * _tooth(210, 1.0)) for at, level in
             ((0.0, 0.5), (0.3, 0.45), (0.55, 0.4), (0.77, 0.32), (0.97, 0.24), (1.15, 0.16))]
    return mix((0, 0.7 * thump(0.2, 230, 110, 0.05, 0.8)), (0, 0.6 * burst(0.1, 1200, 0.9, 0.014, "brake")), (0.05, 0.13 * wheel),
               (0.05, 0.4 * rope), (0.05, 0.75 * air), *turns)


def throw() -> np.ndarray:
    # A stick turns over and over, further and further away
    n = size(0.55)
    turns = (0.5 + 0.5 * np.sin(angle(curve(n, 11, 15, 17)) - 1.2)) ** 2
    whirl = sweep(n, 750, 1500, 1900, 1500, width=1.5, seed="stick") * (0.12 + 0.88 * turns) * curve(n, 0.8, 1, 0.6, 0.3, 0)
    return mix((0, whirl), (0, 0.35 * thump(0.09, 210, 330, 0.02)))


def idol_palm() -> np.ndarray:
    """A stone hand goes up: wait. Not a threat, more like somebody who holds a door."""
    n = size(1.9)
    bowl = decaying(hz("D3"), n, [(1, 1, 0.8), (1.003, 0.4, 0.8), (2.0, 0.7, 0.7), (3.0, 0.5, 0.55), (4.02, 0.28, 0.4),
                                  (6.03, 0.12, 0.25)])
    fifth = decaying(hz("A3"), n, [(1, 0.55, 0.7), (2.0, 0.3, 0.5), (3.01, 0.12, 0.35)])
    return mix((0, (bowl + fifth) * rise(n, 0.035) * closing(n)), (0, 0.35 * thump(0.3, 120, 74, 0.08)),
               (0, 0.12 * burst(0.16, 520, 0.9, 0.035, "stone palm")))


# --- Crownhaven Atoll: things that hum, and grow louder as one comes closer ----------------
# The game starts them again every 1.1 s, so each one swells and is over before that.

def glass_hum() -> np.ndarray:
    """A glass dome sings to itself, as a rim does under a wet finger. In E flat, like the music of the island."""
    n = size(1.06)
    t, out = times(n), np.zeros(n)
    for i, (note, level) in enumerate((("Eb4", 0.55), ("Bb4", 0.8), ("Eb5", 1.0), ("F5", 0.3), ("Bb5", 0.28), ("Eb6", 0.1))):
        for side in (-1, 1):  # two rims that are almost the same
            out += level * np.sin(2 * np.pi * (hz(note) + side * (0.9 + 0.2 * i)) * t + i * side)
    return out * curve(n, 0, 0.75, 1, 0.8, 0) * (1 + 0.1 * np.sin(2 * np.pi * 5.6 * t))


def beacon_hum() -> np.ndarray:
    """An old machine waits, and has waited for a long time. Its two tones do not quite agree."""
    n = size(1.04)
    t = times(n)
    sag = 1 - 0.018 * np.linspace(0, 1, n) ** 2  # it loses heart towards the end of each breath
    tone = np.zeros(n)
    for f, level in ((hz("D3"), 0.8), (hz("D3") * 1.012, 0.65), (hz("D4"), 0.5), (hz("Eb4"), 0.35), (hz("A3"), 0.45)):
        turn = angle(f * sag)
        tone += level * sum(np.sin(k * turn + k) / k ** 0.8 / (1 + (k * f / 1500) ** 2) for k in range(1, 14))
    wires = noise(n, dsp.band(1500, 6), seed="beacon wires") * (0.5 + 0.5 * np.sin(2 * np.pi * 13 * t))
    relay = [(at, 0.13 * _iron(1750, 0.05, 0.007)) for at in (0.3, 0.72)]
    return mix((0, (dsp.shaped(tone, dsp.peak(520, 0.9, 6)) + 0.35 * wires) * curve(n, 0, 0.8, 1, 0.85, 0)), *relay)


def lapping() -> np.ndarray:
    """Small waves put their hands on a pier, one after another, at night."""
    n = size(1.05)
    out = [(0, 0.5 * noise(n, dsp.band(420, 0.7), dsp.low(1500), seed="night water") * curve(n, 0.1, 0.5, 0.3, 0.5, 0))]
    for i, (at, seconds, f, level) in enumerate(((0.0, 0.42, 520, 1.0), (0.37, 0.3, 700, 0.55), (0.62, 0.4, 450, 0.8))):
        m = size(seconds)
        out.append((at, level * sweep(m, f, f * 1.9, f * 1.2, width=1.0, seed=f"lap {i}") * hump(m, 0.3)))
    rng = seeded("under the pier")
    for i in range(6):
        m, f = size(rng.uniform(0.045, 0.08)), rng.uniform(330, 640)
        out.append((0.1 + 0.14 * i + rng.uniform(0, 0.05), rng.uniform(0.3, 0.7) * glide(m, f, f * 1.5) * hump(m, 0.25)))
    return mix(*out)


def speech() -> np.ndarray:
    """A man makes a speech on an old cylinder. One gets the tone of it and no word. It is as dull as it sounds."""
    n = size(1.04)
    out = np.zeros(n)
    vowels = (((520, 2.5, 1), (1150, 4, 0.6)), ((410, 2.5, 1), (1750, 4, 0.4)), ((610, 2.5, 1), (1050, 4, 0.7)),
              ((380, 2.5, 1), (880, 4, 0.6)), ((490, 2.5, 1), (1350, 4, 0.5)))
    line = curve(n, 122, 118, 120, 113, 115, 104, 96)
    syllables = ((0.0, 0.17, 0.8), (0.18, 0.31, 0.6), (0.33, 0.55, 1.0), (0.57, 0.7, 0.6), (0.72, 1.02, 0.85))
    for i, (start, end, strength) in enumerate(syllables):
        voice = _throat(line, 0.08, (*vowels[i], (2500, 5, 0.25)), 0.08, "minister")
        a, b = size(start), size(end)
        word = np.zeros(n)
        word[a:b] = hump(b - a, 0.35) ** 0.6
        out += strength * voice * word
    wax = synth.wax(n, 3, "speech")
    return synth.through_horn(out) + 0.012 * wax / np.sqrt((wax ** 2).mean()) * np.minimum(1, 8 * hump(n))


def shanty_far() -> np.ndarray:
    """The first three notes of the refrain of the King's shanty, from the horn of a phonograph in another room."""
    notes = tune(KINGS_REFRAIN, 3).notes[:3]
    n, parts = size(1.04), []
    for note, at, seconds in zip(notes, (0.0, 0.27, 0.68), (0.27, 0.41, 0.33)):
        m = size(seconds + 0.02)
        for voice, up, level in (("hum", -15, 1.0), ("concertina", -3, 0.35)):  # A major, as on the cylinder
            sound = synth.VOICES[voice].make(440 * 2 ** ((note.pitch + up - 69) / 12), m, 1.0)
            parts.append((at, level * sound / np.abs(sound).max() * np.minimum(1, (m - np.arange(m)) / size(0.05))))
    song = np.zeros(n)
    laid = mix(*parts)[:n]
    song[:len(laid)] = laid
    wax = synth.wax(n, 3, "shanty")
    return synth.through_horn(song) + 0.012 * wax / np.sqrt((wax ** 2).mean()) * np.minimum(1, 8 * hump(n))


# --- Crownhaven Atoll: old machines and old stone -----------------------------------------

def _plate(low: float, level: float, seed: str) -> np.ndarray:
    """A plate as big as a door falls onto the one before it."""
    return level * mix((0, thump(0.35, low * 1.5, low * 0.7, 0.07, 0.8)), (0, 0.6 * _iron(low * 2.7, 0.5, 0.11)),
                       (0, 0.35 * _iron(low * 6.1, 0.3, 0.05)), (0, 0.7 * burst(0.12, 1500, 0.8, 0.018, seed)))


def shutter() -> np.ndarray:
    """Metal eyelids, as thick as an arm. Three plates fold over, and the window has closed its eye."""
    n = size(0.72)
    slide = sweep(n, 700, 1500, 1100, width=1.4, seed="shutter slides") * curve(n, 0.3, 1, 0.8, 0.9, 0.2)
    scrape = creak(n, 60, 130, "shutter") * curve(n, 0.2, 0.8, 1, 0.6)
    return mix((0, 0.55 * slide), (0, 0.35 * scrape), (0.04, _plate(210, 0.5, "lid 1")), (0.31, _plate(180, 0.65, "lid 2")),
               (0.7, _plate(135, 1.15, "lid 3")), (0.79, 0.2 * _iron(980, 0.12, 0.025)))


def vault_door() -> np.ndarray:
    """The air goes out of the seal, two leaves run apart, and each knocks softly on its side of the wall."""
    n, m = size(0.34), size(0.95)
    hiss = noise(n, dsp.band(4200, 0.7), dsp.high(1400), seed="seal") * curve(n, 1, 0.7, 0.3, 0) * rise(n, 0.004)
    run = np.tanh(1.6 * (glide(m, 88, 132, 140, 104) + 0.6 * glide(m, 177, 266, 281, 209) + 0.3 * glide(m, 531, 798, 843, 627)))
    rails = sweep(m, 900, 1700, 1900, 1200, width=1.2, seed="leaves") * curve(m, 0, 0.8, 1, 0.8, 0.1)
    second = size(0.2)
    return mix((0, 1.1 * hiss), (0, 0.3 * thump(0.12, 240, 150, 0.025)),
               (0.16, 0.32 * dsp.shaped(run, dsp.low(1500)) * curve(m, 0, 0.9, 1, 0.8, 0)),
               (0.16, 0.75 * rails), (1.1, thump(0.3, 170, 88, 0.06, 0.8)), (1.14, 0.7 * thump(0.3, 185, 96, 0.06, 0.8)),
               (1.1, 0.2 * _iron(520, 0.3, 0.06)),
               (1.13, 0.3 * noise(second, dsp.band(3600, 0.9), seed="leaves rest") * hump(second, 0.2)))


def old_lift() -> np.ndarray:
    """It has not moved for a very long time. Chains, a counterweight, a groan, and a bell that is still polite."""
    chain, at, rng = [], 0.12, seeded("lift chain")
    for i in range(27):
        chain.append((at, rng.uniform(0.35, 0.8) * curve(27, 0.3, 1, 1, 0.8, 0.4)[i] * _iron(rng.uniform(1050, 1900), 0.09, 0.016)))
        at += 0.071 + 0.012 * np.cos(i * 0.9)
    n, m = size(1.25), size(1.9)
    groan = np.tanh(2 * (glide(n, 92, 118, 150, 132, 84) + 0.7 * glide(n, 139, 178, 226, 199, 127)))
    groan = dsp.shaped(groan, dsp.high(150), dsp.band(520, 0.7), dsp.low(1800)) * curve(n, 0, 0.8, 1, 0.8, 0)
    wood = creak(n, 14, 30, "lift floor") * curve(n, 0.3, 1, 0.6, 0.8, 0)
    shaft = ring_noise(m, dsp.band(230, 0.7), seed="shaft") * curve(m, 0, 0.7, 1, 0.8, 0)
    return mix((0, 0.8 * _tooth(150, 1.0)), (0.05, 0.13 * shaft), *chain, (0.35, 0.85 * groan), (0.4, 0.35 * wood),
               (1.72, 0.8 * thump(0.4, 120, 62, 0.11, 0.9)), (1.72, 0.45 * _iron(330, 0.4, 0.1)),
               (1.72, 0.5 * burst(0.2, 700, 0.8, 0.04, "weight")),
               (1.98, 0.55 * _bell("A5", 0.75, 0.7)))


def alarm() -> np.ndarray:
    """Two round tones of the old world. It would like to point out, with respect, that you should not be here."""
    parts = []
    for at, note, seconds in ((0.0, "A5", 0.42), (0.36, "F#5", 0.75)):
        n = size(seconds)
        t = times(n)
        tone = sum(g * np.sin(2 * np.pi * k * hz(note) * t + k) for k, g in ((1, 1), (2, 0.35), (3, 0.22), (5, 0.06)))
        parts += [(at, 0.8 * tone * rise(n, 0.012) * fall(n, seconds * 0.45) * closing(n) * (1 + 0.12 * np.sin(2 * np.pi * 8 * t))),
                  (at, 0.35 * strike("glass_bell", note, seconds))]
    return mix(*parts)


def pillar_fall() -> np.ndarray:
    """A crack runs through old stone, the pillar comes down, and somebody catches it."""
    def snap(level: float, low: float, seed: str) -> np.ndarray:
        return level * mix((0, burst(0.12, 1900, 0.6, 0.014, seed)), (0, 0.8 * burst(0.2, 620, 0.8, 0.03, seed + " deep")),
                           (0, 0.5 * thump(0.15, low * 1.6, low, 0.03)))
    rng = seeded("cracks")
    moments = ((0.0, 0.7), (0.13, 0.35), (0.21, 0.5), (0.36, 0.9), (0.43, 0.4))
    cracks = [(at, snap(level, 210 - 60 * at, f"crack {i}")) for i, (at, level) in enumerate(moments)]
    n, m = size(0.62), size(0.9)
    drop = sweep(n, 260, 420, 760, width=0.8, seed="pillar air") * curve(n, 0, 0.3, 1, 0.7)
    grind = ring_noise(n, dsp.band(330, 0.8), dsp.low(1400), seed="pillar grinds") * curve(n, 0.4, 1, 0.8, 0.4)
    rubble = grains(m, 80, 500, 2600, 0.005, "rubble") * curve(m, 1, 0.6, 0.25, 0.1, 0)
    pebbles = [(1.25 + 0.75 * rng.random(), rng.uniform(0.12, 0.3) * step_stone()) for _ in range(7)]
    caught = [(1.0, 1.9 * thump(0.7, 135, 52, 0.17, 1.0)), (1.0, 1.4 * burst(0.3, 520, 0.6, 0.06, "caught")),
              (1.005, 0.8 * _iron(262, 1.1, 0.34)), (1.005, 0.4 * _iron(701, 0.8, 0.2))]  # two gauntlets, one of bronze
    return mix(*cracks, (0.4, 0.5 * drop), (0.4, 0.13 * grind), *caught, (1.02, 0.55 * rubble), *pebbles)


def stone_lift() -> np.ndarray:
    """A very heavy thing leaves the ground. First it does not want to, and then it has to."""
    n = size(1.7)
    rough = np.abs(dsp.shaped(seeded("lift grind", n).standard_normal(n), dsp.low(28)))
    grit = sum(g * noise(n, dsp.band(f, q), seed=f"lift {f}") for f, q, g in ((210, 0.9, 1), (480, 1.0, 0.8), (1250, 1.0, 0.3)))
    grit = grit / grit.std() * (0.2 + 0.8 * rough / rough.max()) * curve(n, 0.7, 1, 0.85, 0.7, 0.45, 0)
    strain = np.tanh(2 * (glide(n, 52, 56, 66, 84, 98) + 0.7 * glide(n, 104, 113, 132, 168, 196)
                          + 0.4 * glide(n, 312, 338, 396, 504, 588)))
    strain = dsp.shaped(strain, dsp.low(1300)) * curve(n, 0, 0.7, 1, 0.8, 0)
    sand = grains(n, 90, 1500, 5000, 0.003, "sand falls") * curve(n, 0, 0.1, 0.5, 1, 0.6, 0)
    return mix((0, 0.8 * thump(0.25, 150, 70, 0.05, 0.8)), (0, 0.5 * grit), (0, 0.3 * strain), (0, 0.22 * sand),
               (0.55, 0.45 * burst(0.15, 760, 0.8, 0.03, "comes free")), (1.62, 0.35 * thump(0.25, 120, 78, 0.06, 0.7)))


def decode() -> np.ndarray:
    """One sign lights up, and then the next. The last one was the hard one."""
    parts = []
    for i, (note, level) in enumerate((("D5", 0.6), ("A5", 0.65), ("E6", 0.7), ("B5", 0.7), ("F#6", 0.8), ("A6", 1.0))):
        at = 0.115 * i + (0.07 if i == 5 else 0)
        n = size(0.5)
        glow = np.sin(2 * np.pi * hz(note) * times(n)) * hump(n, 0.15) * fall(n, 0.2)
        parts += [(at, level * strike("glass_bell", note, 0.75)), (at, 0.25 * level * glow)]
    n = size(0.8)
    return mix(*parts, (0, 0.05 * noise(n, dsp.band(6500, 1.0), seed="signs") * hump(n, 0.7)))


def key_press() -> np.ndarray:
    # A stone key goes down a finger's breadth and lights up
    return mix((0, 0.8 * thump(0.07, 330, 230, 0.012)), (0, 0.4 * burst(0.04, 2100, 1.2, 0.005, "key")),
               (0.008, 0.5 * strike("glass_bell", "A5", 0.2)))


def key_sigh() -> np.ndarray:
    """The keypad had hoped for better. It breathes out like somebody who was going to say something."""
    n = size(0.95)
    line = curve(n, 330, 352, 318, 262, 214, 186) * (1 + 0.008 * np.sin(2 * np.pi * 5 * times(n)))
    open_mouth = _throat(line, 0.03, ((640, 2.0, 1), (1080, 3, 0.6), (2600, 4, 0.2)), 0.5, "sigh")
    closed = _throat(line, 0.03, ((380, 2.0, 1), (820, 3, 0.4), (2300, 4, 0.1)), 0.5, "sigh")
    shut = np.linspace(0, 1, n)
    voice = (open_mouth * (1 - shut) + closed * shut) * curve(n, 0, 0.9, 1, 0.65, 0.3, 0.1, 0)
    air = sweep(n, 2200, 1600, 1000, 700, width=0.8, seed="sigh air") * curve(n, 0.1, 0.8, 1, 0.6, 0.3, 0)
    glass = glide(n, 660, 704, 636, 524, 428, 372) * curve(n, 0, 0.8, 0.8, 0.4, 0.1, 0)
    return voice + 0.55 * air + 0.16 * glass


def thruster() -> np.ndarray:
    """The ship hops over a sandbar: it coughs, it goes, and it comes down again with its whole belly."""
    def cough(level: float, seed: str) -> np.ndarray:
        return level * mix((0, thump(0.16, 230, 110, 0.035, 0.7)), (0, 0.9 * burst(0.16, 760, 0.7, 0.035, seed)),
                           (0.01, 0.3 * burst(0.2, 3400, 0.8, 0.05, seed + " steam")))
    n, m = size(1.05), size(1.0)
    jet = sweep(n, 420, 1500, 2600, 1700, 700, width=0.7, seed="jet") * curve(n, 0.2, 1, 0.9, 0.5, 0)
    whine = (glide(n, 210, 560, 820, 700, 420) + 0.4 * glide(n, 424, 1125, 1650, 1408, 842)) * curve(n, 0.1, 0.9, 1, 0.5, 0)
    wash = sweep(m, 420, 1400, 1100, 800, width=0.6, seed="belly") * rise(m, 0.004) * curve(m, 1, 0.85, 0.45, 0.2, 0.06, 0)
    drops = [(1.68 + 0.09 * i, (0.4 - 0.04 * i) * strike("drip", note, 0.12))
             for i, note in enumerate(("A4", "D5", "F#4", "A5", "E5", "D5"))]
    return mix((0, cough(0.7, "cough 1")), (0.17, cough(0.5, "cough 2")), (0.33, 0.6 * thump(0.35, 150, 64, 0.09, 0.8)),
               (0.33, 1.1 * jet),
               (0.33, 0.2 * whine), (1.36, 1.2 * wash), (1.36, 1.1 * thump(0.4, 165, 58, 0.1, 0.7)), *drops)


# --- Crownhaven Atoll: coins, hands and a cat ---------------------------------------------

def _clink(freq: float, strength: float, seconds: float = 0.12) -> np.ndarray:
    """A coin touches another coin."""
    n = size(seconds)
    disc = decaying(freq, n, [(1, 1, 0.055), (1.007, 0.5, 0.05), (1.62, 0.55, 0.03), (2.41, 0.25, 0.018)])
    return strength * disc * rise(n, 0.0006) * closing(n)


def purse_step() -> np.ndarray:
    """A quiet step, and the coins at his side answer it. Leather keeps them from ringing."""
    boot = mix((0, 0.8 * thump(0.12, 170, 112, 0.022)), (0, 0.35 * burst(0.08, 900, 0.8, 0.012, "quiet sole")))
    coins = [(at, _clink(f, level, 0.09))
             for at, f, level in ((0.045, 2450, 0.34), (0.062, 3020, 0.22), (0.105, 2720, 0.16), (0.15, 3300, 0.07))]
    return mix((0, boot), *coins, (0.04, 0.1 * grains(size(0.13), 9, 2300, 4600, 0.004, "purse") * hump(size(0.13), 0.3)))


def purse_fall() -> np.ndarray:
    """A purse is thrown on the floorboards and bursts open. The coins run away, and one takes its time to lie down."""
    rng, coins = seeded("purse fall"), []
    for i in range(15):
        at, gap, level, f = 0.02 + 0.1 * rng.random(), rng.uniform(0.09, 0.2), rng.uniform(0.35, 0.75), rng.uniform(2200, 3500)
        while level > 0.05 and at < 1.2:  # every coin jumps until it is tired
            coins.append((at, mix((0, _clink(f, level)), (0, 0.5 * level * burst(0.04, 1200, 1, 0.005, "board")))))
            at, gap, level = at + gap, gap * rng.uniform(0.58, 0.72), level * rng.uniform(0.5, 0.68)
    n = size(1.45)
    # The last one rolls in a curve, tips over, and rattles faster and faster until it lies still
    rate = curve(n, 7, 8, 11, 17, 34, 62)
    beats = np.flatnonzero(np.diff(np.floor(np.cumsum(rate) / RATE), prepend=0.0))
    spin = [(at / RATE, (0.24 - 0.17 * at / n) * _clink(2620 - 260 * at / n, 1.0, 0.07)) for at in beats]
    rolling = ring_noise(n, dsp.band(1900, 3), seed="coin rolls") * curve(n, 0.2, 1, 0.8, 0.4, 0.2, 0) * 0.035
    return mix((0, thump(0.3, 180, 92, 0.05, 0.9)), (0, 0.8 * burst(0.15, 850, 0.8, 0.025, "purse lands")), (0, 0.4 * step_wood()),
               *coins, (0.42, rolling), *[(0.42 + at, sound) for at, sound in spin])


def applause() -> np.ndarray:
    """It did not work! A dozen people are delighted. One begins, the others fall in, and somebody says "ah"."""
    rng, parts = seeded("applause"), []
    for i in range(12):
        at, end = (0.0 if i == 0 else rng.uniform(0.12, 0.4)), rng.uniform(1.5, 1.95)
        gap, f, level = rng.uniform(0.16, 0.235), rng.uniform(950, 1900), rng.uniform(0.45, 1.0)
        hand = mix((0, burst(0.06, f, 1.1, 0.009, f"palm {i}")), (0, 0.3 * thump(0.05, f * 0.32, f * 0.24, 0.009)))
        while at < end:
            tired = 1 - 0.55 * max(at - 1.0, 0)
            parts.append((at, level * tired * rng.uniform(0.75, 1.1) * hand))
            at += gap * rng.uniform(0.93, 1.07)
    n = size(0.75)
    for base, level, late in ((170, 0.35, 0.3), (245, 0.28, 0.36)):
        voice = _throat(curve(n, base, base * 1.22, base * 1.12, base * 0.86), 0.15,
                        ((690, 2.5, 1), (1150, 3, 0.7), (2500, 5, 0.25)), 0.25, f"ah {base}")
        parts.append((late, level * voice * curve(n, 0, 1, 0.8, 0.4, 0)))
    return mix(*parts)


def meow() -> np.ndarray:
    """Marmalade is large, orange and has not been fed for at least an hour."""
    m, n = size(0.13), size(0.62)
    purr = _throat(curve(m, 300, 340, 400), 0.4, ((520, 2, 1), (1200, 3, 0.4)), 0.1, "marmalade") \
        * (0.55 + 0.45 * np.sin(2 * np.pi * 27 * times(m)))
    line = curve(n, 400, 560, 640, 615, 560, 470, 360) * (1 + 0.012 * np.sin(2 * np.pi * 7 * times(n)))
    narrow = _throat(line, 0.12, ((480, 2, 1), (1900, 3, 0.45), (2700, 4, 0.3)), 0.06, "marmalade")
    wide = _throat(line, 0.12, ((980, 2.2, 1), (1650, 3, 0.8), (3100, 4, 0.35)), 0.09, "marmalade")
    round_ = _throat(line, 0.12, ((520, 2.2, 1), (900, 3, 0.7), (2500, 4, 0.12)), 0.06, "marmalade")
    x = np.linspace(0, 1, n)
    a, c = np.clip(1 - x / 0.3, 0, 1), np.clip((x - 0.5) / 0.4, 0, 1)
    voice = narrow * a + wide * (1 - a) * (1 - c) + round_ * c
    return mix((0, 0.45 * purr * hump(m, 0.6)), (0.1, voice * curve(n, 0, 0.8, 1, 0.95, 0.75, 0.45, 0)))


# --- Starlight Shoals: a bell that dives, lanterns, ropes, and a man who takes sounds away -----

def _bubble(f: float, seconds: float, strength: float = 1.0) -> np.ndarray:
    """Air on its way up: a round tone that slides up as the bubble grows smaller."""
    n = size(seconds)
    return strength * (glide(n, f, f * 1.12, f * 1.55) + 0.2 * glide(n, 2 * f, 2.24 * f, 3.1 * f)) * hump(n, 0.28)


def diving_bell() -> np.ndarray:
    """The winch lets go, the chain runs out, and a brass bell goes into the water, round and in one piece."""
    rng = seeded("diving bell")
    catch = [(at, level * _iron(860 + 30 * i, 0.09, 0.02)) for i, (at, level) in
             enumerate(((0.0, 0.8), (0.17, 0.6), (0.31, 0.6), (0.43, 0.55), (0.53, 0.5), (0.62, 0.5), (0.7, 0.45), (0.77, 0.4)))]
    chain = [(0.08 + 0.038 * i + rng.uniform(0, 0.012), rng.uniform(0.14, 0.3) * _iron(rng.uniform(1900, 2700), 0.05, 0.009))
             for i in range(24)]
    n, m = size(0.95), size(1.5)
    drum = ring_noise(n, dsp.band(260, 0.9), seed="bell drum") * curve(n, 0, 0.6, 1, 1, 0.3, 0) * 0.12
    brass = decaying(hz("D4"), m, [(1, 1, 0.5), (1.004, 0.5, 0.5), (2.0, 0.5, 0.3), (2.74, 0.3, 0.16), (4.1, 0.12, 0.07)])
    plunge = dsp.shaped(sweep(m, 340, 1100, 820, 560, 400, width=0.8, seed="bell splash"), dsp.low(3600)) * rise(m, 0.012) * curve(m, 1, 0.85, 0.4, 0.16, 0.05, 0)
    after = [(1.3 + 0.1 * i, _bubble(f, 0.11 + 0.008 * i, 0.5 - 0.035 * i))
             for i, f in enumerate((520, 390, 610, 440, 350, 470, 380, 300, 410, 330, 270))]
    return mix((0, thump(0.2, 220, 120, 0.04, 0.7) * 0.6), (0, drum), *[(at, 1.4 * iron) for at, iron in catch + chain], (0.98, 0.3 * brass * rise(m, 0.004) * closing(m)),
               (0.98, 1.4 * plunge), (0.98, 1.1 * thump(0.6, 150, 56, 0.15, 0.8)), *after)


def lantern_rise() -> np.ndarray:
    """Thin paper opens, the little flame takes hold, and the lantern goes up by itself."""
    n, m, k = size(0.55), size(0.6), size(1.75)
    paper = grains(n, 46, 1700, 5200, 0.0028, "lantern paper") * hump(n, 0.35) \
        + 0.35 * noise(n, dsp.band(2900, 0.8), seed="lantern fold") * hump(n, 0.3) ** 2
    flame = sweep(m, 260, 820, 520, 380, width=0.7, seed="lantern flame") * hump(m, 0.25) \
        * (0.75 + 0.25 * np.sin(angle(curve(m, 15, 11, 13))))
    glow = np.zeros(k)
    for i, (note, level) in enumerate((("D4", 0.7), ("A4", 0.8), ("D5", 0.8), ("F#5", 0.7), ("A5", 0.5))):
        opens = np.clip((times(k) - 0.17 * i) / 0.3, 0, 1) ** 1.3
        glow += level * opens * np.sin(2 * np.pi * hz(note) * times(k) + i) * (1 + 0.1 * np.sin(2 * np.pi * (3 + 0.6 * i) * times(k)))
    up = [(0.42 + 0.17 * i, (0.5 - 0.03 * i) * strike("music_box", note, 1.0)) for i, note in
          enumerate(("D5", "A5", "D6", "F#6", "A6"))]
    return mix((0, 0.4 * paper), (0.16, 0.5 * flame), (0.36, 0.17 * glow * curve(k, 0, 0.8, 1, 0.8, 0.35, 0)), *up)


def candle() -> np.ndarray:
    """A match is struck, takes a moment to make up its mind, and the wick of a lantern takes the flame over."""
    n, m, k = size(0.22), size(0.55), size(0.9)
    scratch = grains(n, 60, 2200, 6400, 0.002, "match scratch") * hump(n, 0.6)
    flares = sweep(m, 420, 1500, 760, 420, width=0.8, seed="match flares") * curve(m, 0, 1, 0.45, 0.2, 0.05, 0)
    glow = np.zeros(k)
    for i, (note, level) in enumerate((("D5", 0.6), ("A5", 0.5), ("F#6", 0.2))):
        glow += level * np.sin(2 * np.pi * hz(note) * times(k) + i) * (1 + 0.12 * np.sin(2 * np.pi * (4 + i) * times(k)))
    return mix((0, 0.5 * scratch), (0.16, 0.7 * flares), (0.34, 0.16 * glow * curve(k, 0, 0.7, 1, 0.6, 0.2, 0)),
               (0.42, 0.3 * strike("music_box", "D6", 0.7)))


def ray_song() -> np.ndarray:
    """Something very large goes by behind the glass, and sings to itself. It is not a happy song."""
    n = size(3.4)
    line = curve(n, 98, 104, 131, 123, 98, 82, 78)
    voice = np.zeros(n)
    for i, (times_, level) in enumerate(((1, 1.0), (2.01, 0.45), (3.0, 0.22), (4.03, 0.1))):
        voice += level * np.sin(angle(line * times_ * (1 + 0.004 * np.sin(2 * np.pi * 3.1 * times(n) + i))) + i)
    high = np.sin(angle(curve(n, 392, 415, 523, 466, 392, 330, 311))) * curve(n, 0, 0.3, 0.9, 0.7, 0.25, 0.05, 0)
    water = sweep(n, 180, 420, 300, 160, width=0.9, seed="ray goes by") * hump(n, 0.45)
    return mix((0, 0.6 * voice * curve(n, 0.1, 0.7, 1, 0.85, 0.6, 0.25, 0)), (0, 0.13 * high), (0.35, 0.05 * high), (0, 0.5 * water))


def red_lantern() -> np.ndarray:
    """A lantern that was gold turns red. Its tone bends down by a half step, and stays there."""
    n = size(1.1)
    t, bends = times(n), curve(n, 1, 1, 0.965, 0.944, 0.944, 0.944)
    out = np.zeros(n)
    for i, (note, level) in enumerate((("D4", 0.8), ("A4", 0.6), ("D5", 0.5), ("G#5", 0.22))):
        out += level * np.sin(angle(hz(note) * bends) + i) * (1 + 0.12 * np.sin(2 * np.pi * (6 + i) * t))
    return mix((0, 0.4 * out * curve(n, 1, 0.85, 0.7, 0.45, 0.15, 0) * rise(n, 0.01)), (0, 0.25 * strike("glass_bell", "G#5", 0.4)))


def varek_null() -> np.ndarray:
    """A low iron stroke, and before it can ring, somebody takes the ringing away. Then there is nothing."""
    n = size(0.46)
    iron = decaying(73.4, n, [(1, 0.55, 2.5), (2.02, 0.7, 2.0), (2.98, 0.6, 1.8), (4.17, 0.75, 1.6), (5.43, 0.75, 1.4), (6.79, 0.6, 1.1),
                              (9.2, 0.45, 0.8), (12.6, 0.3, 0.4), (17.3, 0.15, 0.2)]) * rise(n, 0.002)
    out = mix((0, iron), (0, 0.8 * thump(0.3, 170, 73.4, 0.09, 1.0)), (0, 0.6 * burst(0.12, 1300, 0.8, 0.02, "null iron")))[:n]
    gone = size(0.02)  # as quick as it can be without a click
    out[-gone:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(gone) / gone)
    return out


def relay() -> np.ndarray:
    """The relay takes hold of the five cores. They were one chord, and now they go flat, one after the other."""
    whole, out = size(3.0), []
    for i, note in enumerate(("B5", "F#5", "D5", "A4", "D4")):
        leaves = 0.62 + 0.4 * i
        t = times(whole)
        x = np.clip((t - leaves) / 0.42, 0, 1)
        turn = angle(hz(note) * 2 ** (-2.3 * x ** 1.4 / 12))  # a little more than a whole tone down
        tone = np.sin(turn) + 0.32 * np.sin(2 * turn) + 0.12 * np.sin(3.01 * turn)
        light = 1 + 0.12 * np.sin(2 * np.pi * (4.1 + 0.5 * i) * t + i)
        fades = np.where(t < leaves, 1.0, np.exp(-np.maximum(t - leaves - 0.12, 0) / 0.16))
        out += [(0, (0.3 + 0.035 * i) * tone * light * fades * rise(whole, 0.05) * closing(whole)),
                (leaves, 0.2 * _iron(1350 - 130 * i, 0.07, 0.012))]
    grip = mix((0, 0.8 * _iron(620, 0.16, 0.035)), (0.07, 0.6 * _iron(930, 0.12, 0.02)), (0, 0.5 * thump(0.2, 200, 98, 0.04, 0.8)))
    n = size(2.3)
    hum = (np.sin(angle(curve(n, 98, 96, 92))) + 0.7 * np.sin(angle(curve(n, 197, 193, 185))) + 0.4 * np.sin(angle(curve(n, 299, 291, 280))))
    return mix((0, grip), *out, (0.62, 0.16 * hum * curve(n, 0, 0.5, 0.9, 1, 0)))


def vent_breath() -> np.ndarray:
    """Up into the bubbles, and one deep, happy breath."""
    rng, up = seeded("vent"), []
    for i in range(13):
        up.append((0.045 * i + rng.uniform(0, 0.02), _bubble(rng.uniform(380, 640) * (1 + 0.035 * i), rng.uniform(0.07, 0.12), rng.uniform(0.35, 0.8))))
    n, m = size(0.55), size(0.75)
    mouth = ((820, 1.6, 1), (1500, 2.2, 0.8), (2900, 2.5, 0.6))
    raw = seeded("breath in").standard_normal(n)
    drawn = sum(g * dsp.shaped(raw, dsp.band(f, q)) for f, q, g in mouth) * curve(n, 0.05, 0.5, 1, 0.9, 0)
    sigh = _throat(curve(m, 300, 345, 320, 280, 245), 0.05, ((860, 2.2, 1), (1300, 3, 0.7), (2850, 4, 0.3)), 0.5, "happy sigh")
    return mix(*up, (0.42, 0.95 * drawn / np.abs(drawn).max()), (1.05, 0.85 * sigh * curve(m, 0, 0.9, 1, 0.55, 0.2, 0)))


def air_low() -> np.ndarray:
    """One single bubble, and a glass answers it softly: it would be a good moment to look for a vent."""
    return mix((0, _bubble(330, 0.2)), (0.11, 0.22 * strike("glass_bell", "A5", 0.42)), (0.11, 0.12 * strike("glass_bell", "D5", 0.42)))


def air_gone() -> np.ndarray:
    """The last bubbles, then it gets dark, and somebody is put down gently where the air is."""
    rng = seeded("air gone")
    last = [(0.075 * i + rng.uniform(0, 0.03), _bubble(620 - 34 * i, 0.1 + 0.01 * i, 0.85 - 0.06 * i)) for i in range(11)]
    n = size(1.2)
    dark = sweep(n, 900, 520, 300, 210, width=0.7, seed="dark water") * curve(n, 0, 0.7, 1, 0.6, 0)
    down = glide(n, 294, 262, 220, 165) + 0.5 * glide(n, 441, 393, 330, 247)
    return mix(*last, (0.1, 0.55 * dark), (0.15, 0.16 * down * curve(n, 0, 0.8, 1, 0.5, 0)), (1.3, 0.85 * thump(0.45, 140, 74, 0.1, 0.7)),
               (1.3, 0.3 * burst(0.25, 420, 0.8, 0.05, "soft landing")), (1.36, 0.16 * strike("marimba", "D4", 0.5)))


def zip_ride() -> np.ndarray:
    """A pulley runs down a line, and the air begins to whistle. It is much more fun than stairs."""
    n = size(1.2)
    rate = curve(n, 17, 34, 52, 64, 70)
    teeth = np.flatnonzero(np.diff(np.floor(np.cumsum(rate) / RATE), prepend=0.0))
    wheel = [(at / RATE, (0.3 + 0.2 * at / n) * _iron(1500 + 700 * at / n, 0.035, 0.006)) for at in teeth[:-3]]
    line = curve(n, 560, 760, 1080, 1420, 1680) * (1 + 0.006 * np.sin(2 * np.pi * 6.5 * times(n)))
    whistling = np.sin(angle(line)) + 0.12 * np.sin(2 * angle(line))
    air = sweep(n, 900, 1500, 2600, 3600, width=1.1, seed="zip air")
    shape = curve(n, 0.15, 0.6, 0.9, 1, 0)
    return mix((0, 0.34 * whistling * shape), (0, 0.55 * air * shape), (0, 0.4 * thump(0.12, 260, 160, 0.025)), *wheel)


def zip_hook() -> np.ndarray:
    """The hook clicks home, and the line hums under the weight."""
    n = size(0.62)
    turn = angle(hz("A2") * (1 + 0.05 * fall(n, 0.035)))
    line = sum(level * np.sin(k * turn + k) * fall(n, length) for k, level, length in
               ((1, 0.4, 0.26), (2, 0.8, 0.25), (3, 0.9, 0.22), (4, 0.7, 0.18), (6, 0.45, 0.13), (9, 0.2, 0.07)))
    tremble = 1 + 0.25 * np.sin(2 * np.pi * 13 * times(n)) * fall(n, 0.2)
    return mix((0, 0.7 * _iron(2050, 0.06, 0.01)), (0.055, 1.2 * _iron(1420, 0.12, 0.024)), (0.055, 0.5 * thump(0.08, 300, 190, 0.015)),
               (0.07, 0.42 * line * tremble * rise(n, 0.004) * closing(n)))


def gull() -> np.ndarray:
    """One gull, and it is cross. This was its post."""
    def cry(seconds: float, *line: float) -> np.ndarray:
        n = size(seconds)
        turn = angle(curve(n, *line) * (1 + 0.02 * np.sin(2 * np.pi * 31 * times(n))))
        throat = sum(np.sin(k * turn + 0.3 * k * k) / k ** 0.6 for k in range(1, 7))
        rough = np.tanh(0.9 * throat * (1 + 0.45 * np.sin(2 * np.pi * 62 * times(n))))
        return dsp.shaped(rough, dsp.peak(1900, 1.4, 7), dsp.high(500), dsp.low(5200)) * curve(n, 0, 1, 0.95, 0.6, 0)
    return mix((0, cry(0.42, 820, 1290, 1420, 1240, 900)), (0.5, 0.7 * cry(0.15, 900, 1080, 820)), (0.69, 0.6 * cry(0.15, 860, 1010, 760)),
               (0.88, 0.45 * cry(0.17, 800, 930, 680)))


def beam_out() -> np.ndarray:
    """A beam of light goes out. The glass sang as long as it was lit, and now its tone sinks."""
    n = size(1.45)
    t, out = times(n), np.zeros(n)
    sinks = curve(n, 1, 1, 0.95, 0.84, 0.7, 0.6)
    for i, (note, level) in enumerate((("D5", 0.8), ("A5", 0.9), ("D6", 0.7), ("F#6", 0.25))):
        turn = angle(hz(note) * sinks * (1 + 0.0012 * i))
        out += level * (np.sin(turn + i) + 0.15 * np.sin(2.32 * turn)) * (1 + 0.2 * np.sin(2 * np.pi * (5.2 + i) * t + i)) \
            * np.exp(-t * (0.5 + 0.7 * i))
    return mix((0, 0.4 * out * curve(n, 0.9, 1, 0.75, 0.42, 0.15, 0) * rise(n, 0.012)), (0, 0.35 * strike("glass_bell", "D6", 0.6)))


# These two are started again every 1.1 s, like the things that hum on Crownhaven

def kettle() -> np.ndarray:
    """The wind finds the hole in a rock, and the rock whistles as if the tea were ready."""
    n = size(1.04)
    t = times(n)
    flutter = 1 + 0.004 * np.sin(2 * np.pi * 9 * t) + 0.012 * dsp.shaped(seeded("kettle").standard_normal(n), dsp.low(9)) * 12
    line = curve(n, 1150, 1215, 1235, 1215, 1150) * flutter
    steam = 0.5 * ring_noise(n, dsp.band(1200, 14), seed="kettle steam") + 0.12 * ring_noise(n, dsp.band(2600, 1), seed="kettle hiss")
    tone = np.sin(angle(line)) + 0.35 * np.sin(angle(line * 1.497)) + 0.1 * np.sin(2 * angle(line))
    wind_under = 0.2 * ring_noise(n, dsp.band(480, 0.8), seed="kettle wind")
    return (0.8 * tone * (0.8 + 0.2 * np.sin(2 * np.pi * 9 * t)) + steam + wind_under) * curve(n, 0, 0.75, 1, 0.8, 0)


def wind_chimes() -> np.ndarray:
    """Net weights on strings: fired clay and a few shells. The wind plays them, and it has no tune in mind."""
    n = size(1.04)
    parts = [(0, 0.05 * ring_noise(n, dsp.band(900, 0.7), seed="chime wind") * curve(n, 0, 0.8, 1, 0.7, 0))]
    for at, note, level in ((0.03, "D6", 0.55), (0.15, "A5", 0.8), (0.21, "F#6", 0.35), (0.4, "B5", 0.9), (0.47, "E6", 0.45),
                            (0.63, "D6", 0.6), (0.78, "A5", 0.3)):
        m = n - size(at)
        clay = decaying(hz(note), m, [(1, 1, 0.085), (1.008, 0.4, 0.08), (2.71, 0.35, 0.035), (5.2, 0.12, 0.012)]) * rise(m, 0.0008)
        parts += [(at, level * clay * closing(m)), (at, 0.1 * level * burst(0.02, 3300, 1.2, 0.003, f"clay {at}"))]
    return mix(*parts) * curve(n, 1, 1, 1, 1, 0.6, 0)


def static_wall() -> np.ndarray:
    """A wall of Static stands up out of the sea. When one has understood what it is, it is gone, and so are they."""
    n = size(1.32)
    up = curve(n, 0.04, 0.14, 0.32, 0.62, 1)
    turn = [angle(curve(n, f, f * 1.05, f * 1.22, f * 1.5)) for f in (58, 61.5, 116, 123.5, 246, 262)]
    buzz = np.tanh(1.6 * sum(np.sin(a + k) / (1 + 0.2 * k) for k, a in enumerate(turn)))
    gate = np.repeat(seeded("wall gate").random(n // size(0.025) + 1) > 0.22, size(0.025))[:n].astype(float)
    gate = 0.35 + 0.65 * dsp.shaped(gate, dsp.low(200))
    hiss = sweep(n, 700, 1500, 2700, 4200, width=0.7, seed="wall hiss")
    cracks = grains(n, 70, 1800, 5200, 0.004, "wall cracks")
    wall = (0.5 * buzz + 0.9 * hiss * gate + 0.5 * cracks) * up
    gone = size(0.07)
    wall[-gone:] *= (0.5 + 0.5 * np.cos(np.pi * np.arange(gone) / gone)) ** 1.5
    left = [(1.36 + at, level * burst(0.03, 2900, 1.5, 0.004, f"wall {at}")) for at, level in ((0.0, 0.3), (0.07, 0.16), (0.16, 0.08))]
    return mix((0, wall), (1.26, 0.35 * thump(0.25, 120, 60, 0.05, 0.6)), *left)


# --- list ---------------------------------------------------------------------------------

SOUNDS: tuple[Callable[[], np.ndarray], ...] = (
    menu_move, menu_confirm, menu_cancel, menu_error, text_tick, save_bell, door, chest_open, item_get,
    level_up, step_sand, step_grass, step_stone, step_wood, step_water, hit_light, hit_heavy, hit_critical,
    miss, heal, revive, defeat_enemy, flee, champ_bark, champ_sniff, champ_whine, sophie_bark, sophie_growl,
    sophie_huff, dogs_snore, water_splash, water_drip, surf, wind, windmill, bell_harbor, static_hum,
    core_wake, element_physical, element_nature, element_water, element_wind, element_fire, element_light,
    element_time, element_static, status_stun, status_slow, status_haste, status_regen, status_shielded,
    status_guard_break, status_blind, status_sleep, status_bound,
    step_metal, gears, winch, neon_buzz, coin, sea_sync, sails, bells, tram, ship_horn, lever, valve, water_level,
    kitten, parrot, note_1, note_2, note_3, awning_bounce, awning_tear, parcel, stamp, crane_hook, cargo, cheer,
    race_tick, fountain, vault,
    rain, crickets, frogs, kids_cheer, dino_roar, raptor, munch, kazoo, vines, dust_puff, water_wheel, mirror_turn,
    light_beam, pod_open, basket_lift, throw, idol_palm,
    glass_hum, beacon_hum, lapping, speech, shanty_far, shutter, vault_door, old_lift, alarm, pillar_fall, stone_lift,
    decode, key_press, key_sigh, purse_step, purse_fall, applause, meow, thruster,
    diving_bell, lantern_rise, varek_null, relay, vent_breath, air_low, air_gone, zip_ride, zip_hook, gull, beam_out, kettle,
    wind_chimes, static_wall, candle, ray_song, red_lantern)

LOOPS = {"dogs_snore", "water_drip", "surf", "wind", "windmill", "static_hum", "rain", "crickets"}

# Most effects are made at the -14 LUFS of docs/ASSET_LAYOUT.md. These are quieter on purpose,
# because they repeat many times a minute or lie under the music.
QUIETER = {"text_tick": -26.0, "menu_move": -20.0, "menu_cancel": -17.0, "menu_confirm": -16.0,
           "step_sand": -23.0, "step_grass": -23.0, "step_stone": -23.0, "step_wood": -23.0, "step_water": -21.0,
           "door": -18.0, "champ_sniff": -20.0, "sophie_huff": -18.0, "miss": -17.0,
           "surf": -24.0, "wind": -26.0, "windmill": -24.0, "water_drip": -24.0, "dogs_snore": -23.0,
           "static_hum": -28.0,
           "step_metal": -23.0, "race_tick": -20.0, "neon_buzz": -25.0, "note_1": -17.0, "note_2": -17.0,
           "note_3": -17.0, "coin": -17.0, "gears": -16.0, "winch": -17.0, "lever": -17.0, "valve": -18.0,
           "water_level": -17.0, "tram": -18.0, "sails": -17.0, "ship_horn": -16.0, "kitten": -17.0,
           "parrot": -16.0, "stamp": -16.0, "parcel": -16.0, "vault": -17.0, "awning_bounce": -16.0,
           "cheer": -16.0,
           "rain": -26.0, "crickets": -29.0, "frogs": -19.0, "kids_cheer": -16.0, "raptor": -18.0, "munch": -18.0,
           "kazoo": -16.0, "vines": -17.0, "dust_puff": -16.0, "water_wheel": -17.0, "mirror_turn": -16.0,
           "light_beam": -17.0, "pod_open": -16.0, "basket_lift": -17.0, "throw": -18.0, "idol_palm": -16.0,
           "glass_hum": -22.0, "beacon_hum": -20.0, "lapping": -23.0, "speech": -20.0, "shanty_far": -19.0,
           "shutter": -16.0, "vault_door": -17.0, "old_lift": -16.0, "alarm": -18.0, "decode": -17.0, "key_press": -20.0,
           "key_sigh": -18.0, "purse_step": -26.0, "purse_fall": -16.0, "applause": -17.0, "meow": -17.0,
           "diving_bell": -16.0, "lantern_rise": -18.0, "relay": -16.0, "vent_breath": -17.0, "air_low": -20.0, "air_gone": -18.0,
           "zip_ride": -17.0, "zip_hook": -17.0, "gull": -18.0, "beam_out": -17.0, "kettle": -22.0, "wind_chimes": -24.0,
           "static_wall": -15.0}


def target(name: str) -> float:
    return QUIETER.get(name, dsp.SOUND_LOUDNESS)


def _trimmed(x: np.ndarray) -> np.ndarray:
    """Cuts silence at both ends and fades the last 10 ms."""
    heard = np.flatnonzero(np.abs(x) > np.abs(x).max() * dsp.db(-54))
    x = x[max(heard[0] - 20, 0):heard[-1] + 1].copy()
    end = min(size(0.01), len(x) // 3)
    x[-end:] *= np.linspace(1, 0, end)
    x[:20] *= np.linspace(0, 1, 20)
    return x


def _quiet_start(x: np.ndarray) -> np.ndarray:
    """Turns a loop so that its seam falls where a sound has just faded into a quiet moment.

    Any such moment will do. The very quietest one would depend on rounding errors.
    """
    power = np.convolve(np.concatenate([x[-1000:], x, x[:1000]]) ** 2, np.ones(2001), mode="valid")
    quiet = power < power.min() + power.max() * 3e-3
    x = np.roll(x, -int(np.argmax(quiet & ~np.roll(quiet, 1))))
    return np.roll(x, -int(np.argmax((x[:-1] <= 0) & (x[1:] > 0))) - 1)


def make(index: int) -> tuple[str, float]:
    sound = SOUNDS[index]
    name = sound.__name__
    if name in LOOPS:
        x = dsp.shaped(sound(), dsp.high(45), dsp.low(12000), wrap=True)
        x = _quiet_start(x)
        x = x * dsp.db(target(name) - dsp.loudness(x))
        assert np.abs(x).max() < dsp.db(dsp.PEAK_LIMIT - 1.3), f"{name}: a limiter would break the loop"
    else:
        x = np.pad(sound(), (0, size(0.3)))
        x = _trimmed(dsp.shaped(x, dsp.high(45), dsp.low(12000)))
        x = dsp.leveled(x, target(name))
    dsp.save(f"sounds/{name}", x)
    return name, len(x) / RATE


if __name__ == "__main__":
    names = [sound.__name__ for sound in SOUNDS]
    only = sys.argv[1:] or names
    unknown = [name for name in only if name not in names]
    if unknown:
        sys.exit(f"no such sound: {', '.join(unknown)}")
    with ProcessPoolExecutor() as pool:
        for made, seconds in pool.map(make, [names.index(name) for name in only]):
            print(f"{made}: {seconds:.2f} s")
    # The name of the file without .ogg, and the second to jump back to: these loop as a whole
    dsp.save_loops("sounds/loops.json", {name: 0.0 for name in LOOPS})
