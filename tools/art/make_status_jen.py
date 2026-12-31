"""Jen for the status screen: 96x128, standing as on her portrait, the open book on one hand and the orrery staff in the other."""

from __future__ import annotations

import math

import numpy as np

import make_busts_jen as jen
import palette
import pixel
import steady
from make_status import FLOOR, H, W, boot, limb
from portrait import Easel, Mood, Part

R = palette.RAMPS
GOLD, LIGHT, VIOLET = R["crown_brass"], R["crystal"], R["sage_violet"]
RING = (77.6, 21.0)  # the middle of the orrery
YY, XX = np.mgrid[0:H, 0:W]

GRIP = """
..SSSSS..
.SAAAaaS.
SSSSSSaaS
SAAAaaSaS
SSSSSSaaS
SAAAaaSaS
SSSSSSafS
.SaaaafS.
..SSSSS..
"""
PALM = """
..S...S...S.
.SAS.SAS.SAS
.SAaSSAaSSAS
SSAaaSAaaSaS
SASaaaaaaaaS
SAaSaaaaaaaS
.SAaaaaaafS.
..SSaaaaffS.
....SSSffS..
"""
COMPASS = """
...4...
..343..
.32423.
4445444
.32423.
..343..
...4...
"""
HOURGLASS = """
44444
.3.3.
..4..
.343.
44444
"""
STAR = """
..4..
.343.
44544
.343.
..4..
"""
BUCKLE = """
.444.
44534
45343
43432
.332.
"""
SATCHEL = """
.66666666666.
6998888888876
6888888888876
6988888888776
6788833888776
6677844877766
6888733788876
6988888888776
6988888888776
6788888887776
.66666666666.
"""
VIALS = """
.77.77.
.33.33.
UwUUwYU
UtUUtyU
UTuUTyU
8888888
UTuUTyU
UuuUyyU
.UU.UU.
"""
CHARTS = """
....OOO..
OOO.ODCO.
ODDOODcCO
OcDDCODCO
.OCDCODcO
..OCDCODO
"""


def hoop(r: float, flat: float, tilt: float) -> list[tuple[float, float]]:
    """A ring about the middle of the orrery, seen askew. Its first half is the near one."""
    c, s = steady.cos(math.radians(tilt)), steady.sin(math.radians(tilt))
    out = []
    for k in range(121):
        a = k * math.pi / 60
        x, y = steady.cos(a) * r, steady.sin(a) * r * flat
        out.append((RING[0] + x * c - y * s, RING[1] + x * s + y * c))
    return out


def orrery(e: Easel) -> list[np.ndarray]:
    """An upright ring about a pale crystal, and a wide one that runs around both. The third is in `signs`."""
    cx, cy = RING

    def ring(points: list[tuple[float, float]], thick: float) -> np.ndarray:
        mask = e.limb_mask(points, [thick] * len(points))
        part = Part(e, "crown_brass", mask)
        light = (XX - cx) + (YY - cy)
        part.fill(light < 2, 3).fill(light > 11, 1)
        part.fill(mask & ~pixel.shift(mask, 0, 1) & (light < -6), 4)
        return part.layer()

    wide = hoop(15.4, 0.4, 14)
    finial = [Part(e, "crown_brass", e.limb_mask([(cx + 0.6, cy - 12), (cx + 1.6, cy - 18.6)], [2.8, 0.8])).rim(3, -1, 0).layer(),
              Part(e, "crown_brass", e.limb_mask([(cx + 0.5, cy - 12.6)], [4])).rim(3, 0, -1).rim(1, 0, 1).layer()]
    gem = e.part("crystal", (cx + 0.6, cy - 9, 0), (cx + 4.2, cy - 4, 0), (cx + 3.6, cy + 0.6, 0), (cx + 0.4, cy + 5.6, 0), (cx - 3, cy + 0.6, 0), (cx - 3.4, cy - 4, 0))
    left, low = XX < cx - 0.4, YY > cy - 3 + (XX - cx) * 0.4  # four facets, and a glint on the brightest
    gem.fill(gem.mask, 2).fill(gem.mask & left, 3).fill(gem.mask & left & low, 2).fill(gem.mask & ~left & low, 1)
    gem.fill(e.pen((cx - 1.4, cy - 5), (cx - 1.4, cy - 4)) | e.pen((cx - 0.4, cy - 7), (cx - 0.4, cy - 6)), 4)
    planets = [e.stamp(".V.\nVXV\n.V.", cx + 12.4, cy + 5, True, {"V": LIGHT[2], "X": "#ffffff"}), e.stamp(".V.\nVXV\n.V.", cx - 12, cy - 5, True, {"V": R["coral_gold"][2], "X": R["coral_gold"][3]})]
    return [*finial, gem.layer(), ring(hoop(12, 1, 0), 2.2), ring(wide[:61], 1.8), *planets]


