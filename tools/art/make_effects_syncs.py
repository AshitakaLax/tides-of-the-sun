"""Sea-Syncs: what two or three friends do together, so each of them is larger and more festive than an ability.

Old Faithfuls, Dog Pile and Harbor Rivals play over one target in 64x64 frames. Ribbon Tempest sweeps the
whole field: six frames of 640x240, laid over the battle background. Its enemies stand near x = 180 to 290,
the party near x = 350 to 460, and only wind passes above the party's heads.
"""

from __future__ import annotations

import json
import math

import numpy as np

import critters
import pixel
from effects import (C, FEET, FX, LEAVES, RIG, S, arc, burst, crumbs, disc, flat, frame, lay, leaf, light, mote, puff, ribbon, ring, shrink, spokes, stone,
                     streak, swell)
from make_effects_abilities import ROWS, split_ground, steel_shield
from make_effects_port_brass import COLS, along, heart, hook, thread
from make_effects_status import STAR_SMALL, letters, picture
from palette import RAMPS
from rig import Point, Rig

CONFETTI = (RAMPS["teal"][2], RAMPS["red"][3], RAMPS["brass"][3], RAMPS["ribbon_pink"][2], RAMPS["cyan"][2], RAMPS["ribbon_lilac"][2])


def confetti(img: np.ndarray, spots: list[Point], turn: int = 0) -> None:
    """Paper snips. Each lies flat or on edge."""
    for k, (x, y) in enumerate(spots):
        color = CONFETTI[k % len(CONFETTI)]
        x, y = round(x), round(y)
        if (k + turn) % 3 == 0:
            pixel.rect(img, x, y, 3, 1, color)
        elif (k + turn) % 3 == 1:
            pixel.rect(img, x, y, 2, 2, color)
            pixel.put(img, x + 1, y + 1, RAMPS["white"][3])
        else:
            pixel.rect(img, x, y, 1, 3, color)


# Old Faithfuls -------------------------------------------------------------------------------------


def paw_of_light(img: np.ndarray, x: float, y: float, size: float, solid: bool = True) -> None:
    """Sophie's paw, as large as her heart."""
    mask = disc(x, y + size * 0.36, size * 0.56, size * 0.44)
    for dx, dy, rx, ry in ((-0.72, -0.14, 0.2, 0.27), (-0.27, -0.58, 0.21, 0.29), (0.27, -0.58, 0.21, 0.29), (0.72, -0.14, 0.2, 0.27)):
        mask |= disc(x + dx * size, y + dy * size, rx * size, ry * size)
    if solid:
        light(img, mask, "light")
    else:
        flat(img, mask & ~shrink(mask), FX["light"][3])


def dash(img: np.ndarray, a: Point, b: Point, wide: float) -> None:
    """Champ, too fast to see: white, with his teal bandana streaming behind."""
    light(img, streak(a, b, wide, 0.82), "hit")
    n = 14
    dx, dy = b[0] - a[0], b[1] - a[1]
    long = math.hypot(dx, dy)
    path = []
    for t in np.linspace(0, 0.8, n):
        off = math.sin(t * 10) * 3
        path.append((a[0] + dx * t - dy / long * off, a[1] + dy * t + dx / long * off))
    band = ribbon(path, [1.4 + 2 * t for t in np.linspace(0, 1, n)])
    flat(img, pixel.grow(band) & ~band, RAMPS["teal"][1])
    flat(img, band, RAMPS["teal"][3])


