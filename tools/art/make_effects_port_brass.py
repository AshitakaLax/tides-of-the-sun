"""Effects of the abilities learned in Port Brass, and the Bellmetal Core waking.

Tessa's magic is a ribbon that runs from pink to lilac, with critters popping out of it. Corin's hooks
leave cold steel with a thread of his red sash. Ellie's wind is cyan, Caelen's light amber.
Several blows in one ability are several blows in its picture: two in Quick Flick, three in Twin-Hook Flurry.
"""

from __future__ import annotations

import math

import numpy as np

import critters
import pixel
import steady
from effects import (C, FEET, FX, RIG, S, arc, around, burst, disc, drop, flat, frame, lay, leaf, light, mote, petals, puff, ribbon, ring, shrink, spokes,
                     streak, swell, turned)
from make_effects_abilities import ROWS
from make_effects_status import HEART, WING, letters, picture
from make_effects_story import rays
from palette import RAMPS
from rig import Point

COLS = np.arange(S)[None, :]


# Silk ----------------------------------------------------------------------------------------------


def silk(img: np.ndarray, points: list[Point], wide: float, twists: float = 2, phase: float = 0.0, ends: bool = True, heart: int = 1) -> None:
    """Tessa's ribbon along `points`. It turns `twists` times: the pink side and the lilac side take turns,
    and between them the ribbon is seen edge on."""
    n = len(points)
    if n < 2:
        return
    runs: list[tuple[bool, list[Point], list[float]]] = []
    for i, spot in enumerate(points):
        t = i / (n - 1)
        turn = steady.cos(math.pi * (twists * t + phase))
        w = max(1.3, wide * (0.35 + 0.65 * abs(turn)))
        if ends:
            w = max(1.0, w * min(1.0, 0.25 + 6 * min(t, 1 - t)))
        pink = turn >= 0
        if not runs or runs[-1][0] != pink:
            runs.append((pink, [points[i - 1]] if i else [], [w] if i else []))
        runs[-1][1].append(spot)
        runs[-1][2].append(w)
    for pink in (False, True):  # the back of the cloth lies under its front
        for side, path, widths in runs:
            if side == pink:
                light(img, ribbon(path, widths), "ribbon" if pink else "lilac", heart=heart)


def along(a: float, b: float, count: int = 40) -> np.ndarray:
    return np.linspace(a, b, count)


def wave(x0: float, x1: float, y0: float, y1: float, high: float, waves: float, phase: float = 0.0) -> list[Point]:
    """A line from (x0, y0) to (x1, y1) that swings `waves` times."""
    return [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + steady.sin((t * waves + phase) * 2 * math.pi) * high) for t in along(0, 1)]


def loops(foot: float, height: float, turns: float, r0: float, r1: float, phase: float = 0.0, flat_by: float = 0.28) -> tuple[list[list[Point]], list[list[Point]]]:
    """A ribbon that climbs around somebody, as the pieces behind them and the pieces in front."""
    back, front, run, last = [], [], [], None
    for t in along(0, 1, 140):
        a = t * turns * 2 * math.pi + phase
        r = r0 + (r1 - r0) * t
        here = steady.sin(a) > -0.1
        if last is not None and here != last:
            (front if last else back).append(run)
            run = run[-1:]
        run.append((C + steady.cos(a) * r, foot - t * height + steady.sin(a) * r * flat_by))
        last = here
    (front if last else back).append(run)
    return back, front


def wrap(img: np.ndarray, foot: float, height: float, turns: float, r0: float, r1: float, phase: float, wide: float) -> None:
    """The climbing ribbon, thin and dark behind the body and broad in front of it."""
    back, front = loops(foot, height, turns, r0, r1, phase)
    for run in back:
        if len(run) > 2:
            flat(img, ribbon(run, [1.6] * len(run)), FX["lilac"][1])
    for k, run in enumerate(front):
        if len(run) > 2:
            silk(img, run, wide, 0.9, 0.55 if k % 2 else -0.45, ends=False)


def sparkle(img: np.ndarray, spots: list[tuple[float, float, int]], kinds: tuple[str, ...] = ("ribbon", "lilac", "gold")) -> None:
    for k, (x, y, size) in enumerate(spots):
        mote(img, x, y, size, kinds[k % len(kinds)])


def heart(img: np.ndarray, x: float, y: float, kind: str = "rose") -> None:
    picture(img, HEART, letters("sblg", kind), x, y)


BOW = """
.lll......lll.
lgbbb....bgbbb
lbbbbb..bbbbbs
lbbbsbllbsbbbs
.bbssbbbbssbs.
...ssbbbbss...
.bbbsbssbsbbs.
bbbs.bs.bsbbbs
bbs..b...s.bbs
bs..........bs
"""


def bow(img: np.ndarray, x: float, y: float) -> None:
    picture(img, BOW, letters("sblg", "ribbon"), x, y)


# Ellie, Champ, Sophie, Caelen ----------------------------------------------------------------------


def gust(img: np.ndarray, tail: float, head: float, y: float, wide: float, curl: float, up: bool, waver: float = 2.0, heart_: int = 2) -> None:
    """One line of wind from the right, whose head rolls up like a fern."""
    side = -1 if up else 1
    path = [(tail + (head - tail) * t, y + steady.sin(t * math.pi * 2) * waver) for t in along(0, 1, 24)]
    widths = [1 + wide * swell(t * 0.62, 0.62) for t in along(0, 1, 24)]
    for t in along(0, 1, 30)[1:]:
        a = t * 1.5 * 2 * math.pi
        r = curl * (1 - t * 0.72)
        path.append((head - steady.sin(a) * r, y + side * curl - side * steady.cos(a) * r))
        widths.append(max(1.2, wide * (1 - t * 0.75)))
    light(img, ribbon(path, widths), "wind", heart=heart_)


def whirl(img: np.ndarray, turn: float, grow: float, cx: float = C, broken: bool = False) -> None:
    """A small whirlwind: rings stacked from the feet to the crown, wide above and narrow below."""
    levels = ((54, 9), (45, 15), (34, 20), (22, 25), (10, 28))
    for k, (y, r) in enumerate(levels):
        r *= grow
        at = cx + steady.sin(turn + k * 0.9) * 2.4
        if broken:
            for a in (20 + k * 23 % 50, 118 + k * 17 % 40):
                light(img, arc(at, y, r, r * 0.3, a, a + 46, 2.6, 0.5), "wind", rim=False, heart=0)
            continue
        back = ring(at, y, r, r * 0.3, 1.4, 3, 0.7, turn * 0.2 + k * 0.3) & (ROWS < y)
        flat(img, back, FX["wind"][1])
    if broken:
        return
    for k, (y, r) in enumerate(levels):
        r *= grow
        start = 8 + (math.degrees(turn) + k * 40) % 50
        light(img, arc(cx + steady.sin(turn + k * 0.9) * 2.4, y, r, r * 0.3, start, start + 125, 4.6 if k else 3.4, 0.55), "wind")


