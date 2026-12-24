"""Tessa for the status screen: 96x128, on one leg, as on the portrait. She wears the head of her busts."""

from __future__ import annotations

import math

import numpy as np

import make_busts_tessa as tessa
import palette
import pixel
import steady
from make_status import H, W, boot, limb
from portrait import Easel, Mood, Part

R = palette.RAMPS
GOLD, BOW, LILAC, WHITE = R["brass"], R["bow"], R["ribbon"], R["white"]
ICE = {"x": R["cyan"][1], "X": R["cyan"][2], "Y": R["cyan"][3]}
FEATHER = {"O": "#cfeefc", "o": "#7cb8dc"}
SATIN = palette.mix(BOW[3], LILAC[3], 0.5)
for shade, dark in ((SATIN, LILAC[0]), (FEATHER["O"], R["lapel"][0]), (FEATHER["o"], R["lapel"][0])):
    palette.LINE_OF.setdefault(pixel.rgb(shade), dark)

KITTEN = """
..Y......Y.......
..EY....YE.......
.YyYYYYYYyY......
.YYYYYYYYYy......
YYYYYYYYYYyy.....
YYYpYYYpYYyy.....
YYYpYYYpYYyy.....
YEYYYCYYYEyy...Y.
.YYYYYYYYyy...YYy
..CCDcDCCy.....Yy
..cCYcYCcyy....Yy
..YYYYYYYyyy..YYy
..YYYYYYYyyyyYYy.
..YYyXYYyyyyyYy..
..YYyXYYyyyyyy...
"""
STAR = """
O.....5.....O
OO...445...OO
oOO..444..OOo
oOOO44443OOOo
.oO4444443Oo.
4444444444333
.444p444p433.
..44e4M4e33..
..444444433..
..444333443..
.443.....333.
.4.........3.
"""
# Her far hand from the back, around the wand; the near one is open.
GRIP = """
.999.....
998AAaa..
998Sa.Aa.
988AAaaS.
788Sa.Aa.
788AAaaS.
.78faaf..
..77ff...
"""
PALM = """
......Aa..Aa..
......Aaa.Aa..
.999..Aaa.aa..
9988AAaaaaaa..
9988aaaaaaa.Aa
8888afaaaaaaaa
7888affaaaaf..
.777.ffffff...
"""
CRYSTAL = """
..Y..
.YYX.
YYXXx
YXXXx
.XXx.
.343.
"""
GUARD = """
44.......33
343..4..342
.334YXx332.
..33XXx32..
...33322...
"""
WING = """
4.......
4543....
.24443..
.45443..
..24443.
..45443.
...2433.
....33..
"""
FLIPPED_WING = "\n".join(row[::-1] for row in WING.strip("\n").split("\n"))
JEWEL = """
.11.
1Yx1
1Xx1
.11.
"""
PATCH = """
....XX
.XXXYX
XYYYYX
.XXYYX
..XXX.
"""
PINK_BOW = """
DE...EED
DDD.EDDC
DDCcDDCC
.CC.DCC.
DC...DCC
D.....CC
"""
BOTTLES = """
.8..8..
.7..7..
YXx454.
XXx343.
XXx.3..
"""


def ribbon(e: Easel, points: list[tuple], start: float, end: float, turns: float, wide: float = 4.4, phase: float = 0) -> np.ndarray:
    """A satin ribbon that turns as it flies and is narrow at both ends. `start` and `end` are places on its
    way from pink to lilac."""
    line = e.curve(points, closed=False)
    tones = (BOW[1], BOW[2], BOW[3]), (LILAC[2], SATIN, LILAC[3]), (LILAC[1], LILAC[2], LILAC[3])
    runs: list[tuple[tuple[str, str], list[tuple]]] = []  # its tones, and points of its middle with the way up and half its width
    for i, (x, y) in enumerate(line):
        t = i / (len(line) - 1)
        (ax, ay), (bx, by) = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        long = math.hypot(bx - ax, by - ay) or 1
        face = steady.cos(t * turns * math.pi + phase)
        half = (0.8 + abs(face) * wide / 2) * min(1, 0.3 + t * 7, 0.2 + (1 - t) * 7)
        shade, base, light = tones[min(2, int((start + (end - start) * t) * 3))]
        look = (base, light) if face > 0 else (shade, base)
        spot = x, y, (by - ay) / long, -(bx - ax) / long, half
        if not runs or runs[-1][0] != look:
            if runs:
                runs[-1][1].append(spot)
            runs.append((look, []))
        runs[-1][1].append(spot)
    img = pixel.new(e.w, e.h)
    for (base, light), spots in runs:
        body = pixel.poly(e.w, e.h, [(x + nx * h, y + ny * h) for x, y, nx, ny, h in spots] + [(x - nx * h, y - ny * h) for x, y, nx, ny, h in reversed(spots)])
        pixel.paint(img, body, base)
        pixel.paint(img, body & ~(pixel.shift(body, 0, 1) & pixel.shift(body, 1, 0)), light)
    return e.layer(img)


