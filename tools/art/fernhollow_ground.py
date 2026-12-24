"""The ground of Fernhollow: turf, trodden earth, old slabs, plank walks, mossy cliff, brook and thicket.

It uses the shared colors of Mistwood. Big grounds are one flat shade with a few marks, and the thicket is darker than
all of them, so that people, houses and lamps stand out.
"""

from __future__ import annotations

from typing import Callable

import numpy as np

import palette
import pixel
import tiles
from fernhollow_leaves import BARK, EARTH, FERN, JUNGLE, MOSSY, STONE, WET, WOVEN, mix
from ground import FACE, HEDGE, JAGGED, RIM, SMOOTH, TRACK, stamp
from tiles import PAD, T, Bank, facing, wide

RAMP = palette.RAMPS
WATER = RAMP["jungle_water"]

TURF = [JUNGLE[1], JUNGLE[3], mix(FERN[1], FERN[2], 0.32), mix(FERN[1], FERN[2], 0.75), FERN[3]]
TOP = [JUNGLE[2], mix(FERN[1], FERN[2], 0.32), mix(FERN[2], MOSSY[1], 0.35), mix(FERN[2], MOSSY[2], 0.5), MOSSY[3]]
PATH = [EARTH[0], mix(EARTH[1], EARTH[2], 0.6), mix(EARTH[2], EARTH[3], 0.55), EARTH[3], mix(EARTH[3], EARTH[4], 0.5)]
SLAB = [STONE[0], STONE[1], mix(STONE[2], STONE[3], 0.35), STONE[3], STONE[4]]
CLIFF = [WET[0], WET[1], mix(WET[2], STONE[2], 0.4), mix(WET[3], STONE[3], 0.4), WET[4]]
BOARD = [WOVEN[0], WOVEN[1], mix(WOVEN[1], WOVEN[2], 0.55), mix(WOVEN[2], WOVEN[3], 0.35), WOVEN[3]]
SHADE = [JUNGLE[0], mix(JUNGLE[0], JUNGLE[1], 0.5), JUNGLE[1], JUNGLE[2], JUNGLE[3]]

BLADE, TUFT = "3.\n13", "3..3\n1313\n.11."
CLOVER = ".3.\n3.3\n.1."
PEBBLE = "43\n.1"
LITTER = ".l.\nlL."


def marked(r: list[str], marks: list[tuple[int, int, str]], extra: dict[str, str] | None = None) -> np.ndarray:
    """The base shade of a ramp with stamps. Letters 0 to 4 are the shades."""
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    ink = {str(i): c for i, c in enumerate(r)} | (extra or {})
    for x, y, rows in marks:
        stamp(img, x, y, rows, ink)
    return img


FALLEN = {"l": mix(MOSSY[1], TURF[2], 0.3), "L": MOSSY[2]}
GRASS = [
    marked(TURF, [(2, 3, BLADE), (10, 6, BLADE), (5, 12, BLADE), (13, 13, "1")]),
    marked(TURF, [(8, 3, TUFT), (3, 10, BLADE), (13, 11, BLADE)]),
    marked(TURF, [(1, 8, TUFT), (11, 2, CLOVER), (9, 12, BLADE), (6, 3, "1")]),
    marked(TURF, [(4, 5, BLADE), (11, 8, LITTER), (2, 13, CLOVER), (13, 2, BLADE)], FALLEN),
]
CALM_GRASS = marked(TURF, [(4, 6, BLADE), (12, 12, "1")])
CLIFF_TOP = [
    marked(TOP, [(3, 4, BLADE), (11, 10, "4.\n34\n.1"), (7, 13, "1")]),
    marked(TOP, [(9, 3, "4..4\n3434\n.11."), (2, 11, BLADE), (13, 13, "1")]),
    marked(TOP, [(5, 8, CLOVER), (12, 5, BLADE), (1, 2, "1"), (9, 13, "33")]),
]
CALM_TOP = marked(TOP, [(5, 6, "1"), (12, 9, BLADE)])
LEAVES_ON_PATH = {"l": mix(MOSSY[1], PATH[2], 0.35), "L": mix(MOSSY[2], PATH[2], 0.3)}
ROAD = [
    marked(PATH, [(3, 4, PEBBLE), (11, 2, "11"), (8, 11, PEBBLE), (2, 13, "3"), (13, 9, "1")]),
    marked(PATH, [(6, 2, "1111\n...3"), (12, 8, PEBBLE), (2, 9, LITTER), (6, 13, "11")], LEAVES_ON_PATH),
    marked(PATH, [(4, 6, ".33.\n3221\n.110"), (12, 3, "3"), (11, 13, PEBBLE)]),
    marked(PATH, [(10, 5, LITTER), (3, 11, "33"), (13, 12, "1"), (5, 2, "1")], LEAVES_ON_PATH),
]
CALM_ROAD = marked(PATH, [(4, 7, "1"), (11, 10, "3")])

