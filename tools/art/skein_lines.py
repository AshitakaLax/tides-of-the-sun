"""The lines of Skein: posts with pulleys, the mats one lands on, railings, and the two strings of lanterns.

The game draws the rope of a zip-line itself. It leaves a post 38 pixels above its foot, at the wheel, and arrives 22 pixels
above the foot of the other one, at the catch. So every post has both, and a line can run either way.
"""

from __future__ import annotations

import numpy as np

import pixel
import steady
from skein_kit import GOLD, IRON, PEARL, PINK, PLANK, POLE, RED, TAR, YELLOW, Rigging, curve, mix

# Where the arrow plank points, in degrees: 0 is right, 90 is down.
WAYS = {"w": 180, "sw": 145, "s": 90, "se": 35, "e": 0, "ne": -35, "n": -90, "nw": -145}
WHEEL, CATCH, MIDDLE = 10, 26, 24


def _plank(f: Rigging, way: str, lit: bool = False) -> np.ndarray:
    """A board cut to a point, with an arrow painted on it. In the light of its lamp the paint is gold: nothing in the
    Shoals shines red."""
    red, wood = ([GOLD[0], GOLD[0], GOLD[1], GOLD[2]], [PLANK[0], GOLD[1], GOLD[2], GOLD[3], GOLD[4]]) if lit else (RED, PLANK)
    a = np.pi * WAYS[way] / 180
    c, s = float(steady.cos(a)), float(steady.sin(a))
    cx, cy = MIDDLE + 0.5, 19.5
    along = (f.xx + 0.5 - cx) * c + (f.yy + 0.5 - cy) * s
    side = (f.yy + 0.5 - cy) * c - (f.xx + 0.5 - cx) * s
    body = (along > -11) & (along <= 6) & (np.abs(side) < 4.6)
    tip = (along > 6) & (along + np.abs(side) * 1.05 < 14)
    img = f.blank()
    whole = body | tip
    top, low = whole & ~pixel.shift(whole, 0, 1), whole & ~pixel.shift(whole, 0, -1)
    for part, r, base in ((body, wood, 3), (tip, red, 2)):
        pixel.paint(img, part, r[base])
        pixel.paint(img, part & top, r[base + 1])
        pixel.paint(img, part & low, r[1])
    shaft = (along > -9) & (along < 3) & (np.abs(side) < 1.1)
    head = (along >= 0) & (along <= 5) & (np.abs(side) < 5.4 - along) & (np.abs(side) > 2.4 - along)
    pixel.paint(img, (shaft | head) & body, red[1])
    return f.layer(img)


def _lamp(f: Rigging, lit: bool) -> np.ndarray:
    return f.paper(32, 6, "gold", lit)


def line_post(way: str) -> np.ndarray:
    """One end of a line. Where people set off there are a plank and a lamp, and where they arrive only the catch."""
    f = Rigging(3, 3, seed=3)
    layers = [f.pole(22, 3, 5, 42), f.wrap(21, 37, 7, 6), f.wrap(21, 29, 7, 3)]
    if way != "end":
        arm = f.rope([(26, 5), (35, 5)], thick=3, line=True)
        layers += [arm, _lamp(f, False)]
    layers.append(f.pulley(MIDDLE + 0.5, WHEEL, 5.4))
    if way == "end":
        layers.append(f.grid("ii...\niIi..\n.iIi.\n..iIi\n...iI\n.iIi.\n.ii..", {"i": IRON[2], "I": IRON[4]}, 21, CATCH - 5))
        layers.append(f.tag(28, 20, PINK))
    else:
        layers += [f.grid("iI.\n.iI\niI.", {"i": IRON[2], "I": IRON[4]}, 23, CATCH - 1), _plank(f, way)]
    pearl = f.pearl(23, 1)
    layers.append(pearl)
    out = f.done(layers)
    return f_ground(f, out, 26, 45.5, 9, 2.2)


