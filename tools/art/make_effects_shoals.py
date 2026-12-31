"""Effects of the abilities learned on the Starlight Shoals, two of Admiral Varek's, the Pearl Core waking, and a wall
of Static.

Whole-screen effects are 640x240: enemies near x = 180 to 290, the party near x = 350 to 460, all of them with their
feet between y = 145 and 167. The faces of the party are between y = 99 and 145, and nothing solid passes there.
Red light belongs to Varek alone.
"""

from __future__ import annotations

import json
import math

import numpy as np

import pixel
import steady
from crownhaven_magic import at, clock_hand, dial, sweep
from effects import C, FEET, FX, RIG, S, arc, burst, disc, drop, flat, frame, light, mote, ribbon, ring, shrink, spokes, streak, swell
from make_effects_abilities import ROWS
from make_effects_port_brass import COLS, along
from make_effects_status import picture
from palette import RAMPS
from rig import Point

FX["rain"] = RAMPS["kind_rain"]
FX["dawn"] = RAMPS["dawn_rose"]
FX["vow"] = RAMPS["royal_vow"]
FX["pearl"] = RAMPS["pearl_glow"]
FX["violet"] = RAMPS["star_violet"]
FX["lantern"] = RAMPS["star_lantern"]

BOARD = (ROWS + COLS) % 2 == 0  # every other pixel, for what is on its way out


# Ellie: rain ---------------------------------------------------------------------------------------


def cloud(img: np.ndarray, lumps: list[tuple[float, float, float]], low: float) -> None:
    """A small warm cloud with the sun on its back and a flat belly at `low`."""
    mask = np.zeros((S, S), bool)
    for x, y, r in lumps:
        mask |= disc(x, y, r)
    mask &= ROWS + 0.5 < low
    flat(img, pixel.grow(mask) & ~mask, FX["rain"][1])
    flat(img, mask, FX["dawn"][4])
    flat(img, mask & ~pixel.shift(mask, 0, -2), FX["rain"][2])
    flat(img, mask & pixel.shift(mask, 0, -2) & ~pixel.shift(mask, 0, -3), FX["rain"][3])
    flat(img, mask & ~pixel.shift(mask, 1, 1), FX["lantern"][2])


# What was sticking to them: smears of mud and of bad dreams. x, y, how wide, and the length of their drips.
GRIME = ((21, 30, 4, (3, 6, 2), "dream"), (43, 28, 3.4, (5, 2, 4), "static"), (26, 42, 4, (2, 5, 3), "static"),
         (39, 41, 4.4, (4, 7, 3), "dream"), (33, 34, 2.6, (4, 2, 3), "dream"))


def grime(img: np.ndarray, down: float, wet: float, left: float) -> None:
    for k, (x, y, wide, drips, kind) in enumerate(GRIME):
        y = y + down * (1 + 0.25 * (k % 3))
        mask = ((COLS - x) / wide) ** 2 + ((ROWS - y) / (2.2 * left)) ** 2 <= 1
        for n, long in enumerate(drips):
            px = x + (n - 1) * wide * 0.62
            mask |= (abs(COLS - px) < 0.8) & (ROWS >= y) & (ROWS <= y + 1 + long * wet)
        mask &= ROWS <= FEET
        flat(img, mask, FX[kind][2])
        flat(img, mask & ~pixel.shift(mask, 0, -1), FX[kind][1])
        flat(img, mask & ~pixel.shift(mask, 0, 1), FX[kind][3])


def rainbow(img: np.ndarray, first: float, last: float, keep: float = 1.0) -> None:
    """Four bands over a head, never over a face."""
    for k, shade in enumerate((RAMPS["star_coral"][2], FX["lantern"][2], RAMPS["polyp_teal"][3], FX["violet"][2])):
        band = arc(C, 37, 36 - 2 * k, 35 - 2 * k, first, last, 3, 0.5)
        if keep < 1:
            band &= (ROWS * 2 + COLS) % 7 < 7 * keep
        flat(img, band, shade)


