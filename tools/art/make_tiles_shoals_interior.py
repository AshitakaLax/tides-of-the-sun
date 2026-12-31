"""Rooms on the Starlight Shoals: the Lantern House, the Easy Mooring, the Tide Market, the Riggers' Loft.

Everything here was a boat once. Walls: `wall` is painted planks from many hulls under the hem of a sail, `terrace`
the paper and the names of the Lantern House, `brick_wall` tarred timber with a rope and pulleys. Floors: `floor` is
driftwood, `deck` planks lashed with rope, `paving` shell inlay.
What stands in the rooms is in `raft_furniture.py`, `raft_inn.py`, `raft_market.py` and `raft_loft.py`.
"""

from __future__ import annotations

import numpy as np

import pixel
import raft_furniture
import raft_inn
import raft_loft
import raft_market
import tiles
from houses import RAMP, blend
from make_tiles_verbena import CHEST_CLOSED, CHEST_OPEN, chest
from raft_furniture import BOARD, DARK, DECK, PAINT, PAPER, PEARL, PINK, ROPE, ROSE, SAIL, TAR, WOOD, names
from rooms import fewer_colors, shaded_floor
from tiles import PAD, T, Bank, Page


# Floors ----------------------------------------------------------------------------------------------

def driftwood(variant: int) -> np.ndarray:
    """Two broad boards to a tile. The sea has given each one its own gray, and rounded its ends."""
    r, img = BOARD, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    joint, soft, pale = blend(r[2], r[1], 0.7), blend(r[2], r[1], 0.28), blend(r[2], r[3], 0.5)
    gray, warm = blend(r[2], RAMP["star_driftwood"][2], 0.55), blend(r[2], r[3], 0.35)
    if variant in (1, 3):  # one board that came from somewhere else
        y = 0 if variant == 1 else 8
        pixel.rect(img, 0, y, T, 7, gray if variant == 1 else warm)
        for x in (0, 15):
            pixel.rect(img, x, y, 1, 7, joint)
        for x in (2, 13):
            pixel.put(img, x, y + 1, r[1])
            pixel.put(img, x, y + 5, r[1])
    for y in (7, 15):
        pixel.rect(img, 0, y, T, 1, joint)
    for x, y, n in (((3, 3, 5), (9, 11, 4)), ((5, 2, 6), (4, 4, 3), (9, 12, 4)), ((10, 4, 4), (2, 12, 6)), ((3, 2, 4), (4, 10, 6), (7, 12, 5)), ((8, 3, 5),))[variant]:
        pixel.rect(img, x, y, n, 1, soft)
    for x, y, n in (((10, 1, 4),), ((3, 9, 5),), ((3, 1, 3), (9, 9, 4)), ((9, 1, 4),), ((2, 10, 4),))[variant]:
        pixel.rect(img, x, y, n, 1, pale)
    if variant == 2:  # a knot
        pixel.grid(img, 6, 10, ".aa.\nabba\n.aa.", {"a": soft, "b": r[1]})
    return img


def lashed(variant: int) -> np.ndarray:
    """Planks set side by side and tied, never nailed: a raft has to give a little."""
    r, img = DECK, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    joint, soft, pale = blend(r[2], r[1], 0.75), blend(r[2], r[1], 0.3), blend(r[2], r[3], 0.5)
    for k in range(2):
        tone = (r[2], pale, r[2], soft)[(k * 3 + variant) % 4]
        pixel.rect(img, k * 8, 0, 7, T, blend(r[2], tone, 0.6) if tone != r[2] else tone)
        pixel.rect(img, k * 8 + 7, 0, 1, T, joint)
        pixel.rect(img, k * 8, 0, 1, T, pale)
    for x, y, n in (((3, 9, 5), (11, 2, 4)), ((12, 7, 6),), ((4, 1, 3), (10, 11, 4)), ())[variant]:
        pixel.rect(img, x, y, 1, n, soft)
    twine, shade = blend(ROPE[3], r[3], 0.35), blend(ROPE[1], r[1], 0.4)
    for x in (7, 15):  # a turn of rope over every joint
        for dx, dy, color in ((-1, 5, twine), (0, 5, twine), (1, 6, twine), (-1, 7, twine), (0, 7, twine), (1, 8, shade), (-1, 8, shade), (0, 6, shade)):
            pixel.put(img, (x + dx) % T, dy, color)
    return img


