"""The round houses of Fernhollow: woven walls between living posts, under roofs of broad leaves.

Every house is a function of `night`. Drawn twice, the difference is the light in its windows (`townhouses.both`).
Measures are in pixels. The bottom row of a picture touches the ground.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from fernhollow_leaves import (AMBER, BARK, CYAN, DEEP_LEAF, DRY_LEAF, FERN, FRESH_LEAF, GOLD_LEAF, HEARTH, JUNGLE, LINE, MID_LEAF, MOSSY, ORCHID,
                               WOVEN, Garden, mix, tones)

RAMP = palette.RAMPS
REED = tones(WOVEN[0], WOVEN[1], WOVEN[2], WOVEN[3], WOVEN[4])
REED_GOLD = tones("#5a3522", "#a0662f", "#cf9245", "#e8b765", "#f8dfa0")
REED_GREY = tones("#4b463a", "#81785b", "#a89c78", "#c9be99", "#e6dfc1")
ROOM = ("#3a1f24", "#5e2f2a", "#8f4a30")  # the dark behind an open door, the wall in it, the light on the wall
for _shade in ROOM:
    LINE.setdefault(pixel.rgb(_shade), BARK[0])


class Hut(Garden):
    """Parts of a house, each a layer."""

    def drum(self, cx: float, top: int, low: int, rx: float, ry: float, r: list[str] = REED, eave: int = 5) -> np.ndarray:
        """A round wall of withies woven around upright rods. It curves away at both sides."""
        dx = (self.xx + 0.5 - cx) / rx
        inside = np.abs(dx) < 1
        curve = np.where(inside, (1 - dx.clip(-1, 1) ** 2) ** 0.5, 0) * ry
        mask = inside & (self.yy >= top) & (self.yy < low - ry + curve)
        around = steady.arcsin(dx.clip(-1, 1)) * rx
        down = np.floor(self.yy - curve + 400).astype(int)
        row, v = down // 3, down % 3
        place = np.floor(around + 400).astype(int)
        u, front = place % 5, (place // 5 + row) % 2 == 0
        img = self.blank()
        tone = np.where(dx < -0.62, 1, np.where(dx < 0.34, 2, np.where(dx < 0.74, 1, 0)))
        for level, (base, light, dark, gap) in enumerate(((mix(r[1], r[0], 0.2), r[1], mix(r[1], r[0], 0.4), mix(r[1], r[0], 0.7)), (mix(r[2], r[1], 0.5), mix(r[2], r[3], 0.2), mix(r[2], r[1], 0.9), mix(r[1], r[0], 0.3)),
                                                          (r[2], r[3], mix(r[2], r[1], 0.6), r[1]))):
            m = mask & (tone == level)
            # A withy comes to the front as a small bow, and goes behind the next rod.
            pixel.paint(img, m, gap)
            pixel.paint(img, m & ~front & (u == 2), dark)
            pixel.paint(img, m & front & (v == 1), base)
            pixel.paint(img, m & front & (v == 0) & (u > 0) & (u < 4), light)
            pixel.paint(img, m & front & (v == 1) & (u == 0), light)
            pixel.paint(img, m & front & (v == 2) & (u > 0) & (u < 4), dark)
        for k in range(eave):  # what the roof throws on the wall
            pixel.paint(img, mask & (self.yy == top + k) & ((self.xx + self.yy) % 2 == 0 if k == eave - 1 else True), r[0] if k < eave - 2 else mix(r[1], r[0], 0.5))
        foot = mask & ~pixel.shift(mask, 0, -2)
        pixel.paint(img, foot, BARK[1])
        pixel.paint(img, foot & pixel.shift(~mask, 0, -1), BARK[0])
        pixel.paint(img, foot & ((self.xx * 5 + self.yy) % 7 < 2), FERN[1])
        return self.layer(img)

    def roof(self, cx: float, peak: float, eave: float, rx: float, ry: float, mixes: tuple, tiers: int = 5, wide: float = 10, long_: float = 15) -> np.ndarray:
        """A cone of broad leaves, laid from the eave up. `mixes` are the leaves it is made of, and their share."""
        img = self.blank()
        body = pixel.poly(self.w, self.h, [(cx, peak), (cx + rx * 0.9, eave - 1), (cx + rx * 0.6, eave + ry * 0.8), (cx - rx * 0.6, eave + ry * 0.8), (cx - rx * 0.9, eave - 1)])
        pixel.paint(img, body, mixes[0][0][0])
        share = [part for _, part in mixes]
        for k in range(tiers):
            t = k / tiers
            level = eave - (eave - peak) * t
            reach = rx * (1 - t) ** 0.86
            deep = ry * (1 - t)
            around = max(3, round(math.pi * max(reach, 5) / (wide * 0.8)))
            leaves = []
            for i in range(around + 1):
                phi = -90 + 180 * (i + (0.5 if k % 2 and i < around else 0.0)) / around
                phi = max(-90, min(90, phi + (self.dice.random() - 0.5) * 7))
                leaves.append(phi)
            # From the back to the middle of the front, so that the front leaves lie on top.
            for phi in sorted(leaves, key=lambda p: -abs(p)):
                p = math.radians(phi)
                sx, cz = float(steady.sin(p)), float(steady.cos(p))
                x, y = cx + reach * 0.86 * sx, level - long_ * 0.62 + deep * cz
                slope = math.degrees(float(steady.arctan2(eave - peak, rx)))  # the pitch of the cone seen from the side
                angle = 90 - sx * (90 - slope) * 0.92
                luck, pick = self.dice.random() * sum(share), 0
                while luck > share[pick] and pick < len(share) - 1:
                    luck -= share[pick]
                    pick += 1
                dim = 1 if phi > 42 or (phi < -78) else 0
                size = 0.9 + self.dice.random() * 0.25
                self.leaf(img, x, y, angle, long_ * size, wide * (1 if abs(phi) < 60 else 0.8), mixes[pick][0], (self.dice.random() - 0.5) * 2.5, dim, blunt=True)
        return self.layer(img)

    def knot(self, x: float, y: float, r: list[str] = FRESH_LEAF, flower: str = "") -> np.ndarray:
        """The top of the roof, where the posts come together and go on growing."""
        img = self.blank()
        pixel.paint(img, self.limb_mask([(x, y + 6), (x, y)], [4.4, 3.2]), BARK[2])
        pixel.paint(img, self.limb_mask([(x - 1, y + 6), (x - 1, y)], [1, 1]), BARK[4])
        pixel.rect(img, round(x) - 2, round(y) + 4, 5, 1, WOVEN[3])
        pixel.rect(img, round(x) - 2, round(y) + 5, 5, 1, WOVEN[1])
        for angle, long_, wide, bend in ((-150, 11, 5, -2), (-30, 11, 5, 2), (-118, 13, 5, -2), (-62, 12, 5, 2), (-92, 13, 5, 0)):
            self.leaf(img, x, y + 1, angle, long_, wide, r, bend)
        layers = [self.layer(img)]
        if flower:
            f = RAMP[flower]
            layers.append(self.grid(".33.\n3443\n3432\n.22.", {str(i): f[min(i, len(f) - 1)] for i in range(5)}, x - 2, y - 3))
        return self.merge(layers)

    def post(self, x: float, top: float, low: float, thick: float = 4, lean: float = 0, twig: int = 0) -> np.ndarray:
        """A living post. It still has leaves where a branch was."""
        layers = [self.trunk([(x, low), (x + lean, top)], [thick + 1, thick], moss=True)]
        if twig:
            img = self.blank()
            mid = top + (low - top) * 0.35
            pixel.paint(img, self.stroke((x, mid + 3), (x + twig * 5, mid)), BARK[3])
            self.leaf(img, x + twig * 4, mid, -90 + twig * 40, 7, 3.6, FRESH_LEAF)
            self.leaf(img, x + twig * 4, mid, -90 + twig * 100, 7, 3.6, FRESH_LEAF)
            layers.append(self.layer(img))
        return self.merge(layers)

    # Openings --------------------------------------------------------------------------------------

    def _arch(self, x: float, y: float, w: float, h: float) -> np.ndarray:
        """An opening with a round top: x is its middle, y its lowest row."""
        half = w / 2
        dx, dy = self.xx + 0.5 - x, self.yy + 0.5 - (y - h + half)
        return (np.abs(dx) < half) & (self.yy < y) & ((dy >= 0) | (dx * dx + dy * dy < half * half))

    def doorway(self, x: float, y: float, w: float = 14, h: float = 23, curtain: str = "") -> np.ndarray:
        """An open door in a frame of bent wood, with the hearth behind it. Only houses one can enter have one."""
        img = self.blank()
        frame, hole = self._arch(x, y, w + 6, h + 3), self._arch(x, y, w, h)
        pixel.paint(img, frame, BARK[3])
        pixel.paint(img, frame & ~pixel.shift(frame, 1, 0), BARK[4])
        pixel.paint(img, frame & ~pixel.shift(frame, 0, 1), BARK[4])
        pixel.paint(img, frame & ~pixel.shift(frame, -1, 0), BARK[1])
        pixel.paint(img, frame & ((self.yy * 3 + self.xx) % 9 == 0) & ~hole, BARK[1])
        pixel.paint(img, pixel.grow(hole) & frame & ~hole, BARK[0])
        pixel.paint(img, hole, ROOM[0])
        pixel.paint(img, hole & (self.yy > y - h + 6), ROOM[1])
        glow = hole & (self.yy > y - 13) & (np.abs(self.xx + 0.5 - x - 1) < w * 0.32)
        pixel.paint(img, glow, ROOM[2])
        pixel.paint(img, glow & (self.yy > y - 10) & (np.abs(self.xx + 0.5 - x - 1) < w * 0.2), HEARTH[1])
        pixel.paint(img, hole & (self.yy >= y - 4), HEARTH[2])
        pixel.paint(img, hole & (self.yy >= y - 2), HEARTH[3])
        if self.night:
            pixel.paint(img, glow, HEARTH[2])
            pixel.paint(img, glow & (np.abs(self.xx + 0.5 - x - 1) < w * 0.2), AMBER[3])
        layers = [self.layer(img)]
        if curtain:
            c = RAMP[curtain]
            cloth = self.blank()
            drape = hole & (self.xx + 0.5 < x - w / 2 + 2 + (y - self.yy) * 0.22) & (self.yy < y - 3)
            pixel.paint(cloth, drape, c[2])
            pixel.paint(cloth, drape & (self.xx % 3 == 0), c[3])
            pixel.paint(cloth, drape & (self.xx % 3 == 2), c[1])
            layers.append(self.layer(cloth))
        return self.merge(layers)

    def shut(self, x: float, y: float, color: str, w: float = 11, h: float = 20) -> np.ndarray:
        """A round-topped door of upright boards, painted, with a wooden latch."""
        img = self.blank()
        frame, leaf = self._arch(x, y, w + 5, h + 3), self._arch(x, y, w, h)
        c = RAMP[color]
        pixel.paint(img, frame, BARK[2])
        pixel.paint(img, frame & ~(pixel.shift(frame, 1, 0) & pixel.shift(frame, 0, 1)), BARK[4])
        pixel.paint(img, frame & ~pixel.shift(frame, -1, 0), BARK[1])
        pixel.paint(img, pixel.grow(leaf) & frame & ~leaf, BARK[0])
        pixel.paint(img, leaf, c[2])
        k = np.floor(self.xx + 0.5 - x + 40).astype(int) % 3
        pixel.paint(img, leaf & (k == 0), c[3])
        pixel.paint(img, leaf & (k == 2), c[1])
        for band in (round(y - 5), round(y - h + 7)):
            pixel.paint(img, leaf & (self.yy == band), BARK[4])
            pixel.paint(img, leaf & (self.yy == band + 1), BARK[1])
        pixel.rect(img, round(x + w / 2) - 4, round(y - h / 2), 2, 2, AMBER[3])
        return self.layer(img)

    def eye(self, x: float, y: float, r: float = 5.5, curtain: str = "sailcloth", sill: str = "") -> np.ndarray:
        """A round window in a ring of bent wood. `sill` is what flowers under it."""
        img = self.blank()
        dist = (self.xx + 0.5 - x) ** 2 + (self.yy + 0.5 - y) ** 2
        ring, glass = dist < (r + 1.7) ** 2, dist < r * r
        pixel.paint(img, ring, BARK[3])
        pixel.paint(img, ring & (self.xx + self.yy < x + y - 3), BARK[4])
        pixel.paint(img, ring & (self.xx + self.yy > x + y + 4), BARK[1])
        pixel.paint(img, pixel.grow(glass) & ring & ~glass & (self.yy < y), BARK[0])
        c = RAMP[curtain]
        dark = (HEARTH[2], AMBER[2], AMBER[3]) if self.night else (JUNGLE[0], JUNGLE[1], mix(JUNGLE[2], CYAN[1], 0.45))
        pixel.paint(img, glass, dark[1])
        pixel.paint(img, glass & (self.yy < y - r + 2), dark[0])
        pixel.paint(img, glass & (np.abs(self.xx + self.yy - x - y + 1) < 1.6), dark[2])
        side = glass & (np.abs(self.xx + 0.5 - x) > r - 2.6 + (self.yy + 0.5 - y) * 0.16)
        cloth = (AMBER[3], AMBER[4]) if self.night else (c[2], c[3])
        pixel.paint(img, side, cloth[1])
        pixel.paint(img, side & (self.xx > x), cloth[0])
        pixel.paint(img, glass & (self.xx == round(x - 0.5)), BARK[2])
        layers = [self.layer(img)]
        if sill:
            layers.append(self.bloom_box(x - r - 1, y + r + 1, round(2 * r + 3), sill))
        return self.merge(layers)

    def bloom_box(self, x: float, y: float, w: int, flower: str) -> np.ndarray:
        img = self.blank()
        x, y = round(x), round(y)
        f = RAMP[flower]
        pixel.rect(img, x, y + 1, w, 1, BARK[4])
        pixel.rect(img, x, y + 2, w, 1, BARK[2])
        for k in range(w):
            pixel.put(img, x + k, y, FERN[3] if k % 3 else FERN[1])
            if k % 3 == 1:
                pixel.put(img, x + k, y - 1, f[2] if k % 2 else f[3])
            if k % 4 == 2:
                pixel.put(img, x + k, y + 1, FERN[2])
                pixel.put(img, x + k, y + 2, FERN[1])
        return self.layer(img)

    # What people hang on a wall ---------------------------------------------------------------------

    def label(self, x: int, y: int, w: int = 5) -> np.ndarray:
        """A paper label on a string. They hang on everything here."""
        img = self.blank()
        p = RAMP["sailcloth"]
        pixel.put(img, x + w // 2, y - 1, WOVEN[1])
        pixel.rect(img, x, y, w, 4, p[3])
        pixel.rect(img, x, y + 3, w, 1, p[2])
        pixel.rect(img, x + 1, y + 1, w - 2, 1, RAMP["slate"][1])
        if w > 5:
            pixel.rect(img, x + 1, y + 2, w - 4, 1, RAMP["slate"][2])
        return self.layer(img)

    def volcano(self, x: int, y: int, look: int, tilt: bool = False) -> np.ndarray:
        """One of Kate's drawings of Mount Ignis, pinned to the wall."""
        img = self.blank()
        p = RAMP["sailcloth"]
        sky = (p[3], RAMP["shallow"][3], RAMP["hearth"][4], RAMP["ribbon_lilac"][3])[look % 4]
        hill = (EARTH_CRAYON, RAMP["ribbon_lilac"][1], RAMP["fern"][2], RAMP["red"][1], RAMP["slate"][1])[look % 5]
        rows = ("...r....\n..rRr...\n...h.r..\n..hrh...\n..hrh...\n.hhrhh..\nhhhrhhh.", "..o.....\n.r..r...\n..r.....\n..hh....\n.hhrh...\n.hrhhh..\nhhhhhhh.", "....o.r.\n...rr...\n...hh...\n..hhrh..\n..hrhh..\n.hhrhhh.\nhhhhhhhh")[look % 3]
        pixel.rect(img, x, y, 10, 9, p[3])
        pixel.rect(img, x + 1, y + 1, 8, 7, sky)
        pixel.grid(img, x + 1, y + 1, rows, {"r": RAMP["red"][2], "R": RAMP["amber"][3], "o": RAMP["amber"][2], "h": hill})
        pixel.rect(img, x, y + 8, 10, 1, p[2])
        if tilt:
            for k in range(10):
                column = img[:, x + k].copy()
                img[:, x + k] = np.roll(column, 1 if k > 4 else 0, axis=0)
        pixel.put(img, x + 4, y, RAMP["red"][2])
        return self.layer(img)

    def seed_shelf(self, x: int, y: int, look: int) -> np.ndarray:
        """A shelf with three pots, each with its label."""
        img = self.blank()
        pixel.rect(img, x, y + 7, 21, 1, WOVEN[4])
        pixel.rect(img, x, y + 8, 21, 1, BARK[1])
        for k in range(3):
            px = x + 1 + k * 7
            pot = RAMP["hearth"] if (k + look) % 2 else RAMP["verdigris"]
            pixel.rect(img, px, y + 4, 5, 3, pot[2])
            pixel.rect(img, px, y + 4, 5, 1, pot[3])
            pixel.rect(img, px + 4, y + 5, 1, 2, pot[1])
            pixel.rect(img, px + 1, y + 5, 2, 1, RAMP["sailcloth"][3])
            kind = (k * 2 + look) % 4
            plant = ("..g..\n.gGg.\nggsgg\n..s..", "g...g\n.G.G.\n..s..\n..s..", ".pp..\npPPp.\n.gsg.\n..s..", "..g..\n..G..\n.gGg.\n.gsg.")[kind]
            pixel.grid(img, px, y, plant, {"g": FERN[1], "G": FERN[3], "s": FERN[1], "p": ORCHID[2], "P": ORCHID[3]})
        return self.layer(img)

    def mushrooms(self, x: int, y: int) -> np.ndarray:
        return self.grid("..oo...\n.oOOo..\n.eccd.o\n..cd.oO\n..cd.ed", {"o": HEARTH[2], "O": HEARTH[3], "e": HEARTH[1], "c": RAMP["cream"][2], "d": RAMP["cream"][1]}, x, y)

    def chimney_pot(self, x: int, y: int) -> np.ndarray:
        """A bent clay pipe that comes out through the leaves."""
        r = RAMP["hearth"]
        return self.merge([self.limb([(x, y + 14), (x, y + 3)], [6, 5], "rust"), self.limb([(x - 3, y + 2), (x + 3, y + 2)], [3, 3], "rust"),
                           self.dots([(x - 2, y + 6, r[1]), (x + 1, y + 9, r[1])])])