def trade_wind() -> list[np.ndarray]:
    """The steady wind of the islands, all at once: three gusts roll in, close into a whirl and run on."""
    out = []
    for i in range(3):
        img = frame()
        for y, head, wide, curl, up in ((17, (46, 24, 10)[i], (3, 5, 6)[i], (3, 6, 8)[i], False), (52, (54, 36, 20)[i], (2, 4, 5)[i], (2, 5, 7)[i], True),
                                        (34, (60, 40, 16)[i], (2, 4, 5)[i], (2, 4, 5)[i], True)):
            gust(img, 66, head, y, wide, curl, up)
        for k, (x, y) in enumerate(((60, 26), (52, 42), (34, 26))[: i + 1]):
            leaf(img, x - i * 5, y - i, k)
        out.append(img)
    for i in range(2):
        img = frame()
        whirl(img, 0.4 + i * 1.7, 0.92 + i * 0.12)
        for k, (x, y) in enumerate(((9, 28), (52, 40), (44, 16), (14, 48)) if i == 0 else ((5, 18), (59, 30), (33, 3), (20, 57))):
            leaf(img, x, y, k)
        out.append(img)
    img = frame()
    whirl(img, 3.9, 1.12, C - 4, True)
    for k, (x, y) in enumerate(((3, 10), (57, 20), (22, 5), (8, 52))):
        leaf(img, x, y, k + 1)
    out.append(img)
    img = frame()
    for x0, x1, y, w in ((30, 2, 14, 2.4), (44, 14, 30, 2), (24, 0, 44, 2)):
        light(img, streak((x0, y), (x1, y - 1), w, 0.7), "wind", rim=False, heart=0)
    for k, (x, y) in enumerate(((10, 21), (38, 12), (26, 52))):
        leaf(img, x, y, k)
    return out + [img]


HOWLER = """
............nn..
..........wwn.w.
.........wwwrrw.
........wwwrrww.
...bbb.wwwwwww..
..bbbbbwewwwm...
.abbbbbbwwwm....
.aabbbbbbbb.....
.aaabbbbbb......
.aaabbbbb.......
.aaabbbbbb......
..tTTTTTTTt.....
.tTTTTTTTTTt....
..tTTTTTTTt.....
....tTTTt.......
.....tTt........
"""
NOTE = """
...ll...
...lbb..
...l.bb.
...l..b.
...l....
.lll....
llbb....
lbbb....
.bb.....
"""


def note(img: np.ndarray, x: float, y: float, kind: str = "wind") -> None:
    picture(img, NOTE, {"l": FX[kind][3], "b": FX[kind][2]}, x, y)


def howler(img: np.ndarray, x: float, y: float) -> None:
    """Champ with his head thrown back: white blaze, dark ear, teal bandana, nose to the sky."""
    ink = {"w": RAMPS["white"][3], "m": RAMPS["white"][1], "b": RAMPS["brindle"][2], "a": RAMPS["brindle"][1], "e": RAMPS["eye"][0], "n": RAMPS["eye"][0],
           "r": RAMPS["red"][1], "t": RAMPS["teal"][1], "T": RAMPS["teal"][2]}
    picture(img, HOWLER, ink, x, y)


def come_on_howl() -> list[np.ndarray]:
    """Come on, come ON: the howl opens in rings from the ground, catches the feet of a friend and lifts them."""
    out = []
    for i in range(8):
        img = frame()
        if i < 5:
            for k in range(4):  # rings of sound leave the muzzle and pass on, up and to the right
                r = 6 + (i - k) * 10
                if i - k >= 0 and r < 56:
                    sound = arc(12, 40, r, r, -78, 6, 3.4 - k * 0.2, 0.5)
                    light(img, sound, "wind", rim=r > 8, heart=1 if r < 40 else 0)
        if i >= 3:  # and become wind around the feet
            spin = i - 3
            r = (12, 18, 22, 25, 27)[spin]
            for k in range(3):
                if i < 7:
                    a = spin * 48 + k * 120
                    light(img, arc(C + 4, FEET - 1, r, r * 0.28, a, a + 84, 4 if i < 6 else 2, 0.7), "wind", rim=i < 6, heart=1 if i < 6 else 0)
            for k, (x, y0) in enumerate(((26, 52), (56, 50), (46, 56))):  # streaks that lift
                top = y0 - spin * 9
                if spin < 4 and k <= spin:
                    light(img, streak((x, top + 7), (x, top - 6), 2.4, 0.75), "wind", heart=1)
        if i < 6:
            howler(img, 9, 51 + (0, 1, 0, 1, 0, 2)[i])
        for k, (x, y) in enumerate(((24, 20), (42, 11), (55, 25))):
            if 2 + k <= i <= 5 + k and i < 7:
                note(img, x + (i - k) % 2, y - (i - 2 - k) * 3)
        if i == 7:
            for x, y, size in ((22, 14, 1), (46, 8, 0), (57, 20, 1), (12, 30, 0)):
                mote(img, x, y, size, "wind")
        out.append(img)
    return out


def crest(img: np.ndarray, x: float, y: float, r: float, tilt: float) -> None:
    """A round shield of red leather in brass, with Sophie's paw on it."""
    brass, red = RAMPS["brass"], RAMPS["redbrown"]
    whole = disc(x, y, r * 0.86, r)
    inner = shrink(shrink(whole))
    layer = RIG.tone(whole, brass, lit=1, dark=1)
    pixel.paint(layer, whole & ~pixel.shift(whole, 1, 1), brass[4])
    pixel.paint(layer, inner, red[2])
    pixel.paint(layer, inner & ~pixel.shift(inner, 2, 2), red[3])
    pixel.paint(layer, inner & ~pixel.shift(inner, -2, -2), red[1])
    paw = np.zeros((S, S), bool)
    for px, py, rx, ry in ((0, 3.4, 4.6, 3.6), (-5.6, -1.4, 1.9, 2.4), (-2.1, -5, 1.9, 2.5), (2.1, -5, 1.9, 2.5), (5.6, -1.4, 1.9, 2.4)):
        dx, dy = turned(px, py, tilt)
        paw |= disc(x + dx, y + dy, rx, ry)
    paw &= inner
    flat(layer, pixel.shift(paw, 1, 1) & inner & ~paw, red[0])
    flat(layer, paw, brass[3])
    flat(layer, paw & ~pixel.shift(paw, 1, 1), brass[4])
    for k in range(4):
        dx, dy = turned(0, -(r - 1.4), tilt + 45 + k * 90)
        pixel.put(layer, round(x + dx * 0.86 - 0.5), round(y + dy - 0.5), brass[1])
    lay(img, [layer])


def big_lean() -> list[np.ndarray]:
    """She comes and leans. Whatever was meant for a friend now has to get past Sophie."""
    out = []
    for i, (x, tilt) in enumerate(((-3, -34), (7, -12), (15, 18), (13, 8), (13, 10), (13, 10), (13, 10))):
        img = frame()
        r = (0, 13, 21, 25, 26, 27, 28)[i]
        if i:
            light(img, ring(C, FEET, r, r * 0.27, 2.6 if i < 5 else 1.6, 0 if i < 5 else 8, 1 if i < 5 else 0.55 - (i - 5) * 0.25, 0.1 * i), "light", rim=i < 6, heart=1 if i < 5 else 0)
        if i == 2:
            light(img, spokes(18, 40, 13, 23, 9, 10, 4, every=0.3) & (COLS > 14), "hit")
        if i < 5:
            crest(img, x, 41, 15, tilt)
        elif i == 5:
            edge = ring(13, 41, 13, 15, 2, 9, 0.6, 0.2)
            light(img, edge, "light", rim=False, heart=0)
        if i in (1, 2, 3, 4):
            puff(img, x - 6, FEET - 1 - (i > 2) * (i - 2) * 2, (3, 4.4, 3.6, 2.6)[i - 1])
            puff(img, x + 13, FEET - (i > 2) * (i - 2) * 2, (2.4, 4, 3.2, 2.2)[i - 1])
        for k, (hx, hy) in enumerate(((19, 20), (7, 17), (26, 8))):
            age = i - 3 - k * 0.5
            if 0 <= age < 3 and i < 7:
                if i < 6:
                    heart(img, hx, hy - age * 4)
                else:
                    mote(img, hx, hy - age * 4, 1, "rose")
        out.append(img)
    return out


