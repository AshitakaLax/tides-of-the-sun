"""Doors, terminals, lamps, signs and lines of the Causeway Vault. `vault_glass.py` has the windows and what lives
behind them, `vault_locks.py` the lift and its locks, `vault_rooms.py` the archive and what its keepers left,
`vault_well.py` the Tide-Well. `make_tiles_vault.py` puts all of it on the sheet."""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from rig import Rig
from tiles import T, facing
from undertow_things import block, disc, ellipse, shaded, tiles

RAMP, LINE, mix = palette.RAMPS, palette.LINE_OF, palette.mix
IRON, BRASS, PLATE, TOP, SHAFT, SEA, WELL, WOOD, RUG = (RAMP[n] for n in (
    "vault_iron", "crown_brass", "vault_plate", "vault_top", "vault_shaft", "vault_sea", "well_cyan", "archive_wood", "archive_rug"))
RED, CREAM = RAMP["beacon_red"], RAMP["cream"]
WAYS = ("sun", "fish", "star", "moon")
GLASS = {way: RAMP["sign_" + way] for way in WAYS}

SIGN = {
    "sun": """
....k....
.k.....k.
...kkk...
..kkkkk..
k.kkkkk.k
..kkkkk..
...kkk...
.k.....k.
....k....
""",
    "fish": """
.........
k...kkk..
kk.kkkkk.
kkkkkkokk
kk.kkkkk.
k...kkk..
.........
""",
    "star": """
....k....
....k....
...kkk...
kkkkkkkkk
.kkkkkkk.
..kkkkk..
..kkkkk..
.kkk.kkk.
.k.....k.
""",
    "moon": """
...kkk...
..kkk....
.kkk...k.
.kkk.....
.kkk.....
.kkkk...k
..kkkkkk.
...kkkk..
.........
""",
}


# Helpers -------------------------------------------------------------------------------------------

def done(img: np.ndarray) -> np.ndarray:
    return pixel.outline(img, LINE, IRON[0])


def shadow(img: np.ndarray, cx: float, cy: float, rx: float, ry: float, color: str = PLATE[0]) -> np.ndarray:
    """A shadow on the floor, in every other pixel."""
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    pixel.paint(img, ellipse(img, cx, cy, rx, ry) & (img[..., 3] == 0) & ((xx + yy) % 2 == 0), color)
    return img


def halo(img: np.ndarray, cx: float, cy: float, near: float, far: float, frame: int, color: str) -> None:
    """The air around a lamp: a ring of loose pixels that breathes."""
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    d = steady.hypot(xx + 0.5 - cx, yy + 0.5 - cy)
    reach = far + (0, 1, 1, 0)[frame % 4]
    ring = (d >= near) & (d < reach) & (img[..., 3] == 0)
    pixel.paint(img, ring & (d < (near + far) / 2) & ((xx + yy) % 2 == 0), color)
    pixel.paint(img, ring & (d >= (near + far) / 2) & (xx % 2 == 0) & (yy % 2 == 0), color)


def bolts(img: np.ndarray, spots: list[tuple[int, int]], ramp: list[str] = BRASS) -> None:
    for x, y in spots:
        pixel.rect(img, x, y, 2, 2, ramp[1])
        pixel.put(img, x, y, ramp[3])


