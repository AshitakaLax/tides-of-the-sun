"""Draws two things that move in the palace of Kingsreach: the pillar that falls in b11, and the King's phonograph.

`throne_pillar`, 64x96, rows: whole, cracked, falling (4 frames), caught, down. Its foot is two tiles wide and
stands in the middle of the bottom row. Whole and cracked it is the same pillar as `pillar_*` on the tile sheet.
While it is caught, somebody of 20x28 pixels stands below it with his feet at (HOLD, 95) and his hands up. A row
with fewer pictures repeats them, because a map shows every column in turn.
"""

from __future__ import annotations

import json
import math

import numpy as np

import pixel
import steady
from houses import RAMP
from palace_furniture import BRASS, CREAM, LONG, MAHOGANY, PAD_FOOT, STONE, column, cracks, local, pillar, pillar_foot, rubble
from rooms import Room

HOLD = 24  # the column of pixels in which the hands of whoever catches the pillar meet it
CAUGHT = ((56.0, 87.0), 45.0)  # lower end and lean
STATES = ("whole", "cracked", "falling", "caught", "down")


def dust(f: Room, puffs: list[tuple[float, float, float]]) -> np.ndarray:
    """Stone dust in two flat shades. Its rim is broken into loose pixels."""
    img = pixel.new(f.w, f.h)
    for x, y, r in puffs:
        cloud = f.oval(x, y, r, r * 0.7)
        pixel.paint(img, cloud & (((f.xx + f.yy) % 2 == 0) | f.oval(x, y, r * 0.6, r * 0.42)), STONE[3])
        pixel.paint(img, f.oval(x - r * 0.2, y - r * 0.2, r * 0.45, r * 0.3), STONE[4])
    return img


def falling(k: int) -> np.ndarray:
    """It gives way at the crack: a jolt, then the weight tells, and it comes faster and faster."""
    f = Room(4, 6)
    share = (0.0, 0.16, 0.5, 0.88)[k]
    lean = CAUGHT[1] * share
    x = PAD_FOOT[0] + (CAUGHT[0][0] - PAD_FOOT[0]) * share
    foot = (x, 78 + (CAUGHT[0][1] - 78) * min(1.0, share * 1.3))
    piece = [column(f, foot, lean), cracks_above(f, foot, lean)]
    chips = (((14, 80, 2), (46, 78, 2), (49, 86, 1)), ((12, 84, 2), (47, 74, 2), (52, 84, 2), (9, 91, 1)),
             ((8, 90, 2), (46, 90, 3), (30, 80, 1), (54, 92, 1)), ((5, 91, 2), (36, 91, 2), (13, 84, 1), (28, 92, 1)))[k]
    haze = [[(20, 80, 4), (44, 80, 4)], [(18, 82, 6), (46, 79, 5)], [(16, 86, 6), (36, 84, 6), (54, 74, 4)], [(14, 88, 6), (40, 87, 7), (57, 71, 4)]][k]
    return f.raw([f.end([pillar_foot(f, stump=k < 2), *piece, rubble(f, chips)]), dust(f, haze)])


def cracks_above(f: Room, foot: tuple[float, float], lean: float) -> np.ndarray:
    """What is left of the cracks on the piece that falls."""
    line = np.zeros((f.h, f.w), bool)
    for crack in (((10, 6), (16, 3), (22, 4)), ((9, -5), (15, -7), (21, -4)), ((33, 9), (29, 5), (32, 1))):
        for a, b in zip(crack, crack[1:]):
            line |= f.stroke(local(foot, lean, *a), local(foot, lean, *b))
    return f.fill((line, STONE[0]), line=False)


def caught() -> np.ndarray:
    """The left half of its base has burst: whoever holds it stands there, and a map draws people behind a prop in
    the same row."""
    f = Room(4, 6)
    foot, lean = CAUGHT
    base = pillar_foot(f)
    base[f.xx < 39 + np.array((0, 2, 1, 3, 0, 1))[f.yy % 6]] = 0
    stones = ((3, 92, 2), (9, 94, 1), (37, 92, 2), (45, 80, 1), (12, 90, 1))
    return f.end([base, column(f, foot, lean), cracks_above(f, foot, lean), rubble(f, stones)], (44, 94, 18, 2))


