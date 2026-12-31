"""What stands in the Warm Beaker: a kitchen in a laboratory, and beds for people who fall asleep on their feet.
`make_tiles_glasswater_interior.py` puts it on a page.
"""

from __future__ import annotations

import numpy as np

import pixel
import steady
from glass_furniture import (BLUE, BOARD, BRASS, COPPER, GLASS, HAIR, INK, PANEL, PAPER, PLAN, ROSE, SEAL, SKIN, SKIN_BROWN, SLATE, TEAL, WALNUT, WOOD,
                             chalk, curve, dashes, placer)
from houses import RAMP, blend
from rooms import AMBER, IRON, LEATHER, RED, STEEL, Room
from tiles import Page

CHALK = "#eef6ec"
PANE = "#d2efe6"  # thin glass
COFFEE = "#5a3a2e"
SOUPS = (("#e0563f", "#f58561"), ("#f0a040", "#ffcf7a"), ("#7fb04a", "#bcdc80"), ("#c25a86", "#eda9c0"), ("#e8d49a", "#fbf0c8"))
FLASK = """
..ww..
..wg..
..wg..
.wggG.
wgggGG
wssssG
sSssss
sSssss
.ssss.
"""


def flask(f: Room, x: int, y: int, soup: tuple[str, str]) -> np.ndarray:
    """Six wide and nine high. It was a chemist's, and before lunch it still is."""
    return f.grid(FLASK, {"w": "#f6fffb", "g": PANE, "G": "#a9d8cc", "s": soup[0], "S": soup[1]}, x, y)


def soup_wall(frame: int) -> np.ndarray:
    """Five soups, each over its own flame, and a coil of glass in which something is becoming clearer."""
    f, b = Room(4, 2), BRASS
    layers = [f.paint((1, 24, 62, 3, STEEL[2]), (1, 24, 62, 1, STEEL[3]), (1, 26, 62, 1, STEEL[1]), (3, 5, 1, 19, b[2]), (60, 5, 1, 19, b[2]), (3, 5, 58, 1, b[3]))]
    for k, soup in enumerate(SOUPS):
        x, beat = 6 + k * 9, (frame + k) % 4
        layers += [f.paint((x, 20, 6, 1, IRON[2]), (x + 2, 23, 2, 1, b[2])), f.paint((x + 2, 6, 1, 5, PANE), line=False), flask(f, x, 11, soup)]
        if beat < 2:
            layers.append(f.dots([(x + 2 + beat, 18 - beat, "#ffffff"), (x + 3, 14, "#ffffff")]))
        layers.append(f.dots([(x + 2, 22, AMBER[3]), (x + 3, 22, AMBER[2]), (x + 2 + beat % 2, 21, AMBER[4])]))
    coil = [f.fill((f.oval(55, 9 + k * 3, 4, 2) & ~f.oval(55, 9 + k * 3, 3, 1), PANE), line=False) for k in range(4)]
    glass = f.paint((52, 20, 6, 4, "#eefaf4"), (52, 22, 6, 2, "#f5d98a"), (52, 20, 1, 4, "#ffffff"))
    return f.end([*layers, *coil, glass, f.dots([(55, 18 + frame, "#f5d98a")])])


