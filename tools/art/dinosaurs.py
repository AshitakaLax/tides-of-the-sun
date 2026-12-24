"""Kate's golden dinosaurs: memories that amber has kept, running once more. They glow, so they are drawn in the
light of amber alone: a dark rim, a pale body with darker stripes, and the legs of the far side in shade.

All of them face left. A beast stands with its feet on (x, y); `size` 1 is the size its points are written in,
and `step` from 0 to 1 is one round of its run.
"""

from __future__ import annotations

import math

import numpy as np

import pixel
import steady
from palette import RAMPS
from rig import Point, Rig

GLOW = RAMPS["amber_glow"]
LINE, RIM, LOW, PALE, GLINT = GLOW


def spline(points: list[Point], per: int = 7) -> list[Point]:
    """A round closed line through all the points."""
    out, n = [], len(points)
    for i in range(n):
        a, b, c, d = (points[(i + k - 1) % n] for k in range(4))
        for k in range(per):
            t = k / per
            out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t * t * t)
                             for j in (0, 1)))
    return out


class Beast:
    """One animal on a picture. Parts are masks; those in `back` lie behind and are darker."""

    def __init__(self, img: np.ndarray, x: float, y: float, size: float = 1.0, turn: float = 0.0) -> None:
        self.img, self.x, self.y, self.size, self.turn = img, x, y, size, math.radians(turn)
        self.h, self.w = img.shape[:2]
        self.rig = Rig(self.w, self.h)
        self.near = self.none()
        self.back: list[np.ndarray] = []
        self.marks = self.none()  # stripes
        self.lines = self.none()  # creases

    def none(self) -> np.ndarray:
        return np.zeros((self.h, self.w), bool)

    def at(self, p: Point, pivot: Point = (0, 0), turn: float = 0.0) -> Point:
        """From the animal's own points to the picture, turned around `pivot` first and around its feet after that."""
        x, y = p
        if turn:
            a = math.radians(turn)
            dx, dy = x - pivot[0], y - pivot[1]
            x, y = pivot[0] + dx * steady.cos(a) - dy * steady.sin(a), pivot[1] + dx * steady.sin(a) + dy * steady.cos(a)
        c, s = steady.cos(self.turn), steady.sin(self.turn)
        return self.x + (x * c - y * s) * self.size, self.y + (x * s + y * c) * self.size

    def shape(self, points: list[Point], pivot: Point = (0, 0), turn: float = 0.0, sharp: bool = False) -> np.ndarray:
        spots = [self.at(p, pivot, turn) for p in points]
        return pixel.poly(self.w, self.h, spots if sharp else spline(spots))

    def limb(self, points: list[Point], widths: list[float], pivot: Point = (0, 0), turn: float = 0.0) -> np.ndarray:
        return self.rig.limb_mask([self.at(p, pivot, turn) for p in points], [max(1.0, w * self.size) for w in widths])

    def line(self, a: Point, b: Point, pivot: Point = (0, 0), turn: float = 0.0) -> np.ndarray:
        return self.rig.stroke(self.at(a, pivot, turn), self.at(b, pivot, turn))

    def stripes(self, spots: list[tuple[Point, Point]], wide: float = 3.0) -> None:
        for a, b in spots:
            self.marks |= self.limb([a, b], [wide, 0.6])

    def paint(self) -> None:
        """Far legs first, then the body in one piece."""
        for mask in self.back:
            pixel.paint(self.img, pixel.grow(mask) & ~mask, RIM)
            pixel.paint(self.img, mask, LOW)
            pixel.paint(self.img, mask & ~pixel.shift(mask, -1, 0), RIM)
        body(self.img, self.near, self.marks, self.lines, 2 if self.size > 0.75 else 1)

    def eye(self, p: Point, pivot: Point = (0, 0), turn: float = 0.0, big: bool = True, shut: bool = False) -> None:
        x, y = (round(v) for v in self.at(p, pivot, turn))
        if shut:  # a smile
            for dx, dy in ((-1, 0), (0, -1), (1, 0)):
                pixel.put(self.img, x + dx, y + dy, LINE)
            return
        pixel.rect(self.img, x - 1, y - 1, 2 + big, 2 + big, LINE)
        pixel.put(self.img, x, y - 1, "#ffffff")