def staff(e: Easel) -> list[np.ndarray]:
    """Dark wood with brass at the foot and below the rings, where a second small crystal sits in a cage."""
    top, foot = (77.4, 47), (68, 125.6)
    at = lambda t: (top[0] + (foot[0] - top[0]) * t, top[1] + (foot[1] - top[1]) * t)
    pole = Part(e, "leather", e.limb_mask([top, foot], [3.4, 3.2]))
    pole.rim(1, 1, 0).rim(3, -1, 0)
    out = [pole.layer()]
    for a, b, wide in ((0, 0.13, 4.6), (0.93, 1, 3.8)):
        sleeve = Part(e, "crown_brass", e.limb_mask([at(a), at(b)], [wide, wide - 0.6])).rim(1, 1, 0).rim(3, -1, 0)
        for t in (a + 0.02, b - 0.02):
            x, y = at(t)
            sleeve.pen(1, (x - 3, y), (x + 3, y + 0.8))
        out.append(sleeve.layer())
    x, y = top[0], top[1] - 4
    cage = [Part(e, "crown_brass", e.limb_mask([(x + dx * 0.4, y + 4), (x + dx, y), (x + dx * 0.4, y - 4)], [1.8, 1.8, 1.8])).rim(3, 0, -1).layer() for dx in (-4.2, 4.6)]
    scrolls = [Part(e, "crown_brass", e.limb_mask([(x + side, y - 6), (x + side * 4.6, y - 5), (x + side * 7, y - 7.6), (x + side * 5, y - 9)], [2, 1.8, 1.6, 1.4])).rim(3, 0, -1).layer() for side in (-1, 1)]
    knob = Part(e, "crown_brass", e.limb_mask([(x + 0.2, y - 4.6), (x + 0.4, y - 8)], [6, 4])).rim(3, 0, -1).rim(3, -1, 0).rim(1, 1, 0).rim(1, 0, 1)
    return out + cage + [e.stamp(".V.\nVXV\nVVu\n.u.", x - 1, y - 2, True, {"V": LIGHT[2], "X": "#ffffff", "u": LIGHT[1]})] + scrolls + [knob.layer()]


def tome(e: Easel) -> list[np.ndarray]:
    """The spellbook, open, with its cover to us: a compass rose, brass corners and a clasp."""
    pages = e.part("cream", (2, 58.4, 0), (5.6, 55.4), (9.4, 57), (12.6, 62.4, 0), (15, 57.6), (20, 53.6), (25, 53.4, 0), (24, 70, 0), (12, 74, 0), (4, 71, 0))
    pages.fill(pages.mask, 3)
    for k in range(3):
        pages.pen(1, (3, 60 + k * 1.6), (7, 57.6 + k * 1.4), (11.6, 63.4 + k))
        pages.pen(1, (14.4, 62.6 + k), (19, 56.6 + k * 1.6), (25, 55 + k * 1.8))
    left = e.part("leather", (0.8, 59.6, 0), (10.6, 64.8, 0), (11.6, 78, 0), (3.4, 73, 0)).rim(1, 1, 0).rim(1, 0, 1)
    left.pen(GOLD[1], (3, 62.6), (9, 66), (9.6, 74.6), (4.6, 71.6), (3, 63))
    right = e.part("leather", (13.4, 64.8, 0), (26, 57.6, 0), (29, 71, 0), (14.6, 78.6, 0)).rim(3, 0, -1).rim(1, 0, 1).rim(1, 1, 0)
    for corner in (((24, 58.4), (26.4, 57.6), (27, 61)), ((28.4, 68), (29, 71), (26, 73)), ((14, 75), (14.6, 78.6), (17.6, 77))):
        right.fill(pixel.poly(W, H, list(corner)), GOLD[2])
    spine = Part(e, "leather", e.limb_mask([(12, 65), (13, 78)], [3.4, 3.4]))
    spine.fill(spine.mask, 1).rim(2, -1, 0).fill(e.pen((10, 68), (15, 68)) | e.pen((10, 75), (15, 75)), GOLD[2])
    return [pages.layer(), left.layer(), right.layer(), spine.layer(), e.stamp(COMPASS, 17.6, 64)]


