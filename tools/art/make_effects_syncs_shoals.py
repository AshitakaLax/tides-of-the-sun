"""The two Sea-Syncs that are learned on the Starlight Shoals. Both fill the whole screen, 640x240.

Sun and Anchor shows Caelen and Levi themselves, so the battle hides both of them while it plays.
Deep Time opens a gate between the two sides, and nothing in it walks over the party.
"""

from __future__ import annotations

import json
import math
from dataclasses import replace

import numpy as np

import dinosaurs as dinos
import make_battle_caelen as caelen
import make_battle_levi as levi
import pixel
import steady
from crownhaven_magic import anchor_mask, at, clock_hand, oval, wire
from effects import FX, flat, light, mote
from make_effects_mistwood import FIELD, H, W, big_disc, field, stamp
from make_effects_port_brass import along
from make_effects_shoals import DOWN, RIGHT, WIDE_BOARD, beam, big_puff, gold_leaf
from palette import RAMPS
from rig import Point

LAND = 166


# Caelen and Levi: up, and down ----------------------------------------------------------------------------


NOWHERE = (-60, -60)
EMPTY = {"tool": (NOWHERE, (-60, -66)), "extra": {"shield": NOWHERE}}
BRACED = caelen.Pose(head=(8, 15), chest=(16, 32), hip=(17, 39), far_foot=(8, caelen.GROUND), near_foot=(25, caelen.GROUND), far_hand=(6, 17), near_hand=(26, 17), face="fierce", bend=(-3, 2, -3, 3), sway=-0.4,
                     tool=EMPTY["tool"], extra=EMPTY["extra"] | {"hem": 45})
PUSHES = replace(BRACED, head=(8, 9), chest=(16, 26), hip=(17, 35), far_hand=(7, 8), near_hand=(25, 8), face="call", bend=(-1, 1, -3, 3), sway=2.4, extra=EMPTY["extra"] | {"hem": 43})
STANDS = caelen.Pose(head=(6, 2), chest=(14.5, 19), hip=(15, 30), far_foot=(10.5, caelen.GROUND), near_foot=(19.5, caelen.GROUND), far_hand=(6.5, 30), near_hand=(18, 30), tool=((6.5, 30), (2, 43)), face="glad")
CHEERS = replace(STANDS, far_hand=(7, 17), tool=((7, 17), (4, 3)), near_hand=(19, 30), bend=(-1, -1, 2, 2), sway=1.4)

BENT = replace(levi.READY, head=(11, 9), chest=(20.6, 28), hip=(21, 38.6), far_foot=(14, levi.GROUND), near_foot=(28, levi.GROUND), far_hand=(29, 31), near_hand=(30.6, 27), hammer=((27, 38), (31.4, 13)), bend=(-3, 3, -2, (35, 33)), order="mid",
               over=("far", "near"), sway=-1, face="grin")
RISES = replace(BENT, head=(11, 5), chest=(20.6, 24), hip=(21, 35), far_foot=(17, 50), near_foot=(26, 48), far_hand=(27, 34), near_hand=(30, 30), hammer=((25, 26), (31, 44)), bend=(-1, 1, 2, (35, 29)), face="call", hem=14)
JOY = replace(levi.IDLE, face="glad", near_hand=(33, 9), bend=(-5, 4, (6.6, 34), (36, 20)), far_foot=(12, 46), near_foot=(32, 44), sway=3, hem=9)
COMES = replace(levi.READY, head=(19, 6), chest=(27, 25.4), hip=(24.6, 36), far_foot=(17, 46), near_foot=(33, 44), far_hand=(18, 23), near_hand=(23.4, 27.6), hammer=((28, 32), (9.4, 13.4)), face="call", bend=(-4, 4, -2, -3), order="front",
                over=("far", "near"), sway=3, hem=9)
LANDS = replace(levi.READY, head=(15, 18), chest=(25, 35), hip=(29, 41), far_foot=(18, levi.GROUND), near_foot=(34.6, levi.GROUND), far_hand=(17.6, 40), near_hand=(24, 40.4), hammer=((31, 40.6), (8.4, 40.6)), face="call",
                bend=(-3, -1, -1, -2), order="front", over=("far", "near"), hem=9, sway=1)
