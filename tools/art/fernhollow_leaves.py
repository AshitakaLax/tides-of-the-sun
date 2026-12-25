"""Leaves for Fernhollow: single broad leaves, fern fronds, crowns of trees, and the canvas they are drawn on.

Everything in the town grows. Roofs, trees, hedges and plant beds are all laid from the few shapes here.
Light comes from the top left: a leaf is bright on the half that faces it and has a dark line below.
"""

from __future__ import annotations

import math
import random

import numpy as np

import palette
import pixel
import steady
from houses import House
from make_tiles_verbena import shadow
from pixel import rgb

RAMP = palette.RAMPS
LINE = palette.LINE_OF
mix = palette.mix


def tones(*shades: str) -> list[str]:
    """A ramp of this town's own shades. The first one is the outline of the others."""
    for shade in shades:
        LINE.setdefault(rgb(shade), shades[0])
    return list(shades)


JUNGLE, FERN, MOSSY = RAMP["jungle"], RAMP["fern"], RAMP["mossy"]
BARK, WOVEN, THATCH, EARTH = RAMP["jungle_bark"], RAMP["woven"], RAMP["thatch"], RAMP["jungle_earth"]
CYAN, HEARTH, AMBER, ORCHID = RAMP["cable_cyan"], RAMP["hearth"], RAMP["amber_glow"], RAMP["orchid"]
STONE, WET = RAMP["temple_stone"], RAMP["wet_stone"]
DEEP_LEAF = tones(JUNGLE[0], JUNGLE[1], JUNGLE[2], JUNGLE[3], JUNGLE[4])
MID_LEAF = tones(JUNGLE[0], JUNGLE[2], JUNGLE[3], FERN[2], FERN[3])
FRESH_LEAF = tones(FERN[0], FERN[1], FERN[2], FERN[3], FERN[4])
GOLD_LEAF = tones(MOSSY[0], MOSSY[1], MOSSY[2], MOSSY[3], MOSSY[4])
DRY_LEAF = tones(THATCH[0], THATCH[1], THATCH[2], THATCH[3], THATCH[4])


