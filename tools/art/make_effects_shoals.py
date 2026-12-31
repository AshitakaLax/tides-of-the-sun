"""Effects of the abilities learned on the Starlight Shoals, two of Admiral Varek's, the Pearl Core waking, and a wall
of Static.

Whole-screen effects are 640x240: enemies near x = 180 to 290, the party near x = 350 to 460, all of them with their
feet between y = 145 and 167. The faces of the party are between y = 99 and 145, and nothing solid passes there.
Red light belongs to Varek alone.
"""

from __future__ import annotations

import json
import math
from dataclasses import replace

import numpy as np

import clockwork as cw
import critters
import make_battle_corin as corin
import make_battle_dogs as dogs
import pixel
import steady
from crownhaven_magic import at, clock_hand, diagram, dial, oval, sweep, wire
from dinosaurs import Beast
from effects import C, FEET, FX, RIG, S, arc, around, burst, crumbs, disc, drop, flat, frame, lay, light, mote, puff, ribbon, ring, shrink, stone, streak, swell
from make_effects_abilities import ROWS, split_ground
from make_effects_mistwood import FIELD, H, W, bezier, big_disc, big_swirl, field, foam, puddle
from make_effects_port_brass import COLS, along
from make_effects_status import HEART, letters, picture
from make_effects_syncs import confetti
from palette import RAMPS
from rig import Point
from tidewright_signs import LETTERS, letter

FX["rain"] = RAMPS["kind_rain"]
FX["dawn"] = RAMPS["dawn_rose"]
FX["vow"] = RAMPS["royal_vow"]
FX["pearl"] = RAMPS["pearl_glow"]
FX["violet"] = RAMPS["star_violet"]
FX["lantern"] = RAMPS["star_lantern"]
FX["varek"] = RAMPS["varek_red"]
FX["guard"] = RAMPS["cyan"]
FX["sea"] = RAMPS["manta_back"]
FX["star"] = RAMPS["star_glow"]
FX["shade"] = RAMPS["shadow_water"]

HERE, ACROSS = np.mgrid[0:S, 0:S]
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


# Sophie: all of her ----------------------------------------------------------------------------------


GUARD = [(0, -1), (0.8, -0.62), (0.8, 0.3), (0, 1), (-0.8, 0.3), (-0.8, -0.62)]  # a six-sided shield of light
CRACK = [(-0.2, -1), (0.12, -0.5), (-0.16, -0.1), (0.2, 0.3), (0, 1)]
SIDE_CRACKS = [[(0.12, -0.5), (0.8, -0.3)], [(-0.16, -0.1), (-0.8, -0.25)], [(0.2, 0.3), (0.62, 0.52)], [(0, 0.1), (-0.5, 0.6)]]


def spot(point: Point, r: float, y: float = 32) -> Point:
    return C + point[0] * r, y + point[1] * r


def guard(img: np.ndarray, r: float) -> np.ndarray:
    """The shield that somebody was hiding behind: an edge, a few lines, and nothing in it."""
    whole = pixel.poly(S, S, [spot(q, r) for q in GUARD])
    edge = whole & ~shrink(shrink(whole))
    light(img, edge, "guard", heart=1)
    for q in GUARD:
        flat(img, RIG.stroke(spot((q[0] * 0.5, q[1] * 0.5), r), spot(q, r)) & shrink(whole), FX["guard"][2])
    inner = pixel.poly(S, S, [spot((a * 0.5, b * 0.5), r) for a, b in GUARD])
    flat(img, inner & ~shrink(inner), FX["guard"][3])
    return whole


def shard(img: np.ndarray, x: float, y: float, r: float, turn: float) -> None:
    mask = pixel.poly(S, S, [at(x, y, r, turn), at(x, y, r * 0.7, turn + 130), at(x, y, r * 0.8, turn + 215)])
    flat(img, pixel.grow(mask) & ~mask, FX["guard"][1])
    flat(img, mask, FX["guard"][2])
    flat(img, mask & ~pixel.shift(mask, 1, 1), FX["guard"][4])


def boulder(img: np.ndarray, x: float, y: float, r: float, turn: float) -> None:
    """A lump of the mountain she must have brought along."""
    whole = pixel.poly(S, S, [at(x, y, r * f, turn + a) for a, f in ((0, 1), (52, 0.86), (110, 1), (160, 0.84), (215, 1), (268, 0.9), (318, 0.94))])
    rock = FX["dust"]
    flat(img, pixel.grow(whole) & ~whole, rock[0])
    flat(img, whole, rock[2])
    flat(img, whole & ~pixel.shift(whole, -2, -2), rock[1])
    flat(img, whole & ~pixel.shift(whole, 1, 2), rock[3])
    if r > 4:
        flat(img, whole & RIG.stroke((x - r * 0.3, y - r * 0.2), (x + r * 0.2, y + r * 0.5)), rock[1])


FLOP = dogs.moved(dogs.SOPHIE, 0, 0, mouth="grin", paws=((13, 25), (3.4, 23), (29, 25), (25, 27)), tail=((27, 13), (30, 10), (30, 6)), fur={"scarf": 3})
SAT = dogs.moved(dogs.SOPHIE, 0, 2.4, mouth="grin", paws=((14, 29), (6, 29), (27, 29), (23, 29)), tail=((27, 18), (30, 15), (31, 11)))


def heavy_friend(img: np.ndarray, pose: dogs.Dog, x: float, y: float) -> None:
    """Sophie herself, with her paws' ground at `y`."""
    ink = dogs.ink("redbrown", "red", "iron", "amber", True) | {"Y": "#e08a2e", "W": "#fffaf0"}
    pixel.over(img, dogs.draw(pose, "sophie", ink), round(x) - 16, round(y) - dogs.GROUND)


def avalanche_slam() -> list[np.ndarray]:
    """First the shield goes. Then the pebbles come. Then the reason for the pebbles."""
    out = []
    for i in range(8):
        img = frame()
        if i < 4:  # her shadow gets larger and larger
            wide = (8, 14, 20, 25)[i]
            shade = disc(C, FEET + 1, wide, wide * 0.24)
            flat(img, shade & (BOARD if i < 3 else True), FX["dust"][0])
        if i == 0:
            guard(img, 25)
            for k, (x, y) in enumerate(((14, 6), (47, 10))):
                stone(img, x, y, k)
        if i == 1:
            whole = guard(img, 26)
            marks = np.zeros((S, S), bool)
            for path in [CRACK] + SIDE_CRACKS:
                for a, b in zip(path, path[1:]):
                    marks |= RIG.stroke(spot(a, 26), spot(b, 26))
            marks &= whole
            flat(img, pixel.grow(marks) & whole, FX["guard"][0])
            flat(img, marks, "#ffffff")
            for k, (x, y) in enumerate(((13, 14), (49, 22), (22, 5), (40, 3))):
                stone(img, x, y, k)
        if i in (2, 3):
            push = (0, 7)[i - 2]
            for k, (x, y, r, turn) in enumerate(((13, 22, 7, 200), (51, 20, 7, 20), (10, 40, 6, 100), (54, 38, 7, 300), (20, 51, 5, 60), (45, 52, 5, 160))):
                far = steady.hypot(x - C, y - 32)
                shard(img, x + (x - C) / far * push, y + (y - 32) / far * push + push * 0.6, r - push * 0.3, turn + i * 40)
            for x, y0, y1 in (((15, 0, 9), (48, 0, 12)) if i == 2 else ((10, 0, 14), (25, 0, 12), (40, 0, 10), (54, 0, 16))):
                light(img, streak((x, y0), (x, y1), 3, 0.8), "hit", heart=1)
            if i == 2:
                for x, y, r, turn in ((20, 9, 4, 10), (45, 15, 5, 70), (32, 2, 6, 0)):
                    boulder(img, x, y, r, turn)
            else:
                for x, y, r, turn in ((12, 26, 6, 40), (52, 30, 7, 110)):
                    boulder(img, x, y, r, turn)
                heavy_friend(img, FLOP, C, 34)
                for x, y, r, turn in ((29, 40, 4, 200), (44, 41, 4, 20)):
                    boulder(img, x, y, r, turn)
        if i == 4:  # there
            split_ground(img, 2)
            light(img, burst(C, FEET - 3, 33, 17, 13, -90, 0.92, 0.35) & (ROWS < FEET + 5), "hit")
            heavy_friend(img, SAT, C, FEET + 1)
            for x, y, r, turn in ((6, 44, 5, 80), (58, 43, 5, 10), (13, 30, 4, 0), (52, 28, 4, 30)):
                boulder(img, x, y, r, turn)
        if i == 5:
            split_ground(img, 3)
            light(img, ring(C, FEET + 1, 30, 7.4, 3.4), "light", heart=1)
            heavy_friend(img, SAT, C, FEET + 1)
            for x, r in ((5, 5), (59, 5), (13, 4), (51, 4)):
                puff(img, x, FEET - 3, r)
            for k, (x, y) in enumerate(((7, 33), (17, 20), (48, 18), (57, 31))):
                stone(img, x, y, k)
        if i == 6:
            split_ground(img, 3)
            light(img, ring(C, FEET + 1, 31, 8, 1.8, 9, 0.55), "light", rim=False, heart=0)
            for x, y, r in ((4, 49, 5), (60, 49, 5), (17, 53, 4.4), (47, 53, 4.4), (30, 54, 3.4)):
                puff(img, x, y, r)
            for x, y, r, turn in ((12, 55, 4, 20), (53, 56, 3.4, 90)):
                boulder(img, x, y, r, turn)
        if i == 7:
            split_ground(img, 1)
            crumbs(img, [(6, 47), (17, 52), (48, 51), (59, 46), (27, 56), (39, 57)])
            for x, y in ((10, 42), (55, 41)):
                puff(img, x, y, 2.4)
        out.append(img)
    return out


# Admiral Varek: the harpoon --------------------------------------------------------------------------


def chain(img: np.ndarray, a: Point, b: Point, sag: float, wave: float = 0, phase: float = 0) -> None:
    """Flat links and links on edge, in turn, from a to b."""
    n = max(round(steady.hypot(b[0] - a[0], b[1] - a[1]) / 4), 1)
    iron = RAMPS["relay_iron"]
    for k in range(n + 1):
        t = k / n
        x = a[0] + (b[0] - a[0]) * t
        y = a[1] + (b[1] - a[1]) * t + sag * 4 * t * (1 - t) + wave * steady.sin(t * 9 + phase) * (1 - t)
        if k % 2:
            link = disc(x, y, 3, 1.3)
            flat(img, pixel.grow(link), iron[0])
            flat(img, link, iron[2])
            flat(img, link & ~pixel.shift(link, 0, 1), iron[4])
        else:
            link = disc(x, y, 3, 2.6)
            hole = disc(x, y, 1.2, 0.8)
            flat(img, pixel.grow(link) & ~link, iron[0])
            flat(img, link & ~hole, iron[2])
            flat(img, link & ~hole & ~pixel.shift(link, 1, 1), iron[3])
            flat(img, hole, iron[0])


