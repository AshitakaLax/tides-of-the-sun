"""What swims, flies and wades around Crown Reef, and the few things people have put there: poles that show the safe path,
buoys, a lamp for the open sea, a sandcastle. Used by make_tiles_crownhaven.py.
"""

from __future__ import annotations

import math

import numpy as np

import make_tiles_verbena as cay
import palette
import pixel
import steady
from reef_coral import FOUR, colony, tint, under, waterline
from reef_ground import DEEP_SEA, LAGOON, SAND_RAMP
from reef_wreck import BLUE, BRASS, DARK, sand_foot, sign
from shipwright import GULL_CALL, GULL_SIT, GULL_STAND, Yard, chance, curve, ground_shadow, gull, other_ramps, sand_drift
from tiles import T

RAMP, mix = palette.RAMPS, palette.mix
LINE = palette.LINE_OF
GLASS = RAMP["crystal"]


# Under the surface -----------------------------------------------------------------------------------

def ray(frame: int, right: bool, sea: str = "deep") -> np.ndarray:
    """A spotted eagle ray, as wide as a door. Its wings beat once in four frames, and light runs over its back."""
    w, h = 48, 48
    water = DEEP_SEA if sea == "deep" else LAGOON
    back, edge, belly = mix("#22334f", water[2], 0.18), mix("#16223a", water[1], 0.2), mix("#dfeef0", water[2], 0.3)
    yy, xx = np.mgrid[0:h, 0:w]
    beat = (0.0, 0.7, 0.2, -0.6)[frame]
    img = pixel.new(w, h)
    # Swimming to the left. The two wings point up and down on the screen.
    x, y = xx + 0.5 - 20, yy + 0.5 - 24
    side = np.abs(y)
    span = 20.5 - np.where(y < 0, beat, -beat) * 1.8
    out = np.clip(side / span, 0, 1)
    tip = 7.0 + np.where(y < 0, beat, -beat) * 2.0  # how far the end of the wing hangs back
    front = -9.0 + (tip + 9.0) * out * (0.35 + 0.65 * out)
    rear = 9.5 + (tip - 9.5) * out - 4.6 * steady.sin(out * math.pi)
    body = (x > front) & (x < rear) & (side < span)
    head = steady.hypot((x + 8.5) / 4.6, y / 3.4) < 1
    shape = body | head
    tail = np.zeros_like(shape)
    for k in range(20):
        ty = 24 + round(steady.sin(k * 0.34 + frame * math.pi / 2) * (0.4 + k * 0.07))
        if 28 + k < w:
            tail[ty, 28 + k] = True
    dark = pixel.shift(shape, 2, 5)
    pixel.paint(img, dark, mix(water[2], water[1], 0.65))
    pixel.paint(img, tail, edge)
    pixel.paint(img, shape, back)
    pixel.paint(img, shape & ((x - front < 1.3) | (rear - x < 1.2)), edge)
    pixel.paint(img, shape & (y < 0) & (x - front < 2.8) & (x - front >= 1.3), mix(back, water[3], 0.45))
    spots = shape & ((xx * 2 + yy * 3) % 7 == 0) & ((xx + yy * 2) % 5 < 2) & (x > -4) & (rear - x > 1.4)
    pixel.paint(img, spots, belly)
    tips = shape & (side > span - 3.0)
    pixel.paint(img, tips, belly if beat > 0.4 else mix(back, belly, 0.5))
    for ey in (-3, 2):
        pixel.put(img, 9, 24 + ey, belly)
    return pixel.flip(img) if right else img


SWIMMER = {"small": ".abb.k\nabbbkk\n.cbb.k", "big": "..aab..k\n.abbbbkk\nabbbbbkk\n..ccb..k"}