def small_kite(img: np.ndarray, x: float, y: float, r: float, near: bool) -> None:
    """One of the little shields of light that circle a friend."""
    shape = pixel.poly(S, S, [(x - r * 0.72, y - r * 0.8), (x, y - r), (x + r * 0.72, y - r * 0.8), (x + r * 0.62, y + r * 0.2), (x, y + r), (x - r * 0.62, y + r * 0.2)])
    if near:
        light(img, shape, "light", heart=1)
        flat(img, disc(x, y - r * 0.15, r * 0.34), FX["light"][4])
        flat(img, shape & ~pixel.shift(shape, 1, 0) & (ROWS < y), FX["light"][4])
    else:
        flat(img, shape, FX["light"][1])
        flat(img, shrink(shape), FX["light"][2])


def ward_of_light() -> list[np.ndarray]:
    """Eight little sun shields rise from a dial on the ground and circle whoever stands in it."""
    out = []
    for i in range(8):
        img = frame()
        if i < 6:
            r = (12, 22, 25, 25, 25, 26)[i]
            dial = ring(C, FEET, r, r * 0.27, 2.4 if i < 4 else 1.4, 0 if i < 4 else 12, 1 if i < 4 else 0.6, i * 0.2)
            light(img, dial, "light", rim=i < 5, heart=1 if i < 4 else 0)
            if i in (1, 2, 3):
                light(img, spokes(C, FEET, 6, r - 3, 8, 22.5 + i * 12, 2.2, 0.27), "light", rim=False, heart=0)
        y0, size, wide = ((56, 0, 0), (52, 3.4, 20), (43, 5.6, 25), (40, 7, 26), (39, 7, 26), (38, 7, 26), (36, 5, 30), (34, 0, 33))[i]
        spots = []
        for k in range(8):
            a = math.radians(k * 45 + i * 17)
            spots.append((steady.sin(a), C + steady.cos(a) * wide, y0 + steady.sin(a) * 8))
        for near, x, y in sorted(spots):
            if size and i < 6:
                small_kite(img, x, y, size * (1.0 + near * 0.22), near > -0.35)
            elif i == 6:
                mote(img, x, y, 2 if near > 0 else 1, "light")
            elif i == 7:
                mote(img, x, y - 4, 1 if near > 0.2 else 0, "light")
        if i in (3, 4):  # the sun above
            light(img, burst(C, 5, 5.4 - (i == 4), 2.6, 8, i * 20), "light", heart=1)
        out.append(img)
    return out


def sun_blade() -> list[np.ndarray]:
    """The sword drinks the morning, and then there is a second sunrise, sideways."""
    out = []
    img = frame()
    light(img, streak((40, 24), (60, 2), 4, 0.6), "light", heart=2)
    mote(img, 58, 5, 3, "light")
    for x, y in ((46, 4), (62, 18), (52, 22)):
        mote(img, x, y, 1, "light")
    out.append(img)
    img = frame()
    light(img, arc(46, 30, 34, 31, 278, 192, 10, 0.75, -18), "light")
    mote(img, 13, 28, 2, "light")
    out.append(img)
    img = frame()
    sun = disc(30, 32, 15)
    light(img, spokes(30, 32, 17, 30, 12, 0, 5, every=0.4), "light", heart=1)
    light(img, sun, "light", heart=0)
    flat(img, shrink(shrink(sun)), FX["light"][3])
    light(img, arc(46, 32, 36, 33, 282, 96, 12, 0.55, -18), "light")
    out.append(img)
    img = frame()
    light(img, spokes(30, 32, 18, 34, 12, 15, 5, every=0.35), "light", heart=2)
    light(img, disc(30, 32, 13), "light", heart=0)
    flat(img, disc(30, 32, 10.5), FX["light"][3])
    light(img, streak((62, 2), (0, 62), 9, 0.5), "light")
    out.append(img)
    img = frame()
    light(img, spokes(30, 32, 24, 36, 12, 0, 3.6, every=0.3), "light", heart=1)
    light(img, streak((58, 2), (2, 54), 4.6, 0.5), "light")
    light(img, streak((62, 12), (8, 62), 4.6, 0.5), "light")
    out.append(img)
    img = frame()
    light(img, streak((50, 6), (28, 24), 2.4, 0.5), "light", heart=1)
    light(img, streak((30, 44), (10, 60), 2.4, 0.5), "light", heart=1)
    for x, y, size in ((8, 14, 2), (52, 50, 2), (20, 6, 1), (4, 40, 1), (60, 30, 1), (38, 58, 1), (32, 34, 1)):
        mote(img, x, y, size, "light")
    out.append(img)
    img = frame()
    for x, y, size in ((6, 10, 1), (55, 54, 1), (20, 2, 0), (60, 26, 0), (38, 60, 0), (30, 30, 0)):
        mote(img, x, y, size, "light")
    return out + [img]


# Tessa ---------------------------------------------------------------------------------------------


def flick(img: np.ndarray, tip: Point, start: Point, bend: float, wide: float, twists: float, phase: float) -> None:
    """The ribbon thrown from the right, with a wave that dies toward its tip."""
    dx, dy = tip[0] - start[0], tip[1] - start[1]
    n = math.hypot(dx, dy)
    path = []
    for t in along(0, 1):
        off = steady.sin(t * math.pi * 2.2 + phase) * bend * (1 - t * 0.55) * min(1, t * 5)
        path.append((start[0] + dx * t - dy / n * off, start[1] + dy * t + dx / n * off))
    silk(img, path, wide, twists, phase * 0.3)


def crack(img: np.ndarray, x: float, y: float, r: float, turn: float) -> None:
    """Where the tip of a ribbon snaps."""
    star = burst(x, y, r, r * 0.42, 5, turn)
    light(img, star, "ribbon", heart=1)
    flat(img, burst(x, y, r * 0.6, r * 0.28, 5, turn), "#ffffff")


