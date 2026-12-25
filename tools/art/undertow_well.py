"""The Tide-Well under Port Brass: the Bellmetal Core in its cradle, the siphon that bites into it, and the
harbor crane that has reached down through the ceiling."""

from __future__ import annotations

import math

import numpy as np

import cave_things as cave
import palette
import pixel
import steady
from rig import Rig
from tiles import facing
from undertow_things import BRASS, BRICK, CANAL, COPPER, IRON, LINE, PIT, RED, STONE, VERDE, WOOD, block, cog, disc, ellipse, pipe, rivets, shaded

RAMP, mix = palette.RAMPS, palette.mix
GOLD = RAMP["bellmetal"]
DULL = ["#332a2c", "#55473c", "#75634c", "#93805f", "#b8a67d"]
SIZE = 112  # the cradle and the siphon share one frame, so they are placed on the same spot
CX, CY = 56.0, 50.0  # the middle of the core


def core(ramp: list[str], cx: float = CX, cy: float = CY, tilt: float = 0.0, size: tuple[int, int] = (SIZE, SIZE)) -> np.ndarray:
    """A crystal that grew in the shape of a bell: a crown, a waist, a wide lip, and a point below it."""
    w, h = size
    a = math.radians(tilt)

    def at(x: float, y: float) -> tuple[float, float]:
        return cx + x * steady.cos(a) - y * steady.sin(a), cy + x * steady.sin(a) + y * steady.cos(a)

    left = [(-4, -25), (-10, -17), (-11.5, -4), (-15, 8), (-20, 17)]
    right = [(4, -25), (10, -17), (11.5, -4), (15, 8), (20, 17)]
    ridge = [(-3.5, -18), (-4, -4), (-6, 9), (-8, 19)]
    other = [(5, -18), (5.5, -4), (7, 9), (9, 19)]
    whole = [at(*p) for p in left] + [at(-8, 24), at(0, 28), at(9, 24)] + [at(*p) for p in reversed(right)]
    img = pixel.new(w, h)
    pixel.paint(img, pixel.poly(w, h, whole), ramp[2])
    pixel.paint(img, pixel.poly(w, h, [at(*p) for p in left] + [at(*p) for p in reversed(ridge)]), ramp[3])
    pixel.paint(img, pixel.poly(w, h, [at(*p) for p in other] + [at(*p) for p in reversed(right)]), ramp[1])
    pixel.paint(img, pixel.poly(w, h, [at(-20, 17), at(-8, 19), at(0, 28), at(-8, 24)]), ramp[2])
    pixel.paint(img, pixel.poly(w, h, [at(9, 19), at(20, 17), at(9, 24), at(0, 28)]), ramp[0])
    pixel.paint(img, pixel.poly(w, h, [at(-8, 19), at(9, 19), at(0, 28)]), ramp[1])
    pixel.paint(img, pixel.poly(w, h, [at(-4, -25), at(4, -25), at(5, -18), at(-3.5, -18)]), ramp[4])
    f = Rig(w, h)
    for some in (ridge, other):
        for p, q in zip(some, some[1:]):
            pixel.paint(img, f.stroke(at(*p), at(*q)), ramp[4] if some is ridge else ramp[3])
    pixel.paint(img, f.stroke(at(-20, 17), at(-8, 19)) | f.stroke(at(-8, 19), at(9, 19)), ramp[4])
    pixel.paint(img, f.stroke(at(9, 19), at(20, 17)), ramp[3])
    pixel.paint(img, f.stroke(at(-9, -14), at(-9.6, -5)), ramp[4])
    return img


def smooth(points: list[tuple[float, float]], widths: list[float], parts: int = 5) -> tuple[list[tuple[float, float]], list[float]]:
    """A curve through the points, for a limb without corners."""
    ends = [points[0]] + points + [points[-1]]
    curve, thick = [], []
    for i in range(len(points) - 1):
        a, b, c, d = (np.array(p) for p in ends[i:i + 4])
        for k in range(parts):
            t = k / parts
            x, y = 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
            curve.append((float(x), float(y)))
            thick.append(widths[i] + (widths[i + 1] - widths[i]) * t)
    return curve + [points[-1]], thick + [widths[-1]]