EARTH_CRAYON = RAMP["jungle_earth"][1]
GREEN_ROOF = ((FRESH_LEAF, 5), (MID_LEAF, 3), (GOLD_LEAF, 1))
DEEP_ROOF = ((MID_LEAF, 6), (DEEP_LEAF, 2), (FRESH_LEAF, 2))
GOLD_ROOF = ((DRY_LEAF, 5), (GOLD_LEAF, 3), (FRESH_LEAF, 1))
YOUNG_ROOF = ((GOLD_LEAF, 5), (FRESH_LEAF, 4))


# On the ground -------------------------------------------------------------------------------------

def round_house(night: bool) -> np.ndarray:
    """Four posts, one room, a blue door."""
    f = Hut(5, 6, night, 3)
    cx = 40
    layers = [f.drum(cx, 46, 95, 30, 6), f.post(11.5, 48, 91, 5, 0, -1), f.post(68.5, 48, 91, 5, 0, 1), f.shut(44, 94, "teal", 12, 23), f.eye(24, 74, 5.5, "raspberry", "orchid"),
              f.label(58, 72, 6), f.roof(cx, 10, 46, 39, 8, GREEN_ROOF, 6, 11, 17), f.knot(cx, 7, FRESH_LEAF, "orchid"), f.mushrooms(8, 90)]
    return f.done(layers, (45, 92.5, 36, 4))


