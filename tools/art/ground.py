"""Ground textures and edge painters for outdoor tiles, shared by every island.

Textures are 16x16 and wrap around, so any variant fits beside any other. Big grounds are mostly one
flat color with a few marks: people and things must stand out on them.
"""

from __future__ import annotations

from typing import Callable

import numpy as np

import palette
import pixel
import tiles
from tiles import T, Bank, facing, wide

RAMP = palette.RAMPS


def flat(color: str) -> np.ndarray:
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, color)
    return img


def stamp(img: np.ndarray, x: int, y: int, rows: str, ink: dict[str, str]) -> None:
    """A small grid that wraps around the tile's borders."""
    for dy, row in enumerate(rows.strip("\n").split("\n")):
        for dx, ch in enumerate(row):
            if ch != ".":
                pixel.put(img, (x + dx) % T, (y + dy) % T, ink[ch])


def marked(ramp: str, base: int, marks: list[tuple[int, int, str]], extra: dict[str, str] | None = None) -> np.ndarray:
    """A flat color with stamps. Letters 0 to 4 are the shades of the ramp."""
    img = flat(RAMP[ramp][base])
    ink = {str(i): c for i, c in enumerate(RAMP[ramp])} | (extra or {})
    for x, y, rows in marks:
        stamp(img, x, y, rows, ink)
    return img


# Sand: specks, a wind ripple, a shell, a starfish-pink pebble.
RIPPLE = "..222...\n22...22.\n......44"
SAND = [
    marked("sand", 3, [(2, 3, "2"), (11, 5, "22"), (6, 10, "4"), (13, 13, "2"), (4, 14, "44")]),
    marked("sand", 3, [(3, 4, RIPPLE), (9, 11, "2"), (14, 1, "4")]),
    marked("sand", 3, [(9, 9, RIPPLE), (3, 2, "4"), (5, 7, "2"), (12, 3, "22")]),
    marked("sand", 3, [(5, 6, ".w.\nwpw\n.11"), (12, 12, "2"), (2, 13, "44"), (13, 2, "2")], {"w": "#fff8ea", "p": "#eeb49a"}),
]

# Edge tiles repeat side by side, so what lies under an edge has almost no marks.
CALM_SAND = marked("sand", 3, [(3, 5, "2"), (11, 11, "4")])
CALM_GRASS = marked("grass", 2, [(4, 6, "3.\n13"), (12, 12, "1")])
CALM_ROAD = marked("road", 2, [(4, 7, "1"), (11, 10, "3")])
CALM_TOP = marked("grass", 3, [(5, 6, "2"), (12, 9, "4.\n24")])

BLADE, TUFT = "3.\n13", "3..3\n1313\n.11."
GRASS = [
    marked("grass", 2, [(2, 3, BLADE), (10, 6, BLADE), (5, 12, BLADE), (13, 13, "1")]),
    marked("grass", 2, [(8, 3, TUFT), (3, 10, BLADE), (13, 11, BLADE)]),
    marked("grass", 2, [(1, 8, TUFT), (11, 2, BLADE), (9, 12, BLADE), (6, 3, "1")]),
    marked("grass", 2, [(4, 5, BLADE), (11, 9, "w.w\n3w1\n131"), (2, 13, BLADE), (13, 2, BLADE)], {"w": "#f3f4d8"}),
]
CLIFF_TOP = [
    marked("grass", 3, [(3, 4, "2.\n32\n.2"), (11, 10, "4.\n24"), (7, 13, "2")]),
    marked("grass", 3, [(9, 3, "4..4\n2424\n.22."), (2, 11, "4.\n24"), (13, 13, "2")]),
    marked("grass", 3, [(5, 8, "4.\n24"), (12, 5, "2.\n32"), (1, 2, "2"), (9, 13, "44")]),
]
PEBBLE = "33\n.1"
ROAD = [
    marked("road", 2, [(3, 4, PEBBLE), (11, 2, "11"), (8, 11, PEBBLE), (2, 13, "3"), (13, 9, "1")]),
    marked("road", 2, [(6, 2, "1111\n...3"), (12, 8, PEBBLE), (2, 9, "3"), (6, 13, "11")]),
    marked("road", 2, [(4, 6, ".33.\n3221\n.110"), (12, 3, "3"), (11, 13, PEBBLE)]),
]


