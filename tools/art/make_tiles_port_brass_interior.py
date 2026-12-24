"""Rooms on Port Brass: the bell tower, the guild hall, an inn, an armory, a ribbon shop and a common
house in an overturned hull. Floors, five kinds of wall, and what stands in the rooms.

Walls: `wall` is coral plaster, `terrace` cream, `cliff` mint, `brick_wall` the bare inside of the
tower and `cave_wall` the inside of the hull. Floors: `floor` parquet, `paving` glazed tiles, `cobble`
flagstones, `deck` old ship's boards.
"""

from __future__ import annotations

import numpy as np

import pixel
import tiles
from houses import RAMP, blend
from make_tiles_verbena import CHEST_CLOSED, CHEST_OPEN, chest
from port_brass_furniture import furnish
from rooms import BRASS, CREAM, DARK, IRON, fewer_colors, lamp_light, plaster_face, plaster_foot, rim_tile, shaded_floor, wall_lamp, wall_rim
from tiles import PAD, T, Bank, Page

PARQUET, CEMENT, FLAG, DECK, BRICK, HULL = (RAMP[n] for n in ("parquet", "cement_tile", "flagstone", "old_deck", "room_brick", "old_hull"))


# Floors ----------------------------------------------------------------------------------------------

def parquet(variant: int) -> np.ndarray:
    """Blocks of three short boards, laid by turns along and across."""
    p, img = PARQUET, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, p[2])
    soft, warm = blend(p[2], p[1], 0.45), blend(p[2], p[3], 0.45)
    for bx, by in ((0, 0), (8, 8), (8, 0), (0, 8)):
        along = bx == by
        for k in range(2):
            tone = (bx // 8 * 3 + by // 8 * 5 + k * 2 + variant * 3) % 7
            if tone in (0, 3):
                box = (bx, by + k * 4, 8, 4) if along else (bx + k * 4, by, 4, 8)
                pixel.rect(img, *box, warm if tone == 0 else blend(p[2], p[1], 0.2))
        if along:
            pixel.rect(img, bx, by + 3, 8, 1, soft)
        else:
            pixel.rect(img, bx + 3, by, 1, 8, soft)
        pixel.rect(img, bx + 7, by, 1, 8, soft)
        pixel.rect(img, bx, by + 7, 8, 1, soft)
    if variant == 1:
        pixel.rect(img, 2, 1, 3, 1, p[3])
    if variant == 2:
        pixel.rect(img, 9, 2, 1, 3, p[3])
    return img


def cement(variant: int) -> np.ndarray:
    """One glazed tile, with a quarter of a sea-green star in each corner."""
    c, img = CEMENT, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, c[2])
    yy, xx = np.mgrid[0:T, 0:T]
    corner = np.minimum(xx, 15 - xx) + np.minimum(yy, 15 - yy)
    sea = blend(RAMP["room_mint"][1], c[2], 0.42)
    pixel.paint(img, corner <= 4, sea)
    pixel.paint(img, corner <= 1, blend(RAMP["room_coral"][2], c[2], 0.25))
    middle = np.abs(xx - 7.5) + np.abs(yy - 7.5)
    pixel.paint(img, (middle >= 3) & (middle < 4.1), blend(c[2], c[1], 0.5))
    pixel.paint(img, (xx == 15) | (yy == 15), blend(c[2], c[1], 0.8))
    if variant == 1:
        pixel.rect(img, 6, 2, 4, 1, c[3])
    elif variant == 2:
        pixel.rect(img, 2, 6, 1, 4, c[3])
        pixel.rect(img, 9, 12, 3, 1, blend(c[2], c[1], 0.5))
    return img


def flags(variant: int) -> np.ndarray:
    """Two broad flagstones to a tile, laid like bricks."""
    r, img = FLAG, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    joint = blend(r[2], r[1], 0.7)
    for y, x in ((0, 0), (8, 8)):
        pixel.rect(img, 0, y + 7, T, 1, joint)
        pixel.rect(img, x + 7, y, 1, 7, joint)
        pixel.rect(img, (x + 9) % 16, y, 5, 1, blend(r[2], r[3], 0.7))
    if variant in (1, 3):
        pixel.rect(img, 0 if variant == 1 else 8, 0 if variant == 1 else 8, 7, 7, blend(r[2], r[3], 0.35))
    for x, y, n in (((3, 4, 3),), ((10, 11, 4),), ((2, 12, 3), (11, 3, 2)), ())[variant]:
        pixel.rect(img, x, y, n, 1, joint)
    return img