def cradle(state: str, frame: int) -> np.ndarray:
    """A pier in the water, and on it two great arms of bronze that hold the core like a bell in its frame.
    `empty`, `asleep`, `awake`, or `tipping`: the claws are open and it leans out."""
    f = Rig(SIZE, SIZE)
    awake = state == "awake"
    yy, xx = np.mgrid[0:SIZE, 0:SIZE]
    layers = []
    if awake:  # rays behind everything
        rays = pixel.new(SIZE, SIZE)
        for i in range(24):
            t = math.radians(i * 15 + frame * 7.5)
            for k in range(27 if i % 2 else 31, 47 if i % 2 else 55, 1 if i % 2 else 2):
                pixel.put(rays, int(CX + steady.cos(t) * k), int(CY + steady.sin(t) * k), GOLD[3] if k < 40 else GOLD[2])
        layers.append(rays)
    # The arms: each a curved beam with a rib of brass, joined at the top by a yoke with a wheel.
    for way in (-1, 1):
        arm = [(CX + way * 14, 92), (CX + way * 33, 82), (CX + way * 41, 62), (CX + way * 40, 40), (CX + way * 28, 20), (CX + way * 10, 11)]
        beam = f.limb_mask(*smooth(arm, [13, 12, 11, 9.4, 8.4, 7]))
        img = f.tone(beam, VERDE, 2, 2)
        rib = f.limb_mask(*smooth(arm, [4, 4, 3.6, 3, 3, 3]))
        pixel.paint(img, rib, BRASS[2])
        pixel.paint(img, facing(rib, -1, 0) | facing(rib, 0, -1), BRASS[3])
        pixel.paint(img, facing(rib, 1, 0) | facing(rib, 0, 1), BRASS[1])
        layers.append(f.layer(img))
    yoke = pixel.new(SIZE, SIZE)
    cog(yoke, CX, 11, 10.4, 10, 5, BRASS, 18, 2.6, COPPER, 1.6)
    layers.append(f.layer(yoke))
    if state in ("asleep", "awake"):
        body = core(GOLD if awake else DULL)
        if awake:
            for x, y in (((49, 36), (60, 58), (44, 62)), ((52, 44), (66, 62), (48, 56)))[frame % 2]:
                pixel.grid(body, x - 1, y - 1, ".w.\nwww\n.w.", {"w": "#ffffff"})
        ramp = GOLD if awake else DULL
        layers.append(pixel.inner_line(body, LINE | {pixel.rgb(c): ramp[0] for c in ramp}))
        hang = f.limb([(CX, 17), (CX, 25)], [3.4, 5], "steel")
        layers.append(hang)
    elif state == "tipping":
        body = core(mixed(DULL, GOLD, 0.45), CX + 12, CY + 13, 34)
        layers.append(pixel.inner_line(body, LINE | {pixel.rgb(c): DULL[0] for c in mixed(DULL, GOLD, 0.45)}))
        layers.append(f.limb([(CX, 17), (CX - 1, 24)], [3.4, 2], "steel"))
    else:
        layers.append(f.limb([(CX, 17), (CX, 27), (CX - 4, 31)], [3.4, 2.6, 2], "steel"))
    # Claws that carry the lip of the bell.
    spread = 5 if state in ("tipping", "empty") else 0
    for way in (-1, 1):
        x = CX + way * (24 + spread)
        layers.append(f.limb([(CX + way * 38, 62), (x + way * 2, 74 + spread), (x - way * 6, 74 + spread), (x - way * 7, 69 + spread)], [6, 5, 4, 2.4], "brass"))
    # The pier.
    pier = pixel.new(SIZE, SIZE)
    drum = np.zeros((SIZE, SIZE), bool)
    for y in range(90, 102):
        drum |= ellipse(pier, CX, y, 31, 8)
    side = (xx + 0.5 - CX) / 31
    pixel.paint(pier, drum, STONE[2])
    pixel.paint(pier, drum & (side < -0.35), mix(STONE[2], STONE[3], 0.6))
    pixel.paint(pier, drum & (side > 0.4), mix(STONE[1], STONE[2], 0.5))
    pixel.paint(pier, drum & (side > 0.75), STONE[1])
    top = ellipse(pier, CX, 90, 31, 8)
    pixel.paint(pier, pixel.shift(top, 0, 2) & ~top, STONE[1])
    pixel.paint(pier, top, STONE[3])
    pixel.paint(pier, top & ~ellipse(pier, CX + 0.4, 91, 30.6, 7.6), STONE[4])
    pixel.paint(pier, ellipse(pier, CX, 90, 22, 5), BRASS[1])
    pixel.paint(pier, ellipse(pier, CX, 90, 21, 4.4), GOLD[1] if awake else IRON[1])
    pixel.paint(pier, ellipse(pier, CX, 90.4, 16, 3), GOLD[3] if awake else IRON[0])
    for x in (30, 38, 46, 57, 65, 73):
        y = 99 + round(7 * math.sqrt(max(0.0, 1 - ((x + 4 - CX) / 31) ** 2))) - 6
        pixel.grid(pier, x + 1, y + 1, cave.CURL, {"b": STONE[4] if x < 60 else STONE[3]})
        pixel.grid(pier, x, y, cave.CURL, {"b": (GOLD[2] if awake else STONE[1]) if x < 68 else STONE[0]})
    layers.append(f.layer(pier))
    out = pixel.stack(layers, LINE)
    # The water around the foot, and in the light of the core also on the water farther out.
    solid = out[..., 3] > 0
    foam = ellipse(out, CX, 102, 35 + frame % 2, 9.4) & ~solid & (yy > 98)
    pixel.paint(out, foam & ((xx + yy * 2 + frame * 2) % 7 < 5), GOLD[3] if awake else RAMP["well_water"][3])
    if awake:
        shine = ellipse(out, CX, 101, 54, 10.6) & (out[..., 3] == 0) & ((xx + yy) % 2 == frame % 2) & (yy > 92)
        pixel.paint(out, shine, GOLD[2])
    return out