def water(ramp: str, frame: int, dashes: list[tuple[int, int, int, int]], glints: list[tuple[int, int, int]]) -> np.ndarray:
    """Flat water with short, quiet dashes that stretch, drift and shrink over four frames.
    A dash is x, y, length and phase; a glint is x, y and the one frame it flashes in."""
    c = RAMP[ramp]
    img = flat(c[2])
    lit, low = palette.mix(c[2], c[3], 0.6), palette.mix(c[2], c[1], 0.6)
    for x, y, length, phase in dashes:
        step = (frame + phase) % 4
        size = max(2, length - (0, 2, 4, 2)[step])
        x += (0, 1, 2, 1)[step]
        for i in range(size):
            pixel.put(img, (x + i) % T, y, lit)
            pixel.put(img, (x + i + 1) % T, (y + 1) % T, low)
    for x, y, when in glints:
        if frame == when:
            pixel.put(img, x, y, c[4])
            pixel.put(img, (x + 1) % T, y, c[3])
    return img


SHALLOW = [water("shallow", f, [(1, 3, 7, 0), (8, 11, 6, 2)], [(4, 3, 0), (11, 11, 2), (13, 6, 1)]) for f in range(4)]
DEEP = [water("deep", f, [(7, 4, 7, 1), (0, 12, 5, 3)], [(10, 4, 3)]) for f in range(4)]


def planks(variant: int) -> np.ndarray:
    """Boards laid across, four to a tile, with nails and a joint here and there."""
    w = RAMP["wood"]
    img = flat(w[2])
    for i in range(4):
        y = i * 4
        pixel.rect(img, 0, y, T, 1, w[3])
        pixel.rect(img, 0, y + 3, T, 1, w[0])
        shade = (i * 3 + variant) % 4
        if shade == 0:
            pixel.rect(img, 0, y + 1, T, 2, palette.mix(w[2], w[1], 0.4))
        joint = (5 + variant * 7 + i * 6) % 16
        if (i + variant) % 2:
            pixel.rect(img, joint, y, 1, 3, w[1])
            pixel.put(img, (joint + 2) % T, y + 1, w[0])
            pixel.put(img, (joint - 2) % T, y + 1, w[0])
        pixel.rect(img, (joint + 5) % 12, y + 2, 4, 1, w[1])
    return img


