"""Admiral Varek at full length: 96x128, as in the portrait. He stands straight, the harpoon-blade in his right hand, and
over his raised left gauntlet turns a ring of red runes. The harness on his chest is dark.

This picture is never turned around, so his head is drawn as in the busts and turned here: the patch is over his left eye.
"""

from __future__ import annotations

import math

import numpy as np

import make_busts_varek as varek
import palette
import pixel
import steady
from make_busts_varek import COAT, GOLD, LINING, PLATE, RED, epaulette
from make_status import FLOOR, H, W, limb
from portrait import Easel, Mood, Part

R = palette.RAMPS
STEEL = R["varek_blade"]
INK = {**varek.INK, "s": PLATE[1], "t": PLATE[3], "u": PLATE[2], "T": PLATE[4], "g": GOLD[3], "G": GOLD[2], "o": GOLD[0], "r": RED[2], "R": RED[1], "e": RED[3], "w": "#f3e6cf", "f": "#cdb8a0"}
HAND = (20, 90)  # his right hand on the grip
TIP = (71, 125)

WHEEL = """
..g.g..
.g.G.g.
..GgG..
gGgogGg
..GgG..
.G.G.G.
..G.G..
"""
FIST = """
..tTotTot..
.ttuotuotuo
tuuuouuouuo
uuusousoous
.ussosososo
..ooo.o.o..
"""
OPEN = """
.........tT.
......tT.tu.
..T...tu.tu.
..tu..tutuu.
..tuu.uuuus.
...tuureuus.
...uuuRruus.
....suuuss..
.....sss....
"""
BUCKLE = "gggG\ng..G\ng..G\nGGGG"
KEYS = """
.gGg.
.G.G.
.gGG.
.g.G.
.G.g.
.GGG.
.G.G.
.GG.G
"""
WATCH = """
..gGG..
.gwwfG.
gwwrwfG
gwwrffG
gwwwrfG
.gfffG.
..GGG..
"""
KNEE = """
....g....
..ggGgg..
.gtttuuG.
gtTtuuusG
gttuuusuG
gtuuuussG
.GuuussG.
..GusuG..
...GGG...
"""


def axis() -> tuple[float, float]:
    dx, dy = TIP[0] - HAND[0], TIP[1] - HAND[1]
    long = math.hypot(dx, dy)
    return dx / long, dy / long


def weapon(e: Easel) -> tuple[list[np.ndarray], list[np.ndarray]]:
    """The harpoon-blade, point down: what lies behind his hand, and what lies before his coat."""
    c, s = axis()

    def at(u: float, v: float, *corner: int) -> tuple:
        """`u` from his hand towards the point, `v` across: positive is the lower edge."""
        return (HAND[0] + u * c - v * s, HAND[1] + u * s + v * c, *corner)

    grip = Part(e, "varek_lining", e.limb_mask([at(-15, 0), at(9, 0)], [3.4, 3.4])).rim(3, 0, -1).rim(1, 0, 1)
    for u in range(-14, 9, 3):
        grip.pen(0, at(u, -2), at(u + 1, 2))
    ring = Part(e, "varek_gold", e.limb_mask([at(-16, 0), at(-14.4, 0)], [4.4, 4.4])).rim(1, 0, 1).rim(3, 0, -1)
    spike = e.part("varek_blade", at(-16, -2.4, 0), at(-23, 0, 0), at(-16, 2.4, 0)).rim(3, 0, -1)
    # Two hooks of steel and two of brass, a drum, and the coils round it.
    hooks = [e.part(ramp, at(u, side * 2, 0), at(u + lean * 0.4, side * 7), at(u + lean, side * 11, 0), at(u + lean * 0.4 + 2.6, side * 7), at(u + 5, side * 2, 0)).rim(3, 0, -1).rim(1, 0, 1)
             for ramp, u, lean in (("varek_gold", 9, -5), ("varek_blade", 13, 5)) for side in (-1, 1)]
    drum = Part(e, "varek_gold", e.limb_mask([at(10, 0), at(19, 0)], [6.4, 5.4])).rim(3, 0, -1).rim(1, 0, 1).rim(1, 0, 2)
    for u in (10, 13, 16, 18):
        drum.pen(0, at(u, -3), at(u, 3))
    blade = e.part("varek_blade", at(18, -3.4, 0), at(22, -4.2), at(25, -8, 0), at(28.4, -4.4), at(38, -4), at(40, -7, 0), at(44, -3.8), at(61, 0, 0),
                   at(44, 3.8), at(40, 7, 0), at(38, 4), at(28.4, 4.4), at(25, 8, 0), at(22, 4.2), at(18, 3.4, 0))
    blade.fill(e.blob(at(17, 0, 0), at(62, 0, 0), at(44, -10, 0), at(17, -10, 0)), 3)
    blade.strand(STEEL[4], 1.4, at(29, -3.2), at(38, -3), at(50, -1.8)).strand(1, 2, at(20, 3.6), at(38, 3), at(50, 2.2))
    crystal = e.part("varek_static", at(18, -1.6, 0), at(24, -1.8), at(31, 0, 0), at(24, 1.8), at(18, 1.6, 0))
    crystal.fill(crystal.mask, 1).rim(2, 0, -1)
    return [grip.layer(), spike.layer(), ring.layer()], [*(hook.layer() for hook in hooks), blade.layer(), crystal.layer(), drum.layer()]


