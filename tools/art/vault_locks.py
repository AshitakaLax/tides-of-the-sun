"""The Lift Hall of the Causeway Vault: the old lift, its gate with three lamps, and the three locks that light them."""

from __future__ import annotations

import math

import numpy as np

import pixel
import steady
from rig import Rig
from tiles import T, facing
from undertow_things import block, cog, disc, ellipse, tiles
from vault_things import BRASS, IRON, PLATE, RAMP, RED, SHAFT, WELL, bolts, done, halo, mix, shadow

SEATS = {"riddle": 36, "weight": 56, "ribbon": 76}  # where the lamps sit in the lintel of the gate
STEEL = RAMP["steel"]


# The lift ------------------------------------------------------------------------------------------

def lift_frame() -> np.ndarray:
    """Two pillars and a lintel with three seats for lamps. Above it turns the wheel that carries the cables."""
    img = tiles(7, 6)
    cog(img, 56, 17, 16, 18, 6, BRASS, 5, 3, IRON, 2.4)
    cog(img, 30, 24, 8.4, 10, 5, IRON, 0, 2.6, BRASS, 1.6)
    cog(img, 82, 24, 8.4, 10, 5, IRON, 18, 2.6, BRASS, 1.6)
    for x in (1, 97):
        block(img, x, 34, 14, 62, IRON)
        pixel.rect(img, x + 4, 36, 6, 58, IRON[1])
        pixel.rect(img, x + 6, 36, 2, 58, BRASS[2])
        pixel.rect(img, x + 7, 36, 1, 58, BRASS[1])
        for y in (46, 66):
            block(img, x - 1, y, 16, 4, BRASS)
        block(img, x - 1, 88, 16, 8, BRASS)
        pixel.rect(img, x, 91, 14, 1, BRASS[1])
    lintel = pixel.poly(112, 96, [(0, 46), (0, 36), (10, 28), (102, 28), (112, 36), (112, 46)])
    pixel.paint(img, lintel, IRON[2])
    pixel.paint(img, lintel & ~pixel.shift(lintel, 0, 1), IRON[4])
    pixel.paint(img, lintel & pixel.shift(lintel, 0, 1) & ~pixel.shift(lintel, 0, 3), IRON[3])
    pixel.rect(img, 0, 43, 112, 1, BRASS[3])
    pixel.rect(img, 0, 44, 112, 1, BRASS[2])
    pixel.rect(img, 0, 45, 112, 1, BRASS[1])
    bolts(img, [(6, 38), (16, 34), (94, 34), (104, 38)])
    for x in SEATS.values():
        pixel.paint(img, disc(img, x, 37, 8.6), IRON[0])
        pixel.paint(img, disc(img, x, 37, 8), BRASS[1])
        pixel.paint(img, disc(img, x - 0.5, 36.5, 7.4), BRASS[2])
        pixel.paint(img, disc(img, x, 37, 6), IRON[0])
    return done(img)


LAMP_SIGN = {
    "riddle": "..kkk..\n.k...k.\n.....k.\n...kk..\n...k...\n.......\n...k...",
    "weight": "...k...\n..k.k..\n...k...\n..kkk..\n.kkkkk.\n.kkkkk.\nkkkkkkk",
    "ribbon": ".......\n..kkk..\n..kkk..\n...k...\n...k...\n..kkk..\n.......",
}


def lock_lamp(kind: str, state: str) -> np.ndarray:
    """One lamp of the gate, with the sign of its lock."""
    img = tiles(1, 1)
    lit = state == "open"
    pixel.paint(img, disc(img, 8, 8, 6), IRON[0])
    pixel.paint(img, disc(img, 8, 8, 5.4), WELL[1] if lit else "#3a2434")
    pixel.paint(img, disc(img, 7.4, 7.4, 4.2), WELL[2] if lit else RED[0])
    pixel.grid(img, 5, 5, LAMP_SIGN[kind], {"k": "#ffffff" if lit else RED[2]})
    return img


