"""Where Crown Reef can be walked on dry feet: planks for wading, the old raised reef that is rock today, and the honey
stone wall of the harbor with the stair that leads down into the lagoon. Used by make_tiles_crownhaven.py.
"""

from __future__ import annotations

import numpy as np

import ground
import palette
import pixel
import tiles
from reef_coral import FOUR, tint, waterline
from reef_ground import CALM_SAND, CALM_SHALLOW, LAGOON, SAND_RAMP, _lay
from reef_wreck import BLUE, BRASS
from shipwright import Yard, chance, ground_shadow
from tiles import PAD, T, Bank, facing, wide

RAMP, mix = palette.RAMPS, palette.mix
LINE = palette.LINE_OF
BOARD, HONEY, GARDEN = RAMP["bleached"], RAMP["palace_stone"], RAMP["palace_garden"]
ROCK = ["#6a5262", "#a68b84", "#d3bda5", "#ebdbbf", "#fbf3df"]  # coral that has stood in the sun for ten thousand years
for _shade in ROCK:
    LINE.setdefault(pixel.rgb(_shade), ROCK[0])


# Planks ----------------------------------------------------------------------------------------------

def planks(look: int) -> np.ndarray:
    """Boards across the way, silver from salt. Not two of them are equally long."""
    img = ground.flat(BOARD[2])
    for row in range(4):
        y = row * 4
        tone = (BOARD[2], BOARD[3], mix(BOARD[2], BOARD[1], 0.25), mix(BOARD[2], BOARD[3], 0.5))[(row * 3 + look * 2) % 4]
        pixel.rect(img, 0, y, T, 3, tone)
        pixel.rect(img, 0, y, T, 1, mix(tone, BOARD[4], 0.45))
        pixel.rect(img, 0, y + 3, T, 1, mix(BOARD[0], LAGOON[0], 0.35))
        grain = int(chance(row, look, 3)) % 11
        pixel.rect(img, grain, y + 1, 4, 1, mix(tone, BOARD[1], 0.45))
        for x in (3, 12):
            pixel.put(img, x, y + 1, BOARD[0])
    if look == 1:  # a gap with water in it
        pixel.rect(img, 6, 8, 5, 3, LAGOON[1])
        pixel.rect(img, 6, 8, 5, 1, BOARD[0])
        pixel.put(img, 8, 9, LAGOON[3])
    if look == 2:
        ground.stamp(img, 9, 5, ".g.\ngGg", {"g": GARDEN[2], "G": GARDEN[1]})
    return img


def plank_side(mask: int, frame: int, number: int) -> np.ndarray:
    """Ragged ends to the left and right, a thick front board, and the shadow on the bottom."""
    img = wide(CALM_SHALLOW[0])
    yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
    ragged = np.array([0, 0, 0, 0, 2, 2, 2, 2, 1, 1, 1, 1, 2, 2, 2, 2])[yy % T]
    wood = np.ones(xx.shape, bool)
    if not mask & tiles.WEST:
        wood &= xx >= 1 + ragged
    if not mask & tiles.E:
        wood &= xx < 15 - (2 - ragged)
    if not mask & tiles.S:
        wood &= yy < 13
    shade = (pixel.shift(wood, 2, 2) | pixel.shift(wood, 1, 1) | pixel.shift(wood, 0, 3)) & ~wood
    pixel.paint(img, shade, mix(LAGOON[1], LAGOON[2], 0.35))
    _lay(img, wood, wide(planks(number % 3 if number % 5 else 1)))
    pixel.paint(img, facing(wood, -1, 0), BOARD[1])
    pixel.paint(img, facing(wood, 1, 0), BOARD[0])
    if not mask & tiles.S:
        pixel.paint(img, wood & (yy == 11), BOARD[1])
        pixel.paint(img, wood & (yy == 12), BOARD[0])
        pixel.paint(img, ~wood & (yy == 14) & ((xx + number) % 5 < 3), LAGOON[3])
    if not mask & tiles.N:
        pixel.paint(img, wood & (yy == 0), BOARD[0])
    return img


# Rock ------------------------------------------------------------------------------------------------

FOSSILS = (".aa.\na..a\na..a\n.aa.", "a.a\n.a.\na.a", ".aaa.\na.a.a\n.aaa.")


