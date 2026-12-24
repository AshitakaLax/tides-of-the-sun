"""The Great Canopy Race over the roofs of Brass Quay, seen from the side: roofs, awnings, parcels and the
ferry in `tiles/canopy_race`, and the town far below in `story/canopy_race.png`, whose edges join.

Whoever runs stands on the top edge of a roof piece (its row 1), and on row 8 of a resting awning.
A good awning is taut, striped and springy. A bad one sags, has lost its stripes and is patched: the
difference is in the shape, so nobody needs to see the colors.
"""

from __future__ import annotations

import math

import numpy as np

import make_pictures as harbor
import palette
import pixel
import steady
from houses import House
from palette import RAMPS, mix
from rig import Point
from tiles import T, Page

LINE = palette.LINE_OF
YY, XX = np.mgrid[0:240, 0:640]


def along(count: int) -> np.ndarray:
    return np.linspace(0, 1, count)


# Roofs ---------------------------------------------------------------------------------------------

COLORS = {"coral": ("quay_coral", "quay_mint"), "cream": ("quay_cream", "paint_coral"), "mint": ("quay_mint", "quay_cream")}
PIECES = ("left", "mid", "mid_b", "mid_c", "right")


def tiled(h: House, x0: int, x1: int) -> np.ndarray:
    """A ridge of round caps over two rows of clay tiles. Everything repeats after eight pixels."""
    r = RAMPS["roof"]
    img = pixel.new(h.w, h.h)
    roof = h.box(x0, 1, x1 - x0, 15)
    pixel.paint(img, roof, r[2])
    cap = roof & (h.yy < 5)
    u = h.xx % 8
    pixel.paint(img, cap, r[3])
    pixel.paint(img, cap & (h.yy == 4), r[2])
    pixel.paint(img, cap & (h.yy == 1) & (u > 0) & (u < 4), mix(r[3], "#ffffff", 0.45))
    pixel.paint(img, cap & (u == 7), r[1])
    pixel.paint(img, roof & (h.yy == 5), r[1])
    for row in range(2):
        y = 6 + row * 5
        v, w = h.yy - y, (h.xx + row * 2) % 4
        part = roof & (v >= 0) & (v < 5)
        pixel.paint(img, part & (w == 1) & (v < 4), mix(r[2], r[3], 0.6))
        pixel.paint(img, part & (v == 0) & (w < 3), r[3] if row == 0 else mix(r[2], r[3], 0.75))
        pixel.paint(img, part & (w == 3), mix(r[2], r[1], 0.65))
        pixel.paint(img, part & (v == 4), r[1])
    return h.layer(img)


def plaster(h: House, x0: int, x1: int, y0: int, ramp: str, shade: bool) -> np.ndarray:
    """A painted wall, a little worn. `shade` is what the eave throws on it."""
    r = RAMPS[ramp]
    img = pixel.new(h.w, h.h)
    wall = h.box(x0, y0, x1 - x0, h.h - y0)
    pixel.paint(img, wall, r[2])
    if x0 > 0:
        pixel.paint(img, wall & (h.xx < x0 + 2), r[3])
    if x1 < h.w:
        pixel.paint(img, wall & (h.xx >= x1 - 3), r[1])
    for k, (x, y, n) in enumerate(((20, 6, 5), (39, 22, 4), (52, 9, 3), (57, 24, 5), (10, 20, 3), (70, 12, 4))):
        pixel.paint(img, wall & h.box(x, y0 + y, n, 1), r[3 if k % 2 else 1])
    if shade:
        pixel.paint(img, wall & (h.yy < y0 + 2), mix(r[1], r[0], 0.3))
        pixel.paint(img, wall & (h.yy == y0 + 2), r[1])
    return h.layer(img)


def bricks(h: House, x: int, y: int, ramp: str) -> np.ndarray:
    """Where the plaster has come off."""
    r, clay = RAMPS[ramp], RAMPS["roof"]
    img = pixel.new(h.w, h.h)
    rows = "..bbbb..\n.bbbbbbb\nssssssss\nbbbsbbbb\nssssssss\n.bbbbsb.\n...bbb.."
    pixel.grid(img, x, y, rows, {"b": clay[3], "s": clay[2]})
    pixel.grid(img, x, y - 1, "..rrrr..", {"r": r[1]})
    return img


def vent(h: House, x: int, y: int) -> np.ndarray:
    return h.round_window(x, y, 4.4, "cream")


def building(color: str) -> tuple[np.ndarray, np.ndarray]:
    """Five tiles of a house, three high, and two more rows of wall that can go on below them."""
    wall, shutter = COLORS[color]
    w = T * 5
    top = House(5, 3)
    x0, x1 = 4, w - 4
    layers = [plaster(top, x0, x1, 16, wall, True)]
    layers += [top.window(T + 5, 24, 6, 13, shutter, "cream", True), top.window(T * 2 + 5, 24, 6, 13, shutter, "", False), vent(top, T * 3 + 8, 27), bricks(top, T * 3 + 4, 37, wall)]
    layers += [top.layer(beam_end(top, 1, 16, 1)), top.layer(beam_end(top, w - 7, 16, -1)), tiled(top, 1, w - 1)]
    low = House(5, 2)
    under = [plaster(low, x0, x1, 0, wall, False), low.window(T + 5, 9, 6, 13, shutter, "", True), low.window(T * 3 + 5, 9, 6, 13, shutter, "coral_pink", False), balcony(low, T * 2, 8, shutter)]
    return pixel.stack(layers, LINE), pixel.stack(under, LINE)


