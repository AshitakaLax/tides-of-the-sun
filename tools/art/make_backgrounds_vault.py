"""Draws the battle backgrounds of the Causeway Vault, 640x240: the lift, the Ring, the archive and the Tide-Well.

What stands in a room comes from the drawings of the maps (`vault_*.py`): the core and the siphon, the wall of
names, the shelves, the lamps. As in `make_backgrounds.py` the ground starts at y = 120 and is calm from y = 140
to 225, and the middle 320 pixels hold what names the room.
"""

from __future__ import annotations

import sys

import numpy as np

import pixel
import steady
import vault_glass as glass
import vault_locks as locks
import vault_rooms as rooms
import vault_things as things
import vault_well as well
from crownhaven_scenery import halo
from make_backgrounds import XX, YY, noise
from make_picture_ship_deck import fit
from mistwood_scenery import PAPER, rope, solid, wash
from scenery import H, W, bands
from undertow_things import cog
from undertow_well import smooth
from vault_things import BRASS, IRON, PLATE, RAMP, SEA, SHAFT, TOP, WELL, WOOD, mix

DX = (XX + 0.5 - 320) / 320.0  # -1 at the left edge, 1 at the right one
RED, AMBER, RUG = RAMP["beacon_red"], RAMP["sign_sun"], RAMP["archive_rug"]


# What the rooms share --------------------------------------------------------------------------------

def put(img: np.ndarray, picture: np.ndarray, x: int, y: int) -> None:
    pixel.over(img, picture, x, y)


def ground(bend: float = 0.0) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """How near a pixel of the floor is, 0 to 1, and coordinates on the floor. With `bend` its lines are parts of
    a circle around the person who looks."""
    near = np.clip((YY - bend * DX * DX - 106) / 134.0, 0.02, 1)
    return near, (XX - 320) / (18 + 74 * near), 5.2 / (0.32 + near)


def plates(img: np.ndarray, rng: np.random.Generator, area: np.ndarray, bend: float = 0.0) -> None:
    """Pale plates of enamel, large and quiet, with a stroke of light here and there and studs of brass."""
    _, u, v = ground(bend)
    row = np.floor(v * 1.5 + 0.35).astype(int)
    col = np.floor(u * 0.42 + 40 + (row % 2) * 0.5).astype(int)
    tone = [mix(PLATE[2], PLATE[1], 0.16), PLATE[2], mix(PLATE[2], PLATE[3], 0.3)]
    pick = (col * 5 + row * 7) % 4
    pixel.paint(img, area, tone[1])
    pixel.paint(img, area & (pick == 0), tone[0])
    pixel.paint(img, area & (pick == 2), tone[2])
    joint = (col != np.roll(col, 1, axis=1)) | (row != np.roll(row, 1, axis=0))
    pixel.paint(img, area & np.roll(joint, 1, axis=0) & ~joint, mix(PLATE[2], PLATE[3], 0.75))
    pixel.paint(img, area & joint, mix(PLATE[1], PLATE[2], 0.35))
    for _ in range(34):  # worn places that shine
        x, y = int(rng.integers(0, W)), int(rng.integers(130, H - 4))
        n = int(5 + (y - 110) * 0.13)
        for i in range(2 + int(y > 180)):
            line = (YY == y + i) & (XX >= x - i * 3) & (XX < x - i * 3 + n) & area & ~joint
            pixel.paint(img, line, mix(PLATE[3], PLATE[2], 0.35))