def fish_school(look: int, frame: int) -> np.ndarray:
    """Many small bodies with one mind, swimming to the left."""
    w, h = 48, 32
    img = pixel.new(w, h)
    ramp = RAMP[("polyp_gold", "polyp_violet")[look]]
    ink = {"a": ramp[4], "b": mix(ramp[2], LAGOON[2], 0.12), "c": ramp[1], "k": ramp[1]}
    low = mix(LAGOON[2], LAGOON[1], 0.6)
    spots = (((6, 13), (13, 7), (14, 18), (21, 12), (23, 3), (24, 22), (30, 16), (32, 8), (38, 13)), ((5, 10), (12, 15), (15, 5), (21, 20), (22, 10), (29, 5), (30, 15), (38, 9), (37, 20)))[look]
    for i, (x, y) in enumerate(spots):
        dx, dy = (0, 1, 1, 0)[(frame + i) % 4], (0, 0, 1, 1)[(frame + i * 3) % 4]
        for k in range(5):
            if (k + i) % 2:
                pixel.put(img, x + k + dx + 1, y + dy + 6, low)
    for i, (x, y) in enumerate(spots):
        dx, dy = (0, 1, 1, 0)[(frame + i) % 4], (0, 0, 1, 1)[(frame + i * 3) % 4]
        pixel.grid(img, x + dx, y + dy, SWIMMER["small"], ink)
        if (frame + i) % 2:
            pixel.grid(img, x + dx + 4, y + dy, "..\n.k\n..", {"k": ramp[2]})
    return img


def turtle(frame: int) -> np.ndarray:
    """A green turtle on her way, in no hurry at all. She swims to the right."""
    w, h = 32, 32
    s, g = RAMP["turtle_shell"], RAMP["turtle"]
    yy, xx = np.mgrid[0:h, 0:w]
    f = Yard(2, 2)
    row = (0, 1, 0, -1)[frame]
    img = pixel.new(w, h)
    pixel.paint(img, pixel.shift(steady.hypot((xx + 0.5 - 15) / 9.5, (yy + 0.5 - 15) / 7.2) < 1, 2, 4), mix(LAGOON[2], LAGOON[1], 0.65))
    fins = [f.limb([(20, 10), (22 + row, 5 - row), (19 - row * 2, 2)], [4, 3.4, 1.8], "turtle"), f.limb([(20, 20), (22 + row, 25 + row), (19 - row * 2, 28)], [4, 3.4, 1.8], "turtle"),
            f.limb([(8, 11), (4 - row * 0.5, 8)], [3, 2], "turtle"), f.limb([(8, 19), (4 - row * 0.5, 22)], [3, 2], "turtle"), f.limb([(23, 15), (27.5, 15)], [4.4, 4.6], "turtle")]
    shell = pixel.new(w, h)
    body = steady.hypot((xx + 0.5 - 15) / 9.0, (yy + 0.5 - 15) / 6.8) < 1
    pixel.paint(shell, body, s[2])
    pixel.paint(shell, body & (xx + yy < 26), s[3])
    pixel.paint(shell, body & (xx + yy > 36), s[1])
    seams = body & ((np.abs(yy - 12 - (xx % 6 > 2)) < 1) | (np.abs(yy - 18 + (xx % 6 > 2)) < 1) | ((xx % 6 == 0) & (yy > 11) & (yy < 19)))
    pixel.paint(shell, seams, s[1])
    pixel.over(img, pixel.stack([*fins, f.layer(shell)], LINE))
    pixel.put(img, 28, 14, g[0])
    return tint(img, -40, 90, LAGOON[2], 0.25)


# Birds -----------------------------------------------------------------------------------------------

HERON = """
.....ww.........
..yywkww........
yyy..www........
......ww........
......ww........
.....ww.........
.....ww.........
......ww........
......wwwww.....
.......wwwwww...
.......wwswwwws.
........sswwwwws
.........sssss.s
"""
HERON_LOW = """
................
................
................
................
.....ww.........
..yywkww........
yyy..www........
.....www........
......wwwww.....
.......wwwwww...
.......wwswwwws.
........sswwwwws
.........sssss.s
"""


def heron(frame: int) -> np.ndarray:
    """A white reef heron on two thin legs. It waits. It has always been good at that."""
    img = pixel.new(T, 2 * T)
    ink = {"w": "#fffaf0", "s": RAMP["white"][1], "y": BRASS[3], "k": RAMP["slate"][1]}
    pixel.grid(img, 0, 12, HERON if frame != 2 else HERON_LOW, ink)
    out = pixel.outline(img, LINE, RAMP["slate"][1])
    for x in (10, 13):
        pixel.rect(out, x, 26, 1, 5, RAMP["slate"][0])
    for x in range(8, 15):
        if (x + frame) % 4 < 3:
            pixel.put(out, x, 30, LAGOON[4])
    return out


PELICAN = """
.....bbb..........
....bwwwb.........
....bwkwb.........
yyyyywwwb.........
oyyyyowwb.........
.oyyo.bwb.........
..oo..bwbb........
.....bwwggggb.....
.....bwggggggggb..
.....bwwgGgGgGggb.
......bwwGGGGGGkk.
.......bwwwwwbb...
.........o..o.....
........oo.oo.....
"""


