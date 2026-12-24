"""Effects of the moves of Port Brass's enemies and its two bosses. They come from the left, where enemies stand.

The light of the Neon Moth grows once and fades once, and only near the target: nothing here blinks and
nothing fills the screen, because hard flashes can hurt people.
"""

from __future__ import annotations

import math

import numpy as np

import pixel
import steady
from clockwork import beam, blade, bulk, gear, lined, poly, polar, rope, tube
from clockwork import turned as spun
from effects import C, FEET, FX, RIG, S, arc, burst, disc, flat, frame, lay, light, mote, puff, ring, spokes, stone, streak
from make_effects_enemies import COIN, COIN_INK, cracks, thing
from make_enemies_port_brass import LOWER, LOWER_IN, UPPER, UPPER_IN, tube_glow
from palette import RAMPS

SIZE = (S, S)
for _name in ("toy_red", "toy_green", "toy_blue", "brass", "tube_pink", "tube_cyan", "magpie_sheen", "magpie_ink"):
    FX[_name] = RAMPS[_name]
NOTE = "..oo.\n..ooo\n..o.o\n..o..\n.oo..\nooo..\noo..."
PAIR = "..oooo\n..o..o\n..o..o\n.oo.oo\nooo.oo\noo...."
STAR = "...y...\n...y...\nyyyxyyy\n.yyxyy.\n..yyy..\n.yy.yy.\n.y...y."


def note(img: np.ndarray, x: float, y: float, ramp: str, pair: bool = False) -> None:
    thing(img, PAIR if pair else NOTE, {"o": RAMPS[ramp][3]}, x, y)


def star(img: np.ndarray, x: float, y: float) -> None:
    thing(img, STAR, {"y": RAMPS["brass"][3], "x": RAMPS["brass"][4]}, x, y)


def repeat_after_me() -> list[np.ndarray]:
    """Rogue Clockwork Parrot: its horn calls, the notes gather, and the call takes the shape of a blow that
    somebody else has made. It comes three times, each time in another of the parrot's colors."""
    out = []
    yy, xx = np.mgrid[0:S, 0:S]
    angle = np.degrees(steady.arctan2(yy + 0.5 - 34, xx + 0.5 + 8))

    def call(img: np.ndarray, r: float, wide: float) -> None:
        light(img, ring(-8, 34, r, r, wide) & (np.abs(angle) < 26), "brass", heart=1)

    def blow(img: np.ndarray, x: float, wide: float, ramp: str, heart: int = 2) -> None:
        light(img, arc(x - 16, 32, 26, 27, -74, 74, wide, 0.5), ramp, heart=heart)

    for radii, notes in (((16, 24), ((22, 17, "toy_green", False),)), ((24, 33, 42), ((34, 13, "toy_blue", True), (18, 50, "toy_red", False), (42, 48, "toy_green", False)))):
        img = frame()
        for k, r in enumerate(radii):
            call(img, r, 2.4 + k * 0.6)
        for x, y, ramp, pair in notes:
            note(img, x, y, ramp, pair)
        out.append(img)
    img = frame()  # an outline first: it has to remember
    for start in (-70, -26, 18):
        light(img, arc(18, 32, 26, 27, start, start + 34, 3, 0.5), "toy_blue", heart=1)
    note(img, 28, 22, "toy_red")
    note(img, 24, 42, "toy_green", True)
    out.append(img)
    for i in range(3):
        img = frame()
        if i == 0:
            blow(img, 26, 6, "toy_blue")
            blow(img, 35, 9, "toy_green")
        if i == 1:
            light(img, burst(46, 32, 17, 7, 8, 10, 1, 0.3), "hit")
            blow(img, 30, 4, "toy_blue", 1)
            blow(img, 39, 7, "toy_green")
        blow(img, 44 + i * 3, 12 - i * 4.4, "toy_red", 3 - i)
        for k, (x, y) in enumerate(((52, 12), (57, 50), (47, 55))):
            if i:
                mote(img, x + i, y - i * 2, 2 - (k + i) % 2, "brass")
        out.append(img)
    img = frame()
    for start in (-60, 0, 38):
        light(img, arc(34, 32, 26, 27, start, start + 16, 1.6, 0.5), "toy_red", rim=False, heart=0)
    note(img, 44, 14, "toy_blue")
    note(img, 30, 30, "toy_red")
    return out + [img]


