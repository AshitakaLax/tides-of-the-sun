"""The second level of Fernhollow: houses in the lower branches of great trees, and what holds up the walks.

A tree house is drawn in two parts. The crown with the house stands behind its deck, which is ground of the
map (`pier`); the trunk (`great_trunk`) stands in front of the deck's lower edge, with `under_deck` beside it.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
from fernhollow_ground import BOARD, SHADE
from fernhollow_houses import DEEP_ROOF, GOLD_ROOF, GREEN_ROOF, REED, REED_GREY, REED_GOLD, YOUNG_ROOF, Hut
from fernhollow_leaves import AMBER, BARK, DEEP_LEAF, FERN, FRESH_LEAF, HEARTH, JUNGLE, MID_LEAF, MOSSY, WOVEN, Garden
from fernhollow_plants import tree

RAMP = palette.RAMPS


def low_branch(night: bool) -> np.ndarray:
    """The Low Branch, the inn: a round house in the fork of the greatest tree in town."""
    f = Hut(9, 8, night, 61)
    cx = 74
    layers = [f.crown([(20, 40, 18, 14, 1), (124, 40, 18, 14, 1), (36, 22, 20, 14, 1), (106, 20, 22, 14, 1), (72, 14, 26, 12, 1), (14, 60, 13, 11, 1), (131, 62, 12, 11, 1)], DEEP_LEAF),
              f.trunk([(40, 126), (30, 100), (22, 70), (26, 40)], [22, 14, 11, 7], roots=[([(28, 92), (10, 66)], [8, 5])]),
              f.trunk([(108, 126), (120, 98), (124, 66), (114, 36)], [22, 13, 10, 7], roots=[([(122, 88), (138, 68)], [7, 4])]),
              f.drum(cx, 72, 126, 40, 7, REED), f.doorway(76, 125, 15, 25, "red"), f.eye(49, 100, 6, "sailcloth", "coral_pink"), f.eye(103, 100, 6, "sailcloth", "coral_pink"),
              f.roof(cx, 34, 74, 49, 10, GREEN_ROOF, 5, 13, 18), f.knot(cx, 29, FRESH_LEAF, "coral_pink")]
    layers.append(f.crown([(12, 46, 13, 10, 0), (30, 28, 15, 11, 0), (52, 14, 17, 11, 0), (134, 46, 10, 10, 0), (120, 26, 15, 11, 0), (96, 13, 17, 11, 0), (74, 9, 14, 8, 0)], MID_LEAF))
    hang = f.blank()
    for x, y, n in ((8, 55, 26), (18, 58, 14), (133, 56, 30), (126, 40, 12)):
        f.vine(hang, x, y, n, MID_LEAF, x in (8, 133))
    # The sign: a moon over a hammock.
    pixel.rect(hang, 16, 92, 1, 4, WOVEN[1])
    pixel.rect(hang, 32, 92, 1, 4, WOVEN[1])
    pixel.rect(hang, 12, 96, 25, 15, WOVEN[1])
    pixel.rect(hang, 13, 97, 23, 12, WOVEN[3])
    pixel.rect(hang, 13, 97, 23, 1, WOVEN[4])
    pixel.grid(hang, 14, 98, "......yy.............\n.....yy.........*....\n.....yy..............\n.b....yy...........b.\n.bc...............cb.\n.b.cc...........cc.b.\n.b...ccccooooccc...b.\n.b......ccccc......b.\n.b.................b.", {"y": HEARTH[2], "*": HEARTH[2], "b": BARK[1], "c": RAMP["teal"][1], "o": RAMP["red"][2]})
    layers.append(f.layer(hang))
    return f.done(layers)


def west_house(night: bool) -> np.ndarray:
    """A small house that leans on its tree like an old friend."""
    f = Hut(7, 8, night, 71)
    layers = [f.crown([(20, 30, 18, 14, 1), (84, 34, 22, 14, 1), (50, 18, 30, 14, 1), (100, 54, 11, 12, 1)], DEEP_LEAF),
              f.trunk([(92, 126), (94, 100), (90, 66), (74, 36)], [24, 17, 13, 9], roots=[([(94, 90), (106, 62)], [8, 5]), ([(88, 60), (50, 34)], [9, 5])]),
              f.drum(44, 76, 126, 31, 6, REED_GOLD), f.shut(48, 125, "coral_gold", 13, 23), f.eye(27, 104, 5.5, "teal", "coral_gold"), f.label(63, 103, 6),
              f.post(14.5, 78, 122, 5, 0, -1), f.roof(44, 40, 76, 40, 8, YOUNG_ROOF, 5, 11, 16), f.knot(44, 36, FRESH_LEAF, "orchid"),
              f.crown([(12, 40, 12, 11, 0), (28, 24, 16, 12, 0), (56, 14, 18, 12, 0), (84, 22, 17, 12, 0), (101, 40, 10, 11, 0)], MID_LEAF)]
    hang = f.blank()
    for x, y, n in ((6, 50, 22), (102, 50, 24), (92, 36, 14)):
        f.vine(hang, x, y, n, MID_LEAF, x == 102)
    layers.append(f.layer(hang))
    return f.done(layers)


def lookout(night: bool) -> np.ndarray:
    """The highest porch in town, with a spyglass for birds."""
    f = Hut(7, 8, night, 83)
    layers = [f.crown([(24, 34, 20, 14, 1), (92, 30, 18, 14, 1), (60, 16, 30, 14, 1), (12, 56, 11, 12, 1)], DEEP_LEAF),
              f.trunk([(22, 126), (18, 100), (22, 66), (38, 36)], [23, 16, 12, 8], roots=[([(18, 92), (6, 66)], [7, 4]), ([(24, 60), (66, 36)], [8, 5])]),
              f.drum(68, 78, 126, 30, 6, REED_GREY), f.shut(70, 125, "blue", 12, 23), f.eye(52, 103, 5, "red", "orchid"), f.eye(88, 104, 4, "red"),
              f.post(97.5, 80, 122, 5, 0, 1), f.roof(68, 42, 78, 39, 8, GOLD_ROOF, 5, 11, 16), f.knot(68, 38, FRESH_LEAF, "coral_gold"),
              f.crown([(13, 42, 12, 11, 0), (30, 24, 17, 12, 0), (56, 13, 17, 12, 0), (84, 19, 17, 12, 0), (101, 38, 10, 11, 0)], MID_LEAF)]
    hang = f.blank()
    for x, y, n in ((6, 52, 20), (15, 50, 10), (105, 48, 22)):
        f.vine(hang, x, y, n, MID_LEAF, x == 6)
    layers.append(f.layer(hang))
    return f.done(layers)


TREE_HOUSES = {"low_branch": low_branch, "west_house": west_house, "lookout": lookout}


def great_trunk() -> np.ndarray:
    """The foot of a great tree, seen below a deck, with the roots it stands on."""
    f = Garden(5, 3, seed=5)
    layers = [f.trunk([(40, 44), (40, 24), (40, -4)], [26, 25, 26],
                      roots=[([(30, 30), (18, 42), (6, 46)], [13, 8, 4]), ([(50, 30), (62, 42), (74, 46)], [13, 8, 4]), ([(36, 36), (30, 47)], [11, 5]), ([(46, 36), (52, 47)], [10, 5])])]
    knot = f.blank()
    pixel.paint(knot, pixel.disc(f.w, f.h, 36, 17, 4), BARK[1])
    pixel.paint(knot, pixel.disc(f.w, f.h, 36.5, 17.5, 2.6), JUNGLE[0])
    layers.append(f.layer(knot))
    layers += [f.grid(".33..\n3442.\n.221.", palette.keys(**{"01234": "mossy"}), 45, 31), f.grid(".oo.\noOOo\n.cc.\n.cd.", {"o": HEARTH[2], "O": HEARTH[3], "c": RAMP["cream"][2], "d": RAMP["cream"][1]}, 14, 36)]
    top = f.blank()
    pixel.rect(top, 0, 0, f.w, 3, SHADE[0])
    out = f.done(layers, (43, 45.5, 34, 3))
    low = out[..., 3] > 0
    pixel.paint(out, low & (f.yy < 3), BARK[0])
    pixel.paint(out, low & (f.yy >= 3) & (f.yy < 6) & ((f.xx + f.yy) % 2 == 0), BARK[1])
    return out


def under_deck(look: int) -> np.ndarray:
    """What is below a walk: posts, braces and deep shade with ferns at the foot. Four tiles wide, two high."""
    f = Garden(4, 2, seed=15 + look)
    img = f.blank()
    pixel.rect(img, 0, 0, f.w, 26, SHADE[0])
    for x in range(f.w):
        pixel.rect(img, x, 26, 1, (0, 1, 2, 2, 1, 0, 1, 3)[x % 8], SHADE[0])
    for x, y in ((9, 7), (22, 12), (37, 5), (50, 14), (58, 8), (30, 18), (14, 20)):
        pixel.rect(img, x, y, 3, 1, SHADE[1])
        pixel.rect(img, x + 1, y + 1, 1, 1, SHADE[2])
    layers = [img, f.limb([(6, 8), (22, 0)] if look else [(58, 8), (42, 0)], [2.6, 2.6], "jungle_bark"), f.limb([(26, 0), (38, 10)] if look else [(10, 10), (24, 0)], [2.6, 2.6], "jungle_bark")]
    for x in ((4, 40) if look else (8, 58)):
        layers.append(f.trunk([(x, 29), (x, -3)], [5, 5]))
    low = f.blank()
    for k, x in enumerate((6, 19, 33, 47, 59)):
        for angle, long_ in ((-150, 9), (-30, 9), (-120, 11), (-62, 10), (-92, 11)):
            f.leaf(low, x + look * 3 - 2, 31, angle, long_ - (k % 2) * 2, 4, MID_LEAF if (k + look) % 2 else DEEP_LEAF, 2 if angle > -90 else -2)
    layers.append(f.layer(low))
    return f.done(layers)


def rope_bridge() -> np.ndarray:
    """A bridge of planks on ropes, from left to right, four tiles long. Pieces join. It lies over `pier`."""
    f = Garden(4, 2)
    img = f.blank()
    pixel.rect(img, 0, 0, f.w, f.h, SHADE[0])
    for i in range(16):
        x = i * 4
        y = (0, 1, 1, 0)[i % 4]
        tone = (i * 5) % 7
        pixel.rect(img, x, 4 + y, 3, 23, BOARD[2] if tone < 4 else BOARD[3] if tone < 6 else BOARD[1])
        pixel.rect(img, x, 4 + y, 1, 23, BOARD[4])
        pixel.rect(img, x + 2, 4 + y, 1, 23, BOARD[1])
        pixel.rect(img, x, 27 + y, 3, 2, BARK[1])
        pixel.rect(img, x + 1, 9 + (i * 7) % 13, 1, 3, BOARD[1])
    for y in (6, 24):
        for x in range(f.w):
            pixel.put(img, x, y, WOVEN[4] if x % 3 else WOVEN[1])
            pixel.put(img, x, y + 1, WOVEN[1])
    return img


def rope_rail(columns: int) -> np.ndarray:
    """A railing of two ropes between short posts. It stands on the lower edge of a walk."""
    f = Garden(columns, 1)
    img = f.blank()
    for x0 in range(0, f.w, 32):
        for x in range(32):
            sag = (0, 1, 2, 3, 3, 4, 4, 4, 4, 4, 3, 3, 2, 1, 0, 0)[min(x // 2, 15)]
            for y in (1, 7):
                pixel.put(img, x0 + x, y + sag // (1 if y == 1 else 2), WOVEN[4] if x % 3 else WOVEN[2])
                pixel.put(img, x0 + x, y + 1 + sag // (1 if y == 1 else 2), BARK[1])
    layers = [f.layer(img)]
    for x in range(1, f.w, 32):
        layers.append(f.limb([(x + 1, 14), (x + 1, 1)], [3, 3], "jungle_bark"))
    layers.append(f.limb([(f.w - 2, 14), (f.w - 2, 1)], [3, 3], "jungle_bark"))
    return f.done(layers)


def broken_bridge() -> np.ndarray:
    """What is left of a bridge: a rope and three planks. Tessa has crossed on less."""
    f = Garden(3, 2)
    img = f.blank()
    for x, y0 in ((7, 0), (40, 0)):
        for y in range(f.h):
            pixel.put(img, x + (0, 0, 1, 1, 1, 0)[y // 3 % 6], y, WOVEN[4] if y % 3 else WOVEN[1])
            pixel.put(img, x + 1 + (0, 0, 1, 1, 1, 0)[y // 3 % 6], y, BARK[0])
    layers = [f.layer(img)]
    for x0, y0, x1, y1 in ((8, 3, 41, 3), (8, 27, 40, 30), (8, 12, 22, 17)):
        layers.append(f.limb([(x0, y0), (x1, y1)], [4, 4], "woven"))
    return f.done(layers)


def great_tree() -> np.ndarray:
    """One of the old ones: seven tiles wide and nine high."""
    f = Garden(7, 9, seed=97)
    layers = [f.trunk([(56, 136), (55, 118), (57, 92), (54, 60)], [24, 20, 17, 13], roots=[([(46, 122), (32, 136), (20, 141)], [12, 7, 4]), ([(64, 122), (78, 136), (92, 141)], [12, 7, 4]), ([(56, 128), (50, 142)], [10, 5])]),
              f.trunk([(58, 92), (82, 66)], [9, 6], moss=False), f.trunk([(54, 96), (28, 70)], [9, 6], moss=False),
              f.crown([(24, 74, 20, 13, 1), (88, 72, 20, 13, 1), (56, 78, 24, 12, 1), (16, 54, 15, 14, 0), (97, 52, 14, 14, 1), (40, 58, 22, 15, 0), (76, 56, 21, 15, 0),
                       (26, 34, 20, 15, 0), (88, 34, 19, 15, 0), (57, 36, 22, 16, 0), (42, 16, 20, 13, 0), (74, 17, 19, 13, 0)], MID_LEAF)]
    hang = f.blank()
    for x, y, n in ((12, 68, 26), (22, 84, 14), (98, 66, 30), (84, 82, 18), (66, 88, 8)):
        f.vine(hang, x, y, n, MID_LEAF, x in (12, 98))
    layers.append(f.layer(hang))
    return f.done(layers, (60, 140, 34, 4.5))


def swing() -> np.ndarray:
    """Two ropes and a board, worn smooth."""
    f = Garden(2, 4)
    img = f.blank()
    for x in (9, 23):
        for y in range(0, 54):
            pixel.put(img, x, y, WOVEN[4] if y % 3 else WOVEN[1])
    pixel.rect(img, 6, 53, 21, 1, WOVEN[4])
    pixel.rect(img, 6, 54, 21, 2, HEARTH[1])
    pixel.rect(img, 6, 56, 21, 1, HEARTH[0])
    out = f.done([f.layer(img)])
    return f.grounded(out, 17, 62.5, 10, 1.8)


def kite() -> np.ndarray:
    """A kite with a face, which has lived in this tree since the spring."""
    f = Garden(2, 3)
    red, gold = RAMP["red"], RAMP["coral_gold"]
    img = f.blank()
    body = pixel.poly(f.w, f.h, [(17, 1), (28, 12), (15, 27), (4, 11)])
    pixel.paint(img, body, red[2])
    pixel.paint(img, body & (f.xx + 0.5 > 17 - (f.yy - 1) * 0.08) & (f.yy < 12), gold[2])
    pixel.paint(img, body & (f.xx + 0.5 < 17 - (f.yy - 1) * 0.08) & (f.yy >= 12), gold[2])
    pixel.paint(img, body & ~pixel.shift(body, 1, 1), red[3])
    pixel.paint(img, _sticks(f, body), red[0])
    for x, y in ((12, 9), (19, 9)):
        pixel.rect(img, x, y, 2, 3, red[0])
        pixel.put(img, x, y, RAMP["cream"][3])
    pixel.grid(img, 12, 15, "k.....k\n.kkkkk.", {"k": red[0]})
    layers = [f.layer(img)]
    tail = f.blank()
    points = [(15, 27), (12, 31), (15, 35), (12, 39), (16, 44)]
    for a, b in zip(points, points[1:]):
        pixel.paint(tail, f.stroke(a, b), WOVEN[3])
    layers.append(f.layer(tail))
    for (x, y), ramp in zip(points[1:], ("teal", "coral_gold", "ribbon_pink", "teal")):
        layers.append(f.grid("a.a\naba\na.a", {"a": RAMP[ramp][2], "b": RAMP[ramp][3]}, x - 1, y - 1))
    return f.done(layers)


def kite_tree() -> np.ndarray:
    """An ordinary tree, and the kite in it."""
    img = tree(2)
    pixel.over(img, kite(), 8, 18)
    return img


def _sticks(f: Garden, body: np.ndarray) -> np.ndarray:
    """The two sticks of the kite."""
    return body & (f.stroke((17, 1), (15, 27)) | f.stroke((4, 11), (28, 12)))
