"""Full figures for the status screen: 96x128, standing on the bottom edge. They wear the heads of the busts."""

from __future__ import annotations

import math

import numpy as np

import make_busts_caelen as caelen
import make_busts_dogs as dogs
import make_busts_ellie as ellie
import palette
import pixel
import steady
from portrait import Easel, Mood, Part

R = palette.RAMPS
W, H = 96, 128
FLOOR = 126.4


def limb(e: Easel, ramp: str, points: list[tuple[float, float]], widths: list[float], shade: int = 2) -> Part:
    """An arm or a leg: light on its left, shade on its right and below."""
    p = Part(e, ramp, e.limb_mask(points, widths))
    for i in range(1, shade + 1):
        p.rim(1, i, 0)
    return p.rim(1, 0, 1).rim(3, -1, 0)


def boot(e: Easel, x: float, top: float, tip: float = 8, laces: int = 2) -> list[np.ndarray]:
    """A laced boot that points left, with a turned-down cuff. `x` is the middle of the ankle."""
    f = FLOOR
    shaft = e.part("leather", (x - 3.6, top), (x + 3.6, top), (x + 3.6, f - 6), (x + 4.4, f, 0), (x - tip, f, 0), (x - tip - 0.4, f - 3), (x - tip + 2.6, f - 5.6), (x - 3.6, f - 7.6))
    shaft.rim(1, 1, 0).rim(1, 2, 0).rim(1, 3, 0)
    shaft.strand(3, 2, (x - tip + 1, f - 3), (x - tip + 3.4, f - 4.8), (x - 3.4, f - 6))
    shaft.strand(3, 1.8, (x - 3.6, top + 3), (x - 3.4, f - 8))
    shaft.fill(shaft.mask & (np.arange(e.h)[:, None] >= f - 1), 0)
    for i in range(laces):
        y = top + 5.6 + i * 2.6
        shaft.pen(R["canvas"][3], (x - 2.6, y), (x - 0.4, y + 1))
    cuff = e.part("leather", (x - 4.4, top - 1), (x + 4, top - 1), (x + 5, top + 3), (x, top + 3.8), (x - 5.2, top + 2.6))
    cuff.fill(cuff.mask, 3).rim(2, 0, 1).rim(2, 1, 0).rim(1, 1, 0)
    return [shaft.layer(), cuff.layer()]


def frond(e: Easel, size: float, *points: tuple) -> np.ndarray:
    """A fern leaf: a curved rib with leaflets that grow shorter toward its curled tip, lit from above."""
    img = pixel.new(e.w, e.h)
    line = e.curve(list(points), closed=False)
    n = len(line) - 1
    steps = int(sum(math.dist(a, b) for a, b in zip(line, line[1:])) / 3)
    for k in range(steps):
        i = int(n * (k + 0.3) / steps)
        (x, y), (bx, by) = line[i], line[min(i + 1, n)]
        long = size * (1 - 0.75 * k / steps)
        for side in (1, -1):
            a = steady.arctan2(by - y, bx - x) + side * 0.9
            tip = (x + steady.cos(a) * long, y + steady.sin(a) * long)
            pixel.paint(img, e.strand(2.7, (x, y), tip, tip=True), R["leaf"][3 if tip[1] < y - 1 else 2])
    pixel.paint(img, e.pen(*points), R["leaf"][1])
    return pixel.inner_line(img, palette.LINE_OF)


GRIP = """
.SSSSS.
SAAAafS
SAaaaaf
SSSSSaS
SAaaaaS
SSSSSaS
.SaaafS
..SSSS.
"""
PALM = """
......SS..
.SS..SAaS.
SAASSAaaS.
SaaAAaaaS.
.SSaaaafS.
..SaaaffS.
...SSSS...
"""
LANTERN = """
....33....
...3443...
..134431..
.13333321.
.1zZZZyy1.
.1ZWWZyx1.
.1ZWWZyx1.
.1zZZyyx1.
.1xyyyxx1.
..133221..
...1221...
....11....
"""
BIRD = """
....nnnn........
...nNNnnn.......
..nNXnnnnn......
kknnnnnnnno.....
.kuunnnnnooo....
..uuuunnooooo...
..uuuuuoooonnoo.
..uuuuuuonno.ooo
...uuuuuuo....oo
....uuuu........
.....q.q........
"""
SATCHEL = """
.6666666666666..
698889888898876.
688888888888886.
69C888Y88888876.
6CYC8YWY8D8887.6
69C8h8Y8DWD8876.
687888h88D88776.
6677777777777766
.67888334888776.
.69888343888776.
.69888888888776.
.67888888887776.
..666666666666..
"""
SHELLS = """
.r....r..
.r....r..
oDo...r..
DCDo.oCo.
oDCo.DCD.
.oo..oDo.
.....ooo.
"""
CHARTS = """
...OOO...
..ODDCO..
OOODCcOO.
ODDCDDCO.
OCCcOCcO.
.OCcOCcO.
.OCcOCcO.
"""
SMALL_BROOCH = """
..111..
.13441.
1345521
1452541
1345531
.13321.
..111..
"""


