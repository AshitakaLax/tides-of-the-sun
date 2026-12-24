"""The two arms of roots that fight for the Rootbound Idol, and the Idol on the map.

The arms are fighters of their own and stand beside it: the left one before it and nearer to the party, the
right one behind it and a little darker. Rows: idle, attack, fallen, growing. The left arm whips over to the
right. The right arm is half hidden, so it pounds the ground. A fallen arm is a heap of loose roots, and while
it grows again there are green shoots in the heap.

On the map the Idol is bound (idle), or it sits among flowers and looks after the temple (freed).
"""

from __future__ import annotations

import json
import math

import numpy as np

import pixel
import steady
from clockwork import LINE, RAMP, ball, burst, bulk, flat, lined, poly, polar, tube, turned
from growth import flower, leaf, mass, smooth, strand, tufts
from make_boss_idol import AMBER, CHEEK, FERN, HAT, ILL, MOSS, PAINT, STONE
from rig import Point, Rig

SIZE = (64, 96)
GROUND = SIZE[1] - 1
Fingers = tuple[tuple[float, float, float], ...]  # angle at the knuckle, how far it bends, length


def slabs(back: bool, near: bool) -> list[np.ndarray]:
    """Floor stones that the root has pushed up."""
    ramp = "temple_stone" if near else "wet_stone"
    pieces = (([(8, 93), (12, 84), (22, 82), (25, 90)], [(40, 88), (45, 81), (55, 85), (56, 93)]) if back else
              ([(5, 95), (9, 89), (20, 90), (22, 95)], [(24, 95), (27, 90), (37, 90), (40, 95)], [(42, 95), (43, 89), (53, 88), (60, 95)]))
    out = []
    for points in pieces:
        mask = poly(SIZE, points)
        out.append(lined(bulk(mask, RAMP[ramp], deep=2, lit=2, glint=False)))
    return out


def claw(at: Point, turn: float, fingers: Fingers, near: bool, big: float = 1) -> list[np.ndarray]:
    """A hand made of roots: a knot, and long fingers that end in the grey violet of the Static."""
    bark, ill = ("root_bark", "root_ill") if near else ("root_far", "root_ill_far")
    layers = []
    for i, (a, bend, long) in enumerate(fingers):
        a += turn
        root = polar(at, a, 3 * big)
        joint = polar(root, a, long * 0.42 * big)
        knee = polar(joint, a + bend * 0.7, long * 0.36 * big)
        tip = polar(knee, a + bend * 1.5, long * 0.34 * big)
        layers.append(strand(SIZE, [root, joint, knee, tip], [6 * big, 5.4 * big, 4.2 * big, 1.4], bark, ill=0.5, tip=ill, offset=i * 4))
    layers.append(strand(SIZE, [polar(at, turn + 180, 3), polar(at, turn, 2)], [9 * big, 11 * big], bark, offset=6, soft=False))
    return layers


HANGING: Fingers = ((-46, 60, 22), (-16, 48, 25), (16, 36, 24), (50, 20, 20), (104, -40, 15))
OPEN: Fingers = ((-56, 44, 22), (-22, 34, 25), (12, 24, 25), (48, 10, 21), (106, -30, 16))
SPREAD: Fingers = ((-70, 20, 21), (-34, 14, 24), (2, 8, 25), (40, 2, 22), (104, -30, 17))
FLAT: Fingers = ((-70, 40, 19), (-40, 26, 22), (-12, 10, 20), (24, -8, 18), (120, -40, 14))
GRIP: Fingers = ((-42, 20, 18), (-16, 14, 21), (10, 6, 21), (34, -6, 18), (98, -40, 12))


