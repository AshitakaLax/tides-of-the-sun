"""Levi for the status screen: 96x128, as he stands on the quay at home, the anchor-hammer over his shoulders and one
fist on his hip. He wears the head of his busts."""

from __future__ import annotations

import math

import numpy as np

import make_busts_levi as levi
import palette
import pixel
import steady
from make_status import FLOOR, H, W, limb
from portrait import Easel, Mood, Part

R = palette.RAMPS
GOLD, CYAN = R["brass"], R["cyan"]
MIDDLE = (78, 33)  # of the iron
LEAN = 13  # degrees: the iron from upright; the haft falls twice as steeply

STAR = """
......4......
......3......
..43.444.34..
..344333443..
...43CCC34...
..43CDEDC32..
4343DEEDC3232
..43CEDDC32..
...33CCC32...
..332222332..
..32.222.23..
......2......
......2......
"""
LAMP = """
.444.
4CDC2
4DED2
4CDC2
.222.
"""
GRIP = """
...GGGGG...
.GGJJIIHGG.
GJJIIIIIIHG
GSSSGSSSSHG
SAaaSAaaSSG
SaasSaasSaG
SAaaSAaaSaG
SsssSsssSGG
.SSSSSSSGG.
"""
FIST = """
...6666...
.66499886.
6499888876
6498CD8876
6888CC8776
.688888776
.SaSaSaS6.
.SsSsSsS..
..S.S.S...
"""
BUCKLE = "34443\n41114\n41114\n32223"
COMPASS = """
..2222..
.24WW42.
24WWWR42
24WWRw42
24WpWw42
24pwww32
.243332.
..2222..
"""
KNEE = """
...6666....
..649986...
.64998876..
6499888877.
6498848876.
6988444876.
6988848776.
.69888776..
..688876...
...6776....
....66.....
"""


