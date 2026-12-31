"""Effects of the abilities learned on Crownhaven Atoll, and the Tideglass Core waking.

Levi has no magic of his own: what glows is the cell in his hammer and the lights of his gauntlet, crystal cyan with
sea spray. Jen draws thin lines of white gold, clock faces and star diagrams; time that runs slowly is violet.
Ground Swell, Coral Haven and the T-Rex fill the whole screen: 640x240, enemies near x = 180 to 290, the party near
x = 350 to 460. All of them stand with their feet between y = 145 and 170, and below that lies the menu.
"""

from __future__ import annotations

import json
import math

import numpy as np

import crownhaven_magic as magic
import make_battle_corin as corin
import make_battle_dogs as dogs
import make_battle_tessa as tessa
import palette
import pixel
import steady
import tidewright_signs as signs
from crownhaven_magic import at, clock_hand, diagram, dial, orrery, oval, sweep, wire
from effects import (C, FEET, FX, RIG, S, arc, around, burst, crumbs, disc, drop, flat, frame, lay, leaf, light, mote, petals, puff, ribbon, ring, shrink, spokes, stone,
                     streak, swell)
from dinosaurs import Beast, body
from fighter import Pose
from make_effects_abilities import ROWS, steel_shield
from make_effects_mistwood import FIELD, H, W, bezier, big_disc, big_swirl, field, ghost
from make_effects_port_brass import COLS, along, heart, silk
from make_effects_status import STAR_SMALL, letters, picture
from make_effects_story import rays
from make_effects_syncs_mistwood import small
from palette import RAMPS
from rig import Point

BOARD = (ROWS + COLS) % 2 == 0  # every other pixel, for what is on its way out


# Levi ----------------------------------------------------------------------------------------------


def broken_ground(img: np.ndarray, deep: float, whole: bool = True) -> None:
    """Slabs of the ground that have tipped into a hole. `deep` is how far their inner edges hang."""
    rock = RAMPS["rock"]
    if whole:
        flat(img, disc(C, FEET + 2, 20, 4.6 + deep * 0.1), rock[0])
    for s in (-1, 1):
        for out, far, near, low in ((29, -3, 14, 0), (22, 5, 9, 5)):
            slab = [(C + s * out, FEET + far - deep * 0.55), (C + s * (out - 8), FEET + far - 3 - deep * 0.4), (C + s * near, FEET + low - 2 + deep * 0.3), (C + s * (near + 5), FEET + low + 3 + deep * 0.2)]
            layer = pixel.new(S, S)
            mask = pixel.poly(S, S, slab)
            flat(layer, mask, rock[3] if s < 0 else rock[2])
            flat(layer, mask & ~pixel.shift(mask, 0, 1), rock[4] if s < 0 else rock[3])
            flat(layer, mask & ~pixel.shift(mask, 0, -2), rock[1])
            lay(img, [layer])
    for a, b in (((6, FEET + 6), (0, FEET + 4)), ((58, FEET + 6), (63, FEET + 5)), ((30, FEET + 7), (28, 63)), ((40, FEET + 6), (43, 63))):
        flat(img, RIG.stroke(a, b), rock[0])


def anchor_drop() -> list[np.ndarray]:
    """First the shadow, and a long breath. Then an anchor of light as tall as a door, and the ground gives."""
    out = []
    for i in range(8):
        img = frame()
        low = (0, 21, FEET + 3, FEET + 7, FEET + 6, FEET + 6, FEET + 6, 0)[i]
        if i < 2:  # it is up there somewhere
            r = (9, 17)[i]
            light(img, ring(C, FEET + 1, r, r * 0.28, 2.2), "cell", heart=1)
            if i:
                light(img, ring(C, FEET + 1, r * 0.5, r * 0.14, 1.6), "cell", rim=False, heart=0)
        if i == 0:
            for x, y in ((20, 13), (32, 19), (44, 13)):
                light(img, streak((x, -8), (x, y), 3, 0.8), "cell", heart=1)
        if i == 1:
            for x, y in ((11, 4), (53, 4), (22, -4), (42, -4)):
                light(img, streak((x, -12), (x, y + 9), 3, 0.7), "cell", heart=1)
        if i < 2:
            img[(ROWS < 3) & (COLS % 2 == 0) | (ROWS < 6) & (COLS % 4 == 0) | (ROWS < 1)] = 0
        if i == 2:  # everything under it goes sideways
            light(img, burst(C, FEET - 3, 36, 19, 13, -90, 0.8, 0.3) & (ROWS < FEET + 4), "hit")
            light(img, ring(C, FEET + 2, 31, 7, 3), "cell", heart=1)
        if 3 <= i <= 6:
            broken_ground(img, (0, 0, 0, 9, 7, 5, 3)[i])
        if 1 <= i <= 6:
            mask = magic.anchor_mask(img, C, low, 50)
            if i >= 3:  # its arms are in the ground
                mask &= ROWS < FEET + 2
            if i < 5:
                light(img, mask, "cell", heart=2)
            elif i == 5:
                light(img, mask & ((ROWS + COLS) % 5 < 3), "cell", rim=False, heart=0)
            else:
                flat(img, mask & ((ROWS * 2 + COLS) % 5 == 0), FX["cell"][2])
        if i == 3:
            light(img, ring(C, FEET, 31, 8, 2.4) & (ROWS > FEET - 1), "cell", heart=1)
        if i in (3, 4, 5):  # stones and spray
            age = i - 3
            for k, (x, y, dx, dy) in enumerate(((13, 38, -4, -9), (50, 37, 5, -10), (22, 30, -3, -9), (43, 28, 3, -7), (6, 46, -3, -4), (57, 46, 3, -4))):
                stone(img, x + dx * age, y + dy * age + 6 * age * age, k)
            for k, (x, y, dx) in enumerate(((17, 24, -3), (48, 22, 3), (9, 30, -3), (55, 30, 3), (26, 14, -1), (39, 12, 1))):
                if (k + age) % 3 or age == 0:
                    drop(img, x + dx * age, y - 5 * age + 5 * age * age, 3 - age, "cell")
        if i in (4, 5, 6):
            for s in (-1, 1):
                puff(img, C + s * (22 + (i - 4) * 4), FEET + 1 - (i - 4) * 2, (6, 5, 3.4)[i - 4])
        if i >= 6:
            for x, y, size in ((25, 24, 1), (39, 18, 1), (32, 8, 0), (18, 34, 0), (47, 32, 0)):
                mote(img, x, y - (i - 6) * 6, size if i == 6 else 0, "cell")
        if i == 7:
            crumbs(img, [(8, 56), (22, 59), (40, 60), (55, 57), (31, 57)])
            for a, b in (((20, FEET + 3), (30, FEET + 4)), ((36, FEET + 3), (46, FEET + 5))):
                flat(img, RIG.stroke(a, b), RAMPS["rock"][1])
        out.append(img)
    return out


def gauntlet_rush() -> list[np.ndarray]:
    """One of three punches, so it has to be quick: bronze, a bang, and the sparks of three small lamps."""
    out = []
    for i in range(5):
        img = frame()
        x = (43, 21, 17, 36, 0)[i]
        if i == 0:
            for y, long in ((22, 12), (32, 20), (42, 12)):
                light(img, streak((66, y), (42 - long, y), 3, 0.25), "cell", heart=1)
        if i == 1:
            light(img, burst(19, 32, 27, 11, 9, 180, 1, 0.35), "hit")
        if i == 2:
            light(img, burst(17, 32, 33, 13, 11, 196, 1, 0.4), "hit")
            light(img, oval(img, 18, 32, 9, 25, 3, 0, (90, 270)), "cell", heart=1)
        if i == 3:
            light(img, spokes(17, 32, 17, 31, 11, 196, 4, every=0.4), "hit", heart=1)
            light(img, oval(img, 14, 32, 11, 29, 2, 0, (100, 260)), "cell", heart=0)
        if i < 4:
            magic.fist(img, x, 32, 3 if i else 2)
        if i == 2:
            for y in (17, 47):
                light(img, streak((64, y), (34, y), 2.4, 0.3), "cell", rim=False, heart=0)
        if i in (3, 4):
            for k, (px, py) in enumerate(((8, 12), (26, 7), (4, 26), (6, 44), (24, 56), (36, 14), (35, 51))):
                q = i - 3
                mote(img, px + (px - 17) * 0.18 * q, py + (py - 32) * 0.16 * q, max(2 - k % 2 - q, 0), "cell" if k % 3 else "hit")
        out.append(img)
    return out


FAN = {
    "stand": """
...hhhh..
..hhhhhh.
.hhhhhhhh
.hssssshh
.hxssxshh
.sessesh.
sssssssh.
.ssrrss..
..rrrr...
..rrrr...
.rrrrrr..
.rrrrrr..
rrrrrrrr.
..s..s...
..k..k...
""",
    "sway": """
.....hhhh.
...hhhhhhh
..shhhhhhh
.ssssssshh
.sxxssxxhh
..sesssess
...ssoss..
...rrrrs..
...rrrr.s.
..rrrrr...
..rrrrrr..
.rrrrrr...
.rrrrrrr..
..s..s....
..k..k....
""",
    "down": """
k.....rr........
sk...rrrr.......
.ss.rrrrrrs.hhh.
..srrrrrrrsshhhh
...rrrrrrssxsshh
...rrrrrrsssshhh
....rrrrrssxsshh
.........ss.hhh.
""",
}
FAN_INK = {"h": RAMPS["hair_brown"][3], "s": RAMPS["skin"][2], "e": RAMPS["coral_pink"][2], "x": RAMPS["eye"][0], "o": RAMPS["skin"][0], "r": RAMPS["bougainvillea"][2],
           "k": RAMPS["leather"][1]}


def back_row(img: np.ndarray, r: float, act: int, thud: bool) -> None:
    """Somebody in the last row, seen as through a spyglass: she stands, she sways, and there she lies."""
    x, y = 52, 11
    inside = disc(x, y, r)
    view = frame()
    flat(view, inside, RAMPS["shallow"][3])
    flat(view, inside & (ROWS > 10), RAMPS["cream"][2])
    flat(view, inside & (ROWS == 11), RAMPS["cream"][3])
    if thud:
        for px in (46, 52, 58):
            puff(view, px, 16, 2.4)
    if act < 2:
        picture(view, FAN["sway" if act else "stand"], FAN_INK, x, 12)
    else:
        picture(view, FAN["down"], FAN_INK, x, 15)
    view[~inside] = 0
    flat(img, pixel.grow(pixel.grow(inside)) & ~inside, RAMPS["crown_brass"][0])
    flat(img, pixel.grow(inside) & ~inside, RAMPS["crown_brass"][3])
    pixel.over(img, view)


