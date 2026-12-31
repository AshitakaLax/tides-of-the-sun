"""Rooms of Glasswater: Jen's study, the Warm Beaker, the Test Vault, the Empty Workshop.

Walls: `wall` is green glass between ribs of brass, `terrace` white panels that chalk has been wiped off a
thousand times, `brick_wall` the iron of the Test Vault. Floors: `floor` pale wood laid at right angles,
`paving` white tiles, `grating` the vault's plates.
What stands in the rooms is in `glass_furniture.py`, `glass_kitchen.py`, `glass_workshop.py` and
`glass_vault_things.py`.
"""

from __future__ import annotations

import numpy as np

import pixel
import tiles
from glass_furniture import BRASS, GLASS, PANEL, TOP, VIOLET, WOOD, furnish
from glass_kitchen import furnish_kitchen
from glass_vault_things import IRON, PLATE, furnish_vault
from glass_workshop import furnish_workshop
from houses import RAMP, blend
from make_tiles_verbena import CHEST_CLOSED, CHEST_OPEN, chest
from rooms import fewer_colors, shaded_floor
from tiles import PAD, T, Bank, Page

TILE, ROBE_TEAL, CREAM = RAMP["glassroom_tile"], RAMP["harbor_teal"], RAMP["cream"]


# Floors ----------------------------------------------------------------------------------------------

def pale_wood(variant: int) -> np.ndarray:
    """Short boards in squares, two lying and two standing. Whoever laid them owned a set square."""
    r, img = WOOD, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    joint, warm, cool = blend(r[2], r[1], 0.38), blend(r[2], r[3], 0.35), blend(r[2], r[1], 0.12)
    for k, (x, y, lying) in enumerate(((0, 0, True), (8, 0, False), (0, 8, False), (8, 8, True))):
        tone = (k * 3 + variant * 5) % 7
        for half in range(2):
            color = warm if (tone + half * 2) % 5 == 1 else cool if (tone + half * 3) % 7 == 4 else r[2]
            pixel.rect(img, *((x, y + half * 4, 8, 4) if lying else (x + half * 4, y, 4, 8)), color)
            pixel.rect(img, *((x, y + half * 4 + 3, 8, 1) if lying else (x + half * 4 + 3, y, 1, 8)), joint)
    for x, y, w, h in (((2, 1, 4, 1),), ((13, 2, 1, 4), (10, 9, 3, 1)), ((5, 10, 1, 3),), ())[variant]:
        pixel.rect(img, x, y, w, h, blend(r[2], r[1], 0.3))
    return img


def white_tile(variant: int) -> np.ndarray:
    """White tiles, scrubbed every night by the one man who sleeps. A small green one where four corners meet."""
    r, img = TILE, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    joint = blend(r[2], r[1], 0.62)
    for k in (7, 15):
        pixel.rect(img, 0, k, T, 1, joint)
        pixel.rect(img, k, 0, 1, T, joint)
    for x, y in ((1, 1), (9, 1), (1, 9), (9, 9)):
        if (x + y * 2 + variant * 3) % 5 < 3:
            pixel.rect(img, x + 1, y, 3, 1, r[3])
            pixel.put(img, x, y + 1, r[3])
    if variant in (1, 3):
        pixel.rect(img, *((8, 0) if variant == 1 else (0, 8)), 7, 7, blend(r[2], r[3], 0.6))
    if variant == 2:  # one of them has a crack, and nobody will say why
        for x, y in ((9, 13), (10, 12), (10, 11), (11, 10), (12, 10), (13, 9)):
            pixel.put(img, x, y, joint)
    for x in (14, 15, 0):
        for y in (14, 15, 0):
            pixel.put(img, x, y, blend(GLASS[1], r[1], 0.35) if (x, y) == (15, 15) else blend(GLASS[2], r[1], 0.45))
    return img