def robe(e: Easel) -> list[np.ndarray]:
    """The skirts: ivory with teal corners, a gold hem, open over dark trousers and high boots."""
    lining = e.part("sage_teal", (37, 86, 0), (58, 86, 0), (66, 113, 0), (56, 117), (44, 116), (28, 114, 0))
    lining.fill(lining.mask, 1)
    lining.strand(0, 1.6, (45, 92), (44, 104), (42, 115)).strand(0, 1.6, (55, 94), (58, 106), (60, 116))
    layers = [lining.layer()]
    for x, hip in ((38.6, 43), (54.4, 51.4)):
        layers.append(limb(e, "sage_slops", [(hip, 88), ((hip + x) / 2, 98), (x, 108)], [9, 8.4, 7.4], 3).layer())
        layers += boot(e, x, 106.6, laces=4)
        cap = Part(e, "crown_brass", e.limb_mask([(x - 3.6, FLOOR - 7), (x + 1.4, FLOOR - 6.4)], [2.4, 2.4])).rim(3, 0, -1).rim(1, 0, 1)
        layers.append(cap.layer())
    left = e.part("sage_robe", (37.4, 85, 0), (44.6, 85, 0), (42, 99), (36.6, 118.6, 0), (30, 117), (24, 113), (16.6, 111.6, 0), (25, 102), (33, 93))
    left.strand(1, 2.4, (41, 88), (37, 100), (33.6, 112)).strand(1, 1.8, (36.6, 90), (30.6, 101), (24, 110)).strand(3, 2, (39, 88), (33.6, 100), (28, 112))
    right = e.part("sage_robe", (50.6, 85, 0), (58, 85, 0), (62.4, 97), (66.6, 111.6, 0), (61, 115.6), (57.4, 120.6, 0), (54, 103))
    right.strand(1, 3, (58.6, 88), (62.4, 100), (65, 113)).strand(1, 1.6, (54, 90), (56.6, 103), (58, 116))
    for flap, corner, star in ((left, ((14, 113, 0), (25.6, 101.6, 0), (30, 107), (31.6, 113), (32.6, 121, 0), (14, 121, 0)), (23, 107)), (right, ((60, 122, 0), (60.6, 112), (62, 104.6), (64, 100, 0), (70, 108, 0), (68, 120, 0)), None)):
        cut = e.blob(*corner) & flap.mask
        flap.fill(cut, R["sage_teal"][2])
        flap.fill(cut & ~pixel.shift(cut, 1, 0) & (XX > 24), GOLD[2])
        flap.fill(cut & ~pixel.shift(cut, 0, 1) & pixel.shift(flap.mask, 0, 1), GOLD[2])
        flap.fill(cut & pixel.shift(cut, -1, -1) & pixel.shift(cut, 2, 0) & ((XX * 2 + YY) % 9 == 0), GOLD[2])
        edge = flap.mask & ~pixel.shift(flap.mask, 0, -1) & (YY > 98)
        flap.fill(edge | pixel.shift(edge, 0, -1), GOLD[2]).fill(pixel.shift(edge, 0, -1) & (XX % 3 == 0), GOLD[3])
        layers.append(flap.layer())
        if star:
            layers.append(e.stamp(STAR, *star))
    left_edge, right_edge = e.pen((44, 86), (41.6, 99), (36.4, 117)), e.pen((51.6, 86), (54.8, 103), (57.6, 119))
    trim = pixel.new(W, H)
    pixel.paint(trim, (left_edge & left.mask) | (right_edge & right.mask), GOLD[2])
    layers.append(trim)
    panel = e.part("sage_violet", (43.4, 84, 0), (52, 84, 0), (53.6, 98), (54, 110, 0), (48.4, 117.4, 0), (42.6, 110.6, 0), (43, 98))
    panel.rim(1, 2, 0).rim(1, 3, 0).strand(3, 1.4, (45.4, 88), (45, 98), (44.6, 109))
    panel.rim(GOLD[3], -1, 0).rim(GOLD[2], 1, 0).rim(GOLD[2], 0, 1)
    return layers + [panel.layer(), e.stamp(HOURGLASS, 45.6, 90), e.stamp(".4.\n454\n.4.", 46.6, 97), e.stamp(COMPASS, 45, 102)]