def boards(variant: int) -> np.ndarray:
    """Boards of a ship, silver with age. The caulking is dark, and nails sit beside each joint."""
    r, img = DECK, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    soft = blend(r[2], r[1], 0.45)
    for y in (4, 9, 15):
        pixel.rect(img, 0, y, T, 1, r[1])
    for x, y, n in ((), ((3, 2, 5),), ((8, 12, 5),), ((2, 7, 4), (10, 1, 3)), ((5, 13, 4),))[variant]:
        pixel.rect(img, x, y, n, 1, soft)
        pixel.rect(img, x + 2, y - 1, n - 1, 1, r[3])
    if variant in (1, 4):
        x, y, h = (12, 5, 4) if variant == 1 else (4, 10, 5)
        pixel.rect(img, x, y, 1, h, r[1])
        for dx in (-2, 2):
            pixel.put(img, x + dx, y + 2, r[1])
    return img


def grating() -> np.ndarray:
    """An iron lattice over the dark."""
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, "#1d2036")
    for k in range(0, T, 4):
        pixel.rect(img, k + 1, 0, 1, T, IRON[1])
        pixel.rect(img, 0, k + 1, T, 1, IRON[1])
    for ky in range(1, T, 4):
        for kx in range(1, T, 4):
            pixel.put(img, kx, ky, IRON[3])
            pixel.put(img, kx + 1, ky, IRON[2])
    return img


# Walls -----------------------------------------------------------------------------------------------

def brick_face(variant: int) -> np.ndarray:
    """The tower from inside: limewashed brick under a stone band."""
    r, img = BRICK, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    for y, color in enumerate((DARK[0], r[3], r[3], r[1], r[0], r[1])):
        pixel.rect(img, 0, y, T, 1, color)
    bricks(img, 6, 16, variant)
    return img


def brick_foot(variant: int) -> np.ndarray:
    r, img = BRICK, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    bricks(img, 0, 12, variant + 1)
    pixel.rect(img, 0, 11, T, 1, r[3])
    pixel.rect(img, 0, 12, T, 1, r[2])
    pixel.rect(img, 0, 13, T, 2, r[1])
    pixel.rect(img, 0, 15, T, 1, r[0])
    return img


def bricks(img: np.ndarray, y0: int, y1: int, seed: int) -> None:
    r = BRICK
    faint, dim = blend(r[2], r[1], 0.42), blend(r[2], r[1], 0.7)
    for y in range(y0, y1):
        row, line = y // 4, y % 4
        for x in range(T):
            u = (x + row % 2 * 4) % 8
            number = (x + row % 2 * 4) // 8 % 2 + row * 2 + seed * 3
            if line == 3 or u == 7:
                pixel.put(img, x, y, faint)
            elif number % 7 == 2:
                pixel.put(img, x, y, r[3] if line == 0 else blend(r[2], r[3], 0.4))
            elif number % 9 == 5 and line == 2 and u > 2:
                pixel.put(img, x, y, dim)


def hull_face(variant: int) -> np.ndarray:
    """The inside of a hull that lies on its deck: planks run along it and lean inward at the top."""
    r, img = HULL, pixel.new(T, T)
    for y in range(T):
        tone = r[1] if y < 6 else r[2]
        if y in (5, 11):
            tone = r[0]
        elif y in (6, 12):
            tone = r[3] if y == 12 else blend(r[2], r[3], 0.4)
        elif y in (1, 2):
            tone = blend(r[1], r[2], 0.5)
        pixel.rect(img, 0, y, T, 1, tone)
    pixel.rect(img, 0, 0, T, 1, DARK[0])
    planks(img, variant, ((8, 0), (3, 1), (13, 2)))
    return img