def iron_floor(variant: int) -> np.ndarray:
    """Plates with a raised tread, a rivet in each corner, and the marks of things that were dropped."""
    r, img = PLATE, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    seam, dim, lit = blend(r[2], r[1], 0.8), blend(r[2], r[1], 0.3), blend(r[2], r[3], 0.45)
    pixel.rect(img, 0, 15, T, 1, seam)
    pixel.rect(img, 15, 0, 1, T, seam)
    pixel.rect(img, 0, 0, 15, 1, lit)
    for y in range(3, 14, 4):
        for x in range(2 + (y // 4) % 2 * 4, 14, 8):
            pixel.rect(img, x, y, 2, 1, lit)
            pixel.rect(img, x + 1, y + 1, 2, 1, dim)
    for x, y in ((1, 2), (13, 2), (1, 13), (13, 13)):
        pixel.put(img, x, y, r[3])
        pixel.put(img, x, y + 1, dim)
    if variant == 1:
        for k in range(5):
            pixel.put(img, 5 + k, 11 - k, dim)
    elif variant == 2:
        for x, y, n in ((6, 7, 4), (5, 8, 6), (6, 9, 5), (8, 10, 2)):
            pixel.rect(img, x, y, n, 1, dim)
    elif variant == 3:
        pixel.rect(img, 9, 5, 4, 1, r[3])
    return img


# Walls -----------------------------------------------------------------------------------------------

def rim_tile() -> np.ndarray:
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, TOP[1])
    return img


def rib(img: np.ndarray, y0: int, y1: int) -> None:
    for x, color in enumerate((BRASS[3], BRASS[2], BRASS[0])):
        pixel.rect(img, x, y0, 1, y1 - y0, color)


def glass_face(variant: int) -> np.ndarray:
    """The upper half: a beam of brass, and panes that catch the light."""
    b, g, img = BRASS, GLASS, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, blend(g[2], g[3], 0.35))
    shine = blend(g[3], g[4], 0.5)
    for k in range(10):
        for w in range((3, 2, 0)[variant]):
            pixel.put(img, 13 - k + w, 6 + k, shine)
    if variant == 2:
        for k in range(4):
            pixel.put(img, 8 - k, 9 + k, shine)
    for y, color in enumerate((TOP[0], b[4], b[3], b[2], b[1], b[0], blend(g[2], g[1], 0.5))):
        pixel.rect(img, 0, y, T, 1, color)
    rib(img, 6, T)
    pixel.rect(img, 0, 2, 3, 2, b[4])
    pixel.put(img, 2, 3, b[1])
    return img


def glass_foot(variant: int) -> np.ndarray:
    """The lower half: the lagoon outside, a rail of brass, a white board along the floor."""
    b, g, p, img = BRASS, GLASS, PANEL, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, 2, blend(g[2], g[3], 0.35))
    pixel.rect(img, 0, 2, T, 7, blend(g[2], g[1], 0.55))
    for x in range(4, T, 5):
        pixel.rect(img, x, 2, 2, 1, g[3])
    for x, y, n in (((5, 6, 3),), ((7, 4, 4), (10, 7, 4)), ((4, 7, 5), (12, 5, 2)))[variant]:
        pixel.rect(img, x, y, n, 1, g[2])
    rib(img, 0, 9)
    for y, color in enumerate((b[0], b[3], b[1], p[3], p[2], p[1], p[0]), 9):
        pixel.rect(img, 0, y, T, 1, color)
    pixel.rect(img, 15, 12, 1, 3, p[1])
    pixel.rect(img, 0, 12, 1, 2, p[4])
    return img


def panel_face(variant: int) -> np.ndarray:
    """The upper half of a white wall: a molding, then a panel that was wiped with a sleeve."""
    p, b, img = PANEL, BRASS, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, p[2])
    pixel.rect(img, 0, 5, 1, 11, p[4])
    pixel.rect(img, 15, 5, 1, 11, p[1])
    for x, y, n in (((3, 9, 5), (5, 11, 6)), ((8, 12, 5), (2, 8, 3)), ((4, 13, 8),), ())[variant]:
        pixel.rect(img, x, y, n, 1, blend(p[2], p[4], 0.55))
        pixel.rect(img, x + 2, y + 1, n, 1, blend(p[2], RAMP["blue"][3], 0.2))
    for y, color in enumerate((TOP[0], p[4], p[3], b[2], b[0], p[1], blend(p[2], p[1], 0.35))):
        pixel.rect(img, 0, y, T, 1, color)
    return img


def panel_foot(variant: int) -> np.ndarray:
    """The lower half: a ledge with ends of chalk on it, green tiles, a dark skirting."""
    p, b, g, img = PANEL, BRASS, GLASS, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, p[2])
    pixel.rect(img, 0, 0, 1, 4, p[4])
    pixel.rect(img, 15, 0, 1, 4, p[1])
    if variant == 1:
        pixel.rect(img, 5, 1, 6, 1, blend(p[2], p[4], 0.55))
    for y, color in enumerate((p[4], b[3], b[1]), 4):
        pixel.rect(img, 0, y, T, 1, color)
    if variant == 2:
        pixel.rect(img, 10, 3, 3, 1, RAMP["blue"][3])
        pixel.rect(img, 6, 3, 2, 1, RAMP["rose"][2])
    pixel.rect(img, 0, 7, T, 6, blend(g[2], g[1], 0.3))
    pixel.rect(img, 0, 7, T, 1, g[1])
    for x in (0, 8):
        pixel.rect(img, x, 8, 6, 1, g[3])
        pixel.rect(img, x + 7, 7, 1, 6, g[1])
    for y, color in enumerate((p[1], blend(p[0], p[1], 0.4), p[0]), 13):
        pixel.rect(img, 0, y, T, 1, color)
    return img