def wand(e: Easel) -> list[np.ndarray]:
    """A short shaft with a spiral, gold at both ends, a crystal at each tip."""
    low, top = (20, 72), (6.6, 23)
    shaft = Part(e, "bow", e.limb_mask([low, top], [3.4, 3.4]), 4)
    for i in range(14):
        x, y = low[0] + (top[0] - low[0]) * i / 13, low[1] + (top[1] - low[1]) * i / 13
        shaft.fill(e.stroke((x - 2.4, y + 1.6), (x + 2.4, y - 1.6)), 1 if i % 2 else 2)
    shaft.rim(1, 1, 0)
    caps = [Part(e, "brass", e.limb_mask([a, b], [5, 4.4])).rim(1, 1, 0).rim(3, -1, 0).layer() for a, b in (((8, 28), (6.4, 22)), ((20.4, 73), (19, 68)))]
    return [shaft.layer(), *caps, e.stamp(CRYSTAL, 3, 14, True, ICE), e.stamp("YXXx\nYXx.\n.X..", 19, 74, True, ICE), e.stamp(GUARD, 8.4, 46, True, ICE)]


def raised_boot(e: Easel) -> list[np.ndarray]:
    """The boot of the leg that is bent back: the shin lies level, the toe points down."""
    foot = e.part("leather", (68, 103.4), (76, 103), (80.4, 105.4), (82, 109, 0), (81, 118), (79.4, 122.4), (75, 122.8), (73, 119), (73.6, 113.6), (68, 113))
    foot.rim(1, 1, 0).rim(1, 2, 0).rim(3, 0, -1).rim(3, -1, 0)
    foot.pen(0, (81.4, 108), (80, 118), (78, 123))
    foot.pen(1, (74, 116), (80, 117.4))
    foot.pen(GOLD[2], (74, 115), (80, 116.4))
    cuff = e.part("leather", (65.4, 101.4), (69.4, 101.6), (70.6, 108), (69.4, 114.6), (65.4, 115))
    cuff.fill(cuff.mask, 3).rim(2, 1, 0).rim(1, 0, 1)
    return [foot.layer(), cuff.layer(), e.stamp(WING, 72, 97, True), e.stamp(JEWEL, 73, 106, False, ICE)]


def legs(e: Easel) -> list[np.ndarray]:
    stand = limb(e, "white", [(49.6, 97), (49, 106), (50.6, 116)], [9, 7.4, 6])
    bent = limb(e, "white", [(59, 97), (55, 102.4), (67, 104.4)], [9.6, 8.4, 7])
    raised = [pixel.move(layer, 0, -4) for layer in raised_boot(e)]
    return [stand.layer(), *boot(e, 50.6, 115), e.stamp(FLIPPED_WING, 54, 110, True), e.stamp(JEWEL, 50, 117, False, ICE), bent.layer(), *raised]


def skirt(e: Easel) -> list[np.ndarray]:
    """Cream shorts with ruffles under a pink skirt that is open in front."""
    shorts = e.part("cream", (45, 84), (62, 84), (67, 95), (69, 103, 0), (63, 105.4), (56, 104), (49, 106), (42, 103.6), (38, 102, 0), (41, 93))
    for x0, x1 in ((49, 47), (55, 55), (61, 63)):
        shorts.strand(1, 1.6, (x0, 88), (x1, 96), (x1, 104))
    shorts.strand(3, 1.8, (51.6, 88), (51, 95), (51.4, 104))
    shorts.pen(tessa.PINK[3], (41, 98), (50, 100.4), (58, 99), (67, 98.6))
    shorts.pen(1, (40, 100.4), (50, 102.6), (58, 101), (68, 100.8))
    far = e.part("raspberry", (45, 84, 0), (51, 85, 0), (45.6, 94), (40.4, 101.6, 0), (35.6, 98), (31, 97.4, 0), (36.6, 90))
    far.strand(3, 2.4, (44, 86), (39, 92), (34, 97))
    far.strand(1, 2, (49, 87), (44, 94), (40, 101))
    far.pen(tessa.BLUE[3], (31, 96.4), (35.6, 97), (40, 100.6))
    near = e.part("raspberry", (56, 85, 0), (63.4, 84, 0), (72, 89), (80, 94.6, 0), (75, 98.6), (72, 104, 0), (63, 96))
    near.strand(3, 1.8, (60, 86), (66, 94), (73, 101))
    near.strand(1, 3, (66, 86), (73, 92), (78, 96))
    near.pen(tessa.BLUE[3], (71.6, 103), (74.6, 97.8), (79.6, 94))
    return [shorts.layer(), far.layer(), near.layer()]