def limb(spine: list[Point], hand: Point, turn: float, fingers: Fingers, near: bool, wide: float = 1, dust: Point | None = None, big: float = 1) -> np.ndarray:
    """A trunk of roots wound around one another, narrow at the wrist, with its hand at the end."""
    bark, ill = ("root_bark", "root_ill") if near else ("root_far", "root_ill_far")
    layers = slabs(True, near)
    layers.append(strand(SIZE, [(14, 95), (22, 85), spine[1]], [5, 7, 6], bark, offset=9))
    layers.append(strand(SIZE, [(50, 95), (43, 85), spine[1]], [5, 7, 6], bark, offset=2))
    line, widths = smooth([*spine, hand], [17 * wide, 14.6 * wide, 12.4 * wide, 10.4 * wide, 8.4 * wide, 7 * wide], 8)
    layers.append(strand(SIZE, line, widths, bark, soft=False))
    # A thinner root climbs around it once and lets its grey tip stand off.
    side = []
    n = len(line)
    for i in range(0, n - 5, 2):
        (px, py), (nx, ny) = line[max(i - 1, 0)], line[i + 1]
        d = math.sqrt((nx - px) ** 2 + (ny - py) ** 2) or 1
        off = steady.sin(i / n * 7.2 + 0.6) * widths[i] * 0.52
        side.append((line[i][0] - (ny - py) / d * off, line[i][1] + (nx - px) / d * off))
    end = polar(side[-1], turn - 100, 7)
    layers.append(strand(SIZE, [*side, end], [6 - 3.4 * k / len(side) for k in range(len(side))] + [1.4], bark, offset=13, ill=0.8, tip=ill))
    layers += claw(hand, turn, fingers, near, big)
    layers += slabs(False, near)
    out = pixel.stack(layers, LINE)
    if dust:
        burst(out, dust, 12, GROUND)
    return out


def heap(near: bool, breath: float = 0) -> list[np.ndarray]:
    """What is left when an arm falls: loose loops of root, limp fingers, no violet light in them."""
    bark = "root_bark" if near else "root_far"
    layers = slabs(True, near)
    runs = [([(12, 92), (10, 80), (24, 72), (38, 78), (40, 90)], [7, 9, 10, 9, 8]), ([(26, 93), (30, 80), (44, 74 - breath), (55, 82), (54, 93)], [8, 9, 9, 8, 6]),
            ([(3, 94), (12, 87), (27, 86), (42, 88), (52, 93)], [4, 8, 10, 9, 7]), ([(20, 94.4), (32, 90), (46, 90), (61, 94)], [6, 8, 7, 2.4])]
    for k, (points, widths) in enumerate(runs):
        layers.append(strand(SIZE, points, widths, bark, offset=k * 7))
    layers.append(strand(SIZE, [(26, 74), (18, 68 - breath), (11, 73), (9, 79)], [6, 5, 4, 2], bark, ill=0.7, tip="root_grey"))
    layers.append(strand(SIZE, [(50, 80), (59, 76 - breath), (62, 83)], [5, 4, 1.8], bark, ill=0.6, tip="root_grey"))
    return layers + slabs(False, near)


def shoots(high: float, sway: float, glow: int, near: bool) -> list[np.ndarray]:
    """Young green between the dead roots: this arm will be back."""
    layers = []
    leaves = "fern" if near else "vine_thick"
    for i, (x, y, tall, lean) in enumerate(((21, 78, 26, -4), (46, 78, 20, 6), (33, 82, 38, 2), (10, 86, 13, -3), (56, 87, 12, 3))):
        t = tall * high
        tip = (x + lean + sway * (0.6 + t * 0.05), y - t)
        mid = (x + lean * 0.2, y - t * 0.5)
        layers.append(strand(SIZE, [(x, y + 3), mid, tip], [4.6, 3.8, 2.4] if tall > 20 else [3.4, 2.8, 2], "vine_thick", "twist"))
        long = 6 + t * 0.14
        for k, share in enumerate((0.45, 0.74)):
            q = (x + (tip[0] - x) * share, y + (tip[1] - y) * share)
            if t > 10:
                layers.append(leaf(SIZE, q, (-28 if (i + k) % 2 else -152) + sway * 5, long, long * 0.6, leaves))
        for a in (-48, -132):
            layers.append(leaf(SIZE, tip, a + sway * 6, long * 0.9, long * 0.5, leaves))
        if i == 2:
            c = (tip[0], tip[1] - 2.4)
            layers.append(lined(flat(ball(SIZE, c, 2.8 + glow * 0.4), RAMP["moss"][2])))
            layers.append(flat(ball(SIZE, (c[0] - 0.4, c[1] - 0.4), 1.4 + glow * 0.4), RAMP["moss"][3]))
            layers.append(flat(ball(SIZE, (c[0] - 0.7, c[1] - 0.7), 0.7 + glow * 0.2), RAMP["moss"][4]))
    return layers