def bodice(e: Easel) -> list[np.ndarray]:
    top = e.part("sage_robe", (37.4, 60, 0), (57.4, 60, 0), (58, 68), (55.6, 76), (56.6, 85, 0), (38.6, 85, 0), (39.4, 76), (37, 68))
    top.strand(1, 3, (58, 64), (55.6, 74), (56, 84)).strand(3, 2, (39, 64), (40.4, 74), (40, 82))
    front = e.part("sage_violet", (42.6, 58, 0), (52.6, 58, 0), (52.6, 68), (51, 82, 0), (43.6, 82, 0), (42, 68))
    front.rim(1, 2, 0).rim(GOLD[3], -1, 0).rim(GOLD[2], 1, 0)
    front.pen(GOLD[2], (45, 64), (44.6, 67), (46, 69)).pen(GOLD[2], (50.4, 64), (50.8, 67), (49.4, 69)).pen(GOLD[1], (45.4, 77), (47.4, 74.6), (49.6, 77))
    sash = Part(e, "sage_teal", e.limb_mask([(40, 80), (47.6, 82), (55.6, 80)], [6.4, 6.6, 6.4])).rim(3, 0, -1).rim(1, 0, 1)
    sash.pen(1, (38, 80), (47, 82.4), (57, 79.6)).pen(3, (40, 79), (46, 80.6), (52, 79.6))
    belt = Part(e, "leather", e.limb_mask([(39, 84.6), (47.6, 86.6), (57, 84.6)], [3.4, 3.4, 3.4])).rim(3, 0, -1).rim(1, 0, 1)
    low = Part(e, "leather", e.limb_mask([(40, 86), (50, 91), (60.4, 94)], [2.8, 2.8, 2.8])).rim(3, 0, -1).rim(1, 0, 1)
    studs = e.dots([(x, y, GOLD[3]) for x, y in ((42, 84), (44, 85), (52, 85), (54, 84), (54, 91), (57, 92))])
    return [top.layer(), front.layer(), e.stamp(".3.\n3H3\nhGh\n.G.", 46, 70, True), sash.layer(), low.layer(), belt.layer(), studs, e.stamp(BUCKLE, 45.4, 84, True)]


def far_arm(e: Easel) -> list[np.ndarray]:
    """Her right arm, with the great gold guard. It carries the book as if it weighed nothing."""
    fore = limb(e, "skin", [(29, 80), (18, 81.6)], [5.4, 4.6])
    sleeve = e.part("sage_robe", (36.6, 65), (40, 70), (36.4, 78), (33.6, 85), (30.4, 92, 0), (27.6, 88.6), (25.6, 84, 0), (26, 78, 0), (29.6, 70))
    sleeve.strand(1, 3, (38, 72), (34, 81), (31, 90)).strand(3, 2, (32, 70), (28.6, 77), (28, 84))
    sleeve.pen(GOLD[2], (26.4, 78.6), (26, 83.6), (28, 88), (30.2, 91))
    bangle = Part(e, "crown_brass", e.limb_mask([(21.6, 78.8), (22.2, 83.4)], [3, 3])).rim(3, -1, 0).rim(1, 1, 0)
    cap = e.part("sage_teal", (31, 62), (39.4, 63), (39.6, 70), (36.4, 75.6, 0), (30, 73.6), (25.4, 74, 0), (26.6, 67)).rim(3, -1, 0).rim(1, 1, 0)
    cap.pen(GOLD[2], (25.8, 73.2), (30.4, 72.6), (36, 74.6))
    guard = e.part("crown_brass", (26, 69.6, 0), (26.4, 63.4), (30.6, 58.6), (36.6, 57), (40.6, 58.6, 0), (41, 64), (39, 69.6, 0), (32.6, 68))
    guard.rim(1, 1, 0).rim(1, 0, 1).strand(3, 2.4, (28, 65), (31, 60.4), (37, 58.6)).pen(4, (29.6, 61.6), (33, 59.4)).pen(1, (36, 66), (36, 62.4), (39, 61.6))
    stone = e.stamp(".gg.\ngHhg\nghGg\n.gg.", 29.6, 62)
    return [fore.layer(), sleeve.layer(), bangle.layer(), cap.layer(), guard.layer(), stone]


