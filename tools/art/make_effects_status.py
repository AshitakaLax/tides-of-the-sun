"""Statuses as they are given. Each has its own picture, color and motion, so that one glance is enough:

stun         gold stars circle the head
slow         a violet snail, and arrows that sink
haste        red wings, and arrows that shoot up
regen        a green sprout grows, and hearts rise
shielded     a pale blue bubble closes around the body
guard_break  a steel shield splits in two
blind        a violet smudge is drawn across the eyes
sleep        a moon and three Zs float away
bound        grey chains with a red edge pull tight and lock
"""

from __future__ import annotations

import math

import numpy as np

import pixel
import steady
from effects import C, FEET, FX, RIG, S, arc, crumbs, disc, flat, frame, lay, light, mote, ribbon, ring, shrink, streak
from make_effects_abilities import steel_shield
from palette import RAMPS

CROWN = 9  # just above a head


def picture(img: np.ndarray, rows: str, ink: dict[str, str], x: float, y: float) -> None:
    """A small solid thing with its outline, centered on x and y."""
    lines = rows.strip("\n").split("\n")
    lay(img, [RIG.grid(rows, ink, x - len(lines[0]) / 2, y - len(lines) / 2, line=False)])


def letters(name: str, ramp: str) -> dict[str, str]:
    """The letters s, b, l and g for the shades of a ramp."""
    return dict(zip("sblg", FX[ramp][1:])) if ramp in FX else dict(zip("sblg", RAMPS[ramp][1:]))


STAR = """
....l....
....l....
...lgb...
lllggbbbs
.lggbbbs.
..lbbbs..
..lbbbs..
.lbs.sbs.
.ls...ss.
"""
STAR_SMALL = """
...l...
..lgb..
llgbbbs
.lbbbs.
.lbsbs.
.s...s.
"""


def stun() -> list[np.ndarray]:
    out = []
    ink = letters("sblg", "brass")
    for i in range(7):
        img = frame()
        near, far = [], []
        r = (9, 16, 19, 19, 19, 19, 23)[i]
        for k in range(3):
            a = math.radians(i * 40 + k * 120)
            spot = (C + steady.cos(a) * r, CROWN + steady.sin(a) * 4 - (i == 6) * 3)
            (near if steady.sin(a) > 0 else far).append(spot)
        if i < 6:
            path = ring(C, CROWN, r, 4.4, 1.2, 9, 0.5, i * 0.33)
            flat(img, path, RAMPS["brass"][2])
        for x, y in far:
            picture(img, STAR_SMALL, ink, x, y) if i < 6 else mote(img, x, y, 1, "hit")
        for x, y in near:
            picture(img, STAR if i < 5 else STAR_SMALL, ink, x, y) if i < 6 else mote(img, x, y, 2, "hit")
        out.append(img)
    return out


SNAIL = """
.................
.....llllb.......
....lbbbbbs......
...lbbsssbbs.....
...lbsbblsbs.d.d.
...bbsbssbbs.d.d.
...bbbsbbbbs.eee.
...sbbbsssbseeeee
....sbbbbbseeexe.
..eeesssseeeeee..
.eeeeeeeeeeeeef..
fffffffffffffff..
"""


def arrow(img: np.ndarray, x: float, y: float, up: bool, size: float, kind: str, heart: int = 1) -> None:
    """A steep chevron whose tip is at x and y."""
    back = size * 0.95 if up else -size * 0.95
    wide = size * 0.52 if size > 5 else 2.2
    light(img, ribbon([(x - size, y + back), (x, y), (x + size, y + back)], [wide * 0.6, wide, wide * 0.6]), kind, heart=heart)


def slow() -> list[np.ndarray]:
    out = []
    ink = letters("sblg", "dream") | {"e": RAMPS["cream"][2], "f": RAMPS["cream"][1], "d": RAMPS["cream"][1], "x": RAMPS["eye"][0]}
    for i in range(8):
        img = frame()
        for k, (x, y0) in enumerate(((11, 27), (53, 32), (32, 40))):  # tired arrows sink beside the body
            y = y0 + (i - k) * 4  # slower than anything else here
            if 0 <= i - k <= 5:
                arrow(img, x, y, False, 6.4 if i - k < 4 else 4, "dream", heart=1 if i - k < 4 else 0)
        if i <= 6:
            drop_in = (-5, -1, 0, 0, 0, 0, 1)[i]
            if i < 6:
                picture(img, SNAIL, ink, C + 3 - i * 0.7, 9 + drop_in)
                trail = np.zeros((S, S), bool)
                trail[round(14.5 + drop_in), round(C + 12 - i * 0.7):round(C + 12 + i * 2)] = True
                flat(img, trail, FX["dream"][3])
        if i >= 6:
            for x, y in ((27, 9), (37, 7), (33, 13)):
                mote(img, x, y + (i - 6) * 4, 7 - i, "dream")
        out.append(img)
    return out