def body(img: np.ndarray, mask: np.ndarray, marks: np.ndarray, lines: np.ndarray, thick: int) -> None:
    """A glowing solid: rim, pale skin, a shaded underside, stripes, and light along the back."""
    pixel.paint(img, pixel.grow(mask) & ~mask, RIM)
    pixel.paint(img, mask, PALE)
    under = mask & ~(pixel.shift(mask, 0, -thick) & pixel.shift(mask, -thick, 0))
    yy, xx = np.indices(mask.shape)
    under |= mask & ~pixel.shift(mask, 0, -thick * 2) & ((xx + yy) % 2 == 0)  # the two shades meet in broken rows
    pixel.paint(img, marks & mask, LOW)
    pixel.paint(img, under, LOW)
    top = mask & ~(pixel.shift(mask, 0, thick) & pixel.shift(mask, thick, 0)) & ~under
    pixel.paint(img, top & ~marks, GLINT)
    pixel.paint(img, lines & mask, RIM)


def leg(b: Beast, hip: Point, foot: Point, knee: float, widths: list[float], toe: float = 5.0, far: bool = False) -> None:
    """A thick leg with one bend. `knee` pushes the middle to the left (negative) or right."""
    mid = ((hip[0] + foot[0]) / 2 + knee, (hip[1] + foot[1]) / 2)
    mask = b.limb([hip, mid, (foot[0], foot[1] - widths[2] / 2)], widths)
    mask |= b.shape([(foot[0] - toe, foot[1]), (foot[0] - toe * 0.8, foot[1] - 3.4), (foot[0], foot[1] - 6), (foot[0] + widths[2] / 2, foot[1] - 4), (foot[0] + widths[2] / 2, foot[1])], sharp=True)
    if far:
        b.back.append(mask)
    else:
        b.near |= mask


def gait(step: float, reach: float, lift: float) -> Point:
    """Where a foot is at that moment: on the ground it goes back, in the air it comes forward."""
    a = step * 2 * math.pi
    return float(-steady.cos(a) * reach), -max(0.0, float(steady.sin(a))) * lift


def triceratops(img: np.ndarray, x: float, y: float, size: float = 1.0, step: float | None = None, head: float = 0.0, turn: float = 0.0, glad: bool = False) -> Beast:
    """120 long, 70 high. `head` turns the head around the neck: negative lowers the horns to the ground."""
    b = Beast(img, x, y, size, turn)
    run = step is not None
    feet = [gait((step or 0) + p, 13, 10) if run else (0.0, 0.0) for p in (0, 0.45, 0.55, 0.05)]
    leg(b, (-6, -26), (-6 + feet[0][0], feet[0][1]), -2, [13, 10, 9], far=True)
    leg(b, (38, -28), (38 + feet[1][0], feet[1][1]), 3, [15, 10, 9], far=True)
    b.near |= b.shape([(-22, -48), (-6, -55), (14, -57), (32, -50), (46, -37), (60, -27), (80, -22), (62, -18), (46, -18), (30, -16), (10, -13), (-10, -14), (-24, -24), (-28, -38)])
    leg(b, (-15, -26), (-17 + feet[2][0], feet[2][1]), -2, [15, 12, 10])
    leg(b, (29, -30), (27 + feet[3][0], feet[3][1]), 4, [22, 13, 10])
    b.stripes([((-4, -56), (0, -36)), ((8, -58), (12, -38)), ((20, -56), (23, -38)), ((32, -51), (34, -36)), ((44, -40), (44, -28)), ((55, -31), (54, -22))], 5)
    b.lines |= b.line((20, -28), (19, -17)) | b.line((-22, -26), (-23, -14))
    b.paint()
    horned_head(b, head, glad)
    return b


