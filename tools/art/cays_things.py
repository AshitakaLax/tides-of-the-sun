"""What stands on the treasure cays: small islands at the end of the chart, each of them good for one hour alone.

`make_tiles_cays.py` puts it on a page. Teakettle Cay has a rock that looks like a kettle, and whistles like one when the
wind goes through it. Long Nap Cay has two palms and one hammock, which is nobody's.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from houses import RAMP, blend
from raft_furniture import GOLD, INK, PAPER, PEARL, PINK, ROPE, SAIL, SWING, VIOLET, WOOD
from rig import Rig
from rooms import Room
from tiles import Page

LINE = palette.LINE_OF
ROCK, GRASS, PALM, GLOW, SAND, LAGOON, SHALLOW, CORAL = (RAMP[n] for n in ("cay_rock", "cay_grass", "cay_palm", "star_glow", "star_sand", "star_lagoon", "star_shallow", "star_coral"))
FUR, SCARF, PAINT = RAMP["redbrown"], RAMP["red"], RAMP["raft_paint"]
BRASS, DECK, HULL, TEAL = RAMP["brass"], RAMP["ship_deck"], RAMP["ship_hull"], RAMP["harbor_teal"]


def shaded(img: np.ndarray, cx: float, cy: float, rx: float, ry: float, color: str) -> np.ndarray:
    """A shadow on the ground, in every other pixel, behind what is already drawn."""
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    m = ((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / ry) ** 2 <= 1
    pixel.paint(img, m & (img[..., 3] == 0) & ((xx + yy) % 2 == 0), color)
    return img


# Palms -----------------------------------------------------------------------------------------------

FRONDS = ((200, 19, 15, 0), (-25, 20, 16, 0), (250, 15, 4, 0), (-70, 16, 5, 1), (165, 21, 10, 1), (15, 21, 12, 1), (225, 20, 9, 1), (-48, 19, 8, 1), (120, 13, 6, 1), (62, 13, 7, 0))


def palm(trunk: list[tuple[float, float]], frame: int, knot: tuple[float, float] | None = None, nuts: int = 3, wide_as: int = 48) -> np.ndarray:
    """A palm along the given line, from its foot to its crown. `knot`: a rope is tied around it there."""
    f = Rig(wide_as, 64)
    sway = (0, 0.8, 1.4, 0.8)[frame]
    crown = (trunk[-1][0] + sway, trunk[-1][1])
    points = [*trunk[:-1], crown]
    wide = [6.4, 4.8, 4.2, 3.8][:len(points)] if len(points) <= 4 else [6.4, 5.0, 4.6, 4.2, 3.8]
    bark = f.limb(points, wide, "star_driftwood", lit=1, dark=2)
    body = f.limb_mask(points, wide)
    for y in range(24, 61, 4):
        row = np.zeros_like(body)
        row[y] = body[y]
        pixel.paint(bark, row, WOOD[1])
    layers = [bark]
    if knot:
        x, y = knot
        for k in range(3):
            row = np.zeros_like(body)
            row[int(y) - 1 + k] = body[int(y) - 1 + k]
            pixel.paint(bark, row, ROPE[(4, 3, 1)[k]])
    for angle, length, droop, tone in FRONDS:
        a = math.radians(angle)
        spots, widths = [], []
        for i in range(7):
            t = i / 6
            spots.append((crown[0] + steady.cos(a) * length * t + sway * t * 1.6, crown[1] + steady.sin(a) * length * t * 0.8 + droop * t * t))
            widths.append((2.0, 4.2, 5.2, 5.2, 4.4, 3.2, 1.6)[i])
        mask = f.limb_mask(spots, widths)
        spine = np.zeros_like(mask)
        for p, q in zip(spots, spots[1:]):
            spine |= f.stroke(p, q)
        xx = np.mgrid[0:64, 0:wide_as][1]
        mask &= ~((pixel.shift(spine, 0, 2) | pixel.shift(spine, 0, 3)) & (xx % 3 == 0))
        img = pixel.new(wide_as, 64)
        pixel.paint(img, mask, PALM[2] if tone else PALM[1])
        pixel.paint(img, mask & pixel.shift(spine, 0, 1), PALM[1])
        pixel.paint(img, mask & pixel.shift(spine, 0, -1), PALM[3] if tone else PALM[2])
        pixel.paint(img, mask & spine, PALM[4] if tone else PALM[3])
        layers.append(pixel.inner_line(img, LINE))
    for x, y in ((-3, 2), (1, 3), (-1, 5))[:nuts]:
        layers.append(f.grid(".32.\n3221\n2211\n.11.", palette.keys(**{"0123": "star_driftwood"}), crown[0] + x - 1, crown[1] + y - 1))
    return shaded(pixel.stack(layers, LINE), trunk[0][0] + 1, 60.5, 12, 3.2, SAND[0])


TREE = [(21, 61), (21, 48), (22, 34), (23.4, 19)]
# The two that hold the hammock. They lean to each other a little, and a good deal more once Sophie has lain down.
EASY = [(31, 61), (35, 48), (37, 38), (36, 28), (32, 18)]
BENT = [(31, 61), (37, 50), (40, 41), (41, 31), (40, 20)]


def mirrored(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    return [(63 - x, y) for x, y in points]


# Nobody's hammock ------------------------------------------------------------------------------------

STRIPES = (PINK, SAIL, PAINT, SAIL, PINK)


def cloth(f: Room, top: float, back: float, front: float, shift: float = 0.0) -> tuple[np.ndarray, np.ndarray]:
    """The far edge and the near edge of a hanging cloth: masks of its inside and of its outside."""
    t = np.clip((f.xx + 0.5 - shift * steady.sin(np.pi * f.xx / f.w) - 5) / (f.w - 10), 0, 1)
    belly = steady.power(steady.sin(np.pi * t), 0.8)
    a, b = top + back * belly, top + front * belly
    lip = top + (back + (front - back) * 0.52) * belly
    span = (f.xx >= 5) & (f.xx < f.w - 5)
    return span & (f.yy >= a) & (f.yy < lip), span & (f.yy >= lip) & (f.yy < b + 0.8)


def hammock(sophie: bool, frame: int) -> np.ndarray:
    """Between the two trunks, four tiles wide. The knots are drawn on the palms."""
    f = Room(4, 2)
    top = 11 if sophie else 7
    push = 0 if sophie else (0, 1.6, 0, -1.6)[frame]
    inside, outside = cloth(f, top, 7 if sophie else 8, 20 if sophie else 18, push)
    img = pixel.new(f.w, f.h)
    pixel.paint(img, inside, blend(SAIL[1], PINK[1], 0.35))
    pixel.paint(img, inside & (f.yy % 3 == 0), blend(SAIL[1], PINK[1], 0.7))
    for x in range(f.w):
        column = np.flatnonzero(outside[:, x])
        for k, y in enumerate(column):
            r = STRIPES[min(4, int((k + 0.5) * 5 / max(len(column), 1)))]
            color = r[3] if k == 0 else r[2]
            if x > f.w * 0.72 or k >= len(column) - 1:
                color = r[1] if k >= len(column) - 1 else blend(r[2], r[1], 0.35)
            pixel.put(img, x, int(y), color)
    ropes = pixel.new(f.w, f.h)
    for x0, x1, step in ((0, 9, 1), (f.w - 1, f.w - 10, -1)):
        for end in (top, top + 3, top + 6):
            pixel.paint(ropes, f.stroke((x0, top - 1), (x1, end)), ROPE[3 if end != top + 3 else 2])
    layers = [f.layer(ropes, line=False)]
    if not sophie:
        tassels = f.dots([(x, y, PAPER[3]) for x in range(12, 54, 4) for y in np.flatnonzero(outside[:, x])[-1:] + 1])
        out = f.end([*layers, f.layer(img), tassels])
        return shaded(out, 32, 30, 20, 1.8, SAND[0])
    behind = np.where(inside[..., None], img, 0).astype(np.uint8)
    before = np.where(outside[..., None], img, 0).astype(np.uint8)
    puff = (0, 0, 1, 1)[frame]
    # A large brown dog, asleep with her chin on the edge. Everything about her hangs down.
    back = f.oval(37, 17 - puff * 0.6, 17, 9.4 + puff * 0.6)
    body = f.fill((back, FUR[2]), (back & (f.yy < 11 - puff), FUR[3]), (back & ~f.oval(32, 12, 20, 11), FUR[1]), (f.oval(47, 14, 6, 5) & back & (f.xx > 47), FUR[1]))
    tail = f.fill((f.stroke((53, 14), (58, 10 + puff)) | f.stroke((53, 15), (59, 11 + puff)) | f.stroke((54, 13), (58, 9 + puff)), FUR[2]), (f.stroke((54, 13), (58, 9 + puff)), FUR[3]))
    scarf = f.fill((f.shape([(21, 10), (27, 9), (29, 20), (22, 22)]), SCARF[2]), (f.shape([(21, 10), (24, 9), (25, 21), (22, 22)]), SCARF[3]), (f.shape([(26, 8), (33, 5), (32, 10)]), SCARF[1]), (f.shape([(27, 9), (34, 9), (30, 12)]), SCARF[2]))
    skull = f.oval(16, 14 + puff * 0.4, 8.6, 7.4)
    muzzle = f.oval(9.6, 17.4 + puff * 0.4, 5.6, 4.4)
    head = f.fill((skull | muzzle, FUR[2]), (skull & (f.yy < 11), FUR[3]), (f.oval(13, 10, 4, 2.4) & skull, FUR[3]), (muzzle & (f.yy < 16), FUR[3]), (muzzle & (f.yy > 20), FUR[1]),
                  (f.box(4, 14, 4, 3), "#2c2230"), (f.box(5, 14, 1, 1), "#8c8292"), (f.box(12, 13, 4, 1) | f.box(11, 12, 1, 1) | f.box(16, 12, 1, 1), "#3a1c22"), (f.stroke((6, 19), (13, 20)) | f.box(14, 19, 1, 1), "#3a1c22"))
    ear = f.fill((f.shape([(17, 7), (23, 8), (24, 17), (21, 19), (18, 14)]), FUR[1]), (f.shape([(17, 7), (20, 8), (20, 14), (18, 13)]), blend(FUR[1], FUR[2], 0.4)))
    paw = f.fill((f.box(27, 19, 5, 10) | f.oval(29.5, 28, 3, 2.6), FUR[2]), (f.box(27, 19, 1, 9), FUR[3]), (f.oval(29.5, 28.6, 3, 2.2), "#f4ede4"), (f.box(29, 28, 1, 2), FUR[1]))
    out = f.end([*layers, f.layer(behind), tail, body, scarf, f.layer(before), head, ear, paw])
    sleep = pixel.new(f.w, f.h)
    if frame in (1, 2):
        pixel.grid(sleep, 1, 5 - frame, "zzzz\n..z.\n.z..\nzzzz", {"z": PAPER[4]})
    pixel.over(sleep, out)
    return shaded(sleep, 32, 30.6, 24, 1.8, SAND[0])


# The kettle ------------------------------------------------------------------------------------------

def kettle_rock() -> np.ndarray:
    """The sea made it, and took its time: a belly, a lid, a handle that is an arch, and a spout with a hole.
    It is a rock first and a kettle second, so nothing about it is quite round."""
    f = Room(6, 5)
    r = ROCK
    body = f.shape([(23, 44), (29, 37), (38, 34), (52, 33), (63, 37), (71, 45), (73, 56), (70, 66), (73, 72), (68, 77), (24, 77), (20, 72), (23, 66), (19, 54)])
    spout = f.shape([(66, 48), (75, 46), (80, 38), (82, 31), (87, 29), (92, 31), (90, 40), (86, 50), (79, 60), (70, 66)])
    arch = f.shape([(23, 42), (22, 28), (26, 18), (34, 10), (45, 7), (57, 9), (66, 16), (70, 27), (69, 40), (61, 38), (62, 29), (58, 21), (50, 16), (42, 17), (34, 22), (31, 30), (32, 38)])
    lid = f.shape([(33, 34), (38, 29), (46, 28), (55, 29), (61, 34), (55, 38), (39, 38)])
    knob = f.shape([(43, 28), (42, 24), (46, 21), (51, 22), (52, 27), (49, 29)])

    def rough(mask: np.ndarray, seed: int) -> list[tuple[np.ndarray, str]]:
        """Facets: a lit side, a dark side, and weathered spots between them."""
        lit = mask & ~pixel.shift(mask, 3, 2)
        dark = mask & ~pixel.shift(mask, -4, -2)
        spots = (((f.xx // 3) * 5 + (f.yy // 2) * 7 + seed) % 11 == 0) & mask
        return [(mask, r[2]), (lit, r[3]), (mask & ~pixel.shift(mask, 1, 1), r[4]), (dark, r[1]), (spots & ~dark, blend(r[2], r[1], 0.4)), (spots & lit, r[2])]

    layers = [f.fill(*rough(arch, 2), (f.stroke((28, 17), (32, 22)) | f.stroke((63, 13), (60, 19)), r[1]), (f.stroke((29, 17), (33, 22)), r[3])),
              f.fill(*rough(spout, 5), (f.shape([(82, 31), (87, 29), (92, 31), (88, 33)]), r[0]), (f.stroke((79, 44), (86, 48)), r[1]))]
    glow = f.shape([(25, 45), (31, 39), (46, 37), (50, 43), (44, 54), (30, 58), (24, 54)]) & body
    skin = [(body, r[2]), (glow, r[3]), (f.shape([(28, 44), (34, 40), (42, 41), (36, 49), (29, 51)]), blend(r[3], r[4], 0.55)), (body & ~pixel.shift(body, -7, -3) & (f.xx > 40), r[1]), (body & (f.yy > 74), r[1])]
    # Ledges, as the water stood lower from age to age, and a crack from the lid to the ground.
    for k, (y, left, right) in enumerate(((52, 24, 44), (55, 49, 70), (62, 22, 39), (64, 45, 66), (70, 26, 60))):
        ledge = body & (f.yy == y + ((f.xx * 3 + k) // 13) % 2) & (f.xx > left) & (f.xx < right)
        skin += [(ledge, r[1]), (pixel.shift(ledge, 0, 1), blend(r[2], r[3], 0.7))]
    skin.append(((f.stroke((57, 37), (60, 45)) | f.stroke((60, 45), (56, 52)) | f.stroke((56, 52), (59, 61)) | f.stroke((59, 61), (57, 68))) & body, r[0]))
    layers += [f.fill(*skin), f.fill(*rough(lid, 1), (lid & (f.yy > 36), r[1])), f.fill(*rough(knob, 8))]
    # Grass where a little earth has blown, a creeper with flowers, shells from winters when the sea stood higher.
    tuft = f.dots([(x + dx, y - dy, GRASS[1 + min(dy, 2)]) for x, y in ((37, 33), (56, 34), (47, 20), (25, 43), (66, 41)) for dx, dy in ((0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (3, 2), (-1, 2), (1, 2))])
    moss = f.dots([(28 + (k // 4) % 2 - k // 7, 45 + k, GRASS[1 + (k % 3 > 0)]) for k in range(28)] + [(25 + (k * 3) % 5, 46 + k, GRASS[2 + k % 2]) for k in range(0, 26, 2)])
    blooms = f.dots([(x + dx, y + dy, PINK[3] if dx or dy else GOLD[2]) for x, y in ((28, 50), (24, 57), (27, 65), (22, 71)) for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))])
    winter = f.dots([(x, y, PEARL[3 - k % 2]) for k, (x, y) in enumerate(((36, 74), (38, 73), (41, 75), (52, 74), (54, 75), (61, 73), (63, 75), (46, 74), (67, 74)))])
    stones = [f.fill((f.oval(x, 76, 4, 2.6), r[2]), (f.oval(x - 1, 75, 2, 1.2), r[4])) for x in (17, 77)]
    out = f.end([*layers, tuft, moss, blooms, winter, *stones])
    return shaded(out, 50, 77, 35, 3, GRASS[0])


def kettle_steam(frame: int) -> np.ndarray:
    """Spray from the hole in the spout, whenever the wind whistles."""
    f = Room(3, 3)
    img = pixel.new(f.w, f.h)
    for k in range(9):
        age = k * 4 + frame
        x, y = 6 + age * 0.85, 45 - age * 1.1 + steady.sin(age * 0.45) * 1.4
        size = 1.7 + age * 0.1 if age < 24 else 4.1 - (age - 24) * 0.3
        if size > 0.8:
            puff = f.oval(x, y, size, size * 0.86)
            pixel.paint(img, puff, "#bcd9e2" if age > 14 else "#a9ccd8")
            pixel.paint(img, puff & f.oval(x - 0.8, y - 0.8, size * 0.6, size * 0.6), "#ffffff")
    return img


def stone_cup() -> np.ndarray:
    """A flat stone with a hollow in it, just as large as a cup, full of rain. Beside it lie two white cubes."""
    f = Room(2, 1)
    r = ROCK
    slab = f.oval(16, 11, 14, 4.4)
    cup = f.shape([(8, 3), (19, 3), (18, 10), (9, 10)])
    ear = (f.oval(20, 6, 3.4, 3) & ~f.oval(20, 6, 1.6, 1.4)) & (f.xx > 18)
    cubes = f.merge([f.paint((23, 8, 4, 4, PEARL[3]), (26, 8, 1, 4, PEARL[1]), (23, 8, 4, 1, PEARL[4])), f.paint((25, 5, 3, 3, PEARL[3]), (27, 5, 1, 3, PEARL[1]), (25, 5, 3, 1, PEARL[4]))])
    return f.end([f.fill((slab, r[2]), (f.oval(15, 10, 11, 2.6), r[3]), (slab & (f.yy > 12), r[1])), f.fill((ear, r[2])), f.fill((cup, r[3]), (cup & (f.xx < 11), r[4]), (cup & (f.xx > 16), r[2]), (f.oval(13.6, 3.6, 5, 1.6), LAGOON[2]), (f.box(11, 3, 3, 1), SHALLOW[4])), cubes])


def seat_stone() -> np.ndarray:
    """A stone with a hollow. Somebody has sat here, and then somebody else, for a few thousand years."""
    f = Room(2, 2)
    r = ROCK
    body = f.shape([(3, 18), (7, 13), (25, 12), (30, 17), (30, 27), (26, 30), (6, 30), (2, 27)])
    top = f.oval(16, 16.6, 13, 4.4)
    return shaded(f.end([f.fill((body, r[2]), (body & (f.xx < 6), r[3]), (body & (f.xx > 25), r[1]), (body & (f.yy > 27), r[1]), (top, r[3]), (f.oval(16, 17, 8.6, 2.8), r[2]), (f.oval(16, 18, 7.4, 1.8), blend(r[3], r[4], 0.5)), (f.stroke((9, 22), (12, 27)), r[1])),
                         f.dots([(4, 26, GRASS[2]), (5, 25, GRASS[3]), (3, 27, GRASS[1]), (27, 27, GRASS[2]), (28, 26, GRASS[3])])]), 17, 30, 15, 1.6, SAND[0])


def tide_pool(frame: int) -> np.ndarray:
    """As large as a table, and somebody lives in it."""
    f = Room(3, 2)
    r = ROCK
    rim, water = f.oval(24, 17, 22, 12), f.oval(24, 17.5, 18, 9)
    stones = [(rim, r[2]), (rim & (f.yy < 10), r[3]), (rim & (f.yy > 25), r[1]), (rim & ((f.xx * 5 + (f.yy // 4) * 9) % 13 < 2), r[1]), (rim & (f.xx + f.yy < 22), r[4])]
    pool = [(water, LAGOON[1]), (f.oval(24, 18.5, 16, 7), LAGOON[2]), (f.oval(26, 20, 11, 4.4), SHALLOW[1]), (water & ~pixel.shift(water, 0, 2), LAGOON[0])]
    star = f.grid("...o...\n...o...\nooOooo.\n.ooOoo.\n..ooo..\n.oo.oo.", {"o": CORAL[2], "O": CORAL[3]}, 11, 16)
    x = (28, 31, 33, 30)[frame]
    fish = f.grid("y.yy.\n.yyky\ny.yy.", {"y": GOLD[3], "k": INK}, x, 18, line=False)
    weed = f.dots([(37 + (k + frame) // 3 % 2, 22 - k, PALM[2 + k % 2]) for k in range(6)] + [(35 + (k + frame + 1) // 3 % 2, 23 - k, PALM[2]) for k in range(4)])
    glint = f.dots([(16 + frame * 2, 12, SHALLOW[4]), (17 + frame * 2, 12, SHALLOW[4]), (30 - frame, 13, SHALLOW[4])])
    return f.end([f.fill(*stones), f.fill(*pool, line=False), star, fish, weed, glint])


# Little things ---------------------------------------------------------------------------------------

def nap_book() -> np.ndarray:
    """It lies open on its face. Whoever it was got as far as page three."""
    f = Room(1, 1)
    cover = f.shape([(1, 7), (8, 4), (15, 7), (15, 13), (8, 11), (1, 13)])
    return f.end([f.fill((pixel.shift(cover, 0, 1), PAPER[3]), (cover, TEAL[2]), (cover & (f.xx < 8), TEAL[3]), (cover & (f.xx == 8), TEAL[1]), (f.box(10, 7, 3, 2) & cover, SAIL[2]))], (9, 14, 7, 1.2))


def straw_hat() -> np.ndarray:
    """On a stick, where the head would be if anybody were in."""
    f = Room(1, 2)
    s = RAMP["straw"]
    return f.end([f.paint((7, 12, 2, 18, WOOD[2]), (7, 12, 1, 18, WOOD[4])), f.fill((f.oval(8, 11, 7.6, 3), s[2]), (f.oval(7, 10.4, 6, 2), s[3]), (f.oval(8, 7.6, 4.2, 4), s[3]), (f.oval(7, 6.4, 2.4, 2), s[4]), (f.box(4, 9, 8, 2), PINK[2]))], (9, 30, 4, 1.2))


def footprints() -> np.ndarray:
    """Small prints. They go to the hammock, and none come back."""
    img = pixel.new(16, 32)
    for k, y in enumerate(range(2, 32, 6)):
        x = 5 if k % 2 else 9
        pixel.rect(img, x, y, 2, 3, SAND[1])
        pixel.put(img, x, y + 3, blend(SAND[1], SAND[0], 0.5))
        pixel.put(img, x + (0 if k % 2 else 1), y - 1, SAND[1])
    return img


def sand_castle() -> np.ndarray:
    """Four towers, a moat, and a pennant from a sweet paper. The tide has been kind to it."""
    f = Room(2, 2)
    a, b, c = blend(SAND[1], SAND[2], 0.3), SAND[1], blend(SAND[0], SAND[1], 0.55)
    parts = [f.fill((f.oval(16, 25, 14, 5), b), (f.oval(16, 25, 12, 3.6), a))]
    for x, y, h in ((9, 8, 14), (19, 8, 14)):
        parts.append(f.paint((x, y + 2, 5, h, a), (x + 3, y + 2, 2, h, c), (x, y, 1, 2, a), (x + 2, y, 1, 2, a), (x + 4, y, 1, 2, c)))
    parts.append(f.paint((8, 17, 17, 9, a), (8, 17, 17, 1, SAND[3]), (22, 17, 3, 9, c), (14, 20, 4, 6, SAND[0]), (15, 19, 2, 1, SAND[0]), (10, 20, 2, 2, SAND[0]), (20, 20, 2, 2, SAND[0])))
    for x in (4, 24):
        parts.append(f.paint((x, 18, 5, 10, a), (x + 3, 18, 2, 10, c), (x, 16, 1, 2, a), (x + 2, 16, 1, 2, a), (x + 4, 16, 1, 2, c)))
    parts.append(f.paint((21, 1, 1, 7, WOOD[2]), (22, 1, 5, 3, PINK[2]), (22, 1, 5, 1, PINK[3])))
    parts.append(f.dots([(12, 27, PEARL[4]), (13, 27, ROCK[2]), (19, 28, PINK[1]), (20, 28, PINK[3])]))
    return f.end(parts, (17, 29, 14, 1.6))


def napping_crab(frame: int) -> np.ndarray:
    """Asleep under half a coconut. One claw has been left outside."""
    f = Room(1, 1)
    up = 1 if frame in (1, 2) else 0
    shell = f.oval(8, 10 - up * 0.5, 6, 5.4) & (f.yy < 12)
    return f.end([f.grid("oo..\n.oo.\noo..", {"o": CORAL[2]}, 0, 10), f.dots([(4, 13, CORAL[1]), (6, 14, CORAL[1]), (10, 14, CORAL[1]), (12, 13, CORAL[1])]), f.fill((f.box(3, 11, 10, 2), CORAL[2]), (f.box(5, 12, 1, 1) | f.box(10, 12, 1, 1), INK)),
                  f.fill((shell, WOOD[2]), (shell & (f.xx < 6), WOOD[3]), (shell & ((f.xx * 3 + f.yy * 2) % 7 == 0), WOOD[1]))], (9, 14, 7, 1.2))


def driftwood_log() -> np.ndarray:
    f = Room(3, 1)
    body = f.box(3, 6, 40, 7) & ~((f.xx > 39) & (f.yy < 8))
    return f.end([f.fill((f.stroke((30, 6), (34, 1)) | f.stroke((31, 6), (35, 1)), WOOD[2])), f.fill((body, WOOD[2]), (body & (f.yy < 8), WOOD[4]), (body & (f.yy > 11), WOOD[1]), (body & (f.yy == 9) & (f.xx % 11 < 7), WOOD[1]), (f.oval(5, 9.4, 3, 3.6), WOOD[3]), (f.oval(5, 9.4, 1.6, 2), WOOD[1]))], (24, 13.6, 21, 1.6))


def shells(kind: int) -> np.ndarray:
    f = Room(1, 1)
    if kind == 0:
        return f.end([f.grid(".ppp.\npPpPp\npPpPp\n.ppp.\n..p..", {"p": PINK[2], "P": PINK[3]}, 2, 3), f.grid("ww.\nwWw\n.ww", {"w": PEARL[2], "W": PEARL[4]}, 10, 9)])
    return f.end([f.grid(".v...\nvVv..\n.vVv.\n..vVv\n...vv", {"v": VIOLET[2], "V": VIOLET[4]}, 8, 3), f.grid("mm.\nmMm", {"m": SHALLOW[1], "M": SHALLOW[3]}, 3, 10)])


FLOWERS = """
................
...p........y...
..pwp......ywy..
...p...p....y...
.l.g..pwp..lg...
..lg...p.l..g.l.
...g.l.g.gl.gl..
.y..gl.gl.g.g...
ywy..g.g..gl..p.
.y.l.g...lg..pwp
.g.gl..p..g...p.
.lgg..pwp.gl.lg.
..gl...p..g..gl.
...gl.lg.lg.lg..
....g..g..g.g...
................
"""


def grass_blades(frame: int) -> np.ndarray:
    img = pixel.new(16, 16)
    g, lean = GRASS, (0, 1, 2, 1)[frame]
    for i, (x, tall, tone) in enumerate(((1, 8, 1), (4, 11, 2), (6, 9, 1), (8, 12, 2), (11, 10, 1), (13, 11, 2), (3, 7, 2), (9, 7, 3), (14, 6, 3))):
        for k in range(tall):
            t = k / tall
            px = x + round((lean + (i % 3 - 1)) * t * t * 1.3)
            pixel.put(img, px, 15 - k, g[0] if t < 0.2 else g[1] if t < 0.4 else g[tone] if t < 0.8 else g[min(tone + 1, 4)])
            if t < 0.5:
                pixel.put(img, px + 1, 15 - k, g[max(tone - 1, 0)])
    return img


def boulder(kind: int) -> np.ndarray:
    f = Room(1, 1)
    r = ROCK
    if kind == 0:
        body = f.shape([(1, 13), (2, 6), (6, 2), (11, 3), (14, 8), (14, 13), (10, 15), (4, 15)])
        img = f.end([f.fill((body, r[2]), (body & (f.xx + f.yy < 13), r[3]), (body & (f.xx + f.yy < 9), r[4]), (body & (f.xx > 11), r[1]), (body & (f.yy > 12), r[1]), (f.stroke((8, 7), (10, 11)), r[1]))])
    else:
        img = f.end([f.fill((f.oval(5, 11, 4.4, 3.6), r[2]), (f.oval(4, 10, 2.4, 1.8), r[4])), f.fill((f.oval(11, 8, 3.8, 3.4), r[2]), (f.oval(10.4, 7, 2, 1.6), r[3])), f.fill((f.oval(12, 13, 2.6, 1.8), r[1]))])
    return shaded(img, 9, 14, 7, 1.8, SAND[0])


# The way aboard --------------------------------------------------------------------------------------

def ship_rail() -> np.ndarray:
    """The rail of the Windrunner, seen from her deck, with the gap for the plank in the middle."""
    f = Room(10, 2)
    d, h = DECK, HULL
    img = pixel.new(f.w, f.h)
    bow = [(min(x, f.w - 1 - x)) for x in range(f.w)]
    for x in range(f.w):
        lift = 0 if bow[x] > 10 else round((10 - bow[x]) * 0.7)
        for y in range(12 + lift, f.h):
            seam = (y - 12) % 5 == 4
            pixel.put(img, x, y, h[2] if seam else d[2] if (y - 12) % 5 else d[3])
        for k, color in enumerate((TEAL[3], TEAL[2], TEAL[2], TEAL[1])):  # the teal strake outside, below the rail
            pixel.put(img, x, 8 + lift + k, color)
    for x, y, n in ((14, 18, 6), (43, 23, 5), (98, 18, 7), (130, 28, 5), (70, 28, 6)):
        pixel.rect(img, x, y, 1, 4, h[2])
        pixel.put(img, x + 2, y + 1, h[1])
    posts = [f.paint((x, 1, 4, 15, h[3]), (x, 1, 1, 15, h[4]), (x + 3, 1, 1, 15, h[1])) for x in (8, 28, 48, 108, 128, 148)]
    rail = [f.paint((x, 2, n, 4, h[3]), (x, 2, n, 1, h[4]), (x, 5, n, 1, h[1])) for x, n in ((4, 57), (99, 57))]
    ends = [f.paint((x, 0, 5, 17, h[3]), (x, 0, 1, 17, h[4]), (x + 4, 0, 1, 17, h[1]), (x - 1, 0, 7, 2, BRASS[3]), (x - 1, 2, 7, 1, BRASS[1])) for x in (57, 98)]
    coil = f.fill((f.oval(27, 25, 7, 3.6), ROPE[2]), (f.oval(27, 24.4, 7, 3) & ~f.oval(27, 24.4, 5, 1.8), ROPE[3]), (f.oval(27, 24.4, 3, 1), d[1]))
    bucket = f.drum(124, 20, 4.4, 1.8, 7, "steel", LAGOON[1], (4,), "steel")
    return f.end([f.layer(img), *posts, *rail, *ends, coil, bucket])


def rail_lamps() -> np.ndarray:
    """Two small lamps on the posts beside the plank: this is the way home."""
    f = Room(10, 2)
    return f.raw([f.fill((f.oval(x, 1.5, 4.2, 4.2) & (f.yy >= 0), GOLD[2]), (f.oval(x, 1.8, 2.8, 2.8), GOLD[3]), (f.oval(x, 2, 1.5, 1.5), GOLD[4]), line=False) for x in (59.5, 100.5)])


def gangplank() -> np.ndarray:
    """From the deck to the sand. It bounces once, just when one does not expect it."""
    f = Room(2, 4)
    w = WOOD
    img = pixel.new(f.w, f.h)
    pixel.rect(img, 5, 4, 22, 56, w[3])
    pixel.rect(img, 5, 4, 1, 56, w[4])
    pixel.rect(img, 26, 4, 1, 56, w[1])
    for y in range(8, 60, 7):
        pixel.rect(img, 5, y, 22, 1, w[4])
        pixel.rect(img, 5, y + 1, 22, 1, w[2])
        pixel.rect(img, 5, y + 2, 22, 1, w[1])
    out = f.end([f.layer(img)])
    shade = pixel.new(f.w, f.h)
    pixel.paint(shade, f.box(28, 18, 3, 36) & ((f.xx + f.yy) % 2 == 0), LAGOON[1])
    pixel.over(shade, out)
    return shade


def rope_ladder() -> np.ndarray:
    f = Room(2, 3)
    ropes = f.paint((8, 0, 2, 46, ROPE[3]), (22, 0, 2, 46, ROPE[3]), (9, 0, 1, 46, ROPE[1]), (23, 0, 1, 46, ROPE[1]))
    rungs = [f.paint((7, y, 18, 3, WOOD[3]), (7, y, 18, 1, WOOD[4]), (7, y + 2, 18, 1, WOOD[1])) for y in range(4, 46, 8)]
    return f.end([ropes, *rungs])


# Light of the night ----------------------------------------------------------------------------------

def star_mirror(kind: int, frame: int) -> np.ndarray:
    """Stars in the water. They take turns."""
    img = pixel.new(64, 48)
    dice = np.random.default_rng(31 + kind)
    for k in range(9):
        # One star in each of nine fields, so that they never lie in a heap.
        x, y, phase = 2 + k % 3 * 21 + int(dice.integers(0, 18)), 2 + k // 3 * 16 + int(dice.integers(0, 12)), int(dice.integers(0, 4))
        step, color = (frame + phase) % 4, (PEARL[4], VIOLET[4], GLOW[2], GOLD[4])[int(dice.integers(0, 4))]
        big = k == kind * 3 % 9
        if step == 3 and not big:
            continue
        pixel.put(img, x, y, color if step != 2 else blend(color, LAGOON[0], 0.45))
        if big and step in (0, 1):
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                pixel.put(img, x + dx, y + dy, blend(color, LAGOON[0], 0.5))
        if k % 2 == 0:  # a wave draws it out
            pixel.rect(img, x - 1 + step % 2, y + 2, 2, 1, blend(color, LAGOON[0], 0.7))
    return img


def sun_glints(kind: int, frame: int) -> np.ndarray:
    """By day the sun lies in the same water, in short bright strokes."""
    img = pixel.new(64, 48)
    dice = np.random.default_rng(57 + kind)
    for k in range(9):
        x, y, phase = 3 + k % 3 * 21 + int(dice.integers(0, 14)), 2 + k // 3 * 16 + int(dice.integers(0, 12)), int(dice.integers(0, 4))
        step = (frame + phase) % 4
        long = (5, 3, 0, 3)[step] + k % 2
        if step != 2:
            pixel.rect(img, x - long // 2, y, long, 1, SHALLOW[3] if step == 0 else LAGOON[3])
        if step == 0:
            pixel.rect(img, x - long // 2 + 2, y + 2, max(1, long - 3), 1, LAGOON[3])
    return img


def far_glints(side: str) -> np.ndarray:
    """The same beyond the edge of the map."""
    img = pixel.new(14 * 16, 15 * 16)
    dice = np.random.default_rng(97 if side == "left" else 98)
    for k in range(40):
        x, y = 2 + k % 5 * 21 + int(dice.integers(0, 14)), 4 + k // 5 * 29 + int(dice.integers(0, 24))
        long = 2 + k % 4
        if side == "right":
            x = 14 * 16 - 6 - x
        pixel.rect(img, x, y, long, 1, LAGOON[3])
        if k % 3 == 0:
            pixel.rect(img, x + 1, y + 2, max(1, long - 2), 1, LAGOON[2])
    return img


def far_stars(side: str) -> np.ndarray:
    """The same sea beyond the edge of the map: 14 tiles wide, and only the outer half has stars in it."""
    img = pixel.new(14 * 16, 15 * 16)
    dice = np.random.default_rng(90 if side == "left" else 91)
    for k in range(40):  # eight rows of five fields
        x, y = 2 + k % 5 * 21 + int(dice.integers(0, 17)), 4 + k // 5 * 29 + int(dice.integers(0, 24))
        if side == "right":
            x = 14 * 16 - 1 - x
        color = (PEARL[4], VIOLET[4], GLOW[2], GOLD[4], VIOLET[3])[int(dice.integers(0, 5))]
        pixel.put(img, x, y, color if k % 3 else blend(color, LAGOON[0], 0.45))
        if k % 4 == 0:
            pixel.rect(img, x - 1, y + 2, 2, 1, blend(color, LAGOON[0], 0.7))
    return img


def shore_glow(frame: int) -> np.ndarray:
    """Plankton where the water breathes on the sand."""
    img = pixel.new(48, 16)
    dice = np.random.default_rng(77)
    for k in range(22):
        x, y, phase = int(dice.integers(0, 47)), int(dice.integers(4, 13)), int(dice.integers(0, 4))
        step = (frame + phase) % 4
        if step < 3:
            pixel.rect(img, x, y, 2 if step == 1 and k % 2 else 1, 1, GLOW[2] if step == 1 else GLOW[1])
    return img


def furnish(page: Page) -> None:
    four = range(4)

    def put(name: str, *pictures: np.ndarray, states: list[str] | None = None, frames: int = 1, glow: bool = False) -> None:
        page.thing(name, [list(pictures[k:k + frames]) for k in range(0, len(pictures), frames)], states)
        if glow:
            page.info["objects"][name]["glow"] = True

    put("palm", *[palm(TREE, k) for k in four], frames=4)
    page.new_row()
    put("hammock_palm_left", *[palm(line, k, knot, 2, 64) for line, knot in ((EASY, (37, 39)), (BENT, (40, 43))) for k in four], states=["easy", "bent"], frames=4)
    page.new_row()
    put("hammock_palm_right", *[palm(mirrored(line), k, knot, 3, 64) for line, knot in ((EASY, (26, 39)), (BENT, (23, 43))) for k in four], states=["easy", "bent"], frames=4)
    page.new_row()
    put("hammock", *[hammock(full, k) for full in (False, True) for k in four], states=["empty", "sophie"], frames=4)
    page.new_row()
    put("kettle_rock", kettle_rock())
    put("ship_rail", ship_rail())
    page.new_row()
    put("kettle_steam", *[kettle_steam(k) for k in four], frames=4)
    put("gangplank", gangplank())
    put("rope_ladder", rope_ladder())
    page.new_row()
    put("ship_lamps", rail_lamps(), glow=True)
    put("seat_stone", seat_stone())
    put("sand_castle", sand_castle())
    put("straw_hat", straw_hat())
    put("footprints", footprints())
    page.new_row()
    put("tide_pool", *[tide_pool(k) for k in four], frames=4)
    put("stone_cup", stone_cup())
    put("nap_book", nap_book())
    put("shells", shells(0))
    page.new_row()
    put("star_mirror", *[star_mirror(kind, k) for kind in (0, 1, 2) for k in four], states=["a", "b", "c"], frames=4, glow=True)
    page.new_row()
    put("napping_crab", *[napping_crab(k) for k in four], frames=4)
    page.new_row()
    put("sun_glints", *[sun_glints(kind, k) for kind in (0, 1) for k in four], states=["a", "b"], frames=4)
    page.new_row()
    put("far_glints", far_glints("left"), far_glints("right"), states=["left", "right"])
    page.new_row()
    put("far_stars", far_stars("left"), far_stars("right"), states=["left", "right"], glow=True)
    page.new_row()
    put("shore_glow", *[shore_glow(k) for k in four], frames=4, glow=True)
    put("tall_grass", *[grass_blades(k) for k in four], frames=4)
    page.new_row()
    flowers = pixel.new(16, 16)
    pixel.grid(flowers, 0, 0, FLOWERS, {"p": PINK[2], "w": GOLD[3], "y": PEARL[3], "l": GRASS[1], "g": blend(GRASS[1], GRASS[0], 0.5)})
    put("flowers", flowers)
    put("rock", boulder(0))
    put("rock_b", boulder(1))
    put("driftwood", driftwood_log())
    put("shells_b", shells(1))