def quick_flick() -> list[np.ndarray]:
    """Snap, snap. The second one lands before the first has been noticed."""
    out = []
    img = frame()
    flick(img, (40, 18), (66, 30), 5, 4.6, 2, 0)
    out.append(img)
    img = frame()
    flick(img, (24, 21), (66, 26), 4, 5, 3, 0.6)
    crack(img, 23, 21, 15, -100)
    out.append(img)
    img = frame()
    flick(img, (44, 46), (66, 34), -6, 4.6, 2, 0)
    light(img, spokes(23, 21, 9, 17, 5, -100, 4), "ribbon", heart=1)
    sparkle(img, [(10, 12, 2), (34, 9, 1)])
    out.append(img)
    img = frame()
    flick(img, (34, 43), (66, 36), -4, 5, 3, 0.6)
    crack(img, 33, 43, 17, -80)
    sparkle(img, [(8, 8, 1), (38, 4, 1), (16, 30, 1)])
    out.append(img)
    img = frame()
    light(img, spokes(33, 43, 11, 20, 5, -80, 4), "ribbon", heart=1)
    silk(img, [(52 + steady.cos(a) * (9 - a * 0.7), 24 + steady.sin(a) * (9 - a * 0.7)) for a in along(-1.4, 6.6)], 3.6, 3)
    sparkle(img, [(18, 52, 2), (50, 55, 1), (14, 34, 1), (46, 40, 1)])
    out.append(img)
    img = frame()
    sparkle(img, [(58, 14, 1), (15, 57, 1), (52, 59, 0), (9, 32, 0), (44, 33, 1)])
    return out + [img]


def poof(img: np.ndarray, x: float, y: float, r: float, turn: float = 0) -> None:
    """A critter comes or goes in a small round burst of pastel dots."""
    for k, (px, py) in enumerate(around(8, r, turn, 1, x, y)):
        kind = ("ribbon", "lilac", "gold")[k % 3]
        if r < 9:
            light(img, disc(px, py, 2.1), kind, heart=1)
        else:
            mote(img, px, py, 1, kind)


def halo(img: np.ndarray, i: int, wide: float = 5) -> None:
    """The loop of ribbon on the ground that critters hop out of."""
    r = 26
    start = -70 + i * 34
    long = min(330, 120 + i * 80)
    points = [(C + steady.cos(math.radians(start + long * t)) * r, FEET - 2 + steady.sin(math.radians(start + long * t)) * r * 0.28) for t in along(0, 1, 60)]
    far, near, run, last = [], [], [], None
    for p in points:
        here = p[1] > FEET - 3
        if last is not None and here != last:
            (near if last else far).append(run)
            run = run[-1:]
        run.append(p)
        last = here
    (near if last else far).append(run)
    for part in far:
        if len(part) > 2:
            flat(img, ribbon(part, [1.8] * len(part)), FX["lilac"][1])
    for part in near:
        if len(part) > 2:
            silk(img, part, wide, 1.6, i * 0.25, ends=False)


def ribbon_call_kittens() -> list[np.ndarray]:
    """Critters, look adorable and be useful! They hop out left and right, and somebody feels better."""
    out = []
    img = frame()
    silk(img, wave(62, 20, 6, 48, 5, 1.2), 4.4, 3)
    sparkle(img, [(20, 52, 2), (50, 14, 1)])
    out.append(img)
    img = frame()
    halo(img, 1)
    poof(img, 10, 48, 6)
    sparkle(img, [(44, 30, 1), (50, 48, 2)])
    out.append(img)
    img = frame()
    halo(img, 2)
    poof(img, 10, 46, 11, 20)
    critters.draw(img, "kitten", "crouch", 10, 57)
    poof(img, 48, 50, 6)
    out.append(img)
    img = frame()
    halo(img, 3)
    poof(img, 48, 49, 11, 20)
    critters.draw(img, "kitten", "jump", 10, 49)
    critters.draw(img, "kitten", "crouch", 48, 59, True)
    heart(img, 12, 22)
    out.append(img)
    img = frame()
    halo(img, 4)
    critters.draw(img, "kitten", "sit", 10, 57)
    critters.draw(img, "kitten", "jump", 48, 54, True)
    heart(img, 11, 18)
    heart(img, 53, 21)
    sparkle(img, [(24, 8, 1), (42, 6, 1)])
    out.append(img)
    img = frame()
    halo(img, 5)
    critters.draw(img, "kitten", "jump", 10, 50)
    critters.draw(img, "kitten", "sit", 48, 59, True)
    heart(img, 14, 12)
    heart(img, 51, 15)
    heart(img, 32, 5)
    out.append(img)
    img = frame()
    poof(img, 10, 46, 8, 10)
    poof(img, 48, 50, 8, 30)
    heart(img, 16, 7)
    heart(img, 49, 9)
    silk(img, wave(12, 30, 56, 52, 2, 1), 2.6, 1)
    silk(img, wave(38, 54, 57, 50, 2, 1), 2.6, 1)
    out.append(img)
    img = frame()
    sparkle(img, [(16, 4, 1), (49, 6, 1), (32, 12, 0), (6, 40, 1), (58, 42, 0), (28, 54, 0)])
    return out + [img]


BIG_STAR = """
......l......
.....lgl.....
.....lgb.....
....lggbb....
llllgggbbbbbs
.lgggggbbbbs.
..lgggbbbbs..
...lggbbbs...
..lgggbbbbs..
..lggbsbbbs..
.lgbs...sbbs.
.lss.....sss.
"""


def ribbon_call_teacup_bear() -> list[np.ndarray]:
    """The bear hugs its star, then gives it away: up it goes, and strength comes down like confetti."""
    out = []
    ink = letters("sblg", "gold")
    img = frame()
    silk(img, wave(62, 14, 10, 50, 5, 1.2), 4.4, 3)
    sparkle(img, [(14, 52, 2), (48, 18, 1)])
    out.append(img)
    img = frame()
    halo(img, 1)
    poof(img, 11, 47, 6)
    out.append(img)
    img = frame()
    halo(img, 2)
    poof(img, 11, 46, 11, 20)
    critters.draw(img, "bear", "sit", 11, 57)
    out.append(img)
    img = frame()
    halo(img, 3)
    critters.draw(img, "bear", "cheer", 11, 48)
    picture(img, BIG_STAR, ink, 14, 16)
    light(img, streak((12, 32), (13, 24), 2.4, 0.7), "gold", heart=1)
    out.append(img)
    img = frame()
    halo(img, 4)
    critters.draw(img, "bear", "cheer", 11, 57)
    light(img, spokes(C, 6, 9, 17, 8, 22.5, 3) & (ROWS < 14), "gold", heart=1)
    picture(img, BIG_STAR, ink, C, 6)
    out.append(img)
    img = frame()
    halo(img, 5)
    critters.draw(img, "bear", "cheer", 11, 51)
    light(img, spokes(C, 6, 13, 24, 9, 0, 2.6) & ((np.abs(COLS - C) > 11) | (ROWS < 6)), "gold", rim=False, heart=1)
    arrows(img, ((25, 40), (40, 34), (55, 40)))
    out.append(img)
    img = frame()
    poof(img, 11, 46, 8, 10)
    silk(img, wave(38, 56, 57, 50, 2, 1), 2.6, 1)
    arrows(img, ((25, 28), (40, 22), (55, 28)))
    sparkle(img, [(16, 12, 1), (48, 8, 1), (32, 4, 1)], ("gold", "ribbon"))
    out.append(img)
    img = frame()
    sparkle(img, [(25, 14, 1), (40, 8, 1), (55, 14, 1), (8, 38, 1), (30, 52, 0), (52, 50, 0)], ("gold", "ribbon", "lilac"))
    return out + [img]


def arrows(img: np.ndarray, spots: tuple[Point, ...]) -> None:
    """Small gold arrows for strength that grows."""
    for x, y in spots:
        shape = pixel.poly(S, S, [(x, y - 6), (x + 5, y), (x + 2, y), (x + 2, y + 6), (x - 2, y + 6), (x - 2, y), (x - 5, y)])
        light(img, shape, "gold", heart=1)


