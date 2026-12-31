"""The Riggers' Loft in Skein: rope, pulleys, and a place for every single thing.

`make_tiles_shoals_interior.py` puts everything on a page. It hangs between two towers, high over the water, so things
in it swing a little longer than on a raft. Every knot has a tag with two names: who tied it, and who checked it.
"""

from __future__ import annotations

import numpy as np

import pixel
import steady
from houses import RAMP, blend
from raft_furniture import BLUE, BRASS, DARK, DEEP, GLOW, GOLD, INK, LAGOON, MINT, PAPER, PEARL, PINK, ROPE, SAIL, SHALLOW, SKY, SWING, TAR, VIOLET, WOOD, sway
from rooms import IRON, STEEL, Room
from tiles import Page

PULLEY = RAMP["pulley_red"]
TARRED = RAMP["tarred_rope"]
LEATHER = RAMP["leather"]
CORDS = {"hemp": ROPE, "tar": TARRED, "blue": BLUE, "pink": PINK, "yellow": SAIL, "mint": MINT}


def tag(f: Room, x: int, y: int) -> np.ndarray:
    """A small label with two lines on it."""
    return f.paint((x, y, 5, 5, PAPER[3]), (x, y + 4, 5, 1, PAPER[1]), (x + 1, y + 1, 3, 1, INK), (x + 1, y + 3, 2, 1, blend(INK, PAPER[3], 0.35)), line=False)


KNOTS = (  # each on a peg, 13 x 9: o light rope, x shaded rope
    ".....oooo....\n....ox..xo...\n....o....o...\noooooo..xo...\nxxxxoooooo...\n....oxxxxx...\n....oo.......\n.....ooooooo.\n......xxxxxx.",
    "....ooo......\n...ox.xo.....\n...o...o.....\n...xo.ox.....\n....xox......\n...oxxxo.....\n..ox...xo....\n..o.....o....\n..xooooox....",
    "..oo.....oo..\n.oxxo...oxxo.\n.o..xo.ox..o.\n.o...xox...o.\n.o..oxxxo..o.\n.xooox.xooox.\n..xxx...xxx..\n.....ooo.....\n.....xxx.....",
    "......o......\n.....oxo.....\n....ox.xo....\nooooo...ooooo\nxxxox...xoxxx\n....xo.ox....\n.....xox.....\n....ooxoo....\n....xx.xx....",
    "..ooooooooo..\n.oxxxxxxxxxo.\n.o.ooooooo.o.\n.o.oxxxxxo.o.\n.o.o.ooo.o.o.\n.o.o.xxx.o.o.\n.o.ooooooo.o.\n.o.xxxxxxx.o.\n.xooooooooo..",
    ".o..o..o..o..\n.xo.xo.xo.xo.\n..xo.xo.xo.xo\nooooooooooooo\nxxxxxxxxxxxxx\n..ox.ox.ox.ox\n.ox.ox.ox.ox.\n.o..o..o..o..\n.x..x..x..x..",
)