def beam_end(h: House, x: int, y: int, side: int) -> np.ndarray:
    """The bracket that carries the eave past the wall."""
    img = pixel.new(h.w, h.h)
    wood = RAMPS["wood"]
    pixel.rect(img, x, y, 6, 2, wood[2])
    pixel.rect(img, x, y, 6, 1, wood[3])
    for k in range(4):
        pixel.put(img, x + (2 + k if side > 0 else 3 - k), y + 2 + k // 2, wood[1])
    return img


def balcony(h: House, x: int, y: int, leaf: str) -> np.ndarray:
    """A narrow door with an iron rail in front of it."""
    img = pixel.new(h.w, h.h)
    r, iron, cream = RAMPS[leaf], RAMPS["iron"], RAMPS["cream"]
    pixel.rect(img, x + 3, y, 10, 19, cream[3])
    pixel.rect(img, x + 4, y + 1, 8, 18, r[2])
    pixel.rect(img, x + 4, y + 1, 1, 18, r[3])
    pixel.rect(img, x + 8, y + 1, 1, 18, r[0])
    pixel.rect(img, x + 11, y + 1, 1, 18, r[1])
    for k in range(3, 18, 3):
        pixel.rect(img, x + 5, y + k, 2, 1, r[1])
        pixel.rect(img, x + 9, y + k, 2, 1, r[1])
    rail = pixel.new(h.w, h.h)
    pixel.rect(rail, x + 1, y + 11, 14, 1, iron[2])
    pixel.rect(rail, x + 1, y + 19, 14, 2, RAMPS["rock"][3])
    pixel.rect(rail, x + 1, y + 20, 14, 1, RAMPS["rock"][1])
    for k in range(1, 15, 2):
        pixel.rect(rail, x + k, y + 12, 1, 7, iron[1])
    out = h.layer(img)
    pixel.over(out, rail)
    return out


# Things on the roofs -------------------------------------------------------------------------------


def smoke(img: np.ndarray, x: float, frame: int) -> None:
    """Three puffs that rise, grow and thin out."""
    h, w = img.shape[:2]
    white = RAMPS["white"]
    for k in range(3):
        t = ((frame / 4 + k) / 3) % 1
        y, r = 14 - t * 13, 1.6 + 2 * steady.sin(t * math.pi)
        cx = x + steady.sin(t * 5) * 1.6 + t * 2
        puff = pixel.disc(w, h, cx, y, r)
        pixel.paint(img, puff, white[2])
        pixel.paint(img, puff & ~pixel.shift(puff, -1, -1), white[1])
        pixel.paint(img, pixel.disc(w, h, cx - 0.6, y - 0.6, r * 0.5), white[3])


def chimney(frame: int) -> np.ndarray:
    h = House(1, 2)
    img = pixel.new(16, 32)
    smoke(img, 7, frame)
    pixel.over(img, pixel.stack([h.chimney(4, 14, 8, 18)], LINE))
    return img


def chimney_pots(frame: int) -> np.ndarray:
    """A plastered stack with two clay pots. Only one hearth is lit."""
    h = House(1, 2)
    img = pixel.new(16, 32)
    smoke(img, 4, frame)
    clay, wall = RAMPS["roof"], RAMPS["quay_cream"]
    part = pixel.new(16, 32)
    pixel.rect(part, 2, 21, 12, 11, wall[2])
    pixel.rect(part, 2, 21, 2, 11, wall[3])
    pixel.rect(part, 11, 21, 3, 11, wall[1])
    pixel.rect(part, 1, 19, 14, 2, wall[3])
    pixel.rect(part, 1, 20, 14, 1, wall[1])
    pots = pixel.new(16, 32)
    for x in (3, 9):
        pixel.rect(pots, x, 13, 4, 6, clay[2])
        pixel.rect(pots, x, 13, 1, 6, clay[3])
        pixel.rect(pots, x + 3, 13, 1, 6, clay[1])
        pixel.rect(pots, x - 1, 13, 6, 1, clay[3])
    pixel.over(img, pixel.stack([h.layer(part), h.layer(pots)], LINE))
    return img


def cloth_on(h: House, x: float, y: float, kind: str, ramp: str, sway: float) -> np.ndarray:
    """One piece of washing, pegged at (x, y). Its hem moves by `sway`."""
    at = lambda px, py: (x + px + sway * (py / 14) ** 1.4, y + py)
    if kind == "shirt":
        shape = [at(2, 0), at(8, 0), at(11, 3), at(9, 5.6), at(8, 4.6), at(8.4, 12), at(1.6, 12), at(2, 4.6), at(1, 5.6), at(-1, 3)]
    elif kind == "sheet":
        shape = [at(0, 0), at(12, 0), at(12.4, 15), at(6, 14), at(0, 15.4)]
    elif kind == "sock":
        shape = [at(0, 0), at(3.4, 0), at(3.4, 6), at(1, 9.4), at(-2.4, 9), at(-1.6, 6.4), at(0, 5.6)]
    else:  # a skirt
        shape = [at(2, 0), at(7, 0), at(10.4, 11), at(5, 12.4), at(-1.4, 11)]
    folds = [(at(4, 3), at(4.4, 11))] if kind in ("sheet", "skirt") else []
    if kind == "sheet":
        folds.append((at(9, 2), at(9, 13)))
    return h.cloth(shape, ramp, folds)


def washing_line(frame: int) -> np.ndarray:
    h = House(4, 2)
    sway = (0, 1.4, 2.4, 1)[frame]
    rope = pixel.new(64, 32)
    for x in range(3, 61):
        pixel.put(rope, x, round(4 + 3.4 * steady.sin((x - 3) / 57 * math.pi)), RAMPS["canvas"][3])
    layers = [h.limb([(3, 31), (3, 2)], [2.2, 2], "wood"), h.limb([(60, 31), (60, 2)], [2.2, 2], "wood"), rope]
    for x, kind, ramp, late in ((8, "shirt", "quay_coral", 0), (22, "sheet", "cream", 0.5), (39, "sock", "teal", 0.2), (44.6, "sock", "teal", 0.6), (48, "skirt", "rose", 0.3)):
        y = 4 + 3.4 * steady.sin((x + 3) / 57 * math.pi)
        layers.append(cloth_on(h, x, y, kind, ramp, sway - late))
    pegs = [(x, 4 + round(3.4 * steady.sin((x - 3) / 57 * math.pi)) - 1, RAMPS["wood"][3]) for x in (10, 16, 23, 33, 40, 46, 50, 55)]
    layers.append(h.dots(pegs))
    return pixel.stack(layers, LINE)


def bunting(frame: int) -> np.ndarray:
    """Little flags on a string, for between two roofs. The ends meet the next string."""
    img = pixel.new(64, 16)
    ramps = ("red", "brass", "teal", "ribbon_pink", "quay_cream", "blue")
    line = lambda x: 2 + 4 * steady.sin(x / 64 * math.pi)
    flags = pixel.new(64, 16)
    for k in range(6):
        x = 3 + k * 10
        s = (0, 1, 1, 0, -1, -1)[(frame * 2 + k) % 6] * 0.9
        y = line(x + 3.5)
        shape = pixel.poly(64, 16, [(x, y), (x + 8, line(x + 8)), (x + 4 + s, y + 9)])
        r = RAMPS[ramps[k]]
        pixel.paint(flags, shape, r[2])
        pixel.paint(flags, shape & (np.arange(64)[None, :] < x + 3), r[3])
    pixel.over(img, pixel.outline(flags, LINE))
    for x in range(64):
        pixel.put(img, x, round(line(x)), RAMPS["canvas"][0])
        pixel.put(img, x, round(line(x)) - 1, RAMPS["canvas"][3])
    return img


def waving(f: House, x: float, y: float, long: float, high: float, frame: int, frames: int, ramp: str, bars: str = "") -> np.ndarray:
    """A flag that streams to the right from (x, y)."""
    r = RAMPS[ramp]
    img = pixel.new(f.w, f.h)
    for i in range(int(long)):
        t = i / long
        dy = steady.sin(t * 6.4 - frame / frames * 2 * math.pi) * (0.4 + 1.8 * t)
        bright = steady.cos(t * 6.4 - frame / frames * 2 * math.pi)
        for j in range(int(high)):
            v = j / high
            if high > 10 and t > 0.8 and abs(v - 0.5) < (t - 0.8) * 1.6:  # a swallow's tail
                continue
            shades = RAMPS[bars] if bars and 0.34 <= v < 0.67 else r
            pixel.put(img, round(x + i), round(y + j + dy), shades[3 if bright > 0.45 else 1 if bright < -0.55 else 2])
    return f.layer(img)


def flag(frame: int) -> np.ndarray:
    h = House(1, 2)
    return pixel.stack([h.limb([(2.5, 31), (2.5, 2)], [2, 1.8], "wood"), waving(h, 4, 4, 11, 8, frame, 4, "teal", "brass"), h.grid("yy\nyx", {"y": RAMPS["brass"][3], "x": RAMPS["brass"][2]}, 1.5, 0)], LINE)


# Awnings -------------------------------------------------------------------------------------------

DECK = 8  # the row of a resting awning that carries a runner


def stripe(x: float) -> bool:
    return int((x - 4) // 8) % 2 == 0


def awning_good(sag: float, flutter: int) -> np.ndarray:
    """Taut canvas in broad stripes on brass posts, clipped to them at both ends. It wants to be jumped on."""
    h = House(4, 2)
    red, white, brass = RAMPS["red"], RAMPS["white"], RAMPS["brass"]
    curve = lambda x: DECK + sag * steady.sin(max(0.0, min(1.0, (x - 6) / 51)) * math.pi)
    posts = [h.limb([(x, 31), (x, 6)], [3, 3], "brass") for x in (3.4, 60.4)]
    balls = [h.layer(h.tone(pixel.disc(64, 32, x, 4, 2.6), RAMPS["brass"][:4])) for x in (3.5, 60.5)]
    img = pixel.new(64, 32)
    for x in range(5, 59):
        top = curve(x)
        r = red if stripe(x) else white
        y0 = round(top)
        for y in range(y0, y0 + 9):
            pixel.put(img, x, y, r[3] if y < y0 + 2 else r[2])
        # The valance hangs from it in one scallop for each stripe.
        u = (x - 4) % 8
        deep = (3, 5, 6, 6, 6, 6, 5, 3)[(u + flutter) % 8 if flutter else u]
        for y in range(y0 + 9, y0 + 9 + deep):
            pixel.put(img, x, y, r[2] if y > y0 + 9 else r[1])
        if u == 7:
            for y in range(y0 + 2, y0 + 9):
                pixel.put(img, x, y, r[1])
    clips = pixel.new(64, 32)
    for x in (5, 57):
        pixel.rect(clips, x, DECK, 2, 3, brass[2])
        pixel.rect(clips, x, DECK, 2, 1, brass[4])
        pixel.rect(clips, x, DECK + 6, 2, 2, brass[2])
    return pixel.stack(posts + [h.layer(img), clips] + balls, LINE)


def awning_posts(good: bool) -> np.ndarray:
    """Two more rows of the posts, for a deep gap between two houses. They can be repeated."""
    h = House(4, 2)
    if good:
        return pixel.stack([h.limb([(x, 40), (x, -8)], [3, 3], "brass") for x in (3.4, 60.4)], LINE)
    return pixel.stack([h.limb([(x, 40), (x, -8)], [2.6, 2.6], "driftwood") for x in (2.4, 61.6)], LINE)


def ragged(x: int) -> int:
    return (2, 4, 3, 1, 0, 2, 5, 3, 1, 3, 0, 1, 4, 2)[x % 14]


def bad_cloth(h: House, points: list[Point], thick: float, seed: int, patches: list[Point] = (), holes: list[Point] = ()) -> np.ndarray:
    """Old sailcloth along a line of points: grey-brown, with patches in three stitches and threads for a hem."""
    c = [RAMPS["umber"][0], RAMPS["driftwood"][1], mix(RAMPS["driftwood"][2], RAMPS["canvas"][1], 0.35), RAMPS["driftwood"][3]]
    img = pixel.new(64, 32)
    for k, (x, y) in enumerate(points):
        xi, y0 = round(x), round(y)
        for d in range(int(thick) + ragged(xi + seed)):
            pixel.put(img, xi, y0 + d, c[3] if d < 1 else c[2] if (xi + d // 3) % 7 else c[1])
            if d >= thick:
                pixel.put(img, xi, y0 + d, c[1])
    for k, (px, py) in enumerate(patches):
        r = RAMPS["olive" if k % 2 else "dusk"]
        shape = pixel.poly(64, 32, [(px, py), (px + 7, py + 1), (px + 6.4, py + 6.4), (px - 0.6, py + 5.6)]) & (img[..., 3] > 0)
        pixel.paint(img, shape, r[2])
        rim = shape & ~pixel.shift(shape, 1, 0) | shape & ~pixel.shift(shape, 0, 1) | shape & ~pixel.shift(shape, -1, 0) | shape & ~pixel.shift(shape, 0, -1)
        yy, xx = np.mgrid[0:32, 0:64]
        pixel.paint(img, rim & ((xx + yy) % 2 == 0), RAMPS["cream"][3])
    for px, py in holes:
        img[pixel.poly(64, 32, [(px, py), (px + 4, py + 0.6), (px + 3, py + 4), (px + 0.6, py + 3.4)])] = 0
    return h.layer(img)


def bad_posts(h: House) -> list[np.ndarray]:
    """Two sticks that do not agree on what is upright, tied with string."""
    rope = [h.limb([(4, 9), (9, 10)], [1.8, 1.6], "canvas"), h.limb([(59, 7), (55, 9)], [1.8, 1.6], "canvas")]
    return [h.limb([(2.4, 31), (5, 4)], [2.6, 2.2], "driftwood"), h.limb([(61.6, 31), (58.4, 2)], [2.6, 2.2], "driftwood")] + rope


def awning_bad(frame: int, state: str) -> np.ndarray:
    h = House(4, 2)
    posts = bad_posts(h)
    span = [(x, (x - 7) / 49) for x in range(7, 57)]
    if state == "rest" or frame == 0:
        deep = 11 + (0, 0.6, 1, 0.6)[frame] if state == "rest" else 15
        line = [(x, 9 + deep * steady.sin(t * math.pi) ** 0.8 - 1.4 * t) for x, t in span]
        return pixel.stack(posts + [bad_cloth(h, line, 6, (0, 0, 1, 1)[frame], [(15, 15 + deep * 0.2), (38, 13 + deep * 0.35)], [(28, 11 + deep)] if state == "rest" else [(28, 23)])], LINE)
    # It gives way in the middle, and the halves fall and swing from their strings.
    swing = {1: (17, 7), 2: (9, 15), 3: (6, 17)}[frame]
    left = [(8 + t * swing[0], 9 + t * swing[1]) for t in along(24)]
    right = [(56 - t * swing[0], 8 + t * swing[1]) for t in along(24)]
    layers = posts + [bad_cloth(h, left, 7 if frame == 1 else 5, 3), bad_cloth(h, right, 7 if frame == 1 else 5, 8)]
    out = pixel.stack(layers, LINE)
    bits = {1: ((30, 20), (33, 25), (27, 27), (36, 18)), 2: ((28, 26), (35, 29), (24, 30), (39, 24)), 3: ((30, 30), (37, 31))}[frame]
    for k, (x, y) in enumerate(bits):
        pixel.rect(out, x, y, 2 - k % 2, 1 + k % 2, RAMPS["driftwood"][3 - k % 2])
    return out


# The two ends --------------------------------------------------------------------------------------


def rails(h: House, top: float, first: int) -> list[np.ndarray]:
    """Two rails and the rungs between them, every eighth row."""
    wood = RAMPS["wood"]
    rungs = pixel.new(h.w, h.h)
    for y in range(first, h.h, 8):
        pixel.rect(rungs, 4, y, 9, 1, wood[4])
        pixel.rect(rungs, 4, y + 1, 9, 1, wood[1])
    ends = [(0, top), (-1.4, top - 2.6)] if top > 0 else [(0, top)]
    return [h.layer(rungs)] + [h.limb([(x, h.h + 8)] + [(x + dx, y) for dx, y in ends], [2.6, 2.4, 2], "wood") for x in (3, 13)]


def ladder() -> np.ndarray:
    """More of the ladder, two rows that can be repeated down to the ground."""
    h = House(2, 2)
    return pixel.stack(rails(h, -8, 4), LINE)


def ladder_end() -> np.ndarray:
    """The end of the terraces: a ladder hooked over the last eave, and a painted arrow that nobody can miss."""
    h = House(2, 4)
    cream, wood, pink = RAMPS["quay_cream"], RAMPS["wood"], RAMPS["ribbon_pink"]
    arm = h.limb([(13, 7), (30, 7)], [2, 1.8], "wood")
    board = pixel.new(32, 64)
    pixel.rect(board, 18, 11, 13, 13, cream[2])
    pixel.rect(board, 18, 11, 13, 1, cream[3])
    pixel.rect(board, 30, 12, 1, 12, cream[1])
    pixel.grid(board, 20, 13, "...rrr...\n...rrr...\n...rrr...\n...rrr...\nrrrrrrrrr\n.rrrrrrr.\n..rrrrr..\n...rrr...\n....r....", {"r": RAMPS["red"][2]})
    strings = h.dots([(x, y, RAMPS["canvas"][3]) for x in (20, 28) for y in (8, 9, 10)])
    tie = pixel.new(32, 64)
    for x in (2, 12):
        pixel.rect(tie, x, 22, 3, 2, pink[2])
        pixel.put(tie, x + 1, 24, pink[1])
    return pixel.stack([arm, strings, h.layer(board)] + rails(h, 5, 12) + [tie], LINE)


def ferry_goal(frame: int) -> np.ndarray:
    """The landing of the ferry: a hut with a lamp, a bell, a gate between striped posts, and the flag that is lowered
    when the boat leaves. It is still up."""
    h = House(6, 5)
    wood, brass, cream = RAMPS["wood"], RAMPS["brass"], RAMPS["quay_cream"]
    layers = []
    # Piles and planks
    for x in (8, 33, 60, 86):
        layers.append(h.limb([(x, 79), (x, 66)], [5, 5], "driftwood"))
    deck = pixel.new(96, 80)
    pixel.rect(deck, 1, 63, 94, 6, wood[2])
    pixel.rect(deck, 1, 63, 94, 1, wood[4])
    pixel.rect(deck, 1, 64, 94, 1, wood[3])
    pixel.rect(deck, 1, 68, 94, 1, wood[1])
    for x in range(7, 95, 8):
        pixel.rect(deck, x, 64, 1, 4, wood[1])
    # The hut, on the right
    layers.append(plank_hut(h))
    # The gate of the finish: two striped posts with a banner between them
    for x in (12, 45):
        post = pixel.new(96, 80)
        for y in range(18, 63):
            r = RAMPS["red"] if (y - 18) // 6 % 2 == 0 else RAMPS["white"]
            pixel.rect(post, x, y, 1, 1, r[3])
            pixel.rect(post, x + 1, y, 2, 1, r[2])
            pixel.rect(post, x + 3, y, 1, 1, r[1])
        layers.append(h.layer(post))
        layers.append(h.layer(h.tone(pixel.disc(96, 80, x + 2, 15.4, 3), brass[:4])))
    banner = pixel.new(96, 80)
    for x in range(16, 45):
        dip = round(2.4 * steady.sin((x - 16) / 29 * math.pi) + (0.5 if (x // 5 + frame) % 2 else 0))
        for y in range(11):
            on = ((x - 16) // 4 + y // 4) % 2 == 0
            r = RAMPS["blue"] if on else RAMPS["white"]
            pixel.put(banner, x, 21 + y + dip, r[2] if y < 9 else r[1])
        pixel.put(banner, x, 20 + dip, RAMPS["canvas"][3])
    layers.append(h.layer(banner))
    # The tall flag with the wheel of the ferry
    layers.insert(4, h.limb([(63, 66), (63, 3)], [2.4, 2], "wood"))
    big = waving(h, 65, 4, 28, 15, frame, 2, "teal")
    mid_y = 4 + 7 + round(steady.sin(9 / 28 * 6.4 - frame / 2 * 2 * math.pi) * 1.0)
    pixel.grid(big, 71, mid_y - 3, "..y.y..\n.yyyyy.\nyy.y.yy\n.yyyyy.\nyy.y.yy\n.yyyyy.\n..y.y..", {"y": brass[3]})
    layers.append(big)
    layers.append(h.grid("yy\nyx", {"y": brass[3], "x": brass[2]}, 62, 1))
    layers.append(h.layer(deck))
    # What waits on the planks
    layers.append(crate(h, 0, 52))
    layers.append(bell(h, 52, 40, frame))
    return pixel.stack(layers, LINE)


def crate(h: House, x: int, y: int) -> np.ndarray:
    wood = RAMPS["wood"]
    img = pixel.new(h.w, h.h)
    pixel.rect(img, x + 1, y, 10, 11, wood[2])
    pixel.rect(img, x + 1, y, 10, 2, wood[3])
    pixel.rect(img, x + 1, y + 9, 10, 2, wood[3])
    pixel.rect(img, x + 1, y + 2, 2, 7, wood[3])
    pixel.rect(img, x + 9, y + 2, 2, 7, wood[1])
    for k in range(6):
        pixel.put(img, x + 3 + k, y + 2 + k, wood[4])
    return h.layer(img)


def bell(h: House, x: int, y: int, frame: int) -> np.ndarray:
    """A brass ship's bell on a bracket by the gate."""
    brass = RAMPS["brass"]
    img = pixel.new(h.w, h.h)
    pixel.rect(img, x - 3, y - 2, 8, 1, RAMPS["iron"][2])
    pixel.grid(img, x - 1 + frame, y - 1, "..y..\n.zyx.\n.zyx.\nzyyxx\nyyyxx\n..w..", {"z": brass[4], "y": brass[3], "x": brass[2], "w": brass[1]})
    return h.layer(img)


def plank_hut(h: House) -> np.ndarray:
    """The ticket window, seen from the side of the race."""
    wall, roof = RAMPS["quay_coral"], RAMPS["roof"]
    img = pixel.new(h.w, h.h)
    pixel.rect(img, 68, 36, 24, 27, wall[2])
    pixel.rect(img, 68, 36, 2, 27, wall[3])
    pixel.rect(img, 88, 36, 4, 27, wall[1])
    pixel.rect(img, 68, 36, 24, 2, wall[1])
    pixel.rect(img, 72, 41, 13, 11, RAMPS["cream"][3])
    pixel.rect(img, 73, 42, 11, 9, RAMPS["amber"][3])
    pixel.rect(img, 73, 42, 11, 2, RAMPS["amber"][2])
    pixel.rect(img, 74, 45, 3, 4, RAMPS["amber"][4])
    pixel.rect(img, 78, 42, 1, 9, RAMPS["cream"][2])
    pixel.rect(img, 70, 52, 17, 2, RAMPS["wood"][3])
    pixel.rect(img, 70, 53, 17, 1, RAMPS["wood"][1])
    top = pixel.new(h.w, h.h)
    slope = pixel.poly(h.w, h.h, [(69, 26), (91, 26), (95, 36), (65, 36)])
    pixel.paint(top, slope, roof[2])
    pixel.paint(top, slope & (h.yy < 28), roof[3])
    pixel.paint(top, slope & ((h.xx + h.yy // 4 * 2) % 4 == 3), roof[1])
    pixel.paint(top, slope & (h.yy % 4 == 3), roof[1])
    pixel.paint(top, slope & ((h.xx + h.yy // 4 * 2) % 4 == 1) & (h.yy % 4 < 2), roof[3])
    return h.merge([h.layer(img), h.layer(top)])


# Carried and dropped things ------------------------------------------------------------------------

BOX = """
.ttttlttt.
tccccrccck
cccccrcccb
cccccrcccb
lrrrrrrrrl
cccccrcccb
cccccrcccb
bccccrccbb
.bbbbrbbb.
"""


def parcel(frame: int, state: str) -> np.ndarray:
    """Brown paper and string. Falling ones tumble; a caught one hangs in a loop of Tessa's ribbon."""
    h = House(1, 1)
    c, red = RAMPS["canvas"], RAMPS["red"]
    ink = {"c": c[2], "b": c[1], "t": c[3], "k": c[1], "r": red[2], "l": red[3]}
    if state == "falling":
        lean = (0, 1, 0, -1)[frame]
        flatly = pixel.new(16, 16)
        pixel.grid(flatly, 3, 4, BOX.replace(".ttttlttt.", "tttttltttt").replace(".bbbbrbbb.", "bbbbbrbbbb"), ink)
        img = pixel.new(16, 16)
        for y in range(16):  # tilted by moving whole columns, then whole rows, which keeps its edges clean
            for x in range(16):
                if flatly[y, x, 3]:
                    dy = lean * round((x - 7.6) / 3)
                    dx = -lean * round((y + dy - 8.1) / 3)
                    img[y + dy, x + dx] = flatly[y, x]
        loop = pixel.new(16, 16)
        pixel.grid(loop, 6 + lean * 2, 1, "r...r\n.r.r.\n..r..", ink)
        return pixel.stack([loop, h.layer(img)], LINE)
    pink, lilac = RAMPS["ribbon_pink"], RAMPS["ribbon_lilac"]
    img = pixel.new(16, 16)
    pixel.grid(img, 3, 5, BOX, ink)
    bow = pixel.new(16, 16)
    pixel.grid(bow, 4, 1 + frame % 2, "pp...pp\npPp.pPp\n.ppppp.\n..pPp..", {"p": pink[2], "P": pink[3]})
    out = pixel.stack([h.layer(img), h.layer(bow)], LINE)
    for k, (x, y) in enumerate(((1, 4), (14, 6), (2, 13), (13, 1))):
        if (k + frame) % 2:
            pixel.put(out, x, y, (pink[3], lilac[2], RAMPS["brass"][3], lilac[3])[k])
    return out


def jar(frame: int) -> np.ndarray:
    """Brass-pollen for Fernhollow: gold dust that never settles, in a jar with a cork."""
    amber, glass, cork = RAMPS["amber"], RAMPS["cyan"], RAMPS["leather"]
    img = pixel.new(16, 16)
    pixel.grid(img, 3, 4, """
..gggggg..
.gaaaaaag.
gaabbbbaag
gabbbbbbag
gabbccbbag
gabbccbbag
gaabbbbaag
gaaaaaaaag
.gaaaaaag.
..gggggg..
""", {"g": glass[3], "a": amber[2], "b": amber[3], "c": amber[4]})
    pixel.grid(img, 5, 1, ".tttt.\ntllllb\n.tbbb.", {"t": cork[3], "l": cork[2], "b": cork[1]})
    spots = (((5, 7), (9, 10), (7, 12), (10, 6)), ((6, 6), (10, 9), (5, 11), (8, 8)), ((7, 5), (10, 11), (5, 9), (8, 12)), ((9, 5), (6, 10), (10, 8), (7, 11)))[frame]
    for x, y in spots:
        pixel.put(img, x, y, "#ffffff")
        pixel.put(img, x + 1, y, amber[4])
    pixel.put(img, 5, 6, "#ffffff")
    pixel.put(img, 5, 7, "#ffffff")
    out = pixel.outline(img, LINE)
    for k, (x, y) in enumerate(((1, 5), (15, 7), (1, 12), (14, 14), (14, 2))):  # its light
        if (k + frame) % 3 == 0:
            pixel.put(out, x, y, amber[3])
    return out


def quillon_bag(state: str) -> np.ndarray:
    """A very expensive courier's bag, and the buckle he was told to have mended."""
    c, brass = RAMPS["blue"], RAMPS["brass"]
    img = pixel.new(16, 16)
    ink = {"b": c[1], "c": c[2], "l": c[3], "y": brass[3], "x": brass[2], "s": RAMPS["leather"][2], "p": RAMPS["canvas"][2], "P": RAMPS["canvas"][3], "r": RAMPS["red"][2], "k": c[0]}
    if state == "shut":
        pixel.grid(img, 1, 2, """
...ssssssss...
..s........s..
.s..........s.
lllllllllllllb
lccccccccccccb
lcccccyycccccb
lccccyxxyccccb
.lcccyxxycccb.
.bbbbbyybbbbb.
.lcccccccccccb
.lccccccccccb.
.lccccccccccb.
..bbbbbbbbbb..
""", ink)
    else:
        pixel.grid(img, 1, 1, """
..lllllllll...
.lcccccccccb..
.lccccccccccb.
..bbbbybbbbb..
..PPrP.PrPP...
.PpprpPprpppk.
lkpprpkprppkkb
lckkkkkkkkkccb
lcccccccccccccb
lccccxxxcccccb
.lcccccccccccb
.lccccccccccb.
.lccccccccccb.
..bbbbbbbbbb..
""".replace("lcccccccccccccb", "lccccccccccccb"), ink)
    return pixel.outline(img, LINE)


def tiles() -> None:
    page = Page()
    for color in COLORS:
        top, low = building(color)
        for k, piece in enumerate(PIECES):
            page.thing(f"roof_{piece}_{color}", top[:, k * T:(k + 1) * T])
    page.new_row()
    for color in COLORS:
        top, low = building(color)
        for k, piece in enumerate(PIECES):
            page.thing(f"wall_{piece}_{color}", low[:, k * T:(k + 1) * T])
    page.new_row()
    page.thing("awning_good", [[awning_good(0, k) for k in (0, 0, 1, 1)], [awning_good(sag, 0) for sag in (6, 3, -3, 1)]], ["rest", "bounce"])
    page.new_row()
    page.thing("awning_bad", [[awning_bad(k, "rest") for k in range(4)], [awning_bad(k, "torn") for k in range(4)]], ["rest", "torn"])
    page.new_row()
    page.thing("washing_line", [[washing_line(k) for k in range(4)]])
    page.new_row()
    page.thing("flags", [[bunting(k) for k in range(4)]])
    page.new_row()
    page.thing("ferry_goal", [[ferry_goal(k) for k in range(2)]])
    page.thing("ladder_end", ladder_end())
    page.thing("ladder", ladder())
    page.new_row()
    page.thing("chimney", [[chimney(k) for k in range(4)]])
    page.thing("chimney_b", [[chimney_pots(k) for k in range(4)]])
    page.thing("flag", [[flag(k) for k in range(4)]])
    page.thing("parcel", [[parcel(k, state) for k in range(4)] for state in ("falling", "caught")], ["falling", "caught"])
    page.new_row()
    page.thing("awning_good_posts", awning_posts(True))
    page.thing("awning_bad_posts", awning_posts(False))
    page.thing("jar", [[jar(k) for k in range(4)]])
    page.thing("quillon_bag", quillon_bag("shut"))
    page.thing("quillon_bag_open", quillon_bag("open"))
    page.save("canopy_race")


# The town below ------------------------------------------------------------------------------------

W, H = 640, 240
HAZE = harbor.HAZE


def periodic(waves: tuple[tuple[int, float, float], ...], rough: float, seed: int) -> np.ndarray:
    """A line of heights that ends where it began: (waves in the width, height, phase) and small bumps."""
    x = np.arange(W)
    line = sum(high * steady.sin((x / W * n + phase) * 2 * np.pi) for n, high, phase in waves)
    bumps = np.random.default_rng(seed).uniform(-rough, rough, W // 8)
    return line + np.interp(x, np.arange(W // 8 + 1) * 8, np.append(bumps, bumps[0]))


def rolled(img: np.ndarray, layer: np.ndarray, dx: int, haze: float = 0) -> None:
    """Lays a layer on the picture, moved sideways around the seam, and pale with distance."""
    layer = np.roll(layer, dx, axis=1)
    if haze:
        solid = layer[..., 3] > 0
        far = np.array(pixel.rgb(HAZE), float)
        layer[solid, :3] = (layer[solid, :3] + (far - layer[solid, :3]) * haze + 0.5).astype(np.uint8)
    pixel.over(img, layer)


def cloud(img: np.ndarray, x: int, base: int, wide: int, high: int, seed: int) -> None:
    layer = pixel.new(W, H)
    harbor.cumulus(layer, np.random.default_rng(seed), 320, base, wide, high, ["#a7b8d8", "#c7d3e4", "#e6e8e8", "#fbf3e2", "#fffdf4"])
    rolled(img, layer, x - 320)


def trees(img: np.ndarray, land: np.ndarray, ramp: list[str], count: int, size: tuple[float, float], seed: int) -> None:
    """Rounds of leaves on a hill, also over the seam."""
    rng = np.random.default_rng(seed)
    spots = []
    for _ in range(count):
        x = int(rng.integers(0, W))
        rows = np.nonzero(land[:, x])[0]
        if len(rows):
            spots.append((x, int(rows[0] + (rows[-1] - rows[0]) * rng.random() ** 1.4), rng.uniform(*size)))
    for x, y, r in sorted(spots, key=lambda s: s[1]):
        for dx in (-W, 0, W):
            if -10 < x + dx < W + 10:
                cover = pixel.disc(W, H, x + dx, y, r)
                pixel.paint(img, cover, ramp[0])
                pixel.paint(img, pixel.disc(W, H, x + dx - r * 0.12, y - r * 0.16, r * 0.84) & cover, ramp[1])
                pixel.paint(img, pixel.disc(W, H, x + dx - r * 0.26, y - r * 0.32, r * 0.55) & cover, ramp[2])


def terrace_row(img: np.ndarray, middle: int, half: int, foot: int, far: float, sizes: tuple[int, int, int, int], seed: int) -> None:
    """One painted street on the side of a hill."""
    rng = np.random.default_rng(seed)
    walls = [harbor.CORAL, harbor.CREAM, harbor.MINT, harbor.CREAM, harbor.CORAL]
    x, last = -half, -1
    street = pixel.new(W, H)
    pixel.rect(street, 320 - half - 5, foot, half * 2 + 10, 1, mix("#d9cdb4", HAZE, far))
    pixel.rect(street, 320 - half - 5, foot + 1, half * 2 + 10, 3, mix("#8e8578", HAZE, far))
    while x < half - 6:
        w, h = int(rng.integers(sizes[0], sizes[1])), int(rng.integers(sizes[2], sizes[3]))
        pick = int(rng.integers(0, 5))
        pick = (pick + 1) % 5 if pick == last else pick
        last = pick
        harbor.house(street, 320 + x, foot, w, h, walls[pick], rng, far)
        x += w + int(rng.integers(2, 6))
    rolled(img, street, middle - 320)


def gardens(img: np.ndarray, middle: int, half: int, foot: int, ramp: list[str], count: int, size: tuple[float, float], seed: int) -> None:
    """Trees in front of a street, so that the hill stays green between its colors."""
    street = np.zeros((H, W), bool)
    street[foot - 1:foot + 2, 320 - half:320 + half] = True
    trees(img, np.roll(street, middle - 320, axis=1), ramp, count * half // 80, size, seed)


def backdrop() -> np.ndarray:
    """Late morning over the harbor, from as high up as Tessa likes it. The bay opens in the middle of the picture; the
    hills with their painted streets close it on both sides, and meet again across the seam."""
    img = pixel.new(W, H)
    harbor.bands(img, harbor.SKY, [0, 24, 46, 66, 82, 94], 0, 118)
    for x, base, wide, high, seed in ((60, 58, 150, 40, 4), (236, 34, 96, 22, 9), (402, 64, 170, 44, 15), (560, 30, 110, 24, 21), (318, 84, 60, 14, 30), (640, 88, 84, 16, 33)):
        cloud(img, x, base, wide, high, seed)
    # The open sea and the far shore
    rng = np.random.default_rng(77)
    blue = [mix("#2c7da0", "#fbe3b8", 0.34), mix("#2c7da0", "#9cc9e6", 0.36), mix("#2c7da0", "#9cc9e6", 0.16), "#2c7da0", "#22698f"]
    harbor.bands(img, blue, [0, 16, 40, 72, 104], 100, H)
    for y in range(102, H):
        t = (y - 100) / (H - 100)
        for _ in range(8):
            x, n = int(rng.integers(0, W)), int(rng.integers(3, 8 + int(12 * t)))
            shade = blue[min(4, int(t * 5) + 1)] if rng.random() < 0.5 else blue[max(0, int(t * 5) - 1)]
            for k in range(n):
                pixel.put(img, (x + k) % W, y, shade)
    # Sun on the bay
    for y in range(103, 172):
        t = (y - 103) / 69
        for _ in range(2):
            x = int(330 + rng.uniform(-16 - 40 * t, 16 + 40 * t))
            pixel.rect(img, x, y, int(rng.integers(2, 6)), 1, "#eafcff" if rng.random() < 0.5 else "#bfe6ee")
    far_leaf = [mix(c, HAZE, 0.62) for c in RAMPS["leaf"][:4]]
    line = 98 - np.maximum(0, periodic(((2, 7, 0.1), (3, 6, 0.6), (5, 3, 0.2)), 0.8, 5) + 3)
    land = (YY >= np.round(line)[None, :]) & (YY < 101)
    pixel.paint(img, land, far_leaf[1])
    pixel.paint(img, land & (YY < np.round(line)[None, :] + 2), far_leaf[2])
    # The two arms of the horseshoe, one behind the other
    for bay, high, shape, foot, part, size, seed in ((150, 46, 0.72, 126, 0.42, (3, 6), 6), (118, 40, 0.62, 146, 0.24, (4, 8), 8)):
        x = np.arange(W)
        reach = np.abs(x - 320) / 320  # 0 in the middle of the bay, 1 at the seam
        rise = np.clip((reach - bay / 320) / (1 - bay / 320), 0, 1) ** shape
        line = foot - rise * high + periodic(((3, 3.4, 0.3), (7, 1.8, 0.7)), 1.4, seed) * np.minimum(1, rise * 4)
        land = (YY >= np.round(line)[None, :]) & (YY < foot + 2) & (rise > 0)[None, :]
        leaf = [mix(c, HAZE, part) for c in RAMPS["leaf"][:4]]
        pixel.paint(img, land, leaf[1])
        trees(img, land, leaf[1:4] if part > 0.3 else leaf[0:3], 210, size, seed)
        if part > 0.3:
            for middle, half, y in ((40, 74, 96), (24, 104, 108), (604, 66, 90), (612, 96, 102), (590, 62, 114)):
                terrace_row(img, middle, half, y, 0.46, (7, 12, 8, 13), seed + y + middle)
                gardens(img, middle, half, y, leaf[1:4], 9, (2, 3.6), seed + y)
        else:
            for middle, half, y in ((44, 84, 122), (52, 128, 136), (600, 78, 124), (588, 122, 137)):
                terrace_row(img, middle, half, y, 0.28, (9, 15, 10, 16), seed + y + middle)
                gardens(img, middle, half, y, leaf[1:4], 8, (2.4, 4.4), seed + y)
    tower = pixel.new(W, H)
    harbor.bell_tower(tower)
    rolled(img, np.roll(tower, 2, axis=0), 88 - 320, 0.3)
    # The quay runs along the foot of both arms
    wall = pixel.new(W, H)
    rock = RAMPS["rock"]
    quay = (np.abs(XX - 320) > 108) & (YY >= 141) & (YY < 153)
    pixel.paint(wall, quay, rock[2])
    pixel.paint(wall, quay & (YY < 143), rock[4])
    pixel.paint(wall, quay & ((YY - 143) % 4 == 3), rock[1])
    pixel.paint(wall, quay & (YY > 143) & ((XX + (YY - 143) // 4 % 2 * 5) % 10 == 0), rock[1])
    pixel.paint(wall, quay & (YY > 150), rock[0])
    rolled(img, wall, 0, 0.3)
    for x, side, load in ((150, 1, "coral"), (492, -1, "mint"), (24, -1, "mint")):
        layer = pixel.new(W, H)
        harbor.crane(layer, 320, 143, side, load)
        rolled(img, layer, x - 320, 0.32)
    # Tall ships, the near ones larger in the water
    canvas = [RAMPS["canvas"][0], RAMPS["canvas"][2], RAMPS["canvas"][3], "#fff3d0"]
    for x, water, side, sail, part in ((268, 150, -1, harbor.CREAM, 0.4), (388, 158, 1, canvas, 0.34), (210, 168, 1, canvas, 0.26), (470, 170, -1, harbor.CREAM, 0.26), (616, 166, 1, harbor.CREAM, 0.26)):
        layer = pixel.new(W, H)
        harbor.ship(layer, 320, water, side, sail)
        for k in range(-34, 35, 3):  # foam along the hull, and a broken reflection
            pixel.rect(layer, 320 + k, water + (k * 7) % 2, 2, 1, "#eafcff")
            if (k * 5) % 7 < 3:
                pixel.rect(layer, 320 + k, water + 3 + (k * 3) % 5, 5, 1, "#2f4f74")
        rolled(img, layer, x - 320, part)
    for x, y in ((330, 124), (300, 112), (360, 114), (560, 186), (96, 190), (330, 190)):  # small sails
        layer = pixel.new(W, H)
        big = y > 160
        rows = "...w....\n..ww....\n..wwl...\n.wwwl...\n.wwwll..\nwwwwlll.\n...k....\nkkkkkkkk\n.kkkkkk." if big else "..w..\n.ww..\n.wwl.\nwwwll\nkkkkk"
        pixel.grid(layer, 320, y - 9, rows, {"w": "#fff6de", "l": "#e2cfa8", "k": "#6b4238"})
        rolled(img, layer, x - 320, 0.18 if big else 0.4)
    # The lower town: roofs right under the runner, one row behind the other
    for foot, part, sizes, seed in ((214, 0.52, (13, 22, 12, 20), 41), (238, 0.42, (16, 28, 14, 24), 43)):
        lower_town(img, foot, part, sizes, seed)
    return img


def lower_town(img: np.ndarray, foot: int, far: float, sizes: tuple[int, int, int, int], seed: int) -> None:
    rng = np.random.default_rng(seed)
    walls = [harbor.CORAL, harbor.CREAM, harbor.MINT, harbor.CREAM]
    x, last = 0, -1
    while x < W - 4:
        w, h = int(rng.integers(sizes[0], sizes[1])), int(rng.integers(sizes[2], sizes[3]))
        if W - x - w < sizes[0] + 4:  # the last house fills what is left before the first one
            w = W - x - 4
        pick = int(rng.integers(0, 4))
        pick = (pick + 1) % 4 if pick == last else pick
        last = pick
        layer = pixel.new(W, H)
        harbor.house(layer, 300, foot, w, h, walls[pick], rng, far)
        layer[foot:foot + 20, 298:303 + w] = 0
        pixel.rect(layer, 299, foot, w + 2, H - foot, mix(walls[pick][1], HAZE, far))
        rolled(img, layer, x + 2 - 300)
        x += w + 4


def main() -> None:
    tiles()
    img = backdrop()
    pixel.save(img, "story/canopy_race.png")
    print("canopy_race:", len(np.unique(img.reshape(-1, 4), axis=0)), "colors")


if __name__ == "__main__":
    main()