# Old slabs of four shapes. Their joints meet at the border of every variant.
SLABS = ("""
aaaaaaaa.bbbbbbb
aaaaaaaa.bbbbbbb
aaaaaaaa.bbbbbbb
aaaaaaaa.bbbbbbb
aaaaaaaa.bbbbbbb
aaaaaaaa.bbbbbbb
aaaaaaaa.bbbbbbb
................
cccc.ddddddddddd
cccc.ddddddddddd
cccc.ddddddddddd
cccc.ddddddddddd
cccc.ddddddddddd
cccc.ddddddddddd
cccc.ddddddddddd
................
""", """
aaaaaaaa.bbbbbbb
aaaaaaaa.bbbbbbb
aaaaaaaa.bbbbbbb
aaaaaaaa........
aaaaaaaa.eeeeeee
aaaaaaaa.eeeeeee
aaaaaaaa.eeeeeee
aaaaaaaa.eeeeeee
aaaaaaaa.eeeeeee
aaaaaaaa.eeeeeee
.........eeeeeee
cccccccc.eeeeeee
cccccccc.eeeeeee
cccccccc.eeeeeee
cccccccc.eeeeeee
................
""", """
aaaaaaaa.bbbbbbb
aaaaaaaa.bbbbbbb
aaaaaaaa.bbbbbbb
aaaaaaaa.bbbbbbb
.........bbbbbbb
dddd.ccc.bbbbbbb
dddd.ccc.bbbbbbb
dddd.ccc.bbbbbbb
dddd.ccc.bbbbbbb
dddd.ccc........
dddd.ccc.eeeeeee
dddd.ccc.eeeeeee
dddd.ccc.eeeeeee
dddd.ccc.eeeeeee
dddd.ccc.eeeeeee
................
""")


def paving(look: int) -> np.ndarray:
    """Slabs that were here before the town, with moss in the joints."""
    rows = SLABS[look].strip("\n").split("\n")
    img = pixel.new(T, T)
    for y in range(T):
        for x in range(T):
            ch = rows[y][x]
            if ch == ".":
                pixel.put(img, x, y, FERN[1] if (x * 3 + y * 5 + look) % 7 < 3 else mix(SLAB[1], FERN[0], 0.35))
                continue
            above, left = rows[y - 1][x], rows[y][x - 1]
            below, right = rows[(y + 1) % T][x], rows[y][(x + 1) % T]
            color = SLAB[2]
            if ord(ch) % 3 == 1:
                color = mix(SLAB[2], SLAB[3], 0.4)
            if above == "." or left == ".":
                color = SLAB[3]
            elif below == "." or right == ".":
                color = mix(SLAB[1], SLAB[2], 0.5)
            pixel.put(img, x, y, color)
    for x, y in ((3 + look * 4, 3 + look), (12 - look * 3, 12)):
        for dx, dy in ((0, 0), (1, 0), (2, 1)):
            pixel.put(img, x + dx, y + dy, mix(SLAB[1], SLAB[2], 0.4))
    return img


PAVING = [paving(v) for v in range(3)]


def boards(look: int) -> np.ndarray:
    """Split logs laid side by side, lit along their upper edge."""
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, BOARD[2])
    for i in range(4):
        y = i * 4
        tone = (i * 3 + look) % 4
        pixel.rect(img, 0, y, T, 1, BOARD[3] if tone else BOARD[4])
        if tone == 1:
            pixel.rect(img, 0, y + 1, T, 2, mix(BOARD[2], BOARD[1], 0.35))
        pixel.rect(img, 0, y + 3, T, 1, BOARD[0])
        joint = (3 + look * 7 + i * 5) % 16
        if (i + look) % 2:
            pixel.rect(img, joint, y, 1, 3, BOARD[0])
            pixel.put(img, (joint + 2) % T, y + 1, BOARD[1])
            pixel.put(img, (joint - 2) % T, y + 1, BOARD[1])
        pixel.rect(img, (joint + 6) % 11, y + 2, 5, 1, BOARD[1])
        pixel.rect(img, (joint + 9) % 13, y + 1, 3, 1, BOARD[1])
    return img