def ribbon_snare() -> list[np.ndarray]:
    """Once around, twice around, three times, and a bow. It is a very good bow."""
    out = []
    img = frame()
    silk(img, wave(66, 22, 18, 50, 6, 1.1), 5, 3)
    out.append(img)
    for turns, height, r in ((1.0, 6, 24), (2.0, 18, 22), (3.0, 28, 20)):
        img = frame()
        i = len(out)
        wrap(img, 54, height, turns, r, r - 2, 0.6, 5)
        silk(img, wave(66, 48, 10 + i * 6, 52 - height, 3, 0.8), 4, 2)
        sparkle(img, [(10, 20 - i * 3, 1), (52, 60 - i, 1)])
        out.append(img)
    img = frame()  # pull
    wrap(img, 52, 24, 3.0, 17, 15, 0.6, 5.4)
    for x, side in ((6, 1), (58, -1)):
        for y in (32, 44):
            light(img, streak((x, y), (x + side * 9, y), 2.4, 0.7), "ribbon", heart=1)
    out.append(img)
    img = frame()
    wrap(img, 52, 24, 3.0, 17, 15, 0.6, 5.4)
    bow(img, 32, 37)
    sparkle(img, [(12, 22, 2), (52, 24, 2), (32, 18, 1), (54, 52, 1), (9, 46, 1)])
    out.append(img)
    img = frame()
    bow(img, 32, 37)
    for x0, x1, y0, y1 in ((14, 22, 30, 36), (43, 52, 47, 41), (16, 24, 52, 48)):
        silk(img, wave(x0, x1, y0, y1, 1, 0.5), 3, 1)
    sparkle(img, [(10, 18, 1), (54, 20, 1), (50, 56, 1), (32, 24, 0)])
    out.append(img)
    img = frame()
    sparkle(img, [(26, 33, 1), (39, 36, 1), (32, 45, 0), (12, 50, 0), (54, 28, 0)])
    return out + [img]


def canopy_vault() -> list[np.ndarray]:
    """For the map, with Tessa's feet at y = 40. The boots flap once, the ribbon catches something high, and she is gone."""
    out = []
    ink = {"s": FX["gold"][2], "b": FX["gold"][3], "g": FX["gold"][4], "l": "#ffffff"}
    feet = 40
    for i in range(7):
        img = frame()
        if i < 6:
            r = (6, 10, 14, 18, 21, 23)[i]
            light(img, ring(C, feet, r, r * 0.3, 2 if i < 4 else 1.2, 0 if i < 3 else 8, 1 if i < 3 else 0.6 - (i - 3) * 0.14, i * 0.2), "wind", rim=i < 5, heart=1 if i < 4 else 0)
        if i < 4:  # the wings of her boots, larger than life
            up = (0, -5, 2, -8)[i]
            wing = pixel.new(11, 10)
            pixel.grid(wing, 0, 0, WING, ink)
            for part, x in ((wing, 9), (pixel.flip(wing), 44)):
                whole = pixel.new(S, S)
                pixel.over(whole, part, x, 28 + up)
                lay(img, [whole])
        if 1 <= i <= 5:  # the ribbon goes ahead of her
            t0, t1 = (0, 0, 0, 0.25, 0.55, 0.8)[i], (0, 0.4, 0.75, 1, 1, 1)[i]
            path = []
            for t in along(t0, t1):
                if t < 0.68:
                    path.append((24 + t * 34, 38 - (t / 0.68) ** 0.8 * 28 + steady.sin(t * 14) * 1.8))
                else:  # once around whatever it caught
                    a = (t - 0.68) / 0.32 * 5.6
                    path.append((53 - steady.cos(a) * 6, 10 - steady.sin(a) * 6))
            silk(img, path, 4.4 if i < 5 else 3, 3 * (t1 - t0) + 0.4, i * 0.3)
        if 2 <= i <= 5:
            for k, x in enumerate((24, 40)):
                puff(img, x + (k * 2 - 1) * (i - 2) * 4, feet - (i - 2), 3.6 - (i - 2) * 0.5)
        if i in (3, 4):
            mote(img, 53, 10, 3 if i == 3 else 2, "gold")
        if i >= 3:
            sparkle(img, [(28, 22 - i, 1), (42, 12 + i, 1), (50, 20 + i, i < 6)])
        out.append(img)
    return out


# Corin ---------------------------------------------------------------------------------------------


def hook(img: np.ndarray, x: float, y: float, turn: float, flip: bool = False, long: float = 1.0) -> None:
    """One of his hook-backed blades, plain steel with a brass guard. `turn` 0 points to the left."""
    side = -1 if flip else 1

    def at(px: float, py: float) -> Point:
        dx, dy = turned(-px * long, py * side * long, turn)
        return x + dx, y + dy

    steel = [RAMPS["steel"][0], RAMPS["steel"][1], RAMPS["steel"][2], RAMPS["steel"][3]]
    blade = pixel.poly(S, S, [at(1, 2.4), at(1, -1.8), at(9, -2.8), at(16, -5.4), at(21, -10), at(24.4, -14), at(23.4, -7), at(19, -0.6), at(12, 2.6)])
    barb = pixel.poly(S, S, [at(11, 1.6), at(16, 0.4), at(18, 4), at(16.4, 8.4), at(12.4, 9.4), at(15, 6), at(14, 3.6)])
    layer = RIG.tone(blade | barb, steel, lit=1, dark=1)
    edge = pixel.poly(S, S, [at(3, 2.4), at(12, 2.6), at(19, -0.6), at(23.4, -7), at(18.4, -2), at(12, 1.2), at(3, 1)])
    pixel.paint(layer, edge & blade, "#ffffff")
    grip = RIG.limb([at(-1, 0), at(-7, 1.4)], [2.8, 2.8], "leather")
    guard = RIG.limb([at(0.4, -4), at(1.4, 0), at(-1, 4.6), at(-5, 5.4)], [2.2, 2.6, 2, 1.8], "brass")
    lay(img, [grip, RIG.layer(layer), guard])


def thread(img: np.ndarray, points: list[Point], wide: float = 2.4) -> None:
    """The end of his red sash, always a moment late."""
    mask = ribbon(points, [wide * (0.5 + 0.5 * steady.sin(t * math.pi)) + 0.6 for t in along(0, 1, len(points))])
    red = RAMPS["red"]
    flat(img, pixel.grow(mask) & ~mask, red[1])
    flat(img, mask, red[2])
    flat(img, mask & ~pixel.shift(mask, 0, 1), red[3])


def hollow(img: np.ndarray, mask: np.ndarray) -> None:
    """Only the edge of a blow: the one that was never meant."""
    flat(img, mask & ~shrink(mask), FX["hook"][3])
    flat(img, pixel.grow(mask) & ~mask, FX["hook"][1])