def leg(e: Easel, hip: float, knee: float, ankle: float) -> list[np.ndarray]:
    """Black trousers, a plate on the knee, a high boot. The toes point to the right."""
    f = FLOOR
    thigh = limb(e, "varek_coat", [(hip, 86), ((hip + knee) / 2, 94), (knee, 103)], [13, 12, 10], 3)
    thigh.strand(3, 1.8, (hip - 3.6, 90), (knee - 2.8, 96), (knee - 3, 101))
    boot = limb(e, "varek_patch", [(knee, 104), (knee, 110), (ankle, 121)], [11, 10.4, 9], 3)
    boot.strand(3, 1.8, (knee - 3.4, 112), (ankle - 3, 116), (ankle - 3, 121))
    cuff = Part(e, "varek_patch", e.limb_mask([(knee - 4.6, 109.6), (knee + 4.6, 110.4)], [3, 3])).rim(3, 0, -1).rim(GOLD[2], 0, 1)
    foot = e.part("varek_patch", (ankle - 4.4, f - 8), (ankle + 4, f - 8), (ankle + 6.6, f - 5.4), (ankle + 9.6, f - 3), (ankle + 9.4, f, 0), (ankle - 5.4, f, 0), (ankle - 5.2, f - 4))
    foot.rim(1, 1, 0).strand(3, 2, (ankle - 3, f - 6.4), (ankle + 2, f - 6), (ankle + 6, f - 4)).pen(GOLD[2], (ankle - 4, f - 6), (ankle, f - 5), (ankle + 4, f - 7))
    foot.fill(foot.mask & (np.arange(H)[:, None] >= f - 1), 0)
    return [thigh.layer(), boot.layer(), cuff.layer(), foot.layer(), e.stamp(KNEE, knee - 4.4, 97, True)]


def tail(e: Easel, trim: tuple[tuple, ...], *points: tuple) -> Part:
    """One half of the long coat below the belt, torn at the hem and edged with old gold."""
    p = e.part("varek_coat", *points)
    edge = p.mask & (~pixel.shift(p.mask, 0, -1) | ~pixel.shift(p.mask, 0, -2)) & (np.arange(H)[:, None] > 100)
    p.fill(edge, GOLD[2]).fill(edge & ~pixel.shift(p.mask, 0, -1), GOLD[1])
    for k, tone in ((0, GOLD[3]), (1, GOLD[1])):
        p.pen(tone, *((x + k, y) for x, y in trim))
    return p


