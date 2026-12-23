"""Filters, loudness, limiter and the Ogg writer shared by the audio tools.

Sound is a float array in -1..1: shape (n,) for mono and (n, 2) for stereo.
Filters are applied through their exact frequency response, so plain numpy is enough.
"""

from __future__ import annotations

import io
import json
import struct
import zlib
from pathlib import Path

import numpy as np
import soundfile

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"
RATE = 44100
VORBIS_QUALITY = 0.4

# From docs/ASSET_LAYOUT.md
PEAK_LIMIT = -1.0  # dBFS
MUSIC_LOUDNESS = -16.0  # LUFS
SOUND_LOUDNESS = -14.0

Filter = tuple[tuple[float, float, float], tuple[float, float, float]]


def db(gain_db: float) -> float:
    return 10 ** (gain_db / 20)


# --- filters ------------------------------------------------------------------------------

def _biquad(kind: str, freq: float, q: float, gain_db: float = 0.0) -> Filter:
    w = 2 * np.pi * min(freq, RATE * 0.49) / RATE
    c, s = np.cos(w), np.sin(w) / (2 * q)
    if kind == "low":
        return ((1 - c) / 2, 1 - c, (1 - c) / 2), (1 + s, -2 * c, 1 - s)
    if kind == "high":
        return ((1 + c) / 2, -(1 + c), (1 + c) / 2), (1 + s, -2 * c, 1 - s)
    if kind == "band":
        return (s, 0.0, -s), (1 + s, -2 * c, 1 - s)
    a = 10 ** (gain_db / 40)
    return (1 + s * a, -2 * c, 1 - s * a), (1 + s / a, -2 * c, 1 - s / a)


def low(freq: float, q: float = 0.707) -> Filter:
    return _biquad("low", freq, q)


def high(freq: float, q: float = 0.707) -> Filter:
    return _biquad("high", freq, q)


def band(freq: float, q: float = 1.0) -> Filter:
    return _biquad("band", freq, q)


def peak(freq: float, q: float, gain_db: float) -> Filter:
    return _biquad("peak", freq, q, gain_db)


def response(filters: tuple[Filter, ...], bins: np.ndarray) -> np.ndarray:
    """Combined response at the given frequencies in Hz."""
    z = np.exp(-2j * np.pi * bins / RATE)
    out = np.ones(len(bins), dtype=complex)
    for b, a in filters:
        out *= (b[0] + b[1] * z + b[2] * z * z) / (a[0] + a[1] * z + a[2] * z * z)
    return out


def fft_size(n: int) -> int:
    """The next length that only has the factors 2, 3 and 5."""
    best = 1 << (n - 1).bit_length()
    for five in (1, 5, 25):
        for three in (1, 3, 9, 27):
            size = five * three
            while size < n:
                size *= 2
            best = min(best, size)
    return best


