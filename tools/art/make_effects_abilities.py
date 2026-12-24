"""Effects of the first abilities of Ellie, Champ, Sophie and Caelen.

Blows come from the right, where the party stands. What helps the party rises around the one it helps.
"""

from __future__ import annotations

import math

import numpy as np

import pixel
import steady
from effects import (C, FEET, FX, RIG, S, arc, around, burst, crumbs, disc, drop, flat, frame, lay, leaf, light, mote, petals, puff, ribbon, ring, shrink,
                     spokes, stone, streak, swell, turned)
from palette import RAMPS, mix
from rig import Point

ROWS = np.arange(S)[:, None]

# Ellie ---------------------------------------------------------------------------------------------


def bird(img: np.ndarray, x: float, y: float, turn: float, wing: float, size: float = 1.0) -> None:
    """The white seabird of the far reef. `turn` 0 flies to the left, -45 dives; `wing` 1 is spread, 0 folded back."""
    def at(px: float, py: float) -> Point:
        dx, dy = turned(px * size, py * size, turn)
        return x + dx, y + dy

    layers = []
    for side, ramp in ((-1, "white"), (1, "white")):
        tip = at(4 + 9 * (1 - wing), side * (4 + 13 * wing))
        points = [at(-3, side * 1), at(-1 + 4 * (1 - wing), side * (3 + 6 * wing)), tip, at(4 + 6 * (1 - wing), side * (2.4 + 5 * wing)), at(4, side * 0.6)]
        img_wing = RIG.tone(pixel.poly(S, S, points), RAMPS[ramp], lit=1 if side < 0 else 0)
        end = disc(*tip, 4.2 * size) & (img_wing[..., 3] == 255)
        pixel.paint(img_wing, end, RAMPS["slate"][1])
        pixel.paint(img_wing, disc(*tip, 5.6 * size) & (img_wing[..., 3] == 255) & ~end, RAMPS["slate"][3])
        layers.append(RIG.layer(img_wing))
    layers.insert(1, RIG.cloth([at(4, -1.4), at(10.5, -3), at(9, 0), at(10.5, 3), at(4, 1.4)], "white", lit=0))
    layers.append(RIG.limb([at(-6.4, 0), at(-2, 0), at(5, 0)], [4.0 * size, 5.0 * size, 2.4 * size], "white"))
    layers.append(RIG.limb([at(-8.6, 0), at(-10.6, 0.3)], [1.8 * size, 1.2], "coral_gold"))
    eye = at(-7.2, -0.9 if abs(turn) < 90 else 0.9)
    layers.append(RIG.dots([(eye[0] - 0.5, eye[1] - 0.5, RAMPS["eye"][0])]))
    lay(img, layers)


def feather(img: np.ndarray, x: float, y: float, look: int) -> None:
    white = RAMPS["white"]
    rows = ("..l\n.ll\nlls\nls.\nq..", "ll..\n.lls\n..sq")[look % 2]
    pixel.grid(img, round(x) - 1, round(y) - 2, rows, {"l": white[3], "s": white[1], "q": RAMPS["slate"][1]})


def seabird() -> list[np.ndarray]:
    """She calls, and a seabird folds its wings and dives. It does not stay to be thanked."""
    out = []
    img = frame()
    light(img, arc(50, 14, 12, 9, 200, 350, 2.6), "wind", heart=1)
    bird(img, 50, 13, -8, 1.0, 0.8)
    out.append(img)
    img = frame()
    for a, b, w in (((62, 0), (46, 14), 4), ((63, 12), (50, 23), 3), ((50, 0), (38, 11), 3)):
        light(img, streak(a, b, w, 0.6), "wind", heart=1)
    bird(img, 40, 21, -42, 0.28)
    out.append(img)
    img = frame()
    light(img, burst(28, 34, 25, 10, 9, 20, 1, 0.35), "wind")
    for a, b, w in (((63, 1), (34, 28), 5), ((52, 0), (30, 22), 3), ((63, 14), (40, 35), 3)):
        light(img, streak(a, b, w, 0.75), "wind")
    bird(img, 28, 33, -40, 0.12, 1.05)
    out.append(img)
    # It pulls up, and the wind that followed it strikes crosswise.
    img = frame()
    light(img, arc(34, 30, 25, 20, 20, 175, 9, 0.6, -14), "wind")
    light(img, arc(30, 30, 19, 23, -120, 62, 6, 0.5, 20), "wind")
    for x, y, look in ((40, 14, 0), (50, 34, 1)):
        feather(img, x, y, look)
    bird(img, 15, 23, 24, 0.75)
    out.append(img)
    img = frame()
    light(img, arc(32, 31, 30, 24, 10, 120, 6, 0.6, -14), "wind", heart=1)
    light(img, arc(31, 31, 25, 28, -110, 0, 4, 0.5, 20), "wind", heart=1)
    for x, y, look in ((42, 21, 1), (53, 40, 0), (30, 28, 0)):
        feather(img, x, y, look)
    bird(img, 7, 7, 34, 1.0, 0.8)
    out.append(img)
    img = frame()
    light(img, arc(32, 31, 33, 27, 25, 80, 2.4, 0.6, -14), "wind", rim=False, heart=0)
    light(img, arc(31, 31, 29, 31, -80, -30, 2, 0.5, 20), "wind", rim=False, heart=0)
    for x, y, look in ((40, 30, 0), (55, 47, 1), (31, 37, 1)):
        feather(img, x, y, look)
    out.append(img)
    img = frame()
    feather(img, 42, 38, 1)
    feather(img, 30, 46, 0)
    for x, y in ((56, 52), (14, 50)):
        mote(img, x, y, 0, "wind")
    return out + [img]


