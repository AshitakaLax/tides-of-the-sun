"""Gears, springs, keys, plates and lamps for the machines of Port Brass.

Every function returns a layer for `pixel.stack`, on a frame of the given size. Heavy shapes and their
three tones come from the tool that drew Old Clamps.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from make_boss_clamps import ball, bulk, flat, lined, poly, stamp, tube
from rig import Point

RAMP, LINE = palette.RAMPS, palette.LINE_OF
Size = tuple[int, int]
__all__ = ["ball", "beam", "blade", "bolts", "bulk", "burst", "flat", "gear", "gear_mask", "key", "lens", "lined", "mark", "poly", "polar", "puff", "rope", "sparks", "spring", "stamp", "tube", "turned"]


def polar(at: Point, angle: float, r: float) -> Point:
    """The point `r` pixels away. 0 is to the right, 90 is down."""
    a = math.radians(angle)
    return at[0] + steady.cos(a) * r, at[1] + steady.sin(a) * r


def turned(points: list[Point], at: Point, angle: float = 0, scale: float = 1) -> list[Point]:
    """Points around the origin, turned and moved to `at`."""
    c, s = steady.cos(math.radians(angle)), steady.sin(math.radians(angle))
    return [(at[0] + scale * (x * c - y * s), at[1] + scale * (x * s + y * c)) for x, y in points]


def gear_mask(size: Size, at: Point, r: float, teeth: int, turn: float = 0, deep: float = 2.4) -> np.ndarray:
    points = []
    step = 360 / teeth
    for i in range(teeth):
        for part, far in ((-0.30, 0), (-0.17, 1), (0.17, 1), (0.30, 0)):
            points.append(polar(at, turn + (i + part) * step, r if far else r - deep))
    return poly(size, points)


def gear(size: Size, at: Point, r: float, teeth: int, turn: float = 0, ramp: str = "brass", spokes: int = 0, hub: str = "iron", deep: float = 2.4, line: bool = True) -> np.ndarray:
    """A cog lit from the top left. With `spokes` it is open between them."""
    colors = RAMP[ramp]
    mask = gear_mask(size, at, r, teeth, turn, deep)
    inner = r - deep - 2.2
    if spokes:
        hole = ball(size, at, inner) & ~ball(size, at, max(r * 0.3, 2.2))
        for i in range(spokes):
            hole &= ~tube(size, [at, polar(at, turn + 360 * i / spokes, r)], [max(r * 0.2, 1.8)] * 2)
        mask &= ~hole
    img = bulk(mask, colors, deep=1, lit=1, glint=False)
    if not spokes and r > 5:  # a dished face: dark toward the light, bright away from it
        face = ball(size, at, inner)
        pixel.paint(img, face, colors[2])
        pixel.paint(img, face & ~pixel.shift(face, 1, 1), colors[1])
        pixel.paint(img, face & ~pixel.shift(face, -1, -1), colors[3])
    axle = ball(size, at, max(r * 0.24, 1.6))
    metal = RAMP[hub]
    pixel.paint(img, pixel.grow(axle) & mask, colors[0])
    pixel.paint(img, axle, metal[2])
    pixel.put(img, math.floor(at[0] - 0.8), math.floor(at[1] - 0.8), metal[3])
    return lined(img) if line else img


def spring(size: Size, a: Point, b: Point, wide: float, pitch: float = 4, ramp: str = "steel") -> np.ndarray:
    """A coil from a to b, bright in front and dark behind, each turn with its own outline."""
    colors = RAMP[ramp]
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy) or 1
    coils = max(round(n / pitch), 2)
    nx, ny = -dy / n * wide / 2, dx / n * wide / 2
    img = pixel.new(*size)
    for back in (True, False):
        for i in range(coils):
            start, stop = ((i + 0.5) / coils, (i + 1) / coils) if back else (i / coils, (i + 0.5) / coils)
            way = -1 if back else 1
            p = (a[0] + dx * start - nx * way, a[1] + dy * start - ny * way)
            q = (a[0] + dx * stop + nx * way, a[1] + dy * stop + ny * way)
            strand = tube(size, [p, q], [1.7, 1.7])
            pixel.paint(img, pixel.grow(strand) & ~strand, colors[0])
            pixel.paint(img, strand, colors[1 if back else 3])
    return img


def key(size: Size, at: Point, angle: float, phase: float, scale: float = 1, ramp: str = "brass") -> list[np.ndarray]:
    """A wind-up key that sticks out of a back at `angle`. `phase` from 0 to 1 is one half turn: its wings
    grow narrow and wide again."""
    wide = max(abs(steady.cos(phase * math.pi)), 0.16)
    end = polar(at, angle, 7 * scale)
    layers = [lined(flat(tube(size, [at, end], [2.6 * scale, 2.6 * scale]), RAMP["steel"][2]))]
    mid = polar(at, angle, 11 * scale)
    mask = np.zeros((size[1], size[0]), bool)
    hole = mask.copy()
    side = angle + 90
    ca, sa = steady.cos(math.radians(side)), steady.sin(math.radians(side))
    for way in (-1, 1):
        c = polar(mid, side, way * 5 * scale * wide)
        for r, into in ((5 * scale, mask), (2.3 * scale, hole)):
            around = [polar((0, 0), k * 22.5, r) for k in range(16)]
            # Narrow across the shaft, full along it.
            into |= poly(size, [(c[0] + x * wide * ca - y * sa, c[1] + x * wide * sa + y * ca) for x, y in around])
    mask |= tube(size, [end, polar(at, angle, 12 * scale)], [3.4 * scale, 3 * scale])
    if wide > 0.45:
        mask &= ~hole
    layers.append(lined(bulk(mask, RAMP[ramp], deep=1, lit=1)))
    return layers


def blade(size: Size, base: Point, angle: float, long: float, wide: float, ramp: str, tip: float = 0.35, rivet: bool = False, bend: float = 0) -> np.ndarray:
    """One feather of sheet metal: narrow at the root, round at its end, its upper half lit."""
    colors = RAMP[ramp]
    outline = [(0, 0.28), (0.25, 0.42), (0.6, 0.5), (1 - tip * 0.5, 0.42), (0.97, 0.2), (1, 0)]
    points = [(t * long, -w * wide + bend * t * t) for t, w in outline] + [(t * long, w * wide + bend * t * t) for t, w in outline[-2::-1]]
    mask = poly(size, turned(points, base, angle))
    img = flat(mask, colors[2])
    pixel.paint(img, mask & ~pixel.shift(mask, 1, 1), colors[3])
    pixel.paint(img, mask & ~pixel.shift(mask, -1, -1), colors[1])
    if rivet:
        x, y = polar(base, angle, long * 0.3)
        pixel.put(img, round(x), round(y), RAMP["brass"][3])
    return lined(img)


def beam(size: Size, a: Point, b: Point, wide: float, ramp: str = "crane_timber", bands: tuple[float, ...] = (), grain: int = 0) -> np.ndarray:
    """A squared timber with a lit upper edge, a few long grain lines and iron bands at parts of its length."""
    colors = RAMP[ramp]
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy) or 1
    ux, uy = dx / n, dy / n
    px, py = -uy, ux
    if px + py > 0:  # px, py points to the lit side
        px, py = -px, -py

    def quad(t0: float, t1: float, w0: float, w1: float) -> np.ndarray:
        return poly(size, [(a[0] + ux * t + px * w, a[1] + uy * t + py * w) for t, w in ((t0, w0), (t1, w0), (t1, w1), (t0, w1))])

    h = wide / 2
    mask = quad(0, n, h, -h)
    img = flat(mask, colors[2])
    pixel.paint(img, quad(0, n, -h + max(wide * 0.3, 1), -h) & mask, colors[1])
    pixel.paint(img, quad(0, n, h, h - 1.1) & mask, colors[3])
    for k in range(grain):
        t0 = n * ((k * 0.37 + 0.08) % 0.8)
        off = h * (0.35 - 0.55 * (k % 2))
        line = tube(size, [(a[0] + ux * t + px * off, a[1] + uy * t + py * off) for t in (t0, t0 + n * 0.16)], [0.9, 0.9])
        pixel.paint(img, line & mask, colors[1 if k % 3 else 3])
    iron = RAMP["iron" if ramp == "crane_timber" else "iron_far"]
    for t in bands:
        band = quad(n * t - 2, n * t + 2, h + 0.8, -h - 0.8)
        pixel.paint(img, band, iron[2])
        pixel.paint(img, band & ~pixel.shift(band, 1, 1), iron[3])
        pixel.paint(img, band & ~pixel.shift(band, -1, -1), iron[1])
    return lined(img)


def rope(size: Size, points: list[Point], wide: float = 2) -> np.ndarray:
    """A twisted rope: light and dark take turns along it."""
    mask = tube(size, points, [wide] * len(points))
    img = flat(mask, RAMP["canvas"][2])
    yy, xx = np.mgrid[0:size[1], 0:size[0]]
    pixel.paint(img, mask & ((xx + yy) % 4 < 1), RAMP["canvas"][1])
    pixel.paint(img, mask & ((xx + yy) % 4 == 2) & ~pixel.shift(mask, 1, 0), RAMP["canvas"][3])
    return lined(img)


def bolts(size: Size, spots: list[Point], ramp: str = "steel") -> np.ndarray:
    img = pixel.new(*size)
    for x, y in spots:
        pixel.put(img, round(x), round(y), RAMP[ramp][3])
        pixel.put(img, round(x) + 1, round(y) + 1, RAMP[ramp][0])
    return img


def lens(size: Size, at: Point, r: float, colors: list[str], rim: str = "brass", wide: float = 2) -> list[np.ndarray]:
    """A lamp behind glass, in a metal ring."""
    glass = ball(size, at, r)
    img = flat(glass, colors[2])
    pixel.paint(img, glass & ~ball(size, (at[0] - 0.8, at[1] - 0.8), r - 0.4), colors[1])
    pixel.paint(img, ball(size, (at[0] - 0.4, at[1] - 0.4), r * 0.64), colors[3])
    pixel.paint(img, ball(size, (at[0] - 0.8, at[1] - 0.8), r * 0.36), colors[4])
    return [lined(bulk(ball(size, at, r + wide), RAMP[rim], deep=1, lit=1, glint=False)), lined(img)]


def mark(size: Size, at: Point, r: float, ink: str, strike: str) -> np.ndarray:
    """The mark on every siphon: a ship's wheel around an eye that is struck out."""
    img = pixel.new(*size)
    wheel = ball(size, at, r) & ~ball(size, at, r - 1.5)
    for i in range(8):
        wheel |= tube(size, [polar(at, 22.5 + i * 45, r - 0.5), polar(at, 22.5 + i * 45, r + 2.2)], [1.5, 1.5])
    pixel.paint(img, wheel, ink)
    yy, xx = np.mgrid[0:size[1], 0:size[0]]
    dx, dy = xx + 0.5 - at[0], yy + 0.5 - at[1]
    lid = np.clip(1 - steady.power(np.abs(dx) / (r * 0.72), 1.8), 0, 1)
    eye = (lid > 0) & (np.abs(dy) <= r * 0.48 * lid)
    pixel.paint(img, eye, RAMP["cream"][3])
    pixel.paint(img, eye & ~(pixel.shift(eye, 0, 1) & pixel.shift(eye, 0, -1)), ink)
    pixel.paint(img, ball(size, at, max(r * 0.24, 1)), ink)
    for wide, color in ((3.4, ink), (1.7, strike)):
        pixel.paint(img, tube(size, [polar(at, 135, r + 2.4), polar(at, -45, r + 2.4)], [wide, wide]), color)
    return img