def stove(frame: int) -> np.ndarray:
    """White enamel, meant for melting glass. A pot that is never empty, and one covered bowl for somebody who is late."""
    f, p, b, c = Room(2, 2), PANEL, BRASS, COPPER
    body = f.paint((1, 16, 30, 15, p[2]), (1, 13, 30, 4, p[3]), (1, 13, 30, 1, p[4]), (1, 17, 30, 1, p[1]), (30, 17, 1, 13, p[1]), (1, 29, 30, 2, p[1]), (3, 30, 3, 2, IRON[1]), (26, 30, 3, 2, IRON[1]), (2, 19, 28, 1, b[3]))
    door = f.paint((5, 21, 13, 7, IRON[1]), (6, 22, 11, 5, "#8a3a20"))
    flame = pixel.new(f.w, f.h)
    for k in range(11):
        tall = 2 + (k * 3 + frame * 2) % 3
        pixel.rect(flame, 6 + k, 27 - tall, 1, tall, AMBER[2])
        pixel.rect(flame, 6 + k, 28 - tall, 1, tall - 1, AMBER[3])
    knobs = f.paint((21, 22, 3, 3, b[3]), (26, 22, 3, 3, b[3]), (21, 26, 8, 1, p[0]))
    side = f.oval(11, 12, 7, 3.4) | f.box(4, 6, 14, 6)
    pot = f.merge([f.fill((side, c[2]), (side & (f.xx < 8), c[3]), (side & (f.xx > 14), c[1])), f.fill((f.oval(11, 6, 7, 2.4), c[3]), (f.oval(11, 6, 5.6, 1.5), SOUPS[1][0]), (f.oval(9, 5.8, 2, 0.8), SOUPS[1][1]))])
    grip = f.paint((2, 7, 2, 2, IRON[2]), (18, 7, 2, 2, IRON[2]))
    bowl = f.merge([f.paint((22, 10, 8, 4, TEAL[2]), (22, 10, 8, 1, TEAL[3]), (23, 13, 6, 1, TEAL[1])), f.paint((22, 8, 8, 2, p[3]), (25, 7, 2, 1, p[4]))])
    steam = f.dots([(8 + k * 3 + (frame + k) % 2, 4 - (frame + k * 2) % 4, "#ffffff") for k in range(3)])
    return f.end([body, door, f.layer(flame, line=False), knobs, grip, pot, bowl, f.layer(steam, line=False)], (18, 31, 14, 1))


def beaker_counter() -> np.ndarray:
    """A bench for experiments. One tap is for gas, the other for tea, and the bell is for Osei."""
    f, p, b = Room(5, 2), PANEL, BRASS
    top = f.paint((1, 13, 78, 7, p[3]), (1, 13, 78, 1, p[4]), (1, 19, 78, 1, p[1]))
    front = f.paint((2, 20, 76, 11, GLASS[2]), (2, 20, 76, 1, p[0]), (2, 30, 76, 1, GLASS[0]), (77, 21, 1, 9, GLASS[1]))
    boxes = pixel.new(f.w, f.h)
    for k in range(5):
        pixel.rect(boxes, 4 + k * 15, 22, 13, 7, GLASS[3])
        pixel.rect(boxes, 5 + k * 15, 23, 12, 6, blend(GLASS[2], GLASS[1], 0.35))
    tap = f.merge([f.paint((8, 6, 2, 10, b[2]), (8, 6, 1, 10, b[4]), (8, 5, 6, 2, b[3]), (12, 7, 2, 2, b[2]), (6, 9, 2, 1, RED[2])), f.paint((5, 15, 11, 2, IRON[1]), (6, 15, 9, 1, IRON[0]))])
    mugs = [f.paint((x, 10, 6, 7, PANE), (x, 10, 1, 7, "#f6fffb"), (x + 1, 12, 5, 5, "#8a4a2a"), (x, 9, 7, 1, "#f6fffb"), (x + 5, 14, 1, 1, "#f6fffb")) for x in (20, 28)]
    bread = f.merge([f.paint((46, 15, 14, 3, WOOD[1]), (46, 15, 14, 1, WOOD[2])), f.fill((f.oval(53, 13, 6, 3.4), "#b9743a"), (f.oval(52, 12, 4.6, 2), "#dfa35c")), f.dots([(50, 12, "#8a4a2a"), (53, 12, "#8a4a2a"), (56, 13, "#8a4a2a")])])
    bell = f.paint((66, 13, 6, 4, b[2]), (66, 13, 3, 2, b[4]), (68, 12, 2, 1, b[3]), (65, 17, 8, 1, b[1]))
    seal = f.grid(SEAL, {"b": b[3], "w": p[4], "s": b[4]}, 36, 21, line=False)
    return f.end([front, f.layer(boxes, line=False), seal, top, tap, *mugs, bread, bell], (42, 31, 38, 1))