def horned_head(b: Beast, head: float, glad: bool = False, pivot: Point = (-21, -36)) -> None:
    """The far horn, then the frill, then the face over it."""
    img, thick = b.img, 2 if b.size > 0.75 else 1
    at = lambda px, py: (pivot[0] + px, pivot[1] + py)
    far = b.limb([at(-10, -17), at(-22, -25), at(-32, -37)], [6, 4, 1], pivot, head)
    pixel.paint(img, pixel.grow(far) & ~far, RIM)
    pixel.paint(img, far, LOW)
    frill = b.shape([at(1, 12), at(10, 2), at(14, -12), at(10, -27), at(-1, -33), at(-13, -27), at(-17, -12), at(-12, 4)], pivot, head)
    for px, py in ((8, 6), (13.5, -3), (15, -13), (13.5, -23), (7, -31), (-2, -34.5), (-11, -31)):
        frill |= b.limb([at(px, py), at(px, py)], [6, 6], pivot, head)
    inner = b.shape([at(1, 5), at(7, -2), at(9, -12), at(6, -23), at(-2, -27), at(-10, -22), at(-12, -10), at(-8, 2)], pivot, head)
    body(img, frill, b.none(), b.none(), thick)
    pixel.paint(img, inner & ~pixel.shift(inner, -1, -1), RIM)
    pixel.paint(img, inner & pixel.shift(inner, -1, -1), LOW)
    for px, py in ((8, -10), (4, -22), (-4, -26)):
        pixel.paint(img, b.limb([at(-4, -6), at(px, py)], [1, 3.4], pivot, head) & inner, PALE)
    face = b.shape([at(-6, -18), at(-16, -13), at(-26, -5), at(-34, 3), at(-39, 11), at(-33, 13), at(-24, 11), at(-14, 14), at(-3, 9), at(1, -4)], pivot, head)
    marks = b.limb([at(-4, 4), at(-14, 8)], [5, 2], pivot, head) | b.limb([at(-36, 8), at(-36, 14)], [5, 4], pivot, head)
    mouth = b.line(at(-35, 10), at(-22, 7), pivot, head) | b.line(at(-22, 7), at(-17, 4 if glad else 8), pivot, head)
    body(img, face, marks, mouth, 1)
    for spots, wide in (([at(-13, -14), at(-26, -19), at(-39, -31)], [5.6, 4.4, 1]), ([at(-29, -3), at(-33, -8), at(-35, -14)], [6, 4, 1])):
        horn = b.limb(spots, wide, pivot, head)
        pixel.paint(img, pixel.grow(horn) & ~horn, RIM)
        pixel.paint(img, horn, GLINT)
        pixel.paint(img, horn & ~pixel.shift(horn, 0, -1), PALE)
    b.eye(at(-15, -4), pivot, head, b.size > 0.75, glad)