def hammer(e: Easel) -> tuple[list[np.ndarray], list[np.ndarray]]:
    """The haft, and the iron with its four flukes, the ropes and the cyan cell."""
    c, s = steady.cos(math.radians(LEAN)), steady.sin(math.radians(LEAN))
    hc, hs = steady.cos(math.radians(2 * LEAN)), steady.sin(math.radians(2 * LEAN))

    def at(u: float, v: float, *corner: int) -> tuple:
        """`u` across the iron, `v` down along it."""
        return (MIDDLE[0] + u * c + v * s, MIDDLE[1] - u * s + v * c, *corner)

    def back(u: float) -> tuple[float, float]:
        """`u` along the haft, away from the iron."""
        return MIDDLE[0] - u * hc, MIDDLE[1] + u * hs

    haft = Part(e, "wood", e.limb_mask([back(8), back(80)], [5, 5])).rim(3, 0, -1).rim(1, 0, 1).rim(1, 0, 2)
    wrap = Part(e, "leather", e.limb_mask([back(52), back(76)], [5.6, 5.6])).rim(3, 0, -1).rim(1, 0, 1)
    for u in range(52, 78, 3):
        x, y = back(u)
        wrap.pen(0, (x - 1, y - 3), (x + 1.4, y + 3))
    collar = Part(e, "dark_brass", e.limb_mask([back(8), back(17)], [7.4, 6.6])).rim(3, 0, -1).rim(1, 0, 1).rim(1, 0, 2)
    for u in (11, 14):
        x, y = back(u)
        collar.fill(e.pen((x - 0.6, y - 1.8), (x + 0.6, y + 1.8)), CYAN[3])
    x, y = back(80)
    ring = Part(e, "anchor_iron", e.limb_mask([(x, y)], [9])).rim(3, -1, 0).rim(3, 0, -1).rim(1, 1, 0).rim(1, 0, 1)
    ring.img[pixel.disc(W, H, x, y, 2)] = 0
    knot = Part(e, "canvas", e.limb_mask([(x - 0.6, y + 4), (x + 0.4, y + 10)], [2.6, 2.6])).rim(1, 1, 0)
    tuft = e.part("canvas", (x - 1, y + 9), (x + 1.6, y + 9), (x + 3, y + 17, 0), (x - 2.4, y + 17, 0))
    tuft.pen(1, (x + 0.6, y + 11), (x + 0.8, y + 17)).pen(3, (x - 1, y + 11), (x - 1.4, y + 17)).pen(1, (x - 2, y + 10), (x + 2, y + 10))
    shaft = [haft.layer(), wrap.layer(), tuft.layer(), knot.layer(), ring.layer()]

    point = e.part("dark_brass", at(6, -5), at(10, -5), at(11, -2), at(15.6, 0, 0), at(11, 2), at(10, 5), at(6, 5)).rim(3, 0, -1).rim(1, 0, 1)
    block = e.part("anchor_iron", at(-7.6, -15, 0), at(7.6, -15, 0), at(7.6, 15, 0), at(-7.6, 15, 0))
    block.blob(3, at(-7.6, -15, 0), at(-5.4, -15, 0), at(-5.4, 15, 0), at(-7.6, 15, 0)).blob(1, at(4.4, -15, 0), at(7.6, -15, 0), at(7.6, 15, 0), at(4.4, 15, 0))
    head = [point.layer(), block.layer()]
    for side in (-1, 1):
        top, low = side * 22, side * 13.6
        for tip in (-1, 1):  # a claw on either side of the block
            claw = e.part("anchor_iron", at(tip * 6, low, 0), at(tip * 10, side * 13), at(tip * 14.4, side * 6, 0), at(tip * 15, side * 14, 0), at(tip * 11, side * 19.6, 0), at(tip * 6, top, 0))
            claw.fill(claw.mask, 2 if tip < 0 else 1)
            if tip < 0:
                claw.blob(3, at(-14.6, side * 6, 0), at(-15.4, side * 14, 0), at(-11.4, side * 20, 0), at(-9.8, side * 18, 0), at(-12.8, side * 13.4, 0))
            else:
                claw.blob(2, at(6, top, 0), at(11, side * 19.6, 0), at(12.4, side * 17, 0), at(6, side * 18, 0))
            head.append(claw.layer())
        cap = e.part("anchor_iron", at(-7.6, low, 0), at(7.6, low, 0), at(7.6, top, 0), at(-7.6, top, 0))
        cap.blob(3, at(-7.6, side * 14, 0), at(-5.4, side * 14, 0), at(-5.4, top, 0), at(-7.6, top, 0)).blob(1, at(4.4, low, 0), at(7.6, low, 0), at(7.6, top, 0), at(4.4, top, 0))
        if side < 0:
            cap.blob(3, at(-7.6, top, 0), at(5, top, 0), at(3.6, -19.8, 0), at(-7.6, -19.8, 0)).pen(4, at(-6.4, -21.4), at(-1, -21.4))
        for u in (-2.6, 2.4):
            x, y = at(u, side * 17.2)
            cap.pen(3, (x, y), (x + 0.4, y)).pen(0, (x + 1, y + 1), (x + 1.4, y + 1))
        head.append(cap.layer())
        turn = Part(e, "canvas", e.limb_mask([at(-8, side * 11 - 1), at(8, side * 11 + 1)], [3.6, 3.6])).rim(3, 0, -1).rim(1, 0, 1)
        for u in (-6, -3, 0, 3, 6):
            turn.pen(1, at(u, side * 11 - 2.4), at(u + 1.6, side * 11 + 2.4))
        head.append(turn.layer())
    return shaft, [*head, collar.layer(), e.stamp(STAR, MIDDLE[0] - 6, MIDDLE[1] - 6, True)]


def skirt(e: Easel, *points: tuple) -> Part:
    """One of the two long tails of his coat, edged with gold."""
    p = e.part("royal_blue", *points)
    edge = p.mask & (np.arange(H)[:, None] > 96) & (~pixel.shift(p.mask, 0, -1) | ~pixel.shift(p.mask, 1, 0) | ~pixel.shift(p.mask, -1, 0))
    return p.fill(edge, GOLD[2]).fill(pixel.shift(edge, 0, -1) & (np.arange(W) % 2 == 0), GOLD[3])