def big_arm(img: np.ndarray, bulge: float, up: float) -> None:
    """What everybody is supposed to look at: an arm in bronze and lamps, elbow out. `up` 0 has it still half bent."""
    elbow = (8.4, 38)
    hand = (8.4 - (1 - up) * 3, 18 + (1 - up) * 6)
    lines = [RIG.limb([(27, 38), (18, 38.6), elbow], [8.4, 7.6, 7.4], "skin_tan", dark=2)]
    if bulge:  # the point of it all
        top = 36 - bulge * 0.5
        lines.append(RIG.limb([(15.4, top + 0.6), (20.6, top)], [5.4 + bulge, 6 + bulge], "skin_tan", line=False, dark=2))
        lines.append(RIG.limb([(15, top - bulge * 0.34), (18, top - bulge * 0.44)], [1.8, 1.8], "skin", line=False, lit=0, dark=0))
    lines.append(RIG.limb([(28, 32.6), (28, 41.6)], [4, 4], "cream"))
    lines.append(RIG.limb([(31, 31.6), (31, 42.6)], [4, 4], "coat_blue"))
    lines.append(RIG.limb([elbow, (elbow[0] * 0.4 + hand[0] * 0.6, elbow[1] * 0.4 + hand[1] * 0.6), hand], [7.6, 8.6, 6.4], "crown_brass", dark=2))
    lines.append(RIG.limb([(hand[0] + 0.6, hand[1] - 3), (hand[0] + 4.6, hand[1] - 2.4)], [8.4, 7.4], "crown_brass", dark=2))
    for v in (-5.6, -2.8, 0):
        lines.append(RIG.limb([(hand[0] + 3, hand[1] + v), (hand[0] + 6.4, hand[1] + v)], [2.8, 3], "crown_brass"))
    whole = pixel.stack(lines, palette.LINE_OF)
    for t in (0.22, 0.52, 0.82):  # three lamps
        x, y = elbow[0] + (hand[0] - elbow[0]) * t, elbow[1] + (hand[1] - elbow[1]) * t
        flat(whole, disc(x, y, 1.9), FX["cell"][1])
        flat(whole, disc(x, y, 1.1), FX["cell"][3])
    solid = whole[..., 3] > 0
    flat(img, pixel.grow(solid, True), FX["hit"][3])  # it is only what they see in their minds
    flat(img, pixel.grow(pixel.grow(solid, True)) & ~pixel.grow(solid, True), FX["hit"][2])
    pixel.over(img, whole)


def show_off() -> list[np.ndarray]:
    """He flexes. Stars come out in the middle of the day, and in the back row somebody lies down for a while."""
    out = []
    for i in range(8):
        img = frame()
        if 2 <= i <= 4:
            light(img, spokes(15, 28, 20, (29, 33, 31)[i - 2], 12, i * 8, 4.4, every=0.4) & (COLS < 34), "hit", heart=1)
        if 1 <= i <= 5:
            big_arm(img, (0, 1, 4.6, 6.4, 5.4, 5.8)[i], (0, 0.2, 1, 1, 1, 1)[i])
        if i == 0:
            light(img, spokes(11, 26, 0, 8, 4, 0, 3), "hit", heart=2)
        if i in (3, 5):  # a glint on the lamps
            mote(img, 6, 14, 3, "cell")
        stars = {2: ((26, 5, 0), (5, 3, 1)), 3: ((28, 4, 1), (17, 3, 0), (2, 47, 0)), 4: ((31, 5, 0), (22, 3, 1), (4, 49, 1), (18, 50, 0)), 5: ((29, 4, 0), (19, 3, 0), (12, 52, 1)), 6: ((26, 5, 0), (18, 10, 1), (8, 40, 0))}.get(i, ())
        for x, y, big in stars:
            if big:
                picture(img, STAR_SMALL, letters("sblg", "gold"), x, max(y, 4))
            else:
                mote(img, x, max(y, 3), 2, "light")
        if i < 7:
            back_row(img, (4, 8, 10.4, 10.4, 10.4, 10.4, 7)[i], 0 if i < 3 else 1 if i == 3 else 2, i == 4)
        if i in (2, 3):  # her heart is already out of the picture
            heart(img, 39, 8 - (i - 2) * 4)
        if 4 <= i < 7:
            heart(img, (60, 40, 58)[i - 4], (26, 7, 28)[i - 4])
        if i == 6:
            for x, y, size in ((9, 14, 2), (16, 29, 1), (8, 38, 1), (24, 34, 1)):
                mote(img, x, y, size, "cell")
        if i == 7:
            for x, y in ((12, 10), (36, 3), (6, 30)):
                mote(img, x, y, 0, "light")
        out.append(img)
    return out


