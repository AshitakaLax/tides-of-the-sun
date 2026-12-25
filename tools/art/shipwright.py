"""Parts of ships and of things made from ships: planked hulls, portholes, ropes, cloth, leaves, gulls.

Used for the wrecks of the Long Spit, the houses of Gullrest and the Windrunner. The light comes from
the top left. `Yard` draws like `House` and keeps a second picture with only what shines at night.
"""

from __future__ import annotations

import math
from contextlib import contextmanager

import numpy as np

import palette
import pixel
import steady
from houses import GLASS, House, blend
from rig import Point
from tiles import T

RAMP = palette.RAMPS
LINE = palette.LINE_OF
SHADOW = "#2f4a4c"


@contextmanager
def other_ramps(**names: str):
    """Pictures made inside use other colors: `with other_ramps(leaf="straw"):`"""
    was = {name: RAMP[name] for name in names}
    RAMP.update({name: RAMP[other] for name, other in names.items()})
    try:
        yield
    finally:
        RAMP.update(was)


def chance(x: np.ndarray | int, y: np.ndarray | int, seed: int) -> np.ndarray | int:
    """A number from 0 to 255 that looks like chance and is always the same."""
    n = (x * 374761393 + y * 668265263 + seed * 974634777) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return (n ^ (n >> 16)) & 255


def curve(points: list[Point], w: int, gap: float = 9999.0) -> np.ndarray:
    """The height of a smooth line through `points` for every column; `gap` where it is not."""
    pts = [points[0]] + points + [points[-1]]
    xs, ys = [], []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1:i + 3]
        for k in range(24):
            t = k / 24
            for axis, out in ((0, xs), (1, ys)):
                a, b, c, d = p0[axis], p1[axis], p2[axis], p3[axis]
                out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    xs.append(points[-1][0])
    ys.append(points[-1][1])
    order = np.argsort(xs, kind="stable")
    return np.interp(np.arange(w) + 0.5, np.array(xs)[order], np.array(ys)[order], left=gap, right=gap)


