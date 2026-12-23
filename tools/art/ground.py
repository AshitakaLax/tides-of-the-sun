"""Ground textures and edge painters for outdoor tiles, shared by every island.

Textures are 16x16 and wrap around, so any variant fits beside any other. Big grounds are mostly one
flat color with a few marks: people and things must stand out on them.
"""

from __future__ import annotations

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
    """Flat water with short dashes that stretch, drift and shrink over four frames.
    A dash is x, y, length and phase; a glint is x, y and the one frame it flashes in."""
    img = flat(RAMP[ramp][2])
    for x, y, length, phase in dashes:
        step = (frame + phase) % 4
        size = max(1, length - (0, 1, 3, 1)[step])
        for i in range(size):
            pixel.put(img, (x + (0, 1, 2, 1)[step] + i) % T, y, RAMP[ramp][3])
            if 0 < i:
                pixel.put(img, (x + (0, 1, 2, 1)[step] + i) % T, (y + 1) % T, RAMP[ramp][1])
    for x, y, when in glints:
        if frame == when:
            pixel.put(img, x, y, RAMP[ramp][4])
            pixel.put(img, (x + 1) % T, y, RAMP[ramp][4])
    return img


SHALLOW = [water("shallow", f, [(1, 2, 5, 0), (9, 6, 6, 2), (3, 10, 4, 1), (11, 13, 4, 3)], [(10, 6, 0), (3, 2, 2)]) for f in range(4)]
DEEP = [water("deep", f, [(8, 3, 6, 1), (0, 9, 5, 3), (10, 13, 4, 0)], [(10, 3, 3)]) for f in range(4)]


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
    """A cliff face in three layers. The layers sit at the same heights in every variant."""
    r = RAMP["rock"]
    img = flat(r[2])
    wave = [0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 0, 0, 0]
    for k, (top, tall) in enumerate(((0, 5), (5, 6), (11, 5))):
        for x in range(T):
            y = top + wave[(x + k * 5) % T]
            pixel.put(img, x, y % T, r[3])
            pixel.put(img, x, (y + 1) % T, r[3] if (x * 3 + k) % 7 < 4 else r[2])
            pixel.put(img, x, (y - 1) % T, r[0] if (x + k * 3 + variant) % 8 < 5 else r[1])
            pixel.put(img, x, (y - 2) % T, r[1])
        crack = (3 + variant * 5 + k * 6) % T
        for x, reach in ((crack, tall), ((crack + 9) % T, tall - 2)):
            for d in range(1, reach):
                pixel.put(img, x, (top + d) % T, r[1] if d % 4 else r[0])
                pixel.put(img, (x + 1) % T, (top + d) % T, r[3])
    if variant == 2:
        stamp(img, 5, 6, ".aa.\nabba\n.ab.", {"a": RAMP["leaf"][1], "b": RAMP["leaf"][2]})
    return img


def steps() -> np.ndarray:
    r = RAMP["rock"]
    img = flat(r[3])
    for y in range(0, T, 4):
        pixel.rect(img, 0, y, T, 1, r[4])
        pixel.rect(img, 0, y + 2, T, 1, r[2])
        pixel.rect(img, 0, y + 3, T, 1, r[0])
    for x, y in ((4, 0), (11, 4), (7, 8), (13, 12)):
        pixel.rect(img, x, y, 1, 3, r[1])
    return img


def leaves() -> np.ndarray:
    """A sea-grape hedge from above: round leaves in rows, a few dark gaps, two bunches of grapes."""
    g = RAMP["leaf"]
    img = flat(g[1])
    leaf = ".333.\n34432\n33322\n32221\n.221."
    ink = {"1": g[0], "2": g[1], "3": g[2], "4": g[3]}
    for x, y in ((0, 0), (8, 1), (4, 5), (12, 5), (0, 9), (8, 9), (4, 13), (12, 13)):
        stamp(img, x, y, leaf, ink)
        stamp(img, x + 2, y + 2, "r", {"r": "#a8683f"})
    stamp(img, 6, 11, "pp.\npPp\n.p.", {"p": "#6d3f78", "P": "#a573ad"})
    return img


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


def pick(variants: list[np.ndarray], number: int) -> np.ndarray:
    """A different variant for neighbors in the block, so that long edges do not repeat."""
    return wide(variants[(number * 5 + number // 7) % len(variants)])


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
    return turf_over(pick(SAND[:3], number), d > 0, pick(GRASS[:3], number), "sand")


def road_in_grass(mask: int, frame: int, number: int) -> np.ndarray:
    d = TRACK.distance(mask)
    return turf_over(pick(ROAD, number), d <= 0, wide(GRASS[0]), "road")


def road_on_sand(mask: int, frame: int, number: int) -> np.ndarray:
    d = TRACK.distance(mask)
    img = wide(SAND[0])
    yy, xx = np.mgrid[0:d.shape[0], 0:d.shape[1]]
    crumbs = (xx * 3 + yy * 5) % 7
    road = (d > 0.8) | ((d > -0.8) & (crumbs < 3))
    pixel.over(img, np.where(road[..., None], pick(ROAD, number), 0).astype(np.uint8))
    pixel.paint(img, road & (d < 1.6) & (crumbs % 2 == 0), RAMP["road"][3])
    pixel.paint(img, facing(road, 0, 1) & (crumbs > 1), RAMP["road"][1])
    return img


def sand_by_water(mask: int, frame: int, number: int) -> np.ndarray:
    """A beach: dry sand, a wet band, a line of foam that breathes in and out, then pale water."""
    d = SHORE.distance(mask)
    line = (0.0, 0.9, 1.6, 0.8)[frame]
    yy, xx = np.mgrid[0:d.shape[0], 0:d.shape[1]]
    img = pick(SAND[:3], number)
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
    img = wide(GRASS[0])
    yy, xx = np.mgrid[-tiles.PAD:T + tiles.PAD, -tiles.PAD:T + tiles.PAD]
    top = d > 0
    pixel.paint(img, pixel.shift(top, 1, 1) & ~top, g[0])
    pixel.over(img, np.where(top[..., None], pick(CLIFF_TOP, number), 0).astype(np.uint8))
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
    img = wide(GRASS[0])
    bush = d > 0
    pixel.paint(img, (pixel.shift(bush, 0, 1) | pixel.shift(bush, 1, 1) | pixel.shift(bush, 0, 2)) & ~bush, RAMP["grass"][1])
    pixel.over(img, np.where(bush[..., None], wide(leaves()), 0).astype(np.uint8))
    foot = bush & ~(pixel.shift(bush, 0, -3) | (np.arange(d.shape[0])[:, None] >= d.shape[0] - 3))
    pixel.paint(img, foot & (d > 1), g[1])
    lit = facing(bush, -1, 0) | facing(bush, 0, -1)
    inner = bush & ~lit & (pixel.shift(lit, 1, 0) | pixel.shift(lit, 0, 1))
    pixel.paint(img, inner, g[3])
    pixel.paint(img, lit | facing(bush, 1, 0) | facing(bush, 0, 1), g[0])
    return img
