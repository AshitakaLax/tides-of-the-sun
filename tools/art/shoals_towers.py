"""The six relay towers: tall masts of old iron on feet of coral, with driftwood decks, pulleys, a prism lamp at the top, and
the lantern wires between them. Used by make_tiles_shoals.py.

A tower is put together from pieces, because people stand on it: feet, legs of any height (two outer legs with braces, and
an open middle for the ladder), decks of the ground `pier`, and a mast on the upper deck.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import reef_coral as reef
import steady
from rig import Rig
from shipwright import chance
from shoals_ground import SEA_LOW
from shoals_sky import NIGHT_WATER, cloudy
from shoals_things import FOUR, LAMPS, halo, image_of, log, paper_lantern, pastel, rippled, shaded, smooth_rock
from tiles import T

RAMP, mix = palette.RAMPS, palette.mix
LINE = palette.LINE_OF
MIRROR, IRON, RUST, WOOD, ROPE, PULLEY, PEARL, GOLD, VIOLET, ROCK, SAND, GLOW, PINK = (RAMP[n] for n in (
    "star_shallow", "relay_iron", "mast_rust", "star_driftwood", "tarred_rope", "pulley_red", "pearl_shell", "star_lantern", "star_violet",
    "flats_rock", "star_sand", "star_glow", "star_sail_pink"))
WIDE = 7 * T  # a tower with its feet
MID = WIDE // 2


# Iron --------------------------------------------------------------------------------------------------

def girder(img: np.ndarray, x: int, y0: int, y1: int, wide: int = 6, seed: int = 0) -> None:
    """An upright beam: a lit edge, a flat face with rivets, rust that runs down from every joint."""
    pixel.rect(img, x, y0, wide, y1 - y0, IRON[2])
    pixel.rect(img, x, y0, 1, y1 - y0, IRON[4])
    pixel.rect(img, x + 1, y0, 1, y1 - y0, IRON[3])
    pixel.rect(img, x + wide - 2, y0, 1, y1 - y0, IRON[1])
    pixel.rect(img, x + wide - 1, y0, 1, y1 - y0, IRON[0])
    for y in range(y0, y1):
        if y % 16 == 5:
            pixel.rect(img, x, y, wide, 1, IRON[0])
            pixel.rect(img, x, y + 1, wide - 1, 1, IRON[3])
        if y % 8 == 2 and wide > 4:
            pixel.put(img, x + 2, y, IRON[4])
            pixel.put(img, x + 2, y + 1, IRON[1])
        a = int(chance(x, y // 6, seed))
        if a < 78 and wide > 4:
            pixel.put(img, x + 2 + a % (wide - 4), y, RUST[2] if a % 3 else RUST[1])


def brace(img: np.ndarray, a: tuple[int, int], b: tuple[int, int], back: bool = False) -> None:
    """A thin bar across. The ones behind are darker."""
    f = Rig(img.shape[1], img.shape[0])
    way = f.stroke(a, b)
    low = pixel.shift(way, 0, 1)
    pixel.paint(img, low, IRON[0])
    pixel.paint(img, way, IRON[1] if back else IRON[3])


def beam(img: np.ndarray, x0: int, x1: int, y: int) -> None:
    pixel.rect(img, x0, y, x1 - x0, 1, IRON[4])
    pixel.rect(img, x0, y + 1, x1 - x0, 2, IRON[2])
    pixel.rect(img, x0, y + 3, x1 - x0, 1, IRON[0])


def legs(rows: int) -> np.ndarray:
    """The frame below a deck, seven tiles wide. The middle tile stays open: the ladder goes there."""
    h = rows * T
    img = pixel.new(WIDE, h)
    left, right = 20, WIDE - 26
    for y in range(0, h, 32):  # crossed bars on both sides of the ladder
        for a, b in ((left + 6, MID - 10), (MID + 9, right - 1)):
            brace(img, (a, y + 3), (b, y + 28), True)
            brace(img, (b, y + 3), (a, y + 28))
    for y in range(-2, h, 32):
        for a, b in ((left + 4, MID - 8), (MID + 8, right + 2)):
            if y > 0:
                beam(img, a, b, y)
    for x in (MID - 10, MID + 8):
        pixel.rect(img, x, 0, 1, h, IRON[3])
        pixel.rect(img, x + 1, 0, 1, h, IRON[0])
    for x, seed in ((left, 3), (right, 5)):
        girder(img, x, 0, h, 6, seed)
    pixel.rect(img, 0, 0, 0, 0, IRON[0])
    # Right under the deck it is dark.
    shade = img[:4, :, 3] > 0
    img[:4][shade] = (*pixel.rgb(IRON[0]), 255)
    return img


def foot(side: int, frame: int) -> np.ndarray:
    """A leg where it goes down into the coral that has grown around it. `side` 0 is the left one."""
    w, h = 3 * T, 2 * T
    img = pixel.new(w, h)
    x = 20 if side == 0 else WIDE - 26 - 4 * T
    girder(img, x, 0, h - 8, 6, 3 + side * 2)
    top = [(0, 27), (6, 17), (15, 11), (24, 9), (34, 13), (43, 20), (47, 27)]
    rock = smooth_rock(w, h, top, h - 4, ROCK, 5 + side)
    cut = pixel.disc(w, h, x + 3, 9, 6)
    rock[cut & (np.mgrid[0:h, 0:w][0] < 13)] = 0
    img = pixel.stack([img, pixel.inner_line(rock, LINE)], LINE)
    spots = (((8, 20, 3.4, "brain", "star_sail_yellow"), (38, 21, 3.2, "horn", "star_coral")), ((37, 19, 3.6, "table", "star_violet"), (10, 22, 2.8, "tube", "star_coral")))[side]
    for spot in spots:
        reef.colony(img, *spot, False)
    shaded(img, w / 2, h - 3.5, w / 2 - 1, 3)
    return rippled(img, h - 3, 3, w - 3, frame)


def shadow_on_water() -> np.ndarray:
    """What the decks throw on the shallows: a long broken shape beside the feet."""
    w, h = 8 * T, 2 * T
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    dark = mix(MIRROR[1], MIRROR[2], 0.45)
    deck = (yy > 3) & (yy < 15) & (xx > 10 + yy // 2) & (xx < 98 + yy // 2)
    bars = ((xx - yy // 2) % 22 < 3) & (yy >= 15) & (xx > 18) & (xx < 104)
    pixel.paint(img, (deck | bars) & ((xx + yy) % 2 == 0), dark)
    pixel.paint(img, deck & ((xx + yy * 2) % 4 < 3) & (yy > 5) & (yy < 13), dark)
    return img


def wheel(img: np.ndarray, x: int, y: int, r: float, frame: int = 0) -> None:
    """A pulley: a groove in bright paint, and spokes."""
    h, w = img.shape[:2]
    pixel.paint(img, pixel.disc(w, h, x + 0.5, y + 0.5, r + 1), PULLEY[0])
    pixel.paint(img, pixel.disc(w, h, x + 0.5, y + 0.5, r), PULLEY[2])
    pixel.paint(img, pixel.disc(w, h, x + 0.5, y + 0.5, r) & ~pixel.disc(w, h, x + 1.3, y + 1.5, r), PULLEY[3])
    if r > 3:
        pixel.paint(img, pixel.disc(w, h, x + 0.5, y + 0.5, r - 1.6), IRON[1])
        for k in range(4):
            a = (k + frame * 0.25) * math.pi / 2
            pixel.put(img, x + round(float(steady.cos(a)) * (r - 2.4)), y + round(float(steady.sin(a)) * (r - 2.4)), PULLEY[2])
        pixel.put(img, x, y, IRON[4])
    else:
        pixel.put(img, x, y, IRON[0])


def prism_lamp(img: np.ndarray, x: int, y: int, lit: bool, frame: int = 0) -> None:
    """A cage of old iron with a cut crystal in it, as tall as a child."""
    pixel.rect(img, x - 8, y + 17, 17, 3, IRON[2])
    pixel.rect(img, x - 8, y + 17, 17, 1, IRON[4])
    pixel.rect(img, x - 8, y + 19, 17, 1, IRON[0])
    glass = np.zeros(img.shape[:2], bool)
    for k in range(15):
        n = (2, 3, 4, 5, 5, 6, 6, 6, 6, 5, 5, 4, 4, 3, 2)[k]
        glass[y + 2 + k, x - n:x + n + 1] = True
    c = [VIOLET[1], VIOLET[2], VIOLET[3], "#ffffff"] if lit else [IRON[1], mix(IRON[3], VIOLET[1], 0.4), IRON[3], IRON[4]]
    pixel.paint(img, glass, c[1])
    xx = np.arange(img.shape[1])[None, :]
    pixel.paint(img, glass & (xx < x - 1), c[2])
    pixel.paint(img, glass & (xx > x + 2), c[0])
    pixel.rect(img, x - 1, y + 3, 1, 13, c[3])
    if lit:
        for k, name in enumerate(("bottle_green", "star_lantern", "star_sail_pink")):
            pixel.put(img, x + 3, y + 6 + k * 3 + frame % 2, RAMP[name][3])
    for dx in (-8, 7):
        pixel.rect(img, x + dx, y + 1, 1, 17, IRON[3])
        pixel.rect(img, x + dx + 1, y + 1, 1, 17, IRON[0])
    pixel.rect(img, x - 7, y - 1, 15, 2, IRON[2])
    pixel.rect(img, x - 7, y - 1, 15, 1, IRON[4])
    pixel.rect(img, x - 4, y - 3, 9, 2, IRON[1])
    pixel.rect(img, x - 4, y - 3, 9, 1, IRON[3])
    pixel.rect(img, x, y - 7, 1, 4, IRON[3])


MAST_W, MAST_H = 5 * T, 7 * T


def mast(kind: str) -> np.ndarray:
    """What rises from the upper deck: a lattice that gets thinner, a cross arm with pulleys, and the lamp. One of them has
    lost its head in a storm, and one has been taken over by gulls."""
    img = pixel.new(MAST_W, MAST_H)
    x, top = MAST_W // 2, 31 if kind != "broken" else 36
    for a, b, back in ((-1, 1, True), (1, -1, False)):
        for y in range(top, MAST_H - 6, 14):
            n0, n1 = 5 + (y - top) // 14, 5 + (y + 14 - top) // 14
            brace(img, (x + a * n0, y), (x + b * n1, min(y + 14, MAST_H - 4)), back)
    for y in range(top, MAST_H - 2):
        n = 6 + (y - top) // 14
        for side in (-1, 1):
            at = x + side * n
            for dx, shade in ((-1, 4 if side < 0 else 3), (0, 2), (1, 0)):
                pixel.put(img, at + dx, y, IRON[shade])
            if int(chance(at, y // 5, 9)) < 60:
                pixel.put(img, at, y, RUST[2])
    beam(img, x - 12, x + 13, MAST_H - 5)
    arm = 40
    beam(img, x - 32, x + 33, arm)
    for side in (-1, 1):
        brace(img, (x + side * 28, arm + 3), (x + side * 9, arm + 17))
        wheel(img, x + side * 29, arm + 8, 4.2)
        pixel.rect(img, x + side * 29, arm + 3, 1, 3, IRON[1])
    if kind == "broken":
        for k, (dx, dy) in enumerate(((-7, 0), (-6, -3), (-5, -2), (5, -5), (6, -4), (7, -1), (4, -7))):  # torn and bent
            pixel.rect(img, x + dx, top + dy, 1, 4, IRON[2 + k % 3])
        brace(img, (x + 6, top - 4), (x + 15, top - 9))
    else:
        prism_lamp(img, x, 9, False)
    if kind == "nest":
        for dx, dy, long in ((-20, -3, 17), (-22, -1, 21), (-18, -5, 13)):
            pixel.rect(img, x + dx, arm + dy, long, 2, RAMP["straw"][2])
            pixel.rect(img, x + dx, arm + dy + 1, long, 1, RAMP["straw"][1])
            pixel.put(img, x + dx - 1, arm + dy, RAMP["straw"][3])
        pixel.rect(img, x - 15, arm - 7, 4, 3, PEARL[2])
        pixel.rect(img, x - 11, arm - 6, 3, 2, PEARL[1])
    return pixel.outline(img, LINE, IRON[0])


def mast_light(frame: int) -> np.ndarray:
    """The prism takes one light and gives back all of them."""
    img = pixel.new(9 * T, MAST_H)
    x = 72
    halo(img, x + 0.5, 18.5, 15 + frame % 2, VIOLET)
    one = pixel.new(9 * T, MAST_H)
    prism_lamp(one, x, 9, True, frame)
    keep = np.zeros(one.shape[:2], bool)
    keep[10:26, x - 6:x + 7] = True
    one[~keep] = 0
    pixel.over(img, one)
    for k, name in enumerate(("bottle_rose", "star_lantern", "bottle_green", "bottle_blue", "star_violet")):
        for side in (-1, 1):  # short rays, broken, that turn slowly
            for i in range(16, 52, 3):
                if (i // 3 + frame + k) % 4 < 2:
                    pixel.rect(img, x + side * i, 9 + k * 5 + side * (frame - 1) // 2 + (k - 2) * i // 16, 2, 1, mix(RAMP[name][2], NIGHT_WATER, 0.25 + i / 90))
    return img


# Decks and lines ------------------------------------------------------------------------------------------

def rail(gap: bool) -> np.ndarray:
    """Rope between posts along the front of a deck, with a pearl shell on every post."""
    w = 5 * T
    img = pixel.new(w, 2 * T)
    posts = (3, 27, 50, 74) if gap else (3, 27, 50, 74)
    for x in posts:
        pixel.rect(img, x, 11, 1, 12, WOOD[4])
        pixel.rect(img, x + 1, 11, 1, 12, WOOD[2])
        pixel.rect(img, x + 2, 11, 1, 12, WOOD[0])
        pixel.rect(img, x, 10, 3, 1, WOOD[3])
    img = pixel.outline(img, LINE, WOOD[0])
    for a, b in ((3, 27), (50, 74)) if gap else ((3, 27), (27, 50), (50, 74)):
        for y0, sag in ((13, 3), (18, 2)):
            for x in range(a + 3, b):
                t = (x - a - 2) / (b - a - 2)
                y = y0 + round(4 * t * (1 - t) * sag)
                pixel.put(img, x, y, ROPE[4] if x % 3 else ROPE[2])
                pixel.put(img, x, y + 1, ROPE[1])
    for x in posts:
        pixel.put(img, x, 12, PEARL[3])
        pixel.put(img, x + 1, 12, PEARL[2])
        pixel.put(img, x + 1, 13, PEARL[1])
    return img


def zip_post(arm: int) -> np.ndarray:
    """A post with a pulley 38 pixels above the ground, where the game hangs its ropes. `arm` 0 is where a line begins; -1
    and 1 are where one ends: the wheel is one tile to the left or right of the post, over whoever arrives."""
    w = T if arm == 0 else 3 * T
    img = pixel.new(w, 3 * T)
    x = w // 2
    for y in range(4, 47):
        for dx, shade in ((-2, 4), (-1, 3), (0, 2), (1, 1)):
            pixel.put(img, x + dx, y, WOOD[shade])
    pixel.rect(img, x - 3, 44, 6, 3, IRON[2])
    pixel.rect(img, x - 3, 44, 6, 1, IRON[4])
    pixel.rect(img, x - 3, 3, 6, 2, WOOD[3])
    for y in (18, 21, 34):
        pixel.rect(img, x - 2, y, 4, 1, ROPE[4])
        pixel.rect(img, x - 2, y + 1, 4, 1, ROPE[2])
    if arm:
        a, b = sorted((x, x + arm * 20))
        pixel.rect(img, a, 5, b - a, 1, IRON[4])
        pixel.rect(img, a, 6, b - a, 1, IRON[2])
        pixel.rect(img, a, 7, b - a, 1, IRON[0])
        brace(img, (x + arm * 2, 16), (x + arm * 11, 8))
        img = pixel.outline(img, LINE, WOOD[0])
        wheel(img, x + arm * 16, 10, 3.6)
        for y in range(15, 21):  # a strap to hold on to
            pixel.put(img, x + arm * 16, y, ROPE[4] if y % 2 else ROPE[2])
        pixel.rect(img, x + arm * 16 - 2, 21, 5, 1, PULLEY[2])
    else:
        img = pixel.outline(img, LINE, WOOD[0])
        wheel(img, x, 10, 4.4)
    pixel.put(img, x - 1, 26, PEARL[3])
    pixel.put(img, x, 26, PEARL[2])
    return img


def wire_post(strung: bool) -> np.ndarray:
    """Where a lantern wire is made fast: a stout post with a cleat and a tag. While it is down, the wire lies in a coil."""
    img = pixel.new(T, 2 * T)
    for dx, shade in ((5, 4), (6, 3), (7, 2), (8, 2), (9, 1)):
        pixel.rect(img, dx, 5, 1, 25, IRON[shade])
    pixel.rect(img, 4, 4, 7, 2, IRON[3])
    pixel.rect(img, 3, 28, 9, 3, IRON[2])
    pixel.rect(img, 3, 28, 9, 1, IRON[4])
    img = pixel.outline(img, LINE, IRON[0])
    if strung:
        for y in (9, 11, 13):
            pixel.rect(img, 4, y, 7, 1, PULLEY[3])
            pixel.rect(img, 4, y + 1, 7, 1, PULLEY[1])
        pixel.rect(img, 9, 15, 4, 6, PEARL[2])  # the tag, with two names
        pixel.rect(img, 9, 15, 4, 1, PEARL[4])
        pixel.rect(img, 10, 17, 2, 1, VIOLET[1])
        pixel.rect(img, 10, 19, 2, 1, RAMP["star_lagoon"][0])
        pixel.put(img, 11, 14, ROPE[3])
    else:
        coil = pixel.new(T, 2 * T)
        for r, shade in ((5.6, 1), (4.8, 3), (3.4, 1), (2.6, 3), (1.4, 0)):
            yy, xx = np.mgrid[0:2 * T, 0:T]
            pixel.paint(coil, ((xx + 0.5 - 8) / r) ** 2 + ((yy + 0.5 - 27) / (r * 0.55)) ** 2 <= 1, PULLEY[shade])
        pixel.over(img, pixel.outline(coil, LINE, PULLEY[0]))
    return img


SPAN = 10 * T  # from the pulley of one mast to the pulley of the next, thirteen tiles further
STRING = ("gold", "pink", "violet", "gold", "green", "pink", "gold", "violet")


def _hanging(strung: bool, light: bool, frame: int) -> np.ndarray:
    w, h = SPAN, 5 * T
    img = pixel.new(w, h)
    first, last = 5, w - 5
    line = {}
    if strung:
        for x in range(first, last):
            t = (x - first) / (last - 1 - first)
            line[x] = 6 + round(4 * t * (1 - t) * 15)
        lamps = [(15 + i * 19, STRING[i]) for i in range(8)]
    else:  # it has come off in the middle: two ends hang down, and one lantern swims
        for x in range(first, 48):
            line[x] = 6 + round(((x - first) / 43) ** 2 * 62)
        for x in range(116, last):
            line[x] = 6 + round(((last - 1 - x) / 38) ** 2 * 58)
        lamps = [(16, None), (31, None), (133, None), (147, None)]
    if not light:
        for x, y in line.items():
            next_ = line.get(x + 1, y)
            for k in range(min(y, next_), max(y, next_) + 1):
                pixel.put(img, x, k, PULLEY[2] if k % 3 else PULLEY[1])
            pixel.put(img, x, max(y, next_) + 1, PULLEY[0])
    for i, (x, color) in enumerate(lamps):
        y = line[x] + 1
        sway = (0, 1)[(frame + i) % 2] if strung else 0
        if light:
            halo(img, x + 0.5, y + 8, 11 + (frame + i) % 2, LAMPS[color])
            pixel.over(img, paper_lantern(color), x - 4 + sway, y + 2)
        else:
            pixel.rect(img, x, y, 1, 2, ROPE[1])
            pixel.over(img, paper_lantern(color), x - 4 + sway, y + 2)
    if not strung and not light:
        pixel.over(img, paper_lantern(None), 70, 64)
        rippled(img, 73, 66, 84, frame)
    return img


def wire(strung: bool) -> np.ndarray:
    return _hanging(strung, False, 0)


def deck_lamp(frame: int, light: bool = False) -> np.ndarray:
    """A rigger's lamp on a hook: brass and thick glass. It burns through every night."""
    img = pixel.new(3 * T if light else T, 2 * T)
    x = 24 if light else 8
    if light:
        halo(img, x + 4.5, 14.5, 12.5 + frame % 2, GOLD)
    else:
        pixel.rect(img, x - 1, 4, 2, 27, WOOD[2])
        pixel.rect(img, x - 1, 4, 1, 27, WOOD[4])
        pixel.rect(img, x - 1, 4, 7, 1, WOOD[3])
        img = pixel.outline(img, LINE, WOOD[0])
    at = x + 1
    pixel.rect(img, at, 9, 7, 2, RAMP["brass"][2])
    pixel.rect(img, at, 18, 7, 2, RAMP["brass"][1])
    pixel.rect(img, at + 1, 11, 5, 7, GOLD[2])
    pixel.rect(img, at + 2, 12, 2 + frame % 2, 5, GOLD[4])
    pixel.rect(img, at + 6, 11, 1, 7, RAMP["brass"][0])
    pixel.rect(img, at, 11, 1, 7, RAMP["brass"][3])
    pixel.put(img, at + 3, 8, RAMP["brass"][1])
    return img