def hook_feint() -> list[np.ndarray]:
    """You looked at the left hand. Everyone does."""
    out = []
    img = frame()
    hollow(img, arc(48, 30, 30, 28, 300, 236, 7, 0.7, -10))
    hook(img, 41, 13, -20)
    out.append(img)
    img = frame()
    hollow(img, arc(48, 30, 32, 28, 300, 150, 9, 0.6, -10) & ring(48, 30, 60, 60, 58, 14, 0.7, 0.2))
    out.append(img)
    img = frame()
    hollow(img, arc(48, 30, 32, 28, 230, 130, 7, 0.6, -10) & ring(48, 30, 60, 60, 58, 14, 0.45, 0.3))
    hook(img, 20, 52, 118, True)
    out.append(img)
    img = frame()
    light(img, burst(32, 34, 24, 9, 9, -60, 1, 0.35), "hit")
    light(img, arc(24, 26, 28, 28, 160, -40, 11, 0.6, 14), "hook")
    thread(img, [(14 + t * 34, 54 - steady.sin(t * 2.4) * 16 - t * 10) for t in along(0, 1, 20)])
    out.append(img)
    img = frame()
    light(img, arc(24, 25, 31, 31, 110, -40, 6, 0.6, 14), "hook", heart=1)
    light(img, spokes(32, 34, 14, 26, 9, -60, 3.4, every=0.4), "hit", heart=1)
    thread(img, [(24 + t * 32, 56 - steady.sin(t * 2.6) * 12 - t * 8) for t in along(0, 1, 20)], 1.8)
    out.append(img)
    for i in range(3):  # the marked one is easier to hit now
        img = frame()
        r = (22, 17, 17)[i]
        aim = ring(C, 34, r, r, 2.2 if i < 2 else 1.2, 4, 0.68 if i < 2 else 0.3, (0.16, 0.035, 0.035)[i])
        for k in range(4):
            a = math.radians(45 + k * 90) if i == 0 else math.radians(k * 90)
            aim |= streak((C + steady.cos(a) * (r + 4), 34 + steady.sin(a) * (r + 4)), (C + steady.cos(a) * (r - 5), 34 + steady.sin(a) * (r - 5)), 2.6, 0.5) if i < 2 else np.zeros((S, S), bool)
        red = RAMPS["red"]
        if i < 2:
            flat(img, pixel.grow(aim) & ~aim, red[0])
        flat(img, aim, red[2] if i else red[3])
        out.append(img)
    return out


def runner(x: float, y: float) -> np.ndarray:
    """Corin from the side in one long step to the left: wild hair, open coat, boots."""
    body = disc(x - 3.4, y - 15.6, 4.8, 5.2)
    body |= pixel.poly(S, S, [(x - 7, y - 19), (x - 6, y - 23), (x - 3, y - 21), (x, y - 24), (x + 1, y - 20.6), (x + 5.4, y - 20), (x + 2.6, y - 16), (x + 4.6, y - 12.6), (x, y - 13)])
    body |= ribbon([(x - 2, y - 10), (x - 0.6, y - 4), (x, y + 1)], [7.4, 7.4, 6.4])
    body |= pixel.poly(S, S, [(x + 1, y - 9), (x + 6, y - 2), (x + 13, y + 2), (x + 10.6, y + 4.4), (x + 13.6, y + 8), (x + 7, y + 7.4), (x + 4, y + 9), (x - 1, y + 3)])
    body |= ribbon([(x - 1, y + 1), (x - 7, y + 8), (x - 9, y + 18)], [5.4, 4.6, 4.2]) | ribbon([(x - 8.6, y + 20.4), (x - 13, y + 21)], [4, 3])
    body |= ribbon([(x + 1, y + 1), (x + 4, y + 10), (x + 10, y + 17)], [5.4, 4.6, 4]) | ribbon([(x + 10.6, y + 18), (x + 8, y + 21)], [4, 3])
    body |= ribbon([(x - 3, y - 9), (x - 8.6, y - 5), (x - 13, y - 8)], [3.4, 3.2, 3])
    return body


def shade_of(img: np.ndarray, x: float, y: float, keep: float, bright: bool) -> None:
    """Where he was a moment ago, or where he might be next: the outline of a running boy in a coat."""
    body = runner(x, y)
    line = body & ~shrink(body)
    if keep < 1:
        line &= (ROWS + COLS) % 8 < 8 * keep
    else:
        flat(img, pixel.grow(body) & ~body, FX["wind"][1])
    flat(img, line, FX["wind"][3 if bright else 2])


def harbor_step() -> list[np.ndarray]:
    """On a wet dock you learn to be somewhere else. Two, three, four of him, and none of them stands still."""
    out = []
    steps = ((0, 0), (9, 1), (16, 1), (18, 1), (15, 0.62), (0, 0), (0, 0))
    for i, (away, keep) in enumerate(steps):
        img = frame()
        r = (10, 16, 21, 24, 26, 27, 28)[i]
        light(img, ring(C, FEET, r, r * 0.27, 2 if i < 4 else 1.2, 0 if i < 3 else 9, 1 if i < 3 else 0.6 - (i - 3) * 0.13, i * 0.15), "wind", rim=i < 5, heart=1 if i < 4 else 0)
        if keep:
            for side in (-1, 1):
                if i == 1 and side > 0:
                    continue
                shade_of(img, C + side * away, 33, keep, i in (2, 3) and (side < 0) == (i == 2))
        for k in range(2):  # low sweeps that cross in front of the boots
            if 1 <= i <= 4:
                a, b = ((150, 40), (30, 140))[(i + k) % 2]
                light(img, arc(C, FEET - 5 + k * 5, 24 + k * 3, 6, a, b, 3.4, 0.7), "wind", heart=1)
        if i > 4:  # and one breath of wind where they all were
            for x0, x1, y in ((4, 22, 24), (42, 60, 30), (8, 20, 42)):
                light(img, streak((x1 - (i - 5) * 6, y), (x0, y), 2, 0.6), "wind", rim=False, heart=0)
        for k, (x, y) in enumerate(((8, 52), (55, 50), (20, 58), (45, 58))):  # it splashes a little
            if 1 <= i - k * 0.5 <= 4:
                drop(img, x + (x - C) * 0.06 * i, y - (3, 7, 8, 5, 0, 0, 0)[i], 2 + k % 2)
        out.append(img)
    return out


def twin_hook_flurry() -> list[np.ndarray]:
    """Left hand, right hand, both."""
    out = []
    img = frame()
    hook(img, 55, 13, -24)
    hook(img, 55, 51, 24, True)
    out.append(img)
    img = frame()
    light(img, burst(26, 26, 15, 6, 7, 10, 1, 0.3), "hit")
    light(img, arc(48, 30, 33, 30, 290, 176, 9, 0.65, -14), "hook")
    hook(img, 27, 46, -80)
    out.append(img)
    img = frame()
    light(img, spokes(26, 26, 10, 18, 7, 10, 3), "hit", heart=1)
    light(img, burst(36, 40, 15, 6, 7, 40, 1, 0.3), "hit")
    light(img, arc(48, 34, 33, 30, 70, 184, 9, 0.65, 14), "hook")
    hook(img, 28, 17, 80, True)
    thread(img, [(60 - t * 22, 22 + steady.sin(t * 5) * 4) for t in along(0, 1, 16)], 1.8)
    out.append(img)
    img = frame()
    light(img, burst(31, 32, 32, 11, 10, 18, 1, 0.35), "hit")
    light(img, streak((61, 3), (3, 60), 7, 0.55), "hook")
    light(img, streak((61, 61), (3, 4), 7, 0.55), "hook")
    out.append(img)
    img = frame()
    light(img, spokes(31, 32, 17, 31, 10, 0, 4, every=0.35), "hit", heart=1)
    light(img, streak((52, 10), (10, 54), 3.4, 0.55), "hook")
    light(img, streak((52, 54), (10, 10), 3.4, 0.55), "hook")
    thread(img, [(62 - t * 34, 40 + steady.sin(t * 6) * 5 + t * 8) for t in along(0, 1, 20)], 2)
    out.append(img)
    img = frame()
    for a, b in (((16, 48), (6, 58)), ((16, 16), (6, 6)), ((48, 16), (57, 7)), ((48, 48), (57, 57))):
        light(img, streak(a, b, 2, 0.5), "hook", rim=False, heart=0)
    thread(img, [(60 - t * 24, 48 + steady.sin(t * 5) * 3 + t * 6) for t in along(0, 1, 16)], 1.4)
    mote(img, 31, 32, 2, "hit")
    out.append(img)
    img = frame()
    for x, y, size in ((8, 56, 1), (56, 8, 1), (6, 8, 0), (57, 56, 0), (30, 36, 0)):
        mote(img, x, y, size, "hit")
    return out + [img]