def draw_ellie() -> np.ndarray:
    e = Easel(W, H, ellie.INK)
    lamp = {"z": R["moss"][3], "Z": R["moss"][4], "y": R["moss"][2], "x": R["moss"][1]}
    feathers = {"n": "#3f93d6", "N": "#7cc0ee", "o": "#24598f", "X": "#2f1b2e", "k": "#3a2a30", "q": "#a5703a", "u": R["cream"][3]}
    hide = dict(zip("6789", R["leather"])) | {"Y": R["amber"][3], "C": R["coral_pink"][3], "D": "#b9a0e0"}
    paper = dict(zip("OcCD", R["cream"]))
    shells = {"o": R["cream"][1], "D": R["cream"][3], "C": R["coral_pink"][3], "r": R["canvas"][2]}
    mood = Mood("wide", "high", "grin", bow=-4, extras=("blush",))

    def turn() -> None:
        e.pose(4, 13, 14, (33, 50))

    # The staff: twisted driftwood with a crook, a lantern in it and live ferns.
    pole = Part(e, "wood", e.limb_mask([(13, 126), (15, 104), (13.4, 82), (15.4, 64), (13.6, 50), (15, 44)], [2.6, 3.4, 3.8, 3.8, 4, 4.4]))
    pole.mask = pole.mask | e.limb_mask([(15, 45), (8.6, 39), (5.6, 30), (8.6, 22), (15, 19)], [4.4, 3.8, 3.4, 3, 2.4]) | e.limb_mask([(15, 45), (20.4, 41), (22, 35)], [4.2, 2.8, 1.6])
    pole.fill(pole.mask, 2).rim(1, 1, 0).rim(1, 0, 1).rim(3, -1, 0)
    for y in (48, 66, 96, 112):
        pole.pen(1, (11, y + 5), (18, y))
    pole.fill(pole.mask & (np.arange(H)[:, None] >= 72) & (np.arange(H)[:, None] <= 90), R["canvas"][2])
    for y in range(72, 91, 2):
        pole.pen(R["canvas"][1], (10, y + 1), (18, y))
    vine = pixel.new(W, H)
    for a, b in (((11, 70), (17.6, 65)), ((11, 58), (17.6, 53))):
        pixel.paint(vine, e.pen(a, b), R["leaf"][2])
    pixel.grid(vine, 18, 62, ".hh\nhhG\nGG.", ellie.INK)
    pixel.grid(vine, 7, 57, "hh.\nGhh\n.GG", ellie.INK)
    pixel.grid(vine, 18, 50, ".hh\nhhG\nGG.", ellie.INK)
    layers = [frond(e, 5.6, (13, 20), (8, 11), (3.6, 9.4), (2.6, 13)), frond(e, 6.6, (15, 20), (17.4, 9.6), (24, 4), (31, 5.6), (32, 10)),
              pole.layer(), e.layer(vine), e.stamp(LANTERN, 9, 24, False, lamp)]
    turn()
    layers += ellie.ponytail(e)
    e.pose()
    # Legs, rolled green socks, boots.
    for x, y in ((40, 0), (53, 0)):
        layers.append(limb(e, "skin", [(x, 98), (x, 112)], [6.6, 6.2]).layer())
        layers.append(Part(e, "green", e.limb_mask([(x - 1.2, 112), (x + 1.2, 112)], [4.4, 4.4])).rim(3, 0, -1).rim(1, 0, 1).layer())
        layers += boot(e, x, 114.4)
    # Underdress and tunic, split in front, with gold hems.
    under = e.part("cream", (37, 84), (55, 84), (60, 94), (64, 103.4, 0), (56, 105), (47, 104.4), (38, 105.4), (29.6, 103, 0), (33, 94))
    for x0, x1 in ((42, 38), (48, 48), (55, 59)):
        under.strand(1, 2.6, (x0, 90), (x1, 97), (x1, 106))
    under.rim(1, 0, 1)
    far = e.part("green", (37, 86, 0), (46.6, 86, 0), (43.8, 100, 0), (36.6, 100.8), (29.8, 98.4, 0), (33, 92))
    near = e.part("green", (46.6, 86, 0), (56, 86, 0), (61, 92), (64, 98.8, 0), (57, 101.2), (48.8, 100.4, 0))
    far.strand(3, 2.2, (37, 89), (33, 97), (31, 104))
    far.strand(1, 2.4, (43, 88), (40, 98), (40, 106))
    near.strand(3, 2, (49.6, 89), (51.6, 98), (52, 106))
    near.strand(1, 7, (57, 86), (62, 96), (64, 108))
    for p in (far, near):
        edge = p.mask & ~pixel.shift(p.mask, 0, -1)
        p.fill(pixel.shift(edge, 0, -1), R["brass"][2]).fill(pixel.shift(edge, 0, -3) & (np.arange(W) % 3 == 0), R["brass"][2])
    for x, y in ((37, 95), (54, 95.6)):
        for i in range(3):
            far.fill(e.pen((x, y - i * 2), (x - 2, y - i * 2 - 1)), R["brass"][2])
            near.fill(e.pen((x, y - i * 2), (x + 2, y - i * 2 - 1)), R["brass"][2])
    layers += [under.layer(), far.layer(), near.layer()]
    torso = e.part("green", (37, 66), (56, 66), (57, 76), (55.4, 88, 0), (37.6, 88, 0), (36.4, 76))
    torso.strand(3, 3, (39, 70), (38.6, 78), (39.4, 86))
    torso.strand(1, 6, (57, 70), (54, 78), (56, 90))
    torso.pen(R["brass"][2], (45, 70), (45, 82))
    layers.append(torso.layer(False))
    sash = Part(e, "green", e.limb_mask([(38.6, 85.4), (54.6, 85.8)], [6, 6]))
    sash.fill(sash.mask, 3).rim(2, 0, 1).rim(2, 1, 0).pen(1, (37, 86), (46, 87), (56, 85.6))
    rope = Part(e, "canvas", e.limb_mask([(37, 88), (46, 90.4), (57, 89)], [2.4, 2.4, 2.4]))
    rope.fill(rope.mask & ((np.arange(W) + np.arange(H)[:, None]) % 3 == 0), 1)
    layers += [sash.layer(), rope.layer(), e.stamp(SHELLS, 38, 91, False, shells)]
    strap = limb(e, "leather", [(39, 66), (48, 78), (60, 93)], [3, 3, 3], 1)
    layers += [strap.layer(), e.stamp(CHARTS, 62, 83, False, paper), e.stamp(SATCHEL, 54, 90, False, hide)]
    # The arm that holds the staff, and the one with the bluebird.
    layers.append(limb(e, "skin", [(27, 81), (18, 81)], [5, 4.6]).layer())
    layers.append(limb(e, "leather", [(23.4, 81), (21.4, 81)], [5, 5], 1).layer())
    sleeve = e.part("cream", (35, 66), (41, 70), (38, 79), (31, 86.4), (25.4, 86.6, 0), (24, 77, 0), (29, 73))
    sleeve.strand(1, 3, (39, 73), (35, 81), (27, 87))
    sleeve.strand(3, 2.4, (34, 69), (29, 75), (26, 79))
    sleeve.pen(R["brass"][2], (25.6, 78), (27, 85.6))
    layers += [sleeve.layer(), e.stamp(GRIP, 11, 77)]
    layers.append(limb(e, "skin", [(66, 81), (75, 77)], [5.4, 4.6]).layer())
    layers.append(limb(e, "leather", [(71, 79), (72.6, 78.2)], [5.4, 5.4], 1).layer())
    sleeve = e.part("cream", (55, 66), (60, 67.6), (66, 74), (70.6, 76, 0), (69, 86, 0), (62, 86.6), (56, 79))
    sleeve.strand(1, 4, (57, 74), (62, 82.4), (69, 86))
    sleeve.strand(3, 2.2, (60, 69), (65, 75), (69, 78))
    sleeve.pen(R["brass"][2], (69, 77.4), (67.6, 85.6))
    layers += [sleeve.layer(), e.stamp(PALM, 74, 71), e.stamp(BIRD, 75, 61.4, True, feathers)]
    # Neck, collar and shawl.
    neck = e.part("skin", (40, 56, 0), (40.4, 64), (39.6, 72, 0), (52.6, 72, 0), (51.4, 63), (51, 56, 0))
    neck.blob(1, (38, 58, 0), (41, 65), (52.6, 68, 0), (54, 56, 0))
    collar = e.part("green", (39.4, 62.4, 0), (41.6, 67), (45, 69.6), (49, 67), (52.6, 61.6, 0), (55, 65), (54, 74), (38, 74), (36.6, 66))
    collar.pen(R["brass"][2], (39, 63.6), (41.6, 68), (45, 70.6), (49.4, 68), (53, 62.6))
    shawl = e.part("cream", (37.4, 63.6, 0), (32.6, 66), (29.4, 71), (30, 76, 0), (36, 75.4), (43.6, 78.6), (46, 86, 0), (49, 80.4, 0), (52, 84.6, 0), (52.4, 77), (58, 77.6), (64, 76.4, 0), (63, 69), (58.6, 65), (54.2, 62.4, 0), (50.4, 68.4), (45, 72.6), (40, 69.6))
    shawl.strand(1, 3, (62.6, 72), (55, 75), (47, 76.6))
    shawl.strand(1, 2, (55.4, 65), (52, 70.6), (46, 74))
    shawl.strand(1, 1.8, (32, 72), (37, 73), (42, 75.4))
    shawl.strand(3, 2.4, (36.6, 65), (32, 68.6), (31, 73))
    shawl.strand(3, 2, (59, 67), (54, 72), (48, 74.6))
    shawl.strand(1, 1.6, (47.6, 78), (47.4, 84))
    layers += [neck.layer(), collar.layer(), shawl.layer(), e.stamp(SMALL_BROOCH, 39, 70)]
    turn()
    layers += ellie.head(e) + [e.stamp(ellie.NOSE, 21, 37)] + ellie.LOOK.draw(e, mood, ellie.FRECKLES)
    return pixel.stack(layers, palette.LINE_OF)