def plate_rack() -> np.ndarray:
    """Room for two dozen plates. Half of them are out, all over the city, with crumbs on them, and he counts."""
    f, w, p = Room(3, 2), WALNUT, PANEL
    case = f.paint((1, 4, 46, 22, w[2]), (1, 4, 46, 1, w[3]), (3, 6, 42, 10, w[0]), (3, 18, 24, 6, w[0]), (1, 25, 46, 1, w[1]))
    slots = pixel.new(f.w, f.h)
    for k in range(14):
        pixel.rect(slots, 4 + k * 3, 6, 1, 10, w[2])
    for k in range(8):
        pixel.rect(slots, 4 + k * 3, 18, 1, 6, w[2])
    plates = [f.paint((x, y, 2, h, p[3]), (x, y, 1, h, p[4]), (x + 1, y + h // 2 - 1, 1, 2, BLUE[3])) for x, y, h in ((5, 7, 9), (8, 7, 9), (11, 7, 9), (20, 7, 9), (32, 7, 9), (41, 7, 9), (5, 18, 6), (17, 18, 6))]
    slate = f.paint((29, 17, 16, 8, BOARD[0]), (29, 17, 16, 1, BOARD[2]))
    return f.end([case, f.layer(slots, line=False), *plates, slate, chalk(f, "-14", 32, 19, CHALK)])


def menu_board() -> np.ndarray:
    """Today's menu, balanced on both sides: carrot plus onion plus time gives soup."""
    f = Room(3, 2)
    c = CHALK
    board = f.paint((1, 4, 46, 21, WOOD[1]), (1, 4, 46, 1, WOOD[3]), (3, 6, 42, 17, BOARD[0]), (3, 6, 42, 1, BOARD[1]), (2, 24, 44, 2, WOOD[2]), (8, 23, 4, 1, c), (15, 23, 3, 1, ROSE[3]))
    carrot = f.grid(".g.g\n..g.\n.oo.\n.oo.\n.o..\no...", {"g": GLASS[2], "o": AMBER[2]}, 5, 9, line=False)
    onion = f.grid("..w..\n.www.\nwwRww\nwRwRw\n.www.", {"w": c, "R": ROSE[3]}, 15, 10, line=False)
    bowl = f.grid(".s..s..\n..s..s.\n.s..s..\nwwwwwww\nwooooow\n.wwwww.\n..www..", {"s": ROSE[3], "w": c, "o": AMBER[3]}, 36, 8, line=False)
    dust = f.fill((f.box(3, 7, 42, 16) & ((f.xx * 3 + f.yy * 11) % 37 == 0), BOARD[2]), line=False)
    dim = blend(BOARD[0], c, 0.6)
    return f.end([board, dust, carrot, onion, bowl, chalk(f, "+", 11, 11, c), chalk(f, "+t", 21, 11, c), chalk(f, ">", 31, 11, c), f.scribble(6, 18, 14, 2, dim), f.scribble(26, 18, 16, 2, dim)])


SLEEPER = """
...hhhhh...
..hHHhhhh..
.hHhhhhhhh.
.hhhhhhhhh.
.hhsssshhh.
.hssssssSh.
.skkssskkS.
..ssssssS..
..ssskssS..
...ssssS...
"""


def snoring(f: Room, img: np.ndarray, x: int, y: int, frame: int) -> np.ndarray:
    """A small z that leaves somebody's mouth and grows on its way up."""
    if frame:
        pixel.grid(img, x + frame, y - frame * 2, "zz\n.z\nz.\nzz" if frame == 1 else "zzzz\n..z.\n.z..\nzzzz", {"z": BLUE[2]})
    return img


def stand_bed(taken: bool, frame: int = 0) -> np.ndarray:
    """For people who fall asleep on their feet: a padded niche, a pillow at head height, and a strap."""
    f, p, b, v = Room(1, 3), PANEL, BRASS, TEAL
    niche = f.paint((1, 3, 14, 43, b[2]), (1, 3, 14, 1, b[4]), (1, 3, 1, 43, b[3]), (14, 3, 1, 43, b[1]), (3, 5, 10, 38, v[1]), (3, 5, 10, 1, v[0]), (2, 43, 12, 3, b[1]))
    buttons = f.dots([(x, y + dy, v[2 * dy]) for y in range(19, 42, 6) for x in (5, 10) for dy in (0, 1)])
    pillow = f.paint((3, 7, 10, 7, "#ffffff"), (3, 13, 10, 1, p[1]), (12, 8, 1, 5, p[1]))
    strap = f.paint((2, 30, 12, 3, LEATHER[2]), (2, 30, 12, 1, LEATHER[3]), (7, 30, 3, 3, b[3]))
    if not taken:
        return f.end([niche, buttons, pillow, strap])
    down = 1 if frame in (1, 2) else 0
    head = f.grid(SLEEPER, {"h": HAIR[2], "H": HAIR[3], "s": SKIN[2], "S": SKIN[1], "k": SKIN[0]}, 2, 8 + down)
    coat = f.paint((3, 18 + down, 10, 21 - down, p[3]), (3, 18 + down, 2, 21 - down, p[4]), (11, 18 + down, 2, 21 - down, p[1]), (7, 19 + down, 1, 20 - down, p[1]), (4, 39, 3, 3, SLATE[1]), (9, 39, 3, 3, SLATE[1]), (3, 41, 4, 2, LEATHER[1]), (9, 41, 4, 2, LEATHER[1]))
    mug = f.paint((8, 24, 5, 5, "#ffffff"), (8, 24, 5, 1, COFFEE), (12, 25, 1, 4, p[1]), (7, 26, 2, 2, SKIN[2]))
    return snoring(f, f.end([niche, buttons, pillow, coat, head, strap, mug]), 10, 8, frame)


def stove_light(frame: int) -> np.ndarray:
    """Warm light on the tiles before the stove."""
    f = Room(3, 2)
    far = steady.hypot((f.xx + 0.5 - 20) / (19 + frame % 2), (f.yy + 0.5) / (22 + frame % 2))
    return dashes(f, far, (AMBER[4], AMBER[3], "#f6dfae", "#f0e4c6"))


def fall_bed(taken: bool = False) -> np.ndarray:
    """A mattress on wheels with a sign. In Glasswater one does not go to bed, one is caught by it."""
    f, p, r = Room(3, 2), PANEL, RAMP["plum"]
    wheels = f.paint((5, 28, 4, 3, IRON[1]), (39, 28, 4, 3, IRON[1]), (6, 28, 1, 1, IRON[3]), (40, 28, 1, 1, IRON[3]))
    bed = f.paint((1, 10, 46, 13, p[3]), (1, 10, 46, 1, p[4]), (1, 23, 46, 5, p[1]), (1, 23, 46, 1, p[2]))
    quilt = pixel.new(f.w, f.h)
    pixel.rect(quilt, 14, 11, 33, 13, r[2])
    pixel.rect(quilt, 14, 24, 33, 3, r[1])
    pixel.rect(quilt, 14, 11, 33, 1, r[3])
    for k in range(4):
        pixel.rect(quilt, 14 + k * 8, 11, 1, 15, r[1])
    pillow = f.paint((3, 11, 10, 11, "#ffffff"), (3, 21, 10, 1, p[2]), (12, 12, 1, 9, p[2]), (5, 15, 5, 3, p[2]))
    sign = f.merge([f.paint((34, 12, 2, 4, WOOD[1])), f.paint((22, 1, 25, 13, PAPER[0]), (22, 13, 25, 1, PAPER[1]), (46, 1, 1, 13, PAPER[1])), f.words("FALL", 27, 2, RED[2]), f.words("HERE", 27, 8, RED[2])])
    layers = [wheels, bed, f.layer(quilt), pillow]
    if taken:  # caught as she fell: face down, one arm over the side, and her boots still on
        h, t = RAMP["hair_gold"], RAMP["harbor_teal"]
        lump = f.oval(24, 17, 12, 6) & (f.xx > 12)
        layers += [f.fill((lump, t[2]), (f.oval(22, 14.6, 8, 2.6), t[3]), (lump & (f.yy > 20), t[1])),
                   f.fill((f.oval(9.5, 16, 5, 4.6), h[2]), (f.oval(8.4, 14.4, 3, 2), h[3]), (f.oval(12.6, 18.8, 1.6, 1.4), SKIN[2])),
                   f.merge([f.limb([(17, 20), (17, 25), (18, 28)], [3.4, 3, 2.6], "harbor_teal"), f.fill((f.oval(18.4, 29, 1.8, 1.6), SKIN[2]))]),
                   f.paint((34, 15, 8, 3, p[2]), (34, 19, 8, 3, p[1]), (42, 14, 4, 4, LEATHER[2]), (42, 18, 4, 4, LEATHER[1]))]
    return f.end([*layers, sign], (26, 30.6, 22, 1.2))


HEAD_ON_ARM = """
...hhhhhh....
..hHHhhhhh...
.hHHhhhhhhh..
.hHhhhhhhsss.
.hhhhhhssssss
.hhhhssssssss
..hhhskksskkS
..hhhssssssS.
...hhssskSS..
"""


def sleeper_table(frame: int) -> np.ndarray:
    """Asleep on a drawing, with one arm up. The cup in that hand has not spilled a drop since Tuesday."""
    f, p, r, skin, g = Room(2, 2), PANEL, RAMP["hair_black"], SKIN_BROWN, GLASS
    down = 1 if frame in (1, 2) else 0
    back = f.fill((f.oval(9, 13, 8, 6) & (f.yy < 18), g[1]), (f.oval(7.6, 11.4, 5, 3) & (f.yy < 18), g[2]))
    sleeve = f.merge([f.limb([(5, 18), (12, 20), (20, 19)], [4, 4, 3.4], "dome_glass"), f.fill((f.oval(22.5, 19, 2, 1.8), skin[2]))])
    head = f.grid(HEAD_ON_ARM, {"h": r[2], "H": r[3], "s": skin[2], "S": skin[1], "k": skin[0]}, 7, 8 + down)
    arm = f.merge([f.limb([(23, 15), (26, 13), (26, 9)], [3.4, 2.8, 2.6], "dome_glass"), f.fill((f.oval(26.5, 8.6, 1.8, 1.8), skin[2]))])
    mug = f.paint((23, 3, 6, 5, "#ffffff"), (23, 3, 6, 1, COFFEE), (28, 4, 1, 4, p[1]), (29, 5, 2, 2, p[2]))
    plan = f.paint((3, 17, 26, 5, PLAN[0]), (3, 21, 26, 1, PLAN[1]), (24, 20, 4, 1, PLAN[3]), line=False)
    return snoring(f, f.end([arm, mug, back, f.bench(0, 17, 32, 6, "glassroom_wood"), plan, sleeve, head], (18, 31, 14, 1.2)), 12, 7, frame)


def lab_table() -> np.ndarray:
    """A table for four, laid with what was at hand."""
    f, p, b = Room(2, 2), PANEL, BRASS
    top = f.oval(16, 16, 14.6, 7.6)
    leg = f.paint((14, 22, 5, 7, b[1]), (14, 22, 2, 7, b[3]), (9, 28, 14, 3, b[1]), (9, 28, 14, 1, b[3]))
    plate = f.fill((pixel.shift(top, 0, 2), p[0]), (top, p[2]), (top & ~pixel.shift(top, 0, 1), p[4]), (f.oval(13, 14, 8, 3), p[3]))
    dish = f.merge([f.fill((f.oval(9.5, 17, 5, 2.8), "#ffffff"), (f.oval(9.5, 17, 3.4, 1.7), SOUPS[2][0]), (f.oval(8.6, 16.6, 1.4, 0.7), SOUPS[2][1])), f.paint((15, 14, 1, 5, STEEL[2]), line=False)])
    return f.end([leg, plate, dish, flask(f, 18, 8, SOUPS[0]), f.paint((25, 14, 3, 4, PANE), (25, 15, 3, 3, SOUPS[3][1]), (25, 13, 3, 1, "#f6fffb"))], (18, 30, 13, 1.6))


def steel_stool() -> np.ndarray:
    f, b = Room(1, 1), BRASS
    return f.end([f.paint((7, 7, 2, 7, STEEL[1]), (7, 7, 1, 7, STEEL[3]), (4, 13, 8, 2, STEEL[1]), (4, 13, 8, 1, STEEL[2])), f.fill((f.oval(8, 6.6, 5.6, 3), b[1]), (f.oval(8, 5.6, 5.6, 2.8), GLASS[2]), (f.oval(7, 5, 3.2, 1.3), GLASS[3]))], (9, 14.4, 7, 1.4))


def coffee_still(frame: int) -> np.ndarray:
    """It has been making coffee since the Bay was founded. Nobody has found the switch."""
    f, b, w = Room(2, 3), BRASS, WALNUT
    base = f.paint((3, 38, 26, 8, w[2]), (3, 38, 26, 1, w[3]), (3, 45, 26, 1, w[1]), (15, 4, 2, 34, b[2]), (15, 4, 1, 34, b[4]), (6, 41, 8, 3, PAPER[0]), (7, 42, 6, 1, INK), (18, 41, 3, 3, b[3]), (23, 41, 3, 3, b[2]))

    def bulb(cy: float, full: int, r: float) -> np.ndarray:
        ball = f.oval(16, cy, r, r)
        return f.fill((ball, PANE), (ball & (f.yy > full), "#6a3a26"), (ball & (f.yy == full), "#a0643c"), (f.oval(16 - r * 0.4, cy - r * 0.4, 1.6, 1.8), "#ffffff"))

    upper, lower = bulb(12, (13, 12, 11, 12)[frame], 7.4), bulb(29, 27 - frame % 2, 6.4)
    neck = f.paint((14, 19, 4, 4, b[3]), (14, 19, 1, 4, b[4]), (12, 3, 8, 2, b[2]), (12, 3, 8, 1, b[4]))
    spout = f.merge([f.limb([(21, 28), (26, 29), (26, 32)], [2, 2, 1.8], "crown_brass"), f.paint((23, 34, 6, 5, "#ffffff"), (23, 34, 6, 1, COFFEE), (28, 35, 1, 4, PANEL[1]))])
    bubbles = f.dots([(13 + (k * 5 + frame) % 7, 33 - (frame * 2 + k * 3) % 5, "#c98f5a") for k in range(3)] + [(26, 32 + frame % 2, "#6a3a26")])
    dx, dy = (0, 2, 0, -2)[frame], (-2, 0, 2, 0)[frame]
    clock = f.merge([f.fill((f.oval(6, 33, 4, 4), b[2]), (f.oval(6, 33, 3, 3), "#fff8e4")), f.fill((f.stroke((5.5, 32.5), (5.5 + dx, 32.5 + dy)), RED[2]), line=False)])
    flame = f.dots([(14 + k, 37 - (k + frame) % 2, AMBER[3 if k % 2 else 2]) for k in range(5)])
    return f.end([base, lower, upper, neck, f.layer(bubbles, line=False), spout, clock, f.layer(flame, line=False)], (18, 46, 14, 1.4))


def coffee_chart() -> np.ndarray:
    """Cups for each month. The curve left the paper in autumn and goes on over the wall."""
    f = Room(3, 2)
    ink = f.merge([curve(f, [(5, 10), (5, 22), (25, 22)], INK), curve(f, [(6, 21), (11, 19), (15, 19), (19, 15), (23, 12), (27, 9)], RED[2])])
    beyond = f.merge([curve(f, [(28, 8), (32, 7), (37, 10), (43, 7)], RED[2]), curve(f, [(40, 7), (43, 7), (43, 10)], RED[2])])
    sheet = f.end([f.paper(2, 7, 26, 18), ink, f.dots([(4, 8, BRASS[3]), (25, 8, BRASS[3])])])
    return f.raw([sheet, beyond])


def plate_box() -> np.ndarray:
    """PLATES, says the box by the door, in letters that have grown larger every week. There is one fork in it."""
    f, w = Room(2, 2), WOOD
    box = f.paint((2, 14, 28, 17, w[2]), (2, 14, 28, 1, w[4]), (3, 15, 26, 4, w[1]), (4, 15, 24, 3, WALNUT[0]), (2, 26, 28, 1, w[1]), (29, 19, 1, 12, w[1]), (2, 30, 28, 1, w[1]))
    fork = f.paint((19, 9, 1, 8, STEEL[2]), (17, 8, 1, 3, STEEL[3]), (19, 8, 1, 3, STEEL[3]), (21, 8, 1, 3, STEEL[3]), (17, 11, 5, 1, STEEL[2]))
    return f.end([box, fork, f.paint((3, 18, 26, 1, w[3]), (3, 19, 26, 6, w[2]), line=False), f.words("PLATES", 4, 20, RED[1])], (18, 31, 14, 1.2))


def furnish_kitchen(page: Page) -> None:
    put = placer(page)
    put("soup_wall", *[soup_wall(k) for k in range(4)], frames=4)
    page.new_row()
    put("stove", *[stove(k) for k in range(4)], frames=4)
    put("sleeper_table", *[sleeper_table(k) for k in range(4)], frames=4)
    page.new_row()
    put("beaker_counter", beaker_counter())
    put("plate_rack", plate_rack())
    put("menu_board", menu_board())
    put("coffee_chart", coffee_chart())
    put("plate_box", plate_box())
    page.new_row()
    put("stand_bed", *[stand_bed(taken, k) for taken in (False, True) for k in range(4)], states=["empty", "taken"], frames=4)
    put("coffee_still", *[coffee_still(k) for k in range(4)], frames=4)
    put("steel_stool", steel_stool())
    page.new_row()
    put("lab_table", lab_table())
    put("fall_bed", fall_bed(), fall_bed(True), states=["empty", "taken"])
    page.new_row()
    put("stove_light", *[stove_light(k) for k in range(4)], frames=4, glow=True)
    page.new_row()
