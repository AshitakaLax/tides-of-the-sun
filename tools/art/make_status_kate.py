"""Kate for the status screen: 96x128, both arms in the air, as on the portrait. She wears the head of her busts.

Biscuit, the baby raptor, came along with his mango.
"""

from __future__ import annotations

import numpy as np

import make_busts_kate as kate
import palette
import pixel
from make_status import FLOOR, H, W, limb
from portrait import Easel, Mood, Part

R = palette.RAMPS
AMBER, BRASS, TEAL, STONE = R["amber_glow"], R["brass"], R["raptor"], R["cargo"]
LEAF = {"y": AMBER[1], "z": AMBER[2], "Z": AMBER[3], "!": AMBER[4]}
COPPER = {"y": R["copper"][1], "z": R["copper"][2], "Z": R["copper"][3], "!": R["copper"][4], "s": BRASS[1], "g": BRASS[2], "G": BRASS[3]}

BISCUIT = """
................N..N........
..............N.nNNNNNN.....
.............NnNNNNNNNNNn...
..............nnNWWNNNNNnno.
............NnnnNWXNNNnnnnno
.............onnnXXnnnttt.o.
............NonnnnnnuRRpPm..
.............onnnuuuRRpPPmM.
............NonnnuuuRKppmmM.
.NN..........onnuuuuttmmMM..
nnNN........NonnuuuuuuuMM...
.onnNN.......onnuuuuuuu.....
...onnNN....Nonnuuu.........
....oonnNNNNNnnnuuuu........
......onnnnNNnnnnuuuo.......
........onnnnNnnnnuuonn.....
.........oonnnnnnnuuo.nn....
...........onnnnnuuuo.onn...
...........onnnnnouo....n.n.
...........onnnnno..........
............oonnnn..........
..............oonnn.........
................onn.........
...............onn..........
..............onnn..........
.............NnnnNn.........
"""
# Her far hand from the front around the crystal, and the near one wide open.
FIST = """
..SSSS...
.SAAaaS..
SAaSaaaS.
SaaaSaaaS
SAaSaaafS
.SaaaSafS
.SSafffS.
..777776.
.7888876.
.7988876.
"""
FOCUS = """
.....!..
....!ZZ.
...!!ZZz
...!ZZzz
..!!ZZzz
..!ZZZzy
.!!ZZzzy
.!ZZZzy.
.!ZZzzy.
.ZZzzy..
.Zzzy...
..zy....
"""
PALM = """
........SS.....
...SS..SAaS....
..SAaS.SAaS.SS.
..SAaS.SAaSSAaS
...SAaSSAaSSAaS
SS.SAaSSaaSaaS.
SAaSSaaaaaaaaS.
.SAaSaaaaaaafS.
..SaaaaaaaafS..
...S9988888f6..
...6998888876..
....698888776..
.....69888776..
......7777776..
"""
CRYSTAL = """
...7...
...7...
..676..
..!Zz..
.!ZZzz.
!ZZZzzy
!ZZzzzy
!ZZzzyy
.ZZzzy.
.Zzzyy.
..zzy..
...y...
"""
FLASK = """
...sGgs....
...sggs....
..zZZzy....
.zZ!Zzzy...
GGGGGgggs..
zZ!Zzzzyy..
zZ!Zzzzyy..
zZZzzzzyy..
zZZzzzzyy..
ggGggggss..
zZzzzzyyy..
.zzzzyyy...
"""
SPYGLASS = """
.777......
78887.....
.79887....
..GGg87...
...Ggg87..
...79887..
....GGGgs.
....GWWUg.
.....gUUs.
......ss..
"""
POCKET = """
.HHHHHHHHH
HOoooooooH
HoOooooohH
HHhhghhhHH
HooHGHoohH
HOoooooohH
HOoooooohH
HhhhhhhhhH
.HHHHHHHH.
"""
KNEE = """
.vXXXv.
vXxxxxv
XxxxxxV
Xxxxxxv
vxxxxVv
.vvvvv.
"""
TOGGLE = "GGg\n.ss"
LIP = "GGGGGG\ngggggs"


