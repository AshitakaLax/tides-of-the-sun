"""The houses of Driftlight: boats that stopped traveling, with sails for roofs and paper for windows.

Every function gives a `Yard`: `picture` is the house by day, `glow` what shines in it at night. Paper windows glow
from edge to edge, only their bars stay dark. `drained` is a house on a raft that the Static has reached.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
import steady
from houses import blend
from make_tiles_gullrest import tint
from shipwright import RAMP, Yard, chance, ground_shadow

PAPER, GOLD, PINK, YELLOW, WOOD, DRIFT, HEMP, STATIC = (RAMP[n] for n in (
    "paper_gold", "star_lantern", "star_sail_pink", "star_sail_yellow", "raft_brown", "star_driftwood", "canvas", "static"))
SHAPES = {"l": ".##.\n####\n####\n####\n.##.", "b": ".#.\n.#.\n###\n###\n###", "c": "#..#....\n####...#\n####..##\n.######.\n.######.\n.######."}
RING = ".2332.\n2....1\n3....2\n3....2\n2....1\n.1221."


# Parts ---------------------------------------------------------------------------------------------

def paper(f: Yard, x: int, y: int, w: int, h: int, across: int, down: int, frame: str = "raft_brown", shadows: str = "") -> np.ndarray:
    """A window of paper in a wooden frame, with `across` times `down` panes. `shadows` tells what stands or hangs
    behind it: l a lantern, b a bottle, c a cat."""
    img = pixel.new(f.w, f.h)
    r = RAMP[frame]
    pixel.rect(img, x, y, w, h, r[2])
    pixel.rect(img, x, y, w, 1, r[4])
    pixel.rect(img, x, y, 1, h, r[3])
    pixel.rect(img, x + w - 1, y, 1, h, r[1])
    pixel.rect(img, x, y + h - 1, w, 1, r[1])
    px, py, pw, ph = x + 2, y + 2, w - 4, h - 4
    inside = f.box(px, py, pw, ph)
    bar = np.zeros_like(inside)
    for i in range(1, across):
        bar |= f.xx == px + round(i * pw / across)
    for i in range(1, down):
        bar |= f.yy == py + round(i * ph / down)
    v = (f.yy - py + 0.5) / ph
    pixel.paint(img, inside, PAPER[2])
    pixel.paint(img, inside & (v > 0.45), blend(PAPER[2], PAPER[3], 0.6))
    pixel.paint(img, inside & (f.yy == py), PAPER[1])
    pixel.paint(img, inside & (chance(f.xx // 3, f.yy, 12) < 16), PAPER[3])
    side = np.abs((f.xx - px + 0.5) / pw - 0.5) * 2
    dim = side ** 2 * 0.55 + (1 - v) * 0.75
    for low, shade in ((-1.0, GOLD[4]), (0.26, GOLD[3]), (0.55, blend(GOLD[3], GOLD[2], 0.6)), (0.82, GOLD[2]), (1.12, blend(GOLD[2], GOLD[1], 0.55))):
        pixel.paint(f.glow, inside & (dim >= low), shade)
    for i, ch in enumerate(shadows):
        if ch not in SHAPES:
            continue
        rows = SHAPES[ch].split("\n")
        left = px + round((i + 0.5) * pw / len(shadows)) - len(rows[0]) // 2
        top = py + 3 + (i * 3) % 4 if ch == "l" else py + ph - len(rows)
        for j, row in enumerate(rows):
            for k, dot in enumerate(row):
                if dot == "#" and inside[top + j, left + k]:
                    pixel.put(f.glow, left + k, top + j, blend(GOLD[2], GOLD[1], 0.75))
                    pixel.put(img, left + k, top + j, blend(PAPER[2], PAPER[1], 0.45))
        if ch == "l":
            for j in range(py, top):
                pixel.put(f.glow, left + 2, j, GOLD[1])
    pixel.paint(img, inside & bar, r[1])
    f.glow[inside & bar] = 0
    return f.layer(img)


def sail_roof(f: Yard, top: tuple[float, float, float], low: tuple[float, float, float], panels: int, ramps: tuple[str, ...] = ("star_sail_pink",),
              sag: float = 3.0, seed: int = 0, cords: bool = True) -> np.ndarray:
    """An old sail as a roof. `top` and `low` are the left end, the right end and the height of an edge. Each breadth
    of cloth hangs a little between its seams."""
    (tx0, tx1, ty), (lx0, lx1, ly) = top, low
    v = (f.yy + 0.5 - ty) / (ly - ty)
    s = v.clip(0, 1)
    left, right = tx0 + (lx0 - tx0) * s, tx1 + (lx1 - tx1) * s
    u = (f.xx + 0.5 - left) / (right - left)
    n = np.floor(u * panels).astype(int)
    q = u * panels - n
    mask = (u >= 0) & (u < 1) & (v >= 0) & (f.yy + 0.5 < ly + sag * 4 * q * (1 - q))
    wide = (right - left) / panels
    img = pixel.new(f.w, f.h)
    value = 0.72 - q * 0.62 - v * 0.42 + (chance(n, f.xx * 0, seed) / 255 - 0.5) * 0.3 + (chance(f.xx // 3, f.yy // 2, seed + 1) / 255 - 0.5) * 0.09
    value = value + 0.1 * steady.sin(f.yy * 0.42 + n * 1.7)
    for i, name in enumerate(ramps):
        r = RAMP[name]
        here = mask & (n % len(ramps) == i)
        for at, shade in ((-9.0, r[1]), (-0.02, blend(r[2], r[1], 0.5)), (0.16, r[2]), (0.38, blend(r[2], r[3], 0.55)), (0.55, r[3]), (0.78, r[4])):
            pixel.paint(img, here & (value >= at), shade)
        seam = here & (q * wide < 1) & (n > 0)
        pixel.paint(img, seam, r[1])
        pixel.paint(img, seam & (f.yy % 3 == 0), r[0])
        pixel.paint(img, here & (q * wide >= 1) & (q * wide < 2) & (n > 0) & (f.yy % 3 == 0), r[4])
        pixel.paint(img, here & ~pixel.shift(mask, 0, -2), r[2])
        pixel.paint(img, here & ~pixel.shift(mask, 0, -1), r[1])
        pixel.paint(img, here & ~pixel.shift(mask, 0, 1), r[4])
    if cords:  # the short lines with which a sail is made smaller
        line = np.floor(v * (ly - ty)).astype(int) == round((ly - ty) * 0.55)
        spot = mask & line & (np.abs(q - 0.5) * wide < 0.5)
        for d in range(4):
            pixel.paint(img, pixel.shift(spot, 0, d) & mask, HEMP[2] if d else HEMP[0])
    k = seed % max(panels - 1, 1)  # one patch in another color
    patch = mask & (n == k) & (np.abs(q - 0.55) * wide < 4) & (np.abs(v - 0.34) * (ly - ty) < 3)
    other = PINK if "yellow" in ramps[k % len(ramps)] else YELLOW
    pixel.paint(img, patch, other[2])
    pixel.paint(img, patch & ~pixel.shift(patch, 1, 1), other[3])
    pixel.paint(img, patch & ~pixel.shift(patch, -1, -1) & ((f.xx + f.yy) % 2 == 0), other[1])
    return f.layer(img)


def ridge(f: Yard, x0: float, x1: float, y: float, thick: float = 3) -> np.ndarray:
    return f.limb([(x0, y), (x1, y)], [thick, thick], "star_driftwood")


def post(f: Yard, x: float, top: float, low: float, thick: float = 3) -> np.ndarray:
    return f.limb([(x, low), (x, top)], [thick + 0.4, thick], "star_driftwood")


def doorway(f: Yard, x: int, y: int, leaf: str, h: int = 24, w: int = 16) -> np.ndarray:
    """An open door with a light behind it."""
    deep = h - 5
    for k in range(deep):
        shade = GOLD[3] if k > deep * 0.5 else GOLD[2] if k > deep * 0.22 else blend(GOLD[2], GOLD[1], 0.6)
        pixel.rect(f.glow, x + 6, y + 5 + k, w - 9, 1, shade)
    return f.open_door(x, y, leaf, h, w, "raft_brown")


def shut(f: Yard, x: int, y: int, leaf: str, h: int = 22, w: int = 14) -> np.ndarray:
    """A shut door with a paper pane in its upper half."""
    return f.merge([f.shut_door(x, y, leaf, h, w, "raft_brown"), paper(f, x + 2, y + 3, w - 4, 8, 2, 1)])


def chime(f: Yard, x: int, y: int) -> np.ndarray:
    """A wind chime of net weights under an eave."""
    img = pixel.new(f.w, f.h)
    pixel.rect(img, x - 3, y, 7, 1, DRIFT[1])
    for i, (dx, low) in enumerate(((-3, 5), (-1, 7), (1, 6), (3, 4))):
        pixel.rect(img, x + dx, y + 1, 1, low - 2, HEMP[1])
        pixel.rect(img, x + dx, y + low - 1, 1, 2, RAMP["iron"][3 if i % 2 else 2])
    return img


def rail(f: Yard, x0: int, x1: int, y: int, gap: int = 12) -> np.ndarray:
    """A rope rail on short posts."""
    img = pixel.new(f.w, f.h)
    for x in range(x0, x1 - 1):
        k = (x - x0) % gap / gap
        pixel.put(img, x, y - 5 + round(8 * k * (1 - k)), HEMP[3] if x % 3 else HEMP[1])
    for x in range(x0, x1 + 1, gap):
        pixel.rect(img, x, y - 7, 2, 8, DRIFT[2])
        pixel.rect(img, x, y - 7, 1, 8, DRIFT[3])
        pixel.rect(img, x, y - 7, 2, 1, DRIFT[4])
    return f.layer(img)


def bunting(f: Yard, points: list[tuple[int, int, str]]) -> np.ndarray:
    """Sheets of colored paper that dry on a line."""
    img = pixel.new(f.w, f.h)
    for x, y, color in points:
        p = RAMP["paper_" + color]
        pixel.rect(img, x, y, 6, 8, p[2])
        pixel.rect(img, x, y, 1, 8, p[3])
        pixel.rect(img, x, y + 7, 6, 1, p[1])
        pixel.put(img, x + 1, y, WOOD[1])
        pixel.put(img, x + 4, y, WOOD[1])
    return f.layer(img)


def stove(f: Yard, x: int, y: int, h: int) -> list[np.ndarray]:
    hat = f.grid(".4444444.\n321111110\n.2222221.", palette.keys(**{"01234": "rusty"}), x - 4, y)
    return [f.limb([(x, y + h), (x, y + 3)], [4, 4], "rusty", dark=2), hat]


def ring(f: Yard, x: int, y: int) -> np.ndarray:
    return f.grid(RING, palette.keys(**{"0123": "star_sail_pink"}), x, y)


# The order in which the pixels of a 4x4 square light up, so that light can fade without a blur.
ORDER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])


def by_lamplight(img: np.ndarray, tint_: tuple[float, float, float] = (0.80, 0.62, 0.52)) -> np.ndarray:
    """A picture in warm light, in few colors."""
    out = img.copy()
    out[..., :3] = np.minimum(255, np.round(img[..., :3] * np.array(tint_) / 12) * 12).astype(np.uint8)
    return out


def spill(f: Yard, reach: int = 9) -> None:
    """What shines in a house also falls on the wall around it: boards, frames and the lower side of the roof."""
    lit = f.glow[..., 3] > 0
    house = (f.picture[..., 3] == 255) & ~lit
    near = np.full(lit.shape, 99)
    grown = lit
    for k in range(reach):
        more = grown.copy()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if k % 2 else ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)):
            more |= pixel.shift(grown, dx, dy)
        near[more & ~grown] = k
        grown = more
    rank = (ORDER[f.yy % 4, f.xx % 4] + 0.5) / 16
    strong = 1 - near / reach
    warm, dusk = by_lamplight(f.picture), by_lamplight(f.picture, (0.58, 0.52, 0.62))
    for part, pic in ((house & (strong * 1.5 > rank), dusk), (house & ((strong - 0.42) * 1.9 > rank), warm)):
        f.glow[part] = pic[part]


def drained(img: np.ndarray) -> np.ndarray:
    """All color gone, and a little of the light: what the Static leaves of a house."""
    out = img.copy()
    light = img[..., 0] * 0.3 + img[..., 1] * 0.55 + img[..., 2] * 0.15
    solid = img[..., 3] == 255
    night = "#2c2d3a"
    steps = ((0, night), (62, blend(night, STATIC[0], 0.6)), (92, STATIC[0]), (118, blend(STATIC[0], STATIC[1], 0.6)), (140, STATIC[1]),
             (160, blend(STATIC[1], STATIC[2], 0.6)), (184, STATIC[2]), (208, blend(STATIC[2], STATIC[3], 0.6)), (232, STATIC[3]))
    for low, shade in steps:
        pixel.paint(out, solid & (light >= low), shade)
    return out


# The three large ones ------------------------------------------------------------------------------

def great_lantern(f: Yard, cx: float, cy: float) -> np.ndarray:
    """The largest lantern of the village, on the roof of the house where all others are made."""
    img = pixel.new(f.w, f.h)
    far = ((f.xx + 0.5 - cx) / 21) ** 2 + ((f.yy + 0.5 - cy) / 17.5) ** 2
    body = (far <= 1) & (np.abs(f.yy - cy) < 16)
    rib = body & ((f.yy - 15) % 5 == 0)
    pixel.paint(img, body, PAPER[2])
    pixel.paint(img, body & (f.xx + (f.yy - cy) // 3 < cx - 5), PAPER[3])
    pixel.paint(img, body & (f.xx - (f.yy - cy) // 4 > cx + 12), blend(PAPER[2], PAPER[1], 0.6))
    pixel.paint(img, rib, PAPER[1])
    for reach, shade in ((1.1, GOLD[1]), (0.88, blend(GOLD[2], GOLD[1], 0.35)), (0.72, GOLD[2]), (0.52, GOLD[3]), (0.26, GOLD[4])):
        pixel.paint(f.glow, body & (far < reach), shade)
    pixel.paint(f.glow, rib & (far > 0.2), blend(GOLD[2], GOLD[1], 0.45))
    return f.layer(img)


def lantern_house() -> Yard:
    """The Lantern House: three storeys on two barges, and on top the largest lantern of the village."""
    f = Yard(12, 13)
    cap = [f.cloth([(96, 1), (128, 11), (126, 14), (66, 14), (64, 11)], "star_sail_pink", [((96, 1), (84, 13)), ((96, 1), (108, 13))], [((94, 3), (76, 12))]),
           f.limb([(96, 4), (96, 0)], [2.4, 2.4], "wood"), f.limb([(84, 14), (108, 14)], [2.4, 2.4], "raft_brown"), f.limb([(84, 46.6), (108, 46.6)], [2.4, 2.4], "raft_brown")]
    upper = f.planks([(38, 70), (154, 70), (154, 116), (38, 116)], "star_driftwood", 6, 5)
    lower = f.planks([(12, 134), (180, 134), (180, 184), (12, 184)], "raft_brown", 7, 6)
    barge = f.hull_side([(2, 178), (24, 181), (96, 182), (168, 181), (190, 178)], [(12, 200), (40, 204), (96, 205), (152, 204), (180, 200)], 4, "star_driftwood", 21)
    tint(barge, (f.yy > 184) & (f.yy < 192), "star_sail_yellow", 200)
    sheets = [(50, 114, "pink"), (58, 115, "blue"), (66, 116, "gold"), (118, 116, "green"), (126, 115, "violet"), (134, 114, "pink")]
    layers = [great_lantern(f, 96, 30), post(f, 70, 9, 58), post(f, 122, 9, 58), *cap,
              upper, paper(f, 44, 80, 104, 27, 8, 2, shadows="l.l.l.ll"),
              sail_roof(f, (66, 126, 50), (26, 166, 74), 7, ("star_sail_yellow",), 3, 3), ridge(f, 65, 127, 50.5),
              lower, paper(f, 19, 146, 52, 32, 4, 2, shadows="l.ll."), paper(f, 121, 146, 52, 32, 4, 2, shadows="ll..c"), barge,
              f.beam([(1, 179), (24, 182), (96, 183), (168, 182), (191, 179)], 3, "bleached"),
              doorway(f, 82, 154, "paint_teal", 44, 28), f.steps(82, 198, 28, "star_driftwood"),
              sail_roof(f, (34, 158, 116), (3, 189, 138), 9, ("star_sail_pink",), 3, 6), ridge(f, 33, 159, 116.5),
              rail(f, 32, 160, 117, 16), bunting(f, sheets),
              post(f, 14, 142, 200), post(f, 178, 142, 200), chime(f, 30, 143), chime(f, 162, 143),
              f.pot(118, 194, "coral_pink"), f.pot(66, 194, "coral_gold"), f.barrel(24, 193)]
    f.picture = ground_shadow(f.done(layers), 98, 204, 92, 3.6)
    return f


def paddle_box(f: Yard, cx: int, cy: int, r: int) -> np.ndarray:
    """The box over a paddle wheel, with boards like an open fan."""
    img = pixel.new(f.w, f.h)
    dx, dy = f.xx + 0.5 - cx, f.yy + 0.5 - cy
    far = steady.hypot(dx, dy)
    box = (far <= r) & (f.yy < cy)
    turn = steady.arctan2(-dy, dx) / 0.349
    for k in range(9):
        ramp = (PINK, YELLOW)[k % 2]
        pixel.paint(img, box & (np.floor(turn) == k), blend(ramp[2], ramp[3], 0.45 if k > 4 else 0.0))
    pixel.paint(img, box & (turn % 1 < 0.10), PINK[1])
    for inner, shade in ((r - 3, DRIFT[3]), (r - 1.2, DRIFT[4])):
        pixel.paint(img, box & (far > inner), shade)
    pixel.paint(img, box & (far > r - 3) & (dx > 6), DRIFT[2])
    pixel.paint(img, box & (far < 6), DRIFT[3])
    pixel.paint(img, box & (far < 4), RAMP["brass"][2])
    pixel.paint(img, box & (f.yy == cy - 1), DRIFT[1])
    return f.layer(img)


def easy_mooring() -> Yard:
    """The Easy Mooring: a paddle ferry that made her last crossing and stayed for supper."""
    f = Yard(11, 8)
    hull = f.hull_side([(2, 84), (22, 90), (88, 92), (150, 90), (173, 82)], [(10, 118), (40, 124), (88, 125), (140, 124), (168, 117)], 6, "star_driftwood", 31)
    tint(hull, (f.yy > 95) & (f.yy < 104), "star_sail_yellow", 206)
    funnel = [f.limb([(112, 42), (112, 9)], [15, 13], "star_driftwood", lit=2, dark=3), f.layer(f.tone(f.box(105, 14, 14, 7), PINK, 2, 3)),
              f.limb([(103.5, 7), (120.5, 7)], [4, 4], "bleached")]
    sign = pixel.new(f.w, f.h)  # a moon that sleeps in a ring of rope
    pixel.paint(sign, pixel.disc(f.w, f.h, 87, 65.5, 7.5) & ~pixel.disc(f.w, f.h, 87, 65.5, 6.4), HEMP[3])
    pixel.paint(sign, pixel.disc(f.w, f.h, 87, 65.5, 6) & ~pixel.disc(f.w, f.h, 89.6, 64, 5), YELLOW[3])
    windows = [paper(f, x, 60, 15, 18, 2, 2, shadows=s) for x, s in ((26, "."), (46, "b."), (106, "."), (125, "c"), (142, "."))]
    f.picture = ground_shadow(f.done(funnel + [
        f.planks([(34, 20), (74, 20), (74, 40), (34, 40)], "raft_brown", 4, 5), paper(f, 37, 24, 34, 13, 5, 1),
        sail_roof(f, (38, 70, 9), (26, 82, 21), 4, ("star_sail_yellow",), 2, 2, False), ridge(f, 37, 71, 9.5),
        f.clapboard([(20, 50), (160, 50), (160, 91), (20, 91)], "limewash", 5, False), *windows,
        sail_roof(f, (28, 150, 36), (10, 168, 53), 8, ("star_sail_pink", "star_sail_yellow"), 2.4, 4), ridge(f, 27, 151, 36.5),
        hull, f.beam([(1, 85), (22, 91), (88, 93), (150, 91), (174, 83)], 3.4, "bleached"), paddle_box(f, 130, 110, 25),
        f.patch(74, 57, 26, 17, "raft_brown"), sign, doorway(f, 42, 92, "coral_pink", 30, 18), f.steps(42, 122, 18, "star_driftwood"),
        f.porthole(26, 111, 4.4, "brass"), f.porthole(74, 111, 4.4, "brass"), f.porthole(92, 111, 4.4, "brass"), ring(f, 64, 80),
        post(f, 168, 100, 125, 3.6), f.rope((162, 90), (168, 104), 3), chime(f, 16, 55), chime(f, 163, 55),
        f.pot(30, 118, "coral_pink"), f.barrel(62, 117)]), 90, 124.6, 84, 3.2)
    return f


def great_sail(f: Yard, cx: int, peak: int, eave: int) -> np.ndarray:
    """One sail over two shops, hung from a mast in the middle."""
    img = pixel.new(f.w, f.h)
    v = (f.yy + 0.5 - peak) / (eave - peak)
    reach = 7 + 77 * steady.power(v.clip(0.0001, 1), 0.82)
    side = (f.xx + 0.5 - cx) / reach
    n = np.floor((side + 1) * 6).astype(int)
    q = (side + 1) * 6 - n
    mask = (np.abs(side) <= 1) & (v >= 0) & (f.yy + 0.5 < eave + 4 * q * (1 - q) * 4 - 4 * np.abs(side))
    value = 0.62 - (side + 1) * 0.24 - q * 0.4 + 0.10 * steady.sin(f.yy * 0.21 + n * 2.1) - v * 0.1 + (chance(f.xx // 3, f.yy // 2, 9) / 255 - 0.5) * 0.08
    for k in range(12):
        r = PINK if k in (2, 3, 8, 9) else YELLOW
        here = mask & (n == k)
        for low, shade in ((-9.0, r[1]), (-0.12, blend(r[2], r[1], 0.5)), (0.02, r[2]), (0.2, blend(r[2], r[3], 0.55)), (0.36, r[3]), (0.52, r[4])):
            pixel.paint(img, here & (value >= low), shade)
        seam = here & (q * reach / 6 < 1) & (k > 0)
        pixel.paint(img, seam, r[1])
        pixel.paint(img, seam & (f.yy % 3 == 0), r[0])
    for at in (0.42, 0.7):
        spot = mask & (np.floor(v * (eave - peak)) == round(at * (eave - peak))) & (np.abs(q - 0.5) * reach / 6 < 0.5)
        for d in range(4):
            pixel.paint(img, pixel.shift(spot, 0, d) & mask, HEMP[2] if d else HEMP[0])
    pixel.paint(img, mask & ~pixel.shift(mask, 0, -2), HEMP[2])
    pixel.paint(img, mask & ~pixel.shift(mask, 0, -1), HEMP[1])
    return f.layer(img)


def tide_market() -> Yard:
    """Tide Market: two shops under one sail. The sail is from a ship nobody here has seen."""
    f = Yard(11, 9)
    back, shelf, tops, fruit = (pixel.new(f.w, f.h) for _ in range(4))
    room = f.box(14, 82, 148, 50)
    pixel.paint(back, room, WOOD[0])
    pixel.paint(back, room & (f.xx % 7 < 5), blend(WOOD[0], WOOD[1], 0.4))
    pixel.paint(back, room & (f.yy > 122), blend(WOOD[1], WOOD[2], 0.4))
    goods = ("coral_pink", "signal", "paint_teal", "coral_gold", "star_violet", "leaf")
    for x0, x1 in ((18, 70), (106, 158)):
        pixel.rect(shelf, x0, 101, x1 - x0, 1, WOOD[3])
        pixel.rect(shelf, x0, 102, x1 - x0, 1, WOOD[1])
        for i, x in enumerate(range(x0 + 2, x1 - 6, 8)):
            c = RAMP[goods[(i * 5 + x0) % 6]]
            tall = 5 + (i * 3) % 4
            pixel.rect(shelf, x, 101 - tall, 5, tall, c[2])
            pixel.rect(shelf, x, 101 - tall, 1, tall, c[3])
            pixel.rect(shelf, x + 1, 100 - tall, 3, 1, c[1])
        # Lamplight under the sail: what stands on the shelves is dark against it.
        area = f.box(x0 - 1, 91, x1 - x0 + 2, 21) & ~(shelf[..., 3] > 0)
        far = np.abs((f.xx - x0) / (x1 - x0) - 0.5) * 2
        for low, shade in ((0.0, GOLD[2]), (0.4, blend(GOLD[2], GOLD[1], 0.5)), (0.72, GOLD[1]), (0.92, GOLD[0])):
            pixel.paint(f.glow, area & (far >= low), shade)
    for x in (12, 102):
        pixel.rect(tops, x, 112, 62, 1, DRIFT[4])
        pixel.rect(tops, x, 113, 62, 2, DRIFT[3])
        pixel.rect(tops, x, 115, 62, 1, DRIFT[1])
    c = RAMP["coral_gold"]
    for i in range(14):  # mangos in two rows
        x, y = 17 + i % 7 * 7 + i // 7 * 3, 108 - i // 7 * 3
        pixel.rect(fruit, x, y, 5, 4, c[2])
        pixel.rect(fruit, x, y, 3, 1, c[3])
        pixel.rect(fruit, x + 1, y + 3, 4, 1, c[1])
    f.glow[fruit[..., 3] > 0] = 0
    shell = "...333...\n.3322211.\n332212211\n322121211\n221212111\n.2211111.\n...111..."  # armor worked in shell
    shells = [f.grid(shell, palette.keys(**{"0123": ramp}), x, 105) for x, ramp in ((110, "pearl_shell"), (127, "star_coral"), (144, "pearl_shell"))]
    for one in shells:
        f.glow[one[..., 3] > 0] = 0
    door = doorway(f, 78, 100, "star_sail_yellow", 34, 20)
    fish = f.grid("...3333.....\n.33222223..3\n3222222223.3\n222222222233\n.22222222..2\n...2222.....", palette.keys(**{"0123": "star_shallow"}), 96, 46, False)
    f.picture = ground_shadow(f.done([
        f.layer(back), shelf, door, f.layer(fruit), *shells,
        f.planks([(14, 115), (72, 115), (72, 136), (14, 136)], "star_driftwood", 2, 6), f.planks([(104, 115), (162, 115), (162, 136), (104, 136)], "star_driftwood", 2, 6),
        f.layer(tops), f.steps(78, 134, 20, "star_driftwood"), post(f, 15, 80, 139, 3.6), post(f, 161, 80, 139, 3.6),
        great_sail(f, 88, 8, 86), fish, post(f, 88, 1, 14, 3), f.cloth([(90, 1), (102, 4), (90, 8)], "star_coral"),
        f.rope((8, 84), (2, 138), 2, thick=True), f.rope((168, 84), (174, 138), 2, thick=True), chime(f, 36, 92), chime(f, 140, 92),
        f.barrel(3, 129), f.barrel(162, 130)]), 90, 141, 82, 2.6)
    return f


# Homes ---------------------------------------------------------------------------------------------

def home_keel() -> Yard:
    """A boat with her keel up, painted pink where the sea used to reach."""
    f = Yard(6, 6)
    hull = f.hull_side([(4, 52), (11, 34), (28, 23), (50, 20), (72, 25), (86, 36), (92, 52)], [(2, 58), (20, 54), (48, 52), (76, 54), (94, 58)], 7, "bleached", 41)
    tint(hull, f.yy > 41, "star_sail_pink", 226)
    f.picture = ground_shadow(f.done(stove(f, 68, 6, 20) + [
        f.planks([(12, 50), (84, 50), (84, 86), (12, 86)], "star_driftwood", 8, 5), hull,
        f.beam([(3, 55), (11, 33), (28, 22), (50, 19), (72, 24), (86, 35), (93, 55)], 3, "tarred_rope"), f.beam([(1, 58), (20, 54.6), (48, 52.6), (76, 54.6), (95, 58)], 3.2, "bleached"),
        f.stilts(9, 87, 86, [12, 80], "star_driftwood"), paper(f, 17, 62, 18, 17, 2, 2), paper(f, 62, 62, 18, 17, 2, 2, shadows="b"),
        shut(f, 41, 62, "paint_teal", 25), f.steps(40, 87, 16, "star_driftwood"), f.porthole(47, 37, 4.4, "brass"), chime(f, 12, 60), f.pot(26, 85, "coral_gold")]), 50, 93, 44, 2.6)
    return f


def home_sail() -> Yard:
    """Board walls under a steep yellow sail."""
    f = Yard(6, 6)
    f.picture = ground_shadow(f.done(stove(f, 24, 2, 26) + [
        f.planks([(12, 50), (84, 50), (84, 87), (12, 87)], "raft_brown", 9, 5), f.stilts(9, 87, 87, [12, 80], "star_driftwood"),
        paper(f, 50, 62, 28, 18, 3, 2, shadows=".l"), shut(f, 22, 63, "star_coral", 25), f.steps(21, 88, 16, "star_driftwood"),
        sail_roof(f, (22, 74, 16), (3, 93, 54), 6, ("star_sail_yellow",), 4, 7), ridge(f, 19, 77, 16.5), post(f, 8, 57, 92, 2.6), post(f, 88, 57, 92, 2.6),
        chime(f, 46, 61), f.flower_box(51, 81, 26), f.barrel(66, 84)]), 50, 93, 44, 2.6)
    return f


def home_wheelhouse() -> Yard:
    """The wheelhouse of a tug on a room of crates: whoever lives here still steers a little."""
    f = Yard(5, 7)
    f.picture = ground_shadow(f.done(stove(f, 62, 12, 24) + [
        f.planks([(8, 66), (72, 66), (72, 103), (8, 103)], "star_driftwood", 6, 6), f.patch(12, 86, 15, 13, "bleached"),
        f.clapboard([(16, 32), (64, 32), (64, 62), (16, 62)], "limewash", 5, False), paper(f, 20, 38, 40, 16, 4, 1, shadows=".c"),
        f.beam([(5, 66), (40, 63), (75, 66)], 4, "bleached"), rail(f, 8, 70, 64, 10),
        sail_roof(f, (24, 56, 16), (9, 71, 33), 5, ("star_sail_pink",), 3, 2, False), ridge(f, 23, 57, 16.5), post(f, 40, 6, 18, 2), f.cloth([(41, 6), (51, 8), (41, 12)], "star_sail_yellow"),
        f.stilts(5, 75, 103, [8, 68], "star_driftwood"), shut(f, 33, 79, "signal", 25), paper(f, 52, 78, 16, 16, 2, 2), f.steps(32, 104, 16, "star_driftwood"),
        ring(f, 15, 74), f.pot(20, 101, "coral_pink")]), 42, 109, 36, 2.6)
    return f


def home_barge() -> Yard:
    """A long low houseboat with a striped awning."""
    f = Yard(7, 6)
    hull = f.hull_side([(2, 70), (18, 73), (56, 74), (94, 73), (109, 69)], [(8, 90), (28, 93), (56, 94), (84, 93), (104, 89)], 4, "star_driftwood", 51)
    tint(hull, (f.yy > 78) & (f.yy < 85), "paint_teal", 214)
    f.picture = ground_shadow(f.done(stove(f, 88, 10, 26) + [
        f.clapboard([(13, 46), (98, 46), (98, 74), (13, 74)], "star_driftwood", 7, False), paper(f, 18, 54, 26, 17, 3, 2, shadows="l"), paper(f, 70, 54, 24, 17, 3, 2, shadows="b."),
        hull, f.beam([(1, 71), (18, 74), (56, 75), (94, 74), (110, 70)], 3, "bleached"), shut(f, 50, 60, "star_sail_yellow", 30), f.steps(49, 90, 16, "star_driftwood"),
        sail_roof(f, (22, 90, 27), (5, 107, 49), 7, ("star_sail_pink", "star_sail_yellow"), 3, 5), ridge(f, 20, 92, 27.5), post(f, 9, 52, 92, 2.6), post(f, 103, 52, 92, 2.6),
        chime(f, 99, 56), f.pot(30, 84, "coral_pink"), f.pot(74, 84, "coral_gold")]), 58, 93.4, 50, 2.4)
    return f


def home_bow() -> Yard:
    """Half a ship on her torn end, with a hood of sailcloth over the door."""
    f = Yard(5, 7)
    hull = f.hull_end(40, 12, 102, 35, 6, "bleached", 61, 0.52)
    tint(hull, (f.yy > 74) & (f.yy < 84), "star_sail_pink", 220)
    f.picture = ground_shadow(f.done([
        f.stilts(4, 76, 101, [7, 70], "star_driftwood"), hull, f.beam([(40, 8), (40.6, 30), (40, 52)], 4, "tarred_rope"), paper(f, 30, 44, 21, 14, 3, 1),
        shut(f, 33, 77, "paint_teal", 25), paper(f, 11, 82, 14, 13, 2, 2), paper(f, 55, 82, 14, 13, 2, 2),
        sail_roof(f, (29, 51, 61), (22, 58, 73), 4, ("star_sail_yellow",), 2.4, 1, False), ridge(f, 28, 52, 61.5), f.steps(32, 102, 16, "star_driftwood"), f.barrel(8, 100)]), 42, 109, 36, 2.6)
    return f


LARGE = {"lantern_house": lantern_house, "easy_mooring": easy_mooring, "tide_market": tide_market}
HOMES = {"home_keel": home_keel, "home_sail": home_sail, "home_wheelhouse": home_wheelhouse, "home_barge": home_barge, "home_bow": home_bow}