def leg(e: Easel, hip: float, knee: float, ankle: float) -> list[np.ndarray]:
    """Navy trousers in high boots of dark leather, with a plate on the knee and another on the instep."""
    f = FLOOR
    thigh = limb(e, "prince_slops", [(hip, 91), ((hip + knee) / 2, 98), (knee, 107)], [13, 12, 10], 3)
    thigh.strand(3, 2, (hip - 4, 94), (knee - 2.6, 100), (knee - 3, 106))
    boot = limb(e, "sea_boot", [(knee + (hip - knee) * 0.2, 106), (knee, 110), (ankle, 119)], [11.6, 10.4, 9], 3)
    top = Part(e, "leather", e.limb_mask([(knee - 4.6, 104.6), (knee + 5.8, 105.4)], [2.6, 2.6])).rim(1, 0, 1).rim(3, 0, -1)
    foot = e.part("leather", (ankle - 4.4, f - 8), (ankle + 4.4, f - 8), (ankle + 5.4, f - 4), (ankle + 5.6, f, 0), (ankle - 9, f, 0), (ankle - 9.6, f - 3), (ankle - 7, f - 5.6))
    foot.rim(1, 1, 0).rim(1, 2, 0).strand(3, 2, (ankle - 8, f - 3), (ankle - 5, f - 5), (ankle, f - 6))
    foot.fill(foot.mask & (np.arange(H)[:, None] >= f - 1), 0)
    plate = e.part("dark_brass", (ankle - 4.6, f - 11), (ankle + 4, f - 11, 0), (ankle + 3, f - 6), (ankle - 2, f - 4.4), (ankle - 5.4, f - 6)).rim(3, -1, 0).rim(3, 0, -1).rim(1, 1, 0)
    strap = Part(e, "leather", e.limb_mask([(ankle - 4.6, 115.4), (ankle + 5, 116)], [2.2, 2.2])).rim(1, 0, 1)
    return [thigh.layer(), boot.layer(), top.layer(), foot.layer(), plate.layer(), strap.layer(), e.stamp(KNEE, knee - 6, 104)]


def chest(e: Easel) -> list[np.ndarray]:
    """Shirt, open at the neck, the blue coat over it, and the strap with the compass star."""
    shirt = e.part("cream", (33, 58, 0), (57, 58, 0), (56, 74), (56, 88), (59, 99, 0), (51, 95), (45, 101, 0), (39, 95), (31, 99, 0), (33, 86), (32, 72))
    shirt.strand(1, 3, (53, 66), (51, 78), (52, 92)).strand(1, 1.6, (37, 90), (38, 94), (35, 98)).pen(1, (45, 78), (45, 99))
    hem = e.dots([(x, y, GOLD[3]) for x, y in ((33, 97), (34, 96), (35, 96), (43, 98), (44, 99), (45, 99), (46, 99), (47, 98), (56, 96), (57, 97))])
    neck = e.part("skin_sun", (37, 46, 0), (37, 56), (33, 60, 0), (38, 68), (44, 77, 0), (50, 68), (55, 58, 0), (52, 54), (52, 46, 0))
    neck.blob(1, (35, 50, 0), (38, 58), (45, 61), (55, 60, 0), (55, 46, 0)).strand(1, 1.8, (44, 65), (44.6, 70), (44, 76)).pen(1, (38, 66), (41, 69), (44, 69.6)).pen(3, (37, 63), (40, 65.4))
    far_flap = e.part("cream", (36, 53, 0), (31, 57), (34, 64), (43, 77, 0), (40, 66))
    far_flap.fill(far_flap.mask, 3).rim(1, 1, 0)
    near_flap = e.part("cream", (52, 52, 0), (57, 57), (53, 66), (44.6, 77, 0), (49, 65)).rim(1, 1, 0)
    far = e.part("royal_blue", (34, 56, 0), (27, 60), (27.4, 73), (31, 88, 0), (40, 89, 0), (38, 76), (35, 66)).rim(GOLD[3], 1, 0).rim(GOLD[2], 2, 0)
    far.strand(3, 2.4, (29, 62), (29, 72), (32, 85))
    near = e.part("royal_blue", (54, 53, 0), (62, 59), (62, 74), (59, 89, 0), (50, 89, 0), (51, 76), (55, 66)).rim(GOLD[3], -1, 0).rim(GOLD[2], -2, 0)
    near.strand(1, 6, (63, 64), (61, 76), (58, 90))
    for y in (70, 75, 80, 85):  # golden scrolls
        x = 33.4 + (y - 69) * 0.12
        far.pen(GOLD[2], (x - 1.6, y + 1.2), (x, y - 1.4), (x + 1.4, y + 0.6))
        near.pen(GOLD[2], (54.4, y + 1.2), (56, y - 1.4), (57.4, y + 0.6))
    stand = e.part("royal_blue", (52, 45, 0), (58.6, 46, 0), (60, 53), (57, 62), (52.6, 69, 0), (54, 60), (53, 52)).rim(GOLD[3], -1, 0).rim(GOLD[3], 0, -1).strand(1, 2, (59, 50), (58, 58), (54.6, 66))
    strap = limb(e, "leather", [(60, 62), (46, 77), (30, 88)], [4.4, 4.4, 4.4], 1)
    return [shirt.layer(), *(e.stamp("3442443\n1221221", 42, y) for y in (76, 80, 84)), hem, neck.layer(), far_flap.layer(), near_flap.layer(),
            far.layer(), near.layer(), stand.layer(), strap.layer(), e.stamp("344\n4.4\n4.4\n322", 39, 79, True)]


