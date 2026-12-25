"""Draws the two story pictures of Mistwood Isle, 640x240. The middle 320 pixels make sense alone.

`sun_key_mural`: the mural in the temple from close by. Two hands hold the two halves of a golden sun. The
left half carries the needle of Ellie's compass and the right half the boss of Caelen's shield, and nobody
in the scene sees it. The signs between them are pictures, not letters: a hand that opens beside a sun that
is awake, a hand that closes beside a sun that sleeps.

`ignis_smudge`: late afternoon from the top step of the temple. Jungle, mist, the sea, and on the horizon
one small dark mountain that smokes.
"""

from __future__ import annotations

import sys

import numpy as np

import pixel
import steady
from make_backgrounds import XX, YY, noise
from make_backgrounds_cay import HAND_ARM, HAND_LINES, patches
from make_picture_ship_deck import fit
from mistwood_scenery import (AMBER, BARK, CYAN, FERN, JUNGLE, MIST, MOSSY, PAPER, RAMP, STONE, WET, bank, blade, cable, carved_post, courses,
                              fern_bush, foliage, inlay, mix, mossy, orchid, slab, solid, trunk, veil, vine, wash)
from scenery import H, W, bands, cumulus, ridge, under

# The mural -----------------------------------------------------------------------------------------

FIELD = ["#1d3c42", "#2a5558", "#37696a", "#4a7f7b", "#6d9c92"]  # the blue green of the ground, faded
GOLD = ["#5a3216", "#b0741f", "#e9ac3a", "#fbd878", "#fff5cf"]
CLAY = ["#4d2620", "#96512f", "#bd7547", "#d99a68", "#f0c494"]
DIAL = ["#5f4c48", "#b59f80", "#dcc9a0", "#f2e6c4", "#fff9e6"]
PLATE = ["#3f4558", "#737c8e", "#98a3ae", "#bcc6c8", "#e3e9e4"]


def turned(cx: float, cy: float, degrees: float) -> tuple[np.ndarray, np.ndarray]:
    """Coordinates along and across a direction from a middle."""
    a = np.radians(degrees)
    c, s = steady.cos(a), steady.sin(a)
    dx, dy = XX + 0.5 - cx, YY + 0.5 - cy
    return dx * c + dy * s, dy * c - dx * s


def half_sun(img: np.ndarray, cx: float, cy: float, r: float, side: int, plate: list[str]) -> np.ndarray:
    """One half of the golden sun: rays, a rim, and a plate inside it. The break is not straight. Returns its shape."""
    dx, dy = XX + 0.5 - cx, YY + 0.5 - cy
    far, a = steady.hypot(dx, dy), np.degrees(steady.arctan2(dy, dx * side))
    jag = np.array([0, 1, 2, 3, 4, 4, 3, 2, 1, 1, 0, -1, -2, -2, -1, 0, 0, 1])[(YY + 2) % 18]
    here = dx * side > jag - 2
    number = np.round(a / 22.5)
    off = np.abs(a - number * 22.5)
    long = np.where(number % 2 == 0, 1.42, 1.26)
    rays = here & (far >= r) & (far < r * long) & (off * far / 57.3 < 5.4 * (long - far / r) / (long - 1) + 0.3) & (np.abs(a) < 79)
    solid(img, rays, GOLD, 1)
    pixel.paint(img, rays & (off < 1.2) & (far < r * (long - 0.1)), GOLD[1])
    disc = here & (far < r)
    solid(img, disc, GOLD, 2)
    pixel.paint(img, disc & (np.abs(far - r + 3) < 0.6), GOLD[1])
    for k in range(-4, 5):  # studs on the rim
        t = np.radians(k * 22.5 + 11.25)
        x, y = cx + side * steady.cos(t) * (r - 3), cy + steady.sin(t) * (r - 3)
        if abs(k * 22.5 + 11.25) < 90:
            pixel.rect(img, round(x) - 1, round(y) - 1, 2, 2, GOLD[4])
    inner = here & (far < r - 6)
    pixel.paint(img, pixel.grow(inner) & disc, GOLD[0])
    pixel.paint(img, inner, plate[2])
    pixel.paint(img, inner & (dx + dy < -r * 0.45), plate[3])
    pixel.paint(img, inner & (dx + dy > r * 0.62), plate[1])
    crumbs = disc & ~pixel.shift(here, side, 0)
    pixel.paint(img, crumbs, GOLD[4])
    return rays | disc


