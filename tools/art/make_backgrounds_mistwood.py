"""Draws the battle backgrounds of Mistwood Isle in the open, 640x240: the Fern Trail, the Cloud Stair and
the Old Waterworks under High Ceiba.

The ground starts at y = 120 and is calm from y = 140 to 225, and the middle 320 pixels hold the one thing
that names the place. Mist lies between the layers, so everything behind the first trees is pale.
"""

from __future__ import annotations

import sys

import numpy as np

import pixel
import steady
from make_backgrounds import GROUND_Y, XX, YY, noise
from make_backgrounds_cay import dashes, depth, patches, pebbles
from make_picture_ship_deck import fit
from mistwood_scenery import (BARK, CYAN, FERN, JUNGLE, MIST, MOSSY, PAPER, RAMP, STONE, WET, WOVEN, arch, arch_stones, bank, cable, carved_post,
                              courses, fall, fern_bush, foliage, hang, inlay, lamp, mix, mossy, orchid, paving, rope, shaft, sign, slab,
                              solid, trunk, veil, vine, wash, water_wheel)
from undertow_well import smooth
from scenery import H, W, bands, cumulus, facets, ridge, under

AIR = ["#9fc0b8", "#b3cfc6", "#c8dfd6", "#dcebe2", "#ecf4ea"]
NIGHT = [mix(c, "#0c2230", 0.35) for c in JUNGLE]
DARK_FERN = [mix(a, b, 0.45) for a, b in zip(FERN, JUNGLE)]
FLOOR = ["#4d6340", "#74804f", "#8c9660", "#a3ab72", "#bcc28a"]  # trodden earth and moss in the shade of leaves


# The Fern Trail ------------------------------------------------------------------------------------

def rope_bridge(img: np.ndarray, a: tuple[int, int], b: tuple[int, int], sag: float, part: float) -> None:
    """A bridge of planks on two ropes, seen from the side and a little from above."""
    wood, line = veil(WOVEN, part), veil(BARK, part)
    deck, near, far = hang(a, b, sag, 60), hang((a[0], a[1] - 13), (b[0], b[1] - 13), sag * 0.8, 60), hang((a[0] + 3, a[1] - 17), (b[0] - 3, b[1] - 17), sag * 0.8, 60)
    rope(img, far, (line[2],))
    for i in range(2, 60, 3):
        for (x0, y0), (x1, y1) in ((far[i], deck[i]),):
            pixel.rect(img, round(x0), round(y0), 1, round(y1) - round(y0) - 3, line[2])
    x = a[0]
    while x < b[0] - 1:
        t = (x - a[0]) / (b[0] - a[0])
        y = round(a[1] + (b[1] - a[1]) * t + sag * 4 * t * (1 - t))
        n = (x * 7) % 5
        if n != 4 or x % 3:
            pixel.rect(img, x, y - 3, 3, 4, wood[2] if n < 3 else wood[1])
            pixel.rect(img, x, y - 3, 3, 1, wood[3])
            pixel.rect(img, x, y + 1, 3, 1, line[0])
        pixel.rect(img, x + 3, y - 3, 1, 5, line[1])
        x += 4
    for i in range(0, 61, 3):
        pixel.rect(img, round(near[i][0]), round(near[i][1]), 1, round(deck[i][1]) - round(near[i][1]) + 1, line[1])
    rope(img, near, (line[3], line[0]))
    for (x, y), way in ((a, -1), (b, 1)):
        for dx, dy in ((0, 0), (way * 4, -4)):
            pixel.rect(img, x + dx - 2, y + dy - 19, 5, 21, line[0])
            pixel.rect(img, x + dx - 1, y + dy - 18, 3, 20, line[2])
            pixel.rect(img, x + dx - 1, y + dy - 18, 1, 20, line[3])
            pixel.rect(img, x + dx - 1, y + dy - 14, 3, 2, wood[3])


