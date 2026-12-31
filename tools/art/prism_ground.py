"""The ground of Prism Deep: pale sand, coral terraces, the rock of the shaft, the open depth, the sea behind glass, and the
stone and brass of the Tidewrights. `make_tiles_prism.py` puts the tiles on the sheet.

What grew has soft outlines: `coast` rounds the corners of a ground and lets its border waver. What was built is straight.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
from ground import flat, marked, stamp, water
from shipwright import chance
from tiles import E, N, NE, NW, PAD, S, SE, SW, T, WEST, Bank, facing, wide

RAMP, mix = palette.RAMPS, palette.mix
SAND, REEF, ROCK, TOP, ABYSS, SEA, STONE, BRASS = (RAMP["prism_" + n] for n in ("sand", "reef", "rock", "top", "abyss", "sea", "stone", "brass"))
ROSE, VIOLET, TEAL, GOLD, ORANGE, LIME, CREAM = (RAMP["deep_" + n] for n in ("rose", "violet", "teal", "gold", "orange", "lime", "cream"))
KELP, PEARL, BUBBLE = RAMP["kelp"], RAMP["pearl_light"], RAMP["bubble"]
FOUR = range(4)


# Sand and coral terraces -----------------------------------------------------------------------------

SOFT_SAND, LOW_SAND = mix(SAND[2], SAND[3], 0.55), mix(SAND[1], SAND[2], 0.62)
SAND_INK = {"a": SOFT_SAND, "b": LOW_SAND, "c": SAND[3], "p": ROSE[3], "w": CREAM[3], "g": GOLD[3]}


def sand(marks: list[tuple[int, int, str]]) -> np.ndarray:
    img = flat(SAND[2])
    for x, y, rows in marks:
        stamp(img, x, y, rows, SAND_INK)
    return img


CALM_SAND = sand([(3, 5, "aaa"), (11, 12, "bb")])
SANDS = [
    sand([(2, 3, "..aaaa..\naa....aa"), (9, 11, "bbb")]),
    sand([(8, 2, "aaaaa...\n.....aaa"), (2, 9, "..bbbb\nbb....")]),
    sand([(4, 7, "bbb"), (11, 13, "aaaa")]),
    sand([(1, 12, "...aaaaa\naaa....."), (9, 4, "bb")]),
    sand([(3, 4, "aaaa...\n....aaa"), (10, 9, ".w.\nwpw\n.bb")]),
    sand([(6, 6, "a"), (12, 2, "bb"), (2, 13, "aaa")]),
    sand([(9, 5, "..aaaa\naa...."), (3, 11, "wc\ncb"), (12, 13, "g")]),
    sand([(2, 6, "bbbb..\n....bb"), (12, 10, "aaa")]),
]

SOFT_REEF, LOW_REEF = mix(REEF[2], REEF[3], 0.4), mix(REEF[1], REEF[2], 0.6)
REEF_INK = {"a": SOFT_REEF, "b": LOW_REEF, "c": REEF[3], "p": ROSE[2], "P": ROSE[3], "t": TEAL[2], "T": TEAL[3]}


def reef(marks: list[tuple[int, int, str]]) -> np.ndarray:
    """Old coral, worn flat: pale crusts that have grown into each other, and here and there a bud that is still alive."""
    img = flat(REEF[2])
    for x, y, rows in marks:
        stamp(img, x, y, rows, REEF_INK)
    return img


CRUST, SCAR = ".aaaa.\naaaaaa\naaaaab\n.abbb.", ".bbb\nb..."
CALM_REEF = reef([(2, 4, ".aaa.\naaaab\n.bbb."), (11, 11, "aab")])
REEFS = [
    reef([(2, 3, CRUST), (10, 10, SCAR)]),
    reef([(9, 2, CRUST), (3, 10, ".aaa\naaab\n.bb."), (13, 12, "b")]),
    reef([(4, 8, "aa....\naaab..\n.bb..."), (11, 4, "bb")]),
    reef([(3, 2, ".aaa.\naaaab\n.bbb."), (9, 9, CRUST)]),
    reef([(8, 5, ".Tt.\nTttt\n.tt."), (2, 11, ".aaa\naaab\n.bb.")]),
    reef([(2, 5, CRUST), (11, 11, ".P.\nPpp\n.p.")]),
    reef([(10, 3, ".aa.\naaab\n.bb."), (4, 11, SCAR)]),
    reef([(5, 4, "b.\n.bb"), (9, 11, ".aaaa\naaaab\n.bbb.")]),
]


# Rock ------------------------------------------------------------------------------------------------

# Lumps: middle x, middle y, half width, half height. Those at a border are the same in every tile, so that any two pieces fit.
KEEP = [(0, 1, 4.6, 5.4), (0, 9, 4.0, 5.0), (8, 0, 5.0, 4.4), (4.4, 15, 4.2, 3.8), (12, 13.6, 4.4, 4.4), (12.4, 5, 3.8, 4.8)]
MIDDLE = [[(6, 6.4, 4.4, 4.8), (7, 11, 3.6, 3.6)], [(5, 5, 3.8, 4.0), (8.2, 9.6, 4.6, 4.6)], [(7.4, 7.8, 5.2, 5.6)], [(4.8, 8.6, 4.2, 5.2), (9, 6.6, 3.0, 4.0)]]


def lumps(variant: int, ramp: list[str]) -> np.ndarray:
    """A wall of coral rock: lumps like great pebbles, each with light on its top left."""
    yy, xx = np.mgrid[0:T, 0:T]
    best, light = np.full((T, T), 99.0), np.zeros((T, T))
    edge = np.full((T, T), 99.0)
    for cx, cy, rx, ry in KEEP + MIDDLE[variant % 4]:
        for ox in (-T, 0, T):
            for oy in (-T, 0, T):
                x, y = (xx + 0.5 - cx - ox) / rx, (yy + 0.5 - cy - oy) / ry
                far = x * x + y * y
                near = far < best
                edge = np.where(near, best - far, np.minimum(edge, far - best))
                light = np.where(near, -(x * 0.55 + y * 0.85), light)
                best = np.where(near, far, best)
    img = flat(ramp[2])
    pixel.paint(img, light > 0.42, mix(ramp[2], ramp[3], 0.62))
    pixel.paint(img, light > 0.86, ramp[3])
    pixel.paint(img, light < -0.28, mix(ramp[1], ramp[2], 0.45))
    pixel.paint(img, light < -0.72, ramp[1])
    pixel.paint(img, edge < 0.2, ramp[1])
    pixel.paint(img, best > 1.24, mix(ramp[0], ramp[1], 0.4))
    return img


DIM_ROCK = [ROCK[0], mix(ROCK[0], ROCK[1], 0.62), mix(ROCK[1], ROCK[2], 0.45), mix(ROCK[2], ROCK[3], 0.2), ROCK[3]]
GROWTH = {  # what clings to the rock: buds, stars, hanging weed, a shelf fungus of coral
    "buds_rose": (".P.\nPpP\n.pq", {"P": ROSE[3], "p": ROSE[2], "q": ROSE[1]}),
    "buds_teal": ("T.T.\ntTtT\n.t.t", {"T": TEAL[3], "t": TEAL[2]}),
    "buds_gold": (".G..\nGgG.\n.gGg\n..g.", {"G": GOLD[3], "g": GOLD[2]}),
    "star": (".V.\nVwV\n.V.", {"V": VIOLET[2], "w": VIOLET[4]}),
    "weed": ("k.k.k\nk.kKk\nK.k.k\n..K.k\n....K", {"k": KELP[1], "K": KELP[2]}),
    "shelf": (".OOOO.\nOoooqO\n.qqqq.", {"O": ORANGE[3], "o": ORANGE[2], "q": ORANGE[1]}),
}


def grown(img: np.ndarray, things: list[tuple[str, int, int]]) -> np.ndarray:
    for name, x, y in things:
        rows, ink = GROWTH[name]
        stamp(img, x, y, rows, ink)
    return img


CLIFFS = [grown(lumps(v, ROCK), g) for v, g in enumerate((
    [("buds_teal", 9, 6)], [], [("star", 4, 8)], [], [], [("buds_rose", 6, 5)], [], [("weed", 8, 5)], [], [("shelf", 5, 9)], [], []))]


def rock_face(variant: int, ramp: list[str], things: list[tuple[str, int, int]]) -> np.ndarray:
    """The upper half of a wall of rock: a crust that catches the light, and its shadow."""
    img = grown(lumps(variant, ramp), things)
    for x in range(T):
        deep = (2, 2, 3, 3, 3, 2, 2, 1, 1, 2, 3, 4, 4, 3, 2, 2)[x]
        pixel.rect(img, x, 0, 1, deep, ROCK[4])
        pixel.put(img, x, deep - 1, ROCK[3])
        pixel.rect(img, x, deep, 1, 2, mix(ROCK[0], ROCK[1], 0.5))
    return img


def rock_foot(variant: int, ramp: list[str], things: list[tuple[str, int, int]]) -> np.ndarray:
    """The lower half: darker toward the ground, with small life along it."""
    img = lumps(variant + 1, ramp)
    yy, xx = np.mgrid[0:T, 0:T]
    line = 10 + np.array([0, 0, 1, 1, 2, 2, 1, 0, 0, 0, 1, 2, 1, 1, 0, 0])[xx]
    before = img.copy()
    for shade in [tuple(c) for c in np.unique(before.reshape(-1, 4), axis=0)]:
        old = "#%02x%02x%02x" % tuple(int(v) for v in shade[:3])
        pixel.paint(img, (yy >= line) & (before == np.array(shade)).all(axis=2), mix(old, ROCK[0], 0.45))
    pixel.rect(img, 0, 15, T, 1, ROCK[0])
    return grown(img, things)


FACES = [rock_face(v, ROCK, g) for v, g in enumerate((
    [], [("weed", 4, 3)], [], [("buds_teal", 10, 8)], [], [("weed", 9, 3), ("star", 2, 10)], [("shelf", 5, 9)], []))]
FEET = [rock_foot(v, ROCK, g) for v, g in enumerate((
    [("buds_rose", 3, 11)], [], [("buds_gold", 9, 10)], [], [("buds_teal", 5, 11)], [("star", 11, 10)], [], [("shelf", 2, 10)]))]
DARK_FACES = [rock_face(v, DIM_ROCK, g) for v, g in enumerate(([], [], [("weed", 6, 3)], [], [("star", 9, 9)], []))]
DARK_FEET = [rock_foot(v, DIM_ROCK, g) for v, g in enumerate(([], [("buds_teal", 7, 10)], [], [("buds_rose", 3, 10)], [], [("buds_gold", 10, 9)]))]
TOPS = [marked("prism_top", 1, [(4, 5, "2"), (11, 12, "00")]), marked("prism_top", 1, []), marked("prism_top", 1, [(9, 3, "22\n.2")]), marked("prism_top", 1, [(2, 11, "2")])]


# The open water --------------------------------------------------------------------------------------

MOTES = [[(4, 5, 0, 0), (12, 12, 2, 1)], [(9, 3, 1, 1)], [(2, 13, 3, 0)], [(7, 8, 2, 0), (14, 2, 0, 1)]]
MURK = [[(3, 6, "aaaaa\n..aaaaaa"), (11, 13, "bb")], [(8, 10, "bbbbbb")], [], [(1, 3, "aaaa"), (7, 12, "bbbbb\n.bbb")]]


def depth(variant: int, frame: int) -> np.ndarray:
    """The shaft. Small lights hang in it like stars, and none of them shines all the time."""
    img = marked("prism_abyss", 1, MURK[variant], {"a": mix(ABYSS[1], ABYSS[2], 0.4), "b": mix(ABYSS[0], ABYSS[1], 0.55)})
    for x, y, start, big in MOTES[variant]:
        step = (frame + start) % 4
        if step == 3:
            continue
        pixel.put(img, x, y, (ABYSS[3], ABYSS[4], ABYSS[3])[step])
        if big and step == 1:
            pixel.put(img, x, y, BUBBLE[1])
    return img


DEPTH = [depth(v, f) for v in FOUR for f in FOUR]
BOWS = [[(1, 3, "..aaa..\naa...aa"), (9, 10, "aa...a\n..aaa.")], [(5, 6, "a....a\n.aaaa.")], [(8, 2, ".aaaa.\na....a"), (0, 11, "aa..\n..aa")], [(3, 9, "aa..aa\n..aa..")]]


def sea(variant: int, frame: int) -> np.ndarray:
    """Water that still has light in it: a slow net of it, and a mote now and then."""
    img = flat(SEA[2])
    lit = mix(SEA[2], SEA[3], 0.42)
    for i, (x, y, rows) in enumerate(BOWS[variant]):
        stamp(img, x + (0, 1, 1, 0)[(frame + i + variant) % 4], y, rows, {"a": lit})
    if variant % 2 and frame in (1, 2):
        pixel.put(img, 12 - variant, 13, SEA[4] if frame == 1 else SEA[3])
    return img


SEAS = [sea(v, f) for v in FOUR for f in FOUR]


# What the Tidewrights built ----------------------------------------------------------------------------

SOFT, DIM, JOINT = mix(STONE[2], STONE[3], 0.42), mix(STONE[1], STONE[2], 0.62), mix(STONE[1], STONE[2], 0.25)
STONE_INK = {"a": SOFT, "b": DIM, "G": BRASS[2], "p": ROSE[2], "P": ROSE[3]}


def slab(joint: int, marks: list[tuple[int, int, str]] = ()) -> np.ndarray:
    """Great slabs in rows as high as a tile, joined so well that no blade would fit between them."""
    img = flat(STONE[2])
    pixel.rect(img, 0, 0, T, 1, SOFT)
    pixel.rect(img, 0, 15, T, 1, JOINT)
    if joint >= 0:
        pixel.rect(img, joint, 0, 1, 15, JOINT)
        pixel.rect(img, (joint + 1) % T, 1, 1, 14, SOFT)
    for x, y, rows in marks:
        stamp(img, x, y, rows, STONE_INK)
    return img


CALM_SLAB = slab(-1)
SLABS = [slab(-1), slab(7), slab(-1, [(3, 6, "bbbb..\n....bb")]), slab(-1), slab(11), slab(-1, [(8, 9, "aaaa\n..aaa")]), slab(3), slab(-1, [(5, 5, "G..G..G")]),
         slab(-1), slab(7, [(11, 8, "bb\n.b\n.bb")]), slab(-1), slab(-1, [(9, 11, ".P.\nPpP"), (4, 13, "bbbb")]), slab(11), slab(-1), slab(-1, [(3, 4, "aaaaa")]), slab(3)]

PALE = mix(STONE[3], CREAM[2], 0.34)
PALE_LIT, PALE_LOW = mix(PALE, CREAM[3], 0.45), mix(PALE, STONE[2], 0.42)


def shell_floor(variant: int) -> np.ndarray:
    """The aisle: small plates of polished shell, no two of quite the same color."""
    img = flat(PALE)
    for j in range(2):
        for i in range(2):
            x, y = i * 8, j * 8
            tone = (PALE, mix(PALE, PEARL[2], 0.2), PALE, mix(PALE, TEAL[3], 0.16), mix(PALE, ROSE[3], 0.14))[(variant * 3 + i * 2 + j * 5) % 5]
            pixel.rect(img, x, y, 8, 8, tone)
            pixel.rect(img, x, y, 7, 1, PALE_LIT)
            pixel.rect(img, x, y + 7, 8, 1, PALE_LOW)
            pixel.rect(img, x + 7, y, 1, 8, PALE_LOW)
    return img


SHELLS = [shell_floor(v) for v in range(5)]
CALM_SHELL = shell_floor(0)


def lattice(kind: str) -> np.ndarray:
    """A walkway of brass bars that lets light through."""
    img = flat(mix(BRASS[1], BRASS[2], 0.55))
    for row in range(4):
        y, shift = row * 4 + 1, 4 * (row % 2)
        for k in range(2):
            for i in range(5):
                x = (k * 8 + shift + i) % T
                pixel.put(img, x, y, ABYSS[1])
                pixel.put(img, x, y + 1, mix(BRASS[1], ABYSS[1], 0.35))
                pixel.put(img, x, y - 1, BRASS[2])
    if kind == "green":
        stamp(img, 5, 6, ".vV.\nvVVv\n.vv.", {"v": TEAL[1], "V": TEAL[2]})
    elif kind == "bolt":
        pixel.rect(img, 6, 6, 4, 4, BRASS[0])
        pixel.rect(img, 6, 6, 3, 3, BRASS[3])
        pixel.put(img, 6, 6, BRASS[4])
    return img


CALM_LATTICE = lattice("plain")
LATTICES = [lattice(k) for k in ("plain", "plain", "green", "plain", "bolt", "plain")]


def steps(variant: int) -> np.ndarray:
    """Steps that somebody cut and coral has smoothed: a broad pale tread, a dark riser."""
    img = flat(SAND[2])
    for y in range(0, T, 4):
        pixel.rect(img, 0, y, T, 1, SAND[4])
        pixel.rect(img, 0, y + 1, T, 1, SAND[3])
        pixel.rect(img, 0, y + 2, T, 1, REEF[3])
        pixel.rect(img, 0, y + 3, T, 1, REEF[1])
        x = (variant * 5 + y * 3) % 13
        pixel.rect(img, x, y, 3, 1, SAND[3])
        pixel.put(img, (x + 7) % T, y + 2, REEF[2])
    if variant == 1:
        stamp(img, 1, 5, "T.\ntT", {"T": TEAL[3], "t": TEAL[2]})
    return img


def rungs() -> np.ndarray:
    """A brass ladder on the rock."""
    img = lumps(1, DIM_ROCK)
    for y in range(1, T, 5):
        pixel.rect(img, 2, y, 12, 1, BRASS[4])
        pixel.rect(img, 2, y + 1, 12, 1, BRASS[2])
        pixel.rect(img, 2, y + 2, 12, 1, ROCK[0])
    for x in (2, 12):
        pixel.rect(img, x - 1, 0, 1, T, ROCK[0])
        pixel.rect(img, x, 0, 1, T, BRASS[3])
        pixel.rect(img, x + 1, 0, 1, T, BRASS[1])
    return img


# The walls of the hall ---------------------------------------------------------------------------------

WAVE_BAND = "....aaa.\n...a..aa\n..a....a\naa......"


def hall_face(variant: int) -> np.ndarray:
    """The upper half of a wall: a cornice, and a band of carved waves that runs around the whole hall."""
    img = flat(STONE[2])
    for y, color in ((0, STONE[4]), (1, STONE[3]), (2, STONE[1]), (3, SOFT), (12, SOFT), (13, STONE[1])):
        pixel.rect(img, 0, y, T, 1, color)
    pixel.rect(img, 0, 4, T, 8, DIM)
    for x in (0, 8):
        stamp(img, x, 7, WAVE_BAND, {"a": STONE[0]})
        stamp(img, x, 6, WAVE_BAND, {"a": STONE[3]})
        pixel.put(img, x + 2, 5, STONE[3])
    if variant == 1:
        for x in (4, 12):
            pixel.put(img, x, 10, TEAL[3])
    elif variant == 3:
        for x, n in ((5, 3), (6, 4), (11, 2)):
            pixel.rect(img, x, 12, 1, n, mix(STONE[2], TEAL[1], 0.4))
    return img


def hall_foot(variant: int) -> np.ndarray:
    img = flat(STONE[2])
    pixel.rect(img, 0, 6, T, 1, SOFT)
    pixel.rect(img, 0, 5, T, 1, JOINT)
    joint = (4, 12, 8, 1)[variant % 4]
    pixel.rect(img, joint, 0, 1, 5, JOINT)
    pixel.rect(img, (joint + 8) % T, 6, 1, 5, JOINT)
    for y, color in ((11, STONE[3]), (12, STONE[1]), (13, STONE[1]), (14, mix(STONE[0], STONE[1], 0.5)), (15, STONE[0])):
        pixel.rect(img, 0, y, T, 1, color)
    if variant == 2:
        stamp(img, 3, 11, "..bc..\n.abbc.\nabbabb", {"a": TEAL[0], "b": TEAL[1], "c": TEAL[2]})
    elif variant == 5:
        stamp(img, 10, 11, ".P..\nPpP.\nqppP", {"P": ROSE[3], "p": ROSE[2], "q": ROSE[1]})
    return img


HALL_FACES, HALL_FEET = [hall_face(v) for v in range(4)], [hall_foot(v) for v in range(6)]

RIPPLES = [([(2, 4, 6, 0)], [(12, 11, 1)]), ([(9, 12, 7, 2)], [(4, 6, 3)]), ([(5, 9, 4, 1), (12, 2, 4, 3)], []), ([(1, 13, 5, 3)], [(10, 5, 0)])]
WELL = [water("pearl_light", f, *r) for r in RIPPLES for f in FOUR]


# Edges of what grew ------------------------------------------------------------------------------------

WIDE = 16  # how far around the tile the painters look
YY, XX = np.mgrid[-WIDE:T + WIDE, -WIDE:T + WIDE]
WAVER = np.array([0.0, 0.5, 0.9, 1.1, 1.0, 0.6, 0.1, -0.4, -0.7, -0.8, -0.6, -0.2, 0.2, 0.3, 0.2, 0.0])


def lay(mask: int) -> np.ndarray:
    """The pixels that belong to a ground, from the neighbors of a tile that have it too."""
    out = np.zeros((T + 2 * WIDE, T + 2 * WIDE), bool)
    a, b = WIDE, WIDE + T
    out[a:b, a:b] = True
    for bit, rows, cols in ((N, slice(0, a), slice(a, b)), (S, slice(b, None), slice(a, b)), (WEST, slice(a, b), slice(0, a)), (E, slice(a, b), slice(b, None)),
                            (NW, slice(0, a), slice(0, a)), (NE, slice(0, a), slice(b, None)), (SW, slice(b, None), slice(0, a)), (SE, slice(b, None), slice(b, None))):
        if mask & bit:
            out[rows, cols] = True
    return out


def spread(tile: np.ndarray) -> np.ndarray:
    at = np.arange(-WIDE, T + WIDE) % T
    return tile[np.ix_(at, at)].copy()


def cut(img: np.ndarray) -> np.ndarray:
    """Back to the margin that `Page.edge` expects."""
    a = WIDE - PAD
    return img[a:-a, a:-a]


def fill(img: np.ndarray, area: np.ndarray, tile: np.ndarray) -> None:
    pixel.over(img, np.where(area[..., None], spread(tile), 0).astype(np.uint8))


def rim(area: np.ndarray, corners: bool = False) -> np.ndarray:
    """The outermost pixels of an area."""
    deep = pixel.shift(area, 1, 0) & pixel.shift(area, -1, 0) & pixel.shift(area, 0, 1) & pixel.shift(area, 0, -1)
    if corners:
        deep &= pixel.shift(area, 1, 1) & pixel.shift(area, -1, 1) & pixel.shift(area, 1, -1) & pixel.shift(area, -1, -1)
    border = np.zeros_like(area)
    border[0] = border[-1] = border[:, 0] = border[:, -1] = True
    return area & ~deep & ~border


_far: dict[tuple, np.ndarray] = {}


def coast(mask: int, back: float = 0.0, rough: float = 1.0, round_: int = 4) -> np.ndarray:
    """Pixels inside a ground, counted from its outline. The outline lies `back` pixels inside the tile, its corners are round
    and it wavers. Negative numbers are outside."""
    key = (mask, back, rough, round_)
    if key in _far:
        return _far[key]
    size, window = T + 2 * WIDE, 2 * round_ + 1
    land = lay(mask).astype(np.int64)
    for _ in range(2):  # averages over a small window, taken twice, round what was square
        for axis in (0, 1):
            padded = np.pad(land, [(round_, round_) if a == axis else (0, 0) for a in (0, 1)], mode="edge")
            land = sum(np.take(padded, range(k, k + size), axis=axis) for k in range(window))
    away = (land / window ** 4 - 0.5) * window
    shape = np.round(away - back + (WAVER[XX % T] + np.roll(WAVER, 5)[YY % T]) * rough, 6) > 0

    def nearest(spots: np.ndarray) -> np.ndarray:
        ys, xs = np.nonzero(spots)
        if not len(ys):
            return np.full((size, size), 99.0)
        across = (xs[None, :] - np.arange(size)[:, None]) ** 2
        return np.stack([np.sqrt((across + (ys[None, :] - y) ** 2).min(axis=1)) for y in range(size)])

    _far[key] = np.where(shape, nearest(~shape), -nearest(shape))
    return _far[key]


BUDS = [ROSE[3], TEAL[3], GOLD[3], ROSE[2], VIOLET[3], TEAL[2]]
FRONT = 6


def crusted(img: np.ndarray, top: np.ndarray, low: str, high: str) -> None:
    """The living rim of a terrace: a pale line, and buds of many colors just inside it."""
    edge = rim(top)
    second = rim(top & ~edge)
    pixel.paint(img, second, low)
    pixel.paint(img, edge, high)
    seed = chance(XX % T, YY % T, 5)
    for i, color in enumerate(BUDS):
        pixel.paint(img, (edge | second) & (seed % 41 == i * 3), color)


def ledge(floor: np.ndarray, low: str, high: str, under: np.ndarray, deeper: str):
    """The rim of a terrace above open water: living coral along the edge, and toward the viewer the rock that carries it."""
    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        land = coast(mask, 0.8) > 0
        img = spread(under)
        front = land & ~pixel.shift(land, 0, -FRONT)
        top = land & ~front
        shade = pixel.shift(land, 0, 2) | pixel.shift(land, 0, 4) | pixel.shift(land, 1, 1)
        pixel.paint(img, shade & ~land & ((XX + YY) % 2 == 0), deeper)
        pixel.paint(img, (pixel.shift(land, 0, 1) | pixel.shift(land, 0, 2)) & ~land, deeper)
        fill(img, top, floor)
        crusted(img, top, low, high)
        fill(img, front, lumps(number % 4, ROCK))
        pixel.paint(img, front & pixel.shift(top, 0, 1), mix(ROCK[0], ROCK[1], 0.5))
        pixel.paint(img, front & ~pixel.shift(land, 0, -3) & ((XX + YY) % 2 == 0), ROCK[1])
        pixel.paint(img, front & ~pixel.shift(land, 0, -2), ROCK[1])
        pixel.paint(img, facing(land, 0, 1), ROCK[0])
        pixel.paint(img, front & (facing(land, -1, 0) | facing(land, 1, 0)), ROCK[0])
        return cut(img)
    return paint


def patch(top: np.ndarray, under: np.ndarray, lit: str, shade: str, back: float = 2.0):
    """One soft ground lying on another."""
    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        far = coast(mask, back)
        land = far > 0
        img = spread(under)
        pixel.paint(img, (pixel.shift(land, 0, 1) | pixel.shift(land, 1, 1)) & ~land, shade)
        fill(img, land, top)
        pixel.paint(img, facing(land, -1, 0) | facing(land, 0, -1), lit)
        pixel.paint(img, land & (far <= 3.4) & ((XX + YY * 3) % 5 == 0), lit)
        return cut(img)
    return paint


def by_cliff(floor: np.ndarray, low: str, high: str, shade: str):
    """A floor beside rock. Above a cliff it ends in a living rim, below one it lies in the shadow of the rock."""
    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        full = mask | N
        for corner, side in ((NW, WEST), (NE, E)):
            full = full | corner if full & side else full & ~corner
        land = coast(full, 1.0, 0.8) > 0
        img = spread(lumps(number % 4, ROCK))
        pixel.paint(img, (pixel.shift(land, 0, 1) | pixel.shift(land, 0, 2)) & ~land, mix(ROCK[0], ROCK[1], 0.5))
        fill(img, land, floor)
        crusted(img, land, low, high)
        if not mask & N:
            pixel.paint(img, land & (YY >= 0) & (YY < 3), shade)
            pixel.paint(img, land & (YY >= 3) & (YY < 5) & ((XX + YY) % 2 == 0), shade)
        return cut(img)
    return paint


def rock_rim(top: np.ndarray):
    """Rock where it ends: a crest of lumps that catches the light."""
    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = coast(mask, 0.4, 1.0, 3)
        img = spread(flat(ROCK[0]))
        fill(img, d > 0, lumps(number % 4, ROCK))
        pixel.paint(img, (d > 0) & (d < 1.5), ROCK[1])
        pixel.paint(img, facing(d > 0, 0, -1) | facing(d > 0, -1, 0), ROCK[3])
        far = d + (chance(XX % T, YY % T // 2, 3) % 3) * 0.5
        pixel.paint(img, far > 6.0, mix(ROCK[1], TOP[1], 0.45))
        fill(img, far > 7.8, top)
        return cut(img)
    return paint


def dusk(mask: int, frame: int, number: int) -> np.ndarray:
    """Where the light ends: the bright water sinks into the dark in broken bands."""
    d = coast(mask, 5.0, 1.4, 6)
    img = spread(DEPTH[4 + frame])
    checker = (XX + YY) % 2 == 0
    sparse = (XX % 2 == 0) & (YY % 2 == 0)
    one, two = mix(ABYSS[1], SEA[2], 0.36), mix(ABYSS[1], SEA[2], 0.7)
    for at, color in ((-5.0, one), (0.0, two)):
        pixel.paint(img, (d > at - 2.6) & sparse, color)
        pixel.paint(img, (d > at - 1.3) & checker, color)
        pixel.paint(img, d > at, color)
    pixel.paint(img, (d > 3.4) & checker, SEA[2])
    fill(img, d > 4.8, SEAS[4 + frame])
    return cut(img)


# Edges of what was built ---------------------------------------------------------------------------------

GIRDER = 7


def kerb_over(floor: np.ndarray, kerb: list[str], under: np.ndarray, beam: list[str]):
    """The rim of a built floor above open water: a kerb with a line of brass, and the beam that carries it."""
    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        land = lay(mask)
        img = spread(under)
        front = land & ~pixel.shift(land, 0, -GIRDER)
        top = land & ~front
        fill(img, top, floor)
        one = rim(top)
        two = rim(top & ~one)
        three = rim(top & ~one & ~two)
        pixel.paint(img, three, kerb[0])
        pixel.paint(img, two, kerb[1])
        pixel.paint(img, one, kerb[2])
        pixel.paint(img, facing(top, -1, 0) | facing(top, 0, -1), kerb[3])
        pixel.paint(img, front, beam[2])
        pixel.paint(img, front & pixel.shift(top, 0, 1), beam[0])
        pixel.paint(img, front & pixel.shift(top, 0, 2) & ~pixel.shift(top, 0, 1), beam[3])
        pixel.paint(img, front & (XX % 8 == 3) & pixel.shift(top, 0, 4), BRASS[2])
        pixel.paint(img, front & ~pixel.shift(land, 0, -2), beam[1])
        pixel.paint(img, facing(land, 0, 1), beam[0])
        pixel.paint(img, front & (facing(land, -1, 0) | facing(land, 1, 0)), beam[0])
        return cut(img)
    return paint


def inlaid(top: np.ndarray, under: np.ndarray):
    """One built floor let into another, with a frame of brass."""
    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        land = lay(mask)
        img = spread(under)
        fill(img, land, top)
        one = rim(land, True)
        two = rim(land & ~one, True)
        pixel.paint(img, rim(land & ~one & ~two, True), PALE_LOW)
        pixel.paint(img, two, BRASS[2])
        pixel.paint(img, two & ((XX + YY) % 4 == 0), BRASS[3])
        pixel.paint(img, one, STONE[1])
        return cut(img)
    return paint


def hall_rim(mask: int, frame: int, number: int) -> np.ndarray:
    """The top of a built wall: a coping of pale stone, and then the dark."""
    land = lay(mask)
    img = spread(TOPS[1])
    pixel.paint(img, ~land, TOP[0])
    one = rim(land, True)
    two = rim(land & ~one, True)
    three = rim(land & ~one & ~two, True)
    four = rim(land & ~one & ~two & ~three, True)
    pixel.paint(img, four, TOP[2])
    pixel.paint(img, three, STONE[1])
    pixel.paint(img, two, STONE[2])
    pixel.paint(img, two & (pixel.shift(one, 1, 0) | pixel.shift(one, 0, 1)), STONE[3])
    pixel.paint(img, one, STONE[0])
    return cut(img)


KERB = Bank(1.2, [0] * T, 8)


def by_well(mask: int, frame: int, number: int) -> np.ndarray:
    """The kerb of the Tide-Well: pale stone and brass, round at the corners, with light on the water beside it."""
    d = KERB.distance(mask)
    yy, xx = np.mgrid[0:d.shape[0], 0:d.shape[1]]
    img = wide(WELL[frame])
    land = d > 0
    below = pixel.shift(land, 0, 1) | pixel.shift(land, 0, 2) | pixel.shift(land, 0, 3) | pixel.shift(land, 0, 4)
    pixel.paint(img, (d > -3 - frame % 2) & ((xx + yy * 3 + frame) % 7 < 4), PEARL[3])
    pixel.paint(img, pixel.shift(below, 0, 1) & ~land, PEARL[1])
    pixel.paint(img, below & ~land, STONE[1])
    pixel.paint(img, pixel.shift(land, 0, 1) & ~land, PEARL[0])
    pixel.over(img, np.where(land[..., None], wide(CALM_SLAB), 0).astype(np.uint8))
    for far, color in ((7, STONE[1]), (6, STONE[3]), (4.6, BRASS[1]), (3.6, BRASS[3]), (2.4, BRASS[1]), (1.4, STONE[4])):
        pixel.paint(img, land & (d < far), color)
    return img


# Onto the sheet --------------------------------------------------------------------------------------

LEDGE_TOPS = [grown(img.copy(), g) for img, g in zip(REEFS[:4], ([("buds_gold", 4, 5)], [("star", 5, 6)], [("buds_teal", 8, 9)], [("buds_rose", 10, 4)]))]


def add_to(page) -> None:
    page.ground("sand", SANDS)
    page.ground("cave_floor", REEFS)
    page.new_row()
    page.ground("paving", SLABS)
    page.new_row()
    page.ground("floor", SHELLS)
    page.ground("grating", LATTICES)
    page.ground("stairs", [steps(0), steps(1), steps(2)])
    page.ground("ladder", [rungs()])
    page.new_row()
    page.ground("cliff", CLIFFS)
    page.ground("cave_wall", TOPS)
    page.new_row()
    page.ground("cliff_face", FACES)
    page.ground("cliff_foot", FEET)
    page.new_row()
    page.ground("cave_wall_face", DARK_FACES)
    page.ground("cave_wall_foot", DARK_FEET)
    page.ground("wall_face", HALL_FACES)
    page.new_row()
    page.ground("wall_foot", HALL_FEET)
    page.ground("wall", TOPS)
    page.ground("cliff_top", LEDGE_TOPS)
    page.new_row()
    for name, frames in (("pit", DEPTH), ("deep", SEAS), ("pool", WELL)):
        page.animated(name, frames)
        page.info["tiles"][name].update(count=len(frames) // 4, frames=4)
        page.new_row()
    dark, light = DEPTH[8], SEAS[4]
    reef_rim, sand_rim = (LOW_REEF, REEF[4]), (SAND[3], SAND[4])
    page.edge("cave_floor/pit", ledge(CALM_REEF, *reef_rim, dark, ABYSS[0]))
    page.edge("cave_floor/deep", ledge(CALM_REEF, *reef_rim, light, SEA[1]))
    page.edge("sand/pit", ledge(CALM_SAND, *sand_rim, dark, ABYSS[0]))
    page.edge("sand/deep", ledge(CALM_SAND, *sand_rim, light, SEA[1]))
    page.edge("sand/cave_floor", patch(CALM_SAND, CALM_REEF, SAND[3], REEF[1]))
    page.edge("sand/paving", patch(CALM_SAND, CALM_SLAB, SAND[3], STONE[1]))
    page.edge("cave_floor/paving", patch(CALM_REEF, CALM_SLAB, REEF[4], STONE[1]))
    page.edge("cave_floor/cliff", by_cliff(CALM_REEF, *reef_rim, REEF[1]))
    page.edge("sand/cliff", by_cliff(CALM_SAND, *sand_rim, SAND[1]))
    page.same_edge("cliff_top/cliff", "cave_floor/cliff")
    page.edge("cliff/pit", rock_rim(CLIFFS[1]))
    for other in ("deep", "cave_floor", "sand", "stairs", "ladder", "paving", "grating"):
        page.same_edge(f"cliff/{other}", "cliff/pit")
    page.edge("cave_wall/pit", rock_rim(TOPS[1]))
    for other in ("deep", "cave_floor", "sand", "stairs", "ladder", "paving", "cliff", "grating", "cliff_top"):
        page.same_edge(f"cave_wall/{other}", "cave_wall/pit")
    page.edge("deep/pit", dusk, 4)
    brass, pale = [BRASS[1], BRASS[2], BRASS[2], BRASS[3]], [STONE[1], STONE[3], BRASS[2], STONE[4]]
    girder = [BRASS[0], BRASS[1], mix(BRASS[1], BRASS[2], 0.4), BRASS[3]]
    page.edge("grating/pit", kerb_over(CALM_LATTICE, brass, dark, girder))
    page.edge("grating/deep", kerb_over(CALM_LATTICE, brass, light, girder))
    page.edge("paving/pit", kerb_over(CALM_SLAB, pale, dark, STONE))
    page.edge("paving/deep", kerb_over(CALM_SLAB, pale, light, STONE))
    page.edge("floor/paving", inlaid(CALM_SHELL, CALM_SLAB))
    page.edge("paving/pool", by_well, 4)
    page.edge("wall/paving", hall_rim)
    for other in ("grating", "floor", "cave_floor", "sand", "pit", "deep", "pool", "stairs", "ladder", "cliff", "cave_wall"):
        page.same_edge(f"wall/{other}", "wall/paving")