def iron_face(variant: int) -> np.ndarray:
    """The upper half of a wall that expects the worst: a girder, then plate on plate."""
    r, img = IRON, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    for y, color in enumerate((TOP[0], r[4], r[3], blend(r[3], r[2], 0.5), r[1], r[0], r[1], blend(r[2], r[3], 0.6))):
        pixel.rect(img, 0, y, T, 1, color)
    for x in (3, 11):
        pixel.put(img, x, 2, BRASS[3])
        pixel.put(img, x, 3, BRASS[1])
    if variant != 1:
        x = (15, 0, 7)[variant]
        pixel.rect(img, x, 6, 1, 10, r[1])
        for y in (9, 13):
            pixel.put(img, (x + 13) % T, y, r[3])
            pixel.put(img, (x + 2) % T, y, r[3])
    if variant == 2:
        pixel.rect(img, 10, 10, 4, 1, blend(r[2], r[1], 0.6))
        pixel.rect(img, 11, 11, 4, 1, blend(r[2], r[3], 0.5))
    return img


def iron_foot(variant: int) -> np.ndarray:
    """The lower half. It has been hit often, and it has not moved."""
    r, img = IRON, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    pixel.rect(img, 0, 3, T, 1, r[1])
    pixel.rect(img, 0, 4, T, 1, r[3])
    if variant != 1:
        pixel.rect(img, (15, 0, 6)[variant], 0, 1, 3, r[1])
    x = (4, 11, 8)[variant]
    pixel.rect(img, x, 5, 1, 6, r[1])
    for y in (6, 9):
        pixel.put(img, (x + 2) % T, y, r[3])
        pixel.put(img, (x + 14) % T, y, r[3])
    if variant == 1:  # a dent
        for dx, dy, n in ((3, 6, 3), (2, 7, 5), (3, 8, 4)):
            pixel.rect(img, dx, dy, n, 1, r[1])
        pixel.rect(img, 3, 9, 4, 1, r[3])
    for y, color in enumerate((r[1], r[3], blend(r[2], r[1], 0.5), r[1], r[0]), 11):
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


# Rug, stairs, pit ------------------------------------------------------------------------------------

HOURGLASS = """
ggggg
.gsg.
..s..
.gsg.
gsssg
ggggg
"""


def rug_tile() -> np.ndarray:
    """The middle of the rug: violet, with an hourglass in every square and small stars between them."""
    v, img = VIOLET, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, v[1])
    pixel.grid(img, 6, 5, HOURGLASS, {"g": BRASS[2], "s": GLASS[2]})
    for x, y in ((0, 0), (15, 0), (1, 0), (0, 1), (0, 15)):
        pixel.put(img, x, y, blend(v[1], BRASS[2], 0.6))
    for x, y in ((8, 0), (8, 15), (0, 8), (15, 8)):
        pixel.put(img, x, y, v[2])
    return img


