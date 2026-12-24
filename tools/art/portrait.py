"""Busts and status pictures: smooth shapes with hard edges that can be turned as a whole.

Forms (skulls, locks of hair, cloth, muzzles) are closed curves through a few points. Eyes, mouths
and badges are text grids that are only moved, never turned, so that their pixels stay as placed.
A head is drawn upright; `Easel.pose` tilts and moves everything that is drawn after it.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

import palette
import pixel
import steady
from rig import Rig


class Easel(Rig):
    """A canvas. Points are (x, y), or (x, y, 0) for a corner: the tip of a lock, a fold in a collar."""

    def __init__(self, width: int, height: int, ink: dict[str, str]) -> None:
        super().__init__(width, height)
        self.ink = ink
        self.pose()

    def pose(self, turn: float = 0, dx: float = 0, dy: float = 0, pivot: tuple[float, float] = (0, 0)) -> None:
        """Everything drawn from here on is turned by `turn` degrees clockwise about `pivot`, then moved."""
        self.angle, self.dx, self.dy, self.pivot = math.radians(turn), dx, dy, pivot

    def at(self, x: float, y: float) -> tuple[float, float]:
        c, s = steady.cos(self.angle), steady.sin(self.angle)
        x, y = x - self.pivot[0], y - self.pivot[1]
        return self.pivot[0] + x * c - y * s + self.dx, self.pivot[1] + x * s + y * c + self.dy

    def curve(self, points: list[tuple], closed: bool = True) -> list[tuple[float, float]]:
        n = len(points)
        spots = [self.at(p[0], p[1]) for p in points]
        sharp = [len(p) > 2 for p in points]
        if not closed:
            sharp[0] = sharp[-1] = True
        out = []
        for i in range(n if closed else n - 1):
            a, b = spots[i], spots[(i + 1) % n]
            before = a if sharp[i] else spots[i - 1]
            after = b if sharp[(i + 1) % n] else spots[(i + 2) % n]
            for k in range(12):
                t = k / 12
                out.append(tuple(0.5 * (2 * a[j] + (b[j] - before[j]) * t + (2 * before[j] - 5 * a[j] + 4 * b[j] - after[j]) * t * t
                                        + (3 * a[j] - before[j] - 3 * b[j] + after[j]) * t ** 3) for j in (0, 1)))
        if not closed:
            out.append(spots[-1])
        return out

    def blob(self, *points: tuple) -> np.ndarray:
        return pixel.poly(self.w, self.h, self.curve(list(points)))

    def pen(self, *points: tuple) -> np.ndarray:
        """A line one pixel wide, without the doubled pixels at its steps."""
        path: list[tuple[int, int]] = []
        line = self.curve(list(points), closed=False)
        for (ax, ay), (bx, by) in zip(line, line[1:]):
            n = max(1, math.ceil(max(abs(bx - ax), abs(by - ay)) * 4))
            for k in range(n + 1):
                spot = math.floor(ax + (bx - ax) * k / n), math.floor(ay + (by - ay) * k / n)
                if not path or path[-1] != spot:
                    path.append(spot)
        i = 1
        while i < len(path) - 1:
            (ax, ay), (bx, by), (cx, cy) = path[i - 1:i + 2]
            if abs(cx - ax) == 1 and abs(cy - ay) == 1 and (bx, by) in ((ax, cy), (cx, ay)):
                del path[i]
            else:
                i += 1
        mask = np.zeros((self.h, self.w), bool)
        for x, y in path:
            if 0 <= x < self.w and 0 <= y < self.h:
                mask[y, x] = True
        return mask

    def strand(self, width: float, *points: tuple, tip: bool = False) -> np.ndarray:
        """A stroke that thins out to a point at both ends, or only at the far one."""
        line = self.curve(list(points), closed=False)
        left, right = [], []
        for i, (x, y) in enumerate(line):
            (ax, ay), (bx, by) = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
            long = math.hypot(bx - ax, by - ay) or 1
            t = i / (len(line) - 1)
            half = width / 2 * (math.sqrt(1 - t) if tip else steady.sin(math.pi * t) ** 0.6)
            nx, ny = -(by - ay) / long * half, (bx - ax) / long * half
            left.append((x + nx, y + ny))
            right.append((x - nx, y - ny))
        return pixel.poly(self.w, self.h, left + right[::-1])

    def part(self, ramp: str, *points: tuple) -> Part:
        return Part(self, ramp, self.blob(*points))

    def stamp(self, rows: str, x: float, y: float, line: bool = False, ink: dict[str, str] | None = None) -> np.ndarray:
        """A text grid whose top left pixel follows the pose."""
        img = pixel.new(self.w, self.h)
        tx, ty = self.at(x, y)
        pixel.grid(img, math.floor(tx + 0.5), math.floor(ty + 0.5), rows, {**self.ink, **(ink or {})})
        return self.layer(img, line)


class Part:
    """One piece of one material. Tones are places in its ramp (0 line, 1 shade, 2 base, 3 light, 4 glint)
    or whole colors, and never leave the piece."""

    def __init__(self, easel: Easel, ramp: str, mask: np.ndarray, base: int | str = 2) -> None:
        self.e, self.ramp, self.mask = easel, palette.RAMPS[ramp], mask
        self.img = pixel.new(easel.w, easel.h)
        self.fill(mask, base)

    def color(self, tone: int | str) -> str:
        return tone if isinstance(tone, str) else self.ramp[tone]

    def fill(self, mask: np.ndarray, tone: int | str) -> Part:
        pixel.paint(self.img, mask & self.mask, self.color(tone))
        return self

    def blob(self, tone: int | str, *points: tuple) -> Part:
        return self.fill(self.e.blob(*points), tone)

    def pen(self, tone: int | str, *points: tuple) -> Part:
        return self.fill(self.e.pen(*points), tone)

    def strand(self, tone: int | str, width: float, *points: tuple, tip: bool = False) -> Part:
        return self.fill(self.e.strand(width, *points, tip=tip), tone)

    def rim(self, tone: int | str, dx: int, dy: int) -> Part:
        """The edge that faces (dx, dy): rim(1, 1, 0) shades the right side."""
        return self.fill(self.mask & ~pixel.shift(self.mask, -dx, -dy), tone)

    def layer(self, line: bool = True) -> np.ndarray:
        return self.e.layer(self.img, line)


@dataclass
class Mood:
    eyes: str = "open"
    brows: str = "calm"
    mouth: str = "soft"
    bow: float = 0  # the head in degrees, forward and down when positive
    dx: float = 0
    dy: float = 0
    shrug: float = 0  # shoulders up
    extras: tuple[str, ...] = ()
    hand: bool = False  # raised to the chest
    frown: int = 0  # brows this many rows nearer to the eyes


@dataclass
class Look:
    """The text grids of one person's face. Eyes and brows are pairs of far and near."""

    eyes: dict[str, tuple[str, str]]  # the last row of every grid is the same row of the face
    brows: dict[str, tuple[str, str, int]]  # and how many rows they sit above the eyes' usual top
    mouths: dict[str, tuple[str, float, float]]  # and where its top left pixel goes
    extras: dict[str, list[tuple[str, float, float]]]  # blush, tears and sweat
    columns: tuple[int, int] = (16, 27)
    lid: int = 28

    def draw(self, e: Easel, m: Mood, dots: list[tuple[float, float, str]] = ()) -> list[np.ndarray]:
        layers = [e.stamp(*mark) for name in m.extras if "blush" in name for mark in self.extras[name]]
        layers.append(e.dots([(*(round(v) for v in e.at(x, y)), color) for x, y, color in dots]))
        for rows, x in zip(self.eyes[m.eyes], self.columns):
            layers.append(e.stamp(rows, x, self.lid + 10 - len(rows.strip("\n").split("\n"))))
        *brows, up = self.brows[m.brows]
        for rows, x in zip(brows, self.columns):
            layers.append(e.stamp(rows, x + 1, self.lid - up - m.frown))
        layers.append(e.stamp(*self.mouths[m.mouth]))
        return layers + [e.stamp(*mark) for name in m.extras if "blush" not in name for mark in self.extras[name]]
