"""What the people of Skein own: hammocks, washing, tags on every knot, tools for rope, pots, kites, and houses for birds."""

from __future__ import annotations

import numpy as np

import pixel
import steady
from skein_ground import planks
from skein_houses import House
from skein_kit import (BLOOM, BRASS, CORAL, CREAM, DEEP, GOLD, IRON, LANTERNS, LEAF, MINT_SAIL, PEARL, PINK, PLANK, POLE, RED, SHALLOW, SKY, TAR, VIOLET,
                       YELLOW, Rigging, curve, mix, sunk)

CLOTHS = {"pink": PINK, "yellow": YELLOW, "mint": MINT_SAIL, "sky": SKY, "violet": VIOLET, "shallow": SHALLOW, "coral": CORAL, "cream": CREAM}


def grounded(f: Rigging, img: np.ndarray, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    """A shadow on the planks, in every other pixel."""
    m = ((f.xx + 0.5 - cx) / rx) ** 2 + ((f.yy + 0.5 - cy) / ry) ** 2 <= 1
    pixel.paint(img, m & (img[..., 3] == 0) & ((f.xx + f.yy) % 2 == 0), PLANK[0])
    return img


# Hammocks ------------------------------------------------------------------------------------------

def _hang(f: Rigging, a: tuple[float, float], b: tuple[float, float], deep: float, cloth: list[str], other: list[str], sleeper: str = "") -> list[np.ndarray]:
    """One hammock between two points: the cords, the far rim, the cloth, and whoever lies in it."""
    ax, ay, bx, by = *a, *b
    x0, x1 = ax + 7, bx - 7
    top = lambda x: ay + (by - ay) * (x - ax) / (bx - ax) + deep * 0.62 * 4 * ((x - ax) / (bx - ax)) * (1 - (x - ax) / (bx - ax))
    low = lambda x: top(x) + deep * 0.75 * (max(0.0, 1 - ((x - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2)) ** 0.5 + 1.5
    img = f.blank()
    xs = np.arange(f.w)
    for x in xs:
        if x0 <= x <= x1:
            t, l = round(top(x)), round(low(x))
            stripe = (int(x) - int(x0)) // 4 % 2
            c = cloth if stripe else other
            pixel.rect(img, int(x), t, 1, max(1, l - t), c[2])
            pixel.rect(img, int(x), t, 1, 1, c[4] if len(c) > 4 else c[3])
            pixel.rect(img, int(x), t + 1, 1, 1, c[3])
            pixel.rect(img, int(x), max(t + 1, l - 2), 1, 2, c[1])
    cords = f.blank()
    for end, x in ((a, x0), (b, x1)):
        for dy in (0, 2.5):
            pixel.paint(cords, f.stroke(end, (x, top(x) + dy)), TAR[4])
    layers = [cords]
    if sleeper:
        mid = (x0 + x1) / 2
        body = f.blank()
        c = CLOTHS[sleeper]
        hump = ((f.xx + 0.5 - mid + 1) / 11) ** 2 + ((f.yy + 0.5 - top(mid) - 1) / 5.5) ** 2 < 1
        pixel.paint(body, hump, c[2])
        pixel.paint(body, hump & ~pixel.shift(hump, 1, 1), c[3])
        pixel.paint(body, hump & ((f.xx + f.yy) % 6 == 0), c[1])
        layers.append(f.layer(body))
        layers.append(f.grid(".yyyy..\nyYYYyy.\nyyyyyyy\nbbbbbbb", {"y": BRASS[3], "Y": BRASS[4], "b": RED[2]}, mid - 15, top(mid) - 7))
        layers.append(f.grid("ss.ss\nsS.sS\nSS.SS", {"s": "#a86a47", "S": "#cf9466"}, mid + 8, top(mid) - 4))
    layers.append(f.layer(img))
    return layers


def hammock(color: str, other: str) -> np.ndarray:
    """A hammock between two posts, three tiles wide."""
    f = Rigging(3, 2)
    layers = [f.pole(3, 4, 4, 27), f.pole(41, 4, 4, 27), f.wrap(2, 9, 6, 4), f.wrap(40, 9, 6, 4)]
    layers += _hang(f, (6, 11), (42, 11), 10, CLOTHS[color], CLOTHS[other])
    layers.append(f.tag(43, 13, YELLOW))
    return grounded(f, f.done(layers), 25, 29.5, 20, 2.2)


def hammock_tree() -> np.ndarray:
    """A post with arms, and hammocks on it like fruit, one above another. In the lowest one somebody is asleep."""
    f = Rigging(7, 7, seed=31)
    layers = [f.pole(53, 6, 7, 102), f.pole(9, 40, 5, 68), f.pole(98, 40, 5, 68)]
    layers += [f.strut((56, 16), (12, 42), 4), f.strut((56, 16), (100, 42), 4), f.beam(20, 28, 72, 4)]
    layers += _hang(f, (22, 33), (54, 33), 9, YELLOW, PINK) + _hang(f, (59, 33), (91, 33), 9, VIOLET, SKY)
    layers += _hang(f, (13, 55), (54, 52), 12, MINT_SAIL, CREAM) + _hang(f, (59, 52), (99, 55), 12, CORAL, YELLOW)
    layers += _hang(f, (13, 78), (54, 76), 13, SKY, CREAM, "violet") + _hang(f, (59, 76), (99, 78), 13, PINK, PEARL)
    layers += [f.pole(53, 6, 7, 102), f.wrap(52, 12, 9, 9), f.wrap(52, 48, 9, 5), f.wrap(52, 73, 9, 5), f.wrap(52, 98, 9, 8)]
    layers += [f.wrap(8, 52, 7, 5), f.wrap(8, 75, 7, 5), f.wrap(97, 52, 7, 5), f.wrap(97, 75, 7, 5), f.pulley(56.5, 7, 5), f.tag(61, 56, YELLOW), f.tag(49, 80, PINK)]
    layers.append(f.grid(".k.\nkyk\nkYk\nyyy", {"k": TAR[2], "y": BRASS[2], "Y": BRASS[3]}, 33, 70))
    out = f.done(layers)
    return grounded(f, out, 56, 108.5, 50, 3)


# Washing -------------------------------------------------------------------------------------------

def washing(frame: int) -> np.ndarray:
    """A line between two decks of the week: shirts, a sheet, long socks, and one very small pair of trousers."""
    f = Rigging(6, 3)
    layers = [f.pole(2, 4, 4, 42), f.pole(90, 4, 4, 42), f.wrap(1, 8, 6, 4), f.wrap(89, 8, 6, 4)]
    line = lambda x: 11 + 4 * 4 * ((x - 5) / 86) * (1 - (x - 5) / 86)
    layers.append(f.rope(curve((5, 11), (91, 11), 4, 24)))
    wave = (0, 1, 0, -1)
    cloth = f.blank()

    def piece(x: int, rows: str, r: list[str], phase: int, extra: dict[str, str] | None = None) -> None:
        ink = {"0": r[0], "1": r[1], "2": r[2], "3": r[3], "4": r[4] if len(r) > 4 else r[3], "p": RED[2]} | (extra or {})
        for dy, row in enumerate(rows.strip("\n").split("\n")):
            sway = round(wave[(frame + phase) % 4] * dy / 9)
            for dx, ch in enumerate(row):
                if ch != ".":
                    pixel.put(cloth, x + dx + sway, round(line(x + dx)) + dy - 1, ink[ch])

    piece(10, ".p....p.\n3344332.\n32.33.21\n32333321\n..3332..\n..3322..\n..3322..\n..3222..\n..2221..", SKY, 0)
    piece(21, "p........p\n3444444332\n3333333332\n3333333322\n3331333322\n3333333322\n3333313322\n3333333322\n3333333222\n3332222221\n2222222111", CREAM, 1)
    piece(34, ".p..\n343.\n1112\n343.\n1112\n343.\n1112\n343.\n3333\n2222", YELLOW, 2, {"1": VIOLET[2], "2": VIOLET[1]})
    piece(39, ".p..\n343.\n1112\n343.\n1112\n343.\n1112\n3333\n2222", YELLOW, 2, {"1": VIOLET[2], "2": VIOLET[1]})
    piece(45, "p...........p\n3444444444432\n3333333333322\n1111111111111\n3333333333322\n3333333333322\n1111111111111\n3333333333322\n3333333333222\n1111111111111\n2222222222221", PINK, 3)
    piece(61, "p..p\n3432\n3322\n3.32\n3.22", MINT_SAIL, 0)
    piece(68, ".p...p.\n3443332\n3.333.2\n..332..\n.33322.\n.33322.\n3333222\n3332221", CORAL, 1)
    piece(79, ".p..p.\n34.343\n33.332\n33.332\n32.322\n22.221", VIOLET, 2)
    layers.append(f.layer(cloth))
    return grounded(f, f.done(layers), 48, 46, 46, 1.6)


# The tag board -------------------------------------------------------------------------------------

def tag_board(new: bool = False) -> np.ndarray:
    """Every knot in the village has two names, and here is the list: a board under a little sail, thick with tags."""
    f = Rigging(4, 4, seed=8)
    layers = [f.pole(5, 14, 4, 48), f.pole(55, 14, 4, 48), f.slats(9, 20, 46, 30, PLANK, 6), f.beam(6, 17, 52, 4), f.beam(6, 49, 52, 4)]
    colors = [CREAM, YELLOW, PINK, MINT_SAIL, CREAM, SKY, VIOLET, CREAM]
    tags = []
    for row in range(5):
        for k in range(8):
            x, y = 10 + k * 5 + row % 2 * 2 + f.dice.randrange(2), 20 + row * 6 + f.dice.randrange(2)
            if (row * 3 + k * 5) % 11 == 0 and not new:
                continue
            tags.append(f.tag(x, y, colors[(k * 3 + row * 5) % 8]))
    if new:
        tags += [f.tag(x, 53, colors[k % 8], 4) for k, x in enumerate((12, 19, 27, 34, 42, 48))]
    layers += tags
    layers.append(f.sail([(3, 15), (12, 5), (52, 5), (61, 15), (52, 17), (43, 15), (33, 17), (23, 15), (12, 17)], YELLOW, 6))
    for x in (4, 54):
        layers.append(f.pearl(x + 1, 29, True))
    layers += [f.wrap(4, 46, 6, 5), f.wrap(54, 46, 6, 5)]
    layers.append(f.grid("...cc\n..cSc\n.csc.\ncsc..\nkc...", {"c": CREAM[3], "S": CREAM[4], "s": SHALLOW[1], "k": TAR[0]}, 46, 44))
    layers.append(f.paper(28, 1, "gold", False))
    return grounded(f, f.done(layers), 34, 61.5, 30, 2.4)


def tag_board_light() -> np.ndarray:
    f = Rigging(4, 4, seed=8)
    out = f.blank()
    d = (f.xx + 0.5 - 31.5) ** 2 + (f.yy + 0.5 - 6) ** 2
    pixel.paint(out, (d < 110) & (d > 40) & ((f.xx * 2 + f.yy * 3) % 7 == 0), GOLD[1])
    pixel.over(out, f.done([f.paper(28, 1, "gold", True)]))
    # Light runs along the edges of the tags below.
    for x, y in ((14, 21), (22, 21), (30, 20), (37, 21), (45, 21), (18, 28), (28, 27), (40, 27), (33, 34), (24, 33)):
        pixel.rect(out, x, y, 2, 1, GOLD[3])
        pixel.put(out, x, y + 1, GOLD[2])
    return out


# Rope and tools ------------------------------------------------------------------------------------

def rope_coil(two: bool) -> np.ndarray:
    f = House(1, 1)
    layers = [f.coil(8, 10, 7, 4.6, POLE, 0.08)]
    if two:
        layers.append(f.coil(8, 6.5, 6, 3.9, CREAM, 0.1))
    else:
        layers.append(f.rope([(13, 12), (15, 14), (12, 15)], thick=1))
    return f.done(layers)


def spool() -> np.ndarray:
    """A reel with more rope on it than anybody has measured."""
    f = House(3, 3)
    layers = [f.board(5, 41, 38, 4), f.strut((9, 43), (17, 22), 4), f.strut((39, 43), (31, 22), 4)]
    img = f.blank()
    for x in range(13, 35):
        curve_ = 1 if x in (13, 34) else 0
        for y in range(9 + curve_, 37 - curve_):
            pixel.put(img, x, y, (TAR[4], TAR[3], TAR[2])[(y + (x - 13) // 7) % 3] if y < 30 else (TAR[3], TAR[2], TAR[1])[(y + (x - 13) // 7) % 3])
    layers.append(f.layer(img))
    for x in (9, 34):
        side = f.blank()
        d = ((f.xx + 0.5 - x - 2.5) / 3.6) ** 2 + ((f.yy + 0.5 - 23) / 18) ** 2
        pixel.paint(side, d < 1, RED[2])
        pixel.paint(side, (d < 1) & (f.xx < x + 2), RED[3])
        pixel.paint(side, (d < 1) & (f.xx > x + 3), RED[1])
        pixel.paint(side, (d < 0.24), PLANK[2])
        pixel.paint(side, (d < 0.05), TAR[0])
        layers.append(f.layer(side))
    layers += [f.tag(21, 26, CREAM, 6), f.rope([(33, 34), (42, 38), (45, 42), (40, 45)], thick=2)]
    return grounded(f, f.done(layers), 25, 45.5, 22, 2.2)


def tool_rack() -> np.ndarray:
    """Marlinspikes from small to large, two mallets, spare hooks, and the outline of one that somebody has borrowed."""
    f = Rigging(3, 3)
    layers = [f.pole(3, 8, 4, 39), f.pole(41, 8, 4, 39), f.slats(7, 14, 34, 22, PLANK, 7), f.beam(3, 11, 42, 4), f.beam(3, 36, 42, 3)]
    ink = {"i": IRON[2], "I": IRON[4], "h": IRON[3], "w": PLANK[3], "W": PLANK[1], "r": RED[2], "R": RED[3], "t": TAR[2]}
    layers.append(f.grid("www\n.I.\n.I.\n.i.", ink, 9, 17))
    layers.append(f.grid("www\nIhi\n.I.\n.I.\n.h.\n.i.", ink, 14, 17))
    layers.append(f.grid("wwww\nIhhi\n.Ih.\n.Ih.\n.hi.\n.hi.\n..i.\n..i.", ink, 19, 17))
    layers.append(f.grid("RrrrR\nrrrrr\n..W..\n..w..\n..w..\n..w..\n..W..", ink, 26, 18))
    layers.append(f.grid(".tt.\nt..t\nt..t\n...t\n..t.\n.t..\n.t..", ink, 34, 18, line=False))
    layers.append(f.grid("hh.hh.hh\n.I..I..I\n.I..I..I\nII.II.II", ink, 11, 29))
    layers += [f.pulley(37, 33, 3.6), f.tag(29, 28, YELLOW)]
    layers += [f.board(5, 39, 38, 3)]
    return grounded(f, f.done(layers), 25, 46, 22, 2)


def rail_tags() -> np.ndarray:
    """New tags on a railing: every knot was checked twice on the morning after the red night."""
    f = Rigging(4, 1)
    colors = (CREAM, YELLOW, CREAM, PINK, CREAM, MINT_SAIL, CREAM)
    return f.done([f.tag(3 + k * 9 - k % 2, 6 + (k * 2) % 3, r) for k, r in enumerate(colors)])


def lantern_crate() -> np.ndarray:
    """Paper lanterns, folded, dark, and packed side by side. Somebody has put a cloth between them."""
    f = Rigging(2, 2)
    layers = [f.paper(3 + k * 7, 9 + k % 2, c, False) for k, c in enumerate(("gold", "pink", "blue", "mint"))]
    layers += [f.sail([(2, 16), (30, 15), (28, 20), (3, 20)], CREAM, 6), f.board(1, 19, 30, 6), f.board(1, 25, 30, 5), f.tag(13, 21, YELLOW, 6)]
    return grounded(f, f.done(layers), 17, 30.5, 15, 1.5)


def crate(look: int) -> np.ndarray:
    """A crate with something in it: mangoes, or floats."""
    f = Rigging(1, 2)
    layers = []
    c = (YELLOW, CORAL) if look == 0 else (MINT_SAIL, PINK)
    for k, (x, y) in enumerate(((2, 14), (6, 12), (9, 14), (4, 16), (8, 16))):
        r = c[k % 2]
        layers.append(f.grid(".33.\n3432\n3221\n.11.", {"1": r[1], "2": r[2], "3": r[3], "4": r[4]}, x, y))
    layers += [f.board(1, 18, 14, 4), f.board(1, 22, 14, 4), f.board(1, 26, 14, 4)]
    layers.append(f.tag(6, 20, CREAM, 5))
    return grounded(f, f.done(layers), 9, 30, 8, 1.6)


# Water, birds, kitchen -----------------------------------------------------------------------------

def rain_barrel(frame: int) -> np.ndarray:
    """A barrel under a funnel of sailcloth. The wells are a long way down here."""
    f = Rigging(2, 3)
    layers = [f.pole(3, 3, 3, 42), f.pole(26, 3, 3, 42), f.sail([(3, 5), (28, 5), (19, 17), (13, 17)], MINT_SAIL, 5)]
    body = f.blank()
    for x in range(7, 25):
        part = (x - 7) / 17
        bulge = 1 if 9 < x < 22 else 0
        for y in range(23 - 0, 45 + (bulge and 1)):
            pixel.put(body, x, y, PLANK[3] if part < 0.2 else PLANK[2] if part < 0.6 else PLANK[1])
        if (x - 7) % 4 == 3:
            pixel.rect(body, x, 24, 1, 21, PLANK[1] if part < 0.6 else PLANK[0])
    for y in (27, 39):
        pixel.rect(body, 7, y, 18, 2, TAR[3])
        pixel.rect(body, 7, y + 1, 18, 1, TAR[1])
    pixel.rect(body, 8, 22, 16, 3, SHALLOW[1])
    pixel.rect(body, 9 + frame, 22, 5, 1, SHALLOW[3])
    layers.append(f.layer(body))
    drop = f.blank()
    pixel.rect(drop, 15, (18, 19, 21, 0)[frame], 1, 2 if frame < 2 else 1, SHALLOW[4])
    layers.append(drop)
    layers.append(f.grid("yY\n.y", {"y": BRASS[2], "Y": BRASS[3]}, 23, 34))
    return grounded(f, f.done(layers), 17, 46, 12, 1.8)


def bird_house(look: int) -> np.ndarray:
    """A house for birds, with a porch. The birds of Skein do not use stairs either."""
    f = Rigging(2, 4, seed=look)
    a, b = (PINK, CREAM) if look == 0 else (MINT_SAIL, YELLOW)
    layers = [f.pole(14, 22, 4, 40), f.wrap(13, 54, 6, 6)]
    boxes = ((7, 12),) if look == 0 else ((7, 24), (8, 9))
    for k, (x, y) in enumerate(boxes):
        r = b if k == 0 else a
        body = f.blank()
        pixel.rect(body, x + 1, y, 17 - k * 2, 12, r[2])
        pixel.rect(body, x + 1, y, 2, 12, r[3])
        pixel.rect(body, x + 14 - k, y, 3 - k, 12, r[1])
        pixel.paint(body, pixel.disc(f.w, f.h, x + 9 - k * 0.5, y + 6, 3), TAR[0])
        layers += [f.layer(body), f.board(x - 1, y + 11, 20 - k * 2, 3)]
        roof = a if k == 0 else b
        layers.append(f.sail([(x + 9, y - 9), (x + 21 - k * 2, y + 1), (x - 3, y + 1)], roof, 4))
    x, y = boxes[-1]
    layers.append(f.grid(".ww..\nwkwo.\nwWww.\n.Wwww\n..o..", {"w": PEARL[2], "W": PEARL[1], "k": TAR[0], "o": GOLD[1]}, x + 11 if look == 0 else x + 6, y + 5 if look == 0 else y + 2))
    return grounded(f, f.done(layers), 17, 62, 8, 1.7)


def telescope_bench() -> np.ndarray:
    """The lookouts' bench: worn in two places, with a brass telescope on a post beside it. It points south."""
    f = Rigging(4, 3)
    layers = [f.pole(5, 24, 3, 22), f.pole(36, 24, 3, 22), f.board(2, 20, 40, 5), f.board(2, 27, 40, 5), f.pole(6, 34, 3, 12), f.pole(35, 34, 3, 12), f.board(1, 33, 42, 4)]
    worn = f.blank()
    for x in (9, 26):
        pixel.rect(worn, x, 33, 9, 1, PLANK[4])
        pixel.rect(worn, x + 1, 34, 7, 1, PLANK[4])
    layers.append(worn)
    layers.append(f.sail([(28, 30), (39, 30), (40, 36), (28, 36)], PINK, 3))
    layers += [f.pole(52, 24, 4, 22), f.strut((54, 40), (47, 46), 2.4), f.strut((54, 40), (61, 46), 2.4)]
    layers.append(f.layer(f.tone(f.limb_mask([(57, 10), (53, 20)], [5, 6]), BRASS)))
    layers.append(f.layer(f.tone(f.limb_mask([(53, 20), (50, 28)], [8, 9]), BRASS)))
    layers.append(f.grid("bb.\nbBb\n.bb", {"b": TAR[2], "B": TAR[4]}, 56, 7))
    lens = f.blank()
    d = ((f.xx + 0.5 - 49.5) / 4.6) ** 2 + ((f.yy + 0.5 - 30) / 3) ** 2
    pixel.paint(lens, d < 1, BRASS[1])
    pixel.paint(lens, d < 0.55, DEEP[3])
    pixel.put(lens, 48, 29, SHALLOW[4])
    layers.append(f.layer(lens))
    return grounded(f, f.done(layers), 32, 46.2, 30, 1.7)


FLAMES = ["..o...o..\n.oyo.oyo.\noyYyoyYyo\noyYYyYYyo", ".o...o...\noyo.oyoo.\noyYoyYyyo\noyYYYYYyo", "...o...o.\n.ooyo.oyo\noyyYyoYyo\noyYYYYYyo", ".o..o....\noyo.yo.o.\noyyoYyoyo\noyYYYYYyo"]


def _pot(f: Rigging) -> list[np.ndarray]:
    """A round pot over its fire, hung from three poles."""
    layers = [f.strut((6, 61), (25, 14), 3), f.strut((44, 61), (23, 14), 3), f.wrap(20, 12, 9, 5)]
    tray = f.blank()
    d = ((f.xx + 0.5 - 25) / 17) ** 2 + ((f.yy + 0.5 - 57) / 5.5) ** 2
    pixel.paint(tray, d < 1, IRON[2])
    pixel.paint(tray, d < 0.72, "#dcc4a6")
    pixel.paint(tray, d < 0.45, TAR[0])
    layers.append(f.layer(tray))
    return layers


def cooking_pot(frame: int) -> np.ndarray:
    """Mother Abalone's kettle. There is always enough in it for one more grandson."""
    f = Rigging(3, 4)
    layers = _pot(f)
    layers.append(f.grid(FLAMES[frame], {"o": GOLD[1], "y": GOLD[2], "Y": GOLD[4]}, 21, 51, line=False))
    layers.append(f.rope([(25, 16), (25, 28)], thick=1))
    pot = f.blank()
    d = ((f.xx + 0.5 - 25) / 14) ** 2 + ((f.yy + 0.5 - 39) / 12.5) ** 2
    body = (d < 1) & (f.yy >= 32)
    pixel.paint(pot, body, IRON[1])
    pixel.paint(pot, body & (f.xx < 21), IRON[2])
    pixel.paint(pot, body & (f.xx < 15), IRON[3])
    pixel.paint(pot, body & (f.yy > 47), mix(IRON[1], GOLD[1], 0.45))
    pixel.rect(pot, 11, 30, 28, 4, IRON[3])
    pixel.rect(pot, 11, 30, 28, 1, IRON[4])
    pixel.rect(pot, 11, 33, 28, 1, IRON[0])
    pixel.rect(pot, 13, 31, 24, 2, CORAL[2])
    for k, c in enumerate((GOLD[2], LEAF[2], PEARL[2], GOLD[3], LEAF[2])):
        pixel.rect(pot, 14 + (k * 5 + frame) % 21, 31 + k % 2, 2, 1, c)
    layers.append(f.layer(pot))
    layers.append(f.rope([(12, 31), (25, 24), (37, 31)], thick=1))
    layers.append(f.strut((33, 31), (41, 20), 1.6, PLANK))
    steam = f.blank()
    for k, x in enumerate((18, 25, 31)):
        for i in range(9):
            t = (i + frame * 2 + k * 3) % 9
            if t < 5:
                pixel.rect(steam, x + (0, 1, 1, 0, -1, -1, 0, 0, 1)[(i + frame) % 9], 27 - i * 3, 2, 2 if t < 2 else 1, PEARL[2] if t < 3 else PEARL[1])
    layers.append(steam)
    return grounded(f, f.done(layers), 26, 60, 22, 3.2)


def cooking_fire(frame: int) -> np.ndarray:
    """Only the fire and what it shines on."""
    f = Rigging(3, 4)
    out = f.blank()
    pixel.grid(out, 21, 51, FLAMES[frame], {"o": GOLD[1], "y": GOLD[2], "Y": GOLD[4]})
    pixel.rect(out, 15, 49, 20, 1, GOLD[1])
    d = ((f.xx + 0.5 - 25) / 24) ** 2 + ((f.yy + 0.5 - 57) / 6.5) ** 2
    pixel.paint(out, (d < 1) & (d > 0.4) & ((f.xx * 2 + f.yy * 3 + frame) % 6 == 0) & (out[..., 3] == 0), GOLD[1])
    return out


def table() -> np.ndarray:
    """A long low table with bowls. Nobody has laid exactly as many as there are people."""
    f = Rigging(4, 2)
    layers = [f.pole(5, 18, 3, 12), f.pole(56, 18, 3, 12), f.pole(30, 20, 3, 11), f.board(2, 9, 60, 11, PLANK, False)]
    front = f.blank()
    pixel.rect(front, 2, 17, 60, 3, PLANK[1])
    for x in range(12, 62, 13):
        pixel.rect(front, x, 10, 1, 7, mix(PLANK[2], PLANK[1], 0.5))
    layers.append(front)
    for k, (x, y) in enumerate(((6, 9), (18, 11), (28, 8), (39, 11), (51, 9))):
        r = (PEARL, SHALLOW, PEARL, YELLOW, SHALLOW)[k]
        layers.append(f.grid(".3443.\n3cccc2\n.3222.\n..11..", {"1": r[1], "2": r[2], "3": r[3], "4": r[4], "c": CORAL[2] if k % 2 else GOLD[2]}, x, y))
    layers.append(f.grid("LlL.\n.Gl.\nyYy.", {"L": LEAF[2], "l": LEAF[1], "G": LEAF[3], "y": YELLOW[1], "Y": YELLOW[3]}, 46, 8))
    return grounded(f, f.done(layers), 33, 30, 29, 2)


def stool(look: int) -> np.ndarray:
    f = Rigging(1, 1)
    c = (PINK, SKY)[look]
    layers = [f.pole(3, 9, 2, 6), f.pole(11, 9, 2, 6)]
    seat = f.blank()
    d = ((f.xx + 0.5 - 8) / 6.4) ** 2 + ((f.yy + 0.5 - 7) / 3.4) ** 2
    pixel.paint(seat, d < 1, PLANK[1])
    pixel.paint(seat, (d < 1) & (f.yy < 8), PLANK[3])
    pixel.paint(seat, (d < 0.55) & (f.yy < 8), c[2])
    pixel.paint(seat, (d < 0.55) & (f.yy < 6), c[3])
    layers.append(f.layer(seat))
    return grounded(f, f.done(layers), 9, 15, 7, 1.3)


def shell_heap() -> np.ndarray:
    """Pearl oysters, opened: what the divers bring up, and what ends in every railing."""
    f = Rigging(2, 2, seed=3)
    layers = []
    spots = [(6, 20), (13, 18), (20, 21), (9, 23), (16, 23), (3, 25), (22, 25), (11, 26), (18, 27)]
    for k, (x, y) in enumerate(spots):
        rows = "..33..\n.3443.\n34p432\n132221\n.1111." if k % 3 else ".333..\n34443.\n344432\n.12221\n..111."
        layers.append(f.grid(rows, {"1": PEARL[0], "2": PEARL[1], "3": PEARL[2], "4": PEARL[3], "p": PINK[2] if k % 2 else SHALLOW[2]}, x, y))
    layers.append(f.pearl(14, 14, True))
    return grounded(f, f.done(layers), 17, 30.5, 14, 1.8)


def drying_net() -> np.ndarray:
    """A net hung over a frame, with floats of cork and one star that does not belong there."""
    f = Rigging(4, 3)
    layers = [f.pole(3, 5, 4, 42), f.pole(57, 5, 4, 42), f.beam(1, 7, 62, 4)]
    layers.append(f.net([(6, 11), (58, 11), (55, 38), (46, 34), (38, 41), (27, 35), (18, 42), (9, 36)], [(9, 11), (19, 11), (29, 11), (39, 11), (49, 11)], "star_driftwood"))
    layers.append(f.grid("..a..\n..a..\naabaa\n.aba.\na...a", {"a": CORAL[2], "b": CORAL[3]}, 40, 24))
    layers += [f.wrap(2, 40, 6, 4), f.wrap(56, 40, 6, 4)]
    return grounded(f, f.done(layers), 33, 46, 30, 1.8)


def planter(look: int) -> np.ndarray:
    """A garden in half a barrel: beans on strings, or herbs and flowers."""
    f = Rigging(2, 3, seed=11 + look)
    layers = []
    if look == 0:
        layers += [f.strut((9, 34), (15, 4), 1.8), f.strut((23, 34), (17, 4), 1.8)]
        green = f.blank()
        for k in range(26):
            y = 32 - k
            x = 16 + round(7 * float(steady.sin(k * 0.9)) * (y / 34))
            pixel.grid(green, x - 1, y, ".g.\ngGg", {"g": LEAF[1], "G": LEAF[2 + k % 2]})
            if k % 6 == 3:
                pixel.grid(green, x + 1, y, "o\nO", {"o": GOLD[1], "O": GOLD[2]})
        layers.append(f.layer(green))
    else:
        green = f.blank()
        for k in range(26):
            x, y = 5 + (k * 7) % 21, 32 - (k * 5) % 12 - (3 if 8 < (k * 7) % 21 < 16 else 0)
            pixel.grid(green, x, y, ".g.\ngGg\n.g.", {"g": LEAF[1], "G": LEAF[2 + k % 2]})
        for k in range(8):
            x, y = 6 + (k * 11) % 19, 20 + (k * 5) % 11
            c = (BLOOM, YELLOW, VIOLET)[k % 3]
            pixel.grid(green, x, y, ".a.\naba\n.a.", {"a": c[2], "b": c[4]})
        layers.append(f.layer(green))
    tub = f.blank()
    for x in range(4, 28):
        part = (x - 4) / 23
        pixel.rect(tub, x, 34, 1, 12, PLANK[3] if part < 0.2 else PLANK[2] if part < 0.6 else PLANK[1])
        if x % 5 == 0:
            pixel.rect(tub, x, 35, 1, 11, PLANK[1])
    pixel.rect(tub, 4, 37, 24, 2, TAR[3])
    pixel.rect(tub, 4, 38, 24, 1, TAR[1])
    pixel.rect(tub, 4, 34, 24, 1, PLANK[4])
    layers.append(f.layer(tub))
    return grounded(f, f.done(layers), 17, 46.2, 14, 1.7)


# Signs ---------------------------------------------------------------------------------------------

LETTERS = {"S": "111\n1..\n111\n..1\n111", "K": "1.1\n1.1\n11.\n1.1\n1.1", "E": "111\n1..\n11.\n1..\n111", "I": "1\n1\n1\n1\n1", "N": "1..1\n11.1\n1.11\n1..1\n1..1"}


def village_sign() -> np.ndarray:
    """The name of the village, tied together from bits of rope, and below it what people here say instead of hello."""
    f = Rigging(4, 3)
    layers = [f.pole(6, 4, 4, 43), f.pole(54, 4, 4, 43), f.board(2, 9, 60, 17)]
    name = f.blank()
    x = 14
    for ch in "SKEIN":
        rows = LETTERS[ch].split("\n")
        for dy, row in enumerate(rows):
            for dx, one in enumerate(row):
                if one == "1":
                    pixel.rect(name, x + dx * 2, 12 + dy * 2, 2, 2, TAR[1])
                    pixel.put(name, x + dx * 2, 12 + dy * 2, TAR[3])
        x += len(rows[0]) * 2 + 2
    layers.append(name)
    layers += [f.pearl(5, 15, True), f.pearl(55, 15, True), f.wrap(5, 5, 6, 3), f.wrap(53, 5, 6, 3)]
    layers += [f.board(14, 29, 36, 8, CREAM), f.rope([(18, 25), (18, 29)], thick=1), f.rope([(45, 25), (45, 29)], thick=1)]
    small = f.blank()
    for k, (x, n) in enumerate(((18, 7), (27, 5), (34, 10))):
        pixel.rect(small, x, 32, n, 1, TAR[2])
        pixel.rect(small, x + 1, 34, n - 2, 1, TAR[3])
    layers.append(small)
    return grounded(f, f.done(layers), 33, 46.2, 30, 1.7)


def kip_board() -> np.ndarray:
    """Kip's board of times. The first name on it is his, and has been wiped and written again rather often."""
    f = Rigging(3, 3)
    layers = [f.pole(5, 8, 4, 39), f.pole(39, 8, 4, 39), f.board(2, 7, 44, 28)]
    slate = f.blank()
    pixel.rect(slate, 5, 10, 38, 22, "#23454a")
    pixel.rect(slate, 5, 10, 38, 1, "#152b2f")
    layers.append(slate)
    chalk = f.blank()
    c, dim = PEARL[2], "#5f8782"
    pixel.grid(chalk, 7, 12, "y.y.y\nyyyyy\nyyyyy", {"y": GOLD[2]})
    for k, y in enumerate((13, 18, 22, 26)):
        shade = c if k else GOLD[3]
        if k:
            pixel.rect(chalk, 8, y, 1, 2, shade)
        for i, n in enumerate(((4, 3), (3, 5), (5, 2), (2, 4))[k]):
            pixel.rect(chalk, 14 + i * 7, y, n, 1, shade)
            pixel.rect(chalk, 14 + i * 7, y + 1, max(1, n - 1), 1, shade)
        for i in range(3):
            pixel.rect(chalk, 32 + i * 3, y, 2, 2, shade)
    for x, y in ((13, 15), (18, 11), (22, 15), (26, 12), (28, 15), (16, 16)):
        pixel.rect(chalk, x, y, 3, 1, dim)
    layers.append(chalk)
    layers.append(f.grid("ww\nwW", {"w": PEARL[2], "W": PEARL[1]}, 39, 33))
    layers.append(f.sail([(6, 0), (6, 9), (17, 4)], CORAL, 4))
    return grounded(f, f.done(layers), 25, 46.2, 22, 1.7)


# Lights --------------------------------------------------------------------------------------------

def lantern_post(color: str) -> np.ndarray:
    """A bent pole with one paper lantern. After the dark night there is only the hook."""
    f = Rigging(2, 3)
    layers = [f.pole(7, 8, 4, 38), f.strut((9, 9), (14, 4), 3), f.strut((14, 4), (21, 5), 2.6), f.wrap(6, 39, 6, 6), f.wrap(6, 12, 6, 3)]
    if color == "bare":
        layers += [f.grid("i.\n.i\nii", {"i": IRON[3]}, 20, 7), f.tag(12, 20, CREAM)]
    else:
        layers += [f.rope([(21, 6), (21, 9)], thick=1), f.paper(18, 9, color, False, tall=True)]
    return grounded(f, f.done(layers), 10, 45.8, 7, 1.6)


def lantern_light(color: str) -> np.ndarray:
    f = Rigging(2, 3)
    out = f.blank()
    r = LANTERNS[color]
    d = (f.xx + 0.5 - 21.5) ** 2 + (f.yy + 0.5 - 14) ** 2
    pixel.paint(out, (d < 100) & (d > 44) & ((f.xx * 2 + f.yy * 3) % 7 == 0), r[1])
    pixel.over(out, f.done([f.paper(18, 9, color, True, tall=True)]))
    for y in (11, 13, 15, 17):  # the pole beside it is lit as well
        pixel.put(out, 10, y, r[2])
    return out


POOLS = {  # the light on the planks, from the rim to the middle; pure pink on wood would look red
    "gold": ("#6b5232", "#8a6638", "#b0823f", "#d3a350"),
    "pink": ("#5b5068", "#7d6b82", "#a5889b", "#c9a6b2"),
    "blue": ("#3b5a7e", "#4f7698", "#6b98ba", "#8dbbd6"),
    "violet": ("#524f82", "#6c679f", "#8a84bf", "#aca5da"),
    "mint": ("#3c6668", "#4f827e", "#6ba298", "#8dc3b2"),
}


def light_pool(color: str, small: bool = False) -> np.ndarray:
    """Planks in the light of a paper lantern: warm in the middle, broken at the rim. It lies on whole tiles of a deck."""
    w, h = (3, 2) if small else (5, 3)
    f = Rigging(w, h)
    wood = np.vstack([np.hstack([planks((x * 2 + y) % 4) for x in range(w)]) for y in range(h)])
    seam = wood[..., :3].astype(int).sum(axis=2) < 420
    d = ((f.xx + 0.5 - f.w / 2) / (f.w / 2 - 2)) ** 2 + ((f.yy + 0.5 - f.h / 2) / (f.h / 2 - 2)) ** 2
    img = f.blank()
    checker = (f.xx + f.yy) % 2 == 0
    sparse = checker & (f.yy % 2 == 0)
    rim, low, mid, top = POOLS[color]
    for far, shade, where in ((1.0, rim, sparse), (0.82, rim, checker), (0.62, low, checker | True), (0.42, mid, checker), (0.3, mid, checker | True), (0.14, top, checker), (0.07, top, checker | True)):
        pixel.paint(img, (d < far) & where, shade)
    pixel.paint(img, (d < 0.62) & seam, rim)
    pixel.paint(img, (d < 0.3) & seam, low)
    return img


# In the wind ---------------------------------------------------------------------------------------

def kite(frame: int) -> np.ndarray:
    """A kite like a manta ray, tied to a railing and left there, because there is always wind."""
    f = Rigging(4, 6, seed=17)
    lift, turn = (0, -1, -2, -1)[frame], (0, 1, 0, -1)[frame]
    cx, cy = 40 + turn, 18 + lift
    body = f.blank()
    shape = pixel.poly(f.w, f.h, [(cx, cy - 11), (cx + 19, cy - 1), (cx + 9, cy + 3), (cx, cy + 14), (cx - 9, cy + 3), (cx - 19, cy - 1)])
    pixel.paint(body, shape, VIOLET[2])
    pixel.paint(body, shape & (f.xx < cx), VIOLET[3])
    pixel.paint(body, shape & (np.abs(f.xx - cx) > 11), SHALLOW[2])
    pixel.paint(body, shape & (np.abs(f.xx - cx) > 11) & (f.xx < cx), SHALLOW[3])
    pixel.paint(body, shape & (f.xx == cx), VIOLET[1])
    pixel.paint(body, shape & (f.yy == cy - 1), VIOLET[1])
    for x in (cx - 5, cx + 4):
        pixel.rect(body, x, cy - 5, 2, 2, DEEP[1])
    layers = []
    string = f.rope(curve((8, 94), (cx, cy), 9, 14), thick=1)
    tail = [(cx, cy + 14), (cx + 4 - turn * 2, cy + 22), (cx + 1 + turn, cy + 30), (cx + 6 - turn * 2, cy + 38)]
    layers.append(f.rope(tail, thick=1))
    for (x, y), r in zip(tail[1:], (YELLOW, PINK, MINT_SAIL)):
        layers.append(f.grid("a.a\naba\na.a", {"a": r[2], "b": r[1]}, x - 1, y - 1))
    layers.append(f.layer(body))
    out = f.blank()
    pixel.over(out, string)
    pixel.over(out, f.done(layers))
    return out


def shell_chime(frame: int) -> np.ndarray:
    """Shells on threads. They have three notes and never play them in the same order."""
    f = Rigging(2, 3)
    layers = [f.pole(3, 4, 3, 42), f.beam(3, 5, 24, 3), f.wrap(2, 40, 5, 5)]
    out = f.blank()
    pixel.over(out, f.done(layers))
    for k, (x, n) in enumerate(((11, 9), (15, 14), (19, 11), (23, 16))):
        sway = ((0, 1, 0, -1)[(frame + k) % 4])
        for y in range(8, 8 + n):
            pixel.put(out, x + (sway if y > 8 + n // 2 else 0), y, TAR[4])
        r = (PEARL, SHALLOW, PINK, PEARL)[k]
        pixel.grid(out, x - 1 + sway, 8 + n, ".3.\n343\n232\n.1.", {"1": r[1], "2": r[2], "3": r[3], "4": r[4]})
    return grounded(f, out, 6, 45.8, 6, 1.5)


def bunting() -> np.ndarray:
    """Small flags cut from the ends of old sails."""
    f = Rigging(4, 2)
    out = f.blank()
    rope = curve((0, 4), (63, 4), 9, 20)
    flags = []
    for k in range(7):
        t = (k + 0.7) / 7.4
        x, y = 63 * t, 4 + 9 * 4 * t * (1 - t)
        r = (PINK, YELLOW, MINT_SAIL, VIOLET, CORAL, SKY, YELLOW)[k]
        flags.append(f.sail([(x - 3.5, y), (x + 3.5, y), (x, y + 9)], r, 9))
    pixel.over(out, f.done(flags))
    pixel.over(out, f.rope(rope))
    return out


# Hanging below a deck ------------------------------------------------------------------------------

def basket(frame: int, long_: bool) -> np.ndarray:
    """A basket on a rope, on its way up from the sea with somebody's lunch, or down with an empty jug."""
    f = Rigging(2, 5 if long_ else 3)
    y = f.h - 16 + (0, 1, 1, 0)[frame]
    out = f.blank()
    pixel.over(out, f.rope([(16, 0), (16, y - 8)]))
    layers = [f.rope([(16, y - 9), (8, y + 1)], thick=1), f.rope([(16, y - 9), (24, y + 1)], thick=1)]
    layers.append(f.grid("..FfF...\n.FfwfF..\nfFwwffF.", {"f": SKY[1], "F": SKY[2], "w": SKY[4]} if long_ else {"f": GOLD[1], "F": GOLD[2], "w": GOLD[3]}, 12, y - 1))
    rows = "3333333333333333\n1212121212121212\n.32121212121211.\n.13232323232321.\n.32121212121211.\n..323232323231..\n..121212121211.."
    layers.append(f.grid(rows, {"1": PLANK[1], "2": PLANK[2], "3": PLANK[3]}, 8, y + 2))
    pixel.over(out, f.done(layers))
    return sunk(out, 0.12)


def hanging_net() -> np.ndarray:
    """A net slung under a deck for things that fall. There are a shoe, a spoon and a melon in it."""
    f = Rigging(4, 3)
    out = f.blank()
    things = [f.grid(".33.\n3432\n3322\n.21.", {"1": LEAF[0], "2": LEAF[1], "3": LEAF[2], "4": LEAF[3]}, 28, 26), f.grid("bb...\nbBbbb\nbbbbb", {"b": CORAL[1], "B": CORAL[2]}, 36, 27), f.grid("i....\niIiii", {"i": IRON[3], "I": IRON[4]}, 20, 27)]
    pixel.over(out, f.done(things))
    pixel.over(out, f.net([(2, 0), (62, 0), (52, 20), (40, 32), (26, 33), (12, 20)], (), "star_driftwood"))
    return sunk(out, 0.12)


def wonder_hat() -> np.ndarray:
    """A hat that blew onto a strut nobody can reach. Everybody knows whose it is."""
    f = Rigging(1, 1)
    return f.done([f.grid("....yyy....\n...yYYyy...\n...rrrrr...\n.yyyyyyyyy.\nyYYyyyyyyyw", {"y": YELLOW[2], "Y": YELLOW[3], "r": VIOLET[1], "w": YELLOW[1]}, 2, 9)])


CHEST_SHUT = """
..22222222222..
.2344444444331.
234bbbbbbbb4321
23b22222222b321
2bbbbbkkbbbbb21
bBBBBkyykBBBBb1
b2222kyYk2222b1
b22222kk22222b1
b23222222222b11
b22222222222b11
.bbbbbbbbbbbb1.
"""
CHEST_OPEN = """
.2222222222222.
23444444444432.
2b11111111111b1
2b10000000001b1
.b0ggGgyGg00b1.
bBBBBBBBBBBBBb1
b22222kk22222b1
b22222kk22222b1
b23222222222b11
b22222222222b11
.bbbbbbbbbbbb1.
"""


def chest(open_: bool) -> np.ndarray:
    """A sea chest in Skein's orange-red, bound with rope and set with shell."""
    f = Rigging(1, 1)
    rows = (CHEST_OPEN if open_ else CHEST_SHUT).strip("\n")
    ink = {"0": TAR[0], "1": RED[1], "2": RED[2], "3": RED[3], "4": RED[4], "b": TAR[2], "B": TAR[4], "k": TAR[0], "y": PEARL[2], "Y": PEARL[4], "g": GOLD[2], "G": GOLD[4]}
    return f.done([f.grid(rows, ink, 0, 15 - len(rows.split("\n")))])