def rug_edge(base: np.ndarray, shade: str):
    """A border like the hem of her robe: ivory, gold, teal."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = STRAIGHT.distance(mask) - 1
        img = tiles.wide(base)
        yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
        cloth = d >= 0
        pixel.paint(img, (pixel.shift(cloth, 0, 1) | pixel.shift(cloth, 1, 1)) & ~cloth, shade)
        pixel.paint(img, cloth, VIOLET[1])
        pixel.paint(img, cloth & (d < 10), BRASS[2])
        pixel.paint(img, cloth & (d < 9), ROBE_TEAL[1])
        pixel.paint(img, cloth & (d >= 5) & (d < 7) & (xx % 4 < 2) & ((xx % 4 == 0) == (yy % 2 == 0)), ROBE_TEAL[2])
        pixel.paint(img, cloth & (d < 4), BRASS[2])
        pixel.paint(img, cloth & (d < 3), CREAM[3])
        pixel.paint(img, cloth & (d < 1), CREAM[1])
        return img

    return paint


def stairs() -> np.ndarray:
    """White steps, each with a strip of brass that shows where it ends."""
    p, b, img = PANEL, BRASS, pixel.new(T, T)
    for y in range(T):
        pixel.rect(img, 0, y, T, 1, (p[3], p[3], p[2], p[2], b[3], b[1], p[1], p[0])[y % 8])
    return img


def shaft() -> np.ndarray:
    """A long way down."""
    r, img = TOP, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[0])
    for y in (3, 11):
        pixel.rect(img, 0, y, T, 1, blend(r[0], r[1], 0.7))
    for x, y in ((3, 7), (12, 14), (8, 1)):
        pixel.put(img, x, y, r[1])
    return img


def shaft_edge(mask: int, frame: int, number: int) -> np.ndarray:
    """The rim of a pit, striped as the rules say. Below the far edge one sees the wall that goes down."""
    d = STRAIGHT.distance(mask)
    img = tiles.wide(shaft())
    yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
    r = IRON
    if not mask & tiles.N:
        for y, color in enumerate((r[2], r[2], r[1], r[1], r[1], blend(r[1], r[0], 0.6), r[0], r[0]), 4):
            pixel.paint(img, yy == y, color)
        pixel.paint(img, (yy >= 4) & (yy < 9) & (xx % 8 == 7), r[0])
    pixel.paint(img, d < 4, r[0])
    pixel.paint(img, d < 3, BRASS[2])
    pixel.paint(img, (d < 3) & ((xx + yy) % 8 < 4), r[0])
    pixel.paint(img, d < 1, PLATE[1])
    return img


def threshold(base: np.ndarray, light: str, dark: str, line: str):
    """One floor that ends on another: a strip of brass."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = STRAIGHT.distance(mask)
        img = tiles.wide(base)
        pixel.paint(img, d < 3, dark)
        pixel.paint(img, d < 2, light)
        pixel.paint(img, d < 1, line)
        return img

    return paint


def build() -> Page:
    page = Page()
    page.ground("floor", [pale_wood(v) for v in range(4)])
    page.ground("paving", [white_tile(v) for v in range(4)])
    page.ground("grating", [iron_floor(v) for v in range(4)])
    page.new_row()
    page.ground("wall", [rim_tile()])
    page.info["tiles"]["terrace"] = page.info["tiles"]["brick_wall"] = page.info["tiles"]["wall"]
    page.ground("wall_face", [glass_face(v) for v in range(3)])
    page.ground("wall_foot", [glass_foot(v) for v in range(3)])
    page.ground("rug", [rug_tile()])
    page.ground("stairs", [stairs()])
    page.ground("pit", [shaft()])
    page.new_row()
    page.ground("terrace_face", [panel_face(v) for v in range(4)])
    page.ground("terrace_foot", [panel_foot(v) for v in range(3)])
    page.ground("brick_wall_face", [iron_face(v) for v in range(3)])
    page.ground("brick_wall_foot", [iron_foot(v) for v in range(3)])

    grounds = (("floor", pale_wood(3), "glassroom_wood"), ("paving", white_tile(0), "glassroom_tile"), ("grating", iron_floor(0), "vault_floor"))
    for wall, edge, light in (("wall", BRASS[1], BRASS[3]), ("terrace", PANEL[1], PANEL[3]), ("brick_wall", IRON[2], IRON[4])):
        page.edge(f"{wall}/floor", rim(edge, light))
        for ground in ("paving", "grating", "stairs", "pit"):
            page.same_edge(f"{wall}/{ground}", f"{wall}/floor")
    for ground, base, ramp in grounds:
        page.edge(ground + "/wall", shaded_floor(base, ramp))
        for wall in ("terrace", "brick_wall"):
            page.same_edge(f"{ground}/{wall}", ground + "/wall")
    for ground, base, ramp in grounds[:2]:
        page.edge("rug/" + ground, rug_edge(base, RAMP[ramp][1]))
    page.edge("floor/paving", threshold(pale_wood(3), BRASS[3], BRASS[1], BRASS[0]))
    page.edge("pit/grating", shaft_edge)

    page.thing("chest", [[chest(CHEST_CLOSED)], [chest(CHEST_OPEN)]], ["closed", "open"])
    page.new_row()
    furnish(page)
    furnish_kitchen(page)
    furnish_workshop(page)
    furnish_vault(page)
    fewer_colors(page)
    return page


if __name__ == "__main__":
    build().save("glasswater_interior")
