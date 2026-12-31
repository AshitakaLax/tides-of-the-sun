"""What stands on the Causeway: old pillars, the gate towers of both cities, the storm gate, banners, and the small things
that two cities leave on a road that belongs to neither of them. Used by make_tiles_crownhaven.py.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
import steady
from reef_bridge import HATCH_GLYPHS, SEA, SEAM, SHADE, SOFT, _foam, _spill
from reef_coral import FOUR
from reef_ground import DEEP_SEA, LAGOON, STONE
from reef_wreck import BLUE, BRASS, CROWNED_ANCHOR, DARK
from shipwright import Yard, chance, ground_shadow
from tiles import T

RAMP, mix = palette.RAMPS, palette.mix
LINE = palette.LINE_OF
CRYSTAL, GLASS, WALK, HONEY = RAMP["crystal"], RAMP["dome_glass"], RAMP["white_walk"], RAMP["palace_stone"]
ROOF, WOOD, GARDEN, FLOWER, CLOTH = RAMP["palace_roof"], RAMP["wood"], RAMP["palace_garden"], RAMP["bougainvillea"], RAMP["white"]
OLD_SIGN = mix(LAGOON[0], STONE[0], 0.4)

# The sign of Glasswater.
HOURGLASS = """
....wwwwwww....
..ww.......ww..
.w..yyyyyyy..w.
.w...y...y...w.
w....y...y....w
w.....y.y.....w
w......y......w
w.....y.y.....w
w....y.s.y....w
.w...ysssy...w.
.w..yyyyyyy..w.
..ww.......ww..
....wwwwwww....
"""
SMALL_GLASS = "yyyyy\n.y.y.\n..y..\n.ysy.\nyyyyy"
SMALL_CROWN = "y.y.y\nyyyyy\n..y..\ny.y.y\n.yyy."


# Pillars ---------------------------------------------------------------------------------------------

def _shaft(img: np.ndarray, x: int, y0: int, y1: int, seed: int, wide: int = 20) -> None:
    """An upright round shaft with flutes, built of drums."""
    for k in range(wide):
        part = (k + 0.5) / wide * 2 - 1
        flute = k % 4 == 3
        shade = STONE[4] if part < -0.62 else STONE[3] if part < -0.2 else STONE[2] if part < 0.42 else STONE[1]
        if flute:
            shade = STONE[2] if part < -0.2 else STONE[1] if part < 0.42 else SHADE
        pixel.rect(img, x + k, y0, 1, y1 - y0, shade)
    for y in range(y1 - 17, y0, -17):
        pixel.rect(img, x, y, wide, 1, SEAM)
        pixel.rect(img, x + wide // 2, y, wide // 2, 1, SHADE)
        chip = int(chance(y, seed, 9)) % (wide - 6)
        pixel.rect(img, x + chip, y - 1, 3, 1, STONE[1])
        pixel.rect(img, x + chip, y + 1, 4, 1, STONE[4])


def _capital(img: np.ndarray, x: int, y: int) -> None:
    """Two waves that break to the left and right, under a square slab. 30 wide, 14 tall."""
    rows = ("333333333333333333333333333322", "333333333333333333333333333311", "222222222222222222222222222211", "000000000000000000000000000000",
            ".0443333322222333222222111110.", "04400433222222332222221110011.", "04.440332222223322222210110.10", "0444.0332222223322222210.11110",
            ".044033222222233222222110111 0".replace(" ", "."), "..00.43222222233222222110.00..", ".....43322222333222221110.....", ".....0111111111111111110......")
    for k, row in enumerate(rows):
        pixel.grid(img, x, y + k, row, {str(i): STONE[i] for i in range(5)})
    for k, sign in enumerate((0, 3)):
        pixel.grid(img, x + 10 + k * 6, y + 5, HATCH_GLYPHS[sign], {"y": OLD_SIGN})


def _plinth(img: np.ndarray, x: int, y: int) -> None:
    """A swelling ring on a square stone, 28 wide, 12 tall."""
    pixel.rect(img, x + 2, y, 24, 5, STONE[2])
    pixel.rect(img, x + 2, y, 24, 1, STONE[4])
    pixel.rect(img, x + 2, y + 1, 8, 3, STONE[3])
    pixel.rect(img, x + 19, y + 1, 7, 4, STONE[1])
    pixel.rect(img, x, y + 5, 28, 7, STONE[2])
    pixel.rect(img, x, y + 5, 28, 2, STONE[4])
    pixel.rect(img, x, y + 11, 28, 1, STONE[1])
    pixel.rect(img, x + 23, y + 7, 5, 5, STONE[1])


def pillar(tall: int, rows: int, columns: int = 2, seed: int = 1, broken: bool = False) -> np.ndarray:
    """One of the pillars that once stood all along the road. They held lamps, or a roof, or nothing: nobody remembers."""
    f = Yard(columns, rows)
    w, low = columns * T, rows * T - 3
    left = w // 2 - 10
    shaft = pixel.new(w, rows * T)
    top = low - tall
    _shaft(shaft, left, top + (0 if broken else 11), low - 10, seed)
    if broken:
        for k in range(20):  # the edge where it broke, and the hollow of the break
            cut = int((3, 1, 0, 2, 5, 6, 9, 8, 11, 12, 10, 13, 15, 14, 12, 10, 11, 8, 6, 7)[k])
            shaft[top:top + cut, left + k] = 0
            pixel.rect(shaft, left + k, top + cut, 1, 2, STONE[4] if k < 12 else STONE[2])
    head, foot = pixel.new(w, rows * T), pixel.new(w, rows * T)
    _plinth(foot, w // 2 - 14, low - 12)
    layers = [f.layer(shaft), f.layer(foot)]
    if not broken:
        _capital(head, w // 2 - 15, top)
        layers.append(f.layer(head))
    img = pixel.stack(layers, LINE)
    if broken:
        img = _spill(img, ((left + 3, low - 14, 6), (left - 2, low - 7, 5), (left + 8, low - 8, 5)), seed)
    else:
        for k, sign in enumerate((1, 4, 2, 5)):  # signs from the old world, down the lit side
            if low - 20 - k * 8 > top + 20:
                pixel.grid(img, left + 6, top + 20 + k * 8, HATCH_GLYPHS[sign], {"y": OLD_SIGN})
    return ground_shadow(img, w / 2 + 3, low, 15, 2.6)


def _drum(img: np.ndarray, cx: float, cy: float, turn: float, long: float, r: float, seed: int, head: bool = False) -> None:
    """A piece of a shaft that lies on the road. It points down the picture, turned by `turn`, and shows its lower end."""
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    s, c = float(steady.sin(turn)), float(steady.cos(turn))
    x, y = xx + 0.5 - cx, yy + 0.5 - cy
    v, u = x * c - y * s, x * s + y * c  # across it and along it
    part = np.clip(v / r, -1, 1)
    bow = np.sqrt(np.clip(1 - part * part, 0, 1)) * r * 0.42
    inside = np.abs(v) < r
    body = inside & (u > -long / 2 - bow) & (u < long / 2)
    end = inside & (np.abs(u - long / 2) < bow)
    around = np.floor((steady.arcsin(part) + 1.6) * 5.2).astype(int)
    flute = ((steady.arcsin(part) + 1.6) * 5.2) % 1.0 > 0.72
    pixel.paint(img, body, STONE[2])
    pixel.paint(img, body & (part < -0.1), STONE[3])
    pixel.paint(img, body & (part < -0.6), STONE[4])
    pixel.paint(img, body & (part > 0.5), STONE[1])
    pixel.paint(img, body & flute, STONE[1])
    pixel.paint(img, body & flute & (part < -0.1), STONE[2])
    pixel.paint(img, body & flute & (part > 0.5), SHADE)
    worn = body & (chance(around, np.floor(u / 7).astype(int), seed) < 26)
    pixel.paint(img, worn, SOFT)
    pixel.paint(img, end, SOFT)
    pixel.paint(img, end & (np.abs(u - long / 2) > bow - 1.6), STONE[1])
    pixel.paint(img, end & (u < long / 2) & (np.abs(u - long / 2) > bow - 1.6), STONE[4])
    pixel.paint(img, steady.hypot(v / 3.0, (u - long / 2) / 1.6) < 1, STONE[0])


def _chunk(img: np.ndarray, x: int, y: int, look: int) -> None:
    pixel.grid(img, x, y, (".44.\n4322\n3221\n.11.", "444.\n43322\n32211\n.111.", ".4.\n432\n.11", "4433\n3221")[look % 4], {str(i): STONE[i] for i in range(5)})


def fallen_pillar() -> np.ndarray:
    """The pillar that lies across the whole road, from its own plinth to the hole it knocked into the balustrade."""
    f = Yard(4, 7)
    w, h = 64, 112
    parts = ((33.0, 34.0, -0.10, 22.0), (30.5, 62.0, 0.12, 24.0), (35.0, 90.0, -0.16, 17.0))
    layers = []
    stump = pixel.new(w, h)  # what still stands: the plinth and one splintered stone
    _shaft(stump, 22, 9, 15, 3)
    for k in range(20):
        cut = (4, 2, 1, 0, 2, 3, 5, 4, 2, 1, 3, 5, 5, 4, 2, 3, 5, 6, 6, 5)[k]
        stump[9:9 + cut, 22 + k] = 0
    _plinth(stump, 18, 14)
    layers.append(f.layer(stump))
    for i, (cx, cy, turn, long) in enumerate(parts):
        img = pixel.new(w, h)
        _drum(img, cx, cy, turn, long, 11.0, 5 + i)
        layers.append(f.layer(img))
    slab = pixel.new(w, h)  # the slab and the waves of its head, thrown on their back
    _capital(slab, 17, 98)
    layers.append(f.layer(slab))
    img = pixel.stack(layers, LINE)
    for x, y, look in ((11, 26, 0), (50, 44, 1), (13, 52, 2), (9, 74, 1), (52, 70, 0), (54, 78, 2), (12, 90, 3), (50, 96, 3), (7, 101, 2), (55, 103, 0), (46, 26, 2)):
        chunk = pixel.new(w, h)
        _chunk(chunk, x, y, look)
        pixel.over(img, pixel.outline(chunk, LINE, STONE[0]))
    yy, xx = np.mgrid[0:h, 0:w]
    solid = img[..., 3] > 0
    dark = (pixel.shift(solid, 3, 2) | pixel.shift(solid, 2, 1)) & ~solid & (yy > 14)
    pixel.paint(img, dark & ((xx + yy) % 2 == 0), "#463c52")
    dust = ~solid & ~dark & (steady.hypot((xx - 32) / 30, (yy - 64) / 46) < 1) & (chance(xx, yy, 8) < 14)
    pixel.paint(img, dust, STONE[1])
    return img


def drum_seat() -> np.ndarray:
    """One drum of an old pillar. People have sat on it for a hundred years, and it shows."""
    img = pixel.new(32, 32)
    for y in range(12, 28):
        for x in range(4, 28):
            part = (x + 0.5 - 16) / 12
            edge = 3.4 * float(np.sqrt(max(0.0, 1 - part * part)))
            if y < 25 + edge - 0.5:
                pixel.put(img, x, y, STONE[4] if part < -0.7 else STONE[3] if part < -0.3 else STONE[2] if part < 0.4 else STONE[1])
                if x % 4 == 3:
                    pixel.put(img, x, y, STONE[2] if part < -0.3 else STONE[1] if part < 0.4 else SHADE)
    yy, xx = np.mgrid[0:32, 0:32]
    top = steady.hypot((xx + 0.5 - 16) / 12.4, (yy + 0.5 - 12) / 4.4)
    pixel.paint(img, top < 1, STONE[3])
    pixel.paint(img, (top < 1) & (top > 0.84), STONE[4])
    pixel.paint(img, steady.hypot((xx + 0.5 - 15) / 7, (yy + 0.5 - 12) / 2.2) < 1, SOFT)
    out = pixel.outline(img, LINE)
    pixel.grid(out, 5, 24, ".g..\ngG.g\nGgGg", {"g": GARDEN[3], "G": GARDEN[2]})
    return ground_shadow(out, 18, 28.5, 13.5, 2)


def rubble(big: bool) -> np.ndarray:
    img = pixel.new(32 if big else 16, 16)
    for x, y, look in (((3, 7, 0), (9, 9, 1), (17, 6, 1), (24, 10, 0), (14, 12, 2)) if big else ((3, 6, 1), (9, 9, 2), (5, 11, 3))):
        one = pixel.new(img.shape[1], 16)
        _chunk(one, x, y, look)
        pixel.over(img, pixel.outline(one, LINE, STONE[0]))
    return ground_shadow(img, img.shape[1] / 2 + 1, 14, img.shape[1] / 2 - 2, 1.6)


# The two ends ----------------------------------------------------------------------------------------

def _courses(img: np.ndarray, x0: int, x1: int, y0: int, y1: int, r: list[str], seed: int, tall: int = 7) -> None:
    """A wall of cut stone, lit from the left."""
    pixel.rect(img, x0, y0, x1 - x0, y1 - y0, r[2])
    pale, dim = mix(r[2], r[3], 0.6), mix(r[2], r[1], 0.22)
    for k, y in enumerate(range(y1 - tall, y0 - tall, -tall)):
        x = x0 - (k % 2) * 6
        while x < x1:
            long = 10 + int(chance(x + 99, k, seed)) % 7
            luck = int(chance(x + 31, k, seed + 1))
            a, b = max(x, x0), min(x + long, x1)
            if b > a:
                tone = pale if luck < 90 else dim if luck > 205 else r[2]
                pixel.rect(img, a, max(y, y0), b - a, min(y + tall, y1) - max(y, y0), tone)
                pixel.rect(img, a, max(y, y0), b - a, 1, r[3])
                if y + tall - 1 >= y0:
                    pixel.rect(img, a, y + tall - 1, b - a, 1, mix(r[1], r[2], 0.35))
                pixel.rect(img, b - 1, max(y, y0), 1, min(y + tall, y1) - max(y, y0), mix(r[1], r[2], 0.35))
            x += long
    pixel.rect(img, x0, y0, 2, y1 - y0, r[3])
    pixel.rect(img, x1 - 7, y0, 7, y1 - y0, dim)
    pixel.rect(img, x1 - 3, y0, 3, y1 - y0, r[1])


def _hanging(img: np.ndarray, x: int, y: int, w: int, h: int, kings: bool, frame: int = 0) -> None:
    """A long banner with the sign of a city, on a brass rod."""
    r = BLUE if kings else GLASS
    trim = BRASS[3]
    for k in range(w):
        fold = steady.sin(k * 0.62 + frame * 1.57 + 0.6)
        shade = r[3] if fold > 0.55 else r[1] if fold < -0.62 else r[2]
        if not kings:
            shade = r[2] if fold > 0.55 else r[0] if fold < -0.62 else r[1]
        point = h - abs(k + 0.5 - w / 2) * 0.7 if kings else h - (0 if (k // (w / 3)) % 2 == 0 else 5)
        low = round(point + (0.8 if (k + frame * 2) % 8 < 4 else 0))
        pixel.rect(img, x + k, y, 1, low, shade)
        pixel.rect(img, x + k, y + low - 2, 1, 1, trim)
        if k in (1, w - 2):
            pixel.rect(img, x + k, y + 1, 1, low - 2, trim)
    pixel.rect(img, x - 2, y - 2, w + 4, 1, BRASS[4])
    pixel.rect(img, x - 2, y - 1, w + 4, 1, BRASS[1])
    ink = {"y": BRASS[4], "o": BRASS[2], "w": "#fffaf0", "s": BRASS[3]}
    pixel.grid(img, x + (w - 15) // 2, y + (4 if h < 36 else 7), CROWNED_ANCHOR if kings else HOURGLASS, ink)


def _arch_window(img: np.ndarray, x: int, y: int, w: int, h: int, r: list[str], pane: str, shine: str) -> None:
    pixel.rect(img, x - 1, y + 2, w + 2, h - 2, r[3])
    pixel.rect(img, x, y, w, h, r[3])
    pixel.rect(img, x + 1, y + 1, w - 2, h - 1, pane)
    pixel.rect(img, x, y + 2, w, h - 2, pane)
    pixel.rect(img, x, y + 3, 1, h - 3, shine)
    pixel.rect(img, x - 1, y + h, w + 2, 1, r[4])
    pixel.rect(img, x - 1, y + h + 1, w + 2, 1, r[1])


def _flush(img: np.ndarray, west: bool) -> np.ndarray:
    """Moves a tower against the border of the map: the western one to the left, the eastern one to the right."""
    by = 7 if west else 13
    empty = np.zeros((img.shape[0], by, 4), np.uint8)
    return np.hstack([img[:, by:], empty]) if west else np.hstack([empty, img[:, :-by]])


def gate_north(kings: bool) -> np.ndarray:
    """The gate tower on the far side of the road. The tram goes in behind it."""
    f = Yard(5, 5)
    w, h = 80, 80
    r = HONEY if kings else WALK
    wall, top = pixel.new(w, h), pixel.new(w, h)
    _courses(wall, 7, 67, 26, 77, r, 3 if kings else 8)
    for i in range(5):  # an open gallery under the roof
        _arch_window(wall, 13 + i * 11, 27, 6, 10, r, mix(r[0], DARK, 0.3) if kings else GLASS[0], mix(r[0], r[1], 0.4) if kings else GLASS[2])
    pixel.rect(wall, 5, 41, 64, 2, r[4])
    pixel.rect(wall, 5, 43, 64, 1, r[1])
    pixel.rect(wall, 5, 73, 64, 4, r[2])
    pixel.rect(wall, 5, 73, 64, 1, r[4])
    pixel.rect(wall, 63, 74, 6, 3, r[1])
    if kings:
        roof = f.slope([(24, 4), (50, 4), (73, 26), (1, 26)], ROOF[:4])
        ball = f.limb([(37, 2)], [4], "crown_brass")
        layers = [f.layer(wall), roof, ball]
    else:
        yy, xx = np.mgrid[0:h, 0:w]
        part = (xx + 0.5 - 37) / 27.0
        dome = (steady.hypot(part, (yy + 0.5 - 23) / 17.0) < 1) & (yy < 23)
        pixel.paint(top, dome, GLASS[2])
        pixel.paint(top, dome & (part < -0.2), GLASS[3])
        pixel.paint(top, dome & (part > 0.35), GLASS[1])
        high = np.sqrt(np.clip(1 - ((yy + 0.5 - 23) / 17.0) * ((yy + 0.5 - 23) / 17.0), 0.01, 1))
        around = part / high
        for a in (-0.72, -0.28, 0.28, 0.72):
            pixel.paint(top, dome & (np.abs(around - a) * high * 27 < 0.62), BRASS[3] if a < 0 else BRASS[2])
        for y in (12, 18):
            pixel.paint(top, dome & (yy == y), BRASS[2])
        pixel.paint(top, dome & (np.abs(part + 0.42) < 0.05) & (yy > 9) & (yy < 16), GLASS[4])
        pixel.rect(top, 8, 22, 58, 4, r[3])
        pixel.rect(top, 8, 22, 58, 1, r[4])
        pixel.rect(top, 8, 25, 58, 1, r[1])
        spire = f.grid(".a.\naWb\naWb\naWb\nyyy\n.y.", {"a": CRYSTAL[1], "W": CRYSTAL[3], "b": CRYSTAL[1], "y": BRASS[3]}, 35, 0)
        layers = [f.layer(wall), spire, f.layer(top)]
    img = pixel.stack(layers, LINE)
    flag = pixel.new(w, h)
    _hanging(flag, 27, 46, 21, 28, kings)
    pixel.over(img, pixel.outline(flag, LINE))
    img = _spill(img, ((10, 70, 6), (17, 73, 5), (6, 62, 4)) if kings else ((62, 71, 6), (56, 74, 4)), 6)
    return _flush(ground_shadow(img, 39, 77, 36, 2), kings)


def gate_south(kings: bool, frame: int) -> np.ndarray:
    """The bastion on the near side, from the road down into the sea, with the great banner of its city."""
    f = Yard(5, 6)
    w, h = 80, 96
    r = HONEY if kings else WALK
    wall = pixel.new(w, h)
    _courses(wall, 7, 67, 16, 87, r, 12 if kings else 17)
    pixel.rect(wall, 4, 14, 66, 3, r[3])
    pixel.rect(wall, 4, 14, 66, 1, r[4])
    pixel.rect(wall, 4, 17, 66, 1, r[1])
    if kings:
        for x in range(4, 68, 11):
            pixel.rect(wall, x, 7, 8, 7, r[3])
            pixel.rect(wall, x, 7, 8, 2, r[4])
            pixel.rect(wall, x + 6, 9, 2, 5, r[1])
    else:
        pixel.rect(wall, 4, 7, 66, 2, BRASS[3])
        pixel.rect(wall, 4, 9, 66, 1, BRASS[1])
        for x in range(4, 68, 13):
            pixel.rect(wall, x, 6, 3, 8, r[4])
            pixel.rect(wall, x + 2, 7, 1, 7, r[1])
            if x < 60:
                pixel.rect(wall, x + 3, 10, 10, 4, GLASS[2])
                pixel.rect(wall, x + 4, 10, 3, 1, GLASS[4])
                pixel.rect(wall, x + 3, 13, 10, 1, GLASS[1])
    for x in (14, 54):
        _arch_window(wall, x, 34, 6, 13, r, mix(r[0], DARK, 0.3) if kings else GLASS[0], mix(r[0], r[1], 0.4) if kings else GLASS[2])
    pixel.paint(wall, (wall[..., 3] > 0) & (np.mgrid[0:h, 0:w][0] > 78) & (chance(*np.mgrid[0:w, 0:h].transpose(0, 2, 1), 5) < 150), mix(r[1], GARDEN[1], 0.5))
    img = pixel.stack([f.layer(wall)], LINE)
    flag = pixel.new(w, h)
    _hanging(flag, 26, 26, 23, 42, kings, frame)
    pixel.over(img, pixel.outline(flag, LINE))
    img = _spill(img, ((12, 64, 5), (17, 70, 6), (11, 75, 5)) if kings else ((59, 16, 6), (64, 22, 5), (62, 29, 4)), 4)
    for y in range(87, 94):
        for x in range(4, 72):
            if (x + y * 2) % 4 < (3 if y < 91 else 2) and not img[y, x, 3]:
                pixel.put(img, x, y, mix(SEA, DEEP_SEA[1], 0.5))
    _foam(img, 88, 6, 68, frame)
    return _flush(img, kings)


# On the posts of the balustrade: the foot is 23 pixels above the lower edge -----------------------------

def banner(frame: int) -> np.ndarray:
    """The blue of Kingsreach on a brass pole."""
    f = Yard(2, 5)
    pole = f.limb([(16, 57), (16, 3)], [2.4, 2.4], "crown_brass")
    knob = f.limb([(16, 3)], [4], "crown_brass")
    flag = pixel.new(32, 80)
    _hanging(flag, 8, 8, 17, 38, True, frame)
    return pixel.stack([pole, knob, f.layer(flag)], LINE)


def glass_pennants(frame: int) -> np.ndarray:
    """Glasswater hangs panes of green glass instead of cloth. They ring when the wind is right."""
    f = Yard(2, 5)
    pole = f.limb([(16, 57), (16, 5)], [2.4, 2.4], "crown_brass")
    arm = f.limb([(5, 8), (27, 8)], [2, 2], "crown_brass")
    ring = f.grid(".yyy.\ny...y\ny.a.y\ny...y\n.yyy.", {"y": BRASS[3], "a": CRYSTAL[3]}, 14, 0)
    layers = [pole, arm, ring]
    for i, x in enumerate((8, 24)):
        sway = (0, 1, 0, -1)[(frame + i) % 4]
        pane = pixel.new(32, 80)
        for row in range(28):  # a long pointed pane, set together from three colors of glass
            half = 5 if row < 15 else 5 - (row - 14) * 5 // 13
            dx = round(sway * row / 14)
            for col in range(-half, half + 1):
                part = 0 if row < 9 else 1 if row < 18 else 2
                shade = (GLASS[2], GLASS[3], GLASS[2])[part] if col < 0 else (GLASS[1], GLASS[2], GLASS[1])[part]
                if abs(col) == half or row in (0, 9, 18):
                    shade = BRASS[3] if col < 1 else BRASS[2]
                elif col in (-3, -2) and row % 9 in (2, 3, 4):
                    shade = GLASS[4]
                pixel.put(pane, x + dx + col, 11 + row, shade)
        pixel.put(pane, x, 10, BRASS[1])
        drop = round(sway * 1.9)
        pixel.grid(pane, x + drop - 1, 40, ".a.\naWb\n.b.", {"a": CRYSTAL[2], "W": CRYSTAL[4], "b": CRYSTAL[1]})
        layers.append(f.layer(pane))
    return pixel.stack(layers, LINE)


# On the road -----------------------------------------------------------------------------------------

def painted_line() -> np.ndarray:
    """The border between the cities. It has been painted, scrubbed and painted again since the bridge was opened, and each
    time it was a hand's breadth farther on."""
    img = pixel.new(3 * T, 6 * T)
    old = (mix(BLUE[3], STONE[2], 0.62), mix(GLASS[2], STONE[2], 0.55))
    for y in range(0, 96):
        for x, wide, shade, keep in ((10, 3, old[0], 105), (34, 3, old[1], 105), (15, 3, old[1], 150), (29, 3, old[0], 150)):
            wobble = (0, 0, 1, 1, 0, -1)[(y // 7 + x) % 6]
            for k in range(wide):
                if chance(x + k, y // 2, 3) < keep:
                    pixel.put(img, x + k + wobble, y, shade)
    for y in range(0, 96):  # the two lines that count today, one against the other
        blue, green = 21 + (1 if (y // 11) % 3 == 1 else 0), 25 - (1 if (y // 13) % 3 == 2 else 0)
        for k in range(3):
            if chance(k, y, 5) < 236:
                pixel.put(img, green + k, y, GLASS[2] if k == 0 else GLASS[1])
            if chance(k + 5, y, 5) < 236:
                pixel.put(img, blue + k, y, BLUE[3] if k == 0 else BLUE[2])
    for y in (18, 66):  # somebody has crossed it out, and somebody has crossed that out
        for k in range(9):
            pixel.rect(img, 19 + k, y + k, 2, 1, GLASS[1])
            pixel.rect(img, 27 - k, y + 9 + k, 2, 1, BLUE[2])
    for x, y, shade in ((26, 40, GLASS[1]), (30, 44, GLASS[1]), (19, 47, BLUE[2]), (18, 78, BLUE[2]), (31, 83, GLASS[2]), (17, 10, BLUE[3])):
        pixel.rect(img, x, y, 2, 1, shade)  # drops
    return img


def hopscotch() -> np.ndarray:
    """A chalk game that runs across the border without asking."""
    img = pixel.new(5 * T, 2 * T)
    colors = (RAMP["polyp_pink"][3], "#fffaf0", RAMP["polyp_gold"][3])

    def box(x: int, y: int, shade: str) -> None:
        for k in range(12):
            for a, b in ((x + k, y), (x + k, y + 11), (x, y + k), (x + 11, y + k)):
                if chance(a, b, 4) < 205:
                    pixel.put(img, a, b, shade)
    for i, (x, y) in enumerate(((3, 10), (15, 10), (27, 4), (27, 16), (39, 10), (51, 4), (51, 16), (63, 10))):
        box(x, y, colors[i % 3])
        mark = (".y.\nyy.\n.y.\nyyy", "yy.\n..y\n.y.\nyyy", "yyy\n.yy\n..y\nyy.", "y.y\ny.y\nyyy\n..y", "yyy\nyy.\n..y\nyy.", ".yy\ny..\nyyy\nyyy", "yyy\n..y\n.y.\n.y.", "y.y\nyyy\nyyy\n.y.")[i]
        pixel.grid(img, x + 5, y + 4, mark, {"y": colors[(i + 1) % 3]})
    return img


def fare_board() -> np.ndarray:
    """What the tram costs. Blue ink has crossed out green ink, and green ink blue ink, down to the edge of the board, and
    then it goes on along the leg."""
    f = Yard(3, 3)
    legs = [f.limb([(8, 46), (8, 6)], [3, 3], "crown_brass"), f.limb([(40, 46), (40, 6)], [3, 3], "crown_brass")]
    board = pixel.new(48, 48)
    pixel.rect(board, 3, 5, 42, 30, WOOD[2])
    pixel.rect(board, 3, 5, 42, 1, WOOD[3])
    pixel.rect(board, 5, 7, 38, 26, "#f6e8c8")
    pixel.rect(board, 5, 32, 38, 1, HONEY[2])
    pixel.grid(board, 18, 8, "...w........\n.wwwwwwwwww.\n.w.w.ww.w.w.\n.wwwwwwwwww.\n..y..yy..y..", {"w": GLASS[0], "y": CRYSTAL[1]})
    blue, green, red = BLUE[2], GLASS[1], "#b9543a"
    rows = ((15, ((7, blue, True), (15, green, True), (23, blue, True), (31, green, True))), (20, ((7, green, True), (15, blue, True), (23, green, True), (32, blue, True))),
            (25, ((8, blue, True), (17, green, True), (26, blue, False))))
    digits = ("y.y\nyyy\n..y", "yyy\n.yy\nyyy", "yy.\n.y.\nyyy", "yyy\ny.y\nyyy")
    for i, (y, words) in enumerate(rows):
        for k, (x, ink, out) in enumerate(words):
            pixel.grid(board, x, y, digits[(i + k) % 4], {"y": ink})
            pixel.grid(board, x + 4, y, digits[(i * 2 + k + 1) % 4], {"y": ink})
            if out:
                pixel.rect(board, x - 1, y + 1, 9, 1, green if ink == blue else blue)
    for x in range(25, 36):  # the only one still standing has a ring around it, in both colors
        for y, shade in ((23, blue), (29, green)):
            pixel.put(board, x, y, shade)
    pixel.rect(board, 24, 24, 1, 5, red)
    pixel.rect(board, 36, 24, 1, 5, red)
    roof = f.cloth([(0, 7), (6, 1), (42, 1), (48, 7)], "royal_blue")
    half = f.cloth([(24, 7), (24, 1), (42, 1), (48, 7)], "dome_glass")
    note = pixel.new(48, 48)
    pixel.rect(note, 37, 35, 6, 7, "#fffaea")
    pixel.rect(note, 38, 37, 4, 1, green)
    pixel.rect(note, 38, 39, 3, 1, blue)
    return ground_shadow(pixel.stack([*legs, f.layer(board), f.layer(note), roof, half], LINE), 26, 46, 21, 1.8)


def bench(kings: bool) -> np.ndarray:
    """A bench on its own side of the border, with its back to nobody."""
    f = Yard(2, 2)
    r = BLUE if kings else GLASS
    seat, legs = pixel.new(32, 32), pixel.new(32, 32)
    for y in (8, 12):  # the back
        pixel.rect(seat, 2, y, 28, 3, r[2])
        pixel.rect(seat, 2, y, 28, 1, r[3])
    for y, shade in ((17, r[3]), (18, r[2]), (19, r[1]), (20, r[3]), (21, r[2]), (22, r[1]), (23, r[2]), (24, r[1])):
        pixel.rect(seat, 1, y, 30, 1, shade)
    for x in (3, 27):
        pixel.rect(legs, x, 6, 2, 11, BRASS[2])
        pixel.rect(legs, x, 6, 1, 11, BRASS[3])
        pixel.rect(legs, x, 25, 2, 5, BRASS[1])
    for x, d in ((1, 1), (28, -1)):  # arm rests that end in a wave
        pixel.rect(legs, x, 14, 3, 2, BRASS[3])
        pixel.rect(legs, x + (0 if d == 1 else 2), 16, 1, 5, BRASS[2])
    extra = pixel.new(32, 32)
    if kings:  # a paper hat somebody folded out of a complaint
        pixel.grid(extra, 18, 16, "...w...\n..wwg..\n.wwwgg.\nwwwwggg\n.ggggg.", {"w": "#fffaf0", "g": CLOTH[1]})
    else:  # a cup and a book, face down
        pixel.grid(extra, 7, 17, "www..\nwww.w\nwwwww\nggg..", {"w": "#fffaf0", "g": CLOTH[1]})
        pixel.grid(extra, 17, 18, "..rrr..\n.rrRrr.\nrrrRrrr\nw.....w", {"r": FLOWER[2], "R": FLOWER[1], "w": "#fffaf0"})
    return ground_shadow(pixel.stack([f.layer(seat), f.layer(legs), f.layer(extra)], LINE), 17, 30, 15, 1.6)


def tub(ramp: str) -> np.ndarray:
    """A stone tub in bloom."""
    f = Yard(2, 2)
    pot = pixel.new(32, 32)
    for y in range(18, 30):
        half = 10 - (y - 18) // 4
        for x in range(16 - half, 16 + half):
            part = (x + 0.5 - 16) / half
            pixel.put(pot, x, y, STONE[4] if part < -0.6 else STONE[3] if part < -0.1 else STONE[2] if part < 0.5 else STONE[1])
    pixel.rect(pot, 5, 17, 22, 3, STONE[3])
    pixel.rect(pot, 5, 17, 22, 1, STONE[4])
    pixel.rect(pot, 22, 18, 5, 2, STONE[1])
    for x in range(8, 24, 3):
        pixel.put(pot, x, 23 - x % 2, WAVES)
        pixel.put(pot, x + 1, 22 + x % 2, WAVES)
    img = pixel.stack([f.layer(pot)], LINE)
    flowers = _spill(pixel.new(32, 32), ((10, 12, 6), (17, 8, 7), (23, 13, 5.4), (8, 18, 3.4), (25, 18, 3)), 3 if ramp == "bougainvillea" else 9)
    if ramp != "bougainvillea":
        for a, b in zip(FLOWER[1:], RAMP[ramp][1:]):
            pixel.paint(flowers, (flowers[..., :3] == np.array(pixel.rgb(a))).all(axis=2) & (flowers[..., 3] > 0), b)
    pixel.over(img, flowers)
    return ground_shadow(img, 18, 30, 11, 1.6)


WAVES = mix(LAGOON[1], STONE[2], 0.3)


def telescope() -> np.ndarray:
    """A brass telescope for a small coin. It points at whichever city is not one's own."""
    f = Yard(2, 2)
    legs = [f.limb([(16, 17), (x, 30)], [2.4, 2], "wood") for x in (8, 16, 24)]
    tube = f.limb([(5, 15), (17, 11)], [3.6, 4.6], "crown_brass")
    front = f.limb([(17, 11), (27, 7)], [5.6, 7], "royal_blue")
    rim = f.limb([(27, 7), (28.5, 6.4)], [7.6, 7.6], "crown_brass")
    lens = f.grid(".b\nab\nab\n.b", {"a": CRYSTAL[2], "b": CRYSTAL[1]}, 29, 4, line=False)
    box = f.grid("yyyyy\nyokoy\nyoooy", {"y": BRASS[3], "o": BRASS[2], "k": DARK}, 13, 15)
    return ground_shadow(pixel.stack([*legs, tube, front, rim, box, lens], LINE), 17, 30, 11, 1.6)


def fishing_rod(frame: int) -> np.ndarray:
    """A rod that leans over the balustrade, thirty meters of line, and a bucket with one very small fish."""
    f = Yard(2, 3)
    rod = f.limb([(20, 45), (6, 3)], [2, 1.2], "wood")
    reel = f.limb([(17.5, 36)], [4.4], "crown_brass")
    bucket = pixel.new(32, 48)
    for y in range(36, 46):
        half = 5 - (y - 36) // 5
        pixel.rect(bucket, 26 - half, y, half * 2, 1, BLUE[2])
        pixel.put(bucket, 26 - half, y, BLUE[3])
        pixel.put(bucket, 25 + half, y, BLUE[1])
    pixel.rect(bucket, 21, 36, 10, 2, LAGOON[3])
    pixel.rect(bucket, 21, 35, 10, 1, BRASS[3])
    fish = f.grid("p.p\n.p.\n.p." if frame % 2 == 0 else ".pp\n.p.\n.p.", {"p": RAMP["polyp_gold"][2]}, 25, 33)
    out = pixel.stack([rod, reel, f.layer(bucket), fish], LINE)
    for y in range(4, 26):
        pixel.put(out, 5 - (1 if (y + frame) % 9 > 6 else 0), y, CLOTH[2])
    return ground_shadow(out, 25, 46, 6, 1.4)


def petals(look: int) -> np.ndarray:
    """Petals that the wind has swept together along a kerb."""
    img = pixel.new(3 * T, T)
    for i in range(34 if look == 0 else 22):
        a, b = int(chance(i, 1, 40 + look)), int(chance(i, 2, 50 + look))
        x = 3 + a * 41 // 255
        y = 13 - (b * b // 255) * (12 if look == 0 else 9) // 255
        shade = FLOWER[(3, 2, 4, 3)[i % 4]]
        pixel.put(img, x, y, shade)
        if i % 3 == 0:
            pixel.put(img, x + 1, y, FLOWER[2])
        elif i % 3 == 1:
            pixel.put(img, x, y + 1, FLOWER[2])
    return img


# The storm gate --------------------------------------------------------------------------------------

def storm_gate(north: bool) -> np.ndarray:
    """A gate against the great storms: leaves of brass on rails that shut the road from kerb to kerb. Its wheel has two
    locks, one for a blue key and one for a green one, and it only turns when both cities agree that the weather is bad."""
    rows = 5 if north else 3
    f = Yard(3, rows)
    w, h = 48, rows * T
    top = 14 if north else 13
    wall = pixel.new(w, h)
    _courses(wall, 5, 43, top + 6, h - 3, STONE, 21)
    pixel.rect(wall, 3, top, 42, 4, STONE[3])
    pixel.rect(wall, 3, top, 42, 1, STONE[4])
    pixel.rect(wall, 3, top + 4, 42, 2, STONE[1])
    pixel.rect(wall, 38, top + 1, 7, 3, STONE[1])
    leaf = pixel.new(w, h)  # the leaves, drawn back into their slot
    y0 = top + 9
    for x in range(17, 31):
        shade = (BRASS[3], BRASS[2], BRASS[1], BRASS[0])[(x - 17) % 4]
        pixel.rect(leaf, x, y0, 1, h - 3 - y0, shade)
    for y in range(y0 + 5, h - 4, 12):
        pixel.rect(leaf, 16, y, 16, 2, BRASS[1])
        pixel.rect(leaf, 16, y, 16, 1, BRASS[4])
    layers = [f.layer(wall), f.layer(leaf)]
    img = pixel.stack(layers, LINE)
    if north:
        yy, xx = np.mgrid[0:h, 0:w]
        far = steady.hypot(xx + 0.5 - 24, yy + 0.5 - 48)
        angle = np.degrees(steady.arctan2(yy + 0.5 - 48, xx + 0.5 - 24)) % 60
        wheel = pixel.new(w, h)
        pixel.paint(wheel, (far < 11) & (far > 8.4), BLUE[2])
        pixel.paint(wheel, (far < 11) & (far > 8.4) & (xx > 24), GLASS[1])
        pixel.paint(wheel, (far <= 8.4) & ((angle < 9) | (angle > 51)), BRASS[2])
        pixel.paint(wheel, (far <= 9.4) & (far > 8.4) & (yy < 48), BLUE[3])
        pixel.paint(wheel, (far <= 9.4) & (far > 8.4) & (yy < 48) & (xx > 24), GLASS[2])
        pixel.paint(wheel, far < 3.2, BRASS[3])
        pixel.over(img, pixel.outline(wheel, LINE))
        for x, c in ((8, BLUE), (35, GLASS)):
            pixel.rect(img, x, 44, 6, 9, BRASS[0])
            pixel.rect(img, x + 1, 45, 4, 7, c[2])
            pixel.rect(img, x + 2, 47, 2, 2, DARK)
            pixel.rect(img, x + 2, 49, 1, 2, DARK)
        cone = f.grid("...r...\n..rrr..\n..rrd..\n.rrrdd.\n.rrrdd.\nrrrrddd", {"r": BLUE[3], "d": BLUE[1]}, 21, 7)
        pixel.over(img, pixel.outline(cone * (cone[..., 3:] == 255), LINE))
    return img


def storm_rail() -> np.ndarray:
    """The rail of the gate, let into the road. Sand and petals collect in it."""
    img = pixel.new(T, 8 * T)
    for x, shade in ((1, STONE[1]), (2, STONE[3]), (3, STONE[2]), (4, BRASS[1]), (5, BRASS[3]), (6, DARK), (7, BRASS[2]), (8, STONE[2]), (9, BRASS[1]), (10, BRASS[3]), (11, DARK), (12, BRASS[2]), (13, STONE[2]), (14, STONE[3]), (15, STONE[1])):
        pixel.rect(img, x, 5, 1, 122, shade)
    for y in range(12, 122, 22):
        pixel.rect(img, 1, y, 15, 1, STONE[1])
        pixel.put(img, 8, y + 3, BRASS[1])
    for x, y in ((6, 27), (11, 55), (6, 58), (11, 93), (6, 101)):
        pixel.put(img, x, y, FLOWER[3])
    return img


# Below the road --------------------------------------------------------------------------------------

def chain_rail() -> np.ndarray:
    """Where the workers of the line climb down: two posts and a chain, and no balustrade."""
    f = Yard(4, 2)
    img = pixel.new(64, 32)
    pixel.rect(img, 0, 28, 64, 1, STONE[4])
    pixel.rect(img, 0, 29, 64, 2, STONE[2])
    pixel.rect(img, 0, 31, 64, 1, STONE[0])
    layers = [f.layer(img)]
    for x in (13, 51):
        layers.append(f.limb([(x, 29), (x, 15)], [3.4, 3.4], "crown_brass"))
        layers.append(f.limb([(x, 14)], [4.6], "royal_blue"))
    out = pixel.stack(layers, LINE)
    for x0, x1, sag in ((15, 49, 6), (0, 11, 2), (53, 64, 2)):
        for x in range(x0, x1):
            t = (x - x0) / (x1 - 1 - x0)
            y = 17 + round(sag * 4 * t * (1 - t))
            pixel.put(out, x, y, BRASS[3] if x % 3 else BRASS[1])
            pixel.put(out, x, y + 1, BRASS[0])
    return out


def iron_ledge() -> np.ndarray:
    """The ledge of the line workers: a grating on two rods, just wide enough for a tool chest and one careful person."""
    img = pixel.new(4 * T, T)
    iron = RAMP["vault_iron"]
    pixel.rect(img, 1, 2, 62, 11, iron[1])
    for x in range(3, 62, 3):
        pixel.rect(img, x, 4, 2, 7, mix(SEA, DEEP_SEA[1], 0.6))
    for y in (2, 7):
        pixel.rect(img, 1, y, 62, 1, iron[3])
    pixel.rect(img, 1, 12, 62, 2, iron[2])
    pixel.rect(img, 1, 14, 62, 1, iron[0])
    for x in (4, 58):
        pixel.rect(img, x, 0, 2, 12, BRASS[2])
        pixel.rect(img, x + 1, 0, 1, 12, BRASS[0])
    return img


def far_reef(look: int) -> np.ndarray:
    """A bank under the water, seen from the height of the road."""
    w, h = 6 * T, 3 * T
    yy, xx = np.mgrid[0:h, 0:w]
    img = pixel.new(w, h)
    rounds = (((30, 22, 24, 11), (58, 28, 27, 10), (76, 18, 12, 6)), ((40, 26, 30, 9), (20, 16, 14, 7), (68, 34, 16, 6)), ((26, 30, 17, 8), (52, 20, 25, 10), (78, 27, 10, 7)))[look]
    far = np.full((h, w), 9.0)
    for cx, cy, rx, ry in rounds:
        far = np.minimum(far, steady.hypot((xx + 0.5 - cx) / rx, (yy + 0.5 - cy) / ry))
    far = far + (steady.sin(xx * 0.31 + yy * 0.23 + look) + steady.sin(xx * 0.17 - yy * 0.41)) * 0.045
    pixel.paint(img, far < 1.0, mix(SEA, LAGOON[2], 0.5))
    pixel.paint(img, far < 0.84, LAGOON[2])
    pixel.paint(img, far < 0.62, mix(LAGOON[2], LAGOON[3], 0.6))
    pixel.paint(img, far < 0.36, mix(LAGOON[3], RAMP["atoll_sand"][3], 0.4))
    luck = chance(xx // 3, yy // 2, 7 + look)
    pixel.paint(img, (far < 0.92) & (luck < 22), mix(LAGOON[1], RAMP["polyp_violet"][1], 0.35))
    pixel.paint(img, (far < 0.80) & (luck > 247), mix(LAGOON[2], RAMP["polyp_pink"][2], 0.5))
    return img


def islet(frame: int) -> np.ndarray:
    """A very small island with one palm, one hut and one boat, far below. Somebody lives exactly as they like."""
    w, h = 3 * T, 2 * T
    yy, xx = np.mgrid[0:h, 0:w]
    img = pixel.new(w, h)
    far = steady.hypot((xx + 0.5 - 24) / 22, (yy + 0.5 - 19) / 10.5) + steady.sin(xx * 0.5) * 0.03
    sand = RAMP["atoll_sand"]
    pixel.paint(img, far < 1, LAGOON[2])
    pixel.paint(img, far < 0.86, LAGOON[3])
    pixel.paint(img, (far < 0.72 + (0.03 if frame % 2 else 0)) & (far > 0.6), LAGOON[4])
    pixel.paint(img, far < 0.66, sand[2])
    pixel.paint(img, (far < 0.6) & (yy < 19), sand[3])
    pixel.paint(img, steady.hypot((xx + 0.5 - 20) / 8, (yy + 0.5 - 17) / 3) < 1, GARDEN[2])
    pixel.grid(img, 21, 10, "..rrr..\n.rrrRR.\nrrrrRRR\n.wwwgg.\n.wkwgg.", {"r": ROOF[3], "R": ROOF[2], "w": HONEY[3], "g": HONEY[1], "k": DARK})
    pixel.grid(img, 14, 5, ".g.gg.\nggGggg\ng.b.Gg\n..b...\n..b...\n..b...\n..b...", {"g": GARDEN[3], "G": GARDEN[2], "b": WOOD[2]})
    pixel.grid(img, 33, 21 + (1 if frame in (1, 2) else 0), "b....b\n.bbbb.", {"b": WOOD[1]})
    return img


BOAT = """
......bw........
......bww.......
.....wbwww......
.....wbwwww.....
....wwbwwwww....
....wwbwwwwww...
...wwwbwwwwwg...
...wwwbggggg....
..wwggb.........
......b.........
rrrrrrrrrrrrrr..
.rRRRRRRRRRRr...
..RRRRRRRRRR....
"""


def sail_boat(frame: int) -> np.ndarray:
    """A small boat far below, under way to the right."""
    img = pixel.new(2 * T, 2 * T)
    pixel.grid(img, 8, 6 + (1 if frame in (1, 2) else 0), BOAT, {"b": WOOD[1], "w": "#fffaf0", "g": CLOTH[1], "r": WOOD[3], "R": WOOD[2]})
    for x in range(4, 24):
        if (x + frame * 2) % 5 < 3:
            pixel.put(img, x, 19 + (1 if frame in (1, 2) else 0), LAGOON[4])
    for k in range(6):
        pixel.put(img, 5 - k // 2 - frame % 2, 20 + k // 2, LAGOON[3])
    return img


def add_to(page) -> None:
    page.thing("pillar", pillar(76, 5))
    page.thing("pillar_broken", pillar(44, 4, broken=True, seed=2))
    page.thing("causeway_pillar", [[fallen_pillar()], [pillar(90, 7, 4, 3)]], ["down", "up"])
    page.thing("pillar_drum", drum_seat())
    page.thing("rubble", rubble(True))
    page.thing("rubble_b", rubble(False))
    page.thing("gate_kings", gate_north(True))
    page.thing("gate_glass", gate_north(False))
    page.thing("gate_kings_front", [[gate_south(True, f) for f in range(3)]])
    page.thing("gate_glass_front", [[gate_south(False, f) for f in range(3)]])
    page.thing("banner_kings", [[banner(f) for f in FOUR]])
    page.thing("pennants_glass", [[glass_pennants(f) for f in FOUR]])
    page.thing("painted_line", painted_line())
    page.thing("hopscotch", hopscotch())
    page.thing("petals", petals(0))
    page.thing("petals_b", petals(1))
    page.thing("fare_board", fare_board())
    page.thing("bench_kings", bench(True))
    page.thing("bench_glass", bench(False))
    page.thing("flower_tub", tub("bougainvillea"))
    page.thing("flower_tub_b", tub("polyp_orange"))
    page.thing("telescope", telescope())
    page.thing("fishing_rod", [[fishing_rod(f) for f in FOUR]])
    page.thing("storm_gate", storm_gate(True))
    page.thing("storm_gate_front", storm_gate(False))
    page.thing("storm_rail", storm_rail())
    page.thing("chain_rail", chain_rail())
    page.thing("iron_ledge", iron_ledge())
    for i, letter in enumerate(("", "_b", "_c")):
        page.thing("far_reef" + letter, far_reef(i))
    page.thing("islet", [[islet(f) for f in FOUR]])
    page.thing("sail_boat", [[sail_boat(f) for f in FOUR]])
    page.thing("sail_boat_left", [[pixel.flip(sail_boat(f)) for f in FOUR]])
