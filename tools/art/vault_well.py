"""The Tide-Well under the Causeway: the Tideglass Core in its rings of brass, the fourth siphon, the light on the
water, the sign in the floor, and the round door that asks for a word."""

from __future__ import annotations

import math

import numpy as np

import cave_things as cave
import pixel
import steady
from rig import Rig
from undertow_things import block, disc, ellipse, tiles
from vault_things import BRASS, IRON, LINE, PLATE, RED, SEA, SHAFT, WELL, bolts, done, mix

SIZE = 112  # the cradle and the siphon share one frame, so they are placed on the same spot
CX, CY = 56.0, 48.0  # the middle of the core
DULL = [IRON[0], "#2b4257", "#46667a", "#6b8b99", "#93adb4"]


# The core ----------------------------------------------------------------------------------------------

def tideglass(ramp: list[str]) -> np.ndarray:
    """A crystal as clear as shallow water: one tall blade, and two small ones that grew at its foot."""
    img = pixel.new(SIZE, SIZE)
    f = Rig(SIZE, SIZE)

    def blade(cx: float, top: float, foot: float, half: float, lean: float) -> None:
        def at(x: float, y: float) -> tuple[float, float]:
            return cx + x + lean * (foot - y) / 10, y
        a, b = top + (foot - top) * 0.24, top + (foot - top) * 0.7
        left, right = [at(-half, a), at(-half * 0.8, b)], [at(half, a + 2), at(half * 0.84, b - 2)]
        ridge, second = [at(-half * 0.25, a + 4), at(-half * 0.2, b + 3)], [at(half * 0.5, a + 5), at(half * 0.44, b + 1)]
        peak, point = at(0, top), at(0, foot)
        pixel.paint(img, pixel.poly(SIZE, SIZE, [peak] + right + [point] + left[::-1]), ramp[2])
        pixel.paint(img, pixel.poly(SIZE, SIZE, [peak, ridge[0], ridge[1], point] + left[::-1]), ramp[3])
        pixel.paint(img, pixel.poly(SIZE, SIZE, [second[0], right[0], right[1], point, second[1]]), ramp[1])
        pixel.paint(img, pixel.poly(SIZE, SIZE, [peak, right[0], second[0], ridge[0]]), mix(ramp[2], ramp[3], 0.5))
        for p, q, tone in ((peak, ridge[0], 4), (ridge[0], ridge[1], 4), (ridge[0], second[0], 4), (ridge[1], point, 3)):
            pixel.paint(img, f.stroke(p, q), ramp[tone])

    blade(CX - 9, CY - 4, CY + 27, 5, -1.6)
    blade(CX + 10, CY - 1, CY + 26, 4.4, 1.8)
    blade(CX, CY - 30, CY + 29, 11, 0)
    return img


def ring_mask(rx: float, ry: float, tilt: float, thick: float) -> np.ndarray:
    yy, xx = np.mgrid[0:SIZE, 0:SIZE]
    t = math.radians(tilt)
    dx, dy = xx + 0.5 - CX, yy + 0.5 - CY
    x, y = dx * steady.cos(t) + dy * steady.sin(t), dy * steady.cos(t) - dx * steady.sin(t)
    out = steady.hypot(x / rx, y / ry) <= 1
    return out & ~(steady.hypot(x / (rx - thick), y / max(0.5, ry - thick)) <= 1)


def rings(front: bool, turn: int) -> list[np.ndarray]:
    """Rings of brass like those on a chart of the stars. Half of each lies behind the core, half before it."""
    f = Rig(SIZE, SIZE)
    yy, _ = np.mgrid[0:SIZE, 0:SIZE]
    out = []
    for rx, ry, tilt, thick in ((43, 43, 0, 4), (39, 12, -20 + turn, 3.2), (36, 10, 28 - turn, 3)):
        whole = ring_mask(rx, ry, tilt, thick)
        if ry == rx:
            if front:
                continue
            part = whole
        else:
            t = math.radians(tilt)
            xx = np.mgrid[0:SIZE, 0:SIZE][1]
            low = (yy + 0.5 - CY) * steady.cos(t) - (xx + 0.5 - CX) * steady.sin(t) > 0
            part = whole & (low if front else ~low)
        out.append(f.layer(f.tone(part, BRASS, 1, 1)))
    return out