def knot_wall() -> np.ndarray:
    """Every knot of the Shoals on a board of its own. Two names under each. One peg is free."""
    f = Room(6, 2)
    layers = [f.paint((1, 1, 94, 27, blend(TAR[2], TAR[1], 0.3)), (1, 1, 94, 1, WOOD[3]), (1, 2, 94, 1, WOOD[1]), (1, 26, 94, 2, WOOD[2]), (1, 26, 94, 1, WOOD[3]), (1, 1, 2, 27, WOOD[2]), (93, 1, 2, 27, WOOD[1]))]
    cords = ("hemp", "pink", "hemp", "blue", "yellow", "hemp")
    for k, rows in enumerate(KNOTS):
        x = 4 + k * 15
        r = CORDS[cords[k]]
        layers.append(f.paint((x, 4, 14, 14, PEARL[2] if k % 2 else PAPER[2]), (x, 4, 14, 1, PEARL[4]), (x, 17, 14, 1, PAPER[1]), line=False))
        if k == 5:  # the last board waits for a knot that nobody has thought of yet
            layers.append(f.paint((x + 6, 6, 2, 2, BRASS[3]), (x + 6, 8, 2, 1, BRASS[1]), line=False))
        else:
            layers.append(f.grid(rows, {"o": r[3] if cords[k] != "hemp" else r[2], "x": r[1]}, x + 0.5, 6, line=False))
            layers.append(f.paint((x + 1, 19, 12, 5, PAPER[3]), (x + 1, 23, 12, 1, PAPER[1]), (x + 2, 20, 4, 1, INK), (x + 8, 20, 4, 1, (PINK[1], BLUE[1], INK, PINK[1], BLUE[1])[k]), (x + 2, 22, 3, 1, blend(INK, PAPER[3], 0.4)), (x + 8, 22, 3, 1, blend(INK, PAPER[3], 0.4)), line=False))
    return f.end(layers)


def pulley(f: Room, cx: float, cy: float, size: float, turn: int = 0, ramp: list[str] = PULLEY, line: int = 0) -> np.ndarray:
    """A wheel with a groove, held by a painted cheek. `line`: so many pixels of rope hang down on both sides."""
    wheel, groove, hub = f.oval(cx, cy, size, size), f.oval(cx, cy, size - 1.2, size - 1.2), f.oval(cx, cy, max(0.8, size * 0.2), max(0.8, size * 0.2))
    a = turn * np.pi / 4
    spokes = (f.stroke((cx - size * steady.cos(a), cy - size * steady.sin(a)), (cx + size * steady.cos(a), cy + size * steady.sin(a)))
              | f.stroke((cx + size * steady.sin(a), cy - size * steady.cos(a)), (cx - size * steady.sin(a), cy + size * steady.cos(a)))) & groove
    half = 1 if size < 6 else 2
    left, top = int(cx) - half, round(cy - size) - 2
    cheek = f.paint((left, top, half * 2 + 1, round(cy) - top + 1, ramp[2]), (left, top, 1, round(cy) - top + 1, ramp[3]), (left + half * 2, top + 1, 1, round(cy) - top, ramp[1]))
    ropes = []
    if line:
        ropes = [f.paint((round(cx - size) - 1, int(cy), 1, line, ROPE[3]), (round(cx + size), int(cy), 1, line - 3, ROPE[2]), line=False)]
    return f.merge([*ropes, f.fill((wheel, ROPE[2] if line else IRON[2]), (groove, BRASS[2]), (groove & (f.xx + f.yy < cx + cy - size * 0.5), BRASS[3]), (spokes, BRASS[0])), cheek, f.fill((hub, IRON[2]), (f.box(int(cx), int(cy), 1, 1), IRON[3]))])


def pulley_row(frame: int) -> np.ndarray:
    """Pulleys by size. They are hung so exactly that one could write music on them."""
    f = Room(4, 2)
    layers = [f.paint((1, 3, 62, 3, WOOD[3]), (1, 3, 62, 1, WOOD[4]), (1, 5, 62, 1, WOOD[1]))]
    for k, (x, size, line) in enumerate(((5, 3, 6), (13, 3.6, 7), (22, 4.4, 9), (33, 5.2, 11), (47, 6.6, 13))):
        layers.append(f.paint((x, 6, 1, 3, IRON[2]), line=False))
        layers.append(pulley(f, x + 0.5, 10 + size, size, (frame if k == 3 else 0), PULLEY if k % 2 == 0 else RAMP["harbor_teal"], line))
    layers.append(f.paint((57, 6, 1, 4, IRON[2]), line=False))
    layers.append(tag(f, 55, 10))
    return f.end(layers)