WING = """
.........ll
.......llgb
.....llggbb
...llggbbs.
.llggbbbss.
lggbbbs....
.lggbbbbs..
..sbbbss...
...lgbbs...
....sss....
"""


def haste() -> list[np.ndarray]:
    out = []
    ink = letters("sblg", "rose") | {"s": RAMPS["coral_pink"][1], "b": RAMPS["coral_pink"][3], "l": "#ffffff", "g": FX["rose"][4]}
    for i in range(7):
        img = frame()
        for k in range(3):  # arrows shoot up through the body, one after the other
            y = 50 + k * 13 - i * 12
            if i < 6 and 2 <= y <= 54:
                arrow(img, C, y, True, 10 if i < 5 else 6, "rose", heart=2 if i < 4 else 0)
        for x, y, long in ((7, 60, 14), (15, 70, 20), (49, 66, 20), (57, 56, 14)):
            top = y - i * 11
            if i < 6 and top - long * 0.4 > -8:
                light(img, streak((x, top + long / 2), (x, top - long / 2), 2.4 if i < 4 else 1.4, 0.8), "rose", rim=i < 4, heart=1 if i < 4 else 0)
        if i < 6:
            beat = (4, 0, -2, 0, -2, -3)[i]
            wing = pixel.new(11, 10)
            pixel.grid(wing, 0, 0, WING, ink)
            tall = 30 - i * 1.5
            left, right = pixel.new(S, S), pixel.new(S, S)
            pixel.over(right, pixel.flip(wing), 49 + (i > 2), round(tall) + beat)
            pixel.over(left, wing, 4 - (i > 2), round(tall) + beat)
            if i < 5:
                lay(img, [left])
                lay(img, [right])
        else:
            for x, y in ((12, 12), (52, 10), (30, 5), (38, 16)):
                mote(img, x, y, 1 if x < 40 else 0, "rose")
        out.append(img)
    return out


SPROUTS = ("""
..ll..
.lgb..
..bs..
...s..
""", """
.ll....ll.
lggb..lgbs
lgbbslgbbs
.bbbssbbs.
..sssss...
....bs....
....bs....
....bs....
""", """
......lll......
.lll.lggbb.....
lgggblgbbbs.ll.
lggbbblbbbslgbb
.bbbbbsbbssgbbs
..sbbbsbsbbbbs.
....sssbssss...
......lbs......
......lbs......
......lbs......
......lbs......
""")
HEART = """
.ll.ll.
lgbbbbs
lbbbbbs
.bbbbs.
..bbs..
...s...
"""


def regen() -> list[np.ndarray]:
    out = []
    ink = letters("sblg", "leaf")
    heart = letters("sblg", "nature")
    for i in range(8):
        img = frame()
        if i < 7:
            light(img, ring(C, FEET, (8, 14, 20, 24, 25, 26, 27)[i], (2, 3.4, 5, 6, 6.2, 6.4, 6.6)[i], 2.4 if i < 5 else 1.3, 0 if i < 5 else 9, 1 if i < 5 else 0.5 - (i - 5) * 0.2, i * 0.2), "nature", rim=i < 5, heart=1 if i < 5 else 0)
        if i < 6:  # a sprout pushes up in front of the feet
            rows = SPROUTS[min(i, 2)]
            tall = len(rows.strip("\n").split("\n"))
            picture(img, rows, ink, C, FEET + 1 - tall / 2)
        for k, (x, y0) in enumerate(((14, 46), (50, 42), (22, 30), (43, 24))):
            age = i - 1 - k
            if 0 <= age <= 4:
                y = y0 - age * 5
                if age < 3:
                    picture(img, HEART, heart, x + (age % 2), y)
                else:
                    mote(img, x, y, 4 - age, "nature")
        if i == 7:
            for x, y in ((20, 16), (45, 10), (33, 24)):
                mote(img, x, y, 1 if x != 33 else 0, "nature")
        out.append(img)
    return out


