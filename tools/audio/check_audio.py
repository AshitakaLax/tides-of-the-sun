"""Checks every finished sound file and the note data behind the music. Exits with 1 on a fault.

    python tools/audio/check_audio.py

The limits come from docs/ASSET_LAYOUT.md, section Sound, and the list of files from
docs/ASSETS.csv. Loudness is the integrated LUFS of ITU-R BS.1770-4. A sound shorter than 0.4 s
holds no full measuring block, so it is measured by its loudest 0.1 s with the same weighting
(dsp.short_loudness). The run also breaks sounds on purpose and fails if a test does not notice.
"""

from __future__ import annotations

import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import soundfile

import dsp
import make_sounds
import songs
import theory
from dsp import RATE

MILESTONES = ("1", "2", "3", "4", "5")
MUSIC_WINDOW, SOUND_WINDOW = 1.0, 1.5  # LU to both sides of the target
MOST_BYTES = {"1": 12_000_000, "2": 8_000_000, "3": 8_000_000, "4": 10_000_000, "5": 9_000_000}  # for all sound of a milestone together


@dataclass
class File:
    name: str  # without .ogg
    music: bool
    path: Path
    loop_start: int | None  # in samples
    milestone: str = "1"


def expected() -> list[File]:
    loops = {}
    for folder in ("music", "sounds"):
        path = dsp.ASSETS / folder / "loops.json"
        loops[folder] = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    out = []
    with (dsp.ROOT / "docs" / "ASSETS.csv").open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            if row["kind"] in ("music", "sound") and row["milestone"] in MILESTONES:
                path = dsp.ROOT / row["file"]
                start = loops[path.parent.name].get(path.stem)
                out.append(File(path.stem, row["kind"] == "music", path,
                                None if start is None else round(start * RATE), row["milestone"]))
    return out


# --- one file -----------------------------------------------------------------------------

def level_faults(x: np.ndarray, target: float, window: float) -> list[str]:
    if not np.isfinite(x).all():
        return ["holds samples that are not numbers"]
    out, top = [], np.abs(x).max()
    if top >= dsp.db(dsp.PEAK_LIMIT):
        out.append(f"peaks at {20 * np.log10(top):.2f} dBFS")
    flat = np.abs(x) > top * 0.9999
    flat = flat.reshape(len(x), -1)
    run = np.lib.stride_tricks.sliding_window_view(flat, 8, axis=0).all(axis=-1) if len(x) > 8 else flat
    if run.any():
        out.append("is clipped: eight samples in a row sit at the peak")
    offset = np.abs(x.mean(axis=0)).max()
    if offset > 0.002:
        out.append(f"has a DC offset of {offset:.4f}")
    loud = dsp.loudness(x)
    if abs(loud - target) > window:
        out.append(f"measures {loud:.1f} LUFS, wanted {target:.0f}")
    return out


