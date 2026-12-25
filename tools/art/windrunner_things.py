"""What stands and hangs on the *Windrunner*, on deck and below. `make_tiles_windrunner.py` puts it on a page.

She sails to the right. Dario bought her as a wreck and never threw anything away, so nothing aboard
matches, and everything has been mended at least once.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from houses import RAMP, blend
from port_brass_furniture import GLOW, YELLOW, bell, bottle, cog, mug
from rooms import AMBER, BRASS, CANVAS, CREAM, DARK, INK, IRON, LEATHER, RED, ROCK, STEEL, TEAL, WOOD, Room, lamp_light
from tiles import Page

HULL, DECK, COPPER, BLUE, LEAF, WHITE = (RAMP[n] for n in ("ship_hull", "ship_deck", "roof", "blue", "leaf", "white"))
PINK, GREEN, NAVY, VIOLET, SAIL = (RAMP[n] for n in ("room_raspberry", "green", "hair_black", "violet", "room_cream"))
GOLD = ("#8a5a1c", "#e0a02c", "#ffd050", "#fff0a8", "#fffdf0")


# On deck ---------------------------------------------------------------------------------------------

def helm() -> np.ndarray:
    """The wheel, seen from the side and a little from behind. One spoke is a paler wood than the rest."""
    f = Room(2, 2)
    post = f.paint((13, 18, 7, 12, HULL[2]), (13, 18, 2, 12, HULL[4]), (18, 18, 2, 12, HULL[1]), (10, 28, 13, 3, HULL[1]), (10, 28, 13, 1, HULL[3]))
    ring = f.oval(16, 13, 8.4, 11) & ~f.oval(16, 13, 5.6, 8.2)
    spokes = [f.limb([(16 - dx, 13 - dy), (16 + dx, 13 + dy)], [1.5, 1.5], "wood") for dx, dy in ((0, 12.4), (7, 7.4), (7, -7.4), (9.4, 0))]
    new = f.limb([(16, 13), (16, 1)], [1.7, 1.7], "brass")
    hub = f.fill((f.oval(16, 13, 3, 3.6), BRASS[2]), (f.oval(15, 12, 1.5, 1.8), BRASS[4]))
    return f.end([post, *spokes, f.fill((ring, HULL[3]), (ring & (f.xx + f.yy < 26), HULL[4]), (ring & (f.xx + f.yy > 34), HULL[2])), new, hub], (18, 30, 10, 1.6))


def binnacle() -> np.ndarray:
    """A brass compass in its box. Its lamp is the first one that is lit at dusk."""
    f = Room(1, 2)
    return f.end([f.paint((3, 16, 10, 14, HULL[2]), (3, 16, 2, 14, HULL[3]), (11, 16, 2, 14, HULL[1]), (3, 22, 10, 1, BRASS[2]), (2, 28, 12, 3, HULL[1]), (2, 28, 12, 1, HULL[3])),
                  f.fill((f.oval(8, 13, 6, 5), BRASS[2]), (f.oval(7, 11.6, 4, 3), BRASS[4]), (f.oval(8, 13, 4, 2.8), "#fffaf0")), f.fill((f.stroke((6, 14), (10, 12)), RED[2]), line=False),
                  f.paint((0, 11, 2, 4, RED[2]), (0, 11, 2, 1, RED[3])), f.paint((14, 11, 2, 4, GREEN[2]), (14, 11, 2, 1, GREEN[3]))], (9, 30.4, 7, 1.4))


def mast(marks: bool, rows: int = 9) -> np.ndarray:
    """A mast with its iron hoops and a rail of belaying pins. The main mast carries the heights of two
    brothers: C on the left, a new cut every birthday until he was thirteen, and D on the right."""
    f = Room(3, rows)
    low = f.h
    wide = 12 if marks else 10
    x = 24 - wide // 2
    pole = f.paint((x, 0, wide, low - 5, WOOD[3]), (x, 0, 3, low - 5, WOOD[4]), (x + wide - 4, 0, 4, low - 5, WOOD[2]), (x + wide - 1, 0, 1, low - 5, WOOD[1]))
    grain = f.paint(*[(x + 3 + (y * 5 // 7) % (wide - 7), y, 1, 6, WOOD[2]) for y in range(3, low - 50, 17)], line=False)
    hoops = f.paint(*[part for y in range(12, low - 44, 40) for part in ((x - 1, y, wide + 2, 3, IRON[2]), (x - 1, y, wide + 2, 1, IRON[3]))])
    foot = f.paint((x - 2, low - 7, wide + 4, 6, IRON[1]), (x - 2, low - 7, wide + 4, 1, IRON[3]))
    layers = [pole, grain, hoops, foot]
    # The rail with its pins and hanging coils stands behind the marks, a little to each side.
    rail = [f.paint((3, low - 18, 17, 3, HULL[3]), (3, low - 18, 17, 1, HULL[4]), (4, low - 15, 2, 13, HULL[2]), (28, low - 18, 17, 3, HULL[3]), (28, low - 18, 17, 1, HULL[4]), (42, low - 15, 2, 13, HULL[1]))]
    for px in (8, 12, 36, 40):
        rail.append(f.paint((px, low - 21, 2, 8, WOOD[4])))
    for px in (9, 38):
        rail.append(f.fill((f.oval(px, low - 9, 3, 5) & ~f.oval(px, low - 9, 1, 3), CANVAS[2]), (f.oval(px, low - 9, 3, 5) & ~f.oval(px, low - 9, 1, 3) & (f.xx < px), CANVAS[3])))
    layers = rail + layers
    if marks:
        cut = WOOD[0]
        layers.append(f.words("C", x + 2, low - 41, cut))
        layers.append(f.words("D", x + 7, low - 41, cut))
        own = [(x + 1, low - y, 4, 1, cut) for y in (12, 15, 18, 21, 24, 26)] + [(x + 1, low - y + 1, 4, 1, WOOD[4]) for y in (12, 15, 18, 21, 24, 26)]
        his = [(x + 7, low - y, 4, 1, cut) for y in (22, 26, 30, 32)] + [(x + 7, low - y + 1, 4, 1, WOOD[4]) for y in (22, 26, 30, 32)]
        layers.append(f.paint(*own, *his, line=False))
    return f.end(layers)


def main_sail(frame: int, part: int) -> np.ndarray:
    """The lower edge of the big sail on its boom, in two halves. Patches of three other sails are in it."""
    f = Room(8, 3)
    c = SAIL
    foot = 30 + 1.6 * steady.sin((f.xx / 128 * 3 - frame / 4) * 2 * math.pi)
    cloth = (f.yy < foot) & (f.xx > 8 + (foot - f.yy) * 0.16) & (f.xx < 122)
    img = pixel.new(f.w, f.h)
    pixel.paint(img, cloth, c[2])
    fold = steady.sin((f.xx / 128 * 3 - frame / 4) * 2 * math.pi + f.yy * 0.05)
    pixel.paint(img, cloth & (fold > 0.55), c[3])
    pixel.paint(img, cloth & (fold < -0.72), blend(c[2], c[1], 0.55))
    pixel.paint(img, cloth & (f.xx % 26 == 3), blend(c[2], c[1], 0.7))
    pixel.paint(img, cloth & (f.yy > foot - 3), c[1])
    for x, y, w, h, color in ((26, 6, 13, 11, TEAL[3]), (84, 13, 11, 10, RAMP["coral_gold"][2])):
        patch = f.box(x, y, w, h)
        pixel.paint(img, patch & cloth, color)
        stitch = patch & ~f.box(x + 1, y + 1, w - 2, h - 2) & ((f.xx + f.yy) % 3 == 0)
        pixel.paint(img, stitch, c[3])
    ties = f.paint(*[(x, 28, 2, 6, CANVAS[2]) for x in range(14, 122, 18)])
    boom = f.paint((2, 33, 126, 5, WOOD[3]), (2, 33, 126, 1, WOOD[4]), (2, 37, 126, 1, WOOD[1]), (2, 32, 4, 7, IRON[2]), (60, 32, 3, 7, IRON[2]), (60, 32, 3, 1, IRON[3]))
    whole = f.end([f.layer(img), boom, ties])
    return whole[:, part * 64:part * 64 + 64]


def fore_sail(frame: int) -> np.ndarray:
    """The square sail of the fore mast, full of wind, seen from its edge."""
    f = Room(4, 3)
    c = SAIL
    puff = (0, 1, 2, 1)[frame] * 0.6
    foot = 33 - 0.004 * (f.xx - 20) ** 2
    cloth = (f.yy < foot) & (f.xx > 7) & (f.xx < 47 + puff + 9 * steady.sin(np.clip(f.yy / 36, 0, 1) * math.pi * 0.9))
    img = pixel.new(f.w, f.h)
    pixel.paint(img, cloth, c[2])
    pixel.paint(img, cloth & (f.xx < 13), c[1])
    pixel.paint(img, cloth & (f.xx > 36 + puff * 2) & (f.yy < 26), c[3])
    pixel.paint(img, cloth & (f.yy > foot - 4), c[1])
    pixel.paint(img, cloth & (f.xx % 12 == 4), blend(c[2], c[1], 0.6))
    sheets = f.limb([(46 + puff, 30), (56, 46)], [1.4, 1.4], "canvas")
    return f.end([sheets, f.limb([(8, 32), (4, 46)], [1.4, 1.4], "canvas"), f.layer(img)])


def jib() -> np.ndarray:
    """The three-cornered sail before the fore mast, with its rope down to the bowsprit."""
    f = Room(9, 7)
    c = SAIL
    stay = f.fill((f.stroke((2, 0), (141, 104)), CANVAS[1]), (f.stroke((3, 0), (142, 104)), CANVAS[3]), line=False)
    cloth = f.shape([(10, 0), (22, 0), (134, 96), (122, 92), (40, 34)])
    img = pixel.new(f.w, f.h)
    pixel.paint(img, cloth, c[2])
    pixel.paint(img, cloth & ~pixel.shift(cloth, -5, 4), c[3])
    pixel.paint(img, cloth & ~pixel.shift(cloth, 1, -3), c[1])
    pixel.paint(img, cloth & ((f.xx * 3 + f.yy * 4) % 74 < 3), blend(c[2], c[1], 0.6))
    return f.end([stay, f.limb([(40, 34), (6, 46)], [1.4, 1.4], "canvas"), f.layer(img)])


def bowsprit() -> np.ndarray:
    f = Room(4, 2)
    return f.end([f.limb([(0, 18), (62, 9)], [6, 3.4], "wood"), f.paint((20, 13, 3, 7, IRON[2]), (20, 13, 3, 1, IRON[3])), f.limb([(24, 16), (0, 28)], [1.4, 1.4], "canvas")])


def shrouds() -> np.ndarray:
    """Ropes from the rail up to the mast, with rungs. Dario could climb them with a mug in his hand."""
    f = Room(4, 3)
    layers = []
    for k in range(4):
        low, high = 6 + k * 17, 20 + k * 8
        layers.append(f.fill((f.stroke((low, 44), (high, 0)), CANVAS[1]), line=False))
        layers.append(f.fill((f.stroke((low - 1, 44), (high - 1, 0)), CANVAS[3]), line=False))
        layers.append(f.paint((low - 2, 42, 4, 4, WOOD[1]), (low - 2, 42, 4, 1, WOOD[3])))
    for y in range(4, 42, 8):
        t = y / 44
        layers.append(f.paint((round(20 - 14 * t), y, round(24 + 27 * t), 1, CANVAS[2]), line=False))
    return f.end(layers)


def core(f: Room, cx: float, cy: float, lit: bool) -> list[np.ndarray]:
    """The Bellmetal Core in its claws: a bell without a mouth, with a gear of light around its waist."""
    if not lit:
        return [f.fill((f.oval(cx, cy + 3, 6, 3), "#2a1c26"), (f.oval(cx, cy + 4, 4.4, 1.6), "#4a2f33"), line=False)]
    return [f.fill((f.oval(cx, cy, 5.4, 6.4), GOLD[2]), (f.oval(cx - 1, cy - 1.6, 3.4, 3.8), GOLD[3]), (f.oval(cx - 1.4, cy - 2.4, 1.6, 2), GOLD[4]), (f.box(int(cx) - 6, int(cy) + 1, 12, 2) & f.oval(cx, cy, 5.8, 6.4), GOLD[1]))]


def engine(lit: bool, frame: int) -> np.ndarray:
    """The strange old engine: a copper drum, two big wheels, two pistons. The hollow on top waited
    longer than anybody knew for something the size of a Tide-Core."""
    f = Room(4, 4)
    turn = frame / 4 if lit else 0
    i, r = IRON, COPPER
    plate = f.paint((2, 50, 60, 11, i[1]), (2, 50, 60, 2, i[3]), (2, 60, 60, 1, i[0]), *[(x, 55, 2, 2, BRASS[2]) for x in range(6, 60, 10)])
    stroke = (0, 3, 6, 3)[frame] if lit else 2
    left = [cog(f, 13, 39, 9.5, 12, turn, BRASS), cog(f, 51, 39, 9.5, 12, -turn, BRASS)]
    pistons = []
    for x, d in ((21, stroke), (38, 6 - stroke)):
        pistons.append(f.paint((x + 1, 14 + d, 3, 16, STEEL[2]), (x + 1, 14 + d, 1, 16, STEEL[3]), (x - 1, 13 + d, 7, 3, BRASS[2]), (x - 1, 13 + d, 7, 1, BRASS[4])))
        pistons.append(f.paint((x - 1, 27, 7, 12, i[2]), (x - 1, 27, 2, 12, i[3]), (x + 5, 27, 1, 12, i[1]), (x - 1, 27, 7, 1, STEEL[3])))
    drum = f.drum(32, 27, 13, 5, 25, "roof", "", (6, 22), "brass")
    collar = f.fill((f.oval(32, 26, 10, 4), BRASS[1]), (f.oval(32, 25, 10, 4), BRASS[3]), (f.oval(32, 25, 7.4, 2.8), BRASS[1]))
    claws = [f.limb([(23, 25), (21, 17), (25, 10)], [2.6, 2.4, 1.6], "brass"), f.limb([(41, 25), (43, 17), (39, 10)], [2.6, 2.4, 1.6], "brass")]
    front = f.limb([(32, 28), (32, 23)], [2.8, 1.8], "brass")
    dial = f.fill((f.oval(32, 41, 5.4, 5.4), BRASS[2]), (f.oval(32, 41, 4, 4), "#fffaf0"))
    tip = ((35, 39), (35, 40), (35, 41), (35, 40))[frame] if lit else (29, 43)
    needle = f.fill((f.stroke((32, 41), tip), RED[2]), line=False)
    pipe = [f.limb([(24, 50), (18, 52), (8, 52)], [3, 3, 3], "verdigris"), f.limb([(40, 50), (46, 52), (56, 52)], [3, 3, 3], "verdigris")]
    valve = f.fill((f.oval(56, 54, 4, 4) & ~f.oval(56, 54, 2.2, 2.2), RED[2]), (f.box(55, 50, 2, 8) & f.oval(56, 54, 4, 4), RED[2]), (f.oval(56, 54, 4, 4) & ~f.oval(56, 54, 2.2, 2.2) & (f.yy < 53), RED[3]))
    return f.end([plate, *pistons, *left, drum, collar, *pipe, dial, needle, valve, *core(f, 32, 17, lit), *claws, front])


def core_light(frame: int) -> np.ndarray:
    """The gold of the core, and what it does to the brass around it."""
    f = Room(4, 4)
    glow = f.fill((f.oval(32, 17, 5.4, 6.4), GOLD[2]), (f.oval(31, 15.4, 3.8, 4.2), GOLD[3]), (f.oval(30.6, 14.6, 2, 2.4), GOLD[4]), line=False)
    band = f.fill((f.box(26 + frame * 3, 18, 3, 2) & f.oval(32, 17, 5.4, 6.4), GOLD[4]), line=False)
    rays = f.rays(32, 16, 12, frame, GOLD[2])
    drops = f.dots([(x, y, GOLD[3]) for x, y in ((21, 9 - frame), (43, 6 - frame), (32, 3 - frame))])
    return f.raw([rays, drops, glow, band])


def paddle_box(near: bool, turning: bool, frame: int) -> np.ndarray:
    """The housing of a paddle wheel, painted like a sun that has seen some weather. Below its rim the
    paddles come around, and the water knows about it."""
    f = Room(4, 4)
    low = 50 if near else 60
    cx, cy, r = 32, 38 if near else 40, 29
    d = steady.hypot(f.xx + 0.5 - cx, f.yy + 0.5 - cy)
    a = np.degrees(steady.arctan2(cy - f.yy - 0.5, f.xx + 0.5 - cx))
    house = (d < r) & (f.yy < low - 6)
    img = pixel.new(f.w, f.h)
    pixel.paint(img, house, TEAL[2])
    beam = np.mod(a + 9, 36) < 18
    pixel.paint(img, house & beam, SAIL[2])
    pixel.paint(img, house & beam & (a < 60), SAIL[1])
    pixel.paint(img, house & ~beam & (a < 60), TEAL[1])
    pixel.paint(img, house & (d < 12), RAMP["coral_gold"][2])
    pixel.paint(img, house & (d < 12) & (a > 90), RAMP["coral_gold"][3])
    pixel.paint(img, house & (d >= 12) & (d < 13.4), HULL[0])
    pixel.paint(img, house & (d > r - 5), HULL[3])
    pixel.paint(img, house & (d > r - 5) & (a > 75), HULL[4])
    pixel.paint(img, house & (d > r - 5) & (a < 40), HULL[2])
    pixel.paint(img, house & (d > r - 5) & (d < r - 4), HULL[0])
    pixel.paint(img, house & (f.yy > low - 11), HULL[2])
    pixel.paint(img, house & (f.yy == low - 11), HULL[4])
    layers = []
    if near:
        wheel = pixel.new(f.w, f.h)
        hole = f.box(cx - 25, low - 6, 50, 9)
        pixel.paint(wheel, hole, "#241826")
        step = frame * 3 if turning else 0
        for k in range(-1, 6):
            x = cx - 25 + k * 12 - step + 6
            pixel.paint(wheel, hole & f.box(x, low - 6, 4, 9), WOOD[2])
            pixel.paint(wheel, hole & f.box(x, low - 6, 1, 9), WOOD[4])
        layers.append(f.layer(wheel))
    layers.append(f.layer(img))
    out = f.end(layers)
    if near and turning:
        foam = pixel.new(f.w, f.h)
        for x in range(2, 62):
            high = (3, 5, 4, 7, 5, 3, 4, 6)[(x // 3 + frame * 3) % 8]
            pixel.rect(foam, x, low + 5 - high, 1, high + (x * 7 + frame) % 3, "#e2faec")
            if (x + frame * 5) % 4 == 0:
                pixel.rect(foam, x, low + 6, 2, 1, "#8accd6")
        for x, y in (((8, 40), (55, 38), (20, 42)), ((5, 38), (58, 41), (46, 43)), ((10, 37), (53, 36), (30, 43)), ((3, 42), (60, 39), (15, 40)))[frame]:
            pixel.rect(foam, x, y, 2, 2, "#e2faec")
        pixel.over(out, foam)
    return out


def shaft_cover() -> np.ndarray:
    """The boards over the paddle shaft. Everybody trips over them once."""
    f = Room(1, 1)
    return f.raw([f.paint((2, 0, 12, 16, HULL[2]), (2, 0, 2, 16, HULL[4]), (12, 0, 2, 16, HULL[1]), (1, 0, 1, 16, HULL[0]), (14, 0, 1, 16, HULL[0]), (4, 7, 8, 1, HULL[1]), (4, 15, 8, 1, HULL[1]), (7, 3, 2, 2, BRASS[2]), (7, 3, 1, 1, BRASS[4]), line=False)])


def camp_mat() -> np.ndarray:
    """A round of old sailcloth with a rope sewn around it. The faded sun in the middle was Dario's idea."""
    f = Room(7, 6)
    c, cx, cy = CANVAS, 56, 48
    rope = f.oval(cx, cy, 54, 45)
    cloth = f.oval(cx, cy, 51, 42)
    a = np.degrees(steady.arctan2(f.yy + 0.5 - cy, (f.xx + 0.5 - cx) * 0.84))
    d = steady.hypot((f.xx + 0.5 - cx) * 0.84, f.yy + 0.5 - cy)
    img = pixel.new(f.w, f.h)
    base, faded, dim = SAIL[1], blend(SAIL[1], RAMP["coral_gold"][2], 0.42), blend(SAIL[1], WOOD[2], 0.28)
    pixel.paint(img, pixel.shift(rope, 1, 2), DECK[1])
    pixel.paint(img, rope, c[1])
    pixel.paint(img, rope & ((f.xx + f.yy) % 5 < 2), c[3])
    pixel.paint(img, cloth, base)
    pixel.paint(img, cloth & (d < 41) & (d > 38.6), dim)
    pixel.paint(img, cloth & (d < 34) & (d > 21) & (np.mod(a + 7.5, 30) < 15 - (d - 21) * 0.9), faded)
    pixel.paint(img, cloth & (d < 18), faded)
    pixel.paint(img, cloth & (d < 18) & (d > 16), dim)
    pixel.paint(img, cloth & (f.xx % 28 == 14) & (d > 18), blend(base, dim, 0.7))
    return img


