"""The rooms of Kingsreach: throne room, royal rooms, museum, The Crossed Anchors, Royal Outfitters.

Walls: `wall` is honey stone under a blue frieze, `terrace` the papered walls people live between,
`brick_wall` whitewash over old ship's timber. Floors: `paving` marble, `floor` parquet, `cobble` flagstones.
What stands in the rooms is in `palace_furniture.py` and `museum_furniture.py`.
"""

from __future__ import annotations

import numpy as np

import museum_furniture
import palace_furniture
import pixel
import tiles
from houses import RAMP, blend
from make_tiles_verbena import CHEST_CLOSED, CHEST_OPEN, chest
from palace_furniture import ANCHOR, CARPET
from rooms import fewer_colors, shaded_floor
from tiles import PAD, T, Bank, Page

TOP, STONE, BLUE, BRASS, MARBLE, DOT = (RAMP[n] for n in ("palace_dark", "palace_stone", "royal_blue", "crown_brass", "hall_marble", "marble_dot"))
OAK, FLAGS, PAPER, PANEL, WASH, RIB = (RAMP[n] for n in ("royal_oak", "inn_flags", "papered", "panelling", "whitewash", "ship_rib"))
PETAL, GARDEN = RAMP["bougainvillea"], RAMP["palace_garden"]


# Floors ----------------------------------------------------------------------------------------------

def marble(variant: int) -> np.ndarray:
    """Large pale slabs with their corners cut off, and a small blue stone where four of them meet."""
    r, img = MARBLE, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    yy, xx = np.mgrid[0:T, 0:T]
    u, v = np.minimum(xx, T - xx), np.minimum(yy, T - yy)
    pixel.paint(img, (yy == 0) | (xx == 0), blend(r[2], r[1], 0.55))
    pixel.paint(img, (yy == 1) & (xx > 0) | (xx == 1) & (yy > 0), blend(r[2], r[3], 0.6))
    pixel.paint(img, u + v <= 4, blend(r[2], r[1], 0.55))
    pixel.paint(img, u + v <= 3, DOT[2])
    pixel.paint(img, (u + v <= 3) & (xx > 8) & (yy > 8), DOT[3])
    for x, y, n in (((5, 9, 3), (8, 8, 3), (11, 7, 2)), ((4, 5, 2), (6, 6, 3)), ((9, 11, 4),), ())[variant]:
        pixel.rect(img, x, y, n, 1, blend(r[2], r[1], 0.28))
    for x, y, n in (((6, 5, 4),), ((9, 10, 3),), ((4, 7, 3),), ((7, 6, 3),))[variant]:
        pixel.rect(img, x, y, n, 1, r[3])
    return img


def parquet(variant: int) -> np.ndarray:
    """Oak laid like the bones of a herring. A few pieces have been out in the sun for longer."""
    r, img = OAK, pixel.new(T, T)
    yy, xx = np.mgrid[0:T, 0:T]
    u, v = xx // 4, yy // 4
    k = (u - v) % 4
    pixel.paint(img, k < 2, r[2])
    pixel.paint(img, k >= 2, blend(r[2], r[1], 0.22))
    joint = blend(r[2], r[1], 0.62)
    pixel.paint(img, (k < 2) & (yy % 4 == 3) | (k == 1) & (xx % 4 == 3), joint)
    pixel.paint(img, (k >= 2) & (xx % 4 == 3) | (k == 2) & (yy % 4 == 3), joint)
    pixel.paint(img, (k == 0) & (yy % 4 == 0) & (xx % 4 < 3), blend(r[2], r[3], 0.7))
    pixel.paint(img, (k == 3) & (xx % 4 == 0) & (yy % 4 > 0), blend(r[2], r[3], 0.35))
    spot = ((0, 0), (2, 1), (1, 3), (3, 2))[variant]
    lone = (u == spot[0]) & (v == spot[1]) & (xx % 4 < 3) & (yy % 4 < 3)
    pixel.paint(img, lone & (variant < 3), blend(r[2], r[3], 0.5))
    return img