def needle(img: np.ndarray, cx: float, cy: float) -> None:
    """The Needle: a dial with eight points like the one on a brooch, and a needle of two colors that leans to the right."""
    for k in range(8):
        along, across = turned(cx, cy, k * 45)
        reach = 31 if k % 2 == 0 else 22
        point = (along > 0) & (along < reach) & (np.abs(across) < (5.4 if k % 2 == 0 else 4.2) * (1 - along / reach)) & (XX < cx + 1)
        pixel.paint(img, point, DIAL[1])
        pixel.paint(img, point & (across < 0), GOLD[1])
    far = steady.hypot(XX + 0.5 - cx, YY + 0.5 - cy)
    ticks = (far > 31) & (far < 35) & (XX < cx - 1)
    a = np.degrees(steady.arctan2(YY + 0.5 - cy, XX + 0.5 - cx))
    pixel.paint(img, ticks & (np.abs((a + 5.6) % 11.25 - 5.6) < 1.5), DIAL[0])
    along, across = turned(cx, cy, -58)
    body = np.abs(across) < 7.6 * (1 - np.abs(along) / 45)
    layer = pixel.new(W, H)
    red, blue = ["#5a1a2c", "#a2303a", "#cf4a44", "#ea8064"], ["#1b264e", "#30478a", "#4668b0", "#7da0d8"]
    for mask, ramp in ((body & (along >= 0), red), (body & (along < 0), blue)):
        pixel.paint(layer, mask, ramp[2])
        pixel.paint(layer, mask & (across > 0), ramp[1])
        pixel.paint(layer, mask & (across < -1) & (np.abs(across) > 5.4 * (1 - np.abs(along) / 45)), ramp[3])
    shadow = pixel.shift(body, 3, 3) & ~body
    wash(img, shadow & (far < 44), "#20262e", 0.42)
    pixel.over(img, pixel.outline(layer, {}, GOLD[0]))
    solid(img, far < 5, GOLD, 1)
    pixel.paint(img, far < 1.6, GOLD[4])


def sun_face(img: np.ndarray, cx: float, cy: float) -> None:
    """The Face: a round boss of amber with eight brass points about it, and a calm face that has its eyes closed."""
    layer = pixel.new(W, H)
    for k in (1, 3, 5, 7, 0, 2, 4, 6):
        along, across = turned(cx, cy, k * 45)
        reach, wide = (41, 6.4) if k in (2, 6) else (35, 6.0) if k % 2 == 0 else (30, 4.8)
        point = (along > 8) & (along < reach) & (np.abs(across) < wide * (1 - (along - 8) / (reach - 8)) + 0.4)
        pixel.paint(layer, point, GOLD[2])
        pixel.paint(layer, point & (across > 0), GOLD[1])
        pixel.paint(layer, point & (across < -wide * 0.3), GOLD[3])
    far = steady.hypot((XX + 0.5 - cx) / 0.94, YY + 0.5 - cy)
    solid(layer, far < 21.5, GOLD, 2)
    pixel.paint(layer, far < 18, GOLD[0])
    amber = ["#7a3b17", "#cf7a1f", "#f2a23a", "#ffcf72", "#fff2c4"]
    pixel.paint(layer, far < 17, amber[2])
    lit = (XX - cx) + (YY - cy)
    pixel.paint(layer, (far < 17) & (lit < -9), amber[3])
    pixel.paint(layer, (far < 17) & (lit > 13), amber[1])
    pixel.grid(layer, round(cx) - 11, round(cy) - 9, FACE, {"a": amber[0], "b": amber[1], "c": amber[3], "w": amber[4]})
    shape = layer[..., 3] > 0
    wash(img, pixel.shift(shape, 3, 3) & ~shape, "#20262e", 0.36)
    pixel.over(img, pixel.outline(layer, {}, GOLD[0]))


FACE = """
....w.................
...ww..........c......
..ww...........c......
..w...........cc......
.......bbb..bbb.......
.....bb..b..b..bb.....
..........cc..........
...a...a..cc..a...a...
...aaaaa..cc..aaaaa...
....a.a...cc...a.a....
.........cccb.........
.........bbb..........
......................
.....a..........a.....
......aa......aa......
........aaaaaa........
.........cccc.........
"""


