"""Trees, ferns and flowers of Fernhollow."""

from __future__ import annotations

import numpy as np

import palette
import pixel
from fernhollow_leaves import DEEP_LEAF, FERN, FRESH_LEAF, JUNGLE, MID_LEAF, MOSSY, ORCHID, WET, Garden

RAMP = palette.RAMPS

CROWNS = (
    [(18, 44, 14, 9, 1), (47, 44, 14, 9, 1), (32, 46, 15, 9, 1), (13, 32, 12, 11, 0), (50, 33, 12, 11, 1), (32, 34, 16, 13, 0), (22, 19, 14, 12, 0), (42, 19, 14, 11, 0), (32, 11, 13, 10, 0)],
    [(20, 48, 14, 8, 1), (45, 47, 14, 9, 1), (14, 37, 13, 10, 0), (48, 36, 13, 11, 0), (31, 40, 15, 10, 0), (21, 24, 13, 11, 0), (43, 23, 14, 12, 0), (30, 13, 14, 11, 0)],
    [(16, 40, 13, 9, 1), (48, 48, 13, 9, 1), (33, 45, 14, 9, 1), (47, 35, 14, 11, 0), (20, 30, 15, 11, 0), (35, 23, 16, 12, 0), (24, 12, 13, 10, 0)],
)


def tree(look: int) -> np.ndarray:
    """A forest tree of ordinary size: four tiles wide and six high, standing on one."""
    f = Garden(4, 6, seed=31 + look)
    lean = (0, 2, -2)[look]
    layers = [f.trunk([(32, 90), (31, 80), (32 + lean, 62), (31 + lean, 40)], [10, 8, 7, 6], roots=[([(30, 82), (22, 92)], [6, 3]), ([(34, 82), (41, 92)], [6, 3])]),
              f.trunk([(32 + lean, 58), (44 + lean, 44)], [4, 3], moss=False), f.trunk([(31 + lean, 62), (18 + lean, 48)], [4, 3], moss=False)]
    r = (MID_LEAF, DEEP_LEAF, MID_LEAF)[look]
    layers.append(f.crown(CROWNS[look], r))
    hang = f.blank()
    for x, y, n in ((14, 47, 13), (24, 52, 8), (45, 50, 16), (52, 44, 9))[look:look + 3]:
        f.vine(hang, x, y, n, r)
    layers.append(f.layer(hang))
    return f.done(layers, (34, 91.5, 17, 4))


FRONDS = ((205, 14, 6, -5), (-25, 14, 6, 5), (232, 16, 6, -5), (-52, 16, 6, 5), (262, 17, 6, -2), (-76, 15, 6, 3), (196, 9, 5, -3), (-16, 9, 5, 3))
NEST = ((205, 13, 5), (-25, 13, 5), (228, 15, 5), (-48, 15, 5), (252, 17, 5), (-72, 17, 5), (-90, 15, 5), (190, 10, 4), (-10, 10, 4), (222, 9, 4), (-42, 9, 4))


def fern(look: int) -> np.ndarray:
    """A knee-high fern: fronds that rise from one root and bend over, or the broad blades of a bird's-nest fern."""
    f = Garden(2, 2, seed=5 + look)
    img = f.blank()
    if look:
        for k, (angle, long_, wide) in enumerate(NEST):
            f.leaf(img, 16, 27, angle, long_, wide, MID_LEAF if k < 4 else FRESH_LEAF, 3.4 if -90 < angle < 90 else -3.4)
    else:
        for k, (angle, long_, wide, bend) in enumerate(FRONDS):
            f.frond(img, 16, 27, angle, long_, wide, MID_LEAF if k < 2 else FRESH_LEAF, bend)
    return f.done([f.layer(img)], (17, 28.6, 10, 2.6))


def bush(look: int) -> np.ndarray:
    f = Garden(2, 2, seed=11 + look)
    clumps = ([(9, 21, 8, 7, 1), (23, 21, 8, 7, 1), (16, 18, 10, 9, 0)], [(22, 20, 8, 8, 1), (12, 19, 10, 9, 0)])[look]
    layers = [f.crown(clumps, FRESH_LEAF if look else MID_LEAF)]
    if look:
        berries = ((8, 15), (14, 13), (12, 20), (22, 17), (6, 21))
        layers.append(f.dots([(x, y, RAMP["coral_gold"][3]) for x, y in berries] + [(x + 1, y, RAMP["coral_gold"][2]) for x, y in berries]))
    return f.done(layers, (17, 28, 12, 3))


ORCHID_ROWS = """
......................
...oO.......OoO.......
..oOWo.....OoWoO......
...oPO......oPo...oO..
....s........s...oOWo.
....s..oO...s.....oP..
.....soOWo..s.....s...
.....s.oPO.s.....s....
......s.s..s....s.....
..l...s.s.s....s....l.
..ll..ss..s...s...ll..
...lLl.s.ss..ss.lLl...
....lLLlsslLLsslLl....
.....llLLllLLLllll....
......dllLLllLLld.....
........dddddddd......
"""


