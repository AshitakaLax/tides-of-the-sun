"""Effects of the moves of Mistwood's enemies and of the Rootbound Idol. Enemies stand on the left.

What glows here grows once and fades once, and only near the target: nothing blinks and nothing fills the
screen, because hard flashes can hurt people.
"""

from __future__ import annotations

import math

import numpy as np

import pixel
import steady
from clockwork import bulk, lined, poly, polar, tube
from clockwork import turned as spun
from effects import C, FEET, FX, S, arc, crumbs, disc, flat, frame, lay, leaf, light, mote, puff, ring, stone, streak
from growth import flower, strand
from growth import leaf as big_leaf
from make_effects_enemies import cracks
from make_effects_enemies_port_brass import NOTE, PAIR, thing
from make_enemies_mistwood import FROG, C as SNAKE_FRAME, LINE, cable, plug
from palette import RAMPS

SIZE = (S, S)
for _name in ("fern", "mossy", "cable_cyan", "orchid", "amber_glow", "frog_gold"):
    FX[_name] = RAMPS[_name]


# Vine-Golem -----------------------------------------------------------------------------------------


def regrow() -> list[np.ndarray]:
    """Regrow: leaves come flying from all sides, two vines knit themselves together, and at the end a flower opens."""
    out = []

    def climb(k: int, top: float) -> list[tuple[float, float]]:
        """The whole way of one vine, as far as it has come."""
        way = 1 if k else -1
        whole = [(C + way * 11 * steady.cos(math.pi * n / 8), 57 - 47 * n / 32) for n in range(33)]
        return [q for q in whole if q[1] >= top]

    def braid(img: np.ndarray, top: float, thin: float = 1) -> None:
        for k, ramp in enumerate(("vine_thick", "fern")):
            line = climb(k, top)
            wide = [max(min(4.6, 1.4 + (len(line) - 1 - n) * 0.7), 1.4) * thin for n in range(len(line))]
            lay(img, [strand(SIZE, line, wide, ramp, "twist", soft=False)])
        for n in (4, 20):  # knitted: at every other crossing the back vine lies in front
            line = climb(0, 0)[n - 1:n + 2]
            if line[-1][1] > top + 4:
                lay(img, [strand(SIZE, line, [4.6 * thin] * 3, "vine_thick", "twist", soft=False)])

    flights = [(a, 30 + 4 * (k % 2)) for k, a in enumerate((-150, -100, -52, -8, 24, 158, 196))]
    for i in range(8):
        img = frame()
        if i in (1, 2, 3, 4, 5):
            top = (0, 43, 26, 12, 9, 17)[i]
            braid(img, top, 1 if i < 5 else 0.7)
            for k, (x, y, a) in enumerate(((22, 47, 200), (43, 41, -20), (21, 32, 215), (43, 25, -35), (24, 18, 230))):
                if y > top + 3 and i > 1:
                    lay(img, [big_leaf(SIZE, (x, y), a, 9 if i > 2 else 6, 6 if i > 2 else 4, ("fern", "vine_thick")[k % 2])])
        if i < 4:
            for k, (a, r) in enumerate(flights):
                x, y = polar((C, 34), a + i * 16, r * (1 - i * 0.24))
                light(img, streak(polar((C, 34), a + i * 16 - 14, r * (1 - i * 0.24) + 5), (x, y), 1.6), "fern", rim=False, heart=0)
                lay(img, [big_leaf(SIZE, (x, y), a + i * 16 + 200, 7, 4.6, "fern" if k % 2 else "mossy")])
        if i in (4, 5):
            flower(img, 32, 12 if i == 4 else 16, "open" if i == 4 else "big")
        if i == 4:
            light(img, ring(C, 34, 25, 25, 1.4, 9, 0.5, 10), "mossy", rim=False, heart=0)
        if i > 3:
            for k in range(11 - i):
                x, y = polar((C, 36), k * 51 + i * 9, 20 + (i - 4) * 3)
                mote(img, x, y - (i - 4) * 4, max(2 - (i - 4 + k) % 3, 0), "mossy")
        if i == 6:
            for k, (x, y) in enumerate(((24, 44), (39, 38), (30, 28), (41, 52), (20, 54))):
                leaf(img, x, y, k, "fern")
        if i == 7:
            for k, (x, y) in enumerate(((22, 53), (40, 50), (30, 41))):
                leaf(img, x, y, k + 1, "fern")
        out.append(img)
    return out


