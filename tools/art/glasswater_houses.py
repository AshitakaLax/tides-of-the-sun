"""The buildings of Glasswater, one function for each. `look` is dark, lit or night, see `glasswater_domes.three`.

Every dome has a thing by which one knows it from across the water: books, a chimney, iron, broken panes, leaves,
a telescope, a pipe.
"""

from __future__ import annotations

import numpy as np

import pixel
import steady
from glasswater_domes import AMBER, BRASS, CRYSTAL, GLASS, IRON, RAD, SLEEP, WALK, Dome
from houses import RAMP, blend

LEAF, PINK, CHALK = RAMP["palace_garden"], RAMP["bougainvillea"], RAMP["chalk_blue"]
WOOD, ROYAL, CREAM, TILE, SIGNAL = (RAMP[n] for n in ("wood", "royal_blue", "cream", "palace_roof", "signal"))

SIGN_BOOK = """
.kkkkkkkkkkk.
kbbbbbbbbbbbk
kbwwwwbwwwwbk
kbwggwbwggwbk
kbwwwwbwwwwbk
kbwggwbwggwbk
kbbwwwbwwwbbk
kbbbbbbbbbbbk
.kkkkkkkkkkk.
"""
SIGN_BEAKER = """
.kkkkkkkkkkk.
kccccgcccgcck
kcccgcccgccck
kccccgcccgcck
kccwwwwwwwcck
kcccwcccwccck
kccwcccccwcck
kcwooooooowck
kcwooOoOoowck
kccwwwwwwwcck
.kkkkkkkkkkk.
"""
SIGN_LEAF = """
.kkkkkkkkkkk.
kwwwwgwwwwwwk
kwwggGgwwpwwk
kwgGGggwpPpwk
kwwggGgwwpwwk
kwwwwgwwwgwwk
kwwwwggggwwwk
.kkkkkkkkkkk.
"""
SIGN_STAR = """
.kkkkkkkkkkk.
kbbbbbybbbbbk
kbbbbyYybbbbk
kbyyyYYYyyybk
kbbbyYYYybbbk
kbbbyybyybbbk
kbbbbbbbbbbbk
.kkkkkkkkkkk.
"""
WARNING = """
kkkkkkkkkkk
kyyyyyyyyyk
kyyyykyyyyk
kyyyykyyyyk
kyyyykyyyyk
kyyyyyyyyyk
kyyyykyyyyk
kkkkkkkkkkk
"""