def cleansing_rain() -> list[np.ndarray]:
    """Rain as warm as a bath. Whatever stuck to them runs down, and is not missed."""
    out = []
    columns = (4, 10, 16, 22, 42, 48, 54, 60, 29, 36)
    for i in range(8):
        img = frame()
        if i < 5:
            grime(img, (0, 0, 4, 10, 17)[i], (0, 0.5, 1, 1.4, 0.6)[i], (1, 1, 1, 0.8, 0.45)[i])
        if 1 <= i <= 4:
            for k, x in enumerate(columns):  # round heavy drops, and the last two only below the face
                y = (k * 17 + i * 21) % 52 + 8
                if x in (29, 36) and y < 34:
                    continue
                if i == 1 and y > 34 or i == 4 and y < 30:
                    continue
                light(img, streak((x + 1.6, y - 9), (x, y), 3.4, 0.8), "rain", heart=2)
        if 2 <= i <= 5:  # it dances on the ground
            r = (12, 17, 21, 24)[i - 2]
            light(img, ring(C, FEET + 1, r, r * 0.26, 2.4 if i < 5 else 1.6), "rain", heart=1, rim=i < 5)
            for k in range(6):
                x, y = at(C, FEET, r * 0.82, 20 + 62 * k + i * 25, 0.26)
                if y > FEET - 5:
                    drop(img, x, y - (2, 5, 4, 2)[i - 2], (1, 2, 3, 1)[i - 2] - k % 2, "rain")
        if i < 5:
            grow = (0.55, 0.9, 1, 1, 0.72)[i]
            cloud(img, [(C - 13 * grow, 8, 4.6 * grow), (C - 5 * grow, 6.2, 5.6 * grow), (C + 4 * grow, 7, 5.6 * grow), (C + 12 * grow, 8.6, 4.4 * grow)], 10)
        if i == 5:
            rainbow(img, 196, 300)
        if i == 6:
            rainbow(img, 196, 344)
        if i == 7:
            rainbow(img, 230, 344, 0.45)
        if i >= 5:  # clean, and a little proud of it
            for k, (x, y) in enumerate(((13, 40), (50, 34), (20, 52), (45, 50), (9, 27), (56, 46))):
                if (k + i) % 3 or i == 6:
                    mote(img, x, y - (i - 5) * 3, (2, 1, 0)[i - 5] if k % 2 else 1 - (i == 7), "rain" if k % 2 else "lantern")
        out.append(img)
    return out


# Levi: a promise -----------------------------------------------------------------------------------


CREST = """
ggggggggggggggg
gbbbbbbabbbbbcg
gbbbbbawabbbbcg
gbbbwwwwwwwbbcg
gbbbbbbwbbbbbcg
gbbabbbwbbbabcg
gbwwwbbwbbwwwcg
gbbwbbbwbbbwbcg
.gbwwbbwbbwwcg.
.gbbwwwwwwwbcg.
..gbbbwwwbbcg..
...gbbbwbbcg...
....ggbbcgg....
......ggg......
"""
CREST_INK = {"g": RAMPS["brass"][3], "b": FX["vow"][1], "c": FX["vow"][0], "w": "#ffffff", "a": FX["vow"][3]}
CREST_SMALL = """
ggggggggg
gbbbwbbcg
gbbwwwbcg
gbbbwbbcg
gbwbwbwcg
.gbwwwcg.
..gbwcg..
...ggg...
"""


def crest(img: np.ndarray, x: float, y: float, small: bool = False) -> None:
    picture(img, CREST_SMALL if small else CREST, CREST_INK, x, y)


def princes_vow() -> list[np.ndarray]:
    """No crowd, no pose. He says it once, quietly: while I stand, you stand."""
    out = []
    edge = [(25, 1), (39, 1), (39, 8), (37, 11), (C, 14), (27, 11), (25, 8), (25, 1)]
    for i in range(8):
        img = frame()
        if i < 7:  # the ground under them is his word
            r = (8, 16, 22, 23, 23, 23, 24)[i]
            if i < 6:
                light(img, ring(C, FEET, r, r * 0.27, 2.6), "vow", heart=1)
                light(img, ring(C, FEET, r - 4, (r - 4) * 0.27, 1.4), "gold", rim=False, heart=0)
            else:
                light(img, ring(C, FEET, r, r * 0.27, 1.4, 10, 0.55), "vow", rim=False, heart=0)
        if i == 1:  # a line of gold begins the shield
            for a, b in zip(edge[:3], edge[1:3]):
                light(img, RIG.stroke(a, b), "gold", heart=0)
            mote(img, 39, 8, 2, "gold")
        if i == 2:
            for a, b in zip(edge, edge[1:]):
                light(img, RIG.stroke(a, b), "gold", heart=0)
            mote(img, 25, 2, 2, "gold")
        if i in (3, 4):
            if i == 3:  # it stands: a few short rays to the sides, and no more
                for s in (-1, 1):
                    for y, far in ((2, 17), (7, 20), (12, 17)):
                        flat(img, RIG.stroke((C + s * 11, 7 + (y - 7) * 0.7), (C + s * far, y)), FX["gold"][3])
            crest(img, C, 7)
            if i == 4:
                mote(img, 26, 2, 3, "vow")
        if i == 5:  # it comes down past them, as two lines of light, and is small in front of the heart
            for x in (17, 47):
                light(img, streak((x, 14), (x + (3 if x < C else -3), 38), 3, 0.7), "vow", heart=1)
            crest(img, C, 41, True)
        if i == 6:
            light(img, burst(C, 41, 8, 3, 4, 0), "gold")
            for x, y in ((21, 33), (43, 33), (22, 49), (42, 49)):
                mote(img, x, y, 1, "vow")
        if i == 7:
            mote(img, C, 41, 2, "gold")
            for x, y in ((20, 24), (45, 27), (15, 47), (49, 46)):
                mote(img, x, y, 0, "vow")
        out.append(img)
    return out


