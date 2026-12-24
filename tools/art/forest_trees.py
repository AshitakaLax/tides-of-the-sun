"""The trees of Mistwood Isle: giants on buttress roots, the hollow tree, tree ferns, and crowns seen from above
that break the even roof of the jungle. Used by make_tiles_mistwood.py.

Only the lowest row of a tree is solid. Its crown is kept high and its trunk slim enough that somebody who
walks behind it can always be seen again after a step.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from rig import Rig
from shipwright import chance, crown, ground_shadow

RAMP, mix = palette.RAMPS, palette.mix
LINE = palette.LINE_OF
MOSSY, ORCHID, BARK = RAMP["mossy"], RAMP["orchid"], RAMP["jungle_bark"]
Point = tuple[float, float]


# Parts ---------------------------------------------------------------------------------------------

def grain(img: np.ndarray, ramp: list[str], seed: int, top: int = 0) -> None:
    """Long cracks in bark, and moss on the side of the light."""
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    solid = (img[..., 3] == 255) & (yy >= top)
    base = (img[..., :3] == np.array(pixel.rgb(ramp[2]))).all(axis=2)
    pixel.paint(img, solid & base & (chance(xx, yy // 5, seed) < 34), ramp[1])
    pixel.paint(img, solid & base & (chance(xx, yy // 4, seed + 1) < 14), ramp[3])


def moss_on(img: np.ndarray, spots: list[tuple[float, float, float, float]], seed: int) -> None:
    """Cushions of moss on something solid: x, y, half width, half height."""
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    solid = img[..., 3] == 255
    rough = chance(xx, yy, seed) / 255 * 0.7
    for cx, cy, rx, ry in spots:
        far = ((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / ry) ** 2 + rough
        pixel.paint(img, solid & (far < 1.25), mix(MOSSY[0], MOSSY[1], 0.6))
        pixel.paint(img, solid & (far < 0.95), MOSSY[1])
        pixel.paint(img, solid & (far < 0.75) & (yy + 0.5 < cy + ry * 0.2), MOSSY[2])


def liana(f: Rig, a: Point, b: Point, sag: float, ramp: list[str], leaves: int = 0) -> np.ndarray:
    """A vine between two points, or straight down with a bend. Every so many pixels it has a leaf."""
    img = pixel.new(f.w, f.h)
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]), abs(sag) * 2)) + 2
    for i in range(n + 1):
        t = i / n
        x = a[0] + (b[0] - a[0]) * t + (sag * 4 * t * (1 - t) if abs(b[0] - a[0]) < 6 else 0)
        y = a[1] + (b[1] - a[1]) * t + (sag * 4 * t * (1 - t) if abs(b[0] - a[0]) >= 6 else 0)
        px, py = round(x), round(y)
        pixel.put(img, px, py, ramp[2] if i % 4 else ramp[3])
        if leaves and i % leaves == leaves // 2:
            side = 1 if i // leaves % 2 else -1
            pixel.put(img, px + side, py, ramp[3])
            pixel.put(img, px + 2 * side, py + 1, ramp[2])
    return img


def root(f: Rig, top: Point, foot: Point, high: float, thick: float, ramp: str, shade: int) -> np.ndarray:
    """A buttress: a plank of living wood that sweeps from the trunk down to the ground."""
    (x0, y0), (x1, y1) = top, foot
    side = 1 if x1 > x0 else -1
    crest = []
    for i in range(9):
        t = i / 8
        crest.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * (1 - float(steady.power(1 - t, high)))))
    points = crest + [(x1 + side * 1.5, y1), (x1, y1 + 1.5), (x1 - side * thick, y1 + 1), (x0, y1 - 1)]
    mask = pixel.poly(f.w, f.h, points)
    r = RAMP[ramp]
    img = pixel.new(f.w, f.h)
    base = (r[2], mix(r[2], r[1], 0.5), r[1])[shade]
    pixel.paint(img, mask, base)
    ridge = mask & ~pixel.shift(mask, 0, 1)
    pixel.paint(img, ridge | (mask & pixel.shift(ridge, 0, 1) & (side < 0)), (r[3], r[2], mix(r[2], r[1], 0.5))[shade] if side < 0 or shade else r[3])
    under = mask & ~(pixel.shift(mask, 0, -1) & pixel.shift(mask, -1, 0))
    pixel.paint(img, under & ~ridge, r[1] if shade < 2 else r[0])
    for i in (3, 5):
        a, b = crest[i], (x1 - side * thick * 0.6, y1 - 1)
        pixel.paint(img, f.stroke((a[0] - side, a[1] + 3), b) & mask & ~ridge, mix(r[1], base, 0.4))
    return f.layer(img)


def blossoms(img: np.ndarray, spots: list[tuple[int, int]]) -> None:
    """Orchids that sit on a branch, two leaves below each."""
    for x, y in spots:
        pixel.grid(img, x, y, "a.a.\nabca\n.ab.\ng.gg\n.gg.", {"a": ORCHID[3], "b": ORCHID[2], "c": ORCHID[4], "g": MOSSY[1]})


def shine(head: np.ndarray, ramp: str, seed: int) -> None:
    """Single big leaves that catch the light, so that a crown is not only foam."""
    r = RAMP[ramp]
    h, w = head.shape[:2]
    lit = (head[..., :3] == np.array(pixel.rgb(r[3]))).all(axis=2)
    for i in range(h * w // 110):
        x, y = int(chance(i, 1, seed)) * w // 256, int(chance(i, 2, seed)) * h // 256
        if lit[min(y + 1, h - 1), min(x + 1, w - 1)]:
            pixel.grid(head, x, y, ".aa\nabb\n.c.", {"a": r[4], "b": r[3], "c": r[2]})


def joined(trunk: list[np.ndarray], head: np.ndarray, extra: list[np.ndarray] = ()) -> np.ndarray:
    return pixel.stack(trunk + [pixel.inner_line(head, LINE)] + [pixel.inner_line(e, LINE) for e in extra], LINE)


# Giants --------------------------------------------------------------------------------------------

def ceiba() -> np.ndarray:
    """The giant of the island: a pale, smooth trunk on five buttresses, and a wide flat crown in storeys."""
    f = Rig(80, 96)
    b = "ceiba_bark"
    trunk = [root(f, (36, 62), (20, 86), 2.4, 6, b, 2), root(f, (45, 62), (62, 87), 2.4, 6, b, 2),
             f.limb([(40, 88), (40, 60), (41, 40), (40, 28)], [13, 10.5, 9, 8], b, dark=2),
             f.limb([(40, 42), (24, 27)], [5.6, 3.4], b), f.limb([(41, 42), (58, 26)], [5.4, 3.2], b), f.limb([(40, 36), (48, 18)], [4, 2.6], b),
             root(f, (36, 58), (11, 91), 2.8, 8, b, 0), root(f, (45, 58), (70, 92), 2.8, 8, b, 1), root(f, (39, 72), (29, 94), 2.0, 7, b, 0)]
    for i, layer in enumerate(trunk[2:3]):
        grain(layer, RAMP[b], 4 + i, 30)
    moss_on(trunk[2], [(37, 72, 4, 7), (42, 54, 3, 4)], 3)
    moss_on(trunk[6], [(24, 84, 7, 3)], 5)
    head = crown(80, 96, [(40, 10, 10), (24, 13, 10), (57, 13, 10), (10.5, 21, 9.5), (69.5, 21, 9.5), (40, 18, 13), (23, 23, 11), (57, 23, 11),
                          (12, 29, 7.6), (68, 29, 7.6), (32, 31, 8.4), (49, 31, 8.6), (40, 34, 7)], "ceiba_leaf", 12)
    shine(head, "ceiba_leaf", 3)
    vines = [liana(f, (17, 34), (18, 62), 1.4, RAMP["ceiba_leaf"], 5), liana(f, (61, 33), (60, 56), -1.2, RAMP["ceiba_leaf"], 5), liana(f, (29, 38), (28, 52), 0.8, RAMP["ceiba_leaf"], 4)]
    out = joined(trunk, head, vines)
    blossoms(out, [(30, 40), (52, 38)])
    return ground_shadow(out, 46, 93, 32, 3)


def fig() -> np.ndarray:
    """A strangler fig: a cage of roots grown together around a tree that is long gone, and a dark, heavy crown
    from which air roots hang."""
    f = Rig(80, 96)
    b = "jungle_bark"
    strands = [((33, 34), (24, 60), (21, 80), (13, 92)), ((46, 34), (56, 58), (58, 80), (67, 92)), ((36, 32), (31, 56), (33, 76), (26, 93)),
               ((44, 32), (50, 54), (46, 76), (54, 93)), ((40, 30), (43, 50), (37, 70), (40, 94)), ((37, 34), (40, 48), (52, 66), (48, 93)),
               ((43, 36), (35, 52), (26, 72), (33, 94))]
    dark = f.limb([(40, 92), (40, 60), (40, 34)], [22, 15, 12], b, lit=0, dark=0)
    hollow = dark[..., 3] == 255
    pixel.paint(dark, hollow, BARK[0])
    trunk = [dark] + [f.limb(list(s), [4.6, 5.4, 5, 3.4] if i % 2 else [5, 6, 5.4, 3.8], b, dark=2) for i, s in enumerate(strands)]
    for i, layer in enumerate(trunk[1:]):
        grain(layer, BARK, 20 + i, 30)
    moss_on(trunk[1], [(22, 74, 4, 6)], 2)
    moss_on(trunk[7], [(29, 66, 3, 6)], 9)
    head = crown(80, 96, [(28, 13, 10), (51, 14, 10), (13, 20, 10), (67, 20, 10.5), (40, 17, 13), (9.5, 29, 8.5), (71, 30, 8), (26, 27, 11.5), (54, 27, 11.5),
                          (16, 36, 7), (64, 37, 7), (40, 33, 10)], "fig_leaf", 41)
    shine(head, "fig_leaf", 8)
    r = RAMP["jungle_bark"]
    hang = [liana(f, (x, y), (x + dx, y + n), 0.8 * (1 if dx else -1), r) for x, y, dx, n in ((12, 40, 0, 30), (20, 42, 1, 22), (61, 42, -1, 28), (68, 40, 0, 36), (72, 36, 1, 20))]
    out = joined(trunk, head, hang)
    return ground_shadow(out, 45, 93, 33, 3)


def rain_tree() -> np.ndarray:
    """A leaning tree with three arms and separate cushions of leaves. Orchids and ferns live on its branches."""
    f = Rig(80, 80)
    b = "jungle_bark"
    trunk = [root(f, (42, 54), (24, 74), 2.4, 6, b, 1), root(f, (48, 54), (66, 75), 2.4, 6, b, 2),
             f.limb([(45, 76), (43, 58), (36, 44), (38, 30)], [13, 9.4, 7.4, 4.6], b, dark=2), f.limb([(40, 50), (22, 38), (12, 28)], [5.6, 4.4, 2.6], b),
             f.limb([(42, 54), (56, 42), (66, 26)], [6, 4.8, 2.8], b), root(f, (44, 60), (40, 78), 1.7, 6, b, 0)]
    grain(trunk[2], BARK, 7)
    moss_on(trunk[2], [(41, 62, 3.4, 7)], 2)
    moss_on(trunk[3], [(26, 38, 8, 2.4)], 4)
    moss_on(trunk[4], [(54, 41, 6, 2.4)], 6)
    head = crown(80, 80, [(39, 12.5, 10.5), (27, 16, 8.5), (51, 17, 8.6), (38, 23, 9), (13, 22, 10), (23, 28, 8), (8, 30, 6.6), (16, 32, 6), (67, 19, 10), (57, 26, 7.6), (72, 28, 6.4), (64, 30, 7)],
                 "ceiba_leaf", 77)
    shine(head, "ceiba_leaf", 21)
    vines = [liana(f, (22, 40), (47, 46), 8, RAMP["fig_leaf"], 5), liana(f, (10, 35), (11, 56), 1, RAMP["fig_leaf"], 4), liana(f, (68, 34), (67, 50), 1, RAMP["fig_leaf"], 4)]
    out = joined(trunk, head, vines)
    blossoms(out, [(28, 33), (50, 38), (60, 34)])
    return ground_shadow(out, 48, 77, 28, 3)


def frond(f: Rig, start: Point, angle: float, length: float, droop: float, ramp: str, front: bool, wide: float = 5.0) -> np.ndarray:
    """A feathered leaf: a bright spine with leaflets on both sides that grow shorter toward the tip."""
    r = RAMP[ramp]
    a = math.radians(angle)
    img = pixel.new(f.w, f.h)
    points = []
    n = int(length * 1.6)
    for i in range(n + 1):
        t = i / n
        points.append((start[0] + steady.cos(a) * length * t, start[1] + steady.sin(a) * length * t * 0.8 + droop * t * t))
    for i, (x, y) in enumerate(points):
        t = i / n
        reach = wide * steady.power(steady.sin(math.pi * min(1.0, 0.12 + t * 0.9)), 0.7)
        if i % 3 == 0:
            continue
        for k in range(1, int(reach) + 1):
            back = k * 0.55
            sx = 1 if steady.cos(a) >= 0 else -1
            pixel.put(img, round(x - sx * back), round(y + k), r[1] if k > reach * 0.55 or not front else r[2])
            pixel.put(img, round(x - sx * back), round(y - k * 0.8), r[3] if front and k <= reach * 0.7 else r[2])
    for i, (x, y) in enumerate(points):
        pixel.put(img, round(x), round(y), r[4] if front and i % 4 else r[3])
    return pixel.inner_line(img, LINE)


def tree_fern(frame: int = 0) -> np.ndarray:
    """A fern as tall as a house on a slim, scaly stem."""
    f = Rig(64, 80)
    sway = (0, 0.6, 1.0, 0.6)[frame]
    top = (33 + sway, 25)
    stem = f.limb([(30, 77), (31, 58), (33, 40), top], [7, 4.6, 4.2, 4.4], "jungle_bark", dark=2)
    solid = stem[..., 3] == 255
    yy, xx = np.mgrid[0:80, 0:64]
    pixel.paint(stem, solid & ((xx + yy) % 4 == 0) & (yy % 2 == 0), BARK[1])
    pixel.paint(stem, solid & ((xx - yy) % 5 == 0) & (yy % 3 == 0), BARK[3])
    moss_on(stem, [(29, 72, 4, 5)], 1)
    leaves = [frond(f, top, a, n, d, "fern_leaf", front) for a, n, d, front in (
        (-90, 17, 2, False), (205, 27, 17, False), (-25, 27, 18, False), (-120, 22, 5, False), (-60, 22, 6, False),
        (172, 27, 14, True), (8, 27, 15, True), (228, 24, 8, True), (-44, 24, 9, True), (150, 20, 15, True), (32, 20, 16, True), (100, 9, 9, True))]
    curl = f.grid(".aa.\na..a\n.b.a\n..aa\n..a.", {"a": RAMP["fern_leaf"][3], "b": RAMP["fern_leaf"][4]}, top[0] - 1, top[1] - 9)
    out = pixel.stack([stem] + leaves + [curl], LINE)
    return ground_shadow(out, 34, 77, 14, 2.4)


def umbrella_tree() -> np.ndarray:
    """A slim, ringed trunk with leaves like open hands, dark above and nearly white below."""
    f = Rig(64, 96)
    b = "ceiba_bark"
    trunk = [f.limb([(34, 92), (33, 60), (32, 34), (33, 20)], [6, 5, 4.4, 3.4], b, dark=2), f.limb([(32, 46), (18, 34)], [3.4, 2.4], b), f.limb([(33, 40), (48, 28)], [3.4, 2.4], b),
             f.limb([(33, 84), (25, 93)], [3, 2], b), f.limb([(34, 84), (43, 93)], [3, 2], b)]
    solid = trunk[0][..., 3] == 255
    yy, xx = np.mgrid[0:96, 0:64]
    pixel.paint(trunk[0], solid & (yy % 7 == 2), RAMP[b][1])
    moss_on(trunk[0], [(33, 86, 4, 5)], 5)
    r, pale = RAMP["fig_leaf"], RAMP["cloud_leaf"]

    def hand(cx: float, cy: float, size: float, under: bool) -> np.ndarray:
        img = pixel.new(f.w, f.h)
        ramp = pale if under else r
        for k in range(9):
            a = math.radians(-90 + (k - 4) * 38)
            tip = (cx + steady.cos(a) * size, cy + steady.sin(a) * size * 0.72 + 1.5)
            mask = f.limb_mask([(cx, cy), ((cx + tip[0]) / 2, (cy + tip[1]) / 2), tip], [1.6, size * 0.42, 1.8])
            pixel.paint(img, mask & (img[..., 3] == 0), ramp[2] if k % 2 or under else ramp[3])
            pixel.paint(img, f.stroke((cx, cy), tip), ramp[1] if not under else ramp[3])
        pixel.put(img, round(cx), round(cy), ramp[4])
        return pixel.inner_line(img, LINE)

    hands = [(33, 12, 13, False), (14, 24, 11.5, False), (52, 19, 11.5, False), (24, 20, 12, False), (44, 27, 12, False), (13, 36, 10.5, False), (55, 33, 9.5, False), (33, 30, 12, False), (24, 41, 8, True), (42, 39, 7, True)]
    out = pixel.stack(trunk + [hand(*h) for h in hands], LINE)
    return ground_shadow(out, 37, 93, 15, 2.4)


def cloud_tree(variant: int) -> np.ndarray:
    """A crooked tree of the cloud stair, bearded with moss that hangs in the wet air."""
    f = Rig(64, 80)
    b = "jungle_bark"
    if variant == 0:
        trunk = [f.limb([(32, 77), (36, 60), (26, 46), (32, 28)], [12, 7.6, 6.4, 4], b, dark=2), f.limb([(29, 48), (13, 36)], [4.6, 2.8], b), f.limb([(30, 42), (50, 32)], [4.6, 2.8], b),
                 root(f, (30, 64), (17, 76), 2.4, 5, b, 0), root(f, (36, 64), (48, 76), 2.4, 5, b, 1)]
        rounds = [(31, 13, 9.6), (20, 18, 7), (43, 17, 7.6), (31, 23, 7.6), (11, 30, 7.4), (19, 33, 5), (52, 26, 7.4), (45, 30, 5)]
        beards = ((8, 37, 9), (13, 38, 13), (19, 38, 8), (27, 30, 10), (34, 31, 7), (46, 35, 10), (52, 34, 13), (57, 32, 8))
    else:
        trunk = [f.limb([(30, 77), (26, 62), (34, 48), (36, 32)], [11, 7.4, 6, 4], b, dark=2), f.limb([(33, 50), (50, 42)], [4.6, 2.6], b), f.limb([(30, 56), (14, 48)], [4.4, 2.6], b),
                 root(f, (27, 64), (13, 76), 2.4, 5, b, 0), root(f, (32, 64), (45, 76), 2.4, 5, b, 1)]
        rounds = [(37, 16, 10), (26, 21, 7.6), (47, 23, 7.4), (36, 27, 7.4), (52, 36, 7.4), (45, 40, 4.6), (13, 42, 7.4), (20, 45, 4.6)]
        beards = ((9, 49, 8), (14, 49, 12), (24, 28, 9), (31, 34, 8), (40, 34, 10), (49, 43, 10), (55, 42, 13))
    for i, layer in enumerate(trunk[:3]):
        grain(layer, BARK, 50 + i)
    moss_on(trunk[0], [(31, 66, 4, 8), (30, 50, 3, 5)], 1)
    head = crown(64, 80, rounds, "cloud_leaf", 91 + variant)
    r = RAMP["cloud_leaf"]
    beard = pixel.new(64, 80)
    for i, (x, y, n) in enumerate(beards):
        for k in range(n):
            w = 3 if k < n * 0.4 else 2 if k < n * 0.75 else 1
            for j in range(w):
                pixel.put(beard, x + j + (k + i) // 5 % 2, y + k, r[2] if j else r[3])
    out = joined(trunk, head, [beard])
    return ground_shadow(out, 36, 77, 18, 2.6)


# Small trees that stand by themselves in the texts of the maps ----------------------------------------

def young_tree(variant: int) -> np.ndarray:
    """Trees of two or three tiles for the letter Y."""
    if variant == 0:
        f = Rig(48, 64)
        trunk = [f.limb([(24, 61), (23, 46), (25, 32)], [7, 5, 4], "jungle_bark", dark=2), f.limb([(24, 58), (15, 61)], [3.4, 2], "jungle_bark"), f.limb([(24, 58), (33, 61)], [3.4, 2], "jungle_bark")]
        head = crown(48, 64, [(24, 11, 9), (13, 18, 8.4), (35, 18, 8.4), (24, 21, 9), (11, 27, 6), (37, 27, 6), (18, 31, 7), (31, 31, 7)], "ceiba_leaf", 5)
        shine(head, "ceiba_leaf", 5)
        return ground_shadow(joined(trunk, head), 27, 61, 14, 2.4)
    if variant == 1:
        f = Rig(48, 64)
        trunk = [f.limb([(25, 61), (27, 48), (22, 36)], [7.4, 5.4, 4.4], "jungle_bark", dark=2), f.limb([(25, 48), (34, 38)], [3.6, 2.6], "jungle_bark"), f.limb([(25, 58), (35, 61)], [3.4, 2], "jungle_bark")]
        head = crown(48, 64, [(19, 14, 9.6), (32, 18, 9), (11, 23, 7.6), (23, 25, 9.4), (37, 28, 7.6), (14, 32, 6.4), (29, 34, 7)], "fig_leaf", 15)
        shine(head, "fig_leaf", 5)
        moss_on(trunk[0], [(25, 54, 4, 5)], 2)
        return ground_shadow(joined(trunk, head), 28, 61, 14, 2.4)
    f = Rig(48, 48)
    top = (24, 21)
    stem = f.limb([(22, 45), (23, 32), top], [6, 4.4, 4], "jungle_bark", dark=2)
    leaves = [frond(f, top, a, n, d, "fern_leaf", front, 4.2) for a, n, d, front in (
        (-90, 14, 1, False), (205, 21, 13, False), (-25, 21, 13, False), (-120, 18, 3, False), (-60, 18, 3, False), (168, 21, 12, True), (12, 21, 12, True), (232, 17, 5, True), (-50, 17, 6, True), (130, 13, 12, True), (52, 13, 12, True))]
    return ground_shadow(pixel.stack([stem] + leaves, LINE), 26, 45, 12, 2.2)


# The hollow tree -----------------------------------------------------------------------------------

def hollow_tree(note: bool) -> np.ndarray:
    """An old trunk, wide as a hut, broken off long ago and still green. Its opening is a dark, friendly mouth
    at the height of a child, with a shelf of moss: the letter box of the forest."""
    f = Rig(64, 80)
    b = "jungle_bark"
    r = BARK
    trunk = [root(f, (22, 56), (6, 74), 2.2, 7, b, 1), root(f, (42, 56), (59, 75), 2.2, 7, b, 2),
             f.cloth([(14, 76), (16.5, 60), (18.5, 44), (18, 22), (21.5, 28), (24.5, 14), (28, 25), (31, 20), (33.5, 27), (37.5, 17), (40, 26), (43, 22), (44, 42), (47, 60), (50, 76)], b, dark=3)]
    # Where it broke off one looks into it. One arm still has leaves.
    behind = f.cloth([(20, 34), (21, 20), (25, 24), (30, 17), (35, 23), (41, 18), (42, 34)], b, lit=0, dark=0)
    pixel.paint(behind, behind[..., 3] == 255, r[0])
    arm = f.limb([(40, 40), (52, 32), (56, 24)], [6.4, 4.4, 2.8], b)
    trunk[2:2] = [arm, behind]
    grain(trunk[4], r, 60, 24)
    front = root(f, (31, 66), (25, 78), 1.6, 7, b, 0)
    head = crown(64, 80, [(55, 12, 7.6), (47, 18, 5.6), (59, 20, 5), (53, 22, 6)], "ceiba_leaf", 9)
    small = crown(64, 80, [(12, 25, 6), (18, 20, 6.4), (8, 31, 4)], "fig_leaf", 10)
    out = pixel.stack(trunk + [front, pixel.inner_line(small, LINE), pixel.inner_line(head, LINE)], LINE)
    moss_on(out, [(41, 40, 3, 6), (20, 62, 3, 8), (45, 69, 5, 4), (12, 71, 5, 2.4)], 7)
    # The opening, with a rim of old bark grown round it.
    yy, xx = np.mgrid[0:80, 0:64]
    hole = ((xx + 0.5 - 32) / 7.6) ** 2 + ((yy + 0.5 - 51) / 9.6) ** 2
    pixel.paint(out, hole < 1.62, r[0])
    pixel.paint(out, hole < 1.46, r[3])
    pixel.paint(out, (hole < 1.46) & (xx + yy > 84), r[1])
    pixel.paint(out, (hole < 1.46) & ((xx * 3 + yy) % 7 == 0), r[2])
    pixel.paint(out, hole < 1.0, "#1b1620")
    pixel.paint(out, (hole < 1.0) & (hole > 0.72) & (xx + yy < 84), "#2e2329")
    shelf = (hole < 1.05) & (yy >= 57)
    pixel.paint(out, shelf, MOSSY[1])
    pixel.paint(out, shelf & (yy == 57), MOSSY[2])
    pixel.paint(out, shelf & (yy >= 60), MOSSY[0])
    for x, y, long in ((26, 38, 5), (37, 39, 4), (22, 44, 4)):  # ferns in the bark
        for k in range(long):
            pixel.put(out, x + k, y + k // 2, RAMP["fern"][2 + k % 2])
            pixel.put(out, x - k, y + k // 2 + 1, RAMP["fern"][2])
    for x, y in ((14, 66), (17, 69), (47, 60), (50, 63)):  # little shelves of mushrooms
        pixel.grid(out, x, y, ".aaa.\nabbba\n.ccc.", {"a": "#e9c48a", "b": "#c98a56", "c": "#6b4238"})
    if note:
        pixel.grid(out, 27, 53, ".wwwwwwww..\nwWWWWWWWwk.\nwWkkkkWWwwk\nwWWWWWWkwwk\nwWkkkWWkwWk\nwwWWWWWkWWk\n.wwwwwwwkk.", {"w": "#fffdf2", "W": "#ece2c8", "k": "#8d7f86"})
    blossoms(out, [(43, 28)])
    return ground_shadow(out, 37, 77, 28, 2.6)


# Crowns from above ---------------------------------------------------------------------------------

def canopy(variant: int) -> np.ndarray:
    """A head of leaves that rises out of the jungle's roof. It has no trunk and stands on treetops only."""
    w, h, rounds, ramp, seed = (
        (64, 48, [(20, 13, 10), (40, 12, 10), (11, 24, 9), (52, 23, 9.6), (31, 22, 12), (20, 34, 9), (43, 34, 9.6), (32, 38, 7)], "ceiba_leaf", 31),
        (64, 48, [(31, 12, 10.5), (17, 18, 9), (47, 18, 9), (9.5, 29, 7.6), (32, 25, 11.6), (54, 29, 7.8), (21, 35, 8.6), (43, 36, 8.4)], "fig_leaf", 32),
        (48, 32, [(16, 11, 8.6), (31, 11, 8.6), (9, 20, 6.6), (39, 20, 6.8), (24, 20, 9)], "cloud_leaf", 33),
        (48, 32, [(23, 10, 8.6), (11, 17, 7.6), (36, 17, 7.8), (23, 21, 8.6)], "fig_leaf", 34))[variant]
    head = crown(w, h, rounds, ramp, seed)
    shine(head, ramp, seed)
    out = pixel.outline(head, LINE)
    if variant == 0:
        blossoms(out, [(27, 28), (45, 20)])
    # Its shadow lies on the leaves around it.
    solid = out[..., 3] == 255
    under = (pixel.shift(solid, 1, 2) | pixel.shift(solid, 0, 1)) & ~solid
    pixel.paint(out, under, RAMP["treetops"][0])
    return out


def palm_top(frame: int) -> np.ndarray:
    """The top of a palm that looks out of the treetops."""
    f = Rig(48, 48)
    sway = (0, 0.7, 1.2, 0.7)[frame]
    top = (24 + sway, 21)
    leaves = [frond(f, top, a, n, d, "fern_leaf", front, 4.4) for a, n, d, front in (
        (-90, 15, 1, False), (205, 21, 13, False), (-25, 21, 13, False), (-125, 18, 3, False), (-55, 18, 3, False), (168, 21, 13, True), (12, 21, 13, True), (110, 14, 11, True), (70, 14, 11, True), (235, 17, 6, True), (-48, 17, 7, True))]
    return pixel.stack(leaves, LINE)