def cradle(state: str, frame: int) -> np.ndarray:
    """A pier in the water with two arms of iron, and between them the rings that hold the core. `empty`, `asleep`
    or `awake`. While it is awake the rings swing."""
    f = Rig(SIZE, SIZE)
    awake = state == "awake"
    turn = (0, 3, 5, 3)[frame] if awake else 0
    yy, xx = np.mgrid[0:SIZE, 0:SIZE]
    layers = []
    for way in (-1, 1):
        layers.append(f.limb([(CX + way * 12, 98), (CX + way * 32, 88), (CX + way * 46, 70), (CX + way * 48, 48)], [12, 11, 9, 7], "vault_iron", lit=2, dark=2))
        rib = f.limb_mask([(CX + way * 14, 97), (CX + way * 32, 87), (CX + way * 45, 70), (CX + way * 48, 50)], [3, 3, 3, 3])
        layers.append(f.layer(f.tone(rib, BRASS), line=False))
        knob = pixel.new(SIZE, SIZE)
        pixel.paint(knob, disc(knob, CX + way * 46, 48, 5), BRASS[2])
        pixel.paint(knob, disc(knob, CX + way * 46 - 1, 47, 3), BRASS[3])
        layers.append(f.layer(knob))
    layers += rings(False, turn)
    if state != "empty":
        ramp = WELL if awake else DULL
        layers.append(pixel.inner_line(tideglass(ramp), LINE | {pixel.rgb(c): ramp[0] for c in ramp}))
    layers += rings(True, turn)
    cap = f.limb([(CX, 2), (CX, 7)], [3, 7], "crown_brass")
    layers.append(cap)
    pier = pixel.new(SIZE, SIZE)
    drum = np.zeros((SIZE, SIZE), bool)
    for y in range(94, 104):
        drum |= ellipse(pier, CX, y, 30, 7.4)
    side = (xx + 0.5 - CX) / 30
    pixel.paint(pier, drum, PLATE[2])
    pixel.paint(pier, drum & (side < -0.35), PLATE[3])
    pixel.paint(pier, drum & (side > 0.4), PLATE[1])
    pixel.paint(pier, drum & (yy > 99) & ~pixel.shift(drum, 0, -4), BRASS[1])
    top = ellipse(pier, CX, 94, 30, 7.4)
    pixel.paint(pier, pixel.shift(top, 0, 2) & ~top, PLATE[1])
    pixel.paint(pier, top, PLATE[3])
    pixel.paint(pier, top & ~ellipse(pier, CX + 0.4, 95, 29.6, 7), PLATE[4])
    pixel.paint(pier, ellipse(pier, CX, 94, 21, 4.6), BRASS[1])
    pixel.paint(pier, ellipse(pier, CX, 94, 20, 4), WELL[1] if awake else IRON[1])
    pixel.paint(pier, ellipse(pier, CX, 94.4, 14, 2.6), WELL[3] if awake else IRON[0])
    layers.append(f.layer(pier))
    out = pixel.stack(layers, LINE)
    foam = ellipse(out, CX, 104, 34 + frame % 2, 7.6) & (out[..., 3] == 0) & (yy > 100)
    pixel.paint(out, foam & ((xx + yy * 2 + frame * 2) % 7 < 5), WELL[3])
    return out


SPARKS = (((52, 30), (61, 52), (49, 62)), ((57, 24), (50, 46), (64, 58)), ((54, 38), (62, 40), (47, 55)), ((59, 33), (52, 58), (66, 62)))


def cradle_light(frame: int) -> np.ndarray:
    """The light of the core that is awake: rays that turn slowly, and sparks in the glass."""
    img = pixel.new(SIZE, SIZE)
    for i in range(24):
        t = math.radians(i * 15 + frame * 3.75)
        for k in range(47 if i % 2 else 46, 52 if i % 2 else 60, 2):
            x, y = int(CX + steady.cos(t) * k), int(CY + steady.sin(t) * k)
            if y < 88:
                pixel.put(img, x, y, WELL[4] if k < 50 else WELL[3])
    for x, y in SPARKS[frame]:
        pixel.grid(img, x - 1, y - 1, ".w.\nwww\n.w.", {"w": "#ffffff"})
    return img