def seams(lift: int) -> np.ndarray:
    """The joints between the blocks of something huge: 42 wide, and higher than the picture."""
    up = 56 - ROWS - lift
    even = (up // 13) % 2 == 0
    mask = up % 13 == 0
    mask = mask | np.where(even, (COLS == 31) | (COLS == 32), (COLS == 20) | (COLS == 43)) | (COLS == 11) | (COLS == 52)
    return mask & (up >= 0) & (COLS >= 11) & (COLS <= 52)


def heavy_lift() -> list[np.ndarray]:
    """For the map. Three lamps at the foot of something huge. Their light runs into it, from joint to joint, and then
    it is no longer standing on the ground."""
    out = []
    yy, xx = np.mgrid[0:S, 0:S]
    for i in range(8):
        img = frame()
        lift = (0, 0, 0, 0, 0, 2, 5, 0)[i]
        lit = (1, 3, 3, 3, 3, 3, 0, 0)[i]
        far = steady.hypot((xx + 0.5 - C) * 1.25, yy + 0.5 - 55 + lift)
        joints = seams(lift)
        if 2 <= i <= 4:
            r = (20, 40, 62)[i - 2]
            flat(img, joints & (far <= r - 9), FX["cell"][2])
            front = joints & (far <= r) & (far > r - 9)
            light(img, front, "cell", heart=0)
            flat(img, front, FX["cell"][4])
        if i == 5:
            light(img, joints, "cell", heart=0)
        if i == 6:
            flat(img, joints & ((ROWS + COLS) % 6 < 3), FX["cell"][2])
        if i in (4, 5, 6):  # light in the gap that opens below it
            y, long = 58, (12, 27, 29)[i - 4]
            for s in (-1, 1):
                light(img, streak((C - s * 2, y), (C + s * long, y), (3, 6, 4.4)[i - 4], 0.25), "cell", heart=2)
        if i in (5, 6):  # and dust falls out of its seams
            for k, x in enumerate((5, 9, 20, 43, 55, 59)):
                y0 = 12 + k * 5 % 13 + (i - 5) * 11
                flat(img, RIG.stroke((x, y0), (x, y0 + 6 + k % 3 * 2)) & (ROWS % 4 < 3), FX["dust"][3])
            for s in (-1, 1):
                puff(img, C + s * 27, 60, 4.4 + (i - 5))
                puff(img, C + s * 20, 61, 3)
                for k in range(2):  # up, both sides at once
                    x, y = C + s * 26, 34 - (i - 5) * 9 + k * 8
                    light(img, ribbon([(x - 4, y + 4), (x, y), (x + 4, y + 4)], [1.6, 2.8, 1.6]), "cell", heart=1 if i == 5 else 0)
        for k in range(lit):
            light(img, disc((32, 24, 40)[k], 49.5, 3.4 if i == 1 else 2.8), "cell", heart=2)
        if i == 1:
            light(img, ring(C, 49.5, 17, 8, 1.6), "cell", rim=False, heart=0)
        if i == 7:
            for k, (x, y) in enumerate(((18, 8), (46, 7), (32, 14), (10, 25), (54, 26))):
                mote(img, x, y, k % 2, "cell")
            puff(img, 6, 60, 3)
            puff(img, 58, 60, 3)
            crumbs(img, [(20, 60), (42, 61), (33, 58)])
        out.append(img)
    return out


# Jen -----------------------------------------------------------------------------------------------


def light_lance() -> list[np.ndarray]:
    """The rings of the orrery fall into line, one, two, three. What stands at the end of that line has a problem."""
    out = []
    ox, oy, tx, ty = 52, 14, 27, 37
    dx, dy = tx - ox, ty - oy
    n = float(steady.hypot(dx, dy))
    ux, uy = dx / n, dy / n
    end = (ox + ux * 41, oy + uy * 41)
    for i in range(8):
        img = frame()
        if i == 2:  # a line, no thicker than in a drawing
            wire(img, RIG.stroke((ox, oy), end), "chart", 3)
            diagram(img, tx, ty, 9, 20)
        if i in (3, 4, 5):
            wide = (9, 12, 5)[i - 3]
            beam = ribbon([(ox, oy), (tx, ty), end], [wide * 0.55, wide, wide * 0.5])
            pixel.paint(img, pixel.grow(pixel.grow(beam)) & ~beam, FX["chart"][1])
            pixel.paint(img, pixel.grow(beam) & ~beam, FX["chart"][2])
            flat(img, beam, FX["cell"][3])
            core = beam
            for _ in range((2, 3, 1)[i - 3]):
                core = shrink(core)
            flat(img, core, "#ffffff")
            for k, t in enumerate((10, 20)):  # rings that the light passes through
                x, y = ox + ux * (t + (i - 3) * 3), oy + uy * (t + (i - 3) * 3)
                r = (6.4, 8.4)[k] + (i - 3) * 1.6
                edge = oval(img, x, y, r, r * 0.42, 1.3, float(steady.arctan2(uy, ux)) * 180 / math.pi + 90)
                wire(img, edge, "chart", 3 if i < 5 else 2, rim=i < 5)
        if i in (3, 4):
            light(img, burst(tx, ty, (17, 24)[i - 3], (7, 9)[i - 3], 8, 22.5 * (i - 3), 1, 0.45), "chart")
            flat(img, disc(tx, ty, (5, 7)[i - 3]), "#ffffff")
            for k, turn in enumerate((94, 136, 178)):  # and leaves on the other side as splinters
                far = (19, 28)[i - 3] + k % 2 * 4
                light(img, streak(at(tx, ty, 9, turn), at(tx, ty, far, turn), 4, 0.4), "cell", heart=1)
        if i == 5:
            light(img, spokes(tx, ty, 13, 27, 8, 22.5, 3, every=0.4), "chart", heart=1)
        if i in (5, 6, 7):  # it leaves a small constellation
            spots = ((8, 44), (18, 26), (30, 50), (44, 40), (38, 22))
            if i == 6:
                mask = np.zeros((S, S), bool)
                for a, b in zip(spots, spots[1:]):
                    mask |= RIG.stroke(a, b)
                wire(img, mask & (COLS % 6 < 4), "chart", 2, rim=False)
            for k, (x, y) in enumerate(spots):
                if i < 7 or k % 2 == 0:
                    mote(img, x, y, (0, 2, 1)[i - 5] if i < 7 else 0, "chart")
        if i < 6:
            turn = (75, 40, 8, 0, 0, 20)[i]
            orrery(img, ox, oy, 8.4, turn, (0, 1, 2, 2, 2, 1)[i])
            if i in (0, 1):
                for k in range(4):  # the light collects
                    q = (17, 13)[i]
                    x, y = at(ox, oy, q, 45 + 90 * k + i * 30)
                    mote(img, x, y, 1, "chart")
        out.append(img)
    return out


def slow_hour() -> list[np.ndarray]:
    """A clock closes around them, and its hand sweeps, walks, creeps, and thinks about the next step."""
    out = []
    angles = (-90, 60, 168, 236, 274, 292, 298, 298)
    for i in range(8):
        img = frame()
        a, before = angles[i], angles[i - 1] if i else -90
        r = (14, 23, 28, 28, 28, 28, 28, 29)[i]
        if 1 <= i <= 4:
            sweep(img, C, 32, r, r, before, a, "hour", 0.18, 2 if i < 4 else 1)
        if i < 6:
            dial(img, C, 32, r, r, "hour", 12, 0, 2.2 if i < 5 else 1.6, 0.16, 3 if i < 3 else 2)
        else:  # it lets go of them, very slowly
            flat(img, ring(C, 32, r, r, 1.4, 12, 0.6 if i == 6 else 0.26, 0.1), FX["hour"][2])
        if i < 7:
            clock_hand(img, C, 32, r * 0.78, r * 0.78, a, 3.6 if i < 5 else 2.6, "hour")
            clock_hand(img, C, 32, r * 0.48, r * 0.48, (-90, -60, -36, -20, -12, -8, -7, 0)[i], 3.6, "dream")
            light(img, disc(C, 32, 2.4), "hour", heart=2)
        if i >= 3:  # sand that hangs in the air
            for k, (x, y0) in enumerate(((9, 9), (18, 3), (28, 7), (40, 2), (52, 7), (58, 16), (4, 19))):
                y = y0 + (0, 6, 10, 12, 13)[i - 3] + k % 3 * 2
                if (k + i) % 4 or i < 6:
                    pixel.put(img, x, y, FX["chart"][3])
                    pixel.put(img, x, y - 1, FX["chart"][2])
        out.append(img)
    return out


def quicken() -> list[np.ndarray]:
    """The same clock, wound up the other way: its hands start to race, until there is only a wheel, and the wheel lets go."""
    out = []
    for i in range(8):
        img = frame()
        a, trail = ((-90, 0), (-38, 52), (95, 133), (330, 235), (30, 0), (75, 0), (0, 0), (0, 0))[i]
        r = (16, 24, 28, 28, 28, 28, 0, 0)[i]
        if i < 4:
            if trail:
                sweep(img, C, 32, r, r, a - trail, a, "cell", 0.3 if i < 3 else 0.66, 2)
            dial(img, C, 32, r, r, "chart", 12, 0, 1.8, 0.16)
            clock_hand(img, C, 32, r * 0.5, r * 0.5, (-90, -70, 10, 150)[i], 2.8, "chart")
            clock_hand(img, C, 32, r * 0.84, r * 0.84, a, 3, "cell")
            light(img, disc(C, 32, 2), "chart", heart=1)
        if i in (2, 3):  # the tip leaves a trail of its own
            light(img, arc(C, 32, r - 3, r - 3, a - trail * 0.6, a, 5, 0.9), "cell", heart=2)
        if i in (4, 5):  # nobody can read this any more
            for k in range(3):
                t = a + 120 * k
                light(img, arc(C, 32, 27, 27, t, t + 96, 6, 0.8), "cell" if i == 4 else "chart")
                light(img, arc(C, 32, 18, 18, t + 40, t + 120, 4, 0.8), "chart" if i == 4 else "cell", heart=1)
            for k in range(12):
                x, y = at(C, 32, 31, 30 * k + i * 9)
                if i == 5:
                    light(img, streak(at(C, 32, 24, 30 * k + 45), at(C, 32, 35, 30 * k + 52), 2.6, 0.4), "chart", rim=False, heart=0)
                mote(img, x, y, 0, "chart")
        if i in (5, 6, 7):  # and everything points upward
            for k, x in enumerate((6, 13, 51, 58, 22, 42)):
                long = (18, 24, 9)[i - 5] - k % 3 * 4
                low = (62, 44, 17)[i - 5] - k * 7 % 9
                if i < 7 or k % 2 == 0:
                    light(img, streak((x, low), (x, low - long), 3.4 if i < 7 else 1.6, 0.75), "cell" if k % 2 else "chart", rim=i < 7, heart=1 if i < 7 else 0)
        if i == 6:
            light(img, ring(C, 32, 31, 31, 1.6, 12, 0.5, 0.1), "chart", rim=False, heart=0)
            for k in range(3):  # quick, quick, quick
                y = 57 - k * 6
                light(img, ribbon([(C - 5, y + 4), (C, y), (C + 5, y + 4)], [1.8, 3, 1.8]), "chart", heart=1)
        if i == 7:
            for x, y1, size in ((9, 28, 1), (55, 25, 1), (26, 40, 0), (40, 46, 0)):
                mote(img, x, y1, size, "cell")
        out.append(img)
    return out


SPOT = (24, 24)


def read_weakness() -> list[np.ndarray]:
    """She opens a diagram over them, turns it, tries here, tries there. "Ah," she says."""
    out = []
    pins = ((32, 6), (52, 15), (58, 36), (44, 55), (20, 56), (6, 37), (12, 14))
    wander = ((0, 0), (0, 0), (47, 22), (42, 46), (21, 42), SPOT, SPOT, SPOT)
    for i in range(8):
        img = frame()
        turn = (0, 0, 8, 20, 30, 34, 34, 34)[i]
        if i == 0:
            for k, (x, y) in enumerate(pins):
                mote(img, x, y, 2 if k % 3 == 0 else 1, "chart")
        if i == 1:  # she joins the dots
            mask = np.zeros((S, S), bool)
            for a, b in zip(pins, pins[1:] + pins[:1]):
                mask |= RIG.stroke(a, b)
            wire(img, mask, "chart", 2)
            for x, y in pins:
                mote(img, x, y, 2, "chart")
        if 2 <= i <= 5:
            wire(img, oval(img, C, 32, 29.6, 29.6, 1.4), "chart", 3)
            diagram(img, C, 32, 27, turn, thin=True)
            for k in range(4):  # compass points, as on her robe
                x, y = at(C, 32, 29.6, turn * 2 + 90 * k)
                light(img, disc(min(max(x, 2.5), 61.5), min(max(y, 2.5), 61.5), 2), "chart", heart=1)
        if i == 6:
            flat(img, oval(img, C, 32, 29.6, 29.6, 1.4, 0, None, 14, 0.5), FX["chart"][2])
            rest = frame()
            diagram(rest, C, 32, 27, turn)
            keep = (rest[..., 3] > 0) & ((ROWS * 2 + COLS) % 7 < 2)
            img[keep] = rest[keep]
        if i >= 2:  # the lens
            x, y = wander[i]
            if i < 5:
                wire(img, oval(img, x, y, 6.4, 6.4, 1.6), "cell", 3)
                for k in range(4):
                    wire(img, RIG.stroke(at(x, y, 5, 90 * k), at(x, y, 9, 90 * k)), "cell", 3, rim=False)
                if i == 4:  # something is over there
                    mote(img, *SPOT, 2, "rose")
            else:
                r = (12, 6, 6)[i - 5]
                if i == 5:
                    light(img, burst(x, y, 9, 4, 8, 0), "rose")
                light(img, disc(x, y, (3.4, 2.4, 1.8)[i - 5]), "rose", heart=2)
                if i == 6:
                    light(img, oval(img, x, y, 9, 9, 1.8), "rose", heart=0)
                for k in range(4):  # four wedges close in on it
                    tip, left, right = at(x, y, r, 90 * k + 45), at(x, y, r + 8, 90 * k + 32), at(x, y, r + 8, 90 * k + 58)
                    if i < 7:
                        light(img, pixel.poly(S, S, [tip, left, right]), "rose", heart=1)
                    else:
                        flat(img, pixel.poly(S, S, [tip, left, right]), FX["rose"][2])
        out.append(img)
    return out


def decode() -> list[np.ndarray]:
    """For the map. Letters that nobody has read for a thousand years light up one after the other, and turn into plain light."""
    out = []
    spots = [(13 + k % 3 * 19, 19 + k // 3 * 22) for k in range(6)]
    # Of each letter: when it is touched. Its age decides how it looks.
    for i in range(8):
        img = frame()
        for k, (x, y) in enumerate(spots):
            age = i - 0.5 * k
            mask = np.zeros((S, S), bool)
            sign = signs.letter(k)
            mask[y - 4:y + 5, x - 4:x + 5] = sign
            if age < 0.6:  # dust in old grooves
                flat(img, pixel.shift(mask, 1, 1) & ~mask, FX["cell"][0])
                flat(img, mask, FX["cell"][1])
            elif age < 1.6:
                light(img, mask, "chart", heart=0)
                wire(img, oval(img, x, y, 7.6, 7.6, 1.2), "chart", 3)
            elif age < 3:
                flat(img, pixel.grow(pixel.grow(mask)) & ~pixel.grow(mask) & BOARD, FX["cell"][2])
                wire(img, mask, "cell", 4)
            elif age < 4.4:  # the same thing, in everybody's words: three lines of light
                for r, long in enumerate((13, 11, 6)):
                    line = np.zeros((S, S), bool)
                    line[y - 4 + r * 4, x - 6:x - 6 + long] = True
                    wire(img, line, "cell", 4)
            else:  # and up it goes
                rise = (age - 4.4) * 5
                for r, long in enumerate((13, 11, 6)):
                    if r * 2 < 5 - (age - 4.4):
                        line = np.zeros((S, S), bool)
                        top = round(y - 4 + r * 4 - rise)
                        if top > 0:
                            line[top, x - 6:x - 6 + long] = True
                            flat(img, line & (COLS % 4 < 3), FX["cell"][3])
        if i >= 6:
            for x, y, size in ((10, 8, 1), (30, 4, 1), (52, 10, 1), (40, 20, 0), (18, 24, 0), (58, 32, 0)):
                mote(img, x, y + (7 - i) * 5, size, "chart")
        out.append(img)
    return out


# The others ----------------------------------------------------------------------------------------


def in_light(art: np.ndarray, kind: str, steps: tuple[int, ...] = (0, 46, 84, 128, 190)) -> np.ndarray:
    """A sprite painted in one ramp, from its dark lines to its lightest spots."""
    out = pixel.new(art.shape[1], art.shape[0])
    solid = art[..., 3] > 0
    glow = art[..., 0] * 0.3 + art[..., 1] * 0.59 + art[..., 2] * 0.11
    for floor, shade in zip(steps, FX[kind]):
        pixel.paint(out, solid & (glow >= floor), shade)
    return out


def vine(img: np.ndarray, path: list[Point], share: float, wide: float, leaves: bool = True) -> Point:
    """A vine that has grown along `path` as far as `share`. Returns where its tip is."""
    path = path[:max(2, round(len(path) * share))]
    n = len(path)
    if leaves:
        for k in range(3, n - 1, 4):
            (x, y), (x2, y2) = path[k], path[k + 1]
            side = 1 if k // 4 % 2 else -1
            dx, dy = x2 - x, y2 - y
            d = float(steady.hypot(dx, dy)) or 1
            tip = (x - dy / d * 7 * side + dx / d * 4, y + dx / d * 7 * side + dy / d * 4)
            light(img, streak((x, y), tip, 4.4, 0.5), "emerald", heart=1)
    lay(img, [RIG.limb(path, [wide * (1 - 0.72 * k / n) + 0.6 for k in range(n)], "emerald_bloom", dark=1)])
    return path[-1]


def blossom(img: np.ndarray, x: float, y: float, r: float, turn: float) -> None:
    light(img, petals(x, y, r, 0.42, 5, turn), "emerald", heart=2)
    flat(img, disc(x, y, max(r * 0.28, 1)), FX["chart"][2])
    pixel.put(img, round(x - 0.5), round(y - 0.5), "#ffffff")


# Where the five vines start, bend and end; the outer two lash over what stands between them.
VINES = [bezier((8, 61), (2, 38), (10, 16), (30, 13), 24), bezier((56, 61), (63, 36), (52, 10), (36, 16), 24), bezier((20, 60), (12, 46), (30, 38), (45, 40), 20),
         bezier((44, 61), (54, 48), (36, 32), (17, 30), 20), bezier((32, 62), (26, 50), (40, 46), (50, 52), 14)]


def emerald_bloom() -> list[np.ndarray]:
    """The seed says one word, and under every enemy the ground remembers that it was a jungle once."""
    out = []
    for i in range(8):
        img = frame()
        share = (0, 0.3, 0.72, 1, 1, 1, 0.8, 0)[i]
        if i < 3:  # green light in the ground
            r = (12, 19, 25)[i]
            light(img, disc(C, FEET + 3, r, r * 0.22) & (BOARD | (i < 2)), "emerald", rim=i < 2, heart=2 if i == 0 else 1)
            for k, (x, y) in enumerate(((10, 58), (54, 59), (24, 61), (42, 56))):
                light(img, streak((C, FEET + 3), (x + (x - C) * 0.1 * i, y), 2.4, 0.4), "emerald", rim=False, heart=1)
        if i == 2:
            light(img, burst(C, 40, 25, 10, 9, 10, 0.9, 0.35), "emerald")
        if i == 3:
            light(img, burst(C, 32, 30, 11, 11, 4, 1, 0.4), "emerald")
        if 0 < i < 6:
            for k in (1, 0, 3, 4, 2):
                vine(img, VINES[k], share, 5.6 if k < 2 else 4.6, i > 1)
        if i == 6:  # they go back as fast as they came
            whole = frame()
            for k in (1, 0, 3, 2):
                vine(whole, VINES[k], share, 3.4, False)
            keep = (whole[..., 3] > 0) & ((ROWS + COLS * 2) % 5 < 2)
            img[keep] = whole[keep]
        if i in (1, 2):
            for k, (x, y) in enumerate(((9, 44), (54, 42), (22, 38), (44, 36), (32, 46))):
                stone(img, x + (x - C) * 0.12 * (i - 1), y - 9 * (i - 1), k)
        if i in (3, 4, 5):
            for k, (x, y, r) in enumerate(((31, 13, 8), (46, 40, 7), (17, 30, 7), (8, 40, 5), (57, 34, 5.4), (50, 52, 5))):
                size = r * ((0.55, 1, 1)[i - 3])
                blossom(img, x, y, size, 72 * k / 6 + i * 6)
        if i in (5, 6, 7):  # petals and leaves are left in the air
            for k, (x, y) in enumerate(((20, 8), (42, 20), (8, 26), (55, 28), (28, 34), (46, 44), (14, 46))):
                q = i - 5
                if k % (q + 1) == 0 or q < 2:
                    leaf(img, x + (3, -2)[k % 2] * q, y + 6 * q, k + q, "emerald")
        if i in (4, 6, 7):
            for x, y, size in ((14, 12, 2), (50, 8, 2), (60, 48, 1), (4, 54, 1), (33, 26, 1)):
                mote(img, x, y - (i - 4) * 2, max(size - (i > 6), 0), "emerald")
        if i >= 6:
            crumbs(img, [(12, 59), (30, 61), (47, 60), (24, 57)])
        out.append(img)
    return out


def coil(img: np.ndarray, first: float, last: float, phase: float, wide: float) -> None:
    """The streak that he has become: it winds up around him from the ground, from `first` to `last` of two and a half rounds,
    and grows thicker toward the place where he is now. Behind him it is dark and he hides it."""
    coat = RAMPS["brindle"]
    hidden = (np.abs(COLS + 0.5 - 32) < 14) & (ROWS > 17) & (ROWS < 49) | (np.abs(COLS + 0.5 - 24) < 9) & (ROWS > 13) & (ROWS < 34)
    runs: list[tuple[bool, list[Point], list[float]]] = []
    for t in along(first, last, 90):
        a = math.radians(phase + 900 * t)
        x, y = C + steady.cos(a) * (24 + 5 * t), 46 - 34 * t + steady.sin(a) * 7
        w = wide * (0.25 + 0.75 * (t - first) / (last - first))
        front = steady.sin(a) >= 0
        if not runs or runs[-1][0] != front:
            runs.append((front, runs[-1][1][-1:] if runs else [], runs[-1][2][-1:] if runs else []))
        runs[-1][1].append((x, y))
        runs[-1][2].append(w)
    for front in (False, True):
        for side, path, widths in runs:
            if side != front or len(path) < 2:
                continue
            mask = ribbon(path, [w if front else w * 0.6 for w in widths])
            if not front:
                mask &= ~hidden
                flat(img, pixel.grow(mask) & ~mask & ~hidden, coat[0])
                flat(img, mask, coat[1])
                continue
            face = (np.abs(COLS + 0.5 - 24) < 8) & (ROWS > 14) & (ROWS < 32)
            mask &= ~face
            flat(img, pixel.grow(mask) & ~mask & ~face, coat[0])
            flat(img, mask, coat[2])
            flat(img, mask & ~pixel.shift(mask, 0, 1), coat[3])
            for k in range(0, len(path) - 5, 9):  # his stripes, drawn out long by speed
                dash = [(x, y + (-0.6, 1.2)[k // 9 % 2]) for x, y in path[k:k + 6]]
                flat(img, ribbon(dash, [1.2] * len(dash)) & mask, coat[1])
            scarf = ribbon([(x, y - w * 0.5 - 1.6) for (x, y), w in zip(path, widths)], [w * 0.34 for w in widths]) & ~face & ~mask
            flat(img, scarf, FX["wind"][2])
            paws = ribbon([(x, y + w * 0.5 + 1.6) for (x, y), w in zip(path, widths)], [w * 0.34 for w in widths]) & ~face & ~mask
            flat(img, paws, FX["hit"][4])
            flat(img, pixel.shift(paws, 0, 1) & ~paws & ~mask, FX["hit"][1])


def brindle_blur() -> list[np.ndarray]:
    """Champ runs around himself until there is no telling where he is. Not even he knows for sure."""
    out = []
    for i in range(8):
        img = frame()
        if i == 0:  # he digs in
            for x, y, r in ((46, 48, 4), (53, 47, 3), (38, 49, 2.6)):
                puff(img, x, y, r)
            light(img, ring(C, 48, 17, 4.6, 1.6, 9, 0.6), "wind", rim=False, heart=0)
            for y in (26, 34, 42):
                light(img, streak((60, y), (49, y), 2.2, 0.4), "wind", heart=1)
        if i in (3, 4):  # one of him on each side, or neither
            ghost(img, C - 13, 46, False, i == 4)
            ghost(img, C + 13, 46, True, i == 3)
        if 1 <= i <= 5:
            first, last, phase, wide = ((0, 0.32, 0, 4.4), (0, 0.66, 40, 5), (0.1, 1, 80, 5), (0.4, 1, 150, 5), (0.7, 1, 220, 3.4))[i - 1]
            coil(img, first, last, phase, wide)
        if 1 <= i <= 6:
            for k, (x, y) in enumerate(((5, 52), (58, 53), (16, 57), (47, 58))):
                if (k + i) % 2 == 0:
                    puff(img, x, y, (2.4, 3, 3.6, 4, 3.4, 2.6)[i - 1])
        if i == 6:  # only the wind of it is left
            for y, a in ((44, 20), (30, 140), (12, 260)):
                light(img, arc(C, y, 27, 7, a, a + 90, 2.6, 0.7), "wind", rim=False, heart=0)
        if i >= 4:
            for x, y, k in ((10, 14, 0), (54, 10, 1), (46, 26, 2)):
                leaf(img, x + (i - 4) * 2, y + (i - 4) * 5, k + i)
        if i >= 5:
            for x, y in ((18, 10), (36, 6), (58, 34)):
                mote(img, x, y + (i - 5) * 3, 7 - i, "wind")
        out.append(img)
    return out


def iron_hide() -> list[np.ndarray]:
    """From the paws upward Sophie turns to iron. She rings when she is patted. Nobody pats her now."""
    colors = dogs.ink("redbrown", "red", "iron", "amber", True) | {"Y": "#e08a2e", "W": "#fffaf0"}
    cast = FX["iron"]
    plain = frame()
    pixel.over(plain, dogs.draw(dogs.SOPHIE, "sophie", colors), 16, 16)
    metal = in_light(plain, "iron", (0, 52, 92, 140, 196))
    body = plain[..., 3] > 0
    around_it = pixel.grow(body, True) & ~body
    ripple = steady.sin(COLS * 0.9) * 1.6
    out = []
    for i in range(8):
        img = frame()
        level = (43, 34, 24, 0, 0, 0, 0, 0)[i]  # how high the iron has come
        front = ROWS >= level + ripple
        if i < 6:
            keep = body & front
            img[keep] = metal[keep]
            flat(img, around_it & front, cast[0])
        if i < 3:  # and it is still hot where it is new
            edge = body & front & (ROWS < level + 2.6 + ripple)
            flat(img, edge, FX["light"][3])
            flat(img, edge & ~pixel.shift(edge, 0, 1), FX["light"][4])
            light(img, ring(C, 49, (12, 17, 21)[i], (3, 4.4, 5.4)[i], 1.8), "light", rim=i > 0, heart=1)
        if i == 3:  # done: one deep note
            light(img, ring(C, 32, 31, 31, 2.6), "iron", heart=2)
            light(img, spokes(C, 32, 22, 31, 12, 15, 3, every=0.4), "light", heart=1)
            mote(img, 24, 20, 3, "iron")
        if i in (4, 5):  # a gleam runs over her
            slope = COLS + ROWS * 0.7
            band = np.abs(slope - (46, 66)[i - 4])
            flat(img, body & (band < 4), cast[3])
            flat(img, body & (band < 2), "#ffffff")
            flat(img, body & (np.abs(slope - (54, 74)[i - 4]) < 0.8), cast[4])
            r = (27, 31)[i - 4]
            light(img, ring(C, 32, r, r, 1.6, 14, 0.62, i * 0.2), "iron", rim=False, heart=0)
            mote(img, (22, 45)[i - 4], (18, 24)[i - 4], 3, "iron")
        if i == 6:  # the iron stays, but nobody sees it: what shows of it falls off
            keep = body & ((ROWS * 3 + COLS * 2) % 7 < 3)
            img[keep] = metal[keep]
        if i in (6, 7):
            for k, (x, y) in enumerate(((14, 24), (50, 28), (20, 14), (42, 16), (9, 38), (55, 42), (32, 12))):
                q = i - 6
                px, py = round(x + (x - C) * 0.16 * q), round(y + 10 * q)
                pixel.rect(img, px, py, 2, 1, cast[3 if k % 2 else 4])
                pixel.put(img, px + 1, py + 1, cast[1])
        out.append(img)
    return out


def shout(img: np.ndarray, x: int, y: int, big: bool) -> None:
    """Hey!"""
    mask = np.zeros((S, S), bool)
    wide, high = (3, 6) if big else (2, 4)
    mask[max(y, 0):y + high, x:x + wide] = True
    mask[y + high + 2:y + high + 2 + wide - big, x:x + wide] = True
    flat(img, pixel.grow(mask, True) & ~mask, RAMPS["hearth"][0])
    flat(img, mask, FX["juice"][3])
    flat(img, mask & ~pixel.shift(mask, 1, 1), FX["juice"][4])


def over_here() -> list[np.ndarray]:
    """Bang, bang, on his own shield. It is not a clever plan, but everybody looks at him now."""
    out = []
    for i in range(8):
        img = frame()
        bang = i in (1, 4)
        for start in (1, 4):  # rings of noise go out to the left, where the others stand
            age = i - start
            if 0 <= age <= 3:
                for k in range(2):
                    r = 17 + age * 6 - k * 6
                    if r > 13 and r < 29:
                        mask = arc(25, 38, r, r * 1.1, 128, 232, 4.4 - age * 0.8, 0.5)
                        if age == 3:
                            mask &= (ROWS // 3) % 2 == 0
                        light(img, mask, "light", rim=age < 3, heart=max(2 - age, 0))
        push = (0, -2, 0, 1, -3, -1, 0, 0)[i]
        if bang:
            light(img, burst(25 + push, 37, 20 + (i == 4) * 4, 11, 10, i * 9, 1, 0.35), "hit")
        if i < 6:
            steel_shield(img, 25 + push, 38 + (i == 0), 13, 0.86 if bang else 1)
            # The flat of his blade: drawn back, then on the rim.
            tip, hand = (((55, 22), (45, 45)), ((31, 27), (46, 43)), ((41, 21), (46, 44)), ((57, 21), (45, 45)), ((29, 28), (45, 43)), ((40, 22), (46, 44)))[i]
            near = (hand[0] * 0.25 + tip[0] * 0.75, hand[1] * 0.25 + tip[1] * 0.75)
            lay(img, [RIG.limb([hand, near, tip], [3.4, 3.2, 1.4], "steel"), RIG.limb([(hand[0] - 2.4, hand[1] - 3), (hand[0] + 2.6, hand[1] - 0.6)], [2.4, 2.4], "brass"),
                      RIG.limb([hand], [4.4], "leather")])
        if bang:
            for x, y in ((14, 24), (37, 24), (39, 34)):
                mote(img, x, y, 2, "hit")
        if i in (2, 5, 6):
            for x, y, big in ((4, 8, True), (11, 4, False), (17, 9, True)) if i > 2 else ((8, 9, False), (15, 11, False)):
                shout(img, x, y - (i == 6), big)
        if i == 6:
            whole = frame()
            steel_shield(whole, 25, 38, 13, 1)
            keep = (whole[..., 3] > 0) & BOARD
            img[keep] = whole[keep]
        if i == 7:
            for x, y, size in ((3, 14, 1), (6, 40, 1), (18, 20, 1), (36, 52, 0), (16, 56, 0)):
                mote(img, x, y, size, "light")
        out.append(img)
    return out


def wheeling(quarter: int) -> np.ndarray:
    """Tessa in the middle of a cartwheel, as light: arms and legs spread, after that many quarter turns to the left."""
    star = Pose(head=(8, 9), chest=(16, 25), hip=(16, 31), far_foot=(5, 44), near_foot=(27, 44), far_hand=(3, 17), near_hand=(29, 17), bend=(0, 0, 0, 0), face="grin",
                tool=((4, 19), (1.4, 8)), extra={"in_front": True, "lift": 5})
    art = pixel.new(48, 48)
    pixel.over(art, tessa.draw(star), 8, 0)
    return in_light(np.rot90(art, quarter).copy(), "ribbon", (0, 62, 100, 150, 205))


def cartwheel_combo() -> list[np.ndarray]:
    """One of five, and they come fast: over the hand, both heels, thank you, next."""
    out = []
    for i in range(5):
        img = frame()
        if i < 4:
            start = (-20, -110, -200, -290)[i]
            silk(img, [at(32, 34, 27 - 5 * t, start + 170 * t) for t in along(0, 1, 22)], 4.6, 1.4, i * 0.3)
        if i == 1:
            light(img, burst(24, 34, 26, 10, 5, -90, 1), "rose")
        if i == 2:
            light(img, burst(22, 34, 31, 12, 10, -90, 1, 0.4), "rose")
        if i < 4:
            x, y, turn = ((44, 33, 1), (33, 31, 2), (24, 33, 3), (12, 26, 0))[i]
            art = wheeling(turn)
            if i == 3:  # she is already on her way to the next
                art[np.indices(art.shape[:2]).sum(0) % 2 == 1] = 0
            pixel.over(img, art, x - 24, y - 24)
        if i in (2, 3, 4):
            q = i - 2
            for k, (x, y) in enumerate(((8, 14), (40, 10), (6, 48), (46, 50), (54, 28))):
                px, py = x + (x - 24) * 0.14 * q, y + (y - 34) * 0.12 * q
                if k % 2 == 0 and q < 2:
                    picture(img, STAR_SMALL, letters("sblg", "ribbon_pink"), px, py)
                else:
                    mote(img, px, py, 2 - q, "ribbon" if k % 2 else "lilac")
        out.append(img)
    return out


def slider(pose: str) -> np.ndarray:
    """Corin on a rope, as wind and shadow, with only his sash in red. The rope runs through his hands at x = 26."""
    hang = Pose(head=(6, 3), chest=(14.6, 19), hip=(17, 28), far_foot=(3.4, 34), near_foot=(6, 40), far_hand=(26, 9), near_hand=(26, 15), bend=(-4, -4, 1, 2), face="fierce", sway=6,
                extra={"hem": 38, "sash": 9})
    land = Pose(head=(5, 14), chest=(15, 29), hip=(18, 36), far_foot=(8, 46), near_foot=(25, 46), far_hand=(6, 38), near_hand=(26, 19), bend=(-4, -3, 1, -2), face="glad", sway=5,
                extra={"hem": 43, "sash": 7})
    art = corin.draw(hang if pose == "hang" else land)
    red = np.zeros(art.shape[:2], bool)
    for shade in RAMPS["red"]:
        red |= (art[..., :3] == pixel.rgb(shade)).all(axis=2) & (art[..., 3] > 0)
    out = in_light(art, "wind", (0, 30, 54, 104, 176))
    pixel.paint(out, red, RAMPS["red"][2])
    pixel.paint(out, red & ~pixel.shift(red, 0, 1), RAMPS["red"][3])
    return out


def rope(img: np.ndarray, points: list[Point]) -> None:
    """Two strands of hemp."""
    mask = ribbon(points, [2.2] * len(points))
    hemp = RAMPS["canvas"]
    flat(img, pixel.grow(mask) & ~mask, hemp[0])
    flat(img, mask, hemp[3])
    flat(img, mask & ((ROWS + COLS) % 4 == 0), hemp[1])


def rigging_drop() -> list[np.ndarray]:
    """A rope where there was none, and a moment later somebody is standing on you."""
    out = []
    x = 43
    for i in range(8):
        img = frame()
        if i == 0:
            rope(img, [(x, -2), (x + 1, 14), (x - 2, 26), (x + 3, 33)])
            light(img, ring(C - 3, FEET, 10, 3, 1.8), "wind", heart=0)
        if i == 1:
            rope(img, [(x, -2), (x, 22), (x - 2, 44), (x + 2, 52)])
            light(img, ring(C - 3, FEET, 16, 4.6, 1.8), "wind", heart=1)
            pixel.over(img, slider("hang"), x - 26, -16)
            for dx in (-32, -16, 9):
                light(img, streak((x + dx, -6), (x + dx, 12 - dx % 5), 2.4, 0.3), "wind", heart=1)
        if i == 2:
            light(img, burst(24, 44, 29, 13, 11, -80, 0.86, 0.35), "hit")
            for dx, low in ((-33, 18), (-26, 6), (11, 24)):
                light(img, streak((x + dx, -4), (x + dx, low), 2.6, 0.4), "wind", heart=1)
            rope(img, [(x, -2), (x, 30), (x + 1, 44), (x - 1, 50)])
            pixel.over(img, slider("hang"), x - 26, 2)
        if i == 3:
            light(img, ring(C - 3, FEET, 30, 8, 2.6), "wind", heart=1)
            light(img, spokes(26, 46, 18, 31, 9, -90, 3.4, 0.7, every=0.4), "hit", heart=1)
            rope(img, [(x, -2), (x, 30), (x + 2, 46)])
            pixel.over(img, slider("land"), x - 26, 5)
        if i == 4:  # and off again
            rope(img, [(x + 4, -2), (x + 2, 12), (x, 30), (x - 3, 42)])
            pixel.over(img, slider("hang"), x - 25, -10)
            light(img, ring(C - 3, FEET, 31, 8, 1.6, 12, 0.6), "wind", rim=False, heart=0)
        if i == 5:
            rope(img, [(x + 6, -2), (x + 3, 10), (x - 4, 22), (x - 1, 32)])
            pixel.over(img, slider("hang"), x - 22, -34)
            for dx in (-18, 6):
                light(img, streak((x + dx, 30), (x + dx, 10), 2.2, 0.7), "wind", heart=1)
        if i == 6:
            rope(img, [(x + 3, -2), (x + 1, 6), (x - 2, 12)])
        if 2 <= i <= 6:  # he does land hard
            q = i - 2
            for s in (-1, 1):
                if q < 4:
                    puff(img, C - 3 + s * (18 + q * 3), FEET + 1 - q, (4, 5, 4.4, 3)[q])
            for k, (px, py) in enumerate(((12, 40), (48, 38), (20, 32), (42, 30))):
                if q < 3:
                    stone(img, px + (px - 30) * 0.2 * q, py - 6 * q + 5 * q * q, k)
        if i >= 6:
            crumbs(img, [(10, 57), (24, 59), (41, 58), (53, 56)])
            for px, py in ((20, 24), (44, 18), (30, 36)):
                mote(img, px, py + (i - 6) * 6, 7 - i, "wind")
        out.append(img)
    return out


# Tideglass -----------------------------------------------------------------------------------------


def two_hands(img: np.ndarray, near: float) -> None:
    """His in bronze from the left, hers from the right. `near` is how far they still have to go."""
    x, y = 19 - near, 45 + near * 0.6
    brass = "crown_brass"
    layers = [RIG.limb([(x - 17, y + 16), (x - 6, y + 5)], [9, 8.4], brass, dark=2), RIG.limb([(x - 7, y + 8.6), (x - 1.6, y + 2.4)], [2.4, 2.4], "leather"),
              RIG.limb([(x - 4, y + 3), (x + 1, y - 1)], [9.4, 8.6], brass, dark=2)]
    for (a, b), (c, d) in (((3, 2.6), (9.6, 1)), ((3.4, -0.6), (10.4, -3)), ((2, -3.4), (8, -7)), ((-1.6, -4), (1, -9.6))):
        layers.append(RIG.limb([(x + a, y + b), (x + c, y + d)], [3.6, 3.2], brass))
    lamps = pixel.new(S, S)
    for t in (0, 0.5, 1):
        flat(lamps, disc(x - 13 + 6 * t, y + 11.4 - 5.4 * t, 1.6), FX["cell"][3])
    layers.append(RIG.layer(lamps))
    lay(img, layers)
    x, y = 45 + near, 45 + near * 0.6
    layers = [RIG.limb([(x + 17, y + 16), (x + 8, y + 7)], [9.4, 7], "violet", dark=2), RIG.limb([(x + 9.6, y + 9.6), (x + 5.4, y + 4.4)], [2, 2], "brass"),
              RIG.limb([(x + 5, y + 4), (x + 0.6, y + 0.4)], [4.6, 5.6], "skin")]
    for (a, b), (c, d) in (((-1, 2.4), (-8, 2.2)), ((-1.6, 0.4), (-9.6, -2)), ((-0.6, -1.4), (-7, -6)), ((2, -1.6), (1, -7.4))):
        layers.append(RIG.limb([(x + a, y + b), (x + c, y + d)], [2.5, 2.1], "skin"))
    lay(img, layers)


def core_crownhaven() -> list[np.ndarray]:
    """The Tideglass Core wakes under two hands that had little to say to each other this morning. A drop of light,
    then panes of glass that open like a flower, and the tide goes round between them."""
    out = []

    def gem(img: np.ndarray, r: float, level: float) -> None:
        """A drop of glass with the sea inside: `level` is how high it stands, and it is never quite still."""
        whole = pixel.poly(S, S, [(C, C - r * 1.3), (C + r * 0.82, C - r * 0.45), (C + r * 0.82, C + r * 0.5), (C, C + r * 1.3), (C - r * 0.82, C + r * 0.5), (C - r * 0.82, C - r * 0.45)])
        flat(img, pixel.grow(whole) & ~whole, FX["cell"][0])
        flat(img, whole, FX["cell"][3])
        top = C + r * (0.9 - level * 1.4)
        sea = whole & (ROWS + 0.5 > top + steady.sin(COLS * 0.9 + level * 9) * 1.2)
        flat(img, sea, FX["lagoon"][2])
        flat(img, sea & ~pixel.shift(sea, 0, 1), "#ffffff")
        flat(img, sea & (COLS > C + r * 0.25), FX["lagoon"][1])
        flat(img, whole & ~pixel.shift(whole, 1, 1), "#ffffff")

    def panes(img: np.ndarray, r: float, turn: float, long: float, whole: bool = True) -> None:
        """Eight leaves of glass around it."""
        for k in range(8):
            a = turn + 45 * k
            tip, back = at(C, C, r + long, a), at(C, C, r - long, a)
            left, right = at(C, C, r + long * 0.1, a - 520 / r), at(C, C, r + long * 0.1, a + 520 / r)
            mask = pixel.poly(S, S, [tip, right, back, left])
            if not whole:
                flat(img, mask & ~shrink(mask) & BOARD, FX["cell"][2])
                continue
            ramp = RAMPS["dome_glass"]
            flat(img, pixel.grow(mask) & ~mask, FX["cell"][0])
            flat(img, mask, ramp[2 if k % 2 else 3])
            flat(img, mask & pixel.poly(S, S, [tip, right, back]), ramp[1 if k % 2 else 2])
            flat(img, mask & ~pixel.shift(mask, 1, 1), ramp[4])

    def tide(img: np.ndarray, r: float, turn: float, high: float, wide: float, rim: bool = True) -> None:
        """A ring of water with nine waves on it."""
        path = [at(C, C, r + high * steady.sin(math.radians(a * 9 + turn * 4)), a) for a in along(0, 360, 90)]
        light(img, ribbon(path, [wide] * 90), "lagoon", rim=rim, heart=1 if rim else 0)

    for i in range(8):
        img = frame()
        if i == 0:
            light(img, rays(0, 9, 4, 0, 4), "cell", heart=1)
            flat(img, disc(C, C, 2), "#ffffff")
            two_hands(img, 13)
        if i == 1:
            light(img, rays(3, 23, 4, 0, 6), "cell", heart=2)
            light(img, rays(3, 15, 4, 45, 5), "cell", heart=1)
            two_hands(img, 5)
            gem(img, 6.4, 0.1)
        if i == 2:  # both of them touch it
            light(img, rays(8, 31, 8, 22.5, 7, every=0.34), "cell", heart=2)
            tide(img, 16, 0, 1.6, 2)
            two_hands(img, 0)
            gem(img, 8.4, 0.35)
        if i == 3:
            light(img, rays(20, 32, 16, 0, 5, every=0.4), "cell", heart=1)
            panes(img, 18, 0, 7)
            two_hands(img, 1.4)
            gem(img, 9.4, 0.6)
        if i == 4:
            tide(img, 28.6, 12, 1.8, 2.6)
            panes(img, 18.6, 14, 8)
            gem(img, 10.4, 0.9)
            for x, y in ((3, 3), (60, 3), (3, 60), (60, 60)):
                mote(img, x, y, 2, "cell")
        if i == 5:  # the first wave in a thousand years runs out
            light(img, ring(C, C, 32, 32, 1.4, 16, 0.6, 0.1), "cell", rim=False, heart=0)
            tide(img, 24, 30, 2.2, 2)
            panes(img, 14, 26, 6)
            gem(img, 9, 0.8)
            for k, (x, y) in enumerate(around(8, 29, 10)):
                drop(img, x, y, 2 + k % 2, "lagoon")
        if i == 6:
            tide(img, 29, 50, 2, 1.2, False)
            panes(img, 15, 34, 6, False)
            gem(img, 6.4, 0.7)
            for k, (x, y) in enumerate(((16, 18), (48, 20), (45, 47), (18, 45))):
                drop(img, x, y, 2, "lagoon")
        if i == 7:
            light(img, disc(C, C, 2.2), "cell", heart=1)
            for x, y, size in ((19, 10, 1), (46, 12, 0), (32, 4, 1), (55, 25, 0), (10, 26, 0), (25, 20, 0), (40, 21, 1), (15, 50, 1), (49, 50, 1)):
                mote(img, x, y, size, "cell")
        out.append(img)
    return out


# The whole screen ----------------------------------------------------------------------------------


BIG_Y, BIG_X = np.mgrid[0:H, 0:W]
HERE = (314, 157)  # where the hammer comes down
FLAT = 0.17  # how much the ground is seen from the side


def swell_wall(img: np.ndarray, r: float, high: float, seed: int, half: float = 78, light_under: bool = True) -> None:
    """The ground itself as a wave: slabs along part of a circle around the blow, which lean over to the left."""
    rng = np.random.default_rng(seed)
    count = max(7, round(r * half / 57 / 8.4))
    rock, cell = RAMPS["rock"], FX["cell"]
    slabs = []
    for k in range(count):
        a = 180 - half + 2 * half * k / (count - 1)
        x, y = at(*HERE, r, a, FLAT)
        edge = 1 - abs(k / (count - 1) * 2 - 1)
        up = high * (0.32 + 0.68 * steady.sin(min(1.0, edge * 1.5) * math.pi / 2)) * float(rng.uniform(0.84, 1.1))
        slabs.append((y, x, up, float(rng.uniform(4.4, 6.4)), float(rng.uniform(-1.6, 1.6)), k))
    for y, x, up, wide, tip, k in sorted(slabs):
        lean = up * 0.42
        front = pixel.poly(W, H, [(x - wide, y + 3), (x - wide - lean * 0.4, y - up * 0.55), (x - wide - lean, y - up + tip), (x + wide - lean, y - up - tip), (x + wide - lean * 0.3, y - up * 0.5), (x + wide, y + 3)])
        top = pixel.poly(W, H, [(x - wide - lean, y - up + tip), (x + wide - lean, y - up - tip), (x + wide - lean + 6, y - up - tip + 2.4), (x - wide - lean + 7, y - up + tip + 4)])
        pixel.paint(img, pixel.grow(front | top) & ~(front | top), rock[0])
        pixel.paint(img, front, rock[2])
        pixel.paint(img, front & (BIG_X > x + wide * 0.35 - (y - BIG_Y) * 0.42), rock[1])
        pixel.paint(img, front & (BIG_Y > y - up * 0.3), rock[1])
        pixel.paint(img, top, rock[4])
        if light_under:  # the light of the cell runs through the cracks
            foot = front & (BIG_Y > y - up * 0.16)
            pixel.paint(img, foot, cell[2])
            pixel.paint(img, foot & (BIG_Y > y), cell[4])
            vein = FIELD.stroke((x - 1, y), (x - lean * 0.6 + tip, y - up * 0.62)) & front
            pixel.paint(img, vein, cell[2])


def ground_swell() -> list[np.ndarray]:
    """Out on the water a swell is something that you ride. On land nobody has practiced."""
    out = []
    for i in range(6):
        img = field()
        reach = (0, 52, 98, 142, 184, 0)[i]
        if i < 5:  # behind the wave the ground is torn, and glows
            for a, bend in ((150, 5), (166, -4), (181, 3), (197, -5), (212, 4)):
                long = (34, 46, 88, 130, 170)[i]
                path = [at(*HERE, long * t, a + bend * steady.sin(t * 9), FLAT) for t in along(0.06, 1, 12)]
                mask = FIELD.limb_mask(path, [1.2 + 2.2 * swell(t, 0.7) for t in along(0, 1, 12)])
                if i == 4:
                    mask &= (BIG_X // 7) % 3 < 2
                light(img, mask, "cell", heart=1 if i < 4 else 0)
        if i == 0:  # the blow
            star = magic.star_shape(img, HERE[0], HERE[1] - 4, 52, 20, 13, -90, 0.72, 0.4)
            light(img, star & (BIG_Y < HERE[1] + 8), "hit", heart=2)
            light(img, oval(img, *HERE, 46, 10, 3), "cell", heart=1)
            tool = in_light(magic.hammer(60, 4, 1), "cell", (0, 60, 100, 150, 210))
            magic.lay_middle(img, tool, HERE[0] - 4, HERE[1] - 27)
        if i in (1, 2):
            light(img, oval(img, *HERE, 34 + i * 12, (34 + i * 12) * 0.22, 2, 0, None, 0 if i == 1 else 16, 0.6), "cell", rim=i == 1, heart=0)
        if 1 <= i <= 4:
            high = (26, 40, 44, 24)[i - 1]
            if i in (2, 3):
                swell_wall(img, reach - 34, high * 0.34, 40 + i, 62, False)
            swell_wall(img, reach, high, 20 + i, (74, 72, 66, 52)[i - 1], i < 4)
            rng = np.random.default_rng(50 + i)
            for k in range((9, 16, 18, 8)[i - 1]):  # what flies off its crest
                a = float(rng.uniform(116, 244))
                x, y = at(*HERE, reach + float(rng.uniform(4, 22)), a, FLAT)
                y -= high * float(rng.uniform(0.9, 1.7))
                if k % 3 == 0:
                    small(img, x, y, stone, k)
                else:
                    drop(img, x, y, 1 + k % 4, "cell")
        if i in (3, 4, 5):  # and dust settles behind it
            q = i - 3
            for k, (x, y) in enumerate(((292, 150), (276, 164), (252, 146), (240, 170), (214, 152), (196, 168), (170, 156), (300, 160))):
                if x > HERE[0] - (80, 128, 190)[q]:
                    small(img, x - q * 3, y - q * 3, puff, (6, 5, 3.6)[q] - k % 3 * 0.6)
        if i == 5:
            light(img, oval(img, *HERE, 210, 34, 1.6, 0, (150, 210), 60, 0.5), "cell", rim=False, heart=0)
            for k, (x, y) in enumerate(((304, 160), (280, 152), (258, 166), (232, 158), (208, 168), (186, 156), (168, 168), (246, 148))):
                small(img, x, y, crack, k)
                if k % 2:
                    mote(img, x + 6, y - 14 - k * 2, 1, "cell")
        out.append(img)
    return out


def crack(img: np.ndarray, x: float, y: float, look: int) -> None:
    """A short line where a slab did not fall back quite right."""
    s = 1 if look % 2 else -1
    path = [(x - 7, y - s), (x - 2, y + s), (x + 2, y), (x + 8, y + s * 2)]
    for a, b in zip(path, path[1:]):
        flat(img, RIG.stroke(a, b), RAMPS["rock"][0])
        flat(img, pixel.shift(RIG.stroke(a, b), 0, 1), RAMPS["rock"][3])


# Every finger of the reef: its root, two bends, its tip, how thick it is, and its color.
FINGERS = (((321, 181), (312, 138), (328, 64), (376, 72), 9, "coral_gold"), ((484, 184), (492, 140), (478, 74), (436, 74), 9, "coral_gold"),
           ((310, 177), (290, 114), (324, 34), (398, 46), 12, "coral_pink"), ((495, 181), (515, 118), (484, 36), (416, 48), 12, "coral_pink"))


def dy_sign(a: Point, d: Point) -> int:
    """1 for a finger that bends over to the right."""
    return 1 if d[0] > a[0] else -1


def finger(img: np.ndarray, which: int, share: float, bloom: float) -> None:
    """A branch of living coral, with knobs on both sides. `bloom` from 0 to 1 opens its little flowers."""
    a, b, c, d, wide, ramp = FINGERS[which]
    path = bezier(a, b, c, d, 40)[:max(3, round(40 * share))]
    n = len(path)
    sizes = [wide * (1 - 0.45 * k / 40) * (1 + 0.16 * steady.sin(k * 1.7)) for k in range(n)]  # it is never smooth
    layers = []
    for k in range(4, n - 2, 4):  # twigs that fork, shorter toward the tip
        (x, y), (x2, y2) = path[k], path[k + 1]
        out = -dy_sign(a, d)  # most of them grow on the outer side
        side = -out if k % 12 == 8 else out
        dx, dy = x2 - x, y2 - y
        q = float(steady.hypot(dx, dy)) or 1
        dx, dy = dx / q, dy / q
        long = (17 - k * 0.2) * min(1, (n - k) / 12) * (0.6 if side != out else 1) * (1 + 0.2 * steady.sin(k * 2.3))
        spot = lambda ahead, off: (x + dx * long * ahead - dy * long * off * side, y + dy * long * ahead + dx * long * off * side)
        mid, tip = spot(0.25, 0.55), spot(0.95, 0.85)
        thick = sizes[k] * 0.5
        layers.append(FIELD.limb([(x, y), mid, spot(0.3, 1.15)], [thick, thick * 0.9, thick], ramp))
        layers.append(FIELD.limb([(x, y), mid, tip], [thick * 1.1, thick, thick * 1.1], ramp))
        if bloom and k % 8 == 4:
            flower = pixel.new(W, H)
            r = 3.6 * bloom
            pixel.paint(flower, magic.star_shape(flower, tip[0], tip[1], r + 1, r * 0.6, 6, k * 7), FX["lagoon"][3])
            pixel.paint(flower, big_disc(tip[0], tip[1], 1.2), "#ffffff")
            layers.append(FIELD.layer(flower))
    layers.append(FIELD.limb(path, sizes, ramp, dark=2))
    whole = pixel.stack(layers, palette.LINE_OF)
    for k in range(3, n - 1, 4):  # every pore has somebody living in it
        x, y = path[k]
        off = sizes[k] * 0.2 * (1 if k % 8 == 3 else -1)
        pixel.put(whole, round(x + off), round(y + off), RAMPS[ramp][3])
        pixel.put(whole, round(x + off) + 1, round(y + off) + 1, RAMPS[ramp][1])
    pixel.over(img, whole)


def low_reef(img: np.ndarray, grown: float, seed: int = 9) -> None:
    """What grows at their feet: fans, knobs and tubes no higher than a shin."""
    rng = np.random.default_rng(seed)
    spots = sorted((177 + 6 * steady.sin((x - 318) / 168 * math.pi) + float(rng.uniform(-1.5, 1.5)), x) for x in range(320, 490, 11))
    for k, (y, x) in enumerate(spots):
        high = float(rng.uniform(8, 14)) * grown
        ramp = ("coral_pink", "lagoon", "coral_gold", "violet")[(k * 3 + k // 4) % 4]
        layers = []
        if k % 3 == 0:  # a fan
            for s in (-1, 0, 1):
                tip = (x + s * high * 0.62, y - high * (1 if s == 0 else 0.74))
                layers.append(FIELD.limb([(x, y), (x + s * high * 0.4, y - high * 0.3), tip], [4, 3, 3.8], ramp))
        elif k % 3 == 1:  # three tubes with dark mouths
            for s, tall in ((-1, 0.62), (1, 0.8), (0, 1.1)):
                top = (x + s * 4.4, y - high * tall)
                layers.append(FIELD.limb([(x + s * 3, y), top], [4.4, 5], ramp))
                layers.append(FIELD.dots([(top[0] - 1, top[1] - 1, RAMPS[ramp][0]), (top[0], top[1] - 1, RAMPS[ramp][0])]))
        else:  # a round one with furrows
            r = max(high * 0.62, 2)
            dome = big_disc(x, y, r * 1.25, r) & (BIG_Y < y + 2)
            layer = FIELD.tone(dome, RAMPS[ramp], lit=1, dark=1)
            pixel.paint(layer, shrink(dome) & ((BIG_X + (BIG_Y // 2) % 2 * 2) % 4 == 0), RAMPS[ramp][1])
            layers.append(FIELD.layer(layer))
        pixel.over(img, pixel.stack(layers, palette.LINE_OF))


def bubble(img: np.ndarray, x: float, y: float, r: float) -> None:
    light(img, oval(img, x, y, r, r, 1.2), "lagoon", rim=False, heart=0)
    pixel.put(img, round(x - r * 0.4), round(y - r * 0.5), "#ffffff")


def coral_haven() -> list[np.ndarray]:
    """She asks, and a reef that has been growing for nine hundred years does the rest in one breath. It closes over
    them like a hand over a candle."""
    out = []
    friends = ((356, 108), (388, 115), (421, 122), (455, 129))
    for i in range(6):
        img = field()
        grown = (0.16, 0.5, 0.82, 1, 1, 0)[i]
        if i < 5:  # still water on the ground around them
            wide = (46, 74, 88, 92, 92)[i]
            pool = oval(img, 405, 168, wide, wide * 0.2, 3 if i < 4 else 2)
            light(img, pool & (BIG_Y > 172), "lagoon", heart=1)  # its far edge is behind them
            if i in (3, 4):
                light(img, oval(img, 405, 164, 64 + i * 3, 13 + i, 1.6, 0, None, 18, 0.6) & (BIG_Y > 169), "lagoon", rim=False, heart=0)
        if i < 5:
            for which in range(4):
                finger(img, which, grown * (1 if which > 1 else min(1, grown + 0.1) if i else 0.8), (0, 0, 0, 0.6, 1)[i])
            low_reef(img, (0.3, 0.7, 1, 1, 1)[i])
        if i in (1, 2):  # sand and bubbles come up with it
            for k, (x, y) in enumerate(((312, 172), (336, 180), (478, 180), (500, 174))):
                small(img, x, y, puff, 5 - i)
        if i in (3, 4):  # closed, and whoever is inside gets better
            light(img, magic.star_shape(img, 406, 48, (20, 13)[i - 3], (7, 5)[i - 3], 8, 22.5 * (i - 3), 1, 0.4), "lagoon")
            for k, (x, y) in enumerate(friends):
                rise = (i - 3) * 9
                for dx, dy, size in ((-13, 40, 2), (12, 28, 2), (2, 44, 1)):
                    mote(img, x + dx, y + dy - rise, size, "lagoon")
                small(img, x + 11, y - 26 + k % 2 * 4 - rise // 2, heart)
        for k, (x, y, r) in enumerate(((330, 160, 3), (346, 172, 2), (398, 176, 3), (440, 176, 2), (472, 164, 3), (486, 134, 2), (322, 124, 2), (404, 90, 2), (430, 86, 3), (372, 88, 2))):
            if 1 <= i <= 4 and (k + i) % 3:
                bubble(img, x + steady.sin(i + k) * 3, y - i * 5, r)
        if i == 5:  # it was never quite here, and goes back to being light
            whole = field()
            for which in range(4):
                finger(whole, which, 1, 1)
            low_reef(whole, 1)
            keep = (whole[..., 3] > 0) & ((BIG_Y * 2 + BIG_X) % 7 < 2)
            img[keep] = whole[keep]
            for k, (x, y, r) in enumerate(((330, 104, 3), (350, 60, 2), (384, 34, 3), (420, 30, 2), (462, 50, 3), (488, 96, 2), (404, 66, 2))):
                bubble(img, x, y, r)
            for x, y, size in ((340, 164, 1), (376, 172, 1), (410, 176, 2), (448, 172, 1), (470, 160, 1)):
                mote(img, x, y, size, "lagoon")
        out.append(img)
    return out


def rex_head(b: Beast, pivot: Point, turn: float, jaw: float, glad: bool = False) -> Point:
    """The head of the largest of them, with its neck joint at `pivot`. `jaw` 1 is wide open. Returns where its voice comes from."""
    img = b.img
    memory = FX["memory"]

    def put(*spots: Point) -> list[Point]:
        return [(pivot[0] + px, pivot[1] + py) for px, py in spots]

    gape = -30 * jaw - 3
    hinge = put((-3, 3))[0]

    def low(*spots: Point) -> list[Point]:
        """Points of the lower jaw, already swung open."""
        out = []
        for px, py in put(*spots):
            dx, dy = magic.turned(px - hinge[0], py - hinge[1], gape)
            out.append((hinge[0] + dx, hinge[1] + dy))
        return out

    under = b.shape(low((7, 8), (-6, 12), (-20, 12), (-33, 10.4), (-37, 6), (-33, 3), (-18, 4), (-3, 0)), pivot, turn)
    mouth = b.shape(put((-2, 0), (-20, -1), (-38, -2)) + low((-34, 5), (-18, 6), (0, 6)), pivot, turn, sharp=True)
    pixel.paint(img, pixel.grow(mouth), memory[0])
    if jaw > 0.4:  # a tongue, very pleased to be out
        tongue = b.limb(low((-4, 5), (-14, 1.6), (-24, 2.4)) , [4, 6, 4.4], pivot, turn)
        pixel.paint(img, tongue & mouth, RAMPS["coral_pink"][2])
        pixel.paint(img, tongue & mouth & ~pixel.shift(tongue, 0, 1), RAMPS["coral_pink"][3])
    teeth = b.none()
    for k in range(5):  # round, as a child would draw them
        teeth |= b.limb(low((-34 + k * 5, 4.4), (-34 + k * 5, 1.4)), [2.6, 1.6], pivot, turn)
    pixel.paint(img, teeth, "#ffffff")
    body(img, under, b.none(), b.none(), 2)
    teeth = b.none()
    for k in range(6):
        teeth |= b.limb(put((-38 + k * 5.4, -2.6), (-38 + k * 5.4, 1.8)), [2.8, 1.8], pivot, turn)
    pixel.paint(img, pixel.grow(teeth) & ~teeth & mouth, memory[1])
    pixel.paint(img, teeth, "#ffffff")
    skull = b.shape(put((10, -2), (8, -13), (-1, -21), (-11, -23), (-18, -20), (-27, -18.4), (-37, -16.6), (-43, -11), (-42, -4), (-34, -1.6), (-20, 0), (-8, 3.6), (4, 8)), pivot, turn)
    marks = b.limb(put((0, -21), (2, -10)), [5, 1], pivot, turn) | b.limb(put((8, -15), (7, -4)), [5, 1], pivot, turn) | b.limb(put((-24, -19), (-24, -13)), [4, 1], pivot, turn)
    marks |= b.limb(put((-33, -18), (-33, -13)), [3.4, 1], pivot, turn)
    body(img, skull, marks, b.none(), 2)
    for spot in ((-39, -11.4), (-36.6, -12)):
        x, y = b.at(put(spot)[0], pivot, turn)
        pixel.rect(img, round(x), round(y), 2, 2, memory[1])
    x, y = (round(v) for v in b.at(put((-14, -14.4))[0], pivot, turn))
    if glad:
        for dx, dy in ((-4, 1), (-3, 0), (-2, -1), (-1, -2), (0, -2), (1, -1), (2, 0), (3, 1)):
            pixel.rect(img, x + dx, y + dy, 1, 2, memory[0])
    else:
        pixel.rect(img, x - 3, y - 3, 6, 7, memory[0])
        pixel.rect(img, x - 2, y - 2, 2, 3, "#ffffff")
        pixel.put(img, x + 1, y + 2, memory[2])
    return b.at(put((-30, 2))[0], pivot, turn)


def dino_call_trex() -> list[np.ndarray]:
    """The largest one. She is old, and gold, and made of something remembered, and she has waited sixty-six million
    years for somebody to ask her to be loud."""
    out = []
    size, bx, foot = 1.9, 398, 196
    # How far down she is solid. Below that she is only light, so that nobody's face is hidden.
    edge = np.clip(92 + (BIG_X - 372) * 0.2, 92, 110).astype(int)

    def trunk(img: np.ndarray, keep: float, neck: Point, sway: float = 0) -> None:
        whole = field()
        b = Beast(whole, bx, foot, size)
        nx, ny = neck
        b.near |= b.shape([(nx + 2, ny - 12), (nx + 12, ny - 9), (0, -75), (18, -79), (36, -75), (52, -68), (72, -70 + sway * 0.6), (104, -88 + sway), (76, -54 + sway * 0.5), (50, -40), (18, -28), (0, -25), (-16, -32), (-26, -46), (nx - 8, ny + 8)])
        b.stripes([((-9, -78), (-8, -62)), ((3, -80), (6, -60)), ((14, -82), (18, -60)), ((25, -81), (29, -60)), ((36, -78), (40, -58)), ((47, -73), (49, -58)), ((58, -71), (58, -59)), ((69, -72), (67, -61)), ((80, -76), (76, -66)), ((90, -81), (86, -73))], 5)
        b.paint()
        solid = whole[..., 3] > 0
        show = BIG_Y < edge
        show |= (BIG_Y < edge + 6) & ((BIG_X + BIG_Y) % 2 == 0) | (BIG_Y < edge + 13) & (BIG_X % 4 == BIG_Y % 8 // 2) & (BIG_Y % 2 == 0)
        if keep < 1:
            show &= (BIG_X * 3 + BIG_Y) % 7 < 7 * keep
        whole[~(solid & show)] = 0
        pixel.over(img, whole)

    def voice(img: np.ndarray, x: float, y: float, first: float, count: int, wide: float, thin: bool = False) -> None:
        """What comes out of her: rings, each larger than the last, over the whole line."""
        for k in range(count):
            r = first + k * 27
            path = [at(x, y, r, a, 0.9) for a in along(150, 214, 40)]
            mask = FIELD.limb_mask(path, [1 + (wide + k * 0.8) * swell(t, 0.5) for t in along(0, 1, 40)])
            if thin:
                mask &= (BIG_Y // 5) % 3 < 2
            light(img, mask, "memory", rim=not thin, heart=2 if not thin else 0)

    for i in range(6):
        img = field()
        if i == 0:  # something very heavy is coming, one step after the other
            big_swirl(img, 344, 58, 42, 160, 1.5, 9, 0.95)
            for k, x in enumerate((480, 440, 400)):
                light(img, big_disc(x, 176 - k % 2 * 5, 11, 3), "memory", rim=False, heart=1)
                for s in (-1, 1):
                    small(img, x + s * 13, 174 - k % 2 * 5, puff, 3)
            for x, y in ((308, 32), (380, 26), (308, 84), (386, 84)):
                mote(img, x, y, 2, "memory")
        if i == 1:
            trunk(img, 0.45, (-30, -66))
            big_swirl(img, 332, 56, 54, 300, 0.8, 7, 0.9)
            rex_head(Beast(img, bx, foot, size), (-30, -68), 4, 0.1)
        if i == 2:  # she breathes in, and in, and in
            trunk(img, 1, (-20, -73), -3)
            head = Beast(img, bx, foot, size)
            x, y = rex_head(head, (-21, -75), 15, 0.2)
            for k, a in enumerate((150, 172, 194, 216, 128)):
                far = 74 - k % 2 * 14
                light(img, magic.spindle(img, at(x, y, far, a), at(x, y, 26, a), 4, 0.6), "memory", rim=False, heart=1)
                mote(img, *at(x, y, far + 8, a + 8), 1 + k % 2, "memory")
        if i in (3, 4):  # and then
            shake = 2 if i == 4 else 0
            trunk(img, 1, (-33 + shake, -66), 4)
            head = Beast(img, bx, foot, size)
            x, y = rex_head(head, (-35 + shake, -68), -5 - shake, 1)
            voice(img, x + 6, y + 6, 34 if i == 3 else 44, 4 if i == 3 else 6, 5 if i == 3 else 8)
            if i == 4:  # hold on to something
                for k, (px, py) in enumerate(((150, 164), (176, 150), (204, 170), (222, 156), (262, 166), (296, 170), (166, 174), (250, 176))):
                    small(img, px - 8, py, puff, 6 - k % 3)
                    light(img, magic.spindle(img, (px + 26, py - 4), (px - 4, py - 6), 3, 0.7), "dust", rim=False, heart=1)
            rng = np.random.default_rng(70 + i)
            for k in range(12 if i == 3 else 22):  # leaves, stones and hats
                px, py = float(rng.uniform(150, 300)), float(rng.uniform(60, 172))
                if k % 4 == 0:
                    small(img, px, py, stone, k)
                elif k % 4 == 1:
                    leaf(img, px, py, k, "fern")
                else:
                    mote(img, px, py, k % 3, "memory")
        if i == 5:  # was that all right?
            x, y = 284, 74
            voice(img, x, y, 120, 3, 1.4, True)
            trunk(img, 0.45, (-28, -68))
            fading = field()
            rex_head(Beast(fading, bx, foot, size), (-30, -70), 10, 0.45, True)
            fading[(BIG_X * 3 + BIG_Y) % 7 > 4] = 0
            pixel.over(img, fading)
            for k in range(24):
                a, q = k * 137.5, 14 + (k * 17) % 56
                mote(img, *at(326, 56, q, a), 1 + k % 3 // 2, "memory")
        out.append(img)
    return out


EFFECTS = {
    "anchor_drop": anchor_drop, "gauntlet_rush": gauntlet_rush, "show_off": show_off, "heavy_lift": heavy_lift,
    "light_lance": light_lance, "slow_hour": slow_hour, "quicken": quicken, "read_weakness": read_weakness, "decode": decode,
    "emerald_bloom": emerald_bloom, "brindle_blur": brindle_blur, "iron_hide": iron_hide, "over_here": over_here,
    "cartwheel_combo": cartwheel_combo, "rigging_drop": rigging_drop, "core_crownhaven": core_crownhaven,
    "ground_swell": ground_swell, "coral_haven": coral_haven, "dino_call_trex": dino_call_trex,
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
