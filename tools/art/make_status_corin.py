"""Corin for the status screen: 96x128, his whole harbor look, both hooks drawn. He wears the head of his busts."""

from __future__ import annotations

import math

import numpy as np

import make_busts_corin as corin
import palette
import pixel
import steady
from make_status import FLOOR, H, W, boot, limb
from portrait import Easel, Mood, Part

R = palette.RAMPS

FIST = """
..66666...
.6998886..
699a88886.
6AAa888876
6666888876
6AAa888776
6666888776
6AAa88776.
.666666...
"""
KNIVES = """
.44...44..
.33...33..
122..122..
.88...88..
.88...88..
1331.1331.
.666..666.
.6876.6876
.6876.6876
.6876.6876
..676..676
..676..676
...66...66
"""
COMPASS = """
...44....
..4DDC3..
.4DD6DC3.
.4D6DDC2.
.3xDDCC2.
..3CCC2..
...222...
"""
CHAIN = """
......4
.....2.
....44.
....2..
...44..
...2...
"""
CLASP = "143341\n.1221."
BUCKLE = "3443\n4114\n4114\n3223"


def cutlass(e: Easel, hand: tuple[float, float], turn: float, side: int, size: float) -> list[np.ndarray]:
    """A curved blade of plain steel with a hook on its back. `turn` is where it points, in degrees clockwise
    from straight up, and `side` which way the edge bends."""
    c, s = steady.cos(math.radians(turn)), steady.sin(math.radians(turn))

    def at(u: float, v: float, *corner: int) -> tuple:
        u, v = u * (size if u > 5 else 1), v * side
        return (hand[0] + s * u + c * v, hand[1] - c * u + s * v, *corner)

    blade = e.part("steel", at(5, 2.6, 0), at(18, 4.4), at(31, 6), at(41, 5), at(50, -0.6, 0), at(42.6, 0.4), at(36, -1.4), at(31, -4.6), at(24.6, -7.4, 0), at(27, -3.2), at(23, -2), at(5, -2.6, 0))
    blade.strand(1, 3.4, at(5, -2.4), at(20, -1.2), at(36, 0))
    blade.strand(3, 2.6, at(6, 1.8), at(20, 3.4), at(34, 4.8), at(47, 1.4))
    blade.strand(4, 1.3, at(12, 2.4), at(22, 3.8), at(33, 5))
    blade.pen(0, at(8, 0.2), at(20, 1.2), at(31, 2.2))
    grip = Part(e, "leather", e.limb_mask([at(4, 0)[:2], at(-7, 0)[:2]], [3.6, 3.4]))
    guard = Part(e, "brass", e.limb_mask([at(7.4, 9)[:2], at(4.6, 7)[:2], at(4.6, 0)[:2], at(4.6, -7)[:2], at(1.6, -9)[:2]], [2.2, 2.4, 3.2, 2.4, 2.2])).rim(3, 0, -1).rim(3, -1, 0).rim(1, 0, 1)
    knob = Part(e, "brass", e.limb_mask([at(-8.4, 0)[:2]], [4.4])).rim(3, 0, -1).rim(1, 1, 0).rim(1, 0, 1)
    return [blade.layer(), grip.layer(), knob.layer(), guard.layer()]


def tail(e: Easel, *points: tuple) -> np.ndarray:
    """One of the two long skirts of the coat, whole, with an embroidered teal border."""
    p = e.part("harbor_coat", *points)
    p.rim(3, -1, 0).rim(1, 1, 0).rim(1, 2, 0)
    low = p.mask & (np.arange(H)[:, None] > 100)
    edge = low & ~pixel.shift(p.mask, 0, -1)
    for k in range(4):
        p.fill(pixel.shift(edge, 0, -k), R["harbor_teal"][1 if k == 0 else 2])
    p.fill(pixel.shift(edge, 0, -2) & (np.arange(W) % 3 == 0), R["harbor_teal"][3])
    return p


def thread(lapel: Part, e: Easel, *spots: tuple[float, float]) -> None:
    for x, y in spots:
        lapel.fill(e.pen((x - 1.6, y + 1.4), (x, y - 1), (x + 1.6, y + 0.6)), 3)