def orchid(look: int) -> np.ndarray:
    f = Garden(2, 2)
    o = ORCHID if look == 0 else [*RAMP["ribbon_lilac"][:3], RAMP["mist"][2], RAMP["mist"][4]]
    ink = {"o": o[2], "O": o[3], "W": o[4], "P": o[1], "s": FERN[1], "l": FERN[1], "L": FERN[3], "d": FERN[0]}
    rows = ORCHID_ROWS if look == 0 else "\n".join(row[::-1] for row in ORCHID_ROWS.strip("\n").split("\n"))
    return f.done([f.grid(rows, ink, 5, 14)], (17, 29, 9, 2))


BLOSSOMS = """
................
..y.........p...
.yWy.......pWp..
..y....p....p...
..g...pWp...g...
.gg....p.g..g..y
..g.y..g.gg.g.yW
...yWy.g..g....y
.p..y..g.....g..
pWp.g......p.g..
.p..gg....pWp...
.g...g.y...p....
.gg...yWy..g.g..
..g....y..gg.g..
.......g...g....
................
"""


def flowers(look: int) -> np.ndarray:
    one, two = ((RAMP["coral_gold"][3], ORCHID[3]), (RAMP["hearth"][3], RAMP["mist"][2]))[look]
    img = pixel.new(16, 16)
    pixel.grid(img, 0, 0, BLOSSOMS, {"y": one, "p": two, "W": RAMP["amber"][4], "g": FERN[2]})
    return img


def tall_grass(frame: int) -> np.ndarray:
    """Knee-high grass whose tips lean with the wind."""
    img = pixel.new(16, 16)
    g = MID_LEAF
    lean = (0, 1, 2, 1)[frame]
    for i, (x, tall, tone) in enumerate(((1, 9, 2), (4, 12, 3), (6, 9, 2), (8, 13, 3), (11, 10, 2), (13, 12, 3), (3, 7, 3), (9, 7, 4), (14, 6, 4))):
        for k in range(tall):
            t = k / tall
            px = x + round((lean + (i % 3 - 1)) * t * t * 1.3)
            pixel.put(img, px, 15 - k, g[1] if t < 0.3 else g[tone] if t < 0.8 else g[min(tone + 1, 4)])
            if t < 0.55:
                pixel.put(img, px + 1, 15 - k, g[max(tone - 1, 1)])
    return img


ROCKS = ("""
................
................
......3443......
....33443322....
...3443332221...
..344333322221..
..333333222221..
.33323322222110.
.32232222211110.
.22222222111100.
.22122211111100.
..1112111110100.
...11111110000..
""", """
................
................
................
................
.........33.....
........34321...
.......3433221..
..333..3332211..
.334321333221110
.333221122211100
.22221110111000.
..11110..00000..
""")


def rock(look: int) -> np.ndarray:
    """Wet stone with a cap of moss."""
    f = Garden(1, 1)
    img = f.blank()
    pixel.grid(img, 0, 2, ROCKS[look], {str(i): c for i, c in enumerate(WET)})
    solid = img[..., 3] > 0
    green = solid & ~pixel.shift(solid, 0, 3) & (f.xx + f.yy < 17 + look * 8)
    pixel.paint(img, green, FERN[1])
    pixel.paint(img, green & ~pixel.shift(solid, 0, 1), MOSSY[2])
    return f.done([img], (9, 14, 8, 2))


CURTAIN = ((22, 72, 262, 50, 15, -4, 0), (58, 72, -78, 50, 15, 5, 0), (40, 72, 268, 62, 17, -4, 0), (18, 74, 238, 34, 13, -9, 0), (62, 74, -56, 34, 13, 9, 0),
           (31, 74, 250, 52, 15, -9, 1), (49, 74, -66, 54, 15, 10, 1), (16, 76, 215, 22, 11, -8, 1), (64, 76, -32, 22, 11, 8, 1), (40, 76, -84, 46, 14, 6, 1),
           (26, 77, 236, 34, 12, -9, 2), (54, 77, -52, 34, 12, 9, 2), (40, 78, 255, 34, 12, -6, 2), (34, 78, 222, 26, 11, -9, 2), (47, 78, -40, 27, 11, 9, 2), (46, 78, -74, 27, 11, 5, 2))
CURL = ".333.\n33.33\n3.323\n33.2.\n.2...\n.22..\n..2..\n..2..\n..2.."


def fern_curtain() -> np.ndarray:
    """Giant ferns that close the way to the Mossy Valley. There is nothing to see behind them."""
    f = Garden(5, 5, seed=71)
    img = f.blank()
    pixel.paint(img, pixel.poly(f.w, f.h, [(10, 78), (14, 50), (26, 36), (40, 30), (54, 36), (66, 50), (70, 78)]), JUNGLE[1])
    for x, y, angle, long_, wide, bend, tone in CURTAIN:
        f.frond(img, x, y, angle, long_, wide, (DEEP_LEAF, MID_LEAF, FRESH_LEAF)[tone], bend)
    # Young fronds, still rolled up.
    curl = palette.keys(**{"01234": "fern"})
    layers = [f.layer(img)] + [f.grid(CURL, curl, x, y) for x, y in ((30, 38), (9, 52), (65, 48))]
    return f.done(layers, (41, 78, 32, 2.4))