def f_ground(f: Rigging, img: np.ndarray, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    """A shadow on planks, in every other pixel."""
    m = ((f.xx + 0.5 - cx) / rx) ** 2 + ((f.yy + 0.5 - cy) / ry) ** 2 <= 1
    pixel.paint(img, m & (img[..., 3] == 0) & ((f.xx + f.yy) % 2 == 0), PLANK[0])
    return img


def line_light(way: str) -> np.ndarray:
    """What the lamp of a post lights up at night: the paper, and the plank below it."""
    f = Rigging(3, 3, seed=3)
    lit = f.done([_lamp(f, True), _plank(f, way, True)])
    halo = f.blank()
    d = (f.xx + 0.5 - 35.5) ** 2 + (f.yy + 0.5 - 11) ** 2
    pixel.paint(halo, (d < 92) & (d > 34) & ((f.xx * 2 + f.yy * 3) % 7 == 0), GOLD[1])
    pixel.over(halo, lit)
    return halo


def mat() -> np.ndarray:
    """A round mat of coiled rope with a red ring, which says: here."""
    f = Rigging(3, 1)
    d = ((f.xx + 0.5 - 24) / 17.5) ** 2 + ((f.yy + 0.5 - 8.5) / 6.6) ** 2
    ring = np.floor(steady.hypot((f.xx + 0.5 - 24) / 17.5, (f.yy + 0.5 - 8.5) / 6.6) * 6).astype(int)
    img = f.blank()
    body = d < 1
    for k, shade in enumerate((PEARL[2], TAR[3], TAR[4], TAR[3], RED[2], TAR[3])):
        pixel.paint(img, body & (ring == k), shade)
    pixel.paint(img, body & ((f.xx * 2 + f.yy * 5) % 9 == 0), TAR[2])
    pixel.paint(img, body & (ring == 4) & (f.yy < 8), RED[3])
    pixel.paint(img, body & (ring == 4) & (f.yy > 11), RED[1])
    img = f.done([f.layer(img)])
    return f_ground(f, img, 25.5, 9.5, 18.5, 6.4)


# Railings ------------------------------------------------------------------------------------------

def rope_rail(columns: int) -> np.ndarray:
    """Two ropes between short posts, with a disc of pearl on every post."""
    f = Rigging(columns, 1)
    posts = [*range(0, f.w, 32), f.w - 3] if f.w >= 32 else [0, f.w - 3]
    layers = []
    for x in posts:
        layers.append(f.pole(x, 2, 3, 12))
        layers.append(f.grid("343\n432\n321", {"1": PEARL[0], "2": PEARL[1], "3": PEARL[2], "4": PEARL[4]}, x, 0))
    front = f.done(layers)
    out = f.blank()
    for a, b in zip(posts, posts[1:]):
        for y, sag in ((4, 2.4), (9, 1.6)):
            pixel.over(out, f.sagging((a + 1, y), (b + 1, y), sag))
    pixel.over(out, front)
    return out


# The two strings of lanterns -----------------------------------------------------------------------

STRING = [("gold", 15), ("pink", 32), ("mint", 48), ("violet", 64), ("gold", 80), ("blue", 96), ("pink", 112)]


def _garland(lit: bool) -> tuple[Rigging, list[np.ndarray]]:
    f = Rigging(8, 3)
    a, b = (0, 4), (127, 4)
    layers = [f.rope(curve(a, b, 19, 32))]
    for color, x in STRING:
        t = x / 127
        y = 4 + 19 * 4 * t * (1 - t)
        layers.append(f.paper(x - 3, round(y) + 1, color, lit, tall=x % 5 == 0))
    return f, layers


def lines_up() -> np.ndarray:
    f, layers = _garland(True)
    return f.done(layers)


def lines_light() -> np.ndarray:
    """Only the paper, and a little of the air around it."""
    f, layers = _garland(True)
    lit = f.done(layers[1:])
    halo = f.blank()
    for color, x in STRING:
        t = x / 127
        y = 4 + 19 * 4 * t * (1 - t) + 6
        d = (f.xx + 0.5 - x) ** 2 + (f.yy + 0.5 - y) ** 2
        pixel.paint(halo, (d < 88) & (d > 36) & ((f.xx * 2 + f.yy * 3) % 7 == 0), GOLD[1] if color == "gold" else mix(GOLD[1], "#a9a2f0", 0.5))
    pixel.over(halo, lit)
    return halo


def lines_down() -> np.ndarray:
    """The same string after the relay stopped: one end has come off, and all of it hangs from the other."""
    f = Rigging(8, 6)
    pts = [(0, 4), (5, 14), (9, 26), (11, 40), (12, 54), (13, 66), (18, 76), (26, 80), (34, 77), (38, 70)]
    layers = [f.rope(pts)]
    spots = [("gold", 3, 14), ("pink", 7, 27), ("mint", 3, 38), ("violet", 11, 47), ("gold", 5, 58), ("blue", 13, 68), ("pink", 24, 80)]
    for color, x, y in spots:
        layers.append(f.paper(x, y, color, False, tall=y % 2 == 0))
    layers.append(f.rope([(127, 4), (122, 10), (120, 20), (121, 27), (119, 34)]))
    layers.append(f.grid("t.t\n.t.\nt.t", {"t": TAR[4]}, 118, 34))
    return f.done(layers)


def string_pole() -> np.ndarray:
    """A tall pole for one end of the lanterns, with a small wheel to hoist them."""
    f = Rigging(1, 4)
    layers = [f.pole(6, 3, 4, 58), f.wrap(5, 52, 6, 6), f.wrap(5, 20, 6, 3), f.pulley(8, 6, 3.6), f.tag(9, 26, YELLOW)]
    return f_ground(f, f.done(layers), 9, 61.5, 6, 1.8)


def cleat() -> np.ndarray:
    """A coil and a cleat, for the end of any rope."""
    f = Rigging(1, 1)
    layers = [f.board(4, 9, 9, 4), f.grid("tTtTt\nT...T\nt.T.t\nT...T\ntTtTt", {"t": TAR[3], "T": TAR[4]}, 5, 5)]
    return f.done(layers)


def cradle_rope() -> np.ndarray:
    """One of the long ropes that the Cradle hangs on. It comes from above the picture, and somebody has tied the wash of
    three summers to it: small flags, so that nobody flies into it."""
    f = Rigging(2, 6)
    layers = [f.rope([(16, 0), (16, 95)], thick=3, line=True), f.wrap(14, 80, 6, 13)]
    for k, (y, r) in enumerate(((16, YELLOW), (44, PINK), (68, PEARL))):
        x = 19 if k % 2 == 0 else 8
        layers.append(f.sail([(x, y), (x + 6, y + 1), (x + (5 if k % 2 == 0 else 1), y + 8)], r, 9))
    return f.done(layers)
