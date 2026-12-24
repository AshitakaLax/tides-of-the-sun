"""Draws the battle backgrounds of the Temple of Two Hands, 640x240: the forecourt, the Left Hand with its
water, the Right Hand with its light, and the Tide-Well.

As in `make_backgrounds.py` the ground starts at y = 120 and is calm from y = 140 to 225, and the middle
320 pixels hold the one thing that names the place. All carvings are made up for the Tidewrights:
open hands, waves, suns, wheels and leaves.
"""

from __future__ import annotations

import sys

import numpy as np

import cave_things as cave
import palette
import pixel
import steady
from make_backgrounds import GROUND_Y, XX, YY, noise
from make_picture_ship_deck import fit
from mistwood_scenery import (AMBER, BARK, CYAN, FERN, JUNGLE, MOSSY, ORCHID, PAPER, RAMP, SIGNS, STONE, WET, cable, courses, fall,
                              fern_bush, foliage, gardener, inlay, mix, mossy, open_hand, orchid, paving, shaft, sign, slab, solid, standing,
                              trunk, veil, vine, wash, water_wheel)
from rig import Rig
from scenery import H, W, bands, cumulus, ridge
from undertow_well import smooth

SUN = "#fff3b8"
SUNNY = ["#7d7a64", "#a5a184", "#b9b494", "#cac5a5", "#e0dcc0"]


# The forecourt -------------------------------------------------------------------------------------

def tier(img: np.ndarray, rng: np.random.Generator, base: int, top: int, wide: int, lean: float, ramp: list[str], cx: int = 320) -> np.ndarray:
    """One step of the tower: walls that lean in, a cornice with moss, light on its left and shade on its right."""
    half = wide - (base - YY) * lean
    body = (np.abs(XX + 0.5 - cx) < half) & (YY >= top) & (YY < base)
    courses(img, body, rng, ramp, (19, 9), cx, top, None, 0.1)
    wash(img, body & (XX + 0.5 - cx > half - 15 - 3 * (YY % 18 < 9)), ramp[0], 0.32)
    wash(img, body & (XX + 0.5 - cx < -half + 8), ramp[4], 0.3)
    pixel.paint(img, pixel.grow(body) & ~body & (YY >= top) & (YY < base), ramp[0])
    reach = round(wide - (base - top) * lean) + 5
    wash(img, body & (YY < top + 5), ramp[0], 0.45)
    for x in range(cx - reach, cx + reach, 24):
        slab(img, x, top - 6, min(23, cx + reach - x), 7, ramp)
    ledge = (YY >= top - 7) & (YY < top + 2) & (np.abs(XX - cx) < reach + 1)
    mossy(img, ledge & (noise(rng, XX / 7.0 + top, YY / 4.0) + (top - 3 - YY) * 0.1 > 0.0), rng)
    return body


def broken_sun(img: np.ndarray, x: float, y: float, r: float, gap: float, gold: list[str]) -> None:
    """The sun in two halves, a little apart, each with its rays."""
    for side in (-1, 1):
        cx = x + side * gap / 2
        dx, dy = XX + 0.5 - cx, YY + 0.5 - y
        far, a = np.hypot(dx, dy), np.degrees(steady.arctan2(dy, dx))
        half = dx * side > 0
        rays = (far >= r) & (far < r * 1.62) & (np.abs((a + 15) % 30 - 15) < 9 - 12 * (far / r - 1))
        solid(img, half & ((far < r) | rays), gold)
        pixel.paint(img, half & (np.abs(far - r * 0.72) < 0.6), gold[1])