def draw_corin() -> np.ndarray:
    e = Easel(W, H, corin.INK)
    mood = Mood("easy", "easy", "half", bow=-2)
    layers = []
    # The coat hangs open behind his legs.
    left = tail(e, (36, 82, 0), (48, 84, 0), (45, 98), (42, 112, 0), (34, 116.4), (24.6, 114, 0), (29, 98))
    left.strand(1, 3, (41, 88), (37, 100), (34, 114)).strand(3, 1.8, (34, 88), (30.6, 100), (28, 110))
    right = tail(e, (48, 84, 0), (62, 82, 0), (68, 96), (75, 112, 0), (66, 117), (55, 113.6, 0), (52, 98))
    right.strand(1, 3.4, (58, 88), (63, 100), (67, 115)).strand(3, 1.8, (55, 90), (58, 102), (60, 112))
    layers += [left.layer(), right.layer()]
    for x, hip, top in ((38, 43.4, 106), (57, 53.6, 107)):
        layers.append(limb(e, "harbor_slops", [(hip, 90), ((hip + x) / 2 - 0.6, 99), (x, 110)], [9.4, 8.6, 7.4], 3).layer())
        layers += boot(e, x, top, laces=0)
        for y in (top + 7, top + 12):
            band = Part(e, "leather", e.limb_mask([(x - 3.4, y), (x + 3.4, y + 0.8)], [2.4, 2.4]))
            layers += [band.fill(band.mask, 1).layer(), e.dots([(x + 1, y, R["brass"][3]), (x + 1, y + 1, R["brass"][2]), (x + 2, y, R["brass"][2])])]
    band = Part(e, "leather", e.limb_mask([(36.6, 98.6), (44.6, 100.4)], [2.6, 2.6]))  # a strap around his thigh
    layers += [band.rim(1, 0, 1).layer(), e.dots([(40, 98, R["brass"][3]), (40, 99, R["brass"][2])])]
    # Vest with brass clasps, bare neck, open collar.
    vest = e.part("harbor_vest", (37, 60, 0), (59, 60, 0), (58, 74), (56.6, 88, 0), (39, 88, 0), (37, 74))
    vest.strand(1, 6, (59, 64), (56, 76), (55, 88)).strand(3, 2, (41, 68), (41.4, 78), (42, 86))
    vest.pen(0, (46, 70), (46.6, 88))
    neck = e.part("skin", (41, 46, 0), (41.4, 55), (39, 60, 0), (45.4, 71, 0), (54, 59, 0), (54, 53), (54, 46, 0))
    neck.blob(1, (38, 46, 0), (41, 56), (46, 59), (54, 60, 0), (56, 46, 0)).pen(1, (42, 62), (44.4, 63.6), (45.6, 67))
    flaps = [e.part("harbor_vest", (40, 55, 0), (37, 59), (40, 66), (46, 73, 0), (43.4, 63)).rim(3, -1, 0), e.part("harbor_vest", (53.6, 53, 0), (57, 57), (54, 65), (46, 73, 0), (48.6, 64)).rim(3, -1, 0)]
    layers += [vest.layer(), *(e.stamp(CLASP, 43, y, False) for y in (74, 79)), neck.layer(), *(f.layer() for f in flaps)]
    strap = limb(e, "leather", [(36, 64), (46, 76), (59, 86)], [3.6, 3.6, 3.6], 1)
    layers += [strap.layer(), e.stamp("344\n4.4\n322", 41, 69, True)]
    # The coat's fronts and lapels.
    front = e.part("harbor_coat", (38, 57, 0), (33, 61), (32.6, 72), (35.6, 87, 0), (41, 88, 0), (39.6, 72)).rim(1, 1, 0)
    front.strand(3, 2.2, (35, 62), (34.4, 72), (36.6, 84))
    lapel = e.part("harbor_teal", (39, 53.4, 0), (35.6, 58), (36.6, 66), (39.6, 75, 0), (42, 68), (40.4, 60)).rim(R["red"][2], 1, 0)
    thread(lapel, e, (38.4, 60), (39, 66))
    layers += [front.layer(), lapel.layer()]
    front = e.part("harbor_coat", (56, 55, 0), (63.6, 60), (65, 72), (62, 88, 0), (54, 88, 0), (55, 74))
    front.strand(1, 6, (66, 64), (63, 76), (60.6, 89)).strand(1, 1.6, (58, 74), (57, 82), (57, 88))
    lapel = e.part("harbor_teal", (57, 49.4, 0), (61, 55), (60, 63), (55, 78, 0), (51.4, 71), (54.6, 60)).rim(R["red"][2], -1, 0)
    lapel.strand(1, 2, (60, 56), (58.4, 65), (55, 75))
    thread(lapel, e, (58.4, 56), (57.6, 62.4))
    layers += [front.layer(), lapel.layer()]
    # Clean red sash with two long ends, a belt over it, two small knives at his left hip.
    belt = Part(e, "leather", e.limb_mask([(35.6, 88.6), (46, 92), (61, 90.4)], [3.6, 3.6, 3.6])).rim(1, 0, 1).rim(3, 0, -1)
    ends = [e.part("red", (52, 86, 0), (57.4, 86, 0), (59.6, 96), (59, 107, 0), (54, 105.4, 0), (54, 96)), e.part("red", (50, 87, 0), (55, 87, 0), (54.4, 95), (52.4, 101.6, 0), (47.6, 100, 0), (49.6, 94))]
    for k, end in enumerate(ends):
        end.rim(3, -1, 0).rim(1, 1, 0).rim(1, 2, 0)
        end.pen(1, (54.6 - k * 2.4, 90), (56.6 - k * 4.6, 97), (56.6 - k * 6, 105))
    sash = Part(e, "red", e.limb_mask([(37, 85), (47, 87.4), (60, 85.6)], [6, 6.2, 6]))
    sash.rim(3, 0, -1).rim(1, 0, 1).pen(1, (36, 86), (47, 88.4), (61, 86.4)).pen(3, (38, 84.4), (46, 86.4), (52, 86))
    knot = e.part("red", (50.4, 84), (54, 83), (57.6, 85), (57, 89.4), (52.6, 90.4), (50, 88)).rim(3, -1, 0).rim(3, 0, -1).rim(1, 1, 0).rim(1, 0, 1)
    layers += [belt.layer(), e.stamp(BUCKLE, 41, 88.6, True), ends[0].layer(), ends[1].layer(), sash.layer(), knot.layer(), e.stamp(KNIVES, 59, 85, True)]
    # One hook up beside him, one low, as if somebody had just asked whether he can use them.
    for shoulder, elbow, hand, turn, side, size in (((36, 64), (25.6, 77), (17, 80), -12, -1, 1), ((62, 63), (72, 73), (77, 82), 164, -1, 0.86)):
        far = turn < 0
        blade = cutlass(e, hand, turn, side, size)
        wrist = (elbow[0] * 0.4 + hand[0] * 0.6, elbow[1] * 0.4 + hand[1] * 0.6)
        sleeve = limb(e, "harbor_coat", [shoulder, elbow], [9.4, 8.6], 3)
        sleeve.strand(1, 1.6, (elbow[0] - 3, elbow[1] - 5), (elbow[0] + 3, elbow[1] - 3))
        if far:
            sleeve.strand(3, 2.2, (33, 63), (27, 70), (23.6, 76))
        bracer = limb(e, "leather", [elbow, wrist], [7, 6], 2)
        dx, dy = wrist[0] - elbow[0], wrist[1] - elbow[1]
        n = math.hypot(dx, dy)
        middle = ((elbow[0] * 0.4 + wrist[0] * 0.6), (elbow[1] * 0.4 + wrist[1] * 0.6))
        bracer.fill(e.pen((middle[0] - dy / n * 4, middle[1] + dx / n * 4), (middle[0] + dy / n * 4, middle[1] - dx / n * 4)), 1)
        spot = (elbow[0] + dx / n * 1.2, elbow[1] + dy / n * 1.2)
        cuff = Part(e, "harbor_teal", e.limb_mask([(spot[0] - dy / n * 2.4, spot[1] + dx / n * 2.4), (spot[0] + dy / n * 2.4, spot[1] - dx / n * 2.4)], [6, 6]))
        cuff.rim(3, -1, 0).rim(1, 1, 0).rim(1, 0, 1)
        thread(cuff, e, spot)
        layers += [*blade, bracer.layer(), sleeve.layer(), cuff.layer(), e.stamp(FIST if far else FIST_BACK, hand[0] - 5, hand[1] - 4.4)]
    layers += [e.stamp(CHAIN, 53, 59, True), e.stamp(COMPASS, 50, 64, True)]
    # High collar and his head.
    back = e.part("harbor_coat", (38, 50, 0), (44, 56), (56, 47, 0), (58, 54), (50, 60), (40, 58))
    back.fill(back.mask, 1)
    e.pose(2, 16, 4, (34, 52))
    skull = corin.head(e)
    out = [back.layer(), skull[0], *layers, *skull[1:]]
    return pixel.stack(out + corin.LOOK.draw(e, mood) + [e.stamp(corin.NOSE, 20, 37)], palette.LINE_OF)


FIST_BACK = """
...66666..
..6988876.
.698888876
6988888876
6988888876
6988888776
.698887776
.6AaAaAa6.
..6666666.
"""


def main() -> None:
    pixel.save(draw_corin(), "characters/corin/status.png")


if __name__ == "__main__":
    main()
