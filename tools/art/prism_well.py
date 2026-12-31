"""The Tide-Well of Prism Deep: the Pearl Core in its shell, the last and largest siphon, the panes of the round room, and the
lamps that wake with the core. Used by make_tiles_prism.py.
"""

from __future__ import annotations

import math

import numpy as np

import cave_things as cave
import palette
import pixel
import steady
from prism_ground import BRASS, BUBBLE, CREAM, GOLD, PEARL, ROSE, SEA, STONE, TEAL, VIOLET
from prism_life import ellipse, shadow, tiles
from rig import Rig
from tiles import T
from undertow_things import block

mix, LINE = palette.mix, palette.LINE_OF
SIZE = 96
CX, CY = 48.0, 40.0  # the middle of the pearl
DULL = [STONE[0], mix(STONE[0], STONE[1], 0.6), mix(STONE[1], PEARL[0], 0.35), mix(STONE[2], PEARL[1], 0.3), STONE[3]]


def pearl(img: np.ndarray, ramp: list[str], r: float) -> None:
    for size, tone in ((r, ramp[1]), (r - 1.2, ramp[2]), (r - 4.6, mix(ramp[2], ramp[3], 0.6)), (r - 7.4, ramp[3]), (r - 11, ramp[4])):
        off = (r - size) * 0.36
        pixel.paint(img, ellipse(img, CX - off, CY - off, size, size), tone)
    glint = pixel.shift(ellipse(img, CX, CY, r - 1.6, r - 1.6), 0, 0) & ~ellipse(img, CX - 1.8, CY - 1.8, r - 1.6, r - 1.6)
    pixel.paint(img, glint, ramp[3])  # light from the water comes back from below


def valve(reach: float, hinge: float, spread: float, count: int, tones: list[str], flat: float = 1.0) -> np.ndarray:
    """One half of a shell: ribs that run out from the hinge and end in a scalloped edge."""
    img = pixel.new(SIZE, SIZE)
    yy, xx = np.mgrid[0:SIZE, 0:SIZE]
    dx, dy = xx + 0.5 - CX, (hinge - yy - 0.5) / flat
    d, a = steady.hypot(dx, dy), steady.arctan2(dx, dy)
    part = (a / spread + 1) / 2 * count
    fold = np.abs(part % 1 - 0.5) * 2  # 0 on a rib, 1 between two
    body = (np.abs(a) < spread) & (d < reach - 3.4 * fold * fold)
    pixel.paint(img, body, tones[2])
    pixel.paint(img, body & (fold < 0.4), tones[3])
    pixel.paint(img, body & (fold > 0.78), tones[1])
    pixel.paint(img, body & (a > spread * 0.45) & (fold >= 0.4), tones[1])
    pixel.paint(img, body & (d > reach - 7) & (d < reach - 5.4), tones[1])
    pixel.paint(img, body & (fold < 0.24) & (d > reach - 4) & (a < 0.4), tones[4])
    return img


