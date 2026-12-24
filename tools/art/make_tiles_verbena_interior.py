"""Rooms on Verbena Cay: floor, walls, rug, and the furniture of six houses."""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
import tiles
from houses import LINE, RAMP, ROOF, House, blend
from make_tiles_lantern_cove import glow
from make_tiles_verbena import CHEST_CLOSED, CHEST_OPEN, chest
from make_tiles_windmill_rise import SACK, SACK_INK
from tiles import PAD, T, Bank, Page

DARK, BOARD, PLASTER, WOOD, CREAM = RAMP["indoor_dark"], RAMP["boards"], RAMP["plaster"], RAMP["wood"], RAMP["cream"]
TEAL, CORAL, IRON, BRASS, AMBER = RAMP["paint_teal"], RAMP["paint_coral"], RAMP["iron"], RAMP["brass"], RAMP["amber"]


# Floor and walls -------------------------------------------------------------------------------------

def floor(variant: int) -> np.ndarray:
    """Two broad boards to a tile, with a joint and a little grain here and there."""
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, BOARD[2])
    soft = blend(BOARD[2], BOARD[1], 0.5)
    for y in (7, 15):
        pixel.rect(img, 0, y, T, 1, BOARD[1])
    for x, y, n in ((), ((3, 3, 5),), ((8, 11, 5),), ((2, 12, 4), (10, 4, 3)), ((5, 4, 4),))[variant]:
        pixel.rect(img, x, y, n, 1, soft)
        pixel.rect(img, x + 2, y - 1, n - 1, 1, BOARD[3])
    if variant in (1, 4):
        x, y = (12, 0) if variant == 1 else (4, 8)
        pixel.rect(img, x, y, 1, 7, BOARD[1])
        for dx in (-2, 2):
            pixel.put(img, x + dx, y + 3, BOARD[1])
    return img


def rim_tile() -> np.ndarray:
    """The top of a wall: nothing to see, darker than any room."""
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, DARK[1])
    return img


def wall_face(variant: int) -> np.ndarray:
    """The upper half of a wall: a beam, its shadow, warm plaster."""
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, PLASTER[2])
    for y, color in enumerate((DARK[0], WOOD[3], WOOD[2], WOOD[2], WOOD[0], PLASTER[1], blend(PLASTER[2], PLASTER[1], 0.45))):
        pixel.rect(img, 0, y, T, 1, color)
    pixel.rect(img, (3, 9, 6)[variant], 2, 6, 1, WOOD[1])
    for x, y, n in (((4, 10, 4),), ((9, 12, 5), (2, 9, 2)), ((11, 9, 3),))[variant]:
        pixel.rect(img, x, y, n, 1, PLASTER[3])
        pixel.rect(img, x + 1, y + 1, n, 1, blend(PLASTER[2], PLASTER[1], 0.35))
    return img


def wall_foot(variant: int) -> np.ndarray:
    """The lower half: plaster, a rail, upright boards, a skirting on the floor."""
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, PLASTER[2])
    if variant == 1:
        pixel.rect(img, 5, 1, 4, 1, PLASTER[3])
        pixel.rect(img, 6, 2, 4, 1, blend(PLASTER[2], PLASTER[1], 0.35))
    pixel.rect(img, 0, 4, T, 1, WOOD[4])
    pixel.rect(img, 0, 5, T, 1, WOOD[2])
    pixel.rect(img, 0, 6, T, 1, WOOD[0])
    for x in range(T):
        pixel.rect(img, x, 7, 1, 6, (WOOD[3], WOOD[2], WOOD[2], WOOD[1])[x % 4])
    pixel.rect(img, 0, 7, T, 1, WOOD[1])
    if variant == 2:
        pixel.rect(img, 9, 8, 2, 5, blend(WOOD[2], WOOD[1], 0.4))
    pixel.rect(img, 0, 13, T, 1, WOOD[2])
    pixel.rect(img, 0, 14, T, 1, WOOD[1])
    pixel.rect(img, 0, 15, T, 1, WOOD[0])
    return img


STRAIGHT = Bank(0, [0] * 16, 0.01)
RUG = Bank(1, [0] * 16, 2.4)


def wall_rim(mask: int, frame: int, number: int) -> np.ndarray:
    """A thin worn beam where the top of a wall meets the room."""
    if mask in (255 & ~tiles.SE, 255 & ~tiles.SW):
        # The end of a back wall: its lower half stands beside this tile, so the beam runs on up.
        mask &= ~(tiles.E | tiles.NE) if not mask & tiles.SE else ~(tiles.WEST | tiles.NW)
    d = STRAIGHT.distance(mask)
    img = tiles.wide(rim_tile())
    pixel.paint(img, d < 4, DARK[2])
    pixel.paint(img, d < 3, DARK[3])
    pixel.paint(img, d < 1, DARK[0])
    return img


def floor_by_wall(mask: int, frame: int, number: int) -> np.ndarray:
    """Floor in the shade of a wall: deep under the back wall, narrow beside the left one."""
    img = tiles.wide(floor(0))
    yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
    soft = blend(BOARD[2], BOARD[1], 0.75)
    west = xx < 2
    if not mask & tiles.WEST:
        pixel.paint(img, west, soft)
    if not mask & tiles.N:
        pixel.paint(img, yy < 3, soft)
        pixel.paint(img, yy < 1, BOARD[0])
    elif not mask & tiles.NW and mask & tiles.WEST:
        pixel.paint(img, (yy < 3) & west, soft)
    return img


def rug_tile() -> np.ndarray:
    """The middle of a rug: one woven star."""
    img = pixel.new(T, T)
    r = RAMP["teal"]
    pixel.rect(img, 0, 0, T, T, r[1])
    yy, xx = np.mgrid[0:T, 0:T]
    d = np.abs(xx - 7.5) + np.abs(yy - 7.5)
    pixel.paint(img, d <= 7, CORAL[2])
    pixel.paint(img, d <= 5, CREAM[2])
    pixel.paint(img, d <= 3, r[1])
    pixel.paint(img, d <= 1, CORAL[2])
    return img


