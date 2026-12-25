"""Small animals of Mistwood Isle and what they leave behind: frogs, butterflies, beetle holes, nests, footprints,
puddles and a mango that will not lie still. Used by make_tiles_mistwood.py.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
import steady
from rig import Rig
from shipwright import chance, ground_shadow

RAMP, mix = palette.RAMPS, palette.mix
LINE = palette.LINE_OF
BARK, FERN, MOSSY, EARTH, POOL, WOVEN = (RAMP[n] for n in ("jungle_bark", "fern_leaf", "mossy", "jungle_earth", "mist_shallow", "woven"))

SITTING = """
................
................
................
................
...aa....aa.....
..aeka..aeka....
..akkbaabkkb....
..abbbbbbbbba...
.abbcbbbbbbbba..
.abbbaaaaaabba..
.aabbbbbbbbbaa..
abbabddddddbabba
abbbabddddbabbba
.abbabbbbbbabba.
aabbaabaabaabbaa
.aaa.aa..aa.aaa.
"""
CALLING = """
................
................
................
................
...aa....aa.....
..aeka..aeka....
..akkbaabkkb....
..abbbbbbbbba...
.abbcbbbbbbbba..
.abbbaaaaaabba..
.aabddddddddaa..
abbaddDDddddabba
abbbaddDDdddabba
.abbadddddddbba.
aabbaaddddaabbaa
.aaa.aa..aa.aaa.
"""
BLINK = SITTING.replace("ek", "bb").replace("kk", "aa")
FROGS = {"": ("#1d4a37", "#7fc45c", "#cdea8c", "#f3eab8", "#fff8dc"), "_b": ("#7a3b17", "#f2a53a", "#ffe08c", "#fff0c4", "#fffdf0"), "_c": ("#1f3a6b", "#4f9fd8", "#a8e0f4", "#f4e6d0", "#fffaf0")}


def frog(kind: str) -> list[np.ndarray]:
    """A frog that sits, sings, sits and blinks. Its throat swells to the size of its opinion."""
    a, b, c, d, bright = FROGS[kind]
    ink = {"a": a, "b": b, "c": c, "d": d, "D": bright, "e": "#ffffff", "k": "#1b1620"}
    out = []
    for text in (SITTING, CALLING, SITTING, BLINK):
        img = pixel.new(16, 16)
        pixel.grid(img, 0, 0, text, ink)
        out.append(ground_shadow(img, 9, 14.6, 8, 1.4))
    return out


OPEN = """
.aa...aa.
abba.abba
abcbabcba
.abbkbba.
..abkba..
.abakaba.
.aba.aba.
..a...a..
"""
HALF = """
..a...a..
.ab...ba.
.acb.bca.
..bbkbb..
...bkb...
..abkba..
...a.a...
.........
"""
SHUT = """
....a....
...ab....
...cb....
...bkb...
....kb...
...bkb...
....a....
.........
"""
WINGS = {"": ("#4d2057", "#c86bc9", "#fbe2f7"), "_b": ("#13505c", "#56c8e0", "#f1ffff"), "_c": ("#7a3b17", "#ffb03b", "#fff4d0")}


def butterflies(kind: str) -> list[np.ndarray]:
    """Two butterflies that circle around each other."""
    a, b, c = WINGS[kind]
    other = WINGS[{"": "_c", "_b": "", "_c": "_b"}[kind]]
    out = []
    for f in range(4):
        img = pixel.new(32, 32)
        x, y = ((3, 7), (6, 4), (10, 6), (7, 9))[f]
        pixel.grid(img, x, y, (OPEN, HALF, SHUT, HALF)[f], {"a": a, "b": b, "c": c, "k": "#2b2233"})
        x, y = ((20, 17), (18, 20), (16, 16), (19, 14))[f]
        pixel.grid(img, x, y, (HALF, SHUT, HALF, OPEN)[f], {"a": other[0], "b": other[1], "c": other[2], "k": "#2b2233"})
        for sx, sy in ((x + 4, 30), (28 - x, 29)):
            if f % 2 == 0:
                pixel.put(img, sx, sy, "#2f4a4c")
                pixel.put(img, sx + 2, sy, "#2f4a4c")
        out.append(img)
    return out


def beetle_hole(frame: int) -> np.ndarray:
    """A hole between roots. Something in it glows, blinks and goes back to bed."""
    img = pixel.new(32, 16)
    yy, xx = np.mgrid[0:16, 0:32]
    for shade, rx, ry in ((EARTH[1], 13, 6.4), (EARTH[2], 11.6, 5.4), (EARTH[1], 9, 4.4), ("#1b1620", 7.6, 3.6)):
        pixel.paint(img, ((xx + 0.5 - 16) / rx) ** 2 + ((yy + 0.5 - 9) / ry) ** 2 <= 1, shade)
    pixel.paint(img, (img[..., 3] > 0) & (chance(xx, yy, 4) < 26) & (yy > 9), EARTH[3])
    for x, y in ((3, 5), (26, 6), (28, 11), (5, 13)):
        pixel.rect(img, x, y, 2, 2, EARTH[3])
        pixel.put(img, x + 1, y + 1, EARTH[1])
    eyes = ("#56e0e0", "#f1ffff")
    if frame != 3:
        for x in (13, 18):
            pixel.put(img, x + (frame == 2), 9, eyes[frame % 2])
            pixel.put(img, x + (frame == 2), 10, eyes[0])
    f = Rig(32, 16)
    root = f.limb([(1, 8), (9, 3), (20, 3), (31, 7)], [2.6, 3, 3, 2], "jungle_bark")
    pixel.over(img, pixel.outline(np.where(root[..., 3:4] == 255, root, 0).astype(np.uint8), LINE))
    return img


SHELL = ("#8f8a86", "#d9d2bd", "#f6f0da", "#8fcf9a")


def nest(variant: int) -> np.ndarray:
    """A nest of ferns and moss as wide as a bed. One has shells in it, the other the treasures of small people."""
    img = pixel.new(48, 32)
    yy, xx = np.mgrid[0:32, 0:48]
    far = ((xx + 0.5 - 24) / 21) ** 2 + ((yy + 0.5 - 18) / 11) ** 2
    pixel.paint(img, far <= 1.0, WOVEN[1])
    pixel.paint(img, far <= 0.9, WOVEN[2])
    pixel.paint(img, (far <= 1.0) & (chance(xx + yy * 2, yy // 2, 4) < 80), WOVEN[0])
    pixel.paint(img, (far <= 1.0) & (chance(xx - yy * 2, yy // 2, 5) < 60), WOVEN[3])
    bed = ((xx + 0.5 - 24) / 14) ** 2 + ((yy + 0.5 - 16.6) / 6.6) ** 2
    pixel.paint(img, bed <= 1.12, WOVEN[0])
    pixel.paint(img, bed <= 1.0, MOSSY[1])
    pixel.paint(img, (bed <= 1.0) & (chance(xx, yy, 6) < 60), MOSSY[2])
    pixel.paint(img, (bed <= 1.0) & (yy < 13), MOSSY[0])
    img = pixel.outline(img, LINE)
    for x, y, d in ((2, 14, -1), (44, 13, 1), (8, 25, -1), (38, 26, 1), (6, 8, -1), (40, 7, 1)):
        pixel.grid(img, x, y, "a.b\n.ab\n..a" if d < 0 else "b.a\nba.\na..", {"a": FERN[2], "b": FERN[3]})
    s = {"a": SHELL[0], "b": SHELL[1], "c": SHELL[2], "g": SHELL[3]}
    if variant == 0:
        pixel.grid(img, 14, 12, "...a..a...\n..aba.ba..\n.abcbabca.\n.abcgbbca.\n.abbbbgba.\n..aaaaaa..", s)
        pixel.grid(img, 27, 14, ".aa..\nabca.\nacgba\n.aaaa", s)
    else:
        pixel.grid(img, 14, 12, ".kkk.\nkmMMk\nkmmMMk\nkoommk\n.kkkk.", {"k": "#7a3b17", "m": "#f08c2a", "M": "#ffd57c", "o": "#c2541f"})
        pixel.grid(img, 22, 11, "........ww\n.....wwww.\n..wwww....\nwwww......", {"w": BARK[3]})
        pixel.grid(img, 23, 16, ".rrrr.\nrRRRRr\nrRRRRr\n.rrrr.", {"r": "#8a3a2a", "R": "#e8783a"})
        pixel.put(img, 25, 17, "#fff4d0")
        pixel.put(img, 27, 17, "#fff4d0")
    return ground_shadow(img, 26, 27.6, 22, 3)


TRACK = "a.a.a\n.aaa.\n.aaa.\n..a.."


def tracks(variant: int) -> np.ndarray:
    """Footprints with three toes. The small ones do not go straight for a single step."""
    d, l = mix(RAMP["jungle_floor"][1], EARTH[1], 0.35), RAMP["jungle_floor"][3]
    if variant == 0:
        img = pixel.new(48, 32)
        for x, y in ((3, 24), (9, 18), (15, 21), (20, 13), (26, 16), (31, 7), (38, 9), (41, 1), (8, 6), (16, 3), (34, 25), (42, 21)):
            pixel.grid(img, x, y, "a.a\n.a.\n.a.", {"a": d})
            pixel.put(img, x + 1, y + 3, l)
        return img
    img = pixel.new(48, 48)
    for x, y in ((4, 30), (28, 18), (8, 2)):
        pixel.grid(img, x, y, "aa..aaa..aa\naaa.aaa.aaa\n.aa.aaa.aa.\n.aaaaaaaaa.\n..aaaaaaa..\n..aaaaaaa..\n...aaaaa...\n...aaaaa...\n....aaa....", {"a": d})
        pixel.rect(img, x + 4, y + 9, 3, 1, l)
        pixel.rect(img, x + 3, y + 5, 5, 2, mix(d, EARTH[1], 0.3))
    return img


def puddle(variant: int, frame: int) -> np.ndarray:
    """Rain that has stayed. A drop falls into it from the leaves above."""
    w, h = ((32, 16), (48, 32), (32, 32))[variant]
    yy, xx = np.mgrid[0:h, 0:w]
    rough = chance(xx // 2, yy // 2, 7 + variant) / 255 * 0.22
    far = np.full((h, w), 9.0)
    for cx, cy, rx, ry in (((15, 8, 13, 6),), ((18, 15, 15, 10), (33, 18, 13, 9)), ((15, 13, 12, 9), (20, 22, 9, 7)))[variant]:
        far = np.minimum(far, ((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / ry) ** 2)
    far = far + rough
    img = pixel.new(w, h)
    pixel.paint(img, far <= 1.12, mix(RAMP["jungle_floor"][1], EARTH[1], 0.4))
    pixel.paint(img, far <= 0.9, mix(POOL[2], RAMP["mist"][1], 0.35))
    pixel.paint(img, (far <= 0.9) & pixel.shift(far > 0.9, 0, 2), mix(POOL[1], RAMP["jungle"][2], 0.4))
    pixel.paint(img, (far <= 0.55) & ((xx + yy * 3 + w) % 17 < 6) & (yy % 5 == 1), RAMP["mist"][2])
    cx, cy = ((15, 8), (20, 15), (15, 13))[variant]
    r = (0, 2.4, 4.4, 6.4)[frame]
    ring = steady.hypot((xx + 0.5 - cx), (yy + 0.5 - cy) * 1.8)
    if frame:
        pixel.paint(img, (far <= 0.85) & (abs(ring - r) < 0.7), RAMP["mist"][2 if frame < 3 else 1])
    else:
        pixel.rect(img, cx, max(cy - 6, 0), 1, 3, RAMP["mist"][3])
    return img


def rolling_mango(frame: int) -> np.ndarray:
    """A mango on a slope. It rolls a little, thinks better of it, and rolls back."""
    img = pixel.new(32, 16)
    x = (8, 11, 14, 11)[frame]
    turn = (0, 1, 2, 1)[frame]
    yy, xx = np.mgrid[0:16, 0:32]
    m = ("#7a2f1c", "#d8662a", "#f5a636", "#ffd97c")
    body = ((xx + 0.5 - x - 3) / 5) ** 2 + ((yy + 0.5 - 10) / 4.2) ** 2
    pixel.paint(img, body <= 1.0, m[2])
    pixel.paint(img, (body <= 1.0) & (xx + yy > x + 14), m[1])
    pixel.paint(img, (body <= 1.0) & (xx + yy < x + 9), m[3])
    sx, sy = ((x - 1, 7), (x + 3, 6), (x + 6, 8))[turn]
    img = pixel.outline(img, {pixel.rgb(c): m[0] for c in m})
    pixel.put(img, sx, sy, "#4a6b2c")
    pixel.put(img, sx, sy - 1, "#4a6b2c")
    return ground_shadow(img, x + 4, 14.4, 6, 1.2)


def dragonfly(frame: int) -> np.ndarray:
    """It stands in the air over the water and moves only when nobody expects it."""
    img = pixel.new(32, 16)
    x, y = ((6, 6), (6, 5), (17, 4), (17, 5))[frame]
    wing = RAMP["mist"][3] if frame % 2 else RAMP["mist"][1]
    pixel.grid(img, x, y, "...ww.ww....\n....wkw.....\nttttttkTTc..\n....wkw.....\n...ww.ww....", {"w": wing, "t": "#259fab", "T": "#56e0e0", "k": "#13505c", "c": "#f1ffff"})
    return img


def snail() -> np.ndarray:
    """A snail that carries a leaf over its house, in case it rains again."""
    img = pixel.new(16, 16)
    pixel.grid(img, 1, 4, "...lllll.....\n..lLLLLLl....\n.lllllllll...\n...abbca...e.\n..abcacba..b.\n..acaabcaabb.\n..abccbaabbb.\n.bbaaaabbbb..\nbbbbbbbbbb...", {"a": "#6b4238", "b": "#d9a878", "c": "#f3d3a0", "e": "#2b2233", "l": FERN[1], "L": FERN[3]})
    return ground_shadow(img, 8, 13.6, 7, 1)

