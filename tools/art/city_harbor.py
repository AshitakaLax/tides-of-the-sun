"""The harbor of Brass Quay: cranes with brass gears, a tall ship, boats, the wall of the quay, the
colored gutters of the Dyers, and the memorial of the ferry *Marigold*."""

from __future__ import annotations

import numpy as np

import palette
import pixel
import steady
from houses import LINE, RAMP, blend
from make_tiles_verbena import shadow
from townhouses import Town

SEA, TIMBER, WALL = RAMP["harbor"], RAMP["timber"], RAMP["terrace"]
DYES = {"rose": "bougain", "indigo": "blue", "saffron": "coral_gold"}


def ripples(img: np.ndarray, y: int, x0: int, x1: int, frame: int, broad: int = 9) -> None:
    """Broken foam where something stands in the water."""
    for x in range(x0, x1):
        if (x * 3 + frame * 5 + y) % broad < broad * 2 // 3:
            pixel.put(img, x, y, SEA[4])
        elif (x + frame) % 3:
            pixel.put(img, x, y, SEA[3])
        if (x * 3 + frame * 5 + y + 4) % broad < broad // 3:
            pixel.put(img, x, y + 1, SEA[3])


# Walls in the water --------------------------------------------------------------------------------

def quay_wall(frame: int) -> np.ndarray:
    """The wall under a stone quay, four tiles of it: iron rings, a ladder, weed at the tide line."""
    img = pixel.new(64, 16)
    pixel.rect(img, 0, 0, 64, 13, WALL[1])
    for y, h, off in ((0, 4, 0), (4, 4, 7), (8, 5, 3)):
        for x in range(-off, 64, 14):
            pixel.rect(img, x, y, 13, 1, blend(WALL[1], WALL[2], 0.7))
            pixel.rect(img, x + 13, y, 1, h, WALL[0])
        pixel.rect(img, 0, y + h - 1, 64, 1, blend(WALL[1], WALL[0], 0.6))
    weed = RAMP["leaf"]
    pixel.rect(img, 0, 9, 64, 4, blend(WALL[1], weed[1], 0.5))
    for x in range(64):
        if (x * 7) % 11 < 4:
            pixel.rect(img, x, 7 + x % 2, 1, 5, blend(weed[1], WALL[1], 0.3))
    iron = RAMP["iron"]
    for x in (28, 34):
        pixel.rect(img, x, 0, 1, 13, iron[2])
    for y in range(1, 13, 3):
        pixel.rect(img, 28, y, 7, 1, iron[3])
        pixel.rect(img, 28, y + 1, 7, 1, iron[0])
    pixel.grid(img, 6, 2, ".iii.\ni...i\ni...i\n.iii.", {"i": iron[3]})
    pixel.grid(img, 52, 2, ".iii.\ni...i\ni...i\n.iii.", {"i": iron[3]})
    pixel.rect(img, 0, 13, 64, 3, SEA[1])
    ripples(img, 12, 0, 64, frame)
    pixel.rect(img, 0, 14, 64, 1, blend(SEA[1], SEA[2], 0.5))
    return img


def pier_posts(frame: int) -> np.ndarray:
    """What holds a timber pier up: three posts with a ring of foam, and the dark between them."""
    img = pixel.new(48, 16)
    pixel.rect(img, 0, 0, 48, 5, blend(SEA[0], TIMBER[0], 0.5))
    pixel.rect(img, 0, 5, 48, 2, SEA[0])
    for x in range(0, 48):
        if (x + frame) % 4 < 2:
            pixel.put(img, x, 7, SEA[1])
    for x in (4, 21, 38):
        pixel.rect(img, x, 0, 6, 12, TIMBER[1])
        pixel.rect(img, x, 0, 1, 12, TIMBER[3])
        pixel.rect(img, x + 1, 0, 2, 12, TIMBER[2])
        pixel.rect(img, x + 5, 0, 1, 12, TIMBER[0])
        pixel.rect(img, x, 8, 6, 3, blend(TIMBER[1], RAMP["leaf"][1], 0.5))
        ripples(img, 11, x - 2, x + 8, frame, 7)
    return img