def flagstones(variant: int) -> np.ndarray:
    """Big worn slabs of three sizes. Generations of sailors have rounded their edges."""
    r, img = FLAGS, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    joint = blend(r[2], r[1], 0.8)
    pixel.rect(img, 0, 8, T, 1, joint)
    pixel.rect(img, 0, 15, T, 1, joint)
    pixel.rect(img, 10, 0, 1, 8, joint)
    pixel.rect(img, 4, 9, 1, 6, joint)
    for x, y in ((9, 7), (11, 7), (9, 0), (11, 0), (3, 9), (5, 9), (3, 14), (5, 14)):
        pixel.put(img, x, y, blend(r[2], r[1], 0.45))
    tone = blend(r[2], r[3], 0.6)
    for box in (((0, 1, 9, 6),), ((5, 9, 11, 5),), ((11, 1, 5, 6), (0, 9, 3, 5)), ())[variant]:
        pixel.rect(img, *box, tone)
    for x, y, n in (((2, 4, 3), (8, 12, 4)), ((3, 3, 4),), ((7, 11, 2), (2, 5, 2)), ((12, 4, 2), (6, 12, 3)))[variant]:
        pixel.rect(img, x, y, n, 1, blend(r[2], r[1], 0.4))
    pixel.rect(img, 0, 0, 9, 1, r[3])
    pixel.rect(img, 6, 9, 9, 1, r[3])
    return img


# Walls -----------------------------------------------------------------------------------------------

def rim_tile() -> np.ndarray:
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, TOP[1])
    return img


def stone_face(variant: int) -> np.ndarray:
    """The upper half: a cornice, a blue frieze between two brass lines, honey-colored blocks."""
    r, img = STONE, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    for y, color in enumerate((TOP[0], r[4], r[3], r[1], BRASS[3], BLUE[2], BLUE[2], BLUE[2], BRASS[1], r[1])):
        pixel.rect(img, 0, y, T, 1, color)
    for x in (3, 11):
        pixel.put(img, x, 6, BRASS[3])
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            pixel.put(img, x + dx, 6 + dy, BLUE[3])
    pixel.rect(img, 0, 10, T, 1, blend(r[2], r[1], 0.45))
    pixel.rect(img, 0, 15, T, 1, blend(r[2], r[1], 0.6))
    pixel.rect(img, (4, 12, 8)[variant], 10, 1, 5, blend(r[2], r[1], 0.6))
    if variant == 1:
        pixel.rect(img, 2, 11, 9, 3, blend(r[2], r[3], 0.45))
    return img


def stone_foot(variant: int) -> np.ndarray:
    """The lower half: blocks, a rail, and a plinth on the floor. The stone has been warm for centuries."""
    r, img = STONE, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    joint = blend(r[2], r[1], 0.6)
    pixel.rect(img, (12, 4, 8)[variant], 0, 1, 5, joint)
    pixel.rect(img, 0, 5, T, 1, joint)
    pixel.rect(img, 0, 6, T, 1, r[3])
    pixel.rect(img, (4, 11, 1)[variant], 6, 1, 4, joint)
    if variant == 2:
        pixel.rect(img, 3, 7, 10, 2, blend(r[2], r[3], 0.45))
    for y, color in enumerate((r[4], r[3], r[1], blend(r[1], r[2], 0.3), r[1], r[0]), 10):
        pixel.rect(img, 0, y, T, 1, color)
    return img


SPRIG = """
.pq.
pPp.
.pg.
.gGg
..g.
"""


def paper_face(variant: int) -> np.ndarray:
    """The upper half of a papered wall: a white rail to hang things on, and sprigs of bougainvillea."""
    r, img = PAPER, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    for x in (0, 8):
        pixel.rect(img, x, 5, 4, 11, blend(r[2], r[3], 0.6))
    for y, color in enumerate((TOP[0], PANEL[3], PANEL[2], PANEL[1], blend(r[2], r[1], 0.7))):
        pixel.rect(img, 0, y, T, 1, color)
    ink = {"p": blend(PETAL[3], r[2], 0.3), "q": PETAL[4], "P": blend(PETAL[2], r[2], 0.35), "g": blend(GARDEN[2], r[2], 0.35), "G": blend(GARDEN[3], r[2], 0.35)}
    pixel.grid(img, 2, 8, SPRIG, ink)
    pixel.grid(img, 10, 12, SPRIG, ink)
    if variant:
        pixel.rect(img, 12, 6, 2, 1, r[1])
    return img