def spiral(img: np.ndarray, foot: float, height: float, turns: float, phase: float, r0: float, r1: float, wide: float, kind: str) -> None:
    """A ribbon that climbs around somebody: thin and dark where it passes behind them, a full
    crescent where it passes in front."""
    steps = 120
    back, front = np.zeros((S, S), bool), np.zeros((S, S), bool)
    run: list[Point] = []
    last = None
    for i in range(steps + 1):
        t = i / steps
        a = t * turns * 2 * math.pi + phase
        here = steady.sin(a) > -0.25
        if run and (here != last or i == steps):
            widths = [0.8 + wide * swell(k / len(run), 0.6) if last else 1.2 for k in range(len(run))]
            if last:
                front |= ribbon(run, widths)
            else:
                back |= ribbon(run, widths)
            run = []
        run.append((C + steady.cos(a) * (r0 + (r1 - r0) * t), foot - t * height + steady.sin(a) * 5))
        last = here
    flat(img, back, FX[kind][1])
    light(img, front, kind)


def tide_mend() -> list[np.ndarray]:
    """Cool water climbs around the hurt one, closes over them and is gone."""
    out = []
    for i, (height, turns) in enumerate(((8, 0.7), (24, 1.2), (42, 1.8))):
        img = frame()
        light(img, ring(C, FEET, 14 + i * 3, 4 + i * 0.6, 2.4), "water", heart=1)
        spiral(img, FEET - 2, height, turns, 0.6 + i * 1.1, 17, 19 - i * 2, 4.2 + i * 0.6, "water")
        for k in range(2 + i * 2):
            drop(img, 9 + (k * 23 + i * 7) % 48, FEET - 6 - (k * 13) % (12 + i * 14), 2 + k % 2)
        out.append(img)
    # The peak: a lily of water opens below, light above.
    img = frame()
    light(img, ring(C, FEET, 25, 6.6, 3), "water")
    spiral(img, FEET - 5, 46, 1.9, 3.5, 21, 11, 5.4, "water")
    for dx, up, w in ((-24, 13, 7), (24, 13, 7), (-13, 17, 8), (13, 17, 8), (0, 15, 9)):
        petal = [(C + dx * 0.55 - w * 0.5, FEET + 4), (C + dx * 0.9 - w * 0.55, FEET - up * 0.45), (C + dx * 1.15, FEET - up), (C + dx * 0.9 + w * 0.55, FEET - up * 0.45), (C + dx * 0.55 + w * 0.5, FEET + 4)]
        light(img, pixel.poly(S, S, petal), "water")
    for x, y, size in ((32, 6, 3), (12, 13, 2), (52, 15, 2), (22, 25, 1), (45, 31, 1)):
        mote(img, x, y, size, "water")
    out.append(img)
    for i in range(3):
        img = frame()
        light(img, ring(C, FEET, 25 + i * 2, 6.6 + i * 0.4, 2.4 - i * 0.7, 6 + i, 0.72 - i * 0.22, 0.1 * i), "water", rim=i == 0, heart=1 if i == 0 else 0)
        spots = ((12, 30, 3), (52, 28, 3), (24, 18, 2), (41, 14, 3), (32, 33, 2), (18, 44, 2), (47, 45, 2))
        for k, (x, y, size) in enumerate(spots):
            if k % 3 <= 2 - i:
                drop(img, x, y - i * 5, max(size - i, 1))
        for k, (x, y, size) in enumerate(((32, 5, 2), (16, 11, 2), (49, 11, 2), (27, 27, 1))):
            if k <= 3 - i:
                mote(img, x, y - i * 2 + 2, max(size - i, 0), "water")
        out.append(img)
    return out