def pelican(frame: int) -> np.ndarray:
    """A pelican on a post. Its pouch is never quite empty."""
    img = pixel.new(2 * T, 3 * T)
    f = Yard(2, 3)
    post = f.done([f.limb([(17, 45), (17, 24)], [7, 6.4], "bleached", dark=2), f.limb([(13.6, 33), (20.4, 33)], [2.6, 2.6], "canvas")])
    pixel.over(img, post)
    ink = {"b": RAMP["slate"][1], "w": "#fffaf0", "g": RAMP["slate"][3], "G": RAMP["slate"][2], "k": RAMP["slate"][0], "y": BRASS[3], "o": RAMP["polyp_orange"][2]}
    rows = PELICAN
    if frame == 1:
        rows = rows.replace(".oyyo.bwb", ".oyyyobwb").replace("..oo..bwbb", "..oyyobwbb")
    if frame == 3:
        rows = rows.replace("bwkwb", "bwwwb")
    pixel.grid(img, 7, 10, rows, ink)
    out = tint(img, 41, 47)
    waterline(out, 44, 12, 22, frame)
    return out


GULL_FLY = ["""
w.........w.
gww.....wwg.
..gwww.wwg..
....wwww....
...ywwwg....
......g.....
""", """
............
............
gwwwwwwwwwwg
kggwwwwwggk.
...ywwwg....
......g.....
""", """
............
............
....wwww....
..wwwwwwww..
.wgywwwggww.
kg....g..gk.
""", """
............
............
gwwwwwwwwwwg
kggwwwwwggk.
...ywwwg....
......g.....
"""]


def flying_gull(frame: int) -> np.ndarray:
    """A gull under way to the left."""
    img = pixel.new(T, T)
    pixel.grid(img, 2, 4, GULL_FLY[frame], {"w": "#fffaf0", "g": "#9aa5b8", "k": "#333650", "y": "#f3a83a"})
    return pixel.outline(img, LINE, "#77839a")


# Of people -------------------------------------------------------------------------------------------