def hull_foot(variant: int) -> np.ndarray:
    r, img = HULL, pixel.new(T, T)
    for y in range(T):
        tone = r[2]
        if y in (1, 7):
            tone = r[0]
        elif y in (2, 8):
            tone = r[3]
        elif y == 13:
            tone = r[1]
        elif y > 13:
            tone = r[0]
        pixel.rect(img, 0, y, T, 1, tone)
    planks(img, variant, ((4, 1), (10, 2), (12, 0)))
    return img


def planks(img: np.ndarray, variant: int, joints: tuple[tuple[int, int], ...]) -> None:
    r = HULL
    x, at = joints[variant]
    y = (8, 3, 13)[at] if at < 2 else 9
    pixel.rect(img, x, y, 1, 3, r[1])
    pixel.put(img, x - 2, y + 1, r[0])
    pixel.put(img, x + 2, y + 1, r[0])
    pixel.rect(img, (x + 6) % 11, 9, 5, 1, blend(r[2], r[1], 0.4))


# Stairs, ladder and depth ----------------------------------------------------------------------------

def stairs() -> np.ndarray:
    """Stone steps across the whole tile, each worn in the middle."""
    r, img = BRICK, pixel.new(T, T)
    for y in range(0, T, 4):
        pixel.rect(img, 0, y, T, 1, r[3])
        pixel.rect(img, 0, y + 1, T, 1, r[2])
        pixel.rect(img, 0, y + 2, T, 1, blend(r[2], r[1], 0.6))
        pixel.rect(img, 0, y + 3, T, 1, r[1])
    return img


def stair_side(mask: int, frame: int, number: int) -> np.ndarray:
    """A brass rail where a flight runs along a wall."""
    img = tiles.wide(stairs())
    if not mask & tiles.WEST:
        for x, color in ((0, BRICK[0]), (1, BRASS[3]), (2, BRASS[1]), (3, BRICK[0])):
            pixel.rect(img, PAD + x, 0, 1, T + 2 * PAD, color)
        pixel.rect(img, PAD + 1, PAD + 6, 2, 1, BRASS[4])
    if not mask & tiles.E:
        for x, color in ((12, BRICK[0]), (13, BRASS[3]), (14, BRASS[1]), (15, BRICK[0])):
            pixel.rect(img, PAD + x, 0, 1, T + 2 * PAD, color)
        pixel.rect(img, PAD + 13, PAD + 6, 2, 1, BRASS[4])
    return img


def ladder() -> np.ndarray:
    """An iron ladder let into the wall."""
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, "#2c2840")
    for y in range(1, T, 4):
        pixel.rect(img, 3, y, 10, 1, IRON[3])
        pixel.rect(img, 3, y + 1, 10, 1, IRON[1])
    for x in (2, 12):
        pixel.rect(img, x, 0, 1, T, IRON[3])
        pixel.rect(img, x + 1, 0, 1, T, IRON[1])
    pixel.rect(img, 0, 0, 1, T, DARK[0])
    pixel.rect(img, 15, 0, 1, T, DARK[0])
    return img


PIT = ("#1a1c33", "#23263f", "#30334f", "#454766")


def pit() -> np.ndarray:
    """The open shaft of the tower. Far below, a course of brick catches a little light."""
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, PIT[0])
    for x, y, n in ((2, 3, 5), (9, 10, 4)):
        pixel.rect(img, x, y, n, 1, PIT[1])
    return img