def moss_glow() -> list[np.ndarray]:
    """Cave moss wakes: round soft lights open like a flower, become a wreath, and the spores drift up."""
    out = []

    def lights(img: np.ndarray, r: float, size: float, turn: float, heart: int = 2) -> None:
        for x, y in around(8, r, turn):
            light(img, disc(x, y, size), "nature", heart=min(heart, 1))
            flat(img, disc(x - size * 0.25, y - size * 0.25, size * 0.34), FX["nature"][4])

    for i, (core, r, size, turn) in enumerate(((4, 0, 0, 0), (9, 13, 2.4, 0), (13, 20, 4, 10), (15, 25, 4.6, 18))):
        img = frame()
        if i:
            light(img, ring(C, C, r + size + 4, r + size + 4, 1.3, 16, 0.5, i * 0.25), "nature", rim=False, heart=0)
            lights(img, r, size, turn, heart=2 if i > 1 else 1)
        light(img, petals(C, C, core, 0.24, 8, turn), "nature", heart=0)
        flat(img, petals(C, C, core * 0.72, 0.3, 8, turn + 22.5), FX["nature"][3])
        flat(img, petals(C, C, core * 0.4, 0.3, 8, turn), FX["nature"][4])
        if i == 3:  # a second ring of buds between the first
            for x, y in around(8, 19, turn + 22.5):
                mote(img, x - 0.5, y - 0.5, 1, "nature")
        out.append(img)
    # The flower opens into a wreath; the middle is clear again.
    for i, (r, wide, gaps, keep) in enumerate(((26, 5, 0, 1), (28, 3.4, 8, 0.66), (30, 1.6, 8, 0.4))):
        img = frame()
        wreath = petals(C, C, r, 0.16, 8, 30 + i * 6) & ~petals(C, C, r - wide, 0.16, 8, 30 + i * 6)
        if gaps:
            wreath &= ring(C, C, 40, 40, 38, gaps, keep, 0.4 + i * 0.12)
        light(img, wreath, "nature", rim=i < 2, heart=2 - i)
        if i < 2:
            light(img, petals(C, C, 9 - i * 4, 0.24, 8, 26), "nature", heart=0)
            flat(img, petals(C, C, 5 - i * 2.4, 0.3, 8, 4), FX["nature"][4 - i])
        for k, (x, y, size) in enumerate(((20, 24, 1), (43, 20, 2), (31, 14, 1), (24, 41, 1), (42, 40, 0), (12, 33, 1), (53, 30, 1), (36, 28, 0))):
            if k % 3 <= 2 - i:
                mote(img, x + steady.sin(k + i) * 2, y - i * 5, max(size - i // 2, 0), "nature")
        out.append(img)
    img = frame()
    for x, y, size in ((21, 10, 1), (44, 6, 1), (32, 19, 0), (13, 18, 0), (52, 15, 0), (27, 30, 0)):
        mote(img, x, y, size, "nature")
    return out + [img]


def turtle(img: np.ndarray, y: float, r: float, kind: str = "whole", shine: int = -1) -> None:
    """A sea turtle seen from above, made of water. Its shell is as wide as the one it covers."""
    ramp = FX["water"]
    sea = RAMPS["shallow"]
    at = lambda px, py: (C + px * r, y + py * r)
    if kind == "whole":
        flippers = np.zeros((S, S), bool)
        for side in (-1, 1):
            flippers |= ribbon([at(side * 0.7, -0.55), at(side * 1.15, -0.72), at(side * 1.4, -0.3)], [r * 0.42, r * 0.36, r * 0.12])
            flippers |= ribbon([at(side * 0.62, 0.7), at(side * 0.86, 1.06)], [r * 0.34, r * 0.18])
        head = disc(*at(0, -1.16), r * 0.27, r * 0.33)
        for part in (flippers, head):
            pixel.paint(img, pixel.grow(part) & ~part, ramp[1])
            pixel.paint(img, part, sea[2])
            pixel.paint(img, part & ~pixel.shift(part, 1, 1), sea[3])
        for side in (-1, 1):
            pixel.put(img, round(C + side * r * 0.14 - 0.5), round(y - r * 1.24), RAMPS["eye"][0])
    shell = disc(C, y, r, r * 1.04)
    plates = np.zeros((S, S), bool)
    hexagon = [at(0.46 * steady.cos(math.radians(60 * k)), 0.48 * steady.sin(math.radians(60 * k))) for k in range(6)]
    for k in range(6):
        plates |= RIG.stroke(tuple(v - 0.5 for v in hexagon[k]), tuple(v - 0.5 for v in hexagon[(k + 1) % 6]))
        a = math.radians(60 * k)
        far = at(0.94 * steady.cos(a), 0.98 * steady.sin(a))
        plates |= RIG.stroke(tuple(v - 0.5 for v in hexagon[k]), (far[0] - 0.5, far[1] - 0.5))
    edge = shell & ~shrink(shrink(shell))
    if kind == "whole":
        pixel.paint(img, pixel.grow(shell) & ~shell, ramp[0])
        pixel.paint(img, shell, ramp[2])
        lit = disc(C - r * 0.3, y - r * 0.34, r * 0.6) & shell
        pixel.paint(img, lit, mix(ramp[2], ramp[3], 0.45))
        pixel.paint(img, plates & shell, ramp[1])
        pixel.paint(img, pixel.shift(plates, 1, 1) & shell & ~plates & lit, ramp[3])
    else:
        pixel.paint(img, plates & shell, ramp[3])
    if kind == "whole":
        pixel.paint(img, edge, ramp[3])
        pixel.paint(img, edge & ~pixel.shift(shell, -1, -1), ramp[1])
        pixel.paint(img, arc(C, y, r - 3.5, r - 3.3, 190, 262, 2.6, 0.5), ramp[4])
        if shine >= 0:
            yy, xx = np.mgrid[0:S, 0:S]
            band = np.abs(xx + yy * 0.6 - (18 + shine * 22)) < 3
            pixel.paint(img, band & shell & ~edge, ramp[4])
    else:
        pixel.paint(img, edge & ring(C, y, r + 1, r * 1.04 + 1, r, 9, 0.6), ramp[2])


def sea_turtle() -> list[np.ndarray]:
    """An old turtle rises out of the ground water and holds its shell over a friend."""
    out = []
    img = frame()
    light(img, ring(C, FEET, 18, 4.6, 2.4), "water", heart=1)
    light(img, ring(C, FEET, 9, 2.4, 1.6), "water", heart=0)
    for x, y, size in ((18, 46, 2), (45, 44, 2), (32, 40, 3)):
        drop(img, x, y, size)
    out.append(img)
    for y, r in ((46, 11), (37, 17), (33, 20), (33, 20)):
        i = len(out)
        img = frame()
        if i < 3:
            light(img, ring(C, FEET, 22 + i * 2, 5.6, 2.4), "water", heart=1)
        turtle(img, y, r, shine={3: 0, 4: 1}.get(i, -1))
        if i < 3:  # water still runs off its back
            for x, dy, size in ((12, 4, 3), (53, 2, 3), (22, 18, 2), (42, 18, 2)):
                drop(img, x, y + dy, size)
        else:
            for x, py, size in ((7, 12, 2), (57, 16, 2), (56, 52, 1), (8, 50, 1)):
                mote(img, x, py, size - (i == 4 and size > 1), "water")
        out.append(img)
    for i in range(2):  # only the shape of the shell stays, and then that goes too
        img = frame()
        if i == 0:
            turtle(img, 33, 21, "lines")
        else:
            light(img, ring(C, 33, 22, 23, 1.2, 9, 0.3, 0.2), "water", rim=False, heart=0)
        for x, y, size in ((10, 14, 2), (54, 17, 2), (24, 9, 1), (47, 50, 1), (15, 47, 1)):
            if i == 0 or size == 1:
                drop(img, x, y + i * 5, size)
        out.append(img)
    return out


# Champ ---------------------------------------------------------------------------------------------


def brindle_dash() -> list[np.ndarray]:
    """Too fast to see: a line of white, a hit, and leaves and dust left behind."""
    out = []

    def trail(img: np.ndarray, head: float, tail: float, thick: float, y: float = 36) -> None:
        """Champ as a blur, running to the left, with a teal ribbon in his wake."""
        light(img, streak((tail, y - 4), (head + 3, y - 3), thick * 0.62, 0.75), "hit", heart=1)
        teal = RAMPS["teal"]
        wave = ribbon([(head + (tail - head) * t, y - 1 + steady.sin(t * 9) * 3.4) for t in np.linspace(0.12, 1, 14)], [3.2 - 2 * t for t in np.linspace(0, 1, 14)])
        pixel.paint(img, pixel.grow(wave) & ~wave, teal[1])
        pixel.paint(img, wave, teal[3])
        light(img, streak((tail, y + 4), (head, y + 1), thick, 0.86), "hit")

    img = frame()
    trail(img, 40, 66, 6)
    puff(img, 58, FEET - 4, 4)
    out.append(img)
    img = frame()
    trail(img, 14, 66, 9)
    puff(img, 55, FEET - 5, 5)
    puff(img, 44, FEET - 3, 3.4)
    out.append(img)
    img = frame()
    light(img, burst(30, 34, 28, 10, 8, 8, 0.85, 0.35), "hit")
    trail(img, -6, 52, 8)
    puff(img, 52, FEET - 7, 5.4)
    puff(img, 40, FEET - 4, 4)
    for x, y, look in ((40, 20, 0), (52, 26, 1)):
        leaf(img, x, y, look)
    out.append(img)
    img = frame()
    light(img, spokes(30, 34, 14, 29, 8, 8, 4, 0.85, every=0.35), "hit", heart=1)
    light(img, streak((40, 39), (-8, 36), 5, 0.8), "hit", heart=1)
    puff(img, 51, FEET - 10, 4.8)
    puff(img, 37, FEET - 6, 4)
    puff(img, 24, FEET - 3, 3)
    for x, y, look in ((44, 15, 1), (55, 22, 2), (18, 18, 0)):
        leaf(img, x, y, look)
    out.append(img)
    img = frame()
    for a, b in (((26, 31), (0, 30)), ((36, 38), (6, 36)), ((22, 43), (4, 42))):
        light(img, streak(a, b, 2.4, 0.8), "hit", heart=1)
    for x, y, r in ((52, FEET - 13, 3.6), (38, FEET - 9, 3), (23, FEET - 5, 2.6)):
        puff(img, x, y, r)
    for x, y, look in ((42, 20, 2), (55, 30, 0), (17, 25, 1)):
        leaf(img, x, y, look)
    out.append(img)
    img = frame()
    for a, b in (((12, 30), (0, 30)), ((16, 37), (4, 37))):
        light(img, streak(a, b, 1.4, 0.8), "hit", rim=False, heart=0)
    crumbs(img, [(52, 38), (39, 43), (24, 48)])
    for x, y, look in ((44, 32, 0), (16, 38, 2)):
        leaf(img, x, y, look)
    return out + [img]


def teeth(img: np.ndarray, x: float, y: float, gap: float, wide: float) -> None:
    """Two short rows of dog teeth around an ankle: a fang on each side and small ones between."""
    white = RAMPS["white"]
    step = wide / 5
    for side in (1, -1):
        base = y + side * (gap + 6)
        for k in (-2, 2, -1, 1, 0) if side < 0 else (-1.5, 1.5, -0.5, 0.5):  # the lower teeth fit between the upper ones
            px, bow = x + k * step, abs(k) * 1.4 * side
            tall = 12 if abs(k) >= 1.5 else 8
            tooth = pixel.poly(S, S, [(px - step * 0.48, base - bow), (px + step * 0.48, base - bow), (px + 0.5, base - bow - side * tall), (px - 0.5, base - bow - side * tall)])
            pixel.paint(img, pixel.grow(tooth) & ~tooth, RAMPS["brindle"][0])
            pixel.paint(img, tooth, white[3])
            pixel.paint(img, tooth & ~pixel.shift(tooth, -1, 0), white[1])


def ankle_nip() -> list[np.ndarray]:
    """Quick, low and rude."""
    out = []
    y = 46
    for i, (gap, wide) in enumerate(((6, 23), (11, 30), (2, 30))):
        img = frame()
        if i == 2:
            light(img, burst(C, y, 25, 10, 9, -90, 0.7, 0.3), "hit")
        teeth(img, C, y, gap, wide)
        if i == 1:
            for x in (10, 54):
                light(img, streak((x, y - 9), (x + (3 if x < C else -3), y + 6), 2.4, 0.5), "hit", heart=1)
        out.append(img)
    img = frame()
    light(img, spokes(C, y, 13, 26, 10, 18, 3.6, 0.66, every=0.4), "hit", heart=1)
    teeth(img, C, y, 4, 26)
    out.append(img)
    img = frame()
    light(img, spokes(C, y, 20, 29, 10, 18, 2.4, 0.66, every=0.4), "hit", heart=0)
    puff(img, 15, FEET - 2, 3.4)
    puff(img, 49, FEET - 2, 3.4)
    out.append(img)
    img = frame()
    puff(img, 11, FEET - 5, 2.2)
    puff(img, 53, FEET - 5, 2.2)
    crumbs(img, [(24, 50), (41, 52)])
    return out + [img]


PAW = """
..b.b..
b.b.b.b
b.....b
..bbb..
.bbbbb.
.bb.bb.
"""


def scent_trail() -> list[np.ndarray]:
    """What Champ's nose sees: a curling ribbon of scent, and the prints that lead along it."""
    out = []
    path = [(4 + t * 56, 34 - steady.sin(t * math.pi * 2.2) * 11 - t * 8) for t in np.linspace(0, 1, 40)]
    curl = [(60 - steady.sin(a) * 6.5 * (1 - a / 9), 12 + 6 - steady.cos(a) * 6.5 * (1 - a / 9)) for a in np.linspace(0, 6.4, 20)]
    prints = ((9, 54), (21, 49), (33, 55), (45, 49), (56, 54))
    teal, gold = RAMPS["teal"], FX["hit"]
    for i in range(8):
        img = frame()
        start, stop = max(0, (i - 4) * 14), min(40, 10 + i * 9)
        points = path[start:stop]
        if len(points) > 3:
            widths = [1.2 + 3.6 * steady.sin(math.pi * k / (len(points) - 1)) for k in range(len(points))]
            wave = ribbon(points, widths)
            under = pixel.shift(wave, 0, 3) | pixel.shift(wave, -1, 3)
            pixel.paint(img, pixel.grow(wave | under) & ~(wave | under), teal[1])
            pixel.paint(img, under, teal[2])
            pixel.paint(img, wave, gold[2])
            pixel.paint(img, shrink(wave), gold[4])
        if 4 <= i <= 6:
            tip = ribbon(curl[: 2 + (i - 3) * 9], [2.6 - 0.06 * k for k in range(len(curl[: 2 + (i - 3) * 9]))]) if i < 6 else ribbon(curl[9:], [1.6] * len(curl[9:]))
            pixel.paint(img, pixel.grow(tip) & ~tip & (img[..., 3] == 0), teal[1])
            pixel.paint(img, tip, gold[2])
        for k, (x, y) in enumerate(prints):
            age = i - k
            if 0 <= age <= 3:
                paw = pixel.new(S, S)
                pixel.grid(paw, x - 3, y - 3, PAW, {"b": (gold[4], gold[2], gold[2], gold[1])[age]})
                pixel.over(img, pixel.outline(paw, {}, teal[1]) if age < 3 else paw)
        for k, (x, y) in enumerate(((16, 16), (30, 42), (48, 36))):
            if k <= i - 2 <= k + 3:
                leaf(img, x + i * 1.5, y - i, k)
        out.append(img)
    return out


# Sophie --------------------------------------------------------------------------------------------

CRACKS = (((32, 56), (24, 58), (17, 56), (8, 60)), ((32, 56), (40, 58), (48, 55), (58, 59)), ((32, 56), (28, 61), (22, 63)), ((32, 56), (37, 60), (45, 62)))


def split_ground(img: np.ndarray, reach: int) -> None:
    """Cracks with amber light in them, `reach` pieces long."""
    for points in CRACKS:
        for a, b in list(zip(points, points[1:]))[:reach]:
            line = RIG.stroke(a, b)
            flat(img, pixel.shift(line, 0, 1), RAMPS["rock"][0])
            flat(img, line, FX["light"][3])


def power_slam() -> list[np.ndarray]:
    """Everything Sophie weighs, in one paw: broken ground, amber rings and jumping stones."""
    out = []
    img = frame()
    for x, y0, y1 in ((16, 2, 28), (27, 0, 38), (38, 0, 36), (49, 3, 27)):
        light(img, streak((x, y0), (x, y1), 3.4, 0.8), "hit", heart=1)
    light(img, ring(C, FEET, 12, 3, 1.4), "light", heart=0)
    out.append(img)
    img = frame()
    split_ground(img, 1)
    light(img, burst(C, 46, 33, 14, 11, -90, 0.95, 0.35) & (ROWS < FEET + 4), "hit")
    out.append(img)
    img = frame()
    split_ground(img, 2)
    light(img, ring(C, FEET, 27, 7, 4), "light")
    light(img, burst(C, 50, 26, 9, 9, -90, 1.1, 0.4) & (ROWS < FEET), "hit")
    for k, (x, y) in enumerate(((10, 38), (21, 24), (43, 22), (55, 36), (32, 15))):
        stone(img, x, y, k)
    out.append(img)
    img = frame()
    split_ground(img, 3)
    light(img, ring(C, FEET, 31, 8, 3, 7, 0.8, 0.1), "light", heart=1)
    light(img, ring(C, FEET, 18, 4.6, 2.4), "light", heart=1)
    for k, (x, y) in enumerate(((6, 25), (18, 12), (45, 9), (59, 23), (32, 5))):
        stone(img, x, y, k)
    for x, r in ((12, 4.4), (52, 4.4), (24, 3.4), (41, 3.4)):
        puff(img, x, FEET - 6, r)
    out.append(img)
    img = frame()
    split_ground(img, 2)
    light(img, ring(C, FEET, 26, 6.6, 1.8, 7, 0.6, 0.3), "light", heart=0)
    for k, (x, y) in enumerate(((4, 33), (15, 21), (48, 19), (61, 32))):
        stone(img, x, y, k)
    for x, r in ((9, 4), (55, 4), (22, 3), (43, 3)):
        puff(img, x, FEET - 10, r)
    out.append(img)
    img = frame()
    split_ground(img, 1)
    for k, (x, y) in enumerate(((3, 50), (50, 44))):
        stone(img, x, y, k)
    for x in (7, 57):
        puff(img, x, FEET - 14, 2.4)
    return out + [img]


def bone(img: np.ndarray, x: float, y: float, turn: float, long: float, half: int = 0) -> None:
    """Sophie's chew. `half` -1 or 1 draws only that end, with a jagged break."""
    at = lambda px, py: tuple(v + o for v, o in zip(turned(px, py, turn), (x, y)))
    mask = ribbon([at(-long, 0), at(long, 0)], [7, 7])
    for side in (-1, 1):
        mask |= disc(*at(side * long, -4), 5) | disc(*at(side * long, 4), 5)
    if half:
        jag = [(0, -9), (3, -4), (-2, -1), (3, 2), (-1, 5), (2, 9)]
        mask &= pixel.poly(S, S, [at(px, py) for px, py in jag] + [at(half * (long + 12), 12), at(half * (long + 12), -12)])
    layer = RIG.tone(mask, RAMPS["cream"], lit=1, dark=2)
    pixel.paint(layer, ribbon([at(-long * 0.8, -1.6), at(long * 0.8, -1.6)], [1.6, 1.6]) & shrink(mask), "#ffffff")
    lay(img, [layer])


def bone_cracker() -> list[np.ndarray]:
    """Her favorite chew comes down across the target, and the crack is heard in the next cove."""
    out = []
    img = frame()
    light(img, arc(30, 40, 28, 32, -78, -20, 6, 0.4), "hit", heart=1)
    bone(img, 46, 12, 28, 11)
    out.append(img)
    img = frame()
    light(img, arc(26, 44, 28, 34, -80, 0, 9, 0.7), "hit")
    bone(img, 36, 25, -8, 13)
    out.append(img)
    img = frame()
    light(img, burst(C, 33, 33, 13, 10, 10, 1, 0.3), "hit")
    bone(img, C, 33, -24, 15)
    out.append(img)
    img = frame()
    light(img, burst(C, 33, 29, 7, 10, 28, 1, 0.45), "hit")
    zig = [(35, 1), (28, 15), (37, 22), (27, 36), (36, 43), (28, 63)]
    crack = np.zeros((S, S), bool)
    for a, b in zip(zig, zig[1:]):
        crack |= ribbon([a, b], [3, 3])
    bone(img, 26, 36, -30, 13, -1)
    bone(img, 38, 30, -18, 13, 1)
    pixel.paint(img, pixel.grow(crack) & ~crack, RAMPS["cream"][0])
    pixel.paint(img, crack, "#ffffff")
    out.append(img)
    for i in range(2):
        img = frame()
        light(img, spokes(C, 33, 17 + i * 5, 31, 10, 28, 3 - i, every=0.35), "hit", rim=i == 0, heart=1 - i)
        bone(img, 19 - i * 8, 38 + i * 12, -50 - i * 46, 12, -1)
        bone(img, 46 + i * 7, 26 + i * 14, 8 + i * 44, 12, 1)
        for k, (x, y) in enumerate(((27, 20), (37, 14), (30, 46), (42, 45), (22, 28))):
            chip = pixel.new(S, S)
            pixel.grid(chip, round(C + (x - C) * (1 + i * 0.7)), round(y + i * 9 - (4 if k < 2 else 0)), "ll\n.s" if k % 2 else "l\ns", {"l": RAMPS["cream"][3], "s": RAMPS["cream"][1]})
            pixel.over(img, pixel.outline(chip, {}, RAMPS["cream"][0]))
        out.append(img)
    img = frame()
    crumbs(img, [(8, 57), (20, 52), (45, 55), (55, 58), (33, 57)])
    puff(img, 58, FEET, 2.4)
    puff(img, 7, FEET, 2.4)
    return out + [img]


def heavy_haul() -> list[np.ndarray]:
    """Something heavy moves: her paws dig in, the ground glows under them and dust rolls away behind."""
    out = []
    for i in range(7):
        img = frame()
        push = min(i, 4)
        for k, y in enumerate((FEET + 1, FEET + 5)):  # two furrows, longer with every step
            a, b = 54 - k * 4 - push * 2 + (i > 4) * (i - 4) * 4, 58 - k * 4 + push - (i > 4) * (i - 4) * 5
            if i < 6 and b > a:
                x0 = 30 - push * 6 + (i > 4) * 8
                line = RIG.stroke((x0 + k * 5, y), (b, y))
                flat(img, line, RAMPS["rock"][1])
                flat(img, pixel.shift(line, 0, 1), RAMPS["rock"][3])
        if 1 <= i <= 4:
            r = (10, 15, 19, 21)[i - 1]
            light(img, ring(C, FEET, r, r * 0.26, 2.6, 0 if i < 4 else 7, 1 if i < 4 else 0.6), "light", heart=1)
        if 1 <= i <= 5:  # big arrows of effort to the left
            for k in range(3):
                x = 46 - k * 13 - (i - 1) * 3
                on = k <= i - 1 and (i < 4 or k >= i - 3)
                if on:
                    wide = 5.6 if i < 4 else 3.4
                    chevron = ribbon([(x + 7, 17), (x, 29), (x + 7, 41)], [wide * 0.5, wide, wide * 0.5])
                    light(img, chevron, "light" if k == min(i - 1, 2) else "hit", heart=2 if i < 4 else 1)
        for k, (x, r) in enumerate(((44, 4), (53, 5.4), (60, 4.6), (36, 3.4))):
            if k <= i and i < 6:
                puff(img, x + i * 0.8, FEET - 2 - max(i - k - 1, 0) * 2.6, r * (1 if i < 5 else 0.6))
        if 2 <= i <= 4:
            for k, (x, y) in enumerate(((24, 48), (41, 44), (13, 50))):
                stone(img, x, y - (3 - abs(i - 3) * 3), k)
        if i == 6:
            puff(img, 58, FEET - 14, 2.2)
            crumbs(img, [(46, 50), (30, 56), (18, 57)])
        out.append(img)
    return out


# Caelen --------------------------------------------------------------------------------------------

KITE = [(0, -1.0), (0.42, -0.86), (0.72, -0.62), (0.74, -0.1), (0.5, 0.46), (0, 1.0), (-0.5, 0.46), (-0.74, -0.1), (-0.72, -0.62), (-0.42, -0.86)]


def kite(x: float, y: float, r: float, slim: float = 1.0) -> np.ndarray:
    return pixel.poly(S, S, [(x + px * r * slim, y + py * r) for px, py in KITE])


def steel_shield(img: np.ndarray, x: float, y: float, r: float, slim: float = 1.0) -> None:
    """The sun shield: steel in a brass rim, an amber gem in the middle."""
    steel, brass, amber = RAMPS["steel"], RAMPS["brass"], RAMPS["amber"]
    whole = kite(x, y, r, slim)
    rim = max(round(r / 8), 1)
    inner = whole
    for _ in range(rim):
        inner = shrink(inner)
    layer = RIG.tone(whole, brass, lit=1, dark=1)
    xx = np.arange(S)[None, :]
    pixel.paint(layer, inner, steel[2])
    pixel.paint(layer, inner & (xx + 0.5 < x), steel[3])
    pixel.paint(layer, inner & ~pixel.shift(inner, -1, -1), steel[1])
    pixel.paint(layer, whole & ~pixel.shift(whole, 1, 1), brass[3])
    cross = (np.abs(xx + 0.5 - x) < rim * 0.55) | (np.abs(ROWS + 0.5 - (y - r * 0.16)) < rim * 0.55)
    pixel.paint(layer, inner & cross, brass[2])
    for size, shade in ((0.3, brass[1]), (0.24, amber[2]), (0.15, amber[3]), (0.07, amber[4])):
        pixel.paint(layer, disc(x, y - r * 0.16, max(r * size * slim, 0.6), max(r * size, 0.6)) & whole, shade)
    lay(img, [layer])


def shield_bash() -> list[np.ndarray]:
    """The whole shield, all at once, with an apology."""
    out = []
    img = frame()
    steel_shield(img, 53, 32, 17, 0.6)
    out.append(img)
    img = frame()
    for y in (18, 31, 44):
        light(img, streak((64, y), (42, y), 4, 0.8), "hit", heart=1)
    steel_shield(img, 42, 32, 20, 0.7)
    out.append(img)
    img = frame()
    light(img, burst(24, 32, 34, 14, 10, 0, 1, 0.3), "hit")
    steel_shield(img, 31, 32, 23, 0.86)
    light(img, arc(28, 32, 21, 27, 128, 232, 5, 0.5), "hit")
    out.append(img)
    img = frame()
    light(img, spokes(24, 32, 21, 35, 10, 0, 5, every=0.35), "hit")
    steel_shield(img, 34, 32, 22, 0.8)
    for x, y, size in ((10, 12, 3), (6, 46, 2), (25, 4, 2)):
        mote(img, x, y, size, "light")
    out.append(img)
    img = frame()
    light(img, spokes(24, 32, 29, 37, 10, 0, 3, every=0.3), "hit", heart=1)
    light(img, arc(32, 32, 16, 23, 110, 250, 3, 0.5), "hit", heart=1)
    for x, y, size in ((6, 8, 2), (3, 50, 1), (25, 2, 1), (14, 58, 1)):
        mote(img, x, y, size, "light")
    out.append(img)
    img = frame()
    for x, y, size in ((4, 6, 1), (2, 53, 0), (12, 61, 0), (52, 10, 0), (24, 1, 0)):
        mote(img, x, y, size, "light")
    return out + [img]


def brace() -> list[np.ndarray]:
    """Caelen's shield stands before everyone for a moment, in light."""
    out = []
    for i, r in enumerate((11, 20, 28, 28, 28, 29, 30)):
        img = frame()
        whole = kite(C, 32, r)
        inner = whole
        for _ in range(3 if i < 4 else 2 if i < 6 else 1):
            inner = shrink(inner)
        rim = whole & ~inner
        if i >= 5:
            rim &= ring(C, 32, 60, 60, 58, 10, 0.66 if i == 5 else 0.34, 0.25)
        if i < 5:
            pixel.paint(img, pixel.grow(whole) & ~whole, FX["light"][1])
            pixel.paint(img, pixel.grow(inner) & rim & ~inner, FX["light"][2])
            pixel.paint(img, inner & ~shrink(inner), FX["light"][1] if i != 2 else FX["light"][3])
        pixel.paint(img, rim & ~pixel.grow(inner) if i < 5 else rim, FX["light"][3])
        if 1 <= i <= 4:  # the sun in the middle and the arms of the cross
            for a, b in (((C, 32 - r * 0.86), (C, 32 - r * 0.42)), ((C, 32 + r * 0.14), (C, 32 + r * 0.8)), ((C - r * 0.62, 32 - r * 0.16), (C - r * 0.3, 32 - r * 0.16)), ((C + r * 0.3, 32 - r * 0.16), (C + r * 0.62, 32 - r * 0.16))):
                light(img, streak(a, b, 2.6 if i < 4 else 1.4, 0.5), "light", rim=i < 4, heart=1)
            light(img, burst(C, 32 - r * 0.16, r * 0.3, r * 0.17, 8, 0), "light")
        if i in (2, 3):
            yy, xx = np.mgrid[0:S, 0:S]
            flat(img, (np.abs(xx + yy - (44 + (i - 2) * 34)) < 4) & rim, "#ffffff")
            for x, y in ((8, 9), (56, 10)) if i == 2 else ((6, 40), (58, 38), (32, 1)):
                mote(img, x, y, 3 if i == 2 else 2, "light")
        if i in (4, 5):
            for x, y in ((9, 30), (55, 28), (20, 58), (45, 57)):
                mote(img, x, y - (i - 4) * 6, 1, "light")
        out.append(img)
    return out


EFFECTS = {
    "wild_call_seabird": seabird, "tide_mend": tide_mend, "moss_glow": moss_glow, "wild_call_sea_turtle": sea_turtle,
    "brindle_dash": brindle_dash, "ankle_nip": ankle_nip, "scent_trail": scent_trail,
    "power_slam": power_slam, "bone_cracker": bone_cracker, "heavy_haul": heavy_haul,
    "shield_bash": shield_bash, "brace": brace,
}


def main() -> None:
    for name, draw in EFFECTS.items():
        frames = draw()
        pixel.save(pixel.sheet([frames], len(frames)), f"effects/{name}.png")


if __name__ == "__main__":
    main()
