"""Music as note data: a short text notation, chord symbols and accompaniment patterns.

Notes:  "E5:1.5 D5:.5 -:2 | G5 A5 B5 -"
        pitch, colon, length in beats; `-` is a rest; without a length the last one counts.
        `|` must fall on a bar line, which catches most writing mistakes. `!` plays louder.
Chords: "C | F G | Am7" shares each bar evenly between its chords.
Every tune is written in C major or A minor. The song's `key` moves it.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass, field, replace
from fractions import Fraction

NAMES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
QUALITIES = {
    "": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 7, 10), "m7": (0, 3, 7, 10),
    "maj7": (0, 4, 7, 11), "6": (0, 4, 7, 9), "m6": (0, 3, 7, 9), "add9": (0, 4, 7, 2),
    "sus4": (0, 5, 7), "sus2": (0, 2, 7), "dim": (0, 3, 6), "5": (0, 7),
    "69": (0, 4, 7, 9, 2),
}


@dataclass(frozen=True)
class Note:
    start: Fraction
    length: Fraction
    pitch: int  # MIDI number; 0 for a drum
    velocity: float = 1.0
    drum: str = ""


@dataclass(frozen=True)
class Chord:
    start: Fraction
    length: Fraction
    name: str
    root: int
    tones: tuple[int, ...]  # pitch classes, root first
    bass: int


@dataclass(frozen=True)
class Part:
    """What one channel plays for a while."""
    notes: tuple[Note, ...]
    length: Fraction

    def __add__(self, other: Part) -> Part:
        moved = tuple(replace(n, start=n.start + self.length) for n in other.notes)
        return Part(self.notes + moved, self.length + other.length)

    def __mul__(self, times: int) -> Part:
        out = Part((), Fraction(0))
        for _ in range(times):
            out = out + self
        return out

    def up(self, half_tones: int) -> Part:
        return Part(tuple(replace(n, pitch=n.pitch + half_tones) for n in self.notes), self.length)

    def vel(self, factor: float) -> Part:
        return Part(tuple(replace(n, velocity=n.velocity * factor) for n in self.notes), self.length)

    def short(self, most: str) -> Part:
        """Lets no note ring longer than `most` beats."""
        return Part(tuple(replace(n, length=min(n.length, Fraction(most))) for n in self.notes), self.length)

    def after(self, beats: int) -> Part:
        """What is left when the first `beats` beats are cut away."""
        left = [n for n in self.notes if n.start + n.length > beats]
        return Part(tuple(replace(n, start=max(n.start, Fraction(beats)) - beats,
                                  length=n.start + n.length - max(n.start, Fraction(beats))) for n in left), self.length - beats)

    def accents(self, grid: str, step: str = "1/2", strong: float = 1.3, weak: float = 0.8) -> Part:
        """Notes on an `x` of the repeating grid play louder, the others softer."""
        signs = grid.replace(" ", "")

        def at(n: Note) -> float:
            return n.velocity * (strong if signs[int(n.start / Fraction(step)) % len(signs)] == "x" else weak)
        return Part(tuple(replace(n, velocity=at(n)) for n in self.notes), self.length)

    def backwards(self) -> Part:
        """The same notes from the end to the start."""
        return Part(tuple(replace(n, start=self.length - n.start - n.length) for n in reversed(self.notes)),
                    self.length)

    def drifts(self, *late: str) -> Part:
        """A player who does not keep the tempo of the others: so many beats late (with a minus: early), at
        evenly spaced moments from the first beat to the end."""
        by = [Fraction(x) for x in late]
        assert by[0] == by[-1] == 0, "whoever drifts has to come back"

        def heard(beat: Fraction) -> Fraction:
            at = beat / self.length * (len(by) - 1)
            i = min(int(at), len(by) - 2)
            return beat + by[i] + (by[i + 1] - by[i]) * (at - i)
        return Part(tuple(replace(n, start=heard(n.start), length=heard(n.start + n.length) - heard(n.start))
                          for n in self.notes), self.length)

    def grow(self, first: float, last: float) -> Part:
        """Gets louder or softer from the first note to the end."""
        def at(n: Note) -> float:
            return n.velocity * (first + (last - first) * float(n.start / self.length))
        return Part(tuple(replace(n, velocity=at(n)) for n in self.notes), self.length)


def pitch(name: str) -> int:
    found = re.fullmatch(r"([A-G])([#b]?)(-?\d)", name)
    assert found, f"bad pitch {name}"
    letter, sign, octave = found.groups()
    return 12 * (int(octave) + 1) + NAMES[letter] + {"#": 1, "b": -1, "": 0}[sign]


def tune(text: str, beats: int = 4) -> Part:
    notes, at, length = [], Fraction(0), Fraction(1)
    for word in text.split():
        if word == "|":
            assert at % beats == 0, f"bar line at beat {float(at)} in: {text[:60]}"
            continue
        name, _, size = word.rstrip("!").partition(":")
        if size:
            length = Fraction(size)
        if name != "-":
            notes.append(Note(at, length, pitch(name), 1.25 if word.endswith("!") else 1.0))
        at += length
    assert at % beats == 0, f"last bar is not full in: {text[:60]}"
    return Part(tuple(notes), at)


def rest(bars: int, beats: int = 4) -> Part:
    return Part((), Fraction(bars * beats))


def chords(text: str, beats: int = 4) -> list[Chord]:
    out = []
    for i, bar in enumerate(text.split("|")):
        names = bar.split()
        for j, name in enumerate(names):
            top, _, under = name.partition("/")
            found = re.fullmatch(r"([A-G][#b]?)(.*)", top)
            assert found and found[2] in QUALITIES, f"bad chord {name}"
            root = pitch(found[1] + "4") % 12
            size = Fraction(beats, len(names))
            out.append(Chord(i * beats + j * size, size, name, root,
                             tuple((root + q) % 12 for q in QUALITIES[found[2]]),
                             pitch(under + "4") % 12 if under else root))
    return out


def _ladder(chord: Chord, lowest: int) -> list[int]:
    """Chord tones upward from a fixed lowest pitch, so chords change by small steps."""
    return [p for p in range(lowest, lowest + 36) if p % 12 in chord.tones]


def _steps(harmony: list[Chord], pattern: str, step: Fraction,
           early: str = "0") -> Iterator[tuple[Chord, str, Fraction, Fraction]]:
    """Walks a repeating pattern: chord, sign, start, length up to the next sign.

    With `early`, a note already belongs to the chord that comes so many beats later, as in a son.
    """
    total = harmony[-1].start + harmony[-1].length
    signs = pattern.replace(" ", "")
    hits = [i for i in range(int(total / step)) if signs[i % len(signs)] != "."]
    for n, i in enumerate(hits):
        start = i * step
        end = hits[n + 1] * step if n + 1 < len(hits) else total
        heard = start + Fraction(early) if start + Fraction(early) < total else start
        chord = next(c for c in harmony if c.start <= heard < c.start + c.length)
        yield chord, signs[i % len(signs)], start, end - start


def pick(harmony: list[Chord], pattern: str, lowest: str, step: str = "1/2", early: str = "0") -> Part:
    """Broken chords. A digit is a chord tone counted up from `lowest`, `x` a rest."""
    notes = [Note(start, length, _ladder(chord, pitch(lowest))[int(sign)])
             for chord, sign, start, length in _steps(harmony, pattern, Fraction(step), early)
             if sign != "x"]
    return Part(tuple(notes), harmony[-1].start + harmony[-1].length)


def bass(harmony: list[Chord], pattern: str, lowest: str, step: str = "1/2", early: str = "0") -> Part:
    """R root, 5 fifth, 3 third, 8 octave, x rest. The root lies in the octave above `lowest`."""
    low, notes = pitch(lowest), []
    for chord, sign, start, length in _steps(harmony, pattern, Fraction(step), early):
        if sign == "x":
            continue
        root = low + (chord.bass - low) % 12
        up = {"R": 0, "8": 12, "3": (chord.tones[1] - root) % 12,
              "5": (chord.tones[2] - root) % 12}[sign]
        notes.append(Note(start, length, root + up))
    return Part(tuple(notes), harmony[-1].start + harmony[-1].length)


def hold(harmony: list[Chord], index: int, lowest: str) -> Part:
    """One voice of held chords. A tone that stays the same is not struck again."""
    notes: list[Note] = []
    for chord in harmony:
        p = _ladder(chord, pitch(lowest))[index]
        last = notes[-1] if notes else None
        if last and last.pitch == p and last.length < 8:
            notes[-1] = replace(last, length=last.length + chord.length)
        else:
            notes.append(Note(chord.start, chord.length, p))
    return Part(tuple(notes), harmony[-1].start + harmony[-1].length)


def drums(grid: str, sounds: dict[str, tuple[str, float]], bars: int, per_bar: int = 16,
          beats: int = 4, fill: str = "") -> Part:
    """A drum grid that repeats, `per_bar` signs to the bar. `fill` replaces the last bar."""
    clean, last = grid.replace(" ", ""), fill.replace(" ", "")
    assert len(clean) % per_bar == 0 and len(last) in (0, per_bar), f"bad drum grid {grid}"
    step = Fraction(beats, per_bar)
    signs = [clean[i % len(clean)] for i in range(bars * per_bar)]
    if last:
        signs[-per_bar:] = last
    hits = [i for i, s in enumerate(signs) if s != "."]
    notes = []
    for n, i in enumerate(hits):
        name, velocity = sounds[signs[i]]
        end = hits[n + 1] if n + 1 < len(hits) else len(signs)
        notes.append(Note(i * step, min((end - i) * step, Fraction(2)), 0, velocity, name))
    return Part(tuple(notes), Fraction(bars * beats))


@dataclass
class Channel:
    voice: str
    level: float  # loudness against the leading channel, in dB
    pan: float = 0.0  # -1 left, 1 right
    echo: float = 0.3
    melodic: bool = False  # the harmony check looks closely at these
    # A real player: how many cents flat or sharp, how many cents a note may miss that by, and how many
    # seconds it may come late. All 0 for a player who is exact.
    cents: float = 0.0
    wander: float = 0.0
    loose: float = 0.0


@dataclass
class Song:
    name: str
    bpm: float
    key: int  # half tones above C major or A minor
    key_name: str
    form: str
    channels: dict[str, Channel]
    beats: int = 4
    swing: float = 0.0  # how late the second half of a beat falls, 0 to 0.33
    echo_time: float = 0.21
    room: float = 0.0  # seconds a room rings on; 0 plays without one
    loops: bool = True
    cylinder: bool = False  # heard from an old wax cylinder, through a small horn
    sunken: bool = False  # heard through a lot of water
    seam: int = 0  # bars by which the loop starts later than it must, when the encoder needs a calmer place
    exceptions: tuple[tuple[int, str, str], ...] = ()  # bar, channel, reason
    notes: dict[str, list[Note]] = field(default_factory=dict)
    harmony: list[Chord] = field(default_factory=list)
    length: Fraction = Fraction(0)
    intro: Fraction = Fraction(0)

    def add(self, harmony: str, intro: bool = False, **parts: Part) -> None:
        """Adds a section. Channels that are not named rest."""
        section = chords(harmony, self.beats)
        size = section[-1].start + section[-1].length
        for name, part in parts.items():
            assert name in self.channels, f"{self.name}: no channel {name}"
            assert part.length == size, (f"{self.name}: {name} is {float(part.length)} beats long "
                                         f"in a section of {float(size)}")
            self.notes.setdefault(name, []).extend(
                replace(n, start=n.start + self.length) for n in part.notes)
        self.harmony.extend(replace(c, start=c.start + self.length) for c in section)
        self.length += size
        if intro:
            self.intro = self.length

    def seconds(self, beat: Fraction) -> float:
        whole = beat.numerator // beat.denominator
        part = float(beat - whole)
        half = 0.5 + self.swing / 2
        part = part * 2 * half if part < 0.5 else half + (part * 2 - 1) * (1 - half)
        return (whole + part) * 60 / self.bpm