TOOLS = {
    "marlinspike": "..oo..\n.oxxo.\n..oo..\n..kk..\n..ss..\n..ss..\n..ss..\n...s..\n...s..\n...s..",
    "hook": "...ss.\n..s..s\n..s..s\n...ss.\n....s.\n....s.\ns...s.\ns...s.\ns..ss.\n.sss..",
    "knife": "..ss..\n..sw..\n..sw..\n..sw..\n..sw..\n..kk..\n..oo..\n..ox..\n..ox..\n..oo..",
    "mallet": ".oooo.\nooooox\nooooox\n.xxxx.\n..ox..\n..ox..\n..ox..\n..ox..\n..ox..\n..ox..",
    "fid": "..oo..\n..ox..\n..ox..\n..ox..\n.ooox.\n.ooox.\n.ooox.\n..oo..\n......\n......",
}


def tool_board() -> np.ndarray:
    """A white shape behind every tool. One shape is empty. Everybody in Skein knows who has it, and since when."""
    f = Room(3, 2)
    layers = [f.paint((1, 2, 46, 26, blend(LAGOON[1], TAR[1], 0.45)), (1, 2, 46, 1, WOOD[3]), (1, 27, 46, 1, WOOD[1]), (1, 2, 1, 26, WOOD[2]), (46, 2, 1, 26, WOOD[1]))]
    ink = {"o": WOOD[3], "x": WOOD[1], "k": BRASS[2], "s": STEEL[3], "w": STEEL[4] if len(STEEL) > 4 else "#ffffff"}
    for k, name in enumerate(TOOLS):
        x = 4 + k * 8 + (k > 3)
        shape = np.zeros((f.h, f.w), bool)
        for j, row in enumerate(TOOLS[name].splitlines()):
            for i, c in enumerate(row):
                if c != ".":
                    shape[8 + j, x + i] = True
        grown = shape | pixel.shift(shape, 1, 0) | pixel.shift(shape, -1, 0) | pixel.shift(shape, 0, 1) | pixel.shift(shape, 0, -1)
        layers.append(f.fill((grown, PAPER[3]), line=False))
        if name == "knife":  # lent
            layers.append(f.fill((shape, blend(PAPER[3], INK, 0.25)), line=False))
            layers.append(tag(f, x, 21))
        else:
            layers.append(f.grid(TOOLS[name], ink, x, 8, line=False))
        layers.append(f.paint((x + 2, 5, 2, 2, BRASS[3]), line=False))
    return f.end(layers)


def rope_drum(color: str) -> np.ndarray:
    """A drum of rope as high as a child, with its end tied down, because an end that is not tied down is gone."""
    f = Room(2, 3)
    r, w = CORDS[color], WOOD
    core = f.box(6, 17, 20, 20)
    turns = f.fill((core, r[2]), (core & ((f.yy + (f.xx > 16)) % 3 == 0), r[1]), (core & (f.xx < 10) & (f.yy % 3 != 0), r[3]), (core & (f.xx > 22), blend(r[2], r[1], 0.6)))
    top, low = f.oval(16, 14, 14, 5.4), f.oval(16, 17, 14, 5.4)
    flange = f.fill((low, w[1]), (top, w[3]), (top & (f.xx + f.yy * 2 < 36), w[4]), (top & ((f.yy == 11) | (f.yy == 14) | (f.yy == 17)), w[2]), (f.oval(16, 14, 3, 1.4), DARK[1]))
    base_low, base = f.oval(16, 40, 14, 5.4), f.oval(16, 37.6, 14, 5.4)
    foot = f.fill((base_low, w[1]), (base, w[2]), (base & (f.xx < 9), w[3]))
    end = f.fill((f.stroke((24, 34), (28, 40)) | f.stroke((25, 34), (29, 40)), r[2]), (f.box(27, 39, 3, 2), PULLEY[2]))
    return f.end([foot, turns, flange, end, tag(f, 13, 25)], (17, 44, 14, 2))


