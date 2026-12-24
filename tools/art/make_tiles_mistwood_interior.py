"""Rooms on Mistwood Isle: Papa Joss's house, the Seedhouse, an inn inside a tree, the Keepers' Hall.

Walls: `wall` is reed woven over posts, `terrace` the carved stone of High Ceiba, `brick_wall` the inside
of a living tree. Floors: `floor` split bamboo, `paving` worn stone, `deck` the wood of the tree.
What stands in the rooms is in `mistwood_furniture.py`.
"""

from __future__ import annotations

import numpy as np

import pixel
import steady
import tiles
from houses import RAMP, blend
from make_tiles_verbena import CHEST_CLOSED, CHEST_OPEN, chest
from mistwood_furniture import furnish
from rooms import fewer_colors, shaded_floor
from tiles import PAD, T, Bank, Page

TOP, REED, BAMBOO, SPLIT, WORN = (RAMP[n] for n in ("room_shade", "woven", "bamboo", "split_bamboo", "worn_stone"))
STONE, TREE, RINGS, MOSS, BARK = (RAMP[n] for n in ("temple_stone", "tree_wall", "tree_floor", "mossy", "jungle_bark"))
CYAN, CREAM, HEARTH, JUNGLE = (RAMP[n] for n in ("cable_cyan", "cream", "hearth", "jungle"))


# Floors ----------------------------------------------------------------------------------------------

def split_bamboo(variant: int) -> np.ndarray:
    """Four slats of split bamboo to a tile. Here and there one shows the ring where a leaf grew."""
    b, img = SPLIT, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, b[2])
    for k in range(4):
        tone = (k * 3 + variant * 5) % 7
        if tone in (1, 4):
            pixel.rect(img, k * 4, 0, 3, T, blend(b[2], b[3], 0.35) if tone == 1 else blend(b[2], b[1], 0.14))
        pixel.rect(img, k * 4 + 3, 0, 1, T, blend(b[2], b[1], 0.5))
    for k, y in (((0, 5),), ((2, 11),), ((1, 2), (3, 9)), ())[variant]:
        pixel.rect(img, k * 4, y, 3, 1, b[3])
        pixel.rect(img, k * 4, y + 1, 3, 1, b[1])
    return img


def worn_stone(variant: int) -> np.ndarray:
    """Flat old stones with rounded corners. Moss has moved into the joints."""
    r, img = WORN, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    joint, moss = blend(r[2], r[1], 0.75), blend(MOSS[1], r[1], 0.35)
    for y, x in ((0, 0), (8, 8)):
        pixel.rect(img, 0, y + 7, T, 1, joint)
        pixel.rect(img, x + 7, y, 1, 7, joint)
        for dx, dy in ((6, 6), (8, 6), (6, 0), (8, 0)):
            pixel.put(img, (x + dx) % T, y + dy, blend(r[2], r[1], 0.4))
        pixel.rect(img, (x + 9) % T, y, 4, 1, r[3])
    if variant in (1, 3):
        pixel.rect(img, 1 if variant == 1 else 9, 1 if variant == 1 else 9, 5, 5, blend(r[2], r[3], 0.4))
    for x, y, n in (((5, 7, 4), (7, 5, 1)), ((13, 15, 3),), ((14, 7, 2), (15, 9, 1), (15, 10, 1)), ())[variant]:
        pixel.rect(img, x, y, n, 1, moss)
    for x, y, n in ((), ((11, 10, 3),), ((2, 3, 3), (4, 4, 2)), ())[variant]:
        pixel.rect(img, x, y, n, 1, blend(r[2], r[1], 0.5))
    return img


def tree_wood(variant: int) -> np.ndarray:
    """The floor of the hollow tree: one piece of wood, worn smooth, with the arcs of its rings."""
    r, img = RINGS, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    soft, warm = blend(r[2], r[1], 0.42), blend(r[2], r[3], 0.7)
    for x, y, n, bend in (((1, 4, 9, 1), (8, 11, 7, -1)), ((3, 8, 10, -1),), ((2, 13, 8, 1), (7, 3, 8, 1)), ((5, 6, 7, -1), (1, 12, 5, 1)))[variant]:
        for k in range(n):
            sag = bend * (1 if abs(k * 2 - n) < n * 0.55 else 0)
            pixel.put(img, x + k, y + sag, soft)
            if k % 5 < 3:
                pixel.put(img, x + k, y + sag - 1, warm)
    return img


# Walls -----------------------------------------------------------------------------------------------

def rim_tile() -> np.ndarray:
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, TOP[1])
    return img