def study(look: str) -> np.ndarray:
    """Jen's study: honey stone, tall windows full of books in perfect order, and flowers she forgets to water."""
    f = Dome(8, 9, look)
    cx = 64
    wall = [f.drum(cx, 52, 78, 124, 11, "palace_stone", 8, 3), f.band(cx, 54, 122, 5, 11, "white_walk")]
    books = [RAMP[n][2] for n in ("palace_roof", "royal_blue", "crown_brass", "plum", "teal")]

    def shelf(img: np.ndarray, mask: np.ndarray, u: np.ndarray, v: np.ndarray) -> None:
        f.glazing()(img, mask, u, v)
        k = np.floor((u + 1) * 5).astype(int)
        for row in (1, 2):
            on = mask & (v >= row * 9 + 1) & (v < row * 9 + 8) & (v - row * 9 > (k * 3 + row) % 3)
            for i in range(10):
                shade = books[(i // 2 + row) % len(books)]
                pixel.paint(img, on & (k == i), shade if f.lit else blend(shade, SLEEP[1], 0.45))

    wall.append(f.arches(cx, 52, 11, [-62, -36, 36, 62], 10, 86, 113, shelf))
    wall.append(f.band(cx, 55, 72, 6, 11, "white_walk", 8))
    wall.append(f.band(cx, 54, 70, 2, 11, "crown_brass"))
    dome = [f.glass(cx, 72, 52, 52, 11), f.cap(cx, 10, "hourglass")]
    ink = {"k": BRASS[0], "b": ROYAL[2], "w": CREAM[3], "g": CREAM[1]}
    door = [f.porch(cx, 138, "royal_blue", sign=SIGN_BOOK, ink=ink)]
    green = [f.creeper([(14, 118, 7), (20, 126, 8), (30, 133, 6), (9, 107, 5), (12, 98, 4)]), f.creeper([(110, 128, 7), (100, 134, 6), (117, 121, 5)], 5)]
    return f.on_ground(dome + wall + door + green, 72, 134, 54, 9)


def inn(look: str) -> np.ndarray:
    """The Warm Beaker: a kitchen with beds above it. Its chimney is the largest flask in the city, and the stove
    keeps it at a gentle boil. The only dome with a warm light in it."""
    f = Dome(9, 9, look)
    cx = 64
    wall = [f.drum(cx, 52, 80, 124, 11, "palace_stone", 8, 11), f.band(cx, 54, 122, 5, 11, "white_walk")]
    wall.append(f.arches(cx, 52, 11, [-60, -35, 35, 60], 9, 92, 112, f.glazing()))
    # A striped awning all the way around, over the windows.
    on, angle, drop = f.around(cx, 57, 12)
    v = f.yy - drop
    cloth = f.blank()
    part = (angle + 90) / 10
    red = np.floor(part).astype(int) % 2 == 0
    edge = np.abs(part - np.floor(part) - 0.5) > 0.34
    mask = on & (v >= 78) & (v < 90 - edge)
    pixel.paint(cloth, mask & red, TILE[2])
    pixel.paint(cloth, mask & ~red, CREAM[3])
    pixel.paint(cloth, mask & (angle > 30) & red, blend(TILE[2], TILE[1], 0.5))
    pixel.paint(cloth, mask & (angle > 30) & ~red, CREAM[2])
    pixel.paint(cloth, mask & (v < 80) & red, TILE[3])
    pixel.paint(cloth, mask & (v > 87) & red, TILE[1])
    pixel.paint(cloth, mask & (v > 87) & ~red, CREAM[1])
    wall += [f.layer(cloth), f.band(cx, 55, 72, 5, 11, "white_walk"), f.band(cx, 54, 70, 2, 11, "crown_brass")]
    dome = [f.glass(cx, 72, 52, 48, 11, heart="amber", turn=11.25), f.cap(cx, 14, "ball")]
    ink = {"k": BRASS[0], "c": CREAM[3], "w": SLEEP[1], "o": AMBER[2], "O": AMBER[4], "g": CREAM[1]}
    door = [f.porch(cx, 138, "palace_roof", sign=SIGN_BEAKER, ink=ink)]
    green = [f.creeper([(13, 126, 7), (22, 133, 6), (8, 118, 4)], 3)]
    return f.on_ground(dome + _flask(f) + wall + door + green, 80, 134, 60, 9)


def _flask(f: Dome) -> list[np.ndarray]:
    """A brick stove, a copper hood, and on it a flask as tall as two people."""
    side = f.blank()
    pixel.rect(side, 114, 96, 20, 40, blend(TILE[2], TILE[1], 0.3))
    for k, y in enumerate(range(96, 136, 4)):
        pixel.rect(side, 114 + (k * 7) % 13, y, 5, 1, TILE[3])
        pixel.rect(side, 114, y + 3, 20, 1, TILE[1])
        for x in range(114 + (k % 2) * 4, 134, 8):
            pixel.rect(side, x, y, 1, 3, TILE[1])
    pixel.rect(side, 131, 96, 3, 40, blend(TILE[1], TILE[0], 0.25))
    pixel.rect(side, 118, 116, 9, 14, "#2c1a26")
    pixel.rect(side, 119, 122, 7, 8, AMBER[1] if f.lit else "#4a2a2c")
    pixel.rect(side, 120, 125, 5, 5, AMBER[2] if f.lit else "#5e3430")
    if f.lit:
        pixel.rect(side, 121, 127, 3, 3, AMBER[4])
    pixel.rect(side, 116, 130, 13, 2, BRASS[2])
    pixel.rect(side, 111, 93, 27, 2, BRASS[3])
    pixel.rect(side, 111, 95, 27, 1, BRASS[1])
    glass = f.blank()
    flask = pixel.poly(f.w, f.h, [(120, 40), (129, 40), (129, 62), (139, 84), (139, 92), (110, 92), (110, 84), (120, 62)])
    pixel.paint(glass, flask, SLEEP[3])
    pixel.paint(glass, flask & (f.xx > 126 + (f.yy - 62).clip(0) // 3), SLEEP[2])
    soup = flask & (f.yy > 72)
    pixel.paint(glass, soup, AMBER[2])
    pixel.paint(glass, soup & (f.xx > 131), AMBER[1])
    pixel.paint(glass, soup & (f.yy == 73), AMBER[3])
    for x, y in ((116, 86), (121, 80), (127, 88), (124, 76), (132, 84), (118, 90)):
        pixel.rect(glass, x, y, 2, 2, AMBER[4])
    for y in range(44, 88):  # one long glint
        if y % 13 < 10:
            pixel.put(glass, 122 if y < 62 else 122 - round((y - 62) * 0.42), y, WALK[4])
    for y in range(68, 90, 5):  # marks for reading off how much soup there is
        pixel.rect(glass, 127 + (y - 62) // 4, y, 3, 1, WALK[4])
    pixel.rect(glass, 118, 38, 13, 2, SLEEP[4])
    pixel.rect(glass, 118, 40, 13, 1, SLEEP[2])
    return [f.layer(side), f.layer(glass)]


def _rivets(f: Dome, cx: float, rx: float, bow: float, y: int, step: int) -> np.ndarray:
    on, angle, drop = f.around(cx, rx, bow)
    v, img = f.yy - drop, f.blank()
    here = on & (np.floor(angle + 90).astype(int) % step == 0) & (v == y)
    first = here & ~pixel.shift(here, 1, 0)
    pixel.paint(img, pixel.shift(first, 0, 1) | pixel.shift(first, 1, 1), IRON[1])
    pixel.paint(img, first | pixel.shift(first, 1, 0), IRON[4])
    return img


def test_vault(look: str) -> np.ndarray:
    """The test vault: iron plates under a cage of glass as thick as a hand. Something has pushed it from within."""
    f = Dome(9, 9, look)
    cx = 72
    plates = [f.drum(cx, 58, 70, 122, 12, "vault_iron", 17, 6)]
    plates += [_rivets(f, cx, 58, 12, y, 9) for y in (72, 88, 105, 118)]
    on, angle, drop = f.around(cx, 60, 12)
    v = f.yy - drop
    tape = f.blank()  # a belt that says, in every language, that one should not lean here
    belt = on & (v >= 93) & (v < 100)
    slant = (np.floor(angle + 90) + v * 2) % 18
    pixel.paint(tape, belt, IRON[0])
    pixel.paint(tape, belt & (slant >= 9), SIGNAL[2])
    pixel.paint(tape, belt & (slant >= 9) & (v == 93), SIGNAL[3])
    dents = f.blank()  # and two bumps that point outward
    for x, y, r in ((26, 116, 6), (116, 86, 7)):
        d = ((f.xx + 0.5 - x) / r) ** 2 + ((f.yy + 0.5 - y) / (r * 0.85)) ** 2
        lit = f.xx + f.yy < x + y - 1
        pixel.paint(dents, d < 1, IRON[2])
        pixel.paint(dents, (d < 1) & lit, IRON[3])
        pixel.paint(dents, (d < 0.35) & lit, IRON[4])
        pixel.paint(dents, (d < 1) & (d > 0.5) & (f.xx + f.yy > x + y + 2), IRON[1])
    plates += [f.layer(tape), f.layer(dents), f.band(cx, 60, 120, 6, 12, "vault_iron"), f.band(cx, 61, 64, 7, 12, "vault_iron"), _rivets(f, cx, 61, 12, 67, 12)]
    dome = [f.glass(cx, 66, 57, 50, 12, ribs=6, rings=(0, 34, 62), rib="vault_iron", thick=2.0, glow=0.92), f.cap(cx, 6, "ball")]
    patch = f.blank()  # one pane has been mended with a plate and a great many bolts
    pixel.rect(patch, 92, 33, 17, 13, IRON[2])
    pixel.rect(patch, 92, 33, 17, 1, IRON[4])
    pixel.rect(patch, 92, 45, 17, 1, IRON[1])
    for x in range(93, 108, 4):
        pixel.put(patch, x, 35, IRON[4])
        pixel.put(patch, x, 43, IRON[4])
    dome.append(f.layer(patch))
    ring = f.blank()  # the round frame of a door that weighs as much as a tram
    dx, dy = f.xx + 0.5 - cx, f.yy + 0.5 - 113
    d, frame = steady.hypot(dx, dy), f.yy < 136
    pixel.paint(ring, (d < 24) & frame, IRON[2])
    pixel.paint(ring, (d < 24) & frame & (dx + dy < -8), IRON[3])
    pixel.paint(ring, (d < 24) & frame & (dx + dy > 16), IRON[1])
    pixel.paint(ring, (d < 23) & (d > 20) & frame & (np.floor(steady.arctan2(dy, dx) / RAD).astype(int) % 24 < 6), BRASS[2])
    hole = (d < 18) & frame
    pixel.paint(ring, hole, "#141a2a")
    pixel.paint(ring, hole & (f.yy > 126), "#22304a")
    pixel.paint(ring, hole & (f.yy > 130) & (np.abs(dx) < 9), CRYSTAL[1] if f.lit else "#2f4160")
    keys = f.blank()  # the keypad beside it
    pixel.rect(keys, 100, 108, 13, 18, IRON[3])
    pixel.rect(keys, 101, 109, 11, 16, IRON[0])
    for i in range(9):
        shade = CRYSTAL[2 + i * 5 % 3 // 2] if f.lit else SLEEP[2]
        pixel.rect(keys, 102 + i % 3 * 3 + i % 3 // 2, 110 + i // 3 * 5, 2, 3, shade)
    steps = f.blank()
    pixel.rect(steps, cx - 20, 136, 40, 2, WALK[3])
    pixel.rect(steps, cx - 20, 138, 40, 1, WALK[1])
    pixel.rect(steps, cx - 23, 139, 46, 2, WALK[2])
    pixel.rect(steps, cx - 23, 141, 46, 1, WALK[1])
    sign = f.grid(WARNING, {"k": IRON[0], "y": SIGNAL[3]}, 30, 106)
    return f.on_ground(dome + plates + [f.layer(ring), f.layer(keys), f.layer(steps), sign], 80, 134, 60, 9)


def workshop(look: str) -> np.ndarray:
    """The farthest dome. Nobody has worked here since spring: panes are gone, the brass is dull, weed climbs up."""
    f = Dome(8, 8, look)
    cx = 64
    wall = [f.drum(cx, 46, 70, 109, 10, "wash_stone", 8, 2), f.band(cx, 48, 107, 5, 10, "wash_stone")]
    wall.append(f.arches(cx, 46, 10, [36, 62], 11, 78, 98, f.glazing(sleeping=True), "wash_stone", asleep=True))
    wall.append(f.arches(cx, 46, 10, [-38], 12, 78, 98, f.glazing(sleeping=True), "wash_stone", asleep=True))
    wall += [f.band(cx, 49, 64, 6, 10, "wash_stone", 10), f.band(cx, 48, 62, 2, 10, "old_copper")]
    boards, w = f.blank(), RAMP["driftwood"]  # one window is nailed shut
    for k, (x, y) in enumerate(((84, 89), (85, 95), (83, 102))):
        for i in range(19):
            at = y + i * (1 if k % 2 else -1) // 7
            pixel.rect(boards, x + i, at, 1, 4, w[2])
            pixel.put(boards, x + i, at, w[3])
            pixel.put(boards, x + i, at + 3, w[1])
        pixel.put(boards, x + 2, y + 1, w[0])
        pixel.put(boards, x + 16, y + (1 if k % 2 else -1) * 2 + 1, w[0])
    dome = [f.glass(cx, 64, 46, 44, 10, turn=6, rib="old_copper", missing=((2, 1), (6, 0), (4, 2)), glow=0.0), f.cap(cx, 11, "bent")]
    hole = f.blank()  # and one pane is not there at all
    on, lon, high = f.sphere(cx, 64, 46, 44, 10)
    gone = on & (lon > -27) & (lon < -9) & (high > 3) & (high < 25) & ((f.xx * 5 + f.yy * 3) % 23 > 3)
    pixel.paint(hole, gone, "#1d2c3c")
    pixel.paint(hole, gone & ((f.xx + f.yy * 2) % 13 == 0), SLEEP[1])
    door = [f.porch(cx, 122, "driftwood", wide=26, high=36, frame="wash_stone", open_=False, lamps=False, light=False)]
    weed = f.blank()
    for x0, tall, seed in ((20, 34, 1), (24, 46, 2), (28, 25, 3), (33, 14, 4), (100, 20, 5), (105, 30, 6), (109, 12, 7)):
        for k in range(tall):
            x, y = x0 + round(1.6 * float(steady.sin((k + seed * 5) * 0.35))), 117 - k
            pixel.put(weed, x, y, LEAF[1])
            if (k * 7 + seed) % 5 < 2:
                pixel.put(weed, x + (1 if k % 2 else -1), y, LEAF[2])
                pixel.put(weed, x + (1 if k % 2 else -1), y - 1, LEAF[2] if k % 3 else LEAF[3])
    return f.on_ground(dome + [hole] + wall + [f.layer(boards)] + door + [f.layer(weed)], 72, 118, 47, 8)


def _leafy(f: Dome, spots: list[tuple[int, int, int, int]]):
    """Broad leaves pressed against the inside of the panes: x, y, size, and 0 for a palm or 1 for a fern."""
    def paint(img: np.ndarray, mask: np.ndarray) -> None:
        for x, y, size, kind in spots:
            count = 5 if kind else 7
            for k in range(count):
                angle = (-160 + k * 140 / (count - 1)) * RAD
                for d in range(size):
                    px, py = x + d * float(steady.cos(angle)), y + d * float(steady.sin(angle)) + d * d / (size * 1.7)
                    for j in range(-1 - kind, 2):
                        ix, iy = int(px), int(py + j)
                        if 0 <= ix < f.w and 0 <= iy < f.h and mask[iy, ix]:
                            pixel.put(img, ix, iy, LEAF[3] if j < 0 else LEAF[2] if k % 2 else LEAF[1])
    return paint


def greenhouse(look: str) -> np.ndarray:
    """The greenhouse: glass down to the knee, and a jungle that would like to come out. One palm has."""
    f = Dome(10, 8, look)
    cx = 80
    wall = [f.drum(cx, 68, 72, 110, 12, "white_walk"), f.band(cx, 70, 104, 9, 12, "palace_stone")]

    def green(img: np.ndarray, mask: np.ndarray, u: np.ndarray, v: np.ndarray) -> None:
        pixel.paint(img, mask, GLASS[2] if f.lit else SLEEP[2])
        blot = (f.xx * 5 + f.yy * 11 + (f.xx // 4) * (f.yy // 3)) % 13
        pixel.paint(img, mask & (v + blot // 3 > 8), LEAF[2])
        pixel.paint(img, mask & (v + blot // 3 > 14) & (blot < 9), LEAF[1])
        pixel.paint(img, mask & (v > 4) & (blot == 4), LEAF[3])
        pixel.paint(img, mask & (v > 7) & (blot == 11), PINK[2])
        pixel.paint(img, mask & (np.abs(u) < 0.08), WALK[4])

    wall.append(f.arches(cx, 68, 12, [-66, -47, -29, 29, 47, 66], 8, 76, 101, green, sill=False))
    wall += [f.band(cx, 70, 66, 5, 12, "white_walk", 6), f.band(cx, 69, 64, 2, 12, "crown_brass")]
    spots = [(44, 64, 24, 0), (76, 66, 26, 1), (108, 66, 24, 0), (126, 68, 16, 1), (28, 66, 15, 1), (92, 58, 20, 0), (60, 56, 18, 1)]
    dome = [f.glass(cx, 66, 67, 46, 12, ribs=10, rings=(0, 30, 56), rib="white_walk", heart="moss", inside=_leafy(f, spots), glow=0.8)]
    palm = f.blank()  # the one that has come out
    for k in range(8):
        angle = (-172 + k * 23.5) * RAD
        for d in range(19):
            x, y = int(104 + d * float(steady.cos(angle))), int(17 + d * float(steady.sin(angle)) * 0.8 + d * d / 27)
            pixel.rect(palm, x, y, 2, 2, LEAF[3] if k in (1, 2, 3) else LEAF[2])
            pixel.put(palm, x, y + 2, LEAF[1])
    trunk = f.blank()
    for y in range(17, 36):
        pixel.rect(trunk, 103 + (y - 17) // 9, y, 3, 1, WOOD[2] if y % 3 else WOOD[1])
    pane = f.blank()  # and the window it came through, propped open
    pixel.paint(pane, pixel.poly(f.w, f.h, [(110, 24), (124, 20), (127, 32), (114, 36)]), GLASS[3] if f.lit else SLEEP[3])
    pixel.paint(pane, f.stroke((110, 24), (124, 20)) | f.stroke((124, 20), (127, 32)), WALK[4])
    ink = {"k": LEAF[0], "w": CREAM[3], "g": LEAF[2], "G": LEAF[3], "p": PINK[2], "P": SIGNAL[3]}
    door = [f.porch(cx, 124, "palace_garden", sign=SIGN_LEAF, ink=ink, open_=False)]
    pots = [f.creeper([(22, 114, 7), (31, 119, 5), (15, 108, 5)], 2, "coral_gold"), f.creeper([(136, 114, 7), (127, 119, 5), (145, 107, 5)], 7)]
    return f.on_ground(dome + [f.layer(trunk), f.layer(pane), f.layer(palm)] + wall + door + pots, 88, 118, 68, 8)


def observatory(look: str) -> np.ndarray:
    """The observatory: white, tall and narrow, with a telescope that is a little too large for its slit."""
    f = Dome(8, 9, look)
    cx = 68
    wall = [f.drum(cx, 46, 66, 124, 10, "white_walk"), f.band(cx, 49, 121, 6, 10, "palace_stone")]
    wall.append(f.arches(cx, 46, 10, [-50, 50], 10, 88, 108, f.glazing(warm=False)))
    on, angle, drop = f.around(cx, 46, 10)  # a frieze: the moon in all her shapes
    v, moons = f.yy - drop, f.blank()
    belt = on & (v >= 70) & (v < 81)
    pixel.paint(moons, belt, ROYAL[2])
    pixel.paint(moons, belt & (angle > 35), ROYAL[1])
    pixel.paint(moons, belt & ((v == 70) | (v == 80)), BRASS[2])
    for k in range(-3, 4):
        x, y = cx + 46 * float(steady.sin(k * 21 * RAD)), 75.5 + 10 * float(steady.cos(k * 21 * RAD))
        thin = max(0.6, float(steady.cos(k * 21 * RAD)))
        full = ((f.xx + 0.5 - x) / thin) ** 2 + (f.yy + 0.5 - y) ** 2 < 10
        shadow = ((f.xx + 0.5 - x + (2.4 if k > 0 else -2.4) * (4 - abs(k)) / 1.6) / thin) ** 2 + (f.yy + 0.5 - y) ** 2 < 10
        pixel.paint(moons, belt & full, BRASS[4])
        if k:
            pixel.paint(moons, belt & full & shadow, ROYAL[3])
    wall += [moons, f.band(cx, 49, 60, 6, 10, "white_walk", 8), f.band(cx, 48, 58, 2, 10, "crown_brass")]
    dome = [f.glass(cx, 60, 46, 46, 10, rings=(0, 24, 47, 68), glow=0.8), f.cap(cx, 4, "vane")]
    slit = f.blank()
    on, lon, high = f.sphere(cx, 60, 46, 46, 10)
    pixel.paint(slit, on & (lon > -48) & (lon < -18) & (high > 14) & (high < 74), "#16243c")
    rim = on & ((np.abs(lon + 48) < 3.4) | (np.abs(lon + 18) < 2.8)) & (high > 12) & (high < 76)
    pixel.paint(slit, rim, BRASS[3])
    pixel.paint(slit, rim & (lon > -30), BRASS[1])
    tube = [f.limb([(52, 47), (30, 26)], [13, 13], "crown_brass", lit=2, dark=3), f.limb([(32, 28), (16, 13)], [17, 17], "crown_brass", lit=2, dark=3)]
    along = (f.xx * 16 + f.yy * 15) / 22  # bands around the tube
    for k, at in enumerate((21, 30, 43, 46, 57)):
        for img in tube:
            here = (img[..., 3] == 255) & (along >= at) & (along < at + 2.2)
            pixel.paint(img, here, BRASS[1])
            pixel.paint(img, here & (f.yy - f.xx < 0), BRASS[4 if k % 2 else 3])
    lens = f.blank()
    d = ((f.xx - f.yy - 3) / 11.0) ** 2 + ((f.xx + f.yy - 25) / 6.0) ** 2
    pixel.paint(lens, d < 1, CRYSTAL[1])
    pixel.paint(lens, (d < 0.7) & (f.xx - f.yy < 4), CRYSTAL[3])
    ink = {"k": BRASS[0], "b": ROYAL[1], "y": BRASS[3], "Y": BRASS[4]}
    door = [f.porch(cx, 137, "plum", wide=26, high=36, sign=SIGN_STAR, ink=ink, open_=False)]
    return f.on_ground(dome + [slit] + tube + [f.layer(lens)] + wall + door, 76, 133, 48, 8)


def laboratory(look: str) -> np.ndarray:
    """One of the small domes: two rooms, five opinions, and a pipe for whatever comes out."""
    f = Dome(6, 7, look)
    cx = 46
    wall = [f.drum(cx, 38, 54, 96, 8, "white_walk"), f.band(cx, 40, 94, 5, 8, "palace_stone")]
    wall += [f.arches(cx, 38, 8, [-48, 48], 13, 64, 81, f.glazing(warm=False)), f.band(cx, 41, 48, 5, 8, "white_walk", 9), f.band(cx, 40, 46, 2, 8, "crown_brass")]
    dome = [f.glass(cx, 48, 38, 35, 8, ribs=6, rings=(0, 32, 60)), f.cap(cx, 6, "vane")]
    pipe = [f.limb([(84, 98), (84, 40), (89, 33)], [5, 5, 5], "crown_brass", lit=1, dark=2), f.limb([(84, 66), (84, 63)], [8, 8], "dark_brass"),
            f.limb([(88, 34), (90, 31)], [8, 10], "dark_brass")]
    door = [f.porch(cx, 106, "teal", wide=24, high=32, open_=False, lamps=False)]
    return f.on_ground(dome + pipe + wall + door, 52, 103, 42, 6)


DOMES = {"dome_study": study, "dome_inn": inn, "dome_vault": test_vault, "dome_workshop": workshop, "dome_greenhouse": greenhouse,
         "dome_observatory": observatory, "dome_lab": laboratory}
