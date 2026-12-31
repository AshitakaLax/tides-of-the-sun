"""What the people of Glasswater are testing: kites, soap bubbles, sparks, an octopus, a cake. And the lights of the
night of the red lantern."""

from __future__ import annotations

import numpy as np

import pixel
import steady
from glasswater_domes import AMBER, BRASS, CRYSTAL, GLASS, IRON, RAD, SLEEP, STONE, WALK
from glasswater_things import CHALK, CREAM, LEAF, PINK, ROYAL, SEA, SHADE, SIGNAL, STEEL, TILE, WOOD, Thing
from houses import RAMP, blend

RED, GLOW, SHOAL = RAMP["beacon_red"], RAMP["lit_floor"], RAMP["lagoon"]
ROSE = RAMP["coral_pink"]


# In the water --------------------------------------------------------------------------------------

def _tank(f: Thing, x: int, y: int, w: int, h: int, frame: int, lid: bool = True) -> tuple[np.ndarray, np.ndarray]:
    """A glass tank on two brass floats: what is behind the inhabitant, and what is in front of it."""
    back, front = f.blank(), f.blank()
    pixel.rect(back, x, y, w, h, SEA[2])
    pixel.rect(back, x, y, w, 5, SHOAL[2])
    pixel.rect(back, x, y + h - 4, w, 4, RAMP["atoll_sand"][2])
    pixel.rect(back, x, y + h - 5, w, 1, RAMP["atoll_sand"][3])
    for k in range(3):
        by = y + h - 7 - (frame * 3 + k * 7) % (h - 8)
        pixel.put(back, x + 4 + k * (w // 3), by, SHOAL[4])
    pixel.rect(front, x - 1, y - 2, 2, h + 3, BRASS[2])
    pixel.rect(front, x - 1, y - 2, 1, h + 3, BRASS[4])
    pixel.rect(front, x + w - 1, y - 2, 2, h + 3, BRASS[2])
    pixel.rect(front, x + w, y - 2, 1, h + 3, BRASS[1])
    pixel.rect(front, x - 1, y + h, w + 2, 2, BRASS[1])
    if lid:
        pixel.rect(front, x - 2, y - 3, w + 4, 2, BRASS[3])
        pixel.rect(front, x - 2, y - 1, w + 4, 1, BRASS[1])
    for k in range(6):
        pixel.put(front, x + 3 + k, y + 8 - k, SHOAL[4])
        pixel.put(front, x + 6 + k, y + 8 - k, SHOAL[3])
    bob = (0, 1, 1, 0)[frame]
    floats = [f.limb([(x + 3, y + h + 5), (x + w - 3, y + h + 5)], [6, 6], "crown_brass", lit=1, dark=2)]
    wave = f.blank()
    pixel.rect(wave, x - 3 - bob, y + h + 8, w + 6 + 2 * bob, 1, SEA[3])
    pixel.rect(wave, x + 2 + bob, y + h + 10, w - 6, 1, SEA[1])
    return f.merge([wave, *floats, f.layer(back)]), f.layer(front)


OCTOPUS = {
    "awake": ("....33333....\n...3222222...\n..322222222..\n..322222222..\n..2ww22ww22..\n..2wk22kw22..\n..222222222..\n...2221222...", "....33333....\n...3222222...\n..322222222..\n..322222222..\n..2ww22ww22..\n..2kw22wk22..\n..222222222..\n...2221222..."),
    "asleep": ("....33333....\n...3222222...\n..322222222..\n..322222222..\n..222222222..\n..2kk22kk22..\n..222222222..\n...2222222...",) * 2,
}


def octopus_tank(state: str, frame: int) -> np.ndarray:
    """Test tank four. The one inside has been marking the researchers' work, and it uses red."""
    f = Thing(3, 4)
    back, front = _tank(f, 5, 14, 38, 34, frame, lid=False)
    r = ROSE
    ink = {"3": r[3], "2": r[2], "1": r[1], "w": WALK[4], "k": "#2b1834"}
    y = 22 + ((0, 1, 1, 0)[frame] if state == "awake" else 7)
    head = f.grid(OCTOPUS[state][frame // 2], ink, 17, y)
    arms = []
    for k in range(6):
        x0 = 19 + k * 2
        reach = (k - 2.5) * 4.2
        sway = 1.6 * float(steady.sin((frame + k) * 90 * RAD)) if state == "awake" else 0
        tip = (x0 + reach + sway, min(y + 17 - abs(k - 2.5) * 1.2, 44))
        if state == "awake" and k == 5:  # this one holds the chalk
            tip = (36, 9 + (frame % 2))
            arms.append(f.limb([(x0, y + 7), (34, 26), (36, 16), tip], [3, 3, 2.4, 2], "coral_pink", lit=0))
        else:
            arms.append(f.limb([(x0, y + 7), (x0 + reach * 0.7, y + 12), tip], [3, 2.6, 2], "coral_pink", lit=0))
    layers = [back, *arms[:5], head, front]
    if state == "awake":
        slate = f.blank()
        pixel.rect(slate, 24, 1, 15, 9, CREAM[3])
        pixel.grid(slate, 26, 3, "....r..rr\n...r..r..\nr.r...rr.\n.r....r..", {"r": RED[2]})
        layers += [f.layer(slate), arms[5]]
    return f.done(layers)


def chest_tank(open_: bool) -> np.ndarray:
    """A chest that somebody has put to the test: it is in a floating tank, and it is still dry."""
    f = Thing(2, 2)
    wood, img = RAMP["wood"], f.blank()
    back, front = _tank(f, 4, 8, 24, 14, 0, lid=not open_)
    if open_:
        pixel.rect(img, 9, 7, 14, 5, wood[1])
        pixel.rect(img, 9, 7, 14, 1, BRASS[3])
        pixel.rect(img, 9, 12, 14, 2, "#2b1a26")
    else:
        pixel.rect(img, 9, 10, 14, 4, wood[3])
        pixel.rect(img, 9, 10, 14, 1, wood[4])
    pixel.rect(img, 9, 14, 14, 6, wood[2])
    pixel.rect(img, 9, 14, 14, 1, BRASS[3] if open_ else BRASS[1])
    for x in (9, 21):
        pixel.rect(img, x, 10 if not open_ else 14, 2, 10 if not open_ else 6, BRASS[2])
    pixel.rect(img, 15, 13, 2, 3, BRASS[4])
    lid = []
    if open_:  # the lid of the tank leans at its side
        lid = [f.limb([(26, 7), (30, 1)], [2, 2], "crown_brass")]
    return f.done([back, f.layer(img), front, *lid])


def fish(frame: int) -> np.ndarray:
    """The shadows of three fish on their way west."""
    img = pixel.new(32, 16)
    dark = blend(SEA[2], SEA[1], 0.75)
    for x, y, k in ((3, 4, 0), (14, 9, 1), (20, 2, 2)):
        tail = (0, 1, 0, -1)[(frame + k) % 4]
        pixel.rect(img, x + 1, y, 6, 1, dark)
        pixel.rect(img, x, y + 1, 8, 2, dark)
        pixel.rect(img, x + 1, y + 3, 6, 1, dark)
        pixel.rect(img, x + 8, y + 1 + tail, 2, 1, dark)
        pixel.rect(img, x + 9, y + tail, 1, 4, dark)
    return img


def toy_boat(frame: int) -> np.ndarray:
    """A boat with a clockwork oar. It was to cross the lagoon by itself, and it does, but always in the same direction."""
    f = Thing(1, 1)
    up = (0, 0, 1, 1)[frame]
    hull = f.grid("......3...\n.....33...\n....333...\n...3333...\n..33331...\n.....1....\n2222222222\n.22222221.\n..111111..", {"3": CREAM[3], "1": WOOD[1], "2": TILE[2]}, 3, 4 - up)
    wave = f.blank()
    pixel.rect(wave, 2 + frame % 2, 14, 12, 1, SEA[4 if frame % 2 else 3])
    oar = f.grid(("1..\n.1.\n..2", ".1.\n.1.\n.2.", "..1\n.1.\n2..", ".1.\n.1.\n.2.")[frame], {"1": BRASS[3], "2": BRASS[1]}, 6, 9 - up, line=False)
    return f.done([hull, oar, wave])


# On the Proving Deck -------------------------------------------------------------------------------

def kite(frame: int) -> np.ndarray:
    """A box kite on a wire, with a brass bell to catch lightning. On a clear day it catches the bell only."""
    f = Thing(4, 9)
    dx, dy = ((0, 0), (1, 1), (2, 0), (1, -1))[frame]
    r, c = RAMP["royal_blue"], CREAM
    wire = f.blank()
    x0, y0, x1, y1 = 44, 128, 24 + dx, 46 + dy
    for k in range(120):
        t = k / 119
        x = x0 + (x1 - x0) * t + 7 * float(steady.sin(t * np.pi))
        y = y0 + (y1 - y0) * t
        pixel.put(wire, round(x), round(y), WALK[0] if k % 3 else WALK[4])
    frame_ = []
    for ox, oy in ((0, 0), (0, 22)):
        box = f.blank()
        front = pixel.poly(f.w, f.h, [(9 + dx, 12 + oy + dy), (29 + dx, 8 + oy + dy), (31 + dx, 20 + oy + dy), (11 + dx, 24 + oy + dy)])
        side = pixel.poly(f.w, f.h, [(29 + dx, 8 + oy + dy), (38 + dx, 13 + oy + dy), (40 + dx, 25 + oy + dy), (31 + dx, 20 + oy + dy)])
        top = pixel.poly(f.w, f.h, [(9 + dx, 12 + oy + dy), (29 + dx, 8 + oy + dy), (38 + dx, 13 + oy + dy), (18 + dx, 17 + oy + dy)])
        pixel.paint(box, top, r[1])
        pixel.paint(box, front, c[3])
        pixel.paint(box, front & ((f.xx - dx) // 5 % 2 == 0), TILE[2])
        pixel.paint(box, side, c[1])
        pixel.paint(box, side & ((f.xx - dx) // 3 % 2 == 0), TILE[1])
        frame_.append(f.layer(box))
    sticks = [f.limb([(a + dx, b + dy), (a + 3 + dx, b + 38 + dy)], [1.6, 1.6], "wood", dark=0) for a, b in ((9, 11), (29, 7), (38, 12))]
    tail = f.blank()
    for k in range(5):
        x, y = 16 + dx + (k % 2) * 3 + (frame + k) % 2, 48 + dy + k * 5
        pixel.rect(tail, x, y, 4, 2, PINK[2 + k % 2])
        pixel.put(tail, x + 1, y + 3, WALK[1])
    bell = f.grid("..3..\n.322.\n.322.\n32221\n..1..", {"3": BRASS[4], "2": BRASS[2], "1": BRASS[1]}, 22 + dx, 45 + dy)
    drum = [f.slab(34, 136, 22, 2, "white_walk", 4), f.rod(37, 124, 137, "crown_brass"), f.rod(51, 124, 137, "crown_brass"),
            f.limb([(40, 129), (50, 129)], [9, 9], "wood"), f.grid("1\n1\n1\n1", {"1": SHADE}, 45, 126, line=False), f.limb([(54, 129), (58, 125 + frame % 2 * 6)], [2, 2], "crown_brass")]
    return f.done([wire, tail, *sticks, *frame_, bell, *drum], (48, 142, 14, 1.8))


def bubble_machine(running: bool, frame: int) -> np.ndarray:
    """A brass trumpet, a treadle and a tub of soap. It answers no question at all, and it has the largest budget."""
    f = Thing(3, 4)
    tub = f.blank()
    pixel.rect(tub, 6, 48, 26, 11, WALK[2])
    pixel.rect(tub, 6, 48, 26, 1, WALK[4])
    pixel.rect(tub, 6, 52, 26, 2, BRASS[2])
    pixel.rect(tub, 29, 49, 3, 10, WALK[1])
    pixel.rect(tub, 8, 46, 22, 2, SHOAL[3])
    for x in (9, 14, 19, 25):
        pixel.rect(tub, x, 45, 3, 2, WALK[4])
    wheel = f.brass_wheel(36, 50, 8, frame * 9 if running else 0)
    horn = f.blank()
    pixel.paint(horn, pixel.poly(f.w, f.h, [(14, 46), (18, 46), (19, 34), (27, 26), (10, 22), (14, 34)]), BRASS[2])
    pixel.paint(horn, pixel.poly(f.w, f.h, [(14, 46), (15, 46), (16, 34), (14, 24), (10, 22), (14, 34)]), BRASS[3])
    mouth = ((f.xx + 0.5 - 18.5) / 9.5) ** 2 + ((f.yy + 0.5 - 24 - (f.xx - 18) * 0.24) / 3.2) ** 2 < 1
    pixel.paint(horn, mouth, BRASS[4])
    pixel.paint(horn, ((f.xx + 0.5 - 18.5) / 7.5) ** 2 + ((f.yy + 0.5 - 24 - (f.xx - 18) * 0.24) / 2.0) ** 2 < 1, BRASS[0])
    bubbles = f.blank()
    if running:
        for k, (x, r) in enumerate(((16, 3), (24, 2), (12, 2), (20, 4), (28, 3))):
            y = 22 - (frame * 5 + k * 9) % 26
            _bubble(bubbles, x + (y // 6) % 2, y, min(r, 1 + (22 - y) // 4))
    return f.done([f.layer(tub), wheel, f.layer(horn), bubbles], (24, 59, 18, 2))


def _bubble(img: np.ndarray, cx: int, cy: int, r: int) -> None:
    """A ring of light, pink below and blue above, with a window in it."""
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    d = steady.hypot(xx - cx, yy - cy)
    ring = np.abs(d - r) < 0.55
    pixel.paint(img, ring, CRYSTAL[3])
    pixel.paint(img, ring & (xx + yy > cx + cy), RAMP["ribbon_pink"][3])
    pixel.paint(img, ring & (xx + yy > cx + cy + r), RAMP["ribbon_lilac"][3])
    if r > 2:
        pixel.put(img, cx - r // 2, cy - r // 2, WALK[4])
        pixel.put(img, cx - r // 2 + 1, cy - r // 2, WALK[4])


def soap_bubble(frame: int) -> np.ndarray:
    img = pixel.new(16, 16)
    _bubble(img, 7 + (0, 1, 1, 0)[frame], 7 + (0, 0, 1, 1)[frame], 5)
    return img


def spark_coil(running: bool, frame: int) -> np.ndarray:
    """Two brass balls that do not get along."""
    f = Thing(3, 3)
    base = f.slab(5, 36, 38, 4, "wood", 5)
    coils = []
    for x in (13, 35):
        coils.append(f.limb([(x, 36), (x, 18)], [8, 7], "copper", lit=1, dark=2))
        lines = f.blank()
        for y in range(19, 36, 3):
            pixel.rect(lines, x - 4, y, 8, 1, RAMP["copper"][1])
        coils += [lines, f.limb([(x, 13), (x, 13)], [10, 10], "crown_brass", lit=2, dark=2)]
    bolt = f.blank()
    if running and frame != 3:
        way = ((13, 9, 12, 7, 15, 11, 14), (13, 17, 12, 15, 8, 12, 14), (13, 10, 16, 12, 18, 13, 14))[frame]
        for x in range(18, 31):
            k, part = divmod(x - 18, 2)
            y = way[k] if part == 0 else (way[k] + way[min(k + 1, 6)]) // 2
            pixel.rect(bolt, x, y, 1, 2, CRYSTAL[4])
            pixel.put(bolt, x, y + 2, CRYSTAL[2])
        for x, y in ((21, 6 + frame), (27, 19 - frame), (24, 4)):
            pixel.put(bolt, x, y, CRYSTAL[3])
    sign = f.grid("kkkkkkkkk\nkyyykyyyk\nkyykkyyyk\nkykkkkkyk\nkyyykkyyk\nkyyykyyyk\nkkkkkkkkk", {"k": IRON[0], "y": SIGNAL[3]}, 20, 37)
    return f.done([base, *coils, bolt, sign], (28, 45, 20, 2))


def scorch() -> np.ndarray:
    """Where the third lunch oven stood. The slabs are black in the shape of a star, and swept."""
    img = pixel.new(64, 48)
    yy, xx = np.mgrid[0:48, 0:64]
    dx, dy = (xx + 0.5 - 32) / 30.0, (yy + 0.5 - 24) / 21.0
    d, a = steady.hypot(dx, dy), steady.arctan2(dy, dx) / RAD
    spike = 0.62 + 0.24 * ((np.floor(a / 14).astype(int) * 7) % 5) / 4
    soot, ash = blend(WALK[0], "#241c2c", 0.55), blend(WALK[1], WALK[0], 0.6)
    grain = (xx * 5 + yy * 3) % 7
    pixel.paint(img, (d < spike + 0.12) & (grain < 3), blend(WALK[2], WALK[1], 0.7))
    pixel.paint(img, (d < spike) & (grain < 5), ash)
    pixel.paint(img, (d < spike * 0.72) & (grain != 2), soot)
    pixel.paint(img, d < 0.30, blend(soot, "#120c18", 0.4))
    pixel.paint(img, (d < 0.30) & (grain == 1), soot)
    for x, y in ((14, 11), (51, 13), (47, 37), (18, 35)):  # bolts that nobody has claimed
        pixel.grid(img, x, y, "33.\n3211\n.1..", {"3": BRASS[3], "2": BRASS[2], "1": BRASS[1]})
    return img


HANDS = "..1.1......1.1..\n..1.1.1..1.1.1..\n1.1.1.1..1.1.1.1\n1.11111..11111.1\n1111111..1111111\n.111111..111111.\n..11111..11111..\n..1111....1111.."
CLAPS = "1..1..1\n.1.1.1."


def applause_sign(look: str) -> np.ndarray:
    """It lights up when something has worked. It also lights up when something has exploded: the wire is the same."""
    f = Thing(3, 3, look)
    box = f.blank()
    on = f.lit
    pixel.rect(box, 7, 4, 34, 22, IRON[1])
    pixel.rect(box, 7, 4, 34, 1, IRON[3])
    pixel.rect(box, 10, 7, 28, 16, AMBER[3] if on else "#4c4252")
    if on:
        pixel.rect(box, 12, 9, 24, 12, AMBER[4])
    ink = {"1": RED[1] if on else "#7b6d7c"}
    pixel.grid(box, 16, 12, HANDS, ink)
    pixel.grid(box, 21, 9, CLAPS, ink)
    for x in range(9, 41, 6):
        for y in (5, 24):
            pixel.put(box, x, y, AMBER[4] if on else IRON[3])
    posts = [f.rod(13, 26, 46, "vault_iron"), f.rod(33, 26, 46, "vault_iron")]
    return f.done([*posts, f.layer(box)], (28, 46, 15, 1.6))


def cake() -> np.ndarray:
    """A cake on a folding table: well done. The writing on it has been corrected as well."""
    f = Thing(2, 2)
    cloth = f.blank()
    pixel.rect(cloth, 3, 15, 26, 5, WALK[4])
    pixel.rect(cloth, 3, 20, 26, 5, RAMP["dome_glass"][3])
    for x in range(3, 29, 4):
        pixel.rect(cloth, x, 20, 2, 5, RAMP["dome_glass"][2])
    legs = [f.rod(5, 25, 30, "crown_brass"), f.rod(25, 25, 30, "crown_brass")]
    pie = f.blank()
    pixel.rect(pie, 9, 9, 14, 8, RAMP["honey_bear"][2])
    pixel.rect(pie, 9, 8, 14, 3, RAMP["ribbon_pink"][3])
    pixel.rect(pie, 9, 13, 14, 1, CREAM[3])
    for x in (10, 13, 17, 21):
        pixel.rect(pie, x, 11, 1, 2, RAMP["ribbon_pink"][3])
    pixel.rect(pie, 19, 8, 4, 9, WALK[4])  # one slice is gone
    pixel.rect(pie, 19, 9, 1, 8, RAMP["honey_bear"][1])
    pixel.rect(pie, 11, 5, 1, 3, CHALK[2])
    pixel.rect(pie, 15, 5, 1, 3, RED[2])
    pixel.put(pie, 11, 4, AMBER[3])
    pixel.put(pie, 15, 4, AMBER[3])
    return f.done([*legs, f.layer(cloth), f.layer(pie)], (18, 30, 13, 1.6))


SIGNS = {
    "bang": "....kk.kk..\n.kk.krkrk..\n.krkkrrrkk.\n..krryyrrk.\nkkrryyyrrkk\n.krryyrrrk.\n..krrrrkrk.\n.krkkrk.kk.",
    "splash": ".....b.....\n..b.bbb.b..\n.bb.bBb.bb.\n.bBbbBbbBb.\n..bBBBBBb..\n...bBBBb...\nkkkkkkkkkkk\n.k.k.k.k.k.",
    "arms": "...ppppp...\n..ppppppp..\n..pkpppkp..\n..ppppppp..\n.p.ppppp.p.\np.p.p.p.p.p\np.p.p.p.p.p\n.p.p...p.p.",
    "hush": "......zzzzz\n.........z.\n.zzz....z..\n...z...z...\n..z...zzzzz\n.zzz.......\n...........\nkkkkkkkkkkk",
}


def warning(kind: str) -> np.ndarray:
    """A warning drawn by hand, by somebody who has seen it happen."""
    f = Thing(1, 2)
    board = f.blank()
    pixel.rect(board, 1, 5, 14, 12, CREAM[3])
    pixel.rect(board, 1, 16, 14, 1, CREAM[1])
    ink = {"k": WALK[0], "r": RED[2], "y": SIGNAL[3], "b": CHALK[2], "B": CHALK[3], "p": ROSE[2], "z": CHALK[1]}
    pixel.grid(board, 2, 7, SIGNS[kind], ink)
    tape = f.grid("33\n33", {"3": SIGNAL[2]}, 0, 4, line=False)
    return f.done([f.rod(7, 17, 30, "wood"), f.layer(board), tape], (9, 30, 4, 1.4))


def telescope() -> np.ndarray:
    """For looking at the other city. It has been turned toward the sea."""
    f = Thing(2, 3)
    legs = [f.limb([(16, 24), (8, 46)], [2.4, 2.4], "wood"), f.limb([(16, 24), (24, 46)], [2.4, 2.4], "wood"), f.limb([(16, 24), (17, 44)], [2.4, 2.4], "wood")]
    tube = [f.limb([(6, 28), (17, 19)], [5, 6], "crown_brass", lit=1, dark=1), f.limb([(17, 19), (27, 11)], [8, 9], "crown_brass", lit=1, dark=2)]
    lens = f.grid(".W.\nWCc\nCcc\n.c.", {"W": CRYSTAL[4], "C": CRYSTAL[3], "c": CRYSTAL[1]}, 26, 7)
    return f.done([*legs, *tube, lens], (18, 46, 10, 1.6))


def gull(frame: int) -> np.ndarray:
    """It sits on rails and has opinions about sandwiches."""
    f = Thing(1, 1)
    look = 0 if frame < 3 else 1
    art = ("..www.....\n.wwkwo....\n.wwww.....\n..wwwww...\n..wgggggk.\n..wwgggkk.\n...wwww...\n....o.o...", "...www....\n.owkww....\n..wwww....\n..wwwww...\n..wgggggk.\n..wwgggkk.\n...wwww...\n....o.o...")[look]
    return f.done([f.grid(art, {"w": WALK[4], "g": WALK[1], "k": IRON[1], "o": RAMP["coral_gold"][1]}, 3, 7)])


def paper_plane(frame: int) -> np.ndarray:
    """A calculation that has been folded and sent back."""
    f = Thing(1, 1)
    up = (0, 1, 1, 0)[frame]
    return f.done([f.grid(".........33\n.....33333.\n.33333322..\n..222211...\n....11.....\n....1......", {"3": WALK[4], "2": WALK[2], "1": WALK[1]}, 2, 5 - up)])


def steam(frame: int) -> np.ndarray:
    """From the flask of the Warm Beaker. It smells of thyme."""
    img = pixel.new(32, 48)
    yy, xx = np.mgrid[0:48, 0:32]
    for k in range(4):
        age = (frame + k * 4) % 16 / 16
        x, y = 15 + 5 * float(steady.sin(age * 5.0 + k)), 44 - age * 40
        r = 3 + age * 4
        d = steady.hypot(xx + 0.5 - x, (yy + 0.5 - y) * 1.15)
        puff = (d < r) & ((age < 0.6) | ((xx + yy) % 2 == 0))
        pixel.paint(img, puff, WALK[3])
        pixel.paint(img, puff & (xx + yy < x + y - r * 0.3), WALK[4])
        pixel.paint(img, puff & (xx + yy > x + y + r * 0.8), WALK[2])
    return img


def lunch_box() -> np.ndarray:
    """A lunch box on the wrong roof. The picture is as tall as the roof is high."""
    f = Thing(2, 7)
    y = 6
    box = f.blank()
    pixel.rect(box, 8, y + 4, 15, 9, TILE[2])
    pixel.rect(box, 8, y + 4, 15, 3, TILE[3])
    pixel.rect(box, 8, y + 12, 15, 1, TILE[1])
    pixel.rect(box, 14, y + 6, 3, 3, BRASS[4])
    handle = f.grid(".333.\n3...1", {"3": BRASS[3], "1": BRASS[1]}, 13, y + 2)
    napkin = f.grid("wrw\nrwr\nw.w", {"w": CREAM[3], "r": PINK[2]}, 20, y + 6)
    return f.done([f.layer(box), handle, napkin])


UMBRELLA = ".......b.......\n.....cttrt.....\n...ccctttrrt...\n..ccctttttrrrt.\n.cccctttttrrrtt\nccc.tt.t.tt.rrt\n.......b......."


def lunch_flight(frame: int) -> np.ndarray:
    """Pim's hover-cart high over the domes, with three lunch boxes on its back, none of them tied down. Its shadow
    is at the foot of the picture, eight tiles below, so that it passes in front of the roofs."""
    f = Thing(3, 10)
    y = 21 - (0, 1, 2, 1)[frame]
    copper, teal = RAMP["copper"], RAMP["harbor_teal"]
    hull = f.blank()
    body = pixel.poly(f.w, f.h, [(4, y), (44, y), (46, y + 3), (42, y + 12), (37, y + 14), (11, y + 14), (5, y + 10)])
    pixel.paint(hull, body, copper[2])
    pixel.paint(hull, body & (f.yy < y + 5), copper[3])
    pixel.paint(hull, body & (f.yy > y + 10), copper[1])
    pixel.rect(hull, 12, y + 5, 13, 5, teal[1])
    pixel.grid(hull, 13, y + 5, "ww..w.w...w\nw.w.w.ww.ww\nww..w.w.w.w\nw...w.w...w\nw...w.w...w", {"w": CREAM[3]})
    pixel.rect(hull, 31, y + 5, 6, 4, STEEL[3])
    pixel.rect(hull, 2, y, 44, 1, BRASS[4])
    pixel.rect(hull, 2, y + 1, 44, 2, BRASS[2])
    chair = f.blank()
    pixel.rect(chair, 24, y - 3, 11, 3, RAMP["rose"][2])
    pixel.rect(chair, 33, y - 8, 3, 8, WALK[3])
    shade = f.grid(UMBRELLA, {"b": BRASS[3], "c": CREAM[3], "t": teal[2], "r": teal[1]}, 20 + (0, 1, 0, -1)[frame], y - 17)
    boxes = []
    for k, name in enumerate(("red", "amber", "royal_blue")):
        r = RAMP[name]
        boxes.append(f.grid("33333333\n22222221\n22222211", {"3": r[3], "2": r[2], "1": r[1]}, 37 + (k * (frame % 2)) // 2 - k % 2, y - 3 - k * 4))
    rings = [f.limb([(x - 4, y + 15), (x + 4, y + 15)], [4, 4], "crown_brass", lit=1) for x in (14, 35)]
    under = f.blank()
    for x in (14, 35):
        pixel.rect(under, x - 4, y + 15, 9, 1, CRYSTAL[3])
        for k in range(5):
            pixel.rect(under, x - 4 + k * 2, y + 19 + (frame + k * 3) % 5, 1, 2, CRYSTAL[2 + (k + frame) % 2])
    lamp = f.grid(".33.\n3wW2\n3ww2\n.22.", {"3": BRASS[3], "2": BRASS[2], "w": AMBER[4], "W": WALK[4]}, 1, y + 4)
    stick = [f.rod(27, y - 11, y - 3, "crown_brass", 1), f.limb([(17, y), (14, y - 8)], [2, 2], "crown_brass"), f.limb([(11, y - 9), (16, y - 9)], [2, 2], "wood")]
    return f.done([chair, *stick, shade, *rings, f.layer(hull), under, lamp, *boxes], (24, 156, 15, 2.4))


def vault_door(state: str) -> np.ndarray:
    """The door of the test vault: a disc of iron with a wheel in it. Laid over the round doorway."""
    f = Thing(3, 3)
    dx, dy = f.xx + 0.5 - 24, f.yy + 0.5 - 17
    d = steady.hypot(dx, dy)
    img = f.blank()
    disc = d < 17
    pixel.paint(img, disc, IRON[2])
    pixel.paint(img, disc & (dx + dy < -7), IRON[3])
    pixel.paint(img, disc & (dx + dy > 13), IRON[1])
    pixel.paint(img, disc & (np.abs(d - 14) < 0.7), IRON[1])
    spoke = np.floor(steady.arctan2(dy, dx) / RAD + 360).astype(int) % 60
    pixel.paint(img, disc & (np.abs(d - 9) < 1.6), BRASS[2])
    pixel.paint(img, disc & (np.abs(d - 9.6) < 0.7) & (dx + dy < 0), BRASS[4])
    pixel.paint(img, disc & (d < 9) & ((spoke < 7) | (spoke > 53)), BRASS[2])
    pixel.paint(img, d < 3, BRASS[3])
    pixel.paint(img, disc & (np.abs(d - 16) < 0.8) & (spoke < 8), IRON[4])
    note = f.grid("wwwwwwwwww\nw1.1.11.1w\nwwwwwwwwww\nw11.1.1wsw\nwwwwwwwwww", {"w": CREAM[3], "1": WOOD[1], ".": CREAM[3], "s": RED[2]}, 27, 23)
    layers = [f.layer(img), note]
    if state == "shut":  # a light that says no
        layers.append(f.grid(".rr.\nrRRr\nrrrr\n.rr.", {"r": RED[2], "R": RED[4]}, 22, 1))
    return f.done(layers)


# The night of the red lantern ----------------------------------------------------------------------

def red_window(frame: int) -> np.ndarray:
    """One red light in the farthest dome: its window, and the hole in its roof. Lies on the left half of the
    workshop, foot on foot."""
    img = pixel.new(4 * 16, 6 * 16)
    yy, xx = np.mgrid[32:128, 0:64]
    weak = frame == 2
    halo = steady.hypot(xx + 0.5 - 32.5, (yy + 0.5 - 95) * 0.9)  # what the wall around the window catches
    wall = (halo < (14 if weak else 16)) & (yy < 108) & ((xx + yy) % 2 == 0) & ((xx * 5 + yy * 3) % 7 < 5)
    pixel.paint(img, wall & (halo < 13), RED[1])
    pixel.paint(img, wall & (halo >= 13), blend(RED[1], RED[0], 0.5))
    main, hot = (RED[2], RED[3]) if not weak else (blend(RED[2], RED[1], 0.5), RED[2])
    window = (xx >= 24) & (xx < 41) & (yy >= 82) & (yy < 107)
    arch = steady.hypot((xx + 0.5 - 32.5) / 8.5, (yy + 0.5 - 92) / 10.0)
    lit = window & ((yy >= 92) | (arch < 1))
    pixel.paint(img, lit, main)
    pixel.paint(img, lit & (steady.hypot(xx + 0.5 - 33, yy + 0.5 - 99) < 6), hot)
    if not weak:
        pixel.paint(img, lit & (steady.hypot(xx + 0.5 - 33, yy + 0.5 - 100) < 2.6), RED[4])
    pixel.paint(img, lit & ((xx == 32) | (yy == 94)), RED[0])
    return img


def red_on_walk(frame: int) -> np.ndarray:
    """What the red window does to the slabs in front of it."""
    img = pixel.new(4 * 16, 2 * 16)
    yy, xx = np.mgrid[0:32, 0:64]
    d = steady.hypot((xx + 0.5 - 30) / 30.0, (yy + 0.5 - 4) / 26.0)
    dice = (xx // 3 * 13 + yy * 7) % 17 / 17
    dash = ((xx + yy // 2 * 5) % 6 < 4) & (yy % 2 == 0)
    size = 0.8 if frame == 2 else 0.92
    pixel.paint(img, dash & (d + dice * 0.4 < size), RED[1])
    pixel.paint(img, dash & (d + dice * 0.4 < size * 0.55), RED[2])
    return img


def red_on_water(frame: int, part: int) -> np.ndarray:
    """The red light on the lagoon: a long broken path toward whoever looks. Three pieces of four tiles each, the
    first one right below the light. The path grows broader and thinner."""
    img = pixel.new(4 * 16, 4 * 16)
    for y in range(1, 64, 2):
        far = (y + part * 64) / 192
        reach = 3 + far * 20
        for k in range(1 + int(far * 3)):
            dice = (y * 7 + k * 31 + frame * 11 + part * 5) % 23 / 23
            if dice > 0.96 - far * 0.55:
                continue
            x = 32 + (((y * y * 3 + y * 17 + k * 41 + part * 23) % 31) / 31 - 0.5) * 2 * reach + (frame + y // 2) % 3 - 1
            wide = 4 + (y + k * 5 + frame) % 6
            shade = RED[2] if far < 0.5 and abs(x - 32) < 9 else RED[1] if far < 0.8 else blend(RED[1], RED[0], 0.4)
            pixel.rect(img, round(x - wide / 2), y, wide, 1, shade)
            if far < 0.4 and k == 0:
                pixel.rect(img, round(x - 1), y, 3 if far < 0.2 else 2, 1, RED[3])
    return img


def stars_on_water(kind: int, frame: int) -> np.ndarray:
    """There is no moon. A few stars lie on the water, and now and then one goes out."""
    img = pixel.new(64, 48)
    spots = (((8, 9), (37, 21), (52, 40)), ((21, 30), (46, 7), (6, 42)), ((30, 13), (58, 27), (14, 24)))[kind]
    for k, (x, y) in enumerate(spots):
        phase = (frame + k + kind) % 4
        shade = (ROYAL[4], ROYAL[4], ROYAL[3], ROYAL[4])[phase]
        pixel.put(img, x, y, WALK[4] if k == 0 and phase != 2 else shade)
        if phase != 2:
            pixel.rect(img, x - 1, y + 2, 2 + phase % 2, 1, blend(ROYAL[3], ROYAL[2], 0.4))
    return img