def cradle(state: str) -> np.ndarray:
    """A giant shell of stone and silver, open, on a pier in the water. `empty`, `asleep` or `awake`."""
    f = Rig(SIZE, SIZE)
    yy, xx = np.mgrid[0:SIZE, 0:SIZE]
    awake = state == "awake"
    pier = pixel.new(SIZE, SIZE)
    drum = np.zeros((SIZE, SIZE), bool)
    for y in range(80, 90):
        drum |= ellipse(pier, CX, y, 30, 6.6)
    side = (xx + 0.5 - CX) / 30
    pixel.paint(pier, drum, STONE[2])
    pixel.paint(pier, drum & (side < -0.4), STONE[3])
    pixel.paint(pier, drum & (side > 0.42), STONE[1])
    pixel.paint(pier, drum & ~pixel.shift(drum, 0, -4), BRASS[2])
    pixel.paint(pier, drum & ~pixel.shift(drum, 0, -2), BRASS[1])
    top = ellipse(pier, CX, 80, 30, 6.6)
    pixel.paint(pier, top, STONE[4])
    pixel.paint(pier, ellipse(pier, CX, 80.4, 28, 5.6), STONE[3])
    pixel.paint(pier, ellipse(pier, CX, 80.4, 23, 4), PEARL[1] if awake else STONE[1])
    silver = [STONE[0], CREAM[1], CREAM[2], CREAM[3], CREAM[4]]
    rose = [VIOLET[0], VIOLET[1], mix(PEARL[1], PEARL[2], 0.4), PEARL[2], PEARL[3]] if awake else DULL
    back = valve(66, 78, 0.86, 9, rose)
    ring = pixel.new(SIZE, SIZE)
    d = steady.hypot(xx + 0.5 - CX, yy + 0.5 - CY)
    pixel.paint(ring, (d < 24) & (d > 20.6), BRASS[2])
    pixel.paint(ring, (d < 24) & (d > 20.6) & (xx + yy < 80), BRASS[3])
    pixel.paint(ring, (d < 21.4) & (d > 20.6), BRASS[1])
    for i in range(8):
        t = i * math.pi / 4 + math.pi / 8
        pixel.paint(ring, ellipse(ring, CX + float(steady.cos(t)) * 22.4, CY + float(steady.sin(t)) * 22.4, 2.4, 2.4), BRASS[4])
    pixel.paint(ring, d <= 20.6, VIOLET[0] if state != "empty" else STONE[0])
    pixel.paint(ring, (d <= 20.6) & (d > 18.6), mix(VIOLET[0], VIOLET[1], 0.4) if state != "empty" else mix(STONE[0], STONE[1], 0.4))
    layers = [f.layer(back), f.layer(ring)]
    if state != "empty":
        core = pixel.new(SIZE, SIZE)
        pearl(core, PEARL if awake else DULL, 15.4)
        layers.append(pixel.inner_line(core, LINE | {pixel.rgb(c): (PEARL if awake else DULL)[0] for c in (PEARL if awake else DULL)}))
    layers.append(f.layer(pier))
    front = valve(27, 86, 1.32, 9, silver, 0.86)
    layers.append(f.layer(front))
    out = pixel.stack(layers, LINE)
    foam = ellipse(out, CX, 90, 34, 5.8) & (out[..., 3] == 0) & (yy > 86)
    pixel.paint(out, foam & ((xx + yy * 2) % 7 < 5), PEARL[3])
    return out


def cradle_light(frame: int) -> np.ndarray:
    """The light of the pearl that is awake: it breathes, and sends rays like the first ones of a morning."""
    img = pixel.new(SIZE, SIZE)
    r = 15.4 + frame * 0.8
    yy, xx = np.mgrid[0:SIZE, 0:SIZE]
    d = steady.hypot(xx + 0.5 - CX, yy + 0.5 - CY)
    pixel.paint(img, (d < 20) & (d >= r - 1) & ((xx + yy + frame) % 2 == 0), PEARL[2])
    bright = [PEARL[1], PEARL[2], PEARL[3], PEARL[4], "#ffffff"]
    pearl(img, bright, r)
    for i in range(24):
        t = math.radians(i * 15 + frame * 7.5)
        c, s = float(steady.cos(t)), float(steady.sin(t))
        for k in range(26, 32 if i % 2 else 40, 2):
            x, y = int(CX + c * k), int(CY + s * k)
            if y < 72:
                pixel.put(img, x, y, PEARL[4] if k < 32 else PEARL[3])
    for x, y in ((20, 22), (74, 14), (66, 60), (30, 64)) if frame else ((14, 40), (60, 8), (80, 44), (38, 10)):
        pixel.grid(img, x - 2, y - 2, "..w..\n..w..\nwwwww\n..w..\n..w..", {"w": PEARL[4]})
    return img