def near_arm(e: Easel) -> list[np.ndarray]:
    fore = limb(e, "skin", [(65, 78), (73, 85)], [5.4, 4.4])
    sleeve = e.part("sage_robe", (56, 65), (61.6, 66), (66.6, 73), (69.4, 78.6, 0), (68, 88), (66.4, 98, 0), (62, 91), (59.6, 82), (56.4, 74))
    sleeve.strand(1, 3.4, (62, 78), (64, 88), (66, 97)).strand(3, 2, (60, 68), (64.6, 74), (67.4, 79))
    sleeve.pen(GOLD[2], (69, 79), (67.4, 88), (66.2, 97))
    bangle = Part(e, "crown_brass", e.limb_mask([(71.4, 80.6), (68.6, 84)], [2.8, 2.8])).rim(3, -1, 0).rim(1, 1, 0)
    cap = e.part("sage_teal", (55.4, 63), (61, 63.6), (65.6, 69), (67, 73, 0), (61.6, 73.4), (58, 76, 0), (55.6, 70)).rim(1, 1, 0)
    cap.pen(GOLD[2], (66.6, 72.4), (61.6, 72.6), (58, 75))
    guard = e.part("crown_brass", (55, 59.6, 0), (60, 60), (64.4, 64), (65.6, 69, 0), (60.6, 67), (55.6, 67.4, 0)).rim(3, 0, -1).rim(1, 0, 1).rim(1, 1, 0)
    return [fore.layer(), sleeve.layer(), bangle.layer(), cap.layer(), guard.layer()]


def scarf(e: Easel) -> tuple[list[np.ndarray], list[np.ndarray]]:
    """What trails behind her, and what lies round her neck."""
    tail = e.part("sage_scarf", (33, 72, 0), (26, 80), (17, 88), (8, 93), (3.4, 101), (8, 107), (9.6, 115.4, 0), (15, 106), (21, 101.6), (28, 95), (36, 86, 0))
    tail.strand(1, 2.4, (32, 80), (22, 90), (11, 97), (8.6, 104)).strand(3, 1.8, (28, 80), (18, 89.4), (8.6, 95), (6, 101)).strand(1, 1.6, (32, 88), (22, 98), (12, 107)).rim(3, -1, 0)
    other = e.part("sage_scarf", (60, 80, 0), (66, 92), (71, 100), (76, 105.6, 0), (69, 107), (64.6, 112, 0), (61, 98)).rim(3, -1, 0).rim(1, 1, 0)
    other.strand(1, 1.8, (62, 88), (66, 98), (70, 105))
    loop = e.part("sage_scarf", (37, 54, 0), (33.4, 57.6), (34, 62), (39.6, 66.4), (47, 68), (54.6, 65.6), (60, 61), (59.4, 56.6), (55.4, 52.6, 0), (55, 57.4), (51, 61), (46, 62), (40.4, 59.4))
    loop.strand(1, 1.6, (35, 58.6), (40, 64), (47, 65.8), (54, 63.4)).strand(1, 1.4, (58, 57), (55, 61.4), (49.6, 65)).strand(3, 1.6, (37, 56), (39.6, 61.4), (45, 63.8)).strand(3, 1.4, (48.6, 64), (53.6, 61.6), (57, 57))
    return [tail.layer(), other.layer()], [loop.layer()]


def collar(e: Easel) -> list[np.ndarray]:
    neck = e.part("skin", (41, 44, 0), (41.6, 52), (40, 57, 0), (46.4, 64, 0), (54, 57, 0), (52.4, 52), (52.4, 42, 0))
    neck.blob(1, (39, 44, 0), (41.6, 53), (46, 56), (53.4, 55, 0), (54, 42, 0))
    left = e.part("sage_teal", (40, 49, 0), (37.4, 53), (39, 58), (44.6, 64, 0), (46.6, 63, 0), (43, 58), (41, 53)).rim(GOLD[3], 1, 0)
    right = e.part("sage_teal", (54.4, 46.4, 0), (57, 51), (55.4, 58), (48, 64, 0), (46.4, 63, 0), (50.6, 58), (53, 52)).rim(GOLD[3], -1, 0).rim(1, 1, 0)
    return [neck.layer(), left.layer(), right.layer()]