def arm(near: bool) -> list[list[np.ndarray]]:
    if near:
        idle = [limb([(32, 94), (26, 74), (20, 56), (23, 38), (32, 26)], (40, 23), 26, HANGING, True),
                limb([(32, 94), (26, 74), (20, 56), (23, 39), (32, 27)], (40, 25), 30, HANGING, True),
                limb([(32, 94), (27, 74), (21, 57), (24, 40), (32, 29)], (39, 27), 38, OPEN, True),
                limb([(32, 94), (26, 74), (20, 56), (23, 39), (31, 27)], (38, 25), 34, OPEN, True)]
        # It gathers, whips over and comes down flat on the ground.
        attack = [limb([(32, 94), (31, 76), (36, 58), (35, 44), (29, 37)], (24, 32), -100, SPREAD, True),
                  limb([(32, 94), (27, 73), (22, 53), (23, 38), (29, 30)], (36, 28), -4, SPREAD, True),
                  limb([(32, 94), (25, 76), (27, 60), (37, 54), (44, 64)], (44, 76), 90, FLAT, True, dust=(50, 94), big=1.05),
                  limb([(32, 94), (25, 75), (23, 58), (31, 46), (39, 46)], (44, 52), 72, HANGING, True)]
    else:
        idle = [limb([(36, 94), (28, 76), (17, 58), (12, 40), (17, 24)], (24, 17), 22, HANGING, False, 0.9),
                limb([(36, 94), (28, 76), (17, 58), (12, 41), (17, 25)], (24, 19), 26, HANGING, False, 0.9),
                limb([(36, 94), (27, 76), (16, 58), (11, 42), (15, 27)], (22, 21), 30, OPEN, False, 0.9),
                limb([(36, 94), (28, 76), (17, 58), (12, 41), (17, 25)], (24, 19), 26, OPEN, False, 0.9)]
        attack = [limb([(36, 94), (30, 76), (22, 60), (19, 44), (21, 33)], (23, 28), -80, SPREAD, False, 0.9),
                  limb([(36, 94), (29, 74), (27, 54), (24, 40), (20, 43)], (19, 51), 84, GRIP, False, 0.9),
                  limb([(36, 94), (31, 78), (28, 62), (21, 57), (19, 66)], (19, 77), 86, FLAT, False, 0.9, dust=(17, 94)),
                  limb([(36, 94), (29, 76), (23, 58), (19, 47), (19, 53)], (19, 60), 84, GRIP, False, 0.9)]
    fallen = [pixel.stack(heap(near, b), LINE) for b in (0, 0, 1, 1)]
    growing = [pixel.stack(heap(near) + shoots(h, s, g, near), LINE) for h, s, g in ((0.96, -1, 0), (0.98, -0.2, 1), (1.02, 0.9, 2), (1, 0.2, 1))]
    return [idle, attack, fallen, growing]


# On the map ----------------------------------------------------------------------------------------

F = (48, 48)
SMALL_EYES = {"ill": ("DDDD\nWVVD\nVVUD\n.LL.", "DDD\nWVD\nVUD\n.L."), "low": ("DDDD\nDDDD\nVVUD\n.LL.", "DDD\nDDD\nVUD\n.L."), "warm": ("DDDD\nVWVD\nVWVD\n.LL.", "DDD\nVWD\nVWD\n.L."), "shut": ("....\nD..D\n.DD.\n....", "...\nD.D\n.D.\n...")}


def small_hat(c: Point, bloom: bool, tilt: float = 0) -> tuple[list[np.ndarray], list[np.ndarray]]:
    at = lambda x, y: turned([(x, y)], c, tilt)[0]

    def petal(x: float, y: float, a: float, long: float, wide: float, tone: int) -> np.ndarray:
        points = turned([(0, -wide * 0.3), (long * 0.5, -wide / 2), (long * 0.85, -wide * 0.3), (long, 0), (long * 0.85, wide * 0.3), (long * 0.5, wide / 2), (0, wide * 0.3)], at(x, y), a + tilt)
        mask = poly(F, points)
        img = flat(mask, HAT[tone])
        pixel.paint(img, mask & ~pixel.shift(mask, 0, 1), HAT[min(tone + 1, 4)])
        pixel.paint(img, mask & ~pixel.shift(mask, 0, -1), HAT[tone - 1])
        return lined(img)

    back = [petal(-3, -2, 190, 15, 5, 2), petal(3, -2, -8, 15, 5, 2)]
    front = [petal(-4, 0, 172, 15.4, 5.6, 3), petal(4, 0, 8, 15.4, 5.6, 2), petal(-4, 1, 148, 12, 6, 3), petal(4, 1, 32, 12, 6, 1), petal(0, 0, 90, 5.4, 9, 2)]
    crown = tube(F, [at(-3.4, -2.4), at(3.4, -2.4)], [8.4, 8.4])
    front.append(lined(bulk(crown, HAT, deep=2, lit=2)))
    front.append(lined(flat(tube(F, [at(-7, 0.4), at(0, 2), at(7, 0.4)], [1.8, 1.8, 1.8]), RAMP["root_bark"][3])))
    front.append(lined(flat(tube(F, [at(0, -7), at(-2, -8.4)], [1.4, 1.2]) | tube(F, [at(0, -7), at(2.4, -8)], [1.4, 1.2]), FERN[2])))
    if bloom:
        spot = pixel.new(*F)
        flower(spot, *at(-5, 0.6), "open")
        front.append(spot)
    return back, front


