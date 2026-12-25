"""Everything in the Temple of Two Hands that one half does for the other: water wheels and lily pads, crystals, mirrors
and beams of light, seed pods, living bridges and gates of roots.

Things that belong together wear the same sign in the same color: a cyan wave, a green leaf, an amber sun.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from rig import Rig
from tiles import T, facing

RAMP, LINE, mix = palette.RAMPS, palette.LINE_OF, palette.mix
SLAB, STONE, PIT, WATER, LOW, AMBER = (RAMP[n] for n in ("slab", "carved", "temple_pit", "clear_water", "clear_shallow", "amber_glow"))
MOSS, FERN, JUNGLE, CYAN, BARK, ORCHID, WOVEN, BRASS = (RAMP[n] for n in ("mossy", "fern", "jungle", "cable_cyan", "jungle_bark", "orchid", "woven", "brass"))
DULL = ["#3a3630", "#5d574a", "#7f7864", "#a19980", "#c5bea4"]  # a crystal without light
SHADE = "#3d4a42"


# Shapes --------------------------------------------------------------------------------------------

def tiles(w: int, h: int) -> np.ndarray:
    return pixel.new(w * T, h * T)


def ellipse(img: np.ndarray, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    return ((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / ry) ** 2 <= 1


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


def done(img: np.ndarray) -> np.ndarray:
    return pixel.outline(img, LINE, STONE[0])


def shadow(img: np.ndarray, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    """A shadow on the floor, in every other pixel."""
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    pixel.paint(img, ellipse(img, cx, cy, rx, ry) & (img[..., 3] == 0) & ((xx + yy) % 2 == 0), SHADE)
    return img


# The three signs -----------------------------------------------------------------------------------

SIGNS = {
    "wave": ("""
..........
..kk...kk.
.k..k.k..k
k....k....
..kk...kk.
.k..k.k..k
k....k....
""", CYAN),
    "leaf": ("""
......kkkk
...kkkkkkk
..kkkkk.kk
.kkkkk.kkk
.kkkk.kkk.
.kkk.kkkk.
.kk.kkkk..
.k.kkk....
k.........
""", FERN),
    "sun": ("""