def ground_shadow(img: np.ndarray, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    """A shadow in every other pixel, behind what is already drawn."""
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    m = ((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / ry) ** 2 <= 1
    pixel.paint(img, m & (img[..., 3] == 0) & ((xx + yy) % 2 == 0), SHADOW)
    return img


def sand_drift(img: np.ndarray, line: np.ndarray, ramp: str = "gold_sand") -> None:
    """Sand blown against something: covers it below `line`, with a lit crest and loose grains."""
    r = RAMP[ramp]
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    line = np.round(line)
    below = yy >= line[None, :]
    pixel.paint(img, below, r[3])
    pixel.paint(img, below & (yy == line[None, :]), r[4])
    pixel.paint(img, below & (chance(xx, yy, 3) < 9) & (yy > line[None, :] + 1), r[2])
    pixel.paint(img, below & (chance(xx // 5, yy, 5) < 22) & (yy > line[None, :] + 2), r[2])
    # Where it ends, the ground of the map goes on: the lower rim breaks into grains.
    edge = below & (chance(xx, yy, 9) < 150) & (yy >= h - 1)
    img[edge] = 0


class Yard(House):
    """Drawing on a picture given in tiles, with hulls. What shines at night also goes to `glow`."""

    def __init__(self, columns: int, rows: int) -> None:
        super().__init__(columns, rows)
        self.glow = pixel.new(self.w, self.h)

    # Hulls ---------------------------------------------------------------------------------------

    def _boarded(self, mask: np.ndarray, number: np.ndarray, count: int, along: np.ndarray, r: list[str], seed: int,
                 down: tuple[int, int] = (0, 1), wear: int = 26) -> np.ndarray:
        """Fills a hull with boards. `number` counts them from the lit side to the dark one, `along`
        runs in their direction, and `down` is the step from a board to the next."""
        img = pixel.new(self.w, self.h)
        tones = [blend(r[3], r[2], 0.15), blend(r[2], r[3], 0.45), r[2], blend(r[2], r[1], 0.25), blend(r[2], r[1], 0.5), blend(r[2], r[1], 0.75)]
        level = np.clip(number * len(tones) // max(count, 1), 0, len(tones) - 1).astype(int)
        for i, shade in enumerate(tones):
            pixel.paint(img, mask & (level == i), shade)
        # A board here and there is newer or more faded than the rest.
        piece = (along + number.astype(int) * 23) // 27
        luck = chance(piece, number.astype(int), seed)
        for i in range(1, len(tones)):
            pixel.paint(img, mask & (level == i) & (luck < wear), tones[i - 1])
        for i in range(len(tones) - 1):
            pixel.paint(img, mask & (level == i) & (luck > 255 - wear), tones[i + 1])
        dx, dy = down
        seam = mask & (number != pixel.shift(number + 1000, -dx, -dy) - 1000) & pixel.shift(mask, -dx, -dy)
        crest = mask & (number != pixel.shift(number + 1000, dx, dy) - 1000) & pixel.shift(mask, dx, dy)
        for i, shade in enumerate(tones):
            pixel.paint(img, crest & (level == i), tones[max(i - 1, 0)] if i else r[3])
        pixel.paint(img, seam, blend(r[1], r[0], 0.3))
        joint = ((along + number.astype(int) * 23) % 27 == 0) & mask & ~seam
        pixel.paint(img, joint, blend(r[1], r[0], 0.15))
        nail = ((along + number.astype(int) * 23) % 27 == 2) & mask & ~seam & ~crest
        pixel.paint(img, nail & (chance(along, number.astype(int), 1) < 140), r[1])
        return img

    def hull_side(self, top: list[Point], low: list[Point], count: int, ramp: str = "bleached", seed: int = 0, line: bool = True,
                  wear: int = 26) -> np.ndarray:
        """A hull seen from the side, upright or turned over: boards run from end to end between two lines."""
        a, b = curve(top, self.w, self.h * 9), curve(low, self.w, -self.h * 9)
        a, b = np.round(a), np.round(b)
        mask = (self.yy >= a) & (self.yy < b)
        share = (self.yy + 0.5 - a) / np.maximum(b - a, 1)
        number = np.where(mask, np.floor(share * count), -50).astype(int)
        img = self._boarded(mask, number, count, self.xx, RAMP[ramp], seed, wear=wear)
        return self.layer(img) if line else img

    def hull_end(self, cx: float, top: int, low: int, reach: float, count: int, ramp: str = "bleached", seed: int = 0, full: float = 0.62) -> np.ndarray:
        """A hull turned over and seen from its bow: boards sweep down from the stem on both sides."""
        t = ((self.yy + 0.5 - top) / (low - top)).clip(0, 1)
        half = reach * t ** full
        side = self.xx + 0.5 - cx
        mask = (self.yy >= top) & (self.yy < low) & (np.abs(side) <= half)
        part = np.abs(side) / np.maximum(half, 0.5)
        img = pixel.new(self.w, self.h)
        r = RAMP[ramp]
        for left in (True, False):
            here = mask & ((side < 0) if left else (side > 0))
            number = np.where(here, np.floor(part * count), -50).astype(int)
            dim = r if left else [r[0], blend(r[1], r[0], 0.2), blend(r[2], r[1], 0.45), blend(r[3], r[2], 0.7), r[3]]
            pixel.over(img, self._boarded(here, number, count, self.yy, dim, seed + left, (-1, 0) if left else (1, 0)))
        return self.layer(img)

    def beam(self, points: list[Point], thick: float, ramp: str = "bleached", line: bool = True, lit: int = 1, dark: int = 1) -> np.ndarray:
        """A keel, a rail or a stem: one even strip along a smooth line."""
        many = []
        pts = [points[0]] + points + [points[-1]]
        for i in range(1, len(pts) - 2):
            p0, p1, p2, p3 = pts[i - 1:i + 3]
            for k in range(8):
                t = k / 8
                many.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
                                  for a, b, c, d in zip(p0, p1, p2, p3)))
        many.append(points[-1])
        return self.limb(many, [thick] * len(many), ramp, line, lit, dark)

    def patch(self, x: int, y: int, w: int, h: int, ramp: str, nails: str = "") -> np.ndarray:
        """A plate or board nailed over a hole."""
        img = pixel.new(self.w, self.h)
        r = RAMP[ramp]
        pixel.rect(img, x, y, w, h, r[2])
        pixel.rect(img, x, y, w, 1, r[3])
        pixel.rect(img, x, y, 1, h, r[3])
        pixel.rect(img, x, y + h - 1, w, 1, r[1])
        pixel.rect(img, x + w - 1, y, 1, h, r[1])
        for px, py in ((x + 1, y + 1), (x + w - 2, y + 1), (x + 1, y + h - 2), (x + w - 2, y + h - 2)):
            pixel.put(img, px, py, r[0] if not nails else RAMP[nails][3])
        return self.layer(img)

    def barnacles(self, img: np.ndarray, spots: list[tuple[int, int, int]], seed: int = 0) -> None:
        """Barnacles and a little dry weed on wood that was once under water. A spot is x, y, reach."""
        b, g = RAMP["bleached"], RAMP["olive"]
        solid = img[..., 3] == 255
        for i, (cx, cy, reach) in enumerate(spots):
            near = steady.hypot(self.xx - cx, (self.yy - cy) * 1.7)
            weed = solid & (near < reach + 1) & (chance(self.xx, self.yy // 3, seed + i + 40) < 34)
            pixel.paint(img, weed, blend(b[1], g[1], 0.6))
            shell = solid & (near < reach) & (chance(self.xx // 2, self.yy // 2, seed + i) < 70) & (self.xx % 2 + self.yy % 2 < 2)
            pixel.paint(img, shell, b[3])
            pixel.paint(img, shell & (self.xx % 2 == 0) & (self.yy % 2 == 0), b[4])
            pixel.paint(img, solid & pixel.shift(shell, 0, 1) & ~shell, b[1])

    # Openings ------------------------------------------------------------------------------------

    def porthole(self, cx: int, cy: int, r: float = 3.6, ring: str = "brass", lit: bool = True) -> np.ndarray:
        """A round window in a metal ring. With `lit` somebody has a lamp behind it at night."""
        img = pixel.new(self.w, self.h)
        m = RAMP[ring]
        outer, glass = pixel.disc(self.w, self.h, cx + 0.5, cy + 0.5, r), pixel.disc(self.w, self.h, cx + 0.5, cy + 0.5, r - 1.2)
        slope = self.xx - cx + self.yy - cy
        pixel.paint(img, outer, m[2])
        pixel.paint(img, outer & (slope < -1), m[3])
        pixel.paint(img, outer & (slope > 2), m[1])
        pixel.paint(img, glass, GLASS[1])
        pixel.paint(img, glass & (slope > 1), GLASS[0])
        pixel.paint(img, glass & (slope == -1), GLASS[2])
        pixel.paint(img, glass & (slope == -2), GLASS[2])
        if lit:
            a = RAMP["amber"]
            pixel.paint(self.glow, glass, a[3])
            pixel.paint(self.glow, glass & (slope > 1), a[2])
            pixel.paint(self.glow, glass & (slope < -1), a[4])
        return self.layer(img)

    def lamp(self, x: int, y: int, lit: bool = True) -> np.ndarray:
        """A small ship's lamp. By day it is only brass and glass."""
        rows = "..k..\n.kkk.\nmgGgm\nmGGgm\nmggdm\n.kkk."
        b = RAMP["brass"]
        img = pixel.new(self.w, self.h)
        pixel.grid(img, x, y, rows, {"k": b[1], "m": b[2], "g": GLASS[2], "G": "#d9f0ea", "d": GLASS[1]})
        if lit:
            a = RAMP["amber"]
            pixel.grid(self.glow, x, y, ".....\n.....\n.yYy.\n.YWY.\n.yYy.", {"y": a[2], "Y": a[3], "W": a[4]})
        return self.layer(img)

    def shining(self, x: int, y: int, w: int, h: int) -> None:
        """Lamplight in a door or a window, as rows from bright to dim."""
        a = RAMP["amber"]
        for k in range(h):
            shade = a[3] if k > h * 0.35 else a[2] if k > h * 0.12 else a[1]
            pixel.rect(self.glow, x, y + k, w, 1, shade)

    # Rope and cloth ------------------------------------------------------------------------------

    def rope(self, a: Point, b: Point, sag: float = 0.0, ramp: str = "canvas", thick: bool = False) -> np.ndarray:
        """A rope from one point to another, hanging by `sag` pixels in the middle."""
        img = pixel.new(self.w, self.h)
        r = RAMP[ramp]
        n = max(2, int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))))
        last = None
        for i in range(n + 1):
            t = i / n
            x, y = round(a[0] + (b[0] - a[0]) * t), round(a[1] + (b[1] - a[1]) * t + 4 * sag * t * (1 - t))
            if last is not None and abs(y - last) > 1:
                for k in range(min(y, last) + 1, max(y, last)):
                    pixel.put(img, x, k, r[2])
            pixel.put(img, x, y, r[3] if i % 3 else r[1])
            if thick:
                pixel.put(img, x, y + 1, r[1])
            last = y
        return img

    def drape(self, points: list[Point], ramp: str, folds: int = 5, seed: int = 0, line: bool = True) -> np.ndarray:
        """Cloth thrown over something: folds fall from the top edge and widen toward the hem."""
        r = RAMP[ramp]
        mask = pixel.poly(self.w, self.h, points)
        img = pixel.new(self.w, self.h)
        xs, ys = self.xx[mask], self.yy[mask]
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        wave = steady.sin((self.xx - x0) / max(x1 - x0, 1) * folds * 2 * math.pi + seed + steady.sin(self.yy * 0.16 + seed) * 0.7)
        deep = (self.yy - y0) / max(y1 - y0, 1)
        value = wave * (0.35 + 0.65 * deep) - deep * 0.35 - (self.xx - x0) / max(x1 - x0, 1) * 0.3 + 0.25
        pixel.paint(img, mask, r[2])
        pixel.paint(img, mask & (value > 0.28), r[3])
        pixel.paint(img, mask & (value < -0.45), r[1])
        pixel.paint(img, mask & ~pixel.shift(mask, 0, 1), r[-1])
        pixel.paint(img, mask & ~pixel.shift(mask, 0, -1), r[1])
        return self.layer(img) if line else img


# Leaves --------------------------------------------------------------------------------------------

def crown(w: int, h: int, rounds: list[tuple[float, float, float]], ramp: str, seed: int, sparse: int = 0) -> np.ndarray:
    """The head of a tree: rounds of leaves from the back to the front, each lit from the top left."""
    r = RAMP[ramp]
    yy, xx = np.mgrid[0:h, 0:w]
    img = pixel.new(w, h)
    leaf = chance(xx // 2, yy // 2, seed) / 255 - 0.5
    fine = chance(xx, yy, seed + 1)
    for i, (cx, cy, rad) in enumerate(rounds):
        far = steady.hypot(xx + 0.5 - cx, (yy + 0.5 - cy) * 1.08) + leaf * 2.6
        mask = far <= rad
        lit = -((xx + 0.5 - cx) * 0.55 + (yy + 0.5 - cy) * 0.95) / rad + leaf * 0.75
        rim = (far <= rad + 1.2) & ~mask & (img[..., 3] > 0)
        pixel.paint(img, rim & (lit < 0.25), r[0])
        pixel.paint(img, mask, r[2])
        pixel.paint(img, mask & (lit < -0.18), r[1])
        pixel.paint(img, mask & (lit < -0.75), r[0])
        pixel.paint(img, mask & (lit > 0.42), r[3])
        pixel.paint(img, mask & (lit > 0.86) & (fine < 120), r[4] if len(r) > 4 else r[3])
        pixel.paint(img, mask & (abs(lit) < 0.12) & (fine < 26), r[3])
    if sparse:
        gone = (chance(xx // 2, yy // 2, seed + 7) < sparse) & ~pixel.shift(img[..., 3] == 0, 0, 0)
        inner = gone & (img[..., 3] > 0)
        img[inner] = 0
    return img


# Gulls ---------------------------------------------------------------------------------------------

GULL_INK = {"w": "#fffaf0", "s": "#d5d8dc", "g": "#9aa5b8", "G": "#77839a", "k": "#333650", "y": "#f3a83a", "r": "#d2552f", "p": "#d99a8a"}
GULL_STAND = ["""
...www......
..wwkw......
yywwww......
...wwwsgg...
...wwwggggg.
...swwwggGkk
....sswwww..
.....p.p....
.....p.p....
""", """
...www......
..wwkw......
yywwww......
...wwwsgg...
...wwwggggg.
...swwwggGkk
....sswwww..
.....p.p....
.....p.p....
""", """
............
...www......
..wwkw......
yywwwwsgg...
...wwwggggg.
...swwwggGkk
....sswwww..
.....p.p....
.....p.p....
""", """
....www.....
....wkww....
....wwwwyy..
...wwwsgg...
...wwwggggg.
...swwwggGkk
....sswwww..
.....p.p....
.....p.p....
"""]
GULL_SIT = ["""
...www......
..wwkw......
yywwwwggg...
...wwwggggg.
...swwwggGkk
....sssswww.
""", """
...www......
..wwkw......
yywwwwggg...
...wwwggggg.
...swwwggGkk
....sssswww.
""", """
............
...wwwwgg...
...wwwggggg.
...wkwggggg.
...swwwggGkk
....sssswww.
""", """
...www......
..wwkw......
yywwwwggg...
...wwwggggg.
...swwwggGkk
....sssswww.
"""]
GULL_CALL = ["""
...www......
..wwkw......
yywwww......
...wwwsgg...
...wwwggggg.
...swwwggGkk
....sswwww..
.....p.p....
.....p.p....
""", """
.y..........
.rywww......
..ywkw......
...wwwsgg...
...wwwggggg.
...swwwggGkk
....sswwww..
.....p.p....
.....p.p....
""", """
yy..........
r.wwww......
yywwkw......
...wwwsgg...
...wwwggggg.
...swwwggGkk
....sswwww..
.....p.p....
.....p.p....
""", """
.y..........
.rywww......
..ywkw......
...wwwsgg...
...wwwggggg.
...swwwggGkk
....sswwww..
.....p.p....
.....p.p....
"""]
for _shade in GULL_INK.values():
    LINE.setdefault(pixel.rgb(_shade), "#333650")


def gull(rows: str, right: bool = False, w: int = T, h: int = T, dx: int = 2, line: bool = True) -> np.ndarray:
    """A gull on the bottom row of a tile. It faces left unless `right`."""
    img = pixel.new(w, h)
    lines = rows.strip("\n").split("\n")
    pixel.grid(img, dx, h - 1 - len(lines), rows, GULL_INK)
    if right:
        img = pixel.flip(img)
    return pixel.outline(img, LINE, "#333650") if line else img


def few_colors(page, most: int = 255) -> None:
    """Merges the two closest shades of a tile page, the rarer into the more common, until they fit
    into an indexed picture."""
    whole = np.vstack(page.rows)
    solid = whole[..., 3] > 0
    colors, index, count = np.unique(whole[solid][:, :3], axis=0, return_inverse=True, return_counts=True)
    index = index.reshape(-1)
    colors, count = colors.astype(int), count.astype(int)
    to = np.arange(len(colors))
    far = ((colors[:, None] - colors[None]) ** 2 * np.array([3, 5, 2])).sum(axis=2)
    np.fill_diagonal(far, 1 << 30)
    for _ in range(len(colors) - most):
        a, b = np.unravel_index(int(np.argmin(far)), far.shape)
        rare, common = (a, b) if (count[a], a) < (count[b], b) else (b, a)
        to[to == rare] = common
        count[common] += count[rare]
        far[rare, :] = far[:, rare] = 1 << 30
    whole[solid, :3] = colors[to[index]].astype(np.uint8)
    page.rows = [whole[y:y + T] for y in range(0, len(whole), T)]