def eddy(img: np.ndarray, r: float, turn: float, arms: int, wide: float, heart_: int = 1) -> None:
    """Water that turns inward on the ground."""
    for k in range(arms):
        path = []
        for t in along(0, 1, 30):
            a = math.radians(turn + 360 * k / arms) + t * 3.4
            q = r * (1 - t * 0.86)
            path.append((C + steady.cos(a) * q, FEET + steady.sin(a) * q * 0.28))
        light(img, ribbon(path, [wide * swell(t, 0.35) + 0.8 for t in along(0, 1, 30)]), "water", heart=heart_)


def water_hook(img: np.ndarray, side: int, rise: float, close: float) -> None:
    """A crook of water, up from the pool and over, with its point toward the ankles. `close` 1 is shut."""
    foot, bend = 23 - close * 3, min(rise * 0.4, 8.0)
    top = FEET - rise + bend
    path = [(foot + 2.4 * steady.sin(t * math.pi), FEET + 1 - t * (FEET + 1 - top)) for t in along(0, 1, 14)]
    path += [(foot - bend + steady.cos(a) * bend, top - steady.sin(a) * bend) for a in along(0, math.pi, 14)[1:]]
    path += [(foot - bend * 2 - t * close * 4, top + t * (rise * 0.34 + close * 4)) for t in along(0, 1, 8)[1:]]
    n = len(path)
    light(img, ribbon([(C + side * x, y) for x, y in path], [6.6 - 5.6 * (k / (n - 1)) ** 1.5 for k in range(n)]), "water")


def undertow() -> list[np.ndarray]:
    """The harbor has hands. They take hold low down, and they pull."""
    out = []
    img = frame()
    light(img, ring(C, FEET, 12, 3.4, 2), "water", heart=1)
    for x, y in ((22, 48), (42, 47)):
        drop(img, x, y, 2)
    out.append(img)
    img = frame()
    light(img, ring(C, FEET, 25, 7, 2), "water", heart=0)
    eddy(img, 21, 0, 3, 3)
    for side in (-1, 1):
        water_hook(img, side, 15, 0)
    out.append(img)
    img = frame()
    light(img, ring(C, FEET, 29, 8, 2), "water", heart=0)
    eddy(img, 24, 50, 3, 3)
    for side in (-1, 1):
        water_hook(img, side, 33, 0)
    for x, y, size in ((6, 24, 3), (58, 22, 3), (12, 14, 2), (51, 12, 2)):
        drop(img, x, y, size)
    out.append(img)
    img = frame()  # shut
    light(img, ring(C, FEET, 29, 8, 2), "water", heart=0)
    light(img, burst(C, 48, 27, 11, 11, -90, 0.8, 0.35) & (ROWS < FEET + 3), "water")
    for side in (-1, 1):
        water_hook(img, side, 27, 1)
    for x, y, size in ((14, 24, 4), (50, 24, 4), (32, 17, 3), (4, 38, 2), (60, 38, 2)):
        drop(img, x, y, size)
    out.append(img)
    img = frame()  # and down
    eddy(img, 28, 110, 4, 5, 2)
    for x, y0 in ((14, 34), (32, 38), (50, 34)):
        for dy, w in ((0, 5), (8, 4)):
            light(img, ribbon([(x - 5, y0 + dy - 4), (x, y0 + dy), (x + 5, y0 + dy - 4)], [w * 0.5, w * 0.8, w * 0.5]), "water", heart=1)
    out.append(img)
    img = frame()
    eddy(img, 25, 170, 3, 4)
    light(img, ring(C, FEET, 30, 8, 1.4, 9, 0.6), "water", rim=False, heart=0)
    for x, y, size in ((12, 42, 2), (52, 40, 3), (32, 46, 2)):
        drop(img, x, y, size)
    out.append(img)
    img = frame()
    light(img, ring(C, FEET, 27, 7, 1.4, 8, 0.5, 0.2), "water", rim=False, heart=0)
    light(img, ring(C, FEET, 13, 3.4, 1.2, 5, 0.6, 0.2), "water", rim=False, heart=0)
    drop(img, 40, 50, 2)
    out.append(img)
    img = frame()
    light(img, ring(C, FEET, 29, 7.6, 1, 9, 0.24, 0.5), "water", rim=False, heart=0)
    return out + [img]


def harbor_shortcut() -> list[np.ndarray]:
    """For the map, centered on the hidden way. Three knocks, then a line of brass light finds the door."""
    out = []
    left, right, top, low = 19, 45, 12, 50
    path = [(left, low), (left, top + 8)] + [(C + steady.cos(a) * 13, top + 8 - steady.sin(a) * 8) for a in along(math.pi, 0, 14)] + [(right, low)]
    dense: list[Point] = []
    for a, b in zip(path, path[1:]):
        n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1])))
        dense += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    door = pixel.poly(S, S, path)
    for i in range(8):
        img = frame()
        if i < 3:  # knock, knock, knock
            for k in range(i + 1):
                x, y = ((26, 34), (38, 28), (31, 22))[k]
                if k == i:
                    light(img, burst(x, y, 6, 2.6, 6, 15), "gold", heart=1)
                    light(img, ring(x, y, 10, 10, 1.4, 6, 0.55), "gold", rim=False, heart=0)
                else:
                    mote(img, x, y, 1, "gold")
        if i in (2, 3, 4, 5, 6):
            upto = {2: 0.45, 3: 1.0}.get(i, 1.0)
            if i in (4, 5):  # open: a way in, warm at the far end
                flat(img, door, "#2a2139")
                inner = pixel.poly(S, S, [(C - 8, low), (C - 8, 27), (C - 5, 22), (C, 20), (C + 5, 22), (C + 8, 27), (C + 8, low)])
                flat(img, inner, RAMPS["amber"][1])
                core = pixel.poly(S, S, [(C - 5, low), (C - 5, 31), (C, 26), (C + 5, 31), (C + 5, low)])
                flat(img, core, RAMPS["amber"][3])
                flat(img, shrink(core), RAMPS["amber"][4])
                for y in (low - 1, low - 5, low - 9):  # steps
                    flat(img, door & (np.abs(ROWS - y) < 1) & (np.abs(COLS + 0.5 - C) < 10 - (low - y) * 0.4), RAMPS["amber"][1] if y == low - 1 else RAMPS["amber"][2])
                # The leaf of the door stands open to the left.
                swing = pixel.poly(S, S, [(left, low), (left, top + 7), (left - (6 if i == 4 else 11), top + 4), (left - (6 if i == 4 else 11), low + 5)])
                layer = RIG.tone(swing, RAMPS["wood"], lit=1, dark=1)
                for x in range(left - 9, left, 4):
                    pixel.paint(layer, swing & (COLS == x), RAMPS["wood"][1])
                lay(img, [layer])
            run = dense[: int(len(dense) * upto)]
            line = ribbon(run, [2.6 if i < 6 else 1.4] * len(run))
            if i == 6:
                line &= ring(C, C, 60, 60, 58, 14, 0.5)
            light(img, line, "gold", rim=i < 6, heart=1 if i < 6 else 0)
            if i == 2:
                mote(img, *run[-1], 3, "gold")
        if i in (4, 5):
            for x, y, size in ((10, 14, 2), (54, 16, 2), (52, 44, 1), (32, 5, 2)) if i == 4 else ((8, 8, 1), (56, 10, 1), (55, 38, 1), (40, 3, 1)):
                mote(img, x, y, size, "gold")
        if i == 7:
            for x, y in ((18, 14), (45, 18), (32, 7), (20, 44), (46, 46)):
                mote(img, x, y, 1 if y < 20 else 0, "gold")
        out.append(img)
    return out