def lock_lamp_light(kind: str, state: str, frame: int) -> np.ndarray:
    """It stands on the row of the gate, in one of the three columns in the middle, and shines from the lintel."""
    img = tiles(3, 5)
    x, y = 24 + (SEATS[kind] - 56) // 5, 21
    pixel.over(img, lock_lamp(kind, state), x - 8, y - 8)
    if state == "open":
        halo(img, x, y, 9, 17, frame, WELL[2])
    elif frame in (1, 2):
        halo(img, x, y, 9, 11, frame, RED[1])
    return img


def lift_gate(state: str) -> np.ndarray:
    """A folding gate of brass bars, five tiles wide. Open, it is folded against the pillars."""
    img = tiles(5, 4)
    w, h = 80, 64
    f = Rig(w, h)
    if state == "shut":
        for k in range(-3, 9):
            for way in (1, -1):
                a, b = (k * 10 + (0 if way > 0 else 40), 6), (k * 10 + (40 if way > 0 else 0), 60)
                pixel.paint(img, f.limb_mask([a, b], [2, 2]), BRASS[1 if way > 0 else 2])
        for k in range(0, 9):
            for j in range(0, 5):
                x, y = k * 10 + (0 if j % 2 == 0 else 5), 6 + round(j * 13.5)
                pixel.rect(img, x - 1, y - 1, 3, 3, BRASS[3])
                pixel.put(img, x + 1, y + 1, BRASS[0])
        for x in (0, 38, 76):
            block(img, x, 3, 4, 59, IRON)
        pixel.rect(img, 34, 28, 12, 13, BRASS[1])
        block(img, 34, 28, 12, 12, BRASS)
        pixel.rect(img, 39, 31, 2, 3, IRON[0])
        pixel.rect(img, 39, 34, 2, 3, IRON[0])
        pixel.rect(img, 38, 32, 4, 1, IRON[0])
    else:
        for side in (0, 72):
            for x in range(side, side + 8, 2):
                pixel.rect(img, x, 4, 1, 57, BRASS[3 if x % 4 == 0 else 1])
                pixel.rect(img, x + 1, 4, 1, 57, BRASS[0])
            for y in (10, 24, 38, 52):
                pixel.rect(img, side, y, 8, 2, BRASS[2])
    pixel.rect(img, 0, 2, w, 2, IRON[3])
    pixel.rect(img, 0, 4, w, 1, IRON[1])
    if state == "shut":
        pixel.rect(img, 0, 60, w, 3, IRON[2])
        pixel.rect(img, 0, 60, w, 1, IRON[4])
    return done(img)


def lift_shaft() -> np.ndarray:
    """The back of the shaft: rails, cables, and the counterweight on its way up."""
    img = tiles(5, 5)
    w, h = 80, 80
    pixel.rect(img, 0, 0, w, h, SHAFT[1])
    for y in range(6, h, 16):
        pixel.rect(img, 0, y, w, 1, SHAFT[2])
        pixel.rect(img, 0, y + 1, w, 1, SHAFT[0])
    for x in (4, 73):
        pixel.rect(img, x, 0, 3, h, IRON[1])
        pixel.rect(img, x, 0, 1, h, IRON[3])
        for y in range(3, h, 8):
            pixel.rect(img, x - 1, y, 5, 2, IRON[2])
    for x in (22, 25, 40, 43):  # the cables
        for y in range(h):
            pixel.put(img, x, y, STEEL[2] if y % 4 < 2 else STEEL[1])
            pixel.put(img, x + 1, y, STEEL[0])
    block(img, 52, 10, 16, 42, IRON)
    for y in (12, 22, 32, 42):
        pixel.rect(img, 53, y, 14, 8, IRON[1])
        pixel.rect(img, 54, y, 13, 7, IRON[2])
        pixel.rect(img, 54, y, 13, 1, IRON[3])
    block(img, 50, 26, 20, 5, BRASS)
    block(img, 57, 4, 6, 6, BRASS)
    for y in range(4):
        pixel.put(img, 60, y, STEEL[2])
        pixel.put(img, 61, y, STEEL[0])
    pixel.rect(img, 0, 0, w, 2, SHAFT[0])
    return img