def hut(lit: bool, only: bool = False) -> np.ndarray:
    """A rigger's hut for the bad days: three walls, a stovepipe, and a sail against the wind."""
    w, h = 3 * T, 3 * T
    f = Rig(w, h)
    body = pixel.new(w, h)
    glow = pixel.new(w, h)
    for k in range(6):
        tone = mix(WOOD[2], (PINK[2], WOOD[3], RAMP["star_lagoon"][2], WOOD[3], WOOD[1], WOOD[3])[k], 0.35)
        pixel.rect(body, 6 + k * 6, 18, 6, 28, tone)
        pixel.rect(body, 6 + k * 6, 18, 1, 28, mix(tone, WOOD[4], 0.5))
        pixel.rect(body, 11 + k * 6, 18, 1, 28, WOOD[1])
    pixel.rect(body, 10, 26, 11, 20, WOOD[0])
    pixel.rect(body, 11, 27, 9, 19, RAMP["indoor_dark"][2])
    pixel.rect(body, 26, 27, 12, 10, WOOD[4])
    pixel.rect(body, 27, 28, 10, 8, RAMP["indoor_dark"][2])
    for part in (body, glow) if lit else ():
        pixel.rect(part, 27, 28, 10, 8, GOLD[2])
        pixel.rect(part, 28, 29, 5, 4, GOLD[3])
        pixel.rect(part, 32, 28, 1, 8, GOLD[1])
        pixel.rect(part, 27, 32, 10, 1, GOLD[1])
    pixel.rect(body, 26, 38, 12, 2, WOOD[4])
    pipe = pixel.new(w, h)
    pixel.rect(pipe, 34, 1, 4, 12, IRON[2])
    pixel.rect(pipe, 34, 1, 1, 12, IRON[4])
    pixel.rect(pipe, 33, 0, 6, 2, IRON[1])
    roof = f.cloth([(1, 21), (8, 8), (41, 6), (47, 19), (40, 17), (32, 21), (24, 18), (15, 22), (8, 18)], "star_sail_pink", folds=(((16, 9), (14, 20)), ((31, 8), (33, 19))), lights=(((22, 9), (22, 17)),))
    if only:
        return glow
    return pixel.stack([f.layer(body), f.layer(pipe), roof], LINE)