def siphon(state: str, frame: int) -> np.ndarray:
    """The fourth siphon, the same make as the others, with the same mark. `running`: it bites into the core.
    `broken`: it has slid down, and its collar lies on the pier."""
    out = pixel.new(SIZE, SIZE)
    if state == "running":
        f = Rig(SIZE, SIZE)  # one more piece of its pipe reaches the hose on the floor
        pixel.over(out, pixel.stack([f.limb([(98, 88), (96, 99)], [5, 5], "slate")], LINE))
        pixel.over(out, pixel.stack(cave.siphon(Rig(96, 96), frame), LINE), 8, 7)
        return out
    f = Rig(SIZE, SIZE)
    layers = [f.limb([(100, 50), (92, 56), (88, 68), (92, 80), (98, 88), (100, 98)], [4.6, 5, 5, 5, 5, 5], "slate"),
              f.limb([(90, 56), (82, 62), (80, 72), (84, 80)], [7, 6.4, 5, 2], "iron")]
    out = pixel.stack(layers, LINE)
    piece = cave.siphon_cracked()
    piece[(piece[..., :3] == np.array(pixel.rgb("#2f4a4c"))).all(axis=2)] = 0  # without its shadow on the cave's floor
    pixel.over(out, piece, 40, 80)
    return out


def well_shine(frame: int) -> np.ndarray:
    """The light of the core on the water around its pier."""
    img = tiles(8, 4)
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    far = steady.hypot((xx + 0.5 - w / 2) / (w / 2), (yy + 0.5 - h / 2) / (h / 2))
    ring = (far * 12 + frame * 0.75) % 3 < 1
    pixel.paint(img, (far < 1) & (far > 0.4) & ring & ((xx + yy * 3 + frame) % 5 < 2), WELL[3])
    pixel.paint(img, (far < 0.8) & (far > 0.4) & ring & ((xx * 3 + yy * 5 + frame) % 17 < 2), WELL[4])
    return img


def seal() -> np.ndarray:
    """The great sign in the floor before the well: a ring, a compass of waves, and hands all around that hold
    each other."""
    img = tiles(8, 5)
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    dx, dy = (xx + 0.5 - 64) / 62.0, (yy + 0.5 - 40) / 38.0
    d, a = steady.hypot(dx, dy), np.degrees(steady.arctan2(dy, dx))
    dark, soft = mix(PLATE[1], PLATE[2], 0.35), mix(BRASS[1], PLATE[2], 0.35)
    ring = (d < 0.99) & (d > 0.92) | (d < 0.74) & (d > 0.68)
    pixel.paint(img, (d < 0.92) & (d >= 0.74), dark)
    pixel.paint(img, ring, soft)
    pixel.paint(img, ring & (dx + dy < -0.5), mix(BRASS[2], PLATE[2], 0.25))
    for k in range(16):  # small people hand in hand
        t = math.radians(k * 22.5 + 11.25)
        x, y = 64 + steady.cos(t) * 51.4, 40 + steady.sin(t) * 31.4
        pixel.paint(img, disc(img, x, y - 2, 1.6), PLATE[4])
        pixel.rect(img, int(x) - 3, int(y), 7, 1, PLATE[4])
        pixel.rect(img, int(x) - 1, int(y), 3, 4, PLATE[4])
    turn = (a + 22.5) % 45 - 22.5
    ray = (d > 0.2) & (d < 0.62) & (np.abs(turn) * d < (0.66 - d) * 15)
    pixel.paint(img, ray, dark)
    pixel.paint(img, ray & (turn < 0), soft)
    pixel.paint(img, d < 0.2, soft)
    pixel.paint(img, d < 0.16, dark)
    pixel.paint(img, d < 0.09, soft)
    return img


# The door of the core ---------------------------------------------------------------------------------

GLYPHS = ["kk\nk.\nkk", "k.\nkk\nk.", "kk\n.k\n.k", ".k\nkk\n.k", "kk\nkk\n..", "k.\n.k\nk."]


