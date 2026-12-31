"""What stands on the walks of Glasswater: the Slow Glass in its basin, crystals on posts, the tram stop, covered
walks, blackboards, Pim's counter, Vesper's shelf, tables with cold coffee."""

from __future__ import annotations

import numpy as np

import pixel
import steady
from glasswater_domes import AMBER, BRASS, CRYSTAL, GLASS, IRON, RAD, SLEEP, STONE, WALK, Dome
from houses import RAMP, blend

LEAF, PINK, CHALK, WOOD, ROYAL, CREAM, TILE, SIGNAL = (RAMP[n] for n in (
    "palace_garden", "bougainvillea", "chalk_blue", "wood", "royal_blue", "cream", "palace_roof", "signal"))
BOARD, SEA, PLUM, TEAL = RAMP["board_green"], RAMP["glass_lagoon"], RAMP["plum"], RAMP["teal"]
STEEL = RAMP["steel"]
SHADE = blend(WALK[1], WALK[0], 0.45)


class Thing(Dome):
    """A small picture with a shadow on white ground."""

    def done(self, layers: list[np.ndarray], shadow: tuple[float, float, float, float] | None = None) -> np.ndarray:
        cx, cy, rx, ry = shadow or (0, 0, 0.01, 0.01)
        return self.on_ground(layers, cx, cy, rx, ry)

    def slab(self, x: int, y: int, w: int, h: int, ramp: str, front: int = 0) -> np.ndarray:
        """A box seen a little from above: a top of `h` rows and a front of `front` rows."""
        r, img = RAMP[ramp], self.blank()
        pixel.rect(img, x, y, w, h, r[3])
        pixel.rect(img, x, y, w, 1, r[4] if len(r) > 4 else r[3])
        pixel.rect(img, x, y + h, w, front, r[2])
        pixel.rect(img, x, y + h, w, 1, r[1])
        pixel.rect(img, x + w - 1, y + h, 1, front, r[1])
        pixel.rect(img, x, y + h + front - 1, w, 1 if front else 0, r[1])
        return self.layer(img)

    def rod(self, x: int, y0: int, y1: int, ramp: str = "crown_brass", wide: int = 2) -> np.ndarray:
        r, img = RAMP[ramp], self.blank()
        pixel.rect(img, x, y0, wide, y1 - y0, r[2])
        pixel.rect(img, x, y0, 1, y1 - y0, r[3])
        pixel.rect(img, x + wide - 1, y0, 1, y1 - y0, r[1])
        return self.layer(img)

    def gem(self, cx: int, top: int, low: int, half: int) -> np.ndarray:
        """A long crystal with four faces."""
        c = CRYSTAL if self.lit else SLEEP
        img = self.blank()
        tall = low - top
        mask = pixel.poly(self.w, self.h, [(cx, top), (cx + half, top + tall * 0.3), (cx + half, low - tall * 0.16), (cx, low), (cx - half, low - tall * 0.16), (cx - half, top + tall * 0.3)])
        pixel.paint(img, mask, c[2])
        pixel.paint(img, mask & (self.xx < cx - half * 0.3), c[3])
        pixel.paint(img, mask & (self.xx >= cx + half * 0.35), c[1])
        pixel.paint(img, mask & (self.yy < top + tall * 0.3) & (self.xx < cx), c[4])
        pixel.paint(img, mask & (self.xx == cx - round(half * 0.3)) & (self.yy > top + tall * 0.2) & (self.yy < low - tall * 0.3), c[4])
        return self.layer(img)


# The Slow Glass ------------------------------------------------------------------------------------

def slow_glass(look: str, frame: int) -> np.ndarray:
    """The sign of the city, six paces high: an hourglass in a ring. Its sand is ground crystal and rises when the
    lamps have power. Nobody has found out how long an hour it measures."""
    f = Thing(4, 7, look)
    cx, cy, r = 32, 44, 31
    d = steady.hypot(f.xx + 0.5 - cx, f.yy + 0.5 - cy)
    ring = f.blank()
    band = (d < r) & (d > r - 5)
    pixel.paint(ring, band, BRASS[2])
    pixel.paint(ring, band & (d > r - 1.6), BRASS[1])
    pixel.paint(ring, band & (d < r - 3.4) & (f.xx + f.yy > cx + cy), BRASS[3])
    pixel.paint(ring, band & (f.xx + f.yy < cx + cy - 6) & (d > r - 3.6), BRASS[3])
    pixel.paint(ring, band & (f.xx + f.yy < cx + cy - 30) & (d > r - 3) & (d < r - 1.4), BRASS[4])
    notch = np.floor(steady.arctan2(f.yy + 0.5 - cy, f.xx + 0.5 - cx) / RAD + 360).astype(int) % 30
    pixel.paint(ring, (d < r - 5) & (d > r - 8) & ((notch < 3) | (notch > 27)), BRASS[1])
    base = [f.slab(8, 92, 48, 5, "palace_stone", 9), f.slab(14, 82, 36, 4, "white_walk", 7)]
    feet = [f.limb([(12, 86), (12, 70)], [5, 4], "crown_brass"), f.limb([(52, 86), (52, 70)], [5, 4], "crown_brass")]
    plates = f.blank()
    for y in (19, 65):
        pixel.rect(plates, cx - 15, y, 30, 4, BRASS[2])
        pixel.rect(plates, cx - 15, y, 30, 1, BRASS[4])
        pixel.rect(plates, cx - 15, y + 3, 30, 1, BRASS[1])
    posts = [f.rod(cx - 14, 23, 65), f.rod(cx + 12, 23, 65)]
    glass = f.blank()
    height = f.yy + 0.5 - cy
    half = np.where(np.abs(height) < 21, 1.6 + 9.4 * np.clip(1 - ((np.abs(height) - 13) / 13) ** 2, 0, 1), 0)
    side = f.xx + 0.5 - cx
    inside = np.abs(side) < half
    pixel.paint(glass, inside, GLASS[3] if f.lit else SLEEP[3])
    pixel.paint(glass, inside & (side > half * 0.45), GLASS[2] if f.lit else SLEEP[2])
    c = CRYSTAL if f.lit else SLEEP
    sand_low = inside & (height > 11 + np.abs(side) * 0.3) & (np.abs(side) < half - 1)
    sand_top = inside & (height < -10 - np.abs(side) * 0.1) & (np.abs(side) < half - 1)
    for sand in (sand_low, sand_top):
        pixel.paint(glass, sand, c[2])
        pixel.paint(glass, sand & ((f.xx * 3 + f.yy * 5) % 7 == 0), c[3])
        pixel.paint(glass, sand & (side > half * 0.4), c[1])
    if f.lit:  # grains on their way up
        for k in range(6):
            y = cy + 10 - (k * 4 + frame) % 21
            pixel.put(glass, cx - 1 + k % 2, y, CRYSTAL[4])
        pixel.rect(glass, cx - 1, cy - 11, 2, 21, CRYSTAL[3])
        for k in range(5):
            pixel.put(glass, cx - 1 + (k + frame) % 2, cy - 9 + (k * 4 - frame) % 19, CRYSTAL[4])
    pixel.paint(glass, inside & (np.abs(side + half * 0.55) < 0.8) & (np.abs(np.abs(height) - 13) < 5), WALK[4])
    star = f.grid("...1...\n...1...\n..121..\n1123211\n..121..\n...1...\n...1...", {"1": BRASS[3], "2": BRASS[4], "3": CRYSTAL[3]}, cx - 3, 95)
    return f.done(base + feet + [f.layer(ring), *posts, f.layer(glass), f.layer(plates), star])


