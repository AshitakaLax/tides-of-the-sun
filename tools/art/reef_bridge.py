"""The Causeway itself: the road of white slabs, its balustrades, the arches as one sees them from the south, and the
round middle pier with the hatch of the vault. Used by make_tiles_crownhaven.py.

On the map the road is six tiles wide. The parapets stand in the row above and the row below it, and the arches fill
the four rows under that.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from reef_coral import FOUR
from reef_ground import DEEP_SEA, LAGOON, STONE
from reef_wreck import BRASS, sign
from shipwright import Yard, chance, crown
from tiles import T

RAMP, mix = palette.RAMPS, palette.mix
LINE = palette.LINE_OF
SOFT, SEAM = mix(STONE[2], STONE[3], 0.5), mix(STONE[1], STONE[2], 0.35)
DIM = mix(STONE[2], STONE[1], 0.35)
SHADE = mix(STONE[1], STONE[0], 0.35)
SEA = mix(LAGOON[2], DEEP_SEA[2], 0.42)  # the lagoon from up here, as in reef_ground.far_below
GARDEN, FLOWER, CRYSTAL = RAMP["palace_garden"], RAMP["bougainvillea"], RAMP["crystal"]
WAVE = mix(LAGOON[1], STONE[2], 0.3)
WAVE_LIGHT = mix(LAGOON[2], STONE[2], 0.45)


# The road --------------------------------------------------------------------------------------------

def _slabs(img: np.ndarray, y0: int, courses: int, tall: int, seed: int, worn: tuple[float, float]) -> None:
    """Big old slabs in courses. A slab that crosses the border is the same in every piece of the road."""
    w = img.shape[1]
    for k in range(courses):
        y = y0 + k * tall
        start = -10 - k % 2 * 14
        x = start
        first = True
        while x < w:
            long = 24 + int(chance(k, x + 60, seed)) % 17
            end = w + start  # the slab that begins here goes on in the next piece of the road
            if x >= end:
                long = 40
            elif end - x - long < 20:
                long = end - x
            inside = not first and x + long < w
            luck = int(chance(x + 50, k, seed + 1))
            tone = STONE[2] if not inside else SOFT if luck < 80 else mix(STONE[2], STONE[1], 0.13) if luck < 130 else STONE[2]
            if inside and worn[0] <= k <= worn[1]:
                tone = mix(tone, STONE[3], 0.35)
            for px in range(max(x, 0), min(x + long, w)):
                pixel.rect(img, px, y, 1, tall, tone)
            for px in range(max(x, 0), min(x + long, w)):
                pixel.put(img, px, y, STONE[3])
                pixel.put(img, px, y + tall - 1, SEAM)
            if 0 <= x < w:
                pixel.rect(img, x, y, 1, tall - 1, STONE[3])
            if 0 <= x + long - 1 < w:
                pixel.rect(img, x + long - 1, y, 1, tall, SEAM)
                pixel.put(img, x + long - 1, y + tall - 1, STONE[1])
            if inside and luck > 215:  # an old crack
                px, py = x + 6 + luck % 9, y + 1
                for step in range(tall - 2):
                    pixel.put(img, px, py + step, SEAM if step % 4 else STONE[1])
                    pixel.put(img, px + 1, py + step, STONE[3])
                    px += (0, 1, 0, -1, 1, 1)[(step + luck) % 6]
            if inside and 170 < luck < 184:  # grass in a joint
                pixel.grid(img, x + 3, y - 2, ".g..\ngG.g\nGgGg", {"g": GARDEN[3], "G": GARDEN[2]})
            first = False
            x += long


def _frieze(img: np.ndarray, y: int, seed: int) -> None:
    """A running wave of small blue stones along the edge of the road. Many have gone."""
    rows = ("..aab...", ".a...b..", "a..a..b.", "...a...a", "aaa.aaaa")
    for x in range(img.shape[1]):
        for k, row in enumerate(rows):
            ch = row[x % 8]
            gone = chance(x // 5, 0, seed) < 46 and 8 < x < img.shape[1] - 8
            if ch != "." and not gone:
                pixel.put(img, x, y + k, WAVE if ch == "a" else WAVE_LIGHT)


def road(look: int) -> np.ndarray:
    """Eight tiles of the Causeway, from one parapet to the other: kerb, a frieze of waves, six courses of slabs."""
    w, h = 128, 128
    img = pixel.new(w, h)
    for y, tall in ((5, 11), (112, 14)):
        pixel.rect(img, 0, y, w, tall, STONE[2])
        pixel.rect(img, 0, y, w, 1, STONE[4])
        for x in range(0, w, 32):
            pixel.rect(img, x, y + 1, 1, tall - 1, SEAM)
            pixel.rect(img, x + 1, y + 1, 1, tall - 1, STONE[3])
    pixel.rect(img, 0, 4, w, 1, STONE[0])
    pixel.rect(img, 0, 15, w, 1, STONE[1])
    pixel.rect(img, 0, 126, w, 2, STONE[1])
    pixel.rect(img, 0, 16, w, 6, STONE[2])
    pixel.rect(img, 0, 106, w, 6, STONE[2])
    _frieze(img, 17, look)
    _frieze(img, 106, look + 5)
    pixel.rect(img, 0, 111, w, 1, SEAM)
    _slabs(img, 22, 6, 14, look * 7 + 1, (2, 3))
    if look == 1:  # a slab has sunk a little, and rain stays in it
        yy, xx = np.mgrid[0:h, 0:w]
        far = np.minimum(steady.hypot((xx - 64) / 15, (yy - 87) / 4.4), steady.hypot((xx - 78) / 11, (yy - 84) / 3.2))
        wet = far < 1
        pixel.paint(img, wet, mix(STONE[2], LAGOON[2], 0.30))
        pixel.paint(img, wet & ~pixel.shift(wet, 0, 1), STONE[1])
        pixel.paint(img, wet & (far < 0.72) & (yy % 3 == 0) & ((xx + yy * 5) % 13 < 6), STONE[4])
    if look == 2:  # scattered chips
        for x, y in ((30, 44), (34, 47), (84, 92), (88, 90), (91, 94), (52, 70)):
            pixel.grid(img, x, y, "ab\nbc", {"a": STONE[4], "b": STONE[2], "c": STONE[0]})
    return img


def plate(ramp: str) -> np.ndarray:
    """A brass plate let into the road, with a sign that thousands of feet have polished."""
    img = pixel.new(2 * T, T)
    pixel.rect(img, 3, 2, 26, 12, BRASS[0])
    pixel.rect(img, 4, 3, 24, 10, BRASS[2])
    pixel.rect(img, 4, 3, 24, 1, BRASS[3])
    pixel.rect(img, 4, 3, 1, 10, BRASS[3])
    pixel.rect(img, 4, 12, 24, 1, BRASS[1])
    pixel.rect(img, 27, 3, 1, 10, BRASS[1])
    for x, y in ((5, 4), (26, 4), (5, 11), (26, 11)):
        pixel.put(img, x, y, BRASS[4])
    if ramp == "anchor":
        rows = "y.y.y...\n.yyy....\n..y.....\n.yyy....\n..y..y..\ny.y.y...\n.yyy...."
        pixel.grid(img, 13, 4, rows.replace("..y..y..", "..y....."), {"y": BRASS[0]})
    else:
        pixel.grid(img, 12, 4, "..yyy..\n.y...y.\ny.yyy.y\ny..y..y\ny.yyy.y\n.y...y.\n..yyy..", {"y": BRASS[0]})
    for x in (8, 9, 21, 22, 24):
        pixel.rect(img, x, 7, 1, 2, BRASS[1])
    return img


# Balustrades -----------------------------------------------------------------------------------------

BALUSTER = """
.1221k
..32k.
..31k.
.3221k
32221k
32221k
32211k
.321k.
..31k.
.3221k
.1111k
"""
BALUSTER_INK = {"1": STONE[1], "2": STONE[2], "3": STONE[4], "k": STONE[0]}


def _rail(img: np.ndarray, x0: int, x1: int, y: int) -> None:
    """The top rail, seen a little from above, and its shadow."""
    n = x1 - x0
    pixel.rect(img, x0, y, n, 1, STONE[0])
    pixel.rect(img, x0, y + 1, n, 2, STONE[4])
    pixel.rect(img, x0, y + 3, n, 1, STONE[2])
    pixel.rect(img, x0, y + 4, n, 1, STONE[1])
    pixel.rect(img, x0, y + 5, n, 1, STONE[0])


def _post(img: np.ndarray, x: int, y: int, low: int, wide: int = 12) -> None:
    """A square post with a cap and a sunken panel."""
    pixel.rect(img, x, y, wide, low - y, STONE[2])
    pixel.rect(img, x, y, 2, low - y, STONE[3])
    pixel.rect(img, x + wide - 2, y, 2, low - y, STONE[1])
    pixel.rect(img, x + 4, y + 8, wide - 8, low - y - 13, STONE[1])
    pixel.rect(img, x + 5, y + 9, wide - 8, low - y - 13, STONE[3])
    pixel.rect(img, x + 5, y + 9, wide - 9, low - y - 14, STONE[2])
    pixel.rect(img, x - 1, y, wide + 2, 4, STONE[4])
    pixel.rect(img, x - 1, y + 3, wide + 2, 1, STONE[2])
    pixel.rect(img, x - 1, y + 4, wide + 2, 1, STONE[0])
    pixel.rect(img, x - 1, low - 4, wide + 2, 3, STONE[2])
    pixel.rect(img, x - 1, low - 4, wide + 2, 1, STONE[4])
    pixel.rect(img, x - 1, low - 1, wide + 2, 1, STONE[0])
    for yy in range(y, low):  # a dark line on both sides
        for xx in (x - 1 if y + 5 <= yy < low - 4 else x - 2, x + wide if y + 5 <= yy < low - 4 else x + wide + 1):
            pixel.put(img, xx, yy, STONE[0])
    pixel.rect(img, x - 1, y - 1, wide + 2, 1, STONE[0])


def balustrade(kind: str = "whole") -> np.ndarray:
    """Four tiles of balustrade with half a post at each end. `broken` has lost some balusters, `flowers` is overgrown
    by bougainvillea, `gap` was struck by the pillar."""
    w, h = 64, 32
    img = pixel.new(w, h)
    top, low = 9, 32
    span = (8, 56)
    missing = {"broken": (3, 4), "gap": (1, 2, 3, 4, 5, 6)}.get(kind, ())
    for i in range(8):
        x = 8 + i * 6
        if i in missing:
            if chance(i, 1, 4) < 150:
                pixel.grid(img, x, 25, "32221k\n.3221k\n.1111k", BALUSTER_INK)
            continue
        pixel.grid(img, x, 17, BALUSTER, BALUSTER_INK)
    pixel.rect(img, 0, 28, w, 1, STONE[4])
    pixel.rect(img, 0, 29, w, 2, STONE[2])
    pixel.rect(img, 0, 31, w, 1, STONE[0])
    if kind == "gap":
        _rail(img, 0, 13, 11)
        _rail(img, 52, w, 11)
        for x, y, n in ((13, 12, 3), (14, 13, 2), (49, 13, 3), (50, 12, 2)):
            pixel.rect(img, x, y, n, 3, STONE[2])
            pixel.rect(img, x, y + 3, n, 1, STONE[0])
    else:
        _rail(img, 0, w, 11)
    _post(img, -6, top, low)
    _post(img, w - 6, top, low)
    if kind == "short":
        return np.hstack([img[:, :T], img[:, 3 * T:]])
    if kind == "broken":
        for x, y in ((27, 28), (31, 29)):
            pixel.grid(img, x, y - 2, ".44.\n4223\n.11.", {"4": STONE[4], "3": STONE[1], "2": STONE[2], "1": STONE[0]})
    if kind == "flowers":
        img = _spill(img, ((14, 10, 7), (24, 12, 8), (33, 10, 6), (20, 19, 6), (28, 21, 5), (12, 17, 4)), 3)
    return img


def _spill(img: np.ndarray, rounds: tuple, seed: int) -> np.ndarray:
    """Bougainvillea that climbs over whatever is there."""
    h, w = img.shape[:2]
    bush = crown(w, h, list(rounds), "palace_garden", seed)
    bush = pixel.outline(bush, LINE, GARDEN[0])
    yy, xx = np.mgrid[0:h, 0:w]
    solid = bush[..., 3] > 0
    inner = solid & pixel.shift(solid, 1, 0) & pixel.shift(solid, -1, 0) & pixel.shift(solid, 0, 1)
    luck = chance(xx // 2, yy // 2, seed + 4)
    bloom = inner & (luck < 105)
    pixel.paint(bush, bloom, FLOWER[2])
    pixel.paint(bush, bloom & (xx % 2 == 0) & (yy % 2 == 0), FLOWER[3])
    pixel.paint(bush, bloom & (xx % 2 == 1) & (yy % 2 == 1), FLOWER[1])
    pixel.paint(bush, bloom & (luck < 16) & (xx % 2 == 0) & (yy % 2 == 0), FLOWER[4])
    out = img.copy()
    pixel.over(out, bush)
    return out


# The arches ------------------------------------------------------------------------------------------

def _stone_wall(img: np.ndarray, mask: np.ndarray, seed: int, tall: int = 6, wide: int = 14) -> None:
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    row = yy // tall
    x = xx + (row % 2) * (wide // 2)
    luck = chance(x // wide, row, seed)
    pixel.paint(img, mask, STONE[2])
    pixel.paint(img, mask & (luck < 60), SOFT)
    pixel.paint(img, mask & (luck > 205), mix(STONE[2], STONE[1], 0.25))
    pixel.paint(img, mask & (yy % tall == 0), mix(STONE[2], STONE[3], 0.7))
    pixel.paint(img, mask & ((yy % tall == tall - 1) | (x % wide == wide - 1)), SEAM)


def _foam(img: np.ndarray, y: int, x0: int, x1: int, frame: int) -> None:
    reach = (0, 1, 2, 1)[frame]
    for x in range(x0 - reach, x1 + reach):
        if 0 <= x < img.shape[1] and (x * 3 + frame * 2) % 7 < 5:
            pixel.put(img, x, y, LAGOON[4])
    for x in range(x0 + 2 - reach, x1 - 2 + reach):
        if 0 <= x < img.shape[1] and (x * 5 + frame) % 7 < 4:
            pixel.put(img, x, y + 2, LAGOON[3])


def arch(look: int, frame: int) -> np.ndarray:
    """One bay, four tiles wide, from the cornice under the parapet down to the water. Half a pier stands at each side.
    Light from the waves plays under the vault."""
    w, h = 64, 64
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    cx, spring, r, foot = 32, 34, 21, 55
    far = steady.hypot(xx + 0.5 - cx, yy + 0.5 - spring)
    opening = ((far < r) & (yy < spring)) | ((yy >= spring) & (np.abs(xx + 0.5 - cx) < r) & (yy < foot + 2))
    wall = ~opening & (yy < foot)
    _stone_wall(img, wall, look * 3 + 2)
    pixel.paint(img, wall & (yy > 44) & (chance(xx // 2, yy, 6) < (yy - 44) * 14), mix(STONE[1], GARDEN[1], 0.3))
    # Shade under the vault, and the water of the far side.
    dark, dim, wet = mix(LAGOON[0], STONE[0], 0.45), mix(LAGOON[0], DEEP_SEA[1], 0.5), mix(LAGOON[1], DEEP_SEA[1], 0.55)
    pixel.paint(img, opening, dark)
    pixel.paint(img, opening & (yy > 30) & ((yy > 34) | ((xx + yy) % 2 == 0)), dim)
    pixel.paint(img, opening & (yy > 42) & ((yy > 45) | ((xx + yy) % 2 == 0)), wet)
    for i in range(7):
        y = 37 + i * 3
        x = 14 + (i * 17 + frame * (1 if i % 2 else 3)) % 34
        n = 4 + i % 3 * 2
        for px in range(x, min(x + n, 52)):
            if opening[y, px]:
                pixel.put(img, px, y, mix(wet, LAGOON[2], 0.55) if i > 2 else mix(dim, LAGOON[1], 0.6))
    # Nets of light on the inside of the vault.
    inner = opening & (far > r - 6) & (yy < spring + 4)
    angle = steady.arctan2(yy + 0.5 - spring, xx + 0.5 - cx)
    net = inner & (np.abs(steady.sin(angle * 9 + frame * math.pi / 2) * 2.0 + (r - 3 - far)) < 0.7)
    pixel.paint(img, net, mix(LAGOON[2], STONE[0], 0.35))
    pixel.paint(img, net & (chance(xx // 2, yy // 2, frame) < 90), LAGOON[3])
    # The ring of wedge stones.
    ring = (far >= r) & (far < r + 6) & (yy < spring)
    turn = np.degrees(steady.arctan2(spring - yy - 0.5, xx + 0.5 - cx))
    pixel.paint(img, ring, STONE[3])
    pixel.paint(img, ring & (turn % 20 < 3), STONE[1])
    pixel.paint(img, ring & (far >= r + 5), STONE[1])
    pixel.paint(img, (far >= r) & (far < r + 1.1) & (yy < spring), STONE[0])
    pixel.paint(img, ring & (xx > cx + 8) & (far < r + 5) & (turn % 20 >= 3), STONE[2])
    key = (np.abs(xx + 0.5 - cx) < 4.2) & (yy >= 7) & (yy < 14)
    pixel.paint(img, key, STONE[3])
    pixel.paint(img, key & (np.abs(xx + 0.5 - cx) > 3), STONE[1])
    pixel.paint(img, key & (yy == 7), STONE[4])
    # Piers: a pilaster with a capital where the arch springs, and a pointed foot against the current.
    for x0, x1, lit in ((0, 11, False), (53, 64, True)):
        pixel.rect(img, x0, spring - 2, x1 - x0, 1, STONE[4])
        pixel.rect(img, x0, spring - 1, x1 - x0, 2, STONE[2])
        pixel.rect(img, x0, spring + 1, x1 - x0, 1, STONE[0])
        edge = x0 if lit else x1 - 2
        pixel.rect(img, edge, spring + 2, 2, foot - spring - 2, STONE[3] if lit else STONE[1])
        pixel.rect(img, edge - 1 if lit else x1 - 1, spring + 2, 1, foot - spring - 2, STONE[0])
    pixel.rect(img, 0, 49, 12, 7, STONE[2])
    pixel.rect(img, 52, 49, 12, 7, STONE[2])
    for x, n in ((0, 13), (51, 13)):
        pixel.rect(img, x, 48, n, 1, STONE[4])
        pixel.rect(img, x, 55, n, 1, STONE[0])
        pixel.rect(img, x, 53, n, 2, mix(STONE[1], GARDEN[1], 0.45))
    pixel.rect(img, 12, 49, 1, 7, STONE[0])
    pixel.rect(img, 51, 49, 1, 7, STONE[0])
    pixel.rect(img, 10, 49, 2, 4, STONE[1])
    # The cornice: a lit edge, teeth, and the shadow they throw.
    pixel.rect(img, 0, 0, w, 2, STONE[4])
    pixel.rect(img, 0, 2, w, 1, STONE[2])
    pixel.rect(img, 0, 3, w, 1, STONE[1])
    for x in range(0, w, 4):
        pixel.rect(img, x, 4, 2, 2, STONE[3])
        pixel.rect(img, x + 2, 4, 2, 2, STONE[0])
    pixel.rect(img, 0, 6, w, 1, STONE[1])
    # The water in front: the shadow of the bridge, a broken reflection of the piers, foam.
    for y in range(56, 64):
        for x in range(w):
            if (x + y * 2) % 4 < (3 if y < 60 else 2 if y < 62 else 1):
                pixel.put(img, x, y, mix(SEA, DEEP_SEA[1], 0.5))
    for i, y in enumerate((58, 60, 62)):
        for x0 in (0, 53):
            off = (0, 1, 0, -1)[(frame + i) % 4]
            for x in range(x0 + i + off, x0 + 11 - i + off):
                if 0 <= x < w and (x + i) % 3:
                    pixel.put(img, x, y, mix(SEA, STONE[3], 0.6 - i * 0.12))
    _foam(img, 56, -2, 13, frame)
    _foam(img, 56, 51, 66, frame)
    if look == 1:  # ferns in the cornice and a long beard of green
        for x, n in ((40, 13), (43, 20), (46, 9), (37, 7), (49, 5)):
            for k in range(n):
                sway = round(float(steady.sin(k * 0.35 + frame * math.pi / 2)) * k / 14)
                pixel.put(img, x + sway, 6 + k, GARDEN[1] if k % 3 == 2 else GARDEN[2])
                pixel.put(img, x + 1 + sway, 6 + k, GARDEN[3] if k % 4 == 1 else GARDEN[1])
        bush = _spill(pixel.new(w, h), ((44, 4, 5), (38, 5, 4), (49, 4, 3.4)), 8)
        pixel.over(img, bush)
    if look == 2:  # a relief of a shell over the arch, and an iron ring for boats that nobody ties up any more
        for x in (11, 53):
            pixel.paint(img, pixel.disc(w, h, x, 17, 4.6), STONE[1])
            pixel.paint(img, pixel.disc(w, h, x + 0.5, 17.5, 3.8), STONE[3])
            pixel.grid(img, x - 3, 15, ".b.b.b\nb.b.b.\n.b.b.b\n..bbb.", {"b": STONE[1]})
    return img


# The middle pier -------------------------------------------------------------------------------------

PIER_W, PIER_H = 256, 160
PCX, PCY, PRX, PRY = 128.0, 80.0, 126.0, 76.0


def _round() -> tuple[np.ndarray, ...]:
    yy, xx = np.mgrid[0:PIER_H, 0:PIER_W]
    x, y = (xx + 0.5 - PCX) / PRX, (yy + 0.5 - PCY) / PRY
    return yy, xx, x, y, steady.hypot(x, y), steady.arctan2(y, x)


def pier_floor() -> np.ndarray:
    """The round place in the middle of the Causeway. Rings of slabs run around it; an inlay of waves goes with them.
    West of the middle the brass shows anchors, east of it hourglasses: both cities have paid for exactly one half."""
    yy, xx, x, y, far, angle = _round()
    img = pixel.new(PIER_W, PIER_H)
    disc = far <= 1
    pixel.paint(img, disc, STONE[2])
    turn = (angle + math.pi) / (2 * math.pi)
    rings = ((0.0, 0.36, 12), (0.36, 0.47, 20), (0.47, 0.60, 26), (0.66, 0.79, 34), (0.79, 0.91, 40))
    for i, (a, b, count) in enumerate(rings):
        ring = (far >= a) & (far < b)
        part = np.floor(turn * count + i * 0.37).astype(int) % count
        luck = chance(part, part * 0 + i, 11)
        pixel.paint(img, ring & (luck < 70), SOFT)
        pixel.paint(img, ring & (luck > 200), mix(STONE[2], STONE[1], 0.13))
        inside = (turn * count + i * 0.37) % 1.0
        width = 1.15 / np.maximum(far * 2 * math.pi * 107 / count, 1)
        pixel.paint(img, ring & (inside < width), SEAM)
        pixel.paint(img, ring & (inside >= width) & (inside < width * 2), STONE[3])
        pixel.paint(img, ring & (far >= b - 0.012), SEAM)
        pixel.paint(img, ring & (far < a + 0.012), STONE[3])
    # The inlay between two brass lines.
    band = (far >= 0.60) & (far < 0.66)
    pixel.paint(img, band, mix(LAGOON[1], STONE[2], 0.22))
    crest = band & (np.abs((far - 0.63) * 34 - steady.sin(angle * 36) * 0.55) < 0.34)
    pixel.paint(img, crest, mix(LAGOON[3], STONE[4], 0.35))
    gone = band & (chance(np.floor(turn * 90).astype(int), 0 * part, 7) < 20)
    pixel.paint(img, gone, STONE[2])
    for at in (0.60, 0.655):
        pixel.paint(img, (far >= at) & (far < at + 0.011), BRASS[2])
        pixel.paint(img, (far >= at) & (far < at + 0.011) & (x + y < -0.2), BRASS[3])
    # Signs in brass around the ring.
    for k in range(12):
        a = math.radians(k * 30 + 15)
        cx, cy = PCX + float(steady.cos(a)) * PRX * 0.725, PCY + float(steady.sin(a)) * PRY * 0.725
        if cx < PCX:
            rows = "y.y.y\n.yyy.\n..y..\n.yyy.\n..y..\ny.y.y\n.yyy."
        else:
            rows = "yyyyy\ny...y\n.yyy.\n..y..\n.yyy.\ny...y\nyyyyy"
        pixel.grid(img, round(cx) - 2, round(cy) - 3, rows, {"y": BRASS[2]})
        pixel.grid(img, round(cx) - 2, round(cy) - 4, rows, {"y": mix(BRASS[1], STONE[1], 0.2)})
        pixel.grid(img, round(cx) - 2, round(cy) - 3, rows, {"y": BRASS[2]})
    # The kerb on which the balustrade stands. Where the road comes in there is none.
    kerb = disc & (far >= 0.91) & (np.abs(yy + 0.5 - PCY) > 48)
    pixel.paint(img, kerb, STONE[2])
    pixel.paint(img, kerb & (far < 0.925), STONE[3])
    pixel.paint(img, disc & (far >= 0.91) & ~kerb, STONE[2])
    pixel.paint(img, disc & (far > 0.988) & (np.abs(yy + 0.5 - PCY) > 48), STONE[0])
    return img


def _rim(x: int, low: bool) -> int:
    part = (x + 0.5 - PCX) / PRX
    reach = float(np.sqrt(max(0.0, 1 - part * part))) * PRY
    return round(PCY + reach if low else PCY - reach)


def _pier_rail(low: bool) -> np.ndarray:
    """The whole balustrade on one side of the middle pier. The picture begins two tiles above the floor of the pier."""
    up = 2 * T
    whole = pixel.new(PIER_W, PIER_H + up)
    x0 = next(x for x in range(PIER_W) if abs(_rim(x, low) - PCY) >= 48)
    x1 = PIER_W - x0
    posts = [x0 + 2 + round(k * (x1 - x0 - 16) / 8) for k in range(9)]

    def foot(x: int) -> int:
        return up + _rim(min(max(x, x0), x1 - 1), low) - (1 if low else -2)

    for x in range(x0, x1 - 5, 6):
        pixel.grid(whole, x, foot(x + 3) - 15, BALUSTER, BALUSTER_INK)
    for x in range(x0, x1):
        y = foot(x)
        for dy, shade in enumerate((STONE[4], STONE[2], STONE[2], STONE[0])):
            pixel.put(whole, x, y - 4 + dy, shade)
        for dy, shade in enumerate((STONE[0], STONE[4], STONE[4], STONE[2], STONE[1], STONE[0])):
            pixel.put(whole, x, y - 21 + dy, shade)
    for x in posts:
        y = foot(x + 6)
        _post(whole, x, y - 23, y)
    return whole


def pier_balustrade(part: str) -> np.ndarray:
    """The balustrade around the middle pier in the pieces a map needs: the middle of the north side stands a row
    farther back than its ends, and the south side is one long piece in front of everybody."""
    if part == "front":
        img = _pier_rail(True)[PIER_H - 2 * T:PIER_H + 2 * T]
        return _spill(img, ((82, 34, 7), (92, 37, 8), (103, 39, 6), (88, 45, 6), (99, 48, 5)), 5)
    img = _pier_rail(False)
    if part == "north":
        return img[0:3 * T, 4 * T:12 * T]
    return img[T:4 * T, 0:4 * T] if part == "west" else img[T:4 * T, 12 * T:]


def pier_face(frame: int) -> np.ndarray:
    """The round foot of the middle pier: a drum of white stone as wide as a palace, that goes down into the sea and
    farther. Old-world signs run around it, and one window looks out just over the water."""
    w, h = PIER_W, 5 * T
    img = pixel.new(w, h)
    top0 = PIER_H - 2 * T  # the first row of this picture on the picture of the floor
    yy, xx = np.mgrid[0:h, 0:w]
    rim = np.array([_rim(x, True) for x in range(w)]) - top0
    water = h - 9
    base = np.minimum(rim + 40, water - ((np.arange(w) - 128) / 126.0) ** 2 * 26).astype(int)
    down = yy - rim[None, :]
    body = (down >= 0) & (yy < base[None, :]) & (np.abs(xx + 0.5 - PCX) < 72)
    part = np.clip((xx + 0.5 - PCX) / PRX, -0.999, 0.999)
    turn = steady.arcsin(part)  # how far around the drum, seen from the front
    light = -part * 1.5 + 0.1
    row = down // 8
    col = np.floor((turn + 1.6) * 7 + (row % 2) * 0.5).astype(int)
    inside = ((turn + 1.6) * 7 + (row % 2) * 0.5) % 1.0
    pixel.paint(img, body, STONE[2])
    luck = chance(col, row, 3)
    pixel.paint(img, body & (luck < 70), SOFT)
    pixel.paint(img, body & (luck > 200), mix(STONE[2], STONE[1], 0.2))
    pixel.paint(img, body & (light > 0.45), STONE[3])
    pixel.paint(img, body & (light < -0.18), DIM)
    pixel.paint(img, body & (light < -0.42), STONE[1])
    pixel.paint(img, body & (light < -0.62), SHADE)
    pixel.paint(img, body & ((down % 8 == 7) | (inside < 0.05)), SEAM)
    pixel.paint(img, body & ((down % 8 == 7) | (inside < 0.05)) & (light < -0.18), SHADE)
    # Cornice, and a brass band with signs.
    for a, b, shade in ((0, 2, STONE[4]), (2, 3, STONE[2]), (3, 4, STONE[1]), (4, 6, STONE[3]), (6, 7, STONE[0])):
        pixel.paint(img, body & (down >= a) & (down < b), shade)
    teeth = body & (down >= 4) & (down < 6) & ((np.floor(turn * 60).astype(int)) % 2 == 0)
    pixel.paint(img, teeth, STONE[0])
    band = body & (down >= 11) & (down < 20)
    pixel.paint(img, band, BRASS[2])
    pixel.paint(img, band & (light > 0.3), BRASS[3])
    pixel.paint(img, band & (light < -0.3), BRASS[1])
    pixel.paint(img, body & ((down == 10) | (down == 20)), BRASS[0])
    pixel.paint(img, body & (down == 11), mix(BRASS[3], BRASS[4], 0.5))
    glyphs = ("yyy\ny.y\ny.y\ny..\nyyy", "..y\n.y.\nyyy\n.y.\ny..", "y.y\n.y.\ny.y\n.y.\ny.y", ".y.\ny.y\n.y.\n.y.\nyyy", "yy.\n..y\n.y.\ny..\n.yy")
    for k in range(-9, 10):
        a = k * 0.155
        gx = round(PCX + PRX * float(steady.sin(a)))
        if 62 < gx < w - 62:
            pixel.grid(img, gx - 1, int(rim[gx]) + 13, glyphs[k % 5], {"y": BRASS[0]})
    # Weed and wet stone near the water.
    pixel.paint(img, body & (yy > base[None, :] - 7) & (chance(xx, yy // 2, 4) < 150), mix(STONE[1], GARDEN[1], 0.45))
    pixel.paint(img, body & (yy == base[None, :] - 1), STONE[0])
    pixel.paint(img, body & (np.abs(xx + 0.5 - PCX) > 71), STONE[0])
    # A round window.
    for cx in (128,):
        cy = int(rim[cx]) + 29
        pixel.paint(img, pixel.disc(w, h, cx, cy, 6.4), BRASS[0])
        pixel.paint(img, pixel.disc(w, h, cx, cy, 5.6), BRASS[2])
        pixel.paint(img, pixel.disc(w, h, cx - 0.6, cy - 0.6, 5.0), BRASS[3])
        pixel.paint(img, pixel.disc(w, h, cx, cy, 4.0), CRYSTAL[0])
        pixel.rect(img, cx - 2, cy - 3, 2, 1, CRYSTAL[1])
    # Water: shadow, foam along the curve.
    for x in range(56, w - 56):
        b = int(base[x])
        for y in range(b, h if 64 <= x < w - 64 else min(b + 7, h)):
            if (x + y * 2) % 4 < (3 if y < b + 4 else 2 if y < h - 2 else 1) and not img[y, x, 3]:
                pixel.put(img, x, y, mix(SEA, DEEP_SEA[1], 0.5))
        if (x * 3 + frame * 2) % 7 < 5 and b < h:
            pixel.put(img, x, b, LAGOON[4])
        if (x * 5 + frame) % 7 < 4 and b + 2 < h and abs(x - 128) < 66 + (0, 2, 4, 2)[frame]:
            pixel.put(img, x, b + 2, LAGOON[3])
    return img


# The hatch -------------------------------------------------------------------------------------------

HATCH_GLYPHS = ("yyy\ny.y\ny.y\ny..\nyyy", "..y\n.y.\nyyy\n.y.\ny..", "y.y\n.y.\ny.y\n.y.\ny.y", ".y.\ny.y\n.y.\n.y.\nyyy", "yy.\n..y\n.y.\ny..\n.yy",
                "yyy\n..y\nyyy\ny..\nyyy", ".y.\nyyy\n.y.\nyyy\n.y.", "y..\nyy.\nyyy\n.yy\n..y")


def hatch(state: str, glow: bool = False, frame: int = 0) -> np.ndarray:
    """The way down: a round lid of eight brass leaves in a ring of stone. The signs in the ring are older than both
    cities. Nobody has been able to read them. `half` and `open` show the leaves drawn back from a stair."""
    w, h = 96, 64
    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy = 48.0, 31.0
    x, y = (xx + 0.5 - cx) / 46.5, (yy + 0.5 - cy) / 29.5
    far, angle = steady.hypot(x, y), steady.arctan2(y, x)
    lip = steady.hypot(x, (yy + 0.5 - cy - 2.5) / 29.5)
    img = pixel.new(w, h)
    glyph_spots = []
    for k in range(16):
        a = math.radians(k * 22.5 + 11.25)
        glyph_spots.append((round(cx + float(steady.cos(a)) * 46.5 * 0.84) - 1, round(cy + float(steady.sin(a)) * 29.5 * 0.84) - 2, HATCH_GLYPHS[k * 5 % 8]))
    if glow:
        for i, (gx, gy, rows) in enumerate(glyph_spots):
            on = (i + frame * 4) % 16 < 12
            pixel.grid(img, gx, gy, rows, {"y": CRYSTAL[2] if on else CRYSTAL[1]})
        ring = (np.abs(far - 0.705) < 0.016) | (np.abs(far - 0.975) < 0.012)
        pixel.paint(img, ring & ((np.floor((angle + math.pi) * 12).astype(int) + frame) % 4 < 3), CRYSTAL[2])
        return img
    pixel.paint(img, lip <= 1.0, STONE[1])
    pixel.paint(img, (lip <= 1.0) & (lip > 0.985), STONE[0])
    pixel.paint(img, (far <= 1.0) & (lip <= 1.0), STONE[3])
    pixel.paint(img, (far <= 0.985) & (far > 0.955), STONE[4])
    pixel.paint(img, (far <= 1.0) & (far > 0.985) & (y < 0), STONE[0])
    pixel.paint(img, (far <= 0.955), STONE[2])
    blocks = np.floor((angle + math.pi) / (2 * math.pi) * 16).astype(int)
    pixel.paint(img, (far <= 0.955) & (far > 0.72) & (blocks % 2 == 0), SOFT)
    seam = (((angle + math.pi) / (2 * math.pi) * 16) % 1.0 < 0.035) & (far <= 0.955) & (far > 0.72)
    pixel.paint(img, seam, STONE[1])
    for gx, gy, rows in glyph_spots:
        pixel.grid(img, gx, gy + 1, rows, {"y": STONE[4]})
        pixel.grid(img, gx, gy, rows, {"y": mix(LAGOON[0], STONE[0], 0.4)})
    # The brass rim and the leaves.
    pixel.paint(img, far <= 0.74, BRASS[0])
    pixel.paint(img, far <= 0.725, BRASS[2])
    pixel.paint(img, (far <= 0.725) & (x + y < -0.35), BRASS[3])
    pixel.paint(img, (far <= 0.725) & (x + y > 0.5), BRASS[1])
    pixel.paint(img, far <= 0.66, BRASS[0])
    leaves = far <= 0.645
    swirl = (angle + math.pi + far * 1.5) / (2 * math.pi) * 8
    leaf, across = np.floor(swirl).astype(int) % 8, swirl % 1.0
    tones = (BRASS[3], BRASS[3], BRASS[2], BRASS[2], BRASS[1], BRASS[1], BRASS[2], BRASS[2])
    for k in range(8):
        this = leaves & (leaf == k)
        pixel.paint(img, this, tones[(k + 5) % 8])
        pixel.paint(img, this & (across > 0.80), mix(tones[(k + 5) % 8], BRASS[0], 0.35))
    edge = leaves & (across < 0.5 / np.maximum(far * 10, 0.9))
    pixel.paint(img, edge, BRASS[0])
    pixel.paint(img, leaves & pixel.shift(edge, 1, 1) & ~edge & (far > 0.12), BRASS[4])
    rivet = leaves & (np.abs(far - 0.55) < 0.024) & (np.abs(across - 0.5) < 0.09)
    pixel.paint(img, rivet, BRASS[4])
    if state == "shut":
        hub = far <= 0.15
        pixel.paint(img, far <= 0.18, BRASS[0])
        pixel.paint(img, hub, CRYSTAL[1])
        pixel.paint(img, hub & (x + y > 0.04), CRYSTAL[0])
        pixel.paint(img, hub & (x + y < -0.1), CRYSTAL[2])
        return img
    hole = far <= (0.40 if state == "half" else 0.60)
    pixel.paint(img, far <= (0.43 if state == "half" else 0.625), BRASS[0])
    deep = (RAMP["vault_iron"][0], RAMP["vault_iron"][1], RAMP["vault_iron"][2])
    pixel.paint(img, hole, deep[0])
    # A stair that winds down along the wall, each step a little darker, and far below a cold light.
    if state == "open":
        inner = far > 0.24
        step = np.floor((angle + math.pi) / (2 * math.pi) * 14).astype(int)
        down = (step + 5) % 14  # begins at the south side, where people come from
        for k in range(14):
            tone = (STONE[2], STONE[2], DIM, DIM, STONE[1], STONE[1], SHADE, SHADE, STONE[0], STONE[0], deep[2], deep[2], deep[1], deep[0])[k]
            this = hole & inner & (down == k)
            pixel.paint(img, this, tone)
            pixel.paint(img, this & (((angle + math.pi) / (2 * math.pi) * 14) % 1.0 < 0.12), (STONE[4], STONE[4], STONE[3], STONE[3], STONE[2], STONE[2], STONE[1], STONE[1], SHADE, SHADE, STONE[0], STONE[0], deep[2], deep[1])[k])
        core = far <= 0.24
        pixel.paint(img, core, deep[0])
        pixel.paint(img, far <= 0.17, mix(deep[0], CRYSTAL[0], 0.7))
        pixel.paint(img, far <= 0.09, CRYSTAL[1])
    else:
        pixel.paint(img, far <= 0.2, deep[1])
        pixel.paint(img, far <= 0.08, CRYSTAL[0])
    return img


def hatch_light(frame: int) -> np.ndarray:
    return hatch("shut", True, frame)


def add_to(page) -> None:
    for i, letter in enumerate(("", "_b", "_c")):
        page.thing("road" + letter, road(i))
    page.thing("road_plate", plate("anchor"))
    page.thing("road_plate_b", plate("hourglass"))
    page.thing("balustrade", balustrade())
    page.thing("balustrade_b", balustrade("broken"))
    page.thing("balustrade_c", balustrade("flowers"))
    page.thing("balustrade_gap", balustrade("gap"))
    for i, letter in enumerate(("", "_b", "_c")):
        page.thing("arch" + letter, [[arch(i, f) for f in FOUR]])
    page.thing("pier_floor", pier_floor())
    for name, part in (("pier_balustrade", "north"), ("pier_balustrade_west", "west"), ("pier_balustrade_east", "east"), ("pier_balustrade_front", "front")):
        page.thing(name, pier_balustrade(part))
    page.thing("pier_face", pier_face(0))
    page.thing("balustrade_short", balustrade("short"))
    page.thing("road_west_end", road(0)[:, 7 * T:])
    page.thing("road_east_end", road(0)[:, :T])
    page.thing("vault_hatch", [[hatch("shut")], [hatch("half")], [hatch("open")]], ["shut", "half", "open"])
    page.light("vault_hatch_signs", [[hatch_light(f) for f in range(2)]])