def shell_inlay(variant: int) -> np.ndarray:
    """Slips of shell laid like scales. No two have the same shine."""
    r, img = PEARL, pixel.new(T, T)
    base = blend(r[2], r[1], 0.32)
    tints = (base, base, blend(base, ROSE[2], 0.34), blend(base, RAMP["star_shallow"][2], 0.18), blend(base, RAMP["star_violet"][3], 0.24), blend(base, r[3], 0.35))
    line, glint = blend(base, blend(r[1], r[0], 0.12), 0.6), blend(base, r[4], 0.6)
    pixel.rect(img, 0, 0, T, T, base)
    yy, xx = np.mgrid[0:T, 0:T]
    # Each scale is half a circle, 8 wide and 4 high, and lies on the row below it. Rows are half a scale apart.
    for row in range(4, -2, -1):
        for col in range(-1, 3):
            cx, cy = col * 8 + (4 if row % 2 else 0), row * 4
            reach = ((xx + 0.5 - cx - 4) / 4.3) ** 2 + ((yy + 0.5 - cy) / 5.2) ** 2
            inside = (yy >= cy) & (reach <= 1) & (np.abs(xx + 0.5 - cx - 4) < 4)
            number = col % 2 + row % 4 * 2
            border = cx < 0 or cx + 8 > T or cy < 0 or cy + 5 > T
            pixel.paint(img, inside, tints[(number * 5 + (0 if border else variant * 3)) % len(tints)])
            pixel.paint(img, inside & (reach > 0.62), line)
            if (number + variant) % 3 == 0 and not border:
                pixel.rect(img, cx + 3, cy + 1, 2, 1, glint)
    return img


# Walls -----------------------------------------------------------------------------------------------

def rim_tile() -> np.ndarray:
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, DARK[1])
    return img


def plank(img: np.ndarray, y: int, tall: int, r: list[str], variant: int, seed: int) -> None:
    """One strake of an old hull: a lit upper edge, worn spots, a dark lap below."""
    pixel.rect(img, 0, y, T, tall, r[2])
    pixel.rect(img, 0, y, T, 1, r[3])
    pixel.rect(img, 0, y + tall - 1, T, 1, r[1])
    k = (variant * 5 + seed * 3) % 11
    if tall > 4 and k % 3 != 1:  # paint that has come off
        bare = RAMP["star_driftwood"]
        pixel.rect(img, 1 + k, y + 2, 4, 1, bare[3])
        pixel.rect(img, 2 + k, y + 3, 3 if k < 9 else 2, 1, bare[2])


def sail_hem(img: np.ndarray, low: int, wave: list[int]) -> None:
    """The hem of the sail that is this room's roof: broad stripes in faded pink and yellow, laced to a spar."""
    for x in range(T):
        r = PINK if x // 8 == 0 else SAIL
        deep = low + wave[x]
        fold = x % 8
        for y in range(3, deep):
            color = r[3] if fold in (1, 2) else r[1] if fold == 7 else r[2]
            pixel.put(img, x, y, blend(r[2], r[1], 0.5) if y == 3 else color)
        pixel.put(img, x, deep, r[1])
    pixel.rect(img, 0, 0, T, 1, DARK[0])
    pixel.rect(img, 0, 1, T, 1, WOOD[3])
    pixel.rect(img, 0, 2, T, 1, WOOD[1])
    for x in (3, 11):
        for y, color in ((1, ROPE[4]), (2, ROPE[3]), (3, ROPE[2])):
            pixel.put(img, x, y, color)


SCALLOP = [0, 1, 2, 2, 2, 2, 1, 0]


def painted_face(variant: int) -> np.ndarray:
    """The upper half: the hem of the sail, and planks in the paint of the boats they were."""
    img = pixel.new(T, T)
    plank(img, 6, 5, PAPER, variant, 1)
    plank(img, 11, 5, PAINT, variant, 2)
    sail_hem(img, 7, SCALLOP * 2)
    return img


def painted_foot(variant: int) -> np.ndarray:
    """The lower half: two more strakes, and a skirting tied on with rope."""
    img = pixel.new(T, T)
    plank(img, 0, 6, PAINT, variant, 3)
    plank(img, 6, 5, PAPER, variant, 5)
    for y, color in enumerate((WOOD[3], WOOD[2], WOOD[2], WOOD[1], WOOD[0]), 11):
        pixel.rect(img, 0, y, T, 1, color)
    for x in range(0, T, 4):
        pixel.put(img, x, 12, ROPE[4])
        pixel.put(img, x + 1, 13, ROPE[4])
        pixel.put(img, x + 2, 12, ROPE[3])
    return img