def hair(e: Easel) -> np.ndarray:
    """Her hair behind her: down to the belt, and never in one direction."""
    p = e.part("hair_gold", (30, 4), (19, 6), (10, 13), (7, 22), (4, 29), (6, 35), (3, 41), (5, 47), (1.6, 52), (4, 57), (0, 63, 0), (7, 62), (6, 69, 0), (13, 66), (16, 72, 0), (30, 60), (44, 72, 0), (49, 65), (55, 70, 0), (55, 62), (60, 62, 0), (56, 55), (59, 48),
               (55, 42), (58, 35), (55, 27), (55, 19), (50, 11), (42, 5))
    p.blob(1, (14, 40), (12, 50), (15, 60), (18, 74), (44, 74), (47, 60), (46, 44), (30, 34))
    for width, *path in ((2.2, (6, 31), (8, 37), (5, 44), (7, 51), (4, 58)), (2.2, (55, 30), (53, 38), (56, 46), (53, 55), (55, 64)), (1.8, (9, 50), (8, 58), (11, 64))):
        p.strand(1, width, *path)
    for width, *path in ((2.2, (8, 23), (6, 29), (8, 36), (5, 42), (6, 50), (3, 57)), (2, (54, 21), (56, 28), (54, 34)), (2, (55, 40), (57, 47), (54, 54), (57, 60)), (1.6, (12, 54), (11, 61), (14, 68))):
        p.strand(3, width, *path)
    return p.layer()


def pack(e: Easel) -> list[np.ndarray]:
    """The famous pack: map, flask, spyglass, and two crystals that swing."""
    body = e.part("backpack", (56, 74), (64, 71), (77, 71), (82, 76), (83, 88), (82, 102), (77, 107), (62, 107), (56, 102)).rim(3, -1, 0).rim(1, 1, 0).rim(1, 2, 0).rim(1, 0, 1)
    flap = e.part("backpack", (56, 73), (64, 69.4), (78, 69.6), (84, 75), (84, 83, 0), (70, 86), (56, 84, 0)).rim(3, 0, -1).rim(1, 0, 1).rim(1, 1, 0)
    flap.pen(R["tan_cuff"][2], (57, 83), (70, 85), (83.6, 82))
    tube = e.part("sweater", (62, 62, 0), (80, 57.6, 0), (84, 60), (85, 65), (82.4, 68), (64, 72, 0)).rim(1, 0, 1).rim(3, 0, -1)
    tube.pen(kate.INK["o"], (70, 63), (73, 66), (76, 62))
    layers = [tube.layer(), e.stamp(kate.ROLL, 76, 56.6), body.layer(), flap.layer(), e.stamp(kate.BUCKLE, 74, 82, True)]
    layers += [e.stamp(SPYGLASS, 82, 86, True, COPPER | {"U": "#5fb0d8"}), e.stamp(FLASK, 74, 88, True, COPPER)]
    return layers + [e.stamp(CRYSTAL, 75, 101, True, LEAF), e.stamp(CRYSTAL, 83, 97, True, LEAF)]