# Static-Charged Beetle ------------------------------------------------------------------------------


def discharge() -> list[np.ndarray]:
    """Discharge: a ring of small lightning runs outward along the ground and tickles everybody it meets."""
    out = []

    def zigzag(r: float, ry: float, spikes: int, tall: float, turn: float, wide: float, keep: float = 1) -> np.ndarray:
        mask = np.zeros((S, S), bool)
        points = []
        for k in range(spikes * 2 + 1):
            a = math.radians(turn + 180 * k / spikes)
            far = 1 + (tall if k % 2 else -tall) / r
            points.append((C + steady.cos(a) * r * far, 36 + steady.sin(a) * ry * far))
        for k, (a, b) in enumerate(zip(points, points[1:])):
            if (k % 6) < 6 * keep:
                mask |= tube(SIZE, [a, b], [wide, wide])
        return mask

    for i, (r, ry, spikes, tall, wide, keep) in enumerate(((5, 5, 5, 1.6, 1.6, 1), (12, 11, 8, 2.4, 2, 1), (20, 18, 10, 3, 2.2, 1), (26, 23, 12, 2.6, 2, 0.84), (29, 26, 13, 2, 1.4, 0.5), (30, 27, 13, 1.4, 1, 0.34))):
        img = frame()
        if i < 2:
            light(img, disc(C, 36, 5 - i * 2.4), "cable_cyan", heart=2)
        light(img, zigzag(r, ry, spikes, tall, i * 13, wide, keep), "cable_cyan", rim=i < 5, heart=1 if i < 4 else 0)
        if i in (1, 2, 3):
            flat(img, zigzag(r, ry, spikes, tall, i * 13, 1, 1), FX["cable_cyan"][4])
        if 0 < i < 5:  # short arcs jump ahead of the ring
            for k in range(5):
                a = k * 72 + i * 31
                p, q = polar((C, 36), a, r * 0.94), polar((C, 36), a + 9, min(r + 7, 30))
                m = ((p[0] + q[0]) / 2 + 2, (p[1] + q[1]) / 2 - 2)
                light(img, tube(SIZE, [p, m, q], [1.2, 1, 1]), "cable_cyan", rim=False, heart=0)
        for k in range(6 if i > 1 else 0):
            x, y = polar((C, 36), k * 60 + 20 + i * 8, (r - 6) * (0.9 if k % 2 else 0.6))
            mote(img, x, y, max(2 - (k + i) % 3, 0) if i < 5 else (k % 2), "cable_cyan")
        out.append(img)
    img = frame()
    for k in range(7):
        x, y = polar((C, 36), k * 51, 24 - k % 3 * 5)
        mote(img, x, y, k % 2, "cable_cyan")
    return out + [img]


# Dart-Frog Mimic ------------------------------------------------------------------------------------


FALLING = ("..kkk.\n.kllok\nklooqk\nkooqk.\n.kkk..", ".kkkk.\nklllok\n.koqk.\n..kk..", ".kkk..\nklook.\nkqlook\n.kqook\n..kkk.")  # one petal, turning


def bloom(img: np.ndarray, x: float, y: float, look: int) -> None:
    ramp = FX["orchid"]
    pixel.grid(img, round(x) - 3, round(y) - 2, FALLING[look % 3], dict(zip("kqol", (ramp[0], ramp[2], ramp[3], ramp[4]))))