# The core ------------------------------------------------------------------------------------------


def cog(r: float, deep: float, count: int, turn: float) -> np.ndarray:
    """A round plate with square teeth."""
    yy, xx = np.mgrid[0:S, 0:S]
    x, y = xx + 0.5 - C, yy + 0.5 - C
    tooth = steady.cos((steady.arctan2(y, x) - math.radians(turn)) * count) > 0.05
    return steady.hypot(x, y) <= np.where(tooth, r, r - deep)


def toll(img: np.ndarray, r: float, wide: float, kind: str, gaps: int = 0, keep: float = 1.0, phase: float = 0, heart_: int = 1, rim: bool = True) -> None:
    light(img, ring(C, C, r, r, wide, gaps, keep, phase), kind, rim=rim, heart=heart_)


def core_port_brass() -> list[np.ndarray]:
    """The Bellmetal Core wakes. One spark, a star, and then it rings: round after round of gold light, like the
    sound of a bell seen from above, with the teeth of old wheels turning between them."""
    out = []

    def heart_of(img: np.ndarray, r: float, turn: float) -> None:
        """The core: a gold bell metal gem with eight sides and a white middle."""
        light(img, cog(r, r * 0.2, 8, turn), "gold", heart=0)
        flat(img, disc(C, C, r * 0.72), FX["gold"][3])
        flat(img, petals(C, C, r * 0.52, 0.3, 8, turn), FX["gold"][4])
        flat(img, disc(C, C, r * 0.24), "#ffffff")

    # 0: something in the dark answers.
    img = frame()
    light(img, rays(0, 9, 4, 0, 4), "gold", heart=1)
    flat(img, disc(C, C, 2), "#ffffff")
    out.append(img)

    # 1: a star, struck once.
    img = frame()
    light(img, rays(3, 21, 4, 0, 6), "light", heart=2)
    light(img, rays(3, 14, 4, 45, 5), "light", heart=1)
    toll(img, 16, 1.4, "gold", 8, 0.6, 0.3, 0, False)
    heart_of(img, 7, 0)
    out.append(img)

    # 2: the first ring leaves it.
    img = frame()
    light(img, rays(8, 31, 8, 0, 7, every=0.3), "light", heart=2)
    toll(img, 18, 3, "gold")
    heart_of(img, 10, 11)
    for x, y in around(8, 24, 22.5):
        mote(img, x - 0.5, y - 0.5, 1, "gold")
    out.append(img)

    # 3: old wheels begin to turn, a second ring follows.
    img = frame()
    light(img, rays(25, 32, 16, 0, 4), "light", heart=1)
    wheel = cog(25, 4, 16, 0) & ~disc(C, C, 18)
    light(img, wheel, "gold")
    toll(img, 15, 2, "wind")
    heart_of(img, 9, 22)
    out.append(img)

    # 4: the peak: three rounds of the bell at once.
    img = frame()
    toll(img, 31.5, 3.6, "gold", heart_=2)
    light(img, cog(26, 3.4, 16, 11) & ~disc(C, C, 20.5), "light", heart=1)
    toll(img, 18, 2.4, "wind")
    toll(img, 13, 1.4, "gold", heart_=0, rim=False)
    heart_of(img, 9, 33)
    for x, y in ((4, 4), (59, 4), (4, 59), (59, 59)):
        mote(img, x, y, 2, "gold")
    out.append(img)

    # 5: the sound runs out over the roofs.
    img = frame()
    toll(img, 32, 2, "gold", 16, 0.7, 0.1, 1)
    light(img, cog(28, 3, 16, 22) & ~disc(C, C, 24) & ring(C, C, 40, 40, 38, 8, 0.74, 0.1), "light", heart=0)
    toll(img, 20.5, 2.2, "gold")
    toll(img, 14, 1.4, "wind", heart_=0, rim=False)
    heart_of(img, 7.6, 44)
    out.append(img)

    # 6: notes hang in the air for a moment.
    img = frame()
    toll(img, 31, 1.2, "gold", 16, 0.5, 0.3, 0, False)
    toll(img, 23.5, 1.4, "gold", 8, 0.6, 0.25, 0, False)
    heart_of(img, 5.6, 56)
    for x, y in ((15, 15), (48, 17), (50, 45), (14, 47)):
        note(img, x, y)
    for x, y, size in ((32, 8, 2), (56, 31, 1), (8, 31, 1), (32, 55, 1), (24, 22, 1), (41, 40, 0)):
        mote(img, x, y, size, "gold")
    out.append(img)

    # 7: quiet again, and warm.
    img = frame()
    light(img, disc(C, C, 2.2), "gold", heart=1)
    for x, y, size, kind in ((19, 10, 1, "gold"), (46, 12, 0, "gold"), (32, 3, 1, "light"), (55, 25, 0, "wind"), (10, 26, 0, "wind"), (25, 20, 0, "gold"), (40, 21, 1, "gold")):
        mote(img, x, y, size, kind)
    note(img, 50, 50)
    return out + [img]


EFFECTS = {
    "trade_wind": trade_wind, "come_on_howl": come_on_howl, "big_lean": big_lean, "ward_of_light": ward_of_light, "sun_blade": sun_blade,
    "quick_flick": quick_flick, "ribbon_call_kittens": ribbon_call_kittens, "ribbon_call_teacup_bear": ribbon_call_teacup_bear,
    "ribbon_snare": ribbon_snare, "canopy_vault": canopy_vault,
    "hook_feint": hook_feint, "harbor_step": harbor_step, "twin_hook_flurry": twin_hook_flurry, "undertow": undertow, "harbor_shortcut": harbor_shortcut,
    "core_port_brass": core_port_brass,
}


def main() -> None:
    for name, draw in EFFECTS.items():
        frames = draw()
        pixel.save(pixel.sheet([frames], len(frames)), f"effects/{name}.png")


if __name__ == "__main__":
    main()