# Things that are laid over the finished picture ----------------------------------------------------

def puff(size: Size, at: Point, r: float, ramp: str = "white") -> np.ndarray:
    """A ball of steam."""
    mask = ball(size, at, r)
    img = flat(mask, RAMP[ramp][2])
    pixel.paint(img, mask & ~pixel.shift(mask, -1, -1), RAMP[ramp][1])
    pixel.paint(img, ball(size, (at[0] - r * 0.25, at[1] - r * 0.25), r * 0.6), RAMP[ramp][3])
    return img


def sparks(out: np.ndarray, spots: tuple[Point, ...], ramp: str = "amber") -> None:
    colors = RAMP[ramp]
    for i, (x, y) in enumerate(spots):
        arms = 2 if i % 2 == 0 else 1
        for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            for k in range(1, arms + 1):
                pixel.put(out, round(x) + dx * k, round(y) + dy * k, colors[4 if k == 1 and arms == 2 else 3])
        pixel.put(out, round(x), round(y), colors[4])


def burst(out: np.ndarray, at: Point, r: float, ground: int) -> None:
    """Dust and stones thrown up in a fan where something heavy came down."""
    size = (out.shape[1], out.shape[0])
    rock = RAMP["rock"]
    for i in range(13):
        x, y = polar(at, -168 + i * 13, r * (0.72 + (i * 7 % 5) * 0.11))
        y = at[1] + (y - at[1]) * 0.8
        if y < ground - 1:
            pixel.rect(out, round(x), round(y), 2, 2, rock[3])
            pixel.put(out, round(x) + 1, round(y) + 1, rock[1])
    for i in range(-3, 4):
        mask = ball(size, (at[0] + i * r * 0.32, at[1] - 1 + abs(i) * 0.8), max(4.6 - abs(i) * 0.8, 1)) & (np.arange(size[1])[:, None] < ground)
        pixel.paint(out, mask, rock[2])
        pixel.paint(out, mask & pixel.shift(mask, -1, -1), rock[3])
        pixel.paint(out, mask & ~pixel.shift(mask, 0, 1), rock[4])