# Cranes --------------------------------------------------------------------------------------------

def _beam(f: Town, a: tuple[float, float], b: tuple[float, float], wide: float) -> np.ndarray:
    return f.limb([a, b], [wide, wide], "timber")


def crane(right: bool) -> np.ndarray:
    """A harbor crane on four legs. Its arm reaches over the water with a crate in a sling."""
    f = Town(8, 10)
    m = (lambda x: x) if right else (lambda x: f.w - x)
    line = lambda a, b, color: _dots(f, a, b, color)
    iron, rope = RAMP["iron"], RAMP["canvas"]
    layers = [
        _beam(f, (m(24), 154), (m(33), 78), 5), _beam(f, (m(66), 154), (m(56), 78), 5),  # the far legs
        _beam(f, (m(28), 126), (m(62), 126), 4), _beam(f, (m(28), 126), (m(59), 98), 3), _beam(f, (m(62), 126), (m(31), 98), 3),
        _beam(f, (m(30), 98), (m(60), 98), 4),
        _beam(f, (m(15), 156), (m(30), 80), 6.4), _beam(f, (m(75), 156), (m(60), 80), 6.4),
    ]
    feet = f.blank()
    for x in (15, 75):
        pixel.rect(feet, int(m(x)) - 6, 153, 12, 7, WALL[2])
        pixel.rect(feet, int(m(x)) - 6, 153, 12, 1, WALL[4])
        pixel.rect(feet, int(m(x)) - 6, 159, 12, 1, WALL[1])
    layers.append(f.layer(feet))
    # The house of the machinery, and the king post.
    deck = f.blank()
    x0 = int(min(m(20), m(70)))
    pixel.rect(deck, x0 - 2, 76, 54, 2, TIMBER[4])
    pixel.rect(deck, x0 - 2, 78, 54, 3, TIMBER[2])
    pixel.rect(deck, x0 - 2, 81, 54, 1, TIMBER[1])
    layers += [_beam(f, (m(45), 78), (m(45), 10), 6), f.layer(deck)]
    hut = f.blank()
    hx = int(min(m(20), m(38)))
    pixel.rect(hut, hx, 56, 19, 20, RAMP["wall_mint"][2])
    for k in range(hx, hx + 19, 4):
        pixel.rect(hut, k + 3, 56, 1, 20, RAMP["wall_mint"][1])
    pixel.rect(hut, hx + 4, 61, 10, 8, RAMP["wall_white"][3])
    layers += [f.layer(hut), f.sash(hx + 5, 61, 9, 9, dark=True), f.slope([(hx + 3, 47), (hx + 16, 47), (hx + 22, 57), (hx - 3, 57)], RAMP["roof"], ridge=False)]
    # The arm: two beams with a lattice between them.
    low, high = ((m(42), 66), (m(121), 24)), ((m(45), 52), (m(121), 20))
    for t in range(1, 8):
        a = [low[0][k] + (low[1][k] - low[0][k]) * t / 8 for k in (0, 1)]
        b = [high[0][k] + (high[1][k] - high[0][k]) * (t + 0.5) / 8 for k in (0, 1)]
        layers.append(_beam(f, tuple(a), tuple(b), 2))
    layers += [_beam(f, low[0], low[1], 3.6), _beam(f, high[0], high[1], 3)]
    layers += [line((m(45), 11), (m(120), 20), rope[2]), line((m(45), 11), (m(22), 55), rope[2]), line((m(45), 12), (m(84), 37), rope[1])]
    layers += [f.brass_gear(m(45), 12, 7, 8, 8), f.brass_gear(m(119), 23, 5.4, 8, 0, hole=False)]
    hook = f.blank()
    hx = int(m(119))
    pixel.rect(hook, hx, 28, 1, 50, rope[3])
    pixel.rect(hook, hx + 1, 28, 1, 50, rope[1])
    pixel.rect(hook, hx - 1, 76, 4, 4, iron[2])
    layers.append(f.layer(hook, line=False))
    layers += [line((hx, 80), (hx - 9, 92), rope[3]), line((hx + 1, 80), (hx + 8, 92), rope[3])]
    layers.append(f.grid(CRATE, palette.keys(**{"0123": "wood"}), hx - 8, 91))
    return f.done(layers, (45, 157, 34, 3))


