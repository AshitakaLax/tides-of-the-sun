"""The square of Brass Quay and what stands in its streets: the teapot fountain, stalls, awnings, the
tram, washing, roofs one can run over, and the neon that comes on at night."""

from __future__ import annotations

import numpy as np

import palette
import pixel
import steady
from houses import LINE, RAMP, blend
from make_tiles_verbena import shadow
from townhouses import Town

WALL, COB, PAVE, TIMBER, IRON, BRASS = (RAMP[n] for n in ("terrace", "cobble", "paving", "timber", "iron", "brass"))
WHITE, AMBER, SEA = RAMP["wall_white"], RAMP["amber"], RAMP["shallow"]


# The fountain --------------------------------------------------------------------------------------

def _oval(f: Town, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    return ((f.xx + 0.5 - cx) / rx) ** 2 + ((f.yy + 0.5 - cy) / ry) ** 2 <= 1


def fountain(frame: int) -> np.ndarray:
    """A brass teapot as tall as two people pours for ever into a basin just wide enough to fall into."""
    f = Town(5, 6)
    img = f.blank()
    rim, low = _oval(f, 40, 69, 39, 16), _oval(f, 40, 79, 39, 16)
    wall = low | (f.box(1, 69, 78, 10))
    pixel.paint(img, wall, WALL[2])
    pixel.paint(img, wall & (f.xx < 24), WALL[3])
    pixel.paint(img, wall & (f.xx > 60), blend(WALL[2], WALL[1], 0.5))
    pixel.paint(img, wall & ((f.xx + 3) % 11 == 0), WALL[1])
    pixel.paint(img, wall & pixel.shift(rim, 0, 5) & ~pixel.shift(rim, 0, 4), WALL[1])
    band = wall & pixel.shift(rim, 0, 8) & ~pixel.shift(rim, 0, 5)  # painted tiles around the basin
    pixel.paint(img, band, RAMP["wall_mint"][2])
    pixel.paint(img, band & (f.xx % 6 < 2), WHITE[3])
    pixel.paint(img, band & (f.xx % 6 == 3), RAMP["wall_coral"][2])
    pixel.paint(img, rim, WALL[3])
    pixel.paint(img, rim & ~pixel.shift(rim, 1, 1), WALL[4])
    pool = _oval(f, 40, 69, 34, 12.4)
    pixel.paint(img, pool, WALL[0])
    pool &= pixel.shift(pool, 0, 2)
    pixel.paint(img, pool, SEA[2])
    pixel.paint(img, pool & ~pixel.shift(pool, 0, 3), SEA[1])
    for cx, cy, start in ((40, 70, 0), (66, 69, 2)):  # rings that run outward
        far = steady.hypot((f.xx + 0.5 - cx), (f.yy + 0.5 - cy) * 2.6)
        pixel.paint(img, pool & ((far - frame * 3 - start) % 9 < 1.2) & (far > 6) & ((f.xx + f.yy * 3) % 7 < 5), SEA[3])
    for x, y in ((22, 74), (30, 76), (52, 77), (57, 73), (45, 78)):  # wishes
        pixel.rect(img, x, y, 2, 1, BRASS[3] if (x + frame) % 3 else BRASS[4])
    layers = [f.layer(img)]
    # A stone foot, then the pot.
    foot = f.blank()
    for y in range(46, 68):
        w = 8 + (0 if y < 50 or y > 63 else -2) + (3 if y > 64 else 0) + (3 if y < 48 else 0)
        pixel.rect(foot, 38 - w, y, w * 2, 1, WALL[3])
        pixel.rect(foot, 38 - w, y, 3, 1, WALL[4])
        pixel.rect(foot, 38 + w - 5, y, 5, 1, WALL[1])
    layers.append(f.layer(foot))
    far = steady.hypot((f.xx + 0.5 - 17) / 1.0, (f.yy + 0.5 - 31) / 1.15)
    grip = f.blank()
    ring = (far < 11) & (far > 7) & (f.xx < 22)
    pixel.paint(grip, ring, BRASS[2])
    pixel.paint(grip, ring & (far > 9.8), BRASS[3])
    pixel.paint(grip, ring & (far < 8), BRASS[1])
    layers.append(f.layer(grip))
    layers += [f.limb([(50, 38), (58, 32), (63, 20)], [11, 8, 5.4], "brass", dark=2), f.limb([(61, 18), (67, 18)], [3, 4], "brass")]
    pot = f.blank()
    body = _oval(f, 38, 33, 20, 16)
    pixel.paint(pot, body, BRASS[2])
    pixel.paint(pot, body & ~_oval(f, 34, 29, 20, 16), BRASS[1])
    pixel.paint(pot, _oval(f, 32, 26, 9, 6) & body, BRASS[3])
    pixel.paint(pot, _oval(f, 29, 24, 3.4, 2.4), BRASS[4])
    belt = body & (np.abs(f.yy - 35 - ((f.xx - 38) / 20.0) ** 2 * -3) < 3.4)
    pixel.paint(pot, belt, RAMP["wall_mint"][1])
    pixel.paint(pot, belt & (f.xx < 30), RAMP["wall_mint"][2])
    pixel.paint(pot, belt & ((f.xx + 1) % 8 < 3) & (np.abs(f.yy - 33.5) < 1.6), RAMP["wall_coral"][2])
    layers.append(f.layer(pot))
    lid = f.blank()
    pixel.paint(lid, _oval(f, 38, 19, 13, 6) & (f.yy < 20), BRASS[2])
    pixel.paint(lid, _oval(f, 35, 17, 6, 3) & (f.yy < 20), BRASS[3])
    pixel.rect(lid, 24, 19, 28, 2, BRASS[3])
    pixel.rect(lid, 24, 21, 28, 1, BRASS[1])
    layers += [f.layer(lid), f.limb([(38, 10)], [6], "coral_gold"), f.dots([(37, 9, BRASS[4])])]
    # The tea.
    tea = f.blank()
    path = [(66 + min(4.0, k * 0.16), 19 + k * k * 0.022 + k * 0.35) for k in range(42)]
    for k, (x, y) in enumerate(path):
        for d in range(4):
            tone = SEA[4] if (k + d * 3 - frame * 4) % 11 < 4 else SEA[3] if d < 3 else SEA[2]
            pixel.put(tea, int(x) + d, int(y), tone)
            pixel.put(tea, int(x) + d, int(y) + 1, tone)
    tea[f.yy > 69] = 0
    layers.append(f.layer(tea))
    out = f.done(layers)
    for i, (x, y) in enumerate(((66, 67), (75, 66), (69, 64), (63, 70), (73, 71), (70, 72))):
        up = (frame + i) % 3
        pixel.rect(out, x, y - up, 2 - up % 2, 1, SEA[4])
    return shadow(out, 44, 91, 38, 4)


def mosaic() -> np.ndarray:
    """A compass rose in the paving around the fountain."""
    f = Town(11, 9)
    img = f.blank()
    dx, dy = f.xx + 0.5 - 88, (f.yy + 0.5 - 72) * 1.22
    far, angle = steady.hypot(dx, dy), np.degrees(steady.arctan2(dy, dx)) % 360
    ring = (far < 86) & (far > 78)
    pixel.paint(img, ring, PAVE[4])
    pixel.paint(img, ring & (np.floor(angle / 7.5) % 2 == 0), RAMP["wall_mint"][2])
    pixel.paint(img, ((far < 87) & (far >= 86)) | ((far <= 78) & (far > 77)), PAVE[1])
    point = np.abs((angle + 22.5) % 45 - 22.5)
    long_ = (np.floor((angle + 22.5) / 45) % 2 == 0)
    reach = np.where(long_, 75, 60)
    width = np.where(long_, 15, 12)
    star = (far < 75) & (point < np.maximum(0, (reach - far) / reach) * width + 0.3) & (far > 24)
    left = ((angle + 22.5) % 45 - 22.5) < 0
    pixel.paint(img, star & left, RAMP["wall_coral"][2])
    pixel.paint(img, star & ~left, blend(RAMP["wall_coral"][2], RAMP["wall_coral"][1], 0.7))
    pixel.paint(img, star & ~long_ & left, RAMP["wall_mint"][2])
    pixel.paint(img, star & ~long_ & ~left, RAMP["wall_mint"][1])
    pixel.paint(img, (far < 52) & (far > 50), PAVE[4])
    return img


# Stalls and awnings --------------------------------------------------------------------------------

def _canopy(f: Town, layers: list[np.ndarray], ramp: str) -> None:
    layers.append(f.rods(3, 42, 16, 31))
    layers.append(f.awning(6, 3, 36, 11, ramp, 4, 6))


def _counter(f: Town, cloth: str) -> np.ndarray:
    img, w, c = f.blank(), RAMP["wood"], RAMP[cloth]
    pixel.rect(img, 3, 30, 42, 1, w[4])
    pixel.rect(img, 3, 31, 42, 2, w[3])
    pixel.rect(img, 4, 33, 40, 12, c[2])
    pixel.rect(img, 4, 33, 40, 2, c[1])
    for x in range(8, 44, 6):
        pixel.rect(img, x, 35, 1, 10, c[1])
        pixel.rect(img, x + 1, 35, 1, 10, c[3])
    pixel.rect(img, 4, 44, 40, 1, c[1])
    return f.layer(img)


def _ball(f: Town, img: np.ndarray, x: int, y: int, ramp: str, leaf: bool = False) -> None:
    r = RAMP[ramp]
    pixel.grid(img, x, y, ".32.\n3222\n2221\n.11.", {"1": r[1], "2": r[2], "3": r[3]})
    if leaf:
        pixel.put(img, x + 2, y - 1, RAMP["leaf"][3])


def _heap(f: Town, spots: list[tuple[int, int, str]], leaf: bool = False) -> np.ndarray:
    img = f.blank()
    for x, y, ramp in spots:
        _ball(f, img, x, y, ramp, leaf)
    return f.layer(img)


def _neat_rows(ramps: tuple[str, ...], top: int = 24, rows: int = 2) -> list[tuple[int, int, str]]:
    """The way the Quieted lay out their wares: one of a kind, on a line, with the same gap."""
    return [(5 + i * 5, top + k * 4, ramps[k % len(ramps)]) for k in range(rows) for i in range(8)]


def stall_fruit(neat: bool) -> np.ndarray:
    f = Town(3, 3)
    layers: list[np.ndarray] = []
    if neat:
        layers += [_heap(f, _neat_rows(("coral_gold", "coral_gold"))), _counter(f, "wall_mint")]
    else:
        layers += [_heap(f, [(5, 26, "coral_gold"), (9, 26, "amber"), (13, 26, "coral_gold"), (7, 23, "amber"), (11, 23, "coral_gold"), (9, 20, "coral_gold"),
                             (19, 26, "leaf"), (23, 26, "leaf"), (21, 23, "leaf"), (28, 26, "red"), (32, 26, "coral_pink"), (30, 23, "red"), (38, 25, "coral_gold"), (40, 27, "amber")], True),
                   _counter(f, "wall_mint"),
                   f.grid("..33..\n.3222.\n322221\n322221\n.2221.", palette.keys(**{"0123": "leaf"}), 35, 38), f.barrel_top(4, 39, "coral_gold")]
    _canopy(f, layers, "coral_pink")
    if not neat:
        layers += [f.board(33, 16, 10, 8, "wall_cream", "3.3\n.3.\n3.3", {"3": RAMP["red"][2]}), f.limb([(16, 17), (15, 22), (18, 24)], [2.4, 3, 2], "coral_gold")]
    return f.done(layers, (25, 46, 23, 2))


FISH = ".33..3\n3k2332\n322221\n.11..1"


def stall_fish(neat: bool) -> np.ndarray:
    f = Town(3, 3)
    layers: list[np.ndarray] = []
    ice = f.blank()
    pixel.rect(ice, 4, 25, 40, 6, RAMP["cyan"][3])
    for x in range(5, 44, 3):
        pixel.put(ice, x, 25 + x % 4, WHITE[3])
    layers.append(f.layer(ice))
    ink = lambda ramp: {"1": RAMP[ramp][1], "2": RAMP[ramp][2], "3": RAMP[ramp][3], "k": RAMP["wood"][0]}
    if neat:
        layers += [f.grid(FISH, ink("steel"), 5 + i * 7, 25) for i in range(6)]
    else:
        for x, y, ramp in ((4, 26, "steel"), (11, 24, "coral_pink"), (18, 26, "tide"), (17, 22, "steel"), (25, 25, "steel")):
            layers.append(f.grid(FISH, ink(ramp), x, y))
        layers.append(f.grid(".3333..\n332222.\n32k2k21\n3222221\n.22222.\n2.2.2.2\n2.2..2.2\n.2..2..1", ink("plum"), 34, 21))
    layers.append(_counter(f, "blue"))
    _canopy(f, layers, "teal")
    if not neat:
        for x in (10, 16, 22):
            layers.append(f.grid("k.\n33\n32\n32\n21\n.1\n33", ink("steel"), x, 15))
        layers.append(f.grid("k..k..\nkkkk..\nkYkY.k\nkkkk.k\n.kkkk.\n.k.k..", {"k": RAMP["hair_black"][2], "Y": AMBER[3]}, 37, 41))
    return f.done(layers, (25, 46, 23, 2))


def stall_brass(neat: bool) -> np.ndarray:
    """Gears, keys and lamps. When all is well, half of it ticks."""
    f = Town(3, 3)
    if neat:
        layers = [f.brass_gear(8 + i * 6.4, 27, 3, 6, 0, hole=False) for i in range(6)]
    else:
        layers = [f.brass_gear(10, 24, 6, 8, 5), f.brass_gear(19, 27, 4, 7, 10, "dredge", False), f.brass_gear(26, 26, 5, 8, 0, "steel", False),
                  f.grid("..b..\n.bBb.\nb3w3b\nbwkwb\nb3w3b\n.bbb.\n.b.b.", {"b": BRASS[1], "B": BRASS[3], "3": WHITE[3], "w": WHITE[2], "k": IRON[0]}, 32, 23),
                  f.lamp(38, 23)]
    layers.append(_counter(f, "plum"))
    _canopy(f, layers, "coral_gold")
    if not neat:
        for x, n in ((9, 6), (15, 4), (32, 7)):
            strip = f.blank()
            pixel.rect(strip, x, 15, 1, n, IRON[2])
            layers += [strip, f.brass_gear(x + 0.5, 16 + n, 2.6, 6, x, hole=False)]
        layers.append(f.board(30, 36, 11, 8, "wall_cream", "33.33\n.333.\n33.33", {"3": BRASS[1]}))
    return f.done(layers, (25, 46, 23, 2))


def stall_cloth(neat: bool) -> np.ndarray:
    """Bolts of the Dyers' cloth."""
    f = Town(3, 3)
    layers: list[np.ndarray] = []
    colors = ("wall_mint",) * 6 if neat else ("coral_pink", "coral_gold", "teal", "bougain", "blue", "leaf")
    for i, ramp in enumerate(colors):
        h = 6 if neat else (8, 6, 9, 6, 8, 5)[i]
        img, r = f.blank(), RAMP[ramp]
        pixel.rect(img, 5 + i * 6 + i // 3, 30 - h, 6, h, r[2])
        pixel.rect(img, 5 + i * 6 + i // 3, 30 - h, 6, 1, r[3])
        pixel.rect(img, 10 + i * 6 + i // 3, 30 - h, 1, h, r[1])
        layers.append(f.layer(img))
    layers.append(_counter(f, "wall_cream"))
    if not neat:
        for x, ramp, n in ((9, "coral_pink", 12), (18, "blue", 9), (30, "coral_gold", 13)):
            layers.append(f.cloth([(x, 31), (x + 6, 31), (x + 7, 31 + n), (x - 1, 31 + n - 2)], ramp, folds=[((x + 3, 33), (x + 3, 30 + n))]))
    _canopy(f, layers, "bougain")
    if not neat:
        for i, ramp in enumerate(("teal", "coral_gold", "wall_white", "red")):
            layers.append(f.cloth([(8 + i * 9, 16), (13 + i * 9, 16), (12 + i * 9, 23), (9 + i * 9, 24)], ramp))
    return f.done(layers, (25, 46, 23, 2))


def street_awning(ramp: str) -> np.ndarray:
    """An awning on two poles, wide enough for a magpie the size of a cart. People walk under it."""
    f = Town(5, 5)
    return f.done([f.rods(6, 68, 24, 55), f.awning(8, 3, 64, 20, ramp, 6, 8)], (42, 78, 30, 2))


def awning_deck(ramp: str) -> np.ndarray:
    """The same canvas from above: good to land on, if one is thirteen and light."""
    f = Town(3, 2)
    a, c, img = RAMP[ramp], RAMP["wall_cream"], f.blank()
    for y in range(2, 26):
        dip = abs(y - 13) / 13
        for x in range(0, 48):
            color = a if x // 6 % 2 == 0 else c
            tone = color[3] if y < 5 else color[2]
            if 9 < y < 18 and 8 < x < 40:
                tone = blend(color[2], color[1], 0.3 + 0.3 * (1 - dip) * (12 < x < 36))
            if x % 6 == 5:
                tone = blend(color[2], color[1], 0.55)
            pixel.put(img, x, y, tone)
    for x in range(48):
        color = a if x // 6 % 2 == 0 else c
        pixel.put(img, x, 26, color[1])
        pixel.put(img, x, 27, blend(color[2], color[1], 0.3))
        if 0 < x % 6 < 5:
            pixel.put(img, x, 28, color[1])
    pixel.rect(img, 0, 1, 48, 1, TIMBER[3])
    pixel.rect(img, 0, 0, 48, 1, TIMBER[0])
    return pixel.outline(img, LINE)


# Roofs one can run over ------------------------------------------------------------------------------

ROOFS = {"coral": ("wall_coral", "wall_mint", "coral_gold"), "mint": ("wall_mint", "wall_coral", "coral_pink"),
         "cream": ("wall_cream", "blue", "bougain"), "rose": ("wall_rose", "teal", "coral_gold")}


def roof_deck(columns: int) -> np.ndarray:
    """A flat roof of clay tiles behind a low white parapet, as wide as the house under it."""
    f = Town(columns, 2)
    img, r = f.blank(), RAMP["roof"]
    base, seam = blend(r[2], RAMP["wall_coral"][2], 0.55), blend(r[2], r[1], 0.35)
    pixel.rect(img, 0, 0, f.w, f.h, base)
    for y in range(0, 32, 8):
        pixel.rect(img, 0, y + 7, f.w, 1, seam)
        for x in range((y // 8 % 2) * 4, f.w, 8):
            pixel.rect(img, x + 7, y, 1, 8, seam)
            if (x * 3 + y * 5) % 11 == 0:
                pixel.rect(img, x, y, 7, 7, blend(base, RAMP["wall_coral"][3], 0.5))
    for x, tones in ((0, (WHITE[0], WHITE[3], WHITE[2], WHITE[1])), (f.w - 4, (WHITE[1], WHITE[3], WHITE[2], WHITE[0]))):
        for k, tone in enumerate(tones):
            pixel.rect(img, x + k, 0, 1, f.h, tone)
    pixel.rect(img, 0, 0, f.w, 1, WHITE[0])
    pixel.rect(img, 1, 1, f.w - 2, 1, WHITE[3])
    pixel.rect(img, 1, 2, f.w - 2, 1, WHITE[2])
    pixel.rect(img, 4, 3, f.w - 8, 1, r[1])
    return img


def roof_front(night: bool, columns: int, look: str) -> np.ndarray:
    """The front of a flat-roofed house, three tiles high. Its top row is the parapet one jumps from."""
    wall, shutters, blossom = ROOFS[look]
    f = Town(columns, 3, night)
    rim = f.blank()
    pixel.rect(rim, 0, 0, f.w, 1, WHITE[3])
    pixel.rect(rim, 0, 1, f.w, 3, WHITE[3])
    pixel.rect(rim, 0, 4, f.w, 1, WHITE[2])
    pixel.rect(rim, 0, 5, f.w, 1, WHITE[1])
    for x in range(5, f.w - 4, 8):
        pixel.rect(rim, x, 2, 1, 2, WHITE[2])
    layers = [f.plaster(1, 2, f.w - 2, 46, wall, 9, bare=((f.w - 16, 12),)), f.layer(rim)]
    door, windows = {4: (22, (45,)), 6: (50, (18, 81)), 7: (56, (19, 90))}[columns]
    layers += [f.door(door - 7, 22, 25, 14, shutters), f.step(door - 10, 20, 2), f.lamp(door + 11 if columns > 4 else 6, 20)]
    for i, x in enumerate(windows):
        layers.append(f.sash(x - 6, 17, 12, 15, shutters, box=blossom if i == 0 else "", dark=i == 1 and columns == 6, who="cat" if i == 1 and columns == 7 else ""))
    return f.done(layers)


def courtyard() -> np.ndarray:
    """The yard between two flat roofs, with an awning over it that somebody light can land on. Nobody
    gets in from the street: the cart has stood in front since spring."""
    f = Town(7, 5)
    img, w = f.blank(), RAMP["wall_cream"]
    back = blend(w[1], w[0], 0.45)
    pixel.rect(img, 0, 0, f.w, f.h, back)
    pixel.rect(img, 0, 0, f.w, 5, blend(w[0], RAMP["umber"][0], 0.35))
    pixel.rect(img, 0, 0, 5, f.h, blend(w[0], RAMP["umber"][0], 0.2))
    pixel.rect(img, 0, 68, f.w, 12, COB[1])
    for y in (70, 74):
        for x in range((y % 8) // 2, f.w, 7):
            pixel.rect(img, x, y, 5, 2, blend(COB[1], COB[2], 0.6))
    pixel.rect(img, 0, 66, f.w, 2, blend(w[0], w[1], 0.2))
    pixel.rect(img, 0, 78, f.w, 1, WALL[4])
    pixel.rect(img, 0, 79, f.w, 1, WALL[1])
    layers = [img, f.sash(14, 40, 11, 15, "wall_mint", box="coral_pink", dark=True), f.door(48, 40, 26, 14, "wall_coral"), f.sash(86, 40, 11, 15, "wall_mint", curtain="red"),
              f.washing(5, 33, 107, 33, "s.D.c.r.S.t.C.k", 4), f.creeper([(4, 44, 6), (6, 54, 5), (3, 62, 4), (108, 46, 5), (107, 57, 6)], "bougain", 3),
              f.barrel(4, 64), f.pot(84, 62, "coral_gold")]
    cart = f.blank()
    pixel.rect(cart, 24, 61, 24, 3, TIMBER[3])
    pixel.rect(cart, 24, 64, 24, 5, TIMBER[2])
    for x in range(26, 48, 5):
        pixel.rect(cart, x, 64, 1, 5, TIMBER[1])
    layers += [f.limb([(48, 66), (58, 74)], [2.4, 2], "timber"), f.layer(cart), f.brass_gear(31, 72, 5, 8, 0, "timber"), f.brass_gear(42, 72, 5, 8, 0, "timber"),
               _heap(f, [(26, 58, "coral_gold"), (31, 58, "coral_gold"), (36, 58, "amber"), (41, 58, "coral_gold"), (29, 55, "amber"), (34, 55, "coral_gold"), (38, 55, "coral_gold")]),
               f.grid("k..k..\nkkkk..\nkYkY.k\nkkkk.k\n.kkkk.\n.k.k..", {"k": RAMP["hair_black"][2], "Y": AMBER[3]}, 95, 72)]
    return f.done(layers)


def rooftops(side: str) -> np.ndarray:
    """The roofs of the street below, seen over a parapet: what lies south of a wall that high."""
    f = Town(8, 3)
    img = f.blank()
    pixel.rect(img, 0, 0, f.w, f.h, blend(RAMP["umber"][0], RAMP["umber"][1], 0.5))
    layers = [f.layer(img, line=False)]
    if side == "a":
        layers += [f.chimney(20, 2, 8, 14), f.tiles(-6, 58, 8, 50, 6), f.tiles(62, 134, 14, 52, 10), f.chimney(100, 4, 8, 16),
                   f.grid("..33.\n..3kb\n2333.\n.223.\n..1..", {"2": RAMP["steel"][2], "3": WHITE[3], "1": RAMP["steel"][1], "k": RAMP["wood"][0], "b": RAMP["coral_gold"][2]}, 84, 9)]
    else:
        layers += [f.tiles(-8, 38, 14, 52, 6), f.tiles(42, 100, 6, 50, 9), f.chimney(76, 0, 8, 14), f.tiles(104, 150, 8, 50, 7),
                   f.creeper([(40, 26, 5), (39, 35, 5), (42, 43, 5)], "coral_gold", 2)]
    return f.done(layers)


def ribbon_peg(frame: int) -> np.ndarray:
    """Tessa's mark: here one can jump. A peg with a pink ribbon that always blows the same way."""
    f = Town(1, 2)
    r = RAMP["coral_pink"]
    img = f.blank()
    for k in range(9):
        y = 9 + round(1.6 * steady.sin((k + frame * 1.6) / 1.6) * k / 8)
        pixel.rect(img, 7 + k, y, 1, 3, r[2])
        pixel.put(img, 7 + k, y, r[3])
        if k % 4 == 3:
            pixel.put(img, 7 + k, y + 2, r[1])
    return f.done([f.limb([(6, 29), (6, 8)], [3, 2.6], "timber"), f.layer(img), f.limb([(6, 8)], [4], "coral_pink")], (8, 30, 6, 1.6))


# The tram ------------------------------------------------------------------------------------------

def tram(state: str, frame: int) -> np.ndarray:
    """An open car with a winding key on its back. The Undertow turns the wheel below the street that
    turns the key that turns the tram. When that stops, the driver has a sandwich."""
    f = Town(4, 3)
    mint, coral, w = RAMP["wall_mint"], RAMP["wall_coral"], RAMP["wood"]
    up = 0 if state == "stuck" else (0, 0, 1, 1)[frame]
    stuck = state == "stuck"
    key = f.blank()  # the key turns: broad, narrow, broad
    broad = 3 if stuck else (5, 3, 1, 3)[frame]
    for y in (21, 29):
        pixel.paint(key, _oval(f, 61, y, 2.2, broad if y < 25 else broad) & (f.xx < 64), BRASS[2])
    pixel.rect(key, 56, 25, 6, 2, BRASS[1])
    wheels = [f.brass_gear(x, 42, 5, 8, 0 if stuck else frame * 11) for x in (15, 47)]
    body = f.blank()
    pixel.rect(body, 4, 28, 52, 12, mint[2])
    pixel.rect(body, 4, 28, 52, 1, mint[3])
    pixel.rect(body, 4, 33, 52, 3, coral[2])
    pixel.rect(body, 4, 33, 52, 1, coral[3])
    pixel.rect(body, 4, 38, 52, 2, mint[1])
    pixel.rect(body, 2, 39, 56, 2, IRON[1])
    pixel.grid(body, 27, 30, ".33..\n3333.\n.333.", {"3": BRASS[3]})
    inside = f.blank()
    pixel.rect(inside, 6, 17, 48, 12, RAMP["wall_cream"][1])
    pixel.rect(inside, 6, 17, 48, 3, blend(RAMP["wall_cream"][0], RAMP["wall_cream"][1], 0.4))
    for x in (16, 28, 40):
        pixel.rect(inside, x, 23, 8, 2, w[3])
        pixel.rect(inside, x + 7, 19, 1, 6, w[1])
    posts = f.blank()
    for x in (4, 15, 26, 37, 53):
        pixel.rect(posts, x, 16, 2, 13, WHITE[3])
        pixel.rect(posts, x + 1, 16, 1, 13, WHITE[1])
    roof = f.blank()
    pixel.rect(roof, 6, 10, 48, 1, coral[3])
    pixel.rect(roof, 3, 11, 54, 3, coral[2])
    pixel.rect(roof, 2, 14, 56, 1, coral[1])
    pixel.rect(roof, 2, 15, 56, 1, RAMP["wall_cream"][3])
    for x in range(4, 57, 6):
        pixel.rect(roof, x, 15, 3, 2, mint[2])
    sign = f.board(20, 8, 20, 7, "wall_cream", "3.33.3.33.33.3.3\n33.3.33.3.33.33.\n3.33.3.33.3.33.3", {"3": RAMP["blue"][1]})
    top = f.merge([f.layer(key), f.layer(inside), f.layer(posts), f.layer(roof), sign, f.layer(body),
                   f.grid(".bb.\nbYYb\nbWYb\n.bb.", {"b": BRASS[1], "Y": AMBER[3] if not stuck else IRON[3], "W": AMBER[4] if not stuck else WHITE[2]}, 1, 29)])
    layers = [*wheels, pixel.move(top, 0, -up)]
    out = f.done(layers, (32, 46.6, 28, 1.6))
    if stuck:  # a wisp of steam, and a sandwich on the step
        for k in range(3):
            y = 7 - (frame + k * 2) % 6
            pixel.rect(out, 52 + k * 2 + (y % 3 == 0), max(y, 0), 2, 1, RAMP["static"][3])
        pixel.grid(out, 8, 36, "3223\n1441\n3223", {"3": RAMP["hair_honey"][3], "2": RAMP["hair_honey"][2], "1": RAMP["leaf"][2], "4": RAMP["red"][2]})
    return out


def rails(kind: str) -> np.ndarray:
    """Iron rails in the cobbles. `across` is four tiles long, `bend` comes from the north and leaves east."""
    size = {"across": (64, 16), "bend": (48, 48), "bend_left": (48, 48)}[kind]
    img = pixel.new(*size)
    yy, xx = np.mgrid[0:size[1], 0:size[0]]
    lit, mid, low = IRON[3], IRON[1], IRON[0]
    if kind == "across":
        for y in (2, 12):
            pixel.rect(img, 0, y, 64, 1, lit)
            pixel.rect(img, 0, y + 1, 64, 1, mid)
            pixel.rect(img, 0, y + 2, 64, 1, low)
        for x in range(4, 64, 16):
            pixel.rect(img, x, 6, 2, 4, COB[1])
        return img
    # A quarter of a circle around the corner in the north-east. The two rails are ten pixels apart.
    cx = 48 if kind == "bend" else 0
    far = steady.hypot(xx + 0.5 - cx, yy + 0.5)
    for r in (35, 45):
        pixel.paint(img, (far >= r - 0.5) & (far < r + 0.5), lit)
        pixel.paint(img, (far >= r - 1.5) & (far < r - 0.5), mid)
        pixel.paint(img, (far >= r + 0.5) & (far < r + 1.5), low)
    return img


def tram_tunnel(night: bool) -> np.ndarray:
    """Where the tram comes out of the hill: a brick arch with a lamp, and a sign that asks for patience."""
    f = Town(4, 4, night)
    b, img = RAMP["roof"], f.blank()
    side = np.abs(f.xx + 0.5 - 32)
    dome = lambda rad, foot: ((side < rad) & (f.yy >= 34) & (f.yy < foot)) | ((steady.hypot(side, f.yy + 0.5 - 34) < rad) & (f.yy < 34))
    ring = dome(27, 64)
    angle = np.degrees(steady.arctan2(34 - f.yy, f.xx + 0.5 - 32))
    pixel.paint(img, ring, blend(b[2], b[1], 0.3))
    joint = np.where(f.yy < 34, np.floor(angle / 12), 40 + f.yy // 5)
    pixel.paint(img, ring & ((joint != np.roll(joint, 1, 1)) | (joint != np.roll(joint, 1, 0))), b[0])
    pixel.paint(img, ring & ~pixel.shift(ring, 1, 1), b[3])
    pixel.paint(img, dome(21, 64), WALL[3])
    pixel.paint(img, dome(20, 64), "#2b2233")
    pixel.paint(img, dome(16, 64), "#1d1a2e")
    for x in (27, 37):  # as far apart as the rails in the street, and in the middle of the arch
        pixel.rect(img, x, 44, 1, 20, IRON[1])
        pixel.rect(img, x - 1, 44, 1, 20, IRON[0])
        pixel.rect(img, x, 54, 1, 10, IRON[3])
    layers = [f.layer(img), f.board(17, 2, 30, 9, "wall_cream", "3.33.3.33.33.3.3.33.3\n33.3.33.3.33.33.3.33.\n3.33.3.33.3.33.3.33.3", {"3": RAMP["blue"][1]}), f.lamp(29, 12)]
    return f.done(layers)


# Signs of light ------------------------------------------------------------------------------------

NEON = {
    "fish": ("neon_cyan", """
............oo..........
.......ooooo..o.........
.....oo.......oo.....oo.
...oo...........o...o.o.
..o..oo..........o.o..o.
.o...oo....o......o...o.
.o..........o.....o...o.
..o........o.....o.o..o.
...oo...........o...o.o.
.....oo.......oo.....oo.
.......ooooooo..........
"""),
    "fruit": ("neon_pink", """
.........c..............
..........c..ccc........
.....oooo.ccc..c........
...oo....oc..cc.........
..o.......oooo..........
..o..o........oo........
.o..o...........o.......
.o...............o......
.o...............o......
..o..............o......
...oo...........o.......
.....ooooooooooo........
"""),
    "teapot": ("neon_pink", """
..........oo............
..........oo............
.......oooooooo.........
.ccc..o........o.....oo.
c...co..........o...o.o.
c...o............o.o..o.
.c..o............oo..o..
..cco...............o...
....o.............oo....
.....o...........o......
......ooooooooooo.......
"""),
}


def neon(name: str, on: bool) -> np.ndarray:
    """A sign of bent glass tubes on a pole. The dark one is always there, the light is an object of its own."""
    f = Town(2, 3)
    first, rows = NEON[name]
    second = "neon_cyan" if first == "neon_pink" else "neon_pink"
    tube = f.blank()
    spots = {"o": first, "c": second}
    for dy, row in enumerate(rows.strip("\n").split("\n")):
        for dx, ch in enumerate(row):
            if ch != ".":
                r = RAMP[spots[ch]]
                x, y = 4 + dx, 6 + dy
                pixel.put(tube, x, y, r[3] if on else blend(r[1], IRON[2], 0.45))
                if on and tube[y + 1, x, 3] == 0:
                    pixel.put(tube, x, y + 1, r[2])
                if on and (dx + dy) % 5 == 0:
                    pixel.put(tube, x, y, r[4])
    if on:
        near = pixel.grow(pixel.grow(tube[..., 3] > 0, True)) & (tube[..., 3] == 0)
        halo = f.blank()
        for ch, name_ in spots.items():
            mine = (tube[..., :3] == np.array(pixel.rgb(RAMP[name_][2]))).all(axis=2) | (tube[..., :3] == np.array(pixel.rgb(RAMP[name_][3]))).all(axis=2)
            pixel.paint(halo, near & pixel.grow(pixel.grow(mine, True)) & ((f.xx + f.yy) % 2 == 0), RAMP[name_][1])
        pixel.over(halo, tube)
        return halo
    plate = f.blank()
    pixel.rect(plate, 1, 3, 30, 18, RAMP["hair_black"][1])
    pixel.rect(plate, 1, 3, 30, 1, RAMP["hair_black"][2])
    return f.done([f.limb([(16, 46), (16, 20)], [3, 2.6], "iron"), f.limb([(16, 46), (16, 44)], [7, 4], "iron"), f.layer(plate), tube], (18, 46.6, 8, 1.4))


def neon_edge(ramp: str) -> np.ndarray:
    """A tube along the scallops of a stall's awning."""
    f = Town(3, 3)
    r, img = RAMP[ramp], f.blank()
    for x in range(1, 47):
        y = 16 - (1 if x % 6 in (0, 5) else 0)
        pixel.put(img, x, y, r[3] if x % 7 else r[4])
        pixel.put(img, x, y + 1, r[2])
        if x % 2:
            pixel.put(img, x, y + 2, r[1])
            pixel.put(img, x + 1, y - 1, r[1])
    return img


def light_pool(ramp: str) -> np.ndarray:
    """Light on wet cobbles: only the heads of the stones catch it, fewer toward the rim. A lamp's own
    pool is smaller and warmer than that of the tubes."""
    f = Town(5, 3)
    r, img = RAMP[ramp], f.blank()
    warm = ramp == "amber"
    if warm:
        r = [r[0], blend(r[1], r[2], 0.4), blend(r[2], r[3], 0.5), r[4]]
    far = steady.hypot((f.xx + 0.5 - 40) / 40, (f.yy + 0.5 - 24) / 24)
    for row in range(12):
        starts = ((0, 5, 11), (3, 8, 13), (1, 6, 12), (4, 10, 14))[row % 4]
        for col in range(5):
            for k, x in enumerate(starts):
                px, py = col * 16 + x, row * 4
                if px >= 78:
                    continue
                d = far[py + 1, px + 1]
                dice = ((px * 13 + py * 7) % 17) / 17
                if d + dice * 0.35 < (0.74 if warm else 0.98):
                    tone = r[2] if d < 0.42 else r[1]
                    pixel.rect(img, px, py, 3, 1, tone)
                    if d < 0.6:
                        pixel.rect(img, px, py + 1, 2, 1, r[1])
                    if d < 0.3 and dice < 0.5:
                        pixel.put(img, px + 1, py, r[3])
    return img