def brazier(lit: bool) -> np.ndarray:
    """An iron bowl on three legs in a tray of sand, with a kettle hook."""
    f = Room(2, 2)
    tray = f.fill((f.oval(16, 27, 13, 4), IRON[1]), (f.oval(16, 26, 13, 4), IRON[3]), (f.oval(16, 26, 11, 3), RAMP["sand"][2]), (f.oval(14, 25.4, 6, 1.4), RAMP["sand"][3]))
    legs = f.merge([f.limb([(9, 17), (7, 27)], [1.8, 1.8], "iron"), f.limb([(23, 17), (25, 27)], [1.8, 1.8], "iron"), f.limb([(16, 19), (16, 29)], [1.8, 1.8], "iron")])
    bowl = f.fill((f.shape([(5, 12), (27, 12), (23, 20), (9, 20)]), IRON[2]), (f.shape([(5, 12), (13, 12), (13, 20), (9, 20)]), IRON[3]), (f.oval(16, 12, 11.4, 3.6), IRON[3]), (f.oval(16, 12.4, 9.4, 2.6), "#3a1722" if lit else "#33293a"))
    coals = f.dots([(x, y, color) for x, y, color in ((10, 12, ROCK[1]), (13, 13, ROCK[2]), (17, 12, ROCK[1]), (20, 13, ROCK[2]), (22, 12, ROCK[1]), (15, 11, ROCK[2]))] if not lit else [(x, y, AMBER[2]) for x, y in ((9, 12), (12, 13), (16, 13), (20, 13), (23, 12))])
    logs = f.merge([f.limb([(10, 12), (20, 8)], [2.4, 2.4], "wood"), f.limb([(22, 12), (12, 8)], [2.4, 2.4], "wood")])
    return f.end([tray, legs, bowl, coals, logs], (18, 30, 13, 1.6))