def rock_face(look: int) -> np.ndarray:
    """The side of the raised reef: soft beds, holes that the sea has eaten, and the rings of corals long dead."""
    img = ground.flat(ROCK[2])
    for y, shade in ((0, ROCK[3]), (1, mix(ROCK[2], ROCK[3], 0.6)), (6, ROCK[1]), (7, ROCK[3]), (12, mix(ROCK[1], ROCK[2], 0.4)), (13, mix(ROCK[2], ROCK[3], 0.7))):
        for x in range(T):
            pixel.put(img, x, (y + (0, 0, 1, 1, 1, 0, 0, -1)[(x // 2 + y) % 8]) % T, shade)
    for i in range(4):
        a, b = int(chance(i, look, 11)), int(chance(i, look, 12))
        x, y = a % 12 + 1, b % 12 + 1
        pixel.rect(img, x, y, 2 + a % 2, 2, ROCK[1])
        pixel.rect(img, x, y, 2 + a % 2, 1, ROCK[0])
        pixel.rect(img, x, y + 2, 2 + a % 2, 1, ROCK[4])
    if look != 1:
        ground.stamp(img, (9, 0, 3, 7)[look], (8, 0, 2, 9)[look], FOSSILS[look % 3], {"a": mix(ROCK[1], ROCK[2], 0.35)})
    return img


def rock_top(look: int) -> np.ndarray:
    img = ground.flat(ROCK[3])
    soft, pale = mix(ROCK[2], ROCK[3], 0.45), mix(ROCK[3], ROCK[4], 0.6)
    marks = (((3, 4, FOSSILS[0], soft), (11, 11, "aa", soft)), ((9, 3, "aaa\n.a.", soft), (4, 11, "aa\na.", pale)), ((10, 9, FOSSILS[2], soft), (3, 3, "aa", pale)), ((5, 7, "a.a\n.a.", soft),))[look]
    for x, y, rows, shade in marks:
        ground.stamp(img, x, y, rows, {"a": shade})
    if look == 1:
        ground.stamp(img, 8, 10, "g..g\nGgG.\n.G..", {"g": GARDEN[3], "G": GARDEN[2]})
    if look == 3:  # rain in a hollow
        ground.stamp(img, 8, 2, ".bbb.\nbwwab\nbaaab\n.bbb.", {"a": LAGOON[2], "w": LAGOON[4], "b": ROCK[2]})
    return img


TOP = [rock_top(look) for look in range(4)]
RIM = Bank(2.2, [0.8, 1.2, 1.0, 0.3, -0.5, -0.9, -0.6, 0.1, 0.7, 0.9, 0.4, -0.3, -0.8, -0.8, -0.2, 0.4], 3)


def rock_rim(under: str):
    """The top of the rock. In the south its lip hangs over the face below."""
    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        rest = mask | tiles.S
        for corner, side in ((tiles.SE, tiles.E), (tiles.SW, tiles.WEST)):
            rest = rest | corner if rest & side else rest & ~corner
        d = RIM.distance(rest)
        yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
        img = wide(CALM_SHALLOW[frame] if under == "shallow" else CALM_SAND)
        top = d > 0
        low = LAGOON[1] if under == "shallow" else SAND_RAMP[1]
        pixel.paint(img, (pixel.shift(top, 1, 1) | pixel.shift(top, 0, -1) | pixel.shift(top, -1, 0)) & ~top, low)
        if under == "shallow":
            pixel.paint(img, ~top & (d > -2.6 - (frame % 2) * 0.6) & ((xx * 3 + yy * 5 + frame) % 7 < 4), LAGOON[4])
        _lay(img, top, wide(TOP[(0, 2)[number % 2]]))
        pixel.paint(img, top & (d < 1.8), ROCK[2])
        pixel.paint(img, facing(top, -1, 0) | facing(top, 0, -1), ROCK[4])
        pixel.paint(img, facing(top, 1, 0), ROCK[1])
        if not mask & tiles.S:
            edge = 11 + np.array([0, 0, 1, 1, 0, 0, -1, 0, 0, 1, 1, 0, 0, 0, -1, -1])[xx % T]
            lip = top & (yy >= edge)
            pixel.paint(img, lip, ROCK[2])
            pixel.paint(img, lip & (yy == edge), ROCK[4])
            pixel.paint(img, lip & (yy >= 14), ROCK[1])
            pixel.paint(img, lip & (yy >= 15), ROCK[0])
        return img
    return paint


FACE = Bank(1.6, [0.4, 0.6, 0.2, -0.3, -0.4, 0.0, 0.5, 0.3, -0.2, -0.5, -0.3, 0.2, 0.6, 0.4, -0.1, -0.2], 3)


def rock_foot(under: str):
    """The foot of the rock: hollowed by the waves, dark and wet, with foam that comes and goes."""
    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        full = mask | tiles.N | tiles.S
        for corner, side in ((tiles.NE, tiles.E), (tiles.NW, tiles.WEST), (tiles.SE, tiles.E), (tiles.SW, tiles.WEST)):
            full = full | corner if full & side else full & ~corner
        yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
        stone = FACE.distance(full) > 0
        ends = not mask & tiles.S
        bend = np.array([0, 1, 1, 0, 0, -1, 0, 0, 1, 1, 1, 0, -1, -1, 0, 0])[xx % T]
        if ends:
            stone &= yy < 11 + bend
        sea = under == "shallow"
        img = wide(CALM_SHALLOW[frame] if sea else CALM_SAND)
        pixel.paint(img, (pixel.shift(stone, 1, 1) | pixel.shift(stone, 0, 2) | pixel.shift(stone, 1, 0)) & ~stone, LAGOON[1] if sea else SAND_RAMP[1])
        _lay(img, stone, wide(rock_face(number % 4)))
        pixel.paint(img, facing(stone, -1, 0), ROCK[4])
        pixel.paint(img, facing(stone, 1, 0), ROCK[0])
        if ends:
            pixel.paint(img, stone & (yy > 5 + bend) & ((xx + yy) % 5 > 0), mix(ROCK[1], GARDEN[1], 0.35) if sea else ROCK[1])
            pixel.paint(img, stone & (yy > 8 + bend), ROCK[0])
            if sea:
                reach = 12 + (0, 1, 1, 0)[frame]
                pixel.paint(img, ~stone & (yy == reach + bend) & ((xx * 3 + frame) % 7 < 5), LAGOON[4])
                pixel.paint(img, ~stone & (yy == reach + 2 + bend) & ((xx * 5 + frame) % 7 < 3), LAGOON[3])
        return img
    return paint


# The harbor ------------------------------------------------------------------------------------------

def step(look: int) -> np.ndarray:
    """A tread of honey stone, worn hollow in the middle."""
    img = ground.flat(HONEY[2])
    for y in (0, 8):
        pixel.rect(img, 0, y, T, 5, HONEY[3])
        pixel.rect(img, 0, y, T, 1, HONEY[4])
        pixel.rect(img, 0, y + 5, T, 2, mix(HONEY[1], HONEY[2], 0.4))
        pixel.rect(img, 0, y + 7, T, 1, mix(HONEY[0], HONEY[1], 0.5))
        x = (5 + y + look * 6) % T
        pixel.rect(img, x, y + 1, 1, 4, HONEY[2])
    pixel.rect(img, 3 + look * 4, 2, 5, 1, HONEY[2])
    return img


def _masonry(img: np.ndarray, y0: int, y1: int, seed: int) -> None:
    w = img.shape[1]
    for k, y in enumerate(range(y0, y1, 8)):
        x = -(k % 2) * 8
        while x < w:
            long = 16 if x < 0 or x + 32 > w else 12 + int(chance(x, k, seed)) % 9
            if w - x - long < 8:
                long = max(w - x + (k % 2) * 8, 4) if k % 2 == 0 else w - 8 - x + 16
            luck = int(chance(x + 40, k, seed + 1))
            tone = HONEY[2] if x < 0 or x + long >= w else mix(HONEY[2], HONEY[3], 0.55) if luck < 80 else mix(HONEY[2], HONEY[1], 0.25) if luck > 200 else HONEY[2]
            tall = min(8, y1 - y)
            for px in range(max(x, 0), min(x + long, w)):
                pixel.rect(img, px, y, 1, tall, tone)
                pixel.put(img, px, y, HONEY[3])
                pixel.put(img, px, y + tall - 1, mix(HONEY[1], HONEY[2], 0.3))
            if 0 < x + long - 1 < w:
                pixel.rect(img, x + long - 1, y, 1, tall, mix(HONEY[1], HONEY[2], 0.3))
            x += long


def harbor_wall(look: int, frame: int) -> np.ndarray:
    """Four tiles of the sea wall: the edge of the quay, honey stone, weed, and the lagoon that slaps against it."""
    w, h = 64, 64
    img = pixel.new(w, h)
    for y, tall, shade in ((0, 9, HONEY[3]), (9, 2, HONEY[4]), (11, 3, HONEY[2]), (14, 1, HONEY[0])):
        pixel.rect(img, 0, y, w, tall, shade)
    for x in range(0, w, 16):
        pixel.rect(img, x + 15, 0, 1, 14, HONEY[1])
    _masonry(img, 15, 55, 30 + look)
    pixel.rect(img, 0, 15, w, 2, mix(HONEY[1], HONEY[0], 0.3))  # what the coping throws
    yy, xx = np.mgrid[0:h, 0:w]
    wet = (yy >= 42) & (yy < 55)
    pixel.paint(img, wet & (chance(xx // 2, yy, 6) < (yy - 41) * 17), mix(HONEY[1], GARDEN[1], 0.5))
    pixel.paint(img, (yy >= 52) & (yy < 55), mix(HONEY[0], GARDEN[0], 0.5))
    if look == 0:  # a ring for boats
        ring = Yard(4, 4).grid(".yy.\ny..y\ny..y\n.yy.", {"y": BRASS[3]}, 30, 28)
        pixel.over(img, pixel.outline(ring * (ring[..., 3:] == 255), LINE))
        pixel.rect(img, 30, 26, 4, 3, BRASS[1])
    if look == 1:  # a drain with a lion's worth of green under it
        pixel.rect(img, 27, 28, 10, 9, HONEY[0])
        pixel.rect(img, 28, 29, 8, 8, "#2b2036")
        pixel.rect(img, 28, 34, 8, 3, LAGOON[1])
        for y in range(37, 55):
            for x in range(29, 35):
                if (x + y * 2 + frame * 3) % 5 < 3:
                    pixel.put(img, x, y, LAGOON[3] if (x + y + frame) % 3 else LAGOON[4])
    pixel.rect(img, 0, 55, w, 9, LAGOON[2])
    for y in range(55, 64):  # the shadow of the wall on the water
        for x in range(w):
            if (x + y * 2) % 4 < (4 if y < 57 else 3 if y < 60 else 1):
                pixel.put(img, x, y, mix(LAGOON[1], LAGOON[2], 0.4))
    line = 56 + (0, 0, 1, 1)[frame]
    for x in range(w):
        if (x * 3 + frame * 2) % 16 < 11:
            pixel.put(img, x, line, LAGOON[4])
        if (x * 5 + frame * 3) % 16 < 6:
            pixel.put(img, x, line + 3, LAGOON[3])
    return img


def harbor_stair() -> np.ndarray:
    """The stair from the quay down into the lagoon, four tiles wide, between two posts for lamps. The last steps are
    under water, and people take off their shoes on the one before."""
    w, h = 96, 80
    img = pixel.new(w, h)
    x0, x1 = 16, 80
    for k in range(9):
        y = 2 + k * 8
        shade = [HONEY[3], HONEY[4], HONEY[2]] if k < 7 else [mix(HONEY[2], LAGOON[2], 0.45), mix(HONEY[3], LAGOON[3], 0.5), mix(HONEY[1], LAGOON[1], 0.55)]
        pixel.rect(img, x0, y, x1 - x0, 8, shade[0])
        pixel.rect(img, x0, y, x1 - x0, 1, shade[1])
        pixel.rect(img, x0, y + 5, x1 - x0, 3, shade[2])
        pixel.rect(img, x0, y + 7, x1 - x0, 1, mix(HONEY[1], HONEY[0], 0.3) if k < 7 else LAGOON[1])
        for x in range(x0 + 9 + (k % 2) * 7, x1, 18):
            pixel.rect(img, x, y + 1, 1, 6, shade[2])
        if k < 7:
            pixel.rect(img, 38 + k % 3, y + 2, 20, 1, HONEY[2])
    pixel.rect(img, x0, 0, x1 - x0, 2, HONEY[3])
    for x, dx in ((x0, 1), (x1 - 3, -1)):  # the sides of the opening
        pixel.rect(img, x, 11, 3, 47, HONEY[1])
    for y in range(74, 80):
        for x in range(x0, x1):
            if (x + y) % 2 and y > 76:
                img[y, x] = 0
    f = Yard(6, 5)
    layers = [img]
    for cx in (16, 80):
        post = pixel.new(w, h)
        pixel.rect(post, cx - 7, 27, 14, 33, HONEY[2])
        pixel.rect(post, cx - 7, 27, 3, 33, HONEY[3])
        pixel.rect(post, cx + 4, 27, 3, 33, HONEY[1])
        pixel.rect(post, cx - 9, 25, 18, 4, HONEY[3])
        pixel.rect(post, cx - 9, 25, 18, 1, HONEY[4])
        pixel.rect(post, cx - 9, 28, 18, 1, HONEY[1])
        pixel.rect(post, cx - 9, 54, 18, 6, HONEY[2])
        pixel.rect(post, cx - 9, 54, 18, 1, HONEY[4])
        pixel.grid(post, cx - 4, 36, "y.y.y.y\nyyyyyyy\n...y...\n.yyyyy.\n...y...\ny..y..y\n.yyyyy.", {"y": BLUE[2]})
        layers.append(f.layer(post))
    out = layers[0]
    for post in layers[1:]:
        pixel.over(out, pixel.outline(post * (post[..., 3:] == 255), LINE))
    for y in range(60, 66):
        for cx in (16, 80):
            for x in range(cx - 10, cx + 11):
                if (x + y * 2) % 4 < 3 and not (x0 <= x < x1):
                    pixel.put(out, x, y, mix(LAGOON[1], LAGOON[2], 0.4))
    return out


def foot_wash(frame: int) -> np.ndarray:
    """The line of the water on the stair."""
    img = pixel.new(64, 16)
    for x in range(64):
        y = 6 + (0, 1, 2, 1)[frame] + (0, 0, 1, 1, 1, 0, 0, -1)[(x // 3 + frame) % 8]
        if (x * 3 + frame) % 11 < 9:
            pixel.put(img, x, y, LAGOON[4])
        if (x * 5 + frame * 2) % 9 < 4:
            pixel.put(img, x, y + 2, LAGOON[3])
    return img


def shoes() -> np.ndarray:
    """Two pairs of shoes on a dry stone. One pair is very good and one pair is very small."""
    f = Yard(2, 1)
    big = f.grid("bb..bb\nbbb.bbb\nbyyb.yyb", {"b": BLUE[1], "y": BRASS[3]}, 4, 7)
    small = f.grid("rr.rr\nrrrrrr", {"r": RAMP["bougainvillea"][2]}, 18, 9)
    return ground_shadow(pixel.stack([big, small], LINE), 14, 12, 11, 1.6)


def add_to(page) -> None:
    page.new_row()
    page.ground("pier", [planks(v) for v in range(3)])
    page.ground("cliff", [rock_face(v) for v in range(4)])
    page.ground("cliff_top", TOP)
    page.ground("stairs", [step(v) for v in range(2)])
    page.edge("pier/shallow", plank_side)
    page.same_edge("pier/deep", "pier/shallow")
    page.edge("cliff_top/shallow", rock_rim("shallow"), 4)
    page.same_edge("cliff_top/cliff", "cliff_top/shallow")
    page.edge("cliff/shallow", rock_foot("shallow"), 4)
    page.edge("cliff/sand", rock_foot("sand"))
    page.thing("harbor_wall", [[harbor_wall(0, f) for f in FOUR]])
    page.thing("harbor_wall_b", [[harbor_wall(1, f) for f in FOUR]])
    page.thing("harbor_wall_c", [[harbor_wall(2, f) for f in FOUR]])
    page.thing("harbor_stair", harbor_stair())
    page.thing("harbor_stair_wash", [[foot_wash(f) for f in FOUR]])
    page.thing("shoes", shoes())
