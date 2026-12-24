"""What the rooms of Port Brass and the Windrunner share: a few shapes, plaster walls, floors in the
shade of a wall, and lamps whose light is an object of its own.

`SmallRoom` comes from the rooms on Verbena Cay. The ramps are at the end of `palette.py`."""

from __future__ import annotations

import numpy as np

import pixel
import steady
import tiles
from houses import LINE, RAMP, blend
from make_tiles_verbena_interior import Room as SmallRoom
from tiles import PAD, T

OWN = ("room_coral", "room_cream", "room_mint", "room_lime", "room_brick", "parquet", "cement_tile", "flagstone", "old_deck",
       "old_hull", "ship_deck", "ship_hull", "room_raspberry", "room_neon_pink", "room_neon_cyan")
for _name in OWN:
    for _shade in RAMP[_name]:
        LINE[pixel.rgb(_shade)] = RAMP[_name][0]

DARK, WOOD, CREAM, BRASS, IRON, STEEL = (RAMP[n] for n in ("indoor_dark", "wood", "cream", "brass", "iron", "steel"))
AMBER, TEAL, RED, CANVAS, LEATHER, ROCK = (RAMP[n] for n in ("amber", "teal", "red", "canvas", "leather", "rock"))
PAPER = ("#fff8e4", "#e9d9b4", "#b59c86")
INK = "#5a5470"

# A tiny alphabet for signs, three by five.
LETTERS = {
    "A": ".x.x.xxxxx.xx.x", "B": "xx.x.xxx.x.xxx.", "C": ".xxx..x..x...xx", "D": "xx.x.xx.xx.xxx.", "E": "xxxx..xx.x..xxx",
    "F": "xxxx..xx.x..x..", "G": ".xxx..x.xx.x.xx", "H": "x.xx.xxxxx.xx.x", "I": "xxx.x..x..x.xxx", "K": "x.xx.xxx.x.xx.x",
    "L": "x..x..x..x..xxx", "M": "x.xxxxxxxx.xx.x", "N": "xx.x.xx.xx.xx.x", "O": ".x.x.xx.xx.x.x.", "P": "xx.x.xxx.x..x..",
    "R": "xx.x.xxx.x.xx.x", "S": ".xxx...x...xxx.", "T": "xxx.x..x..x..x.", "U": "x.xx.xx.xx.xxxx", "V": "x.xx.xx.xx.x.x.",
    "W": "x.xx.xxxxxxxx.x", "Y": "x.xx.x.x..x..x.", "0": "xxxx.xx.xx.xxxx", "1": ".x.xx..x..x.xxx", "2": "xx...x.x.x..xxx",
    "3": "xx...x.x...xxx.", "4": "x.xx.xxxx..x..x", "5": "xxxx..xx...xxx.", "8": "xxxx.xxxxx.xxxx", "-": "......xxx......", " ": "." * 15,
}