def mural_hand(img: np.ndarray, hx: float, hy: float, k: float, side: int, cuff: list[str]) -> np.ndarray:
    """An open hand with its palm up, the same that offers a light in the cave of Verbena Cay. Returns its shape."""
    def at(x: float, y: float) -> tuple[float, float]:
        return hx + side * x * k, hy + y * k

    arm = [at(-190, 60), at(-110, 24)] + [at(x, y) for x, y in HAND_ARM[1:-1]] + [at(-96, 42), at(-176, 84)]
    mask = pixel.poly(W, H, arm)
    solid(img, mask, CLAY, 3)
    pixel.paint(img, mask & ~pixel.shift(mask, 0, -6) & pixel.shift(mask, 0, -3), mix(CLAY[1], CLAY[2], 0.5))
    pixel.paint(img, mask & ~pixel.shift(mask, 0, 3), CLAY[3])
    pixel.paint(img, mask & ~pixel.shift(mask, 0, 1), CLAY[4])
    for a, b in HAND_LINES:
        line = PAPER.stroke(at(*a), at(*b))
        pixel.paint(img, (line | pixel.shift(line, 0, 1)) & mask, CLAY[0])
        pixel.paint(img, pixel.shift(line, 0, 2) & mask, CLAY[3])
    for x, y in ((38, 0), (36, 9), (35, 17)):  # nails would be below, so only the folds of the fingers
        fold = PAPER.stroke(at(x, y), at(x + 2, y + 4))
        pixel.paint(img, fold & mask, CLAY[1])
    # The cuff, in the color of the order it belongs to.
    px, py = (XX + 0.5 - hx) * side / k, (YY + 0.5 - hy) / k
    lean = px + 0.25 * (py - 18)
    band = mask & (lean > -70) & (lean < -46)
    pixel.paint(img, band, cuff[2])
    pixel.paint(img, band & (py < 13 - (px + 40) * 0.1), cuff[3])
    pixel.paint(img, band & (py > 25 - (px + 40) * 0.1), cuff[1])
    for edge in (-70, -47.5):
        rim = mask & (lean > edge) & (lean < edge + 2.4)
        pixel.paint(img, rim, GOLD[2])
        pixel.paint(img, rim & (py > 20), GOLD[1])
    wave = band & (np.abs(py - 17 + (px + 58) * 0.16 - 3.0 * steady.sin(px * 0.8)) < 0.9) & (lean > -65) & (lean < -49)
    pixel.paint(img, wave, GOLD[3])
    return mask


def signs(img: np.ndarray, x0: int, x1: int, y0: int, y1: int, rng: np.random.Generator) -> None:
    """The stone between the hands. Two lines of pictures: given and awake, taken and asleep."""
    s = [mix(c, "#33404a", 0.14) for c in STONE]
    pixel.rect(img, x0 - 5, y0 - 5, x1 - x0 + 10, y1 - y0 + 10, s[0])
    slab(img, x0 - 4, y0 - 4, x1 - x0 + 8, y1 - y0 + 8, s, 2)
    pixel.rect(img, x0, y0, x1 - x0, y1 - y0, s[1])
    pixel.rect(img, x0 + 1, y0 + 1, x1 - x0 - 1, y1 - y0 - 1, mix(s[2], s[3], 0.35))
    cut, light = s[0], s[4]

    def carve(mask: np.ndarray, color: str = cut) -> None:
        pixel.paint(img, pixel.shift(mask, 1, 1), light)
        pixel.paint(img, mask, color)

    mid = (x0 + x1) // 2
    for row, y in enumerate((y0 + 16, y0 + 68)):
        hx, sx = x0 + 17, x1 - 18
        if row == 0:  # an open hand, and a sun with open eyes and all its rays
            hand = pixel.poly(W, H, [(hx - 7, y - 1), (hx + 7, y - 1), (hx + 6, y + 8), (hx + 3, y + 11), (hx - 4, y + 11), (hx - 7, y + 7)])
            for ax, bx, by in ((-6, -8, -9), (-2, -2, -12), (2, 3, -12), (6, 8, -9)):
                hand |= PAPER.limb_mask([(hx + ax, y + 1), (hx + bx, y + by)], [3.2, 3])
            hand |= PAPER.limb_mask([(hx + 6, y + 6), (hx + 12, y)], [3.4, 3])
            carve(hand)
            far, a = steady.hypot(XX + 0.5 - sx, YY + 0.5 - y), np.degrees(steady.arctan2(YY + 0.5 - y, XX + 0.5 - sx))
            carve((np.abs(far - 6.5) < 1.1) | (far > 9) & (far < 13) & (np.abs((a + 22.5) % 45 - 22.5) < 6.4))
            pixel.paint(img, far < 5.4, AMBER[2])
            pixel.paint(img, (far < 5.4) & (XX + YY < sx + y - 1), AMBER[3])
        else:  # a closed hand, and a sun that has drawn in its rays and shut its eyes
            fist = pixel.poly(W, H, [(hx - 8, y - 6), (hx + 6, y - 6), (hx + 8, y - 2), (hx + 7, y + 6), (hx + 3, y + 11), (hx - 5, y + 11), (hx - 8, y + 5)])
            carve(fist)
            for x in (-5, -1, 3):
                pixel.rect(img, hx + x, y - 5, 1, 7, light)
            pixel.rect(img, hx - 8, y + 3, 12, 1, light)
            far = steady.hypot(XX + 0.5 - sx, YY + 0.5 - y)
            carve(np.abs(far - 8.5) < 1.2)
            pixel.paint(img, far < 7.2, s[1])
            pixel.grid(img, sx - 5, y - 1, "a...a.a...a\n.aaa...aaa.", {"a": cut})
        for line in range(2):  # small strokes, dots and hooks: nobody can read them, and neither can we
            x = x0 + 6
            while x < x1 - 7:
                kind = SCRIPT[int(rng.integers(0, len(SCRIPT)))]
                rows = kind.split("/")
                for dx, dy, color in ((1, 1, light), (0, 0, cut)):
                    for j, text in enumerate(rows):
                        for i, c in enumerate(text):
                            if c == "x":
                                pixel.put(img, x + i + dx, y + 18 + line * 9 + j + dy, color)
                x += len(rows[0]) + 3
    pixel.rect(img, x0 + 6, y0 + 50, x1 - x0 - 12, 1, cut)
    pixel.rect(img, x0 + 6, y0 + 51, x1 - x0 - 12, 1, light)
    pixel.grid(img, mid - 3, y0 + 47, "...c...\n..cwc..\n.cwccc.\n..ccd..\n...d...", {"c": CYAN[2], "w": CYAN[4], "d": CYAN[1]})