def well_shine(frame: int) -> np.ndarray:
    """The light of the pearl on the water around its pier."""
    img = tiles(8, 5)
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    far = steady.hypot((xx + 0.5 - w / 2) / (w / 2), (yy + 0.5 - h / 2) / (h / 2))
    turn = steady.arctan2(yy + 0.5 - h / 2, (xx + 0.5 - w / 2) * h / w)
    ring = ((far * 10 + frame * 1.5) % 3 < 1.2) & (steady.sin(turn * 9 + far * 14) > -0.15)
    pixel.paint(img, (far < 1) & (far > 0.4) & ring & ((xx + yy * 3 + frame) % 5 < 3), PEARL[3])
    pixel.paint(img, (far < 0.9) & (far > 0.4) & ring & ((xx * 3 + yy * 5 + frame) % 17 < 3), PEARL[4])
    return img


# The siphon --------------------------------------------------------------------------------------------

SW, SH = 128, 112
DX, DY = 16, 15  # from the frame of the first siphon to this one, so that its teeth hold the pearl


def siphon(frame: int) -> np.ndarray:
    """The fifth and last one, and the largest: the same make as the others, the same mark, and twice the pipes."""
    out = pixel.new(SW, SH)
    f = Rig(SW, SH)
    throb = (0.0, 0.8)[frame % 2]
    layers = []
    for way in (-1, 1):
        far = 64 + way * 50
        layers.append(f.limb([(64 + way * 30, 34), (64 + way * 46, 24), (far, 44), (far + way * 4, 74), (far - way * 6, 100)], [6 + throb, 7, 8 + throb, 8, 8 + throb], "slate"))
        layers.append(f.limb([(64 + way * 20, 76), (64 + way * 36, 88), (64 + way * 44, 104)], [5, 6 + throb, 7], "slate"))
        for x, y in ((far, 46), (far + way * 2, 74), (far - way * 5, 96)):
            layers.append(f.limb([(x - 5, y), (x + 5, y)], [4, 4], "iron"))
        tank = pixel.new(SW, SH)
        block(tank, int(far - way * 6 - 9), 94, 18, 14, palette.RAMPS["iron"])
        pixel.rect(tank, int(far - way * 6 - 9), 98, 18, 2, palette.RAMPS["brass"][2])
        layers.append(f.layer(tank))
    pixel.over(out, pixel.stack(layers, LINE))
    pixel.over(out, pixel.stack(cave.siphon(Rig(96, 96), frame * 2), LINE), DX, DY)
    return out


def siphon_broken() -> np.ndarray:
    """It has let go: the pipes hang, and the collar with the mark lies on the pier."""
    out = pixel.new(SW, SH)
    f = Rig(SW, SH)
    layers = []
    for way in (-1, 1):
        far = 64 + way * 50
        layers.append(f.limb([(64 + way * 34, 62), (64 + way * 44, 70), (far, 82), (far - way * 4, 100)], [5, 6, 7, 7], "slate"))
        layers.append(f.limb([(64 + way * 38, 60), (64 + way * 30, 70), (64 + way * 30, 80)], [6, 5, 2.4], "iron"))
        tank = pixel.new(SW, SH)
        block(tank, int(far - way * 6 - 9), 94, 18, 14, palette.RAMPS["iron"])
        pixel.rect(tank, int(far - way * 6 - 9), 98, 18, 2, palette.RAMPS["brass"][2])
        layers.append(f.layer(tank))
    pixel.over(out, pixel.stack(layers, LINE))
    piece = cave.siphon_cracked()
    piece[(piece[..., :3] == np.array(pixel.rgb("#2f4a4c"))).all(axis=2)] = 0  # without its shadow on the cave's floor
    pixel.over(out, piece, 48, 94)
    return out


# The round room ----------------------------------------------------------------------------------------

