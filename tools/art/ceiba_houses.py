"""The houses of High Ceiba: stone below, wood above, cloth awnings dyed with orchid and moss, shingles
that have turned silver. Nothing is new, nothing is dirty."""

from __future__ import annotations

import numpy as np

import palette
import pixel
import steady
from ceiba_tree import foliage
from houses import LINE, RAMP, blend
from tiles import T
from townhouses import LAMP_OFF, Town

STONE, SLAB, WOOD, MOSS, LEAF, FERN, ROPE, ORCHID, AMBER, CLAY, IRON = (RAMP[n] for n in (
    "temple_stone", "village_slab", "village_wood", "mossy", "ceiba_leaf", "fern", "woven", "orchid", "amber_glow", "hearth", "iron"))
SHINGLE = RAMP["village_shingle"]
SHADOW = "#2a2530"
LINE.setdefault(pixel.rgb(SHADOW), SHADOW)


class Home(Town):
    """A house on a terrace, seen from the front and a little above."""

    def stone(self, x: int, y: int, w: int, h: int, seed: int = 0, cap: bool = True, shade: int = 0) -> np.ndarray:
        """Fitted stones in rows of six, paler toward the light, moss where the wall meets the ground."""
        img = self.blank()
        m = self.box(x, y, w, h)
        row = (self.yy - y) // 6
        at = self.xx - x + row % 2 * 5 + (row % 3) * 2
        v, u = (self.yy - y) % 6, at % 11
        key = (row * 7 + at // 11 * 5 + seed) % 9
        pixel.paint(img, m, STONE[3])
        pixel.paint(img, m & (key < 2), blend(STONE[3], STONE[4], 0.4))
        pixel.paint(img, m & ((key == 5) | (key == 7)), blend(STONE[3], STONE[2], 0.5))
        pixel.paint(img, m & (v == 0) & (u < 10), blend(STONE[3], STONE[4], 0.65))
        pixel.paint(img, m & ((v == 5) | (u == 10)), blend(STONE[2], STONE[1], 0.35))
        right = m & (self.xx >= x + w - 4)
        pixel.paint(img, right & (v < 5), STONE[2])
        for k in range(shade):
            pixel.paint(img, m & (self.yy == y + k), blend(STONE[1], STONE[2], 0.5 if k < shade - 1 else 0.9))
        damp = m & (self.yy > y + h - 2 - ((self.xx * 5 + seed) % 13) // 4)
        pixel.paint(img, damp & ((self.xx * 7 + seed) % 11 < 5), MOSS[1])
        pixel.paint(img, damp & ((self.xx * 7 + seed) % 11 < 3) & (self.yy < y + h - 1), MOSS[2])
        if cap:
            pixel.rect(img, x - 1, y, w + 2, 2, SLAB[3])
            pixel.rect(img, x - 1, y, w + 2, 1, SLAB[4])
            pixel.rect(img, x - 1, y + 2, w + 2, 1, STONE[1])
        return self.layer(img)

    def beams(self, x: int, y: int, w: int, h: int, posts: tuple[int, ...] = (), shade: int = 4) -> np.ndarray:
        """Wood above the stone: upright boards between posts, a floor beam below with its joists showing."""
        boards = self.planks([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], "village_wood", shade)
        img = self.blank()
        for px in (x, *(x + p for p in posts), x + w - 3):
            pixel.rect(img, px, y, 3, h, WOOD[3])
            pixel.rect(img, px + 2, y, 1, h, WOOD[1])
            pixel.rect(img, px, y, 3, 2, WOOD[1])
        low = y + h - 3
        pixel.rect(img, x - 2, low, w + 4, 3, WOOD[2])
        pixel.rect(img, x - 2, low, w + 4, 1, WOOD[4])
        pixel.rect(img, x - 2, low + 2, w + 4, 1, WOOD[1])
        joists = self.blank()
        for px in range(x + 3, x + w - 4, 9):
            pixel.rect(joists, px, y + h, 3, 2, WOOD[2])
            pixel.rect(joists, px + 2, y + h, 1, 2, WOOD[1])
        return self.merge([self.layer(joists), boards, self.layer(img)])

    def shingles(self, x0: int, x1: int, top: int, eave: int, hip: int = 7, moss: int = 0, ridge: bool = True) -> np.ndarray:
        """A roof of old wooden shingles that comes toward us. `moss` moves its green patches."""
        mask = pixel.poly(self.w, self.h, [(x0 + hip, top), (x1 - hip, top), (x1, eave), (x0, eave)])
        down = eave - 1 - self.yy
        row = down // 4
        u, v = (self.xx + row % 2 * 3 + row % 3) % 6, 3 - down % 4
        number = (self.xx + row % 2 * 3 + row % 3) // 6
        key = (number * 7 + row * 5) % 13
        img = self.blank()
        pixel.paint(img, mask, SHINGLE[2])
        pixel.paint(img, mask & (key < 3), blend(SHINGLE[2], SHINGLE[3], 0.6))
        pixel.paint(img, mask & (key == 6), blend(SHINGLE[2], SHINGLE[1], 0.4))
        pixel.paint(img, mask & (v == 0), SHINGLE[3])
        pixel.paint(img, mask & (v == 3), SHINGLE[1])
        pixel.paint(img, mask & (u == 5) & (v < 3), blend(SHINGLE[2], SHINGLE[1], 0.65))
        for k in range(3):
            cx, cy = x0 + hip + (moss * 13 + k * 29) % max(x1 - x0 - 2 * hip, 1), top + 4 + (k * 11 + moss * 5) % max(eave - top - 6, 1)
            patch = mask & (((self.xx - cx) / 7.0) ** 2 + ((self.yy - cy) / 3.4) ** 2 < 1 - ((self.xx * 5 + self.yy * 3) % 7) * 0.07)
            pixel.paint(img, patch, MOSS[1])
            pixel.paint(img, patch & (v < 2) & (self.xx % 3 > 0), MOSS[2])
        if ridge:
            pixel.paint(img, mask & (self.yy < top + 3), SHINGLE[3])
            pixel.paint(img, mask & (self.yy < top + 1), SHINGLE[4])
            pixel.paint(img, mask & (self.yy == top + 2), SHINGLE[1])
            pixel.paint(img, mask & (self.yy < top + 2) & (self.xx % 9 == 4), SHINGLE[1])
        board = self.blank()
        pixel.rect(board, x0 + 2, eave, x1 - x0 - 4, 2, WOOD[2])
        pixel.rect(board, x0 + 2, eave + 1, x1 - x0 - 4, 1, WOOD[1])
        return self.merge([self.layer(board), self.layer(img)])

    def cloth(self, x: int, y: int, w: int, h: int, ramp: str, spread: int = 3, trim: str = "village_slab") -> np.ndarray:
        """An awning: one dyed cloth with two pale stripes along its lower edge, tied to poles at its corners.
        It hangs in soft folds, so its edge is a row of shallow bows."""
        c, t, img = RAMP[ramp], RAMP[trim], self.blank()
        for j in range(h + 4):
            grow = spread * min(j, h) // max(h, 1)
            for px in range(x - grow, x + w + grow):
                u = (px - x + grow) / (w + 2 * grow)
                fold = u * max(2, round(w / 14))
                bow = 3.2 * (1 - (2 * (fold % 1) - 1) ** 2)
                end = h + bow
                if j > end:
                    continue
                tone = c[2]
                if fold % 1 < 0.22:
                    tone = c[3]
                elif fold % 1 > 0.8:
                    tone = blend(c[2], c[1], 0.55)
                if j < 2:
                    tone = c[3]
                if end - 5 < j <= end - 3:
                    tone = t[3] if fold % 1 < 0.7 else t[2]
                if j > end - 1:
                    tone = c[1]
                pixel.put(img, px, y + j, tone)
        return self.layer(img)

    def pole(self, x: int, y: int, foot: int) -> np.ndarray:
        img = self.blank()
        pixel.rect(img, x, y, 2, foot - y, WOOD[3])
        pixel.rect(img, x + 1, y, 1, foot - y, WOOD[1])
        pixel.rect(img, x - 1, y - 1, 4, 2, ROPE[3])
        return self.layer(img)

    def way_in(self, x: int, y: int, w: int = 14, leaf: str = "village_wood", open: bool = False) -> np.ndarray:
        """A door in a frame of three long stones. A string with knots hangs from its post."""
        r, img = RAMP[leaf], self.blank()
        h = self.h - y
        pixel.rect(img, x - 3, y - 4, w + 6, 4, SLAB[3])
        pixel.rect(img, x - 3, y - 4, w + 6, 1, SLAB[4])
        pixel.rect(img, x - 3, y - 1, w + 6, 1, SLAB[1])
        for px in (x - 3, x + w):
            pixel.rect(img, px, y, 3, h, SLAB[3])
            pixel.rect(img, px + 2, y, 1, h, SLAB[1])
        if open:
            pixel.rect(img, x, y, w, h, "#4a2c30")
            pixel.rect(img, x + 3, y + 5, w - 5, h - 5, "#7d4a34")
            pixel.rect(img, x, y + h - 6, w, 6, blend(AMBER[1], CLAY[2], 0.4))
            pixel.rect(img, x + 3, y + h - 3, w - 5, 3, AMBER[3])
            pixel.rect(img, x, y, 4, h, r[2])
            pixel.rect(img, x, y, 1, h, r[3])
            pixel.rect(img, x + 3, y, 1, h, r[0])
        else:
            pixel.rect(img, x, y, w, h, r[2])
            for px in range(x, x + w, 4):
                pixel.rect(img, px, y, 1, h, r[3])
                pixel.rect(img, px + 3, y, 1, h, r[1])
            for k in (4, h - 6):
                pixel.rect(img, x, y + k, w, 2, r[1])
                pixel.rect(img, x, y + k, w, 1, r[3])
            pixel.rect(img, x + w - 4, y + h // 2, 2, 2, IRON[3])
        pixel.rect(img, x, y, w, 1, r[0])
        return self.layer(img)

    def knots(self, x: int, y: int, colors: tuple[str, ...], long_: int = 10) -> np.ndarray:
        """A string with knots: who has what, for those who can read it."""
        img = self.blank()
        for k in range(long_):
            pixel.put(img, x, y + k, ROPE[3] if k % 2 else ROPE[4])
        for i, ramp in enumerate(colors):
            pixel.rect(img, x - 1, y + 2 + i * 3, 3, 2, RAMP[ramp][2])
            pixel.put(img, x - 1, y + 2 + i * 3, RAMP[ramp][3])
        return self.layer(img)

    def opening(self, x: int, y: int, w: int = 9, h: int = 11, curtain: str = "", shutters: str = "", box: str = "") -> np.ndarray:
        return self.sash(x, y, w, h, shutters, False, box, False, curtain, "", "village_slab")

    def lamp_at(self, x: int, y: int) -> np.ndarray:
        """A clay lamp on a hook, not lit by day."""
        return self.grid("..kk..\n.k32k.\nkyYYyk\nkyWYyk\nkyYYyk\n.k21k.\n..kk..", {"k": CLAY[0], "3": CLAY[2], "2": CLAY[1], "1": blend(CLAY[1], CLAY[0], 0.5), "y": LAMP_OFF[0], "Y": LAMP_OFF[1], "W": LAMP_OFF[2]}, x, y)

    def jar(self, x: int, y: int, ramp: str = "hearth", big: bool = False) -> np.ndarray:
        r = RAMP[ramp]
        rows = "..333..\n..212..\n.33221.\n3332211\n3322211\n3322211\n.32211.\n..211.." if big else ".33.\n.21.\n3321\n3321\n3221\n.21."
        return self.grid(rows, {"1": r[1], "2": r[2], "3": r[3]}, x, y)

    def potted(self, x: int, y: int, flower: str = "orchid") -> np.ndarray:
        return self.grid("..F...f..\n.FfF.fFf.\n..g.g.g..\n.gGggGgg.\n..gGgGg..\n.TTTTTTT.\n..TtttD..\n..TttDD..\n...ttD...", {
            "F": RAMP[flower][3], "f": RAMP[flower][2], "g": FERN[1], "G": FERN[2], "T": CLAY[3], "t": CLAY[2], "D": CLAY[1]}, x, y)


# Homes -----------------------------------------------------------------------------------------------------

def house_orchid(night: bool = False) -> np.ndarray:
    """Two floors, a purple awning, and a window seat for whoever has views on the street."""
    f = Home(5, 5)
    return f.done([
        f.stone(6, 50, 68, 30, 2, shade=3), f.beams(5, 27, 70, 24, (33,)), f.shingles(0, 80, 3, 27, 8, 1),
        f.opening(15, 31, 10, 13, "orchid", box="orchid"), f.opening(54, 31, 10, 13, "orchid", box="orchid"),
        f.way_in(17, 60), f.knots(11, 60, ("orchid", "mossy", "amber_glow")), f.opening(51, 57, 12, 12, "mossy"),
        f.pole(41, 60, 80), f.pole(74, 60, 80), f.cloth(43, 49, 31, 9, "orchid", 3), f.jar(66, 71), f.potted(41, 70), f.lamp_at(34, 58)], (42, 78.6, 40, 1.8))


def house_moss(night: bool = False) -> np.ndarray:
    """Wide and low, with a workbench under a green awning. Whoever sits there mends baskets."""
    f = Home(6, 5)
    bench = f.blank()
    pixel.rect(bench, 14, 68, 40, 3, WOOD[3])
    pixel.rect(bench, 14, 68, 40, 1, WOOD[4])
    pixel.rect(bench, 14, 70, 40, 1, WOOD[1])
    for x in (17, 49):
        pixel.rect(bench, x, 71, 3, 9, WOOD[2])
        pixel.rect(bench, x + 2, 71, 1, 9, WOOD[1])
    basket = "3.3.3.3.\n23232323\n32323231\n23232321\n.232321."
    ink = {"1": ROPE[1], "2": ROPE[2], "3": ROPE[3]}
    return f.done([
        f.stone(5, 48, 86, 32, 5, shade=3), f.beams(4, 29, 88, 20, (28, 57)), f.shingles(0, 96, 4, 29, 9, 3),
        f.opening(16, 33, 9, 11, shutters="mossy"), f.opening(43, 33, 9, 11, shutters="mossy"), f.opening(72, 33, 9, 11, shutters="mossy"),
        f.opening(20, 56, 10, 10), f.layer(bench), f.grid(basket, ink, 19, 63), f.grid(basket, ink, 34, 63), f.grid("33.\n.32\n.21", ink, 45, 65),
        f.way_in(67, 59, 15), f.knots(62, 60, ("cable_cyan", "orchid")), f.lamp_at(85, 60),
        f.pole(7, 58, 80), f.pole(57, 58, 80), f.cloth(9, 48, 48, 9, "mossy", 3), f.jar(57, 72, big=True)], (50, 78.6, 48, 1.8))


def house_tall(night: bool = False) -> np.ndarray:
    """Narrow, three floors for three sisters, each with her own balcony and her own cloth on the rail."""
    f = Home(4, 6)
    rail = f.blank()
    for y, w in ((45, 40), (67, 40)):
        pixel.rect(rail, 12, y, w, 1, WOOD[4])
        pixel.rect(rail, 12, y + 7, w, 2, WOOD[2])
        pixel.rect(rail, 12, y + 8, w, 1, WOOD[1])
        for x in range(12, 12 + w, 5):
            pixel.rect(rail, x, y + 1, 1, 6, WOOD[3])
    rugs = f.blank()
    for x, y, w, h, ramp in ((17, 45, 10, 9, "orchid"), (36, 67, 9, 10, "mossy")):
        r = RAMP[ramp]
        pixel.rect(rugs, x, y, w, h, r[2])
        pixel.rect(rugs, x, y, 2, h, r[3])
        pixel.rect(rugs, x + w - 1, y, 1, h, r[1])
        pixel.rect(rugs, x, y + h - 3, w, 1, SLAB[4])
        pixel.rect(rugs, x, y + h - 1, w, 1, r[1])
    return f.done([
        f.stone(9, 74, 46, 22, 1, shade=4), f.beams(8, 28, 48, 24, (22,)), f.beams(8, 52, 48, 23, (22,), 6), f.shingles(2, 62, 4, 28, 8, 2),
        f.opening(16, 33, 9, 11), f.opening(38, 33, 9, 11, "orchid"), f.opening(16, 56, 9, 11, "mossy"), f.opening(38, 56, 9, 11),
        f.layer(rail), f.layer(rugs), f.way_in(24, 80, 13), f.knots(19, 81, ("mossy", "amber_glow")), f.lamp_at(45, 79), f.jar(49, 88, big=True), f.potted(8, 86)],
        (34, 94.6, 30, 1.8))


def house_round(night: bool = False) -> np.ndarray:
    """An old water tower that somebody moved into when it ran dry, and will not hear a word against."""
    f = Home(4, 5)
    img = f.blank()
    half = 27
    side = (f.xx + 0.5 - 32) / half
    drum = (np.abs(side) < 1) & (f.yy >= 34) & (f.yy < 80)
    curve = np.round((1 - np.clip(np.abs(side), 0, 1) ** 2) ** 0.5 * 3).astype(int)
    row, v = (f.yy - curve) // 6, (f.yy - curve) % 6
    u = (np.round(np.degrees(steady.arcsin(np.clip(side, -1, 1)))).astype(int) + 90 + row % 2 * 12) % 24
    pixel.paint(img, drum, STONE[3])
    pixel.paint(img, drum & (side < -0.35) & (side > -0.8), blend(STONE[3], STONE[4], 0.45))
    pixel.paint(img, drum & (side > 0.3), blend(STONE[3], STONE[2], 0.6))
    pixel.paint(img, drum & (side > 0.68), STONE[2])
    pixel.paint(img, drum & ((v == 5) | (u < 2)), blend(STONE[2], STONE[1], 0.35))
    pixel.paint(img, drum & (side > 0.3) & ((v == 5) | (u < 2)), STONE[1])
    pixel.paint(img, drum & (f.yy < 39 + curve), blend(STONE[1], STONE[2], 0.6))
    pixel.paint(img, drum & (f.yy > 76) & ((f.xx * 7) % 11 < 5), MOSS[1])
    cone = f.blank()
    rise = np.clip((f.yy - 2) / 34.0, 0, 1)
    wide = np.where(f.yy < 38, 2 + 30 * rise, 0)
    roof = (np.abs(f.xx + 0.5 - 32) < wide) & (f.yy >= 2) & (f.yy < 35 + curve)
    r, k = (f.yy - curve) // 4, (f.yy - curve) % 4
    at = np.round((f.xx + 0.5 - 32) / np.maximum(wide, 1) * 12).astype(int)
    pixel.paint(cone, roof, SHINGLE[2])
    pixel.paint(cone, roof & (at < -2), blend(SHINGLE[2], SHINGLE[3], 0.6))
    pixel.paint(cone, roof & (at > 5), blend(SHINGLE[2], SHINGLE[1], 0.55))
    pixel.paint(cone, roof & (k == 0) & (at < 6), SHINGLE[3])
    pixel.paint(cone, roof & (k == 3), SHINGLE[1])
    pixel.paint(cone, roof & ((at + r) % 4 == 0) & (k < 3) & (r % 2 == 0), blend(SHINGLE[2], SHINGLE[1], 0.7))
    pixel.paint(cone, roof & (((f.xx - 42) / 8.0) ** 2 + ((f.yy - 25) / 4.0) ** 2 < 1 - (f.xx * 5 % 7) * 0.06), MOSS[1])
    pixel.paint(cone, roof & (((f.xx - 41) / 6.0) ** 2 + ((f.yy - 24) / 3.0) ** 2 < 1 - (f.xx * 5 % 7) * 0.09) & (k < 2), MOSS[2])
    return f.done([
        f.layer(img), f.layer(cone), f.limb([(32, 5), (32, 0)], [2, 2], "village_wood"), f.opening(13, 45, 9, 11, "mossy", box="orchid"), f.way_in(29, 60, 13), f.knots(26, 61, ("orchid", "hearth")),
        f.pole(24, 60, 80), f.pole(49, 60, 80), f.cloth(27, 48, 21, 9, "mossy", 3), f.jar(50, 72, big=True), f.potted(4, 70)], (34, 78.6, 30, 1.8))


def house_garden(night: bool = False) -> np.ndarray:
    """A flat roof with a garden on it. By now the house is mainly there to carry the garden."""
    f = Home(6, 5)
    green = f.blank()
    foliage(green, [(10, 23, 11), (30, 19, 14), (50, 25, 9), (66, 20, 13), (84, 22, 12)], 31, ["#1d4a37", "#2f6f3e", "#5fae4e", "#8fcf63", "#cdea8c"])
    for x, y in ((14, 18), (31, 12), (62, 15), (72, 21), (38, 23), (88, 18), (24, 22)):
        pixel.rect(green, x, y, 2, 2, ORCHID[2])
        pixel.put(green, x, y, ORCHID[4])
    tub = f.blank()
    pixel.rect(tub, 2, 31, 92, 6, WOOD[2])
    pixel.rect(tub, 2, 31, 92, 1, WOOD[4])
    pixel.rect(tub, 2, 36, 92, 1, WOOD[1])
    for x in range(10, 92, 14):
        pixel.rect(tub, x, 32, 1, 5, WOOD[1])
    hang = f.blank()
    for x, h in ((5, 9), (6, 12), (7, 7), (24, 6), (25, 9), (46, 8), (47, 12), (48, 6), (70, 7), (71, 10), (90, 13), (91, 9)):
        for k in range(h):
            pixel.put(hang, x, 33 + k, LEAF[2] if k % 3 else LEAF[3])
    return f.done([
        f.stone(5, 52, 86, 28, 8, shade=3), f.beams(4, 36, 88, 17, (30, 58), 3), f.layer(green), f.layer(tub), f.layer(hang),
        f.opening(14, 40, 9, 9), f.opening(43, 40, 9, 9), f.opening(73, 40, 9, 9), f.way_in(40, 60, 15), f.knots(35, 61, ("amber_glow", "orchid", "cable_cyan")),
        f.opening(13, 60, 12, 10, "orchid"), f.opening(70, 60, 12, 10, "orchid"), f.pole(32, 61, 80), f.pole(62, 61, 80), f.cloth(34, 50, 27, 9, "orchid", 3), f.lamp_at(63, 62)], (50, 78.6, 48, 1.8))


WAVES = """
..11......11......11......11....
.1..1....1..1....1..1....1..1...
1....1..1....1..1....1..1....1..
......11......11......11......11
"""


def keepers_hall(night: bool = False) -> np.ndarray:
    """Long, dignified and plain. One leaf of the door stands open. On the other hangs the cleaning rota, which
    is the most read piece of writing in the village."""
    f = Home(11, 6)
    band = f.blank()  # a carved wave runs along the whole front, the only ornament
    pixel.rect(band, 7, 55, 162, 7, SLAB[3])
    pixel.rect(band, 7, 55, 162, 1, SLAB[4])
    pixel.rect(band, 7, 61, 162, 1, STONE[1])
    for x in range(8, 168, 32):
        pixel.grid(band, x, 57, WAVES, {"1": STONE[1]})
    layers = [f.stone(7, 60, 162, 36, 4, cap=False), f.beams(6, 34, 164, 22, (30, 62, 99, 131)), f.shingles(0, 176, 3, 34, 11, 4), f.layer(band)]
    for x in (16, 47, 78, 88, 120, 151):
        layers.append(f.opening(x, 38, 9, 12))
    for x in (17, 43, 121, 147):
        layers.append(f.opening(x, 68, 12, 13, shutters="village_wood"))
    door = f.blank()
    x, y, w = 74, 66, 28
    pixel.rect(door, x - 5, y - 5, w + 10, 5, SLAB[3])
    pixel.rect(door, x - 5, y - 5, w + 10, 1, SLAB[4])
    pixel.rect(door, x - 5, y - 1, w + 10, 1, SLAB[1])
    for px in (x - 5, x + w):
        pixel.rect(door, px, y, 5, 30, SLAB[3])
        pixel.rect(door, px, y, 1, 30, SLAB[4])
        pixel.rect(door, px + 4, y, 1, 30, SLAB[1])
    pixel.rect(door, x, y, 14, 30, "#4a2c30")
    pixel.rect(door, x + 5, y + 6, 9, 24, "#7d4a34")
    pixel.rect(door, x, y + 23, 14, 7, blend(AMBER[1], CLAY[2], 0.4))
    pixel.rect(door, x + 5, y + 26, 9, 4, AMBER[3])
    for px, pw in ((x, 4), (x + 14, 14)):
        pixel.rect(door, px, y, pw, 30, WOOD[2])
        for k in range(px, px + pw, 4):
            pixel.rect(door, k, y, 1, 30, WOOD[3])
            pixel.rect(door, k + 3, y, 1, 30, WOOD[1])
    pixel.rect(door, x + 13, y, 1, 30, WOOD[0])
    pixel.rect(door, x, y, w, 1, WOOD[0])
    pixel.rect(door, x + 14, y + 25, 14, 2, WOOD[1])
    paper = f.blank()  # the rota: seven rows, somebody's name in each, and one very large tick
    pixel.rect(paper, x + 16, y + 5, 10, 14, "#fffaf0")
    pixel.rect(paper, x + 25, y + 6, 1, 13, SLAB[2])
    pixel.rect(paper, x + 16, y + 6, 9, 2, ORCHID[2])
    for k in range(4):
        pixel.rect(paper, x + 17, y + 10 + k * 2, (3, 5, 4, 3)[k], 1, STONE[0])
        pixel.put(paper, x + 23, y + 10 + k * 2, (FERN[2], FERN[2], CLAY[2], FERN[2])[k])
    pixel.put(paper, x + 20, y + 5, CLAY[2])
    lamps = [f.lamp_at(62, 68), f.lamp_at(108, 68)]
    ridge = [f.limb([(26, 2), (26, 0)], [3, 3], "village_wood"), f.limb([(150, 2), (150, 0)], [3, 3], "village_wood")]
    return f.done(layers + [f.layer(door), f.layer(paper), f.knots(71, 74, ("orchid", "mossy", "cable_cyan"), 13), f.step(66, 44)] + lamps + ridge, (90, 94.6, 87, 1.8))


# The basket lift -------------------------------------------------------------------------------------------------

def lift_house(night: bool = False) -> np.ndarray:
    """Tomasa's place: a weaver's room under two awnings, and beside it the timber frame that carries the great
    wheel of the lift and an arm that reaches out over the cloud. The wheel is an object of its own, and so is
    the basket, which hangs from the hook."""
    f = Home(11, 7)
    left = [
        f.stone(3, 78, 62, 34, 6, shade=3), f.beams(2, 54, 64, 25, (30,)), f.shingles(0, 70, 30, 54, 8, 5),
        f.opening(12, 59, 10, 12, "mossy", box="orchid"), f.opening(42, 59, 10, 12, "orchid", box="orchid"), f.way_in(12, 90, 14, open=False), f.knots(7, 92, ("orchid", "amber_glow", "mossy", "cable_cyan"), 14),
        f.opening(43, 88, 12, 11), f.pole(33, 90, 112), f.pole(62, 90, 112), f.cloth(35, 78, 27, 9, "mossy", 3)]
    frame = [
        f.limb([(78, 112), (100, 40)], [7, 6], "village_wood"), f.limb([(136, 112), (108, 40)], [7, 6], "village_wood"),
        f.limb([(84, 94), (130, 94)], [5, 5], "village_wood"), f.limb([(68, 58), (96, 60)], [5, 5], "village_wood"),
        f.limb([(128, 84), (160, 50)], [4, 4], "village_wood"), f.limb([(96, 44), (174, 44)], [6, 5], "village_wood")]
    iron = f.blank()
    for x, y, r in ((104, 44, 5.5), (168, 45, 5.5)):
        pixel.paint(iron, pixel.disc(f.w, f.h, x, y, r), IRON[2])
        pixel.paint(iron, pixel.disc(f.w, f.h, x - 1, y - 1, r - 2), IRON[3])
        pixel.paint(iron, pixel.disc(f.w, f.h, x, y, 1.4), IRON[0])
    for y in range(50, 80):
        for x in (168, 169):
            pixel.put(iron, x, y, ROPE[3] if (y + x) % 3 else ROPE[1])
    pixel.grid(iron, 165, 80, "..22..\n..22..\n....22\n22..22\n.2222.", {"2": IRON[2]})
    foot = f.blank()
    for x in (70, 128):
        pixel.rect(foot, x, 105, 16, 7, STONE[3])
        pixel.rect(foot, x, 105, 16, 1, SLAB[4])
        pixel.rect(foot, x, 111, 16, 1, STONE[1])
        pixel.rect(foot, x + 7, 106, 1, 5, STONE[1])
        pixel.rect(foot, x, 110, 5, 1, MOSS[1])
    lash = f.blank()
    for x, y in ((86, 92), (125, 92), (101, 41)):
        pixel.rect(lash, x, y, 5, 5, ROPE[2])
        for k in range(0, 5, 2):
            pixel.rect(lash, x, y + k, 5, 1, ROPE[3])
    return f.done(left + frame + [f.layer(foot), f.layer(lash), f.layer(iron)], (74, 110.6, 68, 1.8))


def great_wheel(frame: int, turning: bool) -> np.ndarray:
    """The wheel of the lift: as tall as three people, eight spokes, a rope groove, and one spoke painted
    orchid so that Tomasa can count. Three frames turn it by one spoke."""
    f = Home(5, 5)
    img = f.blank()
    cx = cy = 40.0
    dx, dy = f.xx + 0.5 - cx, f.yy + 0.5 - cy
    far = np.hypot(dx, dy)
    turn = frame * 15.0 if turning else 7.0
    angle = np.degrees(steady.arctan2(dy, dx)) - turn
    step = (angle % 45) - 22.5
    off = np.abs(steady.sin(np.radians(22.5 - np.abs(step))) * far)
    spoke = (off < 2.1) & (far < 33) & (far > 5)
    pixel.paint(img, spoke, WOOD[2])
    pixel.paint(img, spoke & (off > 1.2), WOOD[1])
    pixel.paint(img, spoke & (off < 0.8), WOOD[3])
    hoop = (far < 24) & (far > 21)
    pixel.paint(img, hoop, WOOD[2])
    pixel.paint(img, hoop & (far > 23), WOOD[1])
    rim = (far < 38.5) & (far > 31.5)
    pixel.paint(img, rim, WOOD[2])
    pixel.paint(img, rim & (far < 33), WOOD[1])
    pixel.paint(img, rim & (far > 37), WOOD[1])
    pixel.paint(img, rim & (far > 33) & (far < 34.2) & (dx + dy < 0), WOOD[4])
    groove = rim & (far > 34.4) & (far < 36.6)
    pixel.paint(img, groove, ROPE[2])
    pixel.paint(img, groove & (np.round(angle).astype(int) % 6 < 3), ROPE[3])
    pixel.paint(img, rim & (np.abs(step) < 1.2) & ~groove, WOOD[0])
    pixel.paint(img, far < 7, WOOD[1])
    pixel.paint(img, far < 6, IRON[2])
    pixel.paint(img, (far < 6) & (dx + dy < -2), IRON[3])
    pixel.paint(img, far < 2, IRON[0])
    return pixel.outline(img, LINE)


def loom() -> np.ndarray:
    """An upright loom that stands in the sun: the cloth on it shows a sea of cloud and, so far, half a tree."""
    f = Home(3, 3)
    frame = [f.limb([(6, 47), (6, 5)], [4, 4], "village_wood"), f.limb([(41, 47), (41, 5)], [4, 4], "village_wood"),
             f.limb([(3, 7), (44, 7)], [4, 4], "village_wood"), f.limb([(4, 40), (43, 40)], [4, 4], "village_wood")]
    warp = f.blank()
    for x in range(10, 38, 2):
        pixel.rect(warp, x, 9, 1, 30, ROPE[4] if x % 4 else ROPE[3])
    cloth = f.blank()
    pixel.rect(cloth, 9, 20, 30, 19, RAMP["dawn_pink"][2])
    for y, ramp, shade in ((36, "orchid", 2), (37, "orchid", 1), (34, "village_slab", 4), (31, "cloud_sea", 3), (32, "cloud_sea", 2)):
        pixel.rect(cloth, 9, y, 30, 2 if y == 32 else 1, RAMP[ramp][shade])
    for x in range(9, 39, 6):
        pixel.rect(cloth, x, 30, 3, 1, RAMP["cloud_sea"][4])
        pixel.rect(cloth, x + 3, 33, 2, 1, RAMP["cloud_sea"][4])
    pixel.rect(cloth, 21, 24, 5, 10, RAMP["ceiba_bark"][2])
    pixel.rect(cloth, 21, 24, 1, 10, RAMP["ceiba_bark"][3])
    pixel.rect(cloth, 14, 20, 19, 4, LEAF[2])
    pixel.rect(cloth, 16, 20, 6, 2, LEAF[3])
    pixel.rect(cloth, 9, 19, 30, 1, ROPE[4])
    heddle = f.limb([(5, 14), (42, 14)], [3, 3], "woven")
    shuttle = f.grid(".33333.\n3322221\n.11111.", {"1": WOOD[1], "2": ORCHID[2], "3": WOOD[3]}, 27, 16)
    balls = [f.grid(".33.\n3322\n3221\n.21.", {"1": RAMP[r][1], "2": RAMP[r][2], "3": RAMP[r][3]}, x, 43) for r, x in (("orchid", 12), ("mossy", 17), ("dawn_pink", 23))]
    return f.done([f.layer(warp), f.layer(cloth), heddle, shuttle] + frame + balls, (25, 46.6, 22, 1.6))
