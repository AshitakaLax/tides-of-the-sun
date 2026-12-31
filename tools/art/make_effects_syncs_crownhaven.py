"""The Sea-Sync of Levi and Jen: Royal Anchor. He swings, she stops the clock a hand's breadth above the enemy.

The whole screen, 640x240: enemies near x = 180 to 290, the party near x = 350 to 460, all with their feet between
y = 145 and 170. Below that lies the menu. Frames 1 and 2 are the held breath: nothing in them moves but one hand of the clock.
"""

from __future__ import annotations

import json
import math

import numpy as np

import crownhaven_magic as magic
import pixel
import steady
from crownhaven_magic import at, clock_hand, diagram, dial, oval
from effects import FX, drop, light, mote, puff, stone, swell
from make_effects_crownhaven import BIG_X, BIG_Y, crack
from make_effects_mistwood import FIELD, H, W, big_disc, field
from make_effects_port_brass import along
from make_effects_syncs_mistwood import small
from palette import RAMPS
from rig import Point

SPOT = (238, 160)  # where it comes down
GRIP = (352, 68)  # where his hands are, or would be if he were as large as that
LONG = 96  # the head of the hammer

# What hangs in the air while the clock stands: position, kind, size.
HANGING = tuple((x, y, k) for k, (x, y) in enumerate(((150, 130), (166, 104), (182, 140), (196, 118), (268, 126), (286, 108), (300, 138), (318, 122), (214, 146), (252, 150), (136, 152), (330, 148),
                                                       (174, 158), (292, 160))))


def swung(turn: float) -> Point:
    """The middle of the hammer's head when its handle is turned that far around his hands. 0 is level, 40 is raised."""
    x, y = at(*GRIP, 1.19 * LONG, 180 + turn)
    return x, y


def big_hammer(img: np.ndarray, turn: float, glow: int = 1) -> None:
    """Iron, brass and rope, as in his hands, but as large as a boat, with a thin edge of light around it."""
    art = magic.hammer(LONG, turn, glow)
    x, y = swung(turn)
    layer = field()
    magic.lay_middle(layer, art, x, y)
    solid = layer[..., 3] > 0
    pixel.paint(img, pixel.grow(pixel.grow(solid)) & ~solid, FX["cell"][2])
    pixel.paint(img, pixel.grow(solid) & ~solid, FX["cell"][4])
    pixel.over(img, layer)


def swing(img: np.ndarray, first: float, last: float, broken: bool = False) -> None:
    """The way that its lower end has come."""
    for r, wide in ((1.19 * LONG + 34, 7), (1.19 * LONG + 6, 10), (1.19 * LONG - 22, 5)):
        path = [at(*GRIP, r, 180 + first + (last - first) * t) for t in along(0, 1, 30)]
        mask = FIELD.limb_mask(path, [0.8 + wide * swell(t, 0.85) for t in along(0, 1, 30)])
        if broken:
            mask &= (BIG_X + BIG_Y) % 6 < 2
        light(img, mask, "cell", rim=not broken, heart=2 if not broken else 0)


def star_ring(img: np.ndarray, front: bool, shut: float = 0) -> None:
    """Eight of her diagrams on a tilted ring around the hammer. `front` draws the near half. `shut` 0 to 1 breaks them."""
    cx, cy, rx, ry = 238, 72, 100, 41
    for k in range(8):
        a = 22.5 + 45 * k
        if (steady.sin(math.radians(a)) > 0) != front:
            continue
        x, y = at(cx, cy, rx, a, ry / rx)
        r = 17 if front else 13
        one = field()
        wire_ring = oval(one, x, y, r + 2.4, r + 2.4, 1.2)
        pixel.paint(one, pixel.shift(wire_ring, 0, 1) & ~wire_ring, FX["chart"][1])
        pixel.paint(one, wire_ring, FX["chart"][3])
        diagram(one, x, y, r, k * 17, thin=True)
        pixel.paint(one, big_disc(x, y, 1.6), "#ffffff")
        if shut:
            one[(BIG_X * 3 + BIG_Y) % 7 >= 7 * (1 - shut)] = 0
        pixel.over(img, one)


def standing_clock(img: np.ndarray, tick: int) -> None:
    """The face of the clock on the ground under them all, and its two hands."""
    x, y = SPOT[0], SPOT[1] + 2
    face = big_disc(x, y, 100, 19)
    pixel.paint(img, face & ((BIG_X + BIG_Y) % 2 == 0) & (BIG_Y % 2 == 0), FX["hour"][1])
    dial(img, x, y, 100, 19, "hour", 12, 0, 2.4, 0.12)
    light(img, oval(img, x, y, 70, 13, 1.6, 0, None, 24, 0.6), "hour", rim=False, heart=0)
    clock_hand(img, x, y, 62, 11.6, 200, 4, "hour")
    clock_hand(img, x, y, 86, 16, 318 + 30 * tick, 4, "chart")
    light(img, big_disc(x, y, 5, 2.4), "chart", heart=1)


def crown_and_anchor(img: np.ndarray, x: float, y: float, high: float, share: float = 1.0) -> None:
    """The sign on every sail of the atoll, in light: an anchor that wears a crown. `share` is how much of it is left."""
    mask = magic.anchor_mask(img, x, y, high)
    top = y - high * 1.04
    k = high / 110
    points = [(-20, 0), (-25, -19), (-12, -10), (0, -26), (12, -10), (25, -19), (20, 0)]
    crown = pixel.poly(W, H, [(x + px * k, top + py * k) for px, py in points])
    for px, py in ((-25, -21), (0, -28), (25, -21)):
        crown |= big_disc(x + px * k, top + py * k, 3.4 * k)
    crown &= ~(np.abs(BIG_Y + 0.5 - (top - 4 * k)) < 0.9)
    if share < 1:
        keep = (BIG_X * 2 + BIG_Y) % 7 < 7 * share
        light(img, mask & keep, "cell", rim=False, heart=0)
        light(img, crown & keep, "chart", rim=False, heart=0)
        return
    light(img, mask, "cell")
    light(img, crown, "chart")