def lift_platform() -> np.ndarray:
    """The floor of the lift: plates in a ring of brass, and the way it goes in the middle."""
    img = tiles(5, 3)
    w, h = 80, 48
    pixel.rect(img, 0, 0, w, h, SHAFT[0])
    pixel.rect(img, 2, 1, w - 4, h - 3, IRON[1])
    pixel.rect(img, 2, 1, w - 4, h - 6, BRASS[2])
    pixel.rect(img, 2, 1, w - 4, 1, BRASS[3])
    pixel.rect(img, 4, 3, w - 8, h - 10, PLATE[2])
    for x in range(4, w - 4, 18):
        pixel.rect(img, x, 3, 1, h - 10, PLATE[1])
        pixel.rect(img, x + 1, 3, 1, h - 10, PLATE[3])
    pixel.rect(img, 4, 22, w - 8, 1, PLATE[1])
    pixel.rect(img, 4, 3, w - 8, 1, PLATE[1])
    ring = ellipse(img, 40, 22, 21, 13) & ~ellipse(img, 40, 22, 18, 10.6)
    pixel.paint(img, ring, BRASS[1])
    pixel.paint(img, pixel.shift(ring, 0, -1) & ring, BRASS[2])
    pixel.grid(img, 32, 16, "...k........k...\n..kkk.......k...\n.kkkkk......k...\nkkkkkkk.....k...\n...k........k...\n...k........k...\n"
               "...k.....kkkkkkk\n...k......kkkkk.\n...k.......kkk..\n...k........k...", {"k": BRASS[1]})
    pixel.rect(img, 2, h - 5, w - 4, 3, IRON[2])
    pixel.rect(img, 2, h - 5, w - 4, 1, BRASS[1])
    pixel.rect(img, 0, h - 2, w, 2, SHAFT[0])
    return img


# The three locks ---------------------------------------------------------------------------------------

def riddle_face(state: str) -> np.ndarray:
    """A face of brass in the wall, three tiles high. It asks. When it is content, it shuts its eyes and smiles."""
    img = tiles(3, 3)
    asks = state == "shut"
    pixel.paint(img, disc(img, 24, 24, 22.6), IRON[1])
    pixel.paint(img, disc(img, 23.5, 23.5, 21.8), IRON[3])
    pixel.paint(img, disc(img, 24, 24, 20.6), IRON[0])
    for i in range(24):  # the rays of an old sun, or the spray of a wave
        a = math.radians(i * 15 + 7.5)
        pixel.paint(img, Rig(48, 48).limb_mask([(24 + steady.cos(a) * 14, 24 + steady.sin(a) * 14), (24 + steady.cos(a) * (19.4 if i % 2 else 18), 24 + steady.sin(a) * (19.4 if i % 2 else 18))],
                                               [3.2, 1.6]), BRASS[1 if 2 < i < 14 else 2])
    head = ellipse(img, 24, 24, 13.6, 15.4)
    pixel.paint(img, pixel.grow(head), BRASS[0])
    pixel.paint(img, head, BRASS[2])
    pixel.paint(img, head & ~ellipse(img, 22.4, 22.6, 13, 14.6), BRASS[1])
    pixel.paint(img, ellipse(img, 20, 17, 7, 6) & head, mix(BRASS[2], BRASS[3], 0.55))
    # Brows, eyes, nose, and a mouth of slots through which it speaks.
    ink = {"a": BRASS[0], "b": BRASS[1], "c": BRASS[3], "w": PLATE[4], "k": IRON[0], "e": WELL[2], "E": WELL[3]}
    if asks:
        pixel.grid(img, 13, 16, """
...aaaa......aaaaa....
.aaccbba....abbccbaa..
abbb................a.
.aaaaaaa....aaaaaaa...
.awwkkwa....awkkwwa...
.awwkEwa....awkEwwa...
..aaaaa......aaaaa....
""", ink)
    else:
        pixel.grid(img, 13, 16, """
...aaaaa....aaaaa.....
.aabbbbba..abbbbbaa...
......................
......................
.a.....a....a.....a...
..a...a......a...a....
...aaa........aaa.....
""", ink)
    pixel.grid(img, 21, 18, "..cb..\n..cb..\n..cb..\n.ccbb.\n.ccbb.\naccbba\n.aaaa.", ink)
    if asks:
        pixel.rect(img, 17, 29, 14, 6, BRASS[0])
        for x in range(18, 30, 2):
            pixel.rect(img, x, 30, 1, 4, IRON[0])
            pixel.rect(img, x + 1, 30, 1, 4, BRASS[1])
    else:
        pixel.grid(img, 16, 28, "a..............a\naa............aa\n.aakaakaakaakaa.\n..akaakaakaaka..\n...aaaaaaaaaa...", ink)
    gem = disc(img, 24, 12, 2.6)
    pixel.paint(img, pixel.grow(gem), BRASS[0])
    pixel.paint(img, gem, RED[1] if asks else WELL[2])
    pixel.put(img, 23, 11, RED[3] if asks else "#ffffff")
    return done(img)