def crane_gear(frame: int) -> np.ndarray:
    """The big wheel beside a crane's king post, which never stops. Its picture is laid over the crane:
    two columns in from the left for `crane`, three for `crane_left`."""
    f = Town(3, 7)
    return f.done([f.brass_gear(24, 14, 13, 12, frame * 30 / 4)])


def _dots(f: Town, a: tuple[float, float], b: tuple[float, float], color: str) -> np.ndarray:
    img = f.blank()
    pixel.paint(img, f.stroke(a, b), color)
    return img


CRATE = """
0000000000000000
0333333333333330
0322222222222210
0320111111110210
0322012222102210
0322201221022210
0322220110222210
0322220110222210
0322201221022210
0322012222102210
0320111111110210
0322222222222210
0111111111111110
0000000000000000
"""


def hoist() -> np.ndarray:
    """The small crane on the square: one post, one arm, a brass winch with a crank. A good thing to lean on."""
    f = Town(5, 7)
    rope = RAMP["canvas"]
    base = f.blank()
    pixel.rect(base, 12, 103, 30, 9, WALL[2])
    pixel.rect(base, 12, 103, 30, 1, WALL[4])
    pixel.rect(base, 12, 111, 30, 1, WALL[1])
    for x in (20, 31):
        pixel.rect(base, x, 105, 1, 6, WALL[1])
    layers = [_beam(f, (27, 106), (27, 8), 7), _beam(f, (27, 52), (62, 14), 4), _beam(f, (18, 12), (72, 12), 5), _beam(f, (27, 104), (15, 90), 4),
              _dots(f, (28, 4), (70, 10), rope[2]), f.layer(base), f.brass_gear(27, 12, 6, 8, 4),
              f.brass_gear(27, 76, 10, 11, 5), f.brass_gear(38, 85, 6, 8, 12)]
    line = f.blank()
    pixel.rect(line, 68, 14, 1, 42, rope[3])
    pixel.rect(line, 69, 14, 1, 42, rope[1])
    layers += [line, f.brass_gear(68, 13, 4.4, 7, 0, hole=False), f.limb([(39, 85), (47, 80)], [2, 2], "iron"), f.limb([(47, 80), (52, 80)], [2.6, 2.6], "wood")]
    layers.append(f.net([(60, 60), (68, 53), (77, 60), (76, 73), (69, 78), (61, 73)]))
    for x, y, ramp in ((62, 63, "coral_gold"), (68, 65, "leaf"), (65, 69, "roof"), (70, 71, "coral_gold")):
        layers.insert(-1, f.limb([(x + 2, y + 2)], [6], ramp))
    return f.done(layers, (30, 109, 20, 3))


# Ships and boats -----------------------------------------------------------------------------------