def hand(at: tuple[float, float], turn: float, shut: bool) -> list[np.ndarray]:
    """A long arm in a striped sleeve. The hand is open or holds a purse."""
    go = lambda points: spun(points, at, turn)
    layers = []
    sleeve = tube(SIZE, go([(-44, 0), (-15, 0)]), [12, 11])
    img = bulk(sleeve, RAMPS["cream"], deep=2, lit=1, glint=False)
    for x in (-38, -28, -18):
        band = tube(SIZE, go([(x, -7), (x, 7)]), [4.4, 4.4]) & sleeve
        flat(img, band, RAMPS["red"][2])
        flat(img, band & ~pixel.shift(sleeve, -2, -2), RAMPS["red"][1])
    layers.append(lined(img))
    skin = RAMPS["skin"]
    layers.append(lined(bulk(tube(SIZE, go([(-14, 0), (-3, 0)]), [7, 7]), skin, deep=1, lit=1)))
    if shut:
        purse = poly(SIZE, go([(2, -5), (9, -5), (9, -2), (14, 5), (12, 12), (0, 12), (-3, 5), (2, -2)]))
        img = bulk(purse, RAMPS["leather"], deep=2, lit=1)
        flat(img, tube(SIZE, go([(1.6, -1.4), (9.6, -1.4)]), [2, 2]) & purse, RAMPS["brass"][2])
        layers.append(lined(img))
        layers.append(lined(bulk(tube(SIZE, go([(0, 0), (6, -3)]), [9, 6]), skin, deep=1, lit=1)))
        for x in (3, 6.4):
            layers.append(lined(bulk(tube(SIZE, go([(x, -5), (x + 1.4, 0.4)]), [3.2, 3]), skin, deep=0, lit=1)))
    else:
        for a, long in ((38, 9), (14, 13), (-8, 14), (-28, 13), (-72, 9)):
            layers.append(lined(bulk(tube(SIZE, go([polar((1, 0), a, 3), polar((1, 0), a, long)]), [4, 3]), skin, deep=1, lit=0)))
        layers.append(lined(bulk(tube(SIZE, go([(0, 0), (3, 0)]), [11, 10]), skin, deep=1, lit=1)))
    return layers


def pickpocket() -> list[np.ndarray]:
    """Dockside Bandit: a hand darts in, closes on a purse and is gone. A few coins jump out of it."""
    out = []
    for i, (x, y, turn, shut) in enumerate(((6, 26, 10, False), (27, 33, 4, False), (31, 34, 0, True), (15, 29, -10, True), (-6, 24, -16, True))):
        img = frame()
        if i == 1:
            for dy in (-16, 14):
                light(img, streak((2, 33 + dy), (22, 33 + dy), 2, 0.8), "hit", rim=False, heart=0)
        if i == 2:
            light(img, spokes(36, 36, 15, 25, 9, 8, 3.2, every=0.4), "hit", heart=1)
        lay(img, hand((x, y), turn, shut))
        # The coins leave the target in arcs and hop once on the ground.
        for k, (vx, vy) in enumerate(((3, -15), (8, -12), (-1, -10), (12, -9))):
            t = i - 2
            if t >= 0:
                px, py = 38 + vx * (t + 0.6), 30 + vy * (t + 0.6) + 5.4 * (t + 0.6) ** 2
                if px < 62:
                    thing(img, COIN[(k + i) % 3], COIN_INK, px, min(py, FEET))
        out.append(img)
    for i in range(2):
        img = frame()
        for k, (x, y) in enumerate(((44, 47), (56, 52), (34, 54), (50, 38))[: 4 - i]):
            if i:
                y = FEET + 1 - k % 2 * 3
                x += 2
            thing(img, COIN[(k + i * 2) % 3], COIN_INK, x, y)
        for x, y, size in ((30, 22, 2), (47, 24, 1), (60, 40, 2)) if i == 0 else ((38, 40, 1), (54, 42, 0)):
            mote(img, x, y, size, "light")
        out.append(img)
    return out


