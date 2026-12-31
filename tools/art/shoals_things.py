"""What stands and lies on the Star Flats: coral heads, a clam with a pearl, egrets asleep on one leg, lanterns on their
poles, stakes with rope, rafts, driftwood, and what people have left out here because it is a good place to sit.
Used by make_tiles_shoals.py. Nothing here is higher than a person.
"""

from __future__ import annotations

from contextlib import contextmanager

import numpy as np

import make_tiles_verbena as cay
import palette
import pixel
import reef_coral as reef
import steady
from rig import Rig
from shipwright import chance, curve, other_ramps
from shoals_sky import NIGHT_WATER
from tiles import T

RAMP, mix = palette.RAMPS, palette.mix
LINE = palette.LINE_OF
MIRROR, SAND, WOOD, ROPE, PEARL, GOLD, PINK, YELLOW, GLOW, VIOLET, CORAL, ROCK, IRON = (RAMP[n] for n in (
    "star_shallow", "star_sand", "star_driftwood", "tarred_rope", "pearl_shell", "star_lantern", "star_sail_pink", "star_sail_yellow",
    "star_glow", "star_violet", "star_coral", "flats_rock", "relay_iron"))
FOUR = range(4)
SHADE = mix(MIRROR[1], MIRROR[2], 0.35)  # what throws a shadow on the white floor under the water


@contextmanager
def pastel():
    """The corals of Crown Reef, grown in warmer and stiller water."""
    was = reef.LAGOON, reef.DEEP_SEA
    reef.LAGOON, reef.DEEP_SEA = [MIRROR[0], MIRROR[1], MIRROR[2], MIRROR[3], MIRROR[4]], RAMP["star_lagoon"]
    try:
        with other_ramps(polyp_gold="star_sail_yellow", polyp_pink="star_coral", polyp_violet="star_violet", polyp_orange="star_sail_pink",
                         polyp_lime="bottle_green", polyp_cream="pearl_shell", polyp_teal="star_lagoon", lantern_blue="star_violet", cyan="star_glow"):
            yield
    finally:
        reef.LAGOON, reef.DEEP_SEA = was