RESTS = replace(LANDS, head=(14, 12), chest=(23.6, 30), hip=(25.6, 38.6), far_hand=(16.6, 38.6), near_hand=(23, 35.4), hammer=((28, 33), (8.4, 41.6)), face="grin", hem=10)


def person(img: np.ndarray, who, pose, x: float, y: float, glow: str = "") -> None:
    """One of the two, with the ground under his feet at `y`."""
    art = who.draw(pose)
    big = pixel.new(art.shape[1] + 6, art.shape[0] + 6)
    pixel.over(big, art, 3, 3)
    solid = big[..., 3] > 0
    if glow:  # light all round him, as bright as the thing he stands before is not
        one = pixel.grow(solid)
        flat(big, pixel.grow(one) & ~one, FX[glow][2])
        flat(big, one & ~solid, FX[glow][4])
    pixel.over(img, big, round(x) - big.shape[1] // 2, round(y) - who.GROUND - 3)


def step_of_steel(img: np.ndarray, x: float, y: float, lit: bool = False) -> None:
    """His shield, held flat above his head for a friend to stand on."""
    brass, steel = RAMPS["brass"], RAMPS["steel"]
    whole = big_disc(x, y, 17, 4.6)
    under = pixel.shift(whole, 0, 2) & ~whole
    flat(img, pixel.grow(whole | under) & ~(whole | under), brass[0])
    flat(img, under, brass[1])
    flat(img, whole, brass[4 if lit else 3])
    inner = big_disc(x, y, 13.6, 2.9)
    flat(img, inner, "#ffffff" if lit else steel[3])
    flat(img, inner & (DOWN + 0.5 > y + 0.6), steel[3 if lit else 2])
    flat(img, big_disc(x, y, 3, 1.4), FX["light"][2])


def sun(img: np.ndarray, x: float, y: float, r: float, rays: int, far: float, turn: float = 0) -> None:
    """A sun as they paint it on shields: a disc with a rim, and straight rays, long and short."""
    for k in range(rays):
        a = turn + 360 * k / rays
        light(img, beam(at(x, y, r + 4, a), at(x, y, far * (0.76 if k % 2 else 1), a), 7 if k % 2 == 0 else 5, 0.25), "light", heart=1)
    disc = big_disc(x, y, r)
    light(img, disc, "light", heart=0)
    flat(img, big_disc(x, y, r - 3), FX["light"][3])
    flat(img, big_disc(x, y, r - 3) & ~big_disc(x, y, r - 6) & WIDE_BOARD, FX["light"][2])
    flat(img, big_disc(x, y, r - 9), FX["light"][4])
    flat(img, big_disc(x, y, r - 9) & ~big_disc(x, y, r - 12) & WIDE_BOARD, FX["light"][3])


def bright_anchor(img: np.ndarray, x: float, y: float, high: float, keep: float = 1.0) -> None:
    mask = anchor_mask(img, x, y, high, 0, 1.25)
    if keep < 1:
        mask &= ~pixel.shift(mask, 2, 2) | (DOWN % 7 < 7 * keep)
        flat(img, mask, FX["light"][3])
        return
    one = pixel.grow(mask, True)
    two = pixel.grow(one)
    flat(img, pixel.grow(two) & ~two, FX["light"][0])
    flat(img, two & ~one, FX["light"][1])
    flat(img, one, FX["light"][2])
    flat(img, mask, FX["light"][4])
    flat(img, mask & ~pixel.shift(mask, -2, -2), FX["light"][3])
    flat(img, mask & ~pixel.shift(mask, 1, 1), "#ffffff")


def broken_ground(img: np.ndarray, x: float, y: float, reach: float) -> None:
    for turn, long in ((-172, 1), (-150, 0.6), (-26, 0.7), (-8, 1), (24, 0.7), (155, 0.75), (178, 0.6)):
        points = [at(x, y, reach * long * t, turn + (10 if k % 2 else -8), 0.36) for k, t in enumerate((0.16, 0.45, 0.72, 1))]
        for a, b in zip(points, points[1:]):
            line = FIELD.stroke(a, b)
            flat(img, pixel.shift(line, 0, 1) | line, RAMPS["rock"][0])
            flat(img, line, FX["light"][3])


def sun_and_anchor() -> list[np.ndarray]:
    """Two boys who have practiced this behind the kitchen. Up is Caelen's part, down is Levi's, and between them is a
    moment that belongs to nobody."""
    out = []
    stand = 316
    img = field()  # 0: ready?
    person(img, caelen, BRACED, stand, LAND)
    person(img, levi, BENT, stand - 1, 136)
    step_of_steel(img, stand, 137)
    for x, y, size in ((294, 134, 2), (338, 130, 1), (300, 150, 1), (333, 149, 2)):
        mote(img, x, y, size, "light")
    out.append(img)
    img = field()  # 1: up
    for turn, long in ((-150, 34), (-128, 46), (-108, 60), (-86, 44), (-62, 40), (-38, 30)):
        light(img, beam(at(stand, 126, 14, turn), at(stand, 126, long, turn), 6, 0.3), "light", heart=1)
    for dx, wide in ((-9, 5), (0, 9), (9, 5)):
        light(img, beam((stand - 4 + dx, 122), (288 + dx, 92), wide, 0.3), "light", heart=2)
    person(img, caelen, PUSHES, stand, LAND)
    step_of_steel(img, stand, 128, True)
    person(img, levi, RISES, 282, 92, "light")
    for x, r in ((298, 5), (334, 5)):
        big_puff(img, x, LAND + 1, r)
    out.append(img)
    img = field()  # 2: there
    x, y = 240, 52
    sun(img, x, y, 36, 16, 68, 11.25)
    person(img, levi, JOY, x, 78)
    for px, py, size in ((176, 24, 2), (302, 30, 2), (192, 92, 1), (290, 94, 1), (164, 60, 1), (314, 66, 1)):
        mote(img, px, py, size, "light")
    person(img, caelen, STANDS, stand, LAND)
    out.append(img)
    img = field()  # 3: and down
    for dx, top, wide in ((-26, 20, 7), (-10, 2, 11), (8, 6, 11), (24, 22, 7)):
        light(img, beam((236 + dx, top), (236 + dx * 0.6, 92), wide, 0.7), "light", heart=1)
    bright_anchor(img, 232, 164, 84)
    person(img, levi, COMES, 243, 88, "light")
    person(img, caelen, STANDS, stand, LAND)
    out.append(img)
    img = field()  # 4: the ground was not told
    light(img, oval(img, 236, LAND, 92, 17, 4), "light", heart=1)
    broken_ground(img, 236, LAND, 78)
    for k in range(9):  # light that is pressed out to the sides
        a = -176 + k * 21.5
        flat(img, beam(at(236, 164, 26, a), at(236, 164, 88 if k % 2 == 0 else 68, a, 0.72), 12, 0.3), FX["light"][2])
        flat(img, beam(at(236, 164, 28, a), at(236, 164, 74 if k % 2 == 0 else 58, a, 0.72), 6, 0.3), FX["light"][3])
    bright_anchor(img, 236, 168, 104)
    for px, r in ((158, 7), (180, 9), (292, 8), (312, 5)):
        big_puff(img, px, LAND, r)
    person(img, levi, LANDS, 262, LAND)
    person(img, caelen, CHEERS, stand + 6, LAND)
    out.append(img)
    img = field()  # 5: one sign for the two of them
    ring = oval(img, 224, 72, 40, 40, 2.4)
    for k in range(16):
        a = 11.25 + 22.5 * k
        flat(img, beam(at(224, 72, 46, a), at(224, 72, 62 if k % 2 else 54, a), 2, 0.4), FX["light"][2 + k % 2])
    flat(img, ring, FX["light"][3])
    bright_anchor(img, 224, 100, 56, 0.6)
    broken_ground(img, 236, LAND, 60)
    for px, r in ((150, 4), (174, 5), (206, 4), (288, 4)):
        big_puff(img, px, LAND - 1, r)
    person(img, levi, RESTS, 262, LAND)
    person(img, caelen, CHEERS, stand + 6, LAND)
    out.append(img)
    return out


# Kate and Jen: everybody who was here before -------------------------------------------------------------------


GATE = (311.0, 116.0)


def gate(img: np.ndarray, rx: float, ry: float, turn: float, lit: bool = True) -> None:
    """A clock face that stands on its edge. Behind it is an afternoon, very long ago."""
    x, y = GATE
    inside = big_disc(x, y, rx, ry)
    gold = FX["memory"]
    if rx > 4:
        flat(img, inside, gold[2])
        flat(img, big_disc(x, y, rx * 0.84, ry * 0.84), gold[3])
        flat(img, big_disc(x, y, rx * 0.84, ry * 0.84) & ~big_disc(x, y, rx * 0.74, ry * 0.74) & WIDE_BOARD, gold[2])
        flat(img, big_disc(x, y, rx * 0.6, ry * 0.6), gold[4])
        flat(img, big_disc(x, y, rx * 0.6, ry * 0.6) & ~big_disc(x, y, rx * 0.5, ry * 0.5) & WIDE_BOARD, gold[3])
    wire(img, oval(img, x, y, rx, ry, 3.4), "hour", 2 if lit else 1)
    wire(img, oval(img, x, y, max(rx, 1), ry, 1.2), "hour", 4 if lit else 3, rim=False)
    if rx > 8:
        for k in range(12):
            a = math.radians(30 * k)
            c, s = steady.cos(a), steady.sin(a)
            wire(img, FIELD.stroke((x + c * rx * 0.8, y + s * ry * 0.8), (x + c * rx * 0.95, y + s * ry * 0.95)), "hour", 3 if k % 3 else 4, rim=False)
        clock_hand(img, x, y, rx * 0.72, ry * 0.72, turn, 4, "hour")


FERNS = ("""
......x......
......xx.....
...x..x..x...
....x.x.x....
.x...xxx...x.
..xx..x..xx..
....x.x.x....
x....xxx....x
.xx...x...xx.
...xx.x.xx...
.....xxx.....
......x......
......x......
""", """
..xxxx.
.x....x
x..xx.x
x.x..x.
x..xx..
x......
xx.....
x......
.x.....
.xx....
.x.....
.x.....
""", """
....x....
.x..x..x.
..x.x.x..
x..xxx..x
.xx.x.xx.
...xxx...
....x....
....x....
""")


def fern(img: np.ndarray, x: float, foot: float, look: int, flip: bool = False, whole: bool = True) -> None:
    """A plant that has not grown anywhere for a very long time."""
    rows = FERNS[look]
    mask = stamp(rows, x, foot - len(rows.strip("\n").split("\n")) / 2, 0, flip, W, H)
    if whole:
        flat(img, pixel.grow(mask) & ~mask, FX["memory"][1])
    flat(img, mask, FX["memory"][4 if whole else 2])


def walks(img: np.ndarray, beast, x: float, y: float, size: float, step: float, keep: float = 1.0, **more) -> None:
    """One of the herd. It comes out of the gate, so nothing of it is on the other side."""
    layer = field()
    beast(layer, x, y, size, step, **more)
    solid = layer[..., 3] > 0
    halo = pixel.grow(pixel.grow(solid)) & ~pixel.grow(solid)
    flat(layer, halo & ((DOWN + RIGHT) % 4 < 2), FX["memory"][2])
    layer[(RIGHT > GATE[0] - 8) & (DOWN % 4 == 0) | (RIGHT > GATE[0] - 2) & WIDE_BOARD | (RIGHT > GATE[0] + 6)] = 0
    if keep < 1:
        layer[(RIGHT * 3 + DOWN) % 7 >= 7 * keep] = 0
    pixel.over(img, layer)


FOOT = """
.x.x.
x.x.x
.xxx.
.xxx.
"""
CLAW = """
x.x.x
.xxx.
..x..
"""


def deep_time() -> list[np.ndarray]:
    """Jen finds the hour, Kate says please. They are not a weapon. They are only very many, and it is a narrow beach."""
    out = []
    ferns = ((290, 170, 0, False), (301, 172, 2, False), (281, 171, 1, True), (330, 171, 0, False), (320, 172, 1, False), (268, 171, 2, False))
    for i in range(6):
        img = field()
        size = ((3, 40), (24, 50), (30, 53), (30, 53), (26, 51), (2, 34))[i]
        gate(img, *size, 60 - i * 95, i < 5)
        if i:
            for x, y, look, flip in ferns[:3 if i == 1 else 6]:
                fern(img, x, y, look, flip, i < 5)
        if i == 0:
            for k, (x, y) in enumerate(((292, 92), (326, 84), (288, 132), (331, 140), (302, 70), (320, 158))):
                mote(img, x, y, 2 - k % 2, "hour" if k % 2 else "memory")
        if i == 1:
            walks(img, dinos.raptor, 306, 158, 0.9, 0.55)
            walks(img, dinos.raptor, 274, 167, 1.0, 0.1)
        if i == 2:
            walks(img, dinos.longneck, 330, 156, 0.86, 0.1)
            walks(img, dinos.triceratops, 266, 166, 0.86, 0.3, glad=True)
            walks(img, dinos.raptor, 200, 154, 0.9, 0.05)
            walks(img, dinos.raptor, 178, 167, 1.0, 0.6)
        if i == 3:
            walks(img, dinos.longneck, 252, 156, 0.86, 0.45, sway=1)
            walks(img, dinos.stegosaurus, 312, 167, 0.8, 0.2)
            walks(img, dinos.triceratops, 178, 167, 0.86, 0.75, glad=True)
            walks(img, dinos.raptor, 112, 160, 0.9, 0.45)
        if i == 4:
            walks(img, dinos.longneck, 172, 156, 0.86, 0.85)
            walks(img, dinos.stegosaurus, 236, 167, 0.8, 0.7)
            walks(img, dinos.raptor, 292, 168, 0.62, 0.3)  # the smallest one had to look at a shell first
        if i == 5:
            walks(img, dinos.longneck, 112, 156, 0.86, 0.2, 0.4)
            walks(img, dinos.stegosaurus, 176, 167, 0.8, 0.2, 0.4)
            walks(img, dinos.raptor, 240, 168, 0.62, 0.8, 0.5)
            for k in range(8):
                x, y = 270 - k * 17, 158 + k % 2 * 8
                flat(img, stamp(FOOT if k % 3 else CLAW, x, y, 1, w=W, h=H) & (img[..., 3] == 0), FX["memory"][3 if k % 2 else 2])
        if 2 <= i <= 4:  # what the beach thinks of it
            spots = {2: ((186, 6), (244, 7), (292, 6)), 3: ((152, 7), (200, 6), (236, 7), (284, 6)), 4: ((140, 7), (196, 8), (222, 6), (262, 6))}[i]
            for x, r in spots:
                big_puff(img, x, LAND + 3, r)
        if 1 <= i <= 4:
            for k in range(7):
                x, y = 300 - (k * 53 + i * 31) % 190, 22 + (k * 37 + i * 17) % 96
                gold_leaf(img, x, y, k + i) if k % 3 == 0 else mote(img, x, y, k % 3, "memory")
        if i == 5:
            for k, (x, y) in enumerate(((150, 60), (184, 84), (214, 52), (246, 96), (280, 72), (300, 110), (324, 90))):
                mote(img, x, y, 2 - k % 3, "memory" if k % 2 else "hour")
        out.append(img)
    return out


EFFECTS = {"sun_and_anchor": sun_and_anchor, "deep_time": deep_time}


def main() -> None:
    for name, draw in EFFECTS.items():
        frames = draw()
        pixel.save(pixel.sheet([frames], len(frames)), f"effects/{name}.png")
        (pixel.ASSETS / f"effects/{name}.json").write_text(json.dumps({"frame": [W, H]}) + "\n")


if __name__ == "__main__":
    main()