def rigger_bench() -> np.ndarray:
    """A bench with nothing on it that is not needed today. A line lies measured along the edge."""
    f = Room(5, 2)
    w = WOOD
    front = f.paint((2, 17, 76, 14, TAR[3]), (2, 17, 76, 2, TAR[1]), (2, 30, 76, 1, TAR[0]))
    drawers = []
    for k in range(4):
        x = 4 + k * 18
        drawers.append(f.merge([f.paint((x, 19, 17, 5, TAR[4]), (x, 19, 17, 1, blend(TAR[4], PEARL[2], 0.4)), (x, 25, 17, 5, TAR[4]), (x, 25, 17, 1, blend(TAR[4], PEARL[2], 0.4))), f.paint((x + 7, 21, 3, 1, PEARL[3]), (x + 7, 27, 3, 1, PEARL[3]), (x + 1, 21, 4, 2, PAPER[3]), (x + 1, 27, 4, 2, PAPER[3]), line=False)]))
    top = f.paint((0, 9, 80, 7, w[3]), (0, 9, 80, 1, w[4]), (0, 15, 80, 1, w[2]), (0, 16, 80, 2, w[1]))
    rule = f.paint((3, 13, 74, 1, PULLEY[2]), *[(x, 12, 1, 2, w[0]) for x in range(5, 76, 6)], line=False)
    vise = f.merge([f.paint((8, 4, 10, 4, IRON[2]), (8, 4, 10, 1, IRON[3]), (10, 8, 6, 4, IRON[1]), (17, 5, 5, 2, IRON[3]), (21, 3, 2, 6, IRON[2]))])
    work = f.fill((f.stroke((9, 3), (2, 7)) | f.stroke((9, 4), (3, 8)), PINK[2]), (f.stroke((9, 3), (2, 7)), PINK[3]))
    coil = f.fill((f.oval(39, 8, 8, 4), ROPE[2]), (f.oval(39, 7.4, 8, 3.4) & ~f.oval(39, 7.4, 6, 2.2), ROPE[3]), (f.oval(39, 7.4, 4.6, 1.8), ROPE[1]), (f.oval(39, 7.4, 3, 1), w[2]), (f.oval(39, 8, 8, 4) & ((f.xx + f.yy) % 4 == 0), ROPE[1]))
    tags = [f.merge([f.paint((56, 8, 9, 5, PAPER[3]), (56, 12, 9, 1, PAPER[1]), (57, 9, 4, 1, INK), (57, 11, 3, 1, INK), (62, 9, 2, 1, PINK[1])), f.paint((58, 6, 9, 4, PAPER[4]), (58, 9, 9, 1, PAPER[1]), (59, 7, 4, 1, INK), (64, 7, 2, 1, BLUE[1]))])]
    pencil = f.fill((f.stroke((68, 12), (75, 8)), SAIL[2]), (f.stroke((67, 12), (68, 12)), INK))
    return f.end([front, *drawers, top, rule, vise, work, coil, *tags, pencil], (41, 31, 38, 1))


def test_line(frame: int) -> np.ndarray:
    """A barrel of water on a line as thick as a finger. It has hung there for a year, and is weighed every week."""
    f = Room(2, 5)
    line = f.dots([(16, y, ROPE[4 if y % 3 else 2]) for y in range(0, 44)])
    barrel = f.drum(16.5, 46, 9, 3, 20, "star_driftwood", BLUE[2], (4, 14), "iron")
    sling = f.fill((f.stroke((16, 38), (8, 47)) | f.stroke((16, 38), (24, 47)), ROPE[3]))
    knot = f.paint((14, 36, 5, 4, PULLEY[2]), (14, 36, 5, 1, PULLEY[3]))
    shade = pixel.new(f.w, f.h)
    dx = SWING[frame]
    pixel.paint(shade, f.oval(16 + dx, 76, 10, 2.4) & ((f.xx + f.yy) % 2 == 0), RAMP["boards"][0])
    pixel.over(shade, sway(f.merge([line, f.end([barrel, sling, knot, tag(f, 19, 30)])]), frame, 18))
    shade[shade[..., 3] > 0, 3] = 255
    return shade