def shaded(img: np.ndarray, cx: float, cy: float, rx: float, ry: float, color: str = SHADE) -> np.ndarray:
    """The shadow of something on the ground below it, behind what is already drawn."""
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    far = ((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / ry) ** 2
    pixel.paint(img, (img[..., 3] == 0) & (far <= 1) & ((far <= 0.7) | ((xx + yy) % 2 == 0)), color)
    return img


def rippled(img: np.ndarray, y: int, x0: int, x1: int, frame: int) -> np.ndarray:
    """The bright ring where something breaks the mirror."""
    reach = (0, 1, 2, 1)[frame]
    for x in range(x0 - reach, x1 + reach):
        if (x * 3 + frame * 2) % 7 < 5:
            pixel.put(img, x, y, MIRROR[4])
    for x in range(x0 + 3 - reach, x1 - 3 + reach):
        if (x * 5 + frame) % 7 < 3:
            pixel.put(img, x, y + 2, MIRROR[3])
    return img


def image_of(img: np.ndarray, foot: int, deep: int, frame: int = 0) -> np.ndarray:
    """What the water shows of something that stands in it, upside down, paler, and shaken by a breath of wind. Row 0 of
    the result is the row below `foot`."""
    w = img.shape[1]
    out = pixel.new(w, (deep + T - 1) // T * T)
    for y in range(deep):
        row = foot - 1 - y
        if row < 0 or (y > 5 and (y + frame) % 7 == 4):
            continue
        dx = (0, 0, 1, 1, 0, -1)[(y // 2 + frame) % 6] if y > 3 else 0
        for x in np.nonzero(img[row, :, 3])[0]:
            at = int(x) + dx
            if 0 <= at < w and (y < deep * 0.55 or (at + y * 2) % 4 < 2):
                pixel.put(out, at, y, mix("#%02x%02x%02x" % tuple(int(v) for v in img[row, x, :3]), MIRROR[1], 0.5 if y < deep * 0.4 else 0.68))
    return out


# Coral -----------------------------------------------------------------------------------------------

def bank(look: int, frame: int) -> np.ndarray:
    """A low bank of coral, knee-high: what the deep channels are lined with."""
    w, h = ((4, 3), (3, 2), (4, 2))[look][0] * T, ((4, 3), (3, 2), (4, 2))[look][1] * T
    lean = (0, 0.6, 1.1, 0.6)[frame]
    foot = h - 5
    if look == 0:
        layers = [reef.branches(w, h, 43, foot - 3, 30, 15, "star_coral", 1, 11), reef.fan(w, h, 18, foot - 2, 27, "star_violet", lean, 1),
                  reef.dome(w, h, 31, foot - 7, 11, 9, "star_sail_yellow", 2), reef.plates(w, h, [(52, foot - 5, 10), (55, foot - 11, 7)], "star_lagoon"),
                  reef.dome(w, h, 9, foot - 3, 6, 4.6, "star_sail_pink", 4)]
    elif look == 1:
        layers = [reef.dome(w, h, 17, foot - 8, 13, 10.5, "star_violet", 3), reef.branches(w, h, 34, foot, 17, 8.5, "pearl_shell", 2, 9),
                  reef.dome(w, h, 41, foot - 2, 5, 3.6, "star_coral", 1)]
    else:
        layers = [reef.plates(w, h, [(17, foot - 5, 14), (22, foot - 12, 9)], "star_sail_pink"), reef.pipes(w, h, [(36, foot - 17, 4), (41, foot - 12, 4), (32, foot - 10, 4)], "star_sail_yellow", foot),
                  reef.dome(w, h, 52, foot - 5, 9, 7, "star_lagoon", 5)]
    img = pixel.new(w, h)
    for one in layers:
        pixel.over(img, one)
    img = reef.tint(img, foot - 4, h - 1, MIRROR[0], 0.5)
    shaded(img, w / 2 + 1, foot + 0.5, w / 2 - 1, 4.2)
    return rippled(img, foot, 4, w - 4, frame)


def tips(img: np.ndarray, frame: int, seed: int) -> np.ndarray:
    """When the core is awake the coral shines as well: points of light on whatever reaches up."""
    out = pixel.new(img.shape[1], img.shape[0])
    solid = img[..., 3] > 0
    edge = solid & ~pixel.shift(solid, 0, 2)
    for y, x in zip(*np.nonzero(edge)):
        a = int(chance(int(x), int(y), seed))
        if a < 84 and y < img.shape[0] - 8:
            step = (frame + a) % 4
            if step < 3:
                pixel.put(out, int(x), int(y), (GLOW[2], GLOW[4], GLOW[3])[step] if a % 2 else (VIOLET[2], VIOLET[4], VIOLET[3])[step])
    return out


def clam(frame: int) -> np.ndarray:
    """As wide as a table, and it holds something round that shines."""
    img = reef.giant_clam(frame)
    for y, x in ((14, 23), (14, 24), (15, 22), (15, 23), (15, 24), (15, 25), (16, 22), (16, 23), (16, 24), (16, 25), (17, 23), (17, 24)):
        pixel.put(img, x, y, PEARL[2] if x < 25 and y < 17 else PEARL[1])
    pixel.put(img, 23, 15, PEARL[4])
    return img


def pearl_light(frame: int) -> np.ndarray:
    img = pixel.new(3 * T, 2 * T)
    c = 23.5, 15.5
    yy, xx = np.mgrid[0:2 * T, 0:3 * T]
    far = (xx - c[0]) ** 2 + (yy - c[1]) ** 2
    pixel.paint(img, far <= 5, PEARL[2])
    pixel.paint(img, far <= 2, PEARL[4])
    r = (4, 5, 6, 5)[frame]
    for dx, dy in ((r, 0), (-r, 0), (0, -r), (r - 1, -r + 1), (-r + 1, -r + 1)):
        pixel.put(img, 23 + dx, 15 + dy, PEARL[3])
        pixel.put(img, 24 + dx, 15 + dy, VIOLET[3])
    return img


STAR_LINES = ((10, 9, 26, 15), (26, 15, 40, 9), (40, 9, 56, 17), (26, 15, 31, 32), (56, 17, 66, 31), (31, 32, 48, 38), (48, 38, 66, 31))


def starfish_sign() -> np.ndarray:
    """Somebody has laid a constellation out of starfish on the sand and drawn the lines with a stick. It is not in any
    book."""
    f = Rig(5 * T, 3 * T)
    img = pixel.new(5 * T, 3 * T)
    line = mix(SAND[1], SAND[0], 0.25)
    for a, b, c, d in STAR_LINES:
        way = f.stroke((a, b), (c, d))
        yy, xx = np.mgrid[0:3 * T, 0:5 * T]
        pixel.paint(img, way & ((xx + yy) % 5 < 4), line)
        pixel.paint(img, pixel.shift(way, 0, 1) & ~way & ((xx + yy) % 5 < 4), SAND[4])
    for i, (x, y) in enumerate(((10, 9), (26, 15), (40, 9), (56, 17), (31, 32), (66, 31), (48, 38))):
        one = reef.starfish(("star_coral", "star_violet", "star_sail_yellow")[i % 3], 3, 3, i % 2 == 1)
        pixel.over(img, one, x - 8, y - 8)
    return img


# Birds -----------------------------------------------------------------------------------------------

ASLEEP = """
................
.....wwww.......
....wwwwww......
...wwkkwwww.....
..yyyswwwwwww...
.yy.sswwwwwwww..
....swwwwwwwwww.
....swwwswwwwwws
....swwwwsswwwws
....sswwwwwsswws
.....sswwwwwwsss
......sswwwwws.s
........ssssss.s
...............s
"""
AWAKE = """
.....www........
..yywwkww.......
.yyy..www.......
.......ww.......
......ww........
.....ww.........
......ww........
......wwwwww....
.......wwwwwww..
.......wwswwwws.
........sswwwwss
.........sssss.s
"""


def egret(awake: bool, frame: int) -> np.ndarray:
    """Three days ago it put its head under its wing and one leg away. It breathes."""
    img = pixel.new(T, 2 * T)
    ink = {"w": PEARL[3], "s": PEARL[1], "k": "#4a4660", "y": YELLOW[2]}
    breath = frame in (1, 2)
    if awake:
        pixel.grid(img, 0, 11, AWAKE, ink)
        legs = ((9, 23), (12, 23))
    else:  # a cushion on a stick
        pixel.grid(img, 0, 4 - breath, ASLEEP, ink)
        legs = ((9, 17 - breath),)
    out = pixel.outline(img, LINE, PEARL[0])
    leg = mix(ROPE[2], YELLOW[1], 0.3)
    for x, y in legs:
        pixel.rect(out, x, y, 1, 30 - y, leg)
        pixel.put(out, x - 1, 24, leg)
    if not awake:
        pixel.rect(out, 10, 18 - breath, 1, 3, leg)  # the other leg, folded under the feathers
        pixel.rect(out, 11, 20 - breath, 2, 1, leg)
    for x in range(5, 15):
        if (x + frame) % 4 < 2:
            pixel.put(out, x, 30, MIRROR[4])
    return out


# Lanterns and the marked way ---------------------------------------------------------------------------

LAMPS = {"gold": GOLD, "pink": [PINK[0], PINK[1], mix(PINK[2], GOLD[2], 0.25), PINK[3], PINK[4]], "violet": VIOLET, "green": RAMP["bottle_green"]}
PAPER = """
...ooo...
..obbbo..
.oabbbao.
oaabbbaao
oacbbbcao
oaabbbaao
oacbbbcao
.oabbbao.
..obbbo..
...ooo...
....t....
...t.t...
"""


def paper_lantern(color: str | None) -> np.ndarray:
    """Nine pixels wide. Without a color it is asleep: grey-pink paper with folds."""
    img = pixel.new(9, 12)
    if color is None:
        pixel.grid(img, 0, 0, PAPER, {"o": WOOD[0], "a": mix(WOOD[2], PINK[1], 0.4), "b": mix(WOOD[3], PINK[2], 0.45), "c": WOOD[1], "t": ROPE[1]})
    else:
        c = LAMPS[color]
        pixel.grid(img, 0, 0, PAPER, {"o": c[1], "a": c[2], "b": c[3], "c": c[1], "t": c[1]})
        pixel.rect(img, 4, 4, 1, 3, c[4])
        pixel.rect(img, 3, 5, 3, 1, c[4])
    return img


def pole(color: str | None = None, bare: bool = False) -> np.ndarray:
    """A crooked driftwood pole with an arm, and a paper lantern on it. When the lanterns are taken in, a hook is left."""
    img = pixel.new(T, 3 * T)
    for y in range(6, 45):
        x = 2 + (1 if 18 < y < 33 else 0)
        pixel.rect(img, x, y, 1, 1, WOOD[4] if y % 9 else WOOD[2])
        pixel.rect(img, x + 1, y, 1, 1, WOOD[2])
        pixel.rect(img, x + 2, y, 1, 1, WOOD[1])
    pixel.rect(img, 1, 8, 12, 1, WOOD[3])
    pixel.rect(img, 1, 9, 12, 1, WOOD[1])
    for x, y in ((5, 13), (6, 12), (7, 11), (8, 10)):  # the brace
        pixel.put(img, x, y, WOOD[2])
    for y in (7, 10):
        pixel.rect(img, 2, y, 3, 1, ROPE[3])
    pixel.put(img, 10, 10, ROPE[2])
    img = pixel.outline(img, LINE, WOOD[0])
    if not bare:
        pixel.over(img, paper_lantern(color), 6, 11)
    for x in range(0, 8):
        if x % 3:
            pixel.put(img, x, 45, MIRROR[4])
    return img


def halo(img: np.ndarray, cx: float, cy: float, r: float, c: list[str]) -> None:
    """The air around a lantern: grains of its color, closer together near the paper."""
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    far = steady.hypot(xx + 0.5 - cx, yy + 0.5 - cy) / r
    pixel.paint(img, (far <= 1) & ((xx % 4 + yy % 4 * 2) % 8 == 0), mix(NIGHT_WATER, c[2], 0.35))
    pixel.paint(img, (far <= 0.84) & (xx % 2 == 0) & (yy % 2 == 0), mix(NIGHT_WATER, c[2], 0.4))
    pixel.paint(img, (far <= 0.62) & ((xx + yy) % 2 == 0), mix(NIGHT_WATER, c[2], 0.5))


def pole_light(color: str, frame: int) -> np.ndarray:
    img = pixel.new(3 * T, 3 * T)
    c = LAMPS[color]
    halo(img, 26.5, 17.5, 12.5 + (frame % 2) * 0.6, c)
    pixel.over(img, paper_lantern(color), 22, 11)
    if frame % 2:
        pixel.rect(img, 25, 15, 3, 3, c[4])
    return img


def stake_and_rope(frame: int, last: bool = False, double: bool = False) -> np.ndarray:
    """Two stakes with a rope between them and a pearl shell on each. Whoever keeps them on the left comes home dry."""
    w = T if last else 3 * T
    img = pixel.new(w, 2 * T)
    for x in ((6,) if last else (6, 38)):
        pixel.rect(img, x, 9, 1, 18, WOOD[3])
        pixel.rect(img, x + 1, 9, 1, 18, WOOD[2])
        pixel.rect(img, x + 2, 9, 1, 18, WOOD[1])
        pixel.rect(img, x, 8, 3, 1, WOOD[4])
    img = pixel.outline(img, LINE, WOOD[0])
    for x in ((6,) if last else (6, 38)):
        pixel.rect(img, x, 12, 3, 1, ROPE[4])
        pixel.rect(img, x, 13, 3, 1, ROPE[2])
        for dx, dy, shade in ((0, 15, 2), (1, 15, 3), (2, 15, 1), (1, 16, 2), (0, 16, 4)):
            pixel.put(img, x + dx, dy, PEARL[shade])
        rippled(img, 27, x - 2, x + 5, frame)
    if not last:
        for x in range(9, 38):
            t = (x - 9) / 28
            y = 13 + round(20 * t * (1 - t) * 1.3)
            pixel.put(img, x, y, ROPE[4] if x % 3 else ROPE[2])
            pixel.put(img, x, y + 1, ROPE[1])
            if double:
                pixel.put(img, x, y + 4, ROPE[4] if (x + 1) % 3 else ROPE[2])
                pixel.put(img, x, y + 5, ROPE[1])
    if double:
        for x in (6, 38):
            pixel.rect(img, x - 1, 17, 5, 1, ROPE[4])
            pixel.rect(img, x - 1, 18, 5, 1, ROPE[1])
    return img


def water_lantern(color: str, frame: int) -> np.ndarray:
    """A paper lantern in a boat of bark, for whoever has not been pulled out yet. The name is on the side that one
    cannot see."""
    img = pixel.new(T, 2 * T)
    c = LAMPS[color]
    dip = (0, 0, 1, 1)[frame]
    halo(img, 8, 12 + dip, 8, c)
    pixel.grid(img, 4, 6 + dip, "..aaaa..\n.abbbba.\n.bbccbb.\n.bbccbb.\n.abccba.\noooooooo\n.oooooo.", {"a": c[2], "b": c[3], "c": c[4], "o": mix(NIGHT_WATER, WOOD[1], 0.35)})
    for k, y in enumerate((15, 17, 20, 23)):
        n = (8, 6, 4, 2)[k] + (frame + k) % 2
        pixel.rect(img, 8 - n // 2 + (0, 0, 1, -1)[(k + frame) % 4], y + dip, n, 1, mix(c[2], NIGHT_WATER, k * 0.16))
    return img


def rope_on_water(frame: int) -> np.ndarray:
    """A line of net floats: blown glass in rope, each as big as a head."""
    img = pixel.new(3 * T, T)
    for i, (x, ramp) in enumerate(((3, "bottle_green"), (18, "bottle_blue"), (33, "bottle_clear"))):
        c = RAMP[ramp]
        y = 3 + (0, 1, 1, 0)[(frame + i) % 4]
        body = pixel.disc(3 * T, T, x + 5, y + 5, 4.6)
        one = pixel.new(3 * T, T)
        pixel.paint(one, body, c[2])
        pixel.paint(one, body & pixel.disc(3 * T, T, x + 4, y + 4, 3.2), mix(c[2], c[3], 0.5))
        pixel.paint(one, body & ~pixel.disc(3 * T, T, x + 4, y + 4, 4.9), c[1])
        for k in range(10):
            pixel.put(one, x + k, y + 5 - abs(k - 5) // 3, ROPE[3])
        pixel.rect(one, x + 4, y + 1, 1, 9, ROPE[3])
        one[~body] = 0
        pixel.put(one, x + 3, y + 2, c[4])
        pixel.put(one, x + 2, y + 3, c[4])
        one = pixel.outline(one, LINE, c[0])
        pixel.over(img, one)
        rippled(img, y + 10, x, x + 10, frame)
        for k in range(5):
            pixel.put(img, x + 11 + k, 10 + (k % 2), ROPE[3])
    return img


# Wood --------------------------------------------------------------------------------------------------

def log(img: np.ndarray, x: int, y: int, long: int, thick: int, tone: float = 0.3) -> None:
    """One trunk that lies from left to right, with its cut end on the right."""
    base = mix(WOOD[2], WOOD[3], tone)
    pixel.rect(img, x, y, long, thick, base)
    pixel.rect(img, x, y, long, 1, WOOD[4])
    pixel.rect(img, x, y + thick - 1, long, 1, WOOD[0])
    if thick > 3:
        pixel.rect(img, x, y + thick - 2, long, 1, WOOD[1])
    for k in range(3):
        at = x + 3 + int(chance(k, y, x + long)) % max(long - 12, 1)
        pixel.rect(img, at, y + 1 + k % max(thick - 3, 1), 6, 1, mix(base, WOOD[1], 0.4))
    pixel.rect(img, x + long - 1, y, 2, thick - 1, WOOD[3])
    pixel.put(img, x + long, y + thick // 2, WOOD[1])


def driftwood(look: int) -> np.ndarray:
    """What is left of a tree that has seen more of the world than most people."""
    f = Rig(3 * T, 2 * T) if look == 0 else Rig(2 * T, T)
    layers = []
    limbs = (([(4, 26), (18, 23), (34, 21), (42, 14)], [7, 6, 4.5, 2.4]), ([(20, 22), (15, 13), (9, 9)], [4, 3, 1.6]), ([(31, 21), (33, 11), (30, 5)], [3.6, 2.6, 1.4]),
             ([(15, 13), (18, 7)], [2.2, 1.2])) if look == 0 else (([(3, 11), (14, 9), (28, 11)], [5, 4.6, 2.4]), ([(18, 9), (23, 3)], [2.6, 1.3]))
    for points, widths in reversed(limbs):
        layers.append(f.limb(points, widths, "star_driftwood"))
    img = pixel.stack(layers, LINE)
    solid = img[..., 3] > 0
    yy, xx = np.mgrid[0:f.h, 0:f.w]
    pixel.paint(img, solid & (chance(xx // 5, yy, 3) < 34) & pixel.shift(solid, 0, -1) & pixel.shift(solid, 0, 1), WOOD[1])
    return shaded(img, f.w / 2 + 2, f.h - 4, f.w / 2 - 3, 3.4, mix(SAND[1], SAND[0], 0.3))


def stranded_raft() -> np.ndarray:
    """The rope gave way long ago. Sand has moved in between the logs, and a flower."""
    img = pixel.new(5 * T, 3 * T)
    for i, (x, y, long, tone) in enumerate(((10, 17, 54, 0.7), (6, 22, 62, 0.3), (12, 27, 50, 0.9), (4, 32, 58, 0.2), (14, 38, 56, 0.5))):
        log(img, x, y, long, 5, tone)
    for x in (20, 52):
        for y in range(16, 43):
            if (y * 3 + x) % 11 < 8:
                pixel.rect(img, x + (y // 9), y, 2, 1, ROPE[2 if y % 3 else 4])
    for y in range(3, 20):  # the stump of a mast with a last piece of its sail
        pixel.rect(img, 36, y, 4, 1, WOOD[2])
        pixel.put(img, 36, y, WOOD[4])
        pixel.put(img, 39, y, WOOD[0])
    for y in range(5, 14):
        n = 16 - abs(y - 7) - (y % 3) * 2
        pixel.rect(img, 40, y, n, 1, PINK[2] if y % 4 else PINK[1])
        pixel.put(img, 40, y, PINK[3])
    img = pixel.outline(img, LINE, WOOD[0])
    yy, xx = np.mgrid[0:3 * T, 0:5 * T]
    low = curve([(0, 46), (8, 41), (22, 43), (40, 39), (56, 42), (72, 36), (80, 45)], 5 * T, 99)
    drift = (yy >= np.round(low)) & (yy < 47) & (xx > 1) & (xx < 78)
    pixel.paint(img, drift, SAND[2])
    pixel.paint(img, drift & (yy == np.round(low)), SAND[4])
    pixel.paint(img, drift & (chance(xx // 3, yy, 8) < 26), mix(SAND[2], SAND[1], 0.5))
    img[(yy == 46) & drift & ((xx * 5) % 7 < 3)] = 0
    for x, y, shade in ((27, 37, "#5fac8a"), (27, 38, "#418a70"), (26, 36, VIOLET[3]), (28, 36, VIOLET[3]), (27, 35, VIOLET[3]), (27, 36, GOLD[2]), (28, 39, "#5fac8a"), (26, 39, "#418a70")):
        pixel.put(img, x, y, shade)
    return img


def sail(f: Rig, points: list, ramp: str, patch: tuple[int, int, str]) -> np.ndarray:
    """Old canvas, bleached by the sun, with a patch from another sail."""
    img = f.cloth(points, ramp, folds=(((points[0][0], points[0][1]), (points[-1][0] + 9, points[-1][1] - 3)),), line=False, lit=1, dark=2)
    x, y, other = patch
    solid = img[..., 3] > 0
    for dy in range(8):
        for dx in range(7):
            if 0 <= y + dy < f.h and solid[y + dy, x + dx]:
                rim = dx in (0, 6) or dy in (0, 7)
                pixel.put(img, x + dx, y + dy, RAMP[other][1] if rim and (dx + dy) % 2 else RAMP[other][2])
    return f.layer(img)


def raft(look: int, frame: int) -> np.ndarray:
    """A raft on its mooring: logs, a mast, a sail in a color that was once pink or yellow, and somebody's hammock."""
    w, h = 5 * T, 5 * T
    dip = (0, 0, 1, 1)[frame]
    f = Rig(w, h)
    hull = pixel.new(w, h)
    for i in range(4):
        log(hull, 7 + (i % 2) * 2, 54 + i * 4, 62 - (i % 2) * 5, 5, (0.7, 0.2, 0.9, 0.4)[(i + look) % 4])
    pixel.rect(hull, 18, 53, 2, 17, ROPE[2])
    pixel.rect(hull, 56, 53, 2, 17, ROPE[2])
    for x in (18, 56):
        for y in range(54, 70, 3):
            pixel.rect(hull, x, y, 2, 1, ROPE[4])
    mast = pixel.new(w, h)
    for y in range(5, 56):
        for dx, shade in enumerate((4, 2, 1)):
            pixel.put(mast, 38 + dx, y, WOOD[shade])
    pixel.rect(mast, 37, 4, 5, 1, WOOD[3])
    ramp, other = (("star_sail_pink", "star_sail_yellow"), ("star_sail_yellow", "star_sail_pink"))[look]
    lean = (0, 1, 1, 0)[frame]
    if look == 0:
        cloth = sail(f, [(37, 8), (36 - lean, 24), (35, 45), (24, 46), (12 - lean, 44), (20 - lean, 28)], ramp, (24, 32, other))
    else:
        cloth = sail(f, [(42, 8), (44 + lean, 24), (44, 46), (56, 47), (69 + lean, 44), (58 + lean, 26)], ramp, (50, 33, other))
    things = pixel.new(w, h)
    side = 48 if look == 0 else 12
    pixel.rect(things, side, 47, 9, 8, WOOD[2])  # a crate that is a table and a chair
    pixel.rect(things, side, 47, 9, 1, WOOD[4])
    pixel.rect(things, side, 50, 9, 1, WOOD[1])
    pixel.rect(things, side + 8, 47, 1, 8, WOOD[1])
    pixel.rect(things, side + 2, 44, 4, 3, PEARL[2])  # and a mug
    pixel.put(things, side + 6, 45, PEARL[1])
    img = pixel.stack([f.layer(hull), f.layer(mast), cloth, f.layer(things)], LINE)
    img = pixel.move(img, 0, dip)
    # The boom's rope to the stern.
    a, b = ((13, 45), (9, 54)) if look == 0 else ((69, 45), (70, 54))
    pixel.paint(img, f.stroke((a[0], a[1] + dip), (b[0], b[1] + dip)), ROPE[3])
    pic = image_of(img, 71 + dip, 9, frame)
    under = pixel.new(w, h)
    pixel.over(under, pic, 0, 70 + dip)
    pixel.over(under, img)
    return rippled(under, 71 + dip, 6, 72, frame)


def raft_lamp(look: int, frame: int) -> np.ndarray:
    """The lantern in the top of a raft's mast, and what the water makes of it."""
    img = pixel.new(5 * T, 5 * T)
    y = 3 + (0, 0, 1, 1)[frame]
    x = 44 if look == 0 else 28
    color = ("gold", "violet")[look]
    halo(img, x + 4.5, y + 6.5, 12.5, LAMPS[color])
    pixel.rect(img, min(x + 4, 40), y - 1, abs(x + 4 - 39), 1, ROPE[1])
    pixel.over(img, paper_lantern(color), x, y)
    for k, at in enumerate((74, 77, 79)):
        n = 7 - k * 2 + (frame + k) % 2
        pixel.rect(img, x + 4 - n // 2, at, n, 1, LAMPS[color][2])
    return img


def raft_house(lit: bool, frame: int, only: bool = False) -> np.ndarray:
    """An outer raft of Driftlight: a cabin no bigger than a bed, a sail for a roof, a washing line and a lamp."""
    w, h = 6 * T, 5 * T
    dip = (0, 1, 1, 0)[frame]
    f = Rig(w, h)
    glow = pixel.new(w, h)
    hull = pixel.new(w, h)
    for i in range(4):
        log(hull, 6 + (i % 2) * 2, 55 + i * 4, 82 - (i % 2) * 4, 5, (0.4, 0.8, 0.2, 0.6)[i])
    for x in (16, 48, 78):
        for y in range(55, 71):
            pixel.rect(hull, x, y, 2, 1, ROPE[4 if y % 3 == 0 else 2])
    cabin = pixel.new(w, h)
    for k in range(7):
        pixel.rect(cabin, 18 + k * 6, 31, 6, 26, mix(WOOD[2], RAMP["star_lagoon"][3], 0.35 if k % 3 == 1 else 0.12 * (k % 2)))
        pixel.rect(cabin, 18 + k * 6, 31, 1, 26, WOOD[3])
        pixel.rect(cabin, 23 + k * 6, 31, 1, 26, WOOD[1])
    pixel.rect(cabin, 18, 31, 42, 2, WOOD[1])
    pixel.rect(cabin, 24, 40, 9, 17, WOOD[1])  # the door, half open
    pixel.rect(cabin, 25, 41, 7, 16, RAMP["indoor_dark"][2])
    pixel.rect(cabin, 42, 39, 11, 9, WOOD[4])
    pixel.rect(cabin, 43, 40, 9, 7, RAMP["indoor_dark"][2])
    for part in ((cabin, glow) if lit else ()):
        pixel.rect(part, 43, 40, 9, 7, GOLD[2])
        pixel.rect(part, 44, 41, 4, 3, GOLD[3])
        pixel.rect(part, 47, 40, 1, 7, GOLD[1])
        pixel.rect(part, 43, 43, 9, 1, GOLD[1])
        pixel.rect(part, 25, 44, 3, 13, GOLD[1])
        pixel.rect(part, 25, 46, 2, 11, GOLD[2])
    roof = sail(f, [(10, 33), (24, 13), (39, 9), (56, 14), (69, 33), (58, 30), (48, 34), (39, 30), (28, 34), (20, 30)], "star_sail_yellow", (46, 17, "star_sail_pink"))
    pole_ = pixel.new(w, h)
    for y in range(14, 56):
        for dx, shade in enumerate((4, 2, 1)):
            pixel.put(pole_, 84 + dx, y, WOOD[shade])
    img = pixel.stack([f.layer(hull), f.layer(cabin), roof, f.layer(pole_)], LINE)
    for i, (x, color, long) in enumerate(((66, "star_sail_pink", 8), (71, "star_violet", 6), (76, "pearl_shell", 9))):  # small clothes
        sway = (0, 1, 0, 0)[(frame + i) % 4]
        for y in range(long):
            pixel.rect(img, x + (sway if y > 3 else 0), 27 + i + y, 4, 1, RAMP[color][2])
            pixel.put(img, x + (sway if y > 3 else 0), 27 + i + y, RAMP[color][3])
    pixel.paint(img, f.stroke((64, 25), (84, 29)), ROPE[4])
    lamp = paper_lantern("gold" if lit else None)
    pixel.over(img, lamp, 84, 16)
    if lit:
        pixel.over(glow, lamp, 84, 16)
    img = pixel.move(img, 0, dip)
    if only:
        glow = pixel.move(glow, 0, dip)
        for y in range(74, 80, 2):
            n = 7 - (y - 74) // 2 * 2 + (frame + y) % 2
            pixel.rect(glow, 88 - n // 2, y, n, 1, GOLD[2])
            pixel.rect(glow, 47 - n // 2, y, n, 1, GOLD[1])
        return glow
    under = pixel.new(w, h)
    pixel.over(under, image_of(img, 72 + dip, 8, frame), 0, 71 + dip)
    pixel.over(under, img)
    return rippled(under, 72 + dip, 5, 90, frame)


# What people have left out here --------------------------------------------------------------------------

def tea_table(frame: int) -> np.ndarray:
    """A table, a cloth, two chairs and a pot, ankle-deep in the sea. Somebody comes here every evening."""
    w, h = 4 * T, 3 * T
    f = Rig(w, h)
    layers = []
    for x, flip in ((4, False), (47, True)):
        chair = pixel.new(w, h)
        back = x if not flip else x + 10
        pixel.rect(chair, back, 12, 3, 28, WOOD[2])
        pixel.rect(chair, back, 12, 1, 28, WOOD[4])
        pixel.rect(chair, x, 26, 13, 4, WOOD[3])
        pixel.rect(chair, x, 29, 13, 1, WOOD[1])
        pixel.rect(chair, x if flip else x + 10, 30, 3, 11, WOOD[1])
        for y in (15, 20):
            pixel.rect(chair, back - (0 if not flip else 5), y, 8, 2, WOOD[2])
            pixel.rect(chair, back - (0 if not flip else 5), y, 8, 1, WOOD[4])
        layers.append(f.layer(chair))
    table = pixel.new(w, h)
    pixel.rect(table, 30, 26, 4, 15, WOOD[2])
    pixel.rect(table, 30, 26, 1, 15, WOOD[4])
    pixel.rect(table, 33, 26, 1, 15, WOOD[0])
    layers.append(f.layer(table))
    cloth = pixel.new(w, h)
    top = pixel.shape(w, h, lambda d, s: d.ellipse([17 * s, 18 * s, 47 * s, 28 * s], fill=255))
    skirt = (pixel.shift(top, 0, 2) | pixel.shift(top, 0, 4) | pixel.shift(top, 0, 6)) & ~top
    yy, xx = np.mgrid[0:h, 0:w]
    hem = yy < 30 + np.abs((xx % 8) - 4) // 2
    pixel.paint(cloth, skirt & hem, PINK[3])
    pixel.paint(cloth, skirt & hem & (xx % 8 < 2), PINK[1])
    pixel.paint(cloth, skirt & hem & (xx % 8 == 4), PINK[4])
    pixel.paint(cloth, top, PEARL[3])
    pixel.paint(cloth, top & ((xx + yy) % 6 == 0), PINK[3])
    layers.append(f.layer(cloth))
    pot = "...cc....\n..cccc..c\nc.bbbb.c.\ncbbwbbbc.\n.bbbbbb..\n..aaaa..."
    layers.append(f.grid(pot, {"a": RAMP["star_lagoon"][1], "b": RAMP["star_lagoon"][2], "c": RAMP["star_lagoon"][1], "w": RAMP["star_lagoon"][4]}, 27, 15))
    cup = "bbbb.\nwwwwc\nwwwwc\n.cc.."
    for x, y in ((20, 20), (40, 20)):
        layers.append(f.grid(cup, {"w": VIOLET[3], "c": VIOLET[1], "b": VIOLET[0]}, x, y, False))
    img = pixel.stack(layers, LINE)
    for i in range(3):  # the pot is warm
        y = 12 - i * 3 - frame % 2
        pixel.put(img, 33 + (0, 1, 0, -1)[(i + frame) % 4], y, PEARL[4])
    img = reef.tint(img, 38, 42, MIRROR[0], 0.45)
    shaded(img, 32, 41, 27, 4)
    for a, b in ((3, 18), (26, 38), (46, 61)):
        rippled(img, 41, a, b, frame)
    return img


def towel_post(frame: int) -> np.ndarray:
    """A box on a post, for whoever has just been pulled out of the water: towels, a kettle, two mugs. The sign shows a
    hand that reaches down to the waves."""
    w, h = 2 * T, 3 * T
    f = Rig(w, h)
    post = pixel.new(w, h)
    pixel.rect(post, 14, 24, 4, 20, WOOD[2])
    pixel.rect(post, 14, 24, 1, 20, WOOD[4])
    pixel.rect(post, 17, 24, 1, 20, WOOD[0])
    box = pixel.new(w, h)
    pixel.rect(box, 4, 12, 24, 16, WOOD[2])
    pixel.rect(box, 4, 12, 24, 1, WOOD[4])
    pixel.rect(box, 4, 27, 24, 1, WOOD[1])
    pixel.rect(box, 6, 14, 20, 12, RAMP["indoor_dark"][3])
    for y, ramp in ((23, "star_sail_pink"), (20, "star_sail_yellow"), (17, "pearl_shell")):
        pixel.rect(box, 7, y, 9, 3, RAMP[ramp][2])
        pixel.rect(box, 7, y, 9, 1, RAMP[ramp][3])
        pixel.rect(box, 7, y + 2, 9, 1, RAMP[ramp][1])
    pixel.grid(box, 17, 17, "..aa...\n.a..a..\n.bbbb..\nbbbbbbb\nbbwbbb.\n.bbbb..\n.cccc..", {"a": IRON[1], "b": IRON[2], "c": IRON[1], "w": IRON[4]})
    pixel.rect(box, 18, 24, 3, 2, PEARL[3])
    pixel.rect(box, 22, 24, 3, 2, PINK[3])
    roof = f.cloth([(1, 13), (6, 4), (25, 4), (31, 13), (24, 11), (16, 14), (8, 11)], "star_sail_pink")
    sign = pixel.new(w, h)
    pixel.rect(sign, 7, 30, 18, 9, WOOD[3])
    pixel.rect(sign, 7, 30, 18, 1, WOOD[4])
    pixel.rect(sign, 7, 38, 18, 1, WOOD[1])
    pixel.grid(sign, 9, 31, "...bb.bb.b....\n....bbbbbb....\n.....bbbb.....\n......bb......\naa..aa..aa..aa\n..aa..aa..aa..", {"a": RAMP["star_lagoon"][1], "b": CORAL[1]})
    img = pixel.stack([f.layer(post), f.layer(box), roof, f.layer(sign)], LINE)
    shaded(img, 16, 44, 9, 2.6)
    return rippled(img, 44, 10, 22, frame)


def swing(frame: int) -> np.ndarray:
    """Two poles, a beam and a board on ropes. Whoever swings high enough sees the stars above and below."""
    w, h = 4 * T, 3 * T + T
    f = Rig(w, h)
    frame_ = pixel.new(w, h)
    for x in (6, 54):
        pixel.rect(frame_, x, 9, 4, 50, WOOD[2])
        pixel.rect(frame_, x, 9, 1, 50, WOOD[4])
        pixel.rect(frame_, x + 3, 9, 1, 50, WOOD[1])
    pixel.rect(frame_, 2, 8, 60, 4, WOOD[3])
    pixel.rect(frame_, 2, 8, 60, 1, WOOD[4])
    pixel.rect(frame_, 2, 11, 60, 1, WOOD[1])
    img = f.layer(frame_)
    img = pixel.stack([img], LINE)
    dx = (-2, 0, 2, 0)[frame]
    for x in (23, 40):
        pixel.paint(img, f.stroke((x, 12), (x + dx, 46)), ROPE[3])
        pixel.rect(img, x - 1, 7, 3, 5, ROPE[2])
        pixel.rect(img, x - 1, 8, 3, 1, ROPE[4])
    seat = pixel.new(w, h)
    pixel.rect(seat, 20 + dx, 46, 24, 4, PINK[2])
    pixel.rect(seat, 20 + dx, 46, 24, 1, PINK[4])
    pixel.rect(seat, 20 + dx, 49, 24, 1, PINK[1])
    pixel.over(img, pixel.outline(seat, LINE, PINK[0]))
    for a in (6, 54):
        shaded(img, a + 3, 59, 6, 2.2)
        rippled(img, 59, a - 2, a + 6, frame)
    for x in range(22, 43):
        if (x + frame) % 3:
            pixel.put(img, x + dx, 58, SHADE)
    return img


def lost_lantern() -> np.ndarray:
    """Last year's paper, washed up. The name on it has run, but somebody could still read it with a finger."""
    img = pixel.new(2 * T, T)
    c = [WOOD[0], mix(PINK[1], WOOD[2], 0.5), PINK[3], PEARL[3]]
    pixel.grid(img, 6, 3, "...oooooooo....\n.oobbbbbbbboo..\nobbabbabbabbao.\nobbabbabkabbabo\nobbabkabbkbbabo\nobbabbabbabbao.\n.ooaaaaaaaaoo..\n...oooooooo....",
               {"o": c[0], "a": c[1], "b": c[2], "k": VIOLET[1]})
    return shaded(img, 14, 12, 9, 2.4, SAND[1])


# The low arch of the grotto --------------------------------------------------------------------------------

ARCH_TOP = [(0, 60), (5, 44), (14, 34), (26, 27), (38, 15), (52, 9), (66, 7), (80, 10), (92, 18), (104, 25), (116, 36), (124, 48), (128, 60)]


def smooth_rock(w: int, h: int, top: list, foot: int, ramp: list[str], seed: int) -> np.ndarray:
    """Coral that the tide has rubbed for ten thousand years: folds that run down from the crown like cloth."""
    yy, xx = np.mgrid[0:h, 0:w]
    line = curve(top, w, 999)
    body = (yy >= np.round(line)) & (yy < foot)
    down = (yy - line) / np.maximum(foot - line, 1)
    lean = (xx + 0.5 - w / 2) * (1 - down * 0.35)  # folds spread toward the foot
    wave = steady.sin(yy * 0.13 + seed) * 1.6
    u = (lean + wave) / 11.0 + 20
    part = u - np.floor(u)
    img = pixel.new(w, h)
    pixel.paint(img, body, ramp[2])
    pixel.paint(img, body & (part < 0.5), mix(ramp[2], ramp[3], 0.55))
    pixel.paint(img, body & (part < 0.16), ramp[3])
    pixel.paint(img, body & (part > 0.74), mix(ramp[1], ramp[2], 0.5))
    pixel.paint(img, body & (part > 0.9), ramp[1])
    side = (xx + 0.5 - w / 2) / (w / 2)
    dark = body & (side > 0.45) & (part > 0.5)
    pixel.paint(img, dark, ramp[1])
    crown = body & (yy < line + 9 - np.abs(side) * 3 + part * 3)
    pixel.paint(img, crown, ramp[3])
    pixel.paint(img, body & (yy < line + 3) & (side < 0.5), ramp[4])
    pixel.paint(img, body & (yy > foot - 7) & ((xx + yy) % 3 > 0), ramp[1])
    pixel.paint(img, body & (yy > foot - 4), mix(ramp[1], ramp[0], 0.5))
    shine = body & (part > 0.2) & (part < 0.34) & (chance(np.floor(u).astype(int), yy // 9, seed) < 90) & (down > 0.2) & (down < 0.8)
    pixel.paint(img, shine, ramp[4])
    return img


def arch(is_open: bool, frame: int) -> np.ndarray:
    """A low back of coral in the shallows. At a spring tide there is a way in, and light comes out of it."""
    w, h = 8 * T, 4 * T
    foot = 58
    rock = smooth_rock(w, h, ARCH_TOP, foot, ROCK, 2)
    yy, xx = np.mgrid[0:h, 0:w]
    if is_open:
        x = np.abs(xx + 0.5 - 64)
        hole = (yy < foot) & ((x <= 15) & (yy >= 38) | (x * x + (yy + 0.5 - 38) ** 2 <= 15.2 ** 2))
        lip = (yy < foot) & ((x <= 18.5) & (yy >= 37) | (x * x + (yy + 0.5 - 37) ** 2 <= 18.5 ** 2)) & ~hole
        pixel.paint(rock, lip, ROCK[3])
        pixel.paint(rock, lip & (xx < 64) & ((yy + xx) % 5 > 0), ROCK[4])
        pixel.paint(rock, lip & (xx > 74), ROCK[1])
        pixel.paint(rock, hole, RAMP["grotto_top"][1])
        pixel.paint(rock, hole & (yy > 46), RAMP["grotto_pool"][1])
        pixel.paint(rock, hole & (yy > 52), RAMP["grotto_pool"][2])
        pixel.paint(rock, hole & (yy > 53) & ((xx + frame * 2 + yy * 3) % 6 < 2), RAMP["grotto_pool"][3])
    out = pixel.outline(rock, LINE, ROCK[0])
    for cx, cy, r, kind, ramp in ((22, 41, 4.4, "brain", "star_sail_yellow"), (98, 36, 4.0, "horn", "star_coral"), (112, 50, 3.6, "table", "star_violet"), (12, 53, 3.2, "tube", "star_coral")):
        reef.colony(out, cx, cy, r, kind, ramp, False)
    shaded(out, 65, 59, 62, 4)
    if is_open:
        for y in range(foot, 64):
            pixel.rect(out, 50, y, 28, 1, RAMP["grotto_pool"][3] if y < 60 else mix(MIRROR[1], MIRROR[2], 0.4))
    return rippled(out, 59, 3, 125, frame * 2)


def arch_sand() -> np.ndarray:
    """What closes the arch before the lowest tide has been there: the same rock and a bank of sand."""
    w, h = 4 * T, 3 * T
    whole = arch(False, 0)
    img = whole[16:64, 32:96].copy()
    yy, xx = np.mgrid[0:h, 0:w]
    line = curve([(0, 47), (8, 43), (20, 39), (34, 37), (46, 40), (56, 43), (64, 47)], w, 99)
    heap = yy >= np.round(line)
    pixel.paint(img, heap, SAND[2])
    pixel.paint(img, heap & (yy == np.round(line)), SAND[4])
    pixel.paint(img, heap & (chance(xx // 4, yy, 5) < 30) & (yy > line + 1), mix(SAND[2], SAND[1], 0.5))
    pixel.paint(img, heap & (yy > 45), mix(SAND[1], MIRROR[2], 0.3))
    x = np.abs(xx + 0.5 - 32)
    inside = ((x <= 20) & (yy >= 20)) | (x * x + (yy + 0.5 - 21) ** 2 <= 20.5 ** 2)
    img[~(inside | heap)] = 0
    return img


def arch_light(frame: int) -> np.ndarray:
    """Every color there is, from somewhere deep inside."""
    img = pixel.new(8 * T, 5 * T)
    colors = [RAMP[name] for name in ("bottle_green", "bottle_amber", "bottle_rose", "bottle_blue", "bottle_violet")]
    for i in range(15):
        a, b = int(chance(i, 3, 51)), int(chance(i, 5, 52))
        c = colors[i % 5]
        x, y = 52 + a % 24, 32 + b % 22
        if (i + frame) % 4 < 3:
            pixel.rect(img, x, y, 2 + (i + frame) % 2, 1, c[2])
        if (i + frame) % 4 == 1:
            pixel.put(img, x, y, c[4])
    for i in range(20):
        a, b = int(chance(i, 7, 53)), int(chance(i, 9, 54))
        y = 63 + b % 15
        x = 64 + (a % 26 - 13) * (80 - y) // 17
        step = (i + frame) % 4
        if step < 3:
            c = colors[i % 5]
            pixel.rect(img, x - 1, y, 3 + step, 1, c[2])
            if step == 1:
                pixel.rect(img, x, y, 2, 1, c[4])
    return img


def far_wash(frame: int) -> np.ndarray:
    """A lap of light along the end of a pier or the foot of something broad."""
    img = pixel.new(3 * T, T)
    rippled(img, 3, 3, 45, frame)
    return img


def add_to(page) -> None:
    with pastel():
        for i, kind in enumerate(reef.SMALL):
            page.thing("coral" + ("_" + "abcdefgh"[i] if i else ""), [[reef.small(kind, f) for f in FOUR]])
        for i, letter in enumerate(("", "_b", "_c")):
            looks = [bank(i, f) for f in FOUR]
            page.thing("coral_bank" + letter, [looks])
            page.light("coral_bank%s_light" % letter, [[tips(looks[0], f, i + 60) for f in FOUR]])
        page.thing("giant_clam", [[clam(f) for f in FOUR]])
        page.thing("starfish_sign", starfish_sign())
        for name, ramp, flip in (("starfish", "star_coral", False), ("starfish_b", "star_violet", True), ("starfish_c", "star_sail_yellow", False)):
            page.thing(name, reef.starfish(ramp, 3, 4, flip))
        page.thing("shells", reef.shells())
        for i, letter in enumerate(("", "_b")):
            page.thing("sunken_stones" + letter, reef.sunken_stones(i))
        page.thing("coral_arch", [[arch(True, f) for f in range(2)]])
        page.thing("grotto_sand", arch_sand())
    page.light("coral_arch_light", [[arch_light(f)[:, 32:96] for f in FOUR]])
    page.light("pearl_light", [[pearl_light(f) for f in FOUR]])
    page.thing("egret", [[egret(False, f) for f in FOUR], [egret(True, f) for f in FOUR]], ["asleep", "awake"])
    page.thing("lantern_pole", [[pole(None)], [pole("gold")], [pole("pink")], [pole("violet")], [pole("green")], [pole(None, True)]], ["dark", "gold", "pink", "violet", "green", "bare"])
    page.light("water_lantern", [[water_lantern(color, f) for f in FOUR] for color in LAMPS], list(LAMPS))
    page.light("lantern_light", [[pole_light(color, f) for f in FOUR] for color in LAMPS], list(LAMPS))
    page.thing("way_rope", [[stake_and_rope(f, False, two) for f in FOUR] for two in (False, True)], ["single", "double"])
    page.thing("way_stake", [[stake_and_rope(f, True) for f in FOUR]])
    page.thing("net_floats", [[rope_on_water(f) for f in FOUR]])
    page.thing("driftwood", driftwood(0))
    page.thing("driftwood_b", driftwood(1))
    page.thing("stranded_raft", stranded_raft())
    page.thing("raft_pink", [[raft(0, f) for f in range(3)]])
    page.thing("raft_yellow", [[raft(1, f) for f in range(3)]])
    for i, name in enumerate(("raft_pink", "raft_yellow")):
        page.light(name + "_light", [[raft_lamp(i, f) for f in range(3)]])
    page.thing("raft_house", [[raft_house(False, f) for f in range(2)], [raft_house(True, f) for f in range(2)]], ["dark", "lit"])
    page.light("raft_house_light", [[raft_house(True, f, True) for f in range(2)]])
    page.thing("tea_table", [[tea_table(f) for f in FOUR]])
    page.thing("towel_post", [[towel_post(f) for f in FOUR]])
    page.thing("swing", [[swing(f) for f in FOUR]])
    page.thing("lost_lantern", lost_lantern())
    page.thing("chest", [[cay.chest(cay.CHEST_CLOSED)], [cay.chest(cay.CHEST_OPEN)]], ["closed", "open"])
