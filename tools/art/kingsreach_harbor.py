"""The Royal Harbor: cranes of old timber on piers of honey stone, fishing boats, nets, and one berth that is
empty and very clean."""

from __future__ import annotations

import numpy as np

import palette
import pixel
import steady
from houses import RAMP, blend
from kingsreach_kit import BRASS, BRASS_INK, CLOTH, CREST, IRON, LEAF, STONE, TRIM, Stone

WALL, SEA, FOAM, PLANK, WOOD, ROPE = (RAMP[n] for n in ("honey_wall", "lagoon_deep", "lagoon", "quay_plank", "wood", "canvas"))


def _oval(f: Stone, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    return ((f.xx + 0.5 - cx) / rx) ** 2 + ((f.yy + 0.5 - cy) / ry) ** 2 <= 1


def ripples(img: np.ndarray, y: int, x0: int, x1: int, frame: int, broad: int = 9) -> None:
    """Broken foam where something stands in the water."""
    for x in range(max(0, x0), min(x1, img.shape[1])):
        if (x * 3 + frame * 5 + y) % broad < broad * 2 // 3:
            pixel.put(img, x, y, FOAM[4])
        elif (x + frame) % 3:
            pixel.put(img, x, y, FOAM[3])
        if y + 1 < img.shape[0] and (x * 3 + frame * 5 + y + 4) % broad < broad // 3:
            pixel.put(img, x, y + 1, SEA[3])


# Walls in the water --------------------------------------------------------------------------------

def quay_wall(frame: int) -> np.ndarray:
    """The wall under the stone quay, four tiles of it: rings for ropes, a ladder, weed at the tide line."""
    img = pixel.new(64, 16)
    dark, mid = blend(WALL[1], WALL[0], 0.35), blend(WALL[1], WALL[2], 0.35)
    pixel.rect(img, 0, 0, 64, 13, mid)
    pixel.rect(img, 0, 0, 64, 1, WALL[0])
    for y, h, off in ((1, 4, 0), (5, 4, 7), (9, 4, 3)):
        for x in range(-off, 64, 14):
            pixel.rect(img, max(x, 0), y, 13 + min(x, 0), 1, blend(WALL[2], WALL[1], 0.4))
            if x + 13 < 64:
                pixel.rect(img, x + 13, y, 1, h, dark)
        pixel.rect(img, 0, y + h - 1, 64, 1, dark)
    weed = RAMP["leaf"]
    for x in range(64):
        long_ = (x * 7 + x // 5) % 5
        pixel.rect(img, x, 11 - long_ // 2, 1, 2 + long_ // 2, blend(weed[1], WALL[0], 0.35))
    for x in (29, 35):
        pixel.rect(img, x, 0, 1, 13, IRON[2])
    for y in range(2, 13, 3):
        pixel.rect(img, 29, y, 7, 1, IRON[3])
        pixel.rect(img, 29, y + 1, 7, 1, IRON[0])
    for x in (6, 52):
        pixel.grid(img, x, 3, ".bb.\nb..b\nb..b\n.bb.", {"b": BRASS[1]})
    pixel.rect(img, 0, 13, 64, 3, SEA[1])
    ripples(img, 12, 0, 64, frame)
    pixel.rect(img, 0, 14, 64, 1, blend(SEA[1], SEA[2], 0.5))
    return img


def pier_posts(frame: int) -> np.ndarray:
    """What holds a timber pier up, three tiles of it."""
    img = pixel.new(48, 16)
    pixel.rect(img, 0, 0, 48, 5, blend(SEA[0], PLANK[0], 0.5))
    pixel.rect(img, 0, 5, 48, 2, SEA[0])
    for x in range(0, 48):
        if (x + frame) % 4 < 2:
            pixel.put(img, x, 7, SEA[1])
    for x in (4, 21, 38):
        pixel.rect(img, x, 0, 6, 12, PLANK[1])
        pixel.rect(img, x, 0, 1, 12, PLANK[3])
        pixel.rect(img, x + 1, 0, 2, 12, PLANK[2])
        pixel.rect(img, x + 5, 0, 1, 12, PLANK[0])
        pixel.rect(img, x, 8, 6, 3, blend(PLANK[1], RAMP["leaf"][1], 0.5))
        ripples(img, 11, x - 2, x + 8, frame, 7)
    return img


# Cranes --------------------------------------------------------------------------------------------

def crane(left: bool, load: str) -> np.ndarray:
    """A jib of old timber that turns on a round pier. The wheel wants two people, and gets one and an opinion."""
    f = Stone(7, 8)
    m = (lambda x: f.w - x) if left else (lambda x: x)
    beam = lambda a, b, wide: f.limb([(m(a[0]), a[1]), (m(b[0]), b[1])], [wide, wide], "quay_plank")

    def line(a, b, tone):
        img = f.blank()
        pixel.paint(img, f.stroke((m(a[0]), a[1]), (m(b[0]), b[1])), tone)
        return img

    pier = f.blank()
    cx = int(m(34))
    body = f.box(cx - 24, 100, 48, 22) | _oval(f, cx, 121, 24, 6)
    top = _oval(f, cx, 100, 24, 7)
    pixel.paint(pier, body | top, STONE[2])
    pixel.paint(pier, body & (f.xx < cx - 14), STONE[3])
    pixel.paint(pier, body & (f.xx > cx + 10), STONE[1])
    row = (f.yy - 104) // 7
    pixel.paint(pier, body & ~top & (((f.yy - 104) % 7 == 0) | ((f.xx + row * 7) % 14 == 0)), STONE[1])
    pixel.paint(pier, top, TRIM[2])
    pixel.paint(pier, top & ~pixel.shift(top, 1, 1), TRIM[3])
    layers = [f.layer(pier), f.grid(CREST, BRASS_INK, cx - 3, 108, line=False)]
    layers += [beam((34, 100), (34, 22), 7), beam((34, 60), (88, 14), 5), beam((34, 34), (60, 37), 3.4), beam((22, 98), (34, 72), 4), beam((46, 98), (34, 72), 4)]
    layers += [line((34, 20), (88, 11), ROPE[2]), line((34, 21), (14, 78), ROPE[2]), line((88, 15), (88, 60), ROPE[3])]
    layers += [f.brass_gear(m(88), 14, 5, 8, 0, "crown_brass", hole=False), f.finial(int(m(34)), 21)]
    wheel = f.blank()  # the wheel on the side of the mast
    wx, wy = m(21), 76
    ring = pixel.disc(f.w, f.h, wx, wy, 14) & ~pixel.disc(f.w, f.h, wx, wy, 11)
    pixel.paint(wheel, ring, PLANK[3])
    pixel.paint(wheel, ring & (f.xx + f.yy > wx + wy + 6), PLANK[1])
    layers.append(f.layer(wheel))
    for k in range(3):
        a = np.radians(30 + k * 60)
        dx, dy = 12 * steady.cos(a), 12 * steady.sin(a)
        layers.append(f.limb([(wx - dx, wy - dy), (wx + dx, wy + dy)], [2, 2], "quay_plank"))
    layers.append(f.limb([(wx, wy)], [5], "crown_brass"))
    hook = int(m(88))
    if load == "crate":
        layers += [line((88, 60), (80, 70), ROPE[3]), line((88, 60), (96, 70), ROPE[3])]
        box = f.blank()
        pixel.rect(box, hook - 9, 70, 18, 15, WOOD[2])
        pixel.rect(box, hook - 9, 70, 18, 2, WOOD[4])
        pixel.rect(box, hook - 9, 83, 18, 2, WOOD[1])
        for x in (-9, 7):
            pixel.rect(box, hook + x, 70, 2, 15, WOOD[3])
        for k in range(11):
            pixel.rect(box, hook - 6 + k, 72 + k, 2, 1, WOOD[1])
        layers.append(f.layer(box))
    else:
        layers.append(f.grid(".i.\n.i.\n.i.\n..i\ni.i\niii\n.i.", {"i": IRON[2]}, hook - 1, 59))
    return f.done(layers, (cx + 3, 125, 25, 3))


# Boats ---------------------------------------------------------------------------------------------

def fishing_boat(ramp: str, frame: int) -> np.ndarray:
    """A fishing boat of the atoll: a high bow, one mast, a sail rolled around the yard, nets over the side."""
    f = Stone(6, 6)
    d = (0, 1, 1, 0)[frame]
    r, hull = RAMP[ramp], f.blank()
    shape = pixel.poly(f.w, f.h, [(5, 58 + d), (16, 68 + d), (72, 69 + d), (90, 57 + d), (84, 80 + d), (70, 86), (24, 86), (12, 78 + d)])
    pixel.paint(hull, shape, r[2])
    pixel.paint(hull, shape & (f.xx < 26), r[3])
    pixel.paint(hull, shape & (f.xx > 72), r[1])
    pixel.paint(hull, shape & (f.yy > 78 + d), blend(r[1], SEA[0], 0.3))
    pixel.paint(hull, shape & (f.yy == 74 + d), r[1])
    edge = shape & ~pixel.shift(shape, 0, 3)
    pixel.paint(hull, edge, TRIM[3])
    pixel.paint(hull, edge & pixel.shift(shape, 0, 2), TRIM[1])
    eye = f.grid(".www.\nwwkkw\n.www.", {"w": "#ffffff", "k": "#2b2233"}, 78, 65 + d)
    mast = f.limb([(44, 68 + d), (44, 8 + d)], [3.4, 2.6], "wood")
    sail = f.blank()
    roll = f.limb([(24, 26 + d), (44, 21 + d), (66, 17 + d)], [5, 7, 4], "sailcloth")
    ties = f.blank()
    for x, y in ((31, 24), (40, 22), (50, 20), (59, 18)):
        pixel.rect(ties, x, y - 3 + d, 1, 7, ROPE[1])
    ropes = f.blank()
    for a, b in (((44, 9), (12, 60)), ((44, 9), (82, 58))):
        pixel.paint(ropes, f.stroke((a[0], a[1] + d), (b[0], b[1] + d)), ROPE[1])
    cabin = f.blank()
    pixel.rect(cabin, 15, 52 + d, 17, 15, RAMP["cream"][3])
    pixel.rect(cabin, 15, 52 + d, 17, 2, r[2])
    pixel.rect(cabin, 13, 50 + d, 21, 2, r[1])
    pixel.rect(cabin, 19, 56 + d, 6, 5, "#24424a")
    pixel.rect(cabin, 29, 54 + d, 3, 13, RAMP["cream"][2])
    net = f.net([(50, 62 + d), (70, 63 + d), (72, 78 + d), (62, 81 + d), (52, 76 + d)], [(53, 75 + d), (61, 80 + d), (70, 77 + d)])
    pennant = f.grid("33222\n.33222\n33221", {"1": CLOTH[1], "2": CLOTH[2], "3": CLOTH[3]}, 46, 7 + d)
    foam = f.blank()
    ripples(foam, 86, 10, 86, frame)
    ripples(foam, 90, 22, 74, frame + 1, 13)
    return f.merge([f.done([sail, ropes, mast, f.layer(cabin), f.layer(hull), roll, ties, net, eye, pennant]), foam])


def rowboat(ramp: str, load: str, frame: int) -> np.ndarray:
    """A small boat on its rope, seen from the side and a little from above."""
    f = Stone(3, 2)
    d = (0, 0, 1, 1)[frame]
    r, img = RAMP[ramp], f.blank()
    inside = _oval(f, 24, 13 + d, 19, 5)
    hull = pixel.poly(f.w, f.h, [(3, 11 + d), (45, 11 + d), (39, 25), (9, 25)]) | inside
    pixel.paint(img, hull, r[2])
    pixel.paint(img, hull & (f.xx < 14), r[3])
    pixel.paint(img, hull & (f.xx > 36), r[1])
    pixel.paint(img, hull & (f.yy == 20 + d), r[1])
    pixel.paint(img, _oval(f, 24, 13 + d, 21, 6) & (f.yy < 19 + d), TRIM[3])
    pixel.paint(img, inside, blend(PLANK[1], PLANK[0], 0.4))
    for x in (13, 24, 34):
        pixel.rect(img, x, 11 + d, 4, 6, PLANK[3])
        pixel.rect(img, x + 3, 11 + d, 1, 6, PLANK[1])
    layers = [f.layer(img)]
    if load == "flowers":
        layers.append(f.bloom([(17, 10 + d, 5), (27, 8 + d, 6), (35, 11 + d, 4)], 3, "coral_pink", 0.25))
    elif load == "baskets":
        layers += [f.grid(".33333.\n3232323\n2323232\n.12121.", {"1": ROPE[1], "2": ROPE[2], "3": ROPE[3]}, x, y + d) for x, y in ((13, 7), (23, 8))]
    layers.append(f.limb([(7, 7 + d), (42, 17 + d)], [1.8, 2.2], "wood"))
    foam = f.blank()
    ripples(foam, 25, 6, 42, frame)
    return f.merge([f.done(layers), foam])


# On the quay ---------------------------------------------------------------------------------------

def net_rack() -> np.ndarray:
    """Nets over a rail to dry, with cork floats, and a gull that is counting the fish that are not there."""
    f = Stone(5, 3)
    layers = [f.limb([(x, 46), (x, 8)], [3.4, 3], "quay_plank") for x in (5, 40, 75)] + [f.limb([(3, 10), (77, 10)], [3, 3], "quay_plank")]
    layers.append(f.net([(8, 10), (38, 10), (36, 34), (24, 38), (11, 33)], [(12, 32), (18, 35), (25, 37), (32, 35)], "canvas"))
    layers.append(f.net([(42, 10), (73, 10), (74, 30), (60, 39), (44, 35)], [(46, 34), (53, 37), (61, 38), (69, 33)], "lagoon"))
    gull = f.grid("...33...\n..3k33b.\n..3333..\n33333...\n.22211..\n..1.1...", {"1": RAMP["steel"][1], "2": RAMP["steel"][2], "3": "#ffffff", "k": "#2b2233", "b": RAMP["coral_gold"][2]}, 52, 3)
    return f.done([*layers, gull], (41, 46.6, 38, 1.6))


def pots() -> np.ndarray:
    """Baskets for lobsters, in a pile. One lobster is still thinking about it."""
    f = Stone(2, 2)
    ink = {"1": ROPE[1], "2": ROPE[2], "3": ROPE[3], "k": ROPE[0]}
    one = "..33333333..\n.3k2k2k2k23.\n32k2k2k2k221\n3k2k2k2k2k21\n32k2k2k2k221\n333333333331\n.1111111111."
    claw = f.grid("r.r\nrrr\n.r.", {"r": RAMP["red"][2]}, 21, 17)
    return f.done([f.grid(one, ink, 17, 14), f.grid(one, ink, 2, 21), f.grid(one, ink, 18, 23), f.grid(one, ink, 9, 11), claw], (17, 30.6, 14, 1.4))


def berth_ring(glint: bool = True) -> np.ndarray:
    """A mooring ring of the empty berth. Somebody polishes it every morning."""
    f = Stone(1, 1)
    base = f.blank()
    pixel.rect(base, 3, 9, 10, 5, TRIM[2])
    pixel.rect(base, 3, 9, 10, 1, TRIM[3])
    pixel.rect(base, 3, 13, 10, 1, TRIM[1])
    ring = f.grid("..3333..\n.33..32.\n33....22\n3......2\n33....22\n.32..22.\n..2222..", BRASS_INK, 4, 3)
    star = f.dots([(5, 4, "#ffffff"), (4, 3, BRASS[3]), (6, 3, BRASS[3]), (4, 5, BRASS[3])]) if glint else f.blank()
    return f.done([f.layer(base), ring, star], (9, 14.4, 6, 1.2))


def berth_post(frame: int) -> np.ndarray:
    """One of the posts of the empty berth, with a cap of brass and a blue band. No rope has rubbed it yet."""
    f = Stone(1, 3)
    foam = f.blank()
    ripples(foam, 45, 3, 14, frame, 7)
    cap = f.grid(".333.\n33332\n32222", BRASS_INK, 6, 7)
    band = f.blank()
    pixel.rect(band, 6, 17, 5, 6, CLOTH[2])
    pixel.rect(band, 6, 17, 5, 1, BRASS[3])
    pixel.rect(band, 6, 22, 5, 1, BRASS[2])
    return f.merge([f.done([f.limb([(8.5, 45), (8.5, 12)], [6, 5.4], "cream"), band, cap]), foam])


def berth_board() -> np.ndarray:
    """The name board of a ship, on two posts beside water without a ship. There is a fresh flower on it."""
    f = Stone(3, 2)
    img = f.blank()
    pixel.rect(img, 3, 5, 42, 13, CLOTH[2])
    pixel.rect(img, 3, 5, 42, 1, BRASS[3])
    pixel.rect(img, 3, 17, 42, 1, BRASS[2])
    pixel.rect(img, 3, 5, 1, 13, BRASS[3])
    pixel.rect(img, 44, 5, 1, 13, BRASS[1])
    small = f.grid(".3.3.\n33333\n..2..\n.333.\n..2..\n2.2.2\n.222.", BRASS_INK, 6, 8, line=False)
    flower = f.grid(".p.\npyp\n.p.\n.l.\n.ll\n.l.", {"p": RAMP["bougainvillea"][3], "y": RAMP["coral_gold"][3], "l": LEAF[3]}, 39, 3)
    return f.done([f.limb([(8, 31), (8, 16)], [3, 3], "wood"), f.limb([(40, 31), (40, 16)], [3, 3], "wood"), f.layer(img), small,
                   f.lettering(14, 8, 24, BRASS[3]), f.lettering(16, 13, 18, BRASS[2]), flower], (25, 30.6, 20, 1.2))


def berth_ropes() -> np.ndarray:
    """New ropes in two perfect coils, for a ship that does not come."""
    f = Stone(2, 1)
    c, img = RAMP["cream"], f.blank()
    for cx in (8, 24):  # flat coils, seen a little from above: ring in ring
        for rx, ry, tone in ((7.4, 5.4, 3), (6.2, 4.4, 1), (5.4, 3.7, 3), (4.2, 2.7, 1), (3.4, 2.1, 3), (2, 1.1, 0)):
            pixel.paint(img, _oval(f, cx, 9, rx, ry), c[tone])
        pixel.rect(img, cx - 1, 13, 3, 2, CLOTH[2])
    return f.done([f.layer(img)], (17, 14.6, 15, 1.2))


def low_ledge() -> np.ndarray:
    """A ledge of old stone just above the water, two by one tiles. The tide has kept something there."""
    f = Stone(2, 1)
    img = f.blank()
    pixel.rect(img, 0, 1, 32, 11, blend(WALL[1], WALL[2], 0.4))
    pixel.rect(img, 0, 1, 32, 1, WALL[3])
    pixel.rect(img, 15, 2, 1, 9, WALL[1])
    pixel.rect(img, 0, 11, 32, 2, WALL[0])
    for x in range(0, 32, 3):
        pixel.rect(img, x, 9 + x % 2, 2, 2, blend(RAMP["leaf"][1], WALL[1], 0.4))
    ripples(img, 13, 0, 32, 1)
    return img


def reef_gate() -> np.ndarray:
    """A boom across the way to the reef, with a sign: a wave, a coral, and a very clear hand."""
    f = Stone(2, 2)
    bar = f.blank()
    for x in range(0, 32):
        tone = RAMP["red"] if (x // 5) % 2 else RAMP["cream"]
        pixel.rect(bar, x, 14, 1, 4, tone[2] if tone is RAMP["red"] else tone[3])
        pixel.put(bar, x, 17, tone[1])
    sign = f.blank()
    pixel.rect(sign, 8, 6, 16, 14, TRIM[3])
    pixel.rect(sign, 8, 19, 16, 1, TRIM[1])
    hand = f.grid(".r.r.r.\n.r.r.r.\nrr.r.r.\nr.rrrrr\nr.rrrrr\n.rrrrrr\n..rrrr.", {"r": RAMP["red"][2]}, 12, 8, line=False)
    return f.done([f.limb([(3, 31), (3, 10)], [3.6, 3.4], "wood"), f.limb([(29, 31), (29, 10)], [3.6, 3.4], "wood"), f.layer(bar), f.layer(sign), hand], (17, 30.6, 14, 1.2))


def buoy(frame: int) -> np.ndarray:
    f = Stone(1, 2)
    d, lean = (0, 1, 1, 0)[frame], (0, 0, 1, 1)[frame]
    foam = f.blank()
    ripples(foam, 26, 2, 14, frame, 7)
    return f.merge([f.done([f.limb([(8 + lean, 12 + d), (8, 20 + d)], [2, 2], "crown_brass"), f.limb([(8, 20 + d), (8, 25)], [7, 10], "red"), f.limb([(4, 22 + d), (12, 22 + d)], [2.4, 2.4], "cream"),
                                f.grid(".r.\nrrr\n.r.", {"r": RAMP["crystal"][2]}, 7 + lean, 8 + d)]), foam])


def gull(frame: int) -> np.ndarray:
    f = Stone(1, 1)
    ink = {"1": RAMP["steel"][1], "2": RAMP["steel"][2], "3": "#ffffff", "k": "#2b2233", "b": RAMP["coral_gold"][2]}
    up = "...33..\n..3k33b\n..3333.\n33333..\n2223...\n..1.1.."
    down = ".......\n33333..\n222333.\n..13k3b\n..1.33.\n..1.1.."
    return f.done([f.grid(down if frame == 2 else up, ink, 4, 8)], (8, 14.4, 4, 1))


def quay_lamp_ropes() -> np.ndarray:
    """A bollard of brass-capped iron with a rope round it."""
    f = Stone(1, 1)
    cap = f.grid(".3333332.\n333333322\n.2222221.", BRASS_INK, 4, 2)
    return f.done([f.limb([(8, 13), (8, 6)], [5.4, 5], "iron"), cap, f.limb([(5, 9), (11, 10)], [2, 2], "canvas"), f.limb([(5, 11), (11, 12)], [2, 2], "canvas")], (9, 14.4, 6, 1.4))


def fish_board() -> np.ndarray:
    """Today's catch on a slate, with prices. The price of the largest fish has been doubled, then halved, then doubled."""
    f = Stone(2, 2)
    img = f.blank()
    pixel.rect(img, 4, 4, 24, 20, WOOD[2])
    pixel.rect(img, 4, 4, 24, 1, WOOD[4])
    pixel.rect(img, 6, 6, 20, 16, "#24424a")
    fish = f.grid("s.sss.\nssssks\ns.sss.", {"s": "#d9e2d2", "k": "#24424a"}, 8, 8, line=False)
    small = f.grid("s.ss\nssks\ns.ss", {"s": "#d9e2d2", "k": "#24424a"}, 8, 15, line=False)
    return f.done([f.limb([(8, 31), (10, 22)], [2.6, 2.6], "wood"), f.limb([(24, 31), (22, 22)], [2.6, 2.6], "wood"), f.layer(img), fish, small, f.lettering(17, 9, 8, "#d9e2d2"), f.lettering(15, 16, 9, RAMP["coral_gold"][3])], (17, 30.4, 11, 1.2))


def flag_mast(frame: int) -> np.ndarray:
    """The mast at the harbor head. It says who is home. One flag is missing, and the line for it is kept clear."""
    f = Stone(3, 7)
    layers = [f.limb([(12, 108), (12, 6)], [4, 2.6], "cream"), f.limb([(4, 30), (22, 30)], [2.4, 2.4], "cream")]
    flags = f.blank()
    for x0, y0, long_, ramp, k0 in ((14, 8, 28, "royal_cloth", 0), (14, 34, 20, "coral_gold", 2)):
        r = RAMP[ramp]
        for k in range(long_):
            y = y0 + round(1.5 * steady.sin(k / 3.4 - (frame + k0) * 1.5708)) + k // 9
            pixel.rect(flags, x0 + k, y, 1, 14 - k // 5, r[2] if (k + frame * 2) % 9 < 5 else r[3])
            pixel.put(flags, x0 + k, y + 13 - k // 5, r[1])
    layers.append(f.layer(flags))
    layers.append(f.grid("3.3.3\n33333\n..2..\n.333.\n2.2.2\n.222.", BRASS_INK, 20, 12, line=False))
    line = f.blank()
    pixel.paint(line, f.stroke((5, 31), (8, 100)), ROPE[2])
    foot = f.blank()
    pixel.rect(foot, 4, 103, 17, 7, TRIM[2])
    pixel.rect(foot, 4, 103, 17, 1, TRIM[3])
    pixel.rect(foot, 4, 109, 17, 1, TRIM[1])
    return f.done([*layers, line, f.layer(foot), f.finial(12, 9)], (15, 110.6, 11, 1.4))