WAVE = """
....66.66....
.6669969966..
.69969969986.
.69968968986.
..6988888886.
..69888888866
..69888888996
..6988888886.
...68888876..
...67777776..
"""
HAND_DOWN = """
..6666666...
.699999886..
69998888886.
698888888876
698888888876
698698698876
698698698766
698698698766
.66.66.666..
"""
RAYS = """
......2......
..2...3...2..
...3..3..3...
2...34443...2
.33344544333.
...3455543...
.344555554432
"""
RUNES = (("2.2..2\n.22.22\n2.2..2", 60, 85), ("22..2\n.2.22\n.22.2", 78, 86), ("2.22\n22..\n.222", 63, 104), ("22.2\n.2.2\n2.2.", 76, 104))
GEM = """
.....3.....
.....4.....
..3.111.3..
...1yYx1...
..1yYWYx1..
341YWWYy143
..1yYYyx1..
...1xyx1...
..3.111.2..
.....3.....
.....2.....
"""
ROPE = """
.4333.
43..32
3....2
3....2
43..32
.4332.
..32..
..3.2.
"""
POUCH = """
.OOOOOOO.
OCDDCCCcO
OCCCCCCcO
OOCCCCcOO
OcOOCOOcO
OCCOOOCcO
OCDCCCCcO
OCCCCCccO
.OOOOOOO.
"""