def paper_face(variant: int) -> np.ndarray:
    """The upper half of a wall of the Lantern House: a rib of the old hull, and names on strings."""
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, DECK[1])
    names(img, np.ones((T, T), bool), 5, 16, 40 + variant)
    for y, color in enumerate((DARK[0], WOOD[4], WOOD[3], WOOD[1], WOOD[0])):
        pixel.rect(img, 0, y, T, 1, color)
    return img


def paper_foot(variant: int) -> np.ndarray:
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, DECK[1])
    names(img, np.ones((T, T), bool), 1, 12, 50 + variant)
    for y, color in enumerate((WOOD[3], WOOD[2], WOOD[1], WOOD[0]), 12):
        pixel.rect(img, 0, y, T, 1, color)
    return img


def tar_face(variant: int) -> np.ndarray:
    """The upper half in the loft: a beam with a rope that runs through eyes of iron, then tarred boards."""
    r, img = TAR, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    for x in (0, 8):
        pixel.rect(img, x, 6, 1, 10, r[1])
        pixel.rect(img, x + 1, 6, 1, 10, blend(r[2], r[3], 0.6))
    for y, color in enumerate((DARK[0], r[4], r[3], r[3], r[1], r[0], r[1])):
        pixel.rect(img, 0, y, T, 1, color)
    for x in range(T):
        pixel.put(img, x, 3, ROPE[4] if x % 3 else ROPE[2])
    pixel.rect(img, 11, 2, 2, 3, RAMP["relay_iron"][1])
    pixel.put(img, 11, 2, RAMP["relay_iron"][4])
    if variant:
        pixel.rect(img, (4, 12)[variant - 1], 9, 1, 5, blend(r[2], r[1], 0.6))
    return img


def tar_foot(variant: int) -> np.ndarray:
    """The lower half. The boards are lashed to a sill, and the sill hangs on the tower."""
    r, img = TAR, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    for x in (0, 8):
        pixel.rect(img, x, 0, 1, 11, r[1])
        pixel.rect(img, x + 1, 0, 1, 11, blend(r[2], r[3], 0.6))
    if variant == 1:
        pixel.rect(img, 12, 2, 1, 6, blend(r[2], r[1], 0.6))
    for y, color in enumerate((r[0], r[4], r[3], r[2], r[1], r[0]), 10):
        pixel.rect(img, 0, y, T, 1, color)
    for x in (4, 5, 12, 13):
        pixel.rect(img, x, 10, 1, 5, ROPE[4] if x % 2 == 0 else ROPE[2])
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
        pixel.paint(img, d < 5, DARK[2])
        pixel.paint(img, d < 4, edge)
        pixel.paint(img, d < 2, light)
        pixel.paint(img, d < 1, DARK[0])
        return img

    return paint


# Rug, stairs, ladder ---------------------------------------------------------------------------------

STRIPES = "ppppcyyyyycmmmmc"


