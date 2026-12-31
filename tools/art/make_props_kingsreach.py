"""Props of the Royal Harbor: Levi's rowboat, the storm prow of the Windrunner, and the post box of a port.

The prow is laid over every state of `props/windrunner.png`, so it uses the points of her stem and rocks with her.
"""

from __future__ import annotations

import json

import numpy as np

import pixel
import steady
from houses import LINE, RAMP, blend
from make_props_windrunner import H, ROCK, W, WATER
from make_tiles_verbena import shadow
from rig import Rig

BRASS, CRYSTAL, CLOTH, SEA = RAMP["crown_brass"], RAMP["crystal"], RAMP["royal_cloth"], RAMP["lagoon"]


def write(name: str, rows: list[list[np.ndarray]], note: dict) -> None:
    pixel.save(pixel.sheet(rows, len(rows[0])), f"props/{name}.png")
    (pixel.ASSETS / f"props/{name}.json").write_text(json.dumps(note) + "\n")


# The rowboat ---------------------------------------------------------------------------------------

HEAD = """
..4.33.33..
.4334343332
.3433433322
.333s333322
.3sss333221
.sksst33221
Ssssst3221.
.srrsbb221.
.bbrbbbb21.
.bbBBbbb1..
..bbbbb1...
"""
BODY = """
....wwgvvvvv...
..wwwwgvvvvvvv.
.WwwwwgvVvvvvvv
.WwwwwgvVVvvvv1
.wwwwwgvvVvvvv1
..wwwwgvVVvvv11
..wwwwgvvvvvv11
..AAAaaaaaaaa1.
..aaaaaaaaaaa1.
...aaaaaaaaa1..
"""


def ripples(img: np.ndarray, y: int, x0: int, x1: int, frame: int) -> None:
    for x in range(max(x0, 0), min(x1, img.shape[1])):
        k = (x * 3 + frame * 5 + y) % 9
        if k < 6:
            pixel.put(img, x, y, SEA[4])
        elif (x + frame) % 3:
            pixel.put(img, x, y, SEA[3])


def rowboat(frame: int, manned: bool) -> np.ndarray:
    """A ship's boat that has come eleven miles. Rowing, its bow dips when the oars pull."""
    f = Rig(48, 32)
    yy, xx = np.mgrid[0:32, 0:48]
    d = (0, 1, 1, 0)[frame]
    red, paint, wood = RAMP["sunburn"], CLOTH, RAMP["wood"]
    hull = f.layer(np.zeros((32, 48, 4), np.uint8))
    shape = pixel.poly(48, 32, [(1, 16 + d), (9, 20 + d), (40, 20 + d), (46, 17 + d), (44, 26), (39, 30), (11, 30), (5, 25)])
    pixel.paint(hull, shape, paint[2])
    pixel.paint(hull, shape & (xx < 13), paint[3])
    pixel.paint(hull, shape & (xx > 37), paint[1])
    pixel.paint(hull, shape & (yy >= 27 + d), paint[1])
    pixel.paint(hull, shape & (yy == 24 + d), paint[1])
    rim = shape & ~pixel.shift(shape, 0, 3)
    pixel.paint(hull, rim, RAMP["trim_stone"][3])
    pixel.paint(hull, rim & pixel.shift(shape, 0, 2), RAMP["trim_stone"][1])
    pixel.grid(hull, 38, 22 + d, "3.3\n.3.\n333\n.3.", {"3": BRASS[3]})
    back = pixel.new(48, 32)  # the far side of the boat, seen over the near one
    far = pixel.poly(48, 32, [(2, 15 + d), (10, 15 + d), (24, 14 + d), (39, 15 + d), (46, 16 + d), (40, 21 + d), (9, 21 + d)])
    pixel.paint(back, far, blend(wood[1], wood[0], 0.4))
    pixel.paint(back, far & ~pixel.shift(far, 0, 1), RAMP["trim_stone"][2])
    foam = pixel.new(48, 32)
    ripples(foam, 30, 6, 44, frame)
    ripples(foam, 31, 14, 36, frame + 2)
    if not manned:
        for x in (13, 24, 35):
            pixel.rect(back, x, 16 + d, 4, 5, wood[3])
            pixel.rect(back, x + 3, 16 + d, 1, 5, wood[1])
        layers = [f.layer(back)]
        # What he left in it: a straw hat that came too late, and a rope around the thwart.
        hat = f.grid("...333..\n..32332.\n..rrrr1.\n33333322\n.2222221", {"1": RAMP["canvas"][1], "2": RAMP["canvas"][2], "3": RAMP["canvas"][3], "r": RAMP["teal"][2]}, 27, 11 + d)
        layers += [hat, f.layer(hull), f.limb([(6, 16 + d), (41, 18 + d)], [1.7, 2.6], "wood"), f.limb([(3, 18 + d), (0, 23)], [1.6, 1.6], "canvas")]
        return pixel.stack([pixel.stack(layers, LINE), foam], LINE)
    lean = (1, 0, -1, 0)[frame]
    hand = ((17, 17), (12, 15), (9, 15), (12, 18))[frame]
    blade = ((8, 30), (18, 31), (29, 30), (20, 26))[frame]
    hand, blade = (hand[0], hand[1] + d), (blade[0], blade[1])
    h, s = RAMP["hair_brown"], RAMP["sunburn"]
    ink = {"1": h[0], "2": h[1], "3": h[2], "4": h[3], "S": RAMP["skin"][3], "s": s[3], "t": s[1], "r": s[2], "k": "#2b2233", "b": h[1], "B": blend(h[1], h[2], 0.6)}
    w, t = RAMP["cream"], RAMP["teal"]
    cloth = {"w": w[3], "W": w[2], "g": BRASS[3], "v": CLOTH[2], "V": BRASS[2], "1": CLOTH[1], "a": t[2], "A": t[3]}
    layers = [f.layer(back)]
    # The far oar, behind him.
    layers.append(f.limb([(hand[0] + 1, hand[1] - 1), ((25, 18, 7, 16)[frame], 12 + d)], [1.4, 1.4], "wood"))
    layers += [f.grid(BODY, cloth, 20 + lean, 11 + d), f.grid(HEAD, ink, 20 + lean, 1 + d)]
    layers.append(f.layer(hull))
    # The near arm: a rolled sleeve, a red forearm, a leather glove. The oar goes through it.
    x, y = 23.4 + lean, 14.6 + d
    elbow = ((hand[0] + x) / 2 + 1.4, max(hand[1], y) + 1.6)
    layers.append(f.limb([hand, blade], [1.8, 1.8], "wood"))
    layers.append(f.limb([(blade[0] + (hand[0] - blade[0]) * 0.22, blade[1] + (hand[1] - blade[1]) * 0.22), blade], [2.4, 3.8], "quay_plank"))
    layers += [f.limb([elbow, hand], [3.4, 3], "sunburn"), f.limb([(x, y), elbow], [4.4, 3.8], "cream"), f.limb([hand], [3.2], "leather")]
    out = pixel.stack(layers, LINE)
    pixel.over(out, foam)
    drops = {0: ((5, 28), (11, 27)), 1: (), 2: ((32, 28), (34, 26), (27, 28)), 3: ((19, 29), (22, 29))}[frame]
    for dx, dy in drops:
        pixel.put(out, dx, dy, SEA[4])
    return out