def boot(e: Easel, x: float, top: float, tip: float = 9) -> list[np.ndarray]:
    """A scuffed boot that points left, with crossed laces and a brass toe. `x` is the middle of the ankle."""
    f = FLOOR
    shaft = e.part("hiking_boot", (x - 4, top), (x + 4, top), (x + 4, f - 6), (x + 5, f, 0), (x - tip, f, 0), (x - tip - 0.6, f - 3.4), (x - tip + 3, f - 6.6), (x - 4, f - 8))
    shaft.rim(1, 1, 0).rim(1, 2, 0).rim(3, -1, 0)
    toe = e.blob((x - tip - 2, f - 1.4, 0), (x - tip - 1, f - 8), (x - tip + 4, f - 7.4), (x - tip + 5.6, f - 4), (x - tip + 5.6, f - 1.4, 0))
    shaft.fill(toe, BRASS[2]).fill(toe & ~pixel.shift(toe, -1, 0), BRASS[1])
    shaft.strand(BRASS[3], 2, (x - tip + 0.4, f - 3), (x - tip + 2, f - 5.4), (x - tip + 5, f - 5.6))
    shaft.fill(shaft.mask & (np.arange(e.h)[:, None] >= f - 1), 0)
    for i in range(3):
        y = top + 3 + i * 2
        shaft.pen(R["canvas"][3], (x - 3, y + 1), (x - 0.4, y))
    return [shaft.layer()]


def legs(e: Easel) -> list[np.ndarray]:
    far = limb(e, "cargo", [(47.6, 98), (43.6, 106), (42, 113)], [11.4, 11, 10])
    near = limb(e, "cargo", [(58, 98), (62, 106), (63.6, 113)], [11.4, 11, 10])
    far.fill(e.pen((40, 100.6), (45, 103.6), (50, 104)), R["leather"][1]).fill(e.pen((40, 99.6), (45, 102.6), (50, 103)), R["leather"][2])
    for leg, x in ((far, 42), (near, 63.6)):
        leg.strand(1, 2, (x - 4, 114), (x, 116), (x + 4, 114))
        leg.strand(3, 1.6, (x - 4, 111), (x - 2, 113), (x + 1, 113))
    bag = e.part("cargo", (66, 98, 0), (71, 99, 0), (71, 107, 0), (65.6, 107, 0)).rim(3, 0, -1).rim(1, 1, 0)
    return [*boot(e, 42, 112), *boot(e, 64, 112), far.layer(), near.layer(), bag.layer(), e.stamp(KNEE, 38, 105.4), e.stamp(KNEE, 59, 105.4)]


def jumper(e: Easel) -> list[np.ndarray]:
    """Cream wool with little footprints, two belts and a pouch."""
    p = e.part("sweater", (45, 71, 0), (60, 70, 0), (62, 84), (61, 96, 0), (44, 96, 0), (43, 84))
    p.strand(1, 3, (60, 76), (60, 84), (59, 95))
    p.strand(1, 1.4, (46, 88), (51, 91), (57, 90))
    p.strand(3, 2, (46.6, 74), (46, 82), (46.6, 90))
    belt = Part(e, "leather", e.limb_mask([(43.4, 94), (52, 95.4), (62, 94.4)], [4.2, 4.2, 4.2])).rim(3, 0, -1).rim(1, 0, 1)
    low = Part(e, "leather", e.limb_mask([(41, 99), (52, 98.6), (60, 96)], [3, 3, 3]), 1).rim(2, 0, -1)
    pouch = e.part("leather", (37.6, 95, 0), (43.6, 95.6, 0), (43.4, 103), (37, 102.4)).rim(1, 1, 0).rim(1, 0, 1).rim(3, 0, -1)
    prints = "o.o\no.o\n.o."
    return [p.layer(), e.stamp(prints, 45, 84), e.stamp(prints, 55, 87), e.stamp(prints, 47, 90), e.stamp(prints, 55, 78), low.layer(), belt.layer(), e.stamp("GGGG\nG66g\nG66g\nggss", 49, 93, True, COPPER), pouch.layer()]