BOARDS = [boards(v) for v in range(3)]


def rockface(look: int) -> np.ndarray:
    """Dark wet stone in broken courses, with moss on the ledges and roots that found a way through."""
    r = CLIFF
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    rows = ((0, 6, (0, 7)), (6, 5, (3, 12)), (11, 5, (0, 8)))
    for k, (y, tall, joints) in enumerate(rows):
        for i, a in enumerate(joints):
            b = joints[i + 1] if i + 1 < len(joints) else joints[0] + T
            shade = (k * 3 + i * 5 + look * 2) % 5
            for x in range(a, b):
                for dy in range(tall):
                    color = r[2] if shade < 3 else mix(r[2], r[1], 0.45) if shade == 3 else mix(r[2], r[3], 0.4)
                    if dy == 0:
                        color = r[3]
                    elif x == a:
                        color = mix(r[2], r[3], 0.7)
                    if dy == tall - 1 or x == b - 1:
                        color = r[1]
                    if dy == tall - 1 and (x * 3 + k + look) % 7 < 4 or (dy == tall - 1 and x == b - 1):
                        color = r[0]
                    pixel.put(img, x % T, y + dy, color)
    if look == 0:
        stamp(img, 2, 6, "mmm.\nMmmm\n.mdm\n..d.", {"m": FERN[1], "M": MOSSY[2], "d": JUNGLE[2]})
    elif look == 1:
        stamp(img, 9, 0, "mmmmm\nmMmdm\n.md.d\n..d..\n..m..\n..d..", {"m": FERN[1], "M": MOSSY[2], "d": JUNGLE[2]})
    elif look == 2:
        stamp(img, 5, 10, ".mm\nmMm\ndmd", {"m": FERN[1], "M": MOSSY[2], "d": JUNGLE[2]})
        stamp(img, 11, 1, "b..\n.b.\n.bb\n..b\n.b.\n.b.", {"b": BARK[3]})
    return img


ROCKFACE = [rockface(v) for v in range(4)]


def stone_steps(look: int) -> np.ndarray:
    """Broad steps worn hollow in the middle, with moss in their corners."""
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, SLAB[2])
    for i, y in enumerate(range(0, T, 4)):
        pixel.rect(img, 0, y, T, 1, SLAB[4])
        pixel.rect(img, 0, y + 1, T, 1, SLAB[3])
        pixel.rect(img, 0, y + 3, T, 1, STONE[1])
        pixel.rect(img, (y * 3 + 2 + look * 5) % 13, y + 3, 4, 1, STONE[0])
        pixel.rect(img, (y * 5 + 7 + look * 3) % 12, y + 2, 3, 1, mix(SLAB[1], SLAB[2], 0.5))
        x = (i * 7 + look * 5 + 1) % 14
        pixel.rect(img, x, y + 2, 2, 1, FERN[1])
        pixel.put(img, x, y + 1, MOSSY[2])
    return img


STEPS = [stone_steps(v) for v in range(2)]


def rungs() -> np.ndarray:
    """A ladder in front of the shade under the walks."""
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, SHADE[1])
    for x, y in ((0, 3), (14, 9), (1, 12), (15, 1), (0, 8), (14, 14)):
        pixel.put(img, x, y, SHADE[2])
    for y in (1, 5, 9, 13):
        pixel.rect(img, 3, y, 10, 1, BOARD[4])
        pixel.rect(img, 3, y + 1, 10, 1, BOARD[1])
        pixel.rect(img, 3, y + 2, 10, 1, SHADE[0])
    for x in (2, 12):
        pixel.rect(img, x - 1, 0, 1, T, BARK[0])
        pixel.rect(img, x, 0, 1, T, BOARD[3])
        pixel.rect(img, x + 1, 0, 1, T, BOARD[1])
        pixel.rect(img, x + 2, 0, 1, T, BARK[0])
        for y in (1, 9):
            pixel.put(img, x, y, BOARD[4])
            pixel.put(img, x + 1, y + 1, BARK[0])
    return img


