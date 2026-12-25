"""The Old Waterworks under High Ceiba, and the aqueduct that leaves it: wheels taller than a house, a sluice
gate with a boulder in it, and conduits that once carried sunlight. All of it is dry and half asleep, but for
one thread of cyan that has never gone out.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
import steady
from ceiba_houses import Home
from ceiba_things import cloud_foot
from ceiba_tree import foliage
from houses import LINE, RAMP, blend
from tiles import T

STONE, SLAB, WOOD, MOSS, LEAF, FERN, ROPE, ORCHID, AMBER, CLAY, IRON, CLOUD, WATER, BRASS, CYAN, BED, DAWN = (RAMP[n] for n in (
    "temple_stone", "village_slab", "village_wood", "mossy", "great_leaf", "fern", "woven", "orchid", "amber_glow", "hearth", "iron", "cloud_sea",
    "jungle_water", "brass", "cable_cyan", "dry_bed", "dawn_pink"))
DARK = "#22262a"
LINE.setdefault(pixel.rgb(DARK), DARK)
CABLE = ["#1c2f33", "#37504f", "#56716b", "#7c958a"]  # a conduit without light
for _shade in CABLE:
    LINE.setdefault(pixel.rgb(_shade), CABLE[0])


# Wheels --------------------------------------------------------------------------------------------

def _wheel(f: Home, cx: float, cy: float) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    dx, dy = f.xx + 0.5 - cx, f.yy + 0.5 - cy
    return dx, dy, steady.hypot(dx, dy), np.degrees(steady.arctan2(dy, dx))


def wood_wheel(frame: int, turning: bool) -> np.ndarray:
    """An undershot wheel of twelve buckets. Three frames turn it by one bucket. Still, it has moss on its
    shoulders and a fern that took its chance."""
    f = Home(5, 5)
    img = f.blank()
    dx, dy, far, angle = _wheel(f, 40, 40)
    turn = -frame * 10.0 if turning else -4.0
    step = (angle - turn) % 30 - 15
    off = np.abs(steady.sin(np.radians(step)) * far)
    paddle = (off < 2.6) & (far > 26) & (far < 39.5)
    pixel.paint(img, paddle, WOOD[2])
    pixel.paint(img, paddle & (step > 0), WOOD[1])
    pixel.paint(img, paddle & (far > 37.5), WOOD[3])
    spoke = ((angle - turn) % 60 - 30)
    beam = (np.abs(steady.sin(np.radians(spoke)) * far) < 2.4) & (np.abs(spoke) < 30) & (far < 31) & (far > 4)
    pixel.paint(img, beam, WOOD[2])
    pixel.paint(img, beam & (np.abs(steady.sin(np.radians(spoke)) * far) > 1.5), WOOD[1])
    pixel.paint(img, beam & (np.abs(steady.sin(np.radians(spoke)) * far) < 0.8), WOOD[3])
    for inner, outer in ((30, 35), (16, 19.5)):
        rim = (far > inner) & (far < outer)
        pixel.paint(img, rim, WOOD[2])
        pixel.paint(img, rim & (far > outer - 1.4), WOOD[1])
        pixel.paint(img, rim & (far < inner + 1.3), WOOD[3])
        pixel.paint(img, rim & (np.abs(step) > 14), WOOD[0])
        pixel.paint(img, rim & (np.abs(np.abs(step) - 12) < 1) & (far > inner + 1.4) & (far < outer - 1.6), IRON[2])
    pixel.paint(img, far < 7.5, IRON[1])
    pixel.paint(img, far < 6, IRON[2])
    pixel.paint(img, (far < 6) & (dx + dy < -2), IRON[3])
    pixel.paint(img, far < 2.2, IRON[0])
    if turning:
        for x, y in ((10, 60), (15, 67), (22, 72), (6, 52), (70, 61), (64, 68)):
            pixel.rect(img, x, y + (frame * 3 + x) % 6, 2, 2, WATER[4])
            pixel.put(img, x + 1, y + (frame * 3 + x) % 6 + 2, WATER[3])
        return pixel.outline(img, LINE)
    moss = (far > 30) & (far < 35.5) & (dy < -12) & ((f.xx * 5 + f.yy * 7) % 11 < 6)
    pixel.paint(img, moss, MOSS[1])
    pixel.paint(img, moss & (dx < 4) & ((f.xx + f.yy) % 3 == 0), MOSS[2])
    pixel.grid(img, 33, 3, "3..2..3\n.32223.\n..313..\n.2.1.2.", {"1": FERN[1], "2": FERN[2], "3": FERN[3]})
    pixel.grid(img, 58, 17, ".33.\n3223\n.12.", {"1": FERN[1], "2": FERN[2], "3": FERN[3]})
    return pixel.outline(img, LINE)


def stone_wheel(frame: int, turning: bool) -> np.ndarray:
    """A wheel of eight fitted stones around an iron axle, with scoops cut into its rim and a wave on every stone.
    Nobody knows how it was lifted in. The Keepers know, but nobody asks."""
    f = Home(5, 5)
    img = f.blank()
    dx, dy, far, angle = _wheel(f, 40, 40)
    turn = -frame * 15.0 if turning else -11.0
    step = (angle - turn) % 45 - 22.5
    scoop = (np.abs(step) < 7) & (far > 33.5)
    disc = (far < 39) & ~scoop
    light = -(dx + 1.4 * dy) / 60.0
    pixel.paint(img, disc, STONE[2])
    pixel.paint(img, disc & (light > 0.18), blend(STONE[2], STONE[3], 0.6))
    pixel.paint(img, disc & (light > 0.52), STONE[3])
    pixel.paint(img, disc & (light < -0.45), blend(STONE[2], STONE[1], 0.5))
    pixel.paint(img, (far < 39) & scoop & (far < 37), STONE[1])
    pixel.paint(img, disc & (np.abs(np.abs(step) - 22.5) * far < 45), STONE[1])
    pixel.paint(img, disc & (far > 37), STONE[1])
    pixel.paint(img, disc & (far > 36) & (far < 37.4) & (dx + dy < 0), STONE[4])
    groove = (np.abs(far - 27.5 - 2.2 * steady.sin(np.radians((angle - turn) * 24))) < 0.9) | (np.abs(far - 21.5) < 0.7) | (np.abs(far - 12) < 0.7)
    pixel.paint(img, groove & disc, STONE[1])
    leaf = (np.abs(steady.sin(np.radians(step)) * far) < 2.4 * (1 - np.clip(np.abs((far - 16.6) / 3.8), 0, 1) ** 2)) & (np.abs(step) < 22) & (far > 12.8) & (far < 20.6)
    pixel.paint(img, leaf, STONE[4])
    pixel.paint(img, far < 8, IRON[1])
    pixel.paint(img, far < 6.6, IRON[2])
    pixel.paint(img, (far < 6.6) & (dx + dy < -2), IRON[3])
    pixel.paint(img, far < 2.4, IRON[0])
    if turning:
        for x, y in ((8, 58), (14, 66), (21, 72), (71, 60), (64, 69)):
            pixel.rect(img, x, y + (frame * 3 + x) % 6, 2, 2, WATER[4])
        return pixel.outline(img, LINE)
    moss = disc & (dy < -20) & ((f.xx * 5 + f.yy * 7) % 11 < 5)
    pixel.paint(img, moss, MOSS[1])
    pixel.paint(img, moss & ((f.xx + f.yy) % 3 == 0), MOSS[2])
    for x, long_ in ((20, 14), (22, 9), (57, 18), (59, 11), (62, 15)):
        top = int(40 - (38.0 ** 2 - (x - 40) ** 2) ** 0.5)
        for k in range(long_):
            pixel.put(img, x + (k // 7) % 2, top + k, LEAF[2] if k % 4 else LEAF[3])
    return pixel.outline(img, LINE)


# The gate ---------------------------------------------------------------------------------------------------

def boulder() -> np.ndarray:
    """Smooth, round and in the way."""
    f = Home(3, 2)
    img = f.blank()
    mask = steady.hypot((f.xx + 0.5 - 23) / 19.0, (f.yy + 0.5 - 17) / 13.6) < 1
    mask |= steady.hypot((f.xx + 0.5 - 30) / 13.0, (f.yy + 0.5 - 20) / 10.6) < 1
    light = -((f.xx - 24) + 1.7 * (f.yy - 16)) / 40.0
    pixel.paint(img, mask, STONE[2])
    pixel.paint(img, mask & (light > 0.12), blend(STONE[2], STONE[3], 0.6))
    pixel.paint(img, mask & (light > 0.42), STONE[3])
    pixel.paint(img, mask & (light > 0.66), STONE[4])
    pixel.paint(img, mask & (light < -0.4), STONE[1])
    for i, (x, y) in enumerate(((27, 9), (28, 11), (30, 13), (29, 15), (31, 17), (33, 18))):
        pixel.rect(img, x, y, 1, 2, STONE[1])
    pixel.grid(img, 13, 5, "..2222..\n.2221222\n122.1112\n.11...1.", {"1": MOSS[1], "2": MOSS[2]})
    return f.done([f.layer(img)])


def sluice_gate(state: str) -> np.ndarray:
    """A frame of three huge stones with a wheel on top, and a wooden gate in it. `jammed`: it came down on a
    boulder and has rested there ever since, tilted and offended. `open`: up, with water going through."""
    f = Home(5, 5)
    img = f.blank()
    jammed = state == "jammed"
    pixel.rect(img, 16, 30, 48, 50, DARK)
    if not jammed:
        pixel.rect(img, 16, 58, 48, 22, WATER[2])
        for y in range(58, 80, 3):
            for x in range(16, 64):
                if (x * 3 + y * 5) % 13 < 5:
                    pixel.put(img, x, y, WATER[3] if y % 2 else WATER[4])
        pixel.rect(img, 16, 58, 48, 1, WATER[4])
    gate = f.blank()
    for i in range(6):
        x = 17 + i * 8
        for k in range(8):
            drop = (47 + (x + k - 17) * 0.16) if jammed else 41
            top = int(drop) - 26
            for y in range(max(top, 24), int(drop) + (12 if jammed else 0)):
                tone = WOOD[3] if k == 0 else WOOD[1] if k == 7 else WOOD[2]
                pixel.put(gate, x + k, y, tone)
            for band in ((4, 5) if jammed else (8,)):
                y = int(drop) + band
                if jammed or y < 41:
                    pixel.put(gate, x + k, y, IRON[2] if band % 2 else IRON[3])
            if jammed:
                pixel.put(gate, x + k, int(drop) + 11, WOOD[0])
    layers = [f.layer(img), f.layer(gate)]
    frame = f.blank()
    for x, light in ((3, True), (62, False)):
        pixel.rect(frame, x, 24, 15, 56, STONE[3] if light else blend(STONE[3], STONE[2], 0.5))
        pixel.rect(frame, x, 24, 2, 56, STONE[4])
        pixel.rect(frame, x + 12, 24, 3, 56, STONE[2])
        for y in (42, 61):
            pixel.rect(frame, x, y, 15, 1, STONE[1])
        pixel.rect(frame, x + 4, 48, 6, 1, STONE[1])
        pixel.grid(frame, x + 3, 50, "...11...\n..1..1..\n.1.11.1.\n1.1..1.1\n..1..1..", {"1": STONE[1]})
        pixel.rect(frame, x, 77, 15, 3, STONE[2])
    pixel.rect(frame, 0, 13, 80, 12, STONE[3])
    pixel.rect(frame, 0, 13, 80, 2, STONE[4])
    pixel.rect(frame, 0, 22, 80, 3, STONE[2])
    for x in range(8, 76, 16):
        pixel.grid(frame, x, 16, "..11....\n.1..1...\n1....111", {"1": STONE[1]})
    for x, long_ in ((5, 5), (6, 8), (7, 6), (8, 3), (52, 4), (53, 7), (54, 9), (55, 5), (70, 6), (71, 4)):
        for k in range(long_):
            pixel.put(frame, x, 25 + k, MOSS[1] if k % 3 else MOSS[2])
    layers.append(f.layer(frame))
    turn = f.blank()
    dx, dy, far, angle = _wheel(f, 40, 8)
    pixel.paint(turn, (far < 8) & (far > 5.6), BRASS[2])
    pixel.paint(turn, (far < 8) & (far > 5.6) & (dx + dy < 0), BRASS[3])
    pixel.paint(turn, (far < 6) & ((np.abs(dx) < 1) | (np.abs(dy) < 1)), BRASS[1])
    pixel.paint(turn, far < 2, BRASS[3])
    layers.append(f.layer(turn))
    out = f.done(layers)
    if jammed:
        rock = boulder()
        pixel.over(out, rock, 16, 48)
    return out


# Light that ran through stone --------------------------------------------------------------------------------------

def _glow(lit: bool) -> tuple[str, str, str]:
    return (CYAN[1], CYAN[2], CYAN[4]) if lit else (CABLE[1], CABLE[2], CABLE[3])


def conduit(shape: str, lit: bool, only: bool = False, frame: int = 0) -> np.ndarray:
    """A channel in the floor with a cable of light in it: `across` 4 tiles, `down` 1 by 4, and corners named after
    the two sides they join. `only` leaves everything out but the light."""
    w, h = {"across": (4, 1), "down": (1, 4)}.get(shape, (1, 1))
    img = pixel.new(w * T, h * T)
    yy, xx = np.mgrid[0:h * T, 0:w * T]
    x, y = xx + 0.5, yy + 0.5
    if shape == "across":
        off, along = np.abs(y - 8), xx
    elif shape == "down":
        off, along = np.abs(x - 8), yy
    else:
        cx, cy = (16 if "right" in shape else 0), (16 if "down" in shape else 0)
        off, along = np.abs(steady.hypot(x - cx, y - cy) - 8), xx + yy
    side = (off < 4.6)
    dark, mid, bright = _glow(lit)
    if not only:
        pixel.paint(img, side, SLAB[1])
        pixel.paint(img, off < 3.6, SLAB[3])
        pixel.paint(img, off < 2.6, DARK)
    core = off < 2.1
    pixel.paint(img, core, dark)
    pixel.paint(img, off < 1.1, mid)
    if lit:
        pixel.paint(img, (off < 1.1) & ((along - frame * 4) % 16 < 5), bright)
    elif not only:
        pixel.paint(img, core & (along % 16 == 7), IRON[1])
        pixel.paint(img, side & (off > 2.6) & (along % 23 < 4), MOSS[1])
    if not only:
        pixel.paint(img, (off > 2.6) & side & (along % 16 == 15), SLAB[1])
    return img


HUB = """
......3333......
....33222233....
...3222222223...
..322kkkkkk221..
..32kccccccck1..
.322kcCCCCcck11.
.32kccCwwCcck21.
.32kccCwwCcck21.
.322kcCCCCcck11.
..32kccccccck1..
..322kkkkkk221..
...2222222211...
....22111122....
......1111......
"""


def junction(state: str, frame: int = 0) -> np.ndarray:
    """A stone post with a round eye of glass, where the light once chose its way. `tangled`: vines have taken
    hold of it. They are holding on, not attacking. `clear`: they have let go."""
    f = Home(3, 3)
    img = f.blank()
    pixel.rect(img, 13, 20, 22, 26, STONE[3])
    pixel.rect(img, 13, 20, 2, 26, STONE[4])
    pixel.rect(img, 31, 20, 4, 26, STONE[2])
    pixel.rect(img, 9, 42, 30, 5, STONE[3])
    pixel.rect(img, 9, 42, 30, 1, SLAB[4])
    pixel.rect(img, 9, 46, 30, 1, STONE[1])
    pixel.grid(img, 17, 32, "...11....11..\n..1..1..1..1.\n.1....11....1\n1............", {"1": STONE[1]})
    pixel.rect(img, 13, 38, 22, 1, STONE[1])
    clear = state == "clear"
    glass = (CYAN[1], CYAN[2], CYAN[4]) if clear else (CABLE[1], CABLE[2], CABLE[3])
    hub = f.grid(HUB, {"1": STONE[1], "2": STONE[3], "3": STONE[4], "k": STONE[0], "c": glass[0], "C": glass[1], "w": glass[2]}, 16, 10)
    layers = [f.layer(img), hub]
    if not clear:
        breathe = (0, 0, 1, 1)[frame]
        for points, widths, ramp in ((((4, 46), (8, 34), (16, 27), (27, 24), (34, 14), (31, 6)), (4, 4, 3.4, 3, 2.6, 1.6), "great_leaf"),
                                     (((44, 46), (41, 34), (33, 27), (22, 21), (14, 12 + breathe), (18, 5 + breathe)), (4, 4, 3.4, 3, 2.4, 1.6), "jungle"),
                                     (((12, 46), (15, 40), (26, 37), (36, 40), (38, 46)), (3, 3, 3, 3, 3), "great_leaf")):
            layers.append(f.limb(list(points), list(widths), ramp))
        green = f.blank()
        for x, y in ((6, 32), (30, 21), (35, 11), (12, 14), (24, 35), (39, 33), (18, 3), (27, 2), (43, 40), (2, 41)):
            pixel.grid(green, x, y + breathe * (x % 2), ".33.\n3432\n.221", {"1": LEAF[1], "2": LEAF[2], "3": LEAF[3], "4": LEAF[4]})
        layers.append(f.layer(green))
    return f.done(layers, (26, 46.4, 19, 1.6))


def junction_light(frame: int) -> np.ndarray:
    """The eye of a junction when the light runs through it again."""
    img = pixel.new(3 * T, 3 * T)
    c = (CYAN[1], CYAN[2], CYAN[4])
    rows = "\n".join(r.translate(str.maketrans("123k", "....")) for r in HUB.strip("\n").split("\n"))
    pixel.grid(img, 16, 10, rows, {"c": c[0], "C": c[1], "w": c[2]})
    for x, y in ((12, 8), (34, 9), (10, 20), (37, 19), (23, 5), (17, 5), (30, 5)):
        if (x + y + frame) % 4:
            pixel.put(img, x, y, CYAN[2])
    return img


# Stone and pipes ------------------------------------------------------------------------------------------------------

def _arch(f: Home, x0: int, x1: int, spring: int, foot: int, thick: int = 6) -> tuple[np.ndarray, np.ndarray]:
    """The opening of a round arch and the ring of stones around it."""
    cx, rad = (x0 + x1) / 2, (x1 - x0) / 2
    dx = np.abs(f.xx + 0.5 - cx)
    far = steady.hypot(dx, f.yy + 0.5 - spring)
    hole = ((dx < rad) & (f.yy >= spring) & (f.yy < foot)) | ((far < rad) & (f.yy < spring))
    ring = (((dx < rad + thick) & (f.yy >= spring) & (f.yy < foot)) | ((far < rad + thick) & (f.yy < spring))) & ~hole
    return hole, ring


def _voussoirs(f: Home, img: np.ndarray, ring: np.ndarray, cx: float, spring: int) -> None:
    dx, dy = f.xx + 0.5 - cx, f.yy + 0.5 - spring
    angle = np.degrees(steady.arctan2(dy, dx)) + 180
    joint = np.where(f.yy < spring, angle % 20 < 2.4, f.yy % 7 == 0)
    pixel.paint(img, ring, STONE[3])
    pixel.paint(img, ring & (dx + dy * 0.6 > 0), blend(STONE[3], STONE[2], 0.7))
    pixel.paint(img, ring & joint, STONE[1])
    edge = ring & ~pixel.shift(ring, 0, 1) & (f.yy < spring)
    pixel.paint(img, edge, STONE[4])


def arch_out(running: bool) -> np.ndarray:
    """Where the water leaves: a great arch in the end wall, with daylight, cloud and a corner of the sky in it."""
    f = Home(5, 4)
    img = f.blank()
    hole, ring = _arch(f, 14, 66, 32, 64, 8)
    pixel.paint(img, hole, "#a9d3de")
    pixel.paint(img, hole & (f.yy > 22), "#c9e4e6")
    pixel.paint(img, hole & (f.yy > 33), DAWN[3])
    bank = f.blank()
    pixel.over(bank, cloud_foot(0), 10, 26)
    pixel.over(bank, cloud_foot(0)[:, 20:], 40, 32)
    bank[~hole] = 0
    pixel.over(img, bank)
    pixel.paint(img, hole & (f.yy > 53), CLOUD[3])
    pixel.paint(img, hole & (f.yy > 57), BED[2] if not running else WATER[2])
    if running:
        pixel.paint(img, hole & (f.yy > 57) & ((f.xx * 3 + f.yy * 7) % 11 < 4), WATER[4])
    pixel.paint(img, hole & (f.yy == 57), SLAB[4])
    _voussoirs(f, img, ring, 40, 32)
    green = f.blank()
    for x, long_ in ((22, 9), (24, 14), (27, 8), (49, 7), (52, 12), (55, 16), (57, 9)):
        top = int(32 - (26.0 ** 2 - (x - 40) ** 2) ** 0.5)
        for k in range(long_):
            pixel.put(green, x + (k // 6) % 2, top + k, LEAF[2] if k % 4 else LEAF[3])
    return pixel.outline(_merge(img, green), LINE)


def _merge(*layers: np.ndarray) -> np.ndarray:
    out = layers[0].copy()
    for layer in layers[1:]:
        pixel.over(out, layer)
    return out


def blind_arch(kind: int) -> np.ndarray:
    """A bricked arch in the back wall with something in its niche: a row of clay jars, or a shut wooden door."""
    f = Home(3, 3)
    img = f.blank()
    hole, ring = _arch(f, 9, 39, 21, 48, 5)
    pixel.paint(img, hole, blend(STONE[1], STONE[0], 0.55))
    pixel.paint(img, hole & (f.xx < 14), blend(STONE[0], STONE[1], 0.2))
    _voussoirs(f, img, ring, 24, 21)
    if kind == 0:
        layers = [f.layer(img), f.jar(12, 40), f.jar(19, 39, "temple_stone", True), f.jar(29, 39, big=True)]
    else:
        layers = [f.layer(img), f.planks([(12, 24), (36, 24), (36, 48), (12, 48)], "village_wood", 5)]
        bar = f.blank()
        for y in (29, 41):
            pixel.rect(bar, 12, y, 24, 2, IRON[2])
        pixel.rect(bar, 22, 34, 4, 5, BRASS[2])
        layers.append(f.layer(bar))
    return f.done(layers)


def inflow(running: bool) -> np.ndarray:
    """Three stone mouths in the wall, where the temple sends its water. One of them drips."""
    f = Home(5, 3)
    img = f.blank()
    pixel.rect(img, 4, 14, 72, 5, SLAB[3])
    pixel.rect(img, 4, 14, 72, 1, SLAB[4])
    pixel.rect(img, 4, 18, 72, 1, STONE[1])
    for x in (12, 32, 52):
        cx = x + 8
        far = steady.hypot(f.xx + 0.5 - cx, f.yy + 0.5 - 27)
        pixel.paint(img, far < 9, STONE[3])
        pixel.paint(img, (far < 9) & (f.xx + f.yy > cx + 31), STONE[2])
        pixel.paint(img, (far < 9) & (far > 7.8), STONE[1])
        pixel.paint(img, far < 5.4, DARK)
        if running or x == 32:
            for y in range(28, 48):
                wide = 3 if running else 1
                for k in range(-wide, wide + 1 if running else 1):
                    pixel.put(img, cx + k, y, WATER[4] if (y + k * 2) % 5 < 2 else WATER[3])
        for k in range(5):
            pixel.put(img, cx - 3 + k, 33 + k % 2, MOSS[1])
            pixel.put(img, cx - 3 + k, 34 + k % 2, MOSS[1] if k % 2 else MOSS[2])
    return pixel.outline(img, LINE)


def wall_pipes() -> np.ndarray:
    """Clay pipes on iron hooks. They climb over each other as if whoever laid them had been in a hurry, once."""
    f = Home(6, 2)
    c = [blend(shade, STONE[2], 0.42) for shade in (CLAY[0], CLAY[1], blend(CLAY[1], CLAY[2], 0.55), CLAY[2], CLAY[3])]
    img = f.blank()
    for y in (7, 19):
        for i, tone in enumerate((3, 4, 3, 2, 2, 1)):
            pixel.rect(img, 0, y + i, 96, 1, c[tone])
        for x in range(10 if y == 7 else 26, 96, 32):
            pixel.rect(img, x, y - 1, 4, 8, c[3])
            pixel.rect(img, x, y - 1, 1, 8, c[4])
            pixel.rect(img, x + 3, y - 1, 1, 8, c[1])
    for i, tone in enumerate((3, 4, 3, 2, 2, 1)):
        pixel.rect(img, 52 + i, 9, 1, 15, c[tone])
    for x in (4, 40, 84):
        pixel.rect(img, x, 4, 2, 24, IRON[2])
        pixel.rect(img, x, 4, 1, 24, IRON[3])
    pixel.grid(img, 66, 11, "2.2..2\n222.22\n.1.1.1\n.1...1\n.....1", {"1": MOSS[1], "2": MOSS[2]})
    return pixel.outline(img, LINE)


def moss_wall(kind: int) -> np.ndarray:
    """Moss that hangs over a wall in uneven strands, two tiles wide."""
    img = pixel.new(2 * T, 2 * T)
    lengths = ((3, 8, 5, 4, 13, 19, 11, 6, 9, 5, 15, 22, 17, 7, 5, 2), (2, 5, 14, 9, 4, 6, 11, 5, 3, 9, 20, 25, 13, 8, 4, 6))[kind]
    for i, long_ in enumerate(lengths):
        for k in range(long_):
            for j in (0, 1):
                if k > long_ - 3 - i % 2 and j == i % 2:
                    continue
                lit = k < 2 or (i * 5 + k * 3 + j) % 11 == 0
                tone = MOSS[2] if lit else FERN[1] if k > long_ * 0.7 else MOSS[1] if (i + k // 3) % 3 else blend(MOSS[1], MOSS[0], 0.5)
                pixel.put(img, i * 2 + j, k, tone)
    return img


def hanging_vines(kind: int) -> np.ndarray:
    img = pixel.new(3 * T, 3 * T)
    foliage(img, [((8, 5, 8), (22, 3, 9), (37, 5, 9)), ((10, 3, 9), (28, 5, 10), (41, 3, 7))][kind], 61 + kind)
    for x, long_ in (((6, 26), (13, 18), (20, 36), (24, 22), (33, 30), (40, 20)), ((8, 34), (15, 21), (24, 26), (30, 39), (36, 18), (42, 28)))[kind]:
        for k in range(long_):
            at = x + (k // 9) % 2
            pixel.put(img, at, 6 + k, LEAF[1] if k % 5 else LEAF[2])
            if k % 6 == 2:
                pixel.grid(img, at - 1 if k // 6 % 2 else at + 1, 6 + k, "43\n32", {"2": LEAF[1], "3": LEAF[2], "4": LEAF[3]})
    return img


def small_bridge() -> np.ndarray:
    """A bridge of three long slabs over the channel, with a low curb. 4 tiles wide, 4 long, to be crossed from
    south to north."""
    w, h = 4 * T, 4 * T
    img = pixel.new(w, h)
    pixel.rect(img, 0, 0, w, h, SLAB[2])
    for i, y in enumerate(range(0, h, 13)):
        pixel.rect(img, 0, y, w, 1, SLAB[4])
        pixel.rect(img, 0, y + 1, w, 1, SLAB[3])
        pixel.rect(img, 0, y + 12, w, 1, blend(SLAB[2], SLAB[1], 0.8))
        pixel.rect(img, (i * 19 + 14) % 40 + 6, y + 5, 7, 1, blend(SLAB[2], SLAB[1], 0.5))
        pixel.rect(img, (i * 23 + 9) % 36 + 8, y + 9, 5, 1, SLAB[3])
    for x in (0, w - 6):
        pixel.rect(img, x, 0, 6, h, SLAB[3])
        pixel.rect(img, x + 1, 0, 2, h, SLAB[4])
        pixel.rect(img, x, 0, 1, h, STONE[0])
        pixel.rect(img, x + 5, 0, 1, h, STONE[0])
        for y in range(11, h, 16):
            pixel.rect(img, x + 1, y, 4, 1, SLAB[1])
        pixel.rect(img, x + 1, (x * 3 + 20) % 50, 2, 3, MOSS[1])
    return img


def basin_drained() -> np.ndarray:
    """The channel above the gate once the water has gone: steps down into it, wet stones, puddles, and things
    people have dropped in a hundred years. 7 by 5 tiles; the chest stands on it as an object of its own."""
    w, h = 7 * T, 5 * T
    img = pixel.new(w, h)
    pixel.rect(img, 0, 0, w, h, blend(BED[2], WATER[1], 0.28))
    yy, xx = np.mgrid[0:h, 0:w]
    mud = blend(BED[1], WATER[1], 0.3)
    pixel.paint(img, (yy % 16 == 15) | ((xx + yy // 16 * 9) % 26 == 0), mud)
    for cx, cy, rx, ry in ((20, 60, 13, 5), (74, 26, 16, 6), (48, 44, 8, 3)):
        d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
        pixel.paint(img, d < 1.25, mud)
        pixel.paint(img, d < 1, WATER[2])
        pixel.paint(img, (d < 0.7) & (yy == cy - 2) & (xx < cx + 3), WATER[4])
    pixel.paint(img, yy < 9, STONE[1])
    pixel.paint(img, yy < 7, STONE[2])
    pixel.paint(img, yy < 1, SLAB[4])
    pixel.paint(img, (yy < 8) & (xx % 13 == 5), STONE[1])
    pixel.paint(img, (yy == 9) | (yy == 10), mud)
    for x, y, rows, ink in ((60, 58, "..yy.\n.yYy.\nyyyy.", {"y": BRASS[2], "Y": BRASS[4]}), (30, 25, "333\n.3.\n323", {"3": STONE[3], "2": STONE[1]}), (92, 50, "p..\npp.\n.pp", {"p": CLAY[2]})):
        pixel.grid(img, x, y, rows, ink)
    for x, y in ((8, 14), (100, 16), (54, 14), (12, 72), (88, 70)):
        pixel.grid(img, x, y, ".2.2\n2222\n.11.", {"1": MOSS[1], "2": MOSS[2]})
    return img


def aqueduct() -> np.ndarray:
    """What one sees from the lowest terrace: the old channel comes out of the wall under the village, turns west
    and walks away over the cloud on three tall arches. 14 by 8 tiles, dry."""
    f = Home(14, 8)
    img = f.blank()
    w = f.w
    rim, bed, face = SLAB, BED, STONE
    # The long part: rim, bed, rim, then the face with its arches.
    top, x_end = 40, 214
    long_ = (f.xx < x_end) & (f.yy >= top) & (f.yy < top + 32)
    pixel.paint(img, long_, rim[3])
    pixel.paint(img, long_ & (f.yy == top), rim[4])
    pixel.paint(img, long_ & (f.yy == top + 8), STONE[0])
    pixel.paint(img, long_ & (f.yy == top + 9), STONE[1])
    inner = long_ & (f.yy > top + 9) & (f.yy < top + 24) & (f.xx < x_end - 9)
    pixel.paint(img, inner, bed[2])
    pixel.paint(img, inner & (f.yy < top + 12), bed[1])
    pixel.paint(img, long_ & (f.yy == top + 24), rim[4])
    pixel.paint(img, long_ & (f.xx % 16 == 11) & ((f.yy < top + 8) | (f.yy > top + 24)), rim[1])
    wall = (f.xx < x_end) & (f.yy >= top + 32) & (f.yy < 128)
    row, v = (f.yy - top - 32) // 7, (f.yy - top - 32) % 7
    u = (f.xx + row % 2 * 8) % 16
    pixel.paint(img, wall, face[2])
    pixel.paint(img, wall & ((row * 5 + (f.xx + row % 2 * 8) // 16 * 3) % 7 == 0), blend(face[2], face[3], 0.6))
    pixel.paint(img, wall & (v == 0), blend(face[2], face[3], 0.7))
    pixel.paint(img, wall & ((v == 6) | (u == 15)), face[1])
    pixel.paint(img, (f.xx < x_end) & (f.yy >= top + 32) & (f.yy < top + 36), rim[2])
    pixel.paint(img, (f.xx < x_end) & (f.yy == top + 32), rim[4])
    pixel.paint(img, (f.xx < x_end) & (f.yy == top + 36), STONE[0])
    # The short part that comes out of the wall.
    short = (f.xx >= x_end - 49) & (f.xx < x_end) & (f.yy < top + 24)
    pixel.paint(img, short & (f.xx < x_end - 40), rim[3])
    pixel.paint(img, short & (f.xx >= x_end - 9), rim[3])
    pixel.paint(img, short & (f.xx == x_end - 49), rim[4])
    pixel.paint(img, short & (f.yy < 2), STONE[1])
    channel = short & (f.xx >= x_end - 40) & (f.xx < x_end - 9)
    pixel.paint(img, channel, bed[2])
    pixel.paint(img, channel & (f.xx < x_end - 37), bed[1])
    pixel.paint(img, channel & (f.yy < 9), blend(bed[0], bed[1], 0.6))
    pixel.paint(img, short & ((f.xx == x_end - 41) | (f.xx == x_end - 9)) & ~((f.xx == x_end - 41) & (f.yy > top + 8)), STONE[0])
    pixel.paint(img, short & (f.yy % 16 == 13) & ((f.xx < x_end - 41) | (f.xx > x_end - 9)) & (f.yy < top), rim[1])
    pixel.paint(img, (f.xx >= x_end - 49) & (f.xx < x_end - 41) & (f.yy >= top) & (f.yy < top + 9), rim[3])
    pixel.paint(img, (f.xx == x_end - 1), STONE[0])
    for x, y, rows in ((14, 53, "c..c\n.cc.\n..c."), (60, 56, "cc.\n.cc"), (104, 52, "c.c\n.c."), (150, 55, "cc..\n..cc"), (184, 26, ".c\ncc\nc."), (190, 44, "cc.\n..c")):
        pixel.grid(img, x, y, rows, {"c": bed[1]})
    for x, y in ((34, 57), (88, 53), (130, 57), (178, 34), (196, 52)):
        pixel.grid(img, x, y, ".2.2.\n22122\n.111.", {"1": FERN[1], "2": FERN[2]})
    # The arches: what is behind them is cloud.
    for x0 in (6, 74, 142):
        hole, ring = _arch(f, x0, x0 + 50, top + 66, 128, 5)
        _voussoirs(f, img, ring & wall, x0 + 25, top + 66)
        inside = hole & wall & (f.xx < x0 + 6)
        img[hole & wall] = 0
        pixel.paint(img, inside, STONE[1])
    lines = pixel.outline(img, LINE)
    for x, long_ in ((20, 9), (22, 14), (25, 7), (96, 11), (98, 6), (138, 13), (140, 18), (143, 10), (200, 12), (203, 20), (206, 9)):
        for k in range(long_):
            pixel.put(lines, x + (k // 7) % 2, top + 34 + k, LEAF[2] if k % 4 else LEAF[3])
    # Its feet stand in the cloud.
    for x in range(0, w, 64):
        pixel.over(lines, cloud_foot(0), x, 100)
    return lines


def culvert() -> np.ndarray:
    """The arch in the wall of the lowest terrace from which the aqueduct comes, five tiles wide."""
    f = Home(5, 3)
    img = f.blank()
    hole, ring = _arch(f, 18, 62, 28, 48, 6)
    pixel.paint(img, hole, DARK)
    pixel.paint(img, hole & (f.yy > 38), blend(BED[0], BED[1], 0.35))
    pixel.paint(img, hole & (f.yy > 43), BED[1])
    _voussoirs(f, img, ring, 40, 28)
    pixel.grid(img, 33, 1, "..3333333333..\n.333333333331.\n33311333113311\n33133131331311\n33333313333311\n.333333333311.", {"1": STONE[1], "3": STONE[4]})
    for x, long_ in ((22, 10), (25, 16), (28, 7), (50, 9), (54, 15), (57, 11)):
        top = int(28 - max(22.0 ** 2 - (x - 40) ** 2, 0) ** 0.5)
        for k in range(long_):
            pixel.put(img, x + (k // 6) % 2, top + k, LEAF[2] if k % 4 else LEAF[3])
    return pixel.outline(img, LINE)


def works_door() -> np.ndarray:
    """The way down to the waterworks: a stone doorway with a wheel carved over it, and a warm lamp on the first
    step. It stands open. There is nothing to steal, and the sign says so."""
    f = Home(4, 4)
    img = f.blank()
    hole, ring = _arch(f, 19, 45, 32, 64, 6)
    pixel.rect(img, 6, 9, 52, 7, SLAB[3])
    pixel.rect(img, 6, 9, 52, 1, SLAB[4])
    pixel.rect(img, 6, 15, 52, 1, STONE[1])
    pixel.rect(img, 9, 16, 46, 48, STONE[2])
    pixel.rect(img, 9, 16, 2, 48, STONE[3])
    pixel.rect(img, 52, 16, 3, 48, STONE[1])
    for y in (28, 40, 52):
        pixel.rect(img, 9, y, 46, 1, STONE[1])
    _voussoirs(f, img, ring, 32, 32)
    pixel.paint(img, hole, "#2d2a33")
    for i, y in enumerate(range(46, 64, 4)):
        tone = (STONE[0], STONE[1], STONE[2], SLAB[2], SLAB[3])[i]
        pixel.rect(img, 20 + (4 - i) // 2, y, 24 - (4 - i), 4, tone)
        pixel.rect(img, 20 + (4 - i) // 2, y + 3, 24 - (4 - i), 1, STONE[0] if i < 3 else STONE[1])
    layers = [f.layer(img)]
    wheel = f.blank()
    dx, dy, far, angle = _wheel(f, 32, 9)
    pixel.paint(wheel, far < 8.4, STONE[4])
    pixel.paint(wheel, (np.abs(far - 6.4) < 0.7) | ((far < 6.4) & (np.abs(angle % 45 - 22.5) > 19)) | (far < 1.6), STONE[1])
    layers.append(f.layer(wheel))
    layers.append(f.grid("..kk..\n.k32k.\nkyYYyk\nkyWWyk\nkyYYyk\n.k22k.\n..kk..", {"k": CLAY[0], "3": CLAY[2], "2": CLAY[1], "y": AMBER[2], "Y": AMBER[3], "W": AMBER[4]}, 47, 38))
    sign = f.grid("3333333333\n3wwwwwwww1\n3wkkwkkww1\n3wkwkkwkw1\n3wwwwwwww1\n1111111111\n....33....\n....31....\n....31....\n....31....\n....31....", {"3": WOOD[3], "1": WOOD[1], "w": SLAB[4], "k": STONE[0]}, 3, 52)
    return f.done(layers + [sign], (34, 62.6, 28, 1.6))


# Small things below --------------------------------------------------------------------------------------------------------

def rubble() -> np.ndarray:
    f = Home(2, 1)
    big = "...3333...\n.33443322.\n3344333221\n3333332211\n3m33322211\n.mm221111."
    small = ".333.\n34321\n32211\n.111."
    ink = {"1": STONE[1], "2": STONE[2], "3": STONE[3], "4": STONE[4], "m": MOSS[1]}
    return f.done([f.grid(big, ink, 3, 6), f.grid(small, ink, 15, 9), f.grid(small, ink, 22, 7), f.grid(".33.\n3321\n.11.", ink, 27, 11)], (17, 14.4, 15, 1.4))


def puddle(frame: int) -> np.ndarray:
    img = pixel.new(2 * T, T)
    yy, xx = np.mgrid[0:16, 0:32]
    d = ((xx + 0.5 - 15) / 13) ** 2 + ((yy + 0.5 - 9) / 5) ** 2
    pixel.paint(img, d < 1, SLAB[1])
    pixel.paint(img, d < 0.8, WATER[2])
    pixel.rect(img, 9 + frame % 2, 7, 6, 1, WATER[4])
    pixel.rect(img, 16, 10, 4 + frame // 2, 1, WATER[3])
    return img


def frog(frame: int) -> np.ndarray:
    """A small green frog that considers itself in charge. It breathes, and once in a while it blinks."""
    f = Home(1, 1)
    rows = """