def waist(e: Easel) -> list[np.ndarray]:
    """A sash that blows to the side, two belts, a rope with a tassel, a compass and three charms from the sea."""
    tail = e.part("teal", (33, 87, 0), (38, 92), (31, 100), (24, 103), (17, 112), (9, 110.6, 0), (12, 104), (6.6, 104.6, 0), (14, 97), (24, 94))
    tail.strand(3, 2.4, (32, 91), (24, 97), (13, 104)).strand(1, 2.6, (34, 95), (25, 101), (15, 111))
    tail.pen(GOLD[3], (7.6, 103), (11.4, 104), (10.6, 109)).pen(GOLD[2], (9.6, 102), (13.4, 104.6), (12.6, 110))
    sash = Part(e, "teal", e.limb_mask([(31, 85.4), (45, 88), (60, 85)], [5.4, 6, 5.4])).rim(3, 0, -1).rim(1, 0, 1)
    sash.pen(1, (31, 86), (45, 88.6), (60, 86)).pen(3, (34, 84.4), (42, 86), (50, 86))
    belt = Part(e, "leather", e.limb_mask([(31, 90), (45, 93), (60, 89.6)], [4.4, 4.4, 4.4])).rim(3, 0, -1).rim(1, 0, 1)
    cord = Part(e, "canvas", e.limb_mask([(34.4, 90), (35.6, 94), (35, 99)], [1.8, 1.8, 1.8]))
    tuft = e.part("canvas", (33.8, 98), (36.4, 98), (37.4, 104.6, 0), (32.8, 104.6, 0)).pen(1, (35.4, 100), (35.8, 104)).pen(3, (34, 100), (33.6, 104)).pen(1, (33, 99), (37, 99))
    pouch = e.part("leather", (59, 95), (68, 94), (69.4, 103), (61, 105)).rim(1, 1, 0).rim(1, 0, 1).rim(3, 0, -1)
    charms = e.dots([(59, 105, GOLD[2]), (59, 106, CYAN[3]), (59, 107, CYAN[2]), (62, 106, GOLD[2]), (62, 107, GOLD[2]), (62, 108, GOLD[4]), (62, 109, GOLD[3]), (61, 108, GOLD[2]), (63, 108, GOLD[2]),
                     (66, 105, GOLD[2]), (66, 106, CYAN[4]), (66, 107, CYAN[2])])
    return [tail.layer(), belt.layer(), sash.layer(), cord.layer(), tuft.layer(), e.stamp(BUCKLE, 41, 91, True), pouch.layer(), e.stamp(COMPASS, 60, 97, True), charms]


def right_arm(e: Easel, shaft: list[np.ndarray]) -> list[np.ndarray]:
    """His right hand on the haft, as high as his shoulder; here the haft lies in front of him."""
    sleeve = limb(e, "cream", [(30, 62), (22, 72)], [12, 11.4], 2)
    sleeve.strand(1, 1.8, (18, 71), (22, 75), (27, 74))
    pad = e.part("leather", (34, 55.4, 0), (26, 57), (22, 62), (24, 67.4), (31, 65), (35, 60, 0)).rim(3, 0, -1).rim(3, -1, 0).rim(1, 0, 1).pen(1, (24, 63.4), (29, 62.4), (34, 58))
    arm = limb(e, "skin_sun", [(24, 71), (21, 80), (16.6, 86)], [10, 11, 9.6], 2)
    arm.strand(3, 2.6, (20, 73), (17.4, 79), (14.4, 83.6)).strand(1, 2, (24, 78), (21, 82), (19.6, 87))
    fore = limb(e, "sea_boot", [(14, 80), (14.6, 74), (17, 67)], [8.6, 8.4, 7.4], 2)
    for y in (71, 77):
        fore.pen(R["leather"][2], (9, y), (14, y + 1), (21, y)).pen(0, (9, y + 1), (14, y + 2), (21, y + 1))

    front = []
    for piece in shaft:
        piece = piece.copy()
        piece[:, 32:] = 0
        front.append(piece)
    return [arm.layer(), sleeve.layer(), pad.layer(), fore.layer(), e.dots([(13, 78, GOLD[3]), (14, 78, GOLD[2]), (14, 72, GOLD[3])]), *front, e.stamp(GRIP, 12.6, 60)]