def hammock(frame: int) -> np.ndarray:
    """Between two posts, with a blanket, a book that has been read many times, and nobody."""
    w, h = 3 * T, 2 * T
    img = pixel.new(w, h)
    for x in (2, 43):
        pixel.rect(img, x, 6, 3, 24, WOOD[2])
        pixel.rect(img, x, 6, 1, 24, WOOD[4])
        pixel.rect(img, x + 2, 6, 1, 24, WOOD[0])
    img = pixel.outline(img, LINE, WOOD[0])
    dip = (0, 1, 1, 0)[frame]
    cloth = pixel.new(w, h)
    for x in range(8, 40):
        t = (x - 8) / 31
        y = 10 + round(4 * t * (1 - t) * (9 + dip))
        tall = 2 + round(4 * t * (1 - t) * 5)
        pixel.rect(cloth, x, y, 1, tall, (VIOLET[2], PEARL[2], RAMP["star_sail_yellow"][2])[(x // 3) % 3])
        pixel.put(cloth, x, y, PEARL[4])
        pixel.put(cloth, x, y + tall - 1, VIOLET[1])
    pixel.rect(cloth, 20, 16 + dip, 7, 3, RAMP["star_lagoon"][1])
    pixel.rect(cloth, 20, 16 + dip, 7, 1, PEARL[4])
    pixel.over(img, pixel.outline(cloth, LINE, VIOLET[0]))
    for a, b in ((4, 8), (43, 39)):
        brace_ = Rig(w, h).stroke((a, 9), (b, 11))
        pixel.paint(img, brace_, ROPE[4])
    return img


def coils() -> np.ndarray:
    """Rope in neat coils, a bucket of grease and a brush."""
    w, h = 2 * T, 2 * T
    img = pixel.new(w, h)
    for x, foot, wide, turns, ramp in ((1, 30, 17, 5, ROPE), (3, 17, 13, 2, WOOD), (19, 30, 12, 3, PULLEY)):
        one = pixel.new(w, h)
        for k in range(turns):  # every turn is a sausage with light on its left half
            y = foot - 3 - k * 3
            for dx in range(wide):
                rim = dx in (0, wide - 1)
                pixel.rect(one, x + dx, y + rim, 1, 3 - rim, ramp[2])
                pixel.put(one, x + dx, y + rim, ramp[4] if dx < wide * 0.6 else ramp[3])
                pixel.put(one, x + dx, y + 2, ramp[1])
                if (dx + k) % 4 == 0:
                    pixel.put(one, x + dx, y + 1, ramp[3])
        top = foot - 3 - turns * 3
        for dx in range(2, wide - 2):  # the hole in the middle
            pixel.rect(one, x + dx, top + 1, 1, 2, ramp[3])
            if 4 <= dx < wide - 4:
                pixel.put(one, x + dx, top + 2, ramp[0])
        pixel.over(img, pixel.outline(one, LINE, ramp[0]))
    bucket = pixel.new(w, h)
    pixel.rect(bucket, 21, 10, 8, 8, IRON[2])
    pixel.rect(bucket, 21, 10, 1, 8, IRON[4])
    pixel.rect(bucket, 28, 10, 1, 8, IRON[1])
    pixel.rect(bucket, 21, 10, 8, 2, RAMP["bottle_amber"][1])
    pixel.rect(bucket, 26, 4, 1, 7, WOOD[3])
    pixel.over(img, pixel.outline(bucket, LINE, IRON[0]))
    return img


def tag_board() -> np.ndarray:
    """A board full of tags. Every knot of this tower has one, and every tag has two names."""
    img = pixel.new(2 * T, 2 * T)
    pixel.rect(img, 3, 5, 26, 17, WOOD[2])
    pixel.rect(img, 3, 5, 26, 1, WOOD[4])
    pixel.rect(img, 3, 21, 26, 1, WOOD[1])
    for x in (6, 24):
        pixel.rect(img, x, 22, 2, 8, WOOD[1])
    img = pixel.outline(img, LINE, WOOD[0])
    for i in range(12):
        x, y = 5 + i % 4 * 6, 7 + i // 4 * 5
        tone = (PEARL[2], PINK[3], RAMP["star_sail_yellow"][3], PEARL[3])[(i * 3) % 4]
        pixel.rect(img, x, y, 4, 4, tone)
        pixel.put(img, x + 1, y - 1, IRON[1])
        pixel.rect(img, x + 1, y + 1, 2, 1, VIOLET[1])
        pixel.rect(img, x + 1, y + 3, 2, 1, RAMP["star_lagoon"][0])
    return img


def fallen_lamp(frame: int) -> np.ndarray:
    """The head of the fourth tower. It came down in a storm before anybody now alive was born, and small fish live in it."""
    w, h = 5 * T, 3 * T
    img = pixel.new(w, h)
    for y0, y1 in ((22, 40), (31, 43)):  # the two rails of the broken mast
        brace(img, (2, y0 + 1), (44, y0 - 6))
        brace(img, (2, y0 + 2), (44, y0 - 5))
    for x in range(6, 42, 9):
        brace(img, (x, 23 - x // 7), (x + 7, 32 - x // 7), x % 2 == 0)
    cage = pixel.new(w, h)
    glass = pixel.poly(w, h, [(48, 17), (56, 11), (67, 13), (71, 23), (66, 33), (54, 34), (47, 27)])
    c = [IRON[1], mix(IRON[3], VIOLET[2], 0.5), VIOLET[3], "#ffffff"]
    pixel.paint(cage, glass, c[1])
    yy, xx = np.mgrid[0:h, 0:w]
    pixel.paint(cage, glass & (xx + yy < 76), c[2])
    pixel.paint(cage, glass & (xx + yy > 90), mix(c[1], VIOLET[1], 0.6))
    for a, b in (((52, 14), (60, 31)), ((66, 13), (55, 33)), ((48, 22), (70, 24))):
        pixel.paint(cage, Rig(w, h).stroke(a, b) & glass, c[3] if a[0] == 52 else VIOLET[1])
    cage = pixel.outline(cage, LINE, IRON[0])
    pixel.over(img, cage)
    for a, b in (((45, 14), (72, 7)), ((46, 37), (74, 36)), ((45, 14), (46, 37)), ((72, 7), (75, 36))):
        brace(img, a, b)
    img = pixel.outline(img, LINE, IRON[0])
    for x, y in ((50, 20), (12, 26), (30, 21), (62, 8)):
        pixel.rect(img, x, y, 3, 1, RUST[2])
    fish = (56 + (0, 1, 2, 1)[frame], 25)
    pixel.rect(img, fish[0], fish[1], 4, 2, RAMP["coral_gold"][2])
    pixel.put(img, fish[0] - 1, fish[1] + 1, RAMP["coral_gold"][1])
    reef.colony(img, 23, 33, 4.0, "horn", "star_coral", False)
    img = reef.tint(img, 34, 42, MIRROR[0], 0.5)
    shaded(img, 42, 40, 38, 5)
    return rippled(img, 40, 4, 78, frame)


def broken_ladder() -> np.ndarray:
    """Two tiles of ladder of which the lower half fell into the sea. Nobody comes up here from below."""
    img = pixel.new(T, 2 * T)
    for x in (2, 11):
        pixel.rect(img, x, 0, 3, 15 if x == 2 else 10, WOOD[2])
        pixel.rect(img, x, 0, 1, 15 if x == 2 else 10, WOOD[4])
        pixel.rect(img, x + 2, 0, 1, 15 if x == 2 else 10, WOOD[0])
    pixel.rect(img, 1, 3, 14, 2, WOOD[3])
    pixel.rect(img, 1, 4, 14, 1, WOOD[1])
    for k in range(8):  # one rung hangs by a rope
        pixel.put(img, 4 + k, 11 + k // 2, WOOD[3])
        pixel.put(img, 4 + k, 12 + k // 2, WOOD[1])
    pixel.rect(img, 12, 10, 1, 9, ROPE[3])
    pixel.put(img, 13, 18, ROPE[4])
    return pixel.outline(img, LINE, WOOD[0])


def seabird(frame: int, right: bool) -> np.ndarray:
    """A gull far below a deck, seen from above: what tells you how high you are."""
    up = "w.......w\nsww...wws\n.swwwwws.\n...www...\n...sws..."
    flat = ".........\nwww...www\nsswwwwwss\n...www...\n...sws..."
    img = pixel.new(T, T)
    pixel.grid(img, 3, 5, up if frame in (0, 1) else flat, {"w": PEARL[3], "s": PEARL[1]})
    pixel.put(img, 8 if right else 6, 8, RAMP["star_sail_yellow"][2])
    return img


# The mirror ------------------------------------------------------------------------------------------------

def tower_in_the_water(frame: int) -> np.ndarray:
    """The whole tower, upside down, in the mirror of the flats: foot first, then the decks, and the lamp furthest away."""
    w, h = 5 * T, 11 * T
    whole = pixel.new(WIDE, 13 * T)
    pixel.over(whole, mast("whole"), T, 0)
    for y in (MAST_H - 8, MAST_H + 3 * T):  # two decks
        pixel.rect(whole, 14, y, 84, 11, IRON[1])
    pixel.over(whole, legs(6), 0, MAST_H)
    for y in (MAST_H - 8, MAST_H + 3 * T):
        pixel.rect(whole, 14, y, 84, 11, IRON[1])
    solid = whole[::-1, T:T + w, 3] > 0
    img = pixel.new(w, h)
    dark, mid = mix(MIRROR[1], MIRROR[2], 0.35), mix(MIRROR[1], MIRROR[2], 0.62)
    for y in range(h):
        src = y * solid.shape[0] // h
        dx = (0, 0, 1, 1, 0, 0, -1, -1)[(y // 3 + frame) % 8] * (1 if y < 60 else 2)
        if (y + frame * 2) % (9 if y < 80 else 6) == 4:
            continue
        for x in range(w):
            at = x - dx
            if 0 <= at < w and solid[src, at] and (y < 90 or (x + y * 2) % 4 < 3):
                pixel.put(img, x, y, dark if y < 96 else mid)
    return img


def lamp_in_the_water(frame: int) -> np.ndarray:
    """And its light."""
    img = pixel.new(3 * T, 3 * T)
    for k, name in enumerate(("star_violet", "bottle_rose", "star_lantern", "bottle_green", "bottle_blue", "star_violet", "pearl_shell")):
        y = 6 + k * 5
        n = (6, 11, 15, 17, 14, 9, 5)[k] + (frame + k) % 3
        pixel.rect(img, 24 - n // 2 + (0, 1, 0, -1)[(k + frame) % 4], y, n, 1, RAMP[name][2])
        pixel.rect(img, 24 - n // 4, y, n // 2, 1, RAMP[name][3])
        if (k + frame) % 2:
            pixel.rect(img, 20 + k, y + 2, 5, 1, mix(RAMP[name][2], NIGHT_WATER, 0.4))
    return img


def add_to(page) -> None:
    for rows in (2, 3, 4):
        page.thing("tower_legs_%d" % rows, legs(rows))
    with pastel():
        page.thing("tower_foot_left", [[foot(0, f) for f in FOUR]])
        page.thing("tower_foot_right", [[foot(1, f) for f in FOUR]])
        page.thing("fallen_lamp", [[fallen_lamp(f) for f in range(3)]])
    page.thing("tower_shadow", shadow_on_water())
    for name in ("whole", "broken", "nest"):
        page.thing("tower_mast" + ("" if name == "whole" else "_" + name), mast(name))
    page.light("tower_mast_light", [[mast_light(f) for f in range(3)]])
    page.thing("broken_ladder", broken_ladder())
    page.thing("deck_rail", rail(False))
    page.thing("deck_rail_gap", rail(True))
    page.thing("zip_post", zip_post(0))
    page.thing("zip_end_left", zip_post(-1))
    page.thing("zip_end_right", zip_post(1))
    page.thing("wire_post", [[wire_post(False)], [wire_post(True)]], ["slack", "strung"])
    page.thing("lantern_wire", [[wire(False)], [wire(True)]], ["slack", "strung"])
    page.light("lantern_wire_light", [[_hanging(True, True, f) for f in range(2)]])
    page.thing("deck_lamp", deck_lamp(0))
    page.light("deck_lamp_light", [[deck_lamp(f, True) for f in FOUR]])
    page.thing("tower_hut", [[hut(False)], [hut(True)]], ["dark", "lit"])
    page.light("tower_hut_light", hut(True, True))
    page.thing("hammock", [[hammock(f) for f in FOUR]])
    page.thing("rope_coils", coils())
    page.thing("tag_board", tag_board())
    for name, right in (("seabird", False), ("seabird_right", True)):
        page.thing(name, [[seabird(f, right) for f in FOUR]])
    page.thing("tower_mirror", [[tower_in_the_water(f) for f in range(3)]])
    page.light("tower_mirror_light", [[lamp_in_the_water(f) for f in FOUR]])
