"""The statues of the Temple of Two Hands. The Tidewrights carved the people who worked here: each one has open hands
and a face of its own, so that Kate could not help giving them names.

They are smooth, round and friendly on purpose. Nothing here is taken from the sacred figures of real people.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
from rig import Rig
from temple_puzzle import AMBER, CYAN, FERN, LINE, MOSS, ORCHID, block, ellipse, shaded, shadow, sign
from tiles import facing

RAMP, mix = palette.RAMPS, palette.mix
STONE = RAMP["temple_stone"]
K, S, B, L, W = STONE
INK = {"k": K, "s": S, "b": B, "l": L, "w": W, "m": "#2b2a30", "g": MOSS[1], "G": MOSS[2], "a": AMBER[2], "A": AMBER[3], "c": CYAN[2], "o": ORCHID[2], "O": ORCHID[3], "f": FERN[1], "F": FERN[2]}

FACES = {
    "yawner": """
.kkk....kkk.
k..........k
.....ll.....
.....ls.....
....kkkk....
...kmmmmk...
...kmmmmk...
...kmmmmk...
....kkkk....
""",
    "laugh": """
.kkk....kkk.
k...k..k...k
.....ll.....
.....ls.....
.k........k.
.kkkkkkkkkk.
..kwwwwwwk..
...kkkkkk...
""",
    "polite": """
..kk....kk..
............
..kkk..kkk..
.....ll.....
.....ls.....
............
...k....k...
....kkkk....
""",
    "listener": """
..kk.....k..
.k..k..kk.k.
...kk...kk..
...kk...kk..
.....ll.....
.....ls.....
............
....kkk.k...
.......k....
""",
    "plain": """
kkkk....kkkk
...kk..kk...
..kk....kk..
.....ll.....
....llls....
....blls....
.....ss.....
...kkkkkk...
..k......k..
""",
    "smiling": """
.kkk....kkk.
k...k..k...k
............
.....ll.....
....llls....
....blls....
.k...ss...k.
..k......k..
...kkkkkk...
""",
    "asleep": """
............
k...k..k...k
.kkk....kkk.
.....ll.....
.....ls.....
............
....kkkk....
""",
}
SMALL = {
    "merry": """
.k....k.
.k....k.
...ls...
k......k
.kkkkkk.
..kmmk..
""",
    "cross": """