def shielded() -> list[np.ndarray]:
    """A bubble, thin as a soap film: only its edge, its shine and a few curved lights."""
    out = []
    blue = RAMPS["lantern_blue"]
    for i, r in enumerate((20, 27, 30, 29, 29.5, 29.5, 30)):
        img = frame()
        closing = {0: 110, 1: 220}.get(i, 360)
        yy, xx = np.mgrid[0:S, 0:S]
        angle = (np.degrees(steady.arctan2(yy + 0.5 - C, xx + 0.5 - C)) - 90) % 360  # from the ground up both sides
        open_ = np.minimum(angle, 360 - angle) <= closing / 2
        film = ring(C, C, r, r, 3) & open_
        if i == 5:
            film &= ring(C, C, 40, 40, 38, 10, 0.6, 0.1)
        if i == 6:
            film &= ring(C, C, 40, 40, 38, 10, 0.26, 0.3)
        if i < 5:
            flat(img, pixel.grow(film) & ~film, blue[1])
        flat(img, film, blue[2])
        thin = ring(C, C, r - 1, r - 1, 1) & film
        flat(img, thin, blue[3])
        if 1 <= i <= 4:
            flat(img, arc(C, C, r - 6, r - 6, 196, 256, 4 if i > 1 else 2, 0.5) & open_, "#ffffff")
            flat(img, arc(C, C, r - 5.6, r - 5.6, 20, 62, 2.4, 0.5) & open_, blue[3])
            flat(img, disc(C - r * 0.34, C - r * 0.72, 1.6) & open_, "#ffffff")
        if i == 3:  # a gleam runs over the film
            flat(img, film & (np.abs(xx - yy) < 7) & (xx < C), "#ffffff")
            mote(img, 11, 12, 3, "wind")
        if i in (4, 5):
            mote(img, 53, 14, 6 - i, "wind")
        out.append(img)
    return out