def rex(img: np.ndarray, x: float, y: float, size: float = 1.0, step: float = 0.0, turn: float = 0.0, jaw: float = 1.0) -> Beast:
    """150 long, 88 high, leaning into its run with the mouth open."""
    b = Beast(img, x, y, size, turn)
    for phase, far in ((0.5, True), (0.0, False)):
        dx, dy = gait(step + phase, 19, 16)
        hip, foot = (13, -42), (6 + dx, dy)
        knee = (2 + dx * 0.45, -25 + dy * 0.5)
        ankle = (foot[0] + 9, foot[1] - 11)
        mask = b.limb([hip, knee], [24, 12]) | b.limb([knee, ankle, (foot[0] + 1, foot[1] - 2.5)], [12, 7, 6])
        mask |= b.shape([(foot[0] - 9, foot[1]), (foot[0] - 7, foot[1] - 4), (foot[0], foot[1] - 6), (foot[0] + 5, foot[1] - 3), (foot[0] + 4, foot[1])], sharp=True)
        if far:
            b.back.append(mask)
        else:
            b.near |= mask
    sway = float(steady.sin(step * 2 * math.pi)) * 4
    b.near |= b.shape([(-34, -72), (-22, -70), (-6, -62), (14, -60), (34, -56), (56, -57 + sway * 0.5), (88, -68 + sway), (60, -47 + sway * 0.5), (36, -38), (18, -30), (0, -27), (-14, -34), (-26, -46), (-36, -56)])
    b.near |= b.limb([(-18, -44), (-27, -38), (-32, -43)], [8, 5, 4])
    b.stripes([((-18, -70), (-14, -54)), ((-5, -65), (-1, -48)), ((8, -63), (12, -46)), ((21, -61), (24, -46)), ((34, -58), (36, -44)), ((47, -58), (47, -47)), ((60, -60), (58, -51))], 5)
    b.lines |= b.line((3, -30), (12, -24)) | b.line((-24, -36), (-18, -39))
    b.paint()
    at = lambda px, py: (-32 + px, -64 + py)
    low = b.shape([at(4, 8), at(-8, 9), at(-20, 9), at(-33, 7), at(-32, 3), at(-18, 3), at(-4, 0)], at(-2, 2), -16 * jaw)
    body(img, low, b.none(), b.none(), 1)
    gape = b.shape([at(-4, 1), at(-30, -3), at(-32, 6 + 6 * jaw), at(-14, 6 + 5 * jaw)], sharp=True)
    pixel.paint(img, gape & (img[..., 3] == 0), RIM)
    skull = b.shape([at(8, -4), at(4, -14), at(-6, -20), at(-20, -19), at(-32, -16), at(-38, -9), at(-37, -2), at(-28, -1), at(-16, 1), at(-6, 4), at(4, 6)])
    body(img, skull, b.limb([at(-2, -16), at(0, -6)], [5, 1]) | b.limb([at(-12, -19), at(-11, -12)], [4, 1]), b.none(), 2 if size > 0.75 else 1)
    for k in range(4):  # teeth, round as a child would draw them
        px, py = b.at(at(-31 + k * 6, -0.4 + k * 0.5))
        pixel.rect(img, round(px), round(py), 2, 2 if size > 0.6 else 1, "#ffffff")
    b.eye(at(-13, -11), big=size > 0.75)
    nose = b.at(at(-34, -11))
    pixel.put(img, round(nose[0]), round(nose[1]), RIM)
    return b


def raptor(img: np.ndarray, x: float, y: float, size: float = 1.0, step: float = 0.0, turn: float = 0.0, reach: float = 0.0) -> Beast:
    """60 long, 34 high: all tail, feathers and appetite. `reach` 1 throws both feet and arms forward."""
    b = Beast(img, x, y, size, turn)
    for phase, far in ((0.5, True), (0.0, False)):
        dx, dy = gait(step + phase, 11, 8)
        foot = (1 + dx, dy)
        if reach:
            foot = (-13 - (2 if far else 0), -6 + (4 if far else 0))
        knee = (-4 + dx * 0.5 - reach * 3, -11 + dy * 0.5)
        ankle = (foot[0] + 5, foot[1] - 5 - reach * 2)
        mask = b.limb([(4, -17), knee], [9, 5]) | b.limb([knee, ankle, (foot[0], foot[1] - 1)], [4.4, 3, 3]) | b.limb([(foot[0] - 4, foot[1] - 1), foot], [2, 2.6])
        mask |= b.limb([(foot[0] - 1, foot[1] - 2), (foot[0] - 3, foot[1] - 5)], [2, 1])
        if far:
            b.back.append(mask)
        else:
            b.near |= mask
    sway = float(steady.sin(step * 2 * math.pi)) * 2
    b.near |= b.shape([(-9, -23), (0, -23), (10, -20), (22, -20 + sway * 0.4), (38, -24 + sway), (22, -16 + sway * 0.4), (10, -12), (1, -9), (-7, -12), (-11, -17)])
    for tx, ty in ((38, -30), (45, -29), (49, -25), (46, -21), (39, -19)):  # tail feathers, open like a fan
        b.near |= b.limb([(31, -22 + sway * 0.7), (tx, ty + sway)], [3.4, 1.6])
    b.near |= b.limb([(-7, -18), (-12, -24), (-15, -29)], [9, 6.4, 6])
    hand = (-17 - reach * 5, -12 - reach * 5)
    arm = b.limb([(-7, -16), (-10, -11 - reach * 3), hand], [4.4, 3.4, 2.4])
    fan = b.shape([(-9, -12), hand, (-13, -7 - reach * 4), (-5, -7)], sharp=True)
    b.stripes([((-3, -24), (-1, -16)), ((4, -23), (6, -15)), ((11, -21), (12, -14)), ((19, -21), (19, -16)), ((27, -23), (26, -18))], 2.6)
    b.paint()
    for mask, color in ((fan, LOW), (arm, PALE)):
        pixel.paint(img, pixel.grow(mask) & ~mask, RIM)
        pixel.paint(img, mask, color)
    at = lambda px, py: (-14 + px, -29 + py)
    low = b.shape([at(1, 3), at(-7, 4), at(-14, 5), at(-13, 2.4), at(-4, 1)])
    body(img, low, b.none(), b.none(), 1)
    crest = b.shape([at(-3, -5), at(4, -10), at(3, -6), at(9, -8), at(5, -3), at(8, -2), at(2, 1)], sharp=True)
    pixel.paint(img, pixel.grow(crest) & ~crest, RIM)
    pixel.paint(img, crest, LOW)
    skull = b.shape([at(4, 0), at(1, -5), at(-6, -5.4), at(-14, -3), at(-16, 0), at(-8, 1.6), at(1, 3)])
    body(img, skull, b.none(), b.none(), 1)
    b.eye(at(-4, -2), big=size > 1.2)
    return b