def chest(e: Easel) -> list[np.ndarray]:
    """Collar, breastplate, the strap across it, crimson lapels with a ship's wheel, and the two belts."""
    neck = e.part("varek_skin", (36, 40, 0), (36, 60, 0), (60, 60, 0), (58, 40, 0))
    neck.fill(neck.mask, 1)
    plate = e.part("varek_plate", (33, 54, 0), (41, 59), (49, 62, 0), (56, 59), (62, 54, 0), (63, 72), (61, 90, 0), (37, 90, 0), (34, 72))
    plate.strand(3, 6, (37, 58), (40, 66), (41, 76)).strand(4, 1.6, (38, 62), (39.4, 67), (39.6, 72)).strand(1, 7, (62, 60), (60, 74), (58, 88))
    plate.pen(0, (49, 63), (49.4, 72), (49, 79)).pen(0, (36, 77), (43, 80), (49, 83.6), (55, 80), (62, 76)).pen(3, (36, 78), (43, 81), (49, 84.6), (55, 81))
    edge = plate.mask & ~pixel.shift(plate.mask, 0, 1)
    plate.fill(edge | pixel.shift(edge, 0, 1), GOLD[2]).fill(edge, GOLD[3])
    for points in (((40, 74), (42, 70)), ((57, 74), (54, 70), (54, 68))):  # two seams of the harness, without light
        plate.pen(LINING[2], *points)
    stand = e.part("varek_patch", (37, 46, 0), (42, 51), (49, 53.4), (56, 52), (60, 47, 0), (62, 56, 0), (49, 63, 0), (34, 56, 0)).rim(3, 0, -1).strand(1, 3, (38, 57), (49, 61), (60, 57)).strand(3, 1.3, (39, 53), (45, 56), (50, 57))
    strap = limb(e, "varek_patch", [(61, 63), (49, 74), (36, 84)], [4.6, 4.6, 4.6], 1)
    far_lapel = e.part("varek_lining", (60, 62, 0), (70, 58, 0), (71, 72), (66, 86, 0), (61, 88, 0), (62, 74)).rim(GOLD[2], -1, 0).strand(1, 3, (68, 64), (68, 74), (65, 86))
    lapel = e.part("varek_lining", (23, 56, 0), (32, 61), (39.6, 67, 0), (39.4, 78), (39, 88, 0), (33, 88, 0), (27, 74)).strand(1, 3, (25, 60), (29, 73), (34, 86)).rim(GOLD[1], 2, 0).rim(GOLD[3], 1, 0)
    # The far half of the collar shows its crimson inside, the near half its black outside.
    far = e.part("varek_lining", (59, 41, 0), (65, 38.6), (70, 40.6, 0), (68.4, 50), (65, 59), (63, 68, 0), (56, 66, 0), (59, 59), (60.6, 50))
    far.strand(3, 2, (62, 43), (62.6, 50), (60, 60)).strand(1, 3, (66, 45), (66, 53), (62, 64))
    trim = far.mask & (~pixel.shift(far.mask, -1, 0) | ~pixel.shift(far.mask, 0, 1))
    far.fill(pixel.shift(trim, -1, 0), GOLD[1]).fill(trim, GOLD[3])
    near = e.part("varek_coat", (29, 29, 0), (34.4, 34.4), (38.6, 41, 0), (37.4, 50), (30.4, 62, 0), (24, 53, 0), (22.6, 44), (24.6, 36))
    near.strand(3, 3, (27, 33), (25, 41), (26.4, 51)).strand(4, 1.3, (26, 34.6), (24.4, 42), (25, 48)).strand(1, 3, (35, 38), (35, 47), (31, 57))
    front = e.blob((42, 27, 0), (29.6, 27, 0), (31, 33.6), (35, 41), (34, 49), (29, 63, 0), (42, 63, 0))
    trim = near.mask & front & (~pixel.shift(near.mask, -1, 0) | ~pixel.shift(near.mask, 0, 1))
    near.fill(pixel.shift(trim, -1, 0), GOLD[1]).fill(trim, GOLD[3]).fill(near.mask & ~pixel.shift(near.mask, 0, -1) & (np.arange(H)[:, None] > 51), GOLD[2])
    star = e.dots([(round(e.at(x, y)[0]), y, color) for x, y, color in ((29, 53, GOLD[3]), (28, 54, GOLD[3]), (29, 54, GOLD[4]), (30, 54, GOLD[2]), (29, 55, GOLD[2]))])
    return [neck.layer(), plate.layer(), stand.layer(), strap.layer(), e.stamp(BUCKLE, 50, 69, True), far_lapel.layer(), lapel.layer(), e.stamp(WHEEL, 29, 64), e.stamp("..g..\n.GoG.\ngo.oG\n.GoG.\n..G..", 63, 64), far.layer(), near.layer(), star]