LEAF = ".333.\n34432\n33322\n32221\n.221."
SPEAR = "..3.\n.343\n3432\n332.\n.2.."
SMALL = ".3.\n343\n.2."


def undergrowth(look: int) -> np.ndarray:
    """What grows where nobody walks: overlapping leaves over deep shade. Leaves across the border are the same
    in every variant."""
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, SHADE[1])
    near = {"1": SHADE[1], "2": SHADE[2], "3": SHADE[3], "4": mix(SHADE[3], SHADE[4], 0.75)}
    far = {"1": SHADE[0], "2": mix(SHADE[1], SHADE[2], 0.6), "3": SHADE[2], "4": SHADE[3]}
    border = [(14, 1, LEAF, 1), (5, 14, LEAF, 0), (10, 13, SPEAR, 1), (13, 7, LEAF, 0), (0, 12, SPEAR, 1), (14, 11, SMALL, 0)]
    inside = ([(3, 2, LEAF, 0), (8, 1, SPEAR, 1), (6, 6, LEAF, 1), (2, 7, SMALL, 0), (9, 9, LEAF, 0)],
              [(2, 3, SPEAR, 1), (7, 2, LEAF, 0), (9, 6, SMALL, 1), (4, 8, LEAF, 1), (8, 10, SMALL, 0)],
              [(4, 1, LEAF, 1), (9, 3, LEAF, 1), (2, 6, SPEAR, 0), (6, 8, SMALL, 1), (10, 9, LEAF, 1)],
              [(3, 3, SMALL, 1), (8, 4, LEAF, 0), (5, 8, SPEAR, 1), (10, 9, SMALL, 1), (1, 7, LEAF, 1)])[look]
    for x, y, rows, back in sorted(border + inside, key=lambda one: (-one[3], (one[1] + 3) % T)):
        stamp(img, x, y, rows, far if back else near)
    return img


THICKET = [undergrowth(v) for v in range(4)]


def water(frame: int, base: str, dashes: list[tuple[int, int, int, int]], glints: list[tuple[int, int, int]], stones: bool = False) -> np.ndarray:
    """The brook: short dashes that stretch, drift and shrink. Pebbles shine through where it is shallow."""
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, base)
    if stones:
        for x, y, w in ((3, 7, 2), (12, 13, 3), (8, 1, 2)):
            pixel.rect(img, x, y, w, 1, mix(base, STONE[2], 0.45))
            pixel.rect(img, x, y + 1, w, 1, mix(base, WATER[0], 0.35))
    lit, low = mix(base, WATER[3], 0.65), mix(base, WATER[1], 0.6)
    for x, y, length, phase in dashes:
        step = (frame + phase) % 4
        size = max(2, length - (0, 2, 4, 2)[step])
        for i in range(size):
            pixel.put(img, (x + (0, 1, 2, 1)[step] + i) % T, y, lit)
            pixel.put(img, (x + (0, 1, 2, 1)[step] + i + 1) % T, (y + 1) % T, low)
    for x, y, when in glints:
        if frame == when:
            pixel.put(img, x, y, WATER[4])
            pixel.put(img, (x + 1) % T, y, WATER[3])
    return img


SHALLOW_BASE = mix(WATER[2], WATER[3], 0.3)
SHALLOW = [water(f, SHALLOW_BASE, [(1, 4, 7, 0), (8, 11, 6, 2)], [(4, 4, 0), (11, 11, 2), (13, 6, 1)], True) for f in range(4)]
DEEP = [water(f, mix(WATER[1], WATER[2], 0.45), [(7, 4, 7, 1), (0, 12, 5, 3)], [(10, 4, 3)]) for f in range(4)]

CALM = {"grass": CALM_GRASS, "cliff_top": CALM_TOP, "road": CALM_ROAD, "paving": PAVING[0], "thicket": THICKET[2]}
DARK = {"grass": TURF[1], "cliff_top": TOP[1], "road": PATH[1], "paving": SLAB[1], "shallow": WATER[1], "deep": WATER[1], "thicket": SHADE[0]}
BANK = Bank(3.0, SMOOTH, 6)
POOL = Bank(3.4, [-v for v in SMOOTH], 5)
PLAZA = Bank(1.6, JAGGED, 5)
LEAFY = Bank(0.6, [2.4, 1.2, 0.3, 0, 0.2, 1.0, 2.2, 1.4, 0.4, 0, 0, 0.6, 1.8, 1.0, 0.2, 1.4], 5)