def rug_edge(mask: int, frame: int, number: int) -> np.ndarray:
    r = RAMP["teal"]
    d = RUG.distance(mask)
    img = tiles.wide(floor(0))
    yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
    cloth = d > 0
    pixel.paint(img, (pixel.shift(cloth, 0, 1) | pixel.shift(cloth, 1, 1)) & ~cloth, BOARD[1])
    pixel.paint(img, cloth, r[1])
    pixel.paint(img, cloth & (d < 6) & (d >= 5), CORAL[2])
    pixel.paint(img, cloth & (d < 4) & (d >= 2), CREAM[2])
    pixel.paint(img, cloth & (d < 3) & (d >= 2) & ((xx + yy) % 4 == 0), CORAL[1])
    pixel.paint(img, cloth & (d < 1), r[0])
    return img


def ladder() -> np.ndarray:
    """A steep stair as wide as a passage: treads between two rails, on dark boards."""
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, "#3a2436")
    for y in range(0, T, 4):
        pixel.rect(img, 3, y, 10, 1, WOOD[4])
        pixel.rect(img, 3, y + 1, 10, 1, WOOD[2])
        pixel.rect(img, 3, y + 2, 10, 1, WOOD[0])
    for x, light, dark in ((1, WOOD[4], WOOD[2]), (13, WOOD[3], WOOD[1])):
        pixel.rect(img, x, 0, 1, T, light)
        pixel.rect(img, x + 1, 0, 1, T, dark)
    pixel.rect(img, 0, 0, 1, T, WOOD[0])
    pixel.rect(img, 15, 0, 1, T, WOOD[0])
    return img


# Furniture -------------------------------------------------------------------------------------------