def torn_ground(img: np.ndarray, deep: float) -> None:
    """The hole, with slabs that lean outward all around it."""
    rock = RAMPS["rock"]
    x, y = SPOT
    hole = big_disc(x, y + 2, 62, 11)
    pixel.paint(img, hole, rock[0])
    pixel.paint(img, big_disc(x, y + 1, 44, 6.4), FX["cell"][1])
    pixel.paint(img, big_disc(x, y + 1, 30, 4), FX["cell"][2])
    slabs = sorted((at(x, y + 1, 68, a, 0.17) + (a,) for a in range(8, 368, 24)), key=lambda one: one[1])
    for px, py, a in slabs:
        out = 1 if px > x else -1
        up = deep * (0.7 + 0.3 * steady.sin(a * 1.7))
        shape = pixel.poly(W, H, [(px - 9, py + 3), (px - 7 + out * up * 0.5, py - up), (px + 7 + out * up * 0.5, py - up * 0.86), (px + 9, py + 4)])
        pixel.paint(img, pixel.grow(shape) & ~shape, rock[0])
        pixel.paint(img, shape, rock[2] if out > 0 else rock[3])
        pixel.paint(img, shape & ~pixel.shift(shape, 0, 2), rock[4])
        pixel.paint(img, shape & ~pixel.shift(shape, 0, -3), rock[1])


def hang(img: np.ndarray) -> None:
    """Drops and stones that were on their way, and have been asked to wait."""
    for x, y, k in HANGING:
        if k % 3 == 0:
            small(img, x, y, stone, k)
        else:
            drop(img, x, y, 1 + k % 4, "cell")


def royal_anchor() -> list[np.ndarray]:
    """He has never missed, and she has never been late. For one beat it is very quiet."""
    out = []
    x, y = SPOT
    for i in range(6):
        img = field()
        if i == 0:  # down it comes
            light(img, oval(img, x, y + 1, 56, 11, 2.4), "cell", heart=1)
            swing(img, 74, 26)
            big_hammer(img, 24)
            for k, (px, py) in enumerate(((150, 160), (176, 168), (300, 168), (322, 160))):
                small(img, px, py, puff, 4)
        if i in (1, 2):  # and stops
            standing_clock(img, i - 1)
            star_ring(img, False)
            swing(img, 40, 8, True)
            hang(img)
            big_hammer(img, 5, 1)
            star_ring(img, True)
        if i == 3:  # and time lets go
            torn_ground(img, 15)
            whole = magic.star_shape(img, x, y - 18, 128, 46, 15, -90, 0.86, 0.4) & (BIG_Y < y + 6) & (BIG_X < 336)
            light(img, whole, "hit")
            light(img, magic.star_shape(img, x, y - 18, 84, 30, 11, -80, 0.86, 0.4) & (BIG_Y < y + 6), "cell")
            light(img, oval(img, x, y + 2, 104, 18, 4) & (BIG_Y > y), "cell", heart=1)
            star_ring(img, False, 0.6)
            big_hammer(img, -21, 2)
            for px, py, k in HANGING:  # everything that waited goes on, all at once
                fx, fy = x + (px - x) * 1.24, y - 20 + (py - y + 20) * 1.6 - 14
                if fx > 332:
                    continue
                if k % 3 == 0:
                    small(img, fx, fy, stone, k)
                else:
                    drop(img, fx, fy, 2 + k % 3, "cell")
        if i == 4:  # what stands there is the sign of the house, in light
            torn_ground(img, 12)
            light(img, oval(img, x, y + 2, 112, 20, 2.4) & (BIG_Y > y - 4), "cell", heart=1)
            crown_and_anchor(img, x, y + 4, 112)
            for k in range(12):  # a wreath of spray around its foot
                a = 200 + k * 12.7
                px, py = at(x, y, 66 + k % 3 * 9, a, 0.6)
                drop(img, px, py, 2 + k % 3, "cell")
            for s in (-1, 1):
                for k in range(3):
                    small(img, x + s * (60 + k * 13), y + 6 - k * 4, puff, 7 - k)
            for px, py in ((168, 44), (306, 50), (188, 80), (292, 88)):
                mote(img, px, py, 3, "chart")
        if i == 5:
            crown_and_anchor(img, x, y + 4, 112, 0.3)
            for k, (px, py) in enumerate(((196, 162), (222, 168), (252, 167), (280, 161), (238, 156))):
                small(img, px, py, crack, k)
            for k, (px, py) in enumerate(((176, 160), (300, 161), (212, 172), (270, 172))):
                small(img, px, py - 4, puff, 4 - k % 2)
            for k in range(16):
                px, py = at(x, 86, 40 + (k * 23) % 62, k * 137.5, 0.8)
                mote(img, px, py, k % 3, "cell" if k % 2 else "chart")
        out.append(img)
    return out


EFFECTS = {"royal_anchor": royal_anchor}


def main() -> None:
    for name, draw in EFFECTS.items():
        frames = draw()
        pixel.save(pixel.sheet([frames], len(frames)), f"effects/{name}.png")
        (pixel.ASSETS / f"effects/{name}.json").write_text(json.dumps({"frame": [W, H]}) + "\n")


if __name__ == "__main__":
    main()