def brazier_light(frame: int) -> np.ndarray:
    """Fire: three tongues that lean by turns, and sparks."""
    f = Room(2, 2)
    a, sway = AMBER, (-1, 0, 1, 0)[frame]
    tall = (9, 11, 10, 12)[frame]
    big = f.shape([(8, 12), (9, 7), (12 + sway, 12 - tall + 3), (14, 6), (16 + sway * 2, 11 - tall), (19, 6), (21 + sway, 12 - tall + 4), (24, 12), (20, 14), (12, 14)])
    mid = f.shape([(11, 13), (12, 8), (14 + sway, 5), (16, 8), (18 + sway, 4), (20, 9), (21, 13)])
    heart = f.shape([(13, 13), (14, 10), (16 + sway, 7), (18, 10), (19, 13)])
    sparks = [(6 + frame, 6 - frame, a[3]), (25 - frame, 4 - frame // 2, a[2]), (20, 1 + frame % 2, a[3])]
    return f.raw([f.dots(sparks), f.fill((big, a[1]), (mid, a[2]), (heart, a[4]), line=False)])


def coil(big: bool) -> np.ndarray:
    f = Room(1, 1)
    rings = ((12, 6.8), (10, 6.2), (8, 5.6)) if big else ((12, 5.8), (10.4, 5))
    layers = [f.fill((f.oval(8, y, rx, rx * 0.45), CANVAS[1]), (f.oval(8, y - 0.8, rx, rx * 0.45), CANVAS[2]), (f.oval(8, y - 1.2, rx - 1.6, rx * 0.45 - 0.9), CANVAS[3]), (f.oval(8, y - 0.8, rx - 3, rx * 0.45 - 1.4), HULL[1])) for y, rx in rings]
    return f.end(layers + [f.limb([(12, 13), (15, 14)], [1.6, 1.4], "canvas")])


def barrel() -> np.ndarray:
    f = Room(1, 2)
    return f.end([f.drum(8, 15, 6.4, 3, 12, "wood", "", (3, 9)), f.paint((6, 21, 4, 2, TEAL[2]), line=False)], (10, 30, 7, 1.6))


def barrels() -> np.ndarray:
    """Water, apples, and one that is labeled `not apples` in Dario's hand."""
    f = Room(2, 2)
    fruit = f.dots([(20, 13, RED[2]), (22, 12, RED[3]), (24, 13, RED[2]), (21, 14, LEAF[3]), (23, 14, RED[2]), (25, 14, YELLOW[2])])
    return f.end([f.drum(9, 11, 7, 3.2, 16, "wood", "", (4, 12)), f.drum(23, 14, 7, 3.4, 13, "wood", RED[1], (3, 10)), fruit, f.paper(5, 18, 8, 5, 1)], (18, 30, 14, 1.6))


def crate() -> np.ndarray:
    f = Room(1, 1)
    w = WOOD
    return f.end([f.paint((1, 3, 14, 12, w[2]), (1, 3, 14, 3, w[4]), (1, 14, 14, 1, w[1]), (2, 7, 12, 1, w[1]), (2, 7, 2, 7, w[3]), (12, 7, 2, 7, w[1])), f.fill((f.stroke((4, 13), (12, 8)), w[4]), line=False)])


def hatch_down() -> np.ndarray:
    """The way below: a coaming, a sliding lid pushed back, a ladder, and lamplight on the rungs."""
    f = Room(2, 2)
    rim = f.paint((1, 3, 30, 28, HULL[2]), (1, 3, 30, 2, HULL[4]), (1, 3, 2, 28, HULL[3]), (29, 5, 2, 26, HULL[1]), (1, 28, 30, 3, HULL[3]), (1, 28, 30, 1, HULL[4]))
    dark = f.paint((4, 8, 24, 19, "#3a2030"), (4, 16, 24, 11, "#5a3134"), (4, 23, 24, 4, "#8a5038"), line=False)
    ladder = f.paint((10, 8, 2, 19, WOOD[3]), (20, 8, 2, 19, WOOD[2]), *[(12, y, 8, 2, WOOD[4] if y > 16 else WOOD[2]) for y in (10, 15, 20, 25)], line=False)
    lid = f.paint((1, 0, 30, 7, DECK[2]), (1, 0, 30, 1, DECK[3]), (1, 6, 30, 1, DECK[0]), (8, 1, 1, 5, DECK[1]), (16, 1, 1, 5, DECK[1]), (24, 1, 1, 5, DECK[1]), (13, 3, 7, 1, IRON[2]))
    return f.end([rim, dark, ladder, lid])


def gangway() -> np.ndarray:
    """A gap in the rail with a rope across it. The plank waits beside it for the next pier."""
    f = Room(3, 2)
    gap = f.paint((8, 9, 26, 5, blend(HULL[3], HULL[2], 0.5)), (8, 14, 26, 14, HULL[1]), (8, 26, 26, 3, HULL[0]), line=False)
    posts = f.paint((5, 4, 4, 25, HULL[3]), (5, 4, 1, 25, HULL[4]), (4, 3, 6, 3, BRASS[2]), (4, 3, 6, 1, BRASS[4]), (33, 4, 4, 25, HULL[3]), (33, 4, 1, 25, HULL[4]), (32, 3, 6, 3, BRASS[2]), (32, 3, 6, 1, BRASS[4]))
    steps = f.paint((11, 16, 20, 3, WOOD[3]), (11, 16, 20, 1, WOOD[4]), (11, 21, 20, 4, WOOD[3]), (11, 21, 20, 1, WOOD[4]), (11, 26, 20, 4, WOOD[3]), (11, 26, 20, 1, WOOD[4]))
    rope = f.limb([(9, 7), (15, 12), (21, 13), (27, 12), (33, 7)], [1.8] * 5, "red")
    plank = f.merge([f.limb([(41, 6), (44, 30)], [5, 5], "wood"), f.fill(*[(f.box(39, y, 7, 1), WOOD[1]) for y in range(10, 30, 5)], line=False)])
    return f.end([gap, posts, steps, rope, plank])


def plant_pot() -> np.ndarray:
    """A crate garden, for later: a lemon tree that somebody will have to talk to."""
    f = Room(1, 2)
    crown = f.oval(8, 9, 6.6, 6.4) | f.oval(4.6, 12, 4, 3.6) | f.oval(11.6, 12, 4, 3.6)
    leaves = f.fill((crown, LEAF[2]), (crown & ((f.xx + f.yy * 2) % 5 < 2), LEAF[1]), (f.oval(6.4, 6.4, 3.6, 3) & ((f.xx + f.yy) % 3 > 0), LEAF[3]))
    return f.end([f.paint((7, 14, 2, 8, WOOD[2])), leaves, f.dots([(5, 12, YELLOW[2]), (5, 13, YELLOW[1]), (11, 9, YELLOW[2]), (11, 10, YELLOW[1]), (8, 14, YELLOW[2])]),
                  f.paint((3, 21, 10, 9, COPPER[2]), (3, 21, 3, 9, COPPER[3]), (11, 21, 2, 9, COPPER[1]), (2, 20, 12, 3, COPPER[3]), (2, 22, 12, 1, COPPER[1]))], (10, 30, 7, 1.6))


def locker(ramp: str) -> np.ndarray:
    """A deck locker with a cushion: a seat for two, and everything else is under it."""
    f = Room(2, 2)
    r = RAMP[ramp]
    return f.end([f.paint((1, 14, 30, 16, HULL[2]), (1, 21, 30, 1, HULL[1]), (1, 28, 30, 2, HULL[1]), (3, 23, 12, 5, HULL[3]), (17, 23, 12, 5, HULL[3]), (3, 23, 12, 1, HULL[4]), (17, 23, 12, 1, HULL[4]), (14, 20, 4, 4, BRASS[2]), (14, 20, 4, 1, BRASS[4])),
                  f.paint((1, 11, 30, 7, r[2]), (1, 11, 30, 2, r[3]), (1, 17, 30, 1, r[1]), (15, 11, 1, 7, r[1]))])


def laundry(frame: int) -> np.ndarray:
    """A line between two poles: a blue cape, a green skirt, a pink shirt, a red bandana in Sophie's size."""
    f = Room(4, 3)
    sway = (0, 1, 1, 0)[frame]
    poles = f.paint((2, 4, 3, 42, WOOD[2]), (2, 4, 1, 42, WOOD[4]), (59, 4, 3, 42, WOOD[2]), (59, 4, 1, 42, WOOD[4]))
    line = f.limb([(4, 7), (20, 10), (32, 11), (46, 10), (60, 7)], [1.2] * 5, "canvas")
    def cloth(points: list[tuple[float, float]], r: list[str], fold: int) -> np.ndarray:
        mask = f.shape([(x + (sway if y > 16 else 0), y) for x, y in points])
        return f.fill((mask, r[2]), (mask & (f.xx % 6 < 2), r[3]), (mask & ((f.xx + fold) % 6 == 4), r[1]))
    cape = cloth([(8, 9), (19, 10), (21, 31), (7, 30)], BLUE, 0)
    skirt = cloth([(23, 11), (31, 11), (34, 25), (21, 25)], GREEN, 1)
    shirt = cloth([(36, 11), (38, 10), (45, 10), (47, 11), (49, 17), (46, 18), (46, 27), (37, 27), (37, 18), (34, 17)], PINK, 2)
    scarf = cloth([(50, 10), (58, 8), (55, 21)], RED, 3)
    pegs = f.paint(*[(x, y, 1, 3, WOOD[4]) for x, y in ((10, 8), (17, 8), (24, 9), (30, 9), (38, 9), (45, 8), (51, 8), (56, 7))], line=False)
    return f.end([poles, line, cape, skirt, shirt, scarf, pegs])


def rail_lantern() -> np.ndarray:
    """A lantern on an iron arm. Its flame is `rail_lantern_light`."""
    f = Room(1, 2)
    return f.end([f.paint((7, 16, 2, 15, IRON[2]), (7, 16, 1, 15, IRON[3])), f.paint((5, 5, 7, 2, BRASS[2]), (6, 3, 5, 2, BRASS[1]), (7, 1, 3, 2, BRASS[2]), (5, 7, 7, 8, "#e9d6a2"), (5, 7, 1, 8, BRASS[1]), (11, 7, 1, 8, BRASS[1]), (4, 15, 9, 2, BRASS[2]), (4, 15, 9, 1, BRASS[4]))])


def stern_lantern() -> np.ndarray:
    """The big lantern at the stern. For two years nobody lit it."""
    f = Room(2, 3)
    glass = f.shape([(10, 13), (22, 13), (24, 20), (21, 28), (11, 28), (8, 20)])
    return f.end([f.paint((14, 30, 4, 17, IRON[2]), (14, 30, 1, 17, IRON[3])), f.limb([(16, 40), (8, 46)], [2, 2], "iron"), f.fill((glass, "#e9d6a2"), (glass & (f.xx < 14), "#fff2c8")),
                  f.paint((15, 13, 2, 15, BRASS[1]), line=False), f.fill((f.shape([(8, 13), (24, 13), (20, 7), (12, 7)]), BRASS[2]), (f.shape([(8, 13), (14, 13), (13, 7), (12, 7)]), BRASS[4])),
                  f.paint((14, 3, 4, 4, BRASS[2]), (14, 3, 4, 1, BRASS[4])), f.paint((9, 28, 14, 3, BRASS[2]), (9, 28, 14, 1, BRASS[4]))])


def porthole_light() -> np.ndarray:
    """Lamplight in a porthole of the ship's side, for the night."""
    f = Room(2, 3)
    glass = f.oval(16, 17, 3.4, 3.4)
    return f.fill((glass, AMBER[3]), (glass & (f.xx + f.yy < 32), AMBER[4]), line=False)


def windlass() -> np.ndarray:
    """The drum that lifts the anchor, with the chain around it."""
    f = Room(3, 2)
    drum = f.fill((f.box(8, 12, 32, 12), WOOD[2]), (f.box(8, 12, 32, 4), WOOD[4]), (f.box(8, 21, 32, 3), WOOD[1]))
    chain = [f.fill((f.box(x, 11, 3, 14) & (f.yy % 4 < 3), IRON[2]), (f.box(x, 11, 1, 14) & (f.yy % 4 < 3), IRON[3])) for x in (18, 23, 28)]
    ends = f.paint((3, 7, 6, 23, HULL[2]), (3, 7, 2, 23, HULL[4]), (39, 7, 6, 23, HULL[2]), (39, 7, 2, 23, HULL[4]), (3, 7, 6, 2, BRASS[2]), (39, 7, 6, 2, BRASS[2]))
    return f.end([drum, *chain, ends, f.limb([(44, 12), (47, 6)], [2, 2], "wood")])


def ship_bell() -> np.ndarray:
    """The ship's bell on its little gallows. The name on it is older than the name of the ship."""
    f = Room(1, 2)
    return f.end([f.paint((2, 5, 2, 26, HULL[2]), (2, 5, 1, 26, HULL[4]), (12, 5, 2, 26, HULL[2]), (12, 5, 1, 26, HULL[4]), (1, 4, 14, 3, HULL[3]), (1, 4, 14, 1, HULL[4])), bell(f, 8, 8, 4.6), f.limb([(8, 17), (8, 23)], [1.4, 1.4], "red")])


def boat() -> np.ndarray:
    """Ellie's skiff, lashed down on blocks with her mast unstepped. She is the ship's boat now."""
    f = Room(5, 2)
    side = f.shape([(2, 9), (76, 9), (79, 7), (72, 26), (10, 26)])
    open_ = f.shape([(5, 9), (73, 9), (68, 15), (11, 15)])
    img = pixel.new(f.w, f.h)
    pixel.paint(img, side, WOOD[3])
    pixel.paint(img, side & (f.yy < 14), WOOD[4])
    pixel.paint(img, side & (f.yy > 15) & (f.yy < 19), TEAL[2])
    pixel.paint(img, side & (f.yy > 20), WOOD[2])
    pixel.paint(img, side & (f.yy > 23), WOOD[1])
    pixel.paint(img, open_, HULL[1])
    pixel.paint(img, open_ & (f.xx % 18 < 4), WOOD[2])
    spar = f.limb([(8, 8), (74, 6)], [2.6, 2], "wood")
    sail = f.merge([f.limb([(18, 7), (56, 5)], [5, 5], "canvas"), f.paint((26, 4, 2, 6, RED[2]), (44, 3, 2, 6, RED[2]))])
    ropes = f.paint((20, 6, 2, 22, CANVAS[3]), (58, 5, 2, 23, CANVAS[3]))
    blocks = f.paint((14, 25, 8, 6, HULL[2]), (14, 25, 8, 1, HULL[4]), (56, 25, 8, 6, HULL[2]), (56, 25, 8, 1, HULL[4]))
    return f.end([blocks, f.layer(img), spar, sail, ropes])


def bucket() -> np.ndarray:
    """A mop in a bucket. The mop is new. The bucket has a name painted on it: PRINCE."""
    f = Room(1, 2)
    return f.end([f.limb([(10, 22), (6, 3)], [1.8, 1.8], "wood"), f.fill((f.shape([(3, 21), (13, 21), (12, 30), (4, 30)]), STEEL[1]), (f.shape([(3, 21), (6, 21), (6, 30), (4, 30)]), STEEL[3]), (f.oval(8, 21, 5.4, 2), STEEL[2]), (f.oval(8, 21.4, 4, 1.2), RAMP["shallow"][3])), f.paint((4, 25, 8, 1, STEEL[0]), line=False)], (10, 30, 6, 1.4))


# Below -----------------------------------------------------------------------------------------------

def bunk(cloth: str, curtain: str, extra) -> np.ndarray:
    """A bunk let into the side of the ship, with a shelf, a curtain and what its owner put there."""
    f = Room(3, 2)
    r, c = RAMP[cloth], RAMP[curtain]
    frame = f.paint((0, 1, 48, 30, HULL[2]), (0, 1, 48, 2, HULL[4]), (0, 1, 2, 30, HULL[3]), (46, 3, 2, 28, HULL[1]), line=False)
    inside = f.paint((3, 5, 42, 20, "#3a2433"), (3, 5, 42, 2, "#2a1a28"), (3, 9, 42, 2, HULL[2]), (3, 9, 42, 1, HULL[3]), line=False)
    bed = f.paint((3, 18, 42, 7, r[2]), (3, 18, 42, 2, r[3]), (3, 24, 42, 1, r[1]), (4, 15, 11, 7, "#fff8ea"), (4, 15, 11, 2, "#ffffff"), (4, 21, 11, 1, CREAM[1]))
    board = f.paint((0, 25, 48, 6, HULL[3]), (0, 25, 48, 1, HULL[4]), (0, 30, 48, 1, HULL[0]), (4, 27, 18, 2, HULL[2]), (26, 27, 18, 2, HULL[2]), (12, 27, 2, 1, BRASS[3]), (34, 27, 2, 1, BRASS[3]), line=False)
    drape = f.merge([f.paint((38, 3, 7, 23, c[2]), (39, 3, 1, 23, c[3]), (42, 3, 1, 23, c[3]), (44, 3, 1, 23, c[1]), (41, 3, 1, 23, c[1])), f.paint((2, 3, 44, 1, BRASS[3]), line=False)])
    return f.raw([frame, inside, bed, *extra(f), board, drape])


def ellie_things(f: Room) -> list[np.ndarray]:
    """Things that washed ashore, seedlings in tea tins, a pressed fern."""
    pots = [f.merge([f.paint((x, 6, 4, 4, tin), (x, 6, 1, 4, "#ffffff")), f.paint((x + 1, 3, 1, 3, LEAF[2]), (x, 3, 1, 1, LEAF[3]), (x + 2, 2, 2, 2, LEAF[3]))]) for x, tin in ((6, COPPER[2]), (12, TEAL[2]))]
    shells = f.dots([(19, 8, "#ffffff"), (20, 8, PINK[3]), (22, 8, PINK[2]), (23, 8, "#ffffff"), (23, 7, "#ffffff"), (26, 8, RAMP["cyan"][2]), (27, 8, RAMP["cyan"][3])])
    fern = f.merge([f.paint((30, 11, 6, 6, "#fff8e4")), f.paint((33, 12, 1, 4, LEAF[1]), (31, 12, 4, 1, LEAF[2]), (31, 14, 4, 1, LEAF[2]), line=False)])
    return pots + [shells, fern]


def caelen_things(f: Room) -> list[np.ndarray]:
    """The blanket is folded to the inch. A whittling knife, a splinter of a pier, a letter with a child's drawing."""
    fold = f.paint((18, 17, 18, 2, "#ffffff"), (18, 19, 18, 1, BLUE[1]), line=False)
    letter = f.merge([f.paint((26, 11, 9, 6, "#fff8e4")), f.grid("bbb\nbYb\n.b.", {"b": BLUE[2], "Y": YELLOW[2]}, 29, 12, line=False)])
    knife = f.paint((7, 8, 4, 1, STEEL[3]), (11, 8, 3, 1, LEATHER[2]), (16, 7, 5, 2, WOOD[4]), line=False)
    books = f.paint((28, 4, 2, 5, BLUE[2]), (30, 5, 2, 4, RED[2]), (32, 4, 3, 5, LEATHER[2]))
    return [fold, letter, knife, books]


def tessa_things(f: Room) -> list[np.ndarray]:
    """Ribbons, a list of every roof so far with marks out of ten, a parcel nobody has claimed."""
    ribbons = [f.paint((x, 9, 2, long, r[2]), (x, 9, 1, long, r[3]), line=False) for x, long, r in ((6, 5, PINK), (9, 4, YELLOW), (17, 7, TEAL), (20, 5, VIOLET), (23, 8, GLOW))]
    parcel = f.merge([f.paint((28, 13, 9, 7, CANVAS[2]), (28, 13, 9, 2, CANVAS[3])), f.paint((32, 13, 1, 7, RED[2]), (28, 16, 9, 1, RED[2]), line=False)])
    boots = f.paint((8, 6, 3, 3, LEATHER[2]), (12, 6, 3, 3, LEATHER[2]), (7, 5, 1, 2, "#ffffff"), (15, 5, 1, 2, "#ffffff"))
    list_ = f.merge([f.paper(27, 4, 6, 5, 2)])
    return ribbons + [boots, list_, parcel]


def corin_things(f: Room) -> list[np.ndarray]:
    """A fiddle, a pair of dice, and at the foot a second pillow and blanket, still folded."""
    fiddle = f.merge([f.fill((f.oval(24, 15, 3.6, 3.4) | f.oval(29, 15, 2.8, 2.8), RAMP["redbrown"][2]), (f.oval(23, 14, 2, 1.6), RAMP["redbrown"][3])), f.paint((31, 14, 7, 1, WOOD[1]), (24, 15, 7, 1, CREAM[3]), line=False)])
    dice = f.paint((8, 7, 2, 2, "#ffffff"), (11, 7, 2, 2, "#ffffff"), line=False)
    bottle_ = bottle(f, 17, 9, 6, GREEN)
    spare = f.merge([f.paint((28, 19, 9, 3, "#fff8ea"), (28, 22, 9, 3, RAMP["dusk"][2]), (28, 22, 9, 1, RAMP["dusk"][3]))])
    glove = f.paint((24, 6, 4, 3, LEATHER[2]), (24, 6, 4, 1, LEATHER[3]))
    return [dice, bottle_, glove, fiddle, spare]


def chart_wall() -> np.ndarray:
    """The sea chart, pinned over older charts, with a red thread that has only begun."""
    f = Room(4, 2)
    old = [f.paper(2, 5, 20, 16, 0, (CREAM[3], CREAM[2], CREAM[1])), f.paper(46, 7, 16, 17, 0, (CREAM[3], CREAM[2], CREAM[1]))]
    img = pixel.new(f.w, f.h)
    pixel.rect(img, 10, 3, 44, 24, "#f2dfb0")
    pixel.rect(img, 10, 3, 44, 1, "#fff2d0")
    pixel.rect(img, 10, 26, 44, 1, "#cfae78")
    pixel.rect(img, 12, 5, 40, 20, "#bfd8c4")
    for x, y, rx, ry, color in ((18, 20, 3.4, 2, LEAF[2]), (24, 14, 3, 2.2, CREAM[2]), (32, 18, 4, 2.6, LEAF[1]), (33, 9, 3.4, 2, "#ffffff"), (42, 11, 3, 1.8, YELLOW[2]), (43, 19, 3, 2.2, IRON[2]), (49, 8, 2, 2, RED[1])):
        pixel.paint(img, f.oval(x, y, rx, ry) & f.box(12, 5, 40, 20), color)
    pixel.paint(img, f.stroke((18, 20), (24, 14)), RED[2])
    for x, y in ((13, 7), (27, 22), (38, 23), (15, 12), (46, 15)):
        pixel.rect(img, x, y, 3, 1, "#86b4ae")
    pins = f.dots([(11, 4, BRASS[3]), (52, 4, BRASS[3]), (18, 19, RED[3]), (24, 13, RED[3])])
    return f.end([*old, f.layer(img), f.scribble(3, 8, 6, 4), f.scribble(56, 10, 5, 5), pins])


def chart_table() -> np.ndarray:
    """Dividers, a lamp, a log book. The last entry in the first hand is two years old."""
    f = Room(3, 2)
    return f.end([f.bench(1, 13, 46, 8, "wood", "ship_hull"), f.paper(8, 12, 22, 8, 0, ("#f2dfb0", "#e2c892", "#cfae78")), f.fill((f.oval(16, 16, 3, 1.6), "#bfd8c4"), (f.oval(24, 15, 2, 1.2), "#bfd8c4"), line=False),
                  f.merge([f.limb([(20, 9), (17, 17)], [1.2, 1.2], "steel"), f.limb([(20, 9), (24, 17)], [1.2, 1.2], "steel")]),
                  f.paint((33, 13, 11, 6, LEATHER[1]), (33, 12, 11, 5, "#fff8e4"), (38, 12, 1, 5, CREAM[1])), f.scribble(34, 13, 4, 2), f.paint((2, 9, 5, 8, BRASS[2]), (2, 9, 1, 8, BRASS[4]), (3, 10, 3, 5, "#e9d6a2"), (3, 7, 3, 2, BRASS[1]))])


def galley_table() -> np.ndarray:
    """The long table. There are six cups, and hooks for more."""
    f = Room(5, 2)
    top = f.bench(1, 12, 78, 10, "ship_deck", "ship_hull")
    grain = f.fill((f.box(3, 15, 74, 1) & (f.xx % 23 > 4), DECK[2]), (f.box(3, 19, 74, 1) & (f.xx % 19 > 5), DECK[2]), line=False)
    bowl = lambda x, y, color: f.merge([f.fill((f.oval(x, y, 4, 2.2), "#ffffff"), (f.oval(x, y - 0.2, 2.8, 1.2), color)), f.paint((x - 3, y + 2, 6, 1, WHITE[1]), line=False)])
    fruit = f.merge([f.fill((f.oval(40, 15, 7, 3), TEAL[2]), (f.oval(40, 14, 6, 2), TEAL[1])), f.dots([(37, 13, RAMP["coral_gold"][3]), (38, 12, RAMP["coral_gold"][3]), (38, 13, RAMP["coral_gold"][2]), (40, 12, YELLOW[2]), (41, 12, YELLOW[2]), (41, 13, YELLOW[3]), (43, 13, LEAF[3]), (42, 13, LEAF[3])])])
    cards = f.paint((22, 17, 4, 3, "#ffffff"), (24, 16, 4, 3, "#ffffff"), (25, 17, 1, 1, RED[2]))
    return f.end([top, grain, bowl(10, 15, AMBER[2]), bowl(58, 18, AMBER[1]), fruit, cards, mug(f, 16, 11, BLUE), mug(f, 50, 11, PINK), mug(f, 30, 15, GREEN), mug(f, 66, 13, YELLOW), mug(f, 71, 15, BRASS)])


def bench(columns: int = 5) -> np.ndarray:
    f = Room(columns, 1)
    return f.end([f.paint((1, 4, f.w - 2, 5, DECK[2]), (1, 4, f.w - 2, 1, DECK[3]), (1, 8, f.w - 2, 2, HULL[2]), (6, 10, 3, 5, HULL[2]), (f.w - 9, 10, 3, 5, HULL[2]))])


def stove(frame: int) -> np.ndarray:
    """A small galley stove with a rail, so that the kettle stays where it is in a swell."""
    f = Room(2, 3)
    i = IRON
    body = f.paint((2, 27, 28, 18, i[1]), (2, 27, 28, 3, i[3]), (2, 30, 2, 15, i[2]), (4, 45, 3, 2, i[1]), (25, 45, 3, 2, i[1]), (7, 34, 18, 8, i[0]), (2, 25, 28, 1, BRASS[3]), (2, 25, 1, 3, BRASS[2]), (29, 25, 1, 3, BRASS[2]))
    a, fire = AMBER, pixel.new(f.w, f.h)
    pixel.rect(fire, 8, 35, 16, 6, "#5a2028")
    for k in range(8):
        t = (2, 4, 3, 5, 3, 4, 2, 4)[(k + frame * 2) % 8]
        pixel.rect(fire, 8 + k * 2, 41 - t, 2, t, a[2])
        pixel.rect(fire, 8 + k * 2, 41 - max(1, t - 2), 2, max(1, t - 2), a[3])
    pipe = f.paint((20, 0, 6, 27, i[2]), (20, 0, 2, 27, i[3]), (25, 0, 1, 27, i[1]), (19, 10, 8, 3, i[3]))
    kettle = f.merge([f.fill((f.oval(10, 22, 6, 5), COPPER[2]), (f.oval(8, 20, 3, 2.6), COPPER[3])), f.paint((15, 19, 3, 2, COPPER[2]), (8, 15, 5, 2, IRON[2]))])
    steam = f.fill((f.oval(18 + (frame % 2), 14 - frame * 2, 1.8, 1.8), "#fff8ea"), line=False)
    return f.end([pipe, body, f.layer(fire, line=False), kettle, steam])


def pan_rack() -> np.ndarray:
    """Pans, a net of onions, five hooks with cups and four without."""
    f = Room(3, 2)
    bar = f.paint((1, 6, 46, 2, HULL[4]), (1, 7, 46, 1, HULL[1]))
    pans = [f.merge([f.paint((x + 2, 8, 1, 5, IRON[2])), f.fill((f.oval(x + 3, 17, w, w), r[2]), (f.oval(x + 2, 16, w - 2, w - 2), r[3]))]) for x, w, r in ((3, 5, COPPER), (15, 4, IRON))]
    net = f.merge([f.paint((25, 8, 1, 3, CANVAS[2])), f.fill((f.oval(25.5, 16, 4, 6), RAMP["coral_gold"][2]), (f.oval(25.5, 16, 4, 6) & ((f.xx + f.yy) % 3 == 0), CANVAS[3]))])
    cups = [f.merge([f.paint((x, 8, 1, 2, BRASS[2]), (x - 1, 10, 4, 4, r[2]), (x - 1, 10, 1, 4, r[3]))]) for x, r in ((34, BLUE), (40, PINK))]
    return f.end([bar, *pans, net, *cups, f.paint((45, 8, 1, 2, BRASS[2]))])


def dog_corner() -> np.ndarray:
    """A big red blanket, a small one with moss-green squares on top of it, a bone, a ball, and two bowls: one is a basin."""
    f = Room(4, 2)
    big, small = f.shape([(2, 14), (40, 12), (44, 27), (4, 30)]), f.shape([(12, 16), (28, 14), (31, 23), (13, 25)])
    img = pixel.new(f.w, f.h)
    pixel.paint(img, big, RED[2])
    pixel.paint(img, big & ((f.xx + f.yy // 2) % 9 < 2), RED[1])
    pixel.paint(img, big & ~pixel.shift(big, 0, 2), RED[3])
    top = pixel.new(f.w, f.h)
    pixel.paint(top, small, LEAF[2])
    pixel.paint(top, small & ((f.xx // 4 + f.yy // 4) % 2 == 0), TEAL[2])
    pixel.paint(top, small & ~pixel.shift(small, 0, 1), LEAF[3])
    bone = f.merge([f.paint((33, 20, 7, 2, "#fff8ea")), f.dots([(32, 19, "#fff8ea"), (32, 22, "#fff8ea"), (40, 19, "#fff8ea"), (40, 22, "#fff8ea")])])
    bowls = [f.merge([f.fill((f.oval(x, y, w, w * 0.45), r[2]), (f.oval(x, y - 0.6, w - 1.6, w * 0.45 - 0.9), inside)), f.paint((round(x - w + 2), round(y + w * 0.4), round(w * 2 - 4), 2, r[1]))]) for x, y, w, r, inside in ((54, 15, 8, STEEL, RAMP["shallow"][3]), (55, 26, 5, TEAL, WOOD[2]))]
    ball = f.fill((f.oval(9, 25, 3, 3), YELLOW[2]), (f.oval(8, 24, 1.4, 1.4), YELLOW[3]))
    return f.end([f.layer(img), f.layer(top), bone, *bowls, ball])


def hammock(ramp: str) -> np.ndarray:
    """A hammock on two posts, for whoever comes aboard next."""
    f = Room(3, 2)
    r = RAMP[ramp]
    cloth = f.shape([(5, 13), (12, 20), (24, 23), (36, 20), (43, 13), (40, 12), (24, 15), (8, 12)])
    return f.end([f.paint((2, 5, 3, 26, HULL[2]), (2, 5, 1, 26, HULL[4]), (43, 5, 3, 26, HULL[2]), (43, 5, 1, 26, HULL[4])), f.limb([(4, 9), (9, 14)], [1.4, 1.4], "canvas"), f.limb([(44, 9), (39, 14)], [1.4, 1.4], "canvas"),
                  f.fill((cloth, r[2]), (cloth & ~pixel.shift(cloth, 0, 2), r[3]), (cloth & (f.xx % 8 == 2), r[1])), f.paint((9, 12, 8, 4, "#fff8ea"), (9, 15, 8, 1, CREAM[1]))], (25, 30, 20, 1.4))


def sea_chest() -> np.ndarray:
    """Two lockers for the crew's things. One is kept shut with a belt."""
    f = Room(2, 2)
    layers = []
    for x, r in ((1, TEAL), (17, RAMP["rust"])):
        layers.append(f.paint((x, 13, 14, 17, HULL[2]), (x, 13, 14, 5, HULL[4]), (x, 18, 14, 1, HULL[1]), (x, 29, 14, 1, HULL[1]), (x + 2, 21, 10, 5, r[2]), (x + 2, 21, 10, 1, r[3]), (x + 5, 17, 4, 3, BRASS[2]), (x + 5, 17, 4, 1, BRASS[4])))
    return f.end(layers + [f.paint((22, 13, 3, 17, LEATHER[1]), (22, 13, 1, 17, LEATHER[3]))])


def sacks() -> np.ndarray:
    f = Room(2, 2)
    bag = lambda x, y, w, h: f.merge([f.fill((f.shape([(x + 2, y), (x + w - 2, y), (x + w, y + h - 2), (x + w - 2, y + h), (x + 2, y + h), (x, y + h - 2)]), CANVAS[2]), (f.shape([(x + 2, y), (x + w // 2, y), (x + w // 3, y + h), (x, y + h - 2)]), CANVAS[3])), f.paint((x + w // 2 - 2, y - 2, 4, 3, CANVAS[1]))])
    return f.end([bag(2, 14, 13, 16), bag(15, 17, 14, 13), f.paint((19, 21, 6, 1, INK), (20, 23, 4, 1, INK), line=False)], (18, 30, 14, 1.6))


def table_lantern(name: str = "") -> np.ndarray:
    """The lamp that swings over the table."""
    f = Room(1, 2)
    return f.end([f.paint((7, 0, 1, 14, IRON[2]), (8, 0, 1, 14, IRON[1])), f.paint((4, 14, 8, 3, BRASS[2]), (4, 14, 8, 1, BRASS[4]), (5, 17, 6, 7, "#e9d6a2"), (5, 17, 1, 7, BRASS[1]), (10, 17, 1, 7, BRASS[1]), (4, 24, 8, 2, BRASS[2]), (4, 24, 8, 1, BRASS[4]))])


def day_patch() -> np.ndarray:
    """Daylight falls through the hatch onto the boards."""
    f = Room(2, 2)
    patch = f.shape([(8, 0), (24, 0), (30, 26), (3, 26)])
    img = pixel.new(f.w, f.h)
    pixel.paint(img, patch, blend(DECK[2], DECK[3], 0.75))
    pixel.paint(img, patch & (f.yy % 8 == 7), DECK[2])
    pixel.paint(img, patch & (f.xx > 11) & (f.xx < 14), DECK[3])
    return img


def hatch_up() -> np.ndarray:
    """The square of sky at the top of the ladder."""
    f = Room(1, 1)
    return f.raw([f.paint((0, 0, 16, 16, HULL[0]), (1, 2, 14, 14, HULL[3]), (1, 2, 14, 1, HULL[4]), (3, 4, 10, 12, "#a5dce8"), (3, 4, 10, 3, "#8accde"), (6, 8, 6, 2, "#fffaf0"), (5, 9, 4, 1, "#fffaf0"), line=False),
                  f.paint((3, 13, 10, 1, WOOD[4]), (3, 14, 10, 1, WOOD[2]), line=False)])


def round_window() -> np.ndarray:
    """A porthole just above the water."""
    f = Room(1, 2)
    glass = f.oval(8, 14, 4.6, 4.6)
    return f.end([f.fill((f.oval(8, 14, 7, 7), BRASS[1]), (f.oval(7.6, 13.6, 6.4, 6.4), BRASS[2]), (f.oval(6.6, 12.4, 5, 5), BRASS[3]), (glass, "#a5dce8"), (glass & (f.yy > 14), "#2c7da0"), (glass & (f.yy == 16) & (f.xx > 6), "#79c3d4")), f.dots([(3, 9, BRASS[4]), (13, 9, BRASS[0]), (3, 18, BRASS[0]), (13, 18, BRASS[0])])])


# The page --------------------------------------------------------------------------------------------

def furnish(page: Page) -> None:
    glowing = []

    def put(name: str, *pictures: np.ndarray, states: list[str] | None = None, frames: int = 1, glow: bool = False) -> None:
        """One picture, frames of one state, or states with `frames` pictures each."""
        page.thing(name, [list(pictures[k:k + frames]) for k in range(0, len(pictures), frames)], states)
        if glow:
            glowing.append(name)

    four = range(4)
    put("helm", helm())
    put("binnacle", binnacle())
    put("camp_mat", camp_mat())
    put("gangway", gangway())
    put("shaft_cover", shaft_cover())
    page.new_row()
    put("mast_main", mast(True))
    put("mast_fore", mast(False))
    put("jib", jib())
    page.new_row()
    for part in range(2):
        put(f"main_sail_{'ab'[part]}", *[main_sail(k, part) for k in four], frames=4)
        page.new_row()
    put("fore_sail", *[fore_sail(k) for k in four], frames=4)
    page.new_row()
    put("shrouds", shrouds())
    put("bowsprit", bowsprit())
    put("boat", boat())
    page.new_row()
    put("engine", *[engine(lit, k) for lit in (False, True) for k in four], states=["empty", "lit"], frames=4)
    page.new_row()
    put("engine_light", *[core_light(k) for k in four], frames=4, glow=True)
    page.new_row()
    for side in ("far", "near"):
        put("paddle_" + side, *[paddle_box(side == "near", turning, k) for turning in (False, True) for k in four], states=["still", "turning"], frames=4)
        page.new_row()
    put("brazier", brazier(False), brazier(True), states=["cold", "lit"])
    put("brazier_light", *[brazier_light(k) for k in four], frames=4, glow=True)
    put("coil_a", coil(True))
    put("coil_b", coil(False))
    page.new_row()
    put("barrel", barrel())
    put("barrels", barrels())
    put("crate", crate())
    put("hatch_down", hatch_down())
    put("plant_pot", plant_pot())
    put("locker_teal", locker("teal"))
    put("locker_coral", locker("room_coral"))
    put("windlass", windlass())
    page.new_row()
    put("laundry", *[laundry(k) for k in four], frames=4)
    page.new_row()
    put("rail_lantern", rail_lantern())
    put("rail_lantern_light", *[lamp_light(8.5, 11, k) for k in four], frames=4, glow=True)
    put("stern_lantern", stern_lantern())
    put("stern_lantern_light", *[lamp_light(16, 21, k, columns=2, rows=3, half=(2.6, 4), reach=8) for k in four], frames=4, glow=True)
    page.new_row()
    put("ship_bell", ship_bell())
    put("porthole_light", porthole_light(), glow=True)
    put("bucket", bucket())
    page.new_row()

    put("bunk_ellie", bunk("green", "leaf", ellie_things))
    put("bunk_caelen", bunk("blue", "white", caelen_things))
    put("bunk_tessa", bunk("room_raspberry", "coral_gold", tessa_things))
    put("bunk_corin", bunk("hair_black", "rust", corin_things))
    put("chart_wall", chart_wall())
    page.new_row()
    put("chart_table", chart_table())
    put("galley_table", galley_table())
    put("bench", bench())
    put("pan_rack", pan_rack())
    page.new_row()
    put("stove", *[stove(k) for k in four], frames=4)
    put("dog_corner", dog_corner())
    put("hammock_a", hammock("coral_gold"))
    page.new_row()
    put("hammock_b", hammock("teal"))
    put("sea_chest", sea_chest())
    put("sacks", sacks())
    put("table_lantern", table_lantern())
    put("table_lantern_light", *[lamp_light(8, 20.5, k, half=(1.8, 2.4), reach=6) for k in four], frames=4, glow=True)
    put("day_patch", day_patch())
    put("round_window", round_window())
    put("hatch_up", hatch_up())
    page.new_row()

    for name in glowing:
        page.info["objects"][name]["glow"] = True