SCRIPT = ["..x../.x.x./x...x/.x.x./..x..", "x...x/.x.x./..x../...../..x..", "x.x/.../x.x/.../x.x", "....x/..xx./xx.../..xx./....x", "..x/.x./x../.x./..x", "x....../.x...x./..x.x.x", "x...x/x.x.x/.x.x.", "x./.x/x./.x/x.", "..x../..x../x.x.x/.x.x."]


def sun_key_mural() -> np.ndarray:
    rng = np.random.default_rng(401)
    stone = [mix(c, "#39434a", 0.2) for c in STONE]
    wall = pixel.new(W, H)
    courses(wall, np.ones((H, W), bool), rng, stone, (58, 34), 21, 6, None, 0.06)
    grit = noise(rng, XX / 2.3, YY / 1.9)
    pixel.paint(wall, (grit > 0.66), stone[3])
    pixel.paint(wall, (grit < -0.7), stone[1])
    img = wall.copy()
    # The painted field: blue green, with long lines of waves cut into it that run toward the middle.
    x0, x1, y0, y1 = 70, 570, 14, 206
    field = (XX >= x0) & (XX < x1) & (YY >= y0) & (YY < y1)
    tone = noise(rng, XX / 46.0, YY / 30.0) + 0.4 * noise(rng, XX / 13.0, YY / 9.0)
    patches(img, field, tone, [FIELD[1], FIELD[2], mix(FIELD[2], FIELD[3], 0.5)], [-0.5, 0.35])
    for k in range(9):  # rings that leave from the space between the hands, as from a stone in water
        far = steady.hypot((XX + 0.5 - 320) / 1.25, YY + 0.5 - 74) + 2.0 * steady.sin((XX - 320) / 11.0 + k)
        ring = field & (np.abs(far - 92 - k * 17) < 0.8) & (noise(rng, XX / 21.0 + k * 3, YY / 15.0) > -0.45)
        pixel.paint(img, pixel.shift(ring, 0, 1) & field, FIELD[3])
        pixel.paint(img, ring, FIELD[0])
    # The sea at the foot, in three rows of curling waves.
    for k, (base, color, crest) in enumerate(((172, "#2f7f86", "#8fd0c2"), (182, "#246a78", "#6fb8b4"), (193, "#1c5266", "#4f9ba2"))):
        phase = (XX + k * 13) % 34  # each wave climbs, rolls over into a curl, and starts again
        climb = np.round(12 * (phase / 21.0) * (phase / 21.0) * (phase < 21)).astype(int)
        body = field & ((YY >= base + 1) | (YY >= base + 1 - climb) & (phase < 21))
        pixel.paint(img, body, color)
        pixel.paint(img, body & (YY < base + 3 - climb) & (phase < 21), crest)
        far = steady.hypot(phase - 20.5, (YY - base + 6.5))
        pixel.paint(img, field & (far < 7) & (phase >= 14), color)
        pixel.paint(img, field & (np.abs(far - 5.8) < 1.1) & (phase >= 16) & ((YY < base - 5) | (phase > 20)), crest)
        pixel.paint(img, field & (np.abs(steady.hypot(phase - 21.5, YY - base + 5) - 2.2) < 0.8) & (YY > base - 7), crest)
        pixel.paint(img, field & (YY == base + 1) & (phase >= 21), crest)
    # A border of cut stones and paint around the field.
    for top, tall in ((y0 - 11, 11), (y1, 11)):
        for i, x in enumerate(range(x0 - 12, x1 + 10, 21)):
            slab(img, x, top, 20, tall, stone, 1)
            paint_ = (CLAY[2], GOLD[2], FIELD[3])[i % 3]
            pixel.paint(img, (np.abs(XX - x - 9.5) + np.abs(YY - top - 5.5) * 1.6 < 7) & (YY > top), stone[0])
            pixel.paint(img, (np.abs(XX - x - 9.5) + np.abs(YY - top - 5.5) * 1.6 < 5.6), mix(paint_, stone[2], 0.25))
    for side in (-1, 1):
        x = x0 - 12 if side < 0 else x1
        for y in range(y0, y1, 32):
            slab(img, x, y, 12, 31, stone, 1)
        inlay(img, [(x + 6, y0 + 10), (x + 6, y1 - 12)], CYAN, stone[0])
    # What is painted at the sides: a wheel and ferns on the left, a tower of light and leaves on the right.
    ghost = [mix(c, FIELD[2], 0.42) for c in STONE]
    for cx, cy, r in ((104, 52, 25), (536, 52, 25)):
        far, a = steady.hypot(XX + 0.5 - cx, YY + 0.5 - cy), np.degrees(steady.arctan2(YY + 0.5 - cy, XX + 0.5 - cx))
        rim = (np.abs(far - r + 3) < 2.6) | (np.abs(far - r * 0.42) < 1.6)
        spokes = (far < r - 3) & (far > r * 0.42) & (np.abs(((a + 22.5) % 45 - 22.5) * far / 57.3) < 1.4)
        teeth = (far >= r - 1) & (far < r + 3) & (np.abs((a + 11.25) % 22.5 - 11.25) < 5)
        solid(img, field & ((rim | spokes | teeth) if cx < 320 else (rim | (far < r * 0.3) | teeth | (far > r * 0.55) & (far < r - 8) & (np.abs((a + 15) % 30 - 15) < 6))), ghost)
    paint_leaf = ["#24433a", "#3f6d4c", "#5f8f58", "#8db56c", "#bcd48c"]
    for x, y, size in ((84, 172, 40), (556, 172, 40)):
        fern_bush(img, x, y, size, paint_leaf, rng, 5)
    # The hands and what they hold.
    teal, blue = ["#1b3d33", "#2e6a48", "#46905a", "#7dbb6c"], ["#1b2650", "#31498c", "#4a6cb4", "#7f9fdc"]
    shapes = np.zeros((H, W), bool)
    for side, cx, cuff in ((1, 238, teal), (-1, 402, blue)):
        shade = pixel.new(W, H)
        shape = mural_hand(shade, cx - side * 40, 125, 1.42, side, cuff)
        shape &= field
        shade[~field] = 0
        wash(img, pixel.shift(shape, 4, 4) & ~shape & field, "#142a30", 0.5)
        pixel.over(img, shade)
        shapes |= shape
    for side, cx, plate in ((-1, 238, DIAL), (1, 402, PLATE)):
        probe = pixel.new(W, H)
        shape = half_sun(probe, cx, 65, 40, side, plate)
        wash(img, pixel.shift(shape, 4, 4) & ~shape, "#142a30", 0.45)
        pixel.over(img, probe)
        shapes |= shape
    for y, rows in ((46, "x.xx.x"), (74, "xx.x.x")):  # small signs on the plate, as there are on a shield
        for i, c in enumerate(rows):
            if c == "x":
                a = np.radians((y - 65) * 1.9 + i * 6 - 15)
                x_, y_ = 402 + steady.cos(a) * 29, 65 + steady.sin(a) * 29
                pixel.rect(img, round(x_), round(y_), 2, 1 + i % 2, PLATE[0])
    needle(img, 235, 65)
    sun_face(img, 405, 65)
    signs(img, 288, 352, 24, 128, rng)
    # Years: paint that has come off, and here and there the stone below it. Faces, needle and signs were mended.
    chip = noise(rng, XX / 10.0, YY / 7.0) + 0.55 * noise(rng, XX / 3.6, YY / 2.8)
    keep = (steady.hypot(XX - 405, YY - 65) < 27) | (steady.hypot(XX - 235, YY - 65) < 30) | (np.abs(XX - 320) < 38) & (YY < 134)
    limit = np.where(shapes, 0.98, 0.72) + np.where(keep, 9, 0) - np.where(YY > 176, 0.12, 0)
    gone = field & (chip > limit)
    img[gone] = wall[gone]
    pixel.paint(img, gone & ~pixel.shift(gone, 1, 1), stone[0])
    pixel.paint(img, gone & ~pixel.shift(gone, -1, -1), stone[4])
    thin = field & ~keep & ~gone & (chip > limit - 0.14)
    wash(img, thin, stone[3], 0.42)
    for x, y, steps, way in ((150, 14, 58, 1), (470, 206, 52, -1), (322, 134, 40, 1), (560, 90, 44, 1), (92, 120, 40, 1)):
        for i in range(steps):
            x += int(rng.integers(-1, 2))
            if not keep[min(max(y + i * way, 0), H - 1), min(x, W - 1)]:
                pixel.put(img, x, y + i * way, stone[0])
                pixel.put(img, x + 1, y + i * way, stone[3])
    # Small lights in the stone. Threads run from them to the two halves, and most still glow.
    for side in (-1, 1):
        edge = 320 + side * 37
        for points in ([(edge, 36), (edge + side * 8, 36), (edge + side * 12, 32), (edge + side * 26, 32)], [(edge, 96), (edge + side * 10, 96), (edge + side * 14, 100), (edge + side * 24, 100)]):
            inlay(img, points, CYAN, FIELD[0])
    for x, y in ((150, 26), (182, 40), (168, 100), (204, 20), (490, 26), (458, 40), (472, 100), (436, 20), (128, 92), (512, 92), (276, 20), (364, 20), (276, 116), (364, 116)):
        pixel.paint(img, steady.hypot(XX - x, YY - y) < 3.6, FIELD[0])
        pixel.grid(img, x - 2, y - 2, ".ccc.\ncwwcc\ncwccc\nccccd\n.ccd.", {"c": CYAN[2], "w": CYAN[4], "d": CYAN[1]})
        pixel.paint(img, (steady.hypot(XX - x, YY - y) < 7) & (steady.hypot(XX - x, YY - y) > 4) & ((XX + YY) % 2 == 0) & field, mix(FIELD[2], CYAN[2], 0.45))
    # Light from the upper left, moss and roots that have come in, and the edge of the floor.
    for x, wide in ((60, 70), (190, 26)):
        wash(img, shaft_(x, wide), "#fff0b8", 0.13)
    for x, y, long in ((20, 0, 60), (44, 0, 34), (612, 0, 70), (590, 0, 40), (626, 0, 50), (128, 0, 16), (500, 0, 18)):
        vine(img, x, y, long, FERN, rng)
    mossy(img, ((XX < 58) | (XX > 582) | (YY < 3) | (YY > 217)) & (noise(rng, XX / 11.0, YY / 8.0) > 0.38), rng)
    foliage(img, (YY < 5) & ((XX < 74) | (XX > 566)), rng, JUNGLE, 34, (5, 8))
    for x in range(-8, W, 44):
        slab(img, x, 226, 43, 16, stone, 3)
    for x, y, size in ((14, 240, 34), (52, 246, 24), (628, 240, 34), (590, 246, 24)):
        fern_bush(img, x, y, size, FERN, rng, 9)
    return fit(img)