def small(freed: bool, i: int) -> np.ndarray:
    f = Rig(*F)
    dy = (0, 0, 1, 1)[i]
    cx, cy = 23, 33 + (3 if freed else 0)
    layers: list[np.ndarray] = []
    root = lambda points, widths, ill=0.7: strand(F, points, widths, "root_bark", ill=ill)
    stone = lambda mask, at, r: lined(mass(mask, at, r, r, "temple_stone", (0.36, 0.8, 1.1)))
    hx, hy = 26, (18 if not freed else 21) + dy
    if not freed:
        layers += [root([(33, 38), (41, 41), (46, 46.4)], [5, 4.4, 2]), root([(12, 38), (5, 41), (1.6, 46.4)], [5, 4.4, 2]), root([(12, 30), (12, 19), (8, 12), (11, 5 + dy)], [4.4, 3.6, 2.8, 1.4], 0.45), root([(38, 30), (41, 21), (44, 15), (41.6, 9 + dy)], [3.6, 3, 2.4, 1.4], 0.45)]
    hat = small_hat((hx, hy - 7.4), freed, -3 if freed else 0)
    layers += hat[0]
    if freed:
        layers.append(stone(tube(F, [(29, 43), (37, 43.4)], [7.4, 7]), (33, 41), 9))
    layers.append(stone(tube(F, [(35, 29 + dy + (3 if freed else 0)), (39, 36 + (3 if freed else 0))], [6.4, 6]), (37, 32), 9))  # far arm
    body = poly(F, [(10, 30 + dy), (15, 25 + dy), (31, 25 + dy), (37, 31 + dy), (37, 41), (32, 46.6), (14, 46.6), (9, 40)]) if not freed else poly(F, [(9, 34 + dy), (14, 28 + dy), (30, 28 + dy), (36, 34 + dy), (36, 43), (32, 46.6), (12, 46.6), (8, 42)])
    img = mass(body, (cx, cy + 2), 16, 13, "temple_stone")
    apron = poly(F, [(18, 27 + dy), (33, 27 + dy), (36, 34), (35, 43), (17, 43), (15, 36)] if not freed else [(17, 30 + dy), (32, 30 + dy), (35, 36), (34, 46), (16, 46), (14, 38)]) & body
    pixel.paint(img, apron, PAINT[2])
    pixel.paint(img, apron & ~pixel.shift(apron, 4, 5), PAINT[3])
    pixel.paint(img, apron & ~pixel.shift(apron, 1, 0), STONE[4])
    pixel.paint(img, apron & ~pixel.shift(apron, -1, -1), PAINT[1])
    pixel.grid(img, 23, (36 if not freed else 39), "x...x\nxx.xx\n.xxx.\n..x..\nx.x.x\n.xxx.", {"x": STONE[4]})
    layers.append(lined(img))
    if not freed:
        for x in (18, 30):
            layers.append(stone(tube(F, [(x, 43), (x + 1.4, 45)], [8, 5.4]), (x, 42), 7))
        layers.append(stone(tube(F, [(12, 30 + dy), (10, 37)], [7, 6.4]), (11, 32), 8))
        layers += [root([(8, 40), (20, 38), (32, 35), (40, 28)], [4.8, 5, 4.6, 1.6], 0.74), root([(39, 41), (30, 33 + dy), (18, 30 + dy), (8, 33), (7, 26)], [4.8, 5, 4.6, 3.4, 1.4], 0.76)]
        layers += [root([(16, 39), (11, 44), (6, 46.4)], [5, 4, 2], 0.9), root([(24, 40), (23, 45), (19, 46.6)], [5, 4, 2], 0.9), root([(31, 40), (36, 44), (41, 46.4)], [5, 4, 2], 0.9)]
    else:  # it sits with its feet out, and its hand rests on the ground
        layers.append(stone(tube(F, [(16, 44), (27, 44)], [7.4, 7]), (20, 42), 9))
        for x, y in ((29.4, 42.6), (39.6, 41.6)):
            sole = tube(F, [(x, y - 2.6), (x, y + 1.6)], [6.4, 6.8])
            img = mass(sole, (x, y), 7, 8, "temple_stone", (0.3, 0.7, 1.1))
            pixel.grid(img, round(x) - 1, round(y) - 2, "xx.\n..x\n.x.", {"x": STONE[1]})
            layers.append(lined(img))
        layers.append(stone(tube(F, [(11, 33 + dy), (7, 40)], [7, 6.4]), (9, 35), 8))
        layers.append(stone(ball(F, (7.4, 42.6), 3.8), (7, 42), 5))
    # Head.
    skull = poly(F, [(hx - 10, hy - 6), (hx - 7, hy - 9), (hx + 7, hy - 9), (hx + 10, hy - 5), (hx + 10.4, hy + 3), (hx + 7, hy + 8), (hx - 6, hy + 8), (hx - 10, hy + 3)])
    layers.append(lined(mass(skull, (hx, hy), 12, 12, "temple_stone", (0.2, 0.7, 1.1))))
    beard = np.zeros((F[1], F[0]), bool)
    for x, y, long in ((-10, -2, 4), (-9.4, 3, 4), (-6, 8.6, 3.4), (-1, 10, 4), (4, 9.6, 3.6), (8.6, 6, 3), (10.4, 1, 3)):
        beard |= tube(F, [(hx + x, hy + y), (hx + x, hy + y + long)], [4, 1.8])
    layers.append(lined(tufts(beard, (hx, hy + 7), 13, 8, "mossy", 3, 1)))
    look = ("warm" if i != 2 else "shut") if freed else ("ill" if i != 2 else "low")
    ink = {"D": STONE[0], "L": STONE[4], "M": STONE[4], "S": STONE[1]} | dict(zip("UVW", (AMBER[1], AMBER[2], AMBER[4]) if freed else ILL[2:]))
    for rows, x in zip(SMALL_EYES[look], (hx - 5, hx + 4)):
        layers.append(f.grid(rows, ink, x, hy - 1, line=False))
    layers.append(f.grid(".M.\nMMS\nSDS", ink, hx, hy + 1, line=False))
    layers.append(f.grid("D....D\n.DDDD." if freed else ".DDDD.\nD....D", ink, hx - 2, hy + 5, line=False))
    for x, color in ((hx - 7, CHEEK), (hx + 6, CHEEK)):
        layers.append(flat(tube(F, [(x + 0.5, hy + 4), (x + 1.5, hy + 4)], [1.6, 1.6]), color))
    for a, b in ((((-6.4, -2), (-1.6, -3.4)), ((4, -3.4), (8, -2))) if not freed else (((-6.4, -3), (-1.6, -3)), ((4, -3), (8, -3)))):
        layers.append(flat(tube(F, [(hx + a[0], hy + a[1]), (hx + b[0], hy + b[1])], [1.8, 1.8]), MOSS[3]))
    layers += hat[1]
    if not freed:
        layers.append(root([(11, 30 + dy), (12, 25 + dy), (17, 23.4 + dy)], [4, 3.4, 1.6], 0.5))
    out = pixel.stack(layers, LINE)
    if freed:
        for x, y, look_, ramp in ((3, 44, "open", "orchid"), (44, 44, "open", "dawn_pink"), (11, 45.6, "small", "amber_glow"), (15, 31 + dy, "small", "orchid"), (35, 45.6, "small", "orchid")):
            flower(out, x, y, look_, ramp, "hearth" if ramp == "amber_glow" else "amber_glow")
    return out


def main() -> None:
    for side in ("left", "right"):
        name = f"enemies/boss_rootbound_idol_{side}_arm"
        pixel.save(pixel.sheet(arm(side == "left"), 4), f"{name}.png")
        (pixel.ASSETS / f"{name}.json").write_text(json.dumps({"frame": list(SIZE), "states": ["idle", "attack", "fallen", "growing"]}) + "\n")
    pixel.save(pixel.sheet([[small(freed, i) for i in range(4)] for freed in (False, True)], 4), "enemies/field_boss_rootbound_idol.png")
    (pixel.ASSETS / "enemies/field_boss_rootbound_idol.json").write_text(json.dumps({"frame": list(F), "states": ["idle", "freed"]}) + "\n")


if __name__ == "__main__":
    main()