def kite(e: Easel) -> list[np.ndarray]:
    """The sun shield, standing on its point, with the sword sheathed along its back."""
    blade = Part(e, "steel", e.limb_mask([(80, 84), (82.6, 74)], [4, 4]))
    grip = Part(e, "leather", e.limb_mask([(82.4, 74), (85, 64)], [3, 3]))
    grip.fill(grip.mask & (np.arange(H)[:, None] % 2 == 0), 1)
    guard = Part(e, "brass", e.limb_mask([(77.6, 72), (82.8, 72.6), (88.4, 75)], [2.6, 3, 2.6])).rim(3, 0, -1).rim(1, 0, 1)
    knob = Part(e, "brass", e.limb_mask([(85.6, 62), (85.6, 62)], [4, 4])).rim(3, 0, -1).rim(1, 1, 0)
    outer = [(72, 72, 0), (79, 76), (88.6, 78.6, 0), (90, 92), (85, 109), (73, 126.6, 0), (61, 109), (55.4, 92), (56, 78.6, 0), (65, 76)]
    rim = e.part("brass", *outer)
    rim.rim(1, 1, 0).rim(1, 0, 1).rim(3, -1, 0).rim(3, 0, -1)
    inside = [(72 + (x - 72.4) * 0.8, 96 + (y - 97) * 0.83, *rest) for x, y, *rest in outer]
    face = e.part("steel", *inside)
    face.blob(3, (56, 76), (72, 74), (72, 96), (58, 96))
    face.blob(1, (73, 97), (90, 97), (84, 112), (73, 126))
    face.strand(4, 1.6, (62, 84), (60.6, 92), (63, 100))
    ribs = e.pen((72, 72), (72.4, 126)) | e.pen((73, 72), (73.4, 126)) | e.pen((55, 96), (90, 96))
    face.fill(ribs, R["brass"][2])
    return [blade.layer(), grip.layer(), guard.layer(), knob.layer(), rim.layer(), face.layer(),
            *(e.stamp(rows, x, y, False, {"2": R["brass"][1]}) for rows, x, y in RUNES), e.stamp(GEM, 67.4, 91, True, {"x": R["amber"][1], "y": R["amber"][2], "Y": R["amber"][3], "W": R["amber"][4]})]


