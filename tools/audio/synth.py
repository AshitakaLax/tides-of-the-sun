"""The synthesizer: a dozen voices, a drum kit, an echo and the mixer that renders a Song.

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
from score import Song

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


DRUMS: dict[str, Callable[[int], np.ndarray]] = {
    "low": lambda n: _skin(n, 98, 0.26, 0.10, 0.35, 900),
    "open": lambda n: _skin(n, 196, 0.17, 0.05, 0.4, 1500),
    "tap": lambda n: 0.7 * _skin(n, 236, 0.04, 0.03, 0.5, 1900),
    "slap": lambda n: _skin(n, 310, 0.06, 0.03, 1.5, 2300),
    "shake": lambda n: _rattle(n, 6000, 0.018, 0.03),
    "brush": lambda n: _rattle(n, 4800, 0.03, 0.03),
    "boom": _boom, "snare": _snare, "clap": _clap, "clank": _clank, "block": _block,
    "tick": _tick, "crash": _crash,
}


# --- the mixer ----------------------------------------------------------------------------

@lru_cache(maxsize=4096)
def _sound(voice: str, drum: str, pitch: int, held: int, velocity: float) -> np.ndarray:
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
    for note in song.notes.get(name, []):
        first = round(song.seconds(note.start) * RATE)
        held = round(song.seconds(note.start + note.length) * RATE) - first
        starts.append((first, held, note))
        if song.loops and note.start >= song.intro and first + body < total:
            starts.append((first + body, held, note))
    starts.sort(key=lambda s: s[0])
    out = np.zeros(total)
    cut = RATE // 100  # a new note fades the old one out in 10 ms
    for i, (first, held, note) in enumerate(starts):
        pitch = note.pitch + song.key if note.pitch else 0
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
        loop_start = head + round(int(np.ceil(SETTLE / bar)) * bar * RATE) - RATE // 40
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
    # A little presence, then the soft top of an old console
    mix = dsp.shaped(dry + echoed(send, song.echo_time), dsp.high(35), dsp.peak(4200, 0.6, 5.0),
                     dsp.low(11000))
    if not song.loops:
        mix = mix[:end]
        mix[-RATE:] *= np.linspace(1, 0, RATE)[:, None] ** 2
    return dsp.leveled(mix, dsp.MUSIC_LOUDNESS)[:end], loop_start