def lullaby() -> list[np.ndarray]:
    """Lullaby: a tune comes in on two long waves and passes the head, while petals fall as slowly as eyelids."""
    out = []
    notes = ((0, NOTE, 4), (13, PAIR, 3), (26, NOTE, 4), (39, PAIR, 3))
    wave = lambda x, i: 27 + 5 * steady.sin((x + i * 5) * 0.16)
    for i in range(8):
        img = frame()
        head, tail = min(10 + i * 13, 66), max(-34 + i * 13, -2) if i > 3 else -2
        for gap, kind in ((-4, "orchid"), (4, "frog_gold")):
            line = [(x, wave(x, i) + gap * (1 - 0.3 * x / S)) for x in range(int(tail), int(head) + 1, 3)]
            if len(line) > 1 and i < 7:
                n = len(line)
                light(img, tube(SIZE, line, [0.9 + 1.3 * steady.sin(math.pi * k / (n - 1)) for k in range(n)]), kind, rim=False, heart=0)
        for k, (back, rows, tone) in enumerate(notes):
            x = 6 + i * 11 - back
            if -2 < x < 62:
                thing(img, rows, {"o": FROG[tone]}, x, wave(x, i) + (-3 if k % 2 else 3))
        for k, (x, start) in enumerate(((20, 1), (42, 2), (30, 2), (52, 3), (13, 3), (36, 4), (24, 4))):
            t = i - start
            if t >= 0:
                y = 12 + t * 10 + k % 2 * 3
                px = x + 4 * steady.sin(t * 1.5 + k)
                if y < FEET + 2:
                    bloom(img, px, y, k + t)
                elif i < 7 or k % 2 == 0:
                    bloom(img, px, FEET, 1)
        if i > 3:
            for k in range(3):
                mote(img, 18 + k * 14 + i, 16 + k % 2 * 8 - i, (k + i) % 2, "orchid")
        out.append(img)
    return out


# Cable Snake ----------------------------------------------------------------------------------------


def coil() -> list[np.ndarray]:
    """Coil: a cable slides in along the ground, winds up three times around the target, lights up and lets go."""
    out = []
    ys = (52, 42, 32)  # the head stays below the face of the target

    def loop(img: np.ndarray, y: float, rx: float, glow: str, start: float, eye: str = "", slope: float = 3) -> None:
        """One turn. With an eye it is the last one: it ends in front, with the head."""
        points, wide = [], []
        part = 0.6 if eye else 1
        for k in range(13):
            a = math.radians(208 - 236 * part * k / 12)
            points.append((C + steady.cos(a) * rx, y + steady.sin(a) * 7 - slope * k / 12))
            wide.append(min(3 + k * 1.6, 7) if eye else min(3 + k * 1.6, 3 + (12 - k) * 1.6, 7))
        lay(img, [cable(points, wide, glow, start, SIZE)])
        if eye:
            face(img, points[-1][0] + 6, points[-1][1] - 1, eye)

    def face(img: np.ndarray, x: float, y: float, eye: str, turn: float = -4) -> None:
        pixel.over(img, pixel.stack(plug((26, 24), turn, eye, 0), LINE), round(x) - 26, round(y) - 24)

    def spark(img: np.ndarray, spots: tuple[tuple[float, float], ...], size: int) -> None:
        for k, (x, y) in enumerate(spots):
            mote(img, x, y, max(size - k % 2, 0), "cable_cyan")

    # Sliding in.
    img = frame()
    lay(img, [cable([(-6, 56), (4, 54), (12, 56), (20, 53)], [7, 7, 7, 6], "on", 0, SIZE)])
    face(img, 26, 52, "open")
    out.append(img)
    for i in range(3):
        img = frame()
        if i == 0:
            lay(img, [cable([(-6, 57), (3, 57), (12, 52)], [7, 7, 5], "on", 9, SIZE)])
        for k in range(i + 1):
            loop(img, ys[k], 22 - k, "on", k * 11 + i * 4, "open" if k == i else "")
        out.append(img)
    # It tightens, and its light grows.
    img = frame()
    for k in range(3):
        loop(img, ys[k] + (1 - k) * -1.6, 18 - k * 0.6, "bright", k * 11 + 14, "wide" if k == 2 else "")
    spark(img, ((7, 22), (57, 34), (8, 46), (50, 8), (24, 9)), 3)
    for a, b in (((13, 30), (6, 37)), ((51, 43), (59, 49))):
        m = ((a[0] + b[0]) / 2 + 2, (a[1] + b[1]) / 2 - 2)
        light(img, tube(SIZE, [a, m, b], [1.4, 1.4, 1]), "cable_cyan", heart=1)
    out.append(img)
    img = frame()
    for k in range(3):
        loop(img, ys[k] + 2 + k * 3, 21, "low", k * 11 + 16, "shut" if k == 2 else "")
    spark(img, ((6, 20), (58, 26), (5, 42), (59, 50), (30, 10)), 2)
    out.append(img)
    # And lets go.
    img = frame()
    loop(img, 52, 23, "low", 20, "", 1)
    loop(img, 46, 21, "low", 31, "squint", 1)
    spark(img, ((14, 26), (52, 24), (32, 16)), 1)
    out.append(img)
    img = frame()
    lay(img, [cable([(-6, 54), (6, 56), (18, 53), (30, 56)], [7, 7, 6, 4], "low", 24, SIZE)])
    for a in (-34, -6, 24):
        flat(img, tube(SIZE, [(31, 56), polar((31, 56), a, 6)], [1.2, 1.2]), RAMPS["copper"][2])
    spark(img, ((44, 40), (52, 50)), 1)
    return out + [img]