def edge_faults(x: np.ndarray, plays_once: bool, music: bool) -> list[str]:
    out, size = [], np.abs(x) if x.ndim == 1 else np.abs(x).max(axis=1)
    first = int(np.argmax(size > size.max() * 0.01))
    if not music and first > RATE * 0.03:
        out.append(f"starts with {1000 * first / RATE:.0f} ms of silence")
    if plays_once and size[-RATE // 1000:].max() > size.max() * 0.02:
        out.append("stops abruptly")
    return out


def _bands(x: np.ndarray) -> np.ndarray:
    """Level in dB of 24 bands from 60 Hz to 15 kHz, not lower than 70 dB under full scale."""
    power = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2 / len(x) ** 2
    bins = np.fft.rfftfreq(len(x), 1 / RATE)
    edges = np.geomspace(60, 15000, 25)
    return np.array([10 * np.log10(power[(bins >= a) & (bins < b)].sum() + 1e-7)
                     for a, b in zip(edges, edges[1:])])


def _click(x: np.ndarray, at: int) -> float:
    """Energy above 5 kHz in the 2 ms around a point. A click lights up the whole spectrum."""
    piece = x[max(at - 1024, 0):at + 1024]
    fast = dsp.shaped(piece, dsp.high(5000), dsp.high(5000))
    middle = min(at, 1024)
    return float(np.sqrt((fast[middle - 44:middle + 44] ** 2).mean()))


def seam_faults(x: np.ndarray, start: int) -> list[str]:
    """Compares the jump from the last sample to the loop start with ordinary moments nearby."""
    if x.ndim == 2:
        found = seam_faults(x[:, 0], start) + seam_faults(x[:, 1], start)
        return list(dict.fromkeys(found))
    if not 0 <= start < len(x) - RATE:
        return [f"loop start {start} is not inside the file"]
    out, n, floor = [], 2048, 1e-4
    joined = np.concatenate([x[-n:], x[start:start + n]])
    steps = np.abs(np.diff(x))
    jump = abs(joined[n] - joined[n - 1])
    if jump > max(np.quantile(steps, 0.999), floor):
        out.append(f"jumps by {jump:.4f} at the loop point")
    bend = abs(joined[n + 1] - joined[n] - (joined[n - 1] - joined[n - 2]))
    if bend > max(np.quantile(np.abs(np.diff(x, 2)), 0.999), floor):
        out.append(f"changes slope by {bend:.4f} at the loop point")
    spots = np.linspace(n, len(x) - n, 300).astype(int)
    if _click(joined, n) > max(np.quantile([_click(x, at) for at in spots], 0.99), floor):
        out.append("clicks at the loop point")
    # The spectrum before and after, against the same comparison all over the file
    normal = [np.abs(_bands(x[at - n:at]) - _bands(x[at:at + n])).mean() for at in spots]
    if start >= n:  # a beat often begins right after the seam, as it does in the first pass
        normal += [1.1 * np.abs(_bands(x[start - n:start]) - _bands(x[start:start + n])).mean()] * 4
    change = np.abs(_bands(joined[:n]) - _bands(joined[n:])).mean()
    if change > np.quantile(normal, 0.99):
        out.append(f"changes its spectrum by {change:.1f} dB at the loop point")
    if start >= n:
        # The end of the file has to be the same music as the moment before the loop start
        before, end = x[start - n:start], x[-n:]
        alike = (before * end).sum() / np.sqrt((before ** 2).sum() * (end ** 2).sum() + 1e-12)
        if alike < 0.98:
            out.append(f"does not lead into its loop start (likeness {alike:.2f})")
    return out


def check(file: File) -> tuple[str, list[str]]:
    if not file.path.exists():
        return f"{file.name:22} missing", [f"{file.name} is missing"]
    info = soundfile.info(file.path)
    x, rate = soundfile.read(file.path)
    faults = []
    if (info.format, info.subtype) != ("OGG", "VORBIS"):
        faults.append(f"is {info.format} {info.subtype}, not OGG Vorbis")
    if rate != RATE:
        faults.append(f"runs at {rate} Hz")
    if info.channels != (2 if file.music else 1):
        faults.append(f"has {info.channels} channels")
    if faults:
        return f"{file.name:22} wrong format", [f"{file.name} {f}" for f in faults]
    target = dsp.MUSIC_LOUDNESS if file.music else make_sounds.target(file.name)
    faults += level_faults(x, target, MUSIC_WINDOW if file.music else SOUND_WINDOW)
    faults += edge_faults(x, file.loop_start is None, file.music)
    if file.loop_start is not None:
        faults += seam_faults(x, file.loop_start)
    loop = "" if file.loop_start is None else f"loops from {file.loop_start / RATE:.3f} s"
    line = (f"{file.name:22} {len(x) / rate:6.2f} s {dsp.loudness(x):6.1f} LUFS (target {target:.0f}) "
            f"{20 * np.log10(np.abs(x).max()):6.2f} dBFS  {loop}")
    return line.rstrip(), [f"{file.name} {f}" for f in faults]


# --- all together -------------------------------------------------------------------------

def loop_list_faults(files: list[File]) -> list[str]:
    wanted = {s.name for s in (make() for make in songs.SONGS) if s.loops} | make_sounds.LOOPS
    found = {f.name for f in files if f.loop_start is not None}
    return [f"loops.json: {name} is {'missing' if name in wanted else 'not a loop'}"
            for name in sorted(wanted ^ found)]


def note_faults() -> list[str]:
    out, made = [], {}
    for make in songs.SONGS:
        song = make()
        made[song.name] = song
        most = theory.notes_at_once(song)
        if most > 8 or len(song.channels) > 8:
            out.append(f"{song.name}: {most} notes at once in {len(song.channels)} channels")
        out += [f"{song.name}: {fault}" for fault in theory.overlaps(song)]
        wrong, meant = theory.faults(song)
        out += wrong
        print(f"{song.name:22} {len(song.channels)} channels, at most {most} notes at once, "
              f"{len(wrong)} clashes, {len(meant)} intended")
        for line in meant:
            print(f"  intended: {line}")
    return out + theory.motif_faults(made)


def self_check() -> list[str]:
    """Breaks a healthy loop in every way the tests look for. Each one must be noticed."""
    n = RATE * 4
    start = n // 2
    strokes = [(at, make_sounds.strike("marimba", note, 0.6)) for at, note in
               ((0.02, "D4"), (0.27, "A4"), (0.77, "F#4"), (1.02, "B4"), (1.52, "E4"), (1.77, "D5"))]
    once = make_sounds.ring(start, *strokes)
    good = dsp.leveled(np.concatenate([once, once]), -16.0)  # so both halves lead to the same place

    def seam(x: np.ndarray, at: int = start) -> list[str]:
        return seam_faults(x, at)

    clicked = good.copy()
    clicked[-1] += 0.3
    silent = np.concatenate([np.zeros(RATE // 20), good])
    broken = {
        "a loop start that is 10 ms off": seam(good, start - 441),
        "a click on the last sample": seam(clicked),
        "another piece of music at the end": seam(np.concatenate([good[:-4096], np.roll(good, 9999)[-4096:]])),
        "a peak above the limit": level_faults(good * 0.95 / np.abs(good).max(), -16.0, 99.0),
        "clipping": level_faults(np.clip(good, -0.1, 0.1), -16.0, 99.0),
        "a bad sample": level_faults(np.where(np.arange(n) == 5, np.nan, good), -16.0, 1.0),
        "a DC offset": level_faults(good + 0.01, -16.0, 1.0),
        "a wrong loudness": level_faults(good * 0.7, -16.0, 1.0),
        "silence at the start": edge_faults(silent, False, False),
        "a sudden stop": edge_faults(good[:n // 2], True, False),
    }
    out = [f"self check: {name} was not noticed" for name, found in broken.items() if not found]
    healthy = seam(good) + level_faults(good, -16.0, 1.0) + edge_faults(good, False, False)
    return out + [f"self check: a healthy loop {fault}" for fault in healthy]


def main() -> int:
    files = expected()
    faults = self_check() + note_faults() + loop_list_faults(files)
    with ProcessPoolExecutor() as pool:
        for line, found in pool.map(check, files):
            print(line)
            faults += found
    for milestone in MILESTONES:
        made = [f for f in files if f.milestone == milestone]
        total = sum(f.path.stat().st_size for f in made if f.path.exists())
        if total > MOST_BYTES[milestone]:
            faults.append(f"all audio of milestone {milestone} together is {total / 1e6:.1f} MB")
        print(f"milestone {milestone}: {sum(f.music for f in made)} tracks and {sum(not f.music for f in made)} "
              f"sounds, {total / 1e6:.2f} MB")
    for fault in faults:
        print(f"FAULT: {fault}")
    print("audio check failed" if faults else "audio check passed")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