def floor_hatch(look: str, frame: int) -> np.ndarray:
    """The hole in the floor through which the loads come up. The sea is a long way down, and very clear."""
    f = Room(3, 3)
    hole = f.box(5, 15, 38, 28)
    day = look == "day"
    img = pixel.new(f.w, f.h)
    pixel.paint(img, hole, SHALLOW[2] if day else DEEP[1])
    dice = np.random.default_rng(5)
    pixel.paint(img, hole & (f.oval(17, 37, 11, 6) | f.oval(35, 29, 6, 4)), LAGOON[2] if day else DEEP[2])
    if day:
        pixel.paint(img, hole & f.oval(31, 38, 6, 3), SHALLOW[3])
    for k in range(16):  # sparks on the water, from very high up: one pixel is a wave
        x, y = int(dice.integers(10, 41)), int(dice.integers(26, 42))
        if (k + frame) % 4 != 3:
            pixel.rect(img, x, y, 1 + k % 2, 1, SHALLOW[4] if day else (GLOW[2] if look != "dark" else DEEP[3]))
    boat = f.grid("..o..\n.ooo.\nkkkkk", {"o": PINK[3] if day else GOLD[3] if look != "dark" else PINK[1], "k": WOOD[2]}, 27, 33 + frame % 2, line=False)
    # The cut through the floor: boards at the back and on the left side, one can see how thick they are.
    cut = f.paint((5, 15, 38, 9, TAR[2]), (5, 15, 38, 1, TAR[0]), (5, 18, 38, 1, TAR[1]), (5, 21, 38, 1, TAR[1]), (5, 23, 38, 1, TAR[0]), (5, 15, 3, 28, TAR[1]), (7, 24, 1, 19, TAR[0]), line=False)
    edge = f.paint((3, 13, 42, 2, WOOD[4]), (3, 13, 2, 32, WOOD[4]), (43, 13, 2, 32, WOOD[2]), (3, 43, 42, 2, WOOD[3]), (3, 45, 42, 1, WOOD[1]))
    posts = [f.paint((x, y, 3, 14, WOOD[2]), (x, y, 1, 14, WOOD[4]), (x + 2, y, 1, 14, WOOD[1]), (x, y, 3, 2, PEARL[3])) for x, y in ((3, 2), (42, 2))]
    front = [f.paint((x, y, 3, 14, WOOD[2]), (x, y, 1, 14, WOOD[4]), (x + 2, y, 1, 14, WOOD[1]), (x, y, 3, 2, PEARL[3])) for x, y in ((3, 33), (42, 33))]

    def rope(y: int) -> np.ndarray:
        return f.dots([(x, y + round(4 * (1 - ((x - 23.5) / 18) ** 2)), ROPE[4 if x % 3 else 2]) for x in range(6, 42)])
    hoist = [f.dots([(24, y, ROPE[3 if y % 3 else 1]) for y in range(0, 21)]), f.grid("..ss..\n..ss..\n...s..\ns..s..\ns..s..\n.ss...", {"s": STEEL[3]}, 21 + SWING[frame], 20)]
    return f.end([f.layer(img, line=False), boat, cut, edge, *posts, rope(5), *hoist, *front, rope(36)])