def tall_ship(frame: int = 0) -> np.ndarray:
    """A trader with three masts, sails furled, waiting for a crew that remembers where it was going."""
    f = Town(16, 14)
    w, c, r = RAMP["wood"], RAMP["wall_cream"], RAMP["canvas"]
    layers = []
    # Rigging first, then the masts with their yards.
    ropes = f.blank()
    masts = ((66, 14), (124, 4), (182, 20))
    for x, top in masts:
        for side in (-1, 1):
            foot = x + side * 22
            for k in (0, 5, 10):
                pixel.paint(ropes, f.stroke((x, top + 34), (foot - side * k, 176)), w[1])
            for y in range(top + 60, 174, 7):
                reach = 22 * (y - top - 34) / (142 - top)
                pixel.rect(ropes, int(x + (side * reach if side < 0 else side * reach * 0.55)), y, max(2, int(reach * 0.45)), 1, w[1])
    pixel.paint(ropes, f.stroke((6, 146), (66, 22)) | f.stroke((66, 18), (124, 8)) | f.stroke((124, 8), (182, 24)) | f.stroke((182, 26), (240, 158)) | f.stroke((14, 150), (66, 60)), w[1])
    for x, top in masts:
        layers.append(f.limb([(x, 182), (x, top + 40)], [6, 5], "timber"))
        layers.append(f.limb([(x, top + 44), (x, top)], [4, 3], "timber"))
        for y, reach in ((top + 14, 17), (top + 40, 24), (top + 74, 28)):
            layers.append(f.limb([(x - reach, y), (x + reach, y)], [3, 3], "timber"))
            roll = [(x - reach + 3, y + 3), (x - reach / 2, y + 5), (x, y + 4), (x + reach / 2, y + 5), (x + reach - 3, y + 3)]
            layers.append(f.limb(roll, [4, 7, 6, 7, 4], "wall_white"))
            ties = f.blank()
            for k in range(-2, 3):
                pixel.rect(ties, int(x + k * reach * 0.36), y - 1, 1, 9, r[1])
            layers.append(ties)
        nest = f.blank()
        pixel.rect(nest, x - 6, top + 50, 13, 5, TIMBER[2])
        pixel.rect(nest, x - 7, top + 49, 15, 1, TIMBER[4])
        layers.append(f.layer(nest))
    for (x, top), ramp in zip(masts, ("coral_pink", "teal", "coral_gold")):
        wave = (0, 1, 0, -1)[frame]
        layers.append(f.cloth([(x + 1, top - 3), (x + 12, top - 1 + wave), (x + 22, top - 3 - wave), (x + 13, top + 4 + wave), (x + 1, top + 5)], ramp))
    # The hull, bow to the left.
    hull = pixel.poly(f.w, f.h, [(10, 160), (30, 172), (80, 178), (150, 178), (206, 170), (244, 154), (242, 188), (232, 212), (44, 212), (26, 196)])
    img = f.blank()
    pixel.paint(img, hull, w[2])
    rim = lambda k: pixel.shift(hull, 0, k)
    pixel.paint(img, hull & ~rim(2), w[4])
    pixel.paint(img, hull & rim(2) & ~rim(4), w[1])
    pixel.paint(img, hull & rim(9) & ~rim(18), RAMP["wall_mint"][2])
    pixel.paint(img, hull & rim(9) & ~rim(10), RAMP["wall_mint"][3])
    pixel.paint(img, hull & rim(17) & ~rim(18), RAMP["wall_mint"][1])
    pixel.paint(img, hull & rim(18) & ~rim(20), c[3])
    pixel.paint(img, hull & rim(20) & (f.yy % 5 == 1), w[1])
    pixel.paint(img, hull & rim(20) & (f.yy % 5 == 2) & ((f.xx + f.yy * 7) % 31 < 9), w[3])
    pixel.paint(img, hull & (f.yy > 204), blend(w[1], RAMP["leaf"][1], 0.35))
    layers.append(f.layer(img))
    ports = f.blank()
    for i, x in enumerate(range(52, 214, 23)):
        y = 191 + round(((x - 116) / 40) ** 2 * -0.9)
        pixel.rect(ports, x, y, 7, 6, RAMP["brass"][2])
        pixel.rect(ports, x + 1, y + 1, 5, 4, RAMP["blue"][0])
        pixel.put(ports, x + 2, y + 2, RAMP["cyan"][2])
    layers.append(f.layer(ports))
    # The cabin at the stern, its windows, and a brass lantern. The bowsprit and a figurehead of a hare.
    cabin = pixel.poly(f.w, f.h, [(198, 156), (246, 146), (246, 160), (206, 173), (196, 173)])
    img = f.blank()
    pixel.paint(img, cabin, RAMP["wall_coral"][2])
    pixel.paint(img, cabin & ~pixel.shift(cabin, 0, 3), w[4])
    layers.append(f.layer(img))
    for x, y in ((206, 161), (217, 159), (228, 156)):
        layers.append(f.sash(x, y, 7, 7))
    layers += [f.limb([(18, 164), (-6, 146)], [5, 3], "timber"), f.lamp(243, 138),
               f.grid("3...3.\n33.33.\n.3233.\n.33333\n.33233\n..3332\n..2322\n...222\n....22", palette.keys(**{"0123": "brass"}), 8, 162)]
    chain = _dots(f, (24, 178), (12, 214), RAMP["iron"][1])
    pixel.paint(chain, f.stroke((25, 178), (13, 214)) & ((f.yy % 3) < 2), RAMP["iron"][3])
    layers.append(chain)
    out = f.done(layers)
    pixel.over(ropes, out)  # ropes are thin: they get no outline
    out = ropes
    ripples(out, 211, 40, 236, frame)
    ripples(out, 214, 52, 226, (frame + 2) % 4, 13)
    pixel.rect(out, 60, 217, 26, 1, SEA[3])
    pixel.rect(out, 120, 218, 40, 1, SEA[3])
    pixel.rect(out, 186, 217, 20, 1, SEA[3])
    return out