def rug_tile() -> np.ndarray:
    """Woven from strips of worn-out sails, so every color in it has been to sea."""
    img = pixel.new(T, T)
    ink = {"p": PINK, "y": SAIL, "m": PAINT, "c": PAPER}
    for y, key in enumerate(STRIPES):
        r = ink[key]
        for x in range(T):
            woven = (x // 2 + y) % 2 and key != "c"
            # Paler than the lanterns, which are to be the brightest thing in the house.
            color = blend(r[2], BOARD[3], 0.42)
            pixel.put(img, x, y, blend(color, BOARD[1], 0.14) if woven else color)
    return img


def rug_edge(base: np.ndarray, shade: str):
    """A plait of rope all around."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = STRAIGHT.distance(mask) - 2
        img = tiles.wide(rug_tile())
        yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
        cloth = d >= 0
        pixel.over(img, np.where((~cloth)[..., None], tiles.wide(base), 0).astype(np.uint8))
        pixel.paint(img, (pixel.shift(cloth, 0, 1) | pixel.shift(cloth, 1, 1)) & ~cloth, shade)
        braid = cloth & (d < 4)
        pixel.paint(img, braid, ROPE[4])
        pixel.paint(img, braid & ((xx + yy) % 4 == 0), ROPE[2])
        pixel.paint(img, braid & ((xx + yy) % 4 == 1), ROPE[3])
        pixel.paint(img, cloth & (d >= 4) & (d < 5), PINK[0])
        pixel.paint(img, cloth & (d < 1), ROPE[1])
        return img

    return paint


def stairs() -> np.ndarray:
    r, img = DECK, pixel.new(T, T)
    for y in range(T):
        pixel.rect(img, 0, y, T, 1, (r[4], r[3], r[3], r[2], r[1], r[0], r[0], r[1])[y % 8])
    for y in (2, 10):
        for x in (2, 13):
            pixel.put(img, x, y, ROPE[1])
    return img


def ladder() -> np.ndarray:
    """Rungs lashed between two ropes."""
    r, img = DECK, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, DARK[1])
    for y in range(1, T, 4):
        pixel.rect(img, 3, y, 10, 1, r[4])
        pixel.rect(img, 3, y + 1, 10, 1, r[2])
        pixel.rect(img, 3, y + 2, 10, 1, DARK[0])
    for x in (2, 13):
        for y in range(T):
            pixel.put(img, x, y, ROPE[4] if y % 3 else ROPE[2])
    return img


def threshold(base: np.ndarray, light: str, dark: str, line: str):
    """One floor that ends on another: a rope laid along the seam."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = STRAIGHT.distance(mask)
        yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
        img = tiles.wide(base)
        pixel.paint(img, d < 3, line)
        pixel.paint(img, d < 2, light)
        pixel.paint(img, (d < 2) & ((xx + yy) % 4 == 0), dark)
        return img

    return paint


def build() -> Page:
    page = Page()
    page.ground("floor", [driftwood(v) for v in range(5)])
    page.ground("deck", [lashed(v) for v in range(4)])
    page.ground("paving", [shell_inlay(v) for v in range(4)])
    page.new_row()
    page.ground("wall", [rim_tile()])
    page.info["tiles"]["terrace"] = page.info["tiles"]["brick_wall"] = page.info["tiles"]["wall"]
    page.ground("wall_face", [painted_face(v) for v in range(3)])
    page.ground("wall_foot", [painted_foot(v) for v in range(3)])
    page.ground("rug", [rug_tile()])
    page.ground("stairs", [stairs()])
    page.ground("ladder", [ladder()])
    page.new_row()
    page.ground("terrace_face", [paper_face(v) for v in range(4)])
    page.ground("terrace_foot", [paper_foot(v) for v in range(4)])
    page.ground("brick_wall_face", [tar_face(v) for v in range(3)])
    page.ground("brick_wall_foot", [tar_foot(v) for v in range(2)])

    grounds = (("floor", driftwood(4), "raft_board"), ("deck", lashed(3), "raft_deck"), ("paving", shell_inlay(0), "pearl_shell"))
    for wall, edge, light in (("wall", WOOD[1], WOOD[3]), ("terrace", DECK[1], DECK[3]), ("brick_wall", TAR[2], TAR[3])):
        page.edge(f"{wall}/floor", rim(edge, light))
        for ground in ("deck", "paving", "stairs", "ladder", "rug"):
            page.same_edge(f"{wall}/{ground}", f"{wall}/floor")
    for ground, base, ramp in grounds:
        page.edge(ground + "/wall", shaded_floor(base, ramp))
        for wall in ("terrace", "brick_wall"):
            page.same_edge(f"{ground}/{wall}", ground + "/wall")
        page.edge("rug/" + ground, rug_edge(base, RAMP[ramp][1]))
    page.edge("paving/floor", threshold(shell_inlay(0), ROPE[4], ROPE[2], ROPE[1]))
    page.same_edge("paving/deck", "paving/floor")
    page.edge("deck/floor", threshold(lashed(3), ROPE[4], ROPE[2], ROPE[1]))

    page.thing("chest", [[chest(CHEST_CLOSED)], [chest(CHEST_OPEN)]], ["closed", "open"])
    page.new_row()
    for module in (raft_furniture, raft_inn, raft_market, raft_loft):
        module.furnish(page)
        page.new_row()
    fewer_colors(page)
    return page


if __name__ == "__main__":
    build().save("starlight_shoals_interior")
