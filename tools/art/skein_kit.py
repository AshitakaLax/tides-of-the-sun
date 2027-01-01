"""The canvas and the materials of Skein: sun-bleached driftwood, tarred rope, orange-red pulleys, pearl shell, and the
old iron of the relay towers.

What hangs lower is a little darker and bluer. `sunk` takes a finished picture down to one of the heights, so a deck,
its railing and the mast below it always match. Things that people own keep their colors at every height.
"""

from __future__ import annotations

import random

import numpy as np

import palette
import pixel
from houses import House
from pixel import rgb

RAMP = palette.RAMPS
LINE = palette.LINE_OF
mix = palette.mix


def tones(*shades: str) -> list[str]:
    """A ramp of the village's own shades. The first one is the outline of the others."""
    for shade in shades:
        LINE.setdefault(rgb(shade), shades[0])
    return list(shades)


WOOD, TAR, RED, PEARL, IRON = (RAMP[n] for n in ("star_driftwood", "tarred_rope", "pulley_red", "pearl_shell", "relay_iron"))
PINK, YELLOW, VIOLET, GOLD = (RAMP[n] for n in ("star_sail_pink", "star_sail_yellow", "star_violet", "star_lantern"))
SHALLOW, LAGOON, DEEP, SAND, GLOW, CORAL = (RAMP[n] for n in ("star_shallow", "star_lagoon", "star_deep", "star_sand", "star_glow", "star_coral"))
SKY, BRASS, CREAM = RAMP["high_sky"], RAMP["brass"], RAMP["sailcloth"]
MINT_SAIL = tones("#4c7a72", "#8fbfae", "#bfe2cd", "#def5e2", "#f6fff6")
LEAF, BLOOM = tones("#1f4a44", "#2f7a5c", "#52a874", "#93d08c", "#d2f0a8"), RAMP["bougainvillea"]
# Planks that have been in the sun, and the round poles under them.
PLANK = tones(WOOD[0], WOOD[1], mix(WOOD[2], WOOD[3], 0.42), mix(WOOD[3], WOOD[4], 0.2), WOOD[4])
POLE = tones(TAR[0], mix(TAR[1], WOOD[1], 0.45), mix(TAR[2], WOOD[2], 0.5), mix(TAR[3], WOOD[3], 0.45), WOOD[3])
SEA = mix(LAGOON[1], LAGOON[2], 0.22)  # the lagoon seen from high up
HAZE = mix(LAGOON[0], LAGOON[1], 0.45)  # what distance does to everything below
HEIGHTS = {"high": 0.0, "mid": 0.17, "low": 0.33, "deep": 0.5}
# Paper lanterns: outline, shade, paper, light, and the flame behind it. None of them is red.
LANTERNS = {
    "gold": tones(*GOLD),
    "pink": tones("#7a4a5e", "#d98a9c", "#ffb6bd", "#ffd9d2", "#fff6ee"),
    "blue": tones("#2f5a86", "#6cabd8", "#a6dcf6", "#d3f1ff", "#ffffff"),
    "violet": tones("#4a4488", "#8f86dc", "#bdb5fa", "#dedaff", "#ffffff"),
    "mint": tones("#2c7468", "#6cc4a4", "#a6efcb", "#d5fbe3", "#ffffff"),
}


def sunk(img: np.ndarray, height: str | float) -> np.ndarray:
    """The picture further down: darker, and bluer with all the air above it."""
    part = HEIGHTS[height] if isinstance(height, str) else height
    if not part:
        return img
    out = img.copy()
    solid = img[..., 3] > 0
    haze = np.array(rgb(HAZE), dtype=float)
    out[solid, :3] = (img[solid, :3] * (1 - part) + haze * part + 0.5).astype(np.uint8)
    return out


def curve(a: tuple[float, float], b: tuple[float, float], sag: float, steps: int = 0) -> list[tuple[float, float]]:
    """The points of a hanging rope: a parabola is close enough."""
    n = steps or max(2, int(abs(b[0] - a[0]) / 3) + 1)
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n + sag * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]