def water_net(rng: np.random.Generator, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """The net of light under moving water: 0 on its threads, more inside its meshes. One mesh is about 1 wide."""
    offsets = rng.random((64, 64, 2)) * 0.9
    ix, iy = np.floor(x).astype(int), np.floor(y).astype(int)
    first, second = np.full(x.shape, 9.0), np.full(x.shape, 9.0)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            spot = offsets[(iy + dy) % 64, (ix + dx) % 64]
            d = steady.hypot(ix + dx + spot[..., 0] - x, iy + dy + spot[..., 1] - y)
            second = np.where(d < first, first, np.minimum(second, d))
            first = np.minimum(first, d)
    return second - first


def dusk(img: np.ndarray, area: np.ndarray, color: str, steps: list[tuple[np.ndarray, float]]) -> None:
    """Shade in steps with a broken edge: each step is a mask that lies inside the one before it."""
    for mask, part in steps:
        rim = mask & ~(pixel.shift(mask, 3, 0) & pixel.shift(mask, -3, 0) & pixel.shift(mask, 0, 3) & pixel.shift(mask, 0, -3))
        wash(img, area & mask & ~rim, color, part)
        wash(img, area & rim & ((XX + YY) % 2 == 0), color, part)


def iron(img: np.ndarray, x: int, y: int, w: int, h: int, ramp: list[str] = IRON) -> None:
    """A plate of iron: lit from the top left, dark at its lower right."""
    pixel.rect(img, x - 1, y - 1, w + 2, h + 2, ramp[0])
    pixel.rect(img, x, y, w, h, ramp[2])
    pixel.rect(img, x, y, w, 1, ramp[4])
    pixel.rect(img, x, y + 1, 1, h - 1, ramp[3])
    pixel.rect(img, x, y + h - 1, w, 1, ramp[1])
    pixel.rect(img, x + w - 1, y + 1, 1, h - 1, ramp[1])


def stud(img: np.ndarray, x: int, y: int) -> None:
    pixel.rect(img, x, y, 3, 3, IRON[0])
    pixel.rect(img, x, y, 2, 2, BRASS[2])
    pixel.put(img, x, y, BRASS[4])


def pillar(img: np.ndarray, x: int, top: int, foot: int, w: int = 16) -> None:
    """A rib of the vault: iron with a sheath of brass, as `vault_things.column`, but as high as it has to be."""
    left = x - w // 2
    pixel.rect(img, left - 1, top, w + 2, foot - top, IRON[0])
    for i in range(w):
        u = i / (w - 1)
        pixel.rect(img, left + i, top, 1, foot - top, IRON[4] if 0.1 < u < 0.2 else IRON[3] if u < 0.3 else IRON[2] if u < 0.66 else IRON[1])
    pixel.rect(img, x - 1, top, 3, foot - top, BRASS[1])
    pixel.rect(img, x - 1, top, 2, foot - top, BRASS[2])
    pixel.rect(img, x - 1, top, 1, foot - top, BRASS[3])
    for y, grow, tall in ((foot - 12, 3, 12), (foot - 46, 1, 4), (top + 30, 1, 4)):
        pixel.rect(img, left - grow - 1, y - 1, w + 2 * grow + 2, tall + 2, BRASS[0])
        pixel.rect(img, left - grow, y, w + 2 * grow, tall, BRASS[2])
        pixel.rect(img, left - grow, y, w + 2 * grow, 1, BRASS[4])
        pixel.rect(img, left - grow, y + tall - 1, w + 2 * grow, 1, BRASS[1])
        pixel.rect(img, left + w + grow - 4, y + 1, 4, tall - 2, BRASS[1])


def red_lamp(img: np.ndarray, x: int, y: int) -> None:
    """The vault believes in thieves. Its lamps glow, they never flash."""
    halo(img, x + 8, y + 9, 19, RED[2], 0.34)
    put(img, things.warning_lamp("red"), x, y)


def lagoon_outside(rng: np.random.Generator) -> np.ndarray:
    """The lagoon from below, as wide as the whole picture: shafts of sun, the feet of the Causeway in the blue,
    a reef far away and one nearer."""
    img = pixel.new(W, H)
    tones = [SEA[4], mix(SEA[3], SEA[4], 0.55), mix(SEA[3], SEA[4], 0.2), SEA[3], mix(SEA[2], SEA[3], 0.5), SEA[2], mix(SEA[1], SEA[2], 0.6)]
    bands(img, tones, [0, 6, 16, 30, 46, 64, 82], 0, 140)
    for x, w in ((236, 26), (398, 30), (78, 24), (560, 28)):  # piers that carry the road above
        pier = (np.abs(XX + 0.5 - x) < w / 2 + np.maximum(0, 20 - YY) * 0.8)
        wash(img, pier & (YY < 112), RAMP["bridge_stone"][2], 0.2)
        wash(img, pier & (XX > x + w * 0.2) & (YY < 112), SEA[1], 0.3)
    for x, w in ((20, 26), (92, 10), (150, 32), (226, 14), (270, 40), (352, 16), (384, 30), (470, 12), (500, 38), (590, 18), (640, 30)):
        lean = XX - x + YY * 0.45
        ray = (lean >= 0) & (lean < w)
        wash(img, ray & (YY < 40), SEA[4], 0.42)
        wash(img, ray & (YY >= 40) & (YY < 66), SEA[4], 0.26)
        wash(img, ray & (YY >= 66) & (YY < 92) & ((XX + YY) % 2 == 0), SEA[4], 0.24)
    for base, tall, step, color in ((94, 9, 27.0, mix(SEA[1], SEA[2], 0.45)), (104, 13, 41.0, SEA[1]), (116, 10, 23.0, mix(SEA[0], SEA[1], 0.4))):
        hill = noise(rng, XX / step, YY * 0.0 + base)
        area = (YY >= base - tall * (0.5 + hill)) & (YY < 160)
        pixel.paint(img, area, color)
        pixel.paint(img, area & ~pixel.shift(area, 0, 1) & (hill > 0.1), mix(color, SEA[3], 0.5))
    for _ in range(26):  # bubbles
        x, y = int(rng.integers(0, W)), int(rng.integers(8, 96))
        pixel.put(img, x, y, "#d8f4f2")
        pixel.put(img, x + 2, y + 3, SEA[4])
    return img


# The lift --------------------------------------------------------------------------------------------

def shaft_view(img: np.ndarray, x: int, y: int, w: int, h: int) -> None:
    """A look into the old shaft: rails at both sides, courses of iron, and far below the light of the well."""
    area = (XX >= x) & (XX < x + w) & (YY >= y) & (YY < y + h)
    pixel.rect(img, x - 1, y - 1, w + 2, h + 2, IRON[0])
    pixel.paint(img, area, SHAFT[1])
    pixel.paint(img, area & ((YY - y) % 16 == 6), SHAFT[3])
    pixel.paint(img, area & ((YY - y) % 16 == 7), SHAFT[0])
    pixel.paint(img, area & ((XX - x + (YY - y - 7) // 16 * 13) % 26 == 0), SHAFT[0])
    low = (YY - y) / h
    wash(img, area & (low > 0.62) & ((XX + YY) % 2 == 0), WELL[1], 0.3)
    wash(img, area & (low > 0.8), WELL[1], 0.36)
    wash(img, area & (low > 0.92), WELL[2], 0.4)
    for rx in (x + 3, x + w - 6):
        pixel.rect(img, rx - 1, y, 5, h, IRON[0])
        pixel.rect(img, rx, y, 3, h, IRON[2])
        pixel.rect(img, rx, y, 1, h, IRON[4])
        for ry in range(y + 5, y + h - 2, 9):
            pixel.rect(img, rx - 1, ry, 5, 2, IRON[3])


def cable(img: np.ndarray, x: int, y0: int, y1: int) -> None:
    """Twisted steel."""
    steel = RAMP["steel"]
    pixel.rect(img, x - 1, y0, 4, y1 - y0, SHAFT[0])
    for y in range(y0, y1):
        pixel.put(img, x, y, steel[3] if (y // 2) % 2 else steel[2])
        pixel.put(img, x + 1, y, steel[1] if (y // 2) % 2 else steel[2])


def pulley(img: np.ndarray, x: int, y: int, r: int) -> None:
    """A grooved wheel for the cables."""
    for size, tone in ((r + 1, BRASS[0]), (r, BRASS[2]), (r - 2, BRASS[1]), (r - 4, BRASS[2])):
        pixel.paint(img, pixel.disc(W, H, x, y, size), tone)
    ring = pixel.disc(W, H, x, y, r) & ~pixel.disc(W, H, x, y, r - 2)
    pixel.paint(img, ring & (XX - x + YY - y < -r * 0.5), BRASS[4])
    hub = pixel.disc(W, H, x, y, r - 5)
    for a in range(0, 180, 45):
        t = np.radians(a)
        d = np.abs((XX + 0.5 - x) * steady.sin(t) - (YY + 0.5 - y) * steady.cos(t))
        pixel.paint(img, hub & (d > 1.3) & (d < 2.0) & (steady.hypot(XX + 0.5 - x, YY + 0.5 - y) > 4), BRASS[0])
    pixel.paint(img, pixel.disc(W, H, x, y, 3.6), IRON[0])
    pixel.paint(img, pixel.disc(W, H, x, y, 2.6), IRON[3])


def counterweight(img: np.ndarray, x: int, y: int, w: int, h: int) -> None:
    """As heavy as the lift. Long ago somebody has given it a face in chalk, so that it need not work alone."""
    iron(img, x, y, w, h)
    for k in range(4):
        py = y + 3 + k * (h - 4) // 4
        ph = (h - 4) // 4 - 2
        pixel.rect(img, x + 3, py, w - 6, ph, IRON[1])
        pixel.rect(img, x + 4, py + 1, w - 7, ph - 1, mix(IRON[2], IRON[3], 0.35))
        pixel.rect(img, x + 4, py + 1, w - 7, 1, IRON[3])
    pixel.rect(img, x - 3, y + h // 2 - 4, w + 6, 8, BRASS[0])
    pixel.rect(img, x - 2, y + h // 2 - 3, w + 4, 6, BRASS[2])
    pixel.rect(img, x - 2, y + h // 2 - 3, w + 4, 1, BRASS[4])
    pixel.rect(img, x - 2, y + h // 2 + 2, w + 4, 1, BRASS[1])
    mid = x + w // 2
    pixel.grid(img, mid - 6, y + h // 2 - 20, "..x.......x..\n..x.......x..\n..x.......x..\n.............\nx...........x\n.x.........x.\n..xx.....xx..\n....xxxxx....", {"x": "#e4ecea"})
    pixel.rect(img, mid - 5, y - 8, 10, 8, BRASS[0])
    pixel.rect(img, mid - 4, y - 7, 8, 7, BRASS[2])
    pixel.rect(img, mid - 4, y - 7, 8, 1, BRASS[4])


def lattice(img: np.ndarray, x: int, y: int, w: int, h: int) -> None:
    """The folding gate, pushed together at one side of the door."""
    area = (XX >= x) & (XX < x + w) & (YY >= y) & (YY < y + h)
    a, b = (XX - x + (YY - y)) % 9, (XX - x - (YY - y)) % 9
    pixel.paint(img, area & ((a < 3) | (b < 3)), BRASS[0])
    pixel.paint(img, area & (a < 2), BRASS[2])
    pixel.paint(img, area & (b < 2), BRASS[3])
    for i in range(0, w, 6):
        pixel.rect(img, x + i, y, 3, h, BRASS[0])
        pixel.rect(img, x + i, y, 2, h, BRASS[2])
        pixel.rect(img, x + i, y, 1, h, BRASS[4])


def hall_of_iron(img: np.ndarray, foot: int) -> None:
    """A high wall of plates: dark above, where nobody has lit a lamp for a long time."""
    tones = [mix(IRON[1], IRON[2], 0.25), mix(IRON[1], IRON[2], 0.45)]
    pixel.rect(img, 0, 0, W, foot, tones[0])
    row = (YY - 6) // 28
    pixel.paint(img, (YY < foot) & ((row + (XX + (row % 2) * 32) // 64) % 2 == 0), tones[1])
    joint = (YY < foot) & (((YY - 6) % 28 == 0) | ((XX + (row % 2) * 32) % 64 == 0))
    pixel.paint(img, joint, mix(IRON[0], IRON[1], 0.5))
    pixel.paint(img, pixel.shift(joint, 1, 1) & ~joint & (YY < foot), mix(IRON[2], IRON[3], 0.3))
    studs = (YY < foot) & ((YY - 6) % 28 == 5) & ((XX + (row % 2) * 32) % 16 == 8)
    pixel.paint(img, studs, IRON[3])
    pixel.paint(img, pixel.shift(studs, 1, 1), IRON[0])
    for y, part in ((34, 0.3), (18, 0.3)):
        wash(img, YY < y, TOP[1], part)
        wash(img, (YY >= y) & (YY < y + 3) & ((XX + YY) % 2 == 0), TOP[1], part)
    # The rail of brass at the height of a hand, and the foot of the wall.
    for y, tone in enumerate((IRON[0], IRON[4], IRON[3], IRON[2], BRASS[3], BRASS[2], BRASS[1], IRON[0]), foot - 22):
        pixel.rect(img, 0, y, W, 1, tone)
    pixel.rect(img, 0, foot - 14, W, 14, IRON[2])
    pixel.paint(img, (YY >= foot - 11) & (YY < foot - 4) & (XX % 26 < 20), IRON[1])
    pixel.paint(img, (YY == foot - 11) & (XX % 26 < 20), IRON[0])
    pixel.rect(img, 0, foot - 2, W, 2, IRON[0])


def light_pool(img: np.ndarray, area: np.ndarray, x: float, y: float, rx: float, ry: float, color: str, part: float) -> None:
    """Light on the floor in two steps, both with a broken edge."""
    d = ((XX + 0.5 - x) / rx) ** 2 + ((YY + 0.5 - y) / ry) ** 2
    dusk(img, area, color, [(d < 1, part), (d < 0.42, part)])


def vault_lift() -> np.ndarray:
    """The hall of the lift: its wheel, its cables, the counterweight that smiles, and the three locks."""
    rng = np.random.default_rng(607)
    img = pixel.new(W, H)
    foot = 120
    hall_of_iron(img, foot)
    # Cables along the ceiling, from the wheel to the weight and to the far side.
    for y in (8, 13):
        rope(img, [(-4, y + 1), (W + 4, y + 1)], (RAMP["steel"][2], RAMP["steel"][0]))
    # The slot of the counterweight.
    shaft_view(img, 430, 0, 54, 112)
    for x in (422, 484):
        pillar(img, x + 4, 0, foot - 2, 9)
    for x in (447, 464):
        cable(img, x, 10, 34)
    counterweight(img, 440, 40, 34, 56)
    pulley(img, 456, 10, 13)
    # The lift: a shaft behind a gate that is folded away.
    left, right, top = 254, 386, 50
    shaft_view(img, left, top, right - left, foot - top - 2)
    for x in (301, 309, 330, 338):
        cable(img, x, top, foot - 14)
    lattice(img, left + 1, top + 4, 17, foot - top - 8)
    lattice(img, right - 18, top + 4, 17, foot - top - 8)
    # The cabin has just come up: a floor of plates, a rail, a lamp in its middle.
    pixel.rect(img, 272, foot - 14, 96, 14, BRASS[0])
    pixel.rect(img, 273, foot - 13, 94, 11, PLATE[2])
    pixel.rect(img, 273, foot - 13, 94, 2, PLATE[4])
    pixel.rect(img, 273, foot - 5, 94, 4, BRASS[2])
    pixel.rect(img, 273, foot - 5, 94, 1, BRASS[4])
    for y in (foot - 34, foot - 26):
        pixel.rect(img, 272, y - 1, 96, 4, BRASS[0])
        pixel.rect(img, 272, y, 96, 2, BRASS[2])
        pixel.rect(img, 272, y, 96, 1, BRASS[4])
    for x in range(274, 368, 18):
        pixel.rect(img, x - 1, foot - 36, 4, 23, BRASS[0])
        pixel.rect(img, x, foot - 35, 2, 22, BRASS[2])
        pixel.rect(img, x, foot - 35, 1, 22, BRASS[4])
    # The frame, the three lamps and the wheels above them.
    cog(img, 320, 16, 25, 20, 6, BRASS, 5, 4, IRON, 3)
    cog(img, 279, 27, 12, 11, 5, [IRON[0]] + IRON[2:] + [IRON[4]], 0, 3, BRASS, 2)
    cog(img, 361, 27, 12, 11, 5, [IRON[0]] + IRON[2:] + [IRON[4]], 18, 3, BRASS, 2)
    for x in (244, 396):
        pillar(img, x, 44, foot, 18)
    lintel = pixel.poly(W, H, [(226, 54), (226, 40), (240, 30), (400, 30), (414, 40), (414, 54)])
    solid(img, lintel, IRON, 1)
    pixel.paint(img, lintel & ~pixel.shift(lintel, 0, 1), IRON[4])
    pixel.paint(img, lintel & (YY >= 49), BRASS[1])
    pixel.paint(img, lintel & (YY >= 49) & (YY < 52), BRASS[3])
    for x in (234, 252, 386, 404):
        stud(img, x, 40)
    for kind, x in (("riddle", 296), ("weight", 320), ("ribbon", 344)):
        pixel.paint(img, pixel.disc(W, H, x, 39, 10), IRON[0])
        pixel.paint(img, pixel.disc(W, H, x, 39, 9), BRASS[2])
        pixel.paint(img, pixel.disc(W, H, x - 0.6, 38.4, 8), BRASS[3])
        halo(img, x, 39, 15, RED[2], 0.2)
        put(img, locks.lock_lamp(kind, "shut"), x - 8, 31)
    # The three locks, a round window on each side, and those who sleep in their niches.
    for x in (90, 160):
        pillar(img, x, 0, foot, 12)
    put(img, locks.riddle_face("shut"), 176, 50)
    put(img, locks.ribbon_lock("shut"), 494, 58)
    put(img, glass.porthole(3, 0, 2), 101, 28)
    put(img, glass.porthole(3, 0, 5), 526, 20)
    put(img, rooms.sleeper("folded"), 14, 58)
    put(img, rooms.sleeper("blanket"), 576, 58)
    red_lamp(img, 206, 12)
    red_lamp(img, 402, 12)
    floor = YY >= foot
    plates(img, rng, floor)
    pixel.rect(img, 0, foot, W, 2, IRON[0])
    wash(img, floor & (YY < foot + 6) & ((XX + YY) % 2 == 0), IRON[0], 0.45)
    # Two rails of brass lead from the lift to us. Freight went over them once.
    near, u, _ = ground()
    for at in (-0.98, 0.98):
        line = floor & (np.abs(u - at) < 0.05) & (YY > foot + 1)
        pixel.paint(img, line, mix(BRASS[2], PLATE[2], 0.45))
        pixel.paint(img, line & (u < at), mix(BRASS[3], PLATE[3], 0.4))
    light_pool(img, floor, 320, 132, 92, 20, WELL[4], 0.16)
    for x in (116, 580):
        light_pool(img, floor, x + 24, 156, 60, 15, SEA[4], 0.16)
    put(img, locks.great_weight(), 102, 86)
    put(img, rooms.bench(), 526, 104)
    return img


# The Ring --------------------------------------------------------------------------------------------

RIBS = (-368, -224, -76, 76, 224, 368)  # where the ribs of the corridor stand, from the middle


def vault_ring() -> np.ndarray:
    """Inside the round corridor: the wall bends around us, and through its long windows shines the lagoon."""
    rng = np.random.default_rng(601)
    img = pixel.new(W, H)
    curve = DX * DX
    top, foot = 27 - 27 * curve, 115 + 17 * curve
    t = (YY + 0.5 - top) / (foot - top)
    # What lies outside.
    view = lagoon_outside(rng)
    for picture, x, y in ((glass.ray("left", 0), 296, 32), (glass.turtle("right", 0), 410, 46), (glass.shoal("left", 0), 196, 40), (glass.shoal("left", 1), 466, 62),
                          (glass.ray("right", 1), 566, 36), (glass.turtle("left", 1), 50, 52), (glass.shoal("right", 0), 90, 30),
                          (glass.coral_head(), 254, 72), (glass.coral_fan(), 344, 68), (glass.coral_tubes(), 418, 74), (glass.coral_fan(), 166, 78), (glass.coral_head(), 486, 82),
                          (glass.coral_tubes(), 106, 84), (glass.coral_head(), 14, 90), (glass.coral_fan(), 590, 86)):
        put(view, glass.sunk(picture, 0.3), x, y)
    img[:] = view
    # The frame around the panes.
    def zone(low: float, high: float) -> np.ndarray:
        return (t >= low) & (t < high)

    for low, high, tone in ((-9.0, 0.0, IRON[1]), (0.0, 0.03, IRON[4]), (0.03, 0.08, IRON[2]), (0.08, 0.1, BRASS[3]), (0.1, 0.12, BRASS[1]), (0.12, 0.14, IRON[0]),
                            (0.74, 0.76, IRON[0]), (0.76, 0.78, IRON[4]), (0.78, 0.81, IRON[3]), (0.81, 0.83, BRASS[3]), (0.83, 0.85, BRASS[1]), (0.85, 0.87, IRON[0]),
                            (0.87, 0.97, IRON[2]), (0.97, 2.0, IRON[0])):
        pixel.paint(img, zone(low, high), tone)
    pixel.paint(img, zone(0.3, 0.315), IRON[1])
    panel = zone(0.89, 0.95) & ((XX + 4) % 26 < 20)
    pixel.paint(img, panel, IRON[1])
    pixel.paint(img, panel & ~pixel.shift(panel, 0, 1), IRON[0])
    # The ceiling runs over our heads in the same circle.
    up = np.clip(top - YY, 0, 99)
    pixel.paint(img, (t < 0) & (up > 3) & (up < 5), BRASS[1])
    pixel.paint(img, (t < 0) & (up > 14) & (up < 16), IRON[2])
    pixel.paint(img, (t < 0) & (up >= 16), mix(IRON[1], IRON[0], 0.5))
    # Slender bars between the ribs.
    for a, b in zip(RIBS, RIBS[1:]):
        for part in (1 / 3, 2 / 3):
            x = 320 + a + (b - a) * part
            bar = zone(0.12, 0.76) & (np.abs(XX + 0.5 - x) < 2.4)
            pixel.paint(img, bar, IRON[1])
            pixel.paint(img, bar & (np.abs(XX + 0.5 - x) < 1.2), BRASS[2])
            pixel.paint(img, bar & (XX + 0.5 - x > 0) & (XX + 0.5 - x < 1.2), BRASS[1])
    # Reflections on the glass.
    pane = zone(0.14, 0.74)
    for x in (264, 350, 452, 152, 40, 560):
        for off, wide in ((0, 5), (9, 2)):
            line = pane & (XX + (YY - 40) * 0.8 >= x + off) & (XX + (YY - 40) * 0.8 < x + off + wide) & (YY > 34) & (YY < 74)
            wash(img, line, "#e8fbf8", 0.3)
    # The ribs, broader the nearer they are, and how they go on in the ceiling.
    for rib in RIBS:
        x, side = 320 + rib, (rib > 0) - (rib < 0)
        k = 1 + 0.5 * (rib / 320.0) ** 2
        half = 8.5 * k
        u = (XX + 0.5 - x) / half
        body = (np.abs(u) < 1) & (t >= 0) & (t < 1)
        over = (np.abs(XX + 0.5 - x - side * (top - YY) * 0.55) < half) & (t < 0)
        for area, w_ in ((body, u), (over, (XX + 0.5 - x - side * (top - YY) * 0.55) / half)):
            pixel.paint(img, pixel.grow(area) & ~area & (YY < foot), IRON[0])
            pixel.paint(img, area, IRON[2])
            pixel.paint(img, area & (w_ < -0.45), IRON[3])
            pixel.paint(img, area & (w_ < -0.45) & (w_ > -0.8), IRON[4])
            pixel.paint(img, area & (w_ > 0.5), IRON[1])
            pixel.paint(img, area & (np.abs(w_) < 0.2), BRASS[2])
            pixel.paint(img, area & (w_ < -0.05) & (w_ > -0.2), BRASS[4])
            pixel.paint(img, area & (w_ > 0.1) & (w_ < 0.2), BRASS[1])
        for low, high, grow in ((0.86, 1.0, 1.35), (0.56, 0.6, 1.12), (0.0, 0.07, 1.3)):
            band = (np.abs(u) < grow) & zone(low, high)
            pixel.paint(img, pixel.grow(band) & ~band & (YY < foot), BRASS[0])
            pixel.paint(img, band, BRASS[2])
            pixel.paint(img, band & ~pixel.shift(band, 0, 1), BRASS[4])
            pixel.paint(img, band & (u > 0.7), BRASS[1])
    for x in (244, 396):
        y = 40
        halo(img, x + 0.5, y + 12, 15, WELL[3], 0.22)
        put(img, things.wall_lamp("lit"), x - 8, y)
    red_lamp(img, 88, 22)
    red_lamp(img, 536, 22)
    # The floor, and in it the groove of colored glass that shows the way.
    floor = YY + 0.5 >= foot
    plates(img, rng, floor, 17)
    pixel.paint(img, floor & (YY + 0.5 < foot + 3), IRON[0])
    wash(img, floor & (YY + 0.5 >= foot + 3) & (YY + 0.5 < foot + 8) & ((XX + YY) % 2 == 0), IRON[0], 0.45)
    near = YY - 17 * curve
    for y0, y1, tone in ((130, 136, IRON[2]), (130, 131, PLATE[1]), (131, 135, IRON[1]), (132, 134, AMBER[2]), (132, 133, AMBER[3])):
        pixel.paint(img, floor & (np.round(near) >= y0) & (np.round(near) < y1), tone)
    for x in (110, 250, 390, 530):
        y = 131 + round(17 * ((x - 320) / 320) ** 2)
        pixel.rect(img, x - 4, y - 2, 9, 8, BRASS[0])
        pixel.rect(img, x - 3, y - 1, 7, 6, BRASS[2])
        pixel.rect(img, x - 3, y - 1, 7, 1, BRASS[4])
        pixel.rect(img, x - 1, y + 1, 3, 2, BRASS[0])
    # The windows lie on the floor as light, and in it the net of the water moves.
    grow = 1 + (near - 118) / 104.0
    around = (XX + 0.5 - 320 - (near - 118) * 0.3) / grow  # the same direction for every distance
    lit = np.zeros((H, W), bool)
    for a, b in zip(RIBS, RIBS[1:]):
        for k in range(3):
            x0, x1 = a + 14 + (b - a - 28) * k / 3 + 3, a + 14 + (b - a - 28) * (k + 1) / 3 - 3
            lit |= (around > x0) & (around < x1)
    lit &= floor & (near > 142) & (near < 208) & (np.abs(near - 158) > 1.2)
    _, u, v = ground(17)
    net = water_net(rng, u * 1.9 + 60, v * 4.6 + 30)
    wash(img, lit, SEA[4], 0.2)
    wash(img, lit & (net < 0.09), "#f4fffa", 0.34)
    return img


# The archive -----------------------------------------------------------------------------------------

def planks(img: np.ndarray, rng: np.random.Generator, area: np.ndarray) -> None:
    """Old boards that run from left to right, broader toward us."""
    near, u, v = ground()
    row = np.floor(v * 3.4).astype(int)
    shove = (row * 37) % 50 / 10.0
    col = np.floor(u * 0.4 + shove + 40).astype(int)
    base = [mix(WOOD[2], WOOD[1], 0.12), mix(WOOD[2], WOOD[3], 0.12), mix(WOOD[2], WOOD[3], 0.26), WOOD[2]]
    pick = (row * 3 + col * 5) % 4
    for k, tone in enumerate(base):
        pixel.paint(img, area & (pick == k), tone)
    grain = noise(rng, u * 1.4 + row * 9, v * 26.0)
    pixel.paint(img, area & (grain > 0.56), mix(WOOD[2], WOOD[1], 0.28))
    joint = (row != np.roll(row, 1, axis=0)) | (col != np.roll(col, 1, axis=1))
    pixel.paint(img, area & np.roll(joint, 1, axis=0) & ~joint, mix(WOOD[2], WOOD[3], 0.45))
    pixel.paint(img, area & joint, mix(WOOD[1], WOOD[2], 0.3))


def carpet(img: np.ndarray, foot: int) -> None:
    """A long blue carpet with a hem of brass thread and small stars. It leads to the names."""
    _, u, v = ground()
    blue, soft = mix(RUG[2], WOOD[2], 0.32), mix(RUG[2], WOOD[3], 0.42)  # many feet have walked here
    wide = np.abs(u)
    laid = YY >= foot + 5
    pixel.paint(img, laid & (wide < 1.14) & (YY >= foot + 5), mix(WOOD[1], WOOD[0], 0.3))
    pixel.paint(img, laid & (wide < 1.1), blue)
    pixel.paint(img, laid & (wide < 1.02) & (wide > 0.95), mix(BRASS[2], blue, 0.3))
    field = laid & (wide < 0.86)
    pixel.paint(img, field, soft)
    a, b = np.round(u * 2.6), np.round(v * 2.2)
    star = np.abs(u * 2.6 - a) * 2.2 + np.abs(v * 2.2 - b) * 1.5
    pixel.paint(img, field & (star < 0.3) & ((a + b) % 2 == 0), mix(RUG[3], soft, 0.45))


def green_shade(img: np.ndarray, x: int, y: int) -> None:
    """A reading lamp on an arm of brass: green glass, and warm light below it."""
    pixel.rect(img, x - 1, y - 9, 3, 9, BRASS[0])
    pixel.rect(img, x, y - 9, 1, 9, BRASS[3])
    pixel.grid(img, x - 7, y, """
.....kkkkk.....
...kkGggggkk...
..kGGGgggggdk..
.kGGggggggggdk.
kGGgggggggggddk
kbbbbbbbbbbbbbk
.kywwwwwwwwyyk.
...kkkkkkkkk...
""", {"k": "#1d3a30", "G": "#9ed6a4", "g": "#4f9a72", "d": "#2f6a54", "b": BRASS[2], "y": AMBER[3], "w": "#fff8dc"})


def names_light(img: np.ndarray, x: int, y: int) -> None:
    """What falls from a lamp onto the names below it."""
    cone = (YY >= y) & (YY < y + 50) & (np.abs(XX + 0.5 - x) < 10 + (YY - y) * 0.5)
    inner = (YY >= y) & (YY < y + 50) & (np.abs(XX + 0.5 - x) < 5 + (YY - y) * 0.34)
    wash(img, cone & ~inner & ((XX + YY) % 2 == 0), AMBER[3], 0.16)
    wash(img, inner, AMBER[3], 0.16)


def vault_archive() -> np.ndarray:
    """The archive: books up to the ceiling on two floors, reading lamps, and in the middle the wall of names."""
    rng = np.random.default_rng(613)
    img = pixel.new(W, H)
    foot = 120
    pixel.rect(img, 0, 0, W, foot, WOOD[1])
    # Two floors of shelves. The upper one lies in the dusk under the ceiling.
    for x0 in (-60, 444):
        for k in range(4):
            x = x0 + k * 64
            put(img, rooms.shelf(4, k * 3 + x0 % 7 + 1), x, -10)
    upper = (YY < 52)
    wash(img, upper, WOOD[0], 0.42)
    wash(img, upper & (YY < 20), WOOD[0], 0.3)
    wash(img, upper & (YY >= 20) & (YY < 24) & ((XX + YY) % 2 == 0), WOOD[0], 0.3)
    for x0 in (-60, 444):
        for k in range(4):
            put(img, rooms.shelf(4, k * 5 + x0 % 5 + 2), x0 + k * 64, 57)
    # The gallery between them, with its rail.
    for x0, x1 in ((0, 196), (444, W)):
        pixel.rect(img, x0, 51, x1 - x0, 9, WOOD[0])
        pixel.rect(img, x0, 52, x1 - x0, 6, WOOD[3])
        pixel.rect(img, x0, 52, x1 - x0, 1, WOOD[4])
        pixel.rect(img, x0, 56, x1 - x0, 2, BRASS[2])
        pixel.rect(img, x0, 57, x1 - x0, 1, BRASS[1])
        for x in range(x0 - x0 % 48, x1, 48):
            piece = things.rail(3)
            keep = (np.arange(piece.shape[1]) + x >= x0) & (np.arange(piece.shape[1]) + x < x1)
            piece = piece.copy()
            piece[:, ~keep] = 0
            put(img, piece, x, 37)
    # The middle: panels of oak, a round window under the ceiling, and the names.
    pixel.rect(img, 192, 0, 256, foot, WOOD[0])
    for x in range(194, 446, 36):
        for y, h in ((-6, 50), (46, 62)):
            pixel.rect(img, x, y, 34, h, mix(WOOD[1], WOOD[2], 0.45))
            pixel.rect(img, x, y, 34, 1, WOOD[3])
            pixel.rect(img, x + 3, y + 4, 28, h - 8, mix(WOOD[1], WOOD[0], 0.25))
            pixel.rect(img, x + 4, y + 5, 27, h - 9, mix(WOOD[1], WOOD[2], 0.2))
    for y, tone in ((108, WOOD[0]), (109, WOOD[4]), (110, WOOD[3]), (111, WOOD[2]), (112, BRASS[2]), (113, BRASS[1]), (114, WOOD[1]), (115, WOOD[1]), (116, WOOD[1]), (117, WOOD[0]), (118, WOOD[0]), (119, WOOD[0])):
        pixel.rect(img, 192, y, 256, 1, tone)
    for x in (206, 370):  # one more floor of books, that only the ladder reaches
        put(img, rooms.shelf(4, x % 11), x, -20)
        dim_ = (XX >= x) & (XX < x + 64) & (YY < 43)
        wash(img, dim_, WOOD[0], 0.42)
        wash(img, dim_ & (YY < 20), WOOD[0], 0.3)
    window = glass.eye_window("open", 0)
    put(img, window, 288, -22)
    put(img, rooms.names_wall(), 200, 56)
    for x in (232, 291, 349, 408):
        names_light(img, x, 60)
    for x in (232, 291, 349, 408):
        green_shade(img, x, 50)
    for x in (196, 444):
        pillar(img, x, 0, foot, 14)
    for x in (68, 572):
        pillar(img, x, 0, foot, 12)
    for x in (68, 572):
        halo(img, x + 0.5, 70, 17, WELL[3], 0.24)
        put(img, things.wall_lamp("lit"), x - 8, 60)
    put(img, rooms.shelf_ladder(), 28, 56)
    put(img, rooms.shelf_ladder(), 462, 56)
    # The floor.
    floor = YY >= foot
    planks(img, rng, floor)
    carpet(img, foot)
    pixel.rect(img, 0, foot, W, 2, WOOD[0])
    wash(img, floor & (YY < foot + 6) & ((XX + YY) % 2 == 0), WOOD[0], 0.45)
    light_pool(img, floor, 320, 146, 170, 24, AMBER[3], 0.1)
    light_pool(img, floor, 74, 160, 84, 24, AMBER[3], 0.13)
    light_pool(img, floor, 562, 160, 84, 24, AMBER[3], 0.13)
    # People stay long here.
    for x, seed in ((92, 1), (512, 2)):
        put(img, rooms.reading_table(seed), x, 104)
        put(img, rooms.reading_table_light(seed, 0), x, 104)
        put(img, rooms.reading_chair(), x + 68, 104)
    put(img, rooms.flower_jar(), 312, 95)
    put(img, rooms.sea_globe(), 596, 84)
    put(img, rooms.book_cart(), 12, 102)
    return img


# The Tide-Well ---------------------------------------------------------------------------------------

WELL_X, WELL_Y = 408, 124  # the middle of the basin


def tall_arch(cx: float, half: float, top: float, low: np.ndarray | float) -> np.ndarray:
    """A window with a round head."""
    return (np.abs(XX + 0.5 - cx) < half) & (YY >= top + half) & (YY < low) | (steady.hypot(XX + 0.5 - cx, YY + 0.5 - top - half) < half) & (YY < top + half + 1)


def vault_core() -> np.ndarray:
    """The Tide-Well: a round room as high as a tower under the lagoon. The light comes from the water below, and
    the siphon sits on the core. At the left, where the warden stands, the shutters are closed and it is dusk."""
    rng = np.random.default_rng(619)
    img = pixel.new(W, H)
    curve = DX * DX
    foot = 114 + 15 * curve
    wall = YY + 0.5 < foot
    # The wall: three storeys of iron. Its rings bend up at the sides, because they are above our eyes.
    pixel.paint(img, wall, mix(IRON[1], IRON[2], 0.3))
    storey = YY + 26 * curve
    pixel.paint(img, wall & ((storey.astype(int) % 24) == 4), mix(IRON[0], IRON[1], 0.5))
    pixel.paint(img, wall & ((storey.astype(int) % 24) == 5), mix(IRON[2], IRON[3], 0.3))
    # Tall windows all around, between the ribs.
    view = lagoon_outside(rng)
    for picture, x, y in ((glass.shoal("left", 0), 300, 44), (glass.turtle("left", 0), 494, 44), (glass.ray("left", 0), 574, 30), (glass.coral_fan(), 310, 74), (glass.coral_tubes(), 500, 78),
                          (glass.coral_head(), 576, 82), (glass.shoal("right", 1), 28, 40)):
        put(view, glass.sunk(picture, 0.35), x, y)
    ribs = [-352, -254, -166, -82, 0, 82, 166, 254, 352]
    for a, b in zip(ribs, ribs[1:]):
        cx, half = 320 + (a + b) / 2, (b - a) / 2 - 16
        bend = 26 * ((cx - 320) / 320) ** 2
        shut = cx < 320
        top = 24 - bend
        frame = tall_arch(cx, half + 5, top - 5, 96.0)
        pane = tall_arch(cx, half, top, 92.0)
        for grow, tone in ((0, IRON[0]), (1, BRASS[2]), (3, BRASS[1]), (4, IRON[0])):
            pixel.paint(img, tall_arch(cx, half + 5 - grow, top - 5 + grow, 97.0 - grow), tone)
        pixel.paint(img, frame & ~tall_arch(cx, half + 3, top - 3, 94.0) & (XX < cx) & (YY < 92), BRASS[3])
        if shut:  # shutters of iron, like eyelids
            slat = (YY - int(top)) % 8
            pixel.paint(img, pane, mix(IRON[1], IRON[2], 0.45))
            pixel.paint(img, pane & (slat == 0), mix(IRON[2], IRON[3], 0.4))
            pixel.paint(img, pane & (slat == 7), IRON[0])
            pixel.paint(img, pane & (np.abs(XX + 0.5 - cx) < 1.2), IRON[0])
            pixel.paint(img, pane & (YY >= 88), BRASS[1])
        else:
            img[pane] = view[pane]
            bar = pane & ((np.abs(XX + 0.5 - cx) < 1.6) | ((YY - int(top) - 30) % 26 == 0))
            pixel.paint(img, bar, IRON[1])
            pixel.paint(img, pane & (np.abs(XX + 0.5 - cx) < 0.8), BRASS[2])
            gleam = pane & ((XX - cx + (YY - 50) * 0.8 > -10) & (XX - cx + (YY - 50) * 0.8 < -4) | (XX - cx + (YY - 50) * 0.8 > 0) & (XX - cx + (YY - 50) * 0.8 < 2)) & (YY > 34) & (YY < 76)
            wash(img, gleam, "#e8fbf8", 0.32)
    # A gallery runs around the room high above, and a ledge at its foot.
    ring = YY + 26 * curve
    for low, high, tone in ((4, 5, IRON[0]), (5, 6, BRASS[3]), (6, 8, BRASS[2]), (8, 9, BRASS[1]), (9, 13, IRON[2]), (13, 14, IRON[0])):
        pixel.paint(img, wall & (np.round(ring) >= low) & (np.round(ring) < high), tone)
    rail_ = wall & (np.round(ring) < 4)
    pixel.paint(img, rail_, TOP[1])
    pixel.paint(img, rail_ & ((XX % 16 < 2) | (np.round(ring) == -4)), BRASS[1])
    skirt = foot - YY
    for low, high, tone in ((0, 2, IRON[0]), (2, 11, IRON[2]), (11, 12, BRASS[1]), (12, 13, BRASS[3]), (13, 14, IRON[0])):
        pixel.paint(img, wall & (skirt >= low) & (skirt < high), tone)
    pixel.paint(img, wall & (skirt >= 4) & (skirt < 9) & (XX % 22 < 16), IRON[1])
    # The ribs.
    for rib in ribs[1:-1]:
        x, side = 320 + rib, (rib > 0) - (rib < 0)
        low = round(114 + 15 * (rib / 320.0) ** 2)
        k = 1 + 0.4 * (rib / 320.0) ** 2
        half = 6.5 * k
        u = (XX + 0.5 - x) / half
        body = (np.abs(u) < 1) & (YY < low)
        pixel.paint(img, (np.abs(XX + 0.5 - x) < half + 1) & (YY < low), IRON[0])
        for least, tone in ((-1, IRON[4]), (-0.7, IRON[3]), (-0.35, IRON[2]), (0.45, IRON[1])):
            pixel.paint(img, body & (u >= least), tone)
        pixel.paint(img, body & (np.abs(u) < 0.24), BRASS[2])
        pixel.paint(img, body & (u > -0.24) & (u < -0.05), BRASS[4])
        for y, tall, grow in ((low - 11, 11, 3), (60, 4, 1), (round(8 - 26 * (rib / 320.0) ** 2), 7, 3)):
            w = round(half * 2) + grow * 2
            pixel.rect(img, round(x - half) - grow - 1, y - 1, w + 2, tall + 2, BRASS[0])
            pixel.rect(img, round(x - half) - grow, y, w, tall, BRASS[2])
            pixel.rect(img, round(x - half) - grow, y, w, 1, BRASS[4])
            pixel.rect(img, round(x + half) + grow - 4, y + 1, 4, tall - 1, BRASS[1])
    # The floor, and in it the great compass.
    floor = YY + 0.5 >= foot
    plates(img, rng, floor, 15)
    pixel.paint(img, floor & (YY + 0.5 < foot + 2), IRON[0])
    wash(img, floor & (YY + 0.5 >= foot + 2) & (YY + 0.5 < foot + 6) & ((XX + YY) % 2 == 0), IRON[0], 0.45)
    dx, dy = (XX + 0.5 - 308) / 132.0, (YY + 0.5 - 190) / 38.0
    d, a = steady.hypot(dx, dy), np.degrees(steady.arctan2(dy, dx))
    gold, blue = mix(BRASS[2], PLATE[2], 0.58), mix(SEA[2], PLATE[2], 0.7)
    pixel.paint(img, floor & (d < 1) & (d > 0.76), blue)
    pixel.paint(img, floor & ((np.abs(d - 0.99) < 0.025) | (np.abs(d - 0.76) < 0.02)), gold)
    beat = np.abs(((a + 11.25) % 22.5) - 11.25)
    pixel.paint(img, floor & (d > 0.82) & (d < 0.93) & (beat * d < 1.5), PLATE[4])
    eight = np.abs(((a + 22.5) % 45) - 22.5)
    long = np.where(np.round(a / 45.0) % 2 == 0, 0.68, 0.5)
    ray = floor & (d < long) & (eight * d < 9.5 * (1 - d / long) * 0.8 + 0.4)
    pixel.paint(img, ray, blue)
    pixel.paint(img, ray & (((a + 22.5) % 45) > 22.5), gold)
    pixel.paint(img, floor & (d < 0.13), gold)
    pixel.paint(img, floor & (d < 0.08), blue)
    # The basin, full of light.
    ex, ey = (XX + 0.5 - WELL_X), (YY + 0.5 - WELL_Y)
    def bowl(rx: float, ry: float, down: float = 0) -> np.ndarray:
        return (ex / rx) ** 2 + ((ey - down) / ry) ** 2 < 1

    pixel.paint(img, bowl(142, 21, 3), IRON[0])
    pixel.paint(img, bowl(141, 20, 2.4), PLATE[1])
    pixel.paint(img, bowl(141, 20), BRASS[1])
    pixel.paint(img, bowl(140, 19.4), BRASS[3])
    pixel.paint(img, bowl(136, 18), PLATE[3])
    pixel.paint(img, bowl(130, 16.4), IRON[1])
    water = bowl(128, 15.6)
    pixel.paint(img, water, WELL[2])
    pixel.paint(img, water & bowl(96, 11.4), mix(WELL[2], WELL[3], 0.55))
    pixel.paint(img, water & bowl(60, 8), WELL[3])
    ripple = water & (np.abs(((ex / 128) ** 2 + (ey / 15.6) ** 2) * 6 % 1 - 0.5) < 0.09) & (noise(rng, XX / 7.0, YY / 1.5) > -0.1)
    pixel.paint(img, ripple, WELL[4])
    pixel.paint(img, water & ~pixel.shift(water, 0, 2), WELL[1])
    # Light rises from it, up to the gallery.
    for spread, part in ((1.0, 0.12), (0.66, 0.14), (0.34, 0.12)):
        beam = (np.abs(ex) < (126 - (WELL_Y - YY) * 0.36) * spread) & (YY < WELL_Y) & (YY >= 0)
        rim = beam & ~(pixel.shift(beam, 4, 0) & pixel.shift(beam, -4, 0))
        wash(img, beam & ~rim & ~water, WELL[3], part)
        wash(img, rim & ~water & ((XX + YY) % 2 == 0), WELL[3], part)
    # The core in its rings, asleep, and the siphon that bites into it. Its hose lies on the floor.
    left, top = WELL_X - 56, WELL_Y - 102
    hose = [(WELL_X + 41, WELL_Y - 4), (WELL_X + 58, WELL_Y + 8), (WELL_X + 96, WELL_Y + 13), (WELL_X + 150, WELL_Y + 12), (W + 10, WELL_Y + 20)]
    curve_, _ = smooth(hose, [1.0] * 5)
    tube = PAPER.limb_mask(curve_, [7.0] * len(curve_))
    slate = RAMP["slate"]
    pixel.paint(img, pixel.shift(tube, 1, 3) & ~tube & ~water & ((XX + YY) % 2 == 0), PLATE[0])
    solid(img, tube, [slate[0], slate[0], slate[1], slate[2]], 2)
    pixel.paint(img, tube & ((XX + YY // 3) % 5 == 0), slate[0])
    put(img, well.cradle("asleep", 0), left, top)
    put(img, well.siphon("running", 0), left, top)
    # Dusk where the warden stands.
    gone = ((XX + 0.5 - 170) / 142.0) ** 2 + ((YY + 0.5 - 70) / 118.0) ** 2
    dusk(img, wall, IRON[0], [(gone < 1, 0.22), (gone < 0.66, 0.2), (gone < 0.36, 0.14)])
    light_pool(img, floor & ~bowl(142, 21, 3) & ~tube, WELL_X, 140, 214, 38, WELL[3], 0.13)
    red_lamp(img, 146, 30)
    red_lamp(img, 566, 24)
    for x in (18, 588):
        put(img, things.post_lamp("dark"), x, 104)
    return img


SCENES = {"vault_lift": vault_lift, "vault_ring": vault_ring, "vault_archive": vault_archive, "vault_core": vault_core}


def main() -> None:
    """Without arguments it draws all of them. A name draws only that one, while working on it."""
    for name in sys.argv[1:] or SCENES:
        img = fit(SCENES[name]())
        pixel.save(img, f"backgrounds/{name}.png")
        print(f"{name}:", len(np.unique(img.reshape(-1, 4), axis=0)), "colors")


if __name__ == "__main__":
    main()