kk....kk
..k..k..
.k....k.
...ls...
..kkkk..
.k....k.
""",
}
# An open hand, the fingers up; and one that lies flat with the palm to the sky.
OPEN = """
.l.l.l..
.l.l.l.l
.l.l.l.b
.lbbbbbb
.lbllbbs
..bbbbs.
...bss..
"""
FLAT = """
...l.l.l.
.llllllll
lwwllllbs
.bbbbbss.
"""


def new() -> Rig:
    return Rig(32, 48)


def plinth(f: Rig, kind: str | None = None, x: int = 3, w: int = 27) -> np.ndarray:
    img = pixel.new(f.w, f.h)
    block(img, x, 39, w, 8, STONE)
    pixel.rect(img, x, 41, w, 1, S)
    pixel.grid(img, x - 0, 43, "g.gg.G..", INK)
    pixel.grid(img, x + w - 9, 42, "..g.G.g.g\n.gGgGgGgg", INK)
    return f.layer(img)


def hand(f: Rig, x: int, y: int, rows: str = OPEN, flip: bool = False) -> np.ndarray:
    lines = rows.strip("\n").split("\n")
    if flip:
        wide = max(len(r) for r in lines)
        lines = [r.ljust(wide, ".")[::-1] for r in lines]
    return f.grid("\n".join(lines), INK, x, y)


def head(f: Rig, cx: float, cy: float, rx: float, ry: float, features: str, dx: int = 0, dy: int = 0) -> list[np.ndarray]:
    img = pixel.new(f.w, f.h)
    skull = ellipse(img, cx, cy, rx, ry) | ellipse(img, cx, cy + ry * 0.25, rx * 0.94, ry * 0.8)
    shaded(img, skull, STONE)
    pixel.paint(img, skull & ~pixel.shift(skull, -2, -1), S)
    ears = [f.limb([(cx + k * (rx - 0.5), cy + 1), (cx + k * (rx + 2), cy + 2)], [4, 3], "temple_stone") for k in (-1, 1)]
    rows = features.strip("\n").split("\n")
    pixel.grid(img, round(cx - len(rows[0]) / 2) + dx, round(cy - len(rows) / 2) + 1 + dy, features, INK)
    return ears + [f.layer(img)]


def robe(f: Rig, cx: float, top: float, shoulders: float, hem: float, foot: float = 39, folds: tuple[float, ...] = (-4, 1, 5)) -> np.ndarray:
    points = [(cx - shoulders, top + 2), (cx - shoulders * 0.6, top), (cx + shoulders * 0.6, top), (cx + shoulders, top + 2), (cx + hem, foot), (cx - hem, foot)]
    return f.cloth(points, "temple_stone", [((cx + x * 0.8, foot - 9), (cx + x, foot)) for x in folds], [((cx + x * 0.8 - 1, foot - 7), (cx + x - 1, foot)) for x in folds[:2]])


def finish(layers: list[np.ndarray], f: Rig, wide: float = 14) -> np.ndarray:
    return shadow(pixel.stack(layers, LINE), f.w / 2 + 1, 45.6, wide, 2.6)


def yawner() -> np.ndarray:
    """Tall and thin, both palms up, the mouth wide open. A fern has settled in one hand."""
    f = new()
    layers = [plinth(f), robe(f, 16, 21, 7, 9)]
    for k in (-1, 1):
        layers.append(f.limb([(16 + k * 6, 24), (16 + k * 10, 28), (16 + k * 12, 22)], [5, 4.4, 4], "temple_stone"))
    layers += [hand(f, 0, 14), hand(f, 24, 14, flip=True)]
    layers += head(f, 16, 12, 8, 9.4, FACES["yawner"])
    layers.append(f.grid("...l...\n.l.l.l.\n.lllll.\nbbblbbb\nbssbssb", INK, 13, 0))
    layers.append(f.grid("F..F.\nfF.Ff\n.fFf.\n..f..", INK, 25, 10, line=False))
    layers.append(f.grid("..g\n.gG\ngGg", INK, 7, 34, line=False))
    return finish(layers, f)


def laugher() -> np.ndarray:
    """As broad as tall, hands on a round belly, laughing with closed eyes."""
    f = new()
    body = pixel.new(32, 48)
    belly = ellipse(body, 16, 31, 13, 10.4)
    shaded(body, belly, STONE)
    pixel.paint(body, belly & ~pixel.shift(belly, -3, -2), S)
    pixel.grid(body, 14, 34, ".kk.\n....", INK)
    layers = [plinth(f), f.layer(body)]
    for k in (-1, 1):
        layers.append(f.limb([(16 + k * 10, 24), (16 + k * 13, 31), (16 + k * 8, 34)], [5, 5, 4.4], "temple_stone"))
    layers += [hand(f, 5, 28), hand(f, 19, 28, flip=True)]
    layers += head(f, 16, 14, 10, 9, FACES["laugh"])
    layers.append(f.grid("....G....\n..gGGGg..\n.gGgGgGg.\nggGggGggg\ng..g..g.g", INK, 12, 2, line=False))
    return finish(layers, f, 15)


def twins() -> np.ndarray:
    """Two small ones who share a plinth and hold up two hands between them. One is merry. One is not."""
    f = new()
    layers = [plinth(f)]
    layers += [robe(f, 9, 27, 5, 6, folds=(-2, 2)), robe(f, 23, 27, 5, 6, folds=(-2, 2))]
    layers.append(f.limb([(13, 30), (15, 25), (13, 20)], [4, 4, 3.4], "temple_stone"))
    layers.append(f.limb([(19, 30), (17, 25), (19, 20)], [4, 4, 3.4], "temple_stone"))
    layers += [hand(f, 8, 12), hand(f, 16, 12, flip=True)]
    layers += head(f, 7.4, 22, 6.6, 6.6, SMALL["merry"])
    layers += head(f, 24.6, 22, 6.6, 6.6, SMALL["cross"])
    layers.append(f.grid("..l..\n.lll.\nbbbbb", INK, 5, 13))
    layers.append(f.grid("..l..\n.lll.\nbbbbb", INK, 22, 13))
    return finish(layers, f)


def polite(lowered: bool) -> np.ndarray:
    """It bows a little and holds out a hand, politely: not yet, please. Asked nicely it lets the hand sink and offers what
    lies there."""
    f = new()
    layers = [plinth(f), robe(f, 17, 22, 8, 9)]
    layers.append(f.limb([(24, 25), (27, 31), (22, 34)], [5, 4.6, 4], "temple_stone"))
    layers.append(hand(f, 15, 30, FLAT, True))
    layers += head(f, 17, 13, 8.6, 8.8, FACES["smiling" if lowered else "polite"])
    layers.append(f.grid("s..s..s\nls.l.sl\nlbblbbl\nsbbbbbs", INK, 14, 2))
    if lowered:
        layers.append(f.limb([(10, 25), (6, 31), (6, 35)], [5, 4.6, 4], "temple_stone"))
        layers.append(hand(f, 0, 33, FLAT))
    else:
        layers.append(f.limb([(10, 25), (6, 28), (5, 24)], [5, 4.6, 4.4], "temple_stone"))
        layers.append(hand(f, 0, 15))
    layers.append(f.grid("gG.\n.gG\n..g", INK, 22, 36, line=False))
    return finish(layers, f)


def listener() -> np.ndarray:
    """A hand behind the ear and the head on one side: whoever talks to this one feels heard."""
    f = new()
    layers = [plinth(f), robe(f, 15, 22, 8, 9)]
    layers.append(f.limb([(8, 25), (6, 31), (11, 34)], [5, 4.6, 4], "temple_stone"))
    layers.append(hand(f, 9, 30, FLAT))
    layers += head(f, 14, 13, 8.6, 8.8, FACES["listener"], 1)
    layers.append(f.limb([(22, 25), (28, 25), (27, 18)], [5, 4.6, 4], "temple_stone"))
    layers.append(hand(f, 23, 9, "l.l.l..\nl.l.l.l\nl.l.l.b\nlbbbbbb\n.bbbbs.\n..bss..", True))
    layers.append(f.grid("...Oo..\n..oAO..\n.G.o.Gg\ngGgGgG.", INK, 8, 2, line=False))
    return finish(layers, f)


def nose(smiling: bool) -> np.ndarray:
    """A heavy, cross face with a great nose. Then the light falls on it."""
    f = new()
    layers = [plinth(f), robe(f, 16, 24, 9, 10)]
    for k in (-1, 1):
        layers.append(f.limb([(16 + k * 8, 27), (16 + k * 11, 32), (16 + k * 7, 35)], [5, 4.6, 4.2], "temple_stone"))
    layers += [hand(f, 5, 32, FLAT), hand(f, 18, 32, FLAT, True)]
    layers += head(f, 16, 14, 10, 10, FACES["smiling" if smiling else "plain"])
    layers.append(f.grid("l...l...l\n.l..l..l.\n..lllll..\nbbbbbbbbb", INK, 12, 1))
    if smiling:
        layers.append(f.grid("aa", INK, 7, 17, line=False))
        layers.append(f.grid("aa", INK, 23, 17, line=False))
    layers.append(f.grid(".gG\ngGg\n.g.", INK, 25, 24, line=False))
    return finish(layers, f, 15)


def nose_light(frame: int) -> np.ndarray:
    """The light on its left cheek."""
    img = pixel.new(32, 48)
    yy, xx = np.mgrid[0:48, 0:32]
    face = ellipse(img, 16, 15, 10, 10)
    far = np.hypot(xx + 0.5 - 6, yy + 0.5 - 17)
    pixel.paint(img, face & (far < 9 + frame % 2) & ((xx + yy + frame) % 2 == 0) & (xx < 14), AMBER[3])
    pixel.paint(img, facing(face, -1, 0) & (yy > 9) & (yy < 23), AMBER[4])
    pixel.paint(img, ~face & (far < 7) & (xx < 7) & ((xx + yy + frame) % 2 == 0), AMBER[2])
    return img


def bather(frame: int) -> np.ndarray:
    """It sits in the channel up to its chest, asleep, with a frog on its head."""
    f = new()
    body = pixel.new(32, 48)
    chest = ellipse(body, 16, 38, 12, 12) & (np.mgrid[0:48, 0:32][0] < 43)
    shaded(body, chest, STONE)
    layers = [f.layer(body)]
    for k in (-1, 1):
        layers.append(f.limb([(16 + k * 10, 33), (16 + k * 13, 39), (16 + k * 12, 41)], [5, 4.6, 4.2], "temple_stone"))
    layers += [hand(f, 0, 36, FLAT), hand(f, 23, 36, FLAT, True)]
    layers += head(f, 16, 23, 10, 9, FACES["asleep"])
    blink = frame == 3
    layers.append(f.grid(".kk..kk.\n.FF..FF.\nFFFFFFFF\nFkFFFFkF\nfFFkkFFf\n.fFFFFf." if blink else ".kF..Fk.\n.wF..Fw.\nFFFFFFFF\nFFFFFFFF\nfFFkkFFf\n.fFFFFf.", INK, 12, 10))
    out = pixel.stack(layers, LINE)
    water = RAMP["clear_water"]
    yy, xx = np.mgrid[0:48, 0:32]
    pixel.paint(out, (yy >= 43), "#000000")
    out[yy >= 43] = 0
    pixel.paint(out, (yy >= 41) & (yy < 44) & ellipse(out, 16, 42, 15.6, 2.4) & ((xx + frame * 2) % 7 < 5), water[3])
    return out


def hollow() -> np.ndarray:
    """The biggest one, seen from behind: it sits cross-legged and looks into the forest. Its back is hollow, and
    just wide enough for a chest."""
    f = Rig(48, 48)
    base = pixel.new(48, 48)
    block(base, 2, 40, 44, 7, STONE)
    pixel.rect(base, 2, 42, 44, 1, S)
    layers = [f.layer(base)]
    for k in (-1, 1):
        layers.append(f.limb([(24 + k * 12, 38), (24 + k * 19, 36)], [9, 8], "temple_stone"))
        layers.append(f.limb([(24 + k * 13, 22), (24 + k * 19, 28), (24 + k * 20, 34)], [8, 7, 6], "temple_stone"))
    body = pixel.new(48, 48)
    back = pixel.poly(48, 48, [(10, 22), (15, 17), (33, 17), (38, 22), (39, 41), (9, 41)])
    shaded(body, back, STONE)
    pixel.paint(body, back & ~pixel.shift(back, -3, -1), S)
    hole = ellipse(body, 24, 36, 11, 13) & (np.mgrid[0:48, 0:48][0] < 47)
    pixel.paint(body, hole, S)
    pixel.paint(body, ellipse(body, 24.6, 37, 10, 12.4) & (np.mgrid[0:48, 0:48][0] < 47), K)
    pixel.paint(body, ellipse(body, 24, 39, 8, 10) & (np.mgrid[0:48, 0:48][0] < 47), "#27272c")
    layers.append(f.layer(body))
    skull = pixel.new(48, 48)
    m = ellipse(skull, 24, 11, 10, 9.6)
    shaded(skull, m, STONE)
    pixel.paint(skull, m & ~pixel.shift(m, -2, -1), S)
    for y in (9, 13):
        pixel.paint(skull, m & (np.mgrid[0:48, 0:48][0] == y), S)
    layers.append(f.layer(skull))
    layers.append(f.grid("...l...l...\nl..l.l.l..l\n.l.lllll.l.\n.bbbbbbbbb.", INK, 19, 0))
    layers.append(f.grid("..gG...\n.gGGg..\ngGgGGg.\n.g..gGg\n.....g.", INK, 9, 17, line=False))
    layers.append(f.grid("Oo.\noAO\n.o.\n.f.", INK, 34, 16, line=False))
    return shadow(pixel.stack(layers, LINE), 25, 45.6, 22, 2.6)