def draw_caelen() -> np.ndarray:
    e = Easel(W, H, caelen.INK)
    rope = dict(zip("1234", R["canvas"]))
    linen = dict(zip("OcCD", R["cream"]))
    mood = Mood("open", "calm", "smile", bow=-3)
    # The cloak hangs to his ankles, its hem already torn.
    cloak = e.part("blue", (38, 57), (60, 57), (68, 66), (73, 84), (77, 104), (80, 116, 0), (74, 113.6), (71, 118, 0), (66, 114), (56, 117), (44, 114), (38, 118.4, 0), (34, 113.4), (27.4, 116.6, 0), (28.6, 100), (30, 80))
    cloak.fill(cloak.mask, 1)
    cloak.strand(2, 5, (31.6, 72), (31, 94), (30.6, 114))
    cloak.strand(3, 1.8, (31, 80), (30, 98), (29.6, 112))
    cloak.strand(0, 1.6, (36, 90), (35.6, 104), (36.6, 116))
    cloak.strand(2, 3, (70, 80), (73.6, 100), (76, 114))
    layers = [cloak.layer()]
    for x in (41, 54):
        layers.append(limb(e, "umber", [(47.6 + (x - 47.6) * 0.8, 92), (x, 112)], [9, 7.6], 3).layer())
        layers += boot(e, x, 110, laces=3)
    lace = pixel.new(W, H)
    pixel.paint(lace, e.pen((39, 116), (35, 116), (33, 119), (34, 123)), R["canvas"][3])
    layers.append(lace)
    # Tunic with blue borders and gold thread.
    for points in (((37.6, 82, 0), (47.6, 82, 0), (45.4, 103, 0), (38, 104), (30.6, 101.6, 0), (33.6, 92)), ((47.6, 82, 0), (58, 82, 0), (62, 92), (65, 102, 0), (57.6, 104.4), (49.4, 103.4, 0))):
        skirt = e.part("cream", *points)
        x = points[0][0]
        skirt.strand(1, 2.4, (x + 4, 86), (x + 2.6, 94), (x + 2.6, 105))
        skirt.strand(3, 2.2, (x + 1.6, 86), (x - 1.4, 95), (x - 3, 101))
        if x > 40:
            skirt.strand(1, 5, (59, 84), (62, 94), (64, 104))
        band = skirt.mask & ~pixel.shift(skirt.mask, 0, -4)
        gold = pixel.shift(skirt.mask & ~pixel.shift(skirt.mask, 0, -1), 0, -4) & skirt.mask
        skirt.fill(band, R["blue"][2]).fill(gold, R["brass"][2]).fill(pixel.shift(gold, 0, 2) & (np.arange(W) % 3 == 0), R["brass"][3])
        layers.append(skirt.layer())
    # Breastplate with the rising sun, belt, pouch and rope.
    plate = e.part("leather", (37, 60), (59, 60), (60.4, 70), (57.4, 83, 0), (47.6, 85), (38, 83, 0), (35.6, 70))
    plate.strand(3, 3, (39, 62), (37.6, 70), (39, 80))
    plate.strand(1, 7, (60.6, 62), (59, 74), (56, 86))
    plate.pen(1, (37, 79), (47.6, 81), (58, 79))
    belt = Part(e, "leather", e.limb_mask([(37.4, 85), (47.6, 87), (58.4, 85)], [4.4, 4.4, 4.4]))
    belt.fill(belt.mask, 1).rim(2, 0, -1)
    layers += [plate.layer(), e.stamp(RAYS, 40, 72), belt.layer(), e.stamp("3443\n4114\n4114\n3223", 45, 85, True),
               e.stamp(POUCH, 34, 87, False, linen), e.stamp(ROPE, 48, 89, True, rope)]
    # He waves with one hand and leans on the shield with the other.
    arm = limb(e, "cream", [(34, 68), (25, 79), (23, 80)], [9, 8, 7.6], 3)
    arm.strand(1, 1.6, (30, 70), (32, 74))
    bracer = limb(e, "leather", [(23, 79), (18.6, 68)], [8, 6.4], 2)
    bracer.fill(e.pen((14, 72), (22, 69)) | e.pen((18, 80), (27, 76)), R["brass"][2])
    layers += [arm.layer(), bracer.layer(), e.stamp(WAVE, 11, 56)]
    guard = e.part("steel", (40, 57), (33, 58), (27.6, 62.6), (26, 70), (28, 74.6, 0), (36, 72.6), (41, 68))
    guard.strand(3, 4.4, (38, 59), (32, 61), (28.4, 67))
    guard.strand(4, 1.6, (34.6, 60), (30.6, 63))
    guard.strand(1, 3, (41, 64), (37, 70), (30, 73))
    guard.pen(R["brass"][2], (27, 68), (33, 69), (41, 65))
    guard.pen(R["brass"][1], (27, 69), (33, 70), (41, 66))
    layers.append(guard.layer())
    layers += kite(e)
    bracer = limb(e, "leather", [(62, 70), (71, 68.4)], [7, 6], 2)
    bracer.fill(e.pen((69, 64), (69, 74)), R["brass"][2])
    layers += [bracer.layer(), e.stamp(HAND_DOWN, 70, 66)]
    # Neck, collar and the cloak's folds with two clasps.
    neck = e.part("skin", (40, 46, 0), (40.4, 54), (39, 64, 0), (56, 64, 0), (54, 54), (54, 46, 0))
    neck.blob(1, (38, 46, 0), (40.4, 55), (46, 58), (55, 59.6, 0), (56, 46, 0))
    far = e.part("cream", (39.6, 53, 0), (37, 56), (40, 62, 0), (46, 66, 0), (43, 59)).strand(1, 1.6, (40, 55), (42, 60), (45.6, 65))
    near = e.part("cream", (53.6, 50.6, 0), (58, 54), (55, 60), (46, 66.4, 0), (49.6, 60)).strand(1, 2.4, (57.6, 54), (54, 60.6), (47, 65.6))
    left = e.part("blue", (38, 54.4, 0), (32, 56.6), (30.4, 60), (34, 64), (43.6, 69, 0), (45.6, 65, 0), (40, 60.6))
    left.strand(3, 2, (37.6, 56), (33, 58), (33.6, 61)).strand(1, 1.8, (37.6, 58.4), (39.6, 63), (44, 68))
    right = e.part("blue", (57, 51.6, 0), (62.6, 54.6), (68, 59.6), (70.6, 67), (68, 72.6, 0), (62, 70), (54, 71.4), (44.6, 70.6, 0), (44.6, 67, 0), (52, 64.4), (56, 58.6))
    right.strand(1, 5, (69, 64), (62, 69), (48, 71)).strand(1, 2, (62, 56), (58, 62.4), (48, 68)).strand(0, 1.2, (66, 60), (60, 66), (52, 69))
    right.strand(3, 2, (58, 54), (56, 60.6), (48, 66.4)).strand(3, 1.8, (62, 55.4), (66.4, 59.6), (68.6, 65))
    layers += [neck.layer(), far.layer(), near.layer(), left.layer(), right.layer(), e.stamp(CLASP, 34, 58), e.stamp(CLASP, 57, 60)]
    e.pose(3, 14, 3, (34, 52))
    skull = caelen.head(e)
    out = skull[:1] + layers + skull[1:]
    return pixel.stack(out + caelen.LOOK.draw(e, mood) + [e.stamp(caelen.NOSE, 20, 37), e.stamp(caelen.PLASTER, 30, 38.4)], palette.LINE_OF)