class Rigging(House):
    """A canvas in tiles. Every method gives a layer for `done`. `night` lights the windows."""

    def __init__(self, columns: int, rows: int, night: bool = False, seed: int = 1) -> None:
        super().__init__(columns, rows)
        self.night = night
        self.dice = random.Random(seed)

    def blank(self) -> np.ndarray:
        return pixel.new(self.w, self.h)

    # Rope ------------------------------------------------------------------------------------------

    def rope(self, points: list[tuple[float, float]], r: list[str] = TAR, thick: int = 2, line: bool = False) -> np.ndarray:
        """A rope through some points, with its twist. The upper side is lit."""
        img = self.blank()
        for a, b in zip(points, points[1:]):
            path = self.stroke(a, b)
            steep = abs(b[1] - a[1]) > abs(b[0] - a[0])
            low = (pixel.shift(path, 1, 0) if steep else pixel.shift(path, 0, 1)) & ~path
            if thick > 1:
                pixel.paint(img, low, r[1] if thick == 2 else r[2])
            if thick > 2:
                pixel.paint(img, (pixel.shift(low, 1, 0) if steep else pixel.shift(low, 0, 1)) & ~path, r[1])
            pixel.paint(img, path, r[3])
            pixel.paint(img, path & ((self.xx + self.yy) % 3 == 0), r[4])
        return self.layer(img, line)

    def sagging(self, a: tuple[float, float], b: tuple[float, float], sag: float, r: list[str] = TAR, thick: int = 2, line: bool = False) -> np.ndarray:
        """A rope that hangs between two points."""
        return self.rope(curve(a, b, sag), r, thick, line)

    def wrap(self, x: int, y: int, w: int, h: int, r: list[str] = TAR, upright: bool = True) -> np.ndarray:
        """Turns of rope around a pole. Around an upright one they lie one above another."""
        img = self.blank()
        for k in range(h if upright else w):
            shade = (r[3], r[2], r[1])[k % 3]
            if upright:
                pixel.rect(img, x, y + k, w, 1, shade)
                pixel.put(img, x, y + k, mix(shade, r[4], 0.5))
                pixel.put(img, x + w - 1, y + k, r[1])
            else:
                pixel.rect(img, x + k, y, 1, h, shade)
                pixel.put(img, x + k, y, mix(shade, r[4], 0.5))
                pixel.put(img, x + k, y + h - 1, r[1])
        return self.layer(img)

    # Wood ------------------------------------------------------------------------------------------

    def pole(self, x: int, y: int, w: int, h: int, r: list[str] = POLE) -> np.ndarray:
        """An upright round pole, lit from the left, with a crack here and there."""
        img = self.blank()
        for k in range(w):
            part = (k + 0.5) / w
            pixel.rect(img, x + k, y, 1, h, r[4] if k == 0 and w > 2 else r[3] if part < 0.45 else r[2] if part < 0.75 else r[1])
        for k in range(h // 7):
            pixel.rect(img, x + 1 + (k * 5) % max(1, w - 2), y + 2 + k * 7, 1, 3, r[1])
        pixel.rect(img, x, y, w, 1, r[4])
        return self.layer(img)

    def beam(self, x: int, y: int, w: int, h: int = 4, r: list[str] = POLE) -> np.ndarray:
        """A pole that lies across, lit from above."""
        img = self.blank()
        for k in range(h):
            pixel.rect(img, x, y + k, w, 1, r[4] if k == 0 else r[3] if k < h * 0.45 else r[2] if k < h * 0.75 else r[1])
        for k in range(w // 11):
            pixel.rect(img, x + 3 + k * 11, y + 1 + k % max(1, h - 2), 4, 1, r[1])
        return self.layer(img)

    def strut(self, a: tuple[float, float], b: tuple[float, float], thick: float = 3, r: list[str] = POLE) -> np.ndarray:
        return self.layer(self.tone(self.limb_mask([a, b], [thick, thick]), r))

    def board(self, x: int, y: int, w: int, h: int, r: list[str] = PLANK, nails: bool = True) -> np.ndarray:
        """One flat board with a lit upper edge."""
        img = self.blank()
        pixel.rect(img, x, y, w, h, r[2])
        pixel.rect(img, x, y, w, 1, r[4])
        pixel.rect(img, x, y, 1, h, r[3])
        pixel.rect(img, x, y + h - 1, w, 1, r[1])
        pixel.rect(img, x + w - 1, y, 1, h, r[1])
        if h > 4:
            grain = mix(r[2], r[1], 0.4)
            pixel.rect(img, x + 3, y + h // 2, max(1, w // 2 - 2), 1, grain)
            pixel.rect(img, x + w // 2 + 2, y + h // 2 + 1, max(1, w // 3 - 2), 1, grain)
        if nails:
            for nx in (x + 1, x + w - 2):
                pixel.put(img, nx, y + 1, r[0])
        return self.layer(img)

    def slats(self, x: int, y: int, w: int, h: int, r: list[str] = PLANK, wide: int = 5) -> np.ndarray:
        """Boards standing side by side: a wall, or the back of a shelf."""
        img = self.blank()
        for px in range(x, x + w):
            u, k = (px - x) % wide, (px - x) // wide
            base = mix(r[2], r[1], (0.0, 0.3, 0.12, 0.42)[k * 3 % 4])
            pixel.rect(img, px, y, 1, h, r[3] if u == 0 else r[1] if u == wide - 1 else base)
            if u == 2:
                pixel.rect(img, px, y + 3 + k * 7 % max(1, h - 6), 1, 4, r[1])
        return self.layer(img)

    # Cloth and shell -------------------------------------------------------------------------------

    def sail(self, points: list[tuple[float, float]], r: list[str], seams: int = 7, patches: tuple[tuple[int, int, int, int, str], ...] = (),
             slant: float = 0.0) -> np.ndarray:
        """Old sailcloth: long seams, a lit ridge, a darker hem, and patches in other colors."""
        mask = pixel.poly(self.w, self.h, points)
        img = self.blank()
        pixel.paint(img, mask, r[2])
        across = np.floor(self.xx + self.yy * slant + 200).astype(int)
        pixel.paint(img, mask & (across // seams % 2 == 1), mix(r[2], r[3], 0.45))
        pixel.paint(img, mask & (across % seams == 0), mix(r[2], r[1], 0.5))
        for x, y, w, h, ramp in patches:
            c = RAMP[ramp]
            patch = mask & self.box(x, y, w, h)
            pixel.paint(img, patch, c[2])
            pixel.paint(img, patch & ((self.yy == y) | (self.xx == x)), c[3])
            stitch = mask & self.box(x - 1, y - 1, w + 2, h + 2) & ~self.box(x, y, w, h) & ((self.xx + self.yy) % 2 == 0)
            pixel.paint(img, stitch, r[1])
        pixel.paint(img, mask & ~pixel.shift(mask, 0, -3), mix(r[2], r[1], 0.45))
        pixel.paint(img, mask & ~pixel.shift(mask, 0, -1), r[1])
        pixel.paint(img, mask & ~pixel.shift(mask, -1, 0), mix(r[2], r[1], 0.7))
        pixel.paint(img, mask & ~pixel.shift(mask, 0, 2), r[3])
        pixel.paint(img, mask & ~pixel.shift(mask, 0, 1), r[4])
        return self.layer(img)

    def pearl(self, x: int, y: int, big: bool = False) -> np.ndarray:
        """A round of shell, set into wood."""
        rows = ".34.\n3442\n4321\n.21." if big else "43\n21"
        return self.grid(rows, {"1": PEARL[0], "2": PEARL[1], "3": PEARL[2], "4": PEARL[4]}, x, y)

    def tag(self, x: int, y: int, r: list[str] = CREAM, w: int = 4) -> np.ndarray:
        """A tag on its string, with two names."""
        img = self.blank()
        pixel.put(img, x + w // 2 - 1, y, TAR[3])
        pixel.rect(img, x, y + 1, w, 4, r[3])
        pixel.rect(img, x + w - 1, y + 1, 1, 4, r[2])
        pixel.rect(img, x, y + 4, w, 1, r[2])
        pixel.rect(img, x + 1, y + 2, w - 2, 1, TAR[2])
        pixel.rect(img, x, y + 3, w - 2, 1, TAR[3])
        return self.layer(img)

    def pulley(self, cx: float, cy: float, r: float = 4.5) -> np.ndarray:
        """A wheel in Skein's own orange-red, with a groove and a bright hub."""
        img = self.blank()
        d = (self.xx + 0.5 - cx) ** 2 + (self.yy + 0.5 - cy) ** 2
        body = d <= r * r
        pixel.paint(img, body, RED[2])
        pixel.paint(img, body & (self.xx + self.yy + 1 < cx + cy - r * 0.5), RED[3])
        pixel.paint(img, body & (self.xx + self.yy + 1 > cx + cy + r * 0.7), RED[1])
        if r > 3:
            pixel.paint(img, body & (d <= (r - 1.4) * (r - 1.4)) & (d > (r - 2.5) * (r - 2.5)), RED[1])
        pixel.paint(img, d <= (1.0 if r < 6 else 4.0), BRASS[3])
        pixel.put(img, int(cx - r * 0.5), int(cy - r * 0.6), RED[4])
        return self.layer(img)

    def paper(self, x: int, y: int, color: str, lit: bool, tall: bool = False) -> np.ndarray:
        """A round paper lantern that hangs by its top, 7 wide and 9 high. Unlit, it is only paper."""
        r = LANTERNS[color]
        rows = "...k...\n..ttt..\n.abccb.\nabcddcb\nabcddcb\nabbccbb\n.abbbb.\n..ttt..\n...s..."
        if tall:
            rows = "...k...\n..ttt..\n.abccb.\n.bcddc.\n.bcddc.\n.bccdc.\n.abccb.\n.aabbb.\n..ttt..\n...s..."
        use = r if lit else [r[0], mix(r[1], r[0], 0.3), mix(r[2], r[1], 0.6), mix(r[2], r[1], 0.3), r[2]]
        return self.grid(rows, {"a": use[1], "b": use[2], "c": use[3], "d": use[4], "t": TAR[2], "k": TAR[3], "s": use[2]}, x, y)


def heights(paint, names: tuple[str, ...] = ("high", "mid", "low"), *words) -> tuple[list[list[np.ndarray]], list[str]]:
    """One picture at several heights, as rows and states of an object."""
    img = paint(*words)
    return [[sunk(img, name)] for name in names], list(names)