def hair(e: Easel) -> list[np.ndarray]:
    """Loose to the waist, and the wind has it."""
    out = []
    for points in (((58, 30, 0), (64, 40), (66, 52), (71, 60), (77, 64.6, 0), (71, 65.6), (75, 74, 0), (67.4, 70), (66, 80, 0), (60, 68), (54, 56, 0)),
                   ((24, 30, 0), (20, 42), (14, 50), (5, 53.6, 0), (14, 53.4), (21, 47), (27, 38, 0)),
                   ((26, 38, 0), (22, 49), (17, 57), (10, 62.4, 0), (18, 60.4), (25, 53), (30, 44, 0))):
        lock = e.part("sage_hair", *points)
        lock.fill(lock.mask, 1)
        out.append(lock)
    out[0].strand(2, 2.8, (60, 40), (64, 54), (71, 63)).strand(2, 2.4, (59, 52), (64, 64), (73, 72)).strand(0, 1.4, (58, 50), (62, 62), (67, 74)).strand(3, 1.4, (62, 40), (66, 54), (73, 62.4))
    out[1].strand(2, 1.6, (23, 36), (18, 47), (10, 52))
    out[2].strand(2, 1.6, (26, 43), (21, 54), (14, 60))
    return [lock.layer() for lock in out]


def signs(e: Easel) -> np.ndarray:
    """All thin lines without an outline. What the open book lets out: white-gold lines from star to star, and one ring."""
    pale, star = "#ffe9b0", "#fffbe6"
    spots = []
    for path in (((4, 40), (9, 33), (6, 26), (13, 20), (18, 24)), ((20, 14), (13, 8), (6, 12))):
        for a, b in zip(path, path[1:]):
            n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
            spots += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, pale) for i in range(n) if i % 3]
        for k, (x, y) in enumerate(path):
            arms = [(1, 0), (-1, 0), (0, 1), (0, -1)] if k % 2 else []
            spots += [(x + dx, y + dy, pale) for dx, dy in arms] + [(x, y, star)]
    for k in range(20):
        a = k * math.pi / 10
        spots.append((5 + steady.cos(a) * 3.4, 48 + steady.sin(a) * 3.4, LIGHT[3] if k % 5 else star))
    spots.append((5, 48, star))
    spots += [(x - 0.5, y - 0.5, GOLD[3 if y < RING[1] else 2]) for x, y in hoop(9, 0.42, -52)]  # the thin ring inside the orrery
    return e.dots(spots)


def draw_jen() -> np.ndarray:
    e = Easel(W, H, jen.INK | dict(zip("6789", R["leather"])) | dict(zip("OcCD", R["cream"])) | {"U": LIGHT[0], "u": LIGHT[1], "T": LIGHT[3], "y": R["amber"][3], "Y": R["amber"][2]})
    mood = Mood("calm", "calm", "private", bow=-3)

    def turn() -> None:
        e.pose(-mood.bow, 14, 0, (33, 52))

    behind, before = scarf(e)
    layers = behind + hair(e)
    turn()
    layers += jen.pins(e)
    e.pose()
    layers += orrery(e) + staff(e)
    layers += robe(e) + bodice(e)
    layers += [e.stamp(CHARTS, 29, 82, True), e.stamp(SATCHEL, 29, 87), e.stamp(VIALS, 41, 91, True)]
    layers += [e.stamp(PALM, 9, 74)] + tome(e) + far_arm(e)
    layers += near_arm(e) + [e.stamp(GRIP, 68, 82)]
    layers += collar(e) + before
    turn()
    layers += jen.head(e) + [e.stamp(jen.NOSE, 21, 37)] + jen.LOOK.draw(e, mood)
    out = signs(e)
    pixel.over(out, pixel.stack(layers, palette.LINE_OF))
    return out


def main() -> None:
    pixel.save(draw_jen(), "characters/jen/status.png")


if __name__ == "__main__":
    main()
