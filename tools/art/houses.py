"""Parts of houses seen from the front and a little above: roofs, walls, doors, windows, small things.

A house is a list of layers for `pixel.stack`, from the back to the front. Every part gives its own
dark line to what lies behind it. The bottom row of the picture touches the ground.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
from make_tiles_verbena import shadow, stones
from pixel import rgb
from rig import Point, Rig
from tiles import T

RAMP = palette.RAMPS
LINE = palette.LINE_OF


def blend(a: str, b: str, part: float) -> str:
    """A shade between two that keeps the outline of the first."""
    out = palette.mix(a, b, part)
    LINE.setdefault(rgb(out), LINE.get(rgb(a), "#2f1b2e"))
    return out


ROOF = RAMP["roof"]
ROOF_DIM = [ROOF[0], blend(ROOF[1], ROOF[0], 0.25), blend(ROOF[2], ROOF[1], 0.45), blend(ROOF[3], ROOF[2], 0.6)]
OLD_ROOF = RAMP["driftwood"]
GLASS = ("#1f4f70", "#2f7a96", "#8fd0d8")
for _shade in GLASS:
    LINE.setdefault(rgb(_shade), RAMP["wood"][0])

LANTERN = """
..k..
.kkk.
kyYyk
kYWYk
kyYyk
.kkk.
"""
LANTERN_INK = {"amber": {"y": RAMP["amber"][2], "Y": RAMP["amber"][3], "W": RAMP["amber"][4], "k": RAMP["wood"][1]},
               "blue": {"y": RAMP["lantern_blue"][1], "Y": RAMP["lantern_blue"][2], "W": RAMP["lantern_blue"][3], "k": RAMP["wood"][1]}}


class House(Rig):
    """Drawing on a picture given in tiles."""

    def __init__(self, columns: int, rows: int) -> None:
        super().__init__(columns * T, rows * T)
        self.yy, self.xx = np.mgrid[0:self.h, 0:self.w]

    def box(self, x: int, y: int, w: int, h: int) -> np.ndarray:
        return (self.xx >= x) & (self.xx < x + w) & (self.yy >= y) & (self.yy < y + h)

    # Roofs ---------------------------------------------------------------------------------------

    def _tiled(self, mask: np.ndarray, across: np.ndarray, down: np.ndarray, r: list[str], row: np.ndarray) -> np.ndarray:
        """Rounded roof tiles, four pixels wide and five long. A few are newer than the rest."""
        img = pixel.new(self.w, self.h)
        u, v = (across + row % 2 * 2) % 4, down % 5
        pixel.paint(img, mask, r[2])
        pixel.paint(img, mask & (v < 3) & (u == 1), blend(r[2], r[3], 0.55))
        pixel.paint(img, mask & (v == 0) & (u < 3), r[3])
        pixel.paint(img, mask & (u == 3), blend(r[2], r[1], 0.6))
        pixel.paint(img, mask & (v == 4), r[1])
        number = (across + row % 2 * 2) // 4
        new_tile = (number * 7 + row * 5) % 23 == 0
        pixel.paint(img, mask & new_tile & (u < 3) & (v < 4), r[3])
        return img

    def slope(self, points: list[Point], r: list[str] = ROOF, ridge: bool = True) -> np.ndarray:
        """A roof that comes down toward the viewer. The ridge is the top edge, the eave the bottom one."""
        mask = pixel.poly(self.w, self.h, points)
        top, low = int(np.nonzero(mask.any(axis=1))[0][0]), int(np.nonzero(mask.any(axis=1))[0][-1])
        down = low - self.yy + 0  # whole tiles at the eave, cut ones under the ridge
        row = down // 5
        img = self._tiled(mask, self.xx, 4 - down % 5, r, row)
        if ridge:
            pixel.paint(img, mask & (self.yy < top + 2), r[3])
            pixel.paint(img, mask & (self.yy < top + 2) & (self.xx % 6 == 5), r[1])
            pixel.paint(img, mask & (self.yy == top + 2), r[1])
        return self.layer(img)

    def gable(self, cx: int, peak: int, eave: int, reach: int, deep: int, r: list[str] = ROOF, dim: list[str] = ROOF_DIM) -> np.ndarray:
        """A roof whose end faces the viewer. The front edge runs from (cx, peak) down to `eave`,
        `reach` pixels to each side; the ridge goes back by `deep` pixels."""
        rise = (eave - peak) / reach
        side = np.abs(self.xx + 0.5 - cx)
        front = np.floor(peak + side * rise).astype(int)
        mask = (side <= reach) & (self.yy <= front) & (self.yy > front - deep)
        back = front - self.yy
        img = pixel.new(self.w, self.h)
        s = np.floor(side).astype(int)
        for part, ramp in ((self.xx + 0.5 < cx, r), (self.xx + 0.5 > cx, dim)):
            tiled = self._tiled(mask & part, back, s, ramp, s // 5)
            pixel.over(img, tiled)
        # The board along the front edge, lit on the left.
        pixel.paint(img, mask & (back < 2), RAMP["wood"][3])
        pixel.paint(img, mask & (back == 0), RAMP["wood"][2])
        pixel.paint(img, mask & (back < 2) & (self.xx + 0.5 > cx), RAMP["wood"][2])
        pixel.paint(img, mask & (back == 0) & (self.xx + 0.5 > cx), RAMP["wood"][1])
        pixel.paint(img, mask & (back == 2), r[0])
        pixel.paint(img, mask & (side < 1.5) & (back > 2), r[3])
        return self.layer(img)

    def gable_wall(self, cx: int, peak: int, eave: int, reach: int) -> list[Point]:
        """The triangle under a gable, for `clapboard`."""
        return [(cx, peak), (cx + reach - 2, eave - 1), (cx + reach - 2, eave + 1), (cx - reach + 2, eave + 1), (cx - reach + 2, eave - 1)]

    # Walls ---------------------------------------------------------------------------------------

    def _shaded_top(self, img: np.ndarray, mask: np.ndarray, r: list[str], deep: int) -> None:
        """What the eave throws on a wall."""
        for k in range(deep):
            edge = mask & ~pixel.shift(mask, 0, k + 1)
            pixel.paint(img, edge & (img[..., :3] == np.array(rgb(r[2]))).all(axis=2), blend(r[1], r[2], 0.25))
            pixel.paint(img, edge & (img[..., :3] == np.array(rgb(blend(r[2], r[3], 0.6)))).all(axis=2), blend(r[1], r[2], 0.5))

    def clapboard(self, points: list[Point], ramp: str, shade: int = 4, trim: bool = True) -> np.ndarray:
        """Painted boards laid across, worn at their joints."""
        r = RAMP[ramp]
        mask = pixel.poly(self.w, self.h, points)
        img = pixel.new(self.w, self.h)
        v = self.yy % 4
        board = self.yy // 4
        pixel.paint(img, mask, r[2])
        pixel.paint(img, mask & (v == 0), blend(r[2], r[3], 0.6))
        pixel.paint(img, mask & (v == 3), blend(r[1], r[2], 0.3))
        joint = (self.xx + board * 11) % 29 == 0
        pixel.paint(img, mask & joint & (v < 3), r[1])
        worn = ((self.xx + board * 17) % 41 < 5) & (v == 1)
        pixel.paint(img, mask & worn, r[3])
        self._shaded_top(img, mask, r, shade)
        if trim:
            left, right = mask & ~pixel.shift(mask, 2, 0), mask & ~pixel.shift(mask, -2, 0)
            c = RAMP["cream"]
            low = self.yy > self.yy[mask].max() - 24
            pixel.paint(img, left & low, c[3])
            pixel.paint(img, right & low, blend(c[2], c[1], 0.4))
        return self.layer(img)

    def planks(self, points: list[Point], ramp: str, shade: int = 4, wide: int = 4) -> np.ndarray:
        """Boards standing upright."""
        r = RAMP[ramp]
        mask = pixel.poly(self.w, self.h, points)
        img = pixel.new(self.w, self.h)
        u, board = self.xx % wide, self.xx // wide
        pixel.paint(img, mask, r[2])
        pixel.paint(img, mask & (board % 5 == 2), blend(r[2], r[1], 0.35))
        pixel.paint(img, mask & (u == 0), blend(r[2], r[3], 0.6))
        pixel.paint(img, mask & (u == wide - 1), r[1])
        pixel.paint(img, mask & (u == 1) & ((self.yy + board * 9) % 19 < 3), r[1])
        self._shaded_top(img, mask, r, shade)
        return self.layer(img)

    def limewashed(self, points: list[Point], shade: int = 4, ramp: str = "limewash", seed: int = 0) -> np.ndarray:
        """Whitewashed stone: mostly plain, with a few blocks showing through."""
        r = RAMP[ramp]
        mask = pixel.poly(self.w, self.h, points)
        img = pixel.new(self.w, self.h)
        pixel.paint(img, mask, r[3])
        right = mask & ~pixel.shift(mask, -3, 0)
        pixel.paint(img, right, r[2])
        pixel.paint(img, mask & ~pixel.shift(mask, 0, -3), r[2])
        row, col = self.yy // 5, (self.xx + self.yy // 5 % 2 * 4) // 8
        shown = (row * 7 + col * 5 + seed) % 9 < 2
        x, y = (self.xx + row % 2 * 4) % 8, self.yy % 5
        pixel.paint(img, mask & shown & (y == 4) & (x < 7), r[1])
        pixel.paint(img, mask & shown & (x == 7), r[2])
        pixel.paint(img, mask & shown & (y == 3) & (x < 6) & (x > 2), r[2])
        for k in range(shade):
            edge = mask & ~pixel.shift(mask, 0, k + 1)
            pixel.paint(img, edge, r[1] if k < shade - 1 else r[2])
        return self.layer(img)

    def stilts(self, x0: int, x1: int, y: int, posts: list[int], ramp: str = "driftwood") -> np.ndarray:
        """The beam a house rests on, posts under it, and the dark below."""
        img = pixel.new(self.w, self.h)
        w, p = RAMP["wood"], RAMP[ramp]
        pixel.rect(img, x0 + 1, y + 3, x1 - x0 - 2, self.h - y - 4, "#2b2233")
        for x in posts:
            pixel.rect(img, x, y + 3, 4, self.h - y - 3, p[2])
            pixel.rect(img, x, y + 3, 1, self.h - y - 3, p[3])
            pixel.rect(img, x + 3, y + 3, 1, self.h - y - 3, p[1])
        pixel.rect(img, x0, y, x1 - x0, 1, w[4])
        pixel.rect(img, x0, y + 1, x1 - x0, 1, w[2])
        pixel.rect(img, x0, y + 2, x1 - x0, 1, w[1])
        return self.layer(img)

    def steps(self, x: int, y: int, w: int, ramp: str = "wood") -> np.ndarray:
        """Porch steps down to the bottom row, each a pixel wider."""
        img = pixel.new(self.w, self.h)
        r = RAMP[ramp]
        n = (self.h - 1 - y) // 3
        for i in range(n):
            pixel.rect(img, x - i, y + i * 3, w + 2 * i, 1, r[-1])
            pixel.rect(img, x - i, y + i * 3 + 1, w + 2 * i, 1, r[2] if ramp == "wood" else r[2])
            pixel.rect(img, x - i, y + i * 3 + 2, w + 2 * i, 1, r[1])
        return self.layer(img)

    def tower(self, cx: float, top: int, low: int, narrow: float, broad: float, bands: tuple[int, ...] = ()) -> np.ndarray:
        """A round whitewashed tower, narrower at the top. Its courses bend around it. `bands` are the
        painted courses, counted from the ground of the picture upward in rows of six."""
        r = RAMP["limewash"]
        half = narrow + (self.yy - top) / (low - top) * (broad - narrow)
        side = self.xx + 0.5 - cx
        mask = (np.abs(side) < half) & (self.yy >= top) & (self.yy < low)
        img = pixel.new(self.w, self.h)
        part = side / half
        curve = np.round((1 - part ** 2).clip(0) ** 0.5 * 2.4).astype(int)
        row, line = (self.yy - curve) // 6, (self.yy - curve) % 6
        band = np.isin(row, bands)
        for where, ramp in ((~band, r), (band, ROOF)):
            m = mask & where
            white = ramp is r
            base, dark = ramp[2], ramp[1]
            pixel.paint(img, m, ramp[3] if white else blend(ramp[2], ramp[3], 0.35))
            pixel.paint(img, m & (part > 0.05), blend(ramp[3], ramp[2], 0.5) if white else base)
            pixel.paint(img, m & (part > 0.42), base if white else blend(ramp[2], ramp[1], 0.5))
            pixel.paint(img, m & (part > 0.76), dark)
            pixel.paint(img, m & (part < -0.86), base)
            stone = (self.xx + row * 13) % 17
            pixel.paint(img, m & (line == 5) & (stone < 6), base if white else dark)
            pixel.paint(img, m & (line > 2) & (line < 5) & (stone == 6), base if white else dark)
        return self.layer(img)

    # Doors and windows ---------------------------------------------------------------------------

    def open_door(self, x: int, y: int, leaf: str, h: int = 22, w: int = 14, frame: str = "wood") -> np.ndarray:
        """A door that stands open, with a warm room behind it. Only houses one can enter have one."""
        img = pixel.new(self.w, self.h)
        f, r, a = RAMP[frame], RAMP[leaf], RAMP["amber"]
        pixel.rect(img, x, y, w, h, f[3])
        pixel.rect(img, x + w - 1, y, 1, h, f[1])
        pixel.rect(img, x + 1, y + 1, w - 2, h - 1, f[2])
        pixel.rect(img, x + 2, y + 2, w - 4, h - 2, "#4a2430")
        pixel.rect(img, x + 2, y + 3, w - 4, h - 3, "#6b3630")
        pixel.rect(img, x + 6, y + 6, w - 9, h - 6, "#a45a34")
        pixel.rect(img, x + 2, y + h - 5, w - 4, 5, blend(a[1], a[2], 0.3))
        pixel.rect(img, x + 6, y + h - 3, w - 8, 3, a[3])
        # The leaf, swung inward against the left side.
        pixel.rect(img, x + 2, y + 2, 4, h - 2, r[2])
        pixel.rect(img, x + 2, y + 2, 1, h - 2, r[3])
        pixel.rect(img, x + 5, y + 2, 1, h - 1, r[0])
        for k in (6, h - 7):
            pixel.rect(img, x + 3, y + k, 2, 1, r[1])
        pixel.put(img, x + 4, y + h // 2, RAMP["brass"][3])
        return self.layer(img)

    def shut_door(self, x: int, y: int, leaf: str, h: int = 20, w: int = 12, frame: str = "cream") -> np.ndarray:
        img = pixel.new(self.w, self.h)
        f, r = RAMP[frame], RAMP[leaf]
        pixel.rect(img, x, y, w, h, f[3])
        pixel.rect(img, x + w - 1, y + 1, 1, h - 1, f[1])
        pixel.rect(img, x + 1, y + 1, w - 2, h - 1, r[0])
        pixel.rect(img, x + 2, y + 2, w - 4, h - 2, r[2])
        for k in range(x + 2, x + w - 2, 3):
            pixel.rect(img, k, y + 2, 1, h - 2, r[3])
            pixel.rect(img, k + 2, y + 2, 1, h - 2, r[1])
        for k in (5, h - 5):
            pixel.rect(img, x + 2, y + k, w - 4, 1, r[1])
        pixel.put(img, x + w - 4, y + h // 2, RAMP["brass"][3])
        pixel.put(img, x + w - 4, y + h // 2 + 1, RAMP["brass"][1])
        return self.layer(img)

    def window(self, x: int, y: int, w: int, h: int, shutters: str = "", curtain: str = "", box: bool = False, frame: str = "cream") -> np.ndarray:
        img = pixel.new(self.w, self.h)
        c = RAMP[frame]
        pixel.rect(img, x, y, w, h, c[3])
        pixel.rect(img, x + w - 1, y, 1, h, c[2])
        pixel.rect(img, x, y + h - 1, w, 1, c[1])
        gx, gy, gw, gh = x + 1, y + 1, w - 2, h - 2
        pixel.rect(img, gx, gy, gw, gh, GLASS[1])
        pixel.rect(img, gx, gy, gw, 1, GLASS[0])
        for k in range(gh):
            for d in (0, 1):
                if gx <= gx + gw - 2 - k + d < gx + gw and d + gw > 4:
                    pixel.put(img, gx + gw - 2 - k + d, gy + k, GLASS[2] if d == 0 else GLASS[1])
        if curtain:
            t = RAMP[curtain]
            for k in range(gh - 1):
                n = max(1, 3 - k // 2) if gw > 6 else 1
                pixel.rect(img, gx, gy + k, n, 1, t[3])
                pixel.rect(img, gx + gw - n, gy + k, n, 1, t[2])
        if w >= 9:
            pixel.rect(img, x + w // 2, gy, 1, gh, c[2])
        if h >= 9:
            pixel.rect(img, gx, y + h // 2, gw, 1, c[2])
        if shutters:
            s = RAMP[shutters]
            for sx in (x - 4, x + w + 1):
                pixel.rect(img, sx, y, 3, h, s[2])
                pixel.rect(img, sx, y, 1, h, s[3])
                for k in range(y + 1, y + h, 2):
                    pixel.rect(img, sx + 1, k, 2, 1, s[1])
            pixel.rect(img, x - 1, y, 1, h, s[0])
            pixel.rect(img, x + w, y, 1, h, s[0])
        layers = [self.layer(img)]
        if box:
            layers.append(self.flower_box(x - 1, y + h, w + 2))
        return self.merge(layers)

    def flower_box(self, x: int, y: int, w: int) -> np.ndarray:
        img = pixel.new(self.w, self.h)
        g, wood = RAMP["leaf"], RAMP["wood"]
        pixel.rect(img, x, y + 1, w, 1, wood[3])
        pixel.rect(img, x, y + 2, w, 1, wood[1])
        for k in range(w):
            pixel.put(img, x + k, y, g[2] if k % 3 else g[1])
            if k % 4 == 1:
                pixel.put(img, x + k, y - 1, RAMP["coral_pink"][2] if k % 8 == 1 else RAMP["coral_gold"][3])
            elif k % 4 == 3:
                pixel.put(img, x + k, y - 1, g[3])
        return self.layer(img)

    def round_window(self, cx: int, cy: int, r: float, frame: str = "cream", lit: bool = False) -> np.ndarray:
        img = pixel.new(self.w, self.h)
        c = RAMP[frame]
        pixel.paint(img, pixel.disc(self.w, self.h, cx, cy, r), c[3])
        glass = pixel.disc(self.w, self.h, cx, cy, r - 1.3)
        a = RAMP["amber"]
        pixel.paint(img, glass, a[3] if lit else GLASS[1])
        pixel.paint(img, glass & (self.yy + self.xx < cx + cy - 2), a[4] if lit else GLASS[2])
        pixel.paint(img, glass & (self.yy + self.xx > cx + cy + 2), a[2] if lit else GLASS[0])
        pixel.paint(img, glass & ((self.xx == cx) | (self.yy == cy)), c[2])
        return self.layer(img)

    # Small things --------------------------------------------------------------------------------

    def chimney(self, x: int, y: int, w: int, h: int) -> np.ndarray:
        img = pixel.new(self.w, self.h)
        stones(img, self.box(x, y + 2, w, h - 2), 4, 5, 2)
        r = RAMP["rock"]
        pixel.rect(img, x - 1, y, w + 2, 1, r[4])
        pixel.rect(img, x - 1, y + 1, w + 2, 1, r[2])
        pixel.rect(img, x, y + 2, w, 1, r[1])
        pixel.rect(img, x + w - 1, y + 2, 1, h - 2, r[1])
        return self.layer(img)

    def lantern(self, x: int, y: int, color: str = "amber") -> np.ndarray:
        return self.grid(LANTERN, LANTERN_INK[color], x, y)

    def barrel(self, x: int, y: int) -> np.ndarray:
        ink = palette.keys(**{"0123": "wood"}) | {"i": RAMP["iron"][1], "I": RAMP["iron"][3]}
        return self.grid(BARREL, ink, x, y)

    def pot(self, x: int, y: int, flower: str = "coral_pink") -> np.ndarray:
        ink = {"t": ROOF[2], "T": ROOF[3], "d": ROOF[1], "g": RAMP["leaf"][2], "G": RAMP["leaf"][3], "f": RAMP[flower][2], "F": RAMP[flower][3]}
        return self.grid(POT, ink, x, y)

    def net(self, points: list[Point], floats: list[Point] = (), ramp: str = "canvas") -> np.ndarray:
        """A hanging fishing net: one strand wide, so that what is behind shows through, with cork floats."""
        r = RAMP[ramp]
        mask = pixel.poly(self.w, self.h, points)
        img = pixel.new(self.w, self.h)
        up, down = (self.xx + self.yy) % 5 == 0, (self.xx - self.yy) % 5 == 0
        pixel.paint(img, mask & pixel.shift(mask & (up | down), 1, 1), r[1])
        pixel.paint(img, mask & (up | down), r[3])
        pixel.paint(img, mask & up & down, r[2])
        rim = mask & ~(pixel.shift(mask, 0, 1) & pixel.shift(mask, 0, -1) & pixel.shift(mask, 1, 0) & pixel.shift(mask, -1, 0))
        pixel.paint(img, rim, r[2])
        pixel.paint(img, mask & ~pixel.shift(mask, 0, 1), r[3])
        corks = pixel.new(self.w, self.h)
        for x, y in floats:
            pixel.rect(corks, int(x), int(y), 3, 2, RAMP["coral_gold"][2])
            pixel.rect(corks, int(x), int(y), 2, 1, RAMP["coral_gold"][3])
        return self.merge([img, self.layer(corks)])

    def merge(self, layers: list[np.ndarray]) -> np.ndarray:
        """Layers as one, without a line around it: the line is already in each of them."""
        out = np.zeros_like(layers[0])
        for layer in layers:
            show = (layer[..., 3] == 255) | ((layer[..., 3] == pixel.INNER) & (out[..., 3] != 255))
            show |= (layer[..., 3] == pixel.INNER) & (out[..., 3] == 255)
            full = out[..., 3] == 255
            out[show] = layer[show]
            out[show & full, 3] = 255
        return out

    def done(self, layers: list[np.ndarray], shade: tuple[float, float, float, float] | None = None) -> np.ndarray:
        """The finished picture, with a shadow to its lower right."""
        out = pixel.stack(layers, LINE)
        return shadow(out, *shade) if shade else out


BARREL = """
.233322221.
iIIiiiiiiii
23323222211
23323222211
23323222211
iIIiiiiiiii
23323222211
22322222111
iIIiiiiiiii
.223222111.
"""
POT = """
..F.f...
.fgFgf..
.GgGgGf.
gGgggGg.
.gggggg.
.TTTttd.
.dddddd.
..Tttd..
..Tttd..
"""