..33..33..
.3wk33kw3.
.33333333.
3333333332
3441111432
2344444321
32.2222.23
22......22
"""
    if frame == 3:
        rows = rows.replace("wk", "22").replace("kw", "22")
    elif frame % 2:
        rows = rows.replace("2344444321", "2344444332")
    return f.done([f.grid(rows, {"1": FERN[0], "2": FERN[1], "3": FERN[3], "4": FERN[4], "w": "#ffffff", "k": "#1d2a26"}, 3, 7)], (8, 14.6, 6, 1.2))


def floor_lamp(lit: bool, frame: int = 0) -> np.ndarray:
    """A stone lamp with a cyan crystal, waist high."""
    f = Home(1, 2)
    glass = (CYAN[1], CYAN[2], CYAN[4]) if lit else (CABLE[1], CABLE[2], CABLE[3])
    crystal = "...w...\n..CWC..\n.cCWCc.\n.cCWCc.\n..cCc.."
    ink = {"c": glass[0], "C": glass[1], "W": glass[2], "w": glass[2]}
    if lit:
        img = f.blank()
        pixel.grid(img, 4, 8, crystal, ink)
        for x, y in ((2, 9), (13, 10), (4, 5), (11, 5), (7, 4), (1, 14), (14, 15)):
            if (x + y + frame) % 4:
                pixel.put(img, x, y, CYAN[2])
        return img
    img = f.blank()
    pixel.rect(img, 5, 13, 6, 15, STONE[3])
    pixel.rect(img, 5, 13, 1, 15, STONE[4])
    pixel.rect(img, 9, 13, 2, 15, STONE[2])
    pixel.rect(img, 3, 12, 10, 3, STONE[3])
    pixel.rect(img, 3, 12, 10, 1, STONE[4])
    pixel.rect(img, 3, 27, 10, 4, STONE[2])
    pixel.rect(img, 3, 27, 10, 1, STONE[4])
    return f.done([f.layer(img), f.grid(crystal, ink, 4, 8)], (9, 30.8, 7, 1.2))


def rota_stone() -> np.ndarray:
    """The older rota: a slab with rows of notches. The last is from this morning."""
    f = Home(2, 2)
    img = f.blank()
    pixel.rect(img, 4, 5, 24, 25, STONE[3])
    pixel.rect(img, 4, 5, 24, 1, STONE[4])
    pixel.rect(img, 4, 5, 1, 25, STONE[4])
    pixel.rect(img, 25, 6, 3, 24, STONE[2])
    for x, y in ((4, 5), (27, 5)):
        img[y, x] = 0
    for r in range(6):
        for k in range(6 if r < 5 else 3):
            pixel.rect(img, 7 + k * 3, 9 + r * 3, 1, 2, STONE[1] if (r, k) != (5, 2) else SLAB[4])
    pixel.grid(img, 4, 26, "2.2.\n2222\n.11.", {"1": MOSS[1], "2": MOSS[2]})
    broom = [f.limb([(30, 9), (27, 26)], [1.6, 1.6], "village_wood"), f.grid(".333.\n32323\n2.2.2", {"2": ROPE[1], "3": ROPE[3]}, 24, 27)]
    return f.done([f.layer(img)] + broom, (17, 30.6, 14, 1.4))