CLASP = """
.111.
13442
14533
13322
.121.
"""
CUFF = """
.6666666666.
688999988776
634444444326
63cC43cC4326
63CZ43CZ4326
634444444326
622222222216
688888877776
.6666666666.
"""
ROSE = """
.....1.....
....141....
..1.141.1..
...13431...
.113454311.
14445554421
.113454211.
...13321...
..1.131.1..
....121....
.....1.....
"""
BOTTLE = """
.68.
.66.
gGhg
gGhg
gGGg
gGGg
gggg
"""
GREAVE = """
..111111111..
.13444444431.
1344iiiii4321
134iioYiii321
134ioiiYii321
134iioYoii321
134iiiYiii321
134iYYoYYi321
134iiiYiii321
134iioYoii321
134ioiiYii321
134iioYiii321
.134iiiii321.
..1344i4321..
...1133211...
.....111.....
"""


SCROLL = """
.222....
2...2...
2.2..2..
.22..2..
....2...
..22..22
.2......
"""


def paw(e: Easel, fur: str, x: float, width: float, floor: float = FLOOR) -> np.ndarray:
    """Four pale toes pointing left. `x` is the middle of the leg."""
    p = e.part(fur, (x - width / 2 - 1.8, floor, 0), (x - width / 2 - 2.6, floor - 3.6), (x - width / 2 + 1, floor - 6.6), (x + width / 2, floor - 6), (x + width / 2 + 0.8, floor, 0))
    p.rim(1, 1, 0).rim(1, 2, 0).rim(1, 0, 1).rim(3, 0, -1)
    for i in range(3):
        toe = x - width / 2 + 0.4 + i * (width / 3 + 0.2)
        p.pen(0, (toe, floor - 3), (toe - 0.4, floor))
    return p.layer()


