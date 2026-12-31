"""The light of Prism Deep: vents of silver bubbles, beams of colored light, the three prisms on their turning stands, what the
beams wake, and the gate that asks for white light. Used by make_tiles_prism.py.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from cave_things import crystals
from prism_ground import ABYSS, BRASS, BUBBLE, CREAM, GOLD, KELP, ORANGE, PEARL, REEF, ROCK, ROSE, SAND, SEA, STONE, TEAL, VIOLET
from prism_life import ellipse, shadow, tiles
from reef_coral import dome
from rig import Rig
from shipwright import chance
from tiles import T
from undertow_things import block, shaded

RAMP, mix, LINE = palette.RAMPS, palette.mix, palette.LINE_OF
FOUR = range(4)
COLORS = ("amber", "green", "blue")
LIGHT = {name: RAMP["beam_" + name] for name in COLORS}


# Vents -------------------------------------------------------------------------------------------------

BALLS = {1: "w", 2: "wa\nab", 3: ".a.\nawb\n.b.", 4: ".aa.\nawwb\nawcb\n.bb.", 5: ".aaa.\nawwca\nawccb\naccbb\n.bbb.",
         7: "..aaa..\n.awwcc.\nawwcccb\nawccccb\naccccbb\n.cccbb.\n..bbb.."}


def ball(img: np.ndarray, x: float, y: float, size: int) -> None:
    half = size // 2
    pixel.grid(img, round(x) - half, round(y) - half, BALLS[size], {"w": BUBBLE[4], "a": BUBBLE[3], "b": BUBBLE[1], "c": BUBBLE[2]})


def rising(img: np.ndarray, cx: float, foot: float, tall: int, lanes: list[tuple[float, int, int, int]], frame: int) -> None:
    """Bubbles that rise in lanes. A lane is [offset from the middle, size, gap between two bubbles, start]: in four frames each
    bubble reaches the place of the next one, so that the column never jumps."""
    for off, size, gap, start in lanes:
        for k in range(tall // gap + 2):
            up = k * gap + (start + frame * gap / 4) % gap
            if up > tall:
                continue
            spread = 0.45 + 0.75 * up / tall
            sway = float(steady.sin(up * 0.13 + start)) * 2.2 * up / tall
            grown = size if up > tall * 0.18 else max(1, size - 1) if size < 7 else 5
            ball(img, cx + off * spread + sway, foot - up, grown)


BIG = [(3, 2, 16, 5), (-6, 1, 12, 2), (12, 2, 28, 12), (8, 1, 20, 7), (-13, 2, 36, 6), (-3, 3, 20, 9), (9, 3, 28, 24), (-11, 3, 32, 22), (6, 4, 24, 15), (0, 5, 36, 0), (-7, 5, 32, 3), (2, 7, 40, 21)]
SLIM = [(-3, 4, 32, 5), (3, 3, 24, 14), (0, 5, 48, 26), (5, 2, 20, 3), (-5, 2, 16, 9), (1, 1, 12, 4)]


def vent(columns: int, rows: int, frame: int, front: bool = False) -> np.ndarray:
    """Bubbles as bright as silver, over a ring of pale sand that nothing else lies on. `front`: the few that rise before whoever
    stands in them."""
    img = tiles(columns, rows)
    w, h = columns * T, rows * T
    large = columns > 2
    cx, foot = w / 2, h - (16 if large else 8)
    if front:
        rising(img, cx, foot + 6, 44 if large else 30, [(-12, 5, 44, 8), (11, 4, 36, 20), (4, 3, 28, 25), (-5, 2, 20, 11)] if large else [(-5, 4, 32, 6), (5, 3, 24, 17)], frame)
        return img
    yy, xx = np.mgrid[0:h, 0:w]
    rx, ry = (21, 9) if large else (13, 5.6)
    wide_, slim = ellipse(img, cx, foot + 0.5, rx, ry), ellipse(img, cx, foot + 0.5, rx - 4, ry - 1.8)
    pixel.paint(img, ellipse(img, cx, foot + 1.5, rx + 1, ry + 0.6), SAND[1])
    pixel.paint(img, wide_, SAND[3])
    pixel.paint(img, wide_ & ~pixel.shift(wide_, 1, 1), SAND[4])
    pixel.paint(img, slim, SAND[4])
    pixel.paint(img, slim & (chance(xx // 2, yy, 3) < 24), SAND[3])
    pixel.paint(img, ellipse(img, cx, foot + 0.5, rx * 0.5, ry * 0.5), SAND[2])
    pixel.paint(img, ellipse(img, cx, foot + 0.5, rx * 0.38, ry * 0.36), SAND[0])
    # The light that the bubbles carry: a thin column of it, so that a vent is found from far away.
    tall = foot - 4
    half = (rx * 0.42) * (0.7 + 0.5 * (foot - yy) / tall)
    column = (yy < foot) & (yy > 4) & (np.abs(xx + 0.5 - cx) < half)
    fading = (foot - yy) / tall
    pixel.paint(img, column & ((xx + yy * 2 + frame * 2) % 4 == 0) & (fading < 0.62), BUBBLE[1])
    pixel.paint(img, column & ((xx * 3 + yy * 2 + frame * 2) % 8 == 0) & (fading >= 0.62), BUBBLE[1])
    rising(img, cx, foot, int(tall) - 2, BIG if large else SLIM, frame)
    return img


# Beams -------------------------------------------------------------------------------------------------

def ray(color: str, long: int, frame: int) -> np.ndarray:
    """Light that runs through the water, `long` tiles from left to right, with a shimmer that runs along it."""
    c = LIGHT[color]
    img = tiles(long, 1)
    _, xx = np.mgrid[0:T, 0:long * T]
    yy = np.mgrid[0:T, 0:long * T][0]
    out = np.maximum(7 - yy, yy - 8)  # 0 in the two middle rows
    pixel.paint(img, (out == 4) & ((xx + frame * 2) % 8 < 3), c[1])
    pixel.paint(img, (out == 3) & ((xx + yy + frame * 2) % 8 < 6), c[1])
    pixel.paint(img, out == 2, c[2])
    pixel.paint(img, out == 1, c[3])
    pixel.paint(img, out == 0, c[4])
    pixel.paint(img, (out == 2) & ((xx - frame * 4 + yy) % 16 < 5), c[3])
    pixel.paint(img, (out == 1) & ((xx - frame * 4) % 16 < 4), c[4])
    return img


def beam(color: str, way: str, long: int, frame: int) -> np.ndarray:
    img = ray(color, long, frame)
    return img if way == "h" else np.transpose(img, (1, 0, 2)).copy()


def half(color: str, way: str, frame: int) -> np.ndarray:
    """From the middle of a tile to one of its sides."""
    whole = beam(color, "h" if way in ("left", "right") else "v", 1, frame)
    out = pixel.new(T, T)
    at = {"right": np.s_[:, 5:], "left": np.s_[:, :11], "down": np.s_[5:, :], "up": np.s_[:11, :]}[way]
    out[at] = whole[at]
    return out


def flare(img: np.ndarray, cx: float, cy: float, r: float, c: list[str], frame: int) -> None:
    """Where light meets something: a small sun with sparks around it."""
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    far = steady.hypot(xx + 0.5 - cx, yy + 0.5 - cy)
    r = r + 0.6 * (frame % 2)
    pixel.paint(img, (far < r + 3.4) & ((xx + yy + frame) % 2 == 0) & (img[..., 3] == 0), c[1])
    pixel.paint(img, (far < r + 1.2), c[2])
    pixel.paint(img, far < r - 0.6, c[3])
    pixel.paint(img, far < r - 2.0, c[4])


def turned(color: str, come: str, go: str, frame: int) -> np.ndarray:
    """Light on a mirror: in from one side, out to the other."""
    out = half(color, come, frame)
    pixel.over(out, half(color, go, frame))
    flare(out, 8, 8, 4.2, LIGHT[color], frame)
    return out


def ends(color: str, way: str, frame: int) -> np.ndarray:
    """Where light runs against a wall."""
    out = half(color, {"right": "left", "left": "right", "down": "up"}[way], frame)
    cx, cy = {"right": (11, 8), "left": (5, 8), "down": (8, 11)}[way]
    flare(out, cx, cy, 4.0, LIGHT[color], frame)
    return out


FAR = {name: [mix(ABYSS[1], c[1], 0.5), mix(ABYSS[1], c[2], 0.66), mix(ABYSS[2], c[3], 0.74)] for name, c in LIGHT.items()}


def far_beam(color: str, state: str, frame: int) -> np.ndarray:
    """One of the hundred beams far out in the shaft. While the core sleeps they go out: a beam breaks into pieces, flickers,
    and is gone."""
    img = tiles(1, 6)
    c = FAR[color]
    yy, xx = np.mgrid[0:6 * T, 0:T]
    out = np.maximum(7 - xx, xx - 8)
    near_end = np.minimum(yy, 6 * T - 1 - yy)
    soft = (near_end >= 12) | ((xx + yy) % 2 == 0) & (near_end >= 6) | ((xx + yy * 2) % 4 == 0)
    if state == "lit":
        pixel.paint(img, (out == 1) & ((xx + yy + frame) % 2 == 0) & soft, c[0])
        pixel.paint(img, (out == 0) & soft, c[1])
        pixel.paint(img, (out == 0) & ((yy - frame * 4) % 32 < 14) & soft, c[2])
    else:
        alive = chance(yy // 8, np.full_like(yy, frame // 2), 11) % 100 < (62 if frame % 2 else 48)
        pixel.paint(img, (out <= 1) & alive & soft & ((xx + yy) % 2 == 0), c[0])
        pixel.paint(img, (out == 0) & alive & soft, c[1])
        pixel.paint(img, (out == 0) & soft & (yy % 5 == frame), c[0])
    return img


def air_pocket(frame: int) -> np.ndarray:
    """Air that is caught under a roof of rock. From below it is a mirror of silver, and its lower side never holds still."""
    img = tiles(5, 2)
    yy, xx = np.mgrid[0:32, 0:80]
    roof = 3 + np.array([3, 1, 0, 1, 2, 4, 3, 1, 0, 0, 2, 3, 5, 4, 2, 3])[(xx // 3) % 16] + (np.abs(xx - 39.5) / 40) ** 4 * 10
    low = 21 + 1.6 * steady.sin(xx * 0.24 + frame * math.pi / 2) - (np.abs(xx - 39.5) / 40) ** 4 * 14
    air = (yy >= roof) & (yy <= low)
    pixel.paint(img, air, BUBBLE[1])
    band = (yy * 2 + np.round(2.4 * steady.sin(xx * 0.16 + yy * 0.3 + frame * math.pi / 2))) % 9
    pixel.paint(img, air & (band < 4), BUBBLE[2])
    pixel.paint(img, air & (band < 1.6), BUBBLE[3])
    pixel.paint(img, air & (yy < roof + 2), BUBBLE[0])
    pixel.paint(img, air & (yy > low - 1.2), BUBBLE[4])
    pixel.paint(img, (yy > low) & (yy < low + 2) & (roof < low), SEA[1])
    for i, x in enumerate((14, 33, 52, 66)):
        ball(img, x, 30 - (frame * 2 + i * 3) % 8, 2 + i % 2)
    return img


# Prisms ------------------------------------------------------------------------------------------------

ARROW = {"left": "..a.....\n.aaaaaaa\naaaaaaaa\n.aaaaaaa\n..a....."}
ARROW["right"] = "\n".join(row[::-1] for row in ARROW["left"].split("\n"))
CX = 24.0


def crystal(c: list[str], way: str) -> np.ndarray:
    """A pillar of glass with three sides, as tall as a person. The side it looks to is the bright one."""
    img = pixel.new(48, 48)
    f = Rig(48, 48)
    top, foot = 3.0, 37.0
    left, right = CX - 9, CX + 9
    ridge = {"left": CX + 4.0, "down": CX - 1.0, "right": CX - 4.0}[way]
    body = pixel.poly(48, 48, [(CX, top), (right, top + 8), (right - 1, foot - 5), (CX, foot), (left + 1, foot - 5), (left, top + 8)])
    pixel.paint(img, body, c[2])
    west = pixel.poly(48, 48, [(CX, top), (ridge, top + 11), (ridge, foot - 3), (CX, foot), (left + 1, foot - 5), (left, top + 8)])
    west &= np.mgrid[0:48, 0:48][1] < ridge
    pixel.paint(img, west, c[3] if way != "right" else c[1])
    pixel.paint(img, body & ~west, c[1] if way != "right" else c[3])
    if way == "down":
        mid = body & (np.abs(np.mgrid[0:48, 0:48][1] + 0.5 - CX) < 5)
        pixel.paint(img, mid, c[3])
        pixel.paint(img, body & ~mid & (np.mgrid[0:48, 0:48][1] < CX), c[2])
        pixel.paint(img, f.stroke((CX - 5, top + 9), (CX - 5, foot - 4)) & body, c[4])
        pixel.paint(img, f.stroke((CX + 4, top + 9), (CX + 4, foot - 4)) & body, c[2])
    else:
        pixel.paint(img, f.stroke((ridge, top + 11), (ridge, foot - 3)) & body, c[4])
    pixel.paint(img, f.stroke((CX, top + 1), (ridge if way != "down" else CX - 5, top + 10)) & body, c[4])
    pixel.paint(img, f.stroke((CX, top + 1), (left, top + 8)) & body, c[4])
    lit = CX - 6 if way == "left" else CX + 5 if way == "right" else CX - 3
    for a, b in (((lit - 1, 27), (lit + 3, 19)), ((lit - 1, 31), (lit + 1, 27))):
        pixel.paint(img, f.stroke(a, b) & body, c[4])
    return pixel.inner_line(img, LINE | {pixel.rgb(v): c[0] for v in c})


def prism(color: str, way: str, frame: int) -> np.ndarray:
    """A prism in its fork of brass on a turning stand. The arrow on the stand tells where it sends the light, and the beginning
    of that beam belongs to the picture: nine tiles, and the light leaves them in the middle of a side."""
    c = LIGHT[color]
    out = pixel.new(48, 48)
    pixel.over(out, beam(color, "v", 1, frame)[:12], 16, 0)  # it comes from above
    if way in ("left", "right"):
        side = beam(color, "h", 2, frame)
        pixel.over(out, side[:, :24] if way == "left" else side[:, 8:], 0 if way == "left" else 24, 16)
    f = Rig(48, 48)
    stand = pixel.new(48, 48)
    drum = ellipse(stand, CX, 43, 15, 4.8) | ellipse(stand, CX, 40, 15, 4.8) | ((np.abs(np.mgrid[0:48, 0:48][1] + 0.5 - CX) < 15) & (np.mgrid[0:48, 0:48][0] >= 40) & (np.mgrid[0:48, 0:48][0] < 43))
    pixel.paint(stand, drum, STONE[2])
    pixel.paint(stand, drum & (np.mgrid[0:48, 0:48][1] < 15), STONE[3])
    pixel.paint(stand, drum & (np.mgrid[0:48, 0:48][1] > 33), STONE[1])
    lid = ellipse(stand, CX, 39, 15, 4.6)
    pixel.paint(stand, lid, BRASS[2])
    pixel.paint(stand, lid & ~pixel.shift(lid, 1, 1), BRASS[3])
    pixel.paint(stand, ellipse(stand, CX, 39, 12, 3.2), BRASS[1])
    pixel.paint(stand, ellipse(stand, CX, 39, 10, 2.4), c[1])
    layers = [f.layer(stand)]
    for way_ in (-1, 1):  # the fork
        arm = f.limb_mask([(CX + way_ * 7, 38), (CX + way_ * 13, 33), (CX + way_ * 13.4, 22), (CX + way_ * 11.6, 13)], [3.4, 3.2, 2.8, 2.4])
        layers.append(f.layer(f.tone(arm, BRASS)))
    layers.append(crystal(c, way))
    pixel.over(out, pixel.stack(layers, LINE))
    for way_ in (-1, 1):
        x = round(CX + way_ * 11 - (1 if way_ > 0 else 2))
        pixel.rect(out, x, 14, 3, 3, BRASS[0])
        pixel.rect(out, x, 14, 2, 2, BRASS[4])
    if way == "down":  # through a slot in the stand
        slot = beam(color, "v", 1, frame)[:12]
        pixel.over(out, slot, 16, 36)
        for bx in (11, 31):
            pixel.grid(out, bx, 41, "aaaaa\n.aaa.\n..a..", {"a": c[3]})
    else:
        pixel.grid(out, 20, 42, ARROW[way], {"a": STONE[0]})
        pixel.grid(out, 20, 41, ARROW[way], {"a": c[3]})
    fx = {"left": CX - 4, "right": CX + 4, "down": CX}[way]
    burst = pixel.new(48, 48)
    flare(burst, fx, 24, 3.8, c, frame)
    pixel.over(out, burst)
    x, y = ((17, 10), (30, 16), (18, 30), (29, 27))[frame]
    pixel.grid(out, x - 1, y - 1, ".w.\nwww\n.w.", {"w": "#ffffff"})
    return shadow(out, 25, 44, 18, 3.6, ROCK[0])


WAYS = {"amber": ("left", "down", "right"), "green": ("right", "left", "down"), "blue": ("left", "down", "right")}


def mirror(way: str) -> np.ndarray:
    """A dish of brass on the wall that nobody can reach. It always looks to the gate."""
    img = tiles(2, 2)
    f = Rig(32, 32)
    bracket = f.limb([(16, 30), (16, 22), (14, 17)], [5, 4, 3], "prism_brass")
    dish = pixel.new(32, 32)
    rim = pixel.poly(32, 32, [(5, 11), (9, 7), (25, 23), (21, 27), (13, 24), (7, 18)])
    shaded(dish, rim, BRASS)
    glass = pixel.poly(32, 32, [(8, 9.5), (10, 8), (24, 22), (22.4, 24)])
    pixel.paint(dish, glass, BUBBLE[2])
    pixel.paint(dish, glass & ~pixel.shift(glass, -1, 1), BUBBLE[4])
    pixel.over(img, pixel.stack([bracket, f.layer(dish)], LINE))
    return img if way == "right" else pixel.flip(img)


# What the light wakes ----------------------------------------------------------------------------------

def bloom(state: str, frame: int) -> np.ndarray:
    """A flower of coral as wide as a cart wheel. It opens only in red-orange light."""
    img = tiles(3, 3)
    pixel.over(img, dome(48, 48, 24, 40, 12, 7, "prism_reef", 3))
    if state == "shut":
        for cx, top, broad, ramp in ((18, 21, 5, ROSE), (30, 21, 5, ROSE), (24, 14, 6.4, ROSE)):
            bud = pixel.new(48, 48)
            leaf = pixel.poly(48, 48, [(cx, top), (cx + broad, top + 12), (cx + broad * 0.7, 37), (cx - broad * 0.7, 37), (cx - broad, top + 12)])
            pixel.paint(bud, leaf, ramp[1])
            pixel.paint(bud, leaf & ~pixel.shift(leaf, -3, 0) & (np.mgrid[0:48, 0:48][0] > top + 3), mix(ramp[0], ramp[1], 0.5))
            pixel.paint(bud, leaf & ~pixel.shift(leaf, 2, 1), ramp[2])
            pixel.put(bud, cx, top + 1, ramp[3])
            pixel.over(img, pixel.outline(bud, LINE, ROSE[0]))
        return shadow(img, 25, 45, 15, 2.6)
    yy, xx = np.mgrid[0:48, 0:48]
    dx, dy = xx + 0.5 - 24, (yy + 0.5 - 23) / 0.86
    d, a = steady.hypot(dx, dy), steady.arctan2(dy, dx)
    beat = 0.5 * (frame % 2)
    for count, reach, start, tones in ((12, 21.5 + beat, 0.0, (ROSE[1], ROSE[2])), (10, 16.0 + beat, 0.3, (ROSE[2], ROSE[3])), (8, 10.5, 0.1, (ORANGE[2], ORANGE[3]))):
        wave = np.abs(steady.sin((a + start) * count / 2))
        petal = d < reach * (0.62 + 0.38 * wave)
        layer = pixel.new(48, 48)
        pixel.paint(layer, petal, tones[0])
        pixel.paint(layer, petal & (wave > 0.55), tones[1])
        pixel.paint(layer, petal & (wave > 0.9) & (dx + dy < 0), mix(tones[1], CREAM[4], 0.5))
        pixel.over(img, pixel.outline(layer, LINE, ROSE[0]))
    heart = d < 5.4
    pixel.paint(img, heart, GOLD[2])
    pixel.paint(img, heart & ((xx + yy * 2 + frame) % 3 == 0), GOLD[4])
    for i in range(6):
        t = i * math.pi / 3 + frame * math.pi / 12
        pixel.put(img, int(24 + steady.cos(t) * 23), int(23 - (frame + i) % 4 * 2 + steady.sin(t) * 18), GOLD[4])
    return img


WHALE = [[(7, 27), (8, 20), (15, 15), (26, 14), (37, 18), (46, 24), (53, 20), (50, 12), (56, 16), (61, 11), (59, 20), (54, 26), (45, 32), (33, 35), (19, 35), (10, 32), (7, 27)],
         [(25, 35), (30, 42), (36, 34)], [(18, 14), (15, 7)], [(18, 14), (22, 7)]]
LONE = [(33, 7), (44, 10), (52, 37), (43, 41), (10, 9), (15, 41)]


def star_chart(lit: bool, frame: int) -> np.ndarray:
    """Holes and lines that somebody cut into the rock. In green light they are a whale made of stars."""
    img = tiles(4, 3)
    f = Rig(64, 48)
    plate = pixel.new(64, 48)
    smooth = ellipse(plate, 32, 24, 30, 21) | ellipse(plate, 30, 23, 27, 22.5)
    pixel.paint(plate, smooth, mix(ROCK[1], ROCK[2], 0.6))
    pixel.paint(plate, smooth & ~pixel.shift(smooth, 1, 1), ROCK[3])
    pixel.paint(plate, smooth & ~pixel.shift(smooth, -1, -1), ROCK[0])
    pixel.over(img, plate)
    c = LIGHT["green"]
    for a, b in [pair for part in WHALE for pair in zip(part, part[1:])]:
        line = f.stroke(a, b)
        pixel.paint(img, line, c[1] if lit else mix(ROCK[0], ROCK[1], 0.7))
        if lit:
            pixel.paint(img, line & ((np.mgrid[0:48, 0:64][1] + frame * 2) % 8 < 3), c[2])
    for i, (x, y) in enumerate(sorted({spot for part in WHALE for spot in part}) + LONE):
        if lit:
            big = (i + frame) % 4 == 0
            pixel.grid(img, x - 2, y - 2, "..a..\n.aba.\nabwba\n.aba.\n..a.." if big else ".....\n..b..\n.bwb.\n..b..\n.....", {"a": c[2], "b": c[3], "w": c[4]})
        else:
            pixel.rect(img, x - 1, y - 1, 2, 2, ROCK[0])
            pixel.put(img, x, y + 1, ROCK[3])
    pixel.rect(img, 14, 24, 2, 2, c[4] if lit else ROCK[0])  # its eye
    return img


OCTOPUS = """
.....hhhhhh.....
...hhpppppphh...
..hppwwppppphh..
.hppwppppppppph.
.hpppppppppppph.
.hpppppppppppph.
.hpeeppppppeeph.
.hpeeppppppeepm.
..hpppppppppppm.
..mppppkkpppppm.
...mpppppppppm..
"""


def octopus(awake: bool, frame: int) -> np.ndarray:
    """It lives in a jar that the Tidewrights left. It does not care for blue light in the middle of its nap."""
    img = tiles(3, 3)
    f = Rig(48, 48)
    yy, xx = np.mgrid[0:48, 0:48]
    jar = pixel.new(48, 48)
    belly = ellipse(jar, 24, 34, 15, 11.5)
    neck = (np.abs(xx + 0.5 - 24) < 10) & (yy >= 20) & (yy < 28)
    pixel.paint(jar, belly | neck, ORANGE[1])
    pixel.paint(jar, (belly | neck) & (xx < 17), mix(ORANGE[1], ORANGE[2], 0.6))
    pixel.paint(jar, (belly | neck) & (xx > 32), mix(ORANGE[0], ORANGE[1], 0.5))
    pixel.paint(jar, belly & (yy == 32) | belly & (yy == 37), CREAM[1])
    pixel.paint(jar, belly & (yy == 34 + ((xx // 3) % 2)), CREAM[2])
    rim = ellipse(jar, 24, 21, 12, 3.4)
    pixel.paint(jar, rim, mix(ORANGE[1], ORANGE[2], 0.6))
    pixel.paint(jar, ellipse(jar, 24, 21, 9.6, 2.2), ORANGE[0])
    pixel.over(img, pixel.outline(jar, LINE, ORANGE[0]))
    c = {"h": VIOLET[3], "p": VIOLET[2], "m": VIOLET[1], "w": VIOLET[4], "k": VIOLET[0]}
    if awake:
        up = (0, 1, 1, 0)[frame]
        for k, (way, lift) in enumerate(((-1, 9), (1, 12), (-1, 2), (1, 3))):
            wag = (0, 1, 2, 1)[(frame + k) % 4]
            arm = f.limb([(24 + way * 5, 21), (24 + way * 14, 18 - lift * 0.3), (24 + way * (18 + k % 2), 14 - lift - wag), (24 + way * 15, 9 - lift * 0.6 - wag)], [5, 4, 3, 1.6], "deep_violet", False)
            pixel.over(img, pixel.outline(arm, LINE))
        c |= {"e": CREAM[4]}
        pixel.over(img, _head(c, 16, 6 - up))
        for ex in (19, 28):  # eyes that look up, and a frown
            pixel.rect(img, ex, 12 - up, 1, 2, VIOLET[0])
            pixel.rect(img, ex - 1, 11 - up, 3, 1, VIOLET[1])
    else:
        up = (0, 0, 1, 1)[frame]
        c |= {"e": VIOLET[2]}
        head = _head(c, 16, 14 - up)
        head[22:] = 0
        pixel.over(img, head)
        for ex in (18, 27):
            pixel.rect(img, ex, 21 - up, 3, 1, VIOLET[0])
        for way in (-1, 1):
            pixel.over(img, pixel.outline(f.limb([(24 + way * 8, 21), (24 + way * 12, 21), (24 + way * 13.4, 27)], [4, 4, 2.4], "deep_violet", False), LINE))
        if frame:
            ball(img, 33 + frame, 14 - frame * 3, frame)
    return shadow(img, 25, 45, 15, 2.8)


def _head(ink: dict[str, str], x: int, y: int) -> np.ndarray:
    img = pixel.new(48, 48)
    pixel.grid(img, x, y, OCTOPUS, ink)
    return pixel.outline(img, LINE, VIOLET[0])


# The gate ----------------------------------------------------------------------------------------------

GW, GH = 96, 96
GX = 48.0
GEM = (GX, 14.0)


def wave(number: int) -> np.ndarray:
    """How far each column of one of the brass waves on the gate lies above or below its middle."""
    across = np.mgrid[0:GH, 0:GW][1] + 0.5 - GX
    return np.round(3.0 - 5.0 * np.abs(steady.cos(across * math.pi / 13.5 + math.pi / 2 * (number % 2))))


def gem(img: np.ndarray, tones: list[str]) -> None:
    """The crystal over the gate, with one face for each color: left, middle, right, and a crown."""
    x, y = GEM
    for points, tone in (([(x - 9, y - 3), (x - 3.4, y - 3), (x, y + 11)], tones[0]), ([(x - 3.4, y - 3), (x + 3.4, y - 3), (x, y + 11)], tones[1]),
                         ([(x + 3.4, y - 3), (x + 9, y - 3), (x, y + 11)], tones[2]), ([(x - 6, y - 10), (x + 6, y - 10), (x + 9, y - 3), (x - 9, y - 3)], tones[3])):
        pixel.paint(img, pixel.poly(GW, GH, points), tone)


def arch(open_: bool) -> np.ndarray:
    """A round gate of pale stone. Waves of brass run over its two leaves and end in the crystal above."""
    yy, xx = np.mgrid[0:GH, 0:GW]
    f = Rig(GW, GH)
    d = steady.hypot(xx + 0.5 - GX, yy + 0.5 - 56)
    side = np.abs(xx + 0.5 - GX)
    whole = (d < 38) | (side < 38) & (yy >= 56)
    door = (d < 27) | (side < 27) & (yy >= 56)
    wall = pixel.new(GW, GH)
    pixel.paint(wall, whole, STONE[2])
    pixel.paint(wall, whole & ~pixel.shift(whole, 2, 2), STONE[4])
    pixel.paint(wall, whole & ~pixel.shift(whole, -2, 0) & (yy > 30), STONE[1])
    angle = steady.arctan2(yy + 0.5 - 56, xx + 0.5 - GX)
    joints = (yy < 56) & (d > 27) & (np.abs((angle * 10 / math.pi) % 1 - 0.5) > 0.47)
    pixel.paint(wall, whole & (joints | (yy >= 56) & (side > 27) & (yy % 13 == 3)), STONE[1])
    ring = (d < 33.4) & (d > 31.6) & (yy < 56) | (side < 33.4) & (side > 31.6) & (yy >= 56)
    pixel.paint(wall, ring, BRASS[2])
    pixel.paint(wall, ring & (xx + yy < 90), BRASS[3])
    pixel.paint(wall, door | (d < 28.4) & (yy < 56) | (side < 28.4) & (yy >= 56), STONE[0])
    if open_:
        pixel.paint(wall, door, mix(STONE[0], ROCK[0], 0.6))
        glow = (steady.hypot((xx + 0.5 - GX) / 19, (yy + 0.5 - 62) / 28) < 1) | (side < 17) & (yy >= 62)
        pixel.paint(wall, glow & door, mix(STONE[0], TEAL[1], 0.4))
        inner = (steady.hypot((xx + 0.5 - GX) / 12, (yy + 0.5 - 62) / 19) < 1) | (side < 12) & (yy >= 62)
        pixel.paint(wall, inner & door, mix(TEAL[1], TEAL[2], 0.35))
        pixel.paint(wall, (steady.hypot((xx + 0.5 - GX) / 6.4, (yy + 0.5 - 62) / 11) < 1), mix(TEAL[2], CREAM[3], 0.45))
        way = (side < 13 + (yy - 72) * 0.58) & (yy >= 72) & door
        pixel.paint(wall, way, STONE[2])
        pixel.paint(wall, way & ((yy - 72) % 6 == 0), STONE[4])
        pixel.paint(wall, way & ((yy - 72) % 6 == 5), STONE[1])
        for left in (True, False):  # the leaves have swung inward
            leaf = door & ((xx < 27) if left else (xx > 68)) & (yy > 34)
            pixel.paint(wall, leaf, TEAL[1])
            pixel.paint(wall, leaf & ~pixel.shift(leaf, 1 if left else -1, 0), TEAL[2])
            pixel.paint(wall, leaf & (yy % 12 == 4), BRASS[2])
    else:
        pixel.paint(wall, door, TEAL[1])
        pixel.paint(wall, door & (d < 25.4) & (yy < 56) | door & (side < 25.4) & (yy >= 56), mix(TEAL[1], TEAL[2], 0.4))
        for k in range(5):  # waves, one over another
            line = 46 + k * 10 + wave(k)
            for off, tone in ((2, TEAL[0]), (1, BRASS[1]), (0, BRASS[2])):
                pixel.paint(wall, door & (side < 24) & (yy == line + off), tone)
        pixel.paint(wall, door & (side < 24) & (d < 19) & (d > 17.4) & (yy < 46), BRASS[2])
        pixel.paint(wall, door & (side < 1), TEAL[0])
        pixel.paint(wall, door & (side >= 1) & (side < 3) & (yy > 32), BRASS[2])
        pixel.paint(wall, door & (xx == 45) & (yy > 32), BRASS[3])
    for s in (-1, 1):  # two posts to stand on
        x = int(GX + s * 36 - 7)
        block(wall, x, 84, 14, 12, STONE)
        pixel.rect(wall, x, 84, 14, 2, STONE[4])
    layers = [f.layer(wall)]
    claw = pixel.new(GW, GH)
    for s in (-1, 1):
        pixel.paint(claw, f.limb_mask([(GX + s * 3, 27), (GX + s * 10, 21), (GX + s * 11, 12), (GX + s * 8, 7)], [4, 4, 3, 2]), BRASS[2])
    pixel.rect(claw, 43, 23, 10, 6, BRASS[2])
    pixel.rect(claw, 43, 23, 10, 1, BRASS[4])
    layers.append(f.layer(f.tone(claw[..., 3] > 0, BRASS)))
    stone = pixel.new(GW, GH)
    gem(stone, [SEA[3], SEA[2], SEA[1], SEA[4]])
    layers.append(pixel.inner_line(stone, LINE))
    out = pixel.stack(layers, LINE)
    for x, y, rows, ink in ((14, 62, "T.\ntT\n.t", {"T": TEAL[3], "t": TEAL[2]}), (79, 40, ".P.\nPpP\n.p.", {"P": ROSE[3], "p": ROSE[2]}), (22, 27, ".G\nGg", {"G": GOLD[3], "g": GOLD[2]}),
                            (12, 80, ".V.\nVwV\n.V.", {"V": VIOLET[2], "w": VIOLET[4]})):
        pixel.grid(out, x, y, rows, ink)
    return out


def gate_light(state: str, frame: int) -> np.ndarray:
    """What the crystal shows: one lit face for each beam that reaches it. White light has them all and runs down into the waves."""
    img = pixel.new(GW, GH)
    yy, xx = np.mgrid[0:GH, 0:GW]
    x, y = GEM
    if state in COLORS:
        i = COLORS.index(state)
        c = LIGHT[state]
        faces = ([(x - 9, y - 3), (x - 3.4, y - 3), (x, y + 11)], [(x - 3.4, y - 3), (x + 3.4, y - 3), (x, y + 11)], [(x + 3.4, y - 3), (x + 9, y - 3), (x, y + 11)])
        face = pixel.poly(GW, GH, faces[i])
        pixel.paint(img, face, c[2])
        pixel.paint(img, face & ~pixel.shift(face, 1, 1), c[3])
        crown = pixel.poly(GW, GH, [(x - 6, y - 10), (x + 6, y - 10), (x + 9, y - 3), (x - 9, y - 3)]) & ((xx - int(x - 9)) // 6 == i)
        pixel.paint(img, crown, c[3])
        pixel.paint(img, crown & (yy == 5 + frame), c[4])
        return img
    side, d = np.abs(xx + 0.5 - GX), steady.hypot(xx + 0.5 - x, yy + 0.5 - y)
    pearl = ["#c4e4ff", "#ffffff", "#fff6e4", "#f4fff8"]
    for k in range(5):
        line = 46 + k * 10 + wave(k)
        far = steady.hypot(xx + 0.5 - GX, yy + 0.5 - 56)
        door = ((far < 27) | (yy >= 56)) & (side < 24) & (side >= 3)
        pixel.paint(img, door & (yy == line), pearl[(k + frame) % 4])
    pixel.paint(img, (side >= 1) & (side < 3) & (yy > 32) & (yy < 95), BUBBLE[3])
    for i in range(16):
        t = i * math.pi / 8 + (frame % 2) * math.pi / 16
        for k in range(13, 25 if i % 2 else 33, 2):
            px, py = int(x + steady.cos(t) * k), int(y + steady.sin(t) * k)
            pixel.put(img, px, py, (LIGHT["amber"], LIGHT["green"], LIGHT["blue"])[i % 3][3 if k < 22 else 2])
    gem(img, [LIGHT["amber"][4], "#ffffff", LIGHT["blue"][4], "#ffffff"])
    pixel.paint(img, (d < 12.4) & (d > 11) & ((xx + yy + frame) % 2 == 0), BUBBLE[3])
    return img


# Small things ------------------------------------------------------------------------------------------

def add_to(page) -> None:
    def light(name: str, pictures, states=None) -> None:
        page.thing(name, pictures, states)
        page.info["objects"][name]["glow"] = True

    light("vent", [[vent(3, 6, f) for f in FOUR]])
    light("vent_rise", [[vent(3, 6, f, True)[48:] for f in FOUR]])
    light("vent_small", [[vent(2, 4, f) for f in FOUR]])
    light("vent_small_rise", [[vent(2, 4, f, True)[16:] for f in FOUR]])
    for color in COLORS:
        for way in ("v", "h"):
            for long in (4, 1):
                light(f"beam_{color}_{way}_{long}", [[beam(color, way, long, f) for f in FOUR]])
        light(f"beam_{color}_turn", [[turned(color, "up", way, f) for f in FOUR] for way in ("left", "right")], ["left", "right"])
        light(f"beam_{color}_end", [[ends(color, way, f) for f in FOUR] for way in ("left", "right", "down")], ["left", "right", "down"])
        light(f"prism_{color}", [[prism(color, way, f) for f in (0, 1)] for way in WAYS[color]], ["0", "1", "2"])
    for letter, color in (("", "amber"), ("_b", "green"), ("_c", "blue")):
        light("beam_fading" + letter, [[far_beam(color, state, f) for f in FOUR] for state in ("lit", "fading")], ["lit", "fading"])
    light("air_pocket", [[air_pocket(f) for f in range(3)]])
    page.thing("light_mirror", [[mirror("left")], [mirror("right")]], ["left", "right"])
    page.thing("bloom_shut", bloom("shut", 0))
    page.thing("bloom_open", [[bloom("open", f) for f in FOUR]])
    page.thing("star_chart", [[star_chart(s, f) for f in (0, 1)] for s in (False, True)], ["dark", "lit"])
    page.thing("octopus", [[octopus(s, f) for f in FOUR] for s in (False, True)], ["asleep", "awake"])
    page.thing("hall_gate", arch(False))
    page.thing("hall_gate_open", arch(True))
    light("gate_light", [[gate_light(s, f)[:, 32:64] for f in FOUR] for s in COLORS], list(COLORS))
    light("white_light", [[gate_light("white", f) for f in (0, 1)]])
    for i, (ramp, spikes) in enumerate((("beam_blue", [(6, 14, 11, 4.5, -1), (11, 14, 7, 4, 2)]), ("pearl_light", [(9, 14, 12, 4.5, 1), (4, 14, 7, 3.6, -2)]),
                                        ("beam_green", [(8, 14, 9, 4.6, 0), (12, 14, 6, 3.4, 2), (4, 14, 6, 3.4, -2)]))):
        page.thing("crystal" + ("_" + "abc"[i] if i else ""), shadow(crystals(T, T, spikes, ramp), 8.6, 13.6, 7, 2.2))
    page.thing("rock", shadow(dome(T, T, 8, 9.4, 6.6, 5.0, "prism_rock", 4), 9, 13.4, 7.2, 2.4))
    page.thing("rock_b", shadow(dome(T, T, 7.6, 10.4, 5.4, 4.0, "prism_reef", 2), 8.6, 13.4, 6.2, 2.2))