# The storm prow ------------------------------------------------------------------------------------

def prow(frame: int) -> np.ndarray:
    """A blade of cyan crystal along her stem, held by three bands of brass. Thin veins of light run aft from it."""
    f = Rig(W, H)
    yy, xx = np.mgrid[0:H, 0:W]
    c = CRYSTAL
    blade = pixel.poly(W, H, [(22, 94), (15, 97), (2, 110), (11, 124), (22, 136), (28, 143), (54, 143), (42, 129), (32, 116), (26, 103)])
    # Two edges run through it: the light side, the clear middle, and the side in the ship's shade.
    top = pixel.poly(W, H, [(15, 97), (2, 110), (17, 111), (22, 94)])
    under = pixel.poly(W, H, [(2, 110), (17, 111), (27, 127), (40, 143), (28, 143), (11, 124)])
    last = pixel.poly(W, H, [(22, 94), (26, 103), (32, 116), (42, 129), (54, 143), (46, 143), (33, 127), (23, 112)])
    img = pixel.new(W, H)
    pixel.paint(img, blade, c[2])
    pixel.paint(img, under & blade, blend(c[2], c[1], 0.45))
    pixel.paint(img, last & blade, c[1])
    pixel.paint(img, top & blade, c[3])
    pixel.paint(img, pixel.poly(W, H, [(15, 97), (2, 110), (10, 110), (18, 98)]) & blade, c[4])
    for a, b, tone in (((2, 110), (17, 111), c[4]), ((17, 111), (22, 95), c[4]), ((17, 111), (27, 127), c[4]), ((27, 127), (40, 143), c[3]), ((8, 114), (18, 126), c[2]), ((14, 116), (22, 127), c[2]),
                       ((27, 114), (36, 127), c[2]), ((23, 100), (27, 111), c[2])):
        pixel.paint(img, f.stroke(a, b) & blade, tone)
    # Smaller crystals beside its root.
    small = pixel.new(W, H)
    for points, tone in (([(25, 97), (31, 91), (30, 99), (27, 103)], 2), ([(31, 111), (39, 108), (36, 115), (33, 117)], 2), ([(41, 125), (49, 123), (46, 129), (43, 130)], 1)):
        shard = pixel.poly(W, H, points)
        pixel.paint(small, shard, c[tone])
        pixel.paint(small, shard & ~pixel.shift(shard, 1, 1), c[tone + 2])
    layers = [f.layer(small), f.layer(img)]
    # The bands that hold it, each with two rivets.
    for a, m, b in (((15, 103), (22, 102), (33, 107)), ((14, 121), (24, 117), (40, 119)), ((27, 135), (34, 130), (49, 130))):
        layers.append(f.limb([a, m, b], [1.4, 2.4, 2.4], "crown_brass"))
        layers.append(f.limb([b], [3.6], "crown_brass"))
        layers.append(f.dots([(b[0] - 0.4, b[1] - 0.4, BRASS[4]), (m[0], m[1] - 0.6, BRASS[4])]))
    # Veins of light along her planks, brighter where the pulse is.
    veins = pixel.new(W, H)
    for y0, x0, x1 in ((112, 31, 58), (118, 38, 60)):
        for x in range(x0, x1):
            y = y0 + round(1.2 * steady.sin(x / 3.1 + y0))
            bright = (x - x0 + frame * 7) % 28
            if x < x1 - 8 or x % 2:
                pixel.put(veins, x, y, c[4] if bright < 4 else c[2] if bright < 16 else c[1])
    layers.insert(0, veins)
    spark = ((7, 108), (17, 111), (27, 127), (15, 99))[frame]
    layers.append(f.dots([(spark[0], spark[1], "#ffffff"), (spark[0] - 1, spark[1], c[4]), (spark[0] + 1, spark[1], c[4]), (spark[0], spark[1] - 1, c[4]), (spark[0], spark[1] + 1, c[4])]))
    out = pixel.move(pixel.stack(layers, LINE), 0, ROCK[frame])
    out[WATER:] = 0
    # Foam where it cuts the water, and its color in the waves.
    for x in range(18, 56):
        if (x * 3 + frame * 5) % 9 < 6:
            pixel.put(out, x, WATER, SEA[4])
    for y, x, n in ((WATER + 2, 26, 9), (WATER + 2, 40, 6), (WATER + 4, 31, 12), (WATER + 6, 37, 7), (WATER + 7, 28, 4)):
        pixel.rect(out, x + (0, 2, 3, 1)[(frame + y) % 4], y, n, 1, c[1 if y > WATER + 3 else 2])
    return out