def core_door(state: str) -> np.ndarray:
    """A round door as high as four people, set in the wall: rings of signs that turn, five windows for five
    letters, and a sign that one has to look at twice. `open`: it has rolled aside into the wall."""
    img = tiles(6, 5)
    w, h = 96, 80
    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy = 48.0, 40.0
    d, a = steady.hypot(xx + 0.5 - cx, yy + 0.5 - cy), np.degrees(steady.arctan2(yy + 0.5 - cy, xx + 0.5 - cx))
    frame_ = (d < 39.6) | (np.abs(xx + 0.5 - cx) < 39.6) & (yy >= 40)
    pixel.paint(img, frame_, IRON[1])
    pixel.paint(img, frame_ & ~pixel.shift(frame_, 1, 1), IRON[4])
    pixel.paint(img, frame_ & (d < 38) & (d > 35.4), IRON[3])
    for i in range(16):
        t = math.radians(i * 22.5 + 11.25)
        bolts(img, [(int(cx + steady.cos(t) * 37 - 1), int(cy + steady.sin(t) * 37 - 1))])
    hole = d < 34.4
    pixel.paint(img, d < 35.4, IRON[0])
    if state == "open":
        pixel.paint(img, hole, SHAFT[0])
        inner = steady.hypot(xx + 0.5 - cx, (yy + 0.5 - cy) * 1.0) < 28
        pixel.paint(img, inner, SEA[1])
        pixel.paint(img, inner & (yy > 40), WELL[1])
        pixel.paint(img, steady.hypot((xx + 0.5 - cx) / 20, (yy + 0.5 - 50) / 24) < 1, WELL[2])
        pixel.paint(img, steady.hypot((xx + 0.5 - cx) / 11, (yy + 0.5 - 54) / 20) < 1, WELL[3])
        way = (np.abs(xx + 0.5 - cx) < 16 + (yy - 60) * 0.5) & (yy >= 56) & hole
        pixel.paint(img, way, PLATE[2])
        pixel.paint(img, way & (yy % 6 == 2), PLATE[1])
        pixel.paint(img, way & ~pixel.shift(way, 0, 1), PLATE[4])
        edge = hole & ~(steady.hypot(xx + 0.5 - cx + 5, yy + 0.5 - cy) < 34.4)
        pixel.paint(img, edge, BRASS[1])
        pixel.paint(img, hole & (d > 33), IRON[2])
        pixel.rect(img, 32, 74, 32, 6, PLATE[2])
        pixel.rect(img, 32, 74, 32, 1, BRASS[2])
        return done(img)
    pixel.paint(img, hole, IRON[2])
    for r, tone in ((34, BRASS[1]), (33.2, BRASS[2]), (31.6, IRON[1]), (30.6, IRON[2]), (22.6, BRASS[1]), (21.8, BRASS[2]), (20.4, IRON[1]), (19.4, IRON[2])):
        pixel.paint(img, d < r, tone)
    pixel.paint(img, (d < 33.2) & (d > 32) & (xx + yy < 84), BRASS[3])
    pixel.paint(img, (d < 21.8) & (d > 20.8) & (xx + yy < 86), BRASS[3])
    for i in range(20):  # the signs on the outer ring
        t = math.radians(i * 18)
        pixel.grid(img, int(cx + steady.cos(t) * 26.6 - 1), int(cy + steady.sin(t) * 26.6 - 1), GLYPHS[(i * 5) % 6], {"k": IRON[4]})
    for i in range(12):
        t = np.abs((a - i * 30 + 180) % 360 - 180)
        pixel.paint(img, (t < 1.6) & (d > 11) & (d < 19), IRON[1])
    # In the middle an hourglass in a ring over a crowned anchor: both cities have a key to it.
    pixel.paint(img, d < 12.4, BRASS[1])
    pixel.paint(img, disc(img, cx - 0.5, cy - 0.5, 11.6), BRASS[2])
    pixel.paint(img, d < 10, IRON[0])
    pixel.grid(img, 42, 32, """
kkkkkkkkkkkk
.k.wwwwww.k.
.k..wwww..k.
..k..ww..k..
...k.ww.k...
....kwwk....
....kwwk....
...k.ww.k...
..k..ww..k..
.k..wwww..k.
.k.wwwwww.k.
.kwwwwwwwwk.
kkkkkkkkkkkk
""", {"k": BRASS[2], "w": SEA[3]})
    block(img, 20, 59, 56, 13, BRASS)
    for k in range(5):  # five windows for letters
        x = 24 + k * 10
        pixel.rect(img, x, 61, 8, 9, IRON[0])
    for x in (13, 79):
        block(img, x, 34, 5, 12, BRASS)
    return done(img)


def core_door_light(state: str, frame: int) -> np.ndarray:
    """The five windows: a cursor wanders through them until the word is there."""
    img = tiles(6, 5)
    if state == "shut":
        for k in range(5):
            x = 24 + k * 10
            pixel.rect(img, x + 1, 62, 6, 7, RED[0] if k != frame else RED[1])
            pixel.rect(img, x + 2, 67, 4, 1, RED[2] if k == frame else RED[1])
    return img