def arms(e: Easel) -> list[np.ndarray]:
    """The far arm lifts the wand, the near one is out with the palm open."""
    layers = [limb(e, "skin", [(34, 72.6), (24, 68), (17, 61)], [6, 5.4, 4.6]).layer()]
    glove = limb(e, "leather", [(22.4, 66.6), (18, 62)], [6.6, 5.6])
    glove.fill(e.pen((20.6, 69.6), (25, 64)), 3)
    layers += [glove.layer(), *wand(e), e.stamp(GRIP, 12, 55, True), e.stamp(PINK_BOW, 4, 31, True)]
    puff = e.part("cream", (46, 65.4), (39, 65), (33, 68.4), (31, 74), (34, 78.6), (41, 77), (46.4, 74))
    puff.strand(3, 3, (43, 66.4), (37, 67.8), (33.4, 72))
    puff.strand(1, 2, (45, 70), (40, 73), (36, 77.4))
    frill = e.part("cream", (33.6, 67.4), (30.4, 69), (30, 73), (31.4, 77.4), (35, 79.6), (35.4, 77), (32.8, 73))
    frill.fill(frill.mask, 3).rim(1, 1, 0)
    layers += [puff.layer(), frill.layer(), limb(e, "skin", [(68, 77), (75, 82), (81, 83.4)], [6, 5.4, 4.6]).layer(), e.stamp(PALM, 78, 76, True)]
    puff = e.part("cream", (59.6, 64.6), (66, 65.4), (71, 70), (72.4, 76), (68.6, 81), (62.6, 78), (59.6, 73))
    puff.strand(1, 3, (72, 73), (69, 78), (64, 78))
    puff.strand(3, 2.4, (62, 66.6), (66.4, 69), (68.6, 73))
    frill = e.part("cream", (72.4, 73.4), (74.4, 76.4), (72.6, 81), (68.6, 83), (66, 81), (69.6, 78.6))
    frill.fill(frill.mask, 3).rim(1, 0, 1)
    return layers + [puff.layer(), frill.layer()]


def blouse(e: Easel) -> np.ndarray:
    p = e.part("cream", (47, 66, 0), (60, 65, 0), (61.4, 74), (60, 86, 0), (46.6, 86, 0), (45.6, 75))
    p.strand(1, 1.4, (50.6, 74), (50.4, 80), (50, 86))
    p.strand(1, 1.4, (56.4, 74), (56.4, 80), (56, 86))
    p.strand(3, 1.8, (53.4, 74), (53.4, 80), (53, 86))
    return p.layer()


def vest(e: Easel) -> list[np.ndarray]:
    left = e.part("raspberry", (47.6, 64, 0), (43, 65.6), (41.6, 72), (42, 81.4, 0), (48.6, 83, 0), (50, 74))
    left.strand(3, 1.8, (43.6, 67), (43, 73), (43.6, 81))
    right = e.part("raspberry", (59, 62.6, 0), (63.6, 64.6), (65.4, 71), (65, 81.6, 0), (58.4, 83, 0), (57, 74))
    right.strand(1, 3.4, (65, 67), (64.6, 74), (64, 82))
    for p, a, b in ((left, (42, 80.4), (48.6, 82)), (right, (58.4, 82), (65, 80.6))):
        hem = e.pen(a, b)
        p.fill(hem, GOLD[2]).fill(pixel.shift(hem, 0, -1), tessa.BLUE[2]).fill(pixel.shift(hem, 0, -2), tessa.BLUE[1])
    lapel_l = e.part("lapel", (47.4, 62, 0), (43.6, 65), (43, 71, 0), (49.6, 79, 0), (51, 71), (49.6, 65))
    lapel_l.strand(3, 1.4, (46, 65), (45, 70), (48, 75))
    lapel_l.pen(GOLD[3], (47, 62.8), (44, 65.4), (43.4, 71), (49.4, 78.4))
    lapel_r = e.part("lapel", (59.4, 60.4, 0), (63, 63.6), (63.6, 70, 0), (57, 79, 0), (56, 71), (57.6, 64.4))
    lapel_r.strand(1, 1.8, (63, 66), (61, 72), (57.6, 77))
    lapel_r.pen(GOLD[3], (59.6, 61.4), (62.6, 64), (63, 70), (57, 78.4))
    patch = e.stamp(PATCH, 60, 72, False, {"X": WHITE[1], "Y": WHITE[3]})
    return [left.layer(), right.layer(), lapel_l.layer(), lapel_r.layer(), patch, e.stamp(".4.\n444\n.3.", 46, 67), e.stamp(".4.\n444\n.3.", 60, 66)]