def rolling(x: float, y: float, turn: float, r: float = 13) -> list[np.ndarray]:
    """A barrel that rolls: its round end, the boards of the lid, and the staves behind."""
    wood = RAMPS["wood"]
    back = (x + 6, y - 5)
    body = tube(SIZE, [back, (x, y)], [r * 2 - 3, r * 2])
    img = bulk(body, wood, deep=2, lit=1)
    for k in range(9):
        a = turn + k * 40
        flat(img, tube(SIZE, [polar(back, a, r - 1), polar((x, y), a, r)], [1, 1]) & body, wood[1])
    layers = [lined(img)]
    hoop = disc(x, y, r) & ~disc(x, y, r - 2.4)
    layers.append(lined(bulk(hoop, RAMPS["iron"], deep=1, lit=1)))
    lid = disc(x, y, r - 2.8)
    img = bulk(lid, [*wood[:2], wood[3], wood[4]], deep=1, lit=0)
    for off in (-5.6, -0.6, 4.4):
        a, b = spun([(off, -r), (off, r)], (x, y), turn)
        flat(img, tube(SIZE, [a, b], [1.1, 1.1]) & lid, wood[1])
    knot = spun([(2, -4)], (x, y), turn)[0]
    flat(img, disc(*knot, 1.6) & lid, wood[0])
    return layers + [lined(img)]


def barrel_roll() -> list[np.ndarray]:
    """Bandit Bruiser: a barrel rumbles in over the ground, hops off the target and leaves stars behind."""
    out = []
    ground = FEET + 3
    for i, (x, y, turn) in enumerate(((3, ground - 13, 0), (20, ground - 14, 80), (31, ground - 17, 140), (45, ground - 34, 220), (59, ground - 14, 300))):
        img = frame()
        if i < 2:
            for dy in (0, 9, 17):
                light(img, streak((x - 40, y - 8 + dy), (x - 15, y - 8 + dy), 2.4, 0.8), "dust", heart=1)
        if i == 2:
            light(img, burst(41, 33, 24, 10, 9, 6, 1, 0.3), "hit")
        if i == 3:
            light(img, spokes(36, 36, 13, 25, 9, 6, 3, every=0.4), "hit", heart=1)
        lay(img, rolling(x, y, turn))
        for k, (dx, r) in enumerate(((-17, 5), (-26, 3.6), (14, 3)) if i < 3 else ((-34, 4), (-20, 5), (-6, 3.4))):
            puff(img, x + dx, ground - 1 - k % 2, r - (i > 3))
        if i >= 2:
            for k, (sx, up) in enumerate(((12, 14), (22, 24), (54, 20))):
                stone(img, sx - (i - 2) * 3 * (sx < 32) + (i - 2) * 3 * (sx > 32), min(ground - up + (i - 2) ** 2 * 5, ground), k)
        if i >= 3:
            a = i * 0.9
            for k in range(3):
                star(img, C + steady.cos(a + k * 2.1) * 18, 15 + steady.sin(a + k * 2.1) * 5)
        out.append(img)
    for i in range(2):
        img = frame()
        a = (5 + i) * 0.9
        for k in range(3 - i):
            star(img, C + steady.cos(a + k * 2.1) * (18 + i * 2), 14 + steady.sin(a + k * 2.1) * 5)
        for x, r in ((14, 3.6), (50, 4), (32, 3))[: 3 - i]:
            puff(img, x, ground - 3 - i * 3, r - i * 1.4)
        out.append(img)
    return out