def lower(under: str, frame: int = 0) -> np.ndarray:
    """The ground that lies below an edge."""
    return wide({"shallow": SHALLOW, "deep": DEEP}[under][frame] if under in ("shallow", "deep") else CALM[under])


def layer_over(img: np.ndarray, mask: np.ndarray, texture: np.ndarray) -> None:
    pixel.over(img, np.where(mask[..., None], texture, 0).astype(np.uint8))


def turf_over(img: np.ndarray, grass: np.ndarray, under: str) -> np.ndarray:
    """Turf hanging over lower ground: a lit rim, a dark lip and a shade below."""
    pixel.paint(img, pixel.shift(grass, 0, 1) & ~grass, DARK[under])
    layer_over(img, grass, wide(CALM_GRASS))
    pixel.paint(img, facing(grass, -1, 0) | facing(grass, 0, -1), TURF[3])
    pixel.paint(img, facing(grass, 1, 0), TURF[1])
    pixel.paint(img, facing(grass, 0, 1), TURF[0])
    return img


def road_in_grass(mask: int, frame: int, number: int) -> np.ndarray:
    return turf_over(lower("road"), TRACK.distance(mask) <= 0, "road")


def paving_in_grass(mask: int, frame: int, number: int) -> np.ndarray:
    img = turf_over(wide(PAVING[number % 3]), PLAZA.distance(mask) <= 0, "paving")
    return img


def paving_on_road(mask: int, frame: int, number: int) -> np.ndarray:
    """The last slabs lie a little higher than the trodden earth."""
    d = FACE.distance(mask)
    img = lower("road")
    slab = d > 0
    pixel.paint(img, (pixel.shift(slab, 1, 1) | pixel.shift(slab, 0, 1)) & ~slab, PATH[1])
    layer_over(img, slab, wide(PAVING[number % 3]))
    pixel.paint(img, facing(slab, -1, 0) | facing(slab, 0, -1), SLAB[4])
    pixel.paint(img, facing(slab, 1, 0) | facing(slab, 0, 1), STONE[0])
    return img