def old_faithfuls() -> list[np.ndarray]:
    """Champ goes through it twice. While it is still looking for him, Sophie lands."""
    out = []
    img = frame()
    dash(img, (66, 26), (12, 40), 9)
    puff(img, 57, FEET - 3, 4.4)
    puff(img, 46, FEET - 1, 3)
    out.append(img)
    img = frame()
    light(img, burst(24, 37, 21, 8, 8, 10, 1, 0.35), "hit")
    dash(img, (-6, 46), (52, 18), 9)
    puff(img, 54, FEET - 6, 3.6)
    puff(img, 8, FEET - 1, 4)
    out.append(img)
    img = frame()  # a shadow on the ground, and something large above
    light(img, burst(44, 24, 17, 7, 8, 30, 1, 0.35), "hit")
    light(img, ring(C, FEET, 15, 4, 2), "light", heart=1)
    for x, y in ((14, 18), (50, 14)):
        light(img, streak((x, -8), (x, y), 3.4, 0.8), "light", heart=1)
    paw_of_light(img, C, 5, 17)
    leaf(img, 14, 34, 0)
    leaf(img, 54, 40, 1)
    out.append(img)
    img = frame()
    split_ground(img, 1)
    light(img, burst(C, 42, 34, 17, 12, -90, 0.95, 0.35) & (ROWS < FEET + 4), "hit")
    paw_of_light(img, C, 36, 21)
    out.append(img)
    img = frame()
    split_ground(img, 3)
    light(img, ring(C, FEET, 31, 8, 4), "light")
    paw_of_light(img, C, 35, 20)
    for k, (x, y) in enumerate(((6, 34), (12, 14), (52, 12), (59, 33), (32, 6))):
        stone(img, x, y, k)
    out.append(img)
    img = frame()
    split_ground(img, 3)
    light(img, ring(C, FEET, 31, 8, 3, 7, 0.8, 0.1), "light", heart=1)
    light(img, ring(C, FEET, 18, 4.6, 2.4), "light", heart=1)
    paw_of_light(img, C, 33, 20, False)
    picture(img, STAR_SMALL, letters("sblg", "teal") | {"g": RAMPS["teal"][3]}, 9, 16)
    picture(img, STAR_SMALL, letters("sblg", "red") | {"g": RAMPS["red"][3]}, 55, 18)
    for x, r in ((12, 4.6), (52, 4.6), (24, 3.4), (41, 3.4)):
        puff(img, x, FEET - 5, r)
    confetti(img, [(20, 8), (44, 6), (5, 30), (58, 34), (32, 2), (26, 20), (40, 18)])
    out.append(img)
    img = frame()
    split_ground(img, 2)
    light(img, ring(C, FEET, 27, 7, 1.8, 7, 0.6, 0.3), "light", heart=0)
    picture(img, STAR_SMALL, letters("sblg", "teal") | {"g": RAMPS["teal"][3]}, 5, 9)
    picture(img, STAR_SMALL, letters("sblg", "red") | {"g": RAMPS["red"][3]}, 59, 11)
    for x, r in ((8, 4), (56, 4)):
        puff(img, x, FEET - 10, r)
    heart(img, C, 14)
    confetti(img, [(17, 14), (47, 13), (4, 38), (59, 42), (30, 28), (24, 30), (42, 27)], 1)
    out.append(img)
    img = frame()
    split_ground(img, 1)
    mote(img, C, 8, 1, "rose")
    confetti(img, [(14, 24), (50, 24), (4, 48), (58, 52), (28, 40), (40, 39)], 2)
    crumbs(img, [(20, 58), (46, 57)])
    return out + [img]


# Dog Pile ------------------------------------------------------------------------------------------


SOLE = """
..ff.ff..
fffffffff
fpfpfpfpf
fpfpfpfpf
fffffffff
fffpppfff
ffpppppff
.ffpppff.
..fffff..
"""


def limb_end(img: np.ndarray, root: Point, tip: Point, ramp: str, sock: str, pad: str) -> None:
    """A leg that sticks out of the pile, with its pads to the sky."""
    small = pixel.new(S, S)
    pixel.grid(small, round(tip[0]) - 4, round(tip[1]) - 5, SOLE, {"f": RAMPS[sock][2], "p": pad})
    fur = small[..., 3] > 0
    lit = fur & ~pixel.shift(fur, 1, 1) & (small[..., 0] == pixel.rgb(RAMPS[sock][2])[0])
    pixel.paint(small, lit, RAMPS[sock][3])
    lay(img, [RIG.limb([root, tip], [5.6, 5], ramp), RIG.layer(small)])


def tail(img: np.ndarray, root: Point, lean: float, long: float, ramp: str, wide: float) -> None:
    """Wagging, of course."""
    path = [(root[0] + lean * t * t, root[1] - long * (1 - (1 - t) ** 1.6)) for t in along(0, 1, 9)]
    lay(img, [RIG.limb(path, [wide * (1 - 0.55 * t) for t in along(0, 1, 9)], ramp)])