def flicker() -> list[np.ndarray]:
    """Neon Moth: two pairs of glass wings open before the target's eyes, glow softly and stay there as
    spots of the wrong color. It grows once and fades once."""
    out = []

    def sign(img: np.ndarray, size: float, open_: float, glow: str) -> None:
        for loop, name, wide in ((LOWER, "tube_cyan", 2.6), (UPPER, "tube_pink", 2.6), ([*LOWER_IN, LOWER_IN[0]], "tube_pink", 1.6), ([*UPPER_IN, UPPER_IN[0]], "tube_cyan", 1.6)):
            if wide < 2 and open_ < 0.6:
                continue
            for side in (-1, 1):
                points = [(C + side * (1.6 + x * size * open_), 30 + y * size) for x, y in loop]
                tube_glow(img, tube(SIZE, points, [wide] * len(points)), name, glow)

    for size, open_, glow in ((0.7, 0.3, "low"), (1.0, 0.66, "low"), (1.22, 1.0, "on"), (1.28, 1.06, "on")):
        i = len(out)
        img = frame()
        sign(img, size, open_, glow)
        if i >= 2:
            for k, (x, y) in enumerate(((5, 8), (59, 10), (8, 52), (57, 50))):
                mote(img, x, y, 1 + (k + i) % 2, "tube_pink" if k % 2 else "tube_cyan")
        out.append(img)
    for i in range(4):  # what the eyes still see
        img = frame()
        for k, (x, y, r) in enumerate(((21, 21, 10), (44, 24, 9), (31, 39, 8))):
            name = ("tube_pink", "tube_cyan", "tube_pink")[k]
            r = r - i * 1.4
            y -= i * 1.6
            wide = 2.4 - i * 0.4
            flat(img, ring(x, y, r + 1, r + 1, wide + 1, *((0, 1, 0) if i < 2 else (6, 0.6, 0.1 * i))), FX[name][1])
            flat(img, ring(x, y, r, r, max(wide, 1), *((0, 1, 0) if i < 2 else (6, 0.6, 0.1 * i))), FX[name][2 if i < 3 else 1])
            if i < 2:
                flat(img, disc(x, y, 2.6 - i), FX[name][1])
        out.append(img)
    return out


def seize_up() -> list[np.ndarray]:
    """Gear Mite: cogs roll in and take hold of one another around the target. Then one tooth is wrong,
    and everything stops."""
    out = []
    cogs = ((19, 39, 14, 12, "iron", 0, 5), (43, 27, 12.6, 11, "dark_brass", 12, 5), (45, 49, 8.6, 9, "steel", 4, 0))

    def set_of(img: np.ndarray, turn: float, moved: tuple[tuple[float, float], ...], count: int = 3) -> None:
        layers = []
        for k, (x, y, r, teeth, ramp, start, spokes_) in enumerate(cogs[:count]):
            way = -1 if k == 1 else 1
            dx, dy = moved[k]
            layers.append(gear(SIZE, (x + dx, y + dy), r, teeth, start + way * turn * 14 / r, ramp, spokes=spokes_, deep=2.8))
        lay(img, layers)

    for turn, moved, count in ((0, ((-22, 2),), 1), (30, ((-5, 0), (-4, -26)), 2), (64, ((0, 0), (0, -3), (18, 3)), 3), (90, ((0, 0), (0, 0), (0, 0)), 3)):
        img = frame()
        set_of(img, turn, moved, count)
        out.append(img)
    for i in range(2):  # the jam: grey light between the teeth, and all of it shakes
        img = frame()
        shake = ((1, 0), (-1, 1), (1, -1)) if i == 0 else ((-1, 0), (1, 0), (0, 1))
        set_of(img, 92, shake)
        at = (32, 35)
        light(img, burst(*at, 15 - i * 4, 5 - i, 8, 14 + i * 20, 1, 0.35), "static", heart=2)
        for k, a in enumerate((-140, -60, 20, 100)):
            q0, q1, q2 = polar(at, a, 15), polar(at, a + 14, 19 + i * 3), polar(at, a - 4, 25 + i * 3)
            flat(img, RIG.stroke(q0, q1) | RIG.stroke(q1, q2), FX["static"][4])
        out.append(img)
    img = frame()  # they let go and drop
    set_of(img, 92, ((-3, 5), (4, 9), (6, 5)))
    for x, y in ((12, 16), (32, 14), (56, 12)):
        mote(img, x, y, 1, "static")
    out.append(img)
    img = frame()
    light(img, ring(C, FEET, 17, 3.6, 1.6, 6, 0.6, 0.2), "static", rim=False, heart=0)
    for x, y in ((18, 44), (45, 40), (33, 50)):
        mote(img, x, y, 1, "static")
    return out + [img]