def rowboat(ramp: str, load: str, frame: int) -> np.ndarray:
    """A small boat on the water. It rocks a pixel, and the water licks at it."""
    f = Town(3, 2)
    w, p = RAMP["wood"], RAMP[ramp]
    up = (0, 0, 1, 1)[frame]
    hull = pixel.poly(f.w, f.h, [(1, 9), (10, 16), (26, 18), (42, 16), (47, 11), (44, 24), (38, 29), (12, 29), (5, 24)])
    top = pixel.poly(f.w, f.h, [(1, 9), (10, 6.6), (26, 6), (42, 8), (47, 11), (42, 16), (26, 18), (10, 16)])
    inner = pixel.poly(f.w, f.h, [(5, 9.6), (12, 8.6), (26, 8), (41, 9.6), (44, 11.2), (40, 14.4), (26, 16), (12, 14.4)])
    img = f.blank()
    pixel.paint(img, hull, p[2])
    pixel.paint(img, hull & pixel.shift(top, 0, 3), RAMP["wall_white"][3])
    pixel.paint(img, hull & (f.yy > 24), p[1])
    pixel.paint(img, hull & (f.yy == 22) & (f.xx < 24), p[3])
    pixel.paint(img, top, w[3])
    pixel.paint(img, top & ~pixel.shift(top, 0, 1), w[4])
    pixel.paint(img, inner, "#53302f")
    pixel.paint(img, inner & (f.yy > 12), w[1])
    layers = [f.layer(img)]
    if load == "oars":
        seats = f.blank()
        for x in (14, 30):
            pixel.rect(seats, x, 8, 4, 7, w[3])
            pixel.rect(seats, x + 3, 8, 1, 7, w[1])
        layers += [f.layer(seats), f.limb([(10, 12), (40, 6)], [1.8, 1.8], "wood"), f.cloth([(38, 4), (45, 2), (46, 5.6), (39, 8)], ramp)]
    elif load == "flowers":
        for x, color in ((10, "coral_gold"), (19, "coral_pink"), (28, "wall_white"), (36, "coral_gold")):
            layers.append(f.creeper([(x + 2, 9, 5)], color, x))
    else:
        for x in (12, 22, 32):
            layers.append(f.limb([(x + 2, 11)], [8], "coral_gold" if x == 22 else "roof"))
    out = f.done(layers)
    out = pixel.move(out, 0, up)
    out[29:] = 0
    ripples(out, 28, 4, 46, frame)
    return out


