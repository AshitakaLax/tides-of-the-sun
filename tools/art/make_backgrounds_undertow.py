"""Draws the four battle backgrounds of the Undertow Clockworks, 640x240.

As in `make_backgrounds.py` the ground starts at y = 120 and is calm from y = 140 to 225, and the middle
320 pixels hold the one thing that names the place. The machines are the ones of the maps, so that somebody
who fought beside the pump knows it again.
"""

from __future__ import annotations

import math
import sys

import numpy as np

import pixel
import steady
import undertow_ground  # adds the colors of the water
import undertow_things as things
import undertow_well as well
from make_backgrounds import XX, YY, noise
from make_backgrounds_cay import dashes, depth, patches, tinted
from palette import RAMPS as RAMP
from palette import mix
from rig import Rig
from scenery import H, W
from undertow_things import BRASS, BRICK, CANAL, COPPER, IRON, LINE, PIT, STONE, TOP, block, cog, disc, pipe, shaded

FLOOR_Y = 118
NIGHT = "#14222c"
WALLS = [tinted(BRICK, NIGHT, 0.72), tinted(BRICK, NIGHT, 0.55), tinted(BRICK, NIGHT, 0.38), tinted(BRICK, NIGHT, 0.2)]
PALE = [mix(IRON[1], IRON[2], 0.6), mix(IRON[2], IRON[3], 0.35), mix(IRON[2], IRON[3], 0.8), mix(IRON[3], IRON[4], 0.25), mix(IRON[3], IRON[4], 0.6)]
WET = undertow_ground.RAMP["well_water"]


def glow(lamps: list[tuple[float, float, float]]) -> np.ndarray:
    """How much light falls on each pixel: 0 is the dark, 3 is right beside a lamp."""
    light = np.full((H, W), 0.55)
    for x, y, reach in lamps:
        light = np.maximum(light, 3.2 - 2.7 * steady.hypot(XX - x, (YY - y) * 1.15) / reach)
    return light