def two_huts(night: bool) -> np.ndarray:
    """A big room and the small round kitchen that was added when the twins came."""
    f = Hut(6, 6, night, 8)
    layers = [f.drum(68, 58, 93, 20, 4, REED_GOLD), f.eye(75, 78, 4.5, "sailcloth", "coral_gold"), f.chimney_pot(76, 26), f.roof(68, 30, 59, 27, 6, GOLD_ROOF, 5, 9, 13),
              f.drum(34, 46, 95, 27, 6), f.post(8.5, 48, 91, 5, 0, -1), f.shut(36, 94, "red", 12, 23), f.eye(20, 75, 4.6, "dusk"), f.eye(53, 74, 4, "dusk"),
              f.roof(34, 10, 46, 34, 8, GOLD_ROOF, 6, 11, 16), f.knot(34, 7, GOLD_LEAF)]
    return f.done(layers, (52, 92.5, 43, 4))


def stacked_house(night: bool) -> np.ndarray:
    """Two rooms on top of each other, each with a roof of its own, because the tree in the middle kept growing."""
    f = Hut(4, 7, night, 12)
    layers = [f.drum(32, 68, 111, 23, 5, REED_GREY), f.post(10, 70, 108, 4.6), f.post(54, 70, 108, 4.6, 0, 1), f.shut(34, 110, "plum", 11, 21), f.label(45, 92, 6), f.eye(19, 92, 4, "coral_gold"),
              f.roof(32, 42, 69, 32, 6, DEEP_ROOF, 3, 10, 14), f.drum(32, 30, 56, 18, 4, REED, 4), f.eye(32, 44, 4.6, "coral_gold", "coral_pink"), f.roof(32, 8, 29, 25, 5, DEEP_ROOF, 4, 10, 13), f.knot(32, 5, FRESH_LEAF, "coral_gold")]
    return f.done(layers, (35, 109, 29, 3.4))