def shaped(x: np.ndarray, *filters: Filter, wrap: bool = False) -> np.ndarray:
    """Filters a sound. With `wrap` the end runs into the start, as a loop needs."""
    n = len(x)
    size = n if wrap else fft_size(n + RATE // 2)
    curve = response(filters, np.fft.rfftfreq(size, 1 / RATE))
    if x.ndim == 2:
        curve = curve[:, None]
    return np.fft.irfft(np.fft.rfft(x, size, axis=0) * curve, size, axis=0)[:n]


# --- loudness -----------------------------------------------------------------------------

def _k_weighting() -> tuple[Filter, Filter]:
    """The two filters of ITU-R BS.1770, worked out for this sample rate."""
    k, q = np.tan(np.pi * 1681.974450955533 / RATE), 0.7071752369554196
    vh = 10 ** (3.999843853973347 / 20)
    vb = vh ** 0.4996667741545416
    shelf = ((vh + vb * k / q + k * k, 2 * (k * k - vh), vh - vb * k / q + k * k),
             (1 + k / q + k * k, 2 * (k * k - 1), 1 - k / q + k * k))
    k, q = np.tan(np.pi * 38.13547087602444 / RATE), 0.5003270373238773
    a0 = 1 + k / q + k * k
    return shelf, ((a0, -2 * a0, a0), (a0, 2 * (k * k - 1), 1 - k / q + k * k))


def _block_power(x: np.ndarray, block: int, hop: int) -> np.ndarray:
    y = shaped(x, *_k_weighting())
    power = y * y if y.ndim == 1 else (y * y).sum(axis=1)
    if len(power) < block:
        power = np.pad(power, (0, block - len(power)))
    total = np.concatenate([[0.0], np.cumsum(power)])
    starts = np.arange(0, len(power) - block + 1, hop)
    return np.maximum(total[starts + block] - total[starts], 0.0) / block


def lufs(x: np.ndarray) -> float:
    """Integrated loudness of BS.1770-4: 0.4 s blocks, gates at -70 LUFS and -10 LU."""
    power = _block_power(x, RATE * 4 // 10, RATE // 10)
    loud = power[power > 10 ** ((-70 + 0.691) / 10)]
    if len(loud) == 0:
        return -120.0
    loud = loud[loud > loud.mean() * 0.1]
    return float(-0.691 + 10 * np.log10(loud.mean()))


def short_loudness(x: np.ndarray) -> float:
    """For sounds under 0.4 s, which hold no full block: the loudest 0.1 s, same weighting."""
    return float(-0.691 + 10 * np.log10(_block_power(x, RATE // 10, RATE // 200).max() + 1e-12))


def loudness(x: np.ndarray) -> float:
    return lufs(x) if len(x) >= RATE * 4 // 10 else short_loudness(x)


def limited(x: np.ndarray, ceiling: float) -> np.ndarray:
    """Turns the level down smoothly around peaks. No sample passes the ceiling."""
    size = np.abs(x) if x.ndim == 1 else np.abs(x).max(axis=1)
    if size.max() <= ceiling:
        return x
    gain = np.minimum(1.0, ceiling / np.maximum(size, 1e-9))
    half = 256  # about 6 ms on both sides
    width, covered = 2 * half + 1, 1
    lowest = np.pad(gain, half, constant_values=1.0)
    while covered < width:  # the smallest gain inside a sliding window, by doubling
        move = min(covered, width - covered)
        lowest[:-move] = np.minimum(lowest[:-move], lowest[move:])
        covered += move
    window = np.hanning(width + 2)[1:-1]
    smooth = np.convolve(np.pad(lowest[:len(gain)], half, mode="edge"),
                         window / window.sum(), mode="valid")
    return x * (smooth if x.ndim == 1 else smooth[:, None])


def leveled(x: np.ndarray, target: float, ceiling: float = PEAK_LIMIT - 1.3) -> np.ndarray:
    """Brings a sound to a loudness. The limiter lowers it a little, so this repeats.

    The ceiling leaves 1.3 dB for the encoder, which never keeps peaks exactly.
    """
    x = x / max(np.abs(x).max(), 1e-9)
    gain = db(target - loudness(x))
    for _ in range(6):
        out = limited(x * gain, db(ceiling))
        gain *= db(target - loudness(out))
    return limited(x * gain, db(ceiling))


# --- files --------------------------------------------------------------------------------

_MIRROR = bytes(int(f"{i:08b}"[::-1], 2) for i in range(256))


def ogg_checksum(page: bytes) -> int:
    """CRC-32 with polynomial 0x04c11db7, no reflection, start 0. zlib has the mirrored one."""
    mirrored = zlib.crc32(page.translate(_MIRROR), 0xFFFFFFFF) ^ 0xFFFFFFFF
    return int(f"{mirrored:032b}"[::-1], 2)


def with_serial(data: bytes, serial: int) -> bytes:
    """Replaces the random stream number the encoder writes, so that files repeat."""
    out, at = bytearray(), 0
    while at < len(data):
        assert data[at:at + 4] == b"OggS", "not an Ogg page"
        count = data[at + 26]
        end = at + 27 + count + sum(data[at + 27:at + 27 + count])
        page = bytearray(data[at:end])
        page[14:18] = struct.pack("<I", serial)
        page[22:26] = bytes(4)
        page[22:26] = struct.pack("<I", ogg_checksum(bytes(page)))
        out += page
        at = end
    return bytes(out)


def save(name: str, x: np.ndarray) -> None:
    """Writes assets/<name>.ogg."""
    assert np.isfinite(x).all(), f"{name} has a bad sample"
    # On a 16-bit grid, a last-digit difference between two processors disappears.
    x = np.round(x * 32767) / 32767
    buffer = io.BytesIO()
    with soundfile.SoundFile(buffer, "w", RATE, 1 if x.ndim == 1 else 2, "VORBIS",
                             format="OGG", compression_level=1 - VORBIS_QUALITY) as file:
        for at in range(0, len(x), 8192):
            file.write(x[at:at + 8192])
    path = ASSETS / f"{name}.ogg"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(with_serial(buffer.getvalue(), zlib.crc32(name.encode())))


def save_loops(name: str, loops: dict[str, float]) -> None:
    text = json.dumps(dict(sorted(loops.items())), indent=2)
    (ASSETS / name).write_text(text + "\n", encoding="utf-8", newline="\n")
