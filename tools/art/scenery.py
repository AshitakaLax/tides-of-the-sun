"""Clouds, hills and rock for wide pictures: the title and the battle backgrounds.

Every painter works on a 640x240 picture, takes its colors as a ramp from dark to light, and takes
its chance from a seeded generator, so the same picture comes out every time.
"""

from __future__ import annotations

import numpy as np

import pixel
import steady

W, H = 640, 240


def bands(img: np.ndarray, colors: list[str], starts: list[int], y0: int, y1: int) -> None:
    """Flat bands. Each border gets two rows of broken pixels, as on a 16-bit console."""
    for i, (color, start) in enumerate(zip(colors, starts)):
        pixel.rect(img, 0, y0 + start, W, y1 - y0 - start, color)
        if i:
            y = y0 + start
            pixel.paint(img, _rows(y - 2, lambda x: x % 4 == 0), color)
            pixel.paint(img, _rows(y - 1, lambda x: x % 2 == 1), color)


def _rows(y: int, keep) -> np.ndarray:
    m = np.zeros((H, W), bool)
    if 0 <= y < H:
        m[y] = keep(np.arange(W))
    return m


def cumulus(img: np.ndarray, rng: np.random.Generator, cx: int, base: int, width: int, height: int,
            ramp: list[str]) -> None:
    """A trade-wind cloud in five shades: a few large lobes whose edges break into small puffs, on a flat foot.
    The light falls from above and a little from the left."""
    lobes = []
    n = max(3, width // 24)
    for i in range(n):
        t = (i + 0.5) / n * 2 - 1 + rng.uniform(-0.12, 0.12)
        r = height * (0.30 + 0.24 * (1 - t * t)) * rng.uniform(0.85, 1.12)
        lobes.append((cx + t * (width / 2 - r * 0.8), base - r * 0.35 - (1 - t * t) * (height * 0.95 - r * 1.35), r))
    lobes.sort(key=lambda v: v[1])
    yy, xx = np.mgrid[0:H, 0:W]
    lit = np.full((H, W), -9.0)
    for x, y, r in lobes:
        puffs = [(x, y, r)]
        for k in range(int(9 + r * 0.6)):
            a = np.pi * (-1.12 + 1.24 * k / (8 + r * 0.6)) + rng.uniform(-0.1, 0.1)
            pr = r * rng.uniform(0.20, 0.36)
            puffs.append((x + steady.cos(a) * (r - pr * 0.35), y + steady.sin(a) * (r - pr * 0.35), pr))
        for px, py, pr in puffs:
            dx, dy = (xx + 0.5 - px) / pr, (yy + 0.5 - py) / pr
            inside = dx * dx + dy * dy <= 1
            whole_lobe = -0.45 * (xx - x) / r - 0.75 * (yy - y) / r
            own = -0.45 * dx - 0.75 * dy
            value = 0.60 * whole_lobe + (0.32 * own if pr < r else 0) + 0.45 * (base - yy) / height - 0.10
            lit[inside] = value[inside]
    lit[base:] = -9.0
    for shade, least in enumerate((-8.0, -0.16, 0.12, 0.42, 0.74)):
        pixel.paint(img, lit >= least, ramp[shade])


def ridge(points: list[tuple[int, int]], rough: float, rng: np.random.Generator) -> np.ndarray:
    """Height of the land for every column, through `points`, with small bumps."""
    xs, ys = zip(*points)
    line = np.interp(np.arange(W), xs, ys, left=H * 2, right=H * 2)
    bumps = np.interp(np.arange(W), np.arange(0, W + 7, 7), rng.uniform(-rough, rough, W // 7 + 2))
    return np.round(line + bumps)


def under(line: np.ndarray, foot: np.ndarray | int) -> np.ndarray:
    yy = np.arange(H)[:, None]
    return (yy >= line[None, :]) & (yy < (foot if isinstance(foot, int) else foot[None, :]))


def bushes(img: np.ndarray, land: np.ndarray, line: np.ndarray, rng: np.random.Generator,
           ramp: list[str], count: int, size: tuple[float, float]) -> None:
    """Rounds of leaves over a hill, drawn from the back to the front."""
    cols = np.nonzero(land.any(axis=0))[0]
    spots = []
    for _ in range(count):
        x = int(rng.choice(cols))
        rows = np.nonzero(land[:, x])[0]
        spots.append((x, int(rows[0] + (rows[-1] - rows[0]) * rng.random() ** 1.3)))
    for x, y in sorted(spots, key=lambda p: p[1]):
        r = rng.uniform(*size)
        cover = pixel.disc(W, H, x, y, r) & (land | (np.arange(H)[:, None] < line[None, :]))
        pixel.paint(img, cover, ramp[0])
        pixel.paint(img, pixel.disc(W, H, x - r * 0.12, y - r * 0.16, r * 0.84) & cover, ramp[1])
        pixel.paint(img, pixel.disc(W, H, x - r * 0.26, y - r * 0.32, r * 0.58) & cover, ramp[2])
        if r > 3:
            pixel.paint(img, pixel.disc(W, H, x - r * 0.42, y - r * 0.46, r * 0.26) & cover, ramp[3])


def facets(img: np.ndarray, face: np.ndarray, x0: int, x1: int, foot: int, rng: np.random.Generator,
           ramp: list[str], foam: tuple[str, str]) -> None:
    """Upright blocks of rock, each lit on its left and in shade on its right."""
    yy, xx = np.mgrid[0:H, 0:W]
    pixel.paint(img, face, ramp[2])
    top = int(np.nonzero(face.any(axis=1))[0][0])
    edges = [x0]
    while edges[-1] < x1:
        edges.append(edges[-1] + int(rng.integers(6, 16)))
    for a, b in zip(edges, edges[1:]):
        lean = rng.uniform(-0.12, 0.2)
        left = a + (yy - top) * lean
        inside = face & (xx >= left) & (xx < left + (b - a))
        pixel.paint(img, inside & (xx < left + (b - a) * 0.34), ramp[3])
        pixel.paint(img, inside & (xx < left + 1.5) & ((yy + a) % 11 < 7), ramp[4])
        pixel.paint(img, inside & (xx > left + (b - a) * 0.72), ramp[1])
        cut = int(rng.integers(top + 8, foot))
        pixel.paint(img, inside & (yy == cut) & (xx > left + 2), ramp[1])
        pixel.paint(img, inside & (yy == cut + 1) & (xx > left + 2) & (xx < left + (b - a) * 0.7), ramp[4])
    pixel.paint(img, face & (yy >= foot - 3), ramp[0])
    pixel.paint(img, face & (yy == foot - 4) & (xx % 5 < 3), ramp[1])
    # Foam where the swell meets the rock.
    for x in np.nonzero(face[foot - 1])[0]:
        if rng.random() < 0.62:
            pixel.put(img, int(x), foot - 1 + int(rng.random() < 0.35), foam[0] if rng.random() < 0.6 else foam[1])