def coat(e: Easel) -> list[np.ndarray]:
    """The orange coat hangs open: ribbed hem, tan collar, and pockets for everything."""
    ink = {"H": R["coat"][0], "h": R["coat"][1], "o": R["coat"][2], "O": R["coat"][3], "G": BRASS[3], "g": BRASS[2], "s": BRASS[1]}
    left = e.part("coat", (47, 69, 0), (39, 70), (35.6, 76), (35, 88), (31, 101, 0), (41.6, 104, 0), (44, 92), (45.4, 80))
    left.strand(3, 2.4, (39, 74), (37, 84), (34, 98))
    left.strand(1, 2, (43, 80), (41.4, 92), (38, 102))
    right = e.part("coat", (58, 68, 0), (66, 69), (69.6, 75), (71, 88), (74.6, 101, 0), (61.6, 105, 0), (61, 92), (59.6, 80))
    right.strand(1, 3.4, (69, 78), (70, 90), (72.6, 101))
    right.strand(3, 1.8, (61.6, 76), (62.4, 90), (63, 101))
    for p, a, b in ((left, (31, 100.4), (41.6, 103.4)), (right, (61.6, 104.4), (74.6, 100.4))):
        for k in range(4):
            p.pen(1 if k else 0, (a[0], a[1] - k), (b[0], b[1] - k))
    layers = [left.layer(), right.layer(), e.stamp(POCKET, 63, 88, False, ink), e.stamp("HHHHH\nHOooH\nHhGhH\nHoooH\n.HHH.", 36, 84, False, ink)]
    layers += [e.stamp(TOGGLE, 59, y, True, COPPER) for y in (80, 86)]
    for x, side in ((39, -1), (64, 1)):
        strap = e.part("leather", (x - 2, 69, 0), (x + 2.4, 68.6, 0), (x + 2.6 + side, 78), (x + 2.2 + side, 85, 0), (x - 2 + side, 85, 0), (x - 2, 77)).rim(3, -1, 0).rim(1, 1, 0)
        layers += [strap.layer(), e.stamp(kate.BUCKLE, x - 2 + side, 76.4)]
    neck = e.part("sweater", (46, 62), (45.4, 67), (47, 71), (50, 73), (55, 73), (59, 70), (60.4, 65), (60, 60))
    neck.fill(neck.mask & e.blob((45, 68, 0), (52, 70.6), (61, 66.6, 0), (62, 76, 0), (43, 76, 0)), 3)
    for x in (48.4, 51.4, 54.4, 57.4):
        neck.strand(1, 1.2, (x, 68), (x + 0.4, 70), (x + 0.4, 73))
    lapel_l = e.part("tan_cuff", (46, 65.6, 0), (42.6, 67.4), (38, 72.6, 0), (41, 76, 0), (40.6, 78.4, 0), (45, 86, 0), (46.4, 79), (47, 72))
    lapel_l.strand(3, 1.8, (44.6, 68), (41, 72), (43, 78))
    lapel_r = e.part("tan_cuff", (60, 64, 0), (63.6, 66), (68, 71.4, 0), (64, 75.6, 0), (65, 78, 0), (60, 86, 0), (58.6, 79), (58.6, 71))
    lapel_r.strand(1, 2.4, (67, 71), (63, 77), (60.6, 84))
    lapel_r.strand(3, 1.6, (61, 66), (62.6, 70.6), (60.4, 77))
    cord = pixel.new(e.w, e.h)
    pixel.paint(cord, e.pen((46, 71), (48, 74.4), (51, 77)) | e.pen((59, 70), (57, 74), (54, 77)), R["leather"][1])
    return layers + [neck.layer(), lapel_l.layer(), lapel_r.layer(), e.layer(cord, False), e.stamp(kate.TOOTH, 50, 76.6)]