def dog_pile() -> list[np.ndarray]:
    """Everybody down! A heap of paws and tails around the knees, and out of it come hearts and the smell of spring."""
    out = []
    img = frame()
    for side in (-1, 1):
        light(img, streak((C + side * 36, 48), (C + side * 14, 50), 5, 0.8), "hit", heart=1)
        puff(img, C + side * 27, FEET, 4)
    out.append(img)
    for i in range(5):
        img = frame()
        wag = (-1, 1)[i % 2]
        if i < 4:
            tail(img, (10, 52), -3 + wag * 5, 17, "brindle", 4.4)
            tail(img, (55, 53), 3 - wag * 4, 13, "redbrown", 5.6)
        if i >= 1:  # the light that heals climbs around the body
            y, r = ((FEET, 24), (46, 26), (34, 26), (22, 25))[i - 1]
            band = ring(C, y, r, r * 0.27, 3, 0 if i < 4 else 9, 1 if i < 4 else 0.62) & (ROWS > y - 2 if i > 1 else ROWS >= 0)
            light(img, band, "nature", rim=i < 4, heart=1 if i < 4 else 0)
        for k, (x, y, r) in enumerate(((13, 55, 6.4), (51, 55, 6.4), (24, 58, 5.4), (41, 58, 5.4), (32, 59, 5))):
            if i < 4 or k < 4:
                puff(img, x + (wag if k % 2 else -wag) * 0.8 + (i == 4) * (x - C) * 0.12, y - (i == 4) * 2, r if i < 3 else r * (0.86 if i == 3 else 0.55))
        if i < 4:
            dark, pink = RAMPS["umber"][1], RAMPS["coral_pink"][2]
            limb_end(img, (20, 58), (17 + wag, 46 - wag), "brindle", "white", pink)
            limb_end(img, (45, 58), (47 + wag, 46 + wag), "redbrown", "redbrown", dark)
            limb_end(img, (32, 63), (31 - wag, 54 + wag), "brindle" if i % 4 < 2 else "redbrown", "white" if i % 4 < 2 else "redbrown", pink if i % 4 < 2 else dark)
        for k, (x, y0) in enumerate(((13, 34), (52, 32), (22, 38), (44, 36), (7, 26), (57, 22))):
            age = i - k * 0.5
            if 0 <= age < 4.5:
                heart(img, x + (k + i) % 2, y0 - age * 6.5, "rose" if k % 3 else "nature")
        if i >= 2:
            confetti(img, [(17, 20 - i), (46, 14 + i), (5, 44), (59, 40), (32, 3 + i)], i)
        out.append(img)
    img = frame()
    light(img, ring(C, 12, 22, 5.6, 1.4, 9, 0.5, 0.2), "nature", rim=False, heart=0)
    puff(img, 6, FEET - 3, 2.6)
    puff(img, 58, FEET - 3, 2.6)
    for x, y, kind in ((15, 8, "rose"), (49, 7, "rose"), (56, 24, "nature"), (8, 28, "nature")):
        heart(img, x, y, kind)
    leaf(img, 22, 22, 0)
    leaf(img, 43, 24, 1)
    out.append(img)
    img = frame()
    for x, y, size, kind in ((15, 4, 1, "rose"), (49, 3, 1, "rose"), (56, 18, 1, "nature"), (8, 22, 1, "nature"), (32, 9, 0, "nature"), (24, 34, 0, "nature"), (44, 38, 0, "nature")):
        mote(img, x, y, size, kind)
    return out + [img]


# Harbor Rivals -------------------------------------------------------------------------------------


def two_suns(img: np.ndarray, r: float, inner: float, turn: float, cut: float = 0) -> None:
    """One star, half Caelen's amber and half Corin's steel. The seam leans."""
    star = burst(C, 32, r, inner, 12, turn, 1, 0.3)
    seam = (COLS + 0.5 - C) + (ROWS + 0.5 - 32) * 0.5
    light(img, star & (seam > cut), "light")
    light(img, star & (seam < -cut), "hook")