def wading_pole(ramp: str, frame: int) -> np.ndarray:
    """A pole with a pennant. Between two poles of the same color the water is never deeper than a knee."""
    f = Yard(2, 3)
    r = RAMP[ramp]
    w = RAMP["white"]
    img = pixel.new(32, 48)
    for y in range(6, 45):
        band = (y // 7) % 2
        pixel.rect(img, 7, y, 3, 1, (w if band else r)[2])
        pixel.put(img, 7, y, (w if band else r)[3])
        pixel.put(img, 9, y, (w if band else r)[1])
    pixel.rect(img, 7, 4, 3, 2, BRASS[3])
    pixel.put(img, 8, 3, BRASS[4])
    flag = pixel.new(32, 48)
    for x in range(17):
        phase = x * 0.55 - frame * math.pi / 2
        y = 6 + steady.sin(phase) * (0.4 + x * 0.09) + x * 0.12
        tall = max(1.0, 9 - x * 0.5)
        top = round(float(y) + (9 - tall) / 2)
        slope = steady.cos(phase)
        shade = r[3] if slope > 0.35 else r[1] if slope < -0.6 else r[2]
        pixel.rect(flag, 10 + x, top, 1, round(tall), shade)
        if 2 <= x <= 12 and x % 13 > 1:
            pixel.put(flag, 10 + x, top + round(tall / 2) - 1, BRASS[3])
    img = pixel.outline(pixel.stack([f.layer(flag), f.layer(img)], LINE), LINE)
    out = tint(img, 41, 47)
    under(out, 9.5, 44, 5, 1.8)
    waterline(out, 44, 5, 12, frame)
    return out


def bell_buoy(frame: int) -> np.ndarray:
    """A buoy with a bell in a cage. The swell rings it, all day, for nobody in particular."""
    f = Yard(2, 3)
    lean = (0, 1.4, 0, -1.4)[frame]
    red, white = RAMP["royal_blue"], RAMP["white"]
    top = (16 + lean * 1.6, 8)
    legs = [f.limb([(16 + x, 31), (top[0] + x * 0.4, 14)], [2, 2], "crown_brass") for x in (-7, 0, 7)]
    bell = f.grid("..y..\n.yyy.\n.yGo.\nyyGoo\nyyyoo\n..k..", {"y": BRASS[3], "G": BRASS[4], "o": BRASS[2], "k": BRASS[0]}, 14 + lean * 0.6, 18)
    cap = f.cloth([(top[0] - 5, 14), (top[0], 6), (top[0] + 5, 14)], "royal_blue")
    ball = f.limb([(top[0], 5)], [4], "crown_brass")
    body = pixel.new(32, 48)
    yy, xx = np.mgrid[0:48, 0:32]
    drum = (((xx + 0.5 - 16 - lean * 0.2) / 12) ** 2 + ((yy + 0.5 - 35) / 7.5) ** 2 <= 1)
    pixel.paint(body, drum, white[2])
    pixel.paint(body, drum & (xx < 11), white[3])
    pixel.paint(body, drum & (xx > 21), white[1])
    band = drum & (yy > 32) & (yy < 37)
    pixel.paint(body, band, red[2])
    pixel.paint(body, band & (xx < 11), red[3])
    pixel.paint(body, band & (xx > 21), red[1])
    img = pixel.stack([legs[1], bell, legs[0], legs[2], cap, ball, f.layer(body)], LINE)
    out = tint(img, 39, 46, DEEP_SEA[1])
    waterline(out, 41, 5, 28, frame)
    return out


def buoy(frame: int) -> np.ndarray:
    """A small float that marks somebody's crab pots."""
    bob = (0, 1, 1, 0)[frame]
    img = cay.small("...k...\n..kkk..\n..bbc..\n.bbbcc.\n.wwwwd.\n.bbbcc.\n..bcc..", {"k": BRASS[2], "b": BLUE[3], "c": BLUE[2], "w": "#fffaf0", "d": RAMP["white"][1]}, dx=4, dy=4 + bob)
    out = tint(img, 11, 15, DEEP_SEA[1], 0.4)
    waterline(out, 12, 4, 12, frame)
    return out


def sea_lamp(lit: bool, only: bool = False, frame: int = 0) -> np.ndarray:
    """An old ship's lamp on a post at the edge of the open sea. Its brass is the best polished on the whole reef."""
    f = Yard(2, 4)
    g = GLASS
    post = f.limb([(16, 60), (16, 25)], [4.4, 3.8], "bleached", dark=2)
    arm = f.limb([(11, 26), (21, 26)], [2.4, 2.4], "crown_brass")
    cage = "...yyy...\n..yYYYy..\n.yyyyyyy.\n.k.....k.\n.kaaabbk.\n.kaWWabk.\n.kaWWabk.\n.kaaabbk.\n.kbabbbk.\n.yyyyyyy.\nyYYYYYyyo"
    dull = {"a": mix(g[1], g[0], 0.5), "b": g[0], "W": g[1]}
    bright = {"a": g[3], "b": g[2], "W": g[4]}
    lamp = f.grid(cage, {"y": BRASS[2], "Y": BRASS[4], "o": BRASS[1], "k": BRASS[1], ".": BRASS[0]} | (bright if lit else dull), 12, 13)
    ring = f.grid(".yy.\ny..y\n.yy.", {"y": BRASS[3]}, 14, 9)
    stones = f.grid("..aab...aab..\n.abbcaaabbbc.\nabbbccbbbbccc\ncbbcccbbccccc", {"a": "#fbf3df", "b": "#ebdbbf", "c": "#a68b84"}, 10, 58)
    if not only:
        return ground_shadow(pixel.stack([post, arm, ring, lamp, stones], LINE), 19, 61.5, 9, 1.8)
    shine = pixel.new(32, 64)
    pixel.grid(shine, 12, 13, "\n".join("".join(c if c in "abW" else "." for c in row) for row in cage.split("\n")), bright)
    for i, (x, y) in enumerate(((8, 18), (24, 18), (9, 12), (23, 12), (9, 24), (23, 24), (16, 6), (6, 21), (26, 15))):
        if (i + frame) % 2:
            pixel.put(shine, x, y, g[2])
    return shine


def lamp_on_water(frame: int) -> np.ndarray:
    """What the lamp lays on the water in front of it."""
    img = pixel.new(32, 32)
    for i, (y, half) in enumerate(((3, 5), (7, 8), (11, 6), (15, 9), (19, 6), (23, 7), (28, 3))):
        off = (0, 1, 0, -1)[(frame + i) % 4]
        for x in range(16 - half + off, 16 + half + off):
            if (x * 3 + i + frame) % 5 < 3:
                pixel.put(img, x, y, GLASS[2] if abs(x - 16) > 3 else GLASS[3])
    return img


def sandcastle() -> np.ndarray:
    """Four towers, a moat, a feather for a flag, and a crown on the tallest one. Somebody royal was small here."""
    f = Yard(3, 2)
    s = RAMP["atoll_sand"]
    layers = []
    for x, top, wide in ((9, 13, 9), (35, 14, 9), (21, 6, 10)):
        img = pixel.new(48, 32)
        pixel.rect(img, x - wide // 2, top, wide, 27 - top, s[2])
        pixel.rect(img, x - wide // 2, top, 2, 27 - top, s[3])
        pixel.rect(img, x + wide // 2 - 2, top, 3 - wide % 2, 27 - top, s[1])
        for k in range(0, wide, 3):
            pixel.rect(img, x - wide // 2 + k, top - 2, 2, 2, s[3])
        pixel.rect(img, x - 1, top + 5, 2, 3, s[0])
        layers.append(f.layer(img))
    wall = pixel.new(48, 32)
    pixel.rect(wall, 6, 20, 32, 8, s[2])
    pixel.rect(wall, 6, 20, 32, 1, s[3])
    for k in range(6, 38, 4):
        pixel.rect(wall, k, 18, 2, 2, s[3])
    pixel.rect(wall, 19, 22, 5, 6, s[0])
    pixel.rect(wall, 20, 21, 3, 1, s[0])
    flag = f.grid("gg..\nggg.\nggG.\nk...\nk...\nk...", {"g": RAMP["bougainvillea"][3], "G": RAMP["bougainvillea"][2], "k": RAMP["wood"][1]}, 34, 5)
    crown = f.grid("y.y.y\nyyyyy\nyoyoy", {"y": BRASS[3], "o": RAMP["bougainvillea"][2]}, 18, 1)
    out = pixel.stack([*layers, flag, crown, f.layer(wall)], LINE)
    yy, xx = np.mgrid[0:32, 0:48]
    moat = steady.hypot((xx + 0.5 - 23) / 22, (yy + 0.5 - 25.5) / 6.0)
    pixel.paint(out, (moat <= 1) & (out[..., 3] == 0), s[1])
    pixel.paint(out, (moat <= 0.92) & (moat > 0.7) & (yy > 27), LAGOON[2])
    pixel.paint(out, (moat <= 0.92) & (moat > 0.84) & (yy > 27) & (xx % 4 < 2), LAGOON[3])
    for x, y in ((5, 29), (30, 30), (44, 26)):
        pixel.put(out, x, y, RAMP["polyp_pink"][3])
    return out


def parasol() -> np.ndarray:
    """A blue and white parasol and a deck chair with a towel, all of it left in a hurry."""
    f = Yard(3, 3)
    b, w = BLUE, RAMP["white"]
    shade = pixel.new(48, 48)
    for y in range(5, 20):
        half = 4 + (y - 5) * 1.05
        for x in range(math.ceil(17 - half), math.floor(17 + half) + 1):
            part = (x + 0.5 - 17) / half
            stripe = math.floor((float(np.degrees(steady.arcsin(max(-1.0, min(1.0, part))))) + 90) / 36)
            c = b if stripe % 2 == 0 else w
            pixel.put(shade, x, y, c[3] if part < -0.35 else c[2] if part < 0.5 else c[1])
    for x in range(1, 34):
        if x % 5 < 4 and abs(x - 17) < 18:
            pixel.put(shade, x, 20, b[1] if (x // 5) % 2 else w[1])
    chair = [f.limb([(24, 43), (42, 34)], [2.2, 2.2], "wood"), f.limb([(28, 34), (41, 43)], [2.2, 2.2], "wood"), f.cloth([(23, 38), (32, 40), (44, 27), (39, 24), (31, 35), (25, 35)], "polyp_pink", folds=[((29, 37), (40, 26))], lights=[((27, 37), (38, 26))])]
    pole = f.limb([(17, 45), (17, 6)], [2.4, 2], "wood")
    out = pixel.stack([pole, *chair, f.layer(shade), f.limb([(17, 4)], [3], "crown_brass")], LINE)
    out = ground_shadow(out, 24, 44, 20, 3)
    return out


def signboard(columns: int = 2) -> np.ndarray:
    """A board on two legs beside the way: how deep, how far, and mind the coral."""
    f = Yard(columns, 2)
    w = columns * T
    legs = [f.limb([(6, 30), (6, 8)], [3, 3], "wood"), f.limb([(w - 6, 30), (w - 6, 8)], [3, 3], "wood")]
    board = f.cloth([(1, 5), (w - 1, 5), (w - 1, 21), (1, 21)], "royal_blue")
    rows, ink = sign(True)
    crest = f.grid(rows, ink, 4, 9, line=False)
    marks = pixel.new(w, 32)
    for y, a, b in ((9, 14, 27), (12, 14, 24), (15, 14, 26)):
        pixel.rect(marks, a, y, b - a, 1, RAMP["white"][3])
        pixel.put(marks, a + 4, y, BLUE[2])
    pixel.grid(marks, 14, 17, "~.~.~.~.~".replace("~", "c"), {"c": LAGOON[3]})
    return ground_shadow(pixel.stack([*legs, board, crest, marks], LINE), w / 2 + 1, 30, w / 2 - 1, 1.6)


def palm(frame: int) -> np.ndarray:
    with other_ramps(leaf="palace_garden"):
        return cay.palm(frame)


def bush(look: int) -> np.ndarray:
    """Sea lettuce and pink morning glory on the few dry spots."""
    from shipwright import crown
    img = crown(T, T, [(5, 10, 4.4), (11, 9.6, 4.6), (8, 7, 4.4)] if look == 0 else [(8, 9, 6), (4, 11.6, 3.4)], "palace_garden", 4 + look)
    for x, y in (((4, 8), (10, 6), (12, 11)), ((7, 6), (4, 11), (11, 10)))[look]:
        pixel.grid(img, x - 1, y - 1, ".p.\npwp\n.p.", {"p": RAMP["bougainvillea"][3], "w": RAMP["bougainvillea"][4]})
    return ground_shadow(pixel.outline(img, LINE), 9, 14, 6.5, 1.6)


def tall_grass(frame: int) -> np.ndarray:
    with other_ramps(leaf="macchia"):
        return cay.grass_blades(frame)


def add_to(page) -> None:
    page.thing("ray", [[ray(f, False) for f in FOUR]])
    page.thing("ray_right", [[ray(f, True) for f in FOUR]])
    page.thing("fish_school", [[fish_school(0, f) for f in FOUR]])
    page.thing("fish_school_b", [[fish_school(1, f) for f in FOUR]])
    page.thing("fish_school_right", [[pixel.flip(fish_school(0, f)) for f in FOUR]])
    page.thing("turtle", [[turtle(f) for f in FOUR]])
    page.thing("heron", [[heron(f) for f in FOUR]])
    page.thing("pelican", [[pelican(f) for f in FOUR]])
    page.thing("gull", [[gull(GULL_STAND[f]) for f in FOUR]])
    page.thing("gull_right", [[gull(GULL_STAND[f], right=True) for f in FOUR]])
    page.thing("gull_call", [[gull(GULL_CALL[f]) for f in FOUR]])
    page.thing("gull_sit", [[gull(GULL_SIT[f]) for f in FOUR]])
    page.thing("gull_flying", [[flying_gull(f) for f in FOUR]])
    page.thing("gull_flying_right", [[pixel.flip(flying_gull(f)) for f in FOUR]])
    page.thing("wading_pole", [[wading_pole("royal_blue", f) for f in FOUR]])
    page.thing("wading_pole_b", [[wading_pole("bougainvillea", f) for f in FOUR]])
    page.thing("bell_buoy", [[bell_buoy(f) for f in FOUR]])
    page.thing("buoy", [[buoy(f) for f in FOUR]])
    page.thing("sea_lamp", [[sea_lamp(False)], [sea_lamp(True)]], ["dark", "lit"])
    page.light("sea_lamp_light", [[sea_lamp(True, True, f) for f in range(2)]])
    page.light("sea_lamp_shine", [[lamp_on_water(f) for f in FOUR]])
    page.thing("sandcastle", sandcastle())
    page.thing("parasol", parasol())
    page.thing("reef_sign", signboard())
    page.thing("palm", [[palm(f) for f in FOUR]])
    page.thing("bush", bush(0))
    page.thing("bush_b", bush(1))
    page.thing("tall_grass", [[tall_grass(f) for f in FOUR]])