def mixed(a: list[str], b: list[str], part: float) -> list[str]:
    return [mix(x, y, part) for x, y in zip(a, b)]


def siphon(state: str, frame: int) -> np.ndarray:
    """The Null Siphon, the same make as the one on Verbena Cay, with the same mark. `running`: it bites
    into the core. `broken`: one tong is left on the frame, and the collar hangs open on its hose."""
    out = pixel.new(SIZE, SIZE)
    if state == "running":
        f = Rig(96, 96)
        pixel.over(out, pixel.stack(cave.siphon(f, frame), LINE), 8, 9)
        return out
    f = Rig(SIZE, SIZE)
    layers = [f.limb([(98, 50), (90, 54), (85, 66), (90, 78), (97, 88), (99, 98)], [4.6, 5, 5, 5, 5, 5], "slate"),
              f.limb([(88, 50), (78, 51)], [8, 7], "iron_far"), f.limb([(78, 51), (74, 60), (78, 70)], [6, 5, 2], "iron")]
    out = pixel.stack(layers, LINE)
    piece = cave.siphon_cracked()
    piece[(piece[..., :3] == np.array(pixel.rgb("#2f4a4c"))).all(axis=2)] = 0
    pixel.over(out, piece, 42, 78)
    return out


def crane(state: str, frame: int) -> np.ndarray:
    """The jib of a harbor crane, let down through the broken ceiling: wood, brass wheels, a lamp like an
    eye, and a hook. `watching`: the lamp is red and the wheels creep. `still`: it hangs there, dark."""
    w, h = 128, 144
    f = Rig(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    live = state == "watching"
    # The hole: daylight, dust and the broken courses of the vault.
    hole = pixel.new(w, h)
    a = steady.arctan2(yy - 12, xx - 46)
    jag = 0.10 * steady.sin(a * 9 + 1) + 0.07 * steady.sin(a * 17)
    d = steady.hypot((xx + 0.5 - 46) / 43, (yy + 0.5 - 8) / 25) + jag
    pixel.paint(hole, d < 1.0, BRICK[1])
    pixel.paint(hole, (d < 1.0) & (yy % 4 == 3), BRICK[0])
    pixel.paint(hole, (d < 1.0) & (yy > 20) & (yy % 4 == 0), BRICK[3])
    sky = d < 0.8
    pixel.paint(hole, sky, "#6f9aa4")
    pixel.paint(hole, sky & (d < 0.66), "#93b9bb")
    pixel.paint(hole, sky & (yy < 9), "#b7d3cd")
    pixel.paint(hole, sky & (yy == 9) & (xx % 2 == 0), "#b7d3cd")
    layers = [hole]
    # Two beams with braces between them, from the hole to the tip.
    top, tip = (22.0, -8.0), (92.0, 66.0)
    dx, dy = tip[0] - top[0], tip[1] - top[1]
    long = math.hypot(dx, dy)
    nx, ny = -dy / long, dx / long

    def along(t: float, off: float) -> tuple[float, float]:
        return top[0] + dx * t + nx * off, top[1] + dy * t + ny * off

    braces = []
    for i in range(7):
        t = 0.12 + i * 0.12
        braces.append(f.limb([along(t, 9), along(t + 0.09, -9)], [3.4, 3.4], "wood"))
        braces.append(f.limb([along(t, -9), along(t + 0.09, 9)], [3.4, 3.4], "wood"))
    layers += braces
    layers.append(f.limb([along(0, 10), along(0.99, 6)], [6.4, 5.4], "wood"))
    layers.append(f.limb([along(0, -10), along(0.99, -6)], [6.4, 5.4], "wood"))
    for t in (0.3, 0.55, 0.8):
        strap = f.limb([along(t, 13), along(t, -13)], [3, 3], "brass")
        layers.append(strap)
    turn = frame * 9.0 if live else 0
    winch = pixel.new(w, h)
    x, y = along(0.55, 0)
    cog(winch, x, y, 16, 15, 5, BRASS, turn, 3.6, COPPER, 2.2)
    layers.append(f.layer(winch))
    small = pixel.new(w, h)
    x, y = along(0.55, -21)
    cog(small, x, y, 9.6, 10, 5, COPPER, -turn * 1.5 + 18, 2.8, BRASS, 1.6)
    layers.append(f.layer(small))
    # The head: pulley, lamp, cable and hook.
    cable = pixel.new(w, h)
    drop = 112 if live else 124
    for y in range(66, drop - 12):
        pixel.rect(cable, 97, y, 2, 1, RAMP["steel"][1 if (y // 2) % 2 else 2])
    layers.append(f.layer(cable))
    head = f.limb([(88, 60), (98, 68)], [20, 15], "iron")
    layers.append(head)
    pulley = pixel.new(w, h)
    cog(pulley, 98, 68, 9, 10, 0, BRASS, turn, 2.2, COPPER)
    layers.append(f.layer(pulley))
    lamp = pixel.new(w, h)
    pixel.paint(lamp, disc(lamp, 83, 65, 8), IRON[1])
    pixel.paint(lamp, disc(lamp, 82.6, 64.6, 7), BRASS[2])
    pixel.paint(lamp, disc(lamp, 83, 65, 5.4), RED[2] if live else IRON[0])
    if live:
        pixel.paint(lamp, disc(lamp, 82.4, 64.4, 3.4 - frame % 2), RED[3])
        pixel.paint(lamp, disc(lamp, 82, 64, 1.6), "#ffe8dc")
    else:
        pixel.rect(lamp, 80, 62, 2, 2, IRON[3])
    layers.append(f.layer(lamp))
    y = drop
    block_ = pixel.new(w, h)
    block(block_, 92, y - 14, 12, 8, BRASS)
    rivets(block_, [(94, y - 12), (100, y - 12)], BRASS)
    hook = f.limb([(98, y - 6), (98, y + 1), (103, y + 7), (100, y + 14), (92, y + 14), (88, y + 7)], [4, 5, 5.6, 6, 5, 2], "steel")
    layers += [hook, f.layer(block_)]
    return pixel.stack(layers, LINE)


def crane_eye(frame: int) -> np.ndarray:
    """The lamp of the crane alone, which neither night nor Static dims. Same frame as `crane`."""
    img = pixel.new(128, 144)
    pixel.paint(img, disc(img, 83, 65, 5.4), RED[2])
    pixel.paint(img, disc(img, 82.4, 64.4, 3.4 - frame % 2), RED[3])
    pixel.paint(img, disc(img, 82, 64, 1.6), "#ffe8dc")
    return img


def rubble() -> np.ndarray:
    """What fell from the vault: bricks, a beam and dust."""
    img = pixel.new(48, 32)
    f = Rig(48, 32)
    beam = f.limb([(4, 26), (34, 10)], [5, 5], "wood")
    stones = pixel.new(48, 32)
    for x, y, bw, tone in ((8, 23, 9, 2), (18, 25, 9, 3), (28, 22, 9, 2), (14, 19, 8, 1), (24, 17, 8, 2), (36, 25, 8, 2), (3, 26, 6, 1), (34, 18, 6, 3)):
        block(stones, x, y, bw, 5, BRICK[:1] + [BRICK[max(tone - 1, 0)], BRICK[tone], BRICK[min(tone + 1, 4)]])
    out = pixel.stack([beam, stones], LINE)
    yy, xx = np.mgrid[0:32, 0:48]
    pixel.paint(out, ellipse(out, 24, 28, 23, 3.4) & (out[..., 3] == 0) & ((xx + yy) % 2 == 0), IRON[0])
    return out


def seal() -> np.ndarray:
    """The great sign in the floor before the well: a toothed ring with a sun, worn nearly flat."""
    w, h = 128, 80
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    dx, dy = (xx + 0.5 - 64) / 62.0, (yy + 0.5 - 40) / 38.0
    d, a = steady.hypot(dx, dy), np.degrees(steady.arctan2(dy, dx))
    dark, soft = mix(IRON[1], IRON[2], 0.35), mix(BRASS[1], IRON[2], 0.45)
    tooth = np.abs((a / 15.0) % 1 - 0.5) < 0.27
    ring = (d < 0.9) & (d > 0.8) | (d >= 0.9) & (d < 0.99) & tooth
    pixel.paint(img, pixel.shift(ring, 0, 1), dark)
    pixel.paint(img, ring, soft)
    pixel.paint(img, ring & (dx + dy < -0.5), mix(BRASS[2], IRON[2], 0.4))
    turn = (a + 11.25) % 22.5 - 11.25
    ray = (d > 0.34) & (d < 0.7) & (np.abs(turn) * d < (0.74 - d) * 11)
    pixel.paint(img, ray, dark)
    pixel.paint(img, ray & (turn < 0), soft)
    core_ = d < 0.28
    pixel.paint(img, core_, soft)
    pixel.paint(img, core_ & (d < 0.24), dark)
    pixel.paint(img, d < 0.16, soft)
    return img