def porch_house(night: bool) -> np.ndarray:
    """Broad and low, with a porch on living posts, an armchair and somebody's boots."""
    f = Hut(6, 6, night, 21)
    cx = 48
    layers = [f.drum(cx, 42, 88, 38, 7, REED), f.shut(48, 87, "verdigris", 13, 23), f.eye(25, 68, 5, "hearth", "ribbon_lilac"), f.eye(71, 68, 5, "hearth", "ribbon_lilac"),
              f.roof(cx, 11, 42, 46, 8, YOUNG_ROOF, 5, 12, 17)]
    deck = f.blank()
    pixel.rect(deck, 10, 88, 76, 1, WOVEN[4])
    pixel.rect(deck, 10, 89, 76, 2, WOVEN[2])
    pixel.rect(deck, 10, 91, 76, 1, WOVEN[1])
    pixel.rect(deck, 11, 92, 74, 3, BARK[1])
    for x in range(14, 84, 9):
        pixel.rect(deck, x, 89, 1, 2, WOVEN[1])
    layers.append(f.layer(deck))
    layers += [f.post(12, 50, 94, 4, 0, -1), f.post(84, 50, 94, 4, 0, 1), f.knot(cx, 8, GOLD_LEAF, "hearth")]
    chair = palette.keys(**{"abcd": "woven", "wxyz": "rose"})
    layers.append(f.grid("ccd.....\nbbc.....\nbbc.....\nbyyyyyc.\nbzzzzzb.\nbbbbbbb.\nb.....b.\nb.....b.", chair, 64, 81))
    boot = {"b": RAMP["leather"][2], "B": RAMP["leather"][3], "d": RAMP["leather"][1]}
    layers.append(f.grid("Bb.Bb.\nbb.bb.\nbbbbbb\ndddddd", boot, 33, 84))
    return f.done(layers, (52, 92.5, 44, 4))


