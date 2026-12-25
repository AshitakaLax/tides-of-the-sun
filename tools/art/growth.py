"""Vines, roots, leaves, moss, flowers and old stone, for things that have grown together with the forest.

Every function that returns a picture returns a layer for `pixel.stack`, on a frame of the given size.
A strand is shaded across its width wherever it turns, so a root looks round in every pose.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from clockwork import ball, flat, lined, poly, tube, turned
from rig import Point

RAMP, LINE = palette.RAMPS, palette.LINE_OF
Size = tuple[int, int]
LIGHT = (-0.6, -0.8)  # toward the light: up and a little to the left


def smooth(points: list[Point], widths: list[float], steps: int = 6) -> tuple[list[Point], list[float]]:
    """A soft curve through a few points (Catmull and Rom), with its widths."""
    if len(points) < 3:
        return points, widths
    p = [points[0], *points, points[-1]]
    out, wide = [], []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
        for k in range(steps):
            t = k / steps
            out.append(tuple(0.5 * (2 * b[n] + (c[n] - a[n]) * t + (2 * a[n] - 5 * b[n] + 4 * c[n] - d[n]) * t * t + (3 * b[n] - a[n] - 3 * c[n] + d[n]) * t * t * t) for n in (0, 1)))
            wide.append(widths[i - 1] + (widths[i] - widths[i - 1]) * t)
    return out + [points[-1]], wide + [widths[-1]]


def along(size: Size, mask: np.ndarray, points: list[Point], widths: list[float]) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    """For every pixel of a strand: how far along it lies (in pixels), how far across (-1 to 1) and how
    much light falls there. The last value is the length."""
    h, w = size[1], size[0]
    far, side, light, best = (np.zeros((h, w)) for _ in range(4))
    best[:] = 1e9
    ys, xs = np.nonzero(mask)
    if len(ys) == 0:
        return far, side, light, 1.0
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    yy, xx = np.mgrid[y0:y1, x0:x1]
    here = (slice(y0, y1), slice(x0, x1))
    run = 0.0
    for (ax, ay), (bx, by), wa, wb in zip(points, points[1:], widths, widths[1:]):
        dx, dy = bx - ax, by - ay
        n = math.sqrt(dx * dx + dy * dy) or 0.001
        ux, uy = dx / n, dy / n
        t = np.clip((xx + 0.5 - ax) * ux + (yy + 0.5 - ay) * uy, 0, n)
        ox, oy = xx + 0.5 - ax - ux * t, yy + 0.5 - ay - uy * t
        d = ox * ox + oy * oy
        half = np.maximum((wa + (wb - wa) * t / n) / 2, 0.5)
        near = d < best[here] - 1e-9
        best[here] = np.where(near, d, best[here])
        far[here] = np.where(near, run + t, far[here])
        side[here] = np.where(near, np.round((-uy * ox + ux * oy) / half, 6), side[here])
        light[here] = np.where(near, np.round((ox * LIGHT[0] + oy * LIGHT[1]) / half, 6), light[here])
        run += n
    return np.round(far, 6), side, light, run


def strand(size: Size, points: list[Point], widths: list[float], ramp: str, grain: str = "bark", ill: float = 2.0, tip: str = "root_ill", line: bool = True, soft: bool = True, offset: float = 0, tuck: tuple[float, float] = (0, 0)) -> np.ndarray:
    """A vine or a root. `grain` is bark, twist, rings or none. From the part `ill` of its length on it has the
    colors of `tip`. `tuck` pixels at its two ends lie in shade, where it goes around something."""
    if soft:
        points, widths = smooth(points, widths)
    mask = tube(size, points, widths)
    far, side, light, long = along(size, mask, points, widths)
    tone = np.full(mask.shape, 2)
    tone[light > 0.34] = 3
    tone[light < -0.42] = 1
    wide = max(widths)
    if grain == "bark" and wide >= 4:
        # Long furrows, broken here and there, that follow the root.
        for k, at in enumerate((-0.42, 0.08, 0.5) if wide >= 8 else (-0.2, 0.42)):
            wave = steady.sin((far + offset) * 0.21 + k * 2.1) * 0.13
            furrow = (np.abs(side - at - wave) < 0.8 / wide) & (((far + offset + k * 7) % 15) < 10 - k)
            tone[furrow] = np.maximum(tone[furrow] - 1, 1)
    elif grain == "twist":
        # Two strands wound around each other.
        turn = ((far + offset) / max(wide * 1.1, 4) + side * 0.34) % 1
        tone[turn < 0.16] = 1
        tone[(turn >= 0.16) & (turn < 0.42) & (light > -0.2)] = 3
    elif grain == "rings":
        turn = ((far + offset) / max(wide * 0.9, 5) + side * side * 0.16) % 1
        tone[turn < 0.15] = 1
    if tuck != (0, 0):
        round_the_corner = (far < tuck[0]) | (far > long - tuck[1])
        tone[round_the_corner] = np.maximum(tone[round_the_corner] - 1, 1)
    good, bad = RAMP[ramp], RAMP[tip]
    img = pixel.new(*size)
    yy, xx = np.mgrid[0:size[1], 0:size[0]]
    sick = far / long > ill + ((xx + yy) % 2) * (3.0 / long)
    for shade in (1, 2, 3):
        pixel.paint(img, mask & ~sick & (tone == shade), good[shade])
        pixel.paint(img, mask & sick & (tone == shade), bad[shade])
    return lined(img) if line else img


def leaf(size: Size, base: Point, angle: float, long: float, wide: float, ramp: str = "fern", bend: float = 0, vein: bool = True, line: bool = True) -> np.ndarray:
    """A pointed leaf. The half that faces the light is brighter, and its rib is dark."""
    colors = RAMP[ramp]
    rim = [(0, 0.08), (0.14, 0.34), (0.38, 0.5), (0.66, 0.38), (0.88, 0.14), (1, 0)]
    mid = [(t * long, bend * t * t) for t, _ in rim]
    upper = [(x, y - w * wide) for (x, y), (_, w) in zip(mid, rim)]
    lower = [(x, y + w * wide) for (x, y), (_, w) in zip(mid, rim)]
    mask = poly(size, turned(upper + lower[::-1], base, angle)) | tube(size, turned(mid, base, angle), [1] * len(mid))
    up = poly(size, turned(upper + mid[::-1], base, angle)) & mask
    a = math.radians(angle)
    bright = steady.sin(a) * LIGHT[0] - steady.cos(a) * LIGHT[1] > 0  # does the upper half face the light?
    img = flat(mask, colors[1 if bright else 3])
    pixel.paint(img, up, colors[3 if bright else 1])
    if long >= 7:
        rib = tube(size, turned(mid, base, angle), [2.2] * len(mid)) & mask
        pixel.paint(img, rib, colors[2])
        if vein:
            pixel.paint(img, tube(size, turned(mid[:-1], base, angle), [0.9] * (len(mid) - 1)) & mask, colors[1])
    return lined(img) if line else img


def shine(x, y, at: Point, rx: float, ry: float):
    """How much light falls on a rounded thing at x, y: about 0 to 1."""
    nx, ny = (x - at[0]) / rx, (y - at[1]) / ry
    nz = np.sqrt(np.maximum(1 - nx * nx - ny * ny, 0))
    return np.round(0.24 + 0.62 * nz - 0.34 * nx - 0.52 * ny, 6)


def tufts(mask: np.ndarray, at: Point, rx: float, ry: float, ramp: str, step: float = 5, seed: int = 0, dark: float = 0) -> np.ndarray:
    """Moss and leaves in rounded tufts that lie over one another like tiles. `at`, `rx` and `ry` say how the
    whole thing bulges, which gives every tuft its own light."""
    size = (mask.shape[1], mask.shape[0])
    colors = RAMP[ramp]
    img = flat(mask, colors[1])
    ys, xs = np.nonzero(mask)
    if len(ys) == 0:
        return img
    row = 0
    y = float(ys.max()) + step * 0.4
    while y > ys.min() - step:
        x = float(xs.min()) - step + (row % 2) * step * 0.62
        k = 0
        while x < xs.max() + step:
            j = (row * 7 + k * 13 + seed * 5 + (row * k) % 5) % 11
            cx, cy = x + (j % 4 - 1.5) * step * 0.13, y + (j % 3 - 1) * step * 0.18
            lit = float(shine(cx, cy, at, rx, ry)) - dark + (j % 5 - 2) * 0.035
            tone = 1 if lit < 0.3 else 2 if lit < 0.78 else 3
            blob = ball(size, (cx, cy), step * 0.66) & mask
            pixel.paint(img, blob, colors[tone])
            low = blob & ~pixel.shift(blob, -1, -1)
            pixel.paint(img, low, colors[max(tone - 1, 0 if tone == 1 else 1)])
            top = blob & ~pixel.shift(blob, 1, 1) & ~low & ball(size, (cx - step * 0.3, cy - step * 0.36), step * 0.36)
            if tone < 3:
                pixel.paint(img, top, colors[tone + 1])
            elif len(colors) > 4 and lit > 0.92:
                pixel.paint(img, top, colors[4])
            x += step * 1.24
            k += 1
        y -= step * 0.8
        row += 1
    return img


def mass(mask: np.ndarray, at: Point, rx: float, ry: float, ramp: str, steps: tuple[float, float, float] = (0.36, 0.78, 1.04), edge: bool = True) -> np.ndarray:
    """A heavy rounded stone: bands of light that follow its bulge and meet in one row of broken pixels."""
    colors = RAMP[ramp]
    yy, xx = np.mgrid[0:mask.shape[0], 0:mask.shape[1]]
    light = shine(xx + 0.5, yy + 0.5, at, rx, ry) + (((xx + yy) % 2) - 0.5) * 0.05
    img = flat(mask, colors[1])
    pixel.paint(img, mask & (light > steps[0]), colors[2])
    pixel.paint(img, mask & (light > steps[1]), colors[3])
    if len(colors) > 4:
        pixel.paint(img, mask & (light > steps[2]), colors[4])
    if edge:
        rim = mask & ~pixel.shift(mask, 1, 1) & (light > steps[0])
        pixel.paint(img, rim & (light <= steps[1]), colors[3])
        pixel.paint(img, mask & ~pixel.shift(mask, -1, -1), colors[1])
    return img


def crack(img: np.ndarray, mask: np.ndarray, points: list[Point], ramp: str, wide: float = 1) -> None:
    """A split in stone: a dark line with a lit lower lip."""
    size = (mask.shape[1], mask.shape[0])
    line = tube(size, points, [wide] * len(points)) & mask
    pixel.paint(img, pixel.shift(line, 1, 1) & mask & ~line, RAMP[ramp][3])
    pixel.paint(img, line, RAMP[ramp][0])


def carve(img: np.ndarray, mask: np.ndarray, rows: str, x: float, y: float, ramp: str, deep: int = 1) -> None:
    """Signs cut into stone. Every letter but `.` is cut, and light catches the lower right edge."""
    cut = np.zeros_like(mask)
    for dy, row in enumerate(rows.strip("\n").split("\n")):
        for dx, ch in enumerate(row):
            px, py = round(x) + dx, round(y) + dy
            if ch != "." and 0 <= px < cut.shape[1] and 0 <= py < cut.shape[0]:
                cut[py, px] = True
    cut &= mask
    pixel.paint(img, pixel.shift(cut, 1, 1) & mask & ~cut, RAMP[ramp][3])
    pixel.paint(img, cut, RAMP[ramp][deep])


def moss_on(img: np.ndarray, mask: np.ndarray, spots: list[tuple[float, float, float]], ramp: str = "mossy", drips: bool = True) -> None:
    """Moss that has settled on something: soft patches with short drips along the lower edge."""
    size = (mask.shape[1], mask.shape[0])
    colors = RAMP[ramp]
    patch = np.zeros_like(mask)
    for i, (x, y, r) in enumerate(spots):
        patch |= ball(size, (x, y), r)
        if drips:
            for k in (-0.5, 0.35):
                patch |= tube(size, [(x + k * r, y), (x + k * r, y + r + 1 + (i + (k > 0)) % 3)], [2, 1])
    patch &= mask
    yy, xx = np.mgrid[0:size[1], 0:size[0]]
    pixel.paint(img, patch, colors[2])
    pixel.paint(img, patch & ~pixel.shift(patch, -1, -1), colors[1])
    pixel.paint(img, patch & ~pixel.shift(patch, 0, -1), colors[1])
    pixel.paint(img, patch & pixel.shift(patch, 0, 1) & ~pixel.shift(patch, 0, 2) & ((xx * 3 + yy) % 5 < 3), colors[3])
    pixel.paint(img, patch & ~pixel.shift(patch, 0, 1), colors[3])
    pixel.paint(img, patch & pixel.shift(patch, 0, 3) & ((xx * 5 + yy * 3) % 13 == 0), colors[1])


FLOWERS = {
    "bud": ".l.\nlpm\n.m.\n.g.",
    "half": ".l.l.\nlpypm\n.ppm.\n..g..",
    "small": ".l.\nlyp\n.m.",
    "open": ".ll.l.\nlppplp\n.pyyp.\nlpyypm\nppmppm\n.m..m.",
    "big": "..ll.ll..\n.lpplppm.\n.lppppppm\n..pyyypm.\nllpyYypmm\nlppyyyppm\n.lpppppm.\n.lpmmppm.\n..mm.mm..",
}


def flower(img: np.ndarray, x: float, y: float, look: str, ramp: str = "orchid", heart: str = "amber_glow") -> None:
    """A flower laid over a finished picture, centered on x and y, with its own outline."""
    rows = FLOWERS[look].split("\n")
    small = pixel.new(len(rows[0]) + 2, len(rows) + 2)
    colors, core = RAMP[ramp], RAMP[heart]
    pixel.grid(small, 1, 1, FLOWERS[look], {"l": colors[3], "p": colors[2], "m": colors[1], "y": core[2], "Y": core[4], "g": RAMP["fern"][2]})
    small = pixel.outline(small, LINE)
    pixel.over(img, small, round(x) - small.shape[1] // 2, round(y) - small.shape[0] // 2)
