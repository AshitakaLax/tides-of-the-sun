"""Limbs, cloth and tones for battle sprites.

A battle pose is a handful of joints. Limbs and cloth are drawn between them as hard-edged shapes
with three flat tones; heads, shields and other things with detail are text grids laid on top.
Every function returns a layer for `pixel.stack`.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady

Point = tuple[float, float]


class Rig:
    """Drawing on frames of one size. Colors are given as ramps from `palette.RAMPS`."""

    def __init__(self, width: int, height: int) -> None:
        self.w, self.h = width, height

    def layer(self, img: np.ndarray, line: bool = True) -> np.ndarray:
        return pixel.inner_line(img, palette.LINE_OF) if line else img

    def tone(self, mask: np.ndarray, ramp: list[str], lit: int = 1, dark: int = 1) -> np.ndarray:
        """Flat base, a light edge toward the top left and a dark edge toward the bottom right."""
        img = pixel.new(self.w, self.h)
        pixel.paint(img, mask, ramp[2])
        low = mask & ~(pixel.shift(mask, -dark, 0) & pixel.shift(mask, 0, -1)) if dark else mask & False
        top = mask & ~(pixel.shift(mask, lit, 0) & pixel.shift(mask, 0, 1)) if lit else mask & False
        pixel.paint(img, low, ramp[1])
        pixel.paint(img, top & ~low, ramp[3])
        return img

    def limb_mask(self, points: list[Point], widths: list[float]) -> np.ndarray:
        def draw(d, s: int) -> None:
            for i, ((x, y), w) in enumerate(zip(points, widths)):
                d.ellipse([(x - w / 2) * s, (y - w / 2) * s, (x + w / 2) * s, (y + w / 2) * s], fill=255)
                if i:
                    (px, py), pw = points[i - 1], widths[i - 1]
                    a = steady.arctan2(y - py, x - px) + math.pi / 2
                    c, n = steady.cos(a), steady.sin(a)
                    d.polygon([((px + c * pw / 2) * s, (py + n * pw / 2) * s), ((x + c * w / 2) * s, (y + n * w / 2) * s),
                               ((x - c * w / 2) * s, (y - n * w / 2) * s), ((px - c * pw / 2) * s, (py - n * pw / 2) * s)], fill=255)
        return pixel.shape(self.w, self.h, draw)

    def limb(self, points: list[Point], widths: list[float], ramp: str, line: bool = True, lit: int = 1, dark: int = 1) -> np.ndarray:
        return self.layer(self.tone(self.limb_mask(points, widths), palette.RAMPS[ramp], lit, dark), line)

    def cloth(self, points: list[Point], ramp: str, folds: list[tuple[Point, Point]] = (), lights: list[tuple[Point, Point]] = (),
              line: bool = True, lit: int = 1, dark: int = 1) -> np.ndarray:
        """A filled outline of points with dark fold lines and lit ridges."""
        mask = pixel.poly(self.w, self.h, points)
        img = self.tone(mask, palette.RAMPS[ramp], lit, dark)
        for a, b in folds:
            pixel.paint(img, self.stroke(a, b) & mask, palette.RAMPS[ramp][1])
        for a, b in lights:
            pixel.paint(img, self.stroke(a, b) & mask, palette.RAMPS[ramp][3])
        return self.layer(img, line)

    def stroke(self, a: Point, b: Point) -> np.ndarray:
        """A line one pixel wide without corners."""
        mask = np.zeros((self.h, self.w), bool)
        n = max(1, round(max(abs(b[0] - a[0]), abs(b[1] - a[1]))))
        for i in range(n + 1):
            x, y = math.floor(a[0] + (b[0] - a[0]) * i / n + 0.5), math.floor(a[1] + (b[1] - a[1]) * i / n + 0.5)
            if 0 <= x < self.w and 0 <= y < self.h:
                mask[y, x] = True
        return mask

    def grid(self, rows: str, ink: dict[str, str], x: float, y: float, line: bool = True) -> np.ndarray:
        img = pixel.new(self.w, self.h)
        pixel.grid(img, round(x), round(y), rows, ink)
        return self.layer(img, line)

    def dots(self, spots: list[tuple[float, float, str]]) -> np.ndarray:
        img = pixel.new(self.w, self.h)
        for x, y, color in spots:
            pixel.put(img, round(x), round(y), color)
        return img


def between(a: Point, b: Point, bend: float) -> Point:
    """The joint in the middle of a limb, pushed sideways by `bend` pixels."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy) or 1
    return (a[0] + b[0]) / 2 - dy / length * bend, (a[1] + b[1]) / 2 + dx / length * bend


def add(a: Point, dx: float, dy: float) -> Point:
    return a[0] + dx, a[1] + dy