def temple_steps() -> np.ndarray:
    """The front of the temple: two great hands hold its lintel, and two stone gardeners stand beside the stair."""
    rng = np.random.default_rng(341)
    img = pixel.new(W, H)
    bands(img, ["#69a6c6", "#84b9d0", "#a3cdd6", "#c4dfd9", "#e2ebd9", "#f6efd2"], [0, 20, 38, 56, 74, 90], 0, H)
    warm = ["#a9b6c4", "#cbd0d0", "#ecdfcb", "#fbeed3", "#fffbea"]
    for cx, base, w, h in ((150, 62, 150, 46), (500, 50, 150, 40), (238, 34, 80, 20), (420, 78, 90, 26)):
        cumulus(img, rng, cx, base, w, h, warm)
    # Forest behind, with a fall on the right as on the way up.
    leaf = veil(JUNGLE, 0.42, "#c4dfd9")
    line = ridge([(0, 40), (90, 58), (170, 70), (320, 80), (440, 70), (480, 50), (520, 32), (570, 24), (639, 20)], 2.0, rng)
    back = YY >= line[None, :]
    pixel.paint(img, back, leaf[1])
    foliage(img, back & (YY < 116), rng, leaf, 260, (4, 7))
    face = (np.abs(XX - 497 - 2 * steady.sin(YY / 6.0)) < 15 + (YY - 46) * 0.1) & (YY > 48) & (YY < 120)
    rock = veil(WET, 0.3, "#c4dfd9")
    pixel.paint(img, face, rock[1])
    pixel.paint(img, face & (noise(rng, XX / 5.0, YY / 14.0) > 0.0), rock[2])
    fall(img, 497, 50, 120, 13, ["#84adb6", "#a4cbd0", "#cfe6e2", "#ecf7f3", "#ffffff"], rng, 0.4)
    foliage(img, (np.abs(np.abs(XX - 497) - 18) < 4) & (YY > 44) & (YY < 118), rng, leaf, 34, (3, 5))
    # The tower in three steps, with a wood on its top.
    stone = [mix(c, "#4a5c60", 0.26) for c in STONE]
    foliage(img, (((XX - 322) / 62.0) ** 2 + ((YY - 10) / 13.0) ** 2 < 1), rng, JUNGLE, 60, (5, 9))
    tier(img, rng, 44, 18, 66, 0.14, stone)
    tier(img, rng, 80, 49, 104, 0.14, stone)
    first = tier(img, rng, 122, 86, 142, 0.12, stone)
    for i, name in enumerate(("wave", "leaf", "hand", "wheel", "hand", "leaf", "wave")):  # a band of signs
        x = 320 + (i - 3) * 27 - 6
        pixel.rect(img, x - 1, 57, 13, 13, stone[1])
        pixel.rect(img, x, 58, 11, 11, mix(stone[1], stone[2], 0.6))
        sign(img, x + 1, 59, name, stone[0], stone[4])
    for side in (-1, 1):
        inlay(img, [(320 + side * 88, 55), (320 + side * 88, 62), (320 + side * 94, 68), (320 + side * 94, 78)], CYAN, stone[0])
        inlay(img, [(320 + side * 40, 24), (320 + side * 40, 36), (320 + side * 46, 42)], CYAN, stone[0])
        inlay(img, [(320 + side * 116, 93), (320 + side * 116, 104), (320 + side * 108, 112), (320 + side * 108, 120)], CYAN, stone[0])
    # The door with its two hands.
    door = pixel.poly(W, H, [(303, 72), (337, 72), (341, 121), (299, 121)])
    pixel.paint(img, pixel.grow(pixel.grow(pixel.grow(door))), stone[0])
    pixel.paint(img, pixel.grow(pixel.grow(door)) & ~door, stone[3])
    pixel.paint(img, door, "#14262c")
    pixel.paint(img, door & (YY > 86) & (np.abs(XX - 320) < 13), "#1d383b")
    pixel.paint(img, door & (YY > 96) & (np.abs(XX - 320) < 9), "#2b5450")
    for y in (104, 110, 116):
        pixel.paint(img, door & (YY == y), "#3d6a60")
    pixel.paint(img, door & ~pixel.shift(door, 0, 4), "#0e1a20")
    for side in (-1, 1):
        inlay(img, [(320 + side * 23, 118), (320 + side * 21, 76)], CYAN, stone[0])
    hands = [STONE[0]] + [mix(c, "#fff6d6", part) for c, part in zip(STONE[1:], (0.12, 0.26, 0.3, 0.4))]
    for side in (-1, 1):
        grown = standing(img, lambda layer: open_hand(layer, 320 + side * 46, 96, 53, side * 6, -side, hands, hands[1], 56), foot=121)
        mossy(img, grown & (noise(rng, XX / 5.0 + side * 9, YY / 5.0) + (YY - 100) * 0.02 > 0.36), rng)
    standing(img, lambda layer: slab(layer, 262, 48, 116, 15, hands, 3), dy=3)
    pixel.rect(img, 262, 58, 116, 1, hands[1])
    mossy(img, (YY > 46) & (YY < 52) & (XX > 261) & (XX < 378) & (np.abs(XX - 320) > 18) & (noise(rng, XX / 6.0, YY / 3.0) > 0.05), rng)
    gold = [AMBER[0], AMBER[1], mix(AMBER[2], STONE[3], 0.25), AMBER[3]]
    solid(img, np.hypot((XX + 0.5 - 320) / 1.1, YY + 0.5 - 56) < 19, [stone[0], stone[0], stone[1], stone[3]], 2)
    broken_sun(img, 320, 56, 9, 5, gold)
    # The stair, three broad steps.
    for k, (y, half) in enumerate(((112, 62), (117, 76), (122, 90))):
        for x in range(320 - half, 320 + half, 26):
            slab(img, x, y, min(25, 320 + half - x), 7, hands, 2)
        mossy(img, (YY >= y) & (YY < y + 6) & (np.abs(XX - 320) < half) & (np.abs(XX - 320) > 24) & (noise(rng, XX / 6.0 + k * 7, YY / 4.0) > 0.2), rng)
    for x, y, long in ((228, 88, 20), (250, 52, 24), (268, 20, 20), (376, 20, 22), (392, 52, 18), (408, 88, 24), (418, 88, 14), (222, 88, 12), (346, 50, 9)):
        vine(img, x, y, long, FERN if x % 4 else JUNGLE, rng)
    # Shafts of sun, from the top left across the front of the temple.
    for x, wide in ((96, 26), (156, 12), (214, 34), (330, 18)):
        wash(img, shaft(x, wide, 0.62, 0.08, 0, 121), SUN, 0.24)
    # The jungle that stands around the court.
    gap = noise(rng, XX / 15.0, YY / 12.0) * 9
    sides = (XX < 148 - 0.004 * (YY - 60.0) ** 2 + gap) | (XX > 540 + 0.002 * (YY - 60.0) ** 2 + gap)
    crown = (YY < 22 - np.abs(XX - 320) * 0.0 + gap * 0.8) & ((XX < 190) | (XX > 500))
    dark = [mix(c, "#0c2230", 0.3) for c in JUNGLE]
    near = (sides | crown) & (YY < 130)
    pixel.paint(img, near, dark[0])
    foliage(img, near, rng, dark[:4], 170, (6, 10))
    for x, thick, lean in ((34, 28, 8), (120, 17, -10), (612, 30, -8)):
        trunk(img, x, 0, 130, thick, BARK, MOSSY, rng, 1.0, lean)
    cable(img, (112, 20), (236, 50), 18, 0, 26, FERN)
    cable(img, (404, 54), (606, 18), 26, 0, 28, FERN)
    cable(img, (30, 40), (112, 30), 20, 0, 24, FERN)
    foliage(img, crown, rng, JUNGLE, 90, (6, 10))
    foliage(img, sides & (YY > 98) & (YY < 124), rng, JUNGLE, 90, (5, 9))
    # The court: pale stones, and light that has come through the leaves.
    light = 1.1 - np.hypot((XX - 318) / 320.0, (YY - 168) / 84.0)
    ground = YY >= GROUND_Y + 4
    paving(img, ground, rng, SUNNY, light, GROUND_Y, 0.5, 0.3)
    for x, y, rx, ry in ((214, 140, 30, 4), (300, 184, 60, 9), (404, 150, 34, 5), (470, 206, 52, 9), (160, 212, 48, 9)):
        spot = ground & (np.hypot((XX - x - (YY - y) * 0.6) / rx, (YY - y) / ry) < 1 + 0.25 * noise(rng, XX / 9.0, YY / 4.0))
        wash(img, spot, SUN, 0.26)
    # The stones that have come down from the front, and the two gardeners.
    for x, y, w, h in ((146, 116, 22, 15), (166, 122, 17, 10), (128, 122, 19, 11), (500, 119, 24, 13), (522, 123, 15, 9)):
        slab(img, x, y, w, h, stone)
        mossy(img, (XX >= x) & (XX < x + w) & (YY >= y) & (YY < y + 4) & (noise(rng, XX / 4.0, YY / 3.0) > -0.05), rng)
    sign(img, 152, 120, "wheel", stone[0], stone[3])
    standing(img, lambda layer: gardener(layer, 212, 131, hands, rng), foot=124)
    standing(img, lambda layer: gardener(layer, 430, 131, hands, rng), foot=124)
    for x, y, size in ((184, 131, 14), (246, 129, 10), (398, 129, 10), (458, 132, 15), (482, 131, 11), (104, 132, 20), (546, 132, 20), (592, 134, 24), (60, 134, 24)):
        fern_bush(img, x, y, size, FERN, rng, 7, size > 12)
    for x, y, size in ((12, 240, 42), (58, 247, 32), (630, 240, 42), (584, 247, 32)):
        fern_bush(img, x, y, size, FERN, rng, 9)
    for x, y, n, way in ((168, 118, 3, 1), (470, 124, 3, -1), (562, 116, 3, -1), (84, 118, 3, 1)):
        orchid(img, x, y, n, way)
    return fit(img)


# Rooms ---------------------------------------------------------------------------------------------