def shaft_(x: int, wide: int) -> np.ndarray:
    left = x + YY * 0.55
    return (XX >= np.round(left)) & (XX < np.round(left + wide)) & (YY < 226)


# Mount Ignis ---------------------------------------------------------------------------------------

SKY = ["#6d8fc0", "#8aa7cc", "#abbfd2", "#cdd0cd", "#ecd9bd", "#fbdca4", "#ffd58a"]
LATE = "#f7d6a4"


def ignis_smudge() -> np.ndarray:
    rng = np.random.default_rng(411)
    img = pixel.new(W, H)
    horizon = 94
    bands(img, SKY, [0, 20, 38, 54, 68, 80, 88], 0, horizon)
    warm = ["#a896b4", "#cbaeb8", "#eccab4", "#fce3bc", "#fff6dc"]
    for cx, base, w, h in ((96, 60, 170, 46), (252, 44, 120, 26), (470, 34, 130, 26), (590, 66, 150, 44), (196, 80, 90, 14), (330, 74, 74, 10)):
        cumulus(img, rng, cx, base, w, h, warm)
    # The mountain. It is small, it is far away, and it is the only dark thing there.
    mx = 396
    line = ridge([(mx - 20, 94), (mx - 11, 90), (mx - 6, 85), (mx - 3, 83), (mx + 2, 83), (mx + 6, 86), (mx + 12, 90), (mx + 22, 94)], 0.3, rng)
    land = under(line, horizon + 1)
    smoke = ["#6c5a70", "#8a7486", "#a58d98"]
    for i in range(52):  # a thread of smoke that leans with the wind and thins out
        x = mx + 0.012 * i * i + 1.6 * steady.sin(i / 5.0) * min(i / 14.0, 1.4)
        wide = 1 + i // 15
        for k in range(wide):
            if i < 40 or (i + k) % 2 == 0:
                pixel.put(img, int(x) + k, 82 - i, smoke[min(i // 18, 2)] if k < wide - 1 or wide == 1 else smoke[2])
    pixel.paint(img, land, "#5d4a63")
    pixel.paint(img, land & (YY - line[None, :] < 2) & (XX < mx), "#7a6276")
    pixel.paint(img, land & (XX > mx + 3), "#4c3d57")
    pixel.rect(img, mx - 1, 83, 2, 1, "#c8453a")
    pixel.put(img, mx - 1, 83, "#ff8a5c")
    pixel.paint(img, (YY == horizon) & (np.abs(XX - mx) < 27) & (XX % 7 < 5), "#e6c6a4")
    # The sea, with the light of the low sun on the left of the middle.
    sea = ["#d9c7a6", "#8fb0ae", "#5f9aa8", "#43869c"]
    bands(img, sea, [0, 2, 9, 20], horizon, 140)
    for y in range(horizon + 1, 138):
        t = (y - horizon) / 40
        for _ in range(10):
            x, n = int(rng.integers(0, W)), int(rng.integers(3, 7 + int(12 * t)))
            level = sum(y - horizon >= s for s in (0, 2, 9, 20)) - 1
            pixel.rect(img, x, y, n, 1, sea[max(level - 1, 0)] if rng.random() < 0.6 else sea[min(level + 1, 3)])
        for _ in range(5):
            x = int(236 + rng.normal(0, 9 + 34 * t))
            pixel.rect(img, x, y, int(rng.integers(2, 6 + int(9 * t))), 1, "#fff1c4" if rng.random() < 0.5 else "#fbd896")
    # Two small islands, and the ship at anchor off the black beach.
    for points, part in (([(268, 97), (276, 93), (288, 90), (300, 93), (310, 97)], 0.55), ([(520, 98), (540, 91), (566, 86), (590, 90), (616, 98)], 0.5)):
        line = ridge(points, 0.4, rng)
        isle = under(line, 98)
        pixel.paint(img, isle, mix(JUNGLE[2], LATE, part))
        pixel.paint(img, isle & (YY - line[None, :] < 2), mix(JUNGLE[3], LATE, part))
    pixel.grid(img, 300, 105, "....s...s....\n...ss..sss...\n..sss..ssss..\n..sSs.ssSss..\n....m...m....\nh...m...m..hh\n.hhhhhhhhhhh.\n..hhbhbhbhh..\n.w.www.www.w.", {"s": "#fff2d4", "S": "#e2c8a8", "m": "#6b4a4a", "h": "#7a4a3e", "b": "#ffd57c", "w": "#fdf0cc"})
    # The jungle below, ridge after ridge, with mist lying between them.
    haze = [("#e9dcc0", 0.5), ("#dfe0cc", 0.32), (MIST[2], 0.14), (MIST[1], 0.0)]
    hills = ([(0, 112), (90, 104), (160, 116), (230, 124), (330, 127), (430, 122), (500, 110), (580, 100), (639, 104)], [(0, 124), (70, 118), (170, 132), (280, 142), (380, 141), (470, 131), (560, 118), (639, 120)],
             [(0, 142), (110, 146), (220, 158), (330, 163), (430, 156), (540, 144), (639, 138)], [(0, 168), (120, 172), (240, 180), (340, 184), (450, 179), (560, 168), (639, 162)])
    for k, (points, (air, part)) in enumerate(zip(hills, haze)):
        line = ridge(points, 1.6, rng)
        land = under(line, H)
        leaf = [mix(c, air, part) for c in JUNGLE]
        gold = [leaf[0], leaf[1], leaf[2], mix(leaf[3], "#e0b45a", 0.22), mix(leaf[4], "#ffdc86", 0.4)]
        pixel.paint(img, land, leaf[1])
        foliage(img, land & (YY - line[None, :] < 26 + k * 4), rng, gold, 260 - k * 30, (3.0 + k, 5.4 + k * 1.3))
        for x, y, wide, thick, seed in (((160, 128, 190, 6, 2), (420, 130, 230, 7, 5), (600, 122, 130, 5, 1)), ((270, 150, 260, 8, 4), (520, 146, 200, 7, 8), (60, 146, 170, 7, 3)), ((180, 174, 230, 9, 6), (420, 176, 260, 9, 2), (620, 164, 130, 7, 7)), ())[k]:
            bank(img, x, y, wide, thick, (mix(MIST[2], LATE, 0.25), mix(MIST[3], LATE, 0.3)), seed)
    for x, y, tall in ((132, 164, 34), (512, 160, 38), (226, 178, 22), (446, 176, 28)):  # palms that look out over the rest
        leaf = [JUNGLE[0], JUNGLE[1], JUNGLE[3], mix(JUNGLE[4], "#ffdc86", 0.3), "#e4dc94"]
        solid(img, PAPER.limb_mask([(x, y + 14), (x + 2, y - tall * 0.5), (x + 5, y - tall)], [3, 2.4, 2]), BARK)
        for angle in (195, 228, 262, 300, 338, 10, 165):
            blade(img, x + 5, y - tall, angle, 15 if angle not in (262, 300) else 11, 9, 3.6, leaf)
    for x, y in ((258, 62), (268, 57), (282, 66), (442, 58), (452, 63)):
        pixel.grid(img, x, y, "a...a\n.a.a.\n..a..", {"a": "#fff6e2" if x < 300 else "#5b4a66"})
    # The top step, and what stands on it.
    stone = [mix(c, "#f3c98a", part) for c, part in zip(STONE, (0.0, 0.06, 0.14, 0.24, 0.34))]
    for k, (y, tall) in enumerate(((198, 16), (215, 26))):
        for i, x in enumerate(range(-20 - k * 23, W, 57)):
            slab(img, x, y, 55 + i % 2, tall, stone, 6 if k == 0 else 8)
            pixel.rect(img, x, y + (6 if k == 0 else 8), 55, 1, stone[1])
    grain = (YY >= 198) & (noise(rng, XX / 9.0, YY / 2.4) > 0.55)
    wash(img, grain, stone[1], 0.35)
    mossy(img, (YY > 196) & (YY < 208) & (noise(rng, XX / 12.0, YY / 5.0) > 0.4), rng)
    mossy(img, (YY > 213) & (YY < 228) & (noise(rng, XX / 14.0 + 9, YY / 6.0) > 0.46), rng)
    carved_post(img, 118, 206, 34, 74, "sun", stone, rng)
    carved_post(img, 548, 206, 34, 52, "hand", stone, rng)
    trunk(img, 26, 0, 212, 34, [mix(c, "#f3c98a", 0.08) for c in BARK], MOSSY, rng, 1.0, 10)
    foliage(img, YY < 34 - XX * 0.24, rng, JUNGLE, 60, (6, 10))
    foliage(img, (YY < (XX - 520) * 0.24) & (XX > 520), rng, JUNGLE, 44, (6, 10))
    cable(img, (44, 30), (118, 128), 16, 0, 24, FERN)
    cable(img, (548, 152), (646, 40), 22, 0, 24, FERN)
    for x, y, long in ((70, 14, 30), (96, 8, 22), (590, 10, 30), (622, 20, 44)):
        vine(img, x, y, long, FERN, rng)
    for x, y, size in ((150, 210, 18), (176, 209, 11), (516, 210, 18), (484, 209, 10), (580, 212, 26), (616, 216, 30), (76, 214, 26)):
        fern_bush(img, x, y, size, FERN, rng, 7, size > 12)
    for x, y, n, way in ((92, 200, 3, 1), (572, 196, 3, -1), (166, 204, 2, 1)):
        orchid(img, x, y, n, way)
    return fit(img)


SCENES = {"sun_key_mural": sun_key_mural, "ignis_smudge": ignis_smudge}


def main() -> None:
    """Without arguments it draws both. A name draws only that one, while working on it."""
    for name in sys.argv[1:] or SCENES:
        img = SCENES[name]()
        pixel.save(img, f"story/{name}.png")
        print(f"{name}:", len(np.unique(img.reshape(-1, 4), axis=0)), "colors")


if __name__ == "__main__":
    main()