PLATES = ((-24, -31, 7, 10, -26), (-13, -40, 10, 14, -18), (0, -48, 12, 17, -8), (14, -49, 12, 18, 4), (28, -42, 11, 15, 18), (40, -31, 8, 11, 30), (50, -23, 6, 8, 38))


def stegosaurus(img: np.ndarray, x: float, y: float, size: float = 1.0, step: float = 0.0, turn: float = 0.0) -> Beast:
    """125 long, 66 high: a round back with two rows of plates."""
    b = Beast(img, x, y, size, turn)
    feet = [gait(step + p, 10, 8) for p in (0, 0.45, 0.55, 0.05)]
    leg(b, (-12, -20), (-14 + feet[0][0], feet[0][1]), -2, [10, 8, 7], 4, True)
    leg(b, (24, -26), (24 + feet[1][0], feet[1][1]), 2, [14, 9, 8], 4, True)
    for far in (True, False):
        for px, py, wide, high, lean in PLATES:
            px += 6 if far else 0
            mask = b.shape([(px - wide * 0.4, py + 5), (px - wide * 0.7, py - high * 0.45), (px, py - high), (px + wide * 0.7, py - high * 0.45), (px + wide * 0.4, py + 5)], (px, py), lean, True)
            pixel.paint(img, pixel.grow(mask) & ~mask, RIM)
            pixel.paint(img, mask, LOW if far else PALE)
            if not far:
                pixel.paint(img, mask & ~pixel.shift(mask, 1, 1), GLINT)
                pixel.paint(img, mask & ~pixel.shift(mask, -2, 0), LOW)
    b.near |= b.shape([(-52, -17), (-46, -22), (-34, -24), (-20, -34), (-2, -44), (14, -45), (30, -38), (44, -27), (58, -20), (72, -20), (58, -14), (44, -15), (28, -13), (8, -11), (-14, -11), (-30, -14), (-42, -13), (-51, -13)])
    leg(b, (-17, -18), (-18 + feet[2][0], feet[2][1]), -2, [12, 9, 8], 4)
    leg(b, (20, -26), (18 + feet[3][0], feet[3][1]), 3, [19, 11, 8], 4)
    for px, tx, ty in ((62, 66, -32), (68, 76, -31)):
        b.near |= b.limb([(px, -19), (tx, ty)], [4, 1])
    b.stripes([((-12, -40), (-10, -26)), ((-1, -45), (1, -29)), ((11, -46), (12, -30)), ((23, -42), (23, -28)), ((35, -34), (34, -23))], 4)
    b.lines |= b.line((11, -24), (11, -14)) | b.line((-49, -15), (-43, -16))
    b.paint()
    b.eye((-45, -19), big=False)
    return b