def paper_foot(variant: int) -> np.ndarray:
    """The lower half: the paper ends at a chair rail, with white panelling below it."""
    r, p, img = PAPER, PANEL, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, 4, r[2])
    for x in (0, 8):
        pixel.rect(img, x, 0, 4, 4, blend(r[2], r[3], 0.6))
    pixel.put(img, 12, 0, blend(GARDEN[2], r[2], 0.35))
    for y, color in enumerate((p[3], p[2], p[1]), 4):
        pixel.rect(img, 0, y, T, 1, color)
    pixel.rect(img, 0, 7, T, 6, p[2])
    pixel.rect(img, 2, 8, 12, 4, p[1])
    pixel.rect(img, 3, 9, 11, 3, p[3])
    pixel.rect(img, 3, 9, 10, 2, blend(p[2], p[3], 0.5))
    if variant:
        pixel.rect(img, 5, 10, 3, 1, p[1])
    for y, color in enumerate((p[3], p[1], p[0]), 13):
        pixel.rect(img, 0, y, T, 1, color)
    return img


def timber_face(variant: int) -> np.ndarray:
    """The upper half in the inn: a beam that was once a keel, and whitewash on the planks below it."""
    r, w, img = RIB, WASH, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, w[2])
    for y, color in enumerate((TOP[0], r[4], r[3], r[2], r[2], r[1], r[0], w[1])):
        pixel.rect(img, 0, y, T, 1, color)
    pixel.rect(img, (2, 9, 5)[variant], 3, 5, 1, r[1])
    pixel.rect(img, (12, 3, 13)[variant], 2, 2, 2, r[0])
    pixel.put(img, (12, 3, 13)[variant], 2, r[4])
    for y in (11, 15):
        pixel.rect(img, 0, y, T, 1, w[1])
        pixel.rect(img, 0, y - 3, T, 1, w[3])
    if variant == 0:
        pixel.rect(img, 3, 12, 6, 2, r[3])
        pixel.rect(img, 5, 13, 5, 1, r[2])
    elif variant == 2:
        pixel.rect(img, 10, 9, 4, 1, r[3])
    return img


def timber_foot(variant: int) -> np.ndarray:
    """The lower half: more planks, and a skirting of tarred wood that does not mind wet boots."""
    r, w, img = RIB, WASH, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, w[2])
    for y in (3, 7):
        pixel.rect(img, 0, y, T, 1, w[1])
        pixel.rect(img, 0, y - 3, T, 1, w[3])
    if variant == 1:
        pixel.rect(img, 7, 5, 5, 1, r[3])
    elif variant == 2:
        pixel.rect(img, 2, 1, 4, 1, r[3])
        pixel.rect(img, 3, 2, 5, 1, w[1])
    for y, color in enumerate((r[3], r[2], r[2], r[1], r[1], r[0]), 10):
        pixel.rect(img, 0, y, T, 1, color)
    pixel.rect(img, (5, 11, 8)[variant], 11, 1, 4, r[1])
    return img


STRAIGHT = Bank(0, [0] * 16, 0.01)