def harpoon(img: np.ndarray, x: float, y: float, turn: float = 0, cog: float = 0) -> None:
    """The blade: broad, with two long barbs that point back, a red stone, and a small gear where the chain is hooked in.
    x, y is the point of it; at 0 it flies to the right."""
    def put(points: list[Point]) -> list[Point]:
        return cw.turned(points, (x, y), turn)
    iron, red = RAMPS["relay_iron"], FX["varek"]
    shaft = RIG.limb_mask(put([(-18, 0), (-7, 0)]), [2.6, 2.6])
    upper = [(0, 0), (-5, -4), (-9, -6.2), (-15.4, -7.6), (-12, -4.6), (-10, -2), (-9.6, 0)]
    head = pixel.poly(S, S, put(upper + [(-10, 2), (-12, 4.6), (-15.4, 7.6), (-9, 6.2), (-5, 4)]))
    lit = pixel.poly(S, S, put(upper)) & head
    layer = pixel.new(S, S)
    pixel.paint(layer, shaft, iron[2])
    pixel.paint(layer, head, iron[2])
    pixel.paint(layer, lit, iron[4])
    pixel.paint(layer, lit & ~pixel.shift(lit, 1, 1), "#f4fbfb")
    whole = shaft | head
    flat(img, pixel.grow(whole) & ~whole, iron[0])
    pixel.over(img, layer)
    lay(img, [cw.gear((S, S), put([(-17, 0)])[0], 4.4, 7, cog, "brass", deep=1.6)])
    gem = pixel.poly(S, S, put([(-3.6, 0), (-6.4, -2), (-9, 0), (-6.4, 2)]))
    flat(img, pixel.grow(gem) & head, red[0])
    flat(img, gem, red[2])
    flat(img, gem & ~pixel.shift(gem, 1, 1), red[4])


def scrape(img: np.ndarray, first: float, last: float, broken: bool = False) -> None:
    """Two lines that heels leave on a ground they did not want to leave."""
    for y in (FEET - 2, FEET + 2):
        line = RIG.stroke((first, y), (last, y))
        flat(img, pixel.shift(line, 0, 1) & ((COLS % 5 < 3) if broken else True), FX["dust"][3])
        flat(img, line & ((COLS % 5 < 3) if broken else True), FX["dust"][0])


def harpoon_drag() -> list[np.ndarray]:
    """A blade on a chain. It catches a coat, a gear begins to turn, and the ground goes by under two heels."""
    out = []
    y = 41
    for i in range(8):
        img = frame()
        if i == 0:  # only a point of light, and what follows it
            harpoon(img, 11, y - 2)
            mote(img, 14, y - 3, 3, "hook")
        if i == 1:
            for dy, x0, x1 in ((-9, 0, 15), (8, 2, 18), (-14, 4, 12)):
                light(img, streak((x0, y + dy), (x1, y + dy), 2, 0.8), "hook", rim=False, heart=1)
            chain(img, (-2, y - 1), (10, y - 1), 0)
            harpoon(img, 29, y - 1, 0, 10)
        if i == 2:  # it has hold of the cloth
            light(img, burst(38, y, 16, 6, 9, 10, 1, 0.45), "hit")
            chain(img, (-2, y - 4), (20, y), 3, 2.6, 1)
            harpoon(img, 40, y, 0, 20)
        if i == 3:  # tight, for one long moment
            chain(img, (-2, y), (20, y), 0)
            harpoon(img, 40, y, 0, 45)
            for x in (4, 13):
                for d in (-1, 1):
                    flat(img, RIG.stroke((x - 2, y + d * 6), (x + 2, y + d * 8)), "#ffffff")
            for d in (-1, 1):
                flat(img, RIG.stroke((42, y + d * 7), (46, y + d * 10)), FX["hit"][3])
        if i in (4, 5):
            x = (33, 24)[i - 4]
            scrape(img, x + 6, (48, 58)[i - 4])
            chain(img, (-3, y), (x - 20, y), 0)
            harpoon(img, x, y, 0, 70 + 30 * i)
            for k, (px, r) in enumerate(((44, 4), (37, 3)) if i == 4 else ((52, 4.6), (42, 4), (33, 3))):
                puff(img, px, FEET - 1 - k % 2, r)
            for dy in (-13, 9):
                light(img, streak((x + 28, y + dy), (x + 9, y + dy + 1), 2, 0.7), "hook", rim=False, heart=1)
        if i == 6:  # it lets go and is wound in
            scrape(img, 24, 60)
            chain(img, (-3, y + 7), (2, y + 7), 0)
            harpoon(img, 19, y + 9, 16, 130)
            for px, py, r in ((56, 52, 3.6), (46, 51, 3), (36, 53, 2.6)):
                puff(img, px, py, r)
        if i == 7:
            scrape(img, 22, 60, True)
            crumbs(img, [(28, 50), (41, 47), (53, 49), (60, 44)])
        out.append(img)
    return out


# Admiral Varek: a wall ---------------------------------------------------------------------------------


def comb(phase: float, deep: float, waves: int) -> np.ndarray:
    """The upper edge of a sheet for every column: scallops cut with scissors. It fits to its own other side."""
    x = (np.arange(S) + 0.5) / S
    big = steady.sin((x * waves + phase) * 2 * math.pi) * deep
    small = abs(steady.sin((x * 8 + phase * 3) * math.pi)) * -3.4
    return (big + small)[None, :]