def guard_break() -> list[np.ndarray]:
    out = []
    whole = frame()
    steel_shield(whole, C, 32, 22, 0.86)
    zig = [(34, 6), (29, 17), (36, 25), (28, 36), (35, 45), (31, 58)]
    crack = np.zeros((S, S), bool)
    for a, b in zip(zig, zig[1:]):
        crack |= RIG.stroke(a, b)
    left_of = pixel.poly(S, S, [(0, 0), (34, 0)] + zig + [(31, 64), (0, 64)])
    red = RAMPS["red"]
    for i in range(7):
        img = frame()
        if i == 0:
            pixel.over(img, whole)
        elif i == 1:  # the crack runs down it
            pixel.over(img, whole)
            solid = whole[..., 3] > 0
            flat(img, pixel.grow(crack) & solid, red[1])
            flat(img, crack & solid, "#ffffff")
            for a, b in (((29, 17), (21, 21)), ((36, 25), (45, 22)), ((28, 36), (20, 40))):
                flat(img, RIG.stroke(a, b) & solid, red[0])
            mote(img, 33, 11, 3, "hit")
        elif i <= 5:
            push = (3, 7, 10, 12)[i - 2]
            fall = (0, 3, 10, 21)[i - 2]
            if i == 2:
                for y0, y1 in ((2, 20), (62, 44)):
                    light(img, streak((C, y1), (C, y0), 5, 0.4), "hit")
            for side, mask in ((-1, left_of), (1, ~left_of)):
                piece = whole.copy()
                piece[~mask] = 0
                if i == 5:  # nearly gone: only the rim is left
                    solid = piece[..., 3] > 0
                    piece[shrink(solid) | ((np.indices((S, S)).sum(axis=0) // 3) % 3 == 0)] = 0
                lean = pixel.new(S, S)
                for y in range(S):  # the halves tip outward
                    dx = side * (push + round((32 - y) * (i - 1) * 0.07))
                    row = piece[y:y + 1]
                    pixel.over(lean, row, dx, y + fall)
                pixel.over(img, lean if i == 5 else pixel.outline(lean, {}, red[0]))
            for k, (x, y) in enumerate(((22, 14), (42, 12), (30, 6), (46, 34), (18, 36))):
                px, py = C + (x - C) * (0.8 + i * 0.25), y - 4 + (i - 2) ** 2 * 3
                chip = pixel.new(S, S)
                pixel.grid(chip, round(px), round(py), ("ll\n.s", "l.\nls", ".l\nss")[k % 3], {"l": RAMPS["steel"][3], "s": RAMPS["steel"][1]})
                if i < 5:
                    pixel.over(img, pixel.outline(chip, {}, RAMPS["steel"][0]))
        else:
            crumbs(img, [(14, 56), (22, 58), (44, 57), (52, 55)])
        out.append(img)
    return out


EYE = """
.....sssssss.....
...ssgggggggss...
..sgggbbbbbgggs..
.sgggbbkkkbbgggs.
sgggbbkkwkkbbgggs
.sgggbbkkkbbgggs.
..sgggbbbbbgggs..
...ssgggggggss...
.....sssssss.....
"""


def blind() -> list[np.ndarray]:
    """An eye looks out over the head, and a dark scribble goes across it, and across the target's eyes."""
    out = []
    dark = RAMPS["dream"]
    ink = {"s": dark[0], "g": "#ffffff", "b": dark[2], "k": dark[0], "w": "#ffffff"}
    scribble = [(9, 22), (54, 15), (11, 30), (55, 22), (13, 37), (54, 30), (26, 38)]
    smoke = ((14, 24, 6), (26, 20, 7.5), (39, 21, 8), (51, 25, 6), (21, 31, 6.4), (34, 32, 7.4), (46, 32, 6.4))
    for i in range(7):
        img = frame()
        if i <= 1:
            picture(img, EYE, ink, C, 26)
        if 1 <= i <= 3:
            path = scribble[: (0, 3, 5, 7)[i]]
            line = ribbon(path, [3.4] * len(path))
            flat(img, pixel.grow(line) & ~line, dark[0])
            flat(img, line, dark[1])
            flat(img, line & ~pixel.shift(line, 1, 1), dark[2])
        if 3 <= i <= 5:
            mask = np.zeros((S, S), bool)
            for k, (x, y, r) in enumerate(smoke):
                away = (i - 3) * 2.6
                size = r - (i - 3) * (1.6 if k % 2 else 2.4)
                if size > 1.4:
                    mask |= disc(x + (x - C) * 0.09 * away, y - away * (1 + k % 2 * 0.5), size, size * 0.8)
            flat(img, pixel.grow(mask) & ~mask, dark[0])
            flat(img, mask, dark[1])
            top = mask & ~pixel.shift(mask, 1, 2)
            flat(img, top, dark[2])
            if i == 3:
                for x in (22, 42):  # two crossed eyes in the dark
                    for a, b in (((x - 3, 23), (x + 3, 29)), ((x + 3, 23), (x - 3, 29))):
                        flat(img, ribbon([a, b], [1.6, 1.6]), dark[4])
        if i == 6:
            for x, y, r in ((10, 13, 2.2), (53, 11, 2.4), (32, 8, 1.6)):
                puffy = disc(x, y, r, r * 0.8)
                flat(img, puffy, dark[1])
                flat(img, puffy & ~pixel.shift(puffy, 1, 1), dark[2])
        out.append(img)
    return out


ZED = {3: """
llllllll
lbbbbbbb
sssslbbs
...lbbs.
..lbbs..
.lbbllll
lbbbbbbb
ssssssss
""", 2: """
llllll
sslbbs
..lbs.
.lbs..
lbblll
ssssss
""", 1: """
llll
sslb
.lb.
llll
"""}


def sleep() -> list[np.ndarray]:
    out = []
    ink = letters("sblg", "dream") | {"l": FX["dream"][4], "b": FX["dream"][3], "s": FX["dream"][2]}
    for i in range(8):
        img = frame()
        # A moon looks over the shoulder, and goes.
        r = (4, 7, 8, 8, 8, 7, 4, 0)[i]
        if r:
            moon = disc(17, 14, r) & ~disc(17 + r * 0.62, 14 - r * 0.42, r * 0.86)
            flat(img, pixel.grow(moon) & ~moon, FX["dream"][1])
            flat(img, moon, RAMPS["brass"][3])
            flat(img, moon & ~pixel.shift(moon, 1, 1), RAMPS["brass"][4])
        for k in range(3):  # Zs climb to the upper right, each larger than the last
            age = i - k * 1.4
            if 0 <= age <= 4.6:
                size = 1 if age < 1 else 2 if age < 2.4 else 3
                x, y = 31 + age * 5.4 + steady.sin(age * 1.6) * 2.4, 34 - age * 6.4
                if i == 7:
                    size = 1
                picture(img, ZED[size], ink, x, y)
        for x, y, born in ((26, 6, 1), (8, 26, 3), (30, 20, 5), (12, 4, 6)):
            if born <= i <= born + 2:
                mote(img, x, y, 1, "dream")
        out.append(img)
    return out


LINK_FLAT = """
.lllll.
lb...bs
b.....s
bb...ss
.sssss.
"""
LINK_EDGE = """
.lllll.
bbbbbbs
.sssss.
"""
LOCK = """
...rrrrr...
..rr...rr..
..r.....r..
..r.....r..
.lllllllll.
lbbbbbbbbbs
lbbbkkkbbbs
lbbbkkkbbbs
lbbbbkbbbbs
lbbbbkbbbbs
.sssssssss.
"""


def chain(img: np.ndarray, y: float, stop: float, side: int, bow: float, broken: bool = False) -> None:
    """Links from one edge of the frame toward the middle, hanging a little."""
    ramp = RAMPS["static"]
    ink = {"l": ramp[3], "b": ramp[2], "s": ramp[1]}
    k = 0
    x = -3.0
    while x < stop:
        rows = LINK_FLAT if k % 2 == 0 else LINK_EDGE
        px = x + 3.5 if side < 0 else S - x - 3.5
        t = (px - C) / C
        if not (broken and k % 3 == 1):
            link = pixel.new(S, S)
            tall = len(rows.strip("\n").split("\n"))
            pixel.grid(link, round(px - 3.5), round(y + bow * (1 - t * t) - tall / 2), rows, ink)
            pixel.over(img, pixel.outline(link, {}, RAMPS["static_edge"][1]))
        x += 5.5
        k += 1


def bound() -> list[np.ndarray]:
    out = []
    ink = {"l": RAMPS["static"][3], "b": RAMPS["static"][2], "s": RAMPS["static"][1], "r": RAMPS["static"][3], "k": RAMPS["static_edge"][2]}
    for i in range(8):
        img = frame()
        if i < 6:
            reach = (10, 23, 34, 34, 34, 34)[i]
            pull = (0, 0, 5, 0, 1, 0)[i]  # loose, then tight
            for y, side in ((27, -1), (27, 1), (45, 1), (45, -1)):
                chain(img, y, reach, side, pull + (2 if i < 2 else 0), broken=i == 5)
        if 2 <= i <= 5:
            picture(img, LOCK, ink, C, 36 + (-3 if i == 2 else 0))
        if i == 3:  # it snaps shut
            for a, b in (((19, 30), (12, 17)), ((45, 30), (52, 17)), ((19, 43), (12, 57)), ((45, 43), (52, 57))):
                light(img, streak(a, b, 3.4, 0.4), "edge", heart=2)
        if i == 4:
            for a, b in (((13, 20), (8, 12)), ((51, 20), (56, 12)), ((13, 54), (8, 62)), ((51, 54), (56, 62))):
                light(img, streak(a, b, 2, 0.4), "edge", rim=False, heart=1)
        if i == 6:
            for x, y in ((10, 22), (52, 24), (20, 42), (45, 43), (32, 32)):
                mask = disc(x, y, 3, 2) & ~disc(x, y, 1.4, 0.8)
                flat(img, mask, FX["static"][2])
                flat(img, mask & ~pixel.shift(mask, -1, 0), RAMPS["static_edge"][2])
        if i == 7:
            crumbs(img, [(9, 26), (54, 29), (22, 47), (43, 48)], "static")
        out.append(img)
    return out


EFFECTS = {"stun": stun, "slow": slow, "haste": haste, "regen": regen, "shielded": shielded, "guard_break": guard_break, "blind": blind, "sleep": sleep, "bound": bound}


def main() -> None:
    for name, draw in EFFECTS.items():
        frames = draw()
        pixel.save(pixel.sheet([frames], len(frames)), f"effects/status_{name}.png")


if __name__ == "__main__":
    main()
