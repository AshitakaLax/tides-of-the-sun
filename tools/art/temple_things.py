"""What stands and grows in the Temple of Two Hands: doors, columns, cables that hang like vines, plants, amber, the
great mural, and what Kate has left lying about. `make_tiles_temple.py` puts all on the sheet."""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
import temple_ground as land
from rig import Rig
from temple_puzzle import AMBER, BARK, BRASS, CYAN, FERN, JUNGLE, LINE, MOSS, ORCHID, PIT, SLAB, STONE, WATER, block, done, ellipse, shaded, shadow, sign, tiles
from tiles import T, facing

RAMP, mix = palette.RAMPS, palette.mix
MUD, PINK, CREAM, RED = (RAMP[n] for n in ("jungle_earth", "dawn_pink", "cream", "red"))
GREEN = {"a": MOSS[0], "b": mix(MOSS[0], MOSS[1], 0.5), "c": MOSS[1], "d": MOSS[2], "e": MOSS[3], "f": FERN[1], "F": FERN[2], "G": FERN[3], "j": JUNGLE[1], "J": JUNGLE[2], "o": ORCHID[1], "O": ORCHID[2], "P": ORCHID[3], "y": AMBER[3], "w": ORCHID[4]}


def moss(img: np.ndarray, x: int, y: int, rows: str) -> None:
    pixel.grid(img, x, y, rows, GREEN)