def riddle_face_light(state: str, frame: int) -> np.ndarray:
    img = tiles(3, 3)
    if state == "shut":
        for x in (17, 28):
            pixel.rect(img, x, 20, 2, 2, WELL[2] if frame % 4 else WELL[1])
            pixel.put(img, x + 1, 21, WELL[4])
        pixel.paint(img, disc(img, 24, 12, 2.6), RED[2] if frame in (1, 2) else RED[1])
        pixel.put(img, 23, 11, RED[3])
    else:
        pixel.paint(img, disc(img, 24, 12, 2.6), WELL[3] if frame in (1, 2) else WELL[2])
        pixel.put(img, 23, 11, "#ffffff")
        halo(img, 24, 12, 4, 9, frame, WELL[2])
    return img


def weight_plate(state: str) -> np.ndarray:
    """A plate in the floor, four tiles by three, with the picture of what belongs on it. Under a load it sinks."""
    img = tiles(4, 3)
    w, h = 64, 48
    down = state == "open"
    pixel.rect(img, 1, 1, w - 2, h - 2, BRASS[1])
    pixel.rect(img, 1, 1, w - 2, 1, BRASS[2])
    pixel.rect(img, 1, 1, 1, h - 2, BRASS[2])
    pixel.rect(img, 3, 3, w - 6, h - 6, IRON[0])
    y0 = 6 if down else 4
    pixel.rect(img, 4, y0, w - 8, h - 11 + (0 if down else 1), IRON[2])
    if not down:
        pixel.rect(img, 4, 4, w - 8, 1, IRON[4])
        pixel.rect(img, 4, 4, 1, h - 10, IRON[3])
        pixel.rect(img, 4, h - 6, w - 8, 2, IRON[1])
    else:
        pixel.rect(img, 4, 4, w - 8, 2, IRON[1])
    for x in range(8, w - 12, 8):
        for y in (y0 + 3, h - 11):
            pixel.grid(img, x, y, "..yy\n.yy.\nyy..", {"y": BRASS[1]})
    pixel.grid(img, 24, y0 + 13, """
......yyyy......
.....yy..yy.....
.....yy..yy.....
......yyyy......
....yyyyyyyy....
...yyyyyyyyyy...
..yyyyyyyyyyyy..
..yyyyyyyyyyyy..
.yyyyyyyyyyyyyy.
.yyyyyyyyyyyyyy.
yyyyyyyyyyyyyyyy
yyyyyyyyyyyyyyyy
""", {"y": mix(BRASS[1], BRASS[2], 0.5)})
    for x, y in ((1, 1), (w - 6, 1), (1, h - 6), (w - 6, h - 6)):
        block(img, x, y, 5, 5, BRASS)
        pixel.put(img, x + 2, y + 2, BRASS[0])
    if down:
        for x, y, ww, hh in ((8, 3, w - 16, 1), (8, h - 4, w - 16, 1), (3, 8, 1, h - 16), (w - 4, 8, 1, h - 16)):
            pixel.rect(img, x, y, ww, hh, WELL[2])
    return img