def harbor_rivals() -> list[np.ndarray]:
    """One from the left and one from the right, and neither will ever say who was first."""
    out = []
    img = frame()
    steel_shield(img, 57, 33, 17, 0.6)
    hook(img, 8, 30, 180, True)
    out.append(img)
    img = frame()
    for y in (22, 44):
        light(img, streak((66, y), (56, y), 3.4, 0.8), "light", heart=1)
        light(img, streak((-2, y - 2), (8, y - 2), 3.4, 0.8), "hook", heart=1)
    steel_shield(img, 47, 33, 20, 0.72)
    hook(img, 13, 36, 168, True)
    thread(img, [(0 + t * 12, 44 + math.sin(t * 5) * 3) for t in along(0, 1, 12)], 2)
    out.append(img)
    img = frame()
    two_suns(img, 32, 13, 15)
    steel_shield(img, 47, 34, 19, 0.7)
    hook(img, 13, 40, 160, True)
    out.append(img)
    img = frame()  # they pass each other
    two_suns(img, 24, 9, 0, 1)
    light(img, arc(40, 36, 34, 30, 292, 150, 9, 0.6, -14), "light")
    light(img, arc(24, 28, 34, 30, 112, -30, 9, 0.6, -14), "hook")
    thread(img, [(20 + t * 34, 58 - t * 12 + math.sin(t * 6) * 3) for t in along(0, 1, 20)], 2.4)
    out.append(img)
    img = frame()  # and turn, and once more, together
    two_suns(img, 34, 14, 0)
    light(img, streak((62, 4), (2, 60), 7, 0.5), "light")
    light(img, streak((2, 4), (62, 60), 7, 0.5), "hook")
    out.append(img)
    img = frame()
    rays_out = spokes(C, 32, 20, 34, 12, 0, 5, every=0.35)
    light(img, rays_out & (COLS > C - 1), "light")
    light(img, rays_out & (COLS <= C - 1), "hook")
    steel_shield(img, 46, 32, 11, 0.8)
    hook(img, 12, 38, 150, True, 0.62)
    confetti(img, [(22, 12), (42, 10), (30, 52), (14, 20), (50, 54), (32, 30)])
    out.append(img)
    img = frame()
    far = spokes(C, 32, 27, 36, 12, 0, 3, every=0.3)
    light(img, far & (COLS > C - 1), "light", heart=1)
    light(img, far & (COLS <= C - 1), "hook", heart=1)
    thread(img, [(8 + t * 22, 46 + math.sin(t * 5) * 4) for t in along(0, 1, 16)], 1.6)
    picture(img, STAR_SMALL, letters("sblg", "light"), 42, 30)
    picture(img, STAR_SMALL, letters("sblg", "hook"), 23, 28)
    confetti(img, [(20, 20), (45, 17), (30, 58), (12, 30), (52, 60)], 1)
    out.append(img)
    img = frame()
    for x, y, size, kind in ((44, 24, 1, "light"), (56, 12, 1, "light"), (52, 50, 0, "light"), (20, 24, 1, "hook"), (8, 14, 1, "hook"), (12, 50, 0, "hook")):
        mote(img, x, y, size, kind)
    return out + [img]


# Ribbon Tempest ------------------------------------------------------------------------------------

W, H = 640, 240
FIELD = Rig(W, H)
EYE = 236  # where the storm stands


def sky() -> np.ndarray:
    return pixel.new(W, H)


def band(path: list[Point], widths: list[float]) -> np.ndarray:
    return FIELD.limb_mask(path, widths)


def far_mote(img: np.ndarray, x: float, y: float, size: int, kind: str) -> None:
    mote(img, x, y, size, kind)


def big_silk(img: np.ndarray, path: list[Point], wide: float, twists: float, phase: float = 0.0) -> None:
    """The ribbon at full length, with glitter on its folds."""
    n = len(path)
    runs: list[tuple[bool, list[Point], list[float]]] = []
    for i, spot in enumerate(path):
        t = i / (n - 1)
        turn = math.cos(math.pi * (twists * t + phase))
        w = max(1.6, wide * (0.3 + 0.7 * abs(turn)) * min(1.0, 0.2 + 8 * min(t, 1 - t)))
        if not runs or runs[-1][0] != (turn >= 0):
            runs.append((turn >= 0, [path[i - 1]] if i else [], [w] if i else []))
        runs[-1][1].append(spot)
        runs[-1][2].append(w)
    for pink in (False, True):
        for side, part, widths in runs:
            if side == pink:
                light(img, band(part, widths), "ribbon" if pink else "lilac", heart=2 if wide > 7 else 1)
    for i in range(4, n - 4, 9):
        x, y = path[i]
        pixel.put(img, round(x), round(y), "#ffffff")