def arms(e: Easel) -> list[np.ndarray]:
    """Up! The far fist holds the crystal, the near hand waves at everybody."""
    layers = []
    for shoulder, elbow, turn, wrist, ramp in (((40, 74), (25, 68), (22.4, 63), (17, 51), 0), ((65, 73), (79, 66), (81.6, 60.6), (85.4, 49), 1)):
        forearm = limb(e, "skin", [elbow, turn, wrist], [7, 6.6, 5.6])
        sleeve = limb(e, "coat", [shoulder, elbow], [11, 10])
        cuff = limb(e, "tan_cuff", [(elbow[0] * 0.8 + turn[0] * 0.2, elbow[1] * 0.8 + turn[1] * 0.2), (elbow[0] * -0.1 + turn[0] * 1.1, elbow[1] * -0.1 + turn[1] * 1.1)], [10.6, 10.4])
        cuff.pen(1, (elbow[0] - 5, elbow[1] - 1), (elbow[0], elbow[1] + 1), (elbow[0] + 5, elbow[1] - 1))
        layers += [forearm.layer(), sleeve.layer(), cuff.layer(), e.stamp("45\n34", cuff_button(elbow, ramp)[0], elbow[1] - 2)]
    loop = pixel.new(e.w, e.h)
    pixel.paint(loop, e.pen((13, 50), (7, 55), (5, 63), (8, 67), (10.6, 62), (12, 54), (15, 50)), R["leather"][2])
    layers += [e.stamp(FOCUS, 11, 33, True, LEAF), e.layer(loop), e.stamp(FIST, 11, 43), e.stamp(PALM, 79, 36)]
    return layers


def cuff_button(elbow: tuple[float, float], near: int) -> tuple[float, float]:
    return elbow[0] + (2 if near else -4), elbow[1]


def swirl(e: Easel, *points: tuple) -> np.ndarray:
    """Gold-orange light: orange at the edge, almost white in the middle, thin at both ends."""
    img = pixel.new(e.w, e.h)
    for width, tone in ((3.6, 2), (2.2, 3), (1.1, 4)):
        pixel.paint(img, e.strand(width, *points), AMBER[tone])
    return img


def draw_kate() -> np.ndarray:
    e = Easel(W, H, kate.INK | {"v": R["tan_cuff"][1], "x": R["umber"][3], "X": R["canvas"][2], "V": R["umber"][2]})
    mood = Mood("joy", "high", "laugh", bow=-7, extras=())

    def turn(share: float = 1) -> None:
        e.pose(-mood.bow * share, 20, 20, (33, 50))

    behind = swirl(e, (15, 40), (4, 46), (2.6, 62), (12, 78), (30, 86), (50, 84))
    pixel.over(behind, swirl(e, (50, 84), (76, 84), (92, 78), (94, 66)))
    layers = pack(e)
    turn(0.6)
    layers.append(hair(e))
    e.pose()
    layers += legs(e) + jumper(e) + coat(e) + arms(e)
    turn()
    cheeks = [e.stamp(*mark) for name in ("blush", "freckles") for mark in kate.EXTRAS[name]]
    layers += kate.head(e) + cheeks + [e.stamp(kate.NOSE, 21, 36.6)] + kate.LOOK.draw(e, mood) + kate.goggles(e)
    e.pose()
    coat_of = {"N": TEAL[3], "n": TEAL[2], "o": TEAL[1], "u": R["sweater"][2], "W": AMBER[3], "X": "#1c2f2c", "R": R["coral_pink"][2], "K": R["coral_pink"][0], "t": "#fff6ea",
               "p": R["coral_gold"][3], "P": "#ffffff", "m": R["coral_gold"][2], "M": R["coat"][2]}
    layers.append(e.stamp(BISCUIT, 2, 101, True, coat_of))
    out = behind
    pixel.over(out, pixel.stack(layers, palette.LINE_OF))
    pixel.over(out, swirl(e, (91, 104), (86, 112), (70, 117), (50, 116), (34, 121), (30, 127)))
    for x, y in ((8, 28), (27, 34), (74, 22), (92, 30), (5, 84), (90, 116), (24, 92)):
        pixel.over(out, e.dots([(x + dx, y + dy, AMBER[3]) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))] + [(x, y, "#ffffff")]))
    return out


def main() -> None:
    pixel.save(draw_kate(), "characters/kate/status.png")


if __name__ == "__main__":
    main()
