"""The things that stand in the Undertow Clockworks: pipes, pumps, wheels, lamps, rafts and gates.
`undertow_well.py` has the Tide-Well and its crane. `make_tiles_undertow.py` puts all on the sheet."""

from __future__ import annotations

import math

import numpy as np

import make_tiles_verbena as cay
import palette
import pixel
import steady
from rig import Rig
from tiles import T, facing

RAMP, LINE, mix = palette.RAMPS, palette.LINE_OF, palette.mix
IRON, BRICK, TOP, PIT, CANAL, SILT, STONE, COPPER, BRASS = (RAMP[n] for n in ("grate", "old_brick", "under_top", "pit", "canal", "silt", "quay_stone", "old_copper", "brass"))
VERDE, AMBER, WOOD, RED, ROCK, RUST = (RAMP[n] for n in ("verdigris", "amber", "wood", "red", "rock", "rust"))


# Shapes --------------------------------------------------------------------------------------------

def tiles(w: int, h: int) -> np.ndarray:
    return pixel.new(w * T, h * T)


def ellipse(img: np.ndarray, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    return ((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / ry) ** 2 <= 1


def disc(img: np.ndarray, cx: float, cy: float, r: float) -> np.ndarray:
    return ellipse(img, cx, cy, r, r)


def shaded(img: np.ndarray, mask: np.ndarray, ramp: list[str]) -> None:
    """Base color, light on the top left edge and shade on the bottom right one."""
    pixel.paint(img, mask, ramp[2])
    pixel.paint(img, facing(mask, 1, 0) | facing(mask, 0, 1), ramp[1])
    pixel.paint(img, facing(mask, -1, 0) | facing(mask, 0, -1), ramp[3])


def block(img: np.ndarray, x: int, y: int, w: int, h: int, ramp: list[str]) -> None:
    pixel.rect(img, x, y, w, h, ramp[2])
    pixel.rect(img, x, y + h - 1, w, 1, ramp[1])
    pixel.rect(img, x + w - 1, y, 1, h, ramp[1])
    pixel.rect(img, x, y, w, 1, ramp[3])
    pixel.rect(img, x, y, 1, h, ramp[3])


ROUND = {3: "320", 4: "3421", 5: "34321", 6: "243211", 7: "2443211", 8: "23443211", 10: "2334433211"}


def pipe(img: np.ndarray, x: int, y: int, long: int, thick: int, ramp: list[str], down: bool = False) -> None:
    """A round pipe, lying or with `down` standing."""
    for i, shade in enumerate(ROUND[thick]):
        color = ramp[min(int(shade), len(ramp) - 1)]
        if down:
            pixel.rect(img, x + i, y, 1, long, color)
        else:
            pixel.rect(img, x, y + i, long, 1, color)


def flange(img: np.ndarray, x: int, y: int, thick: int, ramp: list[str], down: bool = False) -> None:
    """The collar where two pipes are screwed together."""
    if down:
        block(img, x - 1, y, thick + 2, 3, ramp)
    else:
        block(img, x, y - 1, 3, thick + 2, ramp)


def rivets(img: np.ndarray, spots: list[tuple[int, int]], ramp: list[str]) -> None:
    for x, y in spots:
        pixel.put(img, x, y, ramp[-1])
        pixel.put(img, x + 1, y + 1, ramp[0])


def done(img: np.ndarray) -> np.ndarray:
    return pixel.outline(img, LINE, IRON[0])


def shadow(img: np.ndarray, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    """A shadow on the iron floor, in every other pixel."""
    m = ellipse(img, cx, cy, rx, ry)
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    pixel.paint(img, m & (img[..., 3] == 0) & ((xx + yy) % 2 == 0), IRON[0])
    return img


def cog(img: np.ndarray, cx: float, cy: float, r: float, teeth: int, spokes: int, ramp: list[str], turn: float,
        deep: float = 4, hub: list[str] | None = None, web: float = 2.4) -> np.ndarray:
    """A toothed wheel drawn into the picture, turned by an angle in degrees. Returns its shape."""
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    dx, dy = xx + 0.5 - cx, yy + 0.5 - cy
    far, angle = steady.hypot(dx, dy), np.degrees(steady.arctan2(dy, dx)) - turn
    tooth = np.abs((angle * teeth / 360.0) % 1 - 0.5) < 0.27
    mask = (far < r - deep) | (far < r) & tooth
    if spokes:
        step = 360.0 / spokes
        off = np.abs((angle % step) - step / 2)
        across = steady.sin(np.radians(step / 2 - off)) * far
        hole = (far < r * 0.7 - 0.5) & (far > r * 0.3 + 0.5) & (across > web)
        mask &= ~hole
    shaded(img, mask, ramp)
    ring = mask & (np.abs(far - (r - deep) * 0.9) < 0.6)
    pixel.paint(img, ring, ramp[1])
    middle = hub or ramp
    pixel.paint(img, far < r * 0.24 + 1, ramp[0])
    pixel.paint(img, far < r * 0.24, middle[2])
    pixel.paint(img, (far < r * 0.24) & (dx + dy < -1), middle[3])
    pixel.paint(img, far < max(r * 0.09, 1), ramp[0])
    return mask


# Wheels on the walls and in the depth --------------------------------------------------------------

def wall_gear(size: int, frame: int, ramp: list[str], teeth: int, spokes: int, way: int = 1) -> np.ndarray:
    img = tiles(size, size)
    mid = size * T / 2
    cog(img, mid, mid, mid - 1.2, teeth, spokes, ramp, way * frame * 90.0 / spokes, 3.4 + size * 0.4, BRASS)
    return done(img)


def gear_train(frame: int) -> np.ndarray:
    """Three wheels that drive each other, for the face of a wall."""
    img = tiles(4, 3)
    cog(img, 50, 34, 11.4, 10, 5, [IRON[0], IRON[1], IRON[2], IRON[3]], frame * 18, 3, BRASS, 1.6)
    cog(img, 47, 13, 12, 10, 5, COPPER, -frame * 18 + 18, 3, BRASS, 1.8)
    cog(img, 21, 25, 20, 15, 5, BRASS, frame * 18, 4, COPPER, 2.6)
    return done(img)


def deep_gear(size: int, frame: int, way: int = 1) -> np.ndarray:
    """A wheel far below: hardly lighter than the dark."""
    img = tiles(size, size)
    mid = size * T / 2
    far = [PIT[1], PIT[1], PIT[2], PIT[3]]
    cog(img, mid, mid, mid - 0.5, 24 if size > 4 else 16, 8, far, way * frame * 11.25, 3.4 + size * 0.5, None, 2.2 + size * 0.35)
    return img


# Pipes ---------------------------------------------------------------------------------------------

def pipes_long() -> np.ndarray:
    """Two pipes along a wall, four tiles long. They go on into the next piece."""
    img = tiles(4, 2)
    pipe(img, 0, 6, 64, 6, COPPER)
    pipe(img, 0, 17, 64, 4, VERDE)
    for x in (9, 41):
        flange(img, x, 6, 6, BRASS)
    for x in (25, 57):
        flange(img, x, 17, 4, IRON)
    for x in (18, 50):
        block(img, x, 3, 3, 21, IRON)
        rivets(img, [(x + 1, 4), (x + 1, 21)], IRON)
    out = done(img)
    for y in range(32):  # no line at the open ends
        for x in (0, 63):
            if img[y, x, 3] == 0:
                out[y, x] = 0
    return out


def pipes_knot(frame: int) -> np.ndarray:
    """Where the pipes part: a hand wheel, a dial, and a joint that leaks steam."""
    img = tiles(3, 2)
    pipe(img, 0, 6, 48, 6, COPPER)
    pipe(img, 0, 17, 30, 4, VERDE)
    pipe(img, 27, 17, 15, 4, VERDE, True)
    pipe(img, 9, 11, 21, 5, COPPER, True)
    flange(img, 9, 13, 5, BRASS, True)
    flange(img, 9, 25, 5, BRASS, True)
    flange(img, 27, 24, 4, IRON, True)
    flange(img, 36, 6, 6, BRASS)
    wheel = disc(img, 20.5, 9, 5.6) & ~disc(img, 20.5, 9, 3.8)
    pixel.paint(img, wheel, RED[2])
    pixel.paint(img, wheel & (np.mgrid[0:32, 0:48][0] > 9), RED[1])
    pixel.rect(img, 16, 8, 9, 2, RED[1])
    pixel.rect(img, 20, 4, 1, 10, RED[2])
    pixel.rect(img, 20, 8, 2, 2, BRASS[3])
    out = done(img)
    for y in range(32):
        for x in (0, 47):
            if img[y, x, 3] == 0:
                out[y, x] = 0
    for i, (x, y, r) in enumerate(((42, 3, 1.4), (44, 1, 2.0), (41, 0, 1.6))):
        if (frame + i) % 4 < 2:
            pixel.paint(out, disc(out, x + (frame % 2), y + 1 - frame * 0.4, r), "#c9dcd8" if i % 2 else "#e6f1ea")
    return out


def riser() -> np.ndarray:
    """A pipe that comes out of the floor and goes up out of sight."""
    img = tiles(1, 4)
    pipe(img, 4, 0, 60, 8, COPPER, True)
    for y in (14, 38):
        flange(img, 4, y, 8, BRASS, True)
    block(img, 2, 58, 12, 4, BRASS)
    rivets(img, [(4, 59), (10, 59)], BRASS)
    pixel.rect(img, 6, 24, 2, 7, VERDE[2])
    pixel.rect(img, 7, 28, 2, 6, VERDE[1])
    out = done(img)
    out[0][img[0, :, 3] == 0] = 0
    return shadow(out, 9, 61, 7, 2.4)


def floor_pipe() -> np.ndarray:
    """A thick pipe across the floor, three tiles long: a low barrier."""
    img = tiles(3, 1)
    pipe(img, 1, 3, 46, 8, COPPER)
    for x in (2, 22, 42):
        block(img, x, 2, 4, 11, BRASS)
    rivets(img, [(3, 4), (3, 9), (23, 4), (23, 9), (43, 4), (43, 9)], BRASS)
    pixel.rect(img, 30, 6, 6, 2, VERDE[2])
    pixel.rect(img, 32, 8, 5, 1, VERDE[1])
    return shadow(done(img), 25, 13, 23, 2.4)


# Machines ------------------------------------------------------------------------------------------

def pump(frame: int) -> np.ndarray:
    """The great pump: a flywheel on the left, two cylinders with pistons on the right."""
    img = tiles(4, 4)
    block(img, 1, 50, 62, 12, IRON)
    rivets(img, [(x, 52) for x in range(4, 62, 7)], IRON)
    pixel.rect(img, 1, 57, 62, 1, IRON[1])
    cog(img, 18, 32, 17, 12, 4, IRON, frame * 22.5, 3, BRASS, 2.4)
    angle = math.radians(frame * 90)
    push = (0, 5, 9, 5)[frame]
    for k, x in enumerate((38, 52)):
        rise = push if k == 0 else 9 - push
        pipe(img, x + 3, 6 + rise, 26, 4, IRON, True)
        block(img, x, 4 + rise, 10, 5, BRASS)
        for i, shade in enumerate("23433222111"):
            pixel.rect(img, x - 1 + i, 26, 1, 26, COPPER[int(shade)])
        block(img, x - 2, 24, 13, 4, BRASS)
        block(img, x - 2, 46, 13, 4, BRASS)
        pixel.rect(img, x + 2, 34, 6, 6, BRASS[1])
        pixel.rect(img, x + 3, 35, 4, 4, "#f6f1e4")
        pixel.put(img, x + (3, 4, 6, 4)[frame], 36, RED[2])
        pixel.put(img, x + 4, 37, IRON[0])
    # The rod from the wheel to the first piston.
    f = Rig(64, 64)
    sx, sy = 18 + steady.cos(angle) * 9, 32 + steady.sin(angle) * 9
    rod = f.limb([(sx, sy), (41, 7 + push)], [3.4, 3.4], "steel")
    out = pixel.stack([img, rod], LINE)
    pixel.paint(out, disc(out, sx, sy, 2.2), BRASS[3])
    return shadow(out, 33, 61, 32, 2.6)


def boiler() -> np.ndarray:
    """A copper boiler on its side, with a fire door and a chimney."""
    img = tiles(4, 4)
    pipe(img, 45, 0, 24, 8, COPPER, True)
    flange(img, 45, 10, 8, BRASS, True)
    yy, xx = np.mgrid[0:64, 0:64]
    body = ellipse(img, 13, 38, 11, 16.5) | (xx >= 13) & (xx < 51) & (np.abs(yy + 0.5 - 38) < 16.5) | ellipse(img, 51, 38, 11, 16.5)
    pixel.paint(img, body, COPPER[2])
    pixel.paint(img, body & (yy < 34), mix(COPPER[2], COPPER[3], 0.5))
    pixel.paint(img, body & (yy < 29), COPPER[3])
    pixel.paint(img, body & (yy > 24) & (yy < 27) & (xx > 7) & (xx < 56), COPPER[4])
    pixel.paint(img, body & (yy > 43), mix(COPPER[1], COPPER[2], 0.4))
    pixel.paint(img, body & (yy > 48), COPPER[1])
    for x in (14, 32, 49):
        band = body & (xx >= x) & (xx < x + 4)
        pixel.paint(img, band, BRASS[2])
        pixel.paint(img, band & (yy < 28), BRASS[3])
        pixel.paint(img, band & (yy > 45), BRASS[1])
        pixel.paint(img, band & (yy % 6 == 1) & (xx == x + 1), BRASS[4])
    for x, y, n in ((22, 40, 7), (40, 44, 6), (24, 47, 4)):
        pixel.rect(img, x, y, n, 2, VERDE[2])
    for x in (12, 44):
        block(img, x, 52, 8, 9, IRON)
    # The fire door.
    pixel.paint(img, disc(img, 26, 41, 8.6), IRON[1])
    pixel.paint(img, disc(img, 25.6, 40.6, 7.8), IRON[2])
    pixel.paint(img, disc(img, 26, 41, 5.8), AMBER[0])
    out = done(img)
    return shadow(out, 34, 61, 30, 2.4)


def boiler_light(frame: int) -> np.ndarray:
    """The fire behind the bars of the boiler's door."""
    img = tiles(4, 4)
    yy, xx = np.mgrid[0:64, 0:64]
    fire = disc(img, 26, 41, 5.6)
    pixel.paint(img, fire, AMBER[1])
    top = 41 + np.array([1, -1, -3, 0, -2, -4, -1, 1])[(xx + frame * 3) % 8]
    pixel.paint(img, fire & (yy >= top), AMBER[2])
    pixel.paint(img, fire & (yy >= top + 3), AMBER[3])
    pixel.paint(img, fire & (xx % 4 == 1), IRON[0])
    glow = ellipse(img, 26, 60, 12, 3) & ((xx + yy) % 2 == frame % 2)
    pixel.paint(img, glow, AMBER[1])
    return img


def gauges(frame: int) -> np.ndarray:
    """A board with three dials on the wall."""
    img = tiles(2, 2)
    block(img, 1, 3, 30, 25, WOOD)
    pixel.rect(img, 2, 26, 28, 1, WOOD[1])
    for k, (x, y, r) in enumerate(((9, 11, 6), (22, 10, 5), (16, 21, 5))):
        pixel.paint(img, disc(img, x + 0.5, y + 0.5, r + 0.6), BRASS[0])
        pixel.paint(img, disc(img, x + 0.5, y + 0.5, r), BRASS[2])
        pixel.paint(img, disc(img, x, y, r - 1), BRASS[3])
        pixel.paint(img, disc(img, x + 0.5, y + 0.5, r - 1.4), "#f6f1e4")
        a = math.radians((-150, -60, -110)[k] + (0, 14, 22, 8)[(frame + k) % 4])
        for i in range(1, r - 1):
            pixel.put(img, int(x + 0.5 + steady.cos(a) * i), int(y + 0.5 + steady.sin(a) * i), RED[2] if k != 1 else IRON[0])
        pixel.put(img, x, y, IRON[0])
    rivets(img, [(3, 5), (28, 5), (3, 25), (28, 25)], BRASS)
    return done(img)


LEVER_BASE = """
....abbbbbbc....
...abbbbbbbbc...
...abkkkkkkbc...
...abkkkkkkbc...
...abbbbbbbbc...
..abbbbbbbbbbc..
..aBBBBBBBBBBc..
..accccccccccc..
"""


def lever(state: str) -> np.ndarray:
    """A switch as tall as a child: a brass box, a steel rod and a red ball that leans to one side."""
    f = Rig(16, 32)
    way = -1 if state == "left" else 1
    base = f.grid(LEVER_BASE, {"a": BRASS[3], "b": BRASS[2], "B": BRASS[1], "c": BRASS[1], "k": IRON[0]}, 0, 23)
    x = 8 + way * 5
    rod = f.limb([(8 + way * 0.5, 26), (x, 11)], [2.4, 2.4], "steel")
    ball = pixel.new(16, 32)
    pixel.paint(ball, disc(ball, x, 9, 3.1), RED[2])
    pixel.paint(ball, disc(ball, x, 9, 3.1) & ~disc(ball, x - 1, 8, 3.1), RED[1])
    pixel.put(ball, int(x) - 1, 7, "#ffd8c8")
    out = pixel.stack([rod, base, f.layer(ball)], LINE)
    return shadow(out, 9, 30, 8, 2)


def lever_barred(state: str) -> np.ndarray:
    """The same switch between bars, in the gap beside the gate: a hand gets through, a person does not."""
    img = tiles(1, 2)
    for x in (0, 13):
        pipe(img, x, 4, 27, 3, IRON, True)
        pixel.rect(img, x, 3, 3, 2, BRASS[3])
        pixel.rect(img, x, 30, 3, 1, IRON[0])
    pixel.rect(img, 0, 20, 16, 2, IRON[3])
    pixel.rect(img, 0, 22, 16, 1, IRON[1])
    pixel.over(img, lever(state))
    return img


def valve(up: bool, turn: int) -> np.ndarray:
    """A hand wheel on a post. The plate below says up or down."""
    f = Rig(32, 32)
    img = pixel.new(32, 32)
    pipe(img, 12, 19, 10, 8, COPPER, True)
    block(img, 9, 28, 14, 3, BRASS)
    ramp = VERDE if up else RED
    ring = disc(img, 16, 10, 9) & ~disc(img, 16, 10, 6.6)
    layer = pixel.new(32, 32)
    pixel.paint(layer, ring, ramp[2])
    pixel.paint(layer, ring & ~disc(img, 17, 11, 9), ramp[3])
    pixel.paint(layer, ring & ~disc(img, 15, 9, 9), ramp[1])
    for k in range(4):
        a = math.radians(turn * 30 + k * 90)
        for i in range(2, 8):
            for d in (0, 1):
                pixel.put(layer, int(16 + steady.cos(a) * i - steady.sin(a) * d * 0.9), int(10 + steady.sin(a) * i + steady.cos(a) * d * 0.9), ramp[2 if d == 0 else 1])
    pixel.paint(layer, disc(img, 16, 10, 2.6), BRASS[2])
    pixel.put(layer, 15, 9, BRASS[4])
    plate = pixel.new(32, 32)
    block(plate, 9, 20, 14, 7, IRON)
    arrow = "...a...\n..aaa..\n.aaaaa.\naa.a.aa\n...a..." if up else "...a...\naa.a.aa\n.aaaaa.\n..aaa..\n...a..."
    pixel.grid(plate, 13, 21, arrow, {"a": "#f6f1e4"})
    out = pixel.stack([f.layer(img), f.layer(plate), f.layer(layer)], LINE)
    return shadow(out, 17, 30, 11, 2)


def tide_gauge(level: int, frame: int = 0) -> np.ndarray:
    """A glass tube in a brass frame. The water in it stands as high as in the canal."""
    img = tiles(1, 3)
    block(img, 2, 40, 12, 6, BRASS)
    block(img, 3, 4, 10, 37, BRASS)
    pixel.rect(img, 5, 7, 6, 31, PIT[0])
    top = (31, 20, 9)[level]
    pixel.rect(img, 5, top, 6, 38 - top, CANAL[2])
    pixel.rect(img, 5, top, 6, 1, CANAL[4])
    pixel.rect(img, 5, top + 1, 2, 37 - top, CANAL[3])
    for y in (9, 20, 31):
        pixel.rect(img, 11, y, 3, 1, IRON[0])
        pixel.rect(img, 2, y, 2, 1, IRON[0])
    pixel.grid(img, 5, 0, ".bbb..\nb..kb.\nbbbbbb\n.bbb..", {"b": BRASS[2], "k": IRON[0]})  # a small fish on top
    return shadow(done(img), 9, 46, 8, 1.8)


# Ropes, stairs, ways in and out --------------------------------------------------------------------

def bell_ropes() -> np.ndarray:
    """Four ropes from the bells high above, each with a striped grip of wool."""
    img = tiles(3, 4)
    for k, (x, end) in enumerate(((6, 48), (17, 54), (29, 50), (40, 55))):
        for y in range(end):
            pixel.rect(img, x, y, 2, 1, RAMP["canvas"][3 if (y // 2) % 2 else 2])
            pixel.put(img, x + 1, y, RAMP["canvas"][1])
        for i in range(12):
            y = end - 20 + i
            color = (RED, RAMP["cream"], RAMP["blue"])[(i // 3 + k) % 3]
            wide = 4 if 0 < i < 11 else 3
            pixel.rect(img, x - 1, y, wide, 1, color[2])
            pixel.put(img, x - 1, y, color[3])
            pixel.put(img, x + wide - 2, y, color[1])
        pixel.rect(img, x - 1, end - 1, 4, 3, RAMP["canvas"][2])
        pixel.rect(img, x - 1, end + 1, 4, 1, RAMP["canvas"][1])
    out = done(img)
    out[0][img[0, :, 3] == 0] = 0
    return out


def iron_stair() -> np.ndarray:
    """The winding stair up to the bell tower."""
    w, h = 64, 96
    layers = []
    f = Rig(w, h)
    cx, foot = 32.0, 86.0
    count = 22
    rise, deep = 5.0, 5.4
    treads = []
    for i in range(count):
        a = math.radians(90 + i * 30)
        y = foot - i * rise
        treads.append((steady.sin(a), i, a, y))
    back = [t for t in treads if t[0] < 0]
    front = [t for t in treads if t[0] >= 0]

    def tread(a: float, y: float) -> np.ndarray:
        half = math.radians(17)
        points = [(cx + steady.cos(a) * 3, y + steady.sin(a) * 0.9)]
        for k in range(5):
            b = a - half + 2 * half * k / 4
            points.append((cx + steady.cos(b) * 26, y + steady.sin(b) * deep))
        mask = pixel.poly(w, h, points)
        img = pixel.new(w, h)
        thick = (pixel.shift(mask, 0, 1) | pixel.shift(mask, 0, 2)) & ~mask
        pixel.paint(img, thick, IRON[1])
        pixel.paint(img, mask, IRON[2] if steady.sin(a) < -0.3 else IRON[3])
        pixel.paint(img, facing(mask, 0, -1), IRON[4])
        pixel.paint(img, facing(mask, 0, 1), BRASS[2])
        return f.layer(img)

    def rail(some: list) -> None:
        for _, i, a, y in some:
            x, base = cx + steady.cos(a) * 25.4, y + steady.sin(a) * deep
            post = pixel.new(w, h)
            pixel.rect(post, int(x), int(base) - 12, 1, 12, BRASS[2])
            layers.append(post)

    def hand(some: list) -> None:
        for _, i, a, y in some:
            points = [(cx + steady.cos(a + math.radians(d)) * 25.6, y - d / 30 * rise + steady.sin(a + math.radians(d)) * deep - 12) for d in (-15, 0, 15)]
            layers.append(f.layer(f.tone(f.limb_mask(points, [2.2, 2.2, 2.2]), BRASS, 1, 0)))

    for t in sorted(back, key=lambda v: v[1]):
        layers.append(tread(t[2], t[3]))
    rail(back)
    hand(back)
    pole = pixel.new(w, h)
    pipe(pole, 29, 0, 88, 6, IRON, True)
    for y in (20, 44, 68):
        flange(pole, 29, y, 6, BRASS, True)
    layers.append(f.layer(pole))
    for t in sorted(front, key=lambda v: v[1]):
        layers.append(tread(t[2], t[3]))
    rail(front)
    hand(front)
    base = pixel.new(w, h)
    layers.append(base)
    out = pixel.stack(layers, LINE)
    return shadow(out, 33, 88, 29, 7)


def hatch(state: str) -> np.ndarray:
    """The way in that only Corin remembers: an iron lid in the floor with a ring."""
    img = tiles(2, 2)
    block(img, 2, 6, 28, 24, IRON)
    pixel.rect(img, 4, 8, 24, 20, IRON[0])
    if state == "shut":
        block(img, 5, 9, 22, 18, [IRON[0], IRON[1], mix(IRON[1], IRON[2], 0.6), IRON[3]])
        rivets(img, [(7, 11), (23, 11), (7, 24), (23, 24)], BRASS)
        for y in (14, 21):
            pixel.rect(img, 8, y, 16, 1, IRON[1])
        ring = disc(img, 16, 18, 4.4) & ~disc(img, 16, 18, 2.6)
        pixel.paint(img, ring, BRASS[2])
        pixel.paint(img, ring & ~disc(img, 16.8, 18.8, 4.4), BRASS[3])
        pixel.rect(img, 14, 13, 4, 2, BRASS[1])
    else:
        pixel.rect(img, 5, 9, 22, 18, PIT[0])
        for y in (13, 18, 23):
            pixel.rect(img, 11, y, 10, 1, IRON[3])
        for x in (11, 20):
            pixel.rect(img, x, 9, 1, 18, BRASS[2])
        pixel.rect(img, 5, 9, 22, 2, PIT[0])
        block(img, 4, 0, 24, 8, [IRON[0], IRON[1], IRON[2], IRON[3]])  # the lid, folded back
        rivets(img, [(6, 2), (24, 2)], BRASS)
        pixel.rect(img, 13, 3, 6, 2, BRASS[2])
    return done(img)


def doorway() -> np.ndarray:
    """An arch of dressed stone in a wall, two tiles of passage between brass-bound posts. The way
    through is drawn dark at the top only, because the floor goes on below it."""
    w, h = 64, 48
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]

    def dome(rx: float, ry: float, spring: float = 30) -> np.ndarray:
        return (((xx + 0.5 - 32) / rx) ** 2 + ((yy + 0.5 - spring) / ry) ** 2 <= 1) & (yy < spring) | (np.abs(xx + 0.5 - 32) < rx) & (yy >= spring)

    ring = dome(26, 25) & ~dome(16, 15)
    pixel.paint(img, ring, STONE[2])
    a = np.degrees(steady.arctan2(30 - yy - 0.5, xx + 0.5 - 32))
    stone = np.where(yy < 30, np.floor(a / 22.5), 20 + (yy - 30) // 9 + (xx > 32) * 7)
    joint = ring & ((stone != np.roll(stone, 1, axis=1)) | (stone != np.roll(stone, 1, axis=0)))
    pixel.paint(img, ring & (xx < 34) & (yy < 28), mix(STONE[2], STONE[3], 0.6))
    pixel.paint(img, ring & (xx > 46), mix(STONE[1], STONE[2], 0.6))
    pixel.paint(img, pixel.shift(joint, 1, 1) & ring, STONE[3])
    pixel.paint(img, joint, STONE[1])
    band = dome(17.6, 16.6) & ~dome(16, 15)
    pixel.paint(img, band, BRASS[2])
    pixel.paint(img, band & (xx < 30), BRASS[3])
    pixel.paint(img, band & (xx > 40), BRASS[1])
    dark = dome(16, 15) & (yy < 30)
    pixel.paint(img, dark, PIT[0])
    pixel.paint(img, dark & (yy > 24), PIT[1])
    pixel.paint(img, dark & (yy > 27) & ((xx + yy) % 2 == 0), IRON[1])
    # The keystone: a small brass wheel, the sign of the Tidewrights.
    key = pixel.new(w, h)
    cog(key, 32, 9.5, 8, 8, 0, BRASS, 0, 2.2, COPPER)
    out = pixel.stack([img, pixel.inner_line(key, LINE)], LINE)
    return out


def canal_gate(state: str) -> np.ndarray:
    """The lift gate to the canal, three tiles wide: bars of iron with a brass wheel in the middle."""
    w, h = 80, 64
    img = pixel.new(w, h)
    f = Rig(w, h)
    raised = state == "open"
    for x in (2, 68):
        block(img, x, 8, 10, 55, STONE)
        pixel.rect(img, x + 2, 12, 6, 47, STONE[1])
        block(img, x + 3, 12, 4, 47, BRASS)
        for y in range(15, 57, 5):
            pixel.rect(img, x + 3, y, 4, 1, BRASS[0])
    block(img, 0, 2, 80, 9, STONE)
    pixel.rect(img, 6, 5, 68, 3, BRASS[1])
    pixel.rect(img, 6, 5, 68, 1, BRASS[3])
    layers = []
    bars = pixel.new(w, h)
    top, low = (-24, 17) if raised else (11, 62)
    for x in range(14, 66, 7):
        pipe(bars, x, max(top, 11), low - max(top, 11), 3, IRON, True)
        pixel.put(bars, x + 1, low, IRON[2])
    for y in ((13,) if raised else (17, 34, 52)):
        block(bars, 12, y, 56, 4, IRON)
        for x in range(15, 66, 7):
            pixel.put(bars, x, y + 1, BRASS[3])
    layers.append(f.layer(bars))
    layers.append(f.layer(img))
    if not raised:
        wheel = pixel.new(w, h)
        cog(wheel, 40, 36, 13.4, 10, 5, BRASS, 0, 3, COPPER, 2)
        layers.append(f.layer(wheel))
    for x in (12, 64):
        small = pixel.new(w, h)
        cog(small, x + 2, 7, 7, 8, 0, BRASS, 22 if raised else 0, 2, COPPER)
        layers.append(f.layer(small))
    return pixel.stack(layers, LINE)


# Lamps ---------------------------------------------------------------------------------------------

def hanging_lamp() -> np.ndarray:
    """A brass cage on a chain, for the face of a wall."""
    img = tiles(1, 2)
    for y in range(0, 10, 2):
        pixel.rect(img, 7, y, 2, 1, BRASS[2] if y % 4 else BRASS[1])
    pixel.grid(img, 3, 9, """
...bbbb...
..bBBBBc..
.bBBBBBBc.
bbbbbbbbcc
.k.k..k.k.
.k.k..k.k.
.k.k..k.k.
.k.k..k.k.
.k.k..k.k.
.k.k..k.k.
.bbbbbbbc.
..cccccc..
""", {"b": BRASS[3], "B": BRASS[2], "c": BRASS[1], "k": BRASS[1]})
    pixel.rect(img, 5, 14, 6, 5, AMBER[1])
    for x in (4, 6, 9, 11):
        pixel.rect(img, x, 13, 1, 6, BRASS[1])
    return done(img)


def lamp_light(frame: int) -> np.ndarray:
    """The light of a hanging lamp, three tiles wide around it."""
    img = tiles(3, 2)
    yy, xx = np.mgrid[0:32, 0:48]
    r = (13.0, 13.6, 14.2, 13.6)[frame]
    warm = mix(AMBER[2], BRICK[3], 0.6)
    pixel.paint(img, disc(img, 24, 16, r) & (xx % 4 == yy // 2 % 2 * 2) & (yy % 2 == 0), warm)
    pixel.paint(img, disc(img, 24, 16, r - 4.5) & ((xx + yy) % 2 == 0) & (yy % 2 == 0), warm)
    img[disc(img, 24, 15, 6.8)] = 0
    glass = (xx >= 21) & (xx < 27) & (yy >= 13) & (yy < 19)
    pixel.paint(img, glass, AMBER[3])
    pixel.paint(img, glass & (np.abs(xx - 23.5) < 1.6) & (yy > 13 - frame % 2), AMBER[4])
    pixel.paint(img, glass & (xx == 22), BRASS[1])
    pixel.paint(img, glass & (xx == 25), BRASS[1])
    return img


def lamp_post() -> np.ndarray:
    """A lamp on a brass post, for the ledges."""
    img = tiles(1, 2)
    pipe(img, 6, 12, 17, 3, BRASS, True)
    block(img, 4, 28, 8, 3, BRASS)
    pixel.grid(img, 3, 1, "...bb....\n..bBBc...\n.bBBBBc..\nbbbbbbbc.\n.k.gg.k..\n.kggggk..\n.kggggk..\n.k.gg.k..\n.bbbbbc..\n..ccc....", {"b": BRASS[3], "B": BRASS[2], "c": BRASS[1], "k": BRASS[1], "g": AMBER[1]})
    return shadow(done(img), 8, 30, 6, 1.6)


def post_light(frame: int) -> np.ndarray:
    img = tiles(3, 3)
    yy, xx = np.mgrid[0:48, 0:48]
    r = (12.5, 13.2, 13.8, 13.2)[frame]
    warm = mix(AMBER[2], IRON[3], 0.6)
    pixel.paint(img, disc(img, 23, 23.5, r) & (xx % 4 == yy // 2 % 2 * 2) & (yy % 2 == 0), warm)
    pixel.paint(img, disc(img, 23, 23.5, r - 4.5) & ((xx + yy) % 2 == 0) & (yy % 2 == 0), warm)
    img[disc(img, 23, 23, 6.4)] = 0
    pixel.grid(img, 20, 21, ".aa.\naWWa\naWWa\n.aa.", {"a": AMBER[3], "W": AMBER[4]})
    return img


# Marks on the floor --------------------------------------------------------------------------------

def dock(across: bool) -> np.ndarray:
    """Where the arm of a wheel comes in: brass stripes along the edge of a ledge."""
    img = pixel.new(48, 16) if across else pixel.new(16, 48)
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    along, depth = (xx, yy) if across else (yy, xx)
    band = (along >= 2) & (along < 46) & (depth >= 5) & (depth < 11)
    pixel.paint(img, band, IRON[0])
    stripe = band & ((along + depth) % 8 < 4) & (depth > 5) & (depth < 10)
    pixel.paint(img, stripe, BRASS[2])
    pixel.paint(img, stripe & (depth == 6), BRASS[3])
    return img


def ring() -> np.ndarray:
    """A brass mooring ring in the floor: Tessa's ribbon holds on it."""
    img = tiles(1, 1)
    pixel.paint(img, disc(img, 8, 8, 7), IRON[1])
    pixel.paint(img, disc(img, 8, 8, 6), IRON[0])
    circle = disc(img, 8, 8, 5.6) & ~disc(img, 8, 8, 3.4)
    pixel.paint(img, circle, BRASS[2])
    pixel.paint(img, circle & ~disc(img, 8.8, 8.8, 5.6), BRASS[3])
    pixel.paint(img, circle & ~disc(img, 7.2, 7.2, 5.6), BRASS[1])
    pixel.rect(img, 7, 1, 2, 4, RAMP["steel"][2])
    pixel.put(img, 7, 1, RAMP["steel"][3])
    pixel.put(img, 5, 5, BRASS[4])
    return img


def puddle(small: bool, frame: int) -> np.ndarray:
    img = tiles(1 if small else 2, 1)
    w = img.shape[1]
    yy, xx = np.mgrid[0:16, 0:w]
    if small:
        spots = ((7, 7.5, 5.6, 3.6), (9.5, 9.5, 5, 3.2))
    else:
        spots = ((12, 7.5, 10.5, 4), (20, 9.5, 10, 3.6), (26, 7, 4, 2.4))
    d = np.min([steady.hypot((xx + 0.5 - cx) / rx, (yy + 0.5 - cy) / ry) for cx, cy, rx, ry in spots], axis=0)
    pixel.paint(img, d < 1, IRON[1])
    pixel.paint(img, d < 0.86, CANAL[1])
    pixel.paint(img, d < 0.68, CANAL[2])
    pixel.rect(img, w // 2 - 4 + frame, 7, 4, 1, CANAL[3])
    pixel.put(img, w // 2 + 2 - frame, 9, CANAL[4])
    return img


def moss_patch(variant: int) -> np.ndarray:
    img = tiles(2, 1)
    yy, xx = np.mgrid[0:16, 0:32]
    d = steady.hypot((xx - 15.5) / 14, (yy - 8) / 6) + 0.18 * steady.sin(xx * 1.1 + variant * 2) + 0.12 * steady.sin(yy * 1.9 + xx * 0.7)
    pixel.paint(img, d < 0.98, mix(VERDE[1], IRON[1], 0.4))
    pixel.paint(img, d < 0.8, VERDE[1])
    for x, y in ((6, 7), (11, 5), (13, 9), (18, 6), (20, 10), (24, 7)):
        pixel.grid(img, x, y + variant * (1 if x % 2 else -1), ".cc\nccb\nb.b", {"c": VERDE[3], "b": VERDE[2]})
    return img


def weeds() -> np.ndarray:
    """Water weed that hangs from a coping."""
    img = tiles(1, 2)
    for x, drop, tone in ((1, 11, 0), (5, 17, 0), (9, 22, 0), (13, 13, 0), (3, 20, 1), (7, 26, 1), (11, 18, 1)):
        for y in range(3, drop):
            at = x + (y // 4) % 2
            pixel.rect(img, at, y, 2 if y < drop - 5 else 1, 1, VERDE[tone])
            if tone and y % 4 < 2:
                pixel.put(img, at, y, VERDE[2])
    pixel.grid(img, 1, 1, "..bcbbcbcbcb..\n.bbcbccbbcbbcb\n..abbabbabbab.", {"a": VERDE[0], "b": VERDE[1], "c": VERDE[2]})
    return img


# Loose things --------------------------------------------------------------------------------------

def crate(img: np.ndarray, x: int, y: int, w: int, h: int, tall: int) -> None:
    """A wooden box with its top showing."""
    pixel.rect(img, x, y, w, h, WOOD[3])
    pixel.rect(img, x, y, w, 1, WOOD[4])
    pixel.rect(img, x, y + h // 2, w, 1, WOOD[2])
    pixel.rect(img, x, y + h, w, tall, WOOD[2])
    pixel.rect(img, x, y + h, w, 1, WOOD[1])
    for k in range(1, 3):
        pixel.rect(img, x, y + h + k * tall // 3, w, 1, WOOD[1])
    for bx in (x, x + w - 3):
        pixel.rect(img, bx, y + h, 3, tall, WOOD[3] if bx == x else WOOD[1])
        pixel.put(img, bx + 1, y + h + 2, IRON[0])
        pixel.put(img, bx + 1, y + h + tall - 2, IRON[0])


def crates() -> np.ndarray:
    """What the bandits have unscrewed so far: boxes full of brass."""
    img = tiles(2, 2)
    crate(img, 13, 3, 15, 6, 10)
    out = done(img)
    img = tiles(2, 2)
    crate(img, 2, 12, 17, 6, 12)
    pixel.rect(img, 4, 13, 13, 4, IRON[0])
    cog(img, 8, 13, 5, 6, 0, BRASS, 10, 1.8)
    cog(img, 14, 14, 4, 6, 0, COPPER, 0, 1.6)
    pixel.rect(img, 2, 17, 17, 2, WOOD[3])
    pixel.over(out, done(img))
    img = tiles(2, 2)
    pipe(img, 21, 22, 9, 5, COPPER)
    pipe(img, 20, 26, 10, 4, BRASS)
    pixel.over(out, done(img))
    return shadow(out, 17, 30, 15, 2)


def loot() -> np.ndarray:
    """A sack that spills screws, dials and a door handle."""
    img = tiles(2, 1)
    c = RAMP["canvas"]
    sack = ellipse(img, 9, 9, 8, 6) | ellipse(img, 16, 10, 5, 4)
    shaded(img, sack, c)
    pixel.paint(img, sack & (np.mgrid[0:16, 0:32][1] % 5 == 2) & (np.mgrid[0:16, 0:32][0] > 8), c[1])
    pixel.paint(img, ellipse(img, 19, 10, 2.4, 3.2), IRON[0])
    pixel.rect(img, 3, 3, 4, 2, RED[2])
    cog(img, 24, 11, 4.4, 6, 0, BRASS, 0, 1.7)
    pixel.rect(img, 28, 8, 2, 2, BRASS[3])
    pixel.rect(img, 19, 13, 3, 2, COPPER[3])
    pixel.rect(img, 28, 13, 3, 1, BRASS[2])
    return shadow(done(img), 16, 14, 15, 1.8)


def barrel() -> np.ndarray:
    img = tiles(1, 2)
    for i, shade in enumerate("123433322211"):
        x = 2 + i
        bow = 1 if i in (0, 11) else 0
        pixel.rect(img, x, 12 + bow, 1, 17 - 2 * bow, WOOD[int(shade)])
    pixel.paint(img, ellipse(img, 8, 12, 6, 2.6), WOOD[1])
    pixel.paint(img, ellipse(img, 8, 12, 4.8, 1.8), WOOD[2])
    for y in (16, 24):
        pixel.rect(img, 2, y, 12, 2, IRON[2])
        pixel.rect(img, 4, y, 3, 1, IRON[4])
    return shadow(done(img), 9, 29, 7, 2)


def tools_box() -> np.ndarray:
    """An oil can and a wrench that somebody put down for a moment, long ago."""
    img = tiles(1, 1)
    pixel.grid(img, 1, 1, """
......k.......
.....k........
....bb........
...bbbb....s.s
...bBBBc...sss
..bBBBBc....s.
..bBBBBcb...s.
..bBBBBc.b..s.
..bBBBBcb...s.
..bBBBBc...sss
..ccccc....s.s
""", {"k": BRASS[1], "b": COPPER[3], "B": COPPER[2], "c": COPPER[1], "s": RAMP["steel"][2]})
    return shadow(done(img), 8, 13, 7, 1.8)


def fallen_gear() -> np.ndarray:
    """A broken wheel that leans on the wall."""
    img = tiles(2, 2)
    old = RUST
    cog(img, 15, 17, 13.4, 14, 5, old, 20, 3.4, IRON, 1.8)
    img[:9, 20:] = 0
    img[9:12, 24:] = 0
    pixel.rect(img, 9, 10, 4, 2, RUST[4])
    pixel.rect(img, 6, 20, 3, 3, VERDE[2])
    out = done(img)
    return shadow(out, 17, 30, 13, 2)


def broken_wall() -> np.ndarray:
    """A hole in the brick: the ends of the courses, the dark behind them, and what fell out."""
    img = tiles(3, 2)
    yy, xx = np.mgrid[0:32, 0:48]
    d = steady.hypot((xx - 23.5) / 18, (yy - 13) / 14)
    jag = np.where((yy // 4 % 2) == 0, (xx // 4) % 2, ((xx + 2) // 4) % 2) * 0.16
    hole = (d + jag < 1) & (yy > 2)
    pixel.paint(img, pixel.grow(hole, True) & (yy > 2), BRICK[1])
    pixel.paint(img, pixel.shift(hole, 0, 1) & ~hole, BRICK[3])
    pixel.paint(img, hole, PIT[0])
    pixel.paint(img, hole & (d < 0.55), PIT[1])
    for x, y, w, tone in ((6, 25, 8, 2), (13, 27, 7, 1), (21, 24, 7, 3), (27, 27, 8, 2), (36, 25, 7, 2), (18, 28, 6, 2), (33, 28, 5, 3)):
        pixel.rect(img, x, y, w, 4, BRICK[tone])
        pixel.rect(img, x, y, w, 1, BRICK[min(tone + 1, 4)])
        pixel.rect(img, x, y + 3, w, 1, BRICK[0])
        pixel.rect(img, x + w - 1, y, 1, 4, BRICK[1])
    return img


def chains(hook: bool) -> np.ndarray:
    """Chains from above, one with a hook."""
    img = tiles(1, 4)
    for x, end in (((8, 46),) if hook else ((4, 40), (11, 54))):
        for y in range(0, end, 4):
            pixel.grid(img, x - 1, y, ".b.\nb.c\nb.c\n.c." if (y // 4) % 2 else ".b.\n.b.\n.c.\n.c.", {"b": IRON[3], "c": IRON[2]})
    if hook:
        pixel.grid(img, 3, 45, "...bbbb...\n...bcck...\n....bc....\n....bc....\n....bcc...\n.....bcc..\nb.....bc..\nbb....bc..\n.bc..bcc..\n..bbbcc...\n...ccc....", {"b": BRASS[3], "c": BRASS[1], "k": IRON[0]})
    out = done(img)
    out[0][img[0, :, 3] == 0] = 0
    return out


def railing(long: int) -> np.ndarray:
    """A low brass rail along a ledge."""
    img = tiles(long, 1)
    w = long * T
    for x in range(2, w, 14):
        pixel.rect(img, x, 5, 2, 10, BRASS[1])
        pixel.put(img, x, 5, BRASS[3])
        pixel.rect(img, x - 1, 4, 4, 2, BRASS[3])
    pixel.rect(img, 0, 6, w, 2, BRASS[2])
    pixel.rect(img, 0, 6, w, 1, BRASS[3])
    pixel.rect(img, 0, 11, w, 1, BRASS[1])
    return done(img)


def steam(frame: int) -> np.ndarray:
    img = tiles(1, 2)
    for x, y, r in (((8, 29, 2.0), (9, 24, 2.6)), ((8, 27, 2.4), (10, 20, 3.0)), ((9, 24, 2.8), (10, 15, 2.6)), ((9, 20, 3.0), (11, 10, 1.6)))[frame]:
        pixel.paint(img, disc(img, x, y, r), "#c9dcd8")
        pixel.paint(img, disc(img, x - 0.8, y - 0.8, r * 0.6), "#eef6ee")
    return img


# The bell to save at -------------------------------------------------------------------------------

def save_bell(frame: int) -> np.ndarray:
    """A brass hand bell in a small gallows, polished by everyone who came by. The place to rest and save."""
    img = tiles(1, 2)
    block(img, 2, 27, 12, 4, STONE)
    for x in (2, 12):
        pixel.rect(img, x, 10, 2, 17, WOOD[2])
        pixel.rect(img, x, 10, 1, 17, WOOD[3])
    pixel.rect(img, 1, 8, 14, 3, WOOD[3])
    pixel.rect(img, 1, 10, 14, 1, WOOD[1])
    bell = RAMP["bellmetal"]
    pixel.grid(img, 3, 11, """
....bb....
...bccb...
..bcCCbd..
..bcCbbd..
..bcCbbd..
.bcCcbbbd.
.bcCcbbbd.
bccccbbbbd
dddddddddd
....kk....
""", {"b": bell[2], "c": bell[3], "C": bell[4], "d": bell[1], "k": IRON[0]})
    out = done(img)
    if frame in (1, 2):
        x, y = ((5, 13), (6, 12))[frame - 1]
        pixel.grid(out, x - 1, y - 1, ".w.\nwWw\n.w.", {"w": bell[4], "W": "#ffffff"})
    return shadow(out, 9, 30, 8, 1.8)


# The canal -----------------------------------------------------------------------------------------

def raft(w: int, h: int, frame: int, aground: bool = False) -> np.ndarray:
    """Planks on brass floats. Afloat it has a ring of foam; aground it lies in the silt."""
    img = tiles(w, h)
    pw, ph = w * T, h * T
    x0, y0, x1, y1 = 1, 1, pw - 1, ph - 3
    wood = RAMP["driftwood"] if aground else WOOD
    along = w >= h
    for y in range(y0, y1):
        for x in range(x0, x1):
            k = (y - y0) if along else (x - x0)
            shade = 3 if k % 5 == 0 else 1 if k % 5 == 4 else 2
            pixel.put(img, x, y, wood[shade])
    joints = range(x0 + 11, x1, 17) if along else range(y0 + 11, y1, 17)
    for i, j in enumerate(joints):
        for k in range(0, (y1 - y0) if along else (x1 - x0), 5):
            if (k // 5 + i) % 2:
                pixel.rect(img, *((j, y0 + k, 1, 4) if along else (x0 + k, j, 4, 1)), wood[0])
    for at in ((3, pw - 7) if along else (3, ph - 9)):
        block(img, *((at, y0, 4, y1 - y0) if along else (x0, at, x1 - x0, 4)), [wood[0], wood[1], mix(wood[1], wood[2], 0.5), wood[3]])
    for x in (x0 + 2, x1 - 5):
        for y in (y0 + 1, y1 - 5):
            pixel.rect(img, x, y, 3, 3, BRASS[2])
            pixel.put(img, x, y, BRASS[4])
            pixel.put(img, x + 2, y + 2, BRASS[0])
    pixel.rect(img, x0, y1, x1 - x0, 2, wood[0])
    if aground:
        for x in range(2, pw - 2, 5):
            pixel.rect(img, x, ph - 2, 3, 1, SILT[3])
        pixel.rect(img, pw // 2 - 4, y0 + 4, 7, 2, VERDE[2])
        pixel.rect(img, pw // 2 - 1, y0 + 6, 5, 1, VERDE[1])
        return img
    yy, xx = np.mgrid[0:ph, 0:pw]
    edge = (img[..., 3] == 0) & (((xx + yy + frame * 3) % 9) < 6)
    pixel.paint(img, edge, CANAL[4] if frame % 2 else CANAL[3])
    return img


def plank(down: bool) -> np.ndarray:
    """A short bridge with cleats from a raft over the rim of the canal, two people wide. `down` is for
    walking up and down, the other one for walking to the side."""
    img = tiles(2, 1) if down else tiles(1, 2)
    h, w = img.shape[:2]
    for k in range(2, (w if down else h) - 2):  # boards along the way people walk
        shade = 4 if k % 7 == 2 else 1 if k % 7 == 1 else 3
        pixel.rect(img, *((k, 0, 1, h) if down else (0, k, w, 1)), WOOD[shade])
    for k in (2, 7, 12):
        pixel.rect(img, *((3, k, w - 6, 2) if down else (k, 3, 2, h - 6)), WOOD[2])
        pixel.rect(img, *((3, k + 1, w - 6, 1) if down else (k + 1, 3, 1, h - 6)), WOOD[0])
    for side in (0, (w if down else h) - 2):
        pixel.rect(img, *((side, 0, 2, h) if down else (0, side, w, 2)), BRASS[1])
        pixel.rect(img, *((side, 0, 1, h) if down else (0, side, w, 1)), BRASS[3])
    return img


def bank(long: int, state: str) -> np.ndarray:
    """What shows of the north wall of the canal below its rim: all of it at low water, a strip at middle."""
    img = tiles(long, 1)
    w = long * T
    yy, xx = np.mgrid[0:16, 0:w]
    deep = 13 if state == "low" else 4
    pixel.paint(img, yy < deep, STONE[1])
    pixel.paint(img, (yy < deep) & (yy % 7 == 6), STONE[0])
    pixel.paint(img, (yy < deep) & (yy % 7 == 0), mix(STONE[1], STONE[2], 0.4))
    pixel.paint(img, (yy < deep) & ((xx + (yy // 7) * 8) % 16 == 15), STONE[0])
    slime = 4 + np.array([0, 1, 2, 2, 1, 0, 0, 1, 3, 2, 1, 0, 1, 1, 0, 0])[xx % 16]
    if state == "low":
        pixel.paint(img, (yy >= slime) & (yy < deep) & ((xx + yy) % 5 != 0), mix(STONE[1], VERDE[1], 0.55))
        pixel.paint(img, (yy >= slime + 4) & (yy < deep), VERDE[0])
        pixel.paint(img, (yy >= deep) & (yy < deep + 2), SILT[0])
        pixel.paint(img, (yy == deep + 2) & (xx % 3 > 0), SILT[1])
    else:
        pixel.paint(img, (yy >= 2) & (yy < deep), mix(STONE[0], VERDE[1], 0.5))
        pixel.paint(img, (yy == deep) & (xx % 7 < 5), CANAL[4])
        pixel.paint(img, (yy > deep) & (yy < deep + 3), CANAL[1])
        pixel.paint(img, (yy == deep + 3) & ((xx * 3) % 5 < 3), CANAL[1])
    return img


def brim(long: int, frame: int) -> np.ndarray:
    """High water in front of the rim: it hides the wall and laps over the edge."""
    img = tiles(long, 1)
    w = long * T
    b = RAMP["canal_brim"]
    yy, xx = np.mgrid[0:16, 0:w]
    top = 9 + np.array([0, 0, 1, 1, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 1, 0])[(xx + frame * 2) % 16]
    pixel.paint(img, yy >= top, b[2])
    pixel.paint(img, yy == top, b[4])
    pixel.paint(img, (yy == top + 2) & ((xx + frame * 2) % 9 < 5), b[3])
    return img


def outfall(frame: int, long: int = 3) -> np.ndarray:
    """A bronze fish head in the wall that pours water into the canal."""
    img = tiles(2, long)
    f = Rig(32, long * T)
    head = pixel.new(32, long * T)
    v = VERDE
    shaded(head, ellipse(head, 16, 10, 11, 8.5), v)
    pixel.paint(head, ellipse(head, 16, 14, 6.4, 4.6), v[0])
    lip = ellipse(head, 16, 14, 8, 6) & ~ellipse(head, 16, 14, 6.4, 4.6)
    pixel.paint(head, lip, v[3])
    for x in (8, 22):
        pixel.rect(head, x, 5, 3, 3, BRASS[3])
        pixel.put(head, x + 1, 6, IRON[0])
    pixel.grid(head, 13, 0, ".vVv..\nvVVVv.\n.v.v..", {"v": v[2], "V": v[3]})
    out = pixel.outline(head, LINE)
    yy, xx = np.mgrid[0:long * T, 0:32]
    fall = (np.abs(xx + 0.5 - 16) < 5) & (yy >= 14) & (yy < long * T - 4)
    pixel.paint(out, fall, CANAL[3])
    pixel.paint(out, fall & ((yy - frame * 4 + (xx * 5) % 11) % 16 < 7) & (xx % 2 == 0), CANAL[4])
    pixel.paint(out, fall & (xx == 20), CANAL[2])
    foam = ellipse(out, 16, long * T - 4, 9 + frame % 2, 3)
    pixel.paint(out, foam & ((xx + yy + frame) % 3 > 0), CANAL[4])
    pixel.paint(out, foam & ((xx * 3 + yy + frame) % 5 == 0), "#ffffff")
    return out


def tunnel_mouth() -> np.ndarray:
    """The arch over the tunnel that only low water opens. Two tiles of passage lie below it."""
    w, h = 64, 48
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]

    def dome(rx: float, ry: float, spring: float = 30) -> np.ndarray:
        return (((xx + 0.5 - 32) / rx) ** 2 + ((yy + 0.5 - spring) / ry) ** 2 <= 1) & (yy < spring) | (np.abs(xx + 0.5 - 32) < rx) & (yy >= spring)

    ring = dome(24, 22) & ~dome(16, 14)
    pixel.paint(img, ring, STONE[1])
    a = np.degrees(steady.arctan2(30 - yy - 0.5, xx + 0.5 - 32))
    stone = np.where(yy < 30, np.floor(a / 22.5), 20 + (yy - 30) // 8 + (xx > 32) * 7)
    joint = ring & ((stone != np.roll(stone, 1, axis=1)) | (stone != np.roll(stone, 1, axis=0)))
    pixel.paint(img, ring & (xx < 34) & (yy < 28), STONE[2])
    pixel.paint(img, joint, STONE[0])
    pixel.paint(img, ring & (yy > 26) & ((xx * 3 + yy * 5) % 7 < 4), mix(STONE[1], VERDE[1], 0.6))
    dark = dome(16, 14) & (yy < 32)
    pixel.paint(img, dark, PIT[0])
    pixel.paint(img, dark & (yy > 26) & ((xx + yy) % 2 == 0), CANAL[0])
    for x in range(20, 46, 6):  # what is left of a grille
        pixel.rect(img, x, 17, 2, 5 + (x * 7) % 5, IRON[2])
        pixel.rect(img, x, 17, 1, 5 + (x * 7) % 5, IRON[3])
    return pixel.outline(img, LINE)


CHALK = """
...wwww...
...w...w..
...w...w..
...w...w..
...wwww...
..........
...wwww..w
..w....ww.
.w.w....w.
..w....ww.
...wwww..w
"""


def chalk_mark() -> np.ndarray:
    """A pilot's sign in chalk: a small D with a fish under it."""
    img = tiles(1, 1)
    pixel.grid(img, 3, 2, CHALK, {"w": "#eef0e2"})
    for x, y in ((10, 3), (6, 5), (9, 8), (12, 9)):
        pixel.put(img, x, y, "#b9c4bc")
    return img


def chalk_post() -> np.ndarray:
    """A mooring post of stone with the chalk mark on it."""
    img = tiles(1, 2)
    for i, shade in enumerate("123332222111"):
        pixel.rect(img, 2 + i, 8, 1, 22, STONE[int(shade)])
    pixel.paint(img, ellipse(img, 8, 8, 6, 3), STONE[3])
    pixel.paint(img, ellipse(img, 8, 8, 6, 3) & ~ellipse(img, 8.4, 8.8, 6, 3), STONE[4])
    pixel.rect(img, 2, 28, 12, 2, mix(STONE[0], VERDE[1], 0.5))
    pixel.rect(img, 3, 13, 11, 13, STONE[1])
    pixel.grid(img, 3, 14, CHALK, {"w": "#f6f6e8"})
    return shadow(done(img), 9, 30, 8, 1.8)


# Signs of the Tidewrights --------------------------------------------------------------------------

def plaque() -> np.ndarray:
    """A shield of stone and brass: the sun over a wave, held in a toothed ring."""
    img = tiles(3, 2)
    block(img, 2, 1, 44, 29, STONE)
    pixel.rect(img, 4, 3, 40, 25, STONE[1])
    pixel.rect(img, 5, 4, 39, 24, mix(STONE[1], STONE[2], 0.5))
    cog(img, 24, 15, 13.4, 14, 0, BRASS, 11, 2.6)
    pixel.paint(img, disc(img, 24, 15, 9), STONE[0])
    yy, xx = np.mgrid[0:32, 0:48]
    inside = disc(img, 24, 15, 8.4)
    pixel.paint(img, inside, CANAL[1])
    pixel.paint(img, inside & (yy > 16 + np.round(1.4 * steady.sin(xx * 0.9))), CANAL[3])
    pixel.paint(img, inside & (yy > 19 + np.round(1.2 * steady.sin(xx * 0.9 + 2))), CANAL[2])
    d, a = steady.hypot(xx + 0.5 - 24, yy + 0.5 - 13), np.degrees(steady.arctan2(yy + 0.5 - 13, xx + 0.5 - 24)) % 45
    up = yy < 16
    pixel.paint(img, inside & up & (d > 4) & (d < 7) & ((a < 10) | (a > 35)), BRASS[2])
    pixel.paint(img, up & (d < 3.4), BRASS[3])
    for x in (8, 38):
        for k in range(4):
            pixel.rect(img, x, 7 + k * 5, (4, 3, 4, 2)[k], 1, STONE[0])
            pixel.rect(img, x, 8 + k * 5, (4, 3, 4, 2)[k], 1, STONE[3])
    rivets(img, [(4, 3), (42, 3), (4, 26), (42, 26)], BRASS)
    return done(img)


SIGN_WHEEL = """
..rrrrr.....
.r.....r....
r..kk...r.r.
...kk....rr.
..kkkk..rrr.
...kk.......
..k..k......
bbbbbbbbbbb.
...bbb......
..b...b.....
"""
SIGN_TIDE = """
............
.bbbb...rr..
.bbbb..rrrr.
wwwwwww.rr..
............
.bbbb.......
.bbbb...rr..
wwwwwwwrrrr.
........rr..
kkkkkkkkkkkk
"""


def notice(what: str = SIGN_WHEEL) -> np.ndarray:
    """An enamel sign. Beside the first wheel: a figure on an arm, and which way it swings. By the canal:
    a raft that lies higher or lower with the water."""
    img = tiles(1, 2)
    pixel.rect(img, 7, 17, 2, 13, IRON[2])
    pixel.rect(img, 7, 17, 1, 13, IRON[3])
    block(img, 1, 4, 14, 14, [IRON[0], "#b9c4bc", "#eef0e2", "#ffffff"])
    pixel.grid(img, 2, 5, what, {"r": RED[2], "k": IRON[0], "b": BRASS[1], "w": CANAL[2]})
    return shadow(done(img), 9, 30, 5, 1.6)


def chest() -> list[list[np.ndarray]]:
    return [[cay.chest(cay.CHEST_CLOSED)], [cay.chest(cay.CHEST_OPEN)]]