def waist(e: Easel) -> list[np.ndarray]:
    cloth = e.part("varek_lining", (38, 86, 0), (62, 85, 0), (63.6, 101, 0), (57, 97), (50, 92), (43, 98), (38, 102, 0)).strand(1, 5, (49, 86), (49, 92), (50, 99)).strand(3, 1.6, (40, 88), (40.6, 94), (40, 100))
    cloth.fill(cloth.mask & ~pixel.shift(cloth.mask, 0, -1), GOLD[2])
    low = Part(e, "varek_patch", e.limb_mask([(37, 87), (49, 91), (63, 87)], [3.6, 3.6, 3.6])).rim(3, 0, -1).rim(1, 0, 1)
    high = Part(e, "varek_patch", e.limb_mask([(36.6, 82.4), (49, 84.4), (62.6, 82.4)], [4.2, 4.2, 4.2])).rim(3, 0, -1).rim(1, 0, 1)
    return [cloth.layer(), low.layer(), high.layer(), e.stamp(BUCKLE, 47, 82, True), e.stamp(BUCKLE, 50, 88, True), e.stamp(KEYS, 41, 90, True), e.stamp(WATCH, 59, 90, True)]


def plated_arm(e: Easel, joints: list[tuple[float, float]], size: float = 1) -> list[np.ndarray]:
    """A black sleeve with bands of plate above the elbow, and the gauntlet from the elbow down."""
    (sx, sy), (ex, ey), (hx, hy) = joints
    sleeve = limb(e, "varek_coat", [(sx, sy), (ex, ey), (ex + (hx - ex) * 0.3, ey + (hy - ey) * 0.3)], [12 * size, 10.4 * size, 9 * size], 3)
    sleeve.strand(3, 2, (sx - 3, sy + 2), (ex - 2.6, ey - 4), (ex - 3, ey))

    def across(ramp: str, a: tuple[float, float], b: tuple[float, float], t: float, half: float, thick: float) -> Part:
        """A band around the arm between two joints."""
        dx, dy = b[0] - a[0], b[1] - a[1]
        long = math.hypot(dx, dy)
        x, y, nx, ny = a[0] + dx * t, a[1] + dy * t, -dy / long * half, dx / long * half
        return Part(e, ramp, e.limb_mask([(x - nx, y - ny), (x + nx, y + ny)], [thick, thick]))

    bands = [across("varek_plate", joints[0], joints[1], t, 4.4 * size, 4).rim(1, 1, 0).rim(1, 2, 0).rim(3, -1, 0).rim(GOLD[2], 0, 1).layer() for t in (0.6, 0.86)]
    fore = limb(e, "varek_plate", [(ex + (hx - ex) * 0.3, ey + (hy - ey) * 0.3), (hx, hy)], [10.4 * size, 7.6 * size], 3)
    fore.strand(4, 1.3, (ex + (hx - ex) * 0.4 - 2.4, ey + (hy - ey) * 0.4), (ex + (hx - ex) * 0.8 - 2, ey + (hy - ey) * 0.8))
    cuffs = [across("varek_gold", joints[1], joints[2], t, half * size, 1.6).rim(1, 0, 1).rim(3, -1, 0).layer() for t, half in ((0.3, 5), (0.92, 3.8))]
    return [sleeve.layer(), *bands, fore.layer(), *cuffs]


def crackle(e: Easel, *points: tuple[float, float]) -> np.ndarray:
    """Red static: a thin broken line, brighter where it turns."""
    img = pixel.new(W, H)
    for a, b in zip(points, points[1:]):
        pixel.paint(img, e.pen((*a, 0), (*b, 0)), RED[2])
    for x, y in points[1:-1]:
        tx, ty = e.at(x, y)
        pixel.put(img, math.floor(tx), math.floor(ty), RED[4])
    return img


def runes(e: Easel, x: float, y: float) -> np.ndarray:
    """Two flat rings, one inside the other, the outer one cut into signs."""
    img = pixel.new(W, H)
    x, y = e.at(x, y)
    c, s = steady.cos(-0.22), steady.sin(-0.22)
    for rx, ry, n, cut in ((8.6, 5, 96, 6), (4.4, 2.2, 64, 4)):
        for k in range(n):
            a = 2 * math.pi * k / n
            if k // 4 % cut == 0:
                continue
            u, v = rx * steady.cos(a), ry * steady.sin(a)
            tone = RED[4] if k // 4 % cut == 2 else RED[3] if rx > 6 and steady.sin(a) > 0 else RED[2]
            pixel.put(img, math.floor(x + u * c - v * s), math.floor(y + u * s + v * c), tone)
    return img