def static_wall() -> list[np.ndarray]:
    """Grey paper out of the ground, sheet before sheet, each with a red edge. Then there is nobody behind it.
    The left side fits to the right side, so that several can stand next to each other."""
    out = []
    grey, red = FX["static"], FX["varek"]
    foot = FEET
    # From the back: how much lower than the tallest, the form of its edge, its shade.
    sheets = ((0, 0.1, 1.8, 1, 1), (7, 0.55, 1.8, 1, 2), (15, 0.3, 2, 1, 3))
    high = (0, 17, 38, 48, 48, 48, 48, 0)
    for i in range(8):
        img = frame()
        for k, (less, phase, deep, waves, shade) in enumerate(sheets):
            tall = high[i] - less * min(1, high[i] / 40)
            if tall <= 1:
                continue
            top = foot - tall + comb(phase, deep * min(1, tall / 20), waves)
            sheet = (HERE + 0.5 > top) & (HERE + 0.5 < foot)
            edge = sheet & ~pixel.shift(sheet, 0, 1)
            calm = np.zeros((S, S), bool)
            for n in range(6):  # dead calm lines, which run on into the next wall
                y, x = 12 + n * 8 + k * 3, (n * 23 + k * 17) % S
                calm |= (HERE == y) & ((ACROSS - x) % S < 6 + n % 3 * 4)
            layer = frame()
            flat(layer, sheet, grey[shade])
            flat(layer, sheet & calm, grey[shade - 1])
            flat(layer, pixel.shift(edge, 0, 1) & sheet, red[1])
            flat(layer, edge, red[2] if k < 2 else red[3])
            if i in (5, 6):  # it is a picture of a wall, and the picture fails in stripes
                slip = np.where(HERE // 8 % 2 == 0, 1, -1)[:, :1] * (3 if i == 5 else 9)
                layer = layer[np.arange(S)[:, None], (np.arange(S)[None, :] - slip) % S]
                layer[(HERE[:, 0] + 2 * k) % 8 >= (5 if i == 5 else 2)] = 0
            pixel.over(img, layer)
        if i == 0:
            flat(img, (HERE == foot - 1) | (HERE == foot), red[1])
            flat(img, (HERE == foot - 1), red[2])
            flat(img, (HERE == foot - 1) & (ACROSS % 16 < 5), red[4])
            for n in range(8):
                flat(img, (ACROSS == n * 8 + 3) & (HERE < foot - 1) & (HERE >= foot - 3 - n * 5 % 4), red[2])
        elif i < 5:
            flat(img, HERE == foot, grey[0])
            flat(img, (HERE == foot - 1) & (ACROSS % 7 < 4), red[1])
        elif i == 5:
            flat(img, (HERE == foot) & (ACROSS % 16 < 11), grey[0])
        if i == 7:  # grey flakes, and one thin line where it stood
            flat(img, (HERE == foot) & (ACROSS % 16 < 4), red[1])
            for n in range(12):
                x, y = (n * 27 + 5) % S, 12 + (n * 13) % 41
                flat(img, (HERE == y) & ((ACROSS - x) % S < 1 + n % 3), grey[2 + n % 2])
        out.append(img)
    return out


# The Pearl Core -----------------------------------------------------------------------------------------


def valve(img: np.ndarray, x: float, y: float, r: float, tall: float, up: bool = True, shine: str = "") -> None:
    """Half of a shell: ribs that spread from the hinge at x, y. `tall` below 1 is a shell that leans away."""
    s = -1 if up else 1
    shell = RAMPS["pearl_shell"]
    ribs = 7
    points = [(x, y)]
    for k in range(ribs * 4 + 1):
        a = math.radians(-78 + 156 * k / (ribs * 4))
        far = r * (0.9 + 0.1 * abs(steady.sin(math.pi * k / 4)))
        points.append((x + steady.sin(a) * far, y + s * steady.cos(a) * far * tall))
    mask = pixel.poly(S, S, points)
    if shine:
        light(img, pixel.grow(pixel.grow(mask)), shine, heart=0)
    flat(img, pixel.grow(mask) & ~mask, FX["pearl"][0])
    flat(img, mask, shell[2] if up else shell[1])
    for k in range(1, ribs):
        a = math.radians(-78 + 156 * k / ribs)
        line = RIG.stroke((x + steady.sin(a) * r * 0.3, y + s * steady.cos(a) * r * 0.3 * tall), (x + steady.sin(a) * r, y + s * steady.cos(a) * r * tall))
        flat(img, line & mask, shell[1] if up else shell[0])
    flat(img, mask & ~pixel.shift(mask, 1, 1), shell[4] if up else shell[2])


def pearl(img: np.ndarray, x: float, y: float, r: float) -> None:
    ramp = FX["pearl"]
    ball = disc(x, y, r)
    flat(img, pixel.grow(ball) & ~ball, ramp[0])
    flat(img, ball, ramp[2])
    flat(img, ball & ~disc(x - r * 0.3, y - r * 0.3, r * 0.95), ramp[1])
    flat(img, ball & disc(x + r * 0.3, y + r * 0.42, r * 0.42), FX["lantern"][3])  # the gold of the room in it
    flat(img, disc(x - r * 0.32, y - r * 0.34, r * 0.4), ramp[4])


def nine(r: float, turn: float, y: float = 32) -> list[Point]:
    return around(9, r, -90 + turn, 1, C, y)


def core_starlight() -> list[np.ndarray]:
    """The Pearl Core wakes. A shell opens on a pearl, and nine small lights go out from it: one for everybody who came."""
    out = []
    y = 35
    for i in range(8):
        img = frame()
        if i == 0:
            valve(img, C, y + 7, 9, 0.9)
            mote(img, C, y - 4, 3, "pearl")
        if i == 1:  # shut, and light between the lips
            for a in range(8):
                light(img, streak(at(C, y, 13, a * 45 + 22.5), at(C, y, 19 + 4 * (a % 2), a * 45 + 22.5), 2.4, 0.4), "violet", heart=1)
            valve(img, C, y + 8, 15, 0.94, True, "lantern")
        if i == 2:
            for a in range(12):
                light(img, streak(at(C, y, 17, a * 30 + 15), at(C, y, 27 + 4 * (a % 2), a * 30 + 15), 2.6, 0.4), "lantern", heart=1)
            valve(img, C, y + 6, 20, 0.98)
            valve(img, C, y + 6, 18, 0.44, False)
            pearl(img, C, y + 1, 5.4)
        if i in (3, 4):
            r = (24, 30.4)[i - 3]
            light(img, ring(C, 32, r, r, 3), "lantern", heart=1)
            if i == 4:
                light(img, ring(C, 32, 24.6, 24.6, 2.2), "violet", heart=1)
            valve(img, C, y + 6, (19, 20)[i - 3], 1, True, "" if i == 3 else "pearl")
            valve(img, C, y + 6, (17, 18)[i - 3], 0.46, False)
            light(img, disc(C, y - (0, 2)[i - 3], (8.6, 9.6)[i - 3]), "lantern", heart=2)
            pearl(img, C, y - (0, 2)[i - 3], (6.4, 7.2)[i - 3])
            for x, py in nine((24, 27.6)[i - 3], 20 * (i - 3)):
                mote(img, x, py, 2, "pearl")
        if i == 5:
            light(img, ring(C, 32, 30.6, 30.6, 2, 18, 0.62), "lantern", heart=1, rim=False)
            light(img, ring(C, 32, 22, 22, 2.4), "pearl", heart=1)
            light(img, disc(C, y - 3, 10), "lantern", heart=1)
            pearl(img, C, y - 3, 7.4)
            for x, py in nine(27, 8):
                mote(img, x, py, 2, "pearl")
        if i == 6:
            light(img, ring(C, 32, 30, 30, 1.4, 18, 0.35), "violet", heart=0, rim=False)
            light(img, ring(C, 32, 18, 18, 1.4, 9, 0.6), "lantern", heart=0, rim=False)
            pearl(img, C, y - 3, 6.4)
            for x, py in nine(24, 16):
                mote(img, x, py, 1, "lantern")
        if i == 7:
            pearl(img, C, y - 3, 4.4)
            for x, py in nine(21, 24):
                mote(img, x, py - 2, 0, "pearl")
        out.append(img)
    return out


# The large pictures ---------------------------------------------------------------------------------


DOWN, RIGHT = np.mgrid[0:H, 0:W]
WIDE_BOARD = (DOWN + RIGHT) % 2 == 0


def strip(points: list[Point], wide: float, peak: float = 0.5) -> np.ndarray:
    """A soft line through points on the large field, thickest at `peak`."""
    n = len(points) - 1
    return FIELD.limb_mask(points, [0.8 + wide * swell(k / n, peak) for k in range(n + 1)])


def beam(a: Point, b: Point, wide: float, peak: float = 0.5) -> np.ndarray:
    return strip([(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in along(0, 1, 14)], wide, peak)


# Caelen: dawn ----------------------------------------------------------------------------------------


HAIR = 94  # nothing solid of his dawn comes lower than this


def bank(img: np.ndarray, lumps: list[tuple[float, float, float]], low, shades: tuple[str, str, str]) -> None:
    """A long flat cloud with the light in its back. `low` says where it ends below for every column."""
    whole = np.zeros((H, W), bool)
    for x, y, r in lumps:
        whole |= big_disc(x, y, r, r * 0.55)
    whole &= DOWN < low
    shade, base, lit = shades
    flat(img, whole, base)
    flat(img, whole & ~pixel.shift(whole, 0, -2), shade)
    flat(img, whole & ~pixel.shift(whole, 0, -3) & pixel.shift(whole, 0, -2) & WIDE_BOARD, shade)
    flat(img, whole & ~pixel.shift(whole, 0, 1), lit)


def dawn_ward() -> list[np.ndarray]:
    """The sun comes up behind his friends, although it is not its time. Wide, warm and in no hurry."""
    out = []
    x0, y0 = 404, HAIR
    rose, gold = FX["dawn"], FX["light"]
    left = [(286, 91, 9), (302, 89, 13), (320, 86, 17), (340, 88, 18), (358, 90, 14), (374, 92, 11), (388, 94, 9)]
    right = [(402, 95, 8), (418, 93, 11), (434, 90, 15), (452, 87, 19), (474, 88, 17), (494, 90, 13), (510, 92, 9)]
    for i in range(6):
        img = field()
        up = (0, 12, 26, 38, 40, 40)[i]
        r = (0, 26, 34, 40, 41, 41)[i]
        middle = y0 + r - up  # the sun comes out from below the line of their heads
        above = DOWN < HAIR
        if 1 <= i <= 4:
            sun = big_disc(x0, middle, r) & above
            if i >= 2:  # calm rays, and only upward
                far = (0, 0, 74, 104, 112)[i]
                for k in range(11):
                    a = -90 + (k - 5) * 15.5
                    p, q = at(x0, middle, r + 7, a), at(x0, middle, far * (0.94 if k % 2 else 1.1), a)
                    ray = beam(p, q, 5 if i > 2 else 4, 0.25) & above
                    if i == 4:
                        ray &= (DOWN + k * 3) % 9 < 6
                    light(img, ray, "dawn", rim=i == 3, heart=1 if i < 4 else 0)
            light(img, pixel.grow(sun) & above, "light", heart=0)
            flat(img, sun, gold[3])
            flat(img, sun & big_disc(x0, middle, r - 5), rose[4])
            flat(img, sun & big_disc(x0, middle, r - 5) & ~big_disc(x0, middle, r - 8) & WIDE_BOARD, gold[3])
            flat(img, sun & big_disc(x0, middle, r * 0.55), "#ffffff")
        if i == 5:
            ring_of = big_disc(x0, middle, r) & ~big_disc(x0, middle, r - 2) & above
            flat(img, ring_of & (RIGHT % 7 < 4), gold[3])
            flat(img, big_disc(x0, middle, r - 7) & ~big_disc(x0, middle, r - 9) & above & (RIGHT % 9 < 3), rose[3])
        if i == 0:
            light(img, beam((320, 91), (488, 91), 2.4), "light", heart=1)
            mote(img, x0, 90, 3, "light")
        elif i < 5:
            spread = (0, 0.35, 0.7, 1, 1.04)[i]
            for lumps, side in ((left, -1), (right, 1)):
                bank(img, [(x0 + (x - x0) * (0.45 + 0.55 * spread), y + (1 - spread) * 4, s * (0.45 + 0.55 * spread)) for x, y, s in lumps], HAIR + 1, (rose[1], rose[2], rose[4]))
        else:
            for a, b in (((296, 90), (352, 90)), ((446, 91), (510, 91)), ((320, 83), (346, 83)), ((458, 82), (480, 82))):
                flat(img, beam(a, b, 1.6), rose[2])
        if i:  # and the ground is warm all around them
            rx = (0, 56, 88, 108, 112, 114)[i]
            belt = strip([at(x0, 153, rx, a, 0.11) for a in along(176, 4, 40)], 3.4 if i < 5 else 0.6)
            if i > 3:
                belt &= (RIGHT % 12 < (8 if i == 4 else 4))
            light(img, belt, "light", rim=i < 5, heart=1 if i < 5 else 0)
        if i >= 3:
            for k, (x, y) in enumerate(((338, 142), (371, 158), (404, 166), (440, 150), (474, 160), (354, 166), (424, 150), (487, 146), (330, 160))):
                mote(img, x, y - (i - 3) * 9 - k % 3 * 2, (1, 2, 1)[i - 3] if k % 2 else (2, 1, 0)[i - 3], "light")
        out.append(img)
    return out


# Admiral Varek: the decree ------------------------------------------------------------------------------


SIGNS = [letter(k) for k in range(len(LETTERS))]


def hoop(img: np.ndarray, cx: float, cy: float, rx: float, ry: float, tall: int, turn: float, lean: float = 0, back: bool = True, lit: int = 0, gone: int = 0) -> None:
    """A ring of the old letters that stands around somebody like the wall of a very low tower. `turn` runs in letters.
    Seen from outside in front, from inside at the back. `gone` breaks out pieces."""
    red = FX["varek"]
    count = max(round(rx * 6.2832 / 13), 6)
    for part in ((-1, 1) if back else (1,)):
        layer = field()
        for px in range(max(int(cx - rx), 0), min(int(cx + rx) + 1, W)):
            c = (px + 0.5 - cx) / rx
            if abs(c) >= 1:
                continue
            a = (math.pi / 2 - float(steady.arcsin(c))) * part  # 0 to the right, positive in front
            y = cy + ry * float(steady.sin(a)) + (px - cx) * lean
            place = (a / (2 * math.pi) * count + turn) % count
            k, u = int(place), place - int(place)
            if gone and (k * 5 + 2) % 7 < gone:
                continue
            for v in range(tall):
                py = round(y) + v
                if not 0 <= py < H:
                    continue
                edge = v in (0, tall - 1)
                color = red[2 if part > 0 else 1] if edge else red[0]
                if not edge and 1 < v < tall - 2:
                    row, col = (v - 2) * 9 // (tall - 4), 8 - int(u * 13)  # it reads from left to right in front
                    if 0 <= col < 9 and SIGNS[(k * 3 + k // 8) % len(SIGNS)][row, col]:
                        color = red[(3 if lit < 2 else 4) if part > 0 else 1]
                pixel.put(layer, px, py, color)
        solid = layer[..., 3] > 0
        flat(img, pixel.grow(solid) & ~solid, red[1] if lit and part > 0 else red[0])
        pixel.over(img, layer)


def thread(img: np.ndarray, points: list[Point], shade: int = 3) -> None:
    """A thin line of his lightning. It stands still, as everything does here."""
    mask = np.zeros((H, W), bool)
    for a, b in zip(points, points[1:]):
        mask |= FIELD.stroke(a, b)
    flat(img, pixel.shift(mask, 1, 0) | pixel.shift(mask, 0, 1), FX["varek"][1])
    flat(img, mask, FX["varek"][shade])


def null_decree() -> list[np.ndarray]:
    """He raises one hand. Rings of red letters turn, come down, close, and stop. So does everything inside them."""
    out = []
    x = 402
    bolts = {
        "left": [(306, 80), (301, 91), (309, 98), (303, 110), (308, 118), (302, 131)],
        "right": [(500, 100), (506, 110), (498, 118), (504, 131), (499, 139), (503, 149)],
    }
    for i in range(6):
        img = field()
        if i < 5:
            top = (18, 30, 48, 66, 66)[i]
            wide = (150, 134, 114, 97, 97)[i]
            low = (160, 154, 147, 140, 140)[i]
            turn = (0, 1.3, 2.2, 2.6, 2.6)[i]
            lit = (0, 0, 0, 1, 2)[i]
            if i:
                hoop(img, x, low, wide * 1.03, 8, 11, -turn, 0.1, False, lit)
            hoop(img, x, top, wide, 11, 13, turn, 0.1, True, lit)
            r = (0, 0, 12, 15, 15)[i]
            if r:  # his mark on it, like a seal under a letter
                pixel.over(img, sealed(x, top - 24 + (4 if i == 2 else 0), r, i == 4))
            if i in (3, 4):
                for path in bolts.values():
                    thread(img, path, 3 if i == 3 else 4)
                if i == 3:
                    thread(img, [(309, 98), (318, 105), (315, 114)])
                    thread(img, [(498, 118), (489, 124), (492, 132)])
        else:  # it goes out, and what was taken stays taken for a while
            hoop(img, x, 140, 100, 8, 11, -2.6, 0.1, False, 0, 5)
            hoop(img, x, 66, 97, 11, 13, 2.6, 0.1, False, 0, 5)
            for px, py in ((306, 96), (311, 122), (498, 128), (504, 146), (352, 52), (450, 60), (402, 44), (380, 58), (430, 46)):
                mote(img, px, py, 0, "varek")
        out.append(img)
    return out


def sealed(x: float, y: float, r: float, lit: bool) -> np.ndarray:
    """A ship's wheel around an eye that is struck out, in red light."""
    red = FX["varek"]
    img = cw.mark((W, H), (x, y), r, red[3] if lit else red[2], red[4] if lit else red[3])
    eye = (img[..., :3] == pixel.rgb(RAMPS["cream"][3])).all(-1) & (img[..., 3] > 0)
    flat(img, eye, red[0])
    solid = img[..., 3] > 0
    flat(img, pixel.grow(solid) & ~solid, red[0])
    return img


# Jen: the array at dawn -----------------------------------------------------------------------------------


STARS = ((158, 66), (184, 44), (212, 70), (236, 34), (262, 72), (288, 46), (314, 64))
CHAINED = ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (1, 3), (3, 5))


def shaft(img: np.ndarray, x: float, top: float, foot: float, wide: float, full: bool = True) -> None:
    """Morning light that falls through a high window."""
    for k, (part, color) in enumerate(((1.0, FX["dawn"][2]), (0.66, FX["dawn"][3]), (0.3, "#ffffff"))):
        mask = pixel.poly(W, H, [(x - wide * 0.3 * part, top), (x + wide * 0.3 * part, top), (x + wide * 0.5 * part, foot), (x - wide * 0.5 * part, foot)])
        if k == 0:
            edge = mask & ~shrink(mask)
            flat(img, mask, color)
            flat(img, edge & (DOWN % 3 < 2), FX["dawn"][1])
        elif full or k == 1:
            flat(img, mask, color)


def dawn_array() -> list[np.ndarray]:
    """She draws a line from star to star, and the drawing opens, and it is morning in there."""
    out = []
    x, y = 236, 52
    for i in range(6):
        img = field()
        if i == 0:  # seven stars that were there all the time
            for a, b in CHAINED[:6]:
                wire(img, FIELD.stroke(STARS[a], STARS[b]), "chart", 3, thin=True)
            for k, (px, py) in enumerate(STARS):
                mote(img, px, py, 3 if k in (0, 3) else 2, "chart")
        if i in (1, 2, 3, 4):
            r = (52, 84, 92, 92)[i - 1]
            turn = (0, 14, 22, 26)[i - 1]
            squash = 0.34
            wire(img, oval(img, x, y, r, r * squash, 3), "dawn", 2)
            wire(img, oval(img, x, y, r, r * squash, 1.2), "dawn", 4, rim=False)
            if i > 1:
                wire(img, oval(img, x, y, r * 0.86, r * 0.86 * squash, 1.2), "chart", 3, thin=True)
                for k in range(24):  # hours on the rim
                    p, q = at(x, y, r * 0.88, k * 15 + turn, squash), at(x, y, r * 0.97, k * 15 + turn, squash)
                    wire(img, FIELD.stroke(p, q), "chart", 3, rim=False)
            diagram(img, x, y, r * 0.84, turn, "chart", squash, 8, 3, 1)
            if i > 1:
                diagram(img, x, y, r * 0.42, -turn, "dawn", squash, 5, 2, 1)
            light(img, big_disc(x, y, (5, 9, 13, 13)[i - 1], (3, 5, 6, 6)[i - 1]), "dawn", heart=2)
        if i in (3, 4):  # and the light comes down on all of them
            for k, (px, foot, wide) in enumerate(((168, 160, 18), (202, 152, 22), (238, 168, 26), (272, 154, 20), (302, 162, 16))):
                shaft(img, px, y + 92 * 0.34 * float(steady.power(1 - ((px - x) / 92) ** 2, 0.5)), foot, wide * (0.55 if i == 3 else 1), i == 4)
                rx = wide * (0.7 if i == 3 else 1.05)
                light(img, oval(img, px, foot, rx, rx * 0.26, 2), "chart", heart=1)
            for k, (px, py) in enumerate(((184, 118), (220, 100), (254, 124), (288, 108), (160, 134), (310, 130))):
                mote(img, px, py + (i - 3) * 10, 2 - k % 2, "dawn")
        if i == 2:  # a breath before it falls
            for px in (168, 202, 238, 272, 302):
                light(img, beam((px, y + 92 * 0.34 * float(steady.power(1 - ((px - x) / 92) ** 2, 0.5))), (px, 98), 2.4, 0.3), "dawn", heart=1)
        if i == 5:
            flat(img, oval(img, x, y, 96, 33, 1.4, gaps=30, keep=0.5), FX["dawn"][3])
            flat(img, oval(img, x, y, 60, 20, 1.2, gaps=18, keep=0.4), FX["chart"][3])
            for k, (px, py) in enumerate(((160, 140), (178, 112), (198, 146), (214, 96), (232, 128), (250, 148), (268, 106), (286, 138), (304, 120), (240, 78))):
                mote(img, px, py, (2, 1, 0)[k % 3], "dawn" if k % 2 else "chart")
            for px, foot in ((168, 160), (202, 152), (238, 168), (272, 154), (302, 162)):
                flat(img, oval(img, px, foot, 22, 5.6, 1.2, gaps=10, keep=0.45), FX["chart"][3])
        out.append(img)
    return out


# Champ: strike --------------------------------------------------------------------------------------------


ROLLING = dogs.ink("brindle", "teal", "canvas", "cyan", True) | {"Y": "#e08a2e", "W": "#fffaf0"}
SKID = dogs.moved(dogs.CHAMP, 2, 1.4, mouth="pant", paws=((9, 30), (3, 29), (25, 30), (21, 30)), tail=((27, 13), (30, 10), (31, 5), (29, 2)), fur={"scarf": 4})
PROUD = dogs.moved(dogs.CHAMP, 0, 0, mouth="pant", rump=(21, 19), tail=((25, 18), (29, 17), (31, 13), (30, 9)))
PIN = """
.....www....
....wwwwv...
....wwwwv...
....wwwwv...
....tttu....
.....wwv....
....tttu....
....wwwv....
...wwwwvv...
..wwwwwwvv..
..wwwwwwwv..
.wwwwwwwwvv.
.wwwwwwwwvv.
.wwwwwwwwvv.
.wwwwwwwwvv.
.wwwwwwwwvv.
..wwwwwwvv..
..wwwwwwvv..
...wwwwvv...
...wwwvvv...
"""
PIN_INK = {"w": "#ffffff", "v": RAMPS["cyan"][3], "t": RAMPS["teal"][2], "u": RAMPS["teal"][1]}


def pin(img: np.ndarray, x: float, y: float, turn: float = 0) -> None:
    """A skittle made of light, with its foot at x, y; `turn` lets it fly."""
    small = pixel.new(28, 28)
    pixel.grid(small, 8, 4, PIN, PIN_INK)
    if turn:
        yy, xx = np.mgrid[0:28, 0:28]
        dx, dy = xx - 13.5, yy - 13.5
        c, s = steady.cos(math.radians(turn)), steady.sin(math.radians(turn))
        sx, sy = np.floor(dx * c + dy * s + 14).astype(int), np.floor(-dx * s + dy * c + 14).astype(int)
        good = (sx >= 0) & (sx < 28) & (sy >= 0) & (sy < 28)
        new = pixel.new(28, 28)
        new[good] = small[sy[good], sx[good]]
        small = new
    solid = small[..., 3] > 0
    flat(small, pixel.grow(solid) & ~solid, RAMPS["teal"][0])
    pixel.over(img, small, round(x) - 14, round(y) - 24)


def ball_of_dog(img: np.ndarray, x: float, y: float, r: float, turn: float) -> None:
    """Champ with his nose under his tail. Stripes, two ears, a white blaze and a scarf, all going round."""
    coat, teal, white = RAMPS["brindle"], RAMPS["teal"], "#fffaf0"

    def own(u: float, v: float) -> Point:
        """From his own directions to the picture: his nose is at (-1, 0), his back goes round to the right."""
        c, s = steady.cos(math.radians(turn)), steady.sin(math.radians(turn))
        return x + (u * c - v * s) * r, y + (u * s + v * c) * r

    whole = big_disc(x, y, r)
    ears = pixel.poly(W, H, [own(-0.5, -0.8), own(-0.5, -1.34), own(-0.04, -0.98)]) | pixel.poly(W, H, [own(-0.1, -0.9), own(0.06, -1.36), own(0.36, -0.92)])
    tail = strip([own(1.12 * steady.cos(t), 1.12 * steady.sin(t)) for t in along(0.4, 2.3, 12)], 2.6, 0.3)
    body = whole | ears | tail
    flat(img, pixel.grow(body) & ~body, coat[0])
    flat(img, body, coat[3])
    flat(img, whole & ~big_disc(x - r * 0.26, y - r * 0.3, r * 0.96), coat[2])
    flat(img, ears | (tail & ~whole), coat[1])
    for a in (-52, -24, 4, 32, 60, 88):  # brindle stripes, from the back to the belly
        c, s = steady.cos(math.radians(a)), steady.sin(math.radians(a))
        c2, s2 = steady.cos(math.radians(a - 16)), steady.sin(math.radians(a - 16))
        flat(img, FIELD.limb_mask([own(0.98 * c, 0.98 * s), own(0.5 * c2, 0.5 * s2)], [3, 1]) & whole, coat[1])
    face = FIELD.limb_mask([own(-0.86, -0.2), own(-0.42, -0.62)], [r * 0.5, r * 0.2])
    flat(img, face & whole, white)
    flat(img, FIELD.limb_mask([own(-0.7, 0.42), own(-0.2, 0.56)], [r * 0.34, r * 0.3]) & whole, white)  # a paw
    scarf = FIELD.limb_mask([own(-0.62, 0.14), own(-0.16, 0.12), own(0.12, -0.24), own(0.14, -0.74)], [3.4, 5, 5.4, 4])
    flat(img, pixel.grow(scarf) & whole & ~scarf, teal[0])
    flat(img, scarf & whole, teal[2])
    flat(img, scarf & whole & ~pixel.shift(scarf, 1, 1), teal[3])
    nose = own(-0.98, -0.1)
    flat(img, big_disc(nose[0], nose[1], 2.2), coat[0])
    eye = own(-0.4, -0.34)
    flat(img, big_disc(eye[0], eye[1], 1.3), coat[0])


def big_puff(img: np.ndarray, x: float, y: float, r: float) -> None:
    whole = big_disc(x - r * 0.8, y + r * 0.1, r * 0.7) | big_disc(x + r * 0.8, y + r * 0.16, r * 0.66) | big_disc(x, y - r * 0.3, r * 0.86)
    whole &= DOWN < y + r * 0.7
    dust = FX["dust"]
    flat(img, pixel.grow(whole) & ~whole, dust[1])
    flat(img, whole, dust[3])
    flat(img, whole & ~pixel.shift(whole, -1, -2), dust[2])
    flat(img, whole & ~pixel.shift(whole, 1, 1) & (DOWN < y), dust[4])


def good_dog(img: np.ndarray, pose: dogs.Dog, x: float, y: float) -> None:
    pixel.over(img, dogs.draw(pose, "champ", ROLLING), round(x) - 16, round(y) - dogs.GROUND)


def knock(img: np.ndarray, x: float, y: float, r: float, turn: float) -> None:
    """Where the ball meets something."""
    mask = pixel.poly(W, H, [at(x, y, r * (1 if k % 2 == 0 else 0.45) * (0.78 if k % 4 == 2 else 1), turn + k * 20) for k in range(18)])
    light(img, mask, "hit")


def bowl_over() -> list[np.ndarray]:
    """He runs, he tucks in his nose, and after that he is a ball. Nobody is hurt, everybody is lying down."""
    out = []
    ground = 166
    alley = (174, 200, 228, 256, 284)
    rolls = (326, 278, 226, 172)
    for i in range(6):
        img = field()
        standing = [x for x in alley if i == 0 or (i < 4 and x < rolls[i] - 16)]
        for x in standing:
            pin(img, x, ground - 2 - (x // 28) % 2 * 6)
        if i < 4:
            x = rolls[i]
            for k, y in enumerate((148, 156, 163)):  # the way he came, in three lines
                light(img, beam((x + 14, y), (x + 60 + 14 * (k % 2) + 6 * i, y), 3 if k == 1 else 2, 0.2), "wind", rim=k == 1, heart=1)
            for k in range(3):
                big_puff(img, x + 26 + k * 21, ground + 1 - k % 2 * 2, 6.4 - k * 1.4)
            if i:
                knock(img, x - 16, 142, 29, 12 * i)
            ball_of_dog(img, x, ground - 17 - (3 if i % 2 else 0), 17, (0, -100, -200, -310)[i])
        # pins that are on their way somewhere else: x, y, turn
        flying = {1: ((296, 118, 40), (270, 104, -30)), 2: ((302, 92, 130), (262, 84, -100), (240, 110, 50), (206, 116, -38)),
                  3: ((268, 72, 210), (238, 74, -170), (206, 88, 100), (180, 104, 40), (150, 118, -50)),
                  4: ((290, 150, 86), (246, 112, -230), (212, 98, 170), (176, 92, 110), (142, 116, -96)),
                  5: ((288, 170, 92), (250, 168, -88), (212, 172, 84), (178, 170, -94))}
        for x, y, turn in flying.get(i, ()):
            pin(img, x, y, turn)
        if i == 4:
            for k, (x, r) in enumerate(((168, 5), (152, 7), (136, 5), (186, 3.6))):
                big_puff(img, x, ground, r)
            good_dog(img, SKID, 126, ground)
            for y in (158, 164):
                light(img, beam((146, y), (196, y), 2.4, 0.2), "wind", rim=False, heart=1)
        if i == 5:
            good_dog(img, PROUD, 126, ground)
            pin(img, 154, ground - 1, 16)  # one of them has not decided yet
            for x, y, size in ((104, 134, 2), (146, 128, 3), (120, 122, 1), (158, 140, 1)):
                mote(img, x, y, size, "light")
        out.append(img)
    return out


# Ellie: the manta -----------------------------------------------------------------------------------------


# Stars on its back, as (from tail to nose, from wing to wing): a picture that sailors know.
ON_ITS_BACK = ((0.62, 0.0), (0.42, -0.12), (0.5, 0.2), (0.34, 0.36), (0.55, -0.34), (0.3, -0.5), (0.5, 0.56), (0.4, -0.7), (0.45, 0.76), (0.2, 0.08), (0.74, -0.2))
SAILORS_LINES = ((0, 1), (0, 2), (2, 3), (3, 6), (6, 8), (1, 4), (4, 5), (5, 7), (1, 9))
SEEN_FROM = 42.0  # how high above it we are, in degrees


def turn_all(p: list, roll: float, pitch: float, yaw: float) -> list:
    """Points as (toward the nose, toward the far wing, up), turned around those three."""
    f, w, z = p
    for angle, one in ((roll, 0), (pitch, 1), (yaw, 2)):
        c, s = steady.cos(math.radians(angle)), steady.sin(math.radians(angle))
        if one == 0:
            w, z = w * c - z * s, w * s + z * c
        elif one == 1:
            f, z = f * c - z * s, f * s + z * c
        else:
            f, w = f * c - w * s, f * s + w * c
    return [f, w, z]


def wing_at(u, w, flap: float) -> list:
    """The skin of a manta: `u` from its tail to its nose, `w` from the tip of one wing to the other."""
    far = abs(w)
    front, back = 0.4 - 0.08 * far - 0.52 * steady.power(far, 2.3), -0.38 + 0.4 * far - 0.27 * steady.power(far, 2.6)
    f = back + (front - back) * u - 0.1 * abs(flap) * far * far * far
    hump = 0.09 * steady.exp(-(w / 0.2) * (w / 0.2)) * steady.sin(np.pi * u)
    return [f, w * (1 - 0.2 * flap * flap * far), flap * 0.55 * steady.power(far, 1.7) + hump]


def onto_screen(p: list) -> tuple:
    c, s = steady.cos(math.radians(SEEN_FROM)), steady.sin(math.radians(SEEN_FROM))
    f, w, z = p
    return -f, -(z * c + w * s), w * c - z * s


def manta(img: np.ndarray, x: float, y: float, size: float, roll: float = 0, pitch: float = 0, yaw: float = 0, flap: float = 0, bright: int = 1, below: float = H) -> None:
    """A manta from wing to wing 2 * `size` wide, its nose to the left. Night sea on its back, moonlight below."""
    back, white = FX["sea"], RAMPS["manta_belly"]
    u, w = np.meshgrid((np.arange(300) + 0.5) / 300, (np.arange(760) + 0.5) / 380 - 1, indexing="ij")
    p = turn_all(wing_at(u, w, flap), roll, pitch, yaw)
    # Which side of the skin we see, and how much light falls on it.
    a, b = [np.gradient(q, axis=0) for q in p], [np.gradient(q, axis=1) for q in p]
    n = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    long = np.sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]) + 1e-12
    n = [q / long for q in n]
    c, s = steady.cos(math.radians(SEEN_FROM)), steady.sin(math.radians(SEEN_FROM))
    upper = np.round(n[2] * s - n[1] * c, 6) > 0
    sx, sy, deep = onto_screen(p)
    px, py = np.floor(x + sx * size).astype(int), np.floor(y + sy * size).astype(int)
    lit = np.round((n[0] * 0.35 + n[1] * 0.35 + n[2] * 0.87) * np.where(upper, 1, -1), 6) + np.where((px + py) % 2 == 0, 0.03, -0.03)
    far = abs(w)
    tone = np.where(lit > 0.93, 2, np.where(lit > 0.55, 1, 0)) + 1
    tone = np.where(upper & (((u - 0.7 + 0.55 * (far - 0.32)) / 0.11) ** 2 + ((far - 0.32) / 0.17) ** 2 < 1), 4, tone)  # pale shoulders
    tone = np.where(upper & (u < 0.07) & (far > 0.1), 3, tone)
    pale = np.where(lit > 0.2, 2, 1)
    pale = np.where((u < 0.12) | (far > 0.86), 0, pale)
    gills = (far > 0.1) & (far < 0.2) & (u > 0.4) & (u < 0.72) & ((u * 100).astype(int) % 7 < 2)
    pale = np.where(gills, 0, pale)
    colors = np.array([pixel.rgb(q) for q in back + white])
    index = np.where(upper, tone, 5 + pale)
    order = np.argsort(-np.round(deep, 6).ravel(), kind="stable")
    layer = field()
    flap_mask = np.zeros((H, W), bool)
    # the tail first, then the two soft horns beside its mouth, then the wings
    tail = turn_all([np.array([-0.32 - 0.8 * t for t in along(0, 1, 16)]), np.array([0.09 * float(steady.sin(t * 5 + yaw * 0.1)) * t for t in along(0, 1, 16)]), np.zeros(16)], roll, pitch, yaw)
    tx, ty, _ = onto_screen(tail)
    line = FIELD.limb_mask([(x + float(i) * size, y + float(j) * size) for i, j in zip(tx, ty)], [max(1.0, size * 0.045 * (1 - 0.7 * k / 15)) for k in range(16)])
    flat(layer, line, back[1])
    for side in (-1, 1):
        horn = turn_all([np.array([0.32, 0.41, 0.49, 0.53]), np.array([0.14, 0.15, 0.13, 0.09]) * side, np.array([0.02, 0.0, -0.03, -0.08])], roll, pitch, yaw)
        hx, hy, _ = onto_screen(horn)
        mask = FIELD.limb_mask([(x + float(i) * size, y + float(j) * size) for i, j in zip(hx, hy)], [size * 0.1, size * 0.09, size * 0.07, size * 0.04])
        flat(layer, pixel.grow(mask) & ~mask, back[0])
        flat(layer, mask, back[2])
        flat(layer, mask & ~pixel.shift(mask, 0, 1), back[3])
    qx, qy, qi = px.ravel()[order], py.ravel()[order], index.ravel()[order]
    good = (qx >= 0) & (qx < W) & (qy >= 0) & (qy < H)
    layer[qy[good], qx[good], :3] = colors[qi[good]]
    layer[qy[good], qx[good], 3] = 255
    flap_mask[qy[good], qx[good]] = True
    flat(layer, flap_mask & ~pixel.shift(flap_mask, 0, 1), back[4])  # starlight along the front
    solid = layer[..., 3] > 0
    halo = pixel.grow(pixel.grow(solid)) & ~pixel.grow(solid)
    flat(layer, pixel.grow(solid) & ~solid, back[0])
    flat(layer, halo & WIDE_BOARD, back[3])
    if bright:
        su, sw = np.array([q[0] for q in ON_ITS_BACK]), np.array([q[1] for q in ON_ITS_BACK])
        seen = turn_all(wing_at(su, sw, flap), roll, pitch, yaw)
        sx, sy, _ = onto_screen(seen)
        spots = [(x + float(i) * size, y + float(j) * size) for i, j in zip(sx, sy)]
        step = np.argmin(abs(u[:, 0, None] - su[None, :]), axis=0), np.argmin(abs(w[0, :, None] - sw[None, :]), axis=0)
        shown = upper[step]
        if bright > 1:
            for m, k in SAILORS_LINES:
                if shown[m] and shown[k]:
                    flat(layer, FIELD.stroke(spots[m], spots[k]) & solid & WIDE_BOARD, back[4])
        for k, (i, j) in enumerate(spots):
            if shown[k]:
                mote(layer, i, j, (1 if bright == 1 else 2) + (k == 0), "lantern" if k % 3 == 0 else "star")
    layer[DOWN >= below] = 0
    pixel.over(img, layer)


def surface(img: np.ndarray, x0: float, x1: float, y: float, seed: int, high: float = 4) -> None:
    """Foam where something large comes through."""
    lumps, x = [], x0
    rng = np.random.default_rng(seed)
    while x < x1:
        t = (x - x0) / (x1 - x0)
        lumps.append((x, y + rng.uniform(-1, 1), 1.4 + high * float(steady.sin(t * math.pi)) * rng.uniform(0.6, 1)))
        x += rng.uniform(4, 8)
    foam(img, lumps)


def wild_call_manta() -> list[np.ndarray]:
    """It was up there among the stars the whole time. She only had to say hello."""
    out = []
    sky = 88
    img = field()  # 0: the night opens like water
    for rx, wide in ((84, 2), (58, 2.6), (30, 3)):
        light(img, oval(img, 432, sky - 14, rx, rx * 0.16, wide), "star", heart=1)
    manta(img, 432, sky + 34, 74, 0, 14, 0, 1.15, 1, sky - 12)
    surface(img, 382, 482, sky - 12, 4, 2)
    for x, y, size in ((372, 58, 3), (398, 44, 2), (470, 40, 3), (492, 60, 2), (436, 50, 1), (352, 70, 1), (512, 72, 1)):
        drop(img, x, y, size, "rain")
    out.append(img)
    img = field()  # 1: all of it, with the wings high
    manta(img, 412, 58, 84, 0, 16, 6, 0.85, 1, sky + 4)
    surface(img, 420, 512, sky, 5, 4.6)
    for x, y, size in ((330, 40, 3), (348, 66, 4), (500, 34, 4), (516, 58, 3), (486, 16, 2), (430, 14, 2), (320, 76, 2), (464, 76, 4)):
        drop(img, x, y, size, "rain")
    out.append(img)
    img = field()  # 2: wide, right above everybody's head
    manta(img, 280, 44, 104, -4, 0, -4, 0.12, 2)
    for x, y, size in ((420, 78, 4), (444, 60, 3), (470, 84, 3), (402, 92, 2), (492, 70, 2), (228, 84, 2), (356, 92, 3)):
        drop(img, x, y, size, "rain")
    for x, y, size in ((452, 40, 2), (478, 52, 1), (504, 34, 2), (430, 24, 1)):
        mote(img, x, y, size, "lantern")
    out.append(img)
    img = field()  # 3: it leans over, and down it comes
    for a, b, wide in (((398, 22), (300, 60), 7), ((420, 52), (318, 84), 5), ((360, 8), (286, 40), 5)):
        light(img, beam(a, b, wide, 0.8), "rain", heart=1)
    manta(img, 250, 98, 88, 34, -32, -8, 0.4, 1)
    for x, y, size in ((352, 88, 3), (330, 104, 4), (308, 126, 3), (190, 60, 2), (168, 90, 3)):
        drop(img, x, y, size, "rain")
    for x, y, size in ((404, 38, 2), (376, 62, 1), (430, 66, 1)):
        mote(img, x, y, size, "lantern")
    out.append(img)
    img = field()  # 4: the whole weight of the sea
    puddle(img, 236, 166, 96, 5)
    crowns = (  # three rings of tongues that lean outward: x, y of every tip, from the one behind to the one in front
        ((166, 100), (200, 62), (238, 44), (276, 64), (310, 102)),
        ((146, 124), (178, 92), (216, 82), (258, 80), (296, 94), (328, 126)),
        ((156, 144), (190, 124), (228, 128), (266, 122), (304, 146)))
    for depth, tips in enumerate(crowns):
        ramp = FX["water"]
        wall = np.zeros((H, W), bool)
        for px, py in tips:
            lean = (px - 236) / 90
            foot = 236 + (px - 236) * 0.62
            tongue = bezier((foot, 168), (foot + lean * 2, 168 - (168 - py) * 0.5), (px - lean * 9, py + 14), (px + lean * 4, py), 18)
            wall |= FIELD.limb_mask(tongue, [30 - 25 * float(steady.power(k / 17, 0.7)) for k in range(18)])
        wall &= DOWN < 168
        flat(img, pixel.grow(wall) & ~wall, ramp[0 if depth == 0 else 1])
        flat(img, wall, ramp[(1, 2, 3)[depth]])
        flat(img, wall & ~pixel.shift(wall, 1, 2), ramp[(2, 3, 4)[depth]])
        for px, py in tips:
            lean = (px - 236) / 90
            foam(img, [(px + lean * 5, py + 1, 4), (px + lean * 9, py + 5, 2.8), (px - 1, py + 4, 3)])
    surface(img, 146, 326, 163, 9, 8)
    manta(img, 236, 146, 62, 0, -30, 0, 1.1, 1, 154)
    surface(img, 184, 292, 157, 10, 6)
    for k, (x, y) in enumerate(((132, 96), (150, 66), (184, 44), (214, 30), (262, 28), (292, 48), (318, 70), (336, 100), (166, 112), (310, 118), (238, 14))):
        drop(img, x, y, 4 - k % 3, "rain")
    out.append(img)
    img = field()  # 5: rain that was sea, and a few stars it has lost
    puddle(img, 236, 166, 108, 3, 1, 0.7)
    puddle(img, 236, 166, 62, 2)
    surface(img, 200, 272, 165, 12, 3)
    for k, (x, y) in enumerate(((140, 128), (158, 104), (176, 140), (196, 88), (214, 120), (232, 146), (246, 98), (262, 132), (284, 110), (302, 142), (322, 120))):
        drop(img, x, y, 3 - k % 3, "rain")
    for k, (x, y) in enumerate(((168, 74), (204, 56), (238, 70), (270, 62), (306, 82), (222, 106), (290, 92))):
        mote(img, x, y, 2 - k % 2, "lantern" if k % 2 else "star")
    out.append(img)
    return out


# Corin: between two streams ---------------------------------------------------------------------------------


SLIDE = replace(corin.READY, head=(5, 12), chest=(15, 28), hip=(20, 37), far_foot=(4, corin.GROUND), near_foot=(29, corin.GROUND), far_hand=(4, 32), near_hand=(27, 23), sway=-2, face="fierce",
                bend=(-3, -1, -2, 2), extra={"far": ((2, 45), 1.8), "near": ((29, 8), -1.8), "hem": 42, "sash": 7})
LOW = replace(corin.READY, head=(8, 14), chest=(17, 29), hip=(19, 38), far_foot=(10, corin.GROUND), near_foot=(26, corin.GROUND), far_hand=(17, 36), near_hand=(26, 27), sway=-1, bend=(-3, -2, -2, 2),
              extra={"far": ((3.6, 42), 2.2), "near": ((28, 12), 2.2), "hem": 45})
AFTER = replace(corin.IDLE, sway=1.8)


def in_the_shade(img: np.ndarray, pose, x: float, y: float, keep: float = 1.0) -> None:
    """Corin as deep water sees him: a dark shape with light on its edge, and two bright hooks."""
    art = corin.draw(pose)
    solid = art[..., 3] > 0
    grey = art[..., 0] * 0.30 + art[..., 1] * 0.59 + art[..., 2] * 0.11
    ramp = FX["shade"]
    big = pixel.new(art.shape[1] + 4, art.shape[0] + 4)
    new = pixel.new(art.shape[1], art.shape[0])
    pixel.paint(new, solid, ramp[1])
    pixel.paint(new, solid & (grey < 40), ramp[0])
    red = solid & (art[..., 0] > art[..., 2] * 2.0) & (art[..., 1] < 70) & (art[..., 0] > 90)
    pixel.paint(new, red, ramp[3])  # his sash
    yy, xx = np.mgrid[0:art.shape[0], 0:art.shape[1]]
    face = (xx >= pose.head[0]) & (xx < pose.head[0] + 15) & (yy > pose.head[1] + 5) & (yy < pose.head[1] + 17)
    steel = solid & (grey > 120) & (abs(art[..., 0].astype(int) - art[..., 2]) < 40) & ~face
    pixel.paint(new, steel, FX["rain"][4])
    pixel.paint(new, solid & ~pixel.shift(solid, 1, 1) & ~steel, ramp[4])
    pixel.over(big, new, 2, 2)
    body = big[..., 3] > 0
    pixel.paint(big, pixel.grow(body) & ~body, FX["rain"][1])
    if keep < 1:
        yy, xx = np.mgrid[0:big.shape[0], 0:big.shape[1]]
        big[(xx + 2 * yy) % 6 >= 6 * keep] = 0
    pixel.over(img, big, round(x) - 18, round(y) - 48)


def current(img: np.ndarray, points: list[Point], wide: float, step: int, peak: float = 0.35, rim: bool = True) -> None:
    """A stream as flat as a blade: a dark side, a bright side, and light that runs along it."""
    mask = strip(points, wide, peak)
    dark, bright = FX["shade"], FX["rain"]
    if rim:
        flat(img, pixel.grow(mask) & ~mask, dark[0])
    flat(img, mask, dark[2])
    flat(img, mask & ~pixel.shift(mask, 0, max(round(wide * 0.45), 1)), bright[1])
    flat(img, mask & ~pixel.shift(mask, 0, 1), bright[3])
    core = shrink(shrink(mask))
    flat(img, core & ((RIGHT + step * 13) % 23 < 11) & ((DOWN + RIGHT // 23) % 4 == 0), bright[2])


def crosscurrent() -> list[np.ndarray]:
    """One stream goes in, one comes back, and he is in both of them. For a moment nothing happens at all."""
    out = []
    going = bezier((344, 150), (290, 146), (210, 172), (128, 164), 40)
    coming = bezier((128, 146), (200, 142), (270, 172), (344, 166), 40)
    for i in range(6):
        img = field()
        if i == 0:
            for a, b, wide in (((398, 160), (336, 164), 4), ((410, 167), (346, 168), 3), ((330, 150), (298, 152), 3)):
                current(img, [a, ((a[0] + b[0]) / 2, a[1] + 2), b], wide, i, 0.7)
            light(img, oval(img, 322, 166, 25, 5.6, 2), "rain", heart=1)
            in_the_shade(img, LOW, 322, 166)
            for x, y, size in ((300, 140, 2), (344, 136, 3), (292, 158, 1), (350, 150, 2)):
                drop(img, x, y, size, "rain")
        if i == 1:
            current(img, going[:19], 10, i, 0.7)
            in_the_shade(img, SLIDE, 300, 165, 0.4)
            in_the_shade(img, SLIDE, 262, 163)
            light(img, strip([at(246, 146, 28, a) for a in along(150, 285, 14)], 6, 0.6), "rain")
            for x, y, size in ((288, 138, 3), (306, 146, 2), (276, 126, 2), (320, 142, 2)):
                drop(img, x, y, size, "rain")
        if i == 2:  # and back again, before the first splash has come down
            current(img, going, 8, i, 0.4)
            current(img, coming[:27], 10, i, 0.7)
            in_the_shade(img, SLIDE, 172, 156, 0.4)
            shade = field()
            in_the_shade(shade, SLIDE, W - 1 - 226, 164)
            pixel.over(img, pixel.flip(shade))
            light(img, strip([at(240, 146, 30, a) for a in along(30, -105, 14)], 6, 0.6), "rain")
            for x, y, size in ((148, 140, 3), (186, 130, 3), (206, 120, 2), (134, 148, 2), (262, 128, 2)):
                drop(img, x, y, size, "rain")
        if i == 3:  # still water
            for path in (going, coming):
                line = strip(path, 1.6)
                flat(img, pixel.grow(line) & ~line, FX["shade"][0])
                flat(img, line, FX["rain"][4])
            in_the_shade(img, AFTER, 322, 166)
            mote(img, 235, 157, 3, "rain")
        if i == 4:  # now
            for path, wide, up in ((going, 17, 0), (coming, 17, 0)):
                current(img, path, wide, i, 0.5)
            for k, blade in enumerate((bezier((132, 162), (176, 150), (262, 132), (312, 66), 26), bezier((340, 164), (296, 150), (210, 132), (160, 70), 26))):
                light(img, strip(blade, 15, 0.62), "water")
                back = strip([(px + (3 if k else -3), py + 5) for px, py in blade[6:]], 7, 0.5)
                flat(img, back & ~strip(blade, 17, 0.62), FX["rain"][1])
                for t, (dx, dy) in enumerate(((3, -9), (9, -2), (-4, -16))):
                    drop(img, blade[-1][0] + (-dx if k else dx), blade[-1][1] + dy, 3 - t % 2, "rain")
            surface(img, 196, 276, 158, 14, 7)
            in_the_shade(img, AFTER, 322, 166)
            for k, (x, y) in enumerate(((160, 120), (184, 92), (212, 78), (242, 66), (272, 84), (296, 108), (146, 140), (312, 132))):
                drop(img, x, y, 4 - k % 3, "rain")
        if i == 5:
            for path in (going, coming):
                line = strip(path, 3) & (RIGHT % 14 < 8)
                flat(img, line, FX["rain"][1])
                flat(img, line & ~pixel.shift(line, 0, 1), FX["rain"][3])
            in_the_shade(img, AFTER, 322, 166, 0.35)
            for k, (x, y) in enumerate(((166, 142), (190, 126), (216, 138), (240, 112), (262, 134), (286, 124), (204, 150), (300, 146))):
                drop(img, x, y, 2 - k % 2, "rain")
        out.append(img)
    return out


# Kate: from above --------------------------------------------------------------------------------------------


def glider(img: np.ndarray, x: float, y: float, size: float, turn: float, near: tuple[float, float], far: tuple[float, float], keep: float = 1.0, open_beak: bool = False) -> None:
    """A pteranodon in flight, facing left. `near` and `far` say where its two wings point: the angle of the arm and that
    of the long finger behind it, 0 to the right and 90 down."""
    b = Beast(field(), x, y, size, turn)

    def wing(shoulder: Point, arm: float, finger: float, hip: Point) -> tuple[np.ndarray, list[Point]]:
        wrist = at(*shoulder, 30, arm)
        tip = at(*wrist, 64, finger)
        points = [shoulder, wrist, tip]
        last = tip
        for t in (0.36, 0.7):  # the skin hangs between tip and hip in bows
            on = (tip[0] + (hip[0] - tip[0]) * t, tip[1] + (hip[1] - tip[1]) * t)
            pulled = (on[0] + (wrist[0] - on[0]) * 0.16, on[1] + (wrist[1] - on[1]) * 0.16)
            half = ((last[0] + pulled[0]) / 2 + (wrist[0] - on[0]) * 0.12, (last[1] + pulled[1]) / 2 + (wrist[1] - on[1]) * 0.12)
            points += [half, pulled]
            last = pulled
        half = ((last[0] + hip[0]) / 2 + (wrist[0] - hip[0]) * 0.08, (last[1] + hip[1]) / 2 + (wrist[1] - hip[1]) * 0.08)
        return b.shape(points + [half, hip], sharp=True), [shoulder, wrist, tip]

    glow = FX["memory"]
    skin, bones = wing((2, -3), *far, (22, 1))
    flat(b.img, pixel.grow(skin) & ~skin, glow[1])
    flat(b.img, skin, glow[2])
    arm = b.limb(bones, [5, 3.6, 1.2])
    flat(b.img, arm, glow[1])
    legs = b.limb([(20, 3), (31, 7), (39, 6)], [5, 3, 1.6])
    flat(b.img, pixel.grow(legs) & ~legs, glow[1])
    flat(b.img, legs, glow[2])
    b.near |= b.shape([(-16, -5), (-2, -8), (12, -6), (26, 0), (34, 3), (22, 6), (6, 8), (-8, 6), (-18, 2)])
    b.near |= b.limb([(-10, -3), (-19, -7), (-26, -9)], [11, 9, 9])  # neck
    b.near |= b.shape([(-22, -14), (-30, -14), (-64, -3 - 3 * open_beak), (-32, -4), (-22, -4)], sharp=True)  # upper beak
    b.near |= b.shape([(-24, -8), (-34, -4), (-60, 0 + 5 * open_beak), (-30, 0), (-22, -2)], sharp=True)
    b.near |= b.shape([(-27, -13), (-10, -24), (6, -31), (-6, -20), (-16, -8)], sharp=True)  # the crest
    b.stripes([((-20, -19), (-14, -13)), ((-10, -25), (-6, -20)), ((4, -7), (6, 0)), ((14, -5), (15, 1)), ((24, -1), (24, 4))], 4)
    b.paint()
    b.eye((-28, -9), big=size > 0.8)
    skin, bones = wing((0, 1), *near, (24, 5))
    flat(b.img, pixel.grow(skin) & ~skin, glow[1])
    flat(b.img, skin, glow[3])
    flat(b.img, skin & ~pixel.shift(skin, -2, -2), glow[2])
    for t in (0.36, 0.7):  # folds that run from the wrist
        tip, hip, wrist = bones[2], (24, 5), bones[1]
        flat(b.img, b.line(wrist, (tip[0] + (hip[0] - tip[0]) * t, tip[1] + (hip[1] - tip[1]) * t)) & skin, glow[2])
    arm = b.limb(bones, [6.4, 4.4, 1.4])
    flat(b.img, pixel.grow(arm) & skin & ~arm, glow[2])
    flat(b.img, arm, glow[4])
    flat(b.img, arm & ~pixel.shift(arm, 0, -1), glow[3])
    claw = b.limb([bones[1], (bones[1][0] - 6, bones[1][1] + 1)], [3, 1])
    flat(b.img, claw, glow[1])
    solid = b.img[..., 3] > 0
    flat(b.img, pixel.grow(pixel.grow(solid)) & ~pixel.grow(solid) & ((DOWN + RIGHT) % 4 < 2), glow[2])
    if keep < 1:
        b.img[(RIGHT * 3 + DOWN) % 7 >= 7 * keep] = 0
    pixel.over(img, b.img)


def wind_line(img: np.ndarray, a: Point, b: Point, bow: float, wide: float) -> None:
    middle = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + bow)
    light(img, strip(bezier(a, middle, middle, b, 24), wide, 0.65), "wind")


def dino_call_pteranodon() -> list[np.ndarray]:
    """Kate whistles on two fingers. Something that has not flown since before there were islands knows that tune."""
    out = []
    img = field()  # 0
    big_swirl(img, 432, 50, 40, 20, 1.6, 9)
    for x, y, size in ((372, 30, 2), (392, 78, 1), (486, 26, 3), (494, 70, 2), (430, 88, 1), (352, 56, 1)):
        mote(img, x, y, size, "memory")
    out.append(img)
    img = field()  # 1: out of the gold, with a cry
    big_swirl(img, 462, 46, 34, 80, 1.3, 7)
    glider(img, 402, 58, 0.92, 4, (64, 22), (-96, -40), open_beak=True)
    for k in range(3):
        light(img, strip([at(326 - k * 13, 58, 13 + k * 8, a) for a in along(145, 215, 10)], 4), "memory", heart=1)
    out.append(img)
    img = field()  # 2: the wings go in, the nose goes down
    for a, b, wide in (((440, 10), (352, 44), 6), ((470, 40), (366, 70), 5), ((400, 2), (338, 24), 4)):
        light(img, beam(a, b, wide, 0.8), "memory", heart=1)
    glider(img, 318, 72, 1.0, -36, (34, 6), (-24, -4))
    out.append(img)
    img = field()  # 3: flat over the line of them
    wind_line(img, (338, 102), (244, 116), 14, 8)
    wind_line(img, (334, 126), (258, 142), 10, 6)
    wind_line(img, (346, 72), (262, 88), 10, 5)
    glider(img, 218, 112, 1.12, -3, (58, 14), (-112, -52), open_beak=True)
    for x, y, r in ((170, 164, 7), (204, 167, 5), (246, 166, 7), (284, 164, 5)):
        big_puff(img, x, y, r)
    out.append(img)
    img = field()  # 4: up again, and the air it brought with it arrives
    for k, x in enumerate((276, 236, 196, 156)):
        light(img, strip([at(x + 26, 142, 40 + k % 2 * 5, a, 0.9) for a in along(120, 245, 24)], 10, 0.55), "wind")
    for k, (x, y) in enumerate(((180, 98), (214, 82), (252, 92), (284, 104), (196, 124), (264, 122))):
        gold_leaf(img, x, y, k)
    glider(img, 186, 46, 0.94, 26, (74, 42), (-72, -22))
    out.append(img)
    img = field()  # 5: gone, as memories go
    glider(img, 160, 30, 0.8, 28, (60, 26), (-80, -30), 0.45)
    for x in (270, 226, 180):
        flat(img, strip([at(x + 14, 142, 42, a, 0.9) for a in along(130, 235, 24)], 2) & (DOWN % 9 < 5), FX["wind"][3])
    for k, (x, y) in enumerate(((160, 132), (196, 146), (236, 150), (274, 140), (300, 152))):
        gold_leaf(img, x, y, k + 1)
    for k, (x, y) in enumerate(((168, 84), (196, 70), (228, 92), (260, 76), (288, 96), (210, 112), (250, 118))):
        mote(img, x, y, 2 - k % 3, "memory")
    out.append(img)
    return out


def gold_leaf(img: np.ndarray, x: float, y: float, look: int) -> None:
    """A long leaf from a very old tree, lit along its spine."""
    turn = look * 67
    tip, foot = at(x, y, 5, turn), at(x, y, 5, turn + 180)
    mask = pixel.poly(W, H, [tip, at(x, y, 2.4, turn + 70), foot, at(x, y, 2.4, turn - 70)]) | FIELD.stroke(tip, foot)
    flat(img, pixel.grow(mask) & ~mask, FX["memory"][1])
    flat(img, mask, FX["memory"][2])
    flat(img, FIELD.stroke(tip, foot), FX["memory"][4])


# Tessa: a parade ----------------------------------------------------------------------------------------------


# Who marches, what they carry, and in which row of the music they jump.
BAND = (("kitten", "baton"), ("star", "trumpet"), ("bear", "drum"), ("kitten", "flag"), ("bear", "cymbals"), ("star", "bell"), ("kitten", "balloon"))
DRUM = """
.ggggggg.
gwwwwwwwg
gwwwwwwwg
.ggggggg.
.tyttytt.
.ttyttyt.
.tyttytt.
.ggggggg.
"""
TRUMPET = """
g........
gg.......
gygggggg.
gygyyyygg
gg.g..g..
g..gggg..
"""
CYMBAL = """
.g.
gyy
gyw
gyy
.g.
"""
BELL = """
..g..
.gyg.
.gyg.
.gyy.
ggyyy
..b..
"""
BALLOON = """
.ppp.
plppp
plppq
ppppq
.ppq.
..q..
"""
FLAG = """
yy.......
ypppp....
yplpppppp
ypppppp..
ypppp....
yq.......
y........
y........
y........
y........
"""
BAND_INK = {"g": RAMPS["brass"][2], "y": RAMPS["brass"][4], "w": "#fffaf0", "t": RAMPS["ribbon_lilac"][2], "b": RAMPS["brass"][1],
            "p": RAMPS["ribbon_pink"][2], "l": RAMPS["ribbon_pink"][4], "q": RAMPS["ribbon_pink"][1]}


def carries(img: np.ndarray, rows: str, x: float, y: float) -> None:
    small = pixel.new(14, 14)
    pixel.grid(small, 2, 2, rows, BAND_INK)
    solid = small[..., 3] > 0
    pixel.paint(small, pixel.grow(solid) & ~solid, RAMPS["eye"][0])
    pixel.over(img, small, round(x) - 2, round(y) - 2)


def silk_road(x: float, step: float) -> float:
    return 84 + 4.6 * float(steady.sin(x * 0.034 + step * 0.9))


def unroll(img: np.ndarray, x0: float, x1: float, step: float, curl: int) -> None:
    """The ribbon they walk on, seen a little from above, with a roll at one end: -1 left, 1 right, 0 none."""
    top, edge = FX["ribbon"], RAMPS["brass"]
    y = np.array([silk_road(x, step) for x in range(W)])[None, :]
    band = (DOWN + 0.5 > y - 4) & (DOWN + 0.5 < y + 5) & (RIGHT >= x0) & (RIGHT <= x1)
    under = (DOWN + 0.5 >= y + 5) & (DOWN + 0.5 < y + 7) & (RIGHT >= x0) & (RIGHT <= x1)
    whole = band | under
    flat(img, pixel.grow(whole) & ~whole, top[0])
    flat(img, band, top[2])
    flat(img, band & (DOWN + 0.5 < y - 2.4), edge[3])
    flat(img, band & (DOWN + 0.5 > y + 3.4), edge[3])
    flat(img, band & (abs(DOWN + 0.5 - y - 0.4) < 1.6) & ((RIGHT + round(step * 5)) % 16 < 8), top[3])
    flat(img, under, top[1])
    if curl:
        x = x0 if curl < 0 else x1
        cy = silk_road(x, step) - 4
        path = [at(x, cy, 9 * (1 - 0.72 * t), 90 + curl * 480 * t) for t in along(0, 1, 40)]
        roll = strip(path, 3.4, 0.1)
        flat(img, big_disc(x, cy, 10), top[0])
        flat(img, big_disc(x, cy, 9), top[1])
        flat(img, roll, top[3])
        flat(img, roll & ~pixel.shift(roll, 0, 1), top[4])


def marches(img: np.ndarray, who: str, thing: str, x: float, step: int, k: int) -> None:
    beat = (step + k) % 2
    y = silk_road(x, step) + 3 - (5 if beat else 0)
    pose = {"kitten": ("sit", "jump"), "bear": ("sit", "cheer"), "star": ("down", "up")}[who][beat]
    if who == "star":
        y -= 4
    if thing == "balloon":
        flat(img, FIELD.stroke((x + 7, y - 9), (x + 11, y - 23)), "#fffaf0")
        carries(img, BALLOON, x + 9, y - 29)
    if thing == "flag":
        carries(img, FLAG, x - 8, y - 25)
    critters.draw(img, who, pose, x, y)
    if thing == "baton":  # up and down, that is the whole job
        a, b = ((x - 8, y - 5), (x - 12, y - 17)) if beat else ((x - 8, y - 7), (x - 16, y - 11))
        stick = FIELD.stroke(a, b)
        flat(img, pixel.grow(stick) & ~stick, RAMPS["brass"][0])
        flat(img, stick, RAMPS["brass"][4])
        mote(img, b[0], b[1], 2 if beat else 1, "gold")
    if thing == "trumpet":
        carries(img, TRUMPET, x - 16, y - 9 - beat * 2)
    if thing == "drum":
        carries(img, DRUM, x - 9, y - 9)
    if thing == "cymbals":
        carries(img, CYMBAL, x - (13 if beat else 5), y - (12 if beat else 8))
        carries(img, CYMBAL, x + (8 if beat else -1), y - (12 if beat else 8))
        if not beat:
            mote(img, x - 2, y - 13, 2, "gold")
    if thing == "bell":
        carries(img, BELL, x - 10, y - 9 + beat)


def ribbon_parade() -> list[np.ndarray]:
    """Somebody left a ribbon lying about in the sky, and there is a band on it. Nobody can feel tired under a band."""
    out = []
    for i in range(6):
        img = field()
        lead = (474, 424, 376, 338, 306, 0)[i]
        left, right = (452, 400, 352, 314, 290, 296)[i], (536, 536, 536, 528, 484, 372)[i]
        if i < 5:
            unroll(img, left, right, i, -1 if i < 3 else 0)
            for k in reversed(range(len(BAND))):
                x = lead + 25 * k
                if x < min(right - 4, 524):
                    marches(img, *BAND[k], x, i, k)
        else:
            unroll(img, left, right, i, 1)
        if 1 <= i <= 4:
            for k, (x, y) in enumerate(((352, 42), (384, 30), (416, 44), (450, 28), (484, 40), (330, 56))):
                if (k + i) % 3:
                    big_note(img, x - i * 5, y - (i + k) % 3 * 4, ("gold", "ribbon", "lilac")[k % 3], k % 2)
        if i >= 2:  # what falls from a parade
            snips = [(326 + (k * 47 + i * 5) % 164, 94 + (k * 29 + (i - 2) * 19) % 70) for k in range(26 if i < 5 else 14)]
            confetti(img, [q for q in snips if not any(abs(q[0] - x) < 13 and abs(q[1] - y) < 12 for x, y in ((354, 111), (386, 117), (414, 134), (453, 131)))], i)
        if i >= 3:
            for k, (x, y) in enumerate(((338, 112), (373, 122), (406, 116), (438, 130), (474, 132))):
                small_heart(img, x, y + (i - 3) * 9 + k % 2 * 3)
        if i == 5:
            for k, (x, y) in enumerate(((344, 62), (372, 50), (404, 66), (434, 54), (462, 70))):
                mote(img, x, y, 2 - k % 2, "ribbon" if k % 2 else "gold")
        out.append(img)
    return out


NOTES = ("""
..bbb.
..b..b
..b...
..b...
.bb...
bbb...
bb....
""", """
..bbbbbb
..b....b
..b....b
..b....b
.bb...bb
bbb..bbb
bb...bb.
""")


def big_note(img: np.ndarray, x: float, y: float, kind: str, two: int) -> None:
    small = pixel.new(10, 9)
    pixel.grid(small, 1, 1, NOTES[two], {"b": FX[kind][3]})
    solid = small[..., 3] > 0
    pixel.paint(small, pixel.grow(solid) & ~solid, FX[kind][0])
    pixel.over(img, small, round(x) - 5, round(y) - 4)


def small_heart(img: np.ndarray, x: float, y: float) -> None:
    small = pixel.new(9, 8)
    pixel.grid(small, 1, 1, HEART, letters("sblg", "rose"))
    solid = small[..., 3] > 0
    pixel.paint(small, pixel.grow(solid) & ~solid, FX["rose"][0])
    pixel.over(img, small, round(x) - 4, round(y) - 4)


EFFECTS = {
    "wild_call_manta": wild_call_manta, "crosscurrent": crosscurrent, "dino_call_pteranodon": dino_call_pteranodon, "ribbon_parade": ribbon_parade,
    "dawn_ward": dawn_ward, "null_decree": null_decree, "dawn_array": dawn_array, "bowl_over": bowl_over,
    "avalanche_slam": avalanche_slam, "harpoon_drag": harpoon_drag, "static_wall": static_wall, "core_starlight": core_starlight,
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
