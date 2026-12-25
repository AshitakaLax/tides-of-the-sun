"""The Windrunner in her berth, seen from the side with her bow to the left: under canvas, and later with
plain sails or one of the four colors Mags sells.

She is a brigantine that was a wreck once, so no two planks match. Amidships sits the strange old paddle
engine: a wheel in a painted box, a brass boiler with a window, and a row of pipes like an organ's.
Frames: she rocks by one pixel, her pennants blow, the water moves. `windrunner_lights` has the same size
and frames, and holds what shines at night.
"""

from __future__ import annotations

import json
import math

import numpy as np

import pixel
import steady
from houses import blend
from rig import Point
from shipwright import GULL_CALL, GULL_STAND, RAMP, Yard, chance, curve, gull

W, H = 192, 144
WATER = 135  # the row where the sea begins
ROCK = (0, 1, 1, 0)
SAILS = {"plain": "sailcloth", "orange": "amber", "blue": "blue", "green": "leaf", "violet": "violet"}
SHEER: list[Point] = [(21, 88), (40, 94), (68, 99), (100, 101), (134, 99), (160, 95), (178, 91)]
BELLY: list[Point] = [(21, 90), (25, 101), (32, 115), (42, 128), (54, 143), (158, 143), (168, 131), (175, 111), (178, 93)]
WHEEL: Point = (97, 119)
FORE, MAIN = 62, 126  # the masts
CORD = "#5b514b"


def paint_over(layer: np.ndarray, where: np.ndarray, ramp: list[str], worn: int = 236) -> None:
    """Paint on planks: the seams stay to be seen, and some of the paint is gone."""
    solid = where & (layer[..., 3] == 255)
    yy, xx = np.mgrid[0:H, 0:W]
    keep = chance(xx // 3, yy // 2, 31) < worn
    light = layer[..., :3].astype(int).sum(axis=2)
    for low, high, shade in ((0, 255, ramp[0]), (255, 370, ramp[1]), (370, 480, ramp[2]), (480, 800, ramp[3])):
        pixel.paint(layer, solid & keep & (light >= low) & (light < high), shade)


def cord(a: Point, b: Point, shade: str = CORD, sag: float = 0.0) -> np.ndarray:
    """A thin rope of the rigging."""
    img = pixel.new(W, H)
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1))
    for i in range(n + 1):
        t = i / n
        pixel.put(img, round(a[0] + (b[0] - a[0]) * t), round(a[1] + (b[1] - a[1]) * t + 4 * sag * t * (1 - t)), shade)
    return img


# The hull ------------------------------------------------------------------------------------------