def ledge(img: np.ndarray, line: np.ndarray, end: int, way: int, rng: np.random.Generator, part: float) -> None:
    """A wall of wet rock with a green lip, whose foot goes down into the mist. It ends at the column `end`."""
    rock, leaf = veil(WET, part), veil(JUNGLE, part)
    step = np.floor((YY + 3 * steady.sin(YY / 3.0)) / 7.0)
    brink = end - way * ((YY - 86) * 0.42 + 2.2 * steady.sin(step * 2.3) + 1.0 * steady.sin(YY * 1.3))
    land = under(line, GROUND_Y + 12) & ((XX < brink) if way > 0 else (XX > brink))
    below = YY - line[None, :]
    crack = noise(rng, XX / 8.0 + YY / 40.0, YY / 26.0)
    pixel.paint(img, land, rock[2])
    pixel.paint(img, land & (crack > 0.18), rock[3])
    pixel.paint(img, land & (crack < -0.2), rock[1])
    pixel.paint(img, land & (np.abs(crack + 0.2) < 0.05), rock[0])
    pixel.paint(img, land & ((YY * 2 + XX // 9 * 5) % 23 < 2) & (crack > -0.1), rock[1])
    pixel.paint(img, land & ~pixel.shift(land, 1, 0) if way < 0 else land & ~pixel.shift(land, -2, 0), rock[3] if way < 0 else rock[1])
    streak = land & (noise(rng, XX / 5.0 + 40, YY / 50.0) - below / 60.0 > 0.1)
    pixel.paint(img, streak, leaf[2])
    pixel.paint(img, streak & ((XX * 3 + YY) % 5 < 2), leaf[3])
    for k in range(3):  # the mist takes the foot of the wall in steps
        wash(img, land & (below > 20 + k * 8 + 2.4 * steady.sin(XX / 9.0 + k)), MIST[3], 0.34)
    foliage(img, land & (below < 6), rng, leaf, int(land.any(axis=0).sum() * 0.5), (3, 5.5))


def forest_floor(img: np.ndarray, rng: np.random.Generator, ground: np.ndarray, half: float = 225) -> tuple[np.ndarray, np.ndarray]:
    """Packed earth with moss in the middle, ferns' green at both sides. Returns the path and the lawn."""
    near, u, v = depth()
    path = FLOOR
    side = 1.25 - np.abs((XX - 320) / (half + 110 * near)) ** 3
    light = 0.62 * noise(rng, u * 0.9 + 3, v * 2.0 + 8) + 0.3 * noise(rng, u * 2.6 + 50, v * 5.5)
    patches(img, ground, side + 0.55 * light - 0.25 * (YY < 130), path, [0.35, 0.72, 1.1, 1.52])
    dashes(img, ground & (side > 0.75), rng, [path[2], path[3], path[4]], 150)
    lawn = ground & (side + 0.42 * noise(rng, u * 3 + 4, v * 4 + 9) < 0.34)
    patches(img, lawn, light, [JUNGLE[1], JUNGLE[2], mix(JUNGLE[2], JUNGLE[3], 0.5), JUNGLE[3]], [-0.45, 0.0, 0.5])
    moss = ground & ~lawn & (noise(rng, u * 1.7 + 30, v * 3.4 + 3) - 0.5 * side > -0.1) & (side < 1.2)
    patches(img, moss, light, [mix(path[1], MOSSY[1], 0.6), mix(path[2], MOSSY[2], 0.45)], [0.0])
    old_slabs(img, ground & (side > 1.0), rng, path)
    return ground & (side > 0.75), lawn


def old_slabs(img: np.ndarray, area: np.ndarray, rng: np.random.Generator, tones: list[str]) -> None:
    """Broad stones of an old path, sunk into the earth: a little paler than it, with moss in the joints."""
    top, stone = GROUND_Y + 4, [mix(tones[1], WET[1], 0.4), mix(tones[3], WET[3], 0.55), mix(tones[4], WET[3], 0.4), mix(tones[4], WET[4], 0.45)]
    for y, h, count in ((126, 5, 5), (133, 7, 3), (177, 13, 2), (197, 16, 3), (221, 19, 2)):
        reach = 1 + (y - top) / 60.0
        for i in range(count):
            x = int(322 + (i - (count - 1) / 2 + rng.uniform(-0.3, 0.3)) * 58 * reach * (1.0 if y < 150 else 1.35))
            w = int(rng.uniform(13, 19) * reach)
            if abs(x - 320) > 150:
                continue
            edge = ((XX - x + 0.35 * (YY - y)) / w) ** 4 + ((YY + 0.5 - y) / (h / 2)) ** 4 + 0.22 * noise(rng, XX / 6.0, YY / 4.0)
            mask = (edge < 1) & area
            pixel.paint(img, pixel.shift(mask, 0, 1) & area, stone[0])
            pixel.paint(img, mask, stone[1])
            pixel.paint(img, mask & (noise(rng, XX / 13.0, YY / 4.0) > 0.12), stone[2])
            pixel.paint(img, mask & ~pixel.shift(mask, 0, 1), stone[3])
            pixel.paint(img, mask & (noise(rng, XX / 9.0 + 4, YY / 3.0) > 0.45), tones[2])


def fern_field(img: np.ndarray, spots: np.ndarray, rng: np.random.Generator, count: int, small: float, large: float) -> None:
    """Little ferns all over an area, larger toward the viewer."""
    rows, cols = np.nonzero(spots)
    for i in sorted(rng.integers(0, len(rows), count), key=lambda k: rows[k]):
        x, y = int(cols[i]), int(rows[i])
        size = small + (large - small) * np.clip((y - GROUND_Y) / (H - GROUND_Y), 0, 1) * rng.uniform(0.7, 1.1)
        fern_bush(img, x, y, size, FERN if rng.random() < 0.6 else DARK_FERN, rng, 5, size > 11)


def mistwood_trail() -> np.ndarray:
    """Deep jungle that opens on a ravine full of mist, with a rope bridge across it."""
    rng = np.random.default_rng(301)
    img = pixel.new(W, H)
    bands(img, AIR, [0, 26, 50, 74, 96], 0, H)
    # Two rows of giants that are hardly more than a color, then the walls of the ravine.
    for part, xs, crown, thick in ((0.80, (188, 246, 290, 338, 372, 420, 470), 46, 7), (0.62, (206, 268, 398, 446), 34, 11)):
        leaf, wood = veil(JUNGLE, part), veil(BARK, part)
        for x in xs:
            trunk(img, x, 0, 110, thick + (x * 3) % 4, wood, None, rng, 0.5)
        canopy = YY < crown + 9 * steady.sin(XX / 23.0 + part * 9) + 7 * steady.sin(XX / 9.0) + 0.0011 * (XX - 330.0) ** 2
        foliage(img, canopy & (XX > 150) & (XX < 500), rng, leaf, 150, (6, 11))
        bank(img, 330 + part * 50, 112 - part * 12, 330, 8, (AIR[3], AIR[4]), int(part * 100))
    left = ridge([(0, 70), (170, 78), (214, 84), (234, 87), (639, 87)], 0.9, rng)
    right = ridge([(0, 81), (416, 81), (450, 77), (500, 70), (639, 66)], 0.9, rng)
    ledge(img, left, 243, 1, rng, 0.3)
    ledge(img, right, 407, -1, rng, 0.3)
    rope_bridge(img, (232, 87), (417, 81), 15, 0.16)
    for x, y, wide, thick, seed in ((300, 113, 170, 9, 6), (352, 116, 190, 8, 2), (322, 124, 230, 13, 3), (252, 121, 120, 6, 8), (404, 122, 130, 7, 5), (330, 128, 330, 8, 1)):
        bank(img, x, y, wide, thick, (MIST[2], MIST[3]), seed)
    # Shafts of pale light through the gap in the leaves.
    for x, wide in ((236, 13), (268, 7), (316, 18)):
        wash(img, shaft(x, wide, 0.55, 0.05, 0, 112), "#fbf8dc", 0.32)
    # The near jungle on both sides and overhead.
    gap = noise(rng, XX / 17.0, YY / 13.0) * 11
    sides = (XX < 196 - 0.0022 * (YY - 44.0) ** 2 + gap) | (XX > 462 + 0.0022 * (YY - 44.0) ** 2 + gap)
    roof = YY < 12 + 30 * (np.abs(XX - 324) / 165.0) ** 2.2 + gap * 0.6
    dark = (sides | roof) & (YY < 132)
    pixel.paint(img, dark, NIGHT[0])
    pixel.paint(img, dark & (noise(rng, XX / 9.0, YY / 7.0) > 0.1), mix(NIGHT[0], NIGHT[1], 0.6))
    foliage(img, dark, rng, NIGHT[:4], 260, (6, 10))
    moss = [mix(c, JUNGLE[1], 0.25) for c in MOSSY]
    dim = [mix(c, NIGHT[1], 0.45) for c in BARK]
    for x, thick, lean in ((92, 12, 6), (150, 10, -4), (500, 10, 5), (566, 14, -6)):
        trunk(img, x, 0, 128, thick, dim, None, rng, 0.7, lean)
    foliage(img, dark & (YY < 44), rng, JUNGLE[:4], 150, (6, 10))
    cable(img, (30, 18), (176, 6), 30, 0, 24, FERN)
    cable(img, (470, 4), (610, 24), 26, 0, 26, FERN)
    for x, thick, lean in ((30, 34, 6), (180, 21, 4), (470, 23, -6), (614, 36, -8)):
        trunk(img, x, 0, 131, thick, BARK, moss, rng, 1.0, lean)
    cable(img, (184, 14), (468, 6), 27, 0, 30, FERN)
    cable(img, (190, 40), (150, 118), -8, 0, 24)
    cable(img, (466, 30), (520, 112), -10, 0, 22)
    cable(img, (-6, 60), (32, 40), 14, 0, 22)
    foliage(img, dark & (YY < 20 + 13 * steady.sin(XX / 27.0 + 1)) & (np.abs(XX - 320) > 60), rng, JUNGLE, 170, (6, 10))
    foliage(img, roof & (YY < 14), rng, JUNGLE, 90, (5, 9))
    for x, y, long in ((214, 22, 34), (228, 14, 20), (262, 8, 26), (398, 6, 24), (432, 14, 36), (446, 20, 22), (120, 30, 40), (66, 34, 34), (540, 30, 44), (584, 40, 30), (346, 6, 13)):
        vine(img, x, y, long, FERN if x % 4 else JUNGLE, rng)
    foliage(img, sides & (YY > 98) & (YY < 124), rng, JUNGLE, 130, (5, 9))
    # The ground, and the fringe of ferns that hides the drop.
    ground = YY >= GROUND_Y + np.round(1.6 * steady.sin(XX / 15.0) + 1.2 * steady.sin(XX / 6.0 + 1))
    path, lawn = forest_floor(img, rng, ground)
    brink = (YY > GROUND_Y - 3) & (YY < GROUND_Y + 7) & ((np.abs(XX - 322) > 44))
    fern_field(img, brink & (np.abs(XX - 320) < 165), rng, 26, 8, 14)
    fern_field(img, brink & (np.abs(XX - 320) >= 150), rng, 40, 13, 20)
    fern_field(img, lawn & (YY > 134) & (YY < 200), rng, 46, 8, 24)
    for x, y, size in ((14, 238, 46), (64, 246, 38), (626, 238, 46), (574, 246, 38), (112, 250, 26), (528, 250, 26)):
        fern_bush(img, x, y, size, FERN, rng, 9)
    for x, y, n, way in ((160, 116, 3, 1), (492, 118, 3, -1), (46, 176, 3, 1), (600, 172, 3, -1), (206, 128, 2, -1)):
        orchid(img, x, y, n, way)
    pebbles(img, path & ((YY < 148) | (YY > 222)), rng, WET, 26)
    return fit(img)


# The Cloud Stair -----------------------------------------------------------------------------------

CLOUD = ["#93b3bb", "#b1cccd", "#cfe2dd", "#e8f3ec", "#ffffff"]
SKY = ["#8fbccb", "#a6cdd3", "#bedcd9", "#d5e8df", "#e9f2e4", "#f6f4e2"]
SLABS = ["#5d6a58", "#838c76", "#98a088", "#a9b098", "#c0c5ac"]  # wet stone in a green light
OLD = [mix(a, b, 0.5) for a, b in zip(WET, STONE)]


def peak(img: np.ndarray, points: list[tuple[int, int]], rng: np.random.Generator, part: float, foot: int, count: int, air: str = SKY[3]) -> np.ndarray:
    """A green mountain with folds, whose foot lies in cloud."""
    leaf = veil(JUNGLE, part, air)
    line = ridge(points, 1.2, rng)
    land = under(line, foot)
    below = YY - line[None, :]
    fold = noise(rng, (XX + below * 0.5) / 13.0, YY / 34.0) - np.convolve(np.gradient(np.minimum(line, H)), np.ones(9) / 9, "same")[None, :] * 0.6
    patches(img, land, fold - below / 90.0, [leaf[1], leaf[2], mix(leaf[2], leaf[3], 0.6), leaf[3]], [-0.55, 0.0, 0.5])
    pixel.paint(img, land & (below < 2) & (fold > -0.1), leaf[4])
    foliage(img, land & (below < 8), rng, leaf, count, (2.2, 4.4))
    return line


def stair_up(img: np.ndarray, x0: int, x1: int, foot: int, steps: int, rng: np.random.Generator, ramp: list[str]) -> None:
    """Broad old steps that climb away to the left and get narrower, until the cloud takes them."""
    for i in range(steps, -1, -1):
        t = i / steps
        high = round(9 - 4 * t)
        y = foot - round(sum(9 - 4 * k / steps for k in range(i)))
        left, right = round(x0 - 66 * t), round(x1 - 122 * t)
        tone, green = veil(ramp, 0.62 * t * t), veil(MOSSY, 0.12 + 0.62 * t * t)
        across = (XX >= left) & (XX < right)
        lip, face = across & (YY >= y - high) & (YY < y - high + 3), across & (YY >= y - high + 3) & (YY < y + 1)
        joints = (XX - left + i * 11) % (23 - round(8 * t))
        pixel.paint(img, face, tone[1])
        pixel.paint(img, face & (YY == y - high + 3), tone[0])
        pixel.paint(img, face & (joints == 0), tone[0])
        pixel.paint(img, face & (joints == 1), tone[2])
        pixel.paint(img, lip, tone[3])
        pixel.paint(img, lip & (YY < y - high + 1), tone[4])
        pixel.paint(img, lip & (joints == 0), tone[1])
        coat = noise(rng, XX / 9.0 + i * 3, YY / 5.0 + i)
        mossy(img, (lip | face & (YY < y - high + 3 + 3 * (coat + 0.4))) & (coat > -0.12), rng, green)


def cheek(img: np.ndarray, a: tuple[int, int], b: tuple[int, int], ramp: list[str], part: float) -> None:
    """The low wall beside a stair, from its foot `a` up to `b`, where the mist has it."""
    n = abs(a[0] - b[0])
    for k in range(n, -1, -1):
        t = k / n
        x, y, tone = round(a[0] + (b[0] - a[0]) * t), round(a[1] + (b[1] - a[1]) * t), veil(ramp, part * t * t)
        pixel.rect(img, x, y, 1, 14, tone[1])
        pixel.rect(img, x, y, 1, 4, tone[3])
        for dy, shade in ((-1, 0), (0, 4), (4, 0), (13, 0)):
            pixel.put(img, x, y + dy, tone[shade])
        if x % 17 == 0:
            pixel.rect(img, x, y, 1, 13, tone[0])


def rock_wall(img: np.ndarray, line: np.ndarray, foot: int, rng: np.random.Generator, leaves: int) -> None:
    """A near cliff, wet and mossy, with bushes on its top."""
    cliff = under(line, foot)
    below = YY - line[None, :]
    facets(img, cliff, int(np.nonzero(cliff.any(axis=0))[0][0]) - 8, W, foot, rng, [WET[0], WET[1], mix(WET[1], WET[2], 0.6), WET[2], WET[3]], (WET[0], WET[1]))
    mossy(img, cliff & (noise(rng, XX / 6.0 + 40, YY / 44.0) - below / 80.0 > 0.0), rng, [MOSSY[0], mix(MOSSY[1], JUNGLE[2], 0.5), MOSSY[1], MOSSY[2]])
    foliage(img, cliff & (below < 12), rng, JUNGLE, leaves, (5, 9))


def cloud_stair() -> np.ndarray:
    """A landing of the long stair. It ends at a drop full of cloud, and far across it a river falls from the peak."""
    rng = np.random.default_rng(311)
    img = pixel.new(W, H)
    bands(img, SKY, [0, 18, 36, 54, 72, 90], 0, H)
    for cx, base, w, h in ((436, 40, 110, 24), (222, 34, 100, 18), (590, 60, 130, 30)):
        cumulus(img, rng, cx, base, w, h, [mix(c, SKY[3], 0.35) for c in CLOUD])
    # The three peaks, the middle one with its river.
    peak(img, [(150, 96), (210, 74), (252, 56), (276, 50), (300, 58), (340, 80), (372, 92)], rng, 0.74, 110, 60)
    peak(img, [(430, 90), (480, 66), (520, 44), (548, 36), (580, 46), (639, 74)], rng, 0.66, 110, 60)
    peak(img, [(286, 100), (312, 74), (330, 44), (346, 27), (362, 20), (384, 24), (400, 37), (424, 58), (452, 84), (480, 104)], rng, 0.4, 118, 110)
    water = ["#8fb7bd", "#a9cdcf", "#cfe6e2", "#ecf7f3", "#ffffff"]
    rock = veil(WET, 0.42, SKY[3])
    notch = (np.abs(XX + 0.5 - 366 - 2 * steady.sin(YY / 7.0)) < 13 + (YY - 40) * 0.08) & (YY > 42) & (YY < 112)
    pixel.paint(img, notch, rock[1])
    pixel.paint(img, notch & (noise(rng, XX / 5.0, YY / 16.0) > 0.05), rock[2])
    pixel.paint(img, notch & (noise(rng, XX / 4.0 + 9, YY / 10.0) > 0.42), rock[3])
    fall(img, 366, 44, 78, 9, water, rng, 0.25)
    pixel.rect(img, 357, 77, 21, 3, rock[3])
    fall(img, 368, 79, 112, 13, water, rng, 0.4)
    pixel.rect(img, 361, 42, 11, 2, rock[4])
    foliage(img, (np.abs(XX - 366) < 12) & (YY > 37) & (YY < 43), rng, veil(JUNGLE, 0.36, SKY[3]), 9, (2.4, 4.0))
    foliage(img, (np.abs(np.abs(XX - 367) - 16) < 4) & (YY > 44) & (YY < 104), rng, veil(JUNGLE, 0.36, SKY[3]), 40, (2.4, 4.4))
    # The drop: clouds behind clouds, up to the edge of the landing.
    for cx, base, w, h, part in ((250, 104, 150, 20, 0.3), (350, 108, 120, 17, 0.3), (470, 108, 170, 24, 0.3), (590, 112, 160, 26, 0.3),
                                 (300, 118, 140, 20, 0.0), (410, 122, 170, 23, 0.0), (520, 124, 150, 22, 0.0), (330, 132, 220, 19, 0.0)):
        cumulus(img, rng, cx, base, w, h, [mix(c, SKY[3], part) for c in CLOUD])
        pixel.paint(img, (YY >= base) & (YY < 132) & (np.abs(XX - cx) < w // 2 - 6), mix(CLOUD[1], SKY[3], part))
    # The mountain on the left, up which the stair goes.
    line = ridge([(0, -20), (110, -20), (136, 4), (150, 30), (176, 60), (196, 92), (212, 124)], 1.6, rng)
    line[213:] = H * 2
    wall = under(line, 130)
    pixel.paint(img, wall, NIGHT[1])
    foliage(img, wall, rng, [NIGHT[0], NIGHT[1], JUNGLE[1], JUNGLE[2]], 190, (6, 10))
    foliage(img, wall & (YY - line[None, :] < 12), rng, JUNGLE, 90, (5, 9))
    stair_up(img, 118, 250, 124, 13, rng, OLD)
    cheek(img, (252, 113), (128, 22), OLD, 0.6)
    cheek(img, (114, 113), (52, 22), OLD, 0.6)
    for cx, base, w, h in ((40, 34, 130, 24), (118, 38, 110, 22), (70, 46, 100, 18)):
        cumulus(img, rng, cx, base, w, h, CLOUD)
    foliage(img, (YY > 40) & (YY < 126) & (XX < 34 + (YY - 20) * 0.7), rng, JUNGLE, 90, (6, 10))
    # The cliff on the right with a wind-bent tree.
    line = ridge([(452, 130), (462, 104), (486, 84), (520, 66), (570, 50), (639, 34)], 1.5, rng)
    line[:452] = H * 2
    rock_wall(img, line, 132, rng, 110)
    trunk(img, 516, 30, 92, 9, BARK, MOSSY, rng, 0.9, -20)
    foliage(img, ((XX - 486) / 42.0) ** 2 + ((YY - 26) / 12.0) ** 2 < 1, rng, JUNGLE, 40, (6, 9))
    foliage(img, ((XX - 512) / 26.0) ** 2 + ((YY - 12) / 9.0) ** 2 < 1, rng, JUNGLE, 22, (6, 9))
    for x, y, long in ((462, 32, 20), (478, 36, 28), (500, 34, 16), (528, 20, 22)):
        vine(img, x, y, long, FERN, rng)
    cable(img, (262, 80), (486, 24), 22, 0, 32, FERN)
    # The landing of old slabs, its rim, and what grows there.
    light = 1.05 - steady.hypot((XX - 318) / 300.0, (YY - 168) / 80.0)
    paving(img, YY >= GROUND_Y, rng, SLABS, light, GROUND_Y, 0.5, 0.32)
    for x in range(0, W, 27):
        if x not in (297, 378) and not 108 <= x < 230:  # it is open at the stair, and two stones have fallen
            slab(img, x, GROUND_Y - 4 - (x * 13) % 3, 25 + (x * 7) % 3, 7 + (x * 13) % 3, OLD, 2)
    here = (img[..., :3] == np.array([pixel.rgb(c) for c in OLD])[:, None, None]).all(axis=3).any(axis=0)
    mossy(img, here & (YY > GROUND_Y - 7) & (YY < GROUND_Y + 2) & (noise(rng, XX / 8.0, YY / 4.0) > 0.12), rng)
    carved_post(img, 262, 128, 24, 44, "hand", OLD, rng)
    carved_post(img, 440, 128, 22, 32, "wave", OLD, rng)
    for x, y, size in ((224, 128, 15), (286, 126, 11), (462, 129, 17), (494, 130, 20), (540, 131, 22), (596, 132, 24), (416, 126, 10), (20, 130, 22), (66, 131, 18)):
        fern_bush(img, x, y, size, FERN if x % 4 else DARK_FERN, rng, 7, size > 12)
    for x, y, size in ((10, 240, 44), (60, 247, 34), (630, 240, 44), (580, 247, 34)):
        fern_bush(img, x, y, size, FERN, rng, 9)
    for x, y, n, way in ((478, 116, 3, -1), (560, 118, 3, 1), (96, 122, 3, 1), (296, 124, 2, 1)):
        orchid(img, x, y, n, way)
    return fit(img)


# The Old Waterworks --------------------------------------------------------------------------------

DAWN = RAMP["dawn_pink"]
WARM = [mix(a, b, 0.18) for a, b in zip(STONE, DAWN)]
TERRACE = ["#6c665c", "#958e7c", "#aba38e", "#bbb49d", "#d2cbb4"]  # swept stone, dry for years


def root(img: np.ndarray, points: list[tuple[float, float]], widths: list[float], rng: np.random.Generator) -> None:
    """A root of the great ceiba that has come down through the wall."""
    mask = PAPER.limb_mask(*smooth(points, widths))
    solid(img, mask, BARK, 2)
    pixel.paint(img, mask & (noise(rng, XX / 2.6, YY / 14.0) > 0.38), BARK[1])
    pixel.paint(img, mask & (noise(rng, XX / 2.2 + 9, YY / 12.0) > 0.5), BARK[3])
    mossy(img, mask & (noise(rng, XX / 6.0 + 20, YY / 9.0) > 0.42), rng)


def conduit(img: np.ndarray, points: list[tuple[int, int]], lit: bool) -> None:
    """A groove in the wall for the current: cyan while something still runs in it, dark where vines sit on it."""
    if lit:
        inlay(img, points, CYAN, STONE[0])
        return
    line = np.zeros((H, W), bool)
    for p, q in zip(points, points[1:]):
        line |= PAPER.stroke(p, q)
    pixel.paint(img, pixel.shift(line, 0, 1) | pixel.shift(line, 1, 0), STONE[3])
    pixel.paint(img, line, mix(CYAN[0], STONE[0], 0.4))


def junction(img: np.ndarray, x: int, y: int, lit: bool, rng: np.random.Generator) -> None:
    """A round stone where grooves meet, with a crystal in it. Vines have tied up the dark ones."""
    solid(img, pixel.disc(W, H, x, y, 9), WARM)
    pixel.paint(img, pixel.disc(W, H, x, y, 5.4), WARM[0])
    glow = CYAN if lit else [WARM[0], WET[0], WET[1], WET[2], WET[3]]
    pixel.grid(img, x - 3, y - 4, "...b...\n..bcb..\n.bcwcb.\nbccwcab\n.bcaab.\n..bab..\n...b...", {"a": glow[1], "b": glow[2], "c": glow[3], "w": glow[4]})
    if not lit:
        for k in range(4):
            a = hang((x - 12 + k * 3, y - 11 + k), (x + 4 + k * 4, y + 11 - k * 2), -4 + k * 3, 8)
            rope(img, a, (FERN[2], JUNGLE[1]))
        foliage(img, steady.hypot((XX - x) / 11.0, (YY - y + 7) / 5.0) < 1, rng, JUNGLE, 5, (3, 5))


def ceiba_aqueduct() -> np.ndarray:
    """Under the lowest terrace: three arches, wheels that stand still, a sluice gate with a boulder in it, and a dry channel."""
    rng = np.random.default_rng(331)
    img = pixel.new(W, H)
    # What the open arches show: morning over the cloud.
    bands(img, ["#b9d3d4", "#cfdfd8", "#e6e6d8", "#f5e0cf", "#f8d3bf"], [0, 22, 42, 60, 78], 0, H)
    peak(img, [(236, 100), (270, 78), (296, 62), (318, 70), (344, 84), (366, 74), (396, 58), (430, 90)], rng, 0.66, 104, 60, "#efe2d4")
    peak(img, [(60, 100), (100, 74), (128, 60), (160, 78), (190, 96)], rng, 0.66, 104, 40, "#efe2d4")
    for cx, base, w, h in ((284, 104, 90, 17), (356, 108, 110, 20), (120, 106, 110, 18), (320, 116, 150, 17), (150, 116, 100, 14)):
        cumulus(img, rng, cx, base, w, h, ["#a9b8bb", "#cbd3d0", "#e9e4da", "#f9f0e4", "#fffaf2"])
    pixel.paint(img, (YY > 104) & (YY < 124), "#cbd3d0")
    # The wall and its openings.
    holes = arch(320, 62, 62, 112, 0.92) | arch(128, 44, 66, 112, 0.92) | arch(520, 42, 66, 112, 0.92)
    wall = (YY < 114) & ~holes
    courses(img, wall, rng, WARM, (22, 11), 5, 0, MOSSY, 0.1)
    dim = wall & (YY < 22)
    wash(img, dim, "#2b2f33", 0.34)
    wash(img, wall & (YY >= 22) & (YY < 30), "#2b2f33", 0.16)
    for cx, half in ((320, 62), (128, 44), (520, 42)):
        arch_stones(img, cx, half, 62 if half > 60 else 66, 114, 9, WARM, 15 if half > 60 else 11, 0.92)
    # The trough that once carried the water, high along the wall, with its spouts over the wheels.
    pixel.rect(img, 0, 0, W, 9, WARM[1])
    for x in range(-6, W, 34):
        slab(img, x, -3, 33, 11, WARM, 1)
    pixel.rect(img, 0, 9, W, 1, WARM[0])
    for k, x in enumerate(range(12, W, 68)):
        if abs(x - 320) > 40:
            pixel.grid(img, x, 10, "dddddddd\ndccccbbd\n.dccbbd.\n.dccbbd.\n..dcbd..\n...dd...", {"d": WARM[0], "c": WARM[3], "b": WARM[1]})
    # The sluice gate in the right arch, with the boulder that keeps it shut.
    gate = arch(520, 42, 66, 112, 0.92)
    pixel.paint(img, gate, "#28343a")
    pixel.paint(img, gate & (YY > 50), "#33434a")
    wood = [mix(a, b, 0.4) for a, b in zip(RAMP["timber_far"], BARK)]
    for x in range(480, 562, 10):
        pixel.paint(img, gate & (XX >= x) & (XX < x + 9) & (YY < 92), wood[2])
        pixel.paint(img, gate & (XX == x) & (YY < 92), wood[3])
        pixel.paint(img, gate & (XX == x + 8) & (YY < 92), wood[0])
    for y in (44, 72, 88):
        pixel.paint(img, gate & (YY >= y) & (YY < y + 5), WET[1])
        pixel.paint(img, gate & (YY == y), WET[3])
        pixel.paint(img, gate & (YY == y + 4), WET[0])
        pixel.paint(img, gate & (YY == y + 2) & (XX % 10 == 4), WET[4])
    boulder = steady.hypot((XX - 516) / 25.0, (YY - 101) / 17.0) + 0.05 * steady.sin(XX / 4.0) + 0.05 * steady.sin(YY / 3.0) < 1
    solid(img, boulder & (YY < 122), WET, 4)
    lit = noise(rng, XX / 8.0, YY / 7.0)
    pixel.paint(img, boulder & (lit > 0.25) & (XX + YY < 610), WET[3])
    pixel.paint(img, boulder & (lit < -0.3), WET[1])
    mossy(img, boulder & (YY < 92 + 3 * lit), rng)
    # Conduits along the wall.
    for points, on in (([(0, 44), (54, 44), (66, 56), (66, 62)], True), ([(66, 78), (66, 98), (40, 112)], False), ([(190, 24), (214, 24), (232, 42), (232, 46)], False), ([(0, 28), (190, 28)], True),
                       ([(232, 64), (232, 100), (220, 112)], False), ([(408, 46), (408, 34), (424, 20), (640, 20)], True), ([(408, 64), (408, 98), (396, 112)], True), ([(590, 20), (590, 58)], True), ([(590, 76), (590, 112)], False)):
        conduit(img, points, on)
    for x, y, on in ((66, 70, True), (232, 55, False), (408, 55, True), (590, 67, False)):
        junction(img, x, y, on, rng)
    for x, y, name in ((206, 74, "leaf"), (206, 90, "wave"), (426, 74, "wheel"), (426, 90, "hand")):
        pixel.rect(img, x - 1, y - 1, 13, 13, WARM[1])
        pixel.rect(img, x, y, 11, 11, mix(WARM[1], WARM[2], 0.6))
        sign(img, x + 1, y + 1, name, WARM[0], WARM[3])
    # The channel in front of the wall: dry silt with cracks, one last puddle, leaves.
    pixel.rect(img, 0, 110, W, 13, STONE[0])
    pixel.rect(img, 0, 110, W, 2, WARM[1])
    bed = (YY >= 113) & (YY < 123)
    silt = [mix(c, RAMP["silt"][k + 1], 0.4) for k, c in enumerate(RAMP["jungle_earth"][1:4])]
    patches(img, bed, noise(rng, XX / 9.0, YY / 3.0) + (YY - 118) / 9.0, silt, [-0.3, 0.45])
    cracks = bed & (np.abs(noise(rng, XX / 5.0, YY / 3.0)) < 0.06)
    pixel.paint(img, cracks, RAMP["jungle_earth"][0])
    for cx, rx in ((286, 25), (76, 18), (452, 14)):
        pool = (steady.hypot((XX - cx) / rx, (YY - 118) / 2.6) < 1)
        pixel.paint(img, pool, "#7fa7a6")
        pixel.paint(img, pool & (YY < 118), "#5c8584")
        pixel.paint(img, pool & (YY == 119) & ((XX // 5) % 3 == 0), "#d9ebe2")
    # The wheels, that stand in the channel and have stood there for a long time.
    far_wood, hub = RAMP["timber"], [RAMP["dark_brass"][0], RAMP["dark_brass"][1], RAMP["dark_brass"][2], RAMP["dark_brass"][3], RAMP["dark_brass"][4]]
    for cx, cy, r, turn, count in ((320, 66, 50, 7, 14), (128, 72, 37, 20, 12)):
        water_wheel(img, cx, cy, r, turn, far_wood, hub, count, 0.22, rng)
        for way in (-1, 1):  # the two legs that carry its axle
            solid(img, PAPER.limb_mask([(cx + way * 2, cy + 3), (cx + way * r * 0.42, 121)], [5, 6]) & (YY > cy + r * 0.2), [BARK[0], BARK[1], BARK[2], BARK[3]])
        solid(img, pixel.disc(W, H, cx, cy, r * 0.11), hub, 2)
    # Vines over the first wheel, the roots of the ceiba from above, and their lamps.
    for a, b, sag in (((84, 50), (150, 38), 10), ((92, 96), (166, 58), -8), ((140, 34), (170, 108), -10), ((286, 28), (270, 92), 8), ((280, 30), (352, 22), 12)):
        rope(img, hang(a, b, sag, 14), (FERN[2], JUNGLE[2], JUNGLE[0]))
        for i, (x, y) in enumerate(hang(a, b, sag, 14)):
            if i % 2:
                foliage(img, steady.hypot(XX - x, YY - y) < 2, rng, JUNGLE, 1, (2.6, 4.4))
    root(img, [(196, -4), (186, 22), (196, 54), (184, 92), (170, 122)], [20, 15, 12, 10, 13], rng)
    root(img, [(186, 20), (166, 34), (158, 26)], [8, 6, 3], rng)
    root(img, [(450, -4), (462, 26), (452, 60), (466, 98), (462, 124)], [22, 17, 12, 10, 13], rng)
    root(img, [(458, 24), (482, 30), (500, 14)], [9, 6, 4], rng)
    root(img, [(10, -4), (22, 40), (8, 84), (20, 124)], [26, 18, 15, 18], rng)
    root(img, [(622, -4), (610, 46), (626, 90), (616, 124)], [26, 18, 14, 18], rng)
    for x, y, cord in ((212, 32, 24), (438, 40, 30), (40, 52, 44), (600, 38, 30)):
        lamp(img, x, y, cord)
    for x, y, long in ((172, 6, 30), (252, 8, 16), (392, 8, 20), (478, 8, 40), (560, 8, 26), (96, 8, 22), (54, 8, 30)):
        vine(img, x, y, long, FERN, rng)
    # The rim of the channel, and the swept floor.
    light = 1.0 - steady.hypot((XX - 318) / 310.0, (YY - 166) / 80.0)
    paving(img, YY >= 124, rng, TERRACE, light, GROUND_Y, 0.55, 0.2)
    for x in range(-9, W, 31):
        if abs(x - 284) > 14:
            slab(img, x, 121, 29 + (x * 7) % 2, 7, WARM, 2)
    here = (YY > 119) & (YY < 129) & (noise(rng, XX / 7.0, YY / 4.0) > 0.36)
    mossy(img, here & (YY > 120), rng)
    for x, y, size in ((196, 131, 14), (476, 131, 14), (386, 128, 9), (36, 132, 20), (606, 132, 20), (560, 130, 13), (88, 130, 11)):
        fern_bush(img, x, y, size, FERN, rng, 7, size > 12)
    for x, y, size in ((12, 240, 40), (54, 246, 30), (630, 240, 40), (588, 246, 30)):
        fern_bush(img, x, y, size, FERN, rng, 9)
    fallen = [RAMP["straw"][2], RAMP["rust"][3], DAWN[1], MOSSY[1]]
    for _ in range(64):
        x, y = int(rng.integers(0, W)), int(128 + rng.random() * 108)
        if abs(x - 320) > 150 or y < 140 or y > 222:
            pixel.grid(img, x, y, ("ab\n.a", "ba.\n.ab", "aab")[int(rng.integers(0, 3))], {"a": fallen[int(rng.integers(0, 4))], "b": TERRACE[0]})
    for x, y, n, way in ((176, 124, 3, -1), (470, 126, 3, 1)):
        orchid(img, x, y, n, way)
    return fit(img)


SCENES = {"mistwood_trail": mistwood_trail, "cloud_stair": cloud_stair, "ceiba_aqueduct": ceiba_aqueduct}


def main() -> None:
    """Without arguments it draws all. A name draws only that one, while working on it."""
    for name in sys.argv[1:] or SCENES:
        img = SCENES[name]()
        pixel.save(img, f"backgrounds/{name}.png")
        print(f"{name}:", len(np.unique(img.reshape(-1, 4), axis=0)), "colors")


if __name__ == "__main__":
    main()