# Stone Attendant ------------------------------------------------------------------------------------


def palm(at: tuple[float, float], turn: float) -> list[np.ndarray]:
    """A big hand of temple stone in a clean cuff. It is turned at the wrist, so that it can bow."""
    go = lambda points: spun(points, at, turn)
    rock, sleeve = RAMPS["temple_stone"], RAMPS["jungle_water"]
    layers = [lined(bulk(tube(SIZE, [(at[0] - 50, at[1] + 11), (at[0] - 9, at[1] + 10)], [11, 11]), rock, deep=2, lit=2, glint=False))]
    cuff = poly(SIZE, [(at[0] - 13, at[1] + 2.6), (at[0] - 5, at[1] + 2.6), (at[0] - 4, at[1] + 17.4), (at[0] - 13, at[1] + 17.4)])
    band = bulk(cuff, sleeve, deep=2, lit=1, glint=False)
    if at[0] > 11:
        pixel.rect(band, round(at[0] - 10), round(at[1] + 9), 2, 2, RAMPS["cable_cyan"][3])
    # Far fingers first. The palm looks at the target.
    for x, top, wide in ((9, -20, 5.6), (4.4, -23, 5.8), (-0.6, -22, 5.8), (-5, -18, 5.4)):
        layers.append(lined(bulk(tube(SIZE, go([(x * 0.8, -4), (x, top * 0.55), (x + 1.4, top)]), [wide, wide, wide - 0.8]), rock, deep=1, lit=1, glint=False)))
    layers.append(lined(bulk(poly(SIZE, go([(-7, -8), (9, -8), (11, -2), (10, 7), (5, 13), (-4, 13), (-8, 6)])), rock, deep=3, lit=2, glint=False)))
    waves = pixel.new(S, S)
    for points in ([(-3, 1), (0, -2), (3, 1), (6, -2)], [(-3, 5), (0, 2), (3, 5), (6, 2)]):  # two waves, cut into the stone
        cut = go(points)
        for a, b in zip(cut, cut[1:]):
            flat(waves, tube(SIZE, [a, b], [1, 1]), rock[1])
    layers.append(waves)
    layers.append(lined(bulk(tube(SIZE, go([(-5, 7), (-10, 1), (-11, -4)]), [6, 5.6, 4.6]), rock, deep=1, lit=1, glint=False)))
    layers.append(lined(band))
    return layers


def polite_shove() -> list[np.ndarray]:
    """Polite Shove: an open hand of stone, one step back, please. Then the hand bows, and so does the dust."""
    out = []
    for i, (x, turn) in enumerate(((2, -6), (17, 2), (30, 9), (35, 5), (23, 0), (18, 46), (6, 14))):
        img = frame()
        if i in (1, 2):
            for dy, long in ((-15, 12), (0, 16), (17, 10)):
                light(img, streak((x - 28 - long * 0.2, 34 + dy), (x - 15, 34 + dy), 2, 0.8), "hit", rim=False, heart=0)
        lay(img, palm((x, 34), turn))
        if i in (2, 3):  # the air in front of the palm moves aside
            for k, r in enumerate((15, 21) if i == 2 else (20, 25)):
                light(img, arc(x - 2, 28, r, r + 5, -52, 52, 2.6 - k - (i - 2) * 0.6, 0.5), "hit", rim=k == 0, heart=1 - k)
        if i in (2, 3, 4):
            for k, (dx, r) in enumerate(((0, 4.6), (10, 5), (20, 3.6))):
                puff(img, 34 + dx + (i - 2) * 3, FEET - 2 - (i - 2) * (k + 1), max(r - (i - 2) * 1.2, 1.4))
        if i in (5, 6):  # a small bow of dust
            lift = 0 if i == 5 else 5
            for px, py, r in ((50, 40, 4.2), (55, 45, 3.2), (57, 51, 2.4)):
                puff(img, px + lift * 0.6, py + lift * 0.4 + 2, r - lift * 0.34)
            crumbs(img, [(44, 57), (50, 58), (38, 58)], "dust")
        out.append(img)
    img = frame()
    puff(img, 57, 51, 1.6)
    crumbs(img, [(46, 57), (52, 55), (40, 58), (60, 48)], "dust")
    return out + [img]