def hull(f: Yard) -> list[np.ndarray]:
    a = np.round(curve(SHEER, W, H * 9))
    side = f.hull_side(SHEER, BELLY, 8, "wood", 5, line=False, wear=54)
    down = f.yy - a
    solid = side[..., 3] == 255
    paint_over(side, (down >= 4) & (down < 17), RAMP["teal"], 240)
    paint_over(side, down < 4, RAMP["cream"], 244)
    pixel.paint(side, solid & (down == 4), RAMP["teal"][0])
    paint_over(side, (down >= 17) & (down < 19), RAMP["cream"], 226)
    pixel.paint(side, solid & (down == 19), RAMP["wood"][0])
    # Copper plates where the sea reaches her.
    plate = solid & (f.yy >= WATER - 8)
    v = RAMP["verdigris"]
    pixel.paint(side, plate, v[2])
    pixel.paint(side, plate & (chance(f.xx // 9, (f.yy - WATER) // 4, 8) < 90), blend(v[2], v[1], 0.5))
    pixel.paint(side, plate & (chance(f.xx // 9, (f.yy - WATER) // 4, 9) < 34), RAMP["rusty"][3])
    pixel.paint(side, plate & ((f.xx + 4 * ((f.yy - WATER) // 4 % 2)) % 9 == 0), v[1])
    pixel.paint(side, plate & ((f.yy - WATER) % 4 == 0), v[1])
    pixel.paint(side, plate & (f.yy == WATER - 8), v[3])
    out = [
        f.cloth([(174, 98), (179, 97), (180, 112), (183, 126), (182, 143), (166, 143)], "wood", folds=[((178, 112), (174, 143))]),  # rudder
        f.layer(side),
        f.beam([(20, 88), (24, 101), (31, 115), (41, 128), (53, 143)], 4, "wood"),  # stem
    ]
    # The cabin in the raised stern, with three windows.
    raised = pixel.poly(W, H, [(137, 86), (181, 78), (179, 93), (158, 97), (137, 101)])
    cabin = pixel.new(W, H)
    cream = RAMP["cream"]
    pixel.paint(cabin, raised, cream[2])
    pixel.paint(cabin, raised & (f.xx > 168), blend(cream[2], cream[1], 0.5))
    pixel.paint(cabin, raised & ((f.yy + (f.xx - 137) // 6) % 4 == 0), blend(cream[2], cream[1], 0.6))
    out.append(f.layer(cabin))
    for x, y in ((143, 89), (154, 87), (165, 85)):
        out.append(f.window(x, y, 7, 7, frame="wood"))
        for px in range(x + 1, x + 6):
            for py in range(y + 1, y + 6):
                if px != x + 3:
                    pixel.put(f.glow, px, py, RAMP["amber"][4 if px + py == x + y + 4 else 3])
    # Boards from other ships, nailed on over the years.
    out += [f.patch(48, 121, 15, 5, "driftwood"), f.patch(136, 119, 19, 5, "cream"), f.patch(148, 124, 12, 5, "rusty"),
            f.patch(66, 106, 9, 7, "wood"), f.patch(55, 113, 7, 5, "coral_gold")]
    for x, y in ((40, 105), (54, 108), (134, 110), (150, 108), (165, 104)):
        out.append(f.porthole(x, y, 3.8, "brass"))
    b = RAMP["brass"]
    out += [f.beam([(19, 87), (40, 93), (68, 98), (100, 100), (138, 98)], 3, "wood"), f.beam([(136, 85.4), (160, 81), (183, 76.6)], 3.4, "wood"),
            f.limb([(137, 100), (137, 85)], [3, 3], "wood"),
            f.grid(".bBB..\nbB..B.\nbB.bB.\n.bB...\n..bBB.\n...bBB\n....bb", {"b": b[2], "B": b[3]}, 16, 87),
            f.grid(".BBb.\nB..Bb\nBb..b\n.bBb.", {"b": b[2], "B": b[3]}, 177, 88)]
    # A handrail on the foredeck.
    rail = [f.limb([(x, float(np.interp(x, *zip(*SHEER))) - 2), (x, float(np.interp(x, *zip(*SHEER))) - 7)], [1.6, 1.6], "wood", line=False)
            for x in list(range(30, 72, 8)) + [120, 128]]
    line = curve([(26, 82), (40, 86), (68, 91), (76, 91.6)], W)
    rail.append(f.dots([(x, line[x], RAMP["wood"][3]) for x in range(26, 77)] + [(x, line[x] + 1, RAMP["wood"][1]) for x in range(26, 77)]))
    return rail + out


def boiler(f: Yard, awake: bool) -> list[np.ndarray]:
    """What stands on deck of the engine. The core will sit behind the round window."""
    b, a = RAMP["brass"], RAMP["amber"]
    out = []
    for x, top in ((80, 87), (85, 82), (90, 76)):
        out += [f.limb([(x, 101), (x, top + 2)], [4, 4], "verdigris"), f.limb([(x - 1.6, top), (x + 1.6, top)], [3, 3], "brass")]
    dome = pixel.poly(W, H, [(97, 102), (97, 86), (100, 80), (105, 77), (110, 77), (115, 80), (118, 86), (118, 102)])
    metal = f.tone(dome, b, 2, 3)
    pixel.paint(metal, dome & (f.yy % 7 == 4), b[1])
    pixel.paint(metal, dome & (f.xx == 101) & (f.yy > 82), b[4])
    out += [f.layer(metal), f.limb([(107.5, 77), (107.5, 73)], [4, 3], "brass"), f.limb([(117, 90), (122, 90), (122, 100)], [3, 3, 3], "verdigris")]
    eye = pixel.new(W, H)
    ring, glass, heart = (pixel.disc(W, H, 107.5, 90.5, r) for r in (6, 4.4, 2.4))
    pixel.paint(eye, ring, RAMP["iron"][1])
    if awake:
        for img in (eye, f.glow):
            pixel.paint(img, glass, a[3])
            pixel.paint(img, glass & (f.yy > 92), a[2])
            pixel.paint(img, heart, a[4])
    else:
        pixel.paint(eye, glass, "#2f4a5e")
        pixel.paint(eye, glass & (f.xx + f.yy == 196), "#7fa3b0")
    return out + [f.layer(eye)]


def paddle(f: Yard) -> list[np.ndarray]:
    """The wheel on her side: two rims, spokes and red floats, under a box with a painted sun."""
    cx, cy = WHEEL
    r, red = RAMP["rusty"], RAMP["red"]
    far = steady.hypot(f.xx + 0.5 - cx, f.yy + 0.5 - cy)
    dark = pixel.new(W, H)
    pixel.paint(dark, (far < 26) & (f.yy >= cy - 1), "#231f38")
    wheel = pixel.new(W, H)
    for k in range(12):
        t = math.pi * 2 * k / 12 + 0.13
        for s in np.linspace(4, 24, 41):
            pixel.put(wheel, int(cx + steady.cos(t) * s), int(cy + steady.sin(t) * s), r[2])
        for s in np.linspace(-3.6, 3.6, 15):
            for off, shade in ((19, red[1]), (20, red[2]), (21, red[2]), (22, red[3])):
                pixel.put(wheel, int(cx + steady.cos(t) * off - steady.sin(t) * s), int(cy + steady.sin(t) * off + steady.cos(t) * s), shade)
    pixel.paint(wheel, (far < 25) & (far > 23), r[3])
    pixel.paint(wheel, (far < 15) & (far > 13), r[3])
    pixel.paint(wheel, (far < 25) & (far > 23) & (f.xx > cx + 4), r[2])
    wheel[f.yy < cy - 2] = 0
    # The box: a half sun, painted by somebody with more joy than skill.
    box = (far < 28) & (f.yy < cy + 1)
    img = pixel.new(W, H)
    ray = np.floor((steady.arctan2(f.yy + 0.5 - cy, f.xx + 0.5 - cx) + math.pi) / (math.pi / 9)).astype(int)
    cream, gold, fire, teal = RAMP["cream"], RAMP["signal"], RAMP["coral_gold"], RAMP["teal"]
    pixel.paint(img, box, cream[2])
    pixel.paint(img, box & (ray % 2 == 1) & (f.xx > cx + 12), blend(cream[2], cream[1], 0.5))
    pixel.paint(img, box & (ray % 2 == 0), fire[2])
    pixel.paint(img, box & (ray % 2 == 0) & (f.xx > cx + 9), fire[1])
    pixel.paint(img, box & (far > 24), teal[2])
    pixel.paint(img, box & (far > 24) & (f.xx + f.yy > cx + cy - 8), teal[1])
    pixel.paint(img, box & (far > 24) & (f.xx + f.yy < cx + cy - 34), teal[3])
    pixel.paint(img, box & (far <= 24) & (far > 23), RAMP["wood"][0])
    pixel.paint(img, box & (far < 11), gold[1])
    pixel.paint(img, box & (far < 10), gold[2])
    pixel.paint(img, box & (far < 10) & (f.xx + f.yy < cx + cy - 8), gold[3])
    pixel.paint(img, box & (f.yy >= cy - 1), RAMP["wood"][1])
    pixel.paint(img, box & (f.yy == cy - 2), RAMP["wood"][3])
    f.glow[box] = 0
    ink = "#3b2438"
    face = f.dots([(cx + dx, cy + dy, ink) for dx, dy in ((-4, -7), (3, -7), (-3, -5), (-2, -4), (-1, -4), (0, -4), (1, -4), (2, -5))])
    studs = f.dots([(cx + steady.cos(t) * 26, cy + steady.sin(t) * 26, RAMP["brass"][4]) for t in (math.pi + k * math.pi / 8 for k in range(1, 8))])
    return [dark, f.layer(wheel), f.layer(img), face, studs]


# Masts and sails -----------------------------------------------------------------------------------

def rigging(bare: bool) -> np.ndarray:
    """All ropes that hold the masts, without outlines. It goes behind everything else."""
    ropes = pixel.new(W, H)
    for x, y0, reach in ((FORE, 30, 13), (MAIN, 28, 12)):
        base = 95
        for k in (-1, -0.4, 0.4, 1):
            pixel.over(ropes, cord((x, y0), (x + reach * k, base)))
        for y in range(y0 + 12, base, 5):
            half = reach * (y - y0) / (base - y0)
            pixel.over(ropes, cord((x - half, y), (x + half, y)))
    stays = [((4, 72), (FORE, 10)), ((22, 84), (FORE, 42)), ((FORE, 10), (MAIN, 7)), ((MAIN, 7), (182, 77))]
    if not bare:
        stays += [((42, 15), (4, 72)), ((83, 14), (MAIN, 30)), ((88, 42), (MAIN, 50))]
    for a, b in stays:
        pixel.over(ropes, cord(a, b, sag=1.2))
    return ropes


def spars(f: Yard, bare: bool) -> list[np.ndarray]:
    out = [f.limb([(40, 95), (22, 84), (3, 72)], [5, 4, 3], "wood"),
           f.limb([(FORE, 98), (FORE, 50), (FORE, 8)], [5, 4, 3], "wood", dark=2),
           f.limb([(MAIN, 98), (MAIN, 48), (MAIN, 5)], [5, 4.4, 3], "wood", dark=2)]
    if bare:
        # Yards with their sails rolled up and tied.
        for x0, x1, y, x in ((44, 81, 24, FORE), (40, 85, 48, FORE), (110, 143, 22, MAIN)):
            out += [f.limb([(x0, y + 1), (x1, y - 1)], [2.6, 2.6], "wood"), f.limb([(x0 + 4, y + 2.6), (x, y + 3.4), (x1 - 4, y + 1.4)], [3.4, 5, 3.4], "sailcloth"),
                    f.dots([(k, y + d, CORD) for k in range(x0 + 7, x1 - 4, 6) for d in range(5)])]
    return out


def sail(f: Yard, points: list[Point], ramp: list[str], seams: int, lean: float, seed: int) -> np.ndarray:
    """Cloth with wind in it: light on the swelling side, shade toward the far edge and the hem."""
    mask = pixel.poly(W, H, points)
    xs, ys = f.xx[mask], f.yy[mask]
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    u, v = (f.xx - x0) / max(x1 - x0, 1), (f.yy - y0) / max(y1 - y0, 1)
    u = u + (v - 0.5) * lean
    # The belly of the sail bends its folds, and the yard above throws a little shade.
    u = u + 0.10 * steady.sin(v * math.pi) - 0.05
    swell = 0.74 - 2.0 * steady.power(np.abs(u - 0.27), 1.7) - 0.30 * np.clip(v - 0.35, 0, 1) ** 2 + 0.05 * steady.sin(u * 21 + seed)
    swell = swell - 0.35 * (f.yy < y0 + 3)
    img = pixel.new(W, H)
    pixel.paint(img, mask, ramp[2])
    pixel.paint(img, mask & (swell > 0.62), ramp[3])
    pixel.paint(img, mask & (swell > 0.50) & (swell <= 0.62), blend(ramp[2], ramp[3], 0.5))
    pixel.paint(img, mask & (swell < 0.22), blend(ramp[2], ramp[1], 0.5))
    pixel.paint(img, mask & (swell < -0.02), ramp[1])
    # Where the cloths are sewn together.
    step = 1 / max(x1 - x0, 1)
    seam = mask & (np.floor(u * seams) != np.floor((u - step) * seams)) & (f.yy % 4 != 0)
    pixel.paint(img, seam & (swell > 0.22), blend(ramp[2], ramp[1], 0.35))
    pixel.paint(img, seam & (swell <= 0.22), ramp[1])
    pixel.paint(img, mask & ~pixel.shift(mask, 0, 1), ramp[-1] if len(ramp) > 4 else ramp[3])
    pixel.paint(img, mask & ~pixel.shift(mask, 0, -1), ramp[1])
    return f.layer(img)


STAR = """
.....c.....
.....c.....
....ccc....
....ccc....
.ccccccccc.
ccccccccccc
.ccccccccc.
....ccc....
....ccc....
.....c.....
.....c.....
"""


def set_sails(f: Yard, name: str) -> list[np.ndarray]:
    r, plain = RAMP[SAILS[name]], RAMP["sailcloth"]
    colored = name != "plain"
    other = plain if colored else r
    gaff = sail(f, [(MAIN + 2, 35), (158, 22), (168, 46), (173, 71), (150, 77), (MAIN + 2, 78)], r, 6, 0, 6)
    out = [
        sail(f, [(9, 74), (56, 20), (58, 44), (50, 62), (36, 72)], other, 4, 0.2, 1),
        sail(f, [(24, 83), (55, 50), (57, 70), (48, 82)], r, 3, 0.2, 2),
        sail(f, [(45, 16), (80, 14), (84, 38), (66, 42), (40, 40)], r, 5, 0, 3),
        sail(f, [(40, 45), (85, 43), (90, 72), (80, 79), (64, 82), (46, 80), (35, 74)], r, 6, 0, 4),
        sail(f, [(MAIN + 2, 10), (MAIN + 2, 32), (156, 20)], other, 3, 0, 5),
        gaff,
    ]
    if colored:
        out.append(f.grid(STAR, {"c": plain[3]}, 57, 55, line=False))
        # One broad stripe of plain cloth across the gaff sail.
        mask = gaff[..., 3] == 255
        slope = np.floor(f.yy + (f.xx - MAIN) * 0.2)
        band = mask & (slope >= 56) & (slope < 65) & pixel.shift(mask, 1, 0) & pixel.shift(mask, -1, 0)
        light = gaff[..., :3].astype(int).sum(axis=2)
        dim, full = (sum(pixel.rgb(c)) for c in (r[1], r[2]))
        pixel.paint(gaff, band, plain[2])
        pixel.paint(gaff, band & (light > full), plain[3])
        pixel.paint(gaff, band & (light < (dim + full) // 2), plain[1])
    else:
        # The old cloth has been mended with whatever was at hand.
        for x, y, w, h, ramp in ((48, 60, 9, 8, "canvas"), (74, 50, 7, 7, "red"), (70, 22, 7, 6, "dusk"), (140, 44, 10, 8, "canvas"), (156, 58, 7, 8, "paint_teal")):
            out.append(stitched(x, y, w, h, ramp))
    out.append(f.dots([(x, 72 - abs(x - 62) // 9 + k, other[1]) for x in range(42, 86, 5) for k in (0, 1)]))
    out += [f.limb([(42, 15.6), (83, 13.6)], [2.8, 2.6], "wood"), f.limb([(37, 44.6), (88, 42.4)], [3.2, 3], "wood"),
            f.limb([(MAIN, 34), (160, 20)], [3, 2.4], "wood"), f.limb([(MAIN, 80), (150, 79), (176, 74)], [3.4, 3, 2.6], "wood")]
    return out


def stitched(x: int, y: int, w: int, h: int, ramp: str) -> np.ndarray:
    """A square of other cloth, sewn on with long stitches."""
    r = RAMP[ramp]
    img = pixel.new(W, H)
    pixel.rect(img, x, y, w, h, r[2])
    pixel.rect(img, x, y, w, 1, r[3])
    pixel.rect(img, x, y + h - 1, w, 1, blend(r[2], r[1], 0.5))
    for i in range(0, w, 2):
        pixel.put(img, x + i, y - 1, CORD)
        pixel.put(img, x + i, y + h, CORD)
    for i in range(0, h, 2):
        pixel.put(img, x - 1, y + i, CORD)
        pixel.put(img, x + w, y + i, CORD)
    return img


def pennant(f: Yard, x: int, y: int, frame: int, ramp: str) -> np.ndarray:
    """A long flag that waves away from the bow."""
    r = RAMP[ramp]
    img = pixel.new(W, H)
    for i in range(24):
        turn = i * 0.42 - frame * math.pi / 2
        up = round(steady.sin(turn) * (0.4 + i * 0.075))
        half = max(0, round((24 - i) / 24 * 3))
        for k in range(-half, half + 1):
            pixel.put(img, x + i, y + up + k, r[3] if k == -half else r[2] if steady.sin(turn + 0.8) > -0.2 else r[1])
    return f.layer(img)


# Under canvas --------------------------------------------------------------------------------------

def canvas(f: Yard) -> list[np.ndarray]:
    """Two years of sailcloth over her, sewn from many ships' sails and lashed down."""
    top: list[Point] = [(28, 90), (44, 80), (FORE, 70), (80, 77), (92, 73), (107, 70), (118, 74), (MAIN, 67), (150, 72), (184, 76)]
    hem: list[Point] = [(26, 97), (38, 107), (50, 103), (62, 110), (72, 119), (84, 123), (97, 119), (111, 124), (122, 118), (132, 108), (146, 112), (160, 104), (172, 108), (187, 98)]
    a, b = np.round(curve(top, W, H * 9)), np.round(curve(hem, W, -H * 9))
    mask = (f.yy >= a) & (f.yy < b)
    r = RAMP["sailcloth"]
    down = np.clip((f.yy - a) / np.maximum(b - a, 1), 0, 1)
    # Folds hang from the masts and widen toward the hem. Over the box of the wheel and over the boiler
    # the cloth is stretched, so that one can guess what is there.
    fan = np.where(f.xx < 94, (f.xx - FORE) / (0.45 + down), (f.xx - MAIN) / (0.45 + down))
    value = 0.30 + steady.sin(fan * 0.30 + 0.8) * (0.30 + 0.45 * down) - down * 0.55 - np.clip(f.xx - 150, 0, 40) * 0.008
    far = steady.hypot(f.xx - WHEEL[0], f.yy - WHEEL[1] - 1)
    lean = (WHEEL[0] - f.xx + WHEEL[1] - f.yy) / np.maximum(far, 1)
    value = np.where(far < 30, 0.10 + lean * 0.42 - np.clip(far - 27, 0, 3) * 0.10, value)
    value = np.where((far >= 30) & (far < 33) & (f.xx > 88), -0.40, value)
    knob = steady.hypot((f.xx - 107) * 1.0, (f.yy - 84) * 1.0)
    value = np.where((knob < 12) & (far >= 33), 0.45 - (f.xx - 101) * 0.07, value)
    img = pixel.new(W, H)
    pixel.paint(img, mask, r[2])
    pixel.paint(img, mask & (value > 0.28), r[3])
    pixel.paint(img, mask & (value < -0.16), blend(r[2], r[1], 0.55))
    pixel.paint(img, mask & (value < -0.48), r[1])
    pixel.paint(img, mask & (f.yy == a), r[4])
    pixel.paint(img, mask & (f.yy >= b - 2), r[1])
    # Seams between the old sails.
    for x in (50, 138, 164):
        for y in range(H):
            px = x + round(steady.sin(y * 0.09) * 1.5)
            if mask[y, px] and y % 3:
                pixel.put(img, px, y, r[1])
    out = [f.layer(img)]
    for x, y, w, h, ramp in ((80, 99, 10, 8, "canvas"), (142, 81, 9, 9, "dusk"), (48, 88, 7, 6, "red"), (160, 90, 9, 7, "canvas")):
        out.append(stitched(x, y, w, h, ramp))
    # Lashings over the cloth and down to rings in the hull.
    for x0, y0, x1, y1 in ((44, 80, 40, 118), (78, 76, 73, 127), (118, 74, 126, 126), (152, 73, 157, 119), (176, 76, 172, 115)):
        out += [f.rope((x0, y0), (x1, y1)), f.grid(".i.\ni.i\n.i.", {"i": RAMP["iron"][2]}, x1 - 1, y1)]
    out.append(f.rope((30, 97), (184, 95), 5, thick=True))
    # The rope everybody waits for.
    out += [f.rope((58, 72), (65, 113), 0, "coral_gold", thick=True), f.limb([(65, 113), (65, 119)], [3.4, 3.4], "coral_gold")]
    return out


# On the water --------------------------------------------------------------------------------------

def sea(ship: np.ndarray, frame: int) -> np.ndarray:
    """Cuts her off where the water begins, and lets her shadow and some light swim there."""
    out = ship.copy()
    out[WATER:] = 0
    r = RAMP["harbor_deep"]
    yy, xx = np.mgrid[0:H, 0:W]
    wet = np.zeros((H, W), bool)
    for y in range(WATER, H):
        d = y - WATER
        sway = round(steady.sin(d * 1.3 + frame * math.pi / 2) * 1.6)
        wet[y, 37 + d + sway:178 - d * 2 + sway] = True
    pixel.paint(out, wet, r[1])
    pixel.paint(out, wet & (yy < WATER + 5) & (chance((xx + frame * 2) // 7, yy, 4) < 150), r[0])
    pixel.paint(out, wet & (yy > WATER + 4) & (chance((xx - frame * 2) // 6, yy, 5) < 110), r[2])
    pixel.paint(out, (yy == WATER) & (xx > 38) & (xx < 176) & (chance((xx + frame * 3) // 5, 1, 6) < 200), r[4])
    pixel.paint(out, (yy == WATER + 1) & (xx > 36) & (xx < 178) & (chance((xx + frame * 3) // 6, 2, 6) < 120), r[3])
    for y, x, n in ((WATER + 3, 34, 12), (WATER + 5, 150, 16), (WATER + 6, 70, 14), (WATER + 4, 118, 10)):
        pixel.rect(out, x + (0, 2, 3, 1)[frame], y, n, 1, r[3])
    return out


def ship(name: str, frame: int) -> tuple[np.ndarray, np.ndarray]:
    """One frame of a row, and what shines in it."""
    f = Yard(12, 9)
    under = name == "canvas_cover"
    layers = spars(f, under) + ([] if under else set_sails(f, name)) + boiler(f, not under) + hull(f) + paddle(f)
    layers += [f.limb([(181, 78), (183, 70)], [2, 2], "iron"), f.lamp(181, 64)]
    if under:
        layers += canvas(f)
    else:
        iron = RAMP["iron"]
        layers += [pennant(f, FORE + 1, 6, frame, "red"), pennant(f, MAIN + 1, 4, (frame + 1) % 4, "signal"), cord((32, 95), (32, 103), iron[2]),
                   f.grid("..i..\n.iIi.\n..I..\n..I..\ni.I.i\niIIIi\n.iIi.", {"i": iron[1], "I": iron[3]}, 30, 103)]
    img = rigging(under)
    pixel.over(img, f.done(layers))
    if under:
        pixel.over(img, gull(GULL_STAND[frame]), 146, 58)
        pixel.over(img, gull(GULL_CALL[(frame + 1) % 4], True), 74, 7)
    return sea(pixel.move(img, 0, ROCK[frame]), frame), pixel.move(f.glow, 0, ROCK[frame])


def main() -> None:
    names = ["canvas_cover", *SAILS]
    names[2:] = ["orange", "blue", "green", "violet"]
    pictures = {name: [ship(name, frame) for frame in range(4)] for name in names}
    rows = [[img for img, _ in frames] for frames in pictures.values()]
    lights = [[glow for _, glow in pictures["plain"]]]
    for name, sheet, note in (("windrunner", rows, {"frame": [W, H], "states": names}), ("windrunner_lights", lights, {"frame": [W, H], "glow": True})):
        pixel.save(pixel.sheet(sheet, 4), f"props/{name}.png")
        (pixel.ASSETS / f"props/{name}.json").write_text(json.dumps(note) + "\n")


if __name__ == "__main__":
    main()