def pillar(img: np.ndarray, x: int, w: int, foot: int, ramp: list[str], names: tuple[str, ...], rng: np.random.Generator, lit: bool = True, moss: float = 0.0) -> None:
    """A square pillar of drums, with a sign on every other one."""
    left, y, k = x - w // 2, foot - 13, 0
    slab(img, left - 4, foot - 9, w + 8, 9, ramp)
    while y > -18:
        slab(img, left, y - 14, w, 17, ramp, 1)
        pixel.rect(img, left + 2, y - 13, 3, 14, ramp[3])
        pixel.rect(img, left + w - 6, y - 13, 4, 14, mix(ramp[1], ramp[2], 0.4))
        if k % 2 == 0:
            name = names[k // 2 % len(names)]
            pixel.rect(img, x - 6, y - 12, 13, 13, ramp[1])
            pixel.rect(img, x - 5, y - 11, 12, 12, mix(ramp[1], ramp[2], 0.5))
            sign(img, x - 4, y - 10, name, CYAN[2] if lit and k == 2 else ramp[0], CYAN[0] if lit and k == 2 else ramp[3])
        y, k = y - 18, k + 1
    if moss:
        body = (np.abs(XX - x) < w // 2 + 1) & (YY < foot)
        mossy(img, body & (noise(rng, XX / 6.0 + x, YY / 9.0) > 0.7 - moss), rng)


def niche(img: np.ndarray, x: int, foot: int, w: int, h: int, ramp: list[str], dark: str) -> None:
    """A recess with a round top and a sill."""
    for grow, color in ((3, ramp[0]), (2, ramp[3]), (0, ramp[0]), (-1, dark)):
        half = w / 2 + grow
        pixel.paint(img, ((np.abs(XX + 0.5 - x) < half) & (YY >= foot - h + half) & (YY < foot)) | (np.hypot(XX + 0.5 - x, YY + 0.5 - (foot - h + half)) < half) & (YY < foot), color)
    slab(img, x - w // 2 - 4, foot, w + 8, 4, ramp, 1)


# The Left Hand -------------------------------------------------------------------------------------

def lily(img: np.ndarray, x: float, y: float, rx: float, rng: np.random.Generator, stem: int = 0, flower: bool = False) -> None:
    """A lily pad as large as a table. With a stem it has been lifted out of the water."""
    ry = rx * 0.3
    if stem:
        pixel.paint(img, PAPER.limb_mask([(x + 1, y + 1), (x + 3, y + stem)], [4, 3.4]), JUNGLE[1])
        pixel.paint(img, PAPER.limb_mask([(x, y + 1), (x + 2, y + stem)], [1.4, 1.4]), FERN[2])
    a = np.degrees(steady.arctan2((YY + 0.5 - y) / ry, (XX + 0.5 - x) / rx))
    pad = (np.hypot((XX + 0.5 - x) / rx, (YY + 0.5 - y) / ry) < 1) & ~(np.abs(a - 52) < 13)
    wash(img, pixel.shift(pad, 1, 3 if not stem else stem // 2 + 4) & (YY > 90), "#0c2a30", 0.4)
    pixel.paint(img, pixel.shift(pad, 0, 2) | pixel.shift(pad, 0, 1), JUNGLE[1])
    pixel.paint(img, pixel.grow(pad) & ~pixel.shift(pad, 0, 1) & ~pad, FERN[0])
    pixel.paint(img, pad, FERN[2])
    pixel.paint(img, pad & (np.abs((a + 11) % 24 - 12) < 2.6) & (np.hypot((XX - x) / rx, (YY - y) / ry) < 0.86), FERN[1])
    pixel.paint(img, pad & ~pixel.shift(pad, 1, 1), FERN[4])
    pixel.paint(img, pad & (np.hypot((XX - x + rx * 0.25) / rx, (YY - y + ry * 0.3) / ry) < 0.42), FERN[3])
    if flower:
        pixel.grid(img, round(x - rx * 0.3) - 6, round(y) - 10, ".....b.....\n..b.bcb.b..\n..cbbcbbc..\n.bccbcbccb.\nabcccdcccba\n.abccdccba.\n..abbdbba..\n....aaa....",
                   {"a": ORCHID[1], "b": ORCHID[2], "c": ORCHID[3], "d": AMBER[3]})


def temple_left_hand() -> np.ndarray:
    """The hall of water: a wheel that turns under a carved hand from which a spring falls, and lily pads in the channel."""
    rng = np.random.default_rng(351)
    img = pixel.new(W, H)
    deep = "#17363c"
    stone = [mix(a, b, 0.5) for a, b in zip(WET, STONE)]
    wall = [mix(c, deep, part) for c, part in zip(stone, (0.55, 0.5, 0.48, 0.46, 0.44))]
    near = [mix(c, deep, part) for c, part in zip(stone, (0.35, 0.22, 0.16, 0.12, 0.08))]
    pale = [mix(c, "#e9f4d8", part) for c, part in zip(near, (0.0, 0.1, 0.24, 0.3, 0.4))]
    courses(img, YY < 100, rng, wall, (24, 12), 0, 2, [mix(c, deep, 0.4) for c in MOSSY], 0.1)
    wash(img, YY < 16, deep, 0.5)
    wash(img, (YY >= 16) & (YY < 28), deep, 0.25)
    wash(img, (np.abs(XX - 330) > 250), deep, 0.3)
    # A frieze of waves over the whole wall.
    band = (YY >= 28) & (YY < 41)
    pixel.paint(img, band, wall[2])
    pixel.paint(img, (YY == 27) | (YY == 41), wall[0])
    pixel.paint(img, YY == 28, wall[4])
    for x in range(2, W, 14):
        sign(img, x, 30, "wave" if (x // 14) % 5 else "leaf", wall[0], wall[3])
    # The great hand: water runs out of its palm.
    hx, hy = 410, 62
    field = (np.abs(XX - hx) < 45) & (YY < 100)
    pixel.paint(img, field & (np.abs(XX - hx) < 44), wall[1])
    pixel.paint(img, field & (np.abs(XX - hx) >= 43), wall[4])
    pixel.paint(img, field & (np.abs(XX - hx) < 42) & (XX < hx - 38), wall[0])
    standing(img, lambda layer: open_hand(layer, hx, hy, 82, 3, -1, pale, pale[1], 60), deep, 0.6, 6, 4, 100)
    foam = ["#2f7f86", "#5aaeb0", "#93d3cc", "#cdeee4", "#ffffff"]
    fall(img, hx + 1, hy + 2, 104, 12, foam, rng, 0.35)
    pixel.paint(img, np.hypot((XX + 0.5 - hx - 1) / 7, (YY + 0.5 - hy - 2) / 3) < 1, "#1b4d55")
    pixel.paint(img, (np.hypot((XX + 0.5 - hx - 1) / 7, (YY + 0.5 - hy - 2) / 3) < 1) & (YY >= hy + 2), foam[3])
    # The channel.
    top = 98
    water = (YY >= top) & (YY < 122)
    shades = ["#123f48", "#1a5a60", "#237678", "#3f9c93", "#8fd8c2"]
    pixel.paint(img, water, shades[2])
    pixel.paint(img, water & (YY < top + 7), shades[1])
    pixel.paint(img, water & (YY < top + 3), shades[0])
    pixel.paint(img, water & (YY == top + 7) & (XX % 4 < 2), shades[1])
    for _ in range(230):
        x, y, n = int(rng.integers(0, W)), int(rng.integers(top + 3, 121)), int(rng.integers(3, 12))
        pixel.paint(img, water & (YY == y) & (XX >= x) & (XX < x + n), shades[3] if rng.random() < 0.7 else shades[4] if y > top + 9 else shades[1])
    # The wheel, with its spout, and the splash below it.
    cx, cy, r = 262, 62, 46
    pixel.paint(img, np.hypot(XX - cx, YY - cy) < r + 7, wall[0])
    pixel.paint(img, (np.hypot(XX - cx, YY - cy) < r + 6) & (YY < top), "#143038")
    pixel.paint(img, (np.hypot(XX - cx, YY - cy) < r + 7) & (np.hypot(XX - cx - 1, YY - cy - 1) >= r + 6) & (YY < top) & (XX > cx), wall[3])
    slab(img, 176, 6, 36, 9, near)
    slab(img, 206, 4, 7, 14, near)
    wood = [mix(c, "#2c4a44", 0.18) for c in RAMP["timber"]]
    water_wheel(img, cx, cy, r, 11, wood, RAMP["dark_brass"], 14, 0.3, rng)
    fall(img, cx - r + 2, 8, top + 9, 9, foam, rng, 0.3)
    pixel.rect(img, cx - r - 4, 7, 10, 2, foam[4])
    for way in (-1, 1):
        solid(img, PAPER.limb_mask([(cx + way * 2, cy + 3), (cx + way * 19, 114)], [6, 7]) & (YY > cy + 9), BARK, 2)
    solid(img, pixel.disc(W, H, cx, cy, 5), RAMP["dark_brass"], 2)
    for x, rx in ((cx - r + 6, 20), (hx + 1, 24)):
        ring = np.hypot((XX - x) / rx, (YY - 109) / 5.4)
        pixel.paint(img, water & (ring < 1) & ((XX * 3 + YY * 5) % 7 < 4), foam[3])
        pixel.paint(img, water & (ring < 0.62), foam[4])
        pixel.paint(img, water & (np.abs(ring - 1.35) < 0.12) & (XX % 9 < 6), foam[2])
    for x, y, rx, stem, flower in ((38, 108, 24, 0, True), (100, 112, 18, 0, False), (322, 112, 19, 0, True), (352, 105, 13, 0, False), (462, 113, 17, 0, False), (520, 108, 22, 0, True), (586, 113, 24, 0, False),
                                   (132, 92, 20, 18, False), (552, 88, 21, 20, True)):
        lily(img, x, y, rx, rng, stem, flower)
    # Light from the holes in the vault, then what is near: pillars, vines, a cable.
    for x, wide in ((108, 20), (150, 9), (300, 26), (342, 10), (486, 16)):
        wash(img, shaft(x, wide, 0.5, 0.06, 0, 122), "#e6f3c0", 0.2)
    for x, names in ((166, ("wheel", "leaf", "hand")), (480, ("leaf", "wave", "sun")), (6, ("hand", "wave")), (634, ("sun", "leaf"))):
        pillar(img, x, 26, 126, near, names, rng, True, 0.32)
    cable(img, (178, 26), (468, 18), 14, 0.1, 30, FERN, deep)
    cable(img, (18, 50), (156, 40), 20, 0.1, 28, FERN, deep)
    cable(img, (492, 44), (622, 30), 22, 0.1, 28, FERN, deep)
    for x in list(range(28, W, 46)) + [204, 212, 330, 346, 356, 448, 456]:
        vine(img, x + (x * 7) % 11, 0, 14 + (x * 13) % 34, FERN if x % 3 else JUNGLE, rng)
    foliage(img, (YY < 5) & (noise(rng, XX / 19.0, YY / 9.0) > -0.35), rng, [mix(c, deep, 0.15) for c in JUNGLE], 110, (5, 9))
    # The rim and the wet floor.
    floor = ["#456058", "#668378", "#7b9a8b", "#8eac9a", "#aeccb6"]
    light = 1.05 - np.hypot((XX - 318) / 310.0, (YY - 168) / 80.0)
    paving(img, YY >= 126, rng, floor, light, GROUND_Y, 0.52, 0.2)
    for x, y, rx, ry in ((120, 148, 44, 4), (532, 158, 50, 5), (330, 206, 70, 7), (208, 228, 46, 6)):
        pool = np.hypot((XX - x) / rx, (YY - y) / ry) + 0.3 * noise(rng, XX / 16.0, YY / 4.0) < 1
        pixel.paint(img, pool, "#6fa9a0")
        pixel.paint(img, pool & ~pixel.shift(pool, 0, 1), floor[0])
        pixel.paint(img, pool & (noise(rng, XX / 14.0, YY / 1.6) > 0.35), "#a6d6c6")
    for x in range(-14, W, 29):
        slab(img, x, 120, 27 + (x * 5) % 3, 8, near, 2)
    mossy(img, (YY > 118) & (YY < 130) & (noise(rng, XX / 8.0, YY / 5.0) > 0.22), rng)
    for x, y, size in ((192, 131, 13), (228, 129, 9), (366, 129, 10), (452, 131, 13), (508, 131, 17), (560, 132, 20), (604, 133, 22), (34, 133, 22), (80, 132, 18), (134, 131, 14)):
        fern_bush(img, x, y, size, FERN, rng, 7, size > 12)
    for x, y, size in ((12, 240, 42), (58, 247, 32), (630, 240, 42), (584, 247, 32)):
        fern_bush(img, x, y, size, FERN, rng, 9)
    for x, y, n, way in ((148, 122, 3, -1), (494, 124, 3, 1), (60, 124, 3, 1)):
        orchid(img, x, y, n, way)
    return fit(img)


# The Right Hand ------------------------------------------------------------------------------------

def beam(img: np.ndarray, a: tuple[int, int], b: tuple[int, int], half: int = 2) -> None:
    """A beam of light, level or upright: a white heart, a golden edge, and loose pixels in the air beside it."""
    (x0, x1), (y0, y1) = sorted((a[0], b[0])), sorted((a[1], b[1]))
    level = y0 == y1
    across = np.abs(YY - y0) if level else np.abs(XX - x0)
    on = (XX >= x0) & (XX <= x1) if level else (YY >= y0) & (YY <= y1)
    wash(img, on & (across <= half + 5), AMBER[2], 0.2)
    pixel.paint(img, on & (across == half + 2) & ((XX + YY) % 3 == 0), AMBER[2])
    pixel.paint(img, on & (across <= half), AMBER[3])
    pixel.paint(img, on & (across <= half - 1), AMBER[4])


def crystal(img: np.ndarray, x: float, foot: float, tall: float, broad: float, lean: float, ramp: list[str]) -> None:
    """One six-sided crystal that stands on its foot."""
    h = broad / 2
    body = pixel.poly(W, H, [(x - h, foot), (x - h + lean * 0.7, foot - tall + h), (x + lean, foot - tall), (x + h + lean * 0.7, foot - tall + h), (x + h, foot)])
    solid(img, body, ramp)
    left = pixel.poly(W, H, [(x - h, foot), (x - h + lean * 0.7, foot - tall + h), (x + lean, foot - tall), (x - h * 0.2 + lean * 0.7, foot - tall + h * 1.3), (x - h * 0.2, foot)])
    pixel.paint(img, body & left, ramp[3])
    pixel.paint(img, PAPER.stroke((x - h * 0.2 + lean * 0.7, foot - tall + h * 1.3), (x - h * 0.2, foot)) & body, ramp[4])


def cluster(img: np.ndarray, x: int, foot: int, size: float, ramp: list[str]) -> None:
    for dx, tall, lean in ((-0.42, 0.5, -0.2), (0.44, 0.58, 0.22), (-0.18, 0.8, -0.08), (0.2, 0.72, 0.1), (0, 1, 0.02)):
        crystal(img, x + dx * size, foot, tall * size, max(size * 0.26, 4), lean * size, ramp)


def mirror(img: np.ndarray, x: int, y: int, foot: int, way: int, stone: list[str]) -> None:
    """A round mirror of polished bronze in a fork on a stone foot. `way` is the side it is turned to."""
    brass = RAMP["dark_brass"]
    slab(img, x - 11, foot - 7, 22, 8, stone)
    slab(img, x - 7, foot - 12, 14, 5, stone, 1)
    solid(img, PAPER.limb_mask([(x, foot - 12), (x, y + 16)], [5, 5]), brass)
    solid(img, PAPER.limb_mask([(x - 13, y), (x - 11, y + 11), (x, y + 17), (x + 11, y + 11), (x + 13, y)], [3, 3, 3.6, 3, 3]), brass)
    slant = (XX + 0.5 - x) * 0.72 + way * (YY + 0.5 - y) * 0.72, -way * (XX + 0.5 - x) * 0.72 + (YY + 0.5 - y) * 0.72
    rim, glass = np.hypot(slant[0] / 5.4, slant[1] / 14) < 1, np.hypot(slant[0] / 3.4, slant[1] / 11.6) < 1
    solid(img, rim, brass)
    pixel.paint(img, glass, AMBER[3])
    pixel.paint(img, glass & (np.abs(slant[1]) < 6), AMBER[4])
    for px, py in ((x - 13, y), (x + 13, y)):
        pixel.paint(img, pixel.disc(W, H, px + 0.5, py + 0.5, 2.6), brass[0])
        pixel.paint(img, pixel.disc(W, H, px + 0.5, py + 0.5, 1.8), brass[3])


def pod(img: np.ndarray, x: int, foot: int, opened: bool) -> None:
    """A seed pod as large as a barrel. The light has opened one of them."""
    ramp = [mix(a, b, 0.42) for a, b in zip(FERN, RAMP["coral_gold"] + ["#fff0b0"])]
    if opened:
        for side in (-1, 1):
            solid(img, PAPER.limb_mask([(x + side * 3, foot - 3), (x + side * 13, foot - 12), (x + side * 21, foot - 25)], [9, 11, 2]), ramp, 2)
        solid(img, ((XX + 0.5 - x) / 9) ** 2 + ((YY + 0.5 - foot + 13) / 10) ** 2 < 1, AMBER[:4], 2)
        pixel.grid(img, x - 5, foot - 20, ".ww..\nwww..\nww...", {"w": AMBER[4]})
    if not opened:
        t = np.clip((foot - YY) / 34.0, 0, 1)
        half = 14 * steady.sin(np.pi * steady.power(t, 0.55)) * (1 - 0.35 * t) + 0.8
        body = (np.abs(XX + 0.5 - x) < half) & (YY < foot) & (YY >= foot - 34)
        solid(img, body, ramp, 2)
        for at in (-0.45, 0.45):  # its two seams, through which it glows a little
            pixel.paint(img, body & (np.abs(XX + 0.5 - x - at * half) < 0.7) & (t < 0.86), AMBER[2] if at < 0 else AMBER[1])
            pixel.paint(img, body & (np.abs(XX - 0.5 - x - at * half) < 0.7) & (t < 0.86), ramp[1])
    for side in (-1, 1):  # the leaves at its foot
        solid(img, PAPER.limb_mask([(x + side * 2, foot - 1), (x + side * 11, foot - 4), (x + side * 18, foot - 12)], [6, 6, 1]), JUNGLE[:4])


def temple_right_hand() -> np.ndarray:
    """The hall of light: a beam falls in, a mirror turns it, and a crystal in the palm of the great hand passes it on."""
    rng = np.random.default_rng(361)
    img = pixel.new(W, H)
    dusk = "#33283a"
    wall = [mix(c, dusk, part) for c, part in zip(STONE, (0.6, 0.56, 0.52, 0.48, 0.42))]
    near = [mix(c, dusk, part) for c, part in zip(STONE, (0.3, 0.2, 0.14, 0.1, 0.05))]
    pale = [mix(c, "#ffe6ac", part) for c, part in zip(near, (0.0, 0.08, 0.2, 0.28, 0.4))]
    courses(img, YY < 122, rng, wall, (26, 13), 3, 5, None, 0.09)
    wash(img, YY < 18, dusk, 0.5)
    wash(img, (YY >= 18) & (YY < 31), dusk, 0.25)
    wash(img, np.abs(XX - 320) > 250, dusk, 0.35)
    # What the crystal lights: the wall around it, in two steps.
    row = (YY - 5) // 13 + 3
    shove = (XX - 3 + (row % 2) * 13) % 26, (YY - 5) % 13
    far = np.hypot((XX - shove[0] + 13 - 320) / 1.4, YY - shove[1] + 6 - 64)
    for reach, part in ((112, 0.05), (88, 0.06), (66, 0.09)):  # stone by stone
        wash(img, (far < reach) & (YY < 111), AMBER[2], part)
    # A frieze of suns and hands, high up, and a dado at the foot.
    pixel.paint(img, (YY >= 17) & (YY < 31), wall[2])
    pixel.paint(img, (YY == 16) | (YY == 31), wall[0])
    pixel.paint(img, YY == 17, wall[4])
    for i, x in enumerate(range(6, W, 19)):
        if abs(x + 4 - 320) > 46:
            sign(img, x, 19, ("sun", "hand")[i % 2], wall[0], wall[3])
    for x in range(-10, W, 26):
        slab(img, x, 111, 25, 11, [mix(a, b, 0.5) for a, b in zip(wall, near)], 1)
    # The hand in its field, with the crystal before its palm.
    pixel.paint(img, (np.abs(XX - 320) < 53) & (YY < 111), wall[0])
    pixel.paint(img, (np.abs(XX - 320) < 52) & (YY < 110), mix(wall[1], AMBER[1], 0.12))
    pixel.paint(img, (XX == 371) & (YY < 110) | (YY == 109) & (np.abs(XX - 320) < 52), wall[4])
    standing(img, lambda layer: open_hand(layer, 318, 76, 98, -3, 1, pale, pale[1], 60), dusk, 0.6, 6, 4, 110)
    # Niches with crystals, some of them lit.
    for x, ramp in ((120, CYAN), (72, AMBER), (520, AMBER), (570, CYAN)):
        niche(img, x, 92, 24, 42, near, wall[0])
        cluster(img, x, 91, 24, ramp)
        pixel.paint(img, (np.hypot(XX - x, YY - 76) < 21) & (np.hypot(XX - x, YY - 76) > 14) & ((XX + YY * 2) % 4 == 0), ramp[2])
    # The way of the light.
    for x in (212, 430):  # it comes in through one eye in the vault, and leaves by the other for the Left Hand
        slab(img, x - 17, -4, 34, 9, near)
        pixel.rect(img, x - 8, 0, 16, 6, "#fff8dc")
    beam(img, (212, 0), (212, 66), 3)
    beam(img, (212, 68), (430, 68), 3)
    beam(img, (430, 0), (430, 66), 3)
    for i in range(16):  # rays from the crystal
        a = i * np.pi / 8 + 0.2
        for k in range(22, 34 if i % 2 else 42):
            if k % (2 if k < 30 else 3) == 0:
                pixel.put(img, round(320 + steady.cos(a) * k), round(68 + steady.sin(a) * k), AMBER[3])
    gem = [AMBER[1], AMBER[2], AMBER[3], AMBER[4], "#ffffff"]
    for dx, tall, broad, lean in ((-10, 26, 9, -5), (11, 28, 9, 5), (0, 46, 15, 0)):
        crystal(img, 320 + dx, 90, tall, broad, lean, gem)
    solid(img, pixel.poly(W, H, [(304, 88), (336, 88), (331, 95), (309, 95)]), RAMP["dark_brass"])
    mirror(img, 212, 68, 128, 1, near)
    mirror(img, 430, 68, 128, -1, near)
    for x, y in ((236, 48), (262, 84), (384, 52), (404, 88), (222, 30), (196, 18), (352, 40)):  # dust in the light
        pixel.put(img, x, y, AMBER[4])
        pixel.put(img, x + 7, y + 5, AMBER[3])
    for x, names in ((166, ("sun", "wheel", "hand")), (480, ("hand", "sun", "wheel")), (8, ("wheel", "sun")), (632, ("sun", "hand"))):
        pillar(img, x, 26, 126, near, names, rng, False, 0.0)
    # The floor: pale and dry, with threads of brass, and light under the beam.
    floor = ["#6b6660", "#938c80", "#a8a192", "#bab39f", "#d4cdb4"]
    light = 1.1 - np.hypot((XX - 320) / 300.0, (YY - 164) / 80.0)
    ground = YY >= 122
    paving(img, ground, rng, floor, light, GROUND_Y, 0.74)
    e = np.hypot((XX + 0.5 - 320) / 238.0, (YY + 0.5 - 178) / 43.0)
    ang = np.degrees(steady.arctan2((YY + 0.5 - 178) / 43.0, (XX + 0.5 - 320) / 238.0))
    worn = noise(rng, XX / 15.0, YY / 7.0) < 0.42
    gold = mix(floor[1], RAMP["dark_brass"][2], 0.35)
    thin = np.where(np.abs(steady.sin(np.radians(ang))) > 0.35, 0.017, 0.008)
    pixel.paint(img, ground & worn & ((np.abs(e - 1) < thin) | (np.abs(e - 0.9) < thin * 0.7)), gold)
    pixel.paint(img, ground & (e > 1.04) & (e < 1.2) & (np.abs((ang + 7.5) % 15 - 7.5) < (1.2 - e) * 22), gold)
    for x in (320,):
        glow = np.hypot((XX - x) / 64.0, (YY - 133) / 9.0)
        pixel.paint(img, ground & (glow < 1) & ((XX + YY) % 2 == 0), mix(floor[3], AMBER[3], 0.5))
        pixel.paint(img, ground & (glow < 0.62), mix(floor[3], AMBER[3], 0.4))
    for x in (212, 430):
        slab(img, x - 11, 121, 22, 8, near)
    pod(img, 248, 130, False)
    pod(img, 466, 131, True)
    pod(img, 560, 132, False)
    pod(img, 94, 132, False)
    for x, y, size, ramp in ((26, 134, 26, AMBER), (612, 134, 26, AMBER), (40, 236, 32, CYAN), (606, 236, 32, AMBER), (74, 240, 20, CYAN), (570, 240, 20, AMBER)):
        cluster(img, x, y, size, ramp)
    for x, y, w, h in ((128, 124, 17, 9), (140, 131, 13, 6), (520, 126, 16, 8)):
        slab(img, x, y, w, h, near)
    return fit(img)


# The Tide-Well -------------------------------------------------------------------------------------

ASLEEP = ["#3e2524", "#7e4a2a", "#a96c33", "#cb9448", "#f0cb84"]


def amber_core(f: Rig, ramp: list[str]) -> np.ndarray:
    """A lump of amber as tall as a person, broken on all sides, with a fern leaf in it that is older than the temple."""
    rim = [(49, 1), (61, 6), (71, 19), (75, 37), (70, 54), (58, 65), (42, 66), (28, 57), (21, 40), (25, 21), (36, 6)]
    crown, waist, keel = [(38, 14), (52, 11), (62, 20)], [(30, 34), (46, 30), (64, 36)], [(38, 54), (58, 55)]
    whole = pixel.poly(96, 96, rim)
    img = pixel.new(96, 96)
    pixel.paint(img, whole, ramp[2])
    for points, tone in (([rim[9], rim[10], crown[0], waist[0], rim[8]], 3), ([rim[10], rim[0], crown[1], crown[0]], 4), ([rim[0], rim[1], crown[2], crown[1]], 3), ([crown[0], crown[1], waist[1], waist[0]], 3),
                         ([rim[1], rim[2], rim[3], waist[2], crown[2]], 1), ([rim[3], rim[4], rim[5], keel[1], waist[2]], 1), ([rim[5], rim[6], keel[0], keel[1]], 0), ([rim[7], rim[8], waist[0], keel[0]], 2), ([rim[6], rim[7], keel[0]], 1)):
        pixel.paint(img, whole & pixel.poly(96, 96, points), ramp[tone] if tone else mix(ramp[0], ramp[1], 0.6))
    edges = [(rim[10], crown[0]), (crown[0], crown[1]), (crown[1], crown[2]), (crown[0], waist[0]), (crown[1], waist[1]), (crown[2], waist[2]), (waist[0], waist[1]), (waist[1], waist[2]), (waist[0], keel[0]), (waist[2], keel[1]), (keel[0], keel[1])]
    for a, b in edges:
        pixel.paint(img, f.stroke(a, b) & whole, ramp[4] if a[0] + a[1] < 74 else mix(ramp[2], ramp[3], 0.6))
    for i in range(9):  # the leaf inside, above the collar
        x, y = 50 + i // 4, 27 - i * 2
        pixel.rect(img, x, y - 1, 1, 2, ramp[0])
        for k in range(1, (5, 5, 6, 5, 5, 4, 3, 2, 1)[i]):
            pixel.put(img, x - k, y - k // 2, ramp[1])
            pixel.put(img, x + k, y - k // 2, ramp[0])
    return pixel.inner_line(img, {pixel.rgb(c): ramp[0] for c in ramp + [mix(ramp[0], ramp[1], 0.6), mix(ramp[2], ramp[3], 0.6)]})


def temple_well() -> np.ndarray:
    """The round hall under the temple. The Amber Core sits dark in its well on the right, with the siphon at it.
    The left half is quiet and darker: there stands the Idol."""
    rng = np.random.default_rng(371)
    img = pixel.new(W, H)
    dusk, cx = "#2a2030", 424
    built = [mix(c, dusk, part) for c, part in zip(STONE, (0.5, 0.42, 0.36, 0.32, 0.26))]
    dark = [mix(c, dusk, part) for c, part in zip(STONE, (0.8, 0.76, 0.73, 0.71, 0.68))]
    out = (XX - 330) / 330.0
    foot = np.round(116 + 17 * out ** 2).astype(int)
    lift = foot - 116
    row_y = YY - lift
    # The wall, stone by stone. It is lit around the well, and dark behind the Idol.
    glow = 1.5 - np.hypot((XX - cx) / 150.0, (YY - 70) / 74.0)
    h, w = 13, 25
    row = row_y // h + 6
    col = (XX + (row % 2) * 12) // w
    pick = rng.random((40, 40))[row % 40, col % 40]
    inx, iny = (XX + (row % 2) * 12) % w, row_y % h
    level = glow[np.clip(YY - iny + 6, 0, H - 1), np.clip(XX - inx + 12, 0, W - 1)] + pick * 0.25
    for least, ramp in ((-9, dark), (0.35, [mix(a, b, 0.4) for a, b in zip(dark, built)]), (0.85, [mix(a, b, 0.8) for a, b in zip(dark, built)])):
        here = (YY < foot) & (level >= least)
        pixel.paint(img, here, ramp[2])
        pixel.paint(img, here & (pick < 0.2), mix(ramp[1], ramp[2], 0.5))
        pixel.paint(img, here & ((iny == 0) | (inx == 0)), ramp[3])
        pixel.paint(img, here & ((iny == h - 1) | (inx == w - 1)), ramp[1])
    # Two bands run round the room, bent like it, the upper one with signs.
    for top, tall in ((22, 15), (104, 12)):
        here = (row_y >= top) & (row_y < top + tall)
        bright = here & (glow > 0.5)
        pixel.paint(img, here, mix(dark[2], built[2], 0.3))
        pixel.paint(img, bright, mix(dark[2], built[2], 0.85))
        pixel.paint(img, here & (row_y == top), mix(dark[3], built[4], 0.45))
        pixel.paint(img, here & (row_y == top + tall - 1), dark[0])
        pixel.paint(img, (row_y == top + tall) | (row_y == top - 1), dark[0])
        pixel.paint(img, here & (XX % 34 == 0), dark[0])
    for i, x in enumerate(range(12, W, 34)):
        name = ("hand", "sun", "leaf", "wave", "wheel")[i % 5]
        y = 25 + int(lift[0, min(x + 5, W - 1)])
        on = abs(x - cx) < 140
        sign(img, x + 2, y, name, dark[0], mix(dark[3], built[3], 0.6 if on else 0.2))
    # Behind the well two great halves of a sun are cut into the wall.
    sun = [dark[0], mix(dark[1], AMBER[0], 0.35), mix(built[1], AMBER[0], 0.45), mix(built[2], AMBER[1], 0.3)]
    solid(img, np.hypot(XX + 0.5 - cx, YY + 0.5 - 62) < 57, [dark[0], dark[1], mix(dark[1], built[1], 0.6), built[2]], 2)
    broken_sun(img, cx, 62, 33, 10, sun)
    # A shaft from the oculus falls on the well.
    beam_ = shaft(330, 46, 0.55, 0.25, 0, 118)
    wash(img, beam_, "#ffe2a0", 0.15)
    wash(img, shaft(344, 20, 0.6, 0.12, 0, 118), "#ffe2a0", 0.13)
    # The floor, darker on the Idol's side.
    ground = YY >= foot
    tones = ["#443e48", "#645c62", "#7a7073", "#8f8482", "#aea294"]
    light = 1.0 - np.hypot((XX - 384) / 270.0, (YY - 164) / 84.0) - 0.22 * (XX < 300)
    paving(img, ground, rng, tones, light, GROUND_Y - 4, 0.72)
    e = np.hypot((XX + 0.5 - 330) / 262.0, (YY + 0.5 - 180) / 48.0)
    ang = np.degrees(steady.arctan2((YY + 0.5 - 180) / 48.0, (XX + 0.5 - 330) / 262.0))
    worn = noise(rng, XX / 15.0, YY / 7.0) < 0.42
    thin = np.where(np.abs(steady.sin(np.radians(ang))) > 0.35, 0.016, 0.008)
    ring = (np.abs(e - 1) < thin) | (np.abs(e - 0.9) < thin * 0.7) | (e > 0.92) & (e < 0.98) & (np.abs((ang + 7.5) % 15 - 7.5) < 0.8)
    pixel.paint(img, ground & ring & worn, mix(tones[1], AMBER[1], 0.16))
    pixel.paint(img, ground & (YY < foot + 3), dark[0])
    pixel.paint(img, ground & (YY >= foot + 3) & (YY < foot + 7) & ((XX + YY) % 2 == 0), dark[0])
    # The pool: thick golden water that has gone dull, still warm at the rim of the well.
    def pool(rx: float, ry: float) -> np.ndarray:
        return np.hypot((XX + 0.5 - cx) / rx, (YY + 0.5 - 124) / ry) < 1

    amber = [mix(c, dusk, part) for c, part in zip(AMBER, (0.35, 0.3, 0.26, 0.2, 0.1))]
    pixel.paint(img, pool(101, 15), dark[0])
    pixel.paint(img, pool(100, 14), built[3])
    pixel.paint(img, pool(100, 14) & ~pixel.shift(pool(100, 14), 0, 1), built[4])
    pixel.paint(img, pool(96, 12), dark[0])
    pixel.paint(img, pool(95, 11) & pixel.shift(pool(95, 11), 0, 2), amber[1])
    pixel.paint(img, pool(74, 8), mix(amber[1], amber[2], 0.45))
    pixel.paint(img, pool(52, 6), amber[2])
    for _ in range(46):
        x, y, n = int(rng.integers(cx - 90, cx + 84)), int(rng.integers(115, 134)), int(rng.integers(3, 11))
        pixel.paint(img, pool(92, 10) & (YY == y) & (XX >= x) & (XX < x + n), amber[3] if rng.random() < 0.6 else amber[4])
    # The well, the core in it, and the siphon.
    f = Rig(96, 96)
    base = pixel.new(96, 96)
    drum = np.zeros((96, 96), bool)
    yy, xx = np.mgrid[0:96, 0:96]
    for y in range(66, 82):
        drum |= ((xx + 0.5 - 48) / 33) ** 2 + ((yy + 0.5 - y) / 7.5) ** 2 < 1
    lid = ((xx + 0.5 - 48) / 33) ** 2 + ((yy + 0.5 - 66) / 7.5) ** 2 < 1
    warm = [mix(c, AMBER[2], 0.12) for c in near_well(STONE)]
    pixel.paint(base, drum, warm[2])
    pixel.paint(base, drum & (xx > 60), mix(warm[1], warm[2], 0.5))
    pixel.paint(base, drum & (xx > 72), warm[1])
    pixel.paint(base, lid, warm[4])
    pixel.paint(base, ((xx + 0.5 - 48) / 30) ** 2 + ((yy + 0.5 - 66.6) / 5.6) ** 2 < 1, warm[1])
    pixel.paint(base, ((xx + 0.5 - 48) / 28) ** 2 + ((yy + 0.5 - 67) / 4.6) ** 2 < 1, amber[1])
    for x, name in ((18, "wave"), (31, "leaf"), (44, "hand"), (57, "sun"), (69, "wave")):
        y = 74 + round(4.5 * float(np.sqrt(max(0.0, 1 - ((x + 4 - 48) / 33.0) ** 2)))) - 4
        rows = SIGNS[name].split("\n")
        for dy, line in enumerate(rows):
            for dx, c in enumerate(line):
                if c == "x" and drum[min(y + dy, 95), min(x + dx, 95)]:
                    pixel.put(base, x + dx, y + dy, warm[0] if x < 60 else dark[0])
    layers = [pixel.inner_line(base, {pixel.rgb(c): dark[0] for c in warm}), amber_core(f, ASLEEP)] + cave.siphon(f, 0)
    pixel.over(img, pixel.stack(layers, palette.LINE_OF), cx - 48, 39)
    foam = np.hypot((XX + 0.5 - cx) / 37.0, (YY + 0.5 - 121) / 9.0)
    here = (foam < 1) & (YY > 121) & (foam > 0.86) & ((XX + YY * 2) % 5 < 3)
    pixel.paint(img, here, amber[4])
    for x, y, n in ((398, 131, 8), (432, 132, 10), (452, 130, 6)):
        pixel.rect(img, x, y, n, 1, RAMP["red"][2])
    # Two niches with amber lights, a pillar on each side, roots through the vault.
    for x in (538, 590):
        niche(img, x, 96 + int(lift[0, x]), 22, 38, built, dark[0])
        cluster(img, x, 95 + int(lift[0, x]), 20, [mix(c, dusk, 0.15) for c in AMBER])
    for x in (40, 92):
        niche(img, x, 98 + int(lift[0, x]), 22, 38, [mix(a, b, 0.5) for a, b in zip(dark, built)], dark[0])
        cluster(img, x, 97 + int(lift[0, x]), 18, [mix(c, dusk, 0.45) for c in AMBER])
    wood = [mix(c, dusk, 0.5) for c in BARK]
    for points, widths in (([(150, -6), (142, 14), (152, 32), (146, 46)], [15, 11, 7, 2]), ([(232, -6), (240, 10), (230, 24)], [12, 8, 2]), ([(306, -6), (300, 12), (308, 28), (304, 38)], [12, 8, 5, 2]),
                           ([(508, -6), (500, 18), (512, 44), (506, 62)], [17, 12, 8, 2]), ([(636, -6), (622, 30), (630, 70), (618, 118)], [24, 18, 13, 9]), ([(4, -6), (18, 34), (8, 76), (20, 122)], [24, 18, 13, 9]), ([(202, -6), (196, 6)], [9, 3])):
        root = PAPER.limb_mask(*smooth(points, widths))
        solid(img, root, wood, 2)
        pixel.paint(img, root & (noise(rng, XX / 2.6, YY / 14.0) > 0.4), wood[1])
    leaf = [mix(c, dusk, 0.42) for c in FERN]
    for x, y, long in ((174, 0, 22), (262, 0, 15), (278, 0, 24), (352, 0, 12), (470, 0, 18), (486, 0, 30), (534, 0, 24), (566, 0, 34), (120, 0, 26), (70, 0, 34)):
        vine(img, x, y, long, leaf, rng)
    for x, y, size in ((112, 131, 15), (546, 133, 16), (580, 135, 20), (62, 134, 18)):
        fern_bush(img, x, y, size, [mix(c, dusk, 0.3) for c in FERN], rng, 7, size > 12)
    for x, y, size, part in ((30, 236, 30, 0.3), (66, 240, 19, 0.3), (612, 236, 34, 0.0), (574, 240, 21, 0.0)):
        cluster(img, x, y, size, [mix(c, dusk, part) for c in AMBER])
    d = np.hypot((XX - 330) / 350.0, (YY - 150) / 104.0)
    wash(img, (YY > 150) & ((d > 1.0) | (d > 0.93) & ((XX + YY) % 2 == 0)), dusk, 0.3)
    return fit(img)


def near_well(ramp: list[str]) -> list[str]:
    return [mix(c, "#2a2030", part) for c, part in zip(ramp, (0.4, 0.22, 0.14, 0.1, 0.04))]


SCENES = {"temple_steps": temple_steps, "temple_left_hand": temple_left_hand, "temple_right_hand": temple_right_hand, "temple_well": temple_well}


def main() -> None:
    """Without arguments it draws all four. A name draws only that one, while working on it."""
    for name in sys.argv[1:] or SCENES:
        img = SCENES[name]()
        pixel.save(img, f"backgrounds/{name}.png")
        print(f"{name}:", len(np.unique(img.reshape(-1, 4), axis=0)), "colors")


if __name__ == "__main__":
    main()