def bank(ground: str) -> Callable[[int, int, int], np.ndarray]:
    """Turf above the brook: a rim of dark earth, then a thin line of light water that breathes."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = BANK.distance(mask)
        img = lower("shallow", frame)
        line = (0.0, 0.7, 1.2, 0.6)[frame]
        yy, xx = np.mgrid[0:d.shape[0], 0:d.shape[1]]
        pixel.paint(img, (d < 0) & (d > -1.6 - line) & ((xx * 2 + yy * 3 + frame) % 9 < 6), mix(SHALLOW_BASE, WATER[3], 0.8))
        grass = d > 0
        pixel.paint(img, pixel.shift(grass, 0, 1) & ~grass, EARTH[0])
        pixel.paint(img, pixel.shift(grass, 0, 2) & ~grass & ~pixel.shift(grass, 0, 1), WATER[1])
        layer_over(img, grass, wide(CALM[ground]))
        pixel.paint(img, grass & (d < 1.0), EARTH[2])
        pixel.paint(img, grass & (d >= 1.0) & (d < 2.0) & ((xx + yy * 3) % 5 < 3), EARTH[2])
        pixel.paint(img, facing(grass, -1, 0) | facing(grass, 0, -1), EARTH[3])
        pixel.paint(img, facing(grass, 0, 1), EARTH[1])
        return img

    return paint


def pool_edge(mask: int, frame: int, number: int) -> np.ndarray:
    """Where the bed of the brook drops into a pool."""
    d = POOL.distance(mask)
    img = lower("deep", frame)
    yy, xx = np.mgrid[0:d.shape[0], 0:d.shape[1]]
    pixel.paint(img, d > -2.4, mix(WATER[1], WATER[2], 0.8))
    pixel.paint(img, (d > -2.4) & (d < -1.4) & ((xx + yy * 2 + frame) % 5 < 2), mix(WATER[1], WATER[2], 0.45))
    layer_over(img, d > 0.6, wide(SHALLOW[frame]))
    pixel.paint(img, (d > 0.6) & (d < 1.7) & ((xx * 3 + yy + frame * 2) % 8 < 3), WATER[3])
    return img


def cliff_rim(under: str) -> Callable[[int, int, int], np.ndarray]:
    """The top of a cliff. Toward the south it ends in a lip of moss that hangs over the face."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        rest = mask | tiles.S
        for corner, a, b in ((tiles.SE, tiles.S, tiles.E), (tiles.SW, tiles.S, tiles.WEST)):
            rest = rest | corner if rest & b else rest & ~corner
        d = RIM.distance(rest)
        img = lower(under)
        yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
        top = d > 0
        pixel.paint(img, pixel.shift(top, 1, 1) & ~top, DARK[under])
        layer_over(img, top, wide(CALM_TOP))
        pixel.paint(img, top & (d < 2.0), CLIFF[3])
        pixel.paint(img, top & (d < 1.1), CLIFF[2])
        pixel.paint(img, facing(top, -1, 0) | facing(top, 0, -1), CLIFF[4])
        pixel.paint(img, facing(top, 1, 0), CLIFF[0])
        pixel.paint(img, (d >= 2.0) & (d < 2.9) & ((xx + yy * 3) % 5 < 3), TOP[1])
        fringe = 10 + np.array(JAGGED)[xx % T]
        lip = np.zeros_like(top)
        if not mask & tiles.S:
            lip = top & (yy >= fringe)
        for corner, side, near in ((tiles.SE, tiles.E, xx >= 13), (tiles.SW, tiles.WEST, xx < 3)):
            if mask & tiles.S and mask & side and not mask & corner:
                lip |= top & near & (yy >= fringe)
        pixel.paint(img, lip, CLIFF[2])
        pixel.paint(img, pixel.shift(lip, 0, -1) & ~lip, TOP[3])
        pixel.paint(img, lip & (yy < fringe + 1), JUNGLE[1])
        pixel.paint(img, lip & (yy >= 14) & (yy < 15), CLIFF[3])
        pixel.paint(img, lip & (yy >= 15), CLIFF[0])
        pixel.paint(img, lip & (yy >= 13) & (xx % 8 == (number * 3) % 8), CLIFF[1])
        drop = lip & ((xx * 5 + number * 3) % 11 < 3) & (yy < 14)
        pixel.paint(img, drop, FERN[1])
        pixel.paint(img, drop & ((xx + yy) % 3 == 0), MOSSY[2])
        return img

    return paint


def cliff_foot(under: str) -> Callable[[int, int, int], np.ndarray]:
    """The face of the cliff on lower ground: fallen stones, ferns and a shade at its foot."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        full = mask | tiles.N | tiles.S
        for corner, side in ((tiles.NE, tiles.E), (tiles.NW, tiles.WEST), (tiles.SE, tiles.E), (tiles.SW, tiles.WEST)):
            full = full | corner if full & side else full & ~corner
        yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
        stone = FACE.distance(full) > 0
        ends = not mask & tiles.S
        if ends:
            stone &= yy < 13 + FACE.wave[xx % T]
        img = lower(under)
        shade = (pixel.shift(stone, 1, 1) | pixel.shift(stone, 0, 1) | pixel.shift(stone, 1, 0) | pixel.shift(stone, 0, 2)) & ~stone
        pixel.paint(img, shade, DARK[under])
        layer_over(img, stone, wide(ROCKFACE[number % 4]))
        pixel.paint(img, facing(stone, -1, 0), CLIFF[3])
        pixel.paint(img, facing(stone, 1, 0), CLIFF[0])
        if ends:
            pixel.paint(img, stone & (yy > 10 + FACE.wave[xx % T]) & ((xx + yy) % 4 > 0), CLIFF[1])
            pixel.paint(img, facing(stone, 0, 1), CLIFF[0])
            tuft = {"1": JUNGLE[1], "2": FERN[1], "3": FERN[2], "4": FERN[3]}
            for x, rows in ((2, "3..3.\n.33.3\n13323\n12321"), (11, ".4.\n433\n121")):
                pixel.grid(img, PAD + x, PAD + 15 - rows.count("\n") - 1, rows, tuft)
        return img

    return paint


def hedge(under: str, frames: bool = False) -> Callable[[int, int, int], np.ndarray]:
    """The thicket's rim: lit leaves on top, a dark foot, and a shade on the ground."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = LEAFY.distance(mask)
        img = lower(under, frame)
        bush = d > 0
        pixel.paint(img, (pixel.shift(bush, 0, 1) | pixel.shift(bush, 1, 1) | pixel.shift(bush, 0, 2)) & ~bush, DARK[under])
        layer_over(img, bush, wide(THICKET[number % 4]))
        rows = np.arange(d.shape[0])[:, None]
        foot = bush & ~(pixel.shift(bush, 0, -3) | (rows >= d.shape[0] - 3))
        pixel.paint(img, foot & (d > 1), SHADE[1])
        rim = facing(bush, -1, 0) | facing(bush, 0, -1)
        inner = bush & ~rim & (pixel.shift(rim, 1, 0) | pixel.shift(rim, 0, 1))
        inner2 = bush & ~rim & ~inner & (pixel.shift(inner, 1, 0) | pixel.shift(inner, 0, 1))
        pixel.paint(img, inner, FERN[2])
        yy, xx = np.mgrid[0:d.shape[0], 0:d.shape[1]]
        pixel.paint(img, inner2 & ((xx * 3 + yy * 5) % 7 < 4), JUNGLE[3])
        pixel.paint(img, rim | facing(bush, 1, 0) | facing(bush, 0, 1), SHADE[0])
        return img

    return paint