class Garden(House):
    """The canvas for everything in town, in tiles. `night` lights the windows and lamps."""

    def __init__(self, columns: int, rows: int, night: bool = False, seed: int = 1) -> None:
        super().__init__(columns, rows)
        self.night = night
        self.dice = random.Random(seed)

    def blank(self) -> np.ndarray:
        return pixel.new(self.w, self.h)

    # Single leaves ---------------------------------------------------------------------------------

    def leaf_mask(self, x: float, y: float, angle: float, long_: float, wide: float, bend: float = 0.0, blunt: bool = False) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Where a leaf is, how far along it every pixel lies, and how far to its side. The angle is in
        degrees: 0 points right, 90 down."""
        a = math.radians(angle)
        c, s = float(steady.cos(a)), float(steady.sin(a))
        dx, dy = self.xx + 0.5 - x, self.yy + 0.5 - y
        t = (dx * c + dy * s) / long_
        side = dy * c - dx * s - bend * t * t
        u = t.clip(0, 1)
        half = wide / 2 * (u * (4.2 if blunt else 3)).clip(0, 1) * (1 - u ** (5 if blunt else 3))
        return (t >= 0) & (t <= 1) & (np.abs(side) <= half + 0.12), t, side

    def leaf(self, img: np.ndarray, x: float, y: float, angle: float, long_: float, wide: float, r: list[str], bend: float = 0.0,
             dim: int = 0, line: bool = True, blunt: bool = False, veins: bool = True) -> None:
        """Paints one leaf over `img`. `dim` takes it one or two shades down, toward the shade."""
        mask, t, side = self.leaf_mask(x, y, angle, long_, wide, bend, blunt)
        if not mask.any():
            return
        if line:
            under = (pixel.shift(mask, 0, 1) | pixel.shift(mask, 1, 0) | pixel.shift(mask, -1, 0)) & ~mask & (img[..., 3] > 0)
            pixel.paint(img, under, r[0])
        a = math.radians(angle)
        # Seen from the middle of the leaf, one half looks up on the screen. That one is lit.
        up = float(steady.cos(a)) * 0.8 - float(steady.sin(a)) * 0.6
        lit = (side < 0) if up >= 0 else (side > 0)

        def shade(i: int) -> str:
            return r[max(0, min(len(r) - 1, i - dim))]

        pixel.paint(img, mask, shade(2))
        pixel.paint(img, mask & lit, shade(3))
        if veins and wide > 5:
            pixel.paint(img, mask & ~lit & (np.floor(t * long_).astype(int) % 3 == 0) & (np.abs(side) > 0.8), shade(1))
        pixel.paint(img, mask & (np.abs(side) <= (0.62 if wide > 4 else 0.5)) & (t < 0.86), shade(4 if wide > 5 else 3))
        pixel.paint(img, mask & ~lit & ~(pixel.shift(mask, 0, -1) & pixel.shift(mask, -1, 0) & pixel.shift(mask, 1, 0)), shade(1))

    def frond(self, img: np.ndarray, x: float, y: float, angle: float, long_: float, wide: float, r: list[str], bend: float = 0.0, dim: int = 0) -> None:
        """A fern frond: a long leaf cut into leaflets that point toward its tip."""
        mask, t, side = self.leaf_mask(x, y, angle, long_, wide, bend)
        part = np.floor(t * long_ - np.abs(side) * 0.75).astype(int) % 3
        gap = mask & (part == 2) & (np.abs(side) > 0.9)
        solid = mask & ~gap

        def shade(i: int) -> str:
            return r[max(0, min(len(r) - 1, i - dim))]

        around = pixel.grow(solid) & ~solid & (img[..., 3] > 0)
        pixel.paint(img, around | (gap & (np.abs(side) < wide * 0.33)), shade(0))
        a = math.radians(angle)
        up = float(steady.cos(a)) * 0.8 - float(steady.sin(a)) * 0.6
        lit = (side < 0) if up >= 0 else (side > 0)
        pixel.paint(img, solid, shade(2))
        pixel.paint(img, solid & lit, shade(3))
        pixel.paint(img, solid & ~lit & (part == 1) & (np.abs(side) > 1), shade(1))
        pixel.paint(img, solid & (np.abs(side) <= 0.6), shade(4))

    # Crowns ----------------------------------------------------------------------------------------

    def clump(self, img: np.ndarray, cx: float, cy: float, rx: float, ry: float, r: list[str], dim: int = 0) -> None:
        """One round mass of leaves: scalloped at the edge, bright where it faces the light."""
        dx, dy = (self.xx + 0.5 - cx) / rx, (self.yy + 0.5 - cy) / ry
        body = dx ** 2 + dy ** 2 <= 0.8
        n = max(7, round((rx + ry) * 0.62))
        turn = self.dice.random() * 6.0
        for k in range(n):
            a = turn + k * 2 * math.pi / n
            size = 2.1 + self.dice.random() * 1.5
            ex, ey = cx + rx * 0.9 * float(steady.cos(a)), cy + ry * 0.9 * float(steady.sin(a))
            body |= (self.xx + 0.5 - ex) ** 2 + (self.yy + 0.5 - ey) ** 2 <= size * size

        def shade(i: int) -> str:
            return r[max(0, min(len(r) - 1, i - dim))]

        line = pixel.grow(body) & ~body & (img[..., 3] > 0)
        pixel.paint(img, line, shade(0))
        pixel.paint(img, body, shade(1))
        light = -(dx * 0.62 + dy * 0.95)
        spots = []
        step = 3
        for gy in range(int(cy - ry) - 2, int(cy + ry) + 3, step):
            for gx in range(int(cx - rx) - 2, int(cx + rx) + 3, step + 1):
                spots.append((gx + self.dice.randrange(3) + (gy // step % 2) * 2, gy + self.dice.randrange(3), self.dice.random()))
        for gx, gy, luck in spots:
            if not (0 <= gx < self.w and 0 <= gy < self.h) or not body[gy, gx]:
                continue
            v = float(light[gy, gx]) + (luck - 0.5) * 0.5
            tone = 4 if v > 0.86 else 3 if v > 0.42 else 2 if v > -0.28 else 1
            if tone == 1:
                if luck < 0.3:
                    self._tuft(img, body, gx, gy, shade(0), shade(0), None)
                elif luck > 0.8:
                    self._tuft(img, body, gx, gy, shade(2), shade(1), None)
                continue
            self._tuft(img, body, gx, gy, shade(tone), shade(max(tone - 1, 1)), shade(min(tone + 1, 4)) if tone > 2 and luck > 0.5 else None)

    def _tuft(self, img: np.ndarray, body: np.ndarray, x: int, y: int, base: str, low: str, high: str | None) -> None:
        """Two small leaves that hang to the left and right."""
        for dx, dy, color in ((0, 0, high or base), (1, 0, base), (-1, 1, base), (0, 1, base), (2, 1, base), (1, 1, low), (-2, 2, low), (3, 2, low)):
            px, py = x + dx, y + dy
            if 0 <= px < self.w and 0 <= py < self.h and body[py, px]:
                pixel.put(img, px, py, color)

    def crown(self, clumps: list[tuple], r: list[str]) -> np.ndarray:
        """Clumps of leaves from the back to the front: (x, y, half width, half height, shades down)."""
        img = self.blank()
        for cx, cy, rx, ry, *dim in clumps:
            self.clump(img, cx, cy, rx, ry, r, dim[0] if dim else 0)
        return self.layer(img)

    # Wood ------------------------------------------------------------------------------------------

    def trunk(self, points: list[tuple[float, float]], widths: list[float], r: list[str] = BARK, moss: bool = True, roots: list[tuple] = ()) -> np.ndarray:
        """Bark with long ridges, lit from the left, with moss on that side. `roots` are more limbs of the same
        kind, points and widths, that grow out of it."""
        mask = self.limb_mask(points, widths)
        for more, thick in roots:
            mask |= self.limb_mask(more, thick)
        img = self.blank()
        pixel.paint(img, mask, r[2])
        left, right = self._depth(mask, 1), self._depth(mask, -1)
        wide = left + right + 1
        part = (left + 0.5) / wide
        pixel.paint(img, mask & (part < 0.3), mix(r[2], r[3], 0.7))
        pixel.paint(img, mask & (part > 0.68), r[1])
        groove = (left * 3 + (self.yy // 5) % 3) % 7 == 2
        broken = (self.yy * 5 + left * 11) % 17
        pixel.paint(img, mask & groove & (broken < 11) & (part <= 0.68) & (wide > 5), r[1])
        pixel.paint(img, mask & groove & (broken < 9) & (part > 0.68) & (wide > 5), mix(r[1], r[0], 0.6))
        pixel.paint(img, mask & (left == 0), r[3])
        pixel.paint(img, mask & (right == 0), mix(r[1], r[0], 0.4))
        if moss:
            green = mask & (part < 0.45) & ((self.yy * 7 + (self.yy // 3) * 5) % 23 < 9) & (left < 2 + (self.yy // 4) % 3)
            pixel.paint(img, green, FERN[1])
            pixel.paint(img, green & (left == 0), MOSSY[2])
        return self.layer(img)

    def _depth(self, mask: np.ndarray, side: int) -> np.ndarray:
        """How many pixels of the shape lie between a pixel and its edge on that side."""
        out = np.zeros((self.h, self.w), int)
        run = mask.copy()
        for k in range(1, 60):
            run = pixel.shift(run, side, 0) & mask
            if not run.any():
                break
            out[run] = k
        return out

    def vine(self, img: np.ndarray, x: float, y: float, long_: int, r: list[str] = MID_LEAF, flowers: bool = False) -> None:
        """A creeper that hangs down."""
        for k in range(long_):
            px = round(x + (0, 0, 1, 1, 0, 0, -1, -1)[(k + int(x)) // 2 % 8])
            pixel.put(img, px, round(y) + k, r[2])
            if k % 3 == 1:
                pixel.put(img, px - 1, round(y) + k, r[3])
                pixel.put(img, px - 1, round(y) + k + 1, r[1])
            elif k % 3 == 2:
                pixel.put(img, px + 1, round(y) + k, r[2])
                pixel.put(img, px + 1, round(y) + k + 1, r[1])
            if flowers and k % 7 == 4:
                pixel.put(img, px + 1, round(y) + k, ORCHID[3])
                pixel.put(img, px, round(y) + k, ORCHID[2])

    def grounded(self, img: np.ndarray, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
        return shadow(img, cx, cy, rx, ry)