# Jen: a minute, returned -----------------------------------------------------------------------------


HALF_LEFT = """
..ll..
.lggb.
lggbbb
lgbbbb
lbbbb.
.bbbbb
..bbb.
...bb.
....s.
"""
HALF_RIGHT = """
..bb..
.bbbb.
.bbbbs
bbbbbs
.bbbbs
bbbbs.
.bbs..
.bs...
.s....
"""
WHOLE = """
..ll...bb..
.lggb.bbbb.
lggbbbbbbbs
lgbbbbbbbbs
lbbbbbbbbbs
.bbbbbbbbs.
..bbbbbbs..
...bbbbs...
....bbs....
.....s.....
"""
HALF_INK = dict(zip("sblg", (FX["rose"][1], FX["rose"][2], FX["rose"][3], FX["rose"][4])))


def borrowed_minute() -> list[np.ndarray]:
    """She turns the hand back by one minute. What was lost in it lies on the floor in two pieces, and then does not."""
    out = []
    angles = (22, 26, -14, -92, -196, -300, -338, -338)
    # How far the two halves have come from the ground to where they belong.
    home = (0, 0, 0.16, 0.45, 0.78, 1, 1, 1)
    for i in range(8):
        img = frame()
        rx = (18, 28, 29, 29, 29, 29, 29, 29)[i]
        ry = rx * 0.29
        if 2 <= i <= 5:  # the hand runs the wrong way, so its trail lies on the other side
            sweep(img, C, FEET, rx, ry, angles[i], angles[i - 1], "chart", 0.16, 2)
        if i < 6:
            dial(img, C, FEET, rx, ry, "hour", 12, 0, 2.2, 0.16, 3 if i else 2)
            clock_hand(img, C, FEET, rx * 0.46, ry * 0.46, angles[i] / 12 - 60, 3, "hour")
            clock_hand(img, C, FEET, rx * 0.86, ry * 0.86, angles[i], 3.2, "chart")
        else:
            flat(img, ring(C, FEET, rx, ry, 1.4, 12, 0.6 if i == 6 else 0.28, 0.1), FX["hour"][2])
        if 2 <= i <= 5:  # sand that falls upward
            for k, x in enumerate((7, 14, 21, 43, 50, 57)):
                y = FEET - 4 - ((k * 11 + i * 13) % 38)
                long = 5 + k % 3
                light(img, streak((x, y + long), (x, y - 1), 2, 0.75), "chart", rim=False, heart=1)
        t = home[i]
        if i < 5:
            for s, rows in ((-1, HALF_LEFT), (1, HALF_RIGHT)):
                x = C + s * (20 * (1 - t) + 3) + s * steady.sin(t * math.pi) * 5
                y = FEET - 5 + (40 - FEET + 5) * t - steady.sin(t * math.pi) * 6
                if 2 <= i:
                    light(img, streak((C + s * 21, FEET - 3), (x + s * 2, y + 4), 3, 0.7), "chart", rim=False, heart=1)
                picture(img, rows, HALF_INK, x, y)
        if i == 5:  # whole
            light(img, burst(C, 40, 17, 8, 8, 0, 1, 0.4), "chart")
        if i in (5, 6):
            picture(img, WHOLE, HALF_INK, C, 40)
        if i == 6:
            light(img, ring(C, 40, 13, 13, 1.6, 8, 0.6), "chart", rim=False, heart=0)
        if i == 7:
            mote(img, C, 40, 2, "rose")
        if i >= 6:
            for x, y, size in ((14, 30, 1), (50, 33, 1), (20, 14, 0), (45, 12, 0), (56, 47, 1), (8, 45, 0)):
                mote(img, x, y - (i - 6) * 4, max(size - (i > 6), 0), "chart")
        out.append(img)
    return out


EFFECTS = {
    "cleansing_rain": cleansing_rain, "princes_vow": princes_vow, "borrowed_minute": borrowed_minute,
}


def main() -> None:
    for name, draw in EFFECTS.items():
        frames = draw()
        pixel.save(pixel.sheet([frames], len(frames)), f"effects/{name}.png")
        h, w = frames[0].shape[:2]
        if (w, h) != (S, S):  # says so to the game
            (pixel.ASSETS / f"effects/{name}.json").write_text(json.dumps({"frame": [w, h]}) + "\n")


if __name__ == "__main__":
    main()