def walk_side(mask: int, frame: int, number: int) -> np.ndarray:
    """The rim of a plank walk: a round beam along each side, and the front beam with its lashings."""
    img = wide(BOARDS[0])
    p, long_ = PAD, T + 2 * PAD
    if not mask & tiles.WEST:
        for x, shade in ((0, BARK[0]), (1, BARK[4]), (2, BARK[3]), (3, BARK[1])):
            pixel.rect(img, p + x, 0, 1, long_, shade)
        for y in (3, 11):
            pixel.rect(img, p + 1, p + y, 3, 1, WOVEN[4])
            pixel.rect(img, p + 1, p + y + 1, 3, 1, WOVEN[1])
    if not mask & tiles.E:
        for x, shade in ((15, BARK[0]), (14, BARK[1]), (13, BARK[2]), (12, BARK[4])):
            pixel.rect(img, p + x, 0, 1, long_, shade)
        for y in (3, 11):
            pixel.rect(img, p + 12, p + y, 3, 1, WOVEN[4])
            pixel.rect(img, p + 12, p + y + 1, 3, 1, WOVEN[1])
    if not mask & tiles.N:
        pixel.rect(img, 0, p, long_, 1, BARK[0])
        pixel.rect(img, 0, p + 1, long_, 1, BOARD[1])
    if not mask & tiles.S:
        pixel.rect(img, 0, p + 10, long_, 1, BARK[0])
        for y, shade in ((11, BARK[4]), (12, BARK[3]), (13, BARK[2]), (14, BARK[1]), (15, BARK[0])):
            pixel.rect(img, 0, p + y, long_, 1, shade)
        for x in (3, 12):
            pixel.rect(img, p + x, p + 11, 2, 4, WOVEN[3])
            pixel.rect(img, p + x + 1, p + 11, 1, 4, WOVEN[1])
    return img


def stair_side(mask: int, frame: int, number: int) -> np.ndarray:
    """Steps between low walls of mossy stone."""
    img = wide(STEPS[number % 2])
    p = PAD
    for bit, xs in ((tiles.WEST, (0, 1, 2, 3)), (tiles.E, (15, 14, 13, 12))):
        if mask & bit:
            continue
        for x, shade in zip(xs, (CLIFF[0], CLIFF[3], CLIFF[2], CLIFF[0])):
            pixel.rect(img, p + x, 0, 1, T + 2 * p, shade)
        for y in range(1, T, 5):
            pixel.rect(img, p + min(xs[1], xs[2]), p + y, 2, 1, CLIFF[1])
            pixel.put(img, p + xs[1], p + (y + 2) % T, MOSSY[2] if y % 2 else FERN[1])
            pixel.put(img, p + xs[1], p + (y + 3) % T, FERN[1])
    return img