def sign(img: np.ndarray, way: str, cx: int, cy: int, color: str, eye: str) -> None:
    rows = SIGN[way].strip("\n").split("\n")
    pixel.grid(img, cx - 4, cy - len(rows) // 2, SIGN[way], {"k": color, "o": eye})


def big_sign(way: str, w: int, h: int, cx: float, cy: float) -> np.ndarray:
    """The same signs as large inlays, as a mask."""
    yy, xx = np.mgrid[0:h, 0:w]
    dx, dy = xx + 0.5 - cx, yy + 0.5 - cy
    if way == "sun":
        d, a = steady.hypot(dx, dy), np.degrees(steady.arctan2(dy, dx))
        ray = np.abs((a / 45.0) % 1 - 0.5) > 0.5 - 0.17
        return (d < 5.6) | (d > 7.4) & (d < 12.4) & ray & (np.abs((a / 45.0 + 0.5) % 1 - 0.5) * d < 1.9)
    if way == "fish":
        body = (dx / 10.0) ** 2 + (dy / 6.2) ** 2 <= 1
        tail = pixel.poly(w, h, [(cx - 7, cy), (cx - 13, cy - 6.5), (cx - 13, cy + 6.5)])
        eye = steady.hypot(dx - 5, dy + 1.6) < 1.5
        gill = (np.abs(steady.hypot(dx + 2, dy) - 4.4) < 0.7) & (dx > 0) & (np.abs(dy) < 4)
        return (body | tail) & ~eye & ~gill
    if way == "star":
        points = []
        for i in range(10):
            r, a = (12.4 if i % 2 == 0 else 5.2), math.radians(i * 36 - 90)
            points.append((cx + r * steady.cos(a), cy + 1 + r * steady.sin(a)))
        return pixel.poly(w, h, points)
    crescent = (steady.hypot(dx, dy) < 11) & ~(steady.hypot(dx - 5, dy + 2.4) < 8.6)
    spark = (np.abs(dx - 6) + np.abs(dy + 3)) < 2.6
    return crescent | spark


# Doors ---------------------------------------------------------------------------------------------

DOOR = (5, 4)  # tiles; the way through is three tiles wide
LAMP = (40.0, 14.0)


def door(way: str, pips: int, state: str) -> np.ndarray:
    """A door with two leaves in a frame of iron and brass. Its lamp has the sign and the color of its terminal.
    One pip: it opens when the terminal is set. Two pips: it is open until then."""
    img = tiles(*DOOR)
    glass = GLASS[way]
    open_ = state == "open"
    # The leaves. Open, only their edges look out of the walls.
    for side in (-1, 1):
        if open_:
            x = 15 if side < 0 else 61
            pixel.rect(img, x, 24, 4, 40, IRON[2])
            pixel.rect(img, x if side > 0 else x + 3, 24, 1, 40, BRASS[2])
            pixel.rect(img, x, 24, 4, 3, IRON[0])
            continue
        x = 16 if side < 0 else 40
        block(img, x, 24, 24, 40, IRON)
        pixel.rect(img, x + 2, 27, 20, 34, IRON[1])
        pixel.rect(img, x + 3, 28, 19, 33, IRON[2])
        pixel.rect(img, x, 57, 24, 7, IRON[1])
        pixel.rect(img, x, 57, 24, 1, BRASS[2])
        pixel.rect(img, x, 58, 24, 1, BRASS[1])
        for k in range(5):  # warning bars that the years have made friendly
            pixel.rect(img, x + 2 + k * 5, 60, 3, 2, IRON[3])
        bolts(img, [(x + 4, 29), (x + 18, 29), (x + 4, 53), (x + 18, 53)])
    if not open_:
        pixel.rect(img, 39, 24, 1, 40, IRON[0])
        pixel.rect(img, 40, 24, 1, 40, IRON[3])
        mark = big_sign(way, 80, 64, 40, 42)
        seat = pixel.grow(mark, True)
        pixel.paint(img, seat, IRON[0])
        pixel.paint(img, mark, glass[1])
        pixel.paint(img, mark & (facing(mark, -1, 0) | facing(mark, 0, -1)), glass[2])
        pixel.rect(img, 39, 28, 1, 28, IRON[0])
        pixel.rect(img, 16, 24, 48, 3, IRON[0])
    # The frame: two posts and a lintel with a round lamp.
    for x in (8, 64):
        block(img, x, 20, 8, 44, IRON)
        pixel.rect(img, x + 3, 22, 2, 40, BRASS[1])
        pixel.rect(img, x + 3, 22, 1, 40, BRASS[2])
        block(img, x - 1, 58, 10, 6, BRASS)
        block(img, x - 1, 30, 10, 3, BRASS)
    lintel = pixel.poly(80, 64, [(5, 24), (5, 17), (10, 12), (28, 9), (52, 9), (70, 12), (75, 17), (75, 24)])
    pixel.paint(img, lintel, IRON[2])
    pixel.paint(img, lintel & ~pixel.shift(lintel, 0, 1), IRON[4])
    pixel.paint(img, lintel & pixel.shift(lintel, 0, 1) & ~pixel.shift(lintel, 0, 2), IRON[3])
    pixel.rect(img, 5, 21, 70, 1, BRASS[2])
    pixel.rect(img, 5, 22, 70, 1, BRASS[1])
    pixel.rect(img, 5, 23, 70, 1, IRON[1])
    for x in (20, 57) if pips == 1 else (17, 22, 55, 60):
        pixel.rect(img, x, 15, 3, 3, glass[1])
        pixel.put(img, x, 15, glass[3])
        pixel.put(img, x + 2, 17, glass[0])
    pixel.paint(img, disc(img, *LAMP, 10.6), IRON[0])
    pixel.paint(img, disc(img, *LAMP, 10), BRASS[1])
    pixel.paint(img, disc(img, LAMP[0] - 0.5, LAMP[1] - 0.6, 9.4), BRASS[2])
    pixel.paint(img, disc(img, LAMP[0] - 1, LAMP[1] - 1, 8.8) & ~disc(img, LAMP[0], LAMP[1], 8.6), BRASS[3])
    pixel.paint(img, disc(img, *LAMP, 8), IRON[0])
    pixel.paint(img, disc(img, *LAMP, 7.2), glass[0])
    sign(img, way, 39, 13, glass[1], glass[0])
    return done(img)


def door_light(way: str, state: str, frame: int) -> np.ndarray:
    """The lamp over a door: a quiet sign while it is shut, a bright one with a halo when it is open."""
    img = tiles(*DOOR)
    glass = GLASS[way]
    if state == "open":
        pixel.paint(img, disc(img, *LAMP, 7.2), glass[2])
        pixel.paint(img, disc(img, LAMP[0] - 1, LAMP[1] - 1, 5.4), glass[3] if frame in (1, 2) else mix(glass[2], glass[3], 0.5))
        sign(img, way, 39, 13, glass[4], glass[1])
        halo(img, *LAMP, 11, 17, frame, glass[2])
        for side in (15, 64):
            pixel.rect(img, side, 27, 1, 30, glass[2])
    else:
        sign(img, way, 39, 13, glass[2], glass[0])
    return img


def sill(wide_: int) -> np.ndarray:
    """The iron rails in the floor on which the leaves slide, three tiles deep."""
    img = tiles(wide_, 3)
    w = wide_ * T
    pixel.rect(img, 0, 0, w, 48, IRON[2])
    for y in range(0, 48, 4):
        pixel.rect(img, 0, y, w, 1, IRON[3])
        pixel.rect(img, 0, y + 2, w, 1, IRON[1])
    pixel.rect(img, 0, 39, w, 3, IRON[0])
    pixel.rect(img, 0, 39, w, 1, BRASS[1])
    pixel.rect(img, 0, 42, w, 1, BRASS[2])
    pixel.rect(img, 0, 0, w, 1, IRON[0])
    pixel.rect(img, 0, 47, w, 1, IRON[0])
    return img


# Terminals -----------------------------------------------------------------------------------------

LEAF_SHUT = """
kkkkkkk
kbbkbbk
kbbkbbk
kbbkbbk
kbbkbbk
kbbkbbk
kkkkkkk
"""
LEAF_OPEN = """
kkkkkkk
kb...bk
kb...bk
kb...bk
kb...bk
kb...bk
kk...kk
"""


def terminal(way: str, state: str) -> np.ndarray:
    """A desk of iron with a sloped screen, a brass hand rest, and its sign on a mast."""
    img = tiles(2, 3)
    glass = GLASS[way]
    # The mast with the sign.
    pixel.rect(img, 14, 12, 4, 8, IRON[2])
    pixel.rect(img, 14, 12, 1, 8, IRON[4])
    pixel.paint(img, disc(img, 16, 8, 7.4), BRASS[1])
    pixel.paint(img, disc(img, 15.5, 7.5, 6.8), BRASS[2])
    pixel.paint(img, disc(img, 15.4, 7.4, 6.6) & ~disc(img, 16.2, 8.2, 6.4), BRASS[3])
    pixel.paint(img, disc(img, 16, 8, 5.6), glass[0])
    sign(img, way, 15, 8, glass[2], glass[0])
    # The foot and the body.
    body = pixel.poly(32, 48, [(8, 32), (24, 32), (26, 45), (6, 45)])
    pixel.paint(img, body, IRON[2])
    pixel.paint(img, body & (np.mgrid[0:48, 0:32][1] > 19), IRON[1])
    pixel.rect(img, 15, 34, 2, 11, BRASS[1])
    pixel.rect(img, 15, 34, 1, 11, BRASS[2])
    block(img, 4, 43, 24, 4, BRASS)
    # The desk: a frame around the screen, and below it the rest for a hand.
    desk = pixel.poly(32, 48, [(4, 17), (28, 17), (31, 33), (1, 33)])
    pixel.paint(img, desk, IRON[3])
    pixel.paint(img, facing(desk, 0, -1) | facing(desk, -1, 0), IRON[4])
    pixel.paint(img, facing(desk, 1, 0), IRON[1])
    pixel.rect(img, 5, 19, 22, 10, IRON[0])
    pixel.rect(img, 5, 28, 22, 1, IRON[2])
    pixel.rect(img, 1, 30, 30, 4, BRASS[2])
    pixel.rect(img, 1, 30, 30, 1, BRASS[3])
    pixel.rect(img, 1, 33, 30, 1, BRASS[1])
    at = 7 if state == "1" else 20
    pixel.rect(img, at, 29, 5, 4, glass[2])
    pixel.rect(img, at, 29, 5, 1, glass[3])
    pixel.rect(img, at, 32, 5, 1, glass[1])
    out = done(img)
    pixel.over(out, terminal_light(way, state, 0))
    return shadow(out, 17, 46, 15, 2.2)


def terminal_light(way: str, state: str, frame: int) -> np.ndarray:
    """What the screen shows: the door with one pip and the door with two, and which of them is open."""
    img = tiles(2, 3)
    glass = GLASS[way]
    pixel.rect(img, 6, 20, 20, 8, SHAFT[1])
    for k, x in enumerate((7, 18)):
        open_ = (state == "1") == (k == 0)
        lit = glass[3] if open_ else glass[1]
        pixel.grid(img, x, 20, LEAF_OPEN if open_ else LEAF_SHUT, {"k": lit, "b": glass[1] if open_ else glass[0]})
        for p in range(k + 1):
            pixel.put(img, x + 3 + (p * 2 - k), 27, glass[4] if open_ else glass[2])
    if frame % 4 < 2:
        pixel.rect(img, 15, 23, 2, 1, glass[3])
        pixel.put(img, 14 if state == "1" else 17, 23, glass[4])
    pixel.paint(img, disc(img, 16, 8, 5.6), glass[1])
    pixel.paint(img, disc(img, 15.4, 7.4, 4.2), mix(glass[1], glass[2], 0.4 if frame in (1, 2) else 0.2))
    sign(img, way, 15, 8, glass[4], glass[1])
    return img


# Lines in the floor --------------------------------------------------------------------------------

def wire(shape: str, ramp: list[str], long: int = 1) -> np.ndarray:
    """A groove in the floor with a strip of colored glass. `h` and `v` run across and down, `ne` and its like are
    bends that open to these two sides, `end` is a round eye where a line stops."""
    down = shape == "v"
    img = tiles(1, long) if down else tiles(long, 1)
    h, w = img.shape[:2]

    def strip(x: int, y: int, sw: int, sh: int) -> None:
        if sw > sh:
            for dy, color in enumerate((PLATE[0], ramp[1], ramp[2], ramp[1], PLATE[3])):
                pixel.rect(img, x, y + dy, sw, 1, color)
        else:
            for dx, color in enumerate((PLATE[0], ramp[1], ramp[2], ramp[1], PLATE[3])):
                pixel.rect(img, x + dx, y, 1, sh, color)

    if shape == "h":
        strip(0, 6, w, 5)
        for x in range(3, w, 8):
            pixel.rect(img, x, 8, 3, 1, ramp[3])
    elif shape == "v":
        strip(6, 0, 5, h)
        for y in range(3, h, 8):
            pixel.rect(img, 8, y, 1, 3, ramp[3])
    elif shape == "end":
        pixel.paint(img, disc(img, 8.5, 8.5, 5.6), PLATE[0])
        pixel.paint(img, disc(img, 8.5, 8.5, 4.8), BRASS[2])
        pixel.paint(img, disc(img, 8.5, 8.5, 3.4), ramp[1])
        pixel.paint(img, disc(img, 8, 8, 2.2), ramp[2])
        pixel.put(img, 7, 7, ramp[4])
    else:
        if "n" in shape:
            strip(6, 0, 5, 8)
        if "s" in shape:
            strip(6, 8, 5, 8)
        if "w" in shape:
            strip(0, 6, 8, 5)
        if "e" in shape:
            strip(8, 6, 8, 5)
        pixel.rect(img, 5, 5, 7, 7, PLATE[0])
        pixel.rect(img, 6, 6, 5, 5, BRASS[2])
        pixel.rect(img, 6, 10, 5, 1, BRASS[1])
        pixel.rect(img, 7, 7, 3, 3, ramp[2])
        pixel.put(img, 7, 7, ramp[3])
    return img


DARK_WIRE = [IRON[0], IRON[1], IRON[2], IRON[3], IRON[4]]


# Lamps ---------------------------------------------------------------------------------------------

def shard(img: np.ndarray, cx: float, top: float, foot: float, half: float, ramp: list[str]) -> None:
    """A slender crystal that stands on its point."""
    h, w = img.shape[:2]
    mid = top + (foot - top) * 0.36
    pixel.paint(img, pixel.poly(w, h, [(cx, top), (cx + half, mid), (cx, foot), (cx - half, mid)]), ramp[2])
    pixel.paint(img, pixel.poly(w, h, [(cx, top), (cx, foot), (cx - half, mid)]), ramp[3])
    pixel.paint(img, pixel.poly(w, h, [(cx + half * 0.4, mid), (cx + half, mid), (cx, foot)]), ramp[1])


ASLEEP = [IRON[0], IRON[1], "#54748a", "#7e9fae", "#a9c3c9"]


def wall_lamp(state: str) -> np.ndarray:
    """A crystal in a brass hand on the wall."""
    img = tiles(1, 2)
    shard(img, 8, 3, 19, 3.6, WELL if state == "lit" else ASLEEP)
    pixel.grid(img, 3, 13, """
.b......d.
.bb....dd.
..bb..dd..
..cbbbbd..
...cbbd...
....cd....
...cbbd...
...cbbd...
....dd....
""", {"b": BRASS[2], "c": BRASS[3], "d": BRASS[1]})
    return done(img)


def wall_lamp_light(frame: int) -> np.ndarray:
    img = tiles(2, 2)
    shard(img, 16, 3, 17, 3.6, WELL)
    if frame in (1, 2):
        pixel.put(img, 15, 7 + frame, "#ffffff")
    halo(img, 16, 9, 5, 12, frame, WELL[2])
    return img


def post_lamp(state: str) -> np.ndarray:
    """A lamp on a post, as high as a person."""
    img = tiles(1, 3)
    shard(img, 8, 2, 20, 4, WELL if state == "lit" else ASLEEP)
    pixel.rect(img, 7, 19, 3, 24, BRASS[2])
    pixel.rect(img, 7, 19, 1, 24, BRASS[3])
    pixel.rect(img, 9, 19, 1, 24, BRASS[1])
    pixel.grid(img, 3, 14, "b.......d\nbb.....dd\n.bb...dd.\n..bbbdd..\n...bdd...", {"b": BRASS[3], "d": BRASS[1]})
    block(img, 6, 28, 5, 3, BRASS)
    block(img, 3, 42, 11, 4, IRON)
    pixel.rect(img, 5, 41, 7, 1, BRASS[2])
    return shadow(done(img), 9, 45.5, 7.5, 1.8)


def post_lamp_light(frame: int) -> np.ndarray:
    img = tiles(3, 3)
    shard(img, 24, 2, 18, 4, WELL)
    if frame in (1, 2):
        pixel.put(img, 23, 6 + frame, "#ffffff")
    halo(img, 24, 9, 6, 15, frame, WELL[2])
    return img


def warning_lamp(state: str) -> np.ndarray:
    """A lamp in a cage beside the ceiling: red while the vault believes in thieves, calm afterwards."""
    img = tiles(1, 1)
    ramp = RED if state == "red" else WELL
    pixel.paint(img, disc(img, 8, 8, 5), ramp[1])
    pixel.paint(img, disc(img, 7.6, 7.6, 3.8), ramp[2])
    pixel.rect(img, 6, 5, 2, 2, ramp[3])
    for x in (4, 8, 12):
        pixel.rect(img, x - (x > 4), 4, 1, 8, BRASS[1])
    pixel.rect(img, 3, 11, 10, 3, BRASS[2])
    pixel.rect(img, 3, 13, 10, 1, BRASS[1])
    pixel.rect(img, 6, 2, 4, 1, BRASS[2])
    return done(img)


def warning_light(state: str, frame: int) -> np.ndarray:
    """It swells and fades slowly. Nothing in this place flashes."""
    img = tiles(3, 3)
    ramp = RED if state == "red" else WELL
    strong = frame in (1, 2)
    pixel.paint(img, disc(img, 23.6, 23.6, 3.4), ramp[3] if strong else ramp[2])
    pixel.paint(img, disc(img, 23, 23, 1.8), ramp[4] if strong else ramp[3])
    halo(img, 24, 24, 6, 17 if strong else 13, frame, ramp[2] if strong else ramp[1])
    return img


# Boards with the signs of the old world -----------------------------------------------------------

BOARDS = {
    # Two people hand in hand walk to the stairs: nobody goes alone.
    "together": ["......................", "....oo.......oo.......", "....oo.......oo.....l.", "...oooo.....oooo...ll.", "..oooooo...ooooooo....", "..o.oo.oo.oo.oo.......",
                 "..o.oo..ooo..oo....lll", "....oo.......oo...ll..", "...o..o.....o..o.ll...", "...o..o.....o..ollllll", "......................"],
    # Somebody sits, and a cup steams beside them: take a rest before you are tired.
    "rest": ["......................", "......oo........s.....", "......oo.......s......", ".....ooo........s.....", ".....oooo.............", ".....oo.oo....lllll...",
             ".....ooooooo..lllll.l.", ".....oo....o..lllllll.", "..lllllllll.o.lllll...", "..l.......l.o.........", "..l.......l..lllllll.."],
    # A small person in front of a big one, whose arms are around it.
    "care": ["......................", ".........oo...........", ".........oo...........", "........oooo..........", ".......oo..oo.........", ".......o.ll.o.........",
             ".......o.ll.o.........", ".......oollll.........", "........o.ll..........", "........oolloo........", "......................"],
    # The lift: up and down between two waves.
    "lift": ["......................", "....l........l........", "...lll.......l........", "..lllll......l........", "....l......lllll......", "....l.......lll.......",
             "....l........l........", "......................", "..oo...oo...oo...oo...", ".o..o.o..o.o..o.o..o..", "....oo...oo...oo...o.."],
    # A crowned anchor between two hands: we keep this for others.
    "keep": ["........o.o.o.........", "........ooooo.........", ".........lll..........", "..l......l.l......l...", "..ll......l......ll...", "..ll....lllll....ll...",
             "..lll.....l.....lll...", "...ll..l..l..l..ll....", "...llll.l.l.l.llll....", ".....lll.lll.lll......", "......................"],
}


def board(kind: str) -> np.ndarray:
    """An enamel plate on the wall: pale signs on blue."""
    img = tiles(2, 2)
    block(img, 2, 6, 28, 19, BRASS)
    pixel.rect(img, 4, 8, 24, 15, RUG[0])
    pixel.rect(img, 4, 8, 24, 1, IRON[0])
    pixel.rect(img, 4, 22, 24, 1, RUG[2])
    pixel.grid(img, 5, 10, "\n".join(BOARDS[kind]), {"o": BRASS[3], "l": PLATE[4], "s": PLATE[3]})
    for x, y in ((3, 7), (28, 7), (3, 23), (28, 23)):
        pixel.put(img, x, y, BRASS[0])
    return done(img)


# Rails, columns and small iron things --------------------------------------------------------------

def rail(long: int) -> np.ndarray:
    """A railing toward the shaft: two bars of brass on iron posts."""
    img = tiles(long, 1)
    w = long * T
    for x in range(1, w, T if long > 1 else 11):  # one post for each tile; the short piece has the last post
        pixel.rect(img, min(x, w - 4), 1, 3, 14, IRON[2])
        pixel.rect(img, min(x, w - 4), 1, 1, 14, IRON[4])
        pixel.rect(img, min(x, w - 4), 0, 3, 2, BRASS[3])
    pixel.rect(img, 0, 3, w, 2, BRASS[2])
    pixel.rect(img, 0, 3, w, 1, BRASS[3])
    pixel.rect(img, 0, 9, w, 1, BRASS[1])
    return done(img)


def rail_side(long: int) -> np.ndarray:
    """The same railing seen along its length."""
    img = tiles(1, long)
    h = long * T
    pixel.rect(img, 6, 0, 2, h, BRASS[3])
    pixel.rect(img, 8, 0, 1, h, BRASS[1])
    for y in range(3, h, T):
        pixel.rect(img, 5, y, 5, 3, IRON[3])
        pixel.rect(img, 5, y, 5, 1, IRON[4])
        pixel.rect(img, 6, y + 3, 3, 6, IRON[2])
    return done(img)


def column() -> np.ndarray:
    """A rib of the vault: iron with a sheath of brass, three tiles high."""
    img = tiles(1, 4)
    for i, shade in enumerate((3, 4, 3, 2, 2, 2, 1, 1)):
        pixel.rect(img, 4 + i, 4, 1, 56, IRON[shade])
    pixel.rect(img, 7, 8, 2, 48, BRASS[1])
    pixel.rect(img, 7, 8, 1, 48, BRASS[2])
    for y, x, w, h in ((0, 1, 14, 4), (4, 2, 12, 3), (30, 3, 10, 4), (55, 2, 12, 3), (58, 1, 14, 5)):
        block(img, x, y, w, h, BRASS)
    return shadow(done(img), 9, 62, 8, 1.8)


def puddle(small: bool, frame: int) -> np.ndarray:
    """Water that has found a way in, with a drop from above now and then."""
    w = 16 if small else 32
    img = pixel.new(w, T)
    cx, cy, rx = w / 2, 9.0, w / 2 - 2.0
    yy, xx = np.mgrid[0:T, 0:w]
    wave = 0.12 * steady.sin(xx * 0.9) + 0.1 * steady.sin(yy * 1.4 + 1)
    d = ((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / 4.6) ** 2 + wave
    pixel.paint(img, d < 1.0, PLATE[1])
    pixel.paint(img, d < 0.8, mix(PLATE[1], SEA[2], 0.55))
    pixel.paint(img, (d < 0.8) & (d > 0.5) & (yy < 8), mix(PLATE[2], SEA[3], 0.5))
    if frame:
        ring = np.abs(steady.hypot((xx + 0.5 - cx) / 2.0, yy + 0.5 - cy) - frame * 0.9) < 0.42
        pixel.paint(img, ring & (d < 0.8), SEA[4])
    return img


def hose(shape: str) -> np.ndarray:
    """The hoses of the siphon: dark, ribbed, and not made by anybody who ever worked here."""
    dark = RAMP["slate"]
    if shape == "h":
        img = tiles(3, 1)
        for x in range(48):
            y = 5 + round(1.2 * steady.sin(x * 0.13090))
            for k, tone in enumerate((0, 2, 3, 2, 1, 1, 0)):
                pixel.put(img, x, y + k, dark[tone] if x % 4 else dark[0] if tone < 2 else dark[1])
        return img
    if shape == "v":
        img = tiles(1, 3)
        for y in range(48):
            x = 5 + round(1.2 * steady.sin(y * 0.13090))
            for k, tone in enumerate((0, 2, 3, 2, 1, 1, 0)):
                pixel.put(img, x + k, y, dark[tone] if y % 4 else dark[0] if tone < 2 else dark[1])
        return img
    img = tiles(1, 1)
    yy, xx = np.mgrid[0:T, 0:T]
    cx, cy = (T if "e" in shape else 0), (T if "s" in shape else 0)
    d = steady.hypot(xx + 0.5 - cx, yy + 0.5 - cy)
    a = np.degrees(steady.arctan2(yy + 0.5 - cy, xx + 0.5 - cx))
    for k, tone in enumerate((0, 1, 1, 2, 3, 2, 0)):
        k = k if ("s" in shape) else 6 - k
        ring = (d >= 4 + k) & (d < 5 + k)
        pixel.paint(img, ring, dark[tone])
        pixel.paint(img, ring & ((a % 24) < 6), dark[max(tone - 1, 0)])
    return img