def limestone(variant: int) -> np.ndarray:
    """A pale cliff face: broad upright blocks, lit on the left and in shade on the right. The seams
    meet at the top and bottom of every variant, so faces of any height and width can be built."""
    r = RAMP["rock"]
    img = flat(r[3])
    soft = palette.mix(r[2], r[3], 0.45)
    bends = (((0, 0, 1, 1, 0), (0, -1, -1, 0, 0)), ((0, -1, -1, 0, 0), (0, 0, 1, 1, 0)),
             ((0, 1, 1, 0, 0), (0, 1, 0, -1, 0)), ((0, 0, -1, -1, 0), (0, -1, 0, 1, 0)))[variant]
    seams = [[at + bends[k][min((y + 2) // 4, 4)] for y in range(T)] for k, at in enumerate((0, 9))]
    for y in range(T):
        for k in range(2):
            a, b = seams[k][y], seams[(k + 1) % 2][y] + (T if k else 0)
            for x in range(a, b):
                left, right = x - a, b - 1 - x
                shade = r[4] if left == 0 else r[3] if right > 3 else soft if right > 1 else r[2] if right else r[1]
                if right == 0 and (y * 3 + k * 5 + variant) % 8 < 3:
                    shade = r[0]
                pixel.put(img, x % T, y, shade)
    # A ledge where a block has broken away, and a hairline crack.
    k, y = variant % 2, 3 + variant * 3
    a, b = seams[k][y], seams[(k + 1) % 2][y] + (T if k else 0)
    for x in range(a + 1, b - 1):
        pixel.put(img, x % T, y, r[1] if x < b - 3 else r[0])
        pixel.put(img, x % T, y + 1, r[4])
    crack = (13 if k == 0 else 4) + variant % 2
    for i, dx in enumerate((0, 0, 1, 1, 2)):
        pixel.put(img, crack - dx, (y + 4 + i) % T, r[2])
    if variant == 2:
        stamp(img, 6, 7, ".bb.\nabba\n.ab.\n.a..", {"a": RAMP["leaf"][1], "b": RAMP["leaf"][2]})
    return img


def steps() -> np.ndarray:
    """Worn stone steps: a broad lit tread, then a thin dark riser."""
    r = RAMP["rock"]
    img = flat(r[3])
    for y in range(0, T, 4):
        pixel.rect(img, 0, y, T, 1, r[4])
        pixel.rect(img, 0, y + 3, T, 1, r[1])
        pixel.rect(img, (y * 3 + 2) % 13, y + 3, 4, 1, r[0])
        pixel.rect(img, (y * 5 + 7) % 12, y + 2, 3, 1, r[2])
        pixel.put(img, (y * 7 + 3) % T, y + 1, r[2])
    return img


LEAF = ".333.\n34432\n33322\n32221\n.221."
LEAF_SMALL = ".33.\n3432\n3222\n.22."


def leaves(variant: int) -> np.ndarray:
    """A sea-grape hedge from above: overlapping round leaves with dark gaps and red ribs. Leaves that
    cross the tile's border are the same in every variant."""
    g = RAMP["leaf"]
    img = flat(g[1])
    bright, dull = {"1": g[0], "2": g[1], "3": g[2], "4": g[3]}, {"1": g[0], "2": g[1], "3": palette.mix(g[2], g[1], 0.45), "4": g[2]}
    border = [(14, 1, 0), (5, 14, 1), (10, 13, 0), (13, 7, 1), (0, 12, 0), (1, 14, 1), (14, 11, 1)]
    inside = (((3, 2, 1), (8, 1, 0), (6, 6, 0), (2, 7, 0), (9, 9, 1)), ((2, 3, 0), (7, 2, 1), (9, 6, 0), (4, 8, 0), (8, 10, 1)),
              ((4, 1, 0), (9, 3, 0), (2, 6, 1), (6, 8, 0), (10, 9, 0)), ((3, 3, 0), (8, 4, 0), (5, 8, 1), (10, 9, 1), (1, 7, 0)))[variant]
    for x, y, tone in sorted(border + list(inside), key=lambda v: (v[1] + 3) % T):
        stamp(img, x, y, LEAF if (x + y) % 3 else LEAF_SMALL, dull if tone else bright)
        if not tone:
            stamp(img, x + 2, y + 2, "r", {"r": "#a8683f"})
    if variant == 1:
        stamp(img, 5, 6, "p.p\npPp\n.p.", {"p": "#6d3f78", "P": "#a573ad"})
    return img


THICKET = [leaves(v) for v in range(4)]


# Edges ---------------------------------------------------------------------------------------------

SMOOTH = [0, 0.3, 0.7, 1.0, 1.1, 1.0, 0.6, 0.1, -0.3, -0.7, -1.0, -1.1, -1.0, -0.7, -0.4, -0.1]
JAGGED = [0, 1, 0, 0.9, 2, 0.8, 0, 1, 0, 1.8, 0.9, 0, 1, 2, 0.7, 0]
LUMPS = [2.0, 1.0, 0.2, 0, 0, 0.3, 1.2, 2.0, 1.0, 0.2, 0, 0, 0, 0.3, 1.0, 2.0]
SHORE = Bank(4.6, SMOOTH, 6)
REEF = Bank(4.2, [-v for v in SMOOTH], 5)
TURF = Bank(2.4, JAGGED, 4)
TRACK = Bank(2.2, JAGGED[::-1], 4)
RIM = Bank(1.6, [0, 0, 0, 1, 1, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0], 3)
HEDGE = Bank(1.0, LUMPS, 5)
FACE = Bank(1.4, [0, 0, 1, 1, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 1, 0], 2)


def turf_over(img: np.ndarray, grass: np.ndarray, texture: np.ndarray, under: str) -> np.ndarray:
    """Grass laid on another ground: lit where it faces the light, with a dark lip and a shadow below."""
    g = RAMP["grass"]
    shadow = pixel.shift(grass, 0, 1) & ~grass
    pixel.paint(img, shadow, RAMP[under][1])
    pixel.over(img, np.where(grass[..., None], texture, 0).astype(np.uint8))
    pixel.paint(img, facing(grass, -1, 0) | facing(grass, 0, -1), g[3])
    pixel.paint(img, facing(grass, 1, 0), g[1])
    pixel.paint(img, facing(grass, 0, 1), g[0])
    return img


def grass_on_sand(mask: int, frame: int, number: int) -> np.ndarray:
    d = TURF.distance(mask)
    return turf_over(wide(CALM_SAND), d > 0, wide(CALM_GRASS), "sand")


def road_in_grass(mask: int, frame: int, number: int) -> np.ndarray:
    d = TRACK.distance(mask)
    return turf_over(wide(CALM_ROAD), d <= 0, wide(CALM_GRASS), "road")


def road_on_sand(mask: int, frame: int, number: int) -> np.ndarray:
    d = TRACK.distance(mask)
    img = wide(CALM_SAND)
    yy, xx = np.mgrid[0:d.shape[0], 0:d.shape[1]]
    crumbs = (xx * 3 + yy * 5) % 7
    road = (d > 0.8) | ((d > -0.8) & (crumbs < 3))
    pixel.over(img, np.where(road[..., None], wide(CALM_ROAD), 0).astype(np.uint8))
    pixel.paint(img, road & (d < 1.6) & (crumbs % 2 == 0), RAMP["road"][3])
    pixel.paint(img, facing(road, 0, 1) & (crumbs > 1), RAMP["road"][1])
    return img


def sand_by_water(mask: int, frame: int, number: int) -> np.ndarray:
    """A beach: dry sand, a wet band, a line of foam that breathes in and out, then pale water."""
    d = SHORE.distance(mask)
    line = (0.0, 0.9, 1.6, 0.8)[frame]
    yy, xx = np.mgrid[0:d.shape[0], 0:d.shape[1]]
    img = wide(CALM_SAND)
    wet, w = RAMP["wet_sand"], RAMP["shallow"]
    pixel.paint(img, d < 4.2, wet[3])
    pixel.paint(img, (d < 4.2) & (d >= 3.4) & ((xx + yy) % 4 < 2), RAMP["sand"][2])
    pixel.paint(img, d < line + 1, wet[2])
    sea = d < line
    pixel.over(img, np.where(sea[..., None], wide(SHALLOW[frame]), 0).astype(np.uint8))
    pixel.paint(img, sea & (d > -3.2), palette.mix(w[2], w[3], 0.45))
    pixel.paint(img, sea & (d <= line - 1.8) & (d > line - 2.8) & ((xx * 2 + yy * 3 + frame) % 9 < 5), w[3])
    pixel.paint(img, sea & (d > line - 1.1), w[4])
    pixel.paint(img, sea & (d > line - 1.1) & ((xx * 5 + yy * 3) % 11 == frame), w[3])
    return img


def reef_edge(mask: int, frame: int, number: int) -> np.ndarray:
    """Shallow water where the floor drops away: one step of middle blue, then deep water."""
    d = REEF.distance(mask)
    img = wide(DEEP[frame])
    yy, xx = np.mgrid[0:d.shape[0], 0:d.shape[1]]
    s, p = RAMP["shallow"], RAMP["deep"]
    pixel.paint(img, d > -2.6, palette.mix(s[1], p[2], 0.55))
    pixel.paint(img, (d > -2.6) & (d < -1.6) & ((xx + yy * 2 + frame) % 5 < 2), p[2])
    pixel.paint(img, d > -0.6, s[1])
    pixel.over(img, np.where((d > 0.8)[..., None], wide(SHALLOW[frame]), 0).astype(np.uint8))
    pixel.paint(img, (d > 0.8) & (d < 1.9) & ((xx * 3 + yy + frame * 2) % 8 < 3), s[3])
    return img


def cliff_rim(mask: int, frame: int, number: int) -> np.ndarray:
    """The top of a cliff. Its south side ends in a stone lip that runs into the cliff face below."""
    r, g = RAMP["rock"], RAMP["grass"]
    rest = mask | tiles.S
    for corner, a, b in ((tiles.SE, tiles.S, tiles.E), (tiles.SW, tiles.S, tiles.WEST)):
        rest = rest | corner if rest & b else rest & ~corner
    d = RIM.distance(rest)
    img = wide(CALM_GRASS)
    yy, xx = np.mgrid[-tiles.PAD:T + tiles.PAD, -tiles.PAD:T + tiles.PAD]
    top = d > 0
    pixel.paint(img, pixel.shift(top, 1, 1) & ~top, g[0])
    pixel.over(img, np.where(top[..., None], wide(CALM_TOP), 0).astype(np.uint8))
    pixel.paint(img, top & (d < 2.2), r[3])
    pixel.paint(img, top & (d < 1.2), r[2])
    pixel.paint(img, facing(top, -1, 0) | facing(top, 0, -1), r[4])
    pixel.paint(img, facing(top, 1, 0), r[1])
    pixel.paint(img, (d >= 2.2) & (d < 3.0) & ((xx + yy * 3) % 5 < 3), g[2])
    fringe = 10 + np.array(JAGGED)[xx % T]
    lip = np.zeros_like(top)
    if not mask & tiles.S:
        lip = top & (yy >= fringe)
    for corner, side, near in ((tiles.SE, tiles.E, xx >= 13), (tiles.SW, tiles.WEST, xx < 3)):
        if mask & tiles.S and mask & side and not mask & corner:
            lip |= top & near & (yy >= fringe)
    pixel.paint(img, lip, r[3])
    pixel.paint(img, lip & (yy < fringe + 1), g[0])
    pixel.paint(img, pixel.shift(lip, 0, -1) & ~lip, g[2])
    pixel.paint(img, lip & (yy >= 13) & (yy < 14), r[4])
    pixel.paint(img, lip & (yy >= 15), r[1])
    pixel.paint(img, lip & (yy >= 13) & (xx % 7 == number % 7), r[1])
    return img


def hedge(mask: int, frame: int, number: int) -> np.ndarray:
    """A waist-high thicket: a dark outline, light on the top left, a dark foot and a shadow."""
    d = HEDGE.distance(mask)
    g = RAMP["leaf"]
    img = wide(CALM_GRASS)
    bush = d > 0
    pixel.paint(img, (pixel.shift(bush, 0, 1) | pixel.shift(bush, 1, 1) | pixel.shift(bush, 0, 2)) & ~bush, RAMP["grass"][1])
    pixel.over(img, np.where(bush[..., None], wide(THICKET[number % 4]), 0).astype(np.uint8))
    foot = bush & ~(pixel.shift(bush, 0, -3) | (np.arange(d.shape[0])[:, None] >= d.shape[0] - 3))
    pixel.paint(img, foot & (d > 1), g[1])
    lit = facing(bush, -1, 0) | facing(bush, 0, -1)
    inner = bush & ~lit & (pixel.shift(lit, 1, 0) | pixel.shift(lit, 0, 1))
    pixel.paint(img, inner, g[3])
    pixel.paint(img, lit | facing(bush, 1, 0) | facing(bush, 0, 1), g[0])
    return img


def cliff_foot(under: str) -> Callable[[int, int, int], np.ndarray]:
    """A cliff face standing on other ground: fallen stones and a shadow at its foot, a clean corner
    at its sides. Its north side is always the cliff top, so nothing is drawn there."""
    floor = {"grass": CALM_GRASS, "sand": CALM_SAND}[under]

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        r = RAMP["rock"]
        full = mask | tiles.N | tiles.S
        for corner, side in ((tiles.NE, tiles.E), (tiles.NW, tiles.WEST), (tiles.SE, tiles.E), (tiles.SW, tiles.WEST)):
            full = full | corner if full & side else full & ~corner
        yy, xx = np.mgrid[-tiles.PAD:T + tiles.PAD, -tiles.PAD:T + tiles.PAD]
        stone = FACE.distance(full) > 0
        ends = not mask & tiles.S
        if ends:
            stone &= yy < 13 + FACE.wave[xx % T]
        img = wide(floor)
        shade = (pixel.shift(stone, 1, 1) | pixel.shift(stone, 0, 1) | pixel.shift(stone, 1, 0)) & ~stone
        pixel.paint(img, shade, RAMP[under][1])
        pixel.over(img, np.where(stone[..., None], wide(limestone(number % 4)), 0).astype(np.uint8))
        pixel.paint(img, facing(stone, -1, 0), r[3])
        pixel.paint(img, facing(stone, 1, 0), r[0])
        if ends:
            pixel.paint(img, stone & (yy > 10 + FACE.wave[xx % T]) & ((xx + yy) % 4 > 0), r[1])
            pixel.paint(img, facing(stone, 0, 1), r[0])
            for x, y in ((3, 13), (12, 12)):
                body = (abs(xx - x) <= 1) & (abs(yy - y) <= 1) & stone.any(axis=0)[None, :]
                pixel.paint(img, body, r[2])
                pixel.paint(img, body & (yy == y - 1) & (xx < x + 1), r[4])
                pixel.paint(img, body & (yy == y + 1), r[0])
        return img

    return paint


def pier_side(mask: int, frame: int, number: int) -> np.ndarray:
    """The rim of a pier: a beam along each side, and the thick front board facing the viewer."""
    w = RAMP["wood"]
    img = wide(planks(0))
    p = tiles.PAD
    if not mask & tiles.WEST:
        for x, shade in ((0, 0), (1, 4), (2, 1)):
            pixel.rect(img, p + x, 0, 1, T + 2 * p, w[shade])
    if not mask & tiles.E:
        for x, shade in ((15, 0), (14, 1), (13, 3)):
            pixel.rect(img, p + x, 0, 1, T + 2 * p, w[shade])
    if not mask & tiles.N:
        pixel.rect(img, 0, p, T + 2 * p, 1, w[0])
    if not mask & tiles.S:
        pixel.rect(img, 0, p + 10, T + 2 * p, 1, w[4])
        pixel.rect(img, 0, p + 11, T + 2 * p, 3, w[1])
        pixel.rect(img, 0, p + 14, T + 2 * p, 2, w[0])
        for x in (3, 11):
            pixel.rect(img, p + x, p + 11, 2, 5, w[2])
            pixel.rect(img, p + x + 1, p + 11, 1, 5, w[0])
    return img