def draw_champ() -> np.ndarray:
    d = dogs.CHAMP
    e = Easel(W, H, dogs.inks(d.fur, d.glow))
    ox, oy = 7, 22
    hide = dict(zip("6789", R["leather"]))

    def fur(points: list[tuple[float, float]], widths: list[float], far: bool = False, stripes: tuple = (), joint: int = 0) -> np.ndarray:
        """A leg or the tail. Above row `joint` it has no line of its own and belongs to the body."""
        p = Part(e, "brindle", e.limb_mask(points, widths))
        if far:
            p.fill(p.mask, 1).rim(2, -1, 0)
        else:
            p.rim(1, 1, 0).rim(1, 2, 0).rim(3, -1, 0)
        for path in stripes:
            p.strand(0 if far else 1, 2.6, *path)
        img = p.layer()
        above = img[:joint]
        above[above[..., 3] == pixel.INNER] = 0
        return img

    # Lean and restless: high thin tail, long legs, narrow waist, one paw already lifted.
    layers = [fur([(82, 66), (89, 58), (91.6, 47), (90, 36), (86, 28)], [6.6, 5.4, 4.6, 3.6, 2],
                  stripes=(((83, 61), (92, 64)), ((85, 54), (95, 56)), ((86, 47.6), (95.6, 48)), ((86.6, 41.6), (95, 41))))]
    tip = Part(e, "brindle", e.limb_mask([(90.6, 38), (89, 33), (86, 28)], [4, 3.2, 2]))
    layers.append(tip.fill(tip.mask, 1).rim(0, 1, 0).layer(False))
    layers += [fur([(70, 82), (66, 96), (71.6, 108), (69, 121)], [13, 8.6, 6, 5.6], True, (((60, 92), (66, 95), (73, 94)), ((64, 103), (70, 105), (76, 104)), ((65, 112), (74, 114)))), paw(e, "white", 68.4, 7, 124.4)]
    layers += [fur([(30, 82), (22.6, 96), (24, 106)], [11, 8, 6.6], True, (((18, 92), (24, 94)),)), paw(e, "white", 22.6, 6.6, 113)]
    layers += [fur([(80, 76), (77.6, 96), (85.6, 109), (83, 121)], [19, 10.6, 6.4, 6], stripes=(((92, 80), (86, 84), (80, 93)), ((72, 88), (77, 91), (78, 97)), ((90, 90), (84, 95), (82, 101)), ((74, 100), (80, 103), (83, 109)), ((92, 105), (86, 107), (80, 113)), ((79, 115), (90, 117)))),
               paw(e, "white", 82.4, 7)]
    trunk = e.part("brindle", (22, 64), (32, 56), (50, 54), (62, 57), (76, 59), (87, 65), (89, 76), (84, 85), (73, 87), (64, 92), (54, 100), (40, 103), (27, 98), (20, 84))
    trunk.blob(1, (90, 78), (76, 82), (62, 86), (48, 96), (30, 98), (40, 108), (70, 100), (92, 90))
    for path in (((60, 57), (63, 66), (60, 76)), ((67, 58), (70.6, 68), (67, 80)), ((74, 59), (78, 68), (75, 78)), ((81, 62), (85, 69), (83, 77)), ((56, 78), (59, 86), (56, 94)), ((63, 80), (66, 85), (63, 91)),
                 ((22, 80), (25, 88), (24, 94)), ((87, 66), (88, 74), (84, 82)), ((71, 78), (74, 83), (70, 88)), ((79, 77), (81, 81), (77, 85)), ((44, 78), (50, 80), (55, 86))):
        trunk.strand(0, 2.6, *path)
    trunk.strand(3, 2, (64, 58.6), (74, 60.6), (84, 65))
    layers.append(trunk.layer())
    white = e.part("white", (28, 84), (36, 82), (42, 90), (40, 101, 0), (35, 98.6), (31, 101.6, 0), (27, 94))
    layers.append(white.rim(1, 1, 0).rim(1, 2, 0).layer(False))
    layers += [fur([(48, 82), (48, 100), (46.4, 121)], [14, 9, 7.4], stripes=(((57, 88), (50, 91), (44, 90)), ((57, 95), (50, 98), (43, 97)), ((52, 112), (46, 115), (41, 114))), joint=94), paw(e, "white", 45.6, 8)]
    glow = {"c": R["cyan"][1], "C": R["cyan"][3], "Z": R["cyan"][4]}
    layers += [e.stamp(CUFF, 40.6, 102, False, hide | glow), e.stamp(CUFF, 17, 95, False, hide | glow)]
    # Harness with a brass compass rose, and the saddle pack with charts and a bottle.
    for path in (((22, 82), (28, 92), (37, 98)), ((37, 98), (48, 90), (58, 74), (62, 58)), ((62, 58), (61, 76), (64, 92))):
        layers.append(limb(e, "leather", list(path), [4] * len(path), 1).layer())
    layers.append(e.stamp(ROSE, 32, 91))
    pack = e.part("canvas", (60, 57, 0), (80, 58, 0), (82.6, 66), (82, 76, 0), (71, 78), (60.6, 76.6, 0), (59, 66))
    pack.rim(1, 1, 0).rim(1, 2, 0).rim(1, 0, 1).rim(1, 0, 2).rim(3, -1, 0)
    flap = e.part("canvas", (59, 56, 0), (81, 57, 0), (83, 65.6, 0), (72, 69.4), (58, 66.6, 0))
    flap.rim(1, 0, 1).rim(3, 0, -1).rim(3, 0, -2).rim(1, 1, 0)
    roll = Part(e, "cream", e.limb_mask([(60, 52.6), (78, 53.6)], [6.4, 6.4])).rim(1, 0, 1).rim(1, 0, 2).rim(3, 0, -1)
    layers += [roll.layer(), e.stamp(".1.\n1C1\n.1.", 58.4, 51.6, False, {"1": R["cream"][1], "C": R["cream"][3]}), pack.layer(), flap.layer()]
    for x in (64.6, 75):
        layers.append(limb(e, "leather", [(x, 51.4), (x + 0.4, 62), (x, 73)], [2.6, 2.6, 2.6], 1).layer())
        layers.append(e.stamp("343\n414\n323", x - 1.4, 68))
    layers.append(e.stamp(BOTTLE, 80, 67, False, hide | dict(zip("gGh", (R["green"][0], R["green"][2], R["green"][3])))))
    e.pose(0, ox, oy)
    layers += dogs.knot_ends(e, d) + dogs.bandana(e, d) + dogs.charm(e, d)
    e.pose(3, ox, oy, (28, 40))
    return pixel.stack(layers + dogs.head(e, d, dogs.Mood("open", "high", "smile")), palette.LINE_OF)