def basin_rim() -> np.ndarray:
    """The round basin of the Slow Glass: a white rim on the inner side of the glass floor. Lies over the water of
    seven by five tiles and one tile of floor around it."""
    f = Thing(9, 7)
    dx, dy = f.xx + 0.5 - 72, f.yy + 0.5 - 56
    # A square with very round corners: how far each pixel is from its outline.
    def inside(half_w: float, half_h: float, corner: float) -> np.ndarray:
        ax, ay = np.abs(dx) - (half_w - corner), np.abs(dy) - (half_h - corner)
        return corner - steady.hypot(np.maximum(ax, 0), np.maximum(ay, 0)) - np.minimum(np.maximum(ax, ay), 0)

    d = inside(58, 42, 22)
    img = f.blank()
    corner = (d > -30) & (d <= 0) & (np.abs(dx) < 56) & (np.abs(dy) < 40)  # water that the round rim cuts off
    pixel.paint(img, corner | ((d <= 0) & (d > -4)), WALK[2])
    rim = (d > 0) & (d < 7)
    pixel.paint(img, rim, WALK[3])
    pixel.paint(img, rim & (d < 1), WALK[0])
    pixel.paint(img, rim & (d >= 1) & (d < 2), WALK[4])
    pixel.paint(img, rim & (d >= 3) & (d < 5), BRASS[2])
    pixel.paint(img, rim & (d >= 3) & (d < 4), BRASS[4])
    pixel.paint(img, rim & (d >= 6), WALK[0])
    north = (d >= 7) & ~pixel.shift(d >= 7, 0, 6)  # the far side of the basin faces us
    pixel.paint(img, north & (dy < 0), WALK[1])
    pixel.paint(img, north & (dy < 0) & (f.xx % 8 == 3), blend(WALK[1], WALK[0], 0.5))
    pixel.paint(img, pixel.shift(north & (dy < 0), 0, 1) & ~north & (d >= 7), SEA[1])
    return img


# Crystals ------------------------------------------------------------------------------------------