class Room(House):
    """A house's helpers, with furniture of a lit top and a shaded front."""

    def paint(self, *boxes: tuple[int, int, int, int, str], line: bool = True) -> np.ndarray:
        img = pixel.new(self.w, self.h)
        for x, y, w, h, color in boxes:
            pixel.rect(img, x, y, w, h, color)
        return self.layer(img, line)

    def bench(self, x: int, y: int, w: int, top: int, ramp: str = "wood", panel: str = "") -> np.ndarray:
        """A top seen from above and a front down to the floor, on legs or closed with panels."""
        r = RAMP[ramp]
        img = pixel.new(self.w, self.h)
        low = self.h - 1
        if panel:
            p = RAMP[panel]
            pixel.rect(img, x + 1, y + top, w - 2, low - y - top, p[2])
            pixel.rect(img, x + 1, low - 1, w - 2, 1, p[1])
            for k in range(x + 1, x + w - 1, 8):
                pixel.rect(img, k, y + top + 1, 1, low - y - top - 1, p[3])
                pixel.rect(img, k + 7, y + top + 1, 1, low - y - top - 1, p[1]) if k + 7 < x + w - 1 else None
        else:
            for k in (x + 1, x + w - 4):
                pixel.rect(img, k, y + top, 3, low + 1 - y - top, r[2])
                pixel.rect(img, k + 2, y + top, 1, low + 1 - y - top, r[1])
        pixel.rect(img, x, y, w, top, r[3])
        pixel.rect(img, x, y, w, 1, r[-1])
        if top > 5:
            pixel.rect(img, x + 3, y + top // 2, w // 3, 1, r[2])
            pixel.rect(img, x + w // 2, y + top // 2 + 1, w // 4, 1, r[2])
        pixel.rect(img, x, y + top, w, 2, r[2])
        pixel.rect(img, x, y + top + 1, w, 1, r[1])
        return self.layer(img)

    def end(self, layers: list[np.ndarray], shade: tuple[float, float, float, float] | None = None) -> np.ndarray:
        out = pixel.stack(layers, LINE)
        if shade:
            cx, cy, rx, ry = shade
            spot = ((self.xx + 0.5 - cx) / rx) ** 2 + ((self.yy + 0.5 - cy) / ry) ** 2 <= 1
            pixel.paint(out, spot & (out[..., 3] == 0) & ((self.xx + self.yy) % 2 == 0), BOARD[0])
        return out


def bed() -> np.ndarray:
    f = Room(1, 2)
    quilt = pixel.new(f.w, f.h)
    colors = (TEAL[2], CREAM[3], CORAL[2], RAMP["hair_honey"][3])
    for j in range(4):
        for i in range(3):
            pixel.rect(quilt, 2 + i * 4, 13 + j * 4, 4, 4, colors[(i + j * 2) % 4])
            pixel.rect(quilt, 2 + i * 4, 16 + j * 4, 4, 1, blend(colors[(i + j * 2) % 4], WOOD[1], 0.25))
    pixel.rect(quilt, 2, 11, 12, 2, CREAM[3])
    pixel.rect(quilt, 2, 12, 12, 1, CREAM[2])
    return f.end([
        f.paint((1, 1, 14, 6, WOOD[2]), (1, 1, 14, 1, WOOD[4]), (4, 3, 1, 4, WOOD[1]), (8, 3, 1, 4, WOOD[1]), (11, 3, 1, 4, WOOD[1])),
        f.paint((2, 6, 12, 22, CREAM[2])),
        f.paint((3, 6, 10, 5, CREAM[3]), (3, 10, 10, 1, CREAM[2]), (11, 7, 2, 3, CREAM[2])),
        f.layer(quilt),
        f.paint((1, 27, 14, 4, WOOD[2]), (1, 27, 14, 1, WOOD[4]), (1, 30, 14, 1, WOOD[1])),
    ])


BOOKSHELF = """
wwwwwwwwwwwwww
wdddddddddddde
wrgbdcrggydtTe
wrgbbcrggydtTe
wrgbbcrggydtTe
wrgbbcrggydtTe
weeeeeeeeeeeee
wdddddddddddde
wddygrdccbbrge
wbtygrrccbbrge
wbtygrrccbbrge
wbtygrrccbbrge
weeeeeeeeeeeee
eddddddddddddd
"""


def bookshelf() -> np.ndarray:
    f = Room(1, 1)
    ink = {"w": WOOD[3], "e": WOOD[1], "d": "#43263a", "r": RAMP["red"][1], "g": RAMP["green"][2], "b": RAMP["blue"][2], "c": CREAM[2],
           "y": BRASS[2], "t": TEAL[1], "T": TEAL[2]}
    return f.end([f.grid(BOOKSHELF, ink, 1, 1)])


SEA_CHART = """
ppppppppppppppppppppp
psspppppppppppspppppq
psgsppplppplpppsppppq
psggsplppplppppppppcq
ppsspppppppkppppppccq
pppppkkkkkkppppppppcq
ppppkpppppppplpplpppq
qqqqqqqqqqqqqqqqqqqqq
"""


def chart_table() -> np.ndarray:
    """The parents' chart: one island, and a pencil line that runs off the paper."""
    f = Room(2, 1)
    ink = {"p": CREAM[3], "q": CREAM[1], "s": RAMP["shallow"][2], "g": RAMP["leaf"][2], "l": CREAM[2], "k": RAMP["slate"][1], "c": CORAL[2]}
    return f.end([
        f.bench(1, 3, 30, 7),
        f.grid(SEA_CHART, ink, 4, 1),
        f.paint((27, 3, 3, 3, BRASS[2]), (27, 3, 2, 1, BRASS[3]), (28, 4, 1, 1, BRASS[4])),
        f.paint((1, 1, 1, 5, CREAM[3]), (1, 0, 1, 1, AMBER[3])),
    ])


def table() -> np.ndarray:
    """The kitchen table, laid for whoever comes."""
    f = Room(3, 1)
    bowl = lambda x, y, inside: f.paint((x, y, 5, 2, TEAL[3]), (x + 1, y, 3, 1, inside), (x + 1, y + 2, 3, 1, TEAL[1]))
    return f.end([
        f.bench(1, 2, 46, 8),
        f.paint((15, 1, 18, 9, CREAM[3]), (15, 10, 18, 2, CREAM[2]), (15, 2, 18, 1, CORAL[2]), (15, 8, 18, 1, CORAL[2]), line=False),
        bowl(7, 4, AMBER[2]), bowl(37, 4, AMBER[2]),
        f.grid(".GgG.\nfGgfG\n.gGg.\n.tTt.\n.ttt.", {"G": RAMP["leaf"][3], "g": RAMP["leaf"][2], "f": RAMP["coral_pink"][2], "t": TEAL[1], "T": TEAL[3]}, 22, 1),
        f.paint((29, 5, 2, 2, CORAL[2])),
    ])


def desk() -> np.ndarray:
    """Bastian's: a log book, an inkwell, everything square to the edge."""
    f = Room(2, 1)
    return f.end([
        f.bench(1, 3, 30, 7),
        f.paint((8, 3, 12, 6, CREAM[3]), (13, 3, 1, 6, CREAM[1]), (9, 5, 3, 1, RAMP["slate"][2]), (9, 7, 3, 1, RAMP["slate"][2]), (15, 5, 4, 1, RAMP["slate"][2]), (8, 9, 12, 1, RAMP["leather"][1])),
        f.paint((23, 4, 3, 3, RAMP["blue"][1]), (23, 4, 2, 1, RAMP["blue"][3])),
        f.paint((26, 0, 1, 5, CREAM[3]), line=False),
        f.paint((3, 2, 3, 5, BRASS[2]), (3, 2, 1, 5, BRASS[3]), (4, 1, 1, 1, AMBER[4])),
    ])


def tea_table() -> np.ndarray:
    """Mint tea for two."""
    f = Room(2, 1)
    pot = "...m....\n.ssss..s\nmsSsssss\nmsssssd.\n.msssd.."
    cup = lambda x: f.paint((x, 5, 3, 3, CREAM[3]), (x, 5, 3, 1, RAMP["leaf"][3]), (x, 7, 3, 1, CREAM[1]))
    return f.end([
        f.bench(1, 3, 30, 7),
        f.paint((8, 2, 16, 8, TEAL[2]), (8, 2, 16, 1, TEAL[3]), (8, 10, 16, 2, TEAL[1]), line=False),
        f.grid(pot, {"m": ROOF[1], "s": ROOF[2], "S": ROOF[3], "d": ROOF[1]}, 12, 1), cup(4), cup(25),
    ])


SCALES = """
.......B.......
.bbbbbbBbbbbbb.
.d.....b.....d.
BBBb...b...BBBb
.bb....b....bb.
.....Bbbbd.....
"""


def counter() -> np.ndarray:
    """The shop's counter: scales, mangoes, a cash box that is really a biscuit tin."""
    f = Room(5, 1)
    c, a = RAMP["coral_gold"], AMBER
    fruit = pixel.new(f.w, f.h)
    for x, y in ((52, 2), (55, 2), (58, 2), (53, 0), (56, 0)):
        pixel.rect(fruit, x, y, 3, 3, a[2])
        pixel.rect(fruit, x, y, 2, 1, a[3])
        pixel.put(fruit, x + 2, y + 2, RAMP["coral_pink"][2])
    return f.end([
        f.bench(1, 4, 78, 5, "wood", "paint_teal"),
        f.grid(SCALES, {"b": BRASS[2], "B": BRASS[3], "d": BRASS[1]}, 7, 1),
        f.layer(fruit),
        f.paint((50, 4, 12, 4, RAMP["canvas"][2]), (50, 4, 12, 1, RAMP["canvas"][3]), (51, 6, 10, 1, RAMP["canvas"][1])),
        f.paint((28, 3, 10, 5, CORAL[2]), (28, 3, 10, 1, CORAL[3]), (28, 5, 10, 1, CREAM[3]), (32, 5, 2, 2, BRASS[3])),
        f.paint((67, 3, 8, 2, RAMP["blue"][2]), (67, 5, 8, 2, CREAM[3]), (67, 7, 8, 1, CORAL[1]), (67, 3, 8, 1, RAMP["blue"][3])),
        f.paint((43, 4, 3, 3, BRASS[2]), (44, 3, 1, 1, BRASS[3]), (43, 4, 1, 2, BRASS[4]), (42, 7, 5, 1, BRASS[1])),
    ])


CRATE = """
33333333333333
32222222222221
3a111aa111aa11
32222222222221
3222b2222b2221
33333333333331
3a111aa111aa11
32222222222221
32b222222b2221
32222222222221
3a111aa111aa11
32222222222221
11111111111111
"""
BARREL = """
...333322211...
.33222222221110.
.32555555554110.
.33222222221110.
.iIIIiiiiiiiiii.
3322322232211110
3322322232211110
3322322232211110
3322322232211110
iIIIiiiiiiiiiiii
.32232223221110.
.32232223221110.
.iIIIiiiiiiiiii.
..322322322111..
"""


def barrel() -> np.ndarray:
    f = Room(1, 1)
    ink = palette.keys(**{"0123": "wood"}) | {"5": "#4b2b38", "4": WOOD[1], "i": IRON[1], "I": IRON[3]}
    grid = "\n".join(row.ljust(16, ".")[1:15] for row in BARREL.strip("\n").split("\n"))
    return f.end([f.grid(grid, ink, 1, 1)])


def crate() -> np.ndarray:
    f = Room(1, 1)
    return f.end([f.grid(CRATE, palette.keys(**{"0123": "wood"}) | {"a": WOOD[0], "b": WOOD[0]}, 1, 2)])


def dog_beds() -> np.ndarray:
    """Two cushions pushed together, with the hollow of a dog in each."""
    f = Room(2, 1)
    layers = []
    for cx, r in ((23, RAMP["red"]), (9, RAMP["teal"])):
        img = pixel.new(f.w, f.h)

        def oval(rx: float, ry: float, dy: float = 0) -> np.ndarray:
            return ((f.xx + 0.5 - cx) / rx) ** 2 + ((f.yy + 0.5 - 8.2 - dy) / ry) ** 2 <= 1

        w = RAMP["canvas"]
        pixel.paint(img, oval(8, 6.6), w[2])
        pixel.paint(img, oval(8, 6.6) & (f.yy > 9), w[1])
        pixel.paint(img, oval(8, 6.6) & (f.yy < 4), w[3])
        pixel.paint(img, oval(8, 6.6) & ((f.xx + f.yy) % 3 == 0), blend(w[2], w[1], 0.5))
        pixel.paint(img, oval(6.2, 4.6, -0.6), r[0])
        pixel.paint(img, oval(5.8, 4.2, -0.2), r[2])
        pixel.paint(img, oval(4.4, 2.8, 0.2), r[1])
        pixel.paint(img, oval(3.6, 2, 0.8), r[2])
        layers.append(f.layer(img))
    return f.end(layers + [f.grid("bb..b\nbbbbb\nbb..b", {"b": CREAM[3]}, 13, 11)])


def flour_sacks() -> np.ndarray:
    f = Room(2, 1)
    big = "\n".join(SACK.strip("\n").split("\n"))
    return f.end([f.grid(big, SACK_INK, 11, 0), f.grid(big, SACK_INK, 2, 5), f.grid(big, SACK_INK, 20, 5), f.grid(big, SACK_INK, 11, 6)])


def grindstone() -> np.ndarray:
    """Two millstones in a wooden tub, the hopper above them, flour on everything."""
    f = Room(3, 2)
    r, w = RAMP["rock"], WOOD
    img = pixel.new(f.w, f.h)

    def drum(cx: float, top: float, rx: float, ry: float, tall: int) -> tuple[np.ndarray, np.ndarray]:
        lid = ((f.xx + 0.5 - cx) / rx) ** 2 + ((f.yy + 0.5 - top) / ry) ** 2 <= 1
        side = lid.copy()
        for k in range(1, tall + 1):
            side |= pixel.shift(lid, 0, k)
        return lid, side & ~lid

    lid, side = drum(23, 17, 21, 7.4, 7)
    pixel.paint(img, side, w[2])
    pixel.paint(img, side & (f.xx % 5 == 0), w[1])
    pixel.paint(img, side & (f.xx % 5 == 1), w[3])
    pixel.paint(img, side & (f.xx > 34), w[1])
    pixel.paint(img, side & (pixel.shift(lid, 0, 4) & ~pixel.shift(lid, 0, 3)), IRON[1])
    pixel.paint(img, lid, w[4])
    inner, _ = drum(23, 17, 19, 6.2, 0)
    pixel.paint(img, inner, CREAM[3])
    pixel.paint(img, inner & ((f.xx * 3 + f.yy * 5) % 11 == 0), CREAM[2])
    stone = pixel.new(f.w, f.h)
    lid, side = drum(23, 12, 15.4, 5, 5)
    pixel.paint(stone, side, r[1])
    pixel.paint(stone, side & (f.xx < 26), r[2])
    pixel.paint(stone, side & (f.xx < 13), r[3])
    pixel.paint(stone, lid, r[3])
    a = np.degrees(steady.arctan2((f.yy + 0.5 - 12) * 3, f.xx + 0.5 - 23))
    pixel.paint(stone, lid & (np.mod(a, 45) < 9), r[2])
    pixel.paint(stone, lid & (f.xx + f.yy * 2 < 38) & (np.mod(a, 45) >= 9), r[4])
    hopper = f.cloth([(14, 1), (32, 1), (27, 10), (19, 10)], "wood", folds=[((20, 2), (21, 9)), ((26, 2), (25, 9))])
    grain = f.paint((15, 1, 16, 2, RAMP["hair_honey"][3]), (17, 1, 5, 1, RAMP["hair_honey"][4]), line=False)
    legs = f.paint((8, 2, 2, 13, w[2]), (36, 2, 2, 13, w[2]), (8, 2, 30, 2, w[3]), (8, 2, 1, 13, w[3]))
    chute = f.paint((39, 20, 6, 3, w[3]), (39, 22, 6, 1, w[1]), (40, 20, 5, 1, CREAM[3]))
    return f.end([f.layer(img), f.layer(stone), legs, hopper, grain, chute, f.grid(SACK, SACK_INK, 38, 22)], (25, 29, 20, 2.6))


GUITAR = """
............kk
...........k2k
..........3k0.
.........3k0..
........3k0...
....33.3k0....
...3223k03....
..3222k0221...
..322kk2221...
..32k00k21....
.322k00k221...
.3222kk2221...
.32222222211..
..322222211...
...1111111....
"""


def guitar() -> np.ndarray:
    f = Room(1, 1)
    ink = palette.keys(**{"0123": "hair_honey"}) | {"k": WOOD[1], "0": WOOD[0], "1": RAMP["hair_honey"][1]}
    return f.end([f.limb([(3, 9), (2, 14.6)], [1.6, 1.4], "wood"), f.limb([(11, 9), (13, 14.6)], [1.6, 1.4], "wood"), f.grid(GUITAR, ink, 1, 0)])


def hammock() -> np.ndarray:
    """A striped hammock between two posts, a pillow at one end."""
    f = Room(2, 1)
    layers = [f.limb([(2, 14.6), (2, 1.6)], [2.8, 2.4], "wood"), f.limb([(30, 14.6), (30, 1.6)], [2.8, 2.4], "wood"),
              f.dots([(4 + i, 3 + i // 2, RAMP["canvas"][3]) for i in range(3)] + [(27 - i, 3 + i // 2, RAMP["canvas"][3]) for i in range(3)])]
    mask = pixel.poly(f.w, f.h, [(5, 4), (9, 5.6), (16, 6.4), (23, 5.6), (27, 4), (25.5, 9), (21, 12), (16, 13), (11, 12), (6.5, 9)])
    img = pixel.new(f.w, f.h)
    curve = np.abs(f.xx - 15.5) ** 2 / 40
    lane = np.floor((f.yy + curve - 4) / 2).astype(int)
    pixel.paint(img, mask, CREAM[3])
    pixel.paint(img, mask & (lane % 2 == 1), CORAL[2])
    low = mask & ~pixel.shift(mask, 0, -2)
    pixel.paint(img, low, CORAL[1])
    layers += [f.layer(img), f.paint((7, 4, 5, 3, CREAM[3]), (7, 6, 5, 1, CREAM[1]))]
    return f.end(layers, (16, 14.6, 11, 1.4))


def lamp(frame: int) -> np.ndarray:
    """The light of the tower: a great lens on a brass drum. The bright facet wanders round."""
    f = Room(2, 1)
    img = pixel.new(f.w, f.h)
    glass = pixel.poly(f.w, f.h, [(9, 1), (23, 1), (26, 5), (26, 8), (23, 11), (9, 11), (6, 8), (6, 5)])
    a = AMBER
    facet = (f.xx - 6) // 5
    for i in range(4):
        tone = (4, 3, 2, 3)[(i - frame) % 4]
        pixel.paint(img, glass & (facet == i), a[tone])
    pixel.paint(img, glass & ((f.xx - 6) % 5 == 4), a[1])
    pixel.paint(img, glass & ((f.yy == 3) | (f.yy == 8)), blend(a[2], a[1], 0.4))
    pixel.paint(img, glass & (f.yy == 1), a[4])
    pixel.paint(img, glass & (np.abs(f.xx - 15.5) < 3) & (f.yy > 3) & (f.yy < 8), a[4])
    base = f.paint((8, 12, 16, 3, BRASS[2]), (8, 12, 16, 1, BRASS[3]), (5, 14, 22, 1, BRASS[1]), (10, 12, 3, 1, BRASS[4]))
    return f.end([base, f.layer(img)], (17, 14.8, 15, 1.4))


def net_pile() -> np.ndarray:
    f = Room(1, 1)
    heap = pixel.poly(f.w, f.h, [(1, 14.6), (2, 9), (5, 5), (9, 3.4), (12, 6), (14, 9), (15, 14.6)])
    img = pixel.new(f.w, f.h)
    c = RAMP["canvas"]
    pixel.paint(img, heap, blend(c[1], c[0], 0.35))
    pixel.paint(img, heap & (((f.xx + f.yy) % 4 == 0) | ((f.xx - f.yy) % 4 == 0)), c[2])
    pixel.paint(img, heap & (f.xx + f.yy < 13) & (((f.xx + f.yy) % 4 == 0) | ((f.xx - f.yy) % 4 == 0)), c[3])
    gold = RAMP["coral_gold"]
    cork = lambda x, y: f.paint((x, y, 3, 2, gold[2]), (x, y, 2, 1, gold[3]))
    return f.end([f.layer(img), cork(3, 8), cork(9, 6), cork(6, 12), cork(11, 11)])


PLANT = """
.....G...LG...
..LG.GG.LGG...
.LGGG.GGGG.LG.
.GG.GGgGG.LGGG
LG...ggG.GGG.g
GGGG.GgGGGg...
gGGGGGgGgg.LG.
..ggGGggGGGGGg
....ggggggGgg.
...TTTTTTTt...
...dddddddd...
....TtttttD...
....TttttdD...
.....tttdd....
.....ttddd....
"""


def plant() -> np.ndarray:
    f = Room(1, 1)
    g = RAMP["leaf"]
    return f.end([f.grid(PLANT, {"L": g[3], "G": g[2], "g": g[1], "T": ROOF[3], "t": ROOF[2], "d": ROOF[1], "D": ROOF[1]}, 1, 1)])


HALF_SHELL = """
...3332...
.33aaa322.
33a333a322
3a33aa3a32
3a3a33a332
33a3aa3322
"""
GEAR = """
..b.b..
.bBBbb.
bBBkbbb
.BkkkB.
bBbkbbd
.bbbbd.
..d.d..
"""


def robot_parts() -> np.ndarray:
    """What six shell-bots are made of, sorted by size."""
    f = Room(2, 1)
    ink = {"2": ROOF[2], "3": blend(ROOF[2], ROOF[3], 0.5), "a": ROOF[1]}
    gear = {"b": BRASS[2], "B": BRASS[3], "k": BRASS[0], "d": BRASS[1]}
    blue = RAMP["blue"]
    return f.end([
        f.grid(HALF_SHELL, ink, 1, 2),
        f.grid(HALF_SHELL, ink, 4, 8),
        f.paint((13, 2, 8, 6, blue[1]), (13, 2, 8, 1, RAMP["steel"][3]), (13, 7, 8, 1, RAMP["steel"][2]), (15, 3, 1, 4, blue[3]), (18, 3, 1, 4, blue[3])),
        f.grid(GEAR, gear, 23, 1),
        f.paint((17, 10, 1, 5, BRASS[2]), (17, 14, 2, 1, BRASS[3])), f.paint((20, 10, 1, 5, BRASS[2]), (20, 14, 2, 1, BRASS[3])), f.paint((23, 10, 1, 5, BRASS[2]), (23, 14, 2, 1, BRASS[3])),
        f.paint((26, 10, 5, 4, IRON[2]), (26, 10, 5, 1, IRON[3]), (27, 12, 1, 1, RAMP["cyan"][3]), (29, 12, 1, 1, RAMP["cyan"][3])),
    ], (16, 14.6, 15, 1.4))


def shelf() -> np.ndarray:
    """Two boards of jars, rolls and tins between uprights."""
    f = Room(2, 1)
    back = f.paint((1, 1, 30, 14, "#4a2c3a"), (1, 1, 30, 1, WOOD[4]), (1, 2, 30, 1, WOOD[2]), (1, 8, 30, 1, WOOD[4]), (1, 9, 30, 1, WOOD[1]), (1, 14, 30, 1, WOOD[2]),
                   (1, 1, 2, 14, WOOD[3]), (29, 1, 2, 14, WOOD[1]))
    goods = pixel.new(f.w, f.h)
    for x, w, h, color, light in ((4, 3, 4, TEAL[2], TEAL[3]), (8, 3, 3, AMBER[2], AMBER[3]), (12, 4, 4, CREAM[2], CREAM[3]), (17, 3, 5, RAMP["green"][2], RAMP["green"][3]), (21, 3, 3, CORAL[2], CORAL[3]), (25, 3, 4, RAMP["blue"][2], RAMP["blue"][3])):
        pixel.rect(goods, x, 8 - h, w, h, color)
        pixel.rect(goods, x, 8 - h, w - 1, 1, light)
        pixel.rect(goods, x, 8 - h, 1, h, light)
    for x, w, h, color, light in ((4, 5, 3, RAMP["canvas"][2], RAMP["canvas"][3]), (10, 3, 4, RAMP["red"][1], RAMP["red"][2]), (14, 3, 4, BRASS[2], BRASS[3]), (18, 6, 3, CREAM[2], CREAM[3]), (25, 3, 4, TEAL[1], TEAL[2])):
        pixel.rect(goods, x, 14 - h, w, h, color)
        pixel.rect(goods, x, 14 - h, w - 1, 1, light)
        pixel.rect(goods, x, 14 - h, 1, h, light)
    return f.end([back, goods])


SHIELD_MARK = """
iiii..iiii
.....Hh...
ppppHhpppp
pPPPHPPPPp
pPPPhHPPPp
pPPPPPPPPp
pPPPPPPPPp
pPPPPPPPPp
.pPPPPPPp.
.pPPPPPPp.
..pPPPPp..
...pPPp...
....pp....
"""


def shield_hook() -> np.ndarray:
    """A hook on the wall of the lighthouse. The wood is paler where a pointed shield once hung."""
    f = Room(1, 1)
    board = f.paint((1, 0, 14, 15, WOOD[2]), (1, 0, 14, 1, WOOD[4]), (1, 7, 14, 1, WOOD[1]), (1, 14, 14, 1, WOOD[1]), (1, 0, 1, 15, WOOD[3]))
    rows = "\n".join(row.replace("i", ".") for row in SHIELD_MARK.strip("\n").split("\n"))
    return f.end([board, f.grid(rows, {"p": WOOD[3], "P": WOOD[4], "H": IRON[3], "h": IRON[0]}, 3, 1, line=False)])


def flames(img: np.ndarray, x: int, y: int, w: int, h: int, frame: int) -> None:
    """A small fire: tongues of three colors that change places."""
    a = AMBER
    tall = ((2, 4, 3, 4, 2, 3), (3, 3, 4, 2, 4, 2), (2, 4, 2, 4, 3, 3), (3, 2, 4, 3, 3, 2))[frame]
    for i in range(w):
        t = min(h, tall[(i + (i // 6)) % 6])
        pixel.rect(img, x + i, y + h - t, 1, t, a[2])
        pixel.rect(img, x + i, y + h - max(t - 1, 1), 1, max(t - 1, 1), a[3])
        if t > 3:
            pixel.rect(img, x + i, y + h - 2, 1, 2, a[4])


KETTLE = """
..mm...
.m..m..
.ssss.s
ssSssss
sssssd.
"""


def small_stove(frame: int) -> np.ndarray:
    """A round iron stove with a copper kettle on it."""
    f = Room(1, 1)
    body = pixel.new(f.w, f.h)
    shape = pixel.poly(f.w, f.h, [(3, 6), (13, 6), (14.4, 9), (13.6, 14), (2.4, 14), (1.6, 9)])
    pixel.paint(body, shape, IRON[1])
    pixel.paint(body, shape & (f.xx < 5), IRON[2])
    pixel.rect(body, 2, 6, 12, 1, IRON[3])
    pixel.rect(body, 3, 14, 2, 2, IRON[1])
    pixel.rect(body, 11, 14, 2, 2, IRON[1])
    pixel.rect(body, 5, 9, 6, 4, "#5a2028")
    flames(body, 5, 9, 6, 4, frame)
    pixel.rect(body, 8, 9, 1, 4, IRON[0])
    kettle = f.grid(KETTLE, {"m": IRON[2], "s": ROOF[2], "S": ROOF[3], "d": ROOF[1]}, 4, 1)
    return f.end([f.layer(body), kettle])


def stove(frame: int) -> np.ndarray:
    """Gran Odile's range: stone, an oven with a fire, a big pot and a spoon."""
    f = Room(2, 1)
    r = RAMP["rock"]
    body = pixel.new(f.w, f.h)
    pixel.rect(body, 1, 5, 30, 10, r[2])
    pixel.rect(body, 1, 5, 30, 2, IRON[1])
    pixel.rect(body, 1, 5, 30, 1, IRON[2])
    for x, y, n in ((2, 9, 5), (5, 12, 5), (24, 8, 6), (22, 11, 5)):
        pixel.rect(body, x, y, n, 1, r[1])
    pixel.rect(body, 1, 7, 1, 8, r[4])
    pixel.rect(body, 30, 7, 1, 8, r[1])
    pixel.rect(body, 1, 14, 30, 1, r[1])
    pixel.rect(body, 10, 8, 11, 6, IRON[0])
    pixel.rect(body, 11, 9, 9, 5, "#5a2028")
    flames(body, 11, 9, 9, 5, frame)
    pot = f.paint((4, 2, 10, 5, IRON[2]), (4, 3, 2, 4, IRON[3]), (12, 3, 2, 4, IRON[1]), (4, 1, 10, 1, IRON[3]), (5, 2, 8, 1, "#2f2a3c"), (2, 3, 2, 1, IRON[2]), (14, 3, 2, 1, IRON[2]))
    spoon = f.paint((10, 0, 1, 3, WOOD[4]), (11, 0, 1, 2, WOOD[2]), line=False)
    pan = f.paint((18, 3, 7, 3, ROOF[2]), (18, 3, 7, 1, ROOF[3]), (25, 3, 4, 1, WOOD[1]))
    return f.end([f.layer(body), pot, spoon, pan])


def stew_pot(frame: int) -> np.ndarray:
    """Benno's pride: a cauldron over an open hearth. A bubble comes up now and then."""
    f = Room(2, 1)
    r = RAMP["rock"]
    hearth = pixel.new(f.w, f.h)
    pixel.rect(hearth, 6, 9, 20, 6, "#5a2028")
    flames(hearth, 7, 9, 18, 6, frame)
    ring = pixel.new(f.w, f.h)
    for x, y in ((2, 11), (26, 11), (4, 13), (24, 13)):
        pixel.rect(ring, x, y, 4, 3 if y > 11 else 4, r[2])
        pixel.rect(ring, x, y, 3, 1, r[4])
        pixel.rect(ring, x + 3, y + 1, 1, 2, r[1])
    pot = pixel.new(f.w, f.h)
    shape = pixel.poly(f.w, f.h, [(5, 3), (27, 3), (26.4, 6), (23, 10), (9, 10), (5.6, 6)])
    pixel.paint(pot, shape, IRON[1])
    pixel.paint(pot, shape & (f.xx < 11), IRON[2])
    pixel.rect(pot, 7, 5, 1, 2, IRON[3])
    pixel.rect(pot, 11, 9, 10, 1, RAMP["amber"][1])
    pixel.rect(pot, 4, 1, 24, 3, IRON[2])
    pixel.rect(pot, 4, 1, 24, 1, IRON[3])
    pixel.rect(pot, 6, 1, 20, 2, AMBER[1])
    pixel.rect(pot, 6, 2, 20, 1, AMBER[2])
    for x, color in ((9, CREAM[3]), (15, RAMP["leaf"][3]), (20, CREAM[3])):
        pixel.rect(pot, x + (frame // 2), 1, 2, 1, color)
    pixel.rect(pot, (12, 18, 23, 7)[frame], 1, 2, 2, AMBER[3])
    ladle = f.paint((24, 0, 1, 3, WOOD[4]), (25, 0, 1, 2, WOOD[2]), line=False)
    return f.end([hearth, f.layer(ring), f.layer(pot), ladle])


def workbench() -> np.ndarray:
    """A vise, a shell half done, tins of mint polish in one straight line."""
    f = Room(4, 1)
    ink = {"2": ROOF[2], "3": blend(ROOF[2], ROOF[3], 0.5), "a": ROOF[1]}
    gear = {"b": BRASS[2], "B": BRASS[3], "k": BRASS[0], "d": BRASS[1]}
    steel = RAMP["steel"]
    tins = [f.paint((x, 3, 3, 4, RAMP["moss"][2]), (x, 3, 3, 1, RAMP["moss"][3]), (x, 5, 3, 1, CREAM[3])) for x in (47, 52, 57)]
    return f.end([
        f.bench(1, 5, 62, 5),
        f.paint((8, 12, 14, 3, RAMP["canvas"][2]), (8, 12, 14, 1, RAMP["canvas"][3])),
        f.paint((42, 11, 12, 4, WOOD[2]), (42, 11, 12, 1, WOOD[3]), (47, 13, 2, 1, BRASS[3])),
        f.paint((3, 2, 7, 3, steel[2]), (3, 2, 7, 1, steel[3]), (5, 5, 3, 3, steel[1]), (10, 3, 3, 1, steel[1])),
        f.grid(HALF_SHELL, ink, 17, 1),
        f.grid(GEAR, gear, 30, 0),
        f.paint((40, 3, 1, 5, WOOD[3]), (38, 3, 5, 2, steel[2]), (38, 3, 5, 1, steel[3])),
        *tins,
    ])


# Things on walls and thresholds ------------------------------------------------------------------------

def window() -> np.ndarray:
    """A window for a back wall. Morning light, a sill with a pot on it."""
    f = Room(1, 2)
    sky, sea = RAMP["shallow"][4], RAMP["shallow"][2]
    return f.end([
        f.paint((2, 7, 12, 13, CREAM[3]), (13, 7, 1, 13, CREAM[1])),
        f.paint((3, 8, 10, 11, sky), (3, 14, 10, 5, sea), (5, 10, 4, 1, "#ffffff"), (4, 16, 3, 1, RAMP["shallow"][3]), (7, 8, 1, 11, CREAM[2]), (3, 13, 10, 1, CREAM[2]), line=False),
        f.paint((3, 8, 2, 8, CORAL[2]), (3, 8, 1, 8, CORAL[3]), (11, 8, 2, 8, CORAL[2]), (3, 8, 10, 1, CORAL[1]), line=False),
        f.paint((1, 19, 14, 2, WOOD[3]), (1, 20, 14, 1, WOOD[1])),
    ])


def lamp_window() -> np.ndarray:
    """The panes of the lamp room, with the whole island behind them."""
    f = Room(4, 2)
    s = RAMP["shallow"]
    view = pixel.new(f.w, f.h)
    pixel.rect(view, 2, 6, 60, 15, "#a9e3ea")
    for x, y, w in ((8, 8, 9), (10, 7, 5), (36, 9, 11), (39, 8, 6)):
        pixel.rect(view, x, y, w, 1, "#ffffff")
    pixel.rect(view, 2, 15, 60, 6, s[2])
    for x, y in ((6, 17), (15, 19), (24, 17), (54, 18), (45, 20)):
        pixel.rect(view, x, y, 4, 1, s[3])
    g = RAMP["leaf"]
    for x in range(26, 54):
        top = 15 - round(4 * steady.sin((x - 26) / 28 * math.pi) + (x % 7 == 3))
        pixel.rect(view, x, top, 1, 16 - top, g[2])
        pixel.put(view, x, top, g[3])
    pixel.rect(view, 24, 16, 32, 1, RAMP["sand"][3])
    pixel.rect(view, 39, 8, 2, 4, RAMP["limewash"][3])
    pixel.rect(view, 37, 8, 6, 1, CREAM[2])
    pixel.rect(view, 39, 6, 1, 4, CREAM[2])
    frame = f.paint((1, 5, 62, 1, WOOD[3]), (1, 5, 1, 17, WOOD[3]), (62, 5, 1, 17, WOOD[1]), (1, 21, 62, 2, WOOD[3]), (1, 22, 62, 1, WOOD[1]), *[(x, 6, 1, 15, WOOD[2]) for x in (16, 31, 47)])
    return f.end([f.layer(view), frame])


def wall_net() -> np.ndarray:
    """A net over a wall, with shells and corks in it."""
    f = Room(2, 2)
    shell = lambda x, y, r: f.grid(".LB.\nLBLd\nBLBd\n.dd.", {"L": RAMP[r][3], "B": RAMP[r][2], "d": RAMP[r][1]}, x, y)
    return f.end([f.net([(1, 7), (16, 10), (31, 7), (29, 20), (23, 17), (16, 21), (9, 17), (3, 20)], [(2, 8), (14, 10), (26, 8)]), shell(7, 13, "paint_coral"), shell(21, 12, "coral_gold")])


def wall_tools() -> np.ndarray:
    """Tools on a rail, each with its place."""
    f = Room(2, 2)
    s = RAMP["steel"]
    return f.end([
        f.paint((1, 8, 30, 2, WOOD[3]), (1, 9, 30, 1, WOOD[1])),
        f.paint((4, 10, 2, 7, WOOD[4]), (2, 9, 6, 3, s[2]), (2, 9, 6, 1, s[3])),
        f.paint((11, 9, 2, 4, CORAL[2]), (11, 13, 2, 6, s[2]), (11, 13, 1, 6, s[3])),
        f.paint((16, 9, 3, 3, WOOD[4]), (16, 12, 1, 6, s[3]), (17, 12, 1, 5, s[2]), (18, 12, 1, 4, s[1])),
        f.paint((23, 10, 5, 1, s[2]), (22, 11, 1, 4, s[2]), (28, 11, 1, 4, s[1]), (23, 15, 2, 1, s[2]), (26, 15, 2, 1, s[1])),
    ])


def wall_pans() -> np.ndarray:
    """Copper pans and a string of chilies over the stove."""
    f = Room(2, 2)
    pan = lambda x, y, r: f.paint((x + r // 2, y - 5, 1, 5, IRON[2]), (x, y, r, r - 1, ROOF[2]), (x + 1, y + r - 1, r - 2, 1, ROOF[1]), (x, y, r, 1, ROOF[3]), (x, y, 1, r - 1, ROOF[3]))
    chili = pixel.new(f.w, f.h)
    for i in range(6):
        pixel.rect(chili, 26 - i % 2, 9 + i * 2, 3, 2, RAMP["red"][2])
        pixel.put(chili, 26 - i % 2, 9 + i * 2, RAMP["red"][3])
        pixel.put(chili, 28 - i % 2, 9 + i * 2, RAMP["leaf"][2])
    return f.end([f.paint((1, 7, 30, 1, IRON[2])), pan(2, 13, 7), pan(11, 12, 6), pan(19, 12, 5), f.layer(chili)])


def wall_picture() -> np.ndarray:
    """Two people and a small ship: Maren and Tomas."""
    f = Room(1, 2)
    return f.end([
        f.paint((2, 7, 12, 12, BRASS[2]), (2, 7, 12, 1, BRASS[3]), (2, 18, 12, 1, BRASS[1]), (3, 8, 10, 10, CREAM[3])),
        f.grid("ssssssssss\nsssswsssss\nssswwsssss\nshhswshhss\nshfsbshfss\ntffttsffst\nggggtbbbbt\nggggtbbbbt\nggggtbbbbt",
               {"s": RAMP["shallow"][3], "t": RAMP["shallow"][2], "w": "#ffffff", "b": RAMP["blue"][2], "h": RAMP["hair_brown"][2], "f": RAMP["skin"][2], "g": RAMP["green"][2]}, 3, 8, line=False),
    ])


def wall_lantern(frame: int) -> np.ndarray:
    """A lantern on a bracket."""
    f = Room(1, 2)
    flame = f.lantern(6, 9)
    glow(f, flame, frame, "amber")
    return f.end([f.paint((3, 7, 2, 8, WOOD[2]), (3, 7, 1, 8, WOOD[4]), (3, 8, 7, 1, WOOD[3])), flame])


def doormat() -> np.ndarray:
    f = Room(1, 1)
    c = RAMP["canvas"]
    return f.end([f.paint((1, 3, 14, 10, c[2]), (1, 3, 14, 1, c[3]), (1, 12, 14, 1, c[1]), (3, 5, 10, 1, TEAL[1]), (3, 10, 10, 1, TEAL[1]),
                          *[(x, y, 1, 1, c[1]) for y in (7, 8) for x in range(3 + y % 2, 13, 2)])])


def build() -> Page:
    page = Page()
    page.ground("floor", [floor(v) for v in range(5)])
    page.ground("wall", [rim_tile()])
    page.ground("wall_face", [wall_face(v) for v in range(3)])
    page.ground("wall_foot", [wall_foot(v) for v in range(3)])
    page.ground("rug", [rug_tile()])
    page.ground("ladder", [ladder()])
    page.edge("wall/floor", wall_rim)
    page.edge("floor/wall", floor_by_wall)
    page.edge("rug/floor", rug_edge)

    page.thing("grindstone", grindstone())
    page.thing("bed", bed())
    page.thing("window", window())
    page.thing("lamp_window", lamp_window())
    page.thing("chest", [[chest(CHEST_CLOSED)], [chest(CHEST_OPEN)]], ["closed", "open"])
    page.new_row()
    page.thing("counter", counter())
    page.thing("workbench", workbench())
    page.thing("table", table())
    page.thing("chart_table", chart_table())
    page.thing("desk", desk())
    page.new_row()
    page.thing("tea_table", tea_table())
    page.thing("shelf", shelf())
    page.thing("dog_beds", dog_beds())
    page.thing("flour_sacks", flour_sacks())
    page.thing("robot_parts", robot_parts())
    page.thing("hammock", hammock())
    for one, picture in (("barrel", barrel), ("crate", crate), ("bookshelf", bookshelf), ("guitar", guitar)):
        page.thing(one, picture())
    page.new_row()
    for one, picture in (("wall_net", wall_net), ("wall_tools", wall_tools), ("wall_pans", wall_pans), ("wall_picture", wall_picture)):
        page.thing(one, picture())
    page.thing("wall_lantern", [[wall_lantern(f) for f in range(4)]])
    page.new_row()
    page.thing("stove", [[stove(f) for f in range(4)]])
    page.thing("stew_pot", [[stew_pot(f) for f in range(4)]])
    page.thing("lamp", [[lamp(f) for f in range(4)]])
    page.thing("small_stove", [[small_stove(f) for f in range(4)]])
    for one, picture in (("net_pile", net_pile), ("plant", plant), ("shield_hook", shield_hook), ("doormat", doormat)):
        page.thing(one, picture())
    return page


if __name__ == "__main__":
    build().save("verbena_cay_interior")