def pane(look: str = "", frame: int = 0) -> np.ndarray:
    """A pane between two ribs of brass that lean together over the room. `mended`: a crack that coral has closed, and light in it."""
    img = tiles(2, 5)
    f = Rig(32, 80)
    yy, xx = np.mgrid[0:80, 0:32]
    for a, b in (((6, 60), (19, 40)), ((10, 62), (21, 45)), ((14, 26), (22, 14))):
        pixel.paint(img, f.stroke(a, b), mix(SEA[3], SEA[4], 0.6))
    if look:
        crack = np.zeros((80, 32), bool)
        for a, b in (((17, 30), (12, 38)), ((12, 38), (18, 45)), ((18, 45), (14, 54)), ((14, 54), (20, 62)), ((12, 38), (5, 41)), ((18, 45), (27, 42)), ((14, 54), (7, 60)), ((17, 30), (22, 22))):
            crack |= f.stroke(a, b)
        pixel.paint(img, pixel.grow(crack), PEARL[1])
        pixel.paint(img, crack, PEARL[4] if frame else PEARL[3])
        for i, (x, y) in enumerate(((10, 36), (16, 43), (12, 52), (18, 60), (3, 39), (25, 40), (5, 58), (20, 20))):
            c = (ROSE, TEAL, GOLD)[i % 3]
            pixel.grid(img, x, y, ".a.\naba\n.a.", {"a": c[2], "b": c[4]})
    for x in (0, 28):
        pixel.rect(img, x, 4, 4, 72, BRASS[2])
        pixel.rect(img, x, 4, 1, 72, BRASS[3])
        pixel.rect(img, x + 3, 4, 1, 72, BRASS[1])
        for y in (20, 48):
            pixel.rect(img, x, y, 4, 3, BRASS[3])
            pixel.rect(img, x, y + 3, 4, 1, BRASS[0])
    arc = steady.hypot((xx + 0.5 - 16) / 16, (yy + 0.5 - 16) / 13)
    bow = (arc < 1.06) & (arc > 0.8) & (yy < 16)
    pixel.paint(img, bow, BRASS[2])
    pixel.paint(img, bow & (arc > 0.98), BRASS[3])
    pixel.paint(img, bow & (arc < 0.86), BRASS[1])
    corner = (arc >= 1.0) & (yy < 14) & (yy >= 2)
    pixel.paint(img, corner, BRASS[1])
    pixel.rect(img, 0, 2, 32, 2, BRASS[3])
    pixel.rect(img, 0, 1, 32, 1, BRASS[0])
    pixel.rect(img, 0, 70, 32, 9, STONE[2])
    pixel.rect(img, 0, 70, 32, 2, STONE[4])
    pixel.rect(img, 0, 72, 32, 1, BRASS[2])
    pixel.rect(img, 0, 77, 32, 3, STONE[1])
    pixel.rect(img, 0, 79, 32, 1, STONE[0])
    pixel.rect(img, 0, 69, 32, 1, STONE[0])
    return img


def low_glass() -> np.ndarray:
    """The near side of the room, seen from within: only the rail, so that nobody is hidden behind it."""
    img = tiles(2, 1)
    pixel.rect(img, 0, 0, 32, 1, BRASS[4])
    pixel.rect(img, 0, 1, 32, 2, BRASS[2])
    pixel.rect(img, 0, 3, 32, 1, BRASS[0])
    pixel.rect(img, 0, 4, 32, 2, mix(SEA[3], SEA[4], 0.6))
    pixel.rect(img, 0, 6, 32, 1, SEA[1])
    for x in (4, 24):
        pixel.rect(img, x, 4, 6, 1, BUBBLE[3])
    block(img, 14, 0, 4, 9, BRASS)
    pixel.rect(img, 14, 9, 4, 1, BRASS[0])
    return img


