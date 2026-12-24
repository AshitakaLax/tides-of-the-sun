"""Draws the battle backgrounds of the Temple of Two Hands, 640x240: the forecourt, the Left Hand with its
water, the Right Hand with its light, and the Tide-Well.

As in `make_backgrounds.py` the ground starts at y = 120 and is calm from y = 140 to 225, and the middle
320 pixels hold the one thing that names the place. All carvings are made up for the Tidewrights:
open hands, waves, suns, wheels and leaves.
"""

from __future__ import annotations

import sys

import numpy as np

import pixel
import steady
from make_backgrounds import GROUND_Y, XX, YY, noise
from make_picture_ship_deck import fit
from mistwood_scenery import (AMBER, BARK, CYAN, FERN, JUNGLE, MIST, MOSSY, STONE, WET, cable, courses, fall, fern_bush, foliage, gardener,
                              inlay, mix, mossy, open_hand, orchid, paving, shaft, sign, slab, solid, standing, trunk, veil, vine, wash)
from scenery import H, W, bands, cumulus, ridge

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


SCENES = {"temple_steps": temple_steps}


def main() -> None:
    """Without arguments it draws all four. A name draws only that one, while working on it."""
    for name in sys.argv[1:] or SCENES:
        img = SCENES[name]()
        pixel.save(img, f"backgrounds/{name}.png")
        print(f"{name}:", len(np.unique(img.reshape(-1, 4), axis=0)), "colors")


if __name__ == "__main__":
    main()