def weave(img: np.ndarray, y0: int, y1: int) -> None:
    """Reed over and under reed, two pixels high and four wide."""
    r = REED
    over, under = blend(r[2], r[3], 0.35), blend(r[2], r[1], 0.3)
    for y in range(y0, y1):
        for x in range(T):
            on = (x // 4 + y // 2) % 2 == 0
            pixel.put(img, x, y, over if on else under)
            if on and x % 4 == 3 or not on and y % 2 == 1:
                pixel.put(img, x, y, blend(r[2], r[1], 0.55))


def reed_face(variant: int) -> np.ndarray:
    """The upper half: a bamboo beam, tied here and there, and the woven mat below it."""
    b, img = BAMBOO, pixel.new(T, T)
    weave(img, 6, T)
    for y, color in enumerate((TOP[0], b[3], b[2], b[2], b[1], b[0])):
        pixel.rect(img, 0, y, T, 1, color)
    x = (4, 11, 7)[variant]
    pixel.rect(img, x, 1, 1, 4, b[4])
    pixel.rect(img, x + 1, 1, 1, 4, b[1])
    if variant == 1:
        for k in (2, 4):
            pixel.rect(img, k, 1, 1, 6, CREAM[1])
            pixel.rect(img, k + 1, 1, 1, 6, REED[0])
    pixel.rect(img, 0, 6, T, 1, REED[1])
    return img


def reed_foot(variant: int) -> np.ndarray:
    """The lower half: the mat, two lengths of bamboo along the floor."""
    b, img = BAMBOO, pixel.new(T, T)
    weave(img, 0, 9)
    for y, color in enumerate((REED[0], b[3], b[2], b[1], b[2], b[1], b[0]), 9):
        pixel.rect(img, 0, y, T, 1, color)
    x = (3, 9)[variant]
    pixel.rect(img, x, 10, 1, 3, b[4])
    pixel.rect(img, x + 1, 10, 1, 3, b[0])
    pixel.rect(img, (x + 7) % 15, 13, 1, 2, b[3])
    pixel.rect(img, (x + 7) % 15 + 1, 13, 1, 2, b[0])
    return img


# What the Tidewrights cut into the wall. `o` is the lit edge of a line, `x` its shaded side.
CARVINGS = {
    "hand": "...oo.....\n..oxox.o..\n..oxoxoxo.\no.oxoxoxox\noxoooooox.\n.oxooooox.\n..ooxxoox.\n..oxoooxx.\n...ooooxo.\n....xxx.o.",
    "wave": "....ooo...\n..ooxxxo..\n.oxx...xo.\n.ox.oo..ox\nox.ox.x.ox\nox.xooo.ox\nox..xxx.ox\n.oo....oox\noxxoooooxx\nxx.xxxxx..",
    "sun": "....ox....\n.o..ox..o.\n..o....o..\n...oooox..\noo.ooxox.o\nxx.oxoox.x\n...oxxxx..\n..o....o..\n.x..ox..x.\n....ox....",
    "wheel": "..o.oo.o..\n.oooooooo.\nooxxoxxxoo\n.oxxoxxxox\noooooooooo\noxxxxoxxxo\n.oxxxoxxo.\nooxxxoxxoo\n.oooooooo.\n..x.xx.x..",
    "leaf": "......oo..\n....oooxx.\n.o.oooxx..\noooooxx.o.\nooxoxx.ooo\n.oxox.ooxx\n..oxoooxx.\n...oxoxx..\n....ox....\n....ox....",
}


def stone_face(variant: int) -> np.ndarray:
    """The upper half in High Ceiba: a lip with moss on it, and in every block one carving."""
    r, img = STONE, pixel.new(T, T)
    for y, color in enumerate((TOP[0], r[4], r[3], r[1], r[0])):
        pixel.rect(img, 0, y, T, 1, color)
    pixel.rect(img, 0, 5, T, 11, blend(r[2], r[3], 0.35))
    pixel.rect(img, 15, 5, 1, 11, r[1])
    pixel.rect(img, 0, 5, 1, 11, r[3])
    pixel.grid(img, 3, 5, list(CARVINGS.values())[variant], {"o": blend(r[2], r[1], 0.8), "x": blend(r[3], r[4], 0.7)})
    for x, n, h in (((1, 4, 1), (11, 3, 2)), ((8, 5, 1),), ((3, 2, 2), (4, 5, 1)), ((12, 3, 1),), ((0, 2, 1), (6, 3, 2)))[variant]:
        pixel.rect(img, x, 1, n, h, MOSS[2])
        pixel.rect(img, x, 1, n - 1, 1, MOSS[3])
        pixel.put(img, x + n // 2, 1 + h, MOSS[1])
    return img


def stone_foot(variant: int) -> np.ndarray:
    """The lower half: smooth blocks. One in four holds a small light, and the current still reaches it."""
    r, img = STONE, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    pixel.rect(img, 0, 0, T, 1, r[1])
    pixel.rect(img, 0, 1, T, 1, r[3])
    x = (5, 12, 5, 9)[variant]
    pixel.rect(img, x, 1, 1, 9, r[1])
    pixel.rect(img, x + 1, 2, 1, 8, r[3])
    for y, color in enumerate((r[1], r[3], blend(r[2], r[1], 0.5), blend(r[2], r[1], 0.5), r[1], r[0]), 10):
        pixel.rect(img, 0, y, T, 1, color)
    if variant == 2:
        pixel.rect(img, 9, 3, 4, 5, r[0])
        pixel.rect(img, 10, 4, 2, 3, CYAN[2])
        pixel.rect(img, 10, 4, 1, 2, CYAN[3])
    elif variant == 3:
        pixel.rect(img, 1, 12, 4, 2, MOSS[1])
        pixel.rect(img, 1, 12, 3, 1, MOSS[2])
    return img


def grain(img: np.ndarray, y0: int, y1: int, shift: int, variant: int) -> None:
    """Wood that grew upward. The lines keep their places at the borders, so any two tiles meet."""
    r = TREE
    sway = np.floor(steady.sin((np.arange(y0, y1) + shift) * np.pi / 16) * 1.6 + 0.5).astype(int)
    lines = ((1, r[1], 0.6), (2, r[3], 0.5), (5, r[1], 0.35), (8, r[3], 0.35), (9, r[1], 0.6), (12, r[1], 0.35), (13, r[3], 0.5))
    for k, (x, color, part) in enumerate(lines):
        for y, s in zip(range(y0, y1), sway):
            if (y + shift + k * 5 + variant * 7) % 16 < 12:
                pixel.put(img, x + (int(s) if 3 < x < 12 else 0), y, blend(r[2], color, part))


def tree_face(variant: int) -> np.ndarray:
    """The upper half of the tree's inside: a lip of bark with moss on it, then the bare wood."""
    r, b, img = TREE, BARK, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    grain(img, 5, T, 0, variant)
    for y, color in enumerate((TOP[0], b[3], b[2], b[1], r[0], r[1])):
        pixel.rect(img, 0, y, T, 1, color)
    for x in range(1, T, 4):
        pixel.rect(img, (x + variant) % T, 1, 1, 3, b[1])
    if variant != 1:
        x = (2, 0, 9)[variant]
        pixel.rect(img, x, 1, 5, 1, MOSS[3])
        pixel.rect(img, x + 1, 2, 5, 1, MOSS[2])
        pixel.rect(img, x + 2, 3, 2, 2, MOSS[1])
    return img


def tree_foot(variant: int) -> np.ndarray:
    """The lower half: the wood swells toward its roots. One tile in three has a knot."""
    r, img = TREE, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    grain(img, 0, 13, 16, variant)
    if variant == 2:
        yy, xx = np.mgrid[0:T, 0:T]
        d = ((xx - 7) / 4.0) ** 2 + ((yy - 5) / 3.4) ** 2
        for edge, color in ((1.3, r[1]), (0.9, r[3]), (0.45, r[1]), (0.12, r[0])):
            pixel.paint(img, d <= edge, color)
    for y, color in enumerate((r[3], r[2], r[1], r[1], r[0]), 11):
        pixel.rect(img, 0, y, T, 1, color)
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


# Rug, ladder, stairs ---------------------------------------------------------------------------------

RUG = Bank(1, [0] * 16, 2.4)
MAT = [JUNGLE[0], JUNGLE[2], JUNGLE[3], JUNGLE[4]]


def rug_tile() -> np.ndarray:
    """The middle of the rug: two fern leaves that meet at a seed."""
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, MAT[1])
    yy, xx = np.mgrid[0:T, 0:T]
    u, v = np.abs(xx - 7.5), np.abs(yy - 7.5)
    pixel.paint(img, (u + v * 1.6 <= 7) & (v >= 1), blend(MAT[1], MAT[2], 0.6))
    pixel.paint(img, (u + v * 1.6 <= 7) & (v < 1), MAT[2])
    pixel.paint(img, u + v <= 1.5, HEARTH[3])
    for x, y in ((0, 0), (15, 0), (0, 15), (15, 15)):
        pixel.put(img, x, y, HEARTH[2])
    return img


def rug_edge(base: np.ndarray, shade: str):
    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = RUG.distance(mask)
        img = tiles.wide(base)
        yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
        cloth = d > 0
        pixel.paint(img, (pixel.shift(cloth, 0, 1) | pixel.shift(cloth, 1, 1)) & ~cloth, shade)
        pixel.paint(img, cloth, MAT[1])
        pixel.paint(img, cloth & (d < 7) & (d >= 6), HEARTH[2])
        pixel.paint(img, cloth & (d < 5) & (d >= 2), CREAM[2])
        pixel.paint(img, cloth & (d < 4) & (d >= 3) & ((xx + yy) // 2 % 2 == 0), HEARTH[2])
        pixel.paint(img, cloth & (d < 1), MAT[0])
        return img

    return paint


def ladder() -> np.ndarray:
    """Two canes of bamboo, rungs between them, and a turn of cord at every joint."""
    b, img = BAMBOO, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, "#2a3328")
    for y in range(1, T, 4):
        pixel.rect(img, 3, y, 10, 1, b[3])
        pixel.rect(img, 3, y + 1, 10, 1, b[1])
    for x in (1, 12):
        for dx, color in enumerate((b[4], b[2], b[1])):
            pixel.rect(img, x + dx, 0, 1, T, color)
        for y in (1, 5, 9, 13):
            pixel.rect(img, x, y, 3, 1, REED[1])
    pixel.rect(img, 0, 0, 1, T, TOP[0])
    pixel.rect(img, 15, 0, 1, T, TOP[0])
    return img


def stairs() -> np.ndarray:
    """Steps cut from one log: a pale worn edge, a dark riser."""
    r, img = RINGS, pixel.new(T, T)
    for y in range(T):
        pixel.rect(img, 0, y, T, 1, (r[4], r[3], r[1], r[0])[y % 4])
    return img


def threshold(base: np.ndarray, light: str, dark: str, line: str):
    """One floor that ends on another: a rounded border and its shade."""
    bank = Bank(0, [0] * 16, 3.0)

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
    page.ground("floor", [split_bamboo(v) for v in range(4)])
    page.ground("paving", [worn_stone(v) for v in range(4)])
    page.ground("deck", [tree_wood(v) for v in range(4)])
    page.new_row()
    page.ground("wall", [rim_tile()])
    page.info["tiles"]["terrace"] = page.info["tiles"]["brick_wall"] = page.info["tiles"]["wall"]
    page.ground("wall_face", [reed_face(v) for v in range(3)])
    page.ground("wall_foot", [reed_foot(v) for v in range(2)])
    page.ground("rug", [rug_tile()])
    page.ground("ladder", [ladder()])
    page.ground("stairs", [stairs()])
    page.new_row()
    page.ground("terrace_face", [stone_face(v) for v in range(5)])
    page.ground("terrace_foot", [stone_foot(v) for v in range(4)])
    page.ground("brick_wall_face", [tree_face(v) for v in range(3)])
    page.ground("brick_wall_foot", [tree_foot(v) for v in range(3)])

    for wall, edge, light in (("wall", BAMBOO[1], BAMBOO[3]), ("terrace", STONE[1], STONE[3]), ("brick_wall", BARK[1], BARK[3])):
        page.edge(f"{wall}/floor", rim(edge, light))
        for ground in ("paving", "deck", "stairs", "ladder"):
            page.same_edge(f"{wall}/{ground}", f"{wall}/floor")
    for ground, base, ramp in (("floor", split_bamboo(3), "split_bamboo"), ("paving", worn_stone(3), "worn_stone"), ("deck", tree_wood(1), "tree_floor")):
        page.edge(ground + "/wall", shaded_floor(base, ramp))
        for wall in ("terrace", "brick_wall"):
            page.same_edge(f"{ground}/{wall}", ground + "/wall")
        page.edge("rug/" + ground, rug_edge(base, RAMP[ramp][1]))
    page.edge("floor/deck", threshold(split_bamboo(3), BAMBOO[3], BAMBOO[1], BAMBOO[0]))
    page.same_edge("floor/paving", "floor/deck")

    page.thing("chest", [[chest(CHEST_CLOSED)], [chest(CHEST_OPEN)]], ["closed", "open"])
    page.new_row()
    furnish(page)
    fewer_colors(page)
    return page


if __name__ == "__main__":
    build().save("mistwood_isle_interior")