.....k.....
.k...k...k.
..k.....k..
....kkk....
...kkkkk...
kk.kkkkk.kk
...kkkkk...
....kkk....
..k.....k..
.k...k...k.
.....k.....
""", AMBER),
}


def sign(img: np.ndarray, kind: str, cx: int, cy: int, look: str = "inlaid") -> None:
    """One of the three signs around a point. `cut` is only a groove, `inlaid` is colored glass, `lit` shines."""
    rows, ramp = SIGNS[kind]
    lines = rows.strip("\n").split("\n")
    x, y = cx - len(lines[0]) // 2, cy - len(lines) // 2
    if look == "cut":
        pixel.grid(img, x, y + 1, rows, {"k": STONE[3]})
        pixel.grid(img, x, y, rows, {"k": STONE[0]})
    else:
        pixel.grid(img, x + 1, y + 1, rows, {"k": ramp[0]})
        pixel.grid(img, x, y, rows, {"k": ramp[3] if look == "lit" else ramp[2]})


def inlay(kind: str) -> np.ndarray:
    """A sign in the floor, worn nearly flat."""
    img = tiles(1, 1)
    rows, ramp = SIGNS[kind]
    lines = rows.strip("\n").split("\n")
    x, y = 8 - len(lines[0]) // 2, 8 - len(lines) // 2
    pixel.grid(img, x, y + 1, rows, {"k": SLAB[3]})
    pixel.grid(img, x, y, rows, {"k": mix(ramp[1], SLAB[1], 0.35)})
    return img


def stone(kind: str, lit: bool) -> np.ndarray:
    """An upright stone with a sign: what wears the same one in the other hand belongs to it."""
    img = tiles(1, 2)
    body = pixel.poly(T, 32, [(2, 9), (3, 6), (6, 4), (11, 4), (13.4, 6), (14.6, 9), (14.6, 29), (2, 29)])
    shaded(img, body, STONE)
    pixel.paint(img, body & pixel.disc(T, 32, 8, 14, 7.2), STONE[1])
    pixel.rect(img, 3, 22, 11, 1, STONE[1])
    pixel.rect(img, 3, 23, 11, 1, STONE[3])
    sign(img, kind, 8, 14, "lit" if lit else "inlaid")
    pixel.grid(img, 2, 26, "c....d..c...c\ncdc.cdcbdc.cd\nbcbcbbcbcbbcb", {"b": MOSS[0], "c": MOSS[1], "d": MOSS[2]})
    return shadow(done(img), 9, 29.6, 8, 2)


def stone_light(kind: str, frame: int) -> np.ndarray:
    """The sign alone, and a little of its light on the stone."""
    img = tiles(1, 2)
    ramp = SIGNS[kind][1]
    yy, xx = np.mgrid[0:32, 0:T]
    far = steady.hypot(xx + 0.5 - 8, yy + 0.5 - 14)
    pixel.paint(img, (far < 7.4 + frame % 2) & (far > 5.4) & ((xx + yy + frame) % 2 == 0), ramp[1])
    rows = SIGNS[kind][0].strip("\n").split("\n")
    pixel.grid(img, 8 - len(rows[0]) // 2, 14 - len(rows) // 2, SIGNS[kind][0], {"k": ramp[4] if frame in (1, 2) else ramp[3]})
    return img


# Water wheels and lily pads ------------------------------------------------------------------------

def wheel(kind: str, turning: bool, frame: int) -> np.ndarray:
    """A water wheel below a mouth in the wall. Its crank is for hands; once it goes, the stream does the work."""
    w = h = 48
    f = Rig(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    dx, dy = xx + 0.5 - 25, yy + 0.5 - 25
    turn = frame * 11.25 if turning else 0
    far, angle = steady.hypot(dx, dy), np.degrees(steady.arctan2(dy, dx)) - turn
    layers = []
    # The mouth in the wall, and the chute.
    spout = pixel.new(w, h)
    block(spout, 1, 2, 13, 9, STONE)
    pixel.rect(spout, 3, 5, 9, 5, STONE[0])
    pixel.rect(spout, 4, 6, 7, 4, WATER[1])
    layers.append(f.layer(spout))
    if turning:
        fall = pixel.new(w, h)
        pixel.rect(fall, 3, 7, 9, 34, WATER[3])
        for x in range(3, 12):
            for y in range(7, 41):
                k = (y - frame * 3 + (x * 5) % 9) % 12
                if k < 3:
                    pixel.put(fall, x, y, WATER[4])
                elif k > 9:
                    pixel.put(fall, x, y, WATER[2])
        layers.append(fall)
    # Paddles, rim, spokes.
    body = pixel.new(w, h)
    step = 45.0
    off = np.abs((angle % step) - step / 2)
    across = steady.sin(np.radians(step / 2 - off)) * far
    paddle = (far > 15) & (far < 21.6) & (across < 2.0)
    shaded(body, paddle, WOVEN)
    rim = (far <= 18) & (far > 14)
    spoke = (far <= 15) & (steady.sin(np.radians(22.5 - np.abs((angle % 45) - 22.5))) * far < 1.5)
    shaded(body, rim | spoke, BARK)
    pixel.paint(body, rim & (far > 15.2) & (far < 16.4) & ((angle % 45) < 8), BRASS[3])
    layers.append(f.layer(body))
    hub = pixel.new(w, h)
    pixel.paint(hub, far <= 9, STONE[1])
    pixel.paint(hub, far <= 8, STONE[2])
    pixel.paint(hub, (far <= 8) & (dx + dy < -6), STONE[3])
    pixel.paint(hub, far <= 6.6, STONE[1])
    sign(hub, kind, 25, 25, "lit" if turning else "inlaid")
    layers.append(f.layer(hub))
    if not turning:  # the crank folds away once the wheel goes
        layers.append(f.limb([(31, 20.4), (36, 16)], [3, 3], "brass"))
        layers.append(f.limb([(36, 16), (40, 19)], [3.8, 3.8], "red"))
    # Two posts and the trough.
    trough = pixel.new(w, h)
    block(trough, 2, 39, 44, 8, STONE)
    pixel.rect(trough, 4, 40, 40, 2, WATER[2] if turning else STONE[0])
    for x in (13, 24, 35):
        pixel.rect(trough, x, 43, 1, 4, STONE[1])
    if turning:
        for x in range(4, 44):
            if (x * 3 + frame * 5) % 11 < 4:
                pixel.put(trough, x, 40, WATER[4])
    pixel.grid(trough, 37, 41, "..c.dc\n.cdccd\ncbccbc\nbbcbbc\nb.bb.b", {"b": MOSS[0], "c": MOSS[1], "d": MOSS[2]})
    layers.append(f.layer(trough))
    out = pixel.stack(layers, LINE)
    if turning:
        for i in range(7):
            x, y = 3 + (i * 5 + frame * 3) % 12, 37 - (i * 3 + frame) % 4
            pixel.put(out, x, y, WATER[4])
    else:  # a drop now and then
        pixel.put(out, 7, 14 + frame * 7, WATER[4])
        pixel.put(out, 7, 13 + frame * 7, WATER[3])
    return out


def lily_pad(high: bool, frame: int) -> np.ndarray:
    """A leaf as big as a table. `high`: it lies firm on the water. Low, it is a green shape far down."""
    img = tiles(2, 2)
    yy, xx = np.mgrid[0:32, 0:32]
    a = np.degrees(steady.arctan2(yy + 0.5 - 16, xx + 0.5 - 16))
    notch = (np.abs(a + 58) < 9)
    if not high:
        sway = (0, 0, 1, 1)[frame]
        leaf = ellipse(img, 16, 17 + sway, 13, 11) & ~notch
        dark, low = mix(WATER[1], JUNGLE[2], 0.45), mix(WATER[2], JUNGLE[3], 0.32)
        pixel.paint(img, leaf, low)
        pixel.paint(img, leaf & (np.abs((a + 5) % 45 - 22.5) < 3), dark)
        pixel.paint(img, facing(leaf, 0, 1) | facing(leaf, 1, 0), dark)
        for x, y in ((8, 7), (19, 12), (12, 22)):
            for i in range(5):
                pixel.put(img, x + i + sway, y + sway, WATER[3])
        return img
    leaf = ellipse(img, 16, 16, 15.6, 14.4) & ~notch
    under = pixel.shift(leaf, 0, 2)
    pixel.paint(img, under, FERN[0])
    pixel.paint(img, leaf, FERN[2])
    ring = leaf & ~ellipse(img, 16, 16, 13.4, 12.2)
    pixel.paint(img, ring, FERN[3])
    pixel.paint(img, leaf & ellipse(img, 16.6, 16.8, 13.4, 12.2) & ~ellipse(img, 16, 16, 12.4, 11.2), FERN[1])
    vein = leaf & ~ring & (np.abs((a + 5) % 45 - 22.5) < 90 / (steady.hypot(xx - 15.5, yy - 15.5) + 6)) & (steady.hypot(xx - 15.5, yy - 15.5) > 3)
    pixel.paint(img, vein, FERN[1])
    pixel.paint(img, pixel.shift(vein, 0, 1) & leaf & ~ring & ~vein, mix(FERN[2], FERN[3], 0.5))
    pixel.paint(img, facing(leaf, -1, 0) | facing(leaf, 0, -1), FERN[4])
    pixel.paint(img, facing(leaf, 1, 0), FERN[1])
    pixel.grid(img, 21, 21, ".p.\npwp\n.p.", {"p": ORCHID[3], "w": AMBER[3]})
    wet = pixel.grow(leaf | under) & ~leaf & ~under
    pixel.paint(img, wet & ((xx * 2 + yy * 3 + frame * 3) % 8 < 5), WATER[3])
    return img


def pad_wheel(state: str) -> np.ndarray:
    """A small wheel on a post that lifts one row of pads and lowers the other. The lit arrow says which is up."""
    img = tiles(1, 2)
    block(img, 5, 16, 6, 13, STONE)
    block(img, 2, 27, 12, 4, STONE)
    yy, xx = np.mgrid[0:32, 0:T]
    far = steady.hypot(xx + 0.5 - 8, yy + 0.5 - 9)
    a = np.degrees(steady.arctan2(yy + 0.5 - 9, xx + 0.5 - 8)) + (0 if state == "0" else 30)
    shaded(img, (far < 7) & (far > 4.6) | (far < 5) & (np.abs(a % 60 - 30) < 11), BRASS)
    pixel.paint(img, far < 2, BRASS[0])
    pixel.paint(img, far < 1.5, BRASS[3])
    out = done(img)
    on, off = AMBER[3], STONE[0]
    pixel.grid(out, 3, 19, "..a\n.aa\naaa\n.aa\n..a", {"a": on if state in ("0", "both") else off})
    pixel.grid(out, 10, 19, "b..\nbb.\nbbb\nbb.\nb..", {"b": on if state in ("1", "both") else off})
    pixel.rect(out, 7, 19, 2, 5, FERN[2])
    return shadow(out, 9, 30, 8, 2)


def fallen_wheel(lifted: bool) -> np.ndarray:
    """The old stone rim of a wheel. It has slipped off its axle and lies on something; Sophie can lean it on the wall."""
    w, h = 32, 32
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    if lifted:
        far = steady.hypot((xx + 0.5 - 8) / 0.62, yy + 0.5 - 16)
        body = far < 12.6
        shaded(img, body, STONE)
        pixel.paint(img, body & (far > 7.4) & (far < 8.6), STONE[1])
        pixel.paint(img, far < 4, STONE[0])
        return shadow(done(img), 9, 29, 9, 2)
    flat_ = ellipse(img, 16, 18, 15, 9)
    thick = flat_ | pixel.shift(flat_, 0, 5) | pixel.shift(flat_, 0, 3) | pixel.shift(flat_, 0, 1)
    pixel.paint(img, thick, STONE[1])
    pixel.paint(img, thick & ~flat_ & (xx % 6 == 2), STONE[0])
    pixel.paint(img, flat_, STONE[2])
    pixel.paint(img, facing(flat_, -1, 0) | facing(flat_, 0, -1), STONE[4])
    ring = ellipse(img, 16, 18, 11, 6.4) & ~ellipse(img, 16, 18, 10, 5.6)
    pixel.paint(img, ring, STONE[1])
    hole = ellipse(img, 16, 18, 5, 3)
    pixel.paint(img, hole, STONE[0])
    # A corner of something golden shows in the hole.
    pixel.rect(img, 14, 18, 4, 2, BRASS[2])
    pixel.put(img, 14, 18, BRASS[4])
    for x, y in ((5, 15), (24, 21), (21, 12)):
        pixel.grid(img, x, y, "cd.\nbcc", {"b": MOSS[0], "c": MOSS[1], "d": MOSS[2]})
    return shadow(done(img), 17, 28.6, 15, 3)


# Crystals, mirrors, light --------------------------------------------------------------------------

def prism(img: np.ndarray, ramp: list[str]) -> None:
    h, w = img.shape[:2]
    # Two small ones lean out behind the great one.
    for points, tone in (([(1.4, 8), (4, 9), (6.4, 19), (3.6, 19)], ramp[2]), ([(14.6, 9), (12, 9.4), (9.6, 19), (12.6, 19)], ramp[1])):
        pixel.paint(img, pixel.poly(w, h, points), tone)
    pixel.paint(img, pixel.poly(w, h, [(9.6, 0.6), (12.4, 4.4), (11.6, 14), (10.6, 19), (5.4, 19), (4.2, 13), (5, 5)]), ramp[2])
    pixel.paint(img, pixel.poly(w, h, [(9.6, 0.6), (8, 6), (7.4, 19), (5.4, 19), (4.2, 13), (5, 5)]), ramp[3])
    pixel.paint(img, pixel.poly(w, h, [(9.6, 0.6), (12.4, 4.4), (11.6, 14), (10.6, 19), (9.6, 19), (10.6, 6)]), ramp[1])
    f = Rig(w, h)
    pixel.paint(img, f.stroke((8, 6), (7, 18)) | f.stroke((9, 1), (8, 6)), ramp[4])
    pixel.rect(img, 5, 6, 1, 5, ramp[4])
    pixel.rect(img, 2, 10, 1, 3, ramp[3])


def crystal(kind: str, lit: bool) -> np.ndarray:
    """A clear stone on a carved foot. The wheel with the same sign wakes it."""
    img = tiles(1, 2)
    prism(img, AMBER if lit else DULL)
    foot = pixel.poly(T, 32, [(2, 17), (14, 17), (15, 20), (15, 30), (1, 30), (1, 20)])
    shaded(img, foot, STONE)
    pixel.rect(img, 1, 19, 14, 1, STONE[1])
    sign(img, kind, 8, 24, "lit" if lit else "inlaid")
    return shadow(done(img), 9, 30.4, 8, 1.6)


def crystal_light(frame: int) -> np.ndarray:
    img = tiles(1, 2)
    prism(img, AMBER)
    yy, xx = np.mgrid[0:32, 0:T]
    far = steady.hypot(xx + 0.5 - 8, yy + 0.5 - 10)
    pixel.paint(img, (img[..., 3] == 0) & (far < 9.4 + frame % 2) & ((xx + yy + frame) % 2 == 0) & (yy < 18), AMBER[2])
    x, y = ((8, 5), (6, 9), (9, 12), (7, 7))[frame]
    pixel.grid(img, x - 1, y - 1, ".w.\nwww\n.w.", {"w": "#ffffff"})
    return img


ARROWS = {"right": "a...\naaa.\naaaa\naaa.\na...", "left": "...a\n.aaa\naaaa\n.aaa\n...a", "up": "..a..\n.aaa.\n.aaa.\naaaaa", "down": "aaaaa\n.aaa.\n.aaa.\n..a.."}
GLASS = ["#5b7f80", "#8fb9b3", "#c4e4da", "#f2fff8"]


def mirror(way: str, held: bool = False) -> np.ndarray:
    """A polished stone in a golden rim, carried by an open stone hand on a turntable. It sends light the way it looks,
    and an arrow on the table says the same. `held`: the fingers of the table have closed around it."""
    w, h = T, 32
    f = Rig(w, h)
    layers = []
    table = pixel.new(w, h)
    drum = ellipse(table, 8, 27, 7.8, 4) | ellipse(table, 8, 25, 7.8, 4)
    pixel.paint(table, drum, STONE[1])
    top = ellipse(table, 8, 24.6, 7.8, 4)
    pixel.paint(table, top, AMBER[2] if held else STONE[3])
    pixel.paint(table, ellipse(table, 8, 24.8, 6.4, 3), STONE[2])
    if held:
        for x in (1, 13):
            pixel.rect(table, x, 24, 2, 4, AMBER[1])
            pixel.rect(table, x, 24, 1, 2, AMBER[3])
    layers.append(f.layer(table))
    neck = pixel.new(w, h)
    pixel.grid(neck, 5, 15, "m.nn.m\nmmnnmm\n.mnnm.\n..nn..\n..nn..\n.mnnm.\n.mmmm.", {"m": STONE[2], "n": STONE[3]})
    disc = pixel.new(w, h)
    if way in ("down", "up"):
        rim, inner = ellipse(disc, 8, 9.6, 7, 7.4), ellipse(disc, 8, 9.6, 5.2, 5.6)
        shaded(disc, rim, BRASS)
        if way == "down":
            pixel.paint(disc, inner, GLASS[1])
            pixel.paint(disc, inner & ~ellipse(disc, 9.4, 11, 5.2, 5.6), GLASS[2])
            f_ = Rig(w, h)
            for a, b in (((5, 11), (10, 6)), ((6, 13), (12, 7))):
                pixel.paint(disc, f_.stroke(a, b) & inner, GLASS[3])
        else:
            pixel.paint(disc, inner, BRASS[1])
            pixel.paint(disc, ellipse(disc, 8, 9.6, 2.6, 2.8), BRASS[3])
            for a in range(0, 360, 45):
                x, y = 8 + 4.2 * steady.cos(math.radians(a)), 9.6 + 4.4 * steady.sin(math.radians(a))
                pixel.put(disc, int(x), int(y), BRASS[3])
        layers += [f.layer(neck), f.layer(disc)]
    else:
        # From the side: the golden back, and a narrow bright glass on the side it looks to.
        back = ellipse(disc, 7, 9.6, 4.4, 7.4)
        shaded(disc, back, BRASS)
        glass = ellipse(disc, 9.4, 9.6, 2.8, 6.6)
        pixel.paint(disc, glass, GLASS[2])
        pixel.paint(disc, glass & facing(glass, 1, 0), GLASS[3])
        pixel.paint(disc, glass & facing(glass, -1, 0), BRASS[0])
        pixel.rect(disc, 9, 6, 1, 4, GLASS[3])
        layers += [f.layer(neck), f.layer(disc)]
    out = pixel.stack(layers, LINE)
    if way == "left":
        out = pixel.flip(out)
    x, y = {"right": (6, 24), "left": (6, 24), "up": (6, 24), "down": (6, 25)}[way]
    pixel.grid(out, x, y + 1, ARROWS[way], {"a": STONE[0]})
    pixel.grid(out, x, y, ARROWS[way], {"a": AMBER[4] if held else AMBER[2]})
    return shadow(out, 9, 29.6, 8, 2)


CORE = "#fffdf0"


def ray(long: int, frame: int) -> np.ndarray:
    """A beam of light that lies across the floor, `long` tiles from left to right."""
    img = tiles(long, 1)
    w = long * T
    for x in range(w):
        for y, color in ((6, AMBER[3]), (7, CORE), (8, CORE), (9, AMBER[3])):
            pixel.put(img, x, y, color)
        if (x + frame * 2) % 8 < 5:
            pixel.put(img, x, 5, AMBER[2])
        if (x + 4 - frame * 2) % 8 < 5:
            pixel.put(img, x, 10, AMBER[2])
        if (x * 3 + frame * 5) % 23 == 0:
            pixel.put(img, x, 3 + (x // 7) % 3, AMBER[3])
        if (x * 5 + 7 - frame * 3) % 29 == 0:
            pixel.put(img, x, 12, AMBER[3])
    return img


def upright(img: np.ndarray) -> np.ndarray:
    return np.transpose(img, (1, 0, 2)).copy()


def beam(way: str, long: int, frame: int) -> np.ndarray:
    return ray(long, frame) if way == "h" else upright(ray(long, frame))


def half(way: str, frame: int) -> np.ndarray:
    """From the middle of a tile to one of its sides."""
    whole = beam("h" if way in ("left", "right") else "v", 1, frame)
    out = pixel.new(T, T)
    at = {"right": np.s_[:, 6:], "left": np.s_[:, :10], "down": np.s_[6:, :], "up": np.s_[:10, :]}[way]
    out[at] = whole[at]
    return out


def corner(come: str, go: str, frame: int) -> np.ndarray:
    """Light on a mirror: in from one side, out to the other, and a star in the middle."""
    out = half(come, frame)
    pixel.over(out, half(go, frame))
    pixel.paint(out, pixel.disc(T, T, 8, 8, 4.4 + 0.5 * (frame % 2)), AMBER[3])
    pixel.paint(out, pixel.disc(T, T, 8, 8, 3), CORE)
    return out


def beam_end(way: str, frame: int) -> np.ndarray:
    """Where light runs against a wall: a bright patch and sparks."""
    out = half({"right": "left", "left": "right", "up": "down", "down": "up"}[way], frame)
    cx, cy = {"right": (13, 8), "left": (3, 8), "up": (8, 3), "down": (8, 13)}[way]
    yy, xx = np.mgrid[0:T, 0:T]
    far = steady.hypot(xx + 0.5 - cx, yy + 0.5 - cy)
    pixel.paint(out, (far < 7.6) & ((xx + yy + frame) % 2 == 0) & (out[..., 3] == 0), AMBER[2])
    pixel.paint(out, far < 4.6 + 0.6 * (frame % 2), AMBER[3])
    pixel.paint(out, far < 3.2, CORE)
    return out


def sparkle(frame: int) -> np.ndarray:
    """Light on something golden."""
    img = tiles(1, 1)
    for i, (x, y) in enumerate(((4, 5), (11, 3), (8, 9), (13, 11))):
        if i == frame:
            pixel.grid(img, x - 2, y - 2, "..w..\n..w..\nwwwww\n..w..\n..w..", {"w": CORE})
        elif (i + 1) % 4 == frame:
            pixel.grid(img, x - 1, y - 1, ".w.\nwww\n.w.", {"w": AMBER[3]})
    return img


def window(kind: str, state: str) -> np.ndarray:
    """A narrow window through a wall, for light only. `shut` with a stone shutter, `open`, or `lit` from this side."""
    img = tiles(1, 2)
    block(img, 1, 5, 14, 27, STONE)
    pixel.rect(img, 3, 7, 10, 24, STONE[0])
    if state == "shut":
        block(img, 4, 8, 8, 23, STONE)
        pixel.rect(img, 4, 8, 8, 12, STONE[1])
    else:
        pixel.rect(img, 4, 8, 8, 23, PIT[2] if state == "open" else AMBER[3])
        pixel.rect(img, 6, 9, 4, 22, PIT[3] if state == "open" else CORE)
        pixel.rect(img, 4, 8, 8, 1, STONE[0])
    out = done(img)
    if state == "shut":
        sign(out, kind, 8, 14, "inlaid")
    else:
        pixel.rect(out, 2, 1, 12, 5, STONE[2])
        pixel.grid(out, 6, 1, "..kk\n.kkk\nkkk.\nk...", {"k": SIGNS[kind][1][3]})
    return out


# Pods and bridges ----------------------------------------------------------------------------------

def dish(img: np.ndarray, cx: float, cy: float, rx: float, kind: str) -> None:
    """The stone bowl a pod grows in, with its sign in front."""
    bowl = ellipse(img, cx, cy, rx, 6) | ellipse(img, cx, cy + 3, rx - 1.5, 6)
    pixel.paint(img, bowl, STONE[1])
    pixel.paint(img, bowl & (np.mgrid[0:img.shape[0], 0:img.shape[1]][1] < cx - rx * 0.3), STONE[2])
    top = ellipse(img, cx, cy - 1, rx, 5)
    pixel.paint(img, top, STONE[3])
    pixel.paint(img, ellipse(img, cx, cy - 0.6, rx - 2, 3.8), RAMP["jungle_earth"][1])
    rows = SIGNS[kind][0].strip("\n").split("\n")
    pixel.paint(img, ellipse(img, cx, cy + 4, 8, 6.6), STONE[2])
    pixel.paint(img, ellipse(img, cx, cy + 4, 7, 5.8), STONE[1])
    if len(rows) < 10:
        sign(img, kind, int(cx), int(cy + 4), "inlaid")


def bulb(f: Rig, cx: float, foot: float, tall: float, broad: float, seam: str) -> list[np.ndarray]:
    """A closed pod: overlapping green scales around a warm seam."""
    img = pixel.new(f.w, f.h)
    s = broad / 2
    whole = pixel.poly(f.w, f.h, [(cx, foot - tall), (cx + s * 0.55, foot - tall * 0.74), (cx + s, foot - tall * 0.36), (cx + s * 0.7, foot - tall * 0.06), (cx, foot + 1),
                                  (cx - s * 0.7, foot - tall * 0.06), (cx - s, foot - tall * 0.36), (cx - s * 0.55, foot - tall * 0.74)])
    shaded(img, whole, FERN)
    for k in (-1, 1):
        rib = f.stroke((cx + k, foot - tall + 2), (cx + k * s * 0.62, foot - tall * 0.4)) | f.stroke((cx + k * s * 0.62, foot - tall * 0.4), (cx + k * s * 0.4, foot))
        pixel.paint(img, rib & whole, FERN[1])
    pixel.paint(img, whole & (f.stroke((cx, foot - tall + 3), (cx - 1, foot - tall * 0.4)) | f.stroke((cx - 1, foot - tall * 0.4), (cx, foot - 2))), seam)
    leafs = [f.limb([(cx + k * s * 0.4, foot), (cx + k * s * 1.05, foot - tall * 0.22), (cx + k * s * 1.4, foot - tall * 0.42)], [4, 4.4, 1], "jungle") for k in (-1, 1)]
    return leafs + [f.layer(img)]


def bloom(f: Rig, cx: float, cy: float, r: float, frame: int, petals: int = 9) -> list[np.ndarray]:
    """An open pod: a wide flower with a heart of light."""
    layers = []
    for ring, reach, ramp in ((0, r, "orchid"), (1, r * 0.72, "dawn_pink")):
        order = sorted(range(petals), key=lambda i: steady.sin(math.radians(360 / petals * i + ring * 20)))
        for i in order:
            a = math.radians(360 / petals * i + ring * 20)
            tip = (cx + steady.cos(a) * reach, cy + steady.sin(a) * reach * 0.56 - 2)
            mid = (cx + steady.cos(a) * reach * 0.62, cy + steady.sin(a) * reach * 0.36)
            layers.append(f.limb([(cx, cy), mid, tip], [3, r * 0.36, 2.4], ramp))
    heart = pixel.new(f.w, f.h)
    pixel.paint(heart, ellipse(heart, cx, cy - 1, r * 0.34, r * 0.24), AMBER[2])
    pixel.paint(heart, ellipse(heart, cx - 0.4, cy - 1.6, r * 0.24, r * 0.16), AMBER[4] if frame % 4 in (1, 2) else AMBER[3])
    layers.append(f.layer(heart))
    return layers


def motes(out: np.ndarray, cx: float, cy: float, frame: int, spots: list[tuple[int, int]]) -> np.ndarray:
    for i, (x, y) in enumerate(spots):
        k = (frame + i) % 4
        pixel.put(out, int(cx + x + (0, 1, 1, 0)[k]), int(cy + y - k * 2), AMBER[3] if k < 3 else AMBER[2])
    return out


def pod(kind: str, opened: bool, frame: int) -> np.ndarray:
    """The seed of a bridge. Light opens it, and in the other hand its vines find each other."""
    f = Rig(48, 32)
    base = pixel.new(48, 32)
    dish(base, 24, 21, 19, kind)
    layers = [f.layer(base)]
    if opened:
        layers += bloom(f, 24, 16, 20, frame)
        out = pixel.stack(layers, LINE)
        return motes(out, 24, 8, frame, [(-12, 2), (-4, 0), (6, 3), (13, 1)])
    layers += bulb(f, 24, 20, 20, 17, AMBER[1])
    layers += [f.limb([(10, 19), (6, 15), (8, 11), (12, 13)], [2.4, 2.4, 2, 1], "fern"), f.limb([(38, 20), (42, 16), (40, 12), (36, 13)], [2.4, 2.4, 2, 1], "fern")]
    return pixel.stack(layers, LINE)


def pod_three(opened: bool, frame: int) -> np.ndarray:
    """The last pod wants three lights at once: a bud for the leaf on the left, one for the wave in front and one for the
    sun on the right."""
    f = Rig(48, 48)
    layers = []
    base = pixel.new(48, 48)
    foot = ellipse(base, 24, 38, 23, 9)
    pixel.paint(base, foot, STONE[1])
    top = ellipse(base, 24, 36, 23, 9)
    pixel.paint(base, top, STONE[3])
    pixel.paint(base, ellipse(base, 24, 36.4, 21, 7.6), RAMP["jungle_earth"][1])
    layers.append(f.layer(base))
    if opened:
        layers += bloom(f, 24, 24, 22, frame, 11)
    else:
        layers += bulb(f, 24, 32, 30, 22, AMBER[1])
    out = pixel.stack(layers, LINE)
    for kind, x, y in (("leaf", 7, 39), ("sun", 40, 39), ("wave", 24, 41)):
        g = Rig(48, 48)
        cup = pixel.new(48, 48)
        pixel.paint(cup, ellipse(cup, x, y, 7, 7), STONE[1])
        pixel.paint(cup, ellipse(cup, x - 0.6, y - 0.6, 6.4, 6.4), STONE[2])
        pixel.paint(cup, ellipse(cup, x, y, 5.4, 5.4), STONE[0])
        pixel.over(out, pixel.stack([g.layer(cup)], LINE))
        small = {"leaf": "...kkk\n.kkkkk\nkkk.kk\nkk.kkk\nk.kkk.\nk.....", "sun": "...k...\n.k.k.k.\n..kkk..\nkkkkkkk\n..kkk..\n.k.k.k.\n...k...",
                 "wave": ".k...k.\nk.k.k.k\n...k...\n.k...k.\nk.k.k.k\n...k..."}[kind]
        rows = small.split("\n")
        pixel.grid(out, x - len(rows[0]) // 2, y - len(rows) // 2, small, {"k": SIGNS[kind][1][2]})
    return motes(out, 24, 12, frame, [(-15, 2), (-5, 0), (8, 3), (16, 1)]) if opened else out


def bud_light(frame: int) -> np.ndarray:
    """One bud of the last pod has its light."""
    img = tiles(1, 1)
    yy, xx = np.mgrid[0:T, 0:T]
    far = steady.hypot(xx + 0.5 - 8, yy + 0.5 - 8)
    pixel.paint(img, (far < 7.6) & ((xx + yy + frame) % 2 == 0), AMBER[2])
    pixel.paint(img, far < 5.4, AMBER[3])
    pixel.paint(img, far < 3.6 + 0.6 * (frame % 2), CORE)
    return img


def vine_bridge(frame: int) -> np.ndarray:
    """Three tiles wide and four long: vines from both banks that have taken hold of each other."""
    w, h = 48, 64
    f = Rig(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    deck = (xx > 4) & (xx < 43)
    img = pixel.new(w, h)
    bend = np.round(1.4 * steady.sin(yy * 0.2)).astype(int)
    pixel.paint(img, deck, JUNGLE[1])
    for i, tone in enumerate((JUNGLE[3], FERN[1], JUNGLE[3], JUNGLE[4], FERN[1], JUNGLE[3], FERN[1])):
        x = 6 + i * 5
        strand = (xx + bend * (1 if i % 2 else -1) >= x) & (xx + bend * (1 if i % 2 else -1) < x + 4)
        pixel.paint(img, strand & deck, tone)
        pixel.paint(img, strand & deck & ((xx + bend * (1 if i % 2 else -1)) == x), mix(tone, FERN[3], 0.5))
    across = ((yy + (xx // 6) % 2 * 2) % 8 < 3) & deck
    pixel.paint(img, across, FERN[2])
    pixel.paint(img, across & ((yy + (xx // 6) % 2 * 2) % 8 == 0), FERN[3])
    pixel.paint(img, across & ((yy + (xx // 6) % 2 * 2) % 8 == 2), FERN[1])
    layers = [f.layer(img)]
    for k, x in ((-1, 5), (1, 43)):
        way = [(x + 1.6 * steady.sin(y * 0.25 + (0 if k < 0 else 2)), y) for y in range(-2, 68, 5)]
        layers.append(f.limb(way, [5] * len(way), "jungle_bark"))
        way = [(x + 2.6 * steady.cos(y * 0.3 + k), y) for y in range(-2, 68, 5)]
        layers.append(f.limb(way, [2.6] * len(way), "fern"))
    out = pixel.stack(layers, LINE)
    leaf, blossom = ".45\n445\n34.", ".p.\npwp\n.p."
    for i, (x, y) in enumerate(((1, 8), (43, 15), (0, 30), (44, 38), (2, 50), (42, 56))):
        pixel.grid(out, x, y, leaf if i % 2 else leaf[::-1], {"3": FERN[1], "4": FERN[2], "5": FERN[3]})
    for i, (x, y) in enumerate(((3, 19), (42, 27), (2, 42), (43, 5), (40, 48))):
        pixel.grid(out, x, y, blossom, {"p": ORCHID[3 if (i + frame) % 4 else 4], "w": AMBER[3]})
    return out


def vine_stub(far: bool) -> np.ndarray:
    """Where a bridge will be: tendrils that have not found anything to hold on to."""
    w, h = 48, T
    f = Rig(w, h)
    layers = []
    for x, long, way in ((7, 9, 1), (16, 12, -1), (25, 8, 1), (33, 13, -1), (41, 9, -1)):
        layers.append(f.limb([(x, 0), (x + way, long * 0.5), (x + way * 3, long * 0.8), (x + way * 5, long * 0.72), (x + way * 4.6, long * 0.48)], [3.4, 2.8, 2.4, 2, 1.2], "fern"))
    layers.append(f.limb([(3, 0), (45, 0)], [5, 5], "jungle_bark"))
    out = pixel.stack(layers, LINE)
    return out if far else out[::-1].copy()


# Gates of roots ------------------------------------------------------------------------------------

def gate(kind: str, opened: bool) -> np.ndarray:
    """A carved frame in the wall with a gate of living roots. The wheel with its sign makes them let go."""
    w, h = 48, 48
    f = Rig(w, h)
    layers = []
    if not opened:
        dark = pixel.new(w, h)
        pixel.rect(dark, 4, 10, 40, 37, PIT[1])
        layers.append(dark)
        for x, lean in ((9, 2), (15, -2), (21, 2), (27, -2), (33, 2), (39, -2)):
            layers.append(f.limb([(x - lean, 8), (x + lean, 20), (x - lean, 33), (x + lean * 0.5, 47)], [5, 4.4, 4.4, 5.4], "jungle_bark"))
        for y, lean in ((20, 3), (34, -3)):
            layers.append(f.limb([(3, y - lean), (17, y + lean), (31, y - lean), (45, y + lean)], [3.4] * 4, "jungle_bark"))
        for x, y in ((16, 21), (31, 18), (18, 35), (34, 35)):
            layers.append(f.limb([(x - 2, y), (x + 3, y - 3)], [4, 1], "fern"))
    else:
        for x, way in ((4, 1), (43, -1)):
            layers.append(f.limb([(x + way * 3, 8), (x + way * 5, 16), (x + way * 2, 26), (x + way * 4, 36), (x + way, 47)], [6, 5, 4, 4, 5], "jungle_bark"))
            layers.append(f.limb([(x + way * 7, 9), (x + way * 9, 15), (x + way * 6, 20), (x + way * 5, 17)], [4, 3, 2.4, 1], "jungle_bark"))
    frame_ = pixel.new(w, h)
    for x in (0, 43):
        block(frame_, x, 6, 5, 42, STONE)
        for y in (17, 28, 38):
            pixel.rect(frame_, x, y, 5, 1, STONE[0])
            pixel.rect(frame_, x, y + 1, 5, 1, STONE[3])
    block(frame_, 0, 0, 48, 13, STONE)
    pixel.rect(frame_, 0, 0, 48, 2, STONE[4])
    pixel.rect(frame_, 1, 11, 46, 1, STONE[0])
    for x in (4, 38):
        pixel.grid(frame_, x, 4, "k.k.k.\nk.k.k.\nkkkkkk\n.kkkk.", {"k": STONE[1]})
    layers.append(f.layer(frame_))
    seal = pixel.new(w, h)
    pixel.paint(seal, ellipse(seal, 24, 7.4, 9, 7.8), STONE[2])
    pixel.paint(seal, ellipse(seal, 23.5, 6.8, 8.4, 7.2), STONE[3])
    pixel.paint(seal, ellipse(seal, 24, 7.4, 7.6, 6.6), STONE[1])
    layers.append(f.layer(seal))
    out = pixel.stack(layers, LINE)
    sign(out, kind, 24, 7, "lit" if opened else "inlaid")
    pixel.grid(out, 9, 11, "cd.c.dcc\nbcbcbccb\n.b..b.b.\n....b...", {"b": MOSS[0], "c": MOSS[1], "d": MOSS[2]})
    return out