def fishing_boat(frame: int) -> np.ndarray:
    """A lugger with a coral sail half down, nets over the rail and a lantern for the night catch."""
    f = Town(5, 6)
    w, p = RAMP["wood"], RAMP["blue"]
    hull = pixel.poly(f.w, f.h, [(1, 62), (12, 70), (40, 73), (66, 70), (78, 60), (74, 82), (66, 92), (16, 92), (6, 80)])
    img = f.blank()
    pixel.paint(img, hull, p[2])
    pixel.paint(img, hull & ~pixel.shift(hull, 0, 2), w[4])
    pixel.paint(img, hull & pixel.shift(hull, 0, 2) & ~pixel.shift(hull, 0, 5), RAMP["wall_white"][3])
    pixel.paint(img, hull & (f.yy > 84), p[1])
    pixel.paint(img, hull & (f.yy == 80), p[1])
    layers = [_dots(f, (40, 6), (4, 62), w[1]), _dots(f, (40, 6), (76, 60), w[1]), f.limb([(40, 74), (40, 4)], [4, 3], "timber"),
              f.cloth([(42, 22), (66, 30), (68, 58), (62, 63), (42, 60)], "wall_coral", folds=[((44, 34), (66, 42)), ((44, 46), (67, 53))]),
              f.limb([(38, 21), (69, 30)], [3, 3], "timber"), f.limb([(38, 62), (70, 60)], [3, 3], "timber"),
              f.cloth([(41, 3), (52, 1), (50, 7), (41, 8)], "coral_gold")]
    cabin = f.blank()
    pixel.rect(cabin, 13, 54, 17, 16, RAMP["wall_white"][3])
    pixel.rect(cabin, 26, 54, 4, 16, RAMP["wall_white"][2])
    pixel.rect(cabin, 11, 51, 21, 3, RAMP["wall_mint"][2])
    layers += [f.layer(cabin), f.sash(17, 57, 8, 8), f.layer(img), f.net([(46, 72), (64, 70), (62, 82), (54, 86), (48, 80)], [(48, 72), (56, 71)]), f.lamp(68, 52)]
    out = f.done(layers)
    out[92:] = 0
    ripples(out, 91, 6, 75, frame)
    return out


# The Dyers' water ----------------------------------------------------------------------------------

def gutter_across(ramp: str, frame: int) -> np.ndarray:
    """A stone channel in the street with colored water in it, four tiles long."""
    img, r = pixel.new(64, 16), RAMP[ramp]
    cob = RAMP["cobble"]
    pixel.rect(img, 0, 3, 64, 1, cob[1])
    pixel.rect(img, 0, 4, 64, 2, WALL[3])
    pixel.rect(img, 0, 6, 64, 1, cob[0])
    pixel.rect(img, 0, 7, 64, 5, r[2])
    pixel.rect(img, 0, 7, 64, 1, r[1])
    pixel.rect(img, 0, 12, 64, 1, WALL[4])
    pixel.rect(img, 0, 13, 64, 1, WALL[1])
    for x in range(7, 64, 16):
        pixel.rect(img, x, 4, 1, 2, WALL[1])
        pixel.rect(img, x, 12, 1, 1, WALL[1])
    for x, y in ((3, 9), (19, 10), (30, 8), (44, 10), (55, 9)):
        for k in range(6):
            pixel.put(img, (x + k + frame * 4) % 64, y, r[3])
        pixel.put(img, (x + 6 + frame * 4) % 64, y, RAMP["wall_white"][3])
    return img


