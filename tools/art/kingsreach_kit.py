"""Parts of the houses of Kingsreach: dressed stone, arcades, loggias, red roofs, blue banners, bougainvillea,
and crystal lamps in brackets that were made for torches.

A house is a list of layers for `House.done`, as in `houses.py` and `townhouses.py`.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
import steady
from houses import LINE, RAMP, blend
from make_tiles_verbena import shadow
from pixel import rgb
from townhouses import Town

STONE, TRIM, PROOF, CLOTH, BRASS, IRON, LEAF, CRYSTAL = (RAMP[n] for n in (
    "palace_stone", "trim_stone", "palace_roof", "royal_cloth", "crown_brass", "iron", "bloom_leaf", "crystal"))
INSIDE = blend(STONE[0], RAMP["umber"][0], 0.45)  # the shade under an arch
DULL = ("#4c6674", "#7f9ba6", "#b4c8cc", "#dbe6e4")  # a crystal without power
for _shade in DULL:
    LINE.setdefault(rgb(_shade), "#3a4656")

# The crest of the house: an anchor with a crown.
CREST = """
.3.3.3.
.33333.
.21212.
...3...
..3.2..
...3...
.33322.
...3...
3..3..2
33.3.22
.33322.
..222..
"""
CREST_BIG = """
..3...3...3..
..33.333.32..
..333333322..
..322222221..
.....33......
....3..2.....
....3..2.....
.....32......
..333333322..
..2..32..1...
.....32......
.....32......
33...32...22.
333..32..221.
.333.32.221..
..333322221..
....32221....
.....21......
"""
CROSSED = """
.33.......33.
3..3.....3..2
3..3.....3..2
.333.....332.
...33...33...
.3..33.33..3.
..3..333..3..
....3323.....
..33332332...
.33..323..32.
33..33.33..32
3..33...33..2
33333...33332
.333.....332.
"""
BRASS_INK = {"1": BRASS[1], "2": BRASS[2], "3": BRASS[3]}


class Stone(Town):
    """A house of Kingsreach, seen from the front."""

    # Walls ---------------------------------------------------------------------------------------

    def ashlar(self, x: int, y: int, w: int, h: int, ramp: str = "palace_stone", shade: int = 4, plinth: int = 5, seed: int = 0) -> np.ndarray:
        """Dressed stone. Most of its joints have closed, so only some blocks show."""
        r, img = RAMP[ramp], self.blank()
        pixel.rect(img, x, y, w, h, r[2])
        area = self.box(x, y, w, h)
        row = (self.yy - y) // 7
        across = self.xx - x + row % 2 * 7
        number = across // 14
        tone = (number * 7 + row * 5 + seed) % 13
        seam, faint = blend(r[2], r[1], 0.55), blend(r[2], r[1], 0.22)
        pixel.paint(img, area & (tone == 0), blend(r[2], r[3], 0.55))
        pixel.paint(img, area & (tone == 4), blend(r[2], r[1], 0.16))
        under, side = (self.yy - y) % 7 == 6, across % 14 == 13
        pixel.paint(img, area & (under | side), faint)
        pixel.paint(img, area & (under | side) & np.isin(tone, (0, 4, 6, 9)), seam)
        pixel.rect(img, x, y, 2, h, r[3])
        pixel.rect(img, x + w - 4, y, 4, h, blend(r[2], r[1], 0.35))
        pixel.rect(img, x + w - 1, y, 1, h, r[1])
        if shade:
            pixel.rect(img, x, y, w, shade, blend(r[2], r[1], 0.7))
            pixel.rect(img, x, y, w, 1, r[1])
        if plinth:
            self._plinth(img, x, y + h - plinth, w, plinth)
        return self.layer(img)

    def _plinth(self, img: np.ndarray, x: int, y: int, w: int, h: int) -> None:
        t = RAMP["honey_wall"]
        pixel.rect(img, x, y, w, h, t[2])
        pixel.rect(img, x, y, w, 1, t[4])
        pixel.rect(img, x, y + h - 1, w, 1, t[1])
        for i in range(x + 7, x + w - 1, 14):
            pixel.rect(img, i, y + 1, 1, h - 1, t[1])

    def painted(self, x: int, y: int, w: int, h: int, ramp: str, shade: int = 4) -> np.ndarray:
        """Plaster that the sun has bleached, on a stone foot."""
        wall = self.plaster(x, y, w, h, ramp, shade, plinth=0)
        self._plinth(wall, x, y + h - 5, w, 5)
        return wall

    def band(self, x: int, y: int, w: int, teeth: bool = True) -> np.ndarray:
        """A cornice of pale stone between two floors."""
        return self.cornice(x, y, w, "trim_stone", teeth)

    def corners(self, x: int, y: int, h: int, right: bool = False) -> np.ndarray:
        return self.quoins(x, y, h, right, "trim_stone")

    def stain(self, spots: list[tuple[int, int, int]], ramp: str = "palace_stone") -> np.ndarray:
        """Where rain has run down for a long time: (x, y, length)."""
        img, r = self.blank(), RAMP[ramp]
        for x, y, long_ in spots:
            pixel.rect(img, x, y, 1, long_, blend(r[2], r[1], 0.45))
            pixel.rect(img, x + 1, y, 1, long_ * 2 // 3, blend(r[2], r[1], 0.3))
            pixel.rect(img, x + 2, y + 1, 1, long_ // 3, blend(r[2], r[1], 0.45))
        return img

    # Roofs ---------------------------------------------------------------------------------------

    def roof(self, x0: float, x1: float, top: int, eave: int, hip: int = 8, bald: tuple[int, int] | None = None) -> np.ndarray:
        """A roof of red tiles that comes toward us, with a stone gutter under it. At `bald` a few tiles are
        missing and somebody has put a board there."""
        slope = self.slope([(x0 + hip, top), (x1 - hip, top), (x1, eave), (x0, eave)], PROOF)
        if bald:
            x, y = bald
            d = RAMP["driftwood"]
            pixel.rect(slope, x, y, 10, 5, d[2])
            pixel.rect(slope, x, y, 10, 1, d[3])
            pixel.rect(slope, x, y + 4, 10, 1, d[0])
            pixel.rect(slope, x, y + 2, 10, 1, d[1])
        img = self.blank()
        a, b = int(x0) + 3, int(x1) - 3
        pixel.rect(img, a, eave + 1, b - a, 2, TRIM[2])
        pixel.rect(img, a, eave + 1, b - a, 1, TRIM[3])
        pixel.rect(img, a, eave + 3, b - a, 1, TRIM[1])
        for i in range(a + 2, b - 2, 5):
            pixel.rect(img, i, eave + 3, 2, 2, TRIM[2])
        return self.merge([self.layer(img), slope])

    def finial(self, x: int, y: int) -> np.ndarray:
        """A brass ball on a spike, for the point of a roof. (x, y) is its foot."""
        return self.grid(".3.\n.2.\n333\n332\n.2.\n.2.", BRASS_INK, x - 1, y - 6)

    def chimney_pot(self, x: int, y: int, h: int = 12) -> np.ndarray:
        """A square stone chimney with a small red roof of its own."""
        img = self.blank()
        pixel.rect(img, x, y + 4, 8, h - 4, STONE[2])
        pixel.rect(img, x, y + 4, 2, h - 4, STONE[3])
        pixel.rect(img, x + 6, y + 4, 2, h - 4, STONE[1])
        pixel.rect(img, x + 2, y + 5, 4, 3, INSIDE)
        pixel.rect(img, x - 1, y + 2, 10, 2, PROOF[2])
        pixel.rect(img, x, y + 1, 8, 1, PROOF[3])
        pixel.rect(img, x - 1, y + 3, 10, 1, PROOF[1])
        return self.layer(img)

    # Openings ------------------------------------------------------------------------------------

    def window_(self, x: int, y: int, w: int = 10, h: int = 16, shutters: str = "royal_cloth", **more) -> np.ndarray:
        """A window with an arched head in a pale stone frame."""
        return self.sash(x, y, w, h, shutters, arch=more.pop("arch", True), frame="trim_stone", **more)

    def arch_mask(self, x: float, y: float, w: float, h: float) -> np.ndarray:
        """An opening with a round head. `y` is its highest point."""
        cx, r = x + w / 2, w / 2
        side = np.abs(self.xx + 0.5 - cx)
        return ((side < r) & (self.yy >= y + r) & (self.yy < y + h)) | ((steady.hypot(side, self.yy + 0.5 - y - r) < r) & (self.yy < y + r))

    def arches(self, x: int, y: int, bay: int, h: int, bays: int, pier: int = 6, back: str = "palace_stone", key: bool = True) -> np.ndarray:
        """An arcade: round arches on square piers, deep shade behind them, and light on its floor."""
        img = self.blank()
        b = RAMP[back]
        dim, wall = blend(b[0], RAMP["umber"][0], 0.3), blend(b[1], b[0], 0.55)
        for k in range(bays):
            left, w = x + k * bay + pier / 2, bay - pier
            hole = self.arch_mask(left, y, w, h)
            ring = self.arch_mask(left - 2, y - 2, w + 4, h + 2)
            pixel.paint(img, ring, TRIM[3])
            pixel.paint(img, ring & (self.xx + 0.5 > left + w / 2), TRIM[2])
            joint = ring & ~hole & ((self.xx + self.yy * 2) % 6 == 0)
            pixel.paint(img, joint, TRIM[1])
            pixel.paint(img, hole, dim)
            deep = hole & pixel.shift(hole, 3, 0) & pixel.shift(hole, 0, 4)
            pixel.paint(img, deep, wall)
            pixel.paint(img, hole & (self.yy >= y + h - 5), blend(b[1], b[0], 0.25))
            pixel.paint(img, hole & (self.yy >= y + h - 3), blend(b[1], b[2], 0.3))
            if key:
                pixel.rect(img, int(left + w / 2) - 2, y - 4, 4, 5, TRIM[3])
                pixel.rect(img, int(left + w / 2) + 1, y - 4, 1, 5, TRIM[1])
        for k in range(bays + 1):  # the capitals and feet of the piers
            px = x + k * bay - pier // 2
            wide = pier if 0 < k < bays else pier // 2 + 1
            px = px if k else x
            pixel.rect(img, px - 1, int(y + (bay - pier) / 2) - 1, wide + 2, 2, TRIM[3])
            pixel.rect(img, px - 1, int(y + (bay - pier) / 2) + 1, wide + 2, 1, TRIM[1])
            pixel.rect(img, px - 1, y + h - 3, wide + 2, 3, TRIM[2])
            pixel.rect(img, px - 1, y + h - 3, wide + 2, 1, TRIM[3])
        return self.layer(img)

    def loggia(self, x: int, y: int, w: int, h: int, bays: int) -> np.ndarray:
        """An open gallery under the roof: small arches on slender columns, a stone rail below."""
        img, bay = self.blank(), w / bays
        pixel.rect(img, x, y, w, h, TRIM[2])
        pixel.rect(img, x, y, w, 1, TRIM[1])
        for k in range(bays):
            hole = self.arch_mask(x + k * bay + 1.5, y + 3, bay - 3, h - 9)
            pixel.paint(img, hole, INSIDE)
            pixel.paint(img, hole & pixel.shift(hole, 2, 2), blend(STONE[1], STONE[0], 0.6))
        for k in range(bays + 1):
            px = round(x + k * bay) - 1
            pixel.rect(img, max(px, x), y + 6, 2, h - 12, TRIM[3])
            pixel.rect(img, min(px + 1, x + w - 1), y + 6, 1, h - 12, TRIM[1])
        out = [self.layer(img), self.balusters(x - 1, y + h - 8, w + 2)]
        return self.merge(out)

    def balusters(self, x: int, y: int, w: int) -> np.ndarray:
        """A stone rail of eight rows on little pillars."""
        img = self.blank()
        pixel.rect(img, x, y + 2, w, 4, blend(STONE[1], STONE[0], 0.5))
        for k in range(x, x + w, 4):
            pixel.rect(img, k, y + 2, 2, 4, TRIM[2])
            pixel.put(img, k, y + 3, TRIM[3])
            pixel.put(img, k + 1, y + 4, TRIM[1])
        pixel.rect(img, x, y, w, 1, TRIM[3])
        pixel.rect(img, x, y + 1, w, 1, TRIM[1])
        pixel.rect(img, x, y + 6, w, 1, TRIM[3])
        pixel.rect(img, x, y + 7, w, 1, TRIM[1])
        return self.layer(img)

    def stone_balcony(self, x: int, y: int, w: int) -> np.ndarray:
        """A balcony of eleven rows on two brackets. `y` is the top of its rail."""
        img = self.blank()
        pixel.rect(img, x - 1, y + 8, w + 2, 2, TRIM[2])
        pixel.rect(img, x - 1, y + 8, w + 2, 1, TRIM[3])
        pixel.rect(img, x - 1, y + 10, w + 2, 1, TRIM[1])
        for k in (x + 2, x + w - 6):
            pixel.rect(img, k, y + 11, 4, 2, TRIM[2])
            pixel.rect(img, k + 1, y + 13, 3, 1, TRIM[1])
        return self.merge([self.layer(img), self.balusters(x, y, w)])

    def gate(self, x: int, y: int, w: int, h: int, leaf: str = "royal_cloth", open: bool = False, lit: str = "amber") -> np.ndarray:
        """A door with a round head in a frame of pale stone. The ones somebody can enter stand open."""
        img, r = self.blank(), RAMP[leaf]
        ring, hole = self.arch_mask(x - 2, y - 2, w + 4, h + 2), self.arch_mask(x, y, w, h)
        pixel.paint(img, ring, TRIM[3])
        pixel.paint(img, ring & (self.xx + 0.5 > x + w / 2), TRIM[2])
        pixel.paint(img, ring & ~hole & ((self.xx + self.yy * 2) % 7 == 0), TRIM[1])
        if open:
            a = RAMP[lit]
            room = blend(RAMP["leather"][0], RAMP["leather"][1], 0.35)
            pixel.paint(img, hole, room)
            pixel.paint(img, hole & (self.yy > y + h // 3) & (self.xx >= x + 2) & (self.xx < x + w - 2), blend(RAMP["leather"][1], a[1], 0.35))
            pixel.paint(img, hole & (self.yy >= y + h - 6), blend(a[1], a[2], 0.4))
            pixel.paint(img, hole & (self.yy >= y + h - 3) & (self.xx >= x + 3) & (self.xx < x + w - 3), a[3])
            n = max(3, w // 5)
            for lx, tone in ((x, 2), (x + w - n, 1)):
                wing = hole & (self.xx >= lx) & (self.xx < lx + n)
                pixel.paint(img, wing, r[tone])
                pixel.paint(img, wing & (self.xx == lx), r[tone + 1])
                pixel.paint(img, wing & (self.xx == (lx + n - 1 if tone == 2 else lx)), r[0])
                pixel.put(img, lx + n // 2, y + h // 2 + 2, BRASS[3])
        else:
            pixel.paint(img, hole, r[2])
            pixel.paint(img, hole & (self.xx == x), r[3])
            pixel.paint(img, hole & ((self.xx - x) % 4 == 3), r[1])
            pixel.paint(img, hole & (self.xx == x + w // 2), r[0])
            for k in (h // 3, h - 5):
                pixel.paint(img, hole & (self.yy == y + k), IRON[1])
            for side in (-2, 2):
                pixel.put(img, x + w // 2 + side, y + h // 2 + 1, BRASS[3])
        return self.layer(img)

    # What hangs on a house -------------------------------------------------------------------------

    def banner(self, x: int, y: int, w: int, h: int, crest: str = "small", tail: int = 4, sway: int = 0) -> np.ndarray:
        """Royal blue cloth with a brass hem, and on it the crowned anchor."""
        c, img = CLOTH, self.blank()
        for k in range(w):
            deep = h - tail + round(tail * (1 - abs(k - (w - 1) / 2) / ((w - 1) / 2)))
            bend = round(sway * steady.sin(k / w * 3.0)) if sway else 0
            tone = c[3] if k == 1 else c[1] if k >= w - 2 else c[2]
            if (k * 5) % 11 == 4:
                tone = blend(c[2], c[1], 0.5)
            pixel.rect(img, x + k, y, 1, deep + bend, tone)
            pixel.rect(img, x + k, y + deep + bend, 1, 1, BRASS[3 if k < w // 2 else 2])
            pixel.rect(img, x + k, y, 1, 1, c[1])
        rod = self.blank()
        pixel.rect(rod, x - 1, y - 2, w + 2, 1, BRASS[3])
        pixel.rect(rod, x - 1, y - 1, w + 2, 1, BRASS[1])
        out = [self.layer(img), self.layer(rod)]
        art = {"small": CREST, "big": CREST_BIG, "": ""}[crest]
        if art:
            rows = art.strip("\n").split("\n")
            out.append(self.grid(art, BRASS_INK, x + (w - len(rows[0])) // 2, y + max(2, (h - tail - len(rows)) // 2), line=False))
        return self.merge(out)

    def shade_cloth(self, x: int, y: int, w: int, h: int = 8, ramp: str = "royal_cloth") -> np.ndarray:
        return self.awning(x, y, w, h, ramp)

    def bloom(self, spots: list[tuple[float, float, float]], seed: int = 0, ramp: str = "bougainvillea", green: float = 0.2) -> np.ndarray:
        """Bougainvillea: clouds of papery blossoms with a little green between them. A spot is (x, y, radius)."""
        f, img = RAMP[ramp], self.blank()
        mask = np.zeros((self.h, self.w), bool)
        lit = np.zeros((self.h, self.w))
        for x, y, r in spots:
            here = pixel.disc(self.w, self.h, x, y, r)
            mask |= here
            slope = ((self.xx - x) * 0.7 + (self.yy - y)) / r  # below 0 the light falls on it
            lit = np.where(here, slope, lit)
        rough = (self.xx * 7 + self.yy * 11 + seed * 3 + (self.xx // 3) * (self.yy // 2)) % 9
        inner = pixel.shift(mask, 1, 0) & pixel.shift(mask, -1, 0) & pixel.shift(mask, 0, 1) & pixel.shift(mask, 0, -1)
        mask &= inner | (rough > 2)
        pixel.paint(img, mask, LEAF[1])
        pixel.paint(img, mask & (rough % 3 == 0), LEAF[2])
        pixel.paint(img, mask & (rough == 4) & (lit < 0.2), LEAF[3])
        # Blossoms sit in a loose grid, three pixels apart, and are pushed about a little.
        for gy in range(-1, self.h // 3 + 1):
            for gx in range(-1, self.w // 3 + 1):
                k = (gx * 13 + gy * 29 + seed * 7 + gx * gy) % 31
                if k < 31 * green:
                    continue
                x, y = gx * 3 + k % 2 + gy % 2, gy * 3 + k // 2 % 2
                if not (0 <= x < self.w and 0 <= y < self.h and mask[y, x]):
                    continue
                tone = 3 if lit[y, x] < -0.15 else 2 if lit[y, x] < 0.75 else 1
                if k % 7 == 3:
                    tone = min(tone + 1, len(f) - 1)
                pixel.put(img, x, y, f[tone])
                for dx, dy, less in ((1, 0, 0), (0, 1, 1), (1, 1, 1)):
                    if 0 <= x + dx < self.w and 0 <= y + dy < self.h and mask[y + dy, x + dx]:
                        pixel.put(img, x + dx, y + dy, f[max(tone - less, 1)])
        return self.layer(img)

    def torch_lamp(self, x: int, y: int, lit: bool = False) -> np.ndarray:
        """An iron bracket for a torch, and in it a crystal. Nine by fourteen; (x, y) is its corner."""
        c = CRYSTAL[1:] if lit else DULL
        ink = {"a": c[0], "b": c[1], "c": c[2], "d": c[3], "i": IRON[1], "I": IRON[2], "k": IRON[0], "g": BRASS[2], "G": BRASS[3]}
        return self.grid("....d....\n...dcb...\n...dcb...\n..ddcba..\n..dccba..\n..dccba..\n..Gcbag..\n.GgggGgg.\n..iIiIi..\n...iIi...\n...gGg...\n....i....\n....Ii...\n.....Iik.", ink, x, y)

    def grate_shine(self) -> np.ndarray:
        return self.blank()

    def cleft(self, points: list[tuple[float, float]], shade: str) -> np.ndarray:
        """A thin crack."""
        img = self.blank()
        for a, b in zip(points, points[1:]):
            pixel.paint(img, self.stroke(a, b), shade)
        return img


def done(f: Stone, layers: list[np.ndarray], shade: tuple[float, float, float, float] | None = None) -> np.ndarray:
    return f.done(layers, shade)


def cast(img: np.ndarray, *shade: float) -> np.ndarray:
    return shadow(img, *shade)