def pearl_lamp(lit: bool, frame: int) -> np.ndarray:
    """A post with a pearl in a claw of brass."""
    img = tiles(1, 3)
    f = Rig(16, 48)
    yy, xx = np.mgrid[0:48, 0:16]
    foot = pixel.new(16, 48)
    block(foot, 3, 41, 10, 5, STONE)
    layers = [f.layer(foot), f.limb([(8, 41), (8, 20)], [3, 3], "prism_brass"), f.limb([(4, 14), (4.6, 19), (8, 21), (11.4, 19), (12, 14)], [2, 2, 3, 2, 2], "prism_brass")]
    ball = pixel.new(16, 48)
    ramp = PEARL if lit else DULL
    for size, tone in ((5, ramp[2]), (3.8, ramp[3]), (2, ramp[4])):
        pixel.paint(ball, ellipse(ball, 8 - (5 - size) * 0.3, 12 - (5 - size) * 0.3, size, size), tone)
    layers.append(ball)
    out = pixel.stack(layers, LINE | {pixel.rgb(c): ramp[0 if not lit else 1] for c in ramp})
    if lit:
        far = steady.hypot(xx + 0.5 - 8, yy + 0.5 - 12)
        pixel.paint(out, (out[..., 3] == 0) & (far < 8.6 + frame) & ((xx + yy + frame) % 2 == 0), PEARL[2])
    return shadow(out, 9, 45, 6.6, 2, STONE[1])


def seal() -> np.ndarray:
    """The sign in the floor before the well: three rings of light that run into one, and small waves around them."""
    img = tiles(8, 4)
    yy, xx = np.mgrid[0:64, 0:128]
    dark, soft = mix(STONE[1], STONE[2], 0.5), mix(BRASS[2], STONE[2], 0.35)
    d = steady.hypot((xx + 0.5 - 64) / 62, (yy + 0.5 - 32) / 30)
    pixel.paint(img, (d < 0.99) & (d > 0.8), dark)
    a = steady.arctan2((yy + 0.5 - 32) / 30, (xx + 0.5 - 64) / 62)
    pixel.paint(img, (np.abs(d - 0.895 - 0.045 * steady.sin(a * 20)) < 0.028), STONE[4])
    for r in (0.99, 0.8):
        pixel.paint(img, np.abs(d - r) < 0.018, soft)
    for i, tone in enumerate(("beam_amber", "beam_green", "beam_blue")):
        t = -math.pi / 2 + i * 2 * math.pi / 3
        x, y = 64 + float(steady.cos(t)) * 20, 32 + float(steady.sin(t)) * 9.6
        e = steady.hypot((xx + 0.5 - x) / 26, (yy + 0.5 - y) / 12.6)
        pixel.paint(img, np.abs(e - 0.94) < 0.055, mix(palette.RAMPS[tone][1], STONE[2], 0.45))
    e = steady.hypot((xx + 0.5 - 64) / 7, (yy + 0.5 - 32) / 3.6)
    pixel.paint(img, e < 1.2, dark)
    pixel.paint(img, e < 1, PEARL[2])
    pixel.paint(img, e < 0.6, PEARL[4])
    return img


def add_to(page) -> None:
    def light(name: str, pictures, states=None) -> None:
        page.thing(name, pictures, states)
        page.info["objects"][name]["glow"] = True

    page.thing("cradle", [[cradle(s)] for s in ("empty", "asleep", "awake")], ["empty", "asleep", "awake"])
    light("cradle_light", [[cradle_light(f) for f in (0, 1)]])
    light("well_shine", [[well_shine(f) for f in (0, 1)]])
    page.thing("siphon", [[siphon(f) for f in (0, 1)]])
    page.thing("siphon_broken", siphon_broken())
    page.thing("pane", pane())
    light("pane_mended", [[pane("mended", f) for f in (0, 1)]])
    page.thing("low_glass", low_glass())
    light("pearl_lamp", [[pearl_lamp(s, f) for f in (0, 1)] for s in (False, True)], ["dim", "lit"])
    page.thing("seal", seal())