def gutter_down(ramp: str, frame: int) -> np.ndarray:
    """The same, running toward us."""
    img, r = pixel.new(16, 64), RAMP[ramp]
    cob = RAMP["cobble"]
    for x, w, shade in ((2, 1, cob[1]), (3, 2, WALL[4]), (5, 1, cob[0]), (6, 5, r[2]), (6, 1, r[1]), (11, 2, WALL[3]), (13, 1, WALL[1])):
        pixel.rect(img, x, 0, w, 64, shade)
    for y in range(7, 64, 16):
        pixel.rect(img, 3, y, 2, 1, WALL[1])
        pixel.rect(img, 11, y, 2, 1, WALL[1])
    for x, y in ((8, 2), (9, 17), (7, 30), (9, 43), (8, 55)):
        for k in range(6):
            pixel.put(img, x, (y + k + frame * 4) % 64, r[3])
        pixel.put(img, x, (y + 6 + frame * 4) % 64, RAMP["wall_white"][3])
    return img


def spout(ramp: str, frame: int) -> np.ndarray:
    """A stone mouth in a wall that lets the dye water out."""
    img, r = pixel.new(16, 32), RAMP[ramp]
    pixel.grid(img, 2, 2, "..eeeeeee..\n.e33333332.\ne3322222321\ne32k222k221\ne3222222221\ne322kkk2221\n.e2kkkkk21.\n.12kkkkk21.\n..1111111..", {"e": WALL[4], "3": WALL[3], "2": WALL[2], "1": WALL[1], "k": WALL[0]})
    out = pixel.outline(img, LINE)
    pixel.rect(out, 5, 9, 5, 23, r[2])
    pixel.rect(out, 5, 9, 1, 23, r[3])
    pixel.rect(out, 9, 9, 1, 23, r[1])
    for k in range(3):
        y = 10 + (k * 8 + frame * 2) % 20
        pixel.rect(out, 7, y, 1, 4, RAMP["wall_white"][3])
    pixel.rect(out, 3 + frame % 2, 30, 9 - frame % 2, 1, RAMP["wall_white"][3])
    return out


def dye_in_water(frame: int) -> np.ndarray:
    """Where the gutters end: they fall down the quay wall, and three ribbons of color that will not mix
    run out into the bay."""
    img = pixel.new(64, 64)
    for i, name in enumerate(("bougain", "coral_gold", "blue")):
        r, x0 = RAMP[name], 5 + i * 16
        for y in range(13):  # the fall
            for k in range(6):
                pixel.put(img, x0 + k, y, r[1] if k == 5 else r[3] if (y - frame * 3 + k * 5) % 11 < 3 and k in (1, 3) else r[2])
        pixel.rect(img, x0 - 2 + frame % 2, 13, 9, 1, SEA[4])
        pixel.rect(img, x0 - 1 - frame % 2, 14, 9, 1, r[3])
        for y in range(48):
            t = y / 47
            sway = round(3 * steady.sin((y + frame * 3 + i * 9) / 7.0) * min(1.3, y / 9) * (0.3 + t))
            wide = 8 - round(3 * t)
            for k in range(wide):
                x = x0 - 1 + sway + k
                if t > 0.45 and (x + y + frame) % 2 and t > 0.45 + ((x * 5 + y * 3) % 7) / 14:
                    continue
                if t > 0.9 and (x + y) % 3:
                    continue
                pixel.put(img, x, y + 15, r[2] if (k > 1 and (y + frame * 2 + k) % 9 > 1) else palette.mix(r[2], SEA[3], 0.45))
    return img


# The memorial --------------------------------------------------------------------------------------