def gale(img: np.ndarray, tail_x: float, head: float, y: float, wide: float, curl: float, up: bool) -> None:
    """Ellie's wind, one long line of it with a rolled head."""
    side = -1 if up else 1
    path = [(tail_x + (head - tail_x) * t, y + math.sin(t * math.pi * 2.6) * 4) for t in along(0, 1, 40)]
    widths = [1 + wide * swell(t * 0.62, 0.62) for t in along(0, 1, 40)]
    for t in along(0, 1, 40)[1:]:
        a = t * 1.6 * 2 * math.pi
        r = curl * (1 - t * 0.74)
        path.append((head - math.sin(a) * r, y + side * curl - side * math.cos(a) * r))
        widths.append(max(1.4, wide * (1 - t * 0.72)))
    light(img, band(path, widths), "wind")


def tempest(img: np.ndarray, turn: float, grow: float) -> None:
    """The storm itself: a line of wind and a ribbon climb it side by side, narrow on the ground and wide in the
    sky. Its far side is thin and dark, so that whoever stands inside can still be seen."""
    front = []
    for cloth, lag in ((False, 0.0), (True, math.pi)):
        turns, run, last = 3.4, [], None
        for t in along(0, 1, 400):
            a = turn + lag + t * turns * 2 * math.pi
            r = (30 + 88 * t ** 0.9) * grow
            here = math.sin(a) > -0.12
            if last is not None and here != last:
                front.append((last, cloth, run))
                run = run[-1:]
            run.append((EYE + math.sin(turn + t * 5) * 6 + math.cos(a) * r, 176 - t * 132 + math.sin(a) * r * 0.23))
            last = here
        front.append((last, cloth, run))
    for near, cloth, run in front:
        if not near and len(run) > 4:
            flat(img, band(run, [2.2] * len(run)), FX["lilac" if cloth else "wind"][1])
            flat(img, band(run, [1.0] * len(run)), FX["lilac" if cloth else "wind"][2])
    for near, cloth, run in sorted(front, key=lambda f: -f[2][0][1]):
        if near and len(run) > 4:
            size = 5 + (176 - run[0][1]) / 24
            if cloth:
                big_silk(img, run[::2], size + 1.5, 2, turn * 0.4)
            else:
                light(img, band(run[::2], [1.2 + size * swell(t, 0.55) for t in along(0, 1, len(run[::2]))]), "wind")


def far_leaf(img: np.ndarray, x: float, y: float, look: int) -> None:
    ramp = FX["leaf"]
    pixel.grid(img, round(x) - 2, round(y) - 1, LEAVES[look % 3], dict(zip("slb", (ramp[1], ramp[3], ramp[2]))))


def scatter(count: int, seed: int, x0: int, x1: int, y0: int, y1: int) -> list[Point]:
    rng = np.random.default_rng(seed)
    return [(float(rng.integers(x0, x1)), float(rng.integers(y0, y1))) for _ in range(count)]