def tin_feathers(img: np.ndarray, spots: tuple[tuple[float, float, float, str], ...]) -> None:
    """Each has a bright shaft, a notch in its edge and a bare quill."""
    for x, y, angle, ramp in spots:
        root, tip = polar((x, y), angle, -5), polar((x, y), angle, 9)
        side = polar((x, y), angle, 2)
        vane = poly(SIZE, spun([(-4, 0), (-1, -2.4), (5, -2.8), (10, 0), (5, 2.4), (3, 1), (1.4, 2.6), (-2, 1.8)], (x, y), angle))
        layer = bulk(vane, RAMPS[ramp], deep=1, lit=1, glint=False)
        flat(layer, tube(SIZE, [root, side, tip], [1, 1, 1]) & vane, RAMPS[ramp][4])
        lay(img, [flat_line(polar((x, y), angle, -8), root), lined(layer)])


def flat_line(a: tuple[float, float], b: tuple[float, float]) -> np.ndarray:
    img = frame()
    flat(img, RIG.stroke(a, b), RAMPS["brass"][3])
    return img


def dive() -> list[np.ndarray]:
    """The Magpie drops from its awning, brushes over the target and is up again. Feathers of tin stay behind."""
    out = []
    ink, sheen = RAMPS["magpie_ink"], RAMPS["magpie_sheen"]

    def sweep(img: np.ndarray, start: float, stop: float, wide: float) -> None:
        """Its path is a bow that hangs down: from the top left, along the target, to the top right."""
        for r, w, color in ((27, wide, ink[0]), (27, wide - 2, ink[2]), (24, wide * 0.42, sheen[2]), (30, wide * 0.3, RAMPS["enamel"][3]), (22.6, wide * 0.16, sheen[4])):
            flat(img, arc(C, 8, r + 3, r + 7, start, stop, max(w, 1), 0.34), color)
        layers = []
        for k in range(5):
            a = start - (start - stop) * (0.1 + k * 0.13)
            root = (C + steady.cos(math.radians(a)) * 30, 8 + steady.sin(math.radians(a)) * 34)
            layers.append(blade(SIZE, root, a + 62 - k * 4, wide * (0.7 + k * 0.12), 4, "magpie_ink" if k % 2 else "enamel"))
        lay(img, layers)

    img = frame()
    flat(img, disc(C, FEET + 1, 14, 2.6) & (np.indices((S, S)).sum(axis=0) % 2 == 0), "#2f4a4c")
    for x, y, long in ((2, 0, 16), (11, 0, 11), (0, 13, 9)):
        light(img, streak((x, y), (x + long * 0.8, y + long), 2.6, 0.7), "magpie_sheen", heart=1)
    out.append(img)
    img = frame()
    sweep(img, 186, 82, 13)
    out.append(img)
    img = frame()
    light(img, burst(34, 38, 25, 10, 9, 6, 0.9, 0.3), "hit")
    sweep(img, 168, 24, 15)
    out.append(img)
    falling = ((16, 26, 60), (31, 16, 130), (47, 30, 20), (25, 42, 170), (53, 46, 100))
    ramps = ("magpie_ink", "enamel", "magpie_sheen", "enamel", "magpie_ink")
    for i in range(4):
        img = frame()
        if i == 0:
            sweep(img, 112, -8, 10)
            light(img, spokes(34, 38, 12, 22, 8, 6, 3, every=0.4), "hit", heart=1)
        if i == 1:
            sweep(img, 52, -10, 6)
        spots = []
        for k, (x, y, a) in enumerate(falling):
            if i == 3 and k % 2:
                continue
            y = min(y + i * (7 + k % 3 * 2), FEET)
            spots.append((x + steady.sin(i * 1.4 + k) * 4, y, a + steady.sin(i * 1.5 + k * 2) * 40 if y < FEET else 8 + k * 9, ramps[k]))
        tin_feathers(img, tuple(spots))
        for k, (x, y) in enumerate(((10, 14), (56, 20), (40, 8))):
            if i < 3:
                mote(img, x, y + i * 5, 2 - (k + i) % 2, "light")
        out.append(img)
    return out