def little_house(night: bool) -> np.ndarray:
    """One person, one window, one very large roof."""
    f = Hut(3, 5, night, 33)
    layers = [f.drum(24, 42, 79, 17, 4, REED_GOLD), f.shut(20, 78, "coral_gold", 10, 19), f.eye(34, 63, 3.6, "sailcloth"),
              f.roof(24, 12, 43, 24, 6, DEEP_ROOF, 5, 10, 15), f.knot(24, 8, MID_LEAF, "coral_pink")]
    return f.done(layers, (27, 77, 21, 3))


def joss_house(night: bool) -> np.ndarray:
    """Papa Joss's house on the ledge. Kate has drawn Mount Ignis four hundred times, and every drawing is up."""
    f = Hut(7, 7, night, 41)
    cx = 56
    layers = [f.drum(cx, 52, 110, 43, 8, REED), f.doorway(56, 109, 15, 25, "rust")]
    spots = ((18, 69), (30, 71), (18, 80), (30, 82), (19, 91), (31, 93), (72, 71), (84, 69), (72, 82), (84, 80), (71, 93), (83, 91))
    layers += [f.volcano(x, y, k * 7 + k // 3, k % 4 == 1) for k, (x, y) in enumerate(spots)]
    layers += [f.post(12, 54, 105, 5, 0, -1), f.post(100, 54, 105, 5, 0, 1), f.volcano(8, 86, 5), f.volcano(94, 82, 9)]
    layers += [f.roof(cx, 12, 53, 52, 10, ((FRESH_LEAF, 4), (GOLD_LEAF, 2), (DRY_LEAF, 2)), 6, 13, 19), f.knot(cx, 8, FRESH_LEAF, "hearth"), f.volcano(64, 40, 0)]
    return f.done(layers, (62, 107.5, 50, 5))


def glass_dome(f: Hut, cx: float, peak: float, eave: float, rx: float, ry: float) -> np.ndarray:
    """A round roof of glass between bent rods, with the green of the plants behind it."""
    r = RAMP["verdigris"]
    height = eave - peak
    dx = (self_x := f.xx + 0.5 - cx) / rx
    up = (eave - f.yy) / height
    mask = (dx ** 2 + np.maximum(up, 0) ** 2 < 1) & (f.yy < eave) | ((np.abs(dx) < 1) & (f.yy >= eave) & (f.yy < eave + ry * (1 - dx.clip(-1, 1) ** 2) ** 0.5))
    img = f.blank()
    glass = (mix(CYAN[1], FERN[1], 0.35), mix(CYAN[2], FERN[2], 0.2), CYAN[3]) if not f.night else (mix(AMBER[1], FERN[1], 0.4), mix(AMBER[2], FERN[2], 0.35), AMBER[3])
    pixel.paint(img, mask, glass[0])
    plants = f.blank()
    for x, y, angle, long_, wide in ((-26, 0, -100, 26, 9), (-26, 0, -140, 20, 8), (-22, 0, -60, 22, 8), (0, 2, -92, 36, 10), (2, 2, -130, 28, 9), (-2, 2, -48, 28, 9), (25, 0, -84, 28, 9), (25, 0, -40, 18, 8), (24, 0, -126, 22, 8), (12, 3, -100, 22, 8), (-12, 3, -76, 22, 8)):
        f.leaf(plants, cx + x, eave + y, angle, long_, wide, FRESH_LEAF if x % 3 else MID_LEAF, 2)
    for x, y in ((-14, -20), (8, -30), (22, -16), (-30, -14), (0, -14)):
        pixel.rect(plants, round(cx + x), round(eave + y), 3, 3, ORCHID[2] if x % 2 else RAMP["coral_gold"][2])
        pixel.put(plants, round(cx + x), round(eave + y), ORCHID[4] if x % 2 else RAMP["coral_gold"][3])
    seen = mask & (plants[..., 3] > 0)
    img[seen] = plants[seen]
    # The panes mirror the sky in slanted bands.
    band = (f.xx * 2 + f.yy * 3 - round(cx) * 2) % 46
    pixel.paint(img, mask & (band < 4) & (dx < 0.4), glass[2])
    pixel.paint(img, mask & (band > 6) & (band < 9) & (dx < 0.4), glass[1])
    # Rods that meet at the top, and two hoops.
    for k in (-0.98, -0.62, -0.22, 0.22, 0.62, 0.98):
        rib = mask & (np.abs(self_x - k * rx * np.maximum(1 - np.maximum(up, 0) ** 2, 0) ** 0.5) < 0.9)
        pixel.paint(img, rib, WOVEN[3] if k < 0.3 else WOVEN[1])
    for level in (0.36, 0.7):
        hoop = mask & (np.abs(f.yy - (eave - height * level + ry * 0.7 * (1 - level) * (1 - dx.clip(-1, 1) ** 2) ** 0.5)) < 0.6)
        pixel.paint(img, hoop, WOVEN[2])
    rim = mask & ~(pixel.shift(mask, 0, -1) & pixel.shift(mask, 0, -2))
    pixel.paint(img, rim, WOVEN[3])
    pixel.paint(img, mask & ~pixel.shift(mask, 0, -1), WOVEN[1])
    pixel.paint(img, mask & ~(pixel.shift(mask, 1, 0) & pixel.shift(mask, 0, 1)), WOVEN[3])
    pixel.paint(img, mask & ~pixel.shift(mask, -1, 0), r[0])
    return f.layer(img)


def seedhouse(night: bool) -> np.ndarray:
    """The Seedhouse: a round shop under a roof of glass, with trays of seedlings along its wall."""
    f = Hut(7, 7, night, 55)
    cx = 56
    layers = [f.drum(cx, 60, 110, 42, 8, REED_GREY), glass_dome(f, cx, 14, 62, 47, 9), f.knot(cx, 9, FRESH_LEAF, "orchid"), f.post(15.5, 62, 105, 5, 0, -1), f.post(96.5, 62, 105, 5, 0, 1), f.doorway(56, 109, 15, 25, "verdigris")]
    # A board with a seedling over the door.
    sign = f.blank()
    pixel.rect(sign, 46, 70, 21, 11, WOVEN[3])
    pixel.rect(sign, 46, 70, 21, 1, WOVEN[4])
    pixel.rect(sign, 46, 80, 21, 1, WOVEN[1])
    pixel.grid(sign, 51, 71, "..gg...gg..\n.gGGg.gGGg.\n..gggsggg..\n.....s.....\n.....s.....\n....bbb....\n...bbbbb...", {"g": FERN[1], "G": FERN[2], "s": FERN[1], "b": EARTH_CRAYON})
    layers.append(f.layer(sign))
    for x, y, look in ((20, 80, 0), (20, 94, 1), (72, 80, 2), (72, 94, 3)):
        layers.append(f.seed_shelf(x, y, look))
    return f.done(layers, (62, 107.5, 50, 5))


HOUSES = {"round_house": round_house, "two_huts": two_huts, "stacked_house": stacked_house, "porch_house": porch_house, "little_house": little_house,
          "joss_house": joss_house, "seedhouse": seedhouse}