def ribbon_tempest() -> list[np.ndarray]:
    """Ellie calls the wind and Tessa gives it something to wear."""
    out = []
    # 0: it starts over the party's heads.
    img = sky()
    gale(img, 470, 322, 66, 7, 10, True)
    gale(img, 520, 352, 44, 5, 8, False)
    big_silk(img, [(450 - 150 * t, 82 - math.sin(t * 5.2) * 15 - t * 14) for t in along(0, 1, 60)], 7, 5)
    critters.draw(img, "star", "up", 288, 68)
    for k, (x, y) in enumerate(scatter(7, 3, 300, 470, 30, 90)):
        far_leaf(img, x, y, k)
    out.append(img)
    # 1: and falls upon the other side.
    img = sky()
    gale(img, 430, 196, 60, 10, 15, True)
    gale(img, 336, 150, 108, 9, 14, False)
    gale(img, 350, 214, 150, 7, 11, True)
    big_silk(img, [(440 - 320 * t, 70 - math.sin(t * 8.4) * 18 + max(t - 0.25, 0) * 70) for t in along(0, 1, 90)], 10, 7)
    critters.draw(img, "star", "down", 112, 116)
    critters.draw(img, "kitten", "jump", 330, 66, True)
    for k, (x, y) in enumerate(scatter(10, 5, 130, 420, 36, 160)):
        far_leaf(img, x, y, k)
    confetti(img, scatter(16, 6, 130, 420, 30, 150))
    out.append(img)
    # 2: the storm stands up.
    img = sky()
    tempest(img, 0.6, 0.92)
    critters.draw(img, "kitten", "jump", 330, 96)
    critters.draw(img, "bear", "jump", 142, 124)
    critters.draw(img, "star", "up", 262, 40)
    for k, (x, y) in enumerate(scatter(9, 8, 120, 350, 30, 170)):
        far_leaf(img, x, y, k)
    confetti(img, scatter(26, 9, 116, 352, 26, 168))
    out.append(img)
    # 3: the peak.
    img = sky()
    tempest(img, 2.3, 1.08)
    critters.draw(img, "kitten", "jump", 124, 92, True)
    critters.draw(img, "bear", "cheer", 326, 122)
    critters.draw(img, "star", "down", 190, 36)
    critters.draw(img, "kitten", "crouch", 306, 58)
    for k, (x, y) in enumerate(scatter(8, 11, 104, 366, 26, 172)):
        far_leaf(img, x, y, k)
    confetti(img, scatter(34, 12, 100, 366, 22, 172), 1)
    for x, y, size in ((112, 60, 3), (352, 78, 3), (236, 24, 3), (146, 158, 2), (326, 160, 2), (270, 94, 2)):
        far_mote(img, x, y, size, "gold")
    out.append(img)
    # 4: it lets go.
    img = sky()
    for k, (y, r) in enumerate(((164, 52), (142, 74), (118, 96), (92, 118), (66, 134), (42, 146))):
        for a in (k * 53 % 50 - 20, k * 53 % 50 + 76, k * 53 % 50 + 150):
            path = [(EYE - 8 + math.cos(math.radians(a + 44 * t)) * r, y - 4 + math.sin(math.radians(a + 44 * t)) * r * 0.24) for t in along(0, 1, 24)]
            if max(x for x, _ in path) > 346 and y > 88:  # not into the party
                continue
            if k % 2:
                big_silk(img, path, 6, 1, 0.3)
            else:
                light(img, band(path, [1 + 4 * swell(t, 0.5) for t in along(0, 1, 24)]), "wind", heart=1)
    critters.draw(img, "kitten", "sit", 118, 132, True)
    critters.draw(img, "bear", "cheer", 326, 160)
    critters.draw(img, "star", "up", 160, 58)
    for k, (x, y) in enumerate(scatter(8, 14, 90, 380, 40, 178)):
        far_leaf(img, x, y, k)
    confetti(img, scatter(34, 15, 84, 384, 30, 178), 2)
    for x, y, size in ((104, 90, 2), (366, 96, 2), (300, 44, 2), (210, 70, 1), (256, 132, 1)):
        far_mote(img, x, y, size, "gold")
    out.append(img)
    # 5: and what is left comes down like the end of a parade.
    img = sky()
    for x0, y0, side in ((120, 96, 1), (196, 60, -1), (268, 86, 1), (330, 66, -1), (160, 140, -1), (300, 142, 1)):
        big_silk(img, [(x0 + side * 22 * t, y0 + t * 13 + math.sin(t * 6.4) * 3.4) for t in along(0, 1, 24)], 3.6, 2)
    for k, (x, y) in enumerate(scatter(6, 17, 90, 390, 70, 184)):
        far_leaf(img, x, y, k)
    confetti(img, scatter(24, 18, 84, 388, 60, 184))
    for x, y in ((118, 128), (326, 156), (160, 50)):  # where the critters were
        for k in range(6):
            a = k * math.pi / 3
            far_mote(img, x + math.cos(a) * 9, y - 6 + math.sin(a) * 9, 1, ("ribbon", "lilac", "gold")[k % 3])
    return out + [img]


EFFECTS = {"old_faithfuls": old_faithfuls, "dog_pile": dog_pile, "harbor_rivals": harbor_rivals, "ribbon_tempest": ribbon_tempest}


def main() -> None:
    for name, draw in EFFECTS.items():
        frames = draw()
        pixel.save(pixel.sheet([frames], len(frames)), f"effects/{name}.png")
        h, w = frames[0].shape[:2]
        if (w, h) != (S, S):  # says so to the game
            (pixel.ASSETS / f"effects/{name}.json").write_text(json.dumps({"frame": [w, h]}) + "\n")


if __name__ == "__main__":
    main()