def spire(look: str) -> np.ndarray:
    """A crystal as tall as a person on a pillar of honey stone. The old lights of the harbor."""
    f = Thing(3, 7, look)
    cx = 24
    img = f.blank()
    pillar = pixel.poly(f.w, f.h, [(17, 50), (31, 50), (35, 100), (13, 100)])
    pixel.paint(img, pillar, STONE[2])
    pixel.paint(img, pillar & (f.xx < 21 - (f.yy - 50) // 16), STONE[3])
    pixel.paint(img, pillar & (f.xx > 27 + (f.yy - 50) // 16), STONE[1])
    seam = (f.yy % 7 == 0) & ((f.xx + f.yy // 7 * 5) % 9 < 6)
    pixel.paint(img, pillar & seam, blend(STONE[2], STONE[1], 0.6))
    foot = [f.slab(9, 100, 30, 3, "palace_stone", 7), f.layer(img), f.slab(13, 47, 22, 3, "white_walk", 3)]
    ink = {"1": BRASS[1], "2": BRASS[2], "3": BRASS[3]}
    claw = f.grid(".3.............1.\n33.............11\n32.............21\n322..3...1....221\n.322.32.21..2221.\n..33222222222111.\n...333222222111..", ink, cx - 8, 41)
    return f.done(foot + [f.gem(cx, 8, 47, 8), claw], (30, 107, 16, 3))


def crystal_lamp(look: str) -> np.ndarray:
    """A slim white post with a crystal. In Glasswater nobody lights a lamp: one waits until the power is back."""
    f = Thing(1, 4, look)
    post = f.rod(7, 22, 60, "white_walk", 3)
    foot = f.slab(5, 58, 7, 2, "white_walk", 3)
    claw = f.grid("3.....1\n32...21\n.32221.\n..321..", {"1": BRASS[1], "2": BRASS[2], "3": BRASS[3]}, 5, 18)
    ring = f.grid("32221", {"1": BRASS[1], "2": BRASS[2], "3": BRASS[3]}, 6, 40)
    return f.done([foot, post, f.gem(8, 4, 21, 3), claw, ring], (11, 62, 5, 1.6))


# The tram ------------------------------------------------------------------------------------------

BENCH = """
.33333333333333333333333333333333.
3222222222222222222222222222222221
1111111111111111111111111111111111
"""


def tram_shelter() -> np.ndarray:
    """The tram stop: a glass roof on brass posts, a bench, and a timetable that somebody has corrected twice."""
    f = Thing(5, 4)
    back = f.blank()
    pixel.rect(back, 8, 20, 64, 26, GLASS[2])
    for x in range(8, 72):
        for y in range(20, 46):
            if (x * 2 + y * 3) % 61 < 5:
                pixel.put(back, x, y, GLASS[3])
    for x in (8, 29, 50, 71):
        pixel.rect(back, x, 20, 1, 26, WALK[4])
    pixel.rect(back, 8, 46, 64, 2, WALK[2])
    chart = f.blank()
    pixel.rect(chart, 34, 24, 13, 16, CREAM[3])
    for k, y in enumerate(range(26, 38, 2)):
        pixel.rect(chart, 36, y, (9, 7, 8, 5, 9, 6)[k], 1, ROYAL[2] if k % 3 else TILE[2])
    for k in range(10):  # both corrections
        pixel.put(chart, 35 + k, 36 - k, TILE[2])
        pixel.put(chart, 35 + k, 27 + k, CHALK[2])
    bench = f.blank()
    pixel.rect(bench, 12, 43, 56, 3, WOOD[3])
    pixel.rect(bench, 12, 43, 56, 1, WOOD[4])
    pixel.rect(bench, 12, 49, 56, 5, WOOD[2])
    pixel.rect(bench, 12, 49, 56, 1, WOOD[4])
    pixel.rect(bench, 12, 53, 56, 1, WOOD[1])
    for x in range(21, 66, 9):
        pixel.rect(bench, x, 43, 1, 11, WOOD[1])
    for x in (15, 38, 62):
        pixel.rect(bench, x, 54, 3, 7, BRASS[2])
        pixel.rect(bench, x + 2, 54, 1, 7, BRASS[1])
    roof = f.blank()
    shape = pixel.poly(f.w, f.h, [(4, 18), (12, 6), (68, 6), (76, 18)])
    pixel.paint(roof, shape, GLASS[2])
    pixel.paint(roof, shape & (f.yy < 10), GLASS[3])
    pixel.paint(roof, shape & ((f.xx * 2 + f.yy * 3) % 53 < 6), GLASS[4])
    for x0, x1 in ((4, 12), (20, 25), (36, 38), (44, 42), (60, 55), (76, 68)):
        pixel.paint(roof, f.stroke((x0, 18), (x1, 6)) & shape, BRASS[3])
    pixel.rect(roof, 2, 18, 76, 2, BRASS[3])
    pixel.rect(roof, 2, 20, 76, 1, BRASS[1])
    pixel.rect(roof, 12, 5, 56, 1, BRASS[4])
    posts = [f.rod(6, 20, 62), f.rod(72, 20, 62)]
    cup = f.grid(CUP, CUP_INK, 54, 37)
    return f.done([f.layer(back), f.layer(chart), f.layer(bench), cup, *posts, f.layer(roof)], (44, 61, 34, 2.6))


def tram_sign() -> np.ndarray:
    """The hourglass in its ring on a post: here the tram stops, if it runs."""
    f = Thing(2, 4)
    d = steady.hypot(f.xx + 0.5 - 16, f.yy + 0.5 - 13)
    disc = f.blank()
    pixel.paint(disc, d < 11, BRASS[2])
    pixel.paint(disc, (d < 11) & (f.xx + f.yy < 24), BRASS[3])
    pixel.paint(disc, d < 8.6, ROYAL[2])
    pixel.grid(disc, 12, 8, "wwwwwwww\n.wwwwww.\n..wwww..\n...cc...\n...cc...\n..w..w..\n.w.cc.w.\nwwwwwwww", {"w": CREAM[3], "c": CRYSTAL[2]})
    return f.done([f.slab(12, 57, 8, 2, "white_walk", 3), f.rod(15, 24, 58, "crown_brass", 3), f.layer(disc)], (20, 61, 7, 1.8))


def tram_track(piece: str) -> np.ndarray:
    """Four tiles of the line: a white deck with two brass rails, on low arches over the water. `stop` has the edge
    of a platform instead of arches. A tram stands on the second of the three rows."""
    f = Thing(4, 3)
    img = f.blank()
    pixel.rect(img, 0, 11, 64, 1, WALK[0])
    pixel.rect(img, 0, 12, 64, 2, WALK[4])
    pixel.rect(img, 0, 14, 64, 1, WALK[1])
    pixel.rect(img, 0, 15, 64, 17, WALK[2])
    for x in range(3, 64, 8):
        pixel.rect(img, x, 17, 4, 13, blend(WALK[2], WALK[1], 0.45))
    for y in (19, 27):
        pixel.rect(img, 0, y, 64, 1, BRASS[4])
        pixel.rect(img, 0, y + 1, 64, 1, BRASS[1])
    pixel.rect(img, 0, 32, 64, 1, WALK[1])
    if piece == "stop":  # a step of white stone with a brass lip leads up to it
        for y, h, shade in ((33, 1, WALK[4]), (34, 1, BRASS[3]), (35, 1, BRASS[1]), (36, 5, WALK[2]), (41, 1, WALK[0]), (42, 1, WALK[4]), (43, 4, WALK[2]), (47, 1, WALK[1])):
            pixel.rect(img, 0, y, 64, h, shade)
        for x in range(5, 64, 16):
            pixel.rect(img, x, 36, 1, 5, WALK[1])
        return img
    pixel.rect(img, 0, 33, 64, 2, WALK[3])
    pixel.rect(img, 0, 35, 64, 1, WALK[0])
    dark = blend(SEA[1], SEA[0], 0.45)
    for cx in (16, 48):  # the arches
        d = steady.hypot((f.xx + 0.5 - cx) / 12.5, (f.yy + 0.5 - 48) / 9.0)
        bay = (np.abs(f.xx + 0.5 - cx) < 16) & (f.yy > 35)
        hole = (d < 1) & (f.yy > 35)
        pixel.paint(img, bay, WALK[1])
        pixel.paint(img, bay & (f.xx < cx) & (f.yy < 45), blend(WALK[1], WALK[2], 0.5))
        pixel.paint(img, hole, dark)
        pixel.paint(img, hole & (d > 0.84), WALK[0])
        pixel.paint(img, hole & (f.yy > 45) & ((f.xx + f.yy * 3) % 7 < 3), SEA[1])
    pixel.rect(img, 13, 46, 7, 1, SEA[3])
    if piece == "end":
        pixel.rect(img, 60, 12, 4, 26, WALK[1])
        pixel.rect(img, 59, 11, 5, 2, WALK[4])
    return img


def tram_house(look: str) -> np.ndarray:
    """The shed at the end of the line: half a barrel of glass, open toward the Causeway."""
    f = Thing(6, 6, look)
    cx, top = 48, 14
    d = steady.hypot((f.xx + 0.5 - cx) / 44.0, (f.yy + 0.5 - 58) / 44.0)
    body = ((d < 1) & (f.yy < 58)) | ((np.abs(f.xx + 0.5 - cx) < 44) & (f.yy >= 58) & (f.yy < 92))
    g = GLASS if f.lit else SLEEP
    img = f.blank()
    pixel.paint(img, body, g[2])
    pixel.paint(img, body & (f.xx + f.yy < 74), g[3])
    pixel.paint(img, body & (f.xx - f.yy > 30), g[1])
    pixel.paint(img, body & ((f.xx * 2 + f.yy * 3) % 67 < 4) & (f.xx < 60), g[4])
    for k in range(1, 8):  # ribs like a fan
        a = (180 + k * 22.5) * RAD
        x1, y1 = cx + 44 * float(steady.cos(a)), 58 + 44 * float(steady.sin(a))
        pixel.paint(img, f.stroke((cx, 58), (x1, y1)) & body, BRASS[3] if k < 5 else BRASS[1])
    for r in (0.38, 0.72):
        pixel.paint(img, (np.abs(d - r) < 0.018) & (f.yy < 58), BRASS[2])
    pixel.rect(img, 4, 57, 88, 2, BRASS[2])
    pixel.rect(img, 4, 57, 88, 1, BRASS[3])
    for x in (18, 33, 48, 63, 78):
        pixel.rect(img, x, 59, 1, 24, BRASS[2])
    pixel.rect(img, 4, 82, 88, 10, WALK[2])
    pixel.rect(img, 4, 82, 88, 1, WALK[4])
    pixel.rect(img, 4, 91, 88, 1, WALK[0])
    pixel.paint(img, body & (d > 0.93) & (f.yy < 58), BRASS[2])
    pixel.paint(img, body & (d > 0.93) & (f.yy < 58) & (f.xx < cx), BRASS[3])
    for x in (4, 88):
        pixel.rect(img, x, 57, 4, 35, WALK[3] if x < 9 else WALK[1])
    if f.lit:
        for x in (25, 40, 55, 70):
            pixel.rect(img, x - 1, 64, 3, 5, CRYSTAL[3])
            pixel.rect(img, x, 65, 1, 3, CRYSTAL[4])
    sign = f.blank()
    e = steady.hypot(f.xx + 0.5 - cx, f.yy + 0.5 - 48)
    pixel.paint(sign, e < 10, BRASS[2])
    pixel.paint(sign, e < 8, ROYAL[2])
    pixel.grid(sign, cx - 4, 43, "wwwwwwww\n.wwwwww.\n..wwww..\n...cc...\n...cc...\n..w..w..\n.w.cc.w.\nwwwwwwww", {"w": CREAM[3], "c": CRYSTAL[2]})
    return f.done([f.layer(img), f.layer(sign), f.cap(cx, 3, "ball")], (52, 92, 44, 3))


# Covered walks -------------------------------------------------------------------------------------

def arcade(frame_of: int) -> np.ndarray:
    """The back of a covered walk, three tiles long: panes between brass ribs that bend toward us, and end where
    the roof has been left open for the view. Somebody has calculated on two of them."""
    f = Thing(3, 4)
    img = f.blank()
    pixel.rect(img, 0, 14, 48, 44, GLASS[2])
    pixel.rect(img, 0, 6, 48, 8, GLASS[3])
    pixel.paint(img, ((f.xx * 2 + f.yy * 3 + frame_of * 19) % 71 < 5) & (f.yy > 6) & (f.yy < 56), GLASS[4])
    pixel.paint(img, ((f.xx * 2 + f.yy * 3 + frame_of * 19) % 71 > 9) & ((f.xx * 2 + f.yy * 3 + frame_of * 19) % 71 < 12) & (f.yy > 6) & (f.yy < 56), GLASS[3])
    _scribble(img, 5 + frame_of * 3, 26, 15, 3, WALK[4], frame_of)
    for x in (0, 24):
        pixel.rect(img, x, 6, 3, 52, WALK[3])
        pixel.rect(img, x, 6, 1, 52, WALK[4])
        pixel.rect(img, x + 2, 6, 1, 52, WALK[1])
        pixel.rect(img, x + 3, 6, 1, 52, GLASS[1])
    for y, shade in ((4, WALK[0]), (5, BRASS[4]), (6, BRASS[2]), (7, BRASS[0]), (17, WALK[4]), (18, WALK[1])):
        pixel.rect(img, 0, y, 48, 1, shade)
    pixel.rect(img, 0, 52, 48, 6, WALK[2])
    pixel.rect(img, 0, 52, 48, 1, WALK[4])
    pixel.rect(img, 0, 57, 48, 1, WALK[0])
    pixel.paint(img, (f.yy >= 58) & (f.yy < 61) & ((f.xx + f.yy) % 2 == 0), SHADE)
    return img


def rib(front: bool = True) -> np.ndarray:
    """An arch over a covered walk that goes away from us: white posts, a brass bow, a small crystal."""
    f = Thing(4, 5)
    cx = 32
    img = f.blank()
    d = steady.hypot((f.xx + 0.5 - cx) / 25.0, (f.yy + 0.5 - 34) / 26.0)
    bow = (d < 1) & (d > 0.86) & (f.yy < 34)
    pixel.paint(img, bow, BRASS[2])
    pixel.paint(img, bow & (f.xx < cx + 6) & (d > 0.92), BRASS[3])
    pixel.paint(img, bow & (f.xx > cx + 10) & (d < 0.93), BRASS[1])
    glass = (d <= 0.86) & (d > 0.70) & (f.yy < 32)
    pixel.paint(img, glass, GLASS[2])
    pixel.paint(img, glass & (f.xx < cx - 4), GLASS[3])
    pixel.paint(img, glass & (np.abs(d - 0.71) < 0.02), WALK[3])
    for k in range(1, 6):
        a = (180 + k * 30) * RAD
        line = f.stroke((cx + 17 * float(steady.cos(a)), 34 + 18 * float(steady.sin(a))), (cx + 22 * float(steady.cos(a)), 34 + 23 * float(steady.sin(a))))
        pixel.paint(img, line & glass, BRASS[1])
    posts = []
    for x in (7, 53):
        posts += [f.rod(x, 34, 76, "white_walk", 4), f.slab(x - 1, 74, 6, 2, "white_walk", 3)]
    gem = f.grid(".W.\nWCc\nWCc\n.c.", {"W": CRYSTAL[4], "C": CRYSTAL[3], "c": CRYSTAL[2]}, cx - 1, 17)
    return f.done([f.layer(img), *posts, gem])


def piers(frame: int, columns: int) -> np.ndarray:
    """Short piers under a walk, and how they stand in the water."""
    f = Thing(columns, 1)
    img = f.blank()
    dark = blend(SEA[1], SEA[0], 0.45)
    pixel.rect(img, 0, 0, f.w, 3, dark)
    pixel.paint(img, (f.yy == 3) & ((f.xx + frame) % 3 > 0), dark)
    for x in range(5, f.w, 16):
        pixel.rect(img, x, 0, 6, 8, WALK[1])
        pixel.rect(img, x, 0, 2, 8, WALK[2])
        pixel.rect(img, x + 5, 0, 1, 8, WALK[0])
        pixel.rect(img, x, 6, 6, 2, blend(WALK[1], LEAF[1], 0.4))
        wide = (8, 10, 12, 10)[frame]
        pixel.rect(img, x + 3 - wide // 2, 8, wide, 1, SEA[3])
        for y in range(9, 15):  # its picture in the water
            if (y + frame) % 3:
                pixel.rect(img, x + (y + frame) % 2, y, 5, 1, blend(SEA[2], WALK[2], 0.3 if y < 12 else 0.16))
    return img


# Thinking aloud ------------------------------------------------------------------------------------

GLYPHS = ("..1.\n.1..\n.1..\n1...", "1111\n.1..\n..1.\n1111", "1..1\n.11.\n.11.\n1..1", ".11.\n1..1\n1..1\n.11.", "11..\n..1.\n.1..\n111.", "....\n1111\n....\n1111",
          "..11\n..1.\n1.1.\n.1..", ".1..\n111.\n.1..\n....", "1...\n111.\n1.1.\n111.", "111.\n.1..\n.1..\n.1..", "1.1.\n1.1.\n.1..\n1.1.", "11.1\n..1.\n.1..\n1.11")


def _scribble(img: np.ndarray, x: int, y: int, wide: int, lines: int, shade: str, seed: int) -> None:
    """Signs that mean something to whoever wrote them."""
    for j in range(lines):
        n = max(1, wide // 5 - (j * 2 + seed) % 2)
        for i in range(n):
            pixel.grid(img, x + i * 5 + (j * 3 + seed) % 3, y + j * 6, GLYPHS[(i * 5 + j * 7 + seed * 3) % len(GLYPHS)], {"1": shade})


def blackboard(topic: str) -> np.ndarray:
    """A blackboard on wheels. The proof went on over the frame a long time ago."""
    f = Thing(3, 3)
    frame, slate, ink = f.blank(), f.blank(), BOARD[4]
    pixel.rect(frame, 3, 6, 42, 28, WOOD[2])
    pixel.rect(frame, 3, 6, 42, 1, WOOD[4])
    pixel.rect(frame, 3, 33, 42, 1, WOOD[1])
    pixel.rect(slate, 5, 8, 38, 24, BOARD[2])
    pixel.rect(slate, 5, 8, 38, 1, BOARD[0])
    pixel.rect(slate, 27, 27, 14, 4, BOARD[3])
    if topic == "waves":
        for x in range(8, 40):
            y = 15 + round(3.4 * float(steady.sin(x * 0.55)) * (1 - (x - 8) / 44))
            pixel.rect(slate, x, y, 1, 2, WALK[4])
        pixel.rect(slate, 8, 15, 32, 1, ink)
        _scribble(slate, 8, 21, 18, 2, WALK[4], 2)
    elif topic == "wheels":
        for x, y, r in ((15, 18, 7), (27, 14, 4)):
            d = steady.hypot(f.xx + 0.5 - x, f.yy + 0.5 - y)
            pixel.paint(slate, np.abs(d - r) < 0.7, WALK[4])
            pixel.paint(slate, (np.abs(d - r - 1.2) < 0.7) & ((f.xx + f.yy) % 3 == 0), WALK[4])
            pixel.put(slate, x, y, SIGNAL[3])
        _scribble(slate, 32, 11, 10, 3, WALK[4], 5)
        _scribble(slate, 8, 27, 12, 1, SIGNAL[3], 1)
    else:
        for k in range(120):
            a, r = k * 0.16, k * 0.085
            pixel.put(slate, round(18 + r * 1.2 * float(steady.cos(a))), round(19 + r * float(steady.sin(a))), WALK[4])
        _scribble(slate, 32, 11, 10, 3, PINK[3], 4)
    pixel.rect(slate, 7, 31, 6, 1, WALK[4])
    pixel.rect(slate, 15, 31, 4, 1, PINK[3])
    legs = [f.rod(6, 34, 44, "crown_brass"), f.rod(40, 34, 44, "crown_brass"), f.limb([(7, 40), (41, 40)], [2, 2], "crown_brass", dark=0)]
    wheels = [f.grid(".kk.\nkIIk\nkIIk\n.kk.", {"k": IRON[0], "I": IRON[3]}, x, 42) for x in (4, 40)]
    return f.done([*legs, *wheels, f.layer(frame), slate], (28, 45, 20, 2))


def chalk_run(kind: str) -> np.ndarray:
    """The rest of the proof, in blue chalk on the white walk."""
    if kind == "line":
        img = pixel.new(64, 16)
        _scribble(img, 2, 5, 58, 1, CHALK[2], 3)
        return img
    if kind == "block":
        img = pixel.new(48, 32)
        _scribble(img, 3, 3, 40, 4, CHALK[2], 7)
        pixel.rect(img, 3, 27, 26, 1, CHALK[1])
        return img
    img = pixel.new(48, 48)  # a great spiral with a small question at its end
    for k in range(260):
        a, r = k * 0.075, 2 + k * 0.066
        if k % 9 < 7:
            pixel.put(img, round(22 + r * float(steady.cos(a))), round(24 + r * float(steady.sin(a)) * 0.86), CHALK[2])
    pixel.grid(img, 41, 32, ".11.\n1..1\n..1.\n..1.\n....\n..1.", {"1": CHALK[1]})
    return img


CUP = ".wwwww..\nwkkkkkw.\nwwwwwwww\nwwwwWw.w\nwwwwWwww\n.wwWW...\nssssssss"
CUP_INK = {"w": CREAM[3], "W": CREAM[2], "k": WOOD[1], "s": CREAM[1]}


def table(lamp: bool, look: str = "dark", seed: int = 0) -> np.ndarray:
    """A drawing table: a plan, tools, and a cup of coffee on the plan. When the power is out, a lamp as well."""
    f = Thing(3, 3, look)
    top = f.slab(3, 26, 42, 9, "wood", 4)
    legs = [f.rod(6, 38, 46, "crown_brass"), f.rod(40, 38, 46, "crown_brass")]
    plan = f.blank()
    x0 = 7 if seed == 0 else 18
    pixel.rect(plan, x0, 27, 21, 8, blend(CHALK[1], ROYAL[2], 0.5))
    pixel.rect(plan, x0, 27, 21, 1, CHALK[3])
    pixel.grid(plan, x0 + 2, 28, "..111...1.1.1.\n.1...1..11111.\n.1.1.1....1...\n.1...1..11.11.\n..111...1...1.", {"1": CHALK[4]})
    more = f.blank()
    pixel.rect(more, 32 if seed == 0 else 6, 28, 9, 6, CREAM[3])
    pixel.rect(more, (32 if seed == 0 else 6) + 1, 30, 6, 1, CREAM[1])
    pixel.rect(more, (32 if seed == 0 else 6) + 1, 32, 5, 1, CREAM[1])
    cup = f.grid(CUP, CUP_INK, x0 + 13, 22)
    layers = [*legs, top, f.layer(plan), f.layer(more), cup]
    if lamp:
        tones = (AMBER[2], AMBER[3], AMBER[4]) if f.lit else (WALK[1], WALK[2], WALK[3])
        layers.append(f.grid("...b...\n..bBb..\n.yYYYy.\n.yYWYy.\nyYWWWYy\nyYWWWYy\n.yYWYy.\n..bBb..\n.bBBBb.", {"b": BRASS[1], "B": BRASS[3], "y": tones[0], "Y": tones[1], "W": tones[2]}, 33 if seed == 0 else 8, 17))
    return f.done(layers, (28, 46, 20, 2))


def lamp_shine(columns: int = 4, rows: int = 3) -> np.ndarray:
    """What an oil lamp does to white slabs: short dashes, fewer toward the rim."""
    img = pixel.new(columns * 16, rows * 16)
    yy, xx = np.mgrid[0:rows * 16, 0:columns * 16]
    d = steady.hypot((xx + 0.5 - columns * 8) / (columns * 8), (yy + 0.5 - rows * 8) / (rows * 8))
    dice = (xx // 3 * 13 + yy * 7) % 17 / 17
    dash = ((xx + yy // 2 * 5) % 6 < 4) & (yy % 2 == 0)
    pixel.paint(img, dash & (d + dice * 0.4 < 0.95), blend(WALK[2], AMBER[3], 0.45))
    pixel.paint(img, dash & (d + dice * 0.4 < 0.6), blend(WALK[2], AMBER[3], 0.75))
    return img


# Pim, Vesper and Unit Nine -------------------------------------------------------------------------

def drawer_counter() -> np.ndarray:
    """Pim's Counter: forty drawers, no two from the same cupboard, and a bell that is also a prototype."""
    f = Thing(5, 3)
    top = f.slab(3, 20, 74, 7, "wood", 2)
    body = f.blank()
    pixel.rect(body, 4, 29, 72, 17, WOOD[1])
    faces = [WOOD, TEAL, TILE, WOOD, CREAM, PLUM, WOOD, BRASS, ROYAL, WOOD, LEAF]
    k = 0
    for row, (y, h) in enumerate(((30, 5), (36, 4), (41, 5))):
        x = 5
        while x < 74:
            w = min((9, 7, 12, 8, 10, 6)[(k * 5 + row * 2) % 6], 75 - x)
            if w > 3:
                r = faces[(k * 7 + row * 3) % len(faces)]
                pixel.rect(body, x, y, w - 1, h, r[2])
                pixel.rect(body, x, y, w - 1, 1, r[3])
                pixel.rect(body, x, y + h - 1, w - 1, 1, r[1])
                pixel.put(body, x + w // 2 - 1, y + h // 2, BRASS[4])
            x += w
            k += 1
    pulled = f.blank()  # one drawer never shuts
    pixel.rect(pulled, 48, 36, 13, 6, TILE[2])
    pixel.rect(pulled, 48, 36, 13, 1, TILE[3])
    pixel.rect(pulled, 53, 38, 2, 2, BRASS[4])
    pixel.rect(pulled, 49, 34, 11, 2, "#33222e")
    pixel.grid(pulled, 50, 31, ".3..c..1\n33.ccc.1\n.3..c.11\n.3..c.1.", {"3": BRASS[3], "c": CRYSTAL[2], "1": STEEL[2]})
    goods = [f.grid("..C..\n.CcC.\n.ccc.\n.bbb.", {"C": CRYSTAL[3], "c": CRYSTAL[2], "b": BRASS[1]}, 8, 17),
             f.grid(".rrr.\nr333r\nr3w3r\n.rrr.", {"r": RAMP["raspberry"][1], "3": RAMP["raspberry"][2], "w": RAMP["raspberry"][3]}, 17, 17),
             f.grid("...3...\n..323..\n.32221.\n3222211\n1111111", {"3": BRASS[4], "2": BRASS[2], "1": BRASS[1]}, 66, 15),
             f.grid("p.y.p.y\n.p.y.p.\npypypyp\n.wwwww.\n.wWWWw.\n.wwwww.", {"p": PINK[2], "y": SIGNAL[3], "w": WALK[1], "W": WALK[3]}, 28, 14),
             f.grid(CUP, CUP_INK, 55, 17)]
    board = f.grid("kkkkkkkkkkkkkkkkkkk\nkccccccccccccccccck\nkccc1ccc1c1ccc1ccck\nkcc111cc111cc11ccck\nkccc1ccc1c1ccc1ccck\nkccccccccccccccccck\nkkkkkkkkkkkkkkkkkkk", {"k": WOOD[1], "c": CREAM[3], "1": TILE[2]}, 36, 8)
    sticks = [f.rod(38, 14, 22, "wood", 1), f.rod(52, 14, 22, "wood", 1)]
    return f.done([f.layer(body), f.layer(pulled), top, *goods, *sticks, board], (46, 46, 34, 2))


BEACON = """
..bb..
.bBBb.
.kddk.
kdDddk
kddddk
.kddk.
.bBBb.
bBBBbb
"""


def beacon_shelf() -> np.ndarray:
    """Vesper's shelf: every beacon she has caught, each with a tag. All of them are dark. One place is empty."""
    f = Thing(4, 4)
    img = f.blank()
    pixel.rect(img, 4, 4, 56, 56, IRON[1])
    pixel.rect(img, 4, 4, 56, 1, IRON[3])
    for y in (4, 20, 36, 52):
        pixel.rect(img, 3, y, 58, 3, WOOD[2])
        pixel.rect(img, 3, y, 58, 1, WOOD[4])
        pixel.rect(img, 3, y + 2, 58, 1, WOOD[1])
    for x in (3, 58):
        pixel.rect(img, x, 4, 3, 56, WOOD[2])
        pixel.rect(img, x, 4, 1, 56, WOOD[3])
    ink = {"b": BRASS[1], "B": BRASS[3], "k": "#1c2434", "d": "#3a4c66", "D": "#8ba6bd"}
    beacons = []
    for row, y in enumerate((9, 25, 41)):
        for k in range(5):
            if (row, k) == (1, 3):  # its tag still hangs there
                beacons.append(f.grid("1\n1\nw\nw", {"1": WOOD[4], "w": CREAM[3]}, 41, y - 2, line=False))
                continue
            x = 7 + k * 10 + (row * 2 + k) % 2
            beacons.append(f.grid(BEACON, ink, x, y + 3, line=False))
            beacons.append(f.grid("ww\nww", {"w": CREAM[3 if (row + k) % 3 else 2]}, x + 2, y + 9, line=False))
    cloth = f.grid("..3333333..\n.322222221.\n32222222221", {"3": PLUM[3], "2": PLUM[2], "1": PLUM[1]}, 40, 1)
    return f.done([f.layer(img), *beacons, cloth], (36, 60, 28, 3))


def tea_trolley(frame: int) -> np.ndarray:
    """Unit Nine's trolley: one pot, nine cups, and a clock that is slower still."""
    f = Thing(2, 2)
    top = f.slab(3, 12, 25, 4, "crown_brass", 1)
    legs = [f.rod(4, 17, 27), f.rod(25, 17, 27)]
    low = f.slab(4, 22, 23, 2, "crown_brass", 1)
    wheels = [f.grid(".kk.\nkIIk\nkIIk\n.kk.", {"k": IRON[0], "I": IRON[3]}, x, 26) for x in (3, 24)]
    pot = f.grid("....3....\n..33333..\n.3322222.1\n33222222211\n1.222222.1\n...1111..", {"3": WALK[4], "2": GLASS[2], "1": GLASS[0]}, 5, 6)
    cups = [f.grid("ww\nws", {"w": CREAM[3], "s": CREAM[1]}, 18 + i % 2 * 4, 10 + i // 2 * 3, line=False) for i in range(4)]
    cups += [f.grid("www\n.s.", {"w": CREAM[3], "s": CREAM[1]}, 6 + i * 4, 20, line=False) for i in range(5)]
    steam = f.blank()
    for k in range(3):
        y = 5 - (frame + k * 2) % 6
        if y >= 0:
            pixel.put(steam, 9 + (y + k) % 2 * 2, y, WALK[4])
    return f.done([*legs, low, *wheels, top, pot, *cups, steam], (18, 30, 13, 1.8))


# Green things, and places to sit -------------------------------------------------------------------

def bench() -> np.ndarray:
    f = Thing(2, 2)
    img = f.blank()
    pixel.rect(img, 2, 12, 28, 3, WOOD[3])
    pixel.rect(img, 2, 12, 28, 1, WOOD[4])
    pixel.rect(img, 2, 18, 28, 5, WOOD[2])
    pixel.rect(img, 2, 18, 28, 1, WOOD[4])
    pixel.rect(img, 2, 22, 28, 1, WOOD[1])
    for x in (11, 20):
        pixel.rect(img, x, 12, 1, 11, WOOD[1])
    legs = [f.rod(x, 14, 29, "crown_brass", 2) for x in (3, 27)]
    return f.done([*legs, f.layer(img)], (18, 30, 13, 1.6))


def tub(kind: str) -> np.ndarray:
    """Something green in a white tub with a brass hoop."""
    f = Thing(2, 3)
    pot = f.blank()
    pixel.paint(pot, pixel.poly(f.w, f.h, [(8, 33), (24, 33), (22, 46), (10, 46)]), WALK[2])
    pixel.paint(pot, pixel.poly(f.w, f.h, [(8, 33), (13, 33), (13, 46), (10, 46)]), WALK[3])
    pixel.rect(pot, 9, 38, 14, 2, BRASS[2])
    pixel.rect(pot, 7, 32, 18, 2, WALK[4])
    if kind == "flowers":
        green = [f.creeper([(16, 24, 8), (10, 29, 6), (22, 29, 6), (16, 17, 5)], 4)]
    elif kind == "lemon":
        crown = [(16, 13, 10), (10, 18, 6), (23, 17, 6)]
        green = [f.rod(15, 22, 33, "wood"), f.creeper(crown, 9, "signal")]
    else:
        leaves = f.blank()
        for k in range(7):
            a = (-165 + k * 25) * RAD
            for d in range(15):
                x, y = 16 + d * float(steady.cos(a)), 24 + d * float(steady.sin(a)) * 1.15 + d * d / 24
                pixel.rect(leaves, int(x), int(y), 2, 2, LEAF[3] if k < 4 else LEAF[2])
                pixel.put(leaves, int(x), int(y) + 2, LEAF[1])
        green = [f.rod(15, 25, 33, "wood"), f.layer(leaves)]
    return f.done([f.layer(pot), *green], (20, 45, 11, 2))


def bed_flowers() -> np.ndarray:
    """What grows in the bed in front of the study: nobody planted it, and nobody dares to pull it out."""
    f = Thing(2, 2)
    low = f.creeper([(8, 21, 5), (16, 18, 6), (24, 21, 5), (13, 25, 4), (21, 26, 4)], 11)
    stems = []
    for x, y, ramp in ((9, 9, "royal_blue"), (16, 5, "ribbon_pink"), (23, 10, "royal_blue"), (20, 14, "ribbon_pink"), (12, 14, "coral_gold")):
        r = RAMP[ramp]
        stems.append(f.grid(".3.\n323\n.2.\n.g.\n.g.", {"3": r[3], "2": r[2], "g": LEAF[1]}, x - 1, y))
    return f.done([low, *stems])


def banner(frame: int) -> np.ndarray:
    """The hourglass in its ring on teal and violet cloth, between two brass posts."""
    f = Thing(2, 4)
    cloth = f.blank()
    for y in range(9, 45):
        sway = (0, 1, 0, -1)[(frame + y // 9) % 4]
        half = 8 if y < 38 else 8 - (y - 38)
        if half > 0:
            pixel.rect(cloth, 16 - half + sway, y, half * 2, 1, PLUM[2])
            pixel.rect(cloth, 16 - half + sway, y, 2, 1, TEAL[2])
            pixel.rect(cloth, 16 + half - 2 + sway, y, 2, 1, TEAL[1])
            if (y // 9 + frame) % 4 == 2:
                pixel.rect(cloth, 16 - half + 2 + sway, y, half * 2 - 4, 1, blend(PLUM[2], PLUM[1], 0.5))
    pixel.grid(cloth, 11, 18, "..33333..\n.3.....3.\n3.wwwww.3\n3..www..3\n3...w...3\n3..w.w..3\n3.wwwww.3\n.3.....3.\n..33333..", {"3": BRASS[3], "w": CREAM[3]})
    post = f.rod(15, 2, 62, "crown_brass")
    bar = f.blank()
    pixel.rect(bar, 6, 7, 20, 2, BRASS[2])
    pixel.rect(bar, 6, 7, 20, 1, BRASS[4])
    return f.done([f.slab(11, 58, 10, 2, "white_walk", 3), post, f.layer(cloth), f.layer(bar)], (20, 62, 7, 1.6))


def rail(kind: str) -> np.ndarray:
    """A white balustrade with a brass top, for the south side of a walk. It lies on the row of water below the
    walk, so that it hides no more than the shoes. On `chalk` a proof runs along it and off its end."""
    f = Thing(3, 2)
    img = f.blank()
    gap = blend(WALK[1], WALK[0], 0.75)
    pixel.rect(img, 0, 9, 48, 19, gap)
    pixel.rect(img, 0, 13, 48, 1, WALK[0])
    for x in range(1, 48, 8):
        pixel.grid(img, x, 14, "33332\n.332.\n.321.\n33221\n33221\n33221\n.321.\n.321.\n33221", {"3": WALK[4], "2": WALK[2], "1": WALK[1]})
    pixel.rect(img, 0, 7, 48, 1, WALK[0])
    pixel.rect(img, 0, 8, 48, 1, BRASS[4])
    pixel.rect(img, 0, 9, 48, 1, BRASS[2])
    pixel.rect(img, 0, 10, 48, 4, WALK[4])
    pixel.rect(img, 0, 13, 48, 1, WALK[1])
    pixel.rect(img, 0, 23, 48, 1, WALK[4])
    pixel.rect(img, 0, 24, 48, 3, WALK[2])
    pixel.rect(img, 0, 27, 48, 1, WALK[0])
    dark = blend(SEA[1], SEA[0], 0.45)
    pixel.rect(img, 0, 28, 48, 2, dark)
    pixel.paint(img, (f.yy == 30) & ((f.xx * 3) % 7 < 4), dark)
    for x in (0, 47):
        pixel.rect(img, x, 8, 1, 20, WALK[0])
    if kind == "chalk":
        for i in range(8):
            pixel.grid(img, 2 + i * 6, 10, ("1.1\n.1.\n1.1", "111\n...\n111", "11.\n.1.\n.11", ".1.\n111\n.1.")[i % 4], {"1": CHALK[1]})
    return img


def gate() -> np.ndarray:
    """What closes the way to the Causeway at night, seen from its end: five white posts and a brass chain."""
    f = Thing(1, 5)
    layers = []
    for k in range(5):
        y = 3 + k * 16
        layers += [f.rod(6, y + 2, y + 12, "white_walk", 4), f.grid(".33.\n3221\n.11.", {"3": BRASS[4], "2": BRASS[2], "1": BRASS[1]}, 6, y - 1)]
        if k < 4:
            for dx, dy in ((0, 6), (-1, 8), (-1, 10), (0, 12)):
                layers.append(f.grid("3\n1", {"3": BRASS[3], "1": BRASS[1]}, 8 + dx, y + dy))
    return f.done(layers)


def coral(variant: int) -> np.ndarray:
    f = Thing(1, 1)
    ramp = ("coral_pink", "coral_gold", "plum")[variant]
    r = RAMP[ramp]
    art = ("..3..3...3..\n..32.32.32..\n3..3232.3..3\n32.322.32.32\n.3223223223.\n..32222221..\n...222211...", "....3333....\n..33232332..\n.3232232321.\n.2322322211.\n..22222111..",
           ".3..3...3...\n.32.3.3.32..\n..3232323...\n...32322..3.\n.3..322..32.\n..3232.321..\n....2221....")[variant]
    img = f.grid(art, {"3": r[3], "2": r[2], "1": r[1]}, 2, 6, line=False)
    out = f.blank()
    pixel.over(out, img)
    tint = out[..., 3] > 0  # it stands under a hand of water
    out[tint, :3] = (out[tint, :3] * 0.72 + np.array(pixel.rgb(RAMP["lagoon"][2])) * 0.28 + 0.5).astype(np.uint8)
    return out