def longneck(img: np.ndarray, x: float, y: float, size: float = 1.0, step: float = 0.0, turn: float = 0.0, sway: float = 0.0) -> Beast:
    """The largest, 150 long and 130 high, and the most polite. Its neck swings with every step."""
    b = Beast(img, x, y, size, turn)
    feet = [gait(step + p, 11, 8) for p in (0, 0.45, 0.55, 0.05)]
    leg(b, (-12, -34), (-12 + feet[0][0], feet[0][1]), -2, [16, 12, 11], 4, True)
    leg(b, (32, -34), (33 + feet[1][0], feet[1][1]), 3, [16, 12, 11], 4, True)
    b.near |= b.shape([(-24, -60), (-8, -64), (14, -64), (34, -56), (50, -42), (70, -32), (98, -28), (70, -24), (48, -26), (28, -23), (6, -20), (-14, -22), (-27, -36), (-30, -50)])
    b.near |= b.limb([(-18, -48), (-32, -66), (-40 + sway * 0.4, -88), (-46 + sway, -110), (-54 + sway * 1.2, -120)], [27, 18, 13, 10, 9])
    leg(b, (-20, -34), (-22 + feet[2][0], feet[2][1]), -2, [18, 14, 12], 4)
    leg(b, (24, -36), (22 + feet[3][0], feet[3][1]), 4, [24, 15, 12], 4)
    b.stripes([((-6, -65), (-2, -44)), ((8, -66), (11, -44)), ((22, -62), (24, -43)), ((36, -55), (36, -38)), ((49, -44), (48, -31)),
               ((-24, -70), (-34, -60)), ((-31 + sway * 0.4, -86), (-42 + sway * 0.4, -80)), ((-38 + sway, -104), (-48 + sway, -99))], 5)
    b.lines |= b.line((13, -30), (12, -20)) | b.line((-29, -34), (-30, -20))
    b.paint()
    at = lambda px, py: (-56 + sway * 1.2 + px, -121 + py)
    head = b.shape([at(8, 4), at(7, -5), at(0, -9), at(-8, -6), at(-18, -1), at(-19, 5), at(-8, 7), at(2, 8)])
    body(img, head, b.none(), b.line(at(-18, 3), at(-9, 3)) | b.line(at(-9, 3), at(-6, 1)), 1)
    b.eye(at(-2, -2), big=size > 0.75)
    return b


def pteranodon(img: np.ndarray, x: float, y: float, size: float = 1.0, flap: float = 1.0) -> Beast:
    """75 long. The far wing reaches up and the near one down over the body; `flap` 1 has them wide, 0 half folded."""
    b = Beast(img, x, y, size)
    up, down = 20 + 14 * flap, 12 + 16 * flap
    far = b.shape([(-4, -2), (0, -up * 0.6), (12, -up), (34, -up * 1.1), (24, -up * 0.6), (20, -up * 0.3), (14, 0)], sharp=True)
    pixel.paint(img, pixel.grow(far) & ~far, RIM)
    pixel.paint(img, far, LOW)
    b.near |= b.shape([(-14, -4), (0, -5), (14, -1), (26, 3), (12, 5), (-4, 5), (-14, 3)])
    b.near |= b.shape([(-10, -4), (-2, -13), (-13, -9), (-20, -6), (-40, 1), (-20, 2), (-10, 3)], sharp=True)
    b.paint()
    near = b.shape([(-8, 0), (-6, down * 0.5), (6, down), (32, down * 1.1), (22, down * 0.7), (18, down * 0.35), (12, 1)], sharp=True)
    pixel.paint(img, pixel.grow(near) & ~near, RIM)
    pixel.paint(img, near, PALE)
    pixel.paint(img, near & ~pixel.shift(near, -2, -2), LOW)
    pixel.paint(img, near & ~pixel.shift(near, 1, 0), GLINT)
    for tx, ty in ((22, down * 0.7), (18, down * 0.35)):
        pixel.paint(img, b.line((-4, 3 + down * 0.3), (tx, ty)) & near, LOW)
    b.eye((-17, -2), big=False)
    return b