def pit_side(mask: int, frame: int, number: int) -> np.ndarray:
    """The brick of the shaft goes down into the dark."""
    img = tiles.wide(pit())
    yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
    if not mask & tiles.N:
        for y0, tone in ((0, PIT[3]), (5, PIT[2]), (11, PIT[1])):
            band = (yy >= y0) & (yy < y0 + 5 + (y0 > 0))
            pixel.paint(img, band, tone)
            pixel.paint(img, band & ((yy % 4 == 3) | ((xx + yy // 4 % 2 * 4) % 8 == 7)), blend(tone, PIT[0], 0.55))
        pixel.paint(img, yy < 1, PIT[0])
    if not mask & tiles.WEST:
        pixel.paint(img, xx < 2, PIT[1])
    if not mask & tiles.E:
        pixel.paint(img, xx > 13, PIT[1])
    return img


# Rug -------------------------------------------------------------------------------------------------

RUG = Bank(1, [0] * 16, 2.4)


def rug_tile() -> np.ndarray:
    r, img = RAMP["raspberry"], pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[1])
    yy, xx = np.mgrid[0:T, 0:T]
    d = np.abs(xx - 7.5) + np.abs(yy - 7.5)
    pixel.paint(img, d <= 6, blend(r[1], r[2], 0.55))
    pixel.paint(img, d <= 4, r[1])
    pixel.paint(img, d <= 2, BRASS[2])
    return img


def rug_edge(base: np.ndarray, shade: str):
    r = RAMP["raspberry"]

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = RUG.distance(mask)
        img = tiles.wide(base)
        yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
        cloth = d > 0
        pixel.paint(img, (pixel.shift(cloth, 0, 1) | pixel.shift(cloth, 1, 1)) & ~cloth, shade)
        pixel.paint(img, cloth, r[1])
        pixel.paint(img, cloth & (d < 6) & (d >= 5), BRASS[2])
        pixel.paint(img, cloth & (d < 4) & (d >= 2), CREAM[2])
        pixel.paint(img, cloth & (d < 4) & (d >= 2) & ((xx + yy) % 4 == 0), r[2])
        pixel.paint(img, cloth & (d < 1), r[0])
        return img

    return paint


def build() -> Page:
    page = Page()
    page.ground("floor", [parquet(v) for v in range(3)])
    page.ground("paving", [cement(v) for v in range(3)])
    page.ground("cobble", [flags(v) for v in range(4)])
    page.ground("deck", [boards(v) for v in range(5)])
    page.new_row()
    page.ground("wall", [rim_tile()])
    for name in ("terrace", "cliff", "brick_wall", "cave_wall"):
        page.info["tiles"][name] = page.info["tiles"]["wall"]
    for name, ramp, dado in (("wall", "room_coral", "room_mint"), ("terrace", "room_cream", "room_coral"), ("cliff", "room_mint", "room_lime")):
        page.ground(name + "_face", [plaster_face(ramp, v) for v in range(3)])
        page.ground(name + "_foot", [plaster_foot(ramp, dado, v) for v in range(2)])
    page.new_row()
    page.ground("brick_wall_face", [brick_face(v) for v in range(3)])
    page.ground("brick_wall_foot", [brick_foot(v) for v in range(3)])
    page.ground("cave_wall_face", [hull_face(v) for v in range(3)])
    page.ground("cave_wall_foot", [hull_foot(v) for v in range(3)])
    page.new_row()
    page.ground("rug", [rug_tile()])
    page.ground("ladder", [ladder()])
    page.ground("stairs", [stairs()])
    page.ground("grating", [grating()])
    page.ground("pit", [pit()])

    page.edge("wall/floor", wall_rim)
    for wall in ("wall", "terrace", "cliff", "brick_wall", "cave_wall"):
        for ground in ("floor", "paving", "cobble", "deck", "stairs", "pit"):
            if (wall, ground) != ("wall", "floor"):
                page.same_edge(f"{wall}/{ground}", "wall/floor")
    for ground, base, ramp in (("floor", parquet(0), "parquet"), ("paving", cement(0), "cement_tile"), ("cobble", flags(3), "flagstone"), ("deck", boards(0), "old_deck")):
        page.edge(ground + "/wall", shaded_floor(base, ramp))
        for wall in ("terrace", "cliff", "brick_wall", "cave_wall"):
            page.same_edge(f"{ground}/{wall}", ground + "/wall")
    page.edge("stairs/brick_wall", stair_side)
    page.edge("pit/brick_wall", pit_side)
    page.edge("rug/floor", rug_edge(parquet(0), PARQUET[1]))
    page.edge("rug/paving", rug_edge(cement(0), CEMENT[1]))

    page.thing("chest", [[chest(CHEST_CLOSED)], [chest(CHEST_OPEN)]], ["closed", "open"])
    page.thing("wall_lamp", wall_lamp())
    page.thing("wall_lamp_light", [[lamp_light(9, 13, k) for k in range(4)]])
    page.info["objects"]["wall_lamp_light"]["glow"] = True
    page.new_row()
    furnish(page)
    fewer_colors(page)
    return page


if __name__ == "__main__":
    build().save("port_brass_interior")