def dog_dummy() -> np.ndarray:
    """A dog made of straw and patience, in a harness of prism scales. He has been given a name and a biscuit."""
    f = Room(2, 2)
    s = RAMP["straw"]
    body = f.shape([(8, 13), (22, 13), (24, 16), (23, 24), (8, 24), (6, 18)])
    legs = f.paint((8, 22, 4, 8, s[2]), (8, 22, 1, 8, s[3]), (19, 22, 4, 8, s[1]), (19, 22, 1, 8, s[2]))
    head = f.oval(24.5, 9, 5, 5)
    face = f.fill((head, s[2]), (head & (f.xx < 24), s[3]), (f.box(28, 9, 3, 3), s[3]), (f.box(29, 9, 2, 2), INK), (f.box(20, 5, 3, 6), s[1]), (f.box(26, 7, 1, 1), INK), (f.box(27, 8, 1, 1), INK), (f.box(27, 7, 1, 1), s[1]))
    tail = f.fill((f.stroke((7, 15), (3, 8)) | f.stroke((6, 15), (2, 8)), s[2]))
    coat = f.shape([(9, 12), (21, 12), (22, 22), (9, 22)])
    scales = f.fill((coat, BLUE[2]), *[(coat & ((f.xx + f.yy * 2) // 5 % 4 == k), c) for k, c in enumerate((BLUE[3], VIOLET[3], MINT[2], PINK[3]))], (coat & (((f.xx + (f.yy // 3) * 2) % 4 == 0) | (f.yy % 3 == 0)), blend(BLUE[1], VIOLET[1], 0.4)))
    straps = f.paint((9, 12, 13, 1, LEATHER[3]), (9, 21, 13, 2, LEATHER[2]), (15, 21, 2, 2, BRASS[3]), (21, 11, 2, 4, LEATHER[2]))
    stitches = f.dots([(8, 27, INK), (10, 27, INK), (20, 27, INK), (6, 19, s[4] if len(s) > 4 else s[3])])
    biscuit = f.grid("oo..oo\n.oooo.\noo..oo", {"o": LEATHER[3]}, 25, 27)
    return f.end([tail, legs, f.fill((body, s[2]), (body & (f.xx < 12), s[3]), (body & (f.yy > 21), s[1])), scales, straps, face, stitches, biscuit], (16, 30, 12, 1.4))


def glove_stand() -> np.ndarray:
    """Reef crushers: gauntlets as large as a head, set with coral. Beside them, two fangs of prism glass."""
    f = Room(2, 2)
    w = WOOD
    table = f.merge([f.paint((2, 19, 28, 5, w[3]), (2, 19, 28, 1, w[4]), (2, 23, 28, 1, w[1]), (4, 24, 3, 7, w[2]), (25, 24, 3, 7, w[1])), f.paint((8, 19, 16, 7, PINK[2]), (8, 25, 16, 1, PINK[1]), (8, 19, 16, 1, PINK[3]))])
    gloves = []
    for x in (3, 13):
        fist = f.oval(x + 5, 8.4, 5, 5)
        gloves.append(f.fill((f.box(x + 2, 12, 7, 6), LEATHER[2]), (f.box(x + 2, 12, 2, 6), LEATHER[3]), (f.box(x + 2, 15, 7, 1), BRASS[3]), (fist, STEEL[2]), (fist & (f.xx < x + 4), STEEL[3]), (fist & (f.xx > x + 8), STEEL[1])))
        gloves.append(f.fill(*[(f.oval(x + 1.6 + k * 2.4, 5.2, 1.2, 1.6), RAMP["star_coral"][2 + k % 2]) for k in range(4)]))
    fangs = f.fill((f.shape([(25, 7), (28, 7), (27, 18), (26, 18)]), BLUE[3]), (f.shape([(27, 7), (28, 7), (27, 18)]), VIOLET[2]), (f.box(24, 5, 5, 2), BRASS[3]))
    return f.end([table, *gloves, fangs], (17, 31, 13, 1))


def bell_cushion(frame: int) -> np.ndarray:
    """An anklet of little bells under a glass bowl, because otherwise it rings whenever anybody thinks of dancing."""
    f = Room(1, 2)
    post = f.paint((3, 18, 10, 13, TAR[3]), (3, 18, 2, 13, TAR[4]), (2, 17, 12, 2, WOOD[3]), (2, 17, 12, 1, WOOD[4]))
    cushion = f.fill((f.oval(8, 15.4, 6, 2.6), VIOLET[2]), (f.oval(7, 14.6, 4, 1.4), VIOLET[3]))
    ring = f.fill((f.oval(8, 12, 4.4, 2.4) & ~f.oval(8, 11.6, 3, 1.2), BRASS[3]))
    bells = f.fill(*[(f.oval(x, y + (frame == k), 1.3, 1.3), BRASS[4]) for k, (x, y) in enumerate(((4, 13.4), (8, 14.4), (12, 13.4)))])
    dome = f.oval(8, 11, 6.6, 8) & (f.yy < 17)
    rim = dome & ~f.oval(8, 11, 5.6, 7)
    glass = f.fill((rim, "#d9f1f3"), line=False)
    shine = f.dots([(4, 8, "#ffffff"), (4, 9, "#ffffff"), (5, 7, "#ffffff")])
    return f.end([post, cushion, ring, bells, glass, shine], (9, 31, 5, 1))


def tag_drawers() -> np.ndarray:
    """Eighty small drawers. Every knot of the village lies in here, on paper, with its two names."""
    f = Room(3, 3)
    w = WOOD
    case = f.paint((2, 4, 44, 41, w[2]), (1, 2, 46, 3, w[3]), (1, 2, 46, 1, w[4]), (2, 5, 1, 40, w[4]), (45, 5, 1, 40, w[1]), (2, 44, 44, 2, w[1]))
    drawers = pixel.new(f.w, f.h)
    for j in range(6):
        for i in range(5):
            x, y = 4 + i * 8, 7 + j * 6
            out = (i, j) == (3, 2)
            pixel.rect(drawers, x, y, 8, 6, w[0])
            pixel.rect(drawers, x, y, 7, 5, blend(w[3], PEARL[2], 0.25) if (i * 3 + j) % 4 else blend(w[3], PINK[2], 0.35))
            pixel.rect(drawers, x, y, 7, 1, w[4])
            pixel.rect(drawers, x + 1, y + 2, 3, 2, PAPER[4])
            pixel.put(drawers, x + 5, y + 2, BRASS[3])
            if out:
                pixel.rect(drawers, x - 1, y + 1, 9, 6, w[0])
                pixel.rect(drawers, x, y + 1, 7, 2, PAPER[3])
                pixel.rect(drawers, x, y + 3, 7, 3, w[4])
                pixel.put(drawers, x + 3, y + 4, BRASS[3])
    return f.end([case, f.layer(drawers, line=False)], (25, 45, 22, 1.4))


def sky_window(look: str, frame: int) -> np.ndarray:
    """Nothing in it but air. A gull looks in at the same time every day."""
    f = Room(2, 2)
    ring, glass = f.oval(16, 14, 13, 12.4), f.oval(16, 14, 10, 9.6)
    if look == "day":
        parts = [(glass, SKY[1]), (glass & (f.yy > 10), SKY[2]), (glass & (f.yy > 17), SKY[3]), (glass & (f.oval(12, 18, 6, 2.6) | f.oval(16, 16.6, 4, 2)), SKY[4])]
    else:
        parts = [(glass, DEEP[1]), (glass & (f.yy > 13), DEEP[2]), (glass & (f.yy > 19), blend(DEEP[2], VIOLET[1], 0.5))]
    spots = []
    if look != "day":
        spots = [(x, y, VIOLET[4] if (k + frame) % 4 else VIOLET[1]) for k, (x, y) in enumerate(((10, 9), (15, 7), (20, 11), (13, 14), (22, 16), (17, 17)))]
    if look == "festival":
        spots += [(x + d, y - (frame + x) % 2 + e, c) for x, y, c in ((12, 19, GOLD[2]), (19, 14, PINK[3]), (17, 10, GOLD[3]), (23, 13, MINT[3])) for d in (0, 1) for e in (0, 1)]
    frame_ring = ring & ~glass
    wood = f.fill((frame_ring, WOOD[2]), (frame_ring & (f.xx + f.yy < 26), WOOD[4]), (frame_ring & (f.xx + f.yy > 38), WOOD[1]), (glass & (f.xx == 15) | glass & (f.yy == 14), WOOD[2]))
    pearls = f.dots([(16, 2, PEARL[4]), (16, 25, PEARL[3]), (4, 14, PEARL[4]), (27, 14, PEARL[3])])
    layers = [f.fill(*parts, line=False), f.dots(spots) if spots else f.dots([(20, 8, "#ffffff"), (21, 9, "#ffffff"), (22, 8, "#ffffff")]), wood, pearls]
    return f.end(layers)


def coil_hooks() -> np.ndarray:
    """Coils in the order of the rainbow, as nearly as rope can."""
    f = Room(4, 2)
    layers = [f.paint((1, 3, 62, 3, WOOD[3]), (1, 3, 62, 1, WOOD[4]), (1, 5, 62, 1, WOOD[1]))]
    for k, name in enumerate(("pink", "yellow", "mint", "blue", "hemp", "tar")):
        r, x = CORDS[name], 6 + k * 10.4
        ring = f.oval(x, 15, 4.6, 8) & ~f.oval(x, 16, 2, 5.4)
        layers.append(f.fill((ring, r[2]), (ring & (f.xx < x - 1.4), r[3]), (ring & ((f.xx + f.yy) % 4 == 0), r[1])))
        layers.append(f.paint((int(x) - 3, 13, 6, 2, r[1]), (int(x) - 3, 13, 6, 1, r[3]), (int(x), 4, 1, 4, BRASS[3])))
    return f.end(layers)


def spare_pulleys() -> np.ndarray:
    """A crate of pulleys that have been oiled, beside a crate of pulleys that will be."""
    f = Room(2, 2)
    w = WOOD
    box = f.paint((2, 18, 28, 12, w[2]), (2, 18, 28, 1, w[4]), (2, 22, 28, 1, w[1]), (2, 26, 28, 1, w[1]), (2, 18, 2, 12, w[3]), (28, 18, 2, 12, w[1]), (15, 18, 2, 12, w[1]))
    can = f.merge([f.fill((f.shape([(12, 16), (13, 10), (18, 10), (19, 16)]), BRASS[2]), (f.shape([(12, 16), (13, 10), (15, 10), (14, 16)]), BRASS[4]), (f.stroke((17, 10), (22, 4)), BRASS[3]))])
    return f.end([pulley(f, 7, 12, 5), can, pulley(f, 25, 12, 5, 1), box, tag(f, 6, 23), tag(f, 21, 23)], (17, 30, 14, 1.4))


def furnish(page: Page) -> None:
    def put(name: str, *pictures: np.ndarray, states: list[str] | None = None, frames: int = 1) -> None:
        page.thing(name, [list(pictures[k:k + frames]) for k in range(0, len(pictures), frames)], states)

    looks = ["fading", "festival", "dark", "day"]
    put("knot_wall", knot_wall())
    put("pulley_row", *[pulley_row(k) for k in range(2)], frames=2)
    page.new_row()
    put("rope_drum", *[rope_drum(c) for c in CORDS], states=list(CORDS))
    put("floor_hatch", *[floor_hatch(look, k) for look in looks for k in range(4)], states=looks, frames=4)
    page.new_row()
    put("test_line", *[test_line(k) for k in range(4)], frames=4)
    put("sky_window", *[sky_window(look, k) for look in looks for k in range(2)], states=looks, frames=2)
    put("coil_hooks", coil_hooks())
    page.new_row()
    put("rigger_bench", rigger_bench())
    put("tool_board", tool_board())
    put("tag_drawers", tag_drawers())
    put("dog_dummy", dog_dummy())
    page.new_row()
    put("bell_cushion", *[bell_cushion(k) for k in range(4)], frames=4)
    put("glove_stand", glove_stand())
    put("spare_pulleys", spare_pulleys())