def great_weight() -> np.ndarray:
    """The spare counterweight of the lift, as heavy as a boat. Long ago somebody has given it a face in chalk."""
    img = tiles(3, 3)
    ring = ellipse(img, 24, 8, 8, 7) & ~ellipse(img, 24, 8, 4.6, 3.8)
    pixel.paint(img, ring, BRASS[2])
    pixel.paint(img, ring & (facing(ring, 1, 0) | facing(ring, 0, 1)), BRASS[1])
    pixel.paint(img, ring & (facing(ring, -1, 0) | facing(ring, 0, -1)), BRASS[3])
    body = pixel.poly(48, 48, [(14, 13), (34, 13), (38, 20), (45, 40), (45, 45), (3, 45), (3, 40), (10, 20)])
    yy, xx = np.mgrid[0:48, 0:48]
    pixel.paint(img, body, IRON[2])
    pixel.paint(img, body & (xx + yy * 0.32 < 20), IRON[3])
    pixel.paint(img, body & (xx - yy * 0.32 > 27), IRON[1])
    pixel.paint(img, body & ~pixel.shift(body, 0, 1), IRON[4])
    pixel.paint(img, body & (yy > 41), IRON[1])
    for y, tone in ((20, 3), (21, 2), (22, 2), (23, 1)):
        pixel.paint(img, body & (yy == y), BRASS[tone])
    for x in (13, 23, 33):
        pixel.rect(img, x, 21, 2, 2, BRASS[0])
    chalk = mix(IRON[4], PLATE[4], 0.6)
    pixel.grid(img, 16, 27, "..w.........w..\n..w.........w..\n..w.........w..\n...............\nw.............w\n.w...........w.\n..ww.......ww..\n....wwwwwww....", {"w": chalk})
    return shadow(done(img), 26, 45, 23, 2.8)


KITTEN = """
k......k
kk....kk
kkkkkkkk
k.kkkk.k
k.kkkk.k
kkkppkkk
.kkkkkk.
"""


def ribbon_lock(state: str) -> np.ndarray:
    """A lock for something very small, very high up in the wall: a keyhole as big as a button, and below it a
    pole of brass on which small feet have scratched the shine away. Open, a ribbon hangs out of it."""
    img = tiles(2, 4)
    lit = state == "open"
    pixel.rect(img, 14, 14, 4, 46, BRASS[1])
    pixel.rect(img, 14, 14, 2, 46, BRASS[2])
    pixel.rect(img, 14, 14, 1, 46, BRASS[3])
    for y in range(22, 58, 5):
        pixel.rect(img, 13, y, 6, 2, BRASS[1])
        pixel.rect(img, 13, y, 6, 1, BRASS[2])
        pixel.put(img, 14 + y % 3, y, BRASS[4])
    block(img, 10, 58, 12, 5, BRASS)
    pixel.paint(img, disc(img, 16, 10, 9), IRON[1])
    pixel.paint(img, disc(img, 15.6, 9.6, 8.4), IRON[3])
    pixel.paint(img, disc(img, 16, 10, 7.4), BRASS[1])
    pixel.paint(img, disc(img, 15.5, 9.5, 6.8), BRASS[2])
    pixel.paint(img, disc(img, 15, 9, 5) & ~disc(img, 16, 10, 5), BRASS[3])
    pixel.paint(img, disc(img, 16, 9, 2.8), IRON[0])
    pixel.rect(img, 15, 10, 2, 4, IRON[0])
    if lit:
        pixel.paint(img, disc(img, 16, 9, 1.9), WELL[2])
        pixel.rect(img, 15, 10, 2, 3, WELL[2])
        pink = RAMP["sign_star"]
        pixel.grid(img, 15, 12, ".ab....\n.abb...\n..abb..\n...ab..\n..abb..\n.abb...\n.ab....\n.abb...\n..abb..\n...a...", {"a": pink[1], "b": pink[2]})
    block(img, 1, 28, 12, 11, BRASS)
    pixel.rect(img, 2, 29, 10, 9, IRON[0])
    pixel.grid(img, 3, 30, KITTEN, {"k": BRASS[3], "p": RAMP["sign_star"][3]})
    return done(img)


def ribbon_lock_light(state: str, frame: int) -> np.ndarray:
    img = tiles(2, 4)
    if state == "open":
        pixel.paint(img, disc(img, 16, 9, 1.9), WELL[3] if frame in (1, 2) else WELL[2])
        halo(img, 16, 10, 10, 14, frame, WELL[2])
    elif frame in (1, 2):  # it glints, so that somebody looks up
        pixel.grid(img, 18 if frame == 1 else 17, 2, ".w.\nwWw\n.w.", {"w": BRASS[4], "W": "#ffffff"})
    return img