def belts(e: Easel) -> list[np.ndarray]:
    """Two belts, bottles, the satchel at her side and the pink ties."""
    ties = [ribbon(e, [(70, 88), (78, 88), (84, 93), (91, 92)], 0, 0.2, 2, 3, 0.3), ribbon(e, [(42, 87), (35, 88), (31, 92), (26, 92)], 0, 0.2, 2, 3, 0.3)]
    belt = Part(e, "leather", e.limb_mask([(45.4, 84.6), (53, 86.4), (62, 85)], [3.6, 3.6, 3.6])).rim(3, 0, -1).rim(1, 0, 1)
    low = Part(e, "leather", e.limb_mask([(43.6, 87.4), (54, 90.4), (65, 90)], [3, 3, 3]), 1).rim(2, 0, -1)
    bag = e.part("leather", (62, 87, 0), (73, 86, 0), (74.6, 91), (73.6, 98, 0), (64, 99, 0), (62.4, 93)).rim(1, 1, 0).rim(1, 0, 1).rim(1, 2, 0)
    flap = e.part("leather", (61.6, 86.4, 0), (73, 85.4, 0), (74.4, 90.4), (68.4, 94.6), (62, 91.6)).rim(3, 0, -1).rim(1, 0, 1).rim(1, 1, 0)
    return [*ties, belt.layer(), low.layer(), e.stamp("3443\n4114\n3223", 51, 85, True), bag.layer(), flap.layer(), e.stamp("454\n343\n.2.", 67, 91, True),
            e.stamp(BOTTLES, 55, 90, True, ICE), e.stamp(PINK_BOW, 36, 83, True)]


def collar(e: Easel) -> list[np.ndarray]:
    neck = e.part("skin", (48, 58, 0), (48.4, 64), (48, 69, 0), (59, 69, 0), (58, 63), (58, 58, 0))
    neck.fill(neck.mask, 1)
    ruffle = e.part("cream", (47.4, 64.4), (47, 67.6), (49, 71), (52, 72.4), (55, 72.6), (58, 70), (59.6, 66), (58.6, 63), (53, 66.4))
    ruffle.fill(ruffle.mask, 3)
    for x in (49.6, 53, 56.4):
        ruffle.strand(1, 1.2, (x, 66.6), (x, 69), (x + 0.4, 72))
    return [neck.layer(), ruffle.layer(), e.stamp(tessa.SMALL_STAR, 51, 69, True)]


def draw_tessa() -> np.ndarray:
    e = Easel(W, H, tessa.INK)
    mood = Mood("open", "high", "huge", bow=-7, extras=("blush",))

    def turn(share: float = 1) -> None:
        e.pose(-mood.bow * share, 20, 14, (33, 50))

    # The ribbon starts at the wand, flies over her head and comes round behind her.
    layers = [ribbon(e, [(9, 30), (12, 17), (21, 9), (30, 12), (40, 10), (56, 5.4), (74, 7), (87, 17.6), (92, 35), (88, 55), (72, 72)], 0, 0.95, 4, phase=0.4),
              ribbon(e, [(46, 82), (24, 80), (7, 88), (4, 102), (15, 114), (34, 121), (46, 116)], 0.2, 1, 3.4)]
    turn(0.6)  # the pigtails lag behind the head
    layers += [tessa.pigtail_far(e), tessa.ends(e, True), tessa.pigtail_near(e), tessa.ends(e, False)]
    turn()
    layers.append(tessa.back(e))
    e.pose()
    layers += legs(e)
    layers += [pixel.move(layer, 0, -4) for layer in [*skirt(e), blouse(e), *arms(e), *vest(e), *belts(e), *collar(e)]]
    turn()
    layers += tessa.head(e) + [e.stamp(tessa.NOSE, 21, 37)] + tessa.LOOK.draw(e, mood) + tessa.bows(e)
    e.pose()
    fur = {"X": WHITE[1], "y": palette.mix(WHITE[1], WHITE[2], 0.4), "Y": WHITE[3], "E": BOW[2], "C": tessa.PINK[2], "c": tessa.PINK[0], "D": tessa.PINK[3]}
    layers += [e.stamp(KITTEN, 5, 111, True, fur), e.stamp(STAR, 82, 21, True, FEATHER)]
    out = pixel.stack(layers, palette.LINE_OF)
    for x, y in ((3, 60), (93, 65), (41, 17), (28, 22), (30, 107), (88, 106)):
        pixel.over(out, e.dots([(x + dx, y + dy, LILAC[3]) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))] + [(x, y, "#ffffff")]))
    return out


def main() -> None:
    pixel.save(draw_tessa(), "characters/tessa/status.png")


if __name__ == "__main__":
    main()