def left_arm(e: Easel) -> list[np.ndarray]:
    """His left: bronze over the shoulder, bare above the elbow, then the gauntlet with its lights, fist on hip."""
    arm = limb(e, "skin_sun", [(65, 70), (73.4, 82)], [10, 9.6], 3)
    fore = limb(e, "dark_brass", [(74, 83), (69, 89), (62.6, 92.6)], [10.4, 9.4, 7.4], 2)
    fore.pen(0, (69, 82.6), (72.6, 86), (76.6, 90)).pen(3, (68, 83.6), (71.6, 87), (75.6, 91)).pen(0, (64.6, 87), (67.4, 91), (69, 96))
    cuff = Part(e, "dark_brass", e.limb_mask([(69.6, 78.6), (78, 80)], [4, 4])).rim(3, 0, -1).rim(1, 0, 1)
    layers = [arm.layer(), fore.layer(), cuff.layer(), e.stamp(FIST, 54, 88), e.stamp(LAMP, 72, 82, True), e.stamp(LAMP, 65, 87, True)]
    lames = (((62, 70), (73, 70), (75.4, 78, 0), (65, 78.6, 0)), ((60, 64), (71, 63), (74.6, 72), (62.6, 74.4)), ((55.4, 60), (60, 55), (68, 55), (73.6, 63), (71, 68.6), (60, 69)))
    for points in lames:
        lame = e.part("dark_brass", *points).rim(1, 1, 0).rim(1, 2, 0).rim(1, 0, 1).rim(3, -1, 0)
        low = lame.mask & ~pixel.shift(lame.mask, 0, -1)
        lame.fill(pixel.shift(low, 0, -1), GOLD[3])
        layers.append(lame.layer())
    lame.strand(3, 3, (57, 60), (61, 57), (68, 57.4)).strand(4, 1.4, (59, 58.6), (62, 57), (66, 57)).pen(GOLD[3], (61, 65), (63, 61.6), (66, 62), (65.4, 64.6))
    return [*layers[:-1], lame.layer(), e.stamp(levi.MEDAL, 52, 61, True)]


def draw_levi() -> np.ndarray:
    e = Easel(W, H, levi.INK)
    shaft, iron = hammer(e)
    # The coat falls open behind his legs.
    left = skirt(e, (30, 84, 0), (43, 86, 0), (41, 102), (34, 112, 0), (27, 115), (20, 121, 0), (14.6, 114, 0), (23, 101))
    left.strand(1, 4, (38, 90), (35, 102), (29, 116)).strand(3, 2, (30, 90), (26, 102), (22, 112))
    right = skirt(e, (45, 86, 0), (59, 83, 0), (68, 97), (79, 114, 0), (73, 121, 0), (65, 115), (57, 112, 0), (50, 101))
    right.strand(1, 5, (55, 88), (61, 101), (68, 117)).strand(3, 2, (59, 88), (66, 99), (75, 113))
    body = [left.layer(), right.layer(), *leg(e, 37.4, 34, 33), *leg(e, 50, 54, 55.4), *chest(e), *waist(e), *right_arm(e, shaft), *left_arm(e)]
    # The head of the busts, with its best grin.
    e.pose(3, 7, 1, (34, 50))
    skull = levi.head(e)
    face = levi.LOOK.draw(e, Mood("bright", "cocked", "grin")) + [e.stamp(levi.NOSE, 19.6, 32)]
    return pixel.stack([*shaft, *iron, skull[0], *body, *skull[1:4], *face, *skull[4:]], palette.LINE_OF)


def main() -> None:
    pixel.save(draw_levi(), "characters/levi/status.png")


if __name__ == "__main__":
    main()