# The post box --------------------------------------------------------------------------------------

def post_box() -> np.ndarray:
    """Red iron, bands of brass, and a sun that comes up over the slot."""
    f = Rig(16, 24)
    r, img = RAMP["red"], pixel.new(16, 24)
    pixel.rect(img, 3, 6, 10, 15, r[2])
    pixel.rect(img, 3, 6, 2, 15, r[3])
    pixel.rect(img, 11, 6, 2, 15, r[1])
    pixel.rect(img, 4, 3, 8, 3, r[2])
    pixel.rect(img, 4, 3, 5, 1, r[3])
    pixel.rect(img, 2, 5, 12, 2, BRASS[2])
    pixel.rect(img, 2, 5, 12, 1, BRASS[3])
    pixel.rect(img, 2, 20, 12, 3, BRASS[2])
    pixel.rect(img, 2, 20, 12, 1, BRASS[3])
    pixel.rect(img, 2, 22, 12, 1, BRASS[1])
    slot = f.grid("3...3...3\n.3.....3.\n...444...\n3.44444.3\n.4444444.\nkkkkkkkkk", {"1": BRASS[1], "2": BRASS[3], "3": BRASS[3], "4": BRASS[4], "k": "#2b1c26"}, 4, 7, line=False)
    pixel.rect(img, 5, 15, 6, 4, RAMP["cream"][3])
    pixel.rect(img, 6, 16, 4, 1, RAMP["cream"][1])
    pixel.rect(img, 6, 18, 2, 1, RAMP["cream"][1])
    knob = f.grid(".4.\n333\n.2.", {"2": BRASS[1], "3": BRASS[2], "4": BRASS[3]}, 7, 1)
    return shadow(pixel.stack([f.layer(img), slot, knob], LINE), 9, 22.4, 7, 1.2)


def main() -> None:
    write("levis_rowboat", [[rowboat(f, True) for f in range(4)], [rowboat(f, False) for f in range(4)]], {"frame": [48, 32], "states": ["rowing", "empty"]})
    write("windrunner_prow", [[prow(f) for f in range(4)]], {"frame": [W, H]})
    write("post_box", [[post_box()]], {"frame": [16, 24]})


if __name__ == "__main__":
    main()