def draw_sophie() -> np.ndarray:
    d = dogs.SOPHIE
    e = Easel(W, H, dogs.inks(d.fur, d.glow))
    ox, oy = 9, 29
    # She sits like a boulder: a wide chest, two thick legs, tail low on the ground.
    tail = limb(e, "redbrown", [(82, 117), (89, 122), (93, 118)], [7, 5, 2.6])
    back = e.part("redbrown", (34, 66), (58, 58), (69, 68), (78, 84), (87, 101), (89.6, 116), (86, 126.4, 0), (40, 126.4, 0), (28, 104), (24, 80))
    back.strand(1, 12, (74, 72), (88, 96), (92, 126))
    back.strand(3, 3, (64, 66), (74, 82), (82, 98))
    thigh = e.part("redbrown", (62, 98), (72, 91), (83, 95), (88.6, 108), (86.6, 122), (78, 126.4, 0), (58, 126.4, 0), (57, 112))
    thigh.strand(1, 8, (88, 100), (88, 116), (76, 127))
    thigh.strand(3, 3, (62, 104), (68, 95), (77, 94))
    layers = [tail.layer(), back.layer(), thigh.layer(), paw(e, "redbrown", 64, 13)]
    front = e.part("redbrown", (24, 70), (40, 62), (58, 68), (62, 84), (59, 100), (42, 108), (26, 102), (18.6, 88))
    front.strand(3, 4, (22, 80), (21, 88), (25, 98))
    front.strand(1, 9, (62, 78), (59, 96), (44, 107))
    layers.append(front.layer())
    for x in (29, 51.6):
        leg = Part(e, "redbrown", e.limb_mask([(x + 1, 92), (x + 0.6, 108), (x, 122)], [16, 13, 12]))
        leg.rim(3, -1, 0).rim(3, -2, 0)
        for i in range(1, 4):
            leg.rim(1, i, 0)
        layers += [leg.layer(), paw(e, "white", x - 0.4, 13)]
        layers.append(e.stamp(GREAVE, x - 6, 103, False, {"i": R["iron"][1], "o": R["amber"][1], "Y": R["amber"][3]}))
    # Tooled breastplate with the sun stone, and brass-edged plates over her shoulder.
    for path in (((20, 78), (27, 90)), ((62, 74), (52, 90)), ((66, 66), (69, 82), (66, 98))):
        layers.append(limb(e, "leather", list(path), [5] * len(path), 1).layer())
    plate = e.part("leather", (21, 80, 0), (40, 76), (60, 79, 0), (58, 90), (50, 100), (40.6, 107, 0), (31, 100), (23, 90))
    plate.rim(3, -1, 0).rim(1, 1, 0).rim(1, 2, 0).rim(1, 0, 1)
    scroll = e.stamp(SCROLL, 48.6, 84.6)[..., 3] > 0
    plate.fill(scroll | pixel.shift(scroll[:, ::-1], -14, 2), R["brass"][2])
    white = [e.part("white", (20.6, 87), (23.4, 88), (25.4, 95), (23, 99), (20.4, 94)).layer(False), e.part("white", (56, 90), (60, 86), (60.6, 92), (57, 97), (54, 96)).rim(1, 1, 0).layer(False)]
    shoulder = e.part("leather", (61, 70, 0), (69, 72), (74.6, 80), (75, 90, 0), (67, 87), (61.6, 79))
    shoulder.rim(R["brass"][2], 1, 0).rim(R["brass"][2], 0, 1).rim(R["brass"][3], 0, -1)
    layers += white + [shoulder.layer(), plate.layer()]
    e.pose(0, ox, oy)
    layers += dogs.knot_ends(e, d) + dogs.bandana(e, d)
    e.pose()
    layers.append(e.stamp(dogs.SUN, 35, 88, True))
    e.pose(2, ox, oy, (28, 40))
    return pixel.stack(layers + dogs.head(e, d, dogs.Mood("open", "calm", "grin")), palette.LINE_OF)


FIGURES = {"ellie": draw_ellie, "champ": draw_champ, "sophie": draw_sophie, "caelen": draw_caelen}


def main() -> None:
    for who, draw in FIGURES.items():
        pixel.save(draw(), f"characters/{who}/status.png")


if __name__ == "__main__":
    main()