def rim(edge: str, light: str):
    """The end of a wall where its dark top meets the room, in the color of what the wall is made of."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        if mask in (255 & ~tiles.SE, 255 & ~tiles.SW):
            # The end of a back wall: its lower half stands beside this tile, so the edge runs on up.
            mask &= ~(tiles.E | tiles.NE) if not mask & tiles.SE else ~(tiles.WEST | tiles.NW)
        d = STRAIGHT.distance(mask)
        img = tiles.wide(rim_tile())
        pixel.paint(img, d < 5, TOP[2])
        pixel.paint(img, d < 4, edge)
        pixel.paint(img, d < 2, light)
        pixel.paint(img, d < 1, TOP[0])
        return img

    return paint


# Rug and stairs --------------------------------------------------------------------------------------

RUG = Bank(1, [0] * 16, 1.4)


def rug_tile() -> np.ndarray:
    """The middle of the rug: the anchor of the house, woven tone in tone, and a star between four of them."""
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, CARPET[1])
    pixel.grid(img, 4, 3, ANCHOR, {"o": CARPET[2]})
    for x, y in ((0, 0), (15, 0), (0, 15), (15, 15)):
        pixel.put(img, x, y, BRASS[2])
    for x, y in ((1, 0), (14, 0), (0, 1), (15, 1), (0, 14), (15, 14), (1, 15), (14, 15)):
        pixel.put(img, x, y, CARPET[3])
    return img


def rug_edge(base: np.ndarray, shade: str):
    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = RUG.distance(mask)
        img = tiles.wide(base)
        yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
        cloth = d > 0
        pixel.paint(img, (pixel.shift(cloth, 0, 1) | pixel.shift(cloth, 1, 1)) & ~cloth, shade)
        pixel.paint(img, cloth, CARPET[1])
        pixel.paint(img, cloth & (d < 7) & (d >= 6), BRASS[2])
        pixel.paint(img, cloth & (d < 5) & (d >= 1), CARPET[0])
        pixel.paint(img, cloth & (d < 5) & (d >= 2) & ((xx + yy) % 8 < 2), BLUE[3])
        pixel.paint(img, cloth & (d < 4) & (d >= 3) & ((xx + yy) % 8 == 5), PETAL[3])
        pixel.paint(img, cloth & (d < 2), BRASS[3])
        pixel.paint(img, cloth & (d < 1), BRASS[1])
        return img

    return paint


def stairs() -> np.ndarray:
    """Marble steps, hollowed in the middle by everybody who ever went up."""
    r, img = MARBLE, pixel.new(T, T)
    for y in range(T):
        pixel.rect(img, 0, y, T, 1, (r[4], r[3], r[2], r[1])[y % 4])
    return img


def threshold(base: np.ndarray, light: str, dark: str, line: str):
    """One floor that ends on another: a rounded border and its shade."""
    bank = Bank(0, [0] * 16, 1.0)

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = bank.distance(mask)
        img = tiles.wide(base)
        pixel.paint(img, d < 3, dark)
        pixel.paint(img, d < 2, light)
        pixel.paint(img, d < 1, line)
        return img

    return paint


def build() -> Page:
    page = Page()
    page.ground("paving", [marble(v) for v in range(4)])
    page.ground("floor", [parquet(v) for v in range(4)])
    page.ground("cobble", [flagstones(v) for v in range(4)])
    page.new_row()
    page.ground("wall", [rim_tile()])
    page.info["tiles"]["terrace"] = page.info["tiles"]["brick_wall"] = page.info["tiles"]["wall"]
    page.ground("wall_face", [stone_face(v) for v in range(3)])
    page.ground("wall_foot", [stone_foot(v) for v in range(3)])
    page.ground("rug", [rug_tile()])
    page.ground("stairs", [stairs()])
    page.new_row()
    page.ground("terrace_face", [paper_face(v) for v in range(2)])
    page.ground("terrace_foot", [paper_foot(v) for v in range(2)])
    page.ground("brick_wall_face", [timber_face(v) for v in range(3)])
    page.ground("brick_wall_foot", [timber_foot(v) for v in range(3)])

    for wall, edge, light in (("wall", STONE[1], STONE[3]), ("terrace", PANEL[1], PANEL[3]), ("brick_wall", RIB[2], RIB[3])):
        page.edge(f"{wall}/floor", rim(edge, light))
        for ground in ("paving", "cobble", "stairs", "rug"):
            page.same_edge(f"{wall}/{ground}", f"{wall}/floor")
    for ground, base, ramp in (("floor", parquet(3), "royal_oak"), ("paving", marble(3), "hall_marble"), ("cobble", flagstones(3), "inn_flags")):
        page.edge(ground + "/wall", shaded_floor(base, ramp))
        for wall in ("terrace", "brick_wall"):
            page.same_edge(f"{ground}/{wall}", ground + "/wall")
        page.edge("rug/" + ground, rug_edge(base, RAMP[ramp][1]))
    page.edge("floor/paving", threshold(parquet(3), BRASS[3], BRASS[1], OAK[0]))
    page.same_edge("floor/cobble", "floor/paving")

    page.thing("chest", [[chest(CHEST_CLOSED)], [chest(CHEST_OPEN)]], ["closed", "open"])
    page.new_row()
    glowing = palace_furniture.furnish(page) + museum_furniture.furnish(page)
    for name in glowing:
        page.info["objects"][name]["glow"] = True
    fewer_colors(page)
    return page


if __name__ == "__main__":
    build().save("crownhaven_atoll_interior")