def memorial() -> np.ndarray:
    """The wheel of the *Marigold* in bronze, on a stone with a list of names. Somebody left fresh flowers."""
    f = Town(3, 5)
    b, v, gold = RAMP["dredge"], RAMP["verdigris"], RAMP["coral_gold"]
    cx, cy = 24, 27
    dx, dy = f.xx + 0.5 - cx, f.yy + 0.5 - cy
    far, angle = steady.hypot(dx, dy), np.degrees(steady.arctan2(dy, dx)) % 45
    wheel = f.blank()
    spokes = (far < 22) & (np.minimum(angle, 45 - angle) * np.maximum(far, 1) * 0.01745 < 1.3)
    knobs = (far > 17) & (far < 23) & (np.minimum(angle, 45 - angle) * far * 0.01745 < 2)
    ring = (far > 11.6) & (far < 16.4)
    body = spokes | knobs | ring | (far < 5)
    pixel.paint(wheel, body, b[2])
    pixel.paint(wheel, body & (dx + dy < -6), b[3])
    pixel.paint(wheel, body & (dx + dy > 9), b[1])
    pixel.paint(wheel, ring & (far < 12.8), b[1])
    pixel.paint(wheel, ring & ((f.xx * 5 + f.yy * 3) % 13 < 2), v[2])
    pixel.paint(wheel, (far < 5) & (far > 3.2), b[1])
    pixel.paint(wheel, far < 1.8, b[4])
    stone = f.blank()
    pixel.rect(stone, 8, 47, 32, 3, WALL[4])
    pixel.rect(stone, 9, 50, 30, 23, WALL[3])
    pixel.rect(stone, 34, 50, 5, 23, WALL[2])
    pixel.rect(stone, 9, 50, 30, 1, WALL[1])
    pixel.rect(stone, 5, 73, 38, 6, WALL[3])
    pixel.rect(stone, 5, 73, 38, 1, WALL[4])
    pixel.rect(stone, 5, 78, 38, 1, WALL[1])
    plate = f.blank()
    pixel.rect(plate, 13, 53, 22, 17, b[1])
    pixel.rect(plate, 13, 53, 22, 1, b[3])
    pixel.rect(plate, 13, 53, 1, 17, b[2])
    for k in range(7):
        n = (7, 6, 8, 5, 7, 6, 7)[k]
        pixel.rect(plate, 15, 55 + k * 2, n, 1, b[3])
        if k < 6:
            pixel.rect(plate, 25, 55 + k * 2, n - 1, 1, b[3])
    pixel.rect(plate, 15, 67, 9, 1, b[4])  # the last name
    flowers = f.blank()
    for i, (x, y) in enumerate(((4, 72), (9, 74), (13, 72), (18, 75), (23, 73), (28, 75), (33, 72), (38, 74), (42, 72))):
        pixel.rect(flowers, x, y + 2, 1, 3, RAMP["leaf"][2])
        pixel.rect(flowers, x - 1, y - 1, 3, 3, gold[2] if i % 3 else RAMP["amber"][2])
        pixel.put(flowers, x, y - 1, gold[3])
        pixel.put(flowers, x - 1, y, gold[3])
        pixel.put(flowers, x + 1, y + 1, gold[1])
    jar = f.grid(".ggg.\nggggg\n.www.\n.wWw.\n.wWw.\n.www.", {"g": gold[2], "w": RAMP["cyan"][1], "W": RAMP["cyan"][3]}, 20, 71)
    return f.done([f.limb([(24, 48), (24, 40)], [7, 6], "dredge"), f.layer(wheel), f.layer(stone), f.layer(plate), f.layer(flowers), jar], (27, 77, 21, 3))


def city_skiff() -> np.ndarray:
    """The family skiff, moored in a city harbor."""
    import make_tiles_verbena as cay
    out = cay.skiff()
    s, d = RAMP["shallow"], RAMP["harbor"]
    for color, other in ((s[4], d[4]), (s[3], d[3])):
        same = (out[..., :3] == np.array(pixel.rgb(color))).all(axis=2) & (np.arange(32)[:, None] > 29) & (out[..., 3] > 0)
        pixel.paint(out, same, other)
    return out


def shaded(img: np.ndarray, *where: float) -> np.ndarray:
    return shadow(img, *where)