def down() -> np.ndarray:
    """Set down with care, as one sets down somebody who is asleep. It has come apart in two all the same."""
    f = Room(4, 6)
    head = column(f, (41, 80), 90, start=0, long=39)
    rest = column(f, (62, 80), 90, start=0, long=18, head=False)
    stones = ((38, 92, 2), (47, 92, 1), (5, 93, 1), (57, 93, 1), (42, 67, 1))
    return f.end([pillar_foot(f), rest, head, rubble(f, stones)], (33, 93.4, 30, 2.2))


# The phonograph --------------------------------------------------------------------------------------

NOTE = """
..oo.
..o.o
..o..
.oo..
.oo..
"""


def phonograph(state: str, k: int) -> np.ndarray:
    """A mahogany box with a crank, a wax cylinder, and a horn like a large yellow flower. 24x24."""
    f = Room(2, 2)  # drawn on 32x32, and cut out below
    m, b = MAHOGANY, BRASS
    play = state == "playing"
    swell = (0.0, 0.6, 0.0, -0.4)[k] if play else 0.0
    box = f.paint((6, 24, 17, 7, m[2]), (6, 24, 17, 1, m[4]), (6, 25, 17, 1, m[3]), (8, 27, 13, 3, m[3]), (8, 27, 13, 1, m[1]), (5, 30, 19, 1, m[1]), (13, 27, 3, 2, b[4]))
    wax = f.paint((7, 20, 9, 3, "#9a6236"), (7, 20, 9, 1, "#c98f58"), (7, 22, 9, 1, "#6f4228"), (6, 20, 1, 3, b[3]), (16, 20, 1, 3, b[3]))
    grooves = f.dots([(7 + (x + k * play) % 9, y, "#6f4228") for x, y in ((1, 21), (4, 21), (7, 20))])
    a = math.radians(k * 90 if play else 60)
    hx, hy = 24.5 + float(steady.cos(a)) * 1.6, 26.5 + float(steady.sin(a)) * 1.6
    crank = f.fill((f.stroke((22, 26), (24, 26)) | f.stroke((24, 26), (hx, hy)), b[2]))
    neck = f.fill((f.shape([(14, 21), (13, 16), (20, 16), (18, 19), (17, 22), (15, 22)]), b[2]), (f.box(14, 16, 2, 6), b[3]))
    cx, cy, r = 16.5, 12.5, 4.6 + swell
    rim = f.oval(cx, cy, r, r)
    for t in range(8):
        turn = math.radians(t * 45 + 22.5)
        rim = rim | f.oval(cx + float(steady.cos(turn)) * (r - 1.2), cy + float(steady.sin(turn)) * (r - 1.2), 2.3, 2.3)
    lit = f.xx + f.yy < 27
    horn = f.fill((rim, b[3]), (rim & lit, b[4]), (rim & (f.xx + f.yy > 32), b[2]), (f.oval(cx, cy, r - 1, r - 1), b[2]), (f.oval(cx, cy, r - 1, r - 1) & lit, b[1]), (f.oval(cx + 0.3, cy + 0.3, 2.3, 2.3), b[0]))
    layers = [f.end([box, crank, wax, grooves, neck, horn])]
    if play:
        x, y = ((23, 13), (23, 10), (5, 13), (5, 10))[k]
        layers.append(f.end([f.grid(NOTE, {"o": RAMP["royal_blue"][3] if k < 2 else RAMP["bougainvillea"][3]}, x, y)]))
    return f.raw(layers)[7:31, 4:28]


def main() -> None:
    rows = [[pillar("whole")] * 4, [pillar("cracked")] * 4, [falling(k) for k in range(4)], [caught()] * 4, [down()] * 4]
    pixel.save(pixel.sheet(rows, 4), "props/throne_pillar.png")
    (pixel.ASSETS / "props/throne_pillar.json").write_text(json.dumps({"frame": [64, 96], "states": list(STATES)}) + "\n")
    states = ["still", "playing"]
    pixel.save(pixel.sheet([[phonograph(s, k if s == "playing" else 0) for k in range(4)] for s in states], 4), "props/phonograph.png")
    (pixel.ASSETS / "props/phonograph.json").write_text(json.dumps({"frame": [24, 24], "states": states}) + "\n")
    print("throne_pillar: 5 states, phonograph: 2 states")


if __name__ == "__main__":
    main()