def chain(e: Easel, *points: tuple[float, float]) -> np.ndarray:
    img = pixel.new(W, H)
    line = e.pen(*points)
    ys, xs = np.nonzero(line)
    for x, y in zip(xs, ys):
        pixel.put(img, int(x), int(y), GOLD[3] if (x + y) % 2 == 0 else GOLD[1])
        if y + 1 < H and not line[y + 1, x]:
            pixel.put(img, int(x), int(y) + 1, COAT[0])
    return img


def draw_varek() -> np.ndarray:
    e = Easel(W, H, INK)
    e.pose(0, -3)
    behind, before = weapon(e)
    lining = e.part("varek_lining", (32, 88, 0), (66, 88, 0), (72, 116), (66, 119), (28, 119), (22, 112))
    lining.fill(lining.mask, 1).strand(2, 4, (32, 92), (29, 104), (30, 118)).strand(2, 3, (65, 92), (68, 104), (66, 117))
    left = tail(e, ((38, 86), (36.6, 98), (31, 111), (29, 119)), (24, 80, 0), (38, 82, 0), (38, 96), (33, 109), (30, 120, 0), (27, 117.6), (24, 121.4, 0), (22, 117), (17, 119, 0), (16, 114.6), (10, 115.6, 0), (15, 104), (21, 93))
    left.strand(3, 2.2, (27, 88), (22, 101), (17, 113)).strand(1, 4, (34, 88), (31, 102), (27, 117)).strand(1, 2, (28, 90), (25, 102), (21, 116))
    right = tail(e, ((62, 86), (64, 99), (68, 111), (69, 118)), (62, 82, 0), (74, 78, 0), (77, 93), (83, 105), (87, 115, 0), (82, 114.6), (81, 119, 0), (77, 116.6), (74, 121, 0), (71.6, 117), (68, 119.6, 0), (66, 108), (62.6, 97))
    right.strand(3, 1.8, (67, 90), (70, 102), (75, 114)).strand(1, 4, (74, 86), (77, 99), (82, 113))
    coat = e.part("varek_coat", (22, 54, 0), (34, 56, 0), (38, 72), (38, 90, 0), (24, 90, 0), (25, 74), (17, 64))
    coat.strand(3, 2.2, (24, 64), (28, 74), (27, 87)).strand(1, 3, (34, 66), (35, 78), (35, 90))
    side = e.part("varek_coat", (62, 56, 0), (76, 54, 0), (78, 66), (73, 76), (74, 89, 0), (62, 90, 0), (63, 74))
    side.strand(1, 5, (75, 62), (71, 76), (72, 90))
    toggles = [e.stamp("gGG\n.G.", x, y, True) for x, y in ((33, 71), (33.6, 77), (34, 83))]
    chains = [chain(e, (27, 67), (25, 74), (29, 77), (34, 73)), chain(e, (24, 86), (25, 93), (31, 94), (36, 90))]
    right_arm = plated_arm(e, [(20, 60), (15, 74), (20.4, 88)])
    left_arm = plated_arm(e, [(76, 60), (79, 77), (89, 70)], 0.86)
    near, far = epaulette(e, 12, 50, 13, False, 9), epaulette(e, 71, 51, 9, True, 8)
    light = [crackle(e, (9, 77), (12, 81), (10, 84), (16, 86), (22, 81), (25, 84)), crackle(e, (81, 83), (85, 80), (87, 83), (92, 77), (96, 78), (95, 73))]
    body = [lining.layer(), *leg(e, 55, 58, 59), *leg(e, 43.6, 41, 40), right.layer(), left.layer(), coat.layer(), side.layer(), *chest(e), *waist(e), *toggles, *chains]
    hands = [*left_arm, e.stamp(OPEN, 85, 59, True), *far, *right_arm, *near, *behind, *before, e.stamp(FIST, HAND[0] - 4, HAND[1] - 3, True)]
    # The head of his busts, turned around. Its light comes from behind, so that in the end it comes from the left.
    e.ink = varek.INK
    e.pose(0, 18, 2, (34, 46))
    nape, *skull = (layer[:, ::-1] for layer in varek.whole_head(e, Mood("level", "low", "flat"), behind=True))
    e.pose(0, -3)
    return pixel.stack([nape, *body, *hands, *skull, *light, runes(e, 88, 49)], palette.LINE_OF)


def main() -> None:
    pixel.save(draw_varek(), "characters/varek/status.png")


if __name__ == "__main__":
    main()