# The Rootbound Idol ---------------------------------------------------------------------------------


def roots() -> list[np.ndarray]:
    """The ground opens, five roots break out of it around the target, and slowly they go back to where they slept."""
    out = []
    # foot, bow and tip of each root at its full height, far ones first
    grown = (((20, 58), (13, 40), (21, 25), (29, 21)), ((45, 58), (52, 38), (44, 22), (36, 19)), ((32, 61), (30, 52), (34, 44), (31, 35)), ((10, 61), (3, 46), (8, 31), (17, 28)), ((54, 61), (62, 47), (57, 33), (48, 31)))
    wide = (7, 7, 9, 7, 7)
    for i, up in enumerate((0, 0.34, 0.8, 1.0, 1.0, 0.72, 0.3, 0)):
        img = frame()
        if i < 7:
            cracks(img, max(i - 3, 0))
        dust = [(x + (x - C) * 0.07 * i, y, r - abs(i - 2) * 0.8) for x, y, r in ((16, 50, 5.4), (32, 47, 5), (48, 50, 5.4), (8, 58, 4), (25, 59, 3.4), (41, 59, 3.4), (56, 58, 4))]
        for x, y, r in dust[:3] if 0 < i < 6 else ():
            if r > 1:
                puff(img, x, y - i, r)
        for k, (points, w) in enumerate(zip(grown, wide)):
            h = min(up * (1 + 0.16 * ((k * 2) % 3 - 1)), 1)
            if h <= 0.05:
                continue
            fx, fy = points[0]
            shape = [(fx + (x - fx) * (0.5 + 0.5 * h), fy + (y - fy) * h) for x, y in points]
            if i in (3, 4):
                shape[-1] = (shape[-1][0] + (1 if i == 3 else -1), shape[-1][1] + (0 if i == 3 else 1))
            lay(img, [strand(SIZE, shape, [w, w * 0.86, w * 0.6, 1.6], "root_bark", "bark", ill=0.66, tip="root_ill" if i < 5 else "root_bark", offset=k * 5)])
            if h > 0.7:
                lay(img, [big_leaf(SIZE, shape[2], (200, -30, -20, 190, -10)[k], 7, 4.4, "mossy")])
        for x, y, r in dust[3:] if 0 < i < 5 else ():
            if r > 1:
                puff(img, x, y, r)
        if i in (1, 2, 3, 4):
            for k, (vx, vy) in enumerate(((-6, -17), (6, -19), (-10, -11), (11, -12), (1, -23))):
                t = i - 0.6
                x, y = C + vx * t * 1.1, FEET + vy * t + 5.2 * t * t
                if y < FEET + 3 and 1 < x < 62:
                    stone(img, x, y, k)
        if i > 4:
            for k, (x, y) in enumerate(((22, 30), (43, 26), (33, 40))[: 8 - i]):
                leaf(img, x + (i - 5) * (2 - k), y + (i - 5) * 11, k + i, "mossy")
            crumbs(img, [(14, 58), (27, 59), (38, 58), (50, 59)], "dust")
        out.append(img)
    return out


EFFECTS = {"en_vine_golem": regrow, "en_static_beetle": discharge, "en_dart_frog": lullaby, "en_cable_snake": coil, "en_stone_attendant": polite_shove, "boss_rootbound_idol": roots}


def main() -> None:
    for name, draw in EFFECTS.items():
        frames = draw()
        pixel.save(pixel.sheet([frames], len(frames)), f"effects/{name}.png")


if __name__ == "__main__":
    main()