class Room(SmallRoom):
    """Adds round things, letters and light to the furniture maker."""

    def oval(self, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
        return ((self.xx + 0.5 - cx) / rx) ** 2 + ((self.yy + 0.5 - cy) / ry) ** 2 <= 1

    def fill(self, *parts: tuple[np.ndarray, str], line: bool = True) -> np.ndarray:
        """Masks and their colors, one over the other, as one layer."""
        img = pixel.new(self.w, self.h)
        for mask, color in parts:
            pixel.paint(img, mask, color)
        return self.layer(img, line)

    def shape(self, points: list[tuple[float, float]]) -> np.ndarray:
        return pixel.poly(self.w, self.h, points)

    def drum(self, cx: float, top: float, rx: float, ry: float, tall: int, ramp: str, inside: str = "", hoops: tuple[int, ...] = (), hoop: str = "iron") -> np.ndarray:
        """A round tub or pot seen a little from above. `inside` is the color of what is in it."""
        r, h = RAMP[ramp], RAMP[hoop]
        lid = self.oval(cx, top, rx, ry)
        body = lid.copy()
        for k in range(1, tall + 1):
            body |= pixel.shift(lid, 0, k)
        part = (self.xx + 0.5 - cx) / rx
        side = body & ~lid
        img = pixel.new(self.w, self.h)
        pixel.paint(img, side, r[2])
        pixel.paint(img, side & (part < -0.55), r[3])
        pixel.paint(img, side & (part > 0.45), r[1])
        for k in hoops:
            band = pixel.shift(lid, 0, k) & ~pixel.shift(lid, 0, k - 1) & side
            pixel.paint(img, band, h[1])
            pixel.paint(img, band & (part < -0.3), h[3])
        pixel.paint(img, lid, r[3])
        if inside:
            hole = self.oval(cx, top, rx - 2, max(1.0, ry - 1.4))
            pixel.paint(img, hole, r[0])
            pixel.paint(img, hole & self.oval(cx, top + 1.2, rx - 2, max(1.0, ry - 1.4)), inside)
        return self.layer(img)

    def words(self, text: str, x: int, y: int, color: str) -> np.ndarray:
        """Letters without an outline, for signs."""
        img = pixel.new(self.w, self.h)
        for i, letter in enumerate(text):
            for k, dot in enumerate(LETTERS[letter]):
                if dot == "x":
                    pixel.put(img, x + i * 4 + k % 3, y + k // 3, color)
        return img

    def scribble(self, x: int, y: int, w: int, rows: int, color: str = INK, gap: int = 2) -> np.ndarray:
        """Lines of writing too small to read. Every other one is shorter."""
        img = pixel.new(self.w, self.h)
        for i in range(rows):
            pixel.rect(img, x, y + i * gap, w - (i * 3 + x) % 4 if w > 4 else w, 1, color)
        return img

    def paper(self, x: int, y: int, w: int, h: int, rows: int = 0, ramp: tuple[str, str, str] = PAPER) -> np.ndarray:
        img = pixel.new(self.w, self.h)
        pixel.rect(img, x, y, w, h, ramp[0])
        pixel.rect(img, x + w - 1, y, 1, h, ramp[1])
        pixel.rect(img, x, y + h - 1, w, 1, ramp[1])
        if rows:
            pixel.over(img, self.scribble(x + 1, y + 1, w - 2, rows))
        return self.layer(img)

    def rays(self, cx: float, cy: float, r: float, frame: int, color: str) -> np.ndarray:
        """Eight short rays around a light. The upright ones and the slanted ones shine by turns."""
        img = pixel.new(self.w, self.h)
        for k in range(8):
            a, bright = k * np.pi / 4, k % 2 == frame // 2
            for step in (r + 1, r) if bright else (r,):
                pixel.put(img, int(cx + steady.cos(a) * step), int(cy + steady.sin(a) * step), color)
        return img

    def raw(self, layers: list[np.ndarray]) -> np.ndarray:
        """Layers as they are, without a line around the whole: for light, paint and marks on a floor."""
        out = np.zeros_like(layers[0])
        for layer in layers:
            show = layer[..., 3] == 255
            out[show] = layer[show]
        return out


# Walls -----------------------------------------------------------------------------------------------

def rim_tile() -> np.ndarray:
    """The top of a wall: nothing to see, darker than any room."""
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, DARK[1])
    return img


def plaster_face(ramp: str, variant: int) -> np.ndarray:
    """The upper half of a wall in the city: a cream molding with a brass line, its shadow, plaster."""
    r, c = RAMP[ramp], RAMP["room_cream"]
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    for y, color in enumerate((DARK[0], c[3], c[2], c[1], BRASS[2], BRASS[0], r[1], blend(r[2], r[1], 0.4))):
        pixel.rect(img, 0, y, T, 1, color)
    pixel.rect(img, (2, 8, 5)[variant], 4, 3, 1, BRASS[3])
    for x, y, n in (((4, 11, 4),), ((9, 13, 4), (2, 10, 2)), ())[variant]:
        pixel.rect(img, x, y, n, 1, r[3])
        pixel.rect(img, x + 1, y + 1, n, 1, blend(r[2], r[1], 0.3))
    return img


def plaster_foot(ramp: str, dado: str, variant: int) -> np.ndarray:
    """The lower half: plaster, a brass rail, a row of glazed tiles, a dark skirting on the floor."""
    r, d, c = RAMP[ramp], RAMP[dado], RAMP["room_cream"]
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    if variant == 1:
        pixel.rect(img, 5, 1, 4, 1, r[3])
    pixel.rect(img, 0, 3, T, 1, BRASS[3])
    pixel.rect(img, 0, 4, T, 1, BRASS[1])
    pixel.rect(img, 0, 5, T, 8, d[2])
    pixel.rect(img, 0, 5, T, 1, d[1])
    yy, xx = np.mgrid[0:T, 0:T]
    diamond = np.abs(xx % 8 - 3.5) + np.abs(yy - 8.5) <= 3
    pixel.paint(img, diamond & (yy > 5) & (yy < 13), c[2])
    pixel.paint(img, diamond & (yy > 5) & (yy < 9) & (xx % 8 < 4), c[3])
    pixel.paint(img, (xx % 8 == 7) & (yy > 5) & (yy < 13), d[1])
    pixel.rect(img, 0, 13, T, 1, WOOD[2])
    pixel.rect(img, 0, 14, T, 1, WOOD[1])
    pixel.rect(img, 0, 15, T, 1, WOOD[0])
    return img


STRAIGHT = tiles.Bank(0, [0] * 16, 0.01)


def wall_rim(mask: int, frame: int, number: int) -> np.ndarray:
    """A thin worn edge where the top of a wall meets the room."""
    if mask in (255 & ~tiles.SE, 255 & ~tiles.SW):
        # The end of a back wall: its lower half stands beside this tile, so the edge runs on up.
        mask &= ~(tiles.E | tiles.NE) if not mask & tiles.SE else ~(tiles.WEST | tiles.NW)
    d = STRAIGHT.distance(mask)
    img = tiles.wide(rim_tile())
    pixel.paint(img, d < 4, DARK[2])
    pixel.paint(img, d < 3, DARK[3])
    pixel.paint(img, d < 1, DARK[0])
    return img


def shaded_floor(base: np.ndarray, ramp: str):
    """A painter for floor beside walls: deep shade under the back wall, narrow beside the left one."""
    r = RAMP[ramp]
    lit, dark = np.array(pixel.rgb(r[3])), np.array(pixel.rgb(r[1]))

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        img = tiles.wide(base)
        yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
        shade = np.zeros(xx.shape, bool)
        if not mask & tiles.WEST:
            shade |= xx < 2
        if not mask & tiles.N:
            shade |= yy < 3
        elif not mask & tiles.NW and mask & tiles.WEST:
            shade |= (yy < 3) & (xx < 2)
        light = (img[..., :3] == lit).all(axis=2)
        joint = (img[..., :3] == dark).all(axis=2)
        pixel.paint(img, shade & ~joint, blend(r[2], r[1], 0.7))
        pixel.paint(img, shade & light, blend(r[2], r[1], 0.45))
        if not mask & tiles.N:
            pixel.paint(img, yy < 1, r[0])
        return img

    return paint


# Lamps -----------------------------------------------------------------------------------------------

WALL_LAMP = """
..bb....
.bBbb...
.bb.....
.b.kkkk.
.b.gGGg.
.bbgGGg.
...gGGg.
...gggg.
...kbbk.
....bb..
"""


def wall_lamp() -> np.ndarray:
    """A brass arm with a glass chimney. Its flame is `wall_lamp_light`."""
    f = Room(1, 2)
    return f.end([f.grid(WALL_LAMP, {"b": BRASS[2], "B": BRASS[4], "k": BRASS[1], "g": "#c9b48a", "G": "#e9d6a2"}, 4, 7)])


def lamp_light(cx: float, cy: float, frame: int, color: str = "amber", columns: int = 1, rows: int = 2, half: tuple[float, float] = (1.6, 2.4), reach: float = 4.6) -> np.ndarray:
    """A flame that breathes: the heart of a lamp and a few points of light around it."""
    f = Room(columns, rows)
    r = RAMP[color]
    grow = (0.5, 0.0, -0.4, 0.0)[frame]
    flame = f.oval(cx, cy, half[0] + grow, half[1] + grow)
    core = f.oval(cx, cy + 0.6, max(0.8, half[0] * 0.55), half[1] * 0.55 + grow / 2)
    return f.raw([f.rays(cx, cy, reach, frame, r[2]), f.fill((flame, r[3]), (core, r[4]), line=False)])


# Colors ----------------------------------------------------------------------------------------------

def fewer_colors(page: tiles.Page, most: int = 250) -> None:
    """A sheet holds 256 colors. Of the two that are most alike, the rarer one gives way, until they fit."""
    whole = np.vstack(page.rows)
    seen = whole[whole[..., 3] == 255][:, :3]
    colors, counts = np.unique(seen, axis=0, return_counts=True)
    colors, counts = [tuple(int(v) for v in c) for c in colors], [int(n) for n in counts]
    into: dict[tuple[int, int, int], tuple[int, int, int]] = {}
    while len(colors) > most:
        points = np.array(colors, dtype=float)
        apart = ((points[:, None] - points[None]) ** 2).sum(axis=2)
        apart[np.tril_indices(len(colors))] = np.inf
        a, b = (int(v) for v in np.unravel_index(int(apart.argmin()), apart.shape))
        rare, common = (a, b) if counts[a] < counts[b] else (b, a)
        into = {k: colors[common] if v == colors[rare] else v for k, v in into.items()} | {colors[rare]: colors[common]}
        counts[common] += counts[rare]
        del colors[rare], counts[rare]
    for row in page.rows:
        for old, new in into.items():
            row[(row[..., :3] == old).all(axis=2) & (row[..., 3] == 255), :3] = new