def bricks(img: np.ndarray, area: np.ndarray, rng: np.random.Generator, light: np.ndarray) -> None:
    """An old wall in running bond. Every brick has one tone, picked by the light that reaches it."""
    row = YY // 6
    col = (XX + (row % 2) * 7 + 7) // 14
    mid_x, mid_y = np.clip(col * 14 - (row % 2) * 7, 0, W - 1), np.clip(row * 6 + 3, 0, H - 1)
    chance = rng.random((H // 6 + 2, W // 14 + 3))[row, col]
    level = np.clip(np.floor(light[mid_y, mid_x] + chance * 0.9 - 0.3), 0, 3).astype(int)
    for i, ramp in enumerate(WALLS):
        here = area & (level == i)
        pixel.paint(img, here, ramp[2])
        pixel.paint(img, here & (chance > 0.72), mix(ramp[1], ramp[2], 0.5))
        pixel.paint(img, here & (chance < 0.12), ramp[3])
        pixel.paint(img, here & (YY % 6 == 0), mix(ramp[2], ramp[3], 0.6))
        pixel.paint(img, here & ((YY % 6 == 5) | ((XX + (row % 2) * 7 + 7) % 14 == 13)), ramp[0])


def iron_floor(img: np.ndarray, rng: np.random.Generator, area: np.ndarray, bright: tuple[float, float] = (320, 0.0)) -> None:
    """Plates in perspective: joints that run together at the horizon, few rivets, one soft patch of light."""
    near, u, v = depth(FLOOR_Y)
    pixel.paint(img, area, PALE[1])
    shine = 1 - steady.hypot((XX - bright[0]) / 250.0, (YY - 176) / 56.0) + 0.16 * noise(rng, u * 0.8, v * 1.4)
    patches(img, area, shine, [PALE[1], PALE[2], PALE[3]], [0.0, 0.52])
    plate_u, plate_v = np.floor(u * 0.62 + 40), np.floor(v * 1.35)
    side = plate_u != np.roll(plate_u, 1, axis=1)
    across = plate_v != np.roll(plate_v, 1, axis=0)
    pixel.paint(img, area & (side | across), PALE[0])
    pixel.paint(img, area & np.roll(across, 1, axis=0) & ~across & (YY > 130), mix(PALE[2], PALE[3], 0.5))
    dashes(img, area, rng, [PALE[1], mix(PALE[1], PALE[2], 0.5)], 70, (3, 9), FLOOR_Y + 6)
    # The wall throws a shadow on the first plates.
    pixel.paint(img, area & (YY < FLOOR_Y + 3), IRON[1])
    pixel.paint(img, area & (YY >= FLOOR_Y + 3) & (YY < FLOOR_Y + 7) & ((XX + YY) % 2 == 0), IRON[1])


def corners(img: np.ndarray) -> None:
    """The corners at the bottom lie in the dark, in steps."""
    d = steady.hypot((XX - 320) / 360.0, (YY - 150) / 118.0)
    low = (YY > 170) | (np.abs(XX - 320) > 250) & (YY > FLOOR_Y)
    pixel.paint(img, low & (d > 0.93) & ((XX + YY) % 2 == 0), IRON[1])
    pixel.paint(img, low & (d > 1.03), IRON[1])


def pillar(img: np.ndarray, x: int, w: int, light: float) -> None:
    """A pier of dressed stone with a brass band."""
    ramp = tinted(STONE, NIGHT, 0.55 - 0.35 * light)
    for y in range(0, FLOOR_Y + 2, 14):
        block(img, x, y, w, 14, [ramp[0], ramp[1], ramp[2], ramp[3]])
    block(img, x - 3, 40, w + 6, 6, [ramp[0], ramp[1], ramp[3], ramp[4]])
    block(img, x - 4, FLOOR_Y - 8, w + 8, 11, [ramp[0], ramp[1], ramp[2], ramp[3]])
    pixel.rect(img, x - 3, 42, w + 6, 2, mix(BRASS[2], NIGHT, 0.4 - 0.3 * light))


def arch(img: np.ndarray, cx: float, half: float, top: float, spring: float) -> None:
    """The ceiling closes in a flat arch between two piers. What is above it is dark, with a rim of stones."""
    inside = np.abs(XX + 0.5 - cx) < half
    rise = np.where(inside, spring - (spring - top) * np.sqrt(np.clip(1 - ((XX + 0.5 - cx) / half) ** 2, 0, 1)), 0)
    above = inside & (YY < rise)
    band = inside & (YY >= rise - 9) & (YY < rise)
    pixel.paint(img, above, TOP[1])
    stone = tinted(STONE, NIGHT, 0.5)
    pixel.paint(img, band, stone[2])
    angle = np.degrees(steady.arctan2(YY - spring, (XX + 0.5 - cx) * (spring - top) / half))
    pixel.paint(img, band & (np.abs((angle / 7.5) % 1) < 0.14), stone[0])
    pixel.paint(img, band & (YY < rise - 7.6), stone[3])
    pixel.paint(img, inside & (YY >= rise) & (YY < rise + 2), stone[0])


def put(img: np.ndarray, piece: np.ndarray, x: int, foot: int) -> None:
    """Stands a thing of the maps on the row `foot`."""
    pixel.over(img, piece, x, foot - piece.shape[0])


def lamp(img: np.ndarray, x: int, y: int) -> None:
    pixel.over(img, things.hanging_lamp(), x, y)
    light = things.lamp_light(1)
    pixel.over(img, light, x + 8 - light.shape[1] // 2, y)


def undertow_entry() -> np.ndarray:
    """The pump room: the stair up to the tower, the bell ropes, the great pump and its boiler."""
    rng = np.random.default_rng(71)
    img = pixel.new(W, H)
    light = glow([(118, 60, 74), (262, 58, 84), (440, 70, 92), (585, 60, 74)])
    wall = YY < FLOOR_Y
    bricks(img, wall, rng, light)
    ground = YY >= FLOOR_Y
    iron_floor(img, rng, ground, (330, 0))
    for cx in (0, 640):
        arch(img, cx, 146, 14, 52)
    arch(img, 320, 150, 8, 52)
    for x, y, long, thick, ramp in ((0, 74, 640, 8, COPPER), (0, 88, 640, 5, RAMP["verdigris"])):
        pipe(img, x, y, long, thick, tinted(ramp, NIGHT, 0.25))
        for at in range(18, W, 74):
            things.flange(img, at, y, thick, tinted(BRASS, NIGHT, 0.2))
    for x in (148, 470):
        pillar(img, x, 22, 0.6)
    lamp(img, 110, 34)
    lamp(img, 254, 30)
    lamp(img, 577, 34)
    # The stair and the ropes, left of the middle.
    stair = things.iron_stair()
    pixel.over(img, stair[28:62], 178, 0)  # one turn is 60 pixels high, and it goes on through the ceiling
    put(img, stair, 178, 128)
    ropes = things.bell_ropes()
    pixel.over(img, ropes, 262, 30)
    pixel.over(img, ropes[:32], 262, 6)
    # The pump, larger than the one a map can hold: a flywheel, a beam and two cylinders.
    f = Rig(W, H)
    wheel = pixel.new(W, H)
    cog(wheel, 350, 76, 38, 20, 6, IRON, 12, 5, BRASS, 5)
    layers = [f.layer(wheel)]
    for i, x in enumerate((392, 414)):
        body = pixel.new(W, H)
        rod = 22 if i == 0 else 40
        pixel.rect(body, x + 7, rod, 4, 74 - rod, RAMP["steel"][2])
        pixel.rect(body, x + 7, rod, 1, 74 - rod, RAMP["steel"][3])
        block(body, x + 2, rod - 6, 14, 7, BRASS)
        for k, shade in enumerate("123443332222111111"):
            pixel.rect(body, x + k, 74, 1, 44, COPPER[int(shade)])
        block(body, x - 1, 72, 20, 5, BRASS)
        block(body, x - 1, 108, 20, 6, BRASS)
        layers.append(f.layer(body))
    layers.append(f.limb([(350 + 16, 76 - 12), (401, 22)], [5, 5], "steel"))
    base = pixel.new(W, H)
    block(base, 312, 112, 128, 14, IRON)
    pixel.rect(base, 312, 119, 128, 1, IRON[1])
    for x in range(317, 438, 9):
        pixel.put(base, x, 115, BRASS[2])
    layers.append(f.layer(base))
    pixel.over(img, pixel.stack(layers, LINE), 0, 0)
    pixel.over(img, things.gauges(1), 440, 50)
    f_pipe = pixel.new(W, H)
    pipe(f_pipe, 545, 0, 70, 8, COPPER, True)
    things.flange(f_pipe, 545, 30, 8, BRASS, True)
    pixel.over(img, pixel.stack([f.layer(f_pipe)], LINE), 0, 0)
    put(img, things.boiler(), 500, 126)
    fire = things.boiler_light(1)
    put(img, fire, 500 + 32 - fire.shape[1] // 2, 126)
    put(img, things.gear_train(1), 28, 112)
    put(img, things.crates(), 84, 132)
    put(img, things.barrel(), 126, 130)
    put(img, things.barrel(), 600, 134)
    put(img, things.fallen_gear(), 566, 136)
    corners(img)
    put(img, things.floor_pipe(), 22, 226)
    put(img, things.crates(), 588, 232)
    return img


def undertow_gears() -> np.ndarray:
    """The Gear Hall: wheels behind wheels down into the dark, and an iron ledge in front of them."""
    rng = np.random.default_rng(72)
    img = pixel.new(W, H)
    pixel.paint(img, np.ones((H, W), bool), PIT[1])
    pixel.paint(img, YY < 34, PIT[2])
    pixel.paint(img, (YY == 34) & (XX % 2 == 0), PIT[2])
    far = tinted(IRON, PIT[2], 0.8)
    middle = tinted(IRON, PIT[2], 0.55)
    for x, y, r, teeth, turn in ((70, 26, 58, 26, 3), (206, 96, 50, 24, 8), (452, 100, 56, 26, 2), (566, 18, 62, 28, 9)):
        wheel = pixel.new(W, H)
        cog(wheel, x, y, r, teeth, 6, far, turn, 6, far, 6)
        pixel.over(img, wheel, 0, 0)
    # Bridges far below, with the light of a few lamps.
    for x0, x1, y in ((0, 150, 88), (500, 640, 82), (236, 268, 60), (384, 420, 46)):
        pixel.rect(img, x0, y, x1 - x0, 4, middle[2])
        pixel.rect(img, x0, y, x1 - x0, 1, middle[3])
        for x in range(x0 + 4, x1, 9):
            pixel.rect(img, x, y - 7, 1, 7, middle[2])
        pixel.rect(img, x0, y - 8, x1 - x0, 1, middle[3])
    for x, y in ((34, 74), (112, 74), (526, 68), (606, 68), (252, 46), (402, 32)):
        pixel.paint(img, disc(img, x + 0.5, y + 0.5, 6) & ((XX + YY) % 2 == 0), RAMP["amber"][1])
        pixel.rect(img, x - 1, y - 1, 3, 4, RAMP["amber"][3])
        pixel.rect(img, x, y, 1, 2, "#fff4cf")
    f = Rig(W, H)
    layers = []
    for x, y, r, teeth, spokes, turn, ramp, wide in ((132, 58, 44, 18, 5, 6, tinted(COPPER, NIGHT, 0.35), 6), (508, 62, 46, 18, 5, 0, tinted(COPPER, NIGHT, 0.35), 6),
                                                     (232, 38, 30, 14, 5, 12, tinted(IRON, NIGHT, 0.15), 5), (412, 34, 32, 14, 5, 4, tinted(IRON, NIGHT, 0.15), 5)):
        wheel = pixel.new(W, H)
        cog(wheel, x, y, r, teeth, spokes, ramp, turn, wide, tinted(BRASS, NIGHT, 0.15), 5)
        layers.append(f.layer(wheel))
    great = pixel.new(W, H)
    gold = tinted(BRASS, NIGHT, 0.16)
    cog(great, 322, 74, 70, 24, 8, gold, 5, 8, tinted(COPPER, NIGHT, 0.1), 9)
    d = steady.hypot(XX + 0.5 - 322, YY + 0.5 - 74)
    solid = great[..., 3] > 0
    pixel.paint(great, solid & (np.abs(d - 27) < 3.4), gold[2])  # a ring that ties the spokes together
    pixel.paint(great, solid & (np.abs(d - 30.4) < 0.6), gold[1])
    pixel.paint(great, solid & (np.abs(d - 23.4) < 0.6), gold[3])
    pixel.paint(great, solid & (d > 34) & (d < 53) & (YY > 74) & ((XX + YY) % 2 == 0), gold[1])  # the lower half lies in the dark
    for i in range(24):
        t = math.radians(5 + i * 15)
        x, y = int(322 + steady.cos(t) * 57.5), int(74 + steady.sin(t) * 57.5)
        if y < FLOOR_Y - 4:
            pixel.rect(great, x, y, 2, 2, gold[1])
            pixel.put(great, x, y, gold[4])
    layers.append(f.layer(great))
    pixel.over(img, pixel.stack(layers, LINE), 0, 0)
    for x, y, hook in ((180, 0, False), (184, 26, True), (464, 0, False), (460, 20, False), (28, 0, True), (612, 0, True)):
        pixel.over(img, things.chains(hook), x, y)
    # The ledge: a lip of bright iron over the drop.
    ground = YY >= FLOOR_Y
    iron_floor(img, rng, ground)
    pixel.rect(img, 0, FLOOR_Y - 1, W, 1, IRON[0])
    pixel.rect(img, 0, FLOOR_Y, W, 1, IRON[4])
    pixel.rect(img, 0, FLOOR_Y + 1, W, 2, IRON[3])
    pixel.rect(img, 0, FLOOR_Y + 3, W, 1, IRON[1])
    for x in range(6, W, 24):
        pixel.put(img, x, FLOOR_Y + 1, BRASS[3])
    for x in range(286, 358, 6):  # where the arm of the great wheel comes in
        for k in range(4):
            pixel.rect(img, x + k // 2, FLOOR_Y + 5 + k, 4, 1, BRASS[2] if (x // 6) % 2 else IRON[0])
    rail = things.railing(3)
    for x in (0, 48, 96, 144, 192, 400, 448, 496, 544, 592):
        put(img, rail, x, FLOOR_Y + 4)
    for x in (246, 380):
        put(img, things.lamp_post(), x, 132)
        halo = things.post_light(1)
        put(img, halo, x + 8 - halo.shape[1] // 2, 132)
    corners(img)
    put(img, things.fallen_gear(), 30, 228)
    put(img, things.tools_box(), 590, 226)
    return img


def undertow_canal() -> np.ndarray:
    """The Tide Canal: a tunnel in the wall, bronze fish that pour, and a stone quay in front of the water."""
    rng = np.random.default_rng(73)
    img = pixel.new(W, H)
    light = glow([(170, 34, 78), (470, 34, 78), (30, 34, 70), (610, 34, 70)])
    shore, quay = 84, 112
    bricks(img, YY < shore, rng, light)
    pixel.paint(img, YY < 9, TOP[1])
    stone = tinted(STONE, NIGHT, 0.35)
    for x in range(-6, W, 30):
        block(img, x, 9, 30, 7, [stone[0], stone[1], stone[2], stone[3]])
    # The wet foot of the wall.
    for x in range(-10, W, 22):
        block(img, x, 68, 22, 8, [stone[0], stone[1], stone[2], stone[3]])
        block(img, x + 11, 76, 22, 8, [stone[0], stone[0], stone[1], stone[2]])
    slime = 74 + np.array([0, 1, 3, 4, 3, 1, 0, 0, 2, 5, 4, 2, 1, 1, 0, 0])[(XX // 2) % 16]
    pixel.paint(img, (YY >= slime) & (YY < shore), mix(RAMP["verdigris"][0], stone[0], 0.3))
    # The tunnel: a ring of stones, and rings of dark that lead the eye down it.
    for r, color in ((58, None), (46, PIT[2]), (36, PIT[1]), (24, PIT[0])):
        ring = (steady.hypot((XX + 0.5 - 320) / 1.12, YY + 0.5 - 72) < r) & (YY < shore)
        ring |= (np.abs(XX + 0.5 - 320) < r * 1.12) & (YY >= 72) & (YY < shore)
        if color:
            pixel.paint(img, ring, color)
        else:
            ramp = tinted(STONE, NIGHT, 0.12)
            pixel.paint(img, ring, ramp[2])
            a = np.degrees(steady.arctan2(YY - 72, (XX + 0.5 - 320) / 1.12))
            pixel.paint(img, ring & (np.floor(a / 11.25) % 2 == 0), mix(ramp[2], ramp[3], 0.5))
            pixel.paint(img, ring & (np.abs((a / 11.25) % 1) < 0.1), ramp[0])
            pixel.paint(img, ring & ~pixel.shift(ring, 1, 1), ramp[4])
            pixel.paint(img, pixel.grow(ring) & ~ring & (YY < shore), LINE_DARK)
    for x in range(286, 356, 11):  # the grille, half up
        pixel.rect(img, x, 26, 3, 24, IRON[1])
        pixel.rect(img, x, 26, 1, 24, IRON[2])
        pixel.rect(img, x + 1, 50, 1, 3, IRON[1])
    pixel.rect(img, 280, 36, 80, 3, IRON[1])
    key = pixel.new(W, H)
    cog(key, 320, 14, 13, 12, 5, BRASS, 0, 3, COPPER, 2)
    pixel.over(img, pixel.stack([Rig(W, H).layer(key)], LINE), 0, 0)
    # Water, darker under the wall.
    water = (YY >= shore) & (YY < quay)
    pixel.paint(img, water, CANAL[2])
    pixel.paint(img, water & (YY < shore + 6), CANAL[1])
    pixel.paint(img, water & (YY >= shore + 6) & (YY < shore + 8) & ((XX // 2 + YY) % 2 == 0), CANAL[1])
    pixel.paint(img, water & (np.abs(XX - 320) < 48) & (YY < shore + 11), CANAL[0])
    for _ in range(190):
        x, y, n = int(rng.integers(0, W)), int(rng.integers(shore + 2, quay - 1)), int(rng.integers(3, 13))
        pixel.paint(img, water & (YY == y) & (XX >= x) & (XX < x + n), CANAL[3] if rng.random() < 0.72 else CANAL[4])
    for x in (30, 170, 470, 610):  # lamps in the water
        for y in range(shore + 5, quay - 2, 3):
            pixel.rect(img, x - 5 + (y % 4), y, 9, 1, RAMP["amber"][2])
    for x in (30, 170, 470, 610):
        lamp(img, x - 8, 20)
    for x in (212, 396):
        fall = things.outfall(1)
        pixel.over(img, fall, x, 50)
    for x in (86, 500):
        pixel.over(img, things.outfall(2), x, 50)
    gauge = things.tide_gauge(1)
    raft = things.raft(3, 2, 0)
    pixel.over(img, raft[:22], 112, 92)
    # The quay, with a rim of stone.
    ground = YY >= quay
    iron_floor(img, rng, ground)
    for x in range(-8, W, 26):
        block(img, x, quay, 26, 10, STONE)
    pixel.rect(img, 0, quay - 1, W, 1, STONE[0])
    pixel.rect(img, 0, quay, W, 1, STONE[4])
    pixel.rect(img, 0, quay + 10, W, 2, IRON[0])
    pixel.paint(img, (YY >= quay + 12) & (YY < quay + 15) & ((XX + YY) % 2 == 0), IRON[1])
    put(img, things.valve(True, 1), 540, 132)
    put(img, gauge, 572, 134)
    put(img, things.valve(False, 1), 588, 132)
    put(img, things.lamp_post(), 62, 132)
    halo = things.post_light(1)
    put(img, halo, 70 - halo.shape[1] // 2, 132)
    corners(img)
    put(img, things.barrel(), 14, 226)
    put(img, things.barrel(), 32, 230)
    put(img, things.crates(), 590, 230)
    return img


LINE_DARK = STONE[0]


def undertow_well() -> np.ndarray:
    """The Tide-Well: the sleeping core and its siphon on the right of the middle, and on the left the hole
    in the vault through which the crane has come. The column at x = 310 stays empty for the hook."""
    rng = np.random.default_rng(74)
    img = pixel.new(W, H)
    light = glow([(408, 74, 110), (208, 30, 96), (40, 62, 66), (600, 62, 66)])
    bricks(img, YY < FLOOR_Y, rng, light)
    ground = YY >= FLOOR_Y
    iron_floor(img, rng, ground, (330, 0))
    pixel.paint(img, YY < 8, TOP[1])
    stone = tinted(STONE, NIGHT, 0.4)
    for x in range(-12, W, 32):
        block(img, x, 8, 32, 8, [stone[0], stone[1], stone[2], stone[3]])
        block(img, x + 16, FLOOR_Y - 9, 32, 9, [stone[0], stone[1], stone[2], stone[3]])
    # A round room: the piers stand closer together toward the sides.
    for x, w in ((4, 12), (62, 16), (130, 20), (490, 20), (562, 16), (624, 12)):
        pillar(img, x, w, 0.35)
    # The hole in the vault and the light of the harbor in it.
    a = steady.arctan2(YY - 6, XX - 212)
    d = steady.hypot((XX + 0.5 - 212) / 62, (YY + 0.5) / 34) + 0.07 * steady.sin(a * 11 + 1) + 0.05 * steady.sin(a * 23)
    pixel.paint(img, d < 1.0, BRICK[1])
    pixel.paint(img, (d < 1.0) & (YY % 6 == 5), BRICK[0])
    pixel.paint(img, (d < 1.0) & (YY % 6 == 0) & (YY > 12), BRICK[3])
    sky = d < 0.84
    pixel.paint(img, sky, "#5f8b99")
    pixel.paint(img, sky & (d < 0.7), "#86aeb4")
    pixel.paint(img, sky & (YY < 8), "#b0cfca")
    pixel.paint(img, sky & (YY == 8) & (XX % 2 == 0), "#b0cfca")
    beam = (YY < 150) & (np.abs(XX - 212 + YY * 0.06) < 40 + YY * 0.12) & (d >= 1.0) & (YY < FLOOR_Y)
    pixel.paint(img, beam & ((XX + YY) % 4 == 0) & (YY % 2 == 0), mix(BRICK[2], "#93b9bb", 0.45))
    spot = steady.hypot((XX - 206) / 66.0, (YY - 128) / 7.0) < 1
    pixel.paint(img, spot & ground & ((XX + YY) % 2 == 0), PALE[4])
    for x, y in ((150, 126), (246, 130)):
        put(img, well.rubble(), x, y)
    # The basin and the cradle in it.
    pool = steady.hypot((XX + 0.5 - 408) / 84.0, (YY + 0.5 - 122) / 11.0)
    pixel.paint(img, pool < 1.12, IRON[0])
    pixel.paint(img, pool < 1.08, BRASS[2])
    pixel.paint(img, (pool < 1.08) & (YY > 122), BRASS[3])
    pixel.paint(img, pool < 1.03, STONE[3])
    pixel.paint(img, pool < 0.96, WET[1])
    pixel.paint(img, (pool < 0.96) & (YY > 116), WET[2])
    for _ in range(46):
        x, y, n = int(rng.integers(326, 484)), int(rng.integers(113, 133)), int(rng.integers(3, 11))
        pixel.paint(img, (pool < 0.94) & (YY == y) & (XX >= x) & (XX < x + n), WET[3])
    pixel.over(img, well.cradle("asleep", 0), 352, 15)
    pixel.over(img, well.siphon("running", 0), 352, 15)
    # Light of the water on the wall behind it.
    for x, y in ((96, 26), (536, 26)):
        lamp(img, x, y)
    for x in (516, 534):
        pixel.over(img, things.riser()[8:56], x, 16)
        put(img, things.riser(), x, 122)
    put(img, things.wall_gear(3, 1, tinted(BRASS, NIGHT, 0.25), 15, 5), 576, 86)
    put(img, things.wall_gear(3, 0, tinted(COPPER, NIGHT, 0.25), 15, 5), 20, 86)
    # The sign in the floor, worn nearly flat.
    near, u, v = depth(FLOOR_Y)
    ring = steady.hypot((XX - 310) / 150.0, (YY - 186) / 40.0)
    pixel.paint(img, (np.abs(ring - 1) < 0.028) & ground, PALE[1])
    pixel.paint(img, (np.abs(ring - 0.86) < 0.014) & ground, PALE[1])
    angle = np.degrees(steady.arctan2((YY - 186) / 40.0, (XX - 310) / 150.0))
    pixel.paint(img, (ring > 1.02) & (ring < 1.1) & (np.abs((angle / 15) % 1 - 0.5) < 0.25), PALE[1])
    corners(img)
    return img


SCENES = {"undertow_entry": undertow_entry, "undertow_gears": undertow_gears, "undertow_canal": undertow_canal, "undertow_well": undertow_well}


def main() -> None:
    """Without arguments it draws all of them. A name draws only that one, while working on it."""
    for name in sys.argv[1:] or SCENES:
        img = SCENES[name]()
        pixel.save(img, f"backgrounds/{name}.png")
        print(f"{name}:", len(np.unique(img.reshape(-1, 4), axis=0)), "colors")


if __name__ == "__main__":
    main()