def coords(img: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    return np.mgrid[0:img.shape[0], 0:img.shape[1]]


# Hands and doors -----------------------------------------------------------------------------------

def palm(w: int, h: int, cx: float, cy: float, size: float, thumb: int, fingers: float = 1.0) -> np.ndarray:
    """The shape of an open hand, fingers up. `thumb` is the side it points to."""
    f = Rig(w, h)
    s = size
    out = pixel.poly(w, h, [(cx - 6 * s, cy - 2 * s), (cx + 6 * s, cy - 2 * s), (cx + 5.6 * s, cy + 5 * s), (cx + 3 * s, cy + 8 * s), (cx - 3 * s, cy + 8 * s), (cx - 5.6 * s, cy + 5 * s)])
    for i, tall in enumerate((8.6, 11, 11.6, 9.4) if thumb < 0 else (9.4, 11.6, 11, 8.6)):
        x = cx + (-4.6 + 3.05 * i) * s
        out |= f.limb_mask([(x, cy), (x + (i - 1.5) * 0.3 * s, cy - tall * s * fingers)], [2.7 * s, 2.4 * s])
    out |= f.limb_mask([(cx + thumb * 4 * s, cy + 4 * s), (cx + thumb * 8 * s, cy + 0.6 * s), (cx + thumb * 9.4 * s, cy - 3.4 * s)], [4 * s, 3.2 * s, 2.6 * s])
    return out


def carve(img: np.ndarray, mask: np.ndarray, base: str, dark: str, light: str) -> None:
    """A shape cut into stone: its upper left edge lies in shade, its lower right one in the light."""
    pixel.paint(img, mask, base)
    pixel.paint(img, facing(mask, -1, 0) | facing(mask, 0, -1), dark)
    pixel.paint(img, facing(mask, 1, 0) | facing(mask, 0, 1), light)


def palm_door(side: str, opened: bool) -> np.ndarray:
    """One of the two great doors: a left hand or a right hand, taller than a grown man."""
    w, h = 64, 48
    img = pixel.new(w, h)
    block(img, 0, 0, w, 47, STONE)
    pixel.rect(img, 0, 0, w, 2, STONE[4])
    for x in (0, 57):
        for y in (12, 24, 36):
            pixel.rect(img, x, y, 7, 1, STONE[0])
            pixel.rect(img, x, y + 1, 7, 1, STONE[3])
    pixel.rect(img, 7, 4, 50, 43, STONE[0])
    thumb = 1 if side == "left" else -1
    hand = palm(w, h, 32, 29, 2.05, thumb)
    if opened:
        pixel.rect(img, 8, 5, 48, 42, PIT[0])
        pixel.rect(img, 8, 5, 48, 3, PIT[1])
        green = FERN if side == "left" else AMBER
        yy, xx = coords(img)
        glow = (yy > 34) & (yy < 47) & (xx > 12) & (xx < 52)
        pixel.paint(img, glow & ((xx + yy) % 2 == 0), mix(PIT[1], green[1], 0.5))
        # The two leaves of the door have slid aside; half a hand is on each.
        for x, half_ in ((8, slice(0, 11)), (47, slice(53, 64))):
            pixel.rect(img, x, 5, 9, 42, STONE[2])
            pixel.rect(img, x + (8 if x == 8 else 0), 5, 1, 42, STONE[4] if x == 8 else STONE[1])
        for x in (9, 51):
            pixel.grid(img, x, 20, "kk..\nkkk.\nkkkk\nkkk.\nkk.." if x == 9 else "..kk\n.kkk\nkkkk\n.kkk\n..kk", {"k": STONE[1]})
    else:
        pixel.rect(img, 8, 5, 48, 42, SLAB[2])
        pixel.rect(img, 8, 5, 48, 1, SLAB[4])
        pixel.rect(img, 8, 45, 48, 2, SLAB[1])
        tone = mix(FERN[2], SLAB[2], 0.35) if side == "left" else mix(AMBER[2], SLAB[2], 0.35)
        carve(img, hand, tone, SLAB[0], SLAB[4])
        pixel.rect(img, 32, 5, 1, 42, SLAB[0])
    out = done(img)
    moss(out, 3, 2, "ddcddc.cdd\nbccbccbbcc\n.b.cb..b.c\n.b..b....b\n....b.....")
    moss(out, 46, 2, "cddcdcdd\nbbccbccb\n.b..b.bb\n.b....b.")
    return out


def door_two_hands(opened: bool) -> np.ndarray:
    """The last door of each half: a left and a right hand side by side. It opens when both teams are ready."""
    w, h = 48, 48
    img = pixel.new(w, h)
    block(img, 0, 0, w, 47, STONE)
    pixel.rect(img, 0, 0, w, 2, STONE[4])
    pixel.rect(img, 5, 5, 38, 42, STONE[0])
    if opened:
        pixel.rect(img, 6, 6, 36, 41, PIT[0])
        yy, xx = coords(img)
        pixel.paint(img, (yy > 30) & (xx > 8) & (xx < 40) & (yy < 47) & ((xx + yy) % 2 == 0), mix(PIT[1], AMBER[1], 0.6))
        pixel.paint(img, (yy > 40) & (xx > 12) & (xx < 36) & (yy < 47), mix(PIT[1], AMBER[1], 0.7))
    else:
        pixel.rect(img, 6, 6, 36, 41, SLAB[2])
        pixel.rect(img, 6, 6, 36, 1, SLAB[4])
        carve(img, palm(w, h, 13, 30, 1.02, 1), mix(FERN[2], SLAB[2], 0.35), SLAB[0], SLAB[4])
        carve(img, palm(w, h, 35.6, 30, 1.02, -1), mix(AMBER[2], SLAB[2], 0.35), SLAB[0], SLAB[4])
        pixel.rect(img, 24, 6, 1, 41, SLAB[0])
    out = done(img)
    pixel.paint(out, ellipse(out, 24, 4, 6, 4.6), STONE[1])
    pixel.grid(out, 20, 1, ".k.k.k.k\n..kkkkk.\nkkkkkkkk\n..kkkkk.\n.k.k.k.k", {"k": AMBER[3] if opened else AMBER[1]})
    moss(out, 3, 2, "cddc.dcd\nbccbcbcc\n.b..b.b.\n....b...")
    return out


def archway() -> np.ndarray:
    """A plain way through a wall, dark inside."""
    img = pixel.new(48, 48)
    block(img, 0, 0, 48, 47, STONE)
    pixel.rect(img, 0, 0, 48, 2, STONE[4])
    hole = pixel.shape(48, 48, lambda d, s: (d.rectangle([6 * s, 18 * s, 42 * s, 48 * s], fill=255), d.pieslice([6 * s, 4 * s, 42 * s, 34 * s], 180, 360, fill=255)))
    pixel.paint(img, pixel.grow(hole), STONE[0])
    pixel.paint(img, hole, PIT[0])
    yy, xx = coords(img)
    pixel.paint(img, hole & (yy > 34) & ((xx + yy) % 2 == 0), mix(PIT[1], AMBER[1], 0.45))
    for a in (30, 60, 90, 120, 150):
        x, y = 24 - 20 * steady.cos(math.radians(a)), 19 - 16 * steady.sin(math.radians(a))
        pixel.rect(img, int(x), int(y), 2, 2, STONE[1])
    out = done(img)
    out[47:] = 0
    moss(out, 1, 12, "cd..\nbccd\n.bcb\n..b.\n..bc\n...b")
    return out


# Columns, reliefs, lights, cables ------------------------------------------------------------------

def column(tall: int) -> np.ndarray:
    """A round column with a band of waves. The short one broke off long ago, and a fern liked the place."""
    h = tall * T
    img = pixel.new(T, h)
    top = 6 if tall > 2 else 8
    for x, tone in enumerate((1, 2, 3, 3, 2, 2, 2, 1, 1, 0)):
        pixel.rect(img, 3 + x, top, 1, h - top - 6, STONE[tone])
    for y in range(top + 10, h - 8, 11):
        pixel.rect(img, 3, y, 10, 1, STONE[1])
        pixel.rect(img, 3, y + 1, 9, 1, STONE[3])
    if tall > 2:
        block(img, 1, 1, 14, 6, STONE)
        pixel.rect(img, 1, 1, 14, 1, STONE[4])
        pixel.grid(img, 3, 14, "bb..bb..bb\n..bb..bb..\nbb..bb..bb", {"b": STONE[1]})
    else:
        img[:9, :] = 0
        pixel.grid(img, 3, 7, "...ll.....\nlll33l..l.\n3333333l33", {"l": STONE[4], "3": STONE[3]})
    block(img, 1, h - 7, 14, 6, STONE)
    out = done(img)
    moss(out, 1, h - 5, "c..d.c\nbcdccb\nabcbab")
    if tall == 2:
        moss(out, 4, 1, "G...G.G\nFG.GF.F\n.FGF.F.\nfFfFfF.\n..fFf..")
    else:
        moss(out, 9, 2, "cd.\nbcd\n.bc\n..b\n..b")
    return shadow(out, 9, h - 1.6, 8, 1.8)


def relief(kind: str) -> np.ndarray:
    """A picture in the wall: a hand, a wheel or the sun over the sea."""
    img = tiles(3, 2)
    block(img, 1, 3, 46, 26, STONE)
    pixel.rect(img, 3, 5, 42, 22, STONE[1])
    dark, light = STONE[0], STONE[3]
    if kind == "hands":
        for cx, way in ((13, 1), (35, -1)):
            carve(img, palm(48, 32, cx, 19, 0.92, way), STONE[2], dark, light)
        pixel.grid(img, 20, 8, "...k...\n.k.k.k.\n..kkk..\nkkkkkkk\n..kkk..\n.k.k.k.\n...k...", {"k": AMBER[1]})
    elif kind == "wheel":
        yy, xx = coords(img)
        far, a = steady.hypot(xx + 0.5 - 24, yy + 0.5 - 16), np.degrees(steady.arctan2(yy + 0.5 - 16, xx + 0.5 - 24))
        ring = (far < 9.6) & (far > 7) | (far < 7.4) & (np.abs(a % 45 - 22.5) > 18) | (far < 2.6)
        carve(img, ring, STONE[2], dark, light)
        for x in (5, 34):
            pixel.grid(img, x, 20, ".kk...kk.\nk..k.k..k\n....k....", {"k": light})
    else:
        yy, xx = coords(img)
        sun = (steady.hypot(xx + 0.5 - 24, yy + 0.5 - 18) < 7) & (yy < 18)
        carve(img, sun, AMBER[1], dark, AMBER[3])
        for a in range(0, 181, 30):
            for k in (9, 10, 11):
                pixel.put(img, int(24 + k * steady.cos(math.radians(a))), int(17 - k * steady.sin(math.radians(a))), STONE[3])
        for y in (19, 22):
            pixel.grid(img, 4, y, "kk..kkkk..kkkk..kkkk..kkkk..kkkk..kkkk\n..kk....kk....kk....kk....kk....kk....", {"k": light if y == 19 else STONE[2]})
    out = done(img)
    moss(out, 36, 2, "cdcddc\nbccbcb\n.b.bbc\n.b...b")
    return out


GLYPH = """
....c...
.c..c..c
..cccc..
..c..c..
ccc..ccc
..cccc..
.c..c..c
"""


def wall_light(on: bool, frame: int = 0) -> np.ndarray:
    """A carved block with a light that the sun has filled. They have not gone out once."""
    img = tiles(1, 2)
    if on:
        yy, xx = coords(img)
        far = np.maximum(abs(xx + 0.5 - 8), abs(yy + 0.5 - 16))
        pixel.paint(img, (far < 7.6) & (far > 5) & ((xx + yy + frame) % 2 == 0), CYAN[1])
        pixel.grid(img, 4, 12, GLYPH, {"c": CYAN[3] if frame in (1, 2) else CYAN[2]})
        return img
    block(img, 1, 9, 14, 14, STONE)
    pixel.rect(img, 3, 11, 10, 10, STONE[0])
    pixel.grid(img, 4, 12, GLYPH, {"c": CYAN[1]})
    return done(img)


def cable(kind: str, on: bool, frame: int = 0) -> np.ndarray:
    """Solar cables as thick as arms, hung up like vines by people who loved vines. `wall` hangs in two bows, `floor`
    lies there. The lights are clamps that the current passes through."""
    w, h = (64, 32) if kind == "wall" else (48, 16)
    f = Rig(w, h)
    if kind == "wall":
        bows = [[(0, 6), (10, 15), (22, 18), (34, 12), (40, 5), (48, 13), (56, 16), (64, 6)], [(0, 10), (12, 22), (24, 25), (36, 18), (41, 6), (50, 18), (58, 20), (64, 10)]]
        spots = [(16, 17), (40, 6), (54, 16), (28, 23)]
    else:
        bows = [[(0, 6), (12, 10), (24, 5), (36, 9), (48, 6)], [(0, 10), (12, 5), (24, 10), (36, 5), (48, 10)]]
        spots = [(12, 8), (36, 7)]
    if on:
        img = pixel.new(w, h)
        for i, (x, y) in enumerate(spots):
            lit = (frame + i) % 4
            pixel.rect(img, x - 1, y - 1, 3, 3, CYAN[2] if lit else CYAN[4])
            pixel.put(img, x, y, CYAN[4] if lit < 2 else CYAN[3])
            for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
                if lit < 2:
                    pixel.put(img, x + dx, y + dy, CYAN[2])
        return img
    layers = [f.limb(b, [3.2] * len(b), "jungle_bark") for b in bows]
    clamps = pixel.new(w, h)
    for x, y in spots:
        block(clamps, x - 3, y - 3, 7, 7, STONE)
        pixel.rect(clamps, x - 1, y - 1, 3, 3, CYAN[1])
    layers.append(f.layer(clamps))
    out = pixel.stack(layers, LINE)
    if kind == "wall":
        moss(out, 5, 17, "..G\nGF.\n.Ff\n.f.")
        moss(out, 46, 18, "G..\n.FG\nfF.\n.f.")
    return out


# Plants --------------------------------------------------------------------------------------------

def vines(toward: bool, frame: int) -> np.ndarray:
    """Vines on a wall. The light comes from the left. While the Static drinks from the core they strain away from
    it, bare and thin; healthy ones lean into it and bloom."""
    f = Rig(32, 32)
    layers = []
    sway = (0, 1, 1, 0)[frame]
    way = -1 if toward else 1
    for i, (x, y, long) in enumerate(((16, 31, 26), (10, 31, 19), (22, 31, 21), (17, 28, 14))):
        s = sway if i % 2 else 1 - sway
        points = [(x, y), (x - way * 2, y - long * 0.4), (x + way * (4 + s), y - long * 0.75), (x + way * (10 + s), y - long * (0.86 if toward else 0.7)), (x + way * (12 + s), y - long * (1.0 if toward else 0.52))]
        points = [(min(max(px, 1.5), 30.5), max(py, 1.5)) for px, py in points]
        layers.append(f.limb(points, [3, 2.8, 2.4, 2, 1.4], "fern" if toward else "mossy"))
    out = pixel.stack(layers, LINE)
    if toward:
        for x, y in ((3, 6), (9, 3), (14, 10), (5, 14), (19, 6), (12, 19), (20, 17), (24, 12)):
            moss(out, x, y, ".GG\nGFf\nFf.")
        for x, y in ((2, 9), (15, 5), (8, 11)):
            moss(out, x + sway % 2, y, ".P.\nPyP\n.P.")
    else:
        for x, y in ((12, 12), (24, 8), (20, 18)):
            pixel.grid(out, x, y, "l.\n.l", {"l": MOSS[2]})
    return out


def root_curtain() -> np.ndarray:
    """Roots that hang in front of a gap in the wall. Behind them it is darker than it should be."""
    f = Rig(T, 32)
    back = pixel.new(T, 32)
    pixel.rect(back, 1, 2, 14, 30, mix(PIT[0], PIT[1], 0.5))
    layers = [back]
    for x, long, lean in ((2, 27, 1), (5, 31, -1), (8, 24, 1), (11, 30, -1), (14, 26, 0)):
        layers.append(f.limb([(x, 0), (x + lean, long * 0.4), (x - lean, long * 0.75), (x, long)], [3, 2.6, 2.2, 1.4], "jungle_bark"))
    out = pixel.stack(layers, LINE)
    moss(out, 0, 0, "ddcdFdcdGdcddcdd\nbccFfccbFcbccbcb\n.b.f.b..f.b..b.")
    moss(out, 3, 12, "G.\nFf")
    moss(out, 9, 19, ".G\nfF")
    return out


def roots(kind: str) -> np.ndarray:
    if kind == "wall":
        f = Rig(48, 32)
        layers = [f.limb(p, w, "jungle_bark") for p, w in (([(4, 0), (9, 9), (6, 18), (12, 31)], [6, 5, 4, 3]), ([(18, 0), (16, 10), (22, 19), (19, 31)], [5, 4, 4, 2.6]),
                                                             ([(9, 9), (20, 14), (33, 11), (43, 18)], [4, 3.4, 3, 1.6]), ([(38, 0), (34, 10), (39, 20), (36, 31)], [6, 5, 4, 3]))]
        out = pixel.stack(layers, LINE)
        moss(out, 1, 0, "cddcdc.ddcdcdcd.cddc..dcddcddcdcd.cdd\nbccbcb.bcbccbcb.bccb..cbbccbbccbb.bcc\n.b..b...b..b.....b....b..b.b..b.....b")
        return out
    f = Rig(32, T)
    layers = [f.limb([(0, 9), (9, 6), (18, 10), (31, 7)], [4, 3.6, 3, 1.4], "jungle_bark"), f.limb([(9, 6), (14, 2), (22, 3)], [3, 2.4, 1.2], "jungle_bark"), f.limb([(16, 9), (22, 14)], [2.6, 1.2], "jungle_bark")]
    return pixel.stack(layers, LINE)


PLANTS = {
    "orchid": """
......PP..PP....
......POyOP.....
...PP..OyO......
...POy.PPP..PP..
....OP..F..yOP..
....F...F..OP...
....F..Ff..F....
.....F.F..F.....
..GF.FFfFF..FG..
.GFFf.fFf..fFFG.
.f..FfFFFfFf..f.
.....fjjjf......
""",
    "orchid_b": """
.....PP.PP......
.....POyOP......
......OyO..PP...
......PP..yOPP..
..PP...F..OyO...
.POyP..F...P....
..OP...F..F.....
...F..fF.F......
....F.F.FF..GG..
.GG..FFfF..FFfG.
GFFFf.fFf.fFf.f.
f...fFjjjFf.....
""",
    "fern": """
.......G........
..G....F....G...
.GFG..GFG..GFG..
..FFG..F..GFF...
G..fFG.F.GFf..G.
GFG.fF.F.Ff.GFG.
.FFGGfFFFfGGFF..
..fFFFfFfFFFf...
GG..ffFFFff..GG.
.FFFFFfFfFFFFF..
..ff.fjjjf.ff...
""",
    "tall_grass": """
................
...d.....d......
...c..d..c..d...
.d.c..c.dc..c.d.
.c.cd.c.cc.dc.c.
.c.cc.ccccc.c.c.
.bccbcbcbcbccb..
..bcbbcbcbbcb...
""",
    "flowers": """
................
....w.......w...
...wyw..P..wyw..
.P..w..PyP..w...
PyP.F...P...F...
.P..Ff..F..fF...
.F.fF..fF...Ff..
..f.....f...f...
""",
}


def plant(name: str) -> np.ndarray:
    img = tiles(1, 1)
    rows = PLANTS[name].strip("\n")
    moss(img, 0, 15 - len(rows.split("\n")), rows)
    return done(img) if name in ("orchid", "orchid_b", "fern") else img


def big_fern() -> np.ndarray:
    """A fern as high as Kate."""
    f = Rig(32, 32)
    layers = []
    for x, y, w in ((16, 3, 3), (8, 7, 3), (24, 6, 3), (2, 15, 2.6), (30, 14, 2.6), (3, 24, 2.4), (29, 23, 2.4)):
        mid = ((x + 16) / 2 + (x - 16) * 0.12, (y + 28) / 2 - 5)
        layers.append(f.limb([(16, 29), mid, (x, y)], [2, 6, 1.4], "fern"))
        layers.append(f.dots([(16 + (mid[0] - 16) * t, 29 + (mid[1] - 29) * t, FERN[1]) for t in (0.3, 0.5, 0.7, 0.9)] + [(mid[0] + (x - mid[0]) * t, mid[1] + (y - mid[1]) * t, FERN[1]) for t in (0.2, 0.4, 0.6)]))
    return shadow(pixel.stack(layers, LINE), 17, 30, 10, 2)


def tree() -> np.ndarray:
    """A tree of the forest with roots like walls. Its crown is wider than the picture and hides what is behind it."""
    w, h = 80, 96
    f = Rig(w, h)
    layers = []
    for x, y in ((14, 92), (28, 94), (52, 94), (66, 91)):
        layers.append(f.limb([(40, 66), ((x + 40) / 2, 80), (x, y)], [9, 7, 3], "jungle_bark"))
    layers.append(f.limb([(40, 30), (38, 60), (40, 88)], [15, 15, 20], "jungle_bark"))
    layers.append(f.limb([(39, 40), (24, 28)], [8, 5], "jungle_bark"))
    layers.append(f.limb([(41, 42), (57, 27)], [8, 5], "jungle_bark"))
    crown = pixel.new(w, h)
    m = np.zeros((h, w), bool)
    for x, y, r in ((20, 24, 17), (40, 16, 16), (60, 24, 18), (30, 34, 14), (52, 35, 14)):
        m |= ellipse(crown, x, y, r, r * 0.86)
    pixel.paint(crown, m, JUNGLE[2])
    yy, xx = coords(crown)
    pixel.paint(crown, m & ~pixel.shift(m, 0, -5) & (yy > 24), JUNGLE[1])
    leaf = (".GG.\nGggG\ng..g", ".GGG.\nGgggG\ng...g", "GG..\nggGG\n..gg")
    clumps = ((18, 18, 12), (39, 10, 12), (58, 17, 13), (28, 30, 8), (50, 31, 8))
    for i in range(170):  # leaves lie over each other like shingles, bright on top of each clump
        x, y = 4 + (i * i * 7 + i * 29) % 71, 3 + i * 43 // 170
        if not m[y, x] or not m[min(y + 3, h - 1), min(x + 4, w - 1)]:
            continue
        high = any(((x - cx) / r) ** 2 + ((y - cy) / (r * 0.7)) ** 2 < 1 for cx, cy, r in clumps)
        pixel.grid(crown, x, y, leaf[i * i % 3], {"G": JUNGLE[4] if high else JUNGLE[3], "g": JUNGLE[3] if high else JUNGLE[1]})
    crown[~m] = 0
    layers.append(f.layer(crown))
    out = pixel.stack(layers, LINE)
    for x, long in ((14, 26), (47, 30), (64, 20)):
        for i in range(long):
            pixel.put(out, x + (i // 6) % 2, 40 + i, FERN[1] if i % 5 else FERN[3])
    moss(out, 33, 74, "cdc..\nbccdc\n.bcb.\n..b..")
    moss(out, 31, 56, "PP.\nPyO\n.OF\n.Ff")
    return shadow(out, 42, 92.6, 30, 3)


# Amber and light -----------------------------------------------------------------------------------

INSIDE = {
    "frog": "...kk.kk...\n..kkkkkkk..\n...kkkkk...\nk..kkkkk..k\nkkkkkkkkkkk\n...kkkkk...\n..kkkkkkk..\n.kkk.k.kkk.\n.k.k...k.k.\nkk.......kk",
    "leaf": "......kk\n...kkkkk\n..kkk.k.\n.kk.kkk.\n.k.kkk..\nk.kk....\nk.......",
    "beetle": "..k.k..\n...k...\n.kkkkk.\nkkk.kkk\n.kk.kk.\nkkk.kkk\n.k...k.",
}


def amber(kind: str) -> np.ndarray:
    """A lump of amber with somebody small inside, who was here when the forest was new."""
    big = kind == "frog"
    w, h = (32, 32) if big else (T, T)
    img = pixel.new(w, h)
    points = [(5, 28), (2, 20), (6, 10), (14, 5), (23, 7), (29, 15), (28, 25), (22, 30), (10, 30)] if big else [(2, 14), (1, 9), (4, 4), (9, 2), (14, 6), (14, 12), (11, 15), (5, 15)]
    m = pixel.poly(w, h, points)
    pixel.paint(img, m, AMBER[2])
    pixel.paint(img, m & ~pixel.shift(m, -3 if big else -2, -2), AMBER[1])
    pixel.paint(img, m & ~pixel.shift(m, 3 if big else 1, 3 if big else 1), AMBER[3])
    pixel.paint(img, facing(m, -1, 0) | facing(m, 0, -1), AMBER[4])
    rows = INSIDE[kind].split("\n")
    x, y = (11, 13) if big else (8 - len(rows[0]) // 2, 6)
    pixel.grid(img, x, y, INSIDE[kind], {"k": AMBER[0]})
    for px, py in ((9, 12), (22, 12), (11, 25)) if big else ((5, 4),):
        pixel.put(img, px, py, AMBER[4])
    return shadow(done(img), w / 2 + 1, h - 1.4, w / 2 - 1, 1.6 + w / 32)


def sun_patch(other: bool = False) -> np.ndarray:
    """Where the sun falls through the broken roof: two bands of light with the shadows of leaves in them."""
    img = pixel.new(64, 48)
    yy, xx = coords(img)
    lane = xx + yy * 0.6
    inside = ((lane > 24) & (lane < 38) & (yy > 5) & (yy < 38)) | ((lane > 44) & (lane < 70) & (yy > 9) & (yy < 45) & (xx > 13))
    leaves = ((36, 14, 3.6), (45, 21, 3), (27, 33, 3.4), (15, 13, 2.6), (38, 40, 3), (52, 12, 2.6))
    if other:  # a broad band first, a narrow one after it
        inside = ((lane > 20) & (lane < 48) & (yy > 7) & (yy < 41)) | ((lane > 54) & (lane < 64) & (yy > 14) & (yy < 36))
        leaves = ((19, 12, 3), (31, 18, 3.8), (13, 30, 3), (24, 36, 2.6), (48, 22, 2.4), (22, 24, 2))
    for x, y, r in leaves:
        inside &= ~ellipse(img, x, y, r * 1.5, r)
    pixel.paint(img, inside & ((xx + yy) % 2 == 0), SLAB[4])
    pixel.paint(img, inside & (yy % 2 == 0) & ((xx * 3 + yy * 5) % 46 == 0), AMBER[4])
    return img


# Kate ----------------------------------------------------------------------------------------------

def print_(kind: str, way: str) -> np.ndarray:
    """Muddy boots, toes first; or the three wide toes of somebody lighter."""
    boots = {"up": ".mm.....\nmmmm....\nmmmm....\n.mm..mm.\n....mmmm\n.mm.mmmm\n.mm..mm.\n........\n.....mm.\n.....mm.",
             "down": ".mm.....\n.mm.....\n........\n.mm..mm.\nmmmm.mm.\nmmmm....\n.mm..mm.\n....mmmm\n....mmmm\n.....mm."}
    claws = {"up": "..m.....\nm.m.m...\nmmmmm...\n.mmm.m..\n..m..m.m\n...m.m.m\n...mmmmm\n....mmm.\n.....m..",
             "down": "..m.....\n.mmm....\nmmmmm...\nm.m..m..\nm.m.mmm.\n..mmmmmm\n...m.m.m\n...m.m.m\n.....m.."}
    rows = (boots if kind == "boot" else claws)["up" if way in ("up", "left") else "down"]
    img = tiles(1, 1)
    pixel.grid(img, 4, 3, rows, {"m": mix(MUD[2], SLAB[2], 0.12) if kind == "boot" else MUD[1]})
    return np.transpose(img, (1, 0, 2)).copy() if way in ("left", "right") else img


def blanket() -> np.ndarray:
    img = tiles(3, 2)
    cloth = pixel.poly(48, 32, [(3, 6), (43, 3), (46, 26), (6, 29)])
    yy, xx = coords(img)
    red, cream, teal = RAMP["red"], CREAM, RAMP["teal"]
    pixel.paint(img, cloth, red[2])
    lane = (yy + xx // 14)
    for at, tone in ((9, cream[2]), (10, cream[2]), (14, teal[2]), (18, cream[2]), (22, teal[2]), (23, teal[2])):
        pixel.paint(img, cloth & (lane == at), tone)
    pixel.paint(img, cloth & (xx % 6 == 0) & (lane == 12), cream[3])
    pixel.paint(img, facing(cloth, 0, 1) | facing(cloth, 1, 0), red[1])
    pixel.paint(img, facing(cloth, 0, -1), red[3])
    fold = pixel.poly(48, 32, [(34, 3), (43, 3), (45, 13), (36, 12)])
    pixel.paint(img, fold, red[1])
    pixel.paint(img, facing(fold, -1, 0), red[0])
    out = done(img)
    pixel.grid(out, 9, 14, ".aaaaaaa.\naaabbbaaa\naabbbbbaa\n.aaaaaaa.", {"a": cream[3], "b": cream[2]})
    return out


def mango(kind: str) -> np.ndarray:
    img = tiles(1, 1)
    if kind == "peel":
        pixel.grid(img, 2, 5, ".rr......\nryyo..oo.\n.oyyooyyr\n..ooyyyor\n....oooo.\n.y.......\nyoy..k...", {"r": RAMP["hearth"][1], "y": AMBER[3], "o": RAMP["hearth"][2], "k": MUD[1]})
        return img
    pixel.grid(img, 4, 4, "....f...\n...f....\n..ooyy..\n.oooyyy.\nroooyyyy\nrooooyyy\n.roooyy.\n..rroo..", {"r": RAMP["hearth"][1], "y": AMBER[3], "o": RAMP["hearth"][2], "f": FERN[1]})
    return done(img)


def drawings() -> np.ndarray:
    """Mount Ignis, from memory, again and again. Every sheet has a date and most of them a smiling cloud."""
    img = tiles(3, 2)
    hill = "....rr..\n...orro.\n...okko.\n..kkkkk.\n.kkkkkkk\nkkkkkkkk"
    f = Rig(48, 32)
    for x, y, lean, ink in ((3, 4, 1, MUD[1]), (18, 2, -1, RAMP["dusk"][1]), (32, 7, 1, MUD[1]), (9, 17, -1, RAMP["plum"][1]), (25, 17, 1, MUD[0])):
        sheet = pixel.poly(48, 32, [(x, y + (lean > 0)), (x + 13, y + (lean < 0)), (x + 13, y + 11 + (lean > 0)), (x, y + 11 + (lean < 0))])
        pixel.paint(img, pixel.shift(sheet, 1, 1), SLAB[0])
        pixel.paint(img, sheet, CREAM[3])
        pixel.paint(img, facing(sheet, 1, 0) | facing(sheet, 0, 1), CREAM[1])
        pixel.grid(img, x + 2, y + 3, hill, {"k": ink, "r": RED[2], "o": RAMP["hearth"][2]})
    return img


def chalk_circle() -> np.ndarray:
    """A ring of chalk with a sun, a wave and a very good dinosaur."""
    img = tiles(3, 3)
    yy, xx = coords(img)
    far = steady.hypot(xx + 0.5 - 24, yy + 0.5 - 24)
    chalk = "#f0ece0"
    pixel.paint(img, (np.abs(far - 21.5) < 1.1) & ((xx * 3 + yy * 7) % 9 > 1), chalk)
    pixel.paint(img, (np.abs(far - 18) < 0.6) & ((xx + yy) % 5 > 1), CYAN[3])
    pixel.grid(img, 13, 19, "..............kkkk\n.............kk.kkk\nk............kkkkkk\nkk...........kkk...\n.kkk..kkkkkkkkk....\n..kkkkkkkkkkkkkk...\n....kkkkkkkkkk.k...\n......kkk.kkk......\n......kk...kk......\n......kkk..kkk.....", {"k": PINK[2]})
    pixel.grid(img, 20, 8, "..k..\nk.k.k\n.kkk.\nk.k.k\n..k..", {"k": AMBER[3]})
    pixel.grid(img, 17, 34, ".kk..kk..kk\nk..kk..kk..", {"k": CYAN[2]})
    return img


def stool() -> np.ndarray:
    img = tiles(1, 1)
    block(img, 3, 9, 2, 6, RAMP["wood"])
    block(img, 11, 9, 2, 6, RAMP["wood"])
    seat = ellipse(img, 8, 7.6, 6.6, 3) | ellipse(img, 8, 6, 6.6, 3)
    pixel.paint(img, seat, RAMP["wood"][1])
    pixel.paint(img, ellipse(img, 8, 6, 6.6, 3), RAMP["wood"][3])
    pixel.paint(img, ellipse(img, 8, 6, 4, 1.6), RAMP["wood"][2])
    return shadow(done(img), 9, 14.6, 7, 1.6)


def pack() -> np.ndarray:
    """Kate's pack with a rolled map, a bottle and two pieces of amber on strings."""
    img = tiles(1, 2)
    k = RAMP["wood"]
    pixel.grid(img, 1, 10, "..cc..........\n.cwwc.kkkkk...\n.cwck22222k...\n..ck2333332k..\n.ckk3222223k..\n..k233333332k.\n..k222222222k.\n.k21222222212k\n.k22bbbbbb222k\n.k32b3333b223k\n.k32b3333b22yk\n.k22bbbbbb2oyo\n.k1222222221o.\n..k11111111k..\n...kkkkkkkk...",
               {"k": k[0], "1": k[1], "2": k[2], "3": k[3], "b": BRASS[1], "c": CREAM[1], "w": CREAM[3], "o": AMBER[1], "y": AMBER[3]})
    return shadow(img, 9, 24, 7, 1.6)


def hand_switch(off: bool) -> np.ndarray:
    """The hand that turns the floor plates off: pushed down it is only a hand."""
    img = tiles(1, 2)
    block(img, 2, 18, 12, 13, STONE)
    pixel.rect(img, 5, 19 if not off else 21, 6, 2, STONE[0])
    hand = palm(T, 32, 8, 12 if not off else 16, 0.72, 1)
    pixel.paint(img, hand, BRASS[2])
    pixel.paint(img, facing(hand, 1, 0) | facing(hand, 0, 1), BRASS[1])
    pixel.paint(img, facing(hand, -1, 0) | facing(hand, 0, -1), BRASS[3])
    if off:
        pixel.rect(img, 2, 20, 12, 11, STONE[2])
        block(img, 2, 20, 12, 11, STONE)
    out = done(img)
    pixel.rect(out, 6, 25, 4, 3, FERN[3] if off else RED[2])
    return shadow(out, 9, 30.4, 8, 1.6)


# Outside -------------------------------------------------------------------------------------------

def fallen_stone(aside: bool) -> np.ndarray:
    """A block that came down from the upper tier in a storm. Only Sophie would think of pushing it."""
    w, h = 64, 32
    img = pixel.new(w, h)
    face_ = pixel.poly(w, h, [(3, 14), (57, 11), (61, 29), (5, 31)])
    top = pixel.poly(w, h, [(3, 14), (14, 5), (60, 3), (57, 11)])
    side = pixel.poly(w, h, [(57, 11), (60, 3), (63, 20), (61, 29)])
    pixel.paint(img, face_, SLAB[2])
    pixel.paint(img, top, SLAB[3])
    pixel.paint(img, side, SLAB[1])
    pixel.paint(img, facing(face_, 0, 1), SLAB[1])
    f = Rig(w, h)
    pixel.paint(img, f.stroke((3, 14), (57, 11)), SLAB[4])
    pixel.paint(img, f.stroke((40, 12), (37, 20)) | f.stroke((37, 20), (41, 30)), SLAB[0])
    carve(img, palm(w, h, 20, 24, 0.62, 1), SLAB[2], SLAB[0], SLAB[4])
    for x in (48,):
        carve(img, ellipse(img, x, 21, 6, 6) & ~ellipse(img, x, 21, 4, 4), SLAB[2], SLAB[0], SLAB[4])
    out = done(img)
    moss(out, 22, 3, "..cddcd.cdc.cddc.\ncdccbccdcbccdcccd\nbcb.b.bcb.b.bcb.b")
    moss(out, 6, 27, "c.d.c..cd\nbcdccdcbc\nabcbabbab")
    if aside:
        moss(out, 48, 26, "cd.c\nbccb")
    return shadow(out, 34, 30.4, 30, 2)


def rubble() -> np.ndarray:
    img = tiles(2, 1)
    for x, y, w, h, tone in ((2, 7, 11, 8, SLAB), (15, 9, 9, 6, STONE), (10, 3, 9, 6, SLAB), (24, 11, 6, 4, SLAB)):
        block(img, x, y, w, h, tone)
    out = done(img)
    moss(out, 5, 6, "cd.d\nbccb")
    return shadow(out, 17, 14.6, 15, 1.6)


def tier(img: np.ndarray, x: int, y: int, w: int, h: int) -> None:
    """One step of the tower: a cornice, a wall of blocks and two dark niches."""
    tone = SLAB
    pixel.rect(img, x, y, w, h, tone[2])
    for r, top in enumerate(range(y + 7, y + h, 8)):
        pixel.rect(img, x, top + 7, w, 1, tone[1])
        pixel.rect(img, x, top, w, 1, tone[3])
        for c in range(x + (r % 2) * 7 + 5, x + w - 2, 14):
            pixel.rect(img, c, top, 1, 8, tone[1])
    pixel.rect(img, x - 2, y, w + 4, 5, tone[3])
    pixel.rect(img, x - 2, y, w + 4, 1, tone[4])
    pixel.rect(img, x - 2, y + 5, w + 4, 2, tone[0])
    pixel.rect(img, x + w - 4, y + 7, 4, h - 7, tone[1])


def frieze(img: np.ndarray, x: int, y: int, w: int) -> None:
    rows = land.WAVE.strip("\n").split("\n")
    for i in range(w):
        for dy, row in enumerate(rows):
            if row[i % 16] != ".":
                pixel.put(img, x + i, y + dy, SLAB[0])
                pixel.put(img, x + i, y + dy + 1, SLAB[4])


def temple_front() -> np.ndarray:
    """The temple: four steps of old stone, a pair of hands above the great door, and the forest on all its ledges.
    `wall_light_on` fits over its four lights, on the second, fifth, tenth and thirteenth tile."""
    w, h = 224, 128
    img = pixel.new(w, h)
    pixel.rect(img, 88, 2, 48, 24, SLAB[2])
    tier(img, 90, 8, 44, 22)
    pixel.rect(img, 84, 2, 56, 7, SLAB[3])
    pixel.rect(img, 84, 2, 56, 1, SLAB[4])
    pixel.rect(img, 84, 8, 56, 1, SLAB[0])
    for x in (98, 120):
        pixel.rect(img, x, 16, 7, 14, PIT[1])
    tier(img, 60, 28, 104, 30)
    tier(img, 30, 56, 164, 36)
    tier(img, 2, 86, 220, 42)
    frieze(img, 4, 95, 216)
    pixel.rect(img, 4, 102, 216, 1, SLAB[1])
    # Two hands hold up the sun over the door.
    panel = np.zeros((h, w), bool)
    panel[34:76, 76:148] = True
    pixel.paint(img, panel, STONE[1])
    pixel.paint(img, facing(panel, 0, -1) | facing(panel, -1, 0), STONE[0])
    pixel.paint(img, facing(panel, 0, 1) | facing(panel, 1, 0), SLAB[4])
    for cx, way in ((93, 1), (131, -1)):
        carve(img, palm(w, h, cx, 60, 1.35, way), SLAB[3], STONE[0], SLAB[4])
    yy, xx = coords(img)
    sun = ellipse(img, 112, 49, 7, 7)
    for a in range(0, 360, 30):
        for k in range(8, 12):
            pixel.put(img, int(112 + k * steady.cos(math.radians(a))), int(49 + k * steady.sin(math.radians(a))), AMBER[2])
    shaded(img, sun, AMBER)
    # The great door.
    block(img, 84, 78, 56, 50, STONE)
    pixel.rect(img, 82, 76, 60, 6, SLAB[3])
    pixel.rect(img, 82, 76, 60, 1, SLAB[4])
    pixel.rect(img, 82, 81, 60, 1, SLAB[0])
    pixel.rect(img, 92, 84, 40, 44, STONE[0])
    pixel.rect(img, 94, 86, 36, 42, PIT[0])
    pixel.paint(img, (xx >= 96) & (xx < 128) & (yy > 112) & ((xx + yy) % 2 == 0), mix(PIT[1], AMBER[1], 0.5))
    for x in (85, 133):
        for y in (94, 106, 118):
            pixel.rect(img, x, y, 6, 1, STONE[0])
    # Stairs up the sides of the lower steps.
    for x in (40, 166):
        for i in range(8):
            pixel.rect(img, x, 58 + i * 4, 18, 1, SLAB[4])
            pixel.rect(img, x, 59 + i * 4, 18, 2, SLAB[3])
            pixel.rect(img, x, 61 + i * 4, 18, 1, SLAB[0])
    for x, y in ((18, 105), (66, 105), (146, 105), (194, 105)):
        pixel.rect(img, x, y, 12, 12, STONE[1])
        pixel.rect(img, x, y, 12, 1, STONE[0])
        pixel.grid(img, x + 2, y + 3, GLYPH, {"c": CYAN[2]})
    out = done(img)
    strands = "cddcd.\nbccbcc\n.bccb.\n.b.cb.\n...b.."
    for x, y in ((88, 7), (120, 8), (62, 32), (100, 32), (146, 31), (34, 60), (70, 78), (150, 60), (184, 60), (6, 91), (36, 91), (64, 90), (142, 90), (176, 91), (210, 90)):
        moss(out, x, y, strands)
    moss(out, 56, 45, "..G..G.\nG.FGF..\nFGFFFGG\n.fFfFf.")
    moss(out, 160, 45, ".G..G..\nG.FGF.G\nFGFFFGF\n.fFfFf.")
    moss(out, 24, 74, ".PP.\nPyOP\n.OP.\n.F.G\nFfFF")
    moss(out, 196, 74, ".PP.\nPyOP\n.OP.\nG.F.\nFFfF")
    for x, start, long in ((22, 92, 24), (58, 60, 30), (165, 62, 34), (198, 92, 26), (128, 30, 18)):
        for i in range(long):
            k = x + (i // 5) % 2
            pixel.put(out, k, start + i, JUNGLE[2])
            pixel.put(out, k + 1, start + i, FERN[2] if i % 4 else FERN[3])
    return out


def stepped_tower() -> np.ndarray:
    """A small tower with a flat roof, half taken back by the forest."""
    w, h = 80, 112
    img = pixel.new(w, h)
    tier(img, 26, 12, 28, 24)
    pixel.rect(img, 22, 6, 36, 7, SLAB[3])
    pixel.rect(img, 22, 6, 36, 1, SLAB[4])
    pixel.rect(img, 22, 12, 36, 1, SLAB[0])
    for x in (31, 42):
        pixel.rect(img, x, 20, 7, 16, PIT[1])
    tier(img, 16, 34, 48, 26)
    tier(img, 6, 58, 68, 28)
    tier(img, 2, 84, 76, 28)
    for i in range(13):
        pixel.rect(img, 31, 60 + i * 4, 18, 1, SLAB[4])
        pixel.rect(img, 31, 61 + i * 4, 18, 2, SLAB[3])
        pixel.rect(img, 31, 63 + i * 4, 18, 1, SLAB[0])
    pixel.rect(img, 35, 42, 10, 17, STONE[0])
    pixel.grid(img, 36, 47, GLYPH, {"c": CYAN[2]})
    out = done(img)
    for x, y in ((24, 11), (44, 12), (18, 39), (54, 38), (8, 63), (58, 62), (4, 89), (64, 88)):
        moss(out, x, y, "cddcd.\nbccbcc\n.bccb.\n.b.cb.\n...b..")
    moss(out, 60, 78, "..G..G.\nG.FGF..\nFGFFFGG\n.fFfFf.")
    return out


def sea_view() -> np.ndarray:
    """A gap between the trees at the edge of the terrace: a low wall, a great deal of sea, and on the horizon a
    smudge that Kate has drawn four hundred times."""
    w, h = 144, 64
    img = pixel.new(w, h)
    sky, sea = ["#f6e3c0", "#cfe5dc", "#a8d3d6"], WATER
    pixel.rect(img, 0, 0, w, h, sky[2])
    pixel.rect(img, 0, 10, w, 12, sky[1])
    pixel.rect(img, 0, 20, w, 9, sky[0])
    yy, xx = coords(img)
    pixel.paint(img, (yy == 9) & (xx % 2 == 0), sky[1])
    pixel.paint(img, (yy == 19) & (xx % 2 == 0), sky[0])
    # Mount Ignis, far away: hardly darker than the air, with a thread of smoke.
    far = "#9fb0b4"
    pixel.paint(img, pixel.poly(w, h, [(66, 29), (77, 20), (81, 19), (84, 21), (97, 29)]), far)
    pixel.paint(img, pixel.poly(w, h, [(66, 29), (77, 20), (79, 21), (76, 29)]), "#b2c0c0")
    pixel.rect(img, 79, 19, 3, 1, "#d99a72")
    pixel.grid(img, 80, 9, "......sss.\n....ssss..\n...sss....\n..ss......\n..s.......\n.ss.......\n.s........\n..s.......\n.s........", {"s": "#b9c2bd"})
    pixel.rect(img, 0, 29, w, 24, sea[2])
    pixel.rect(img, 0, 29, w, 1, sea[4])
    pixel.rect(img, 0, 30, w, 5, sea[3])
    pixel.paint(img, (yy == 35) & (xx % 2 == 0), sea[3])
    for i, (x, y) in enumerate(((20, 33), (50, 38), (92, 34), (110, 41), (36, 44), (76, 45), (64, 34), (124, 36))):
        pixel.rect(img, x, y, 6 + i % 3 * 2, 1, sea[4] if i % 2 else sea[3])
    for x in range(74, 90, 3):  # the light on the water below it
        pixel.rect(img, x, 31 + (x * 5) % 9, 2, 1, "#f6e3c0")
    # Leaves on both sides, then the parapet.
    for side in (0, 1):
        for k, (x, y, r) in enumerate(((2, 8, 15), (0, 26, 17), (4, 42, 13), (12, 2, 10), (14, 48, 8))):
            x = x if side == 0 else w - 1 - x
            m = ellipse(img, x, y, r, r)
            pixel.paint(img, m, JUNGLE[1 + (k + side) % 2])
            pixel.paint(img, facing(m, 1 if side == 0 else -1, 0) | facing(m, 0, -1), JUNGLE[3])
            pixel.paint(img, m & ((xx * 5 + yy * 3) % 13 < 2), JUNGLE[3])
            pixel.paint(img, m & ((xx * 3 + yy * 7) % 17 < 1), JUNGLE[4])
    pixel.rect(img, 0, 52, w, 12, SLAB[2])
    pixel.rect(img, 0, 50, w, 4, SLAB[3])
    pixel.rect(img, 0, 50, w, 1, SLAB[4])
    pixel.rect(img, 0, 54, w, 1, SLAB[0])
    for x in range(9, w, 18):
        pixel.rect(img, x, 55, 1, 9, SLAB[1])
    pixel.rect(img, 0, 63, w, 1, SLAB[0])
    pixel.rect(img, 0, 49, w, 1, SLAB[0])
    for x in (12, 58, 104, 126):
        moss(img, x, 51, "cddcdc\nbccbcb\n.b..b.")
    return img


def waterfall(frame: int) -> np.ndarray:
    """Clear water over the edge of the terrace, two tiles wide, with foam where it lands."""
    img = tiles(2, 4)
    yy, xx = coords(img)
    edge = 4 + ((yy // 7) % 2)
    body = (xx >= edge) & (xx < 32 - edge) & (yy > 2) & (yy < 58)
    pixel.paint(img, body, WATER[3])
    for x in range(4, 28):
        lane = (x * 7) % 5
        tone = (WATER[4], WATER[2], WATER[3], CYAN[4], WATER[3])[lane]
        for y in range(3, 58):
            if (y - frame * 4 + x * 11) % 16 < 9:
                pixel.paint(img, body & (xx == x) & (yy == y), tone)
    pixel.paint(img, body & (facing(body, -1, 0) | facing(body, 1, 0)), WATER[1])
    pixel.paint(img, (yy > 1) & (yy < 5) & (xx > 3) & (xx < 28), WATER[4])
    for i in range(9):
        x, y = 2 + (i * 11 + frame * 3) % 27, 55 + (i * 5 + frame * 2) % 8
        pixel.paint(img, ellipse(img, x + 0.5, y + 0.5, 2.6, 1.7), CYAN[4] if i % 3 else WATER[4])
    moss(img, 0, 0, "cddcdc\nbccbcb\n.bcb..\n.b.b..\n...b..")
    moss(img, 25, 0, "cdcddc\nbccbcb\n..bcb.\n...b..")
    return img


def rota_board() -> np.ndarray:
    """The cleaning rota of High Ceiba: names, days, small suns for whoever has been. And a broom."""
    img = tiles(2, 2)
    wood = RAMP["wood"]
    for x in (6, 21):
        block(img, x, 8, 3, 23, wood)
    block(img, 3, 5, 24, 17, wood)
    pixel.rect(img, 5, 7, 20, 13, CREAM[3])
    pixel.rect(img, 5, 19, 20, 1, CREAM[1])
    for r, y in enumerate((9, 12, 15)):
        pixel.rect(img, 7, y, 5 + r % 2, 1, MUD[0])
        for c in range(4):
            if (r * 3 + c * 5) % 7 < 5:
                pixel.rect(img, 15 + c * 3 - (c > 2), y - 1, 2, 2, AMBER[2] if c % 2 else FERN[2])
    pixel.rect(img, 4, 3, 22, 2, wood[4])
    out = done(img)
    broom = tiles(2, 2)
    pixel.rect(broom, 29, 6, 1, 17, BARK[3])
    pixel.grid(broom, 27, 22, ".bbb.\nbcbcb\nbcbcb\nbcbcb\nb.b.b", {"b": RAMP["thatch"][1], "c": RAMP["thatch"][3]})
    pixel.over(out, done(broom))
    return shadow(out, 16, 30.4, 12, 1.6)


# The mural -----------------------------------------------------------------------------------------

LETTERS = ("kkk\nk.k\n.kk", "k.k\nkkk\nk..", ".k.\nkkk\nk.k", "kkk\n..k\nkk.", "k..\nkk.\nk.k", ".kk\nk..\nkkk", "k.k\n.k.\nkkk", "kk.\n.kk\nk..")


def mural(lit: bool) -> np.ndarray:
    """It fills the whole back wall. Out of the sea come two hands, and each holds one half of a golden sun: in the left
    half a Needle that finds, in the right one a Face that shelters. Between them stands a line of writing."""
    w, h = 128, 64
    img = pixel.new(w, h)
    yy, xx = coords(img)
    night, dawn = "#1d3f4c", "#2f6a6c"
    pixel.rect(img, 0, 0, w, h, STONE[2])
    pixel.rect(img, 4, 4, 120, 56, night)
    pixel.rect(img, 4, 30, 120, 30, dawn)
    pixel.paint(img, (yy == 29) & (xx % 2 == 0) & (xx > 3) & (xx < 124), dawn)
    # Rays from the middle, two shades of gold in the dark.
    a = np.degrees(steady.arctan2(yy + 0.5 - 28, xx + 0.5 - 64))
    far = steady.hypot(xx + 0.5 - 64, yy + 0.5 - 28)
    inside = (xx > 3) & (xx < 124) & (yy > 3) & (yy < 60)
    pixel.paint(img, inside & (far < 60) & (np.abs(a % 22.5 - 11.25) < 3.4), AMBER[0])
    for x, y in ((14, 9), (28, 14), (40, 7), (88, 8), (101, 15), (114, 9), (20, 22), (108, 23)):
        pixel.grid(img, x - 1, y - 1, ".s.\nsss\n.s.", {"s": CREAM[2]})
    # The sun in two halves, a gap between them.
    gold = [AMBER[0], AMBER[1], AMBER[2], AMBER[3], AMBER[4]]
    for side in (-1, 1):
        cx = 64 + side * 4
        disc = (steady.hypot(xx + 0.5 - cx, yy + 0.5 - 26) < 17) & ((xx + 0.5 - cx) * side > 0)
        spikes = (steady.hypot(xx + 0.5 - cx, yy + 0.5 - 26) < 22) & ((xx + 0.5 - cx) * side > 1) & (np.abs(np.degrees(steady.arctan2(yy + 0.5 - 26, xx + 0.5 - cx)) % 30 - 15) < 6)
        pixel.paint(img, pixel.grow(disc | spikes), gold[0])
        pixel.paint(img, spikes, gold[1])
        pixel.paint(img, disc, gold[2])
        pixel.paint(img, disc & (steady.hypot(xx + 0.5 - cx, yy + 0.5 - 26) > 14.6), gold[1])
        pixel.paint(img, disc & (steady.hypot(xx + 0.5 - cx, yy + 0.5 - 26) < 12), gold[3])
    # The Needle, long and thin, red at its point.
    pixel.paint(img, pixel.poly(w, h, [(53, 13), (55.6, 26), (53, 39), (50.4, 26)]), gold[0])
    pixel.paint(img, pixel.poly(w, h, [(53, 14), (54.6, 26), (51.4, 26)]), RED[2])
    pixel.paint(img, pixel.poly(w, h, [(51.4, 26), (54.6, 26), (53, 38)]), CREAM[3])
    # The Face: a closed eye, half a nose, half a smile.
    pixel.grid(img, 69, 19, ".kkkkk...\nk.....k..\n.........\n..k...k..\n...kkk...\n.........\nk........\nk........\nkk.......\n.........\n......k..\n.....k...\nk...k....\n.kkk.....", {"k": gold[0]})
    # Waves, and the hands that rise from them.
    for y, tone in ((48, "#3b8a86"), (54, "#2a6f73")):
        wave = inside & (yy > y + 1.6 * steady.sin((xx + y) * 0.4))
        pixel.paint(img, wave, tone)
        pixel.paint(img, wave & ~pixel.shift(wave, 0, 1), "#9fdcc8" if y == 48 else "#5fb3a4")
    skin = [["#5a2a26", "#a45a3a", "#cf8a57", "#edb981"], ["#3f1f2a", "#7d4334", "#a9664a", "#d2966b"]]
    for side, ramp in ((-1, skin[0]), (1, skin[1])):
        f = Rig(w, h)
        x = 64 + side * 31
        arm = f.limb_mask([(64 + side * 47, 62), (64 + side * 43, 52), (64 + side * 36, 43)], [13, 11, 11])
        cup = f.limb_mask([(64 + side * 37, 43), (64 + side * 27, 44), (64 + side * 13, 47)], [11, 9, 5])
        thumb = f.limb_mask([(64 + side * 36, 41), (64 + side * 31, 32), (64 + side * 26, 27)], [7, 6, 4])
        hand = arm | cup | thumb
        pixel.paint(img, pixel.grow(hand) & inside, ramp[0])
        pixel.paint(img, hand & inside, ramp[2])
        pixel.paint(img, (facing(hand, -1, 0) | facing(hand, 0, -1)) & inside, ramp[3])
        pixel.paint(img, (facing(hand, 1, 0) | facing(hand, 0, 1)) & inside, ramp[1])
        for k in (17, 21, 25):
            pixel.paint(img, f.stroke((64 + side * k, 43 + (25 - k) * 0.3), (64 + side * (k - 3), 47)) & hand, ramp[1])
        along = (((xx + 0.5 - 64) * side - 36) * 11 + (yy + 0.5 - 43) * 19) / 22
        for low, high, tone in ((8, 13, CYAN[1] if side < 0 else FERN[1]), (9, 12, CYAN[3] if side < 0 else FERN[3])):
            pixel.paint(img, arm & inside & (along > low) & (along < high), tone)
        pixel.paint(img, arm & inside & (along > 10) & (along < 11) & ((xx + yy) % 3 == 0), AMBER[3])
    # The line between them: signs that nobody else has read out loud for a long time.
    for i in range(8):
        pixel.grid(img, 63, 6 + i * 5, LETTERS[i], {"k": CYAN[3] if lit else CYAN[1]})
    if not lit:  # dust, and paint that has gone pale: tones that are nearly the same become one
        kept: list[np.ndarray] = []
        for shade in np.unique(img[inside], axis=0):
            pale = np.array(pixel.rgb(mix("#%02x%02x%02x" % tuple(int(v) for v in shade[:3]), "#7c7a6c", 0.48)))
            near = [k for k in kept if np.abs(k - pale).sum() < 34]
            if not near:
                kept.append(pale)
            tone = near[0] if near else pale
            pixel.paint(img, inside & (img == shade).all(axis=2), "#%02x%02x%02x" % tuple(int(v) for v in tone))
    # The frame.
    for x0, y0, fw, fh in ((0, 0, w, 4), (0, 60, w, 4), (0, 0, 4, h), (124, 0, 4, h)):
        block(img, x0, y0, fw, fh, STONE)
    for x in range(10, w, 14):
        pixel.rect(img, x, 1, 1, 2, STONE[0])
        pixel.rect(img, x + 5, 61, 1, 2, STONE[0])
    if lit:
        for x in range(5, w - 6, 8):
            pixel.put(img, x, 2, AMBER[3])
            pixel.put(img, x, 62, AMBER[3])
    out = done(img)
    moss(out, 2, 1, "cddcdcd\nbccbccb\n.b.bb..\n.b..b..")
    moss(out, 114, 1, "ddcddcdc\nbccbbccb\n.b...bcb\n......b.")
    return out


def save_font(frame: int) -> np.ndarray:
    """A bowl of clear water with a light at the bottom: a good place to rest."""
    f = Rig(32, 32)
    img = pixel.new(32, 32)
    block(img, 12, 18, 8, 9, STONE)
    foot = ellipse(img, 16, 28, 10, 3) | ellipse(img, 16, 27, 10, 3)
    pixel.paint(img, foot, STONE[1])
    pixel.paint(img, ellipse(img, 16, 26.4, 10, 3), STONE[3])
    bowl = (ellipse(img, 16, 13, 14, 10) & (coords(img)[0] > 12)) | ellipse(img, 16, 12, 14, 5)
    shaded(img, bowl, STONE)
    pixel.paint(img, ellipse(img, 16, 12, 14, 5), STONE[3])
    pixel.paint(img, ellipse(img, 16, 12.4, 12, 4), WATER[1])
    pixel.paint(img, ellipse(img, 16, 12.8, 11.4, 3.4), WATER[3])
    pixel.paint(img, ellipse(img, 16, 12.8, 5 + frame % 2, 2), AMBER[3])
    pixel.paint(img, ellipse(img, 16, 12.8, 2.4, 1), AMBER[4])
    pixel.grid(img, 9, 17, "bb..bb..bb..bb\n..bb..bb..bb..", {"b": STONE[1]})
    out = shadow(done(img), 17, 29.4, 12, 2)
    for i, (x, y) in enumerate(((10, 8), (16, 6), (21, 8))):
        k = (frame + i) % 4
        pixel.put(out, x, y - k, AMBER[3] if k < 3 else AMBER[2])
    moss(out, 3, 9, "cd\nbc\n.b\n.b")
    return out


# The gardener --------------------------------------------------------------------------------------

def watering_can() -> np.ndarray:
    """A watering can of stone and copper. It would hold three of Kate."""
    f = Rig(48, 32)
    v = "verdigris"
    layers = [f.limb([(9, 20), (3, 12), (7, 4), (17, 6)], [3.4, 3.4, 3.4, 3.4], v), f.limb([(30, 22), (38, 14), (43, 7)], [6, 4.6, 4], v), f.limb([(41, 6), (46, 9)], [6, 6], v)]
    img = pixel.new(48, 32)
    drum = np.zeros((32, 48), bool)
    for y in range(12, 28):
        drum |= ellipse(img, 20, y, 12, 3.4)
    shaded(img, drum, RAMP[v])
    pixel.paint(img, ellipse(img, 20, 11, 12, 3.4), RAMP[v][0])
    pixel.paint(img, ellipse(img, 20, 10.6, 12, 3.4) & ~ellipse(img, 20, 11.4, 10, 2.4), RAMP[v][3])
    pixel.paint(img, drum & (coords(img)[0] == 20), RAMP[v][1])
    layers.append(f.layer(img))
    out = pixel.stack(layers, LINE)
    pixel.grid(out, 15, 16, "......kk\n...kkkkk\n..kkk.k.\n.kk.kkk.\n.k.kkk..\nk.kk....", {"k": RAMP[v][4]})
    moss(out, 14, 5, "G..G.G\n.FGF.F\nfFfFfF")
    moss(out, 8, 27, "c.dc.c\nbccbcc")
    return shadow(out, 22, 30, 15, 2)


def leaf_hat() -> np.ndarray:
    """A sunhat woven from leaves, wide enough to sleep under. A spare one."""
    img = tiles(2, 1)
    straw = RAMP["thatch"]
    brim = ellipse(img, 16, 10.4, 15, 5)
    shaded(img, brim, straw)
    yy, xx = coords(img)
    pixel.paint(img, brim & ((xx + yy * 2) % 5 == 0), straw[1])
    crown = ellipse(img, 16, 7, 7.4, 6) & (yy < 10)
    shaded(img, crown, straw)
    pixel.paint(img, crown & ((xx - yy) % 4 == 0), straw[1])
    pixel.paint(img, crown & (yy > 7), FERN[2])
    moss(img, 21, 4, ".GG\nGFf\nFf.")
    return shadow(done(img), 17, 14.4, 14, 1.6)


def rake() -> np.ndarray:
    img = tiles(1, 3)
    pixel.rect(img, 7, 12, 2, 34, BARK[3])
    pixel.rect(img, 8, 12, 1, 34, BARK[1])
    pixel.rect(img, 2, 10, 12, 3, RAMP["verdigris"][2])
    for x in range(2, 14, 3):
        pixel.rect(img, x, 4, 2, 7, RAMP["verdigris"][3])
    out = done(img)
    moss(out, 6, 24, "G.\nFG\n.f")
    return out