HOOK = [(0, -13), (0, -6), (-7, 0), (-9, 8), (-5, 15), (3, 16.6), (10, 12), (11.6, 4), (9.6, -1)]
WIDE = [5, 6, 7.4, 8.4, 8.8, 8.6, 7.2, 5, 2]


def hook_swing() -> list[np.ndarray]:
    """The Crane Colossus: its hook swings through on the rope, and splinters of its cargo come after it."""
    out = []
    pivot, long = (30, -74), 108

    def hook(img: np.ndarray, angle: float) -> tuple[float, float]:
        at = polar(pivot, 90 - angle, long)
        go = lambda points: spun(points, at, -angle)
        layers = [rope(SIZE, [go([(0, -20)])[0], polar(pivot, 90 - angle, 40)], 3.4)]
        layers.append(lined(bulk(tube(SIZE, go(HOOK), WIDE), RAMPS["iron"], deep=2, lit=2)))
        layers.append(lined(bulk(poly(SIZE, go([(-7, -26), (7, -26), (8, -14), (4, -10), (-4, -10), (-8, -14)])), RAMPS["brass"], deep=2, lit=1)))
        bolt = go([(0, -18)])[0]
        layers.append(lined(bulk(disc(*bolt, 2.8), RAMPS["steel"], deep=1, lit=1)))
        lay(img, layers)
        return at

    def boards(img: np.ndarray, spots: tuple[tuple[float, float, float], ...]) -> None:
        for x, y, a in spots:
            lay(img, [beam(SIZE, polar((x, y), a, -7), polar((x, y), a, 7), 4.4, "wood")])

    for i, angle in enumerate((-17, -8, 1, 9, 15)):
        img = frame()
        if i < 2:
            flat(img, disc(C, FEET + 2, 9 + i * 7, 1.8 + i) & (np.indices((S, S)).sum(axis=0) % 2 == 0), "#2f4a4c")
            for k, r in enumerate((90, 102, 114)):
                a = 90 - angle
                q = [polar(pivot, a + 7 + t * (3 + k % 2 * 2), r) for t in (1, 0)]
                light(img, streak(q[0], q[1], 2.6, 0.8), "hit", heart=1)
        if i == 2:
            light(img, burst(36, 36, 31, 13, 11, 4, 1, 0.3), "hit")
        if i == 3:
            light(img, spokes(34, 38, 15, 28, 10, 6, 3.4, every=0.4), "hit", heart=1)
        hook(img, angle)
        if i >= 2:
            t = i - 2
            boards(img, tuple((x + (x - 30) * 0.24 * t, y + t * t * 5 - t * 4, a + t * 38) for x, y, a in ((10, 24, 30), (52, 16, -40), (20, 46, 80))))
            for k, (sx, up) in enumerate(((6, 22), (18, 30), (56, 26))):
                stone(img, sx, FEET - up + t * 6, k)
        out.append(img)
    for i in range(3):  # what has fallen lies there for a moment
        img = frame()
        if i == 0:
            cracks(img, 2)
        boards(img, (((12, 56, 8), (52, 57, -10), (30, 58, 3)) if i else ((8, 47, -30), (55, 44, 40), (26, 55, 12)))[: 3 - max(i - 1, 0) * 2])
        for x, r in ((8, 5), (56, 5.2), (22, 4), (42, 4.4))[: 4 - i]:
            puff(img, x + (x - C) * 0.05 * i, FEET - 2 - i * 5, r - i * 1.3)
        out.append(img)
    return out


EFFECTS = {"en_rogue_parrot": repeat_after_me, "en_dock_bandit": pickpocket, "en_bandit_bruiser": barrel_roll, "en_neon_moth": flicker, "en_gear_mite": seize_up,
           "miniboss_magpie": dive, "boss_crane_colossus": hook_swing}


def main() -> None:
    for name, draw in EFFECTS.items():
        frames = draw()
        pixel.save(pixel.sheet([frames], len(frames)), f"effects/{name}.png")


if __name__ == "__main__":
    main()
