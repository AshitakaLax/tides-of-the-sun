"""Makes every sound effect: assets/sounds/*.ogg, and assets/sounds/loops.json for the loops.

Each function below is one sound, named like its file. Tuned effects use the notes of D major,
the home key of the game, so that they sit inside most of the music.
"""

from __future__ import annotations

from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import dsp
import synth
from dsp import RATE
from score import pitch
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


# --- list ---------------------------------------------------------------------------------

SOUNDS: tuple[Callable[[], np.ndarray], ...] = (
    menu_move, menu_confirm, menu_cancel, menu_error, text_tick, save_bell, door, chest_open, item_get,
    level_up, step_sand, step_grass, step_stone, step_wood, step_water, hit_light, hit_heavy, hit_critical,
    miss, heal, revive, defeat_enemy, flee, champ_bark, champ_sniff, champ_whine, sophie_bark, sophie_growl,
    sophie_huff, dogs_snore, water_splash, water_drip, surf, wind, windmill, bell_harbor, static_hum,
    core_wake, element_physical, element_nature, element_water, element_wind, element_fire, element_light,
    element_time, element_static, status_stun, status_slow, status_haste, status_regen, status_shielded,
    status_guard_break, status_blind, status_sleep, status_bound)

LOOPS = {"dogs_snore", "water_drip", "surf", "wind", "windmill", "static_hum"}

# Most effects are made at the -14 LUFS of docs/ASSET_LAYOUT.md. These are quieter on purpose,
# because they repeat many times a minute or lie under the music.
QUIETER = {"text_tick": -26.0, "menu_move": -20.0, "menu_cancel": -17.0, "menu_confirm": -16.0,
           "step_sand": -23.0, "step_grass": -23.0, "step_stone": -23.0, "step_wood": -23.0, "step_water": -21.0,
           "door": -18.0, "champ_sniff": -20.0, "sophie_huff": -18.0, "miss": -17.0,
           "surf": -24.0, "wind": -26.0, "windmill": -24.0, "water_drip": -24.0, "dogs_snore": -23.0,
           "static_hum": -28.0}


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
    with ProcessPoolExecutor() as pool:
        for made, seconds in pool.map(make, range(len(SOUNDS))):
            print(f"{made}: {seconds:.2f} s")
    # The name of the file without .ogg, and the second to jump back to: these loop as a whole
    dsp.save_loops("sounds/loops.json", {name: 0.0 for name in LOOPS})
