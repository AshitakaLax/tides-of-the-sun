"""Things of Glasswater that move or change: Pim's hover-cart, the Tide-Core Relay, one of the red beacons.

Every state is one row of four frames, and a `.json` beside each picture names the rows. The cart faces left.
All of them stand on the bottom row of their frame, so a scene may put them on a table, a crate or the floor.
"""

from __future__ import annotations

import numpy as np

import pixel
from houses import House, blend
from make_props_verbena import save
from palette import RAMPS as RAMP
from rooms import LETTERS

BRASS, GLASS, CRYSTAL, EMBER = (RAMP[n] for n in ("crown_brass", "dome_glass", "crystal", "beacon_red"))
COPPER, STEEL, IRON, SLATE, CREAM, TEAL, ROSE, AMBER = (RAMP[n] for n in ("copper", "steel", "iron", "slate", "cream", "harbor_teal", "rose", "amber"))
MOSS, GOLD, WHITE, LEATHER, RED, BLUE = (RAMP[n] for n in ("moss", "bellmetal", "white", "leather", "red", "royal_blue"))
OLD = ["#2b2a40", "#4e3a3c", "#75553f", "#a57c48", "#d6a765"]  # brass gone nearly black, as on the siphons
SHADOW = "#2f4a4c"


class Thing(House):
    """A house's helpers on a picture whose size is given in pixels."""

    def __init__(self, width: int, height: int) -> None:
        super().__init__(1, 1)
        self.w, self.h = width, height
        self.yy, self.xx = np.mgrid[0:height, 0:width]

    def oval(self, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
        return ((self.xx + 0.5 - cx) / rx) ** 2 + ((self.yy + 0.5 - cy) / ry) ** 2 <= 1

    def fill(self, *parts: tuple[np.ndarray, str], line: bool = True) -> np.ndarray:
        img = pixel.new(self.w, self.h)
        for mask, color in parts:
            pixel.paint(img, mask, color)
        return self.layer(img, line)

    def paint(self, *boxes: tuple[int, int, int, int, str], line: bool = True) -> np.ndarray:
        img = pixel.new(self.w, self.h)
        for x, y, w, h, color in boxes:
            pixel.rect(img, x, y, w, h, color)
        return self.layer(img, line)

    def words(self, text: str, x: int, y: int, color: str) -> np.ndarray:
        img = pixel.new(self.w, self.h)
        for i, letter in enumerate(text):
            for k, dot in enumerate(LETTERS[letter]):
                if dot == "x":
                    pixel.put(img, x + i * 4 + k % 3, y + k // 3, color)
        return img


# The hover-cart --------------------------------------------------------------------------------------
# A copper bathtub with ideas. The seat came from a kitchen, the tiller from a boat, the umbrella from Pim's aunt.

UMBRELLA = """
........n........
......trrct......
....ttrrrcctt....
...tttrrrccctt...
..ttttrrrcccttt..
.tttttrrrccctttt.
ttt.tt.rrr.cc.ttt
........b........
"""
NAME = "xx..x.x...x\nx.x.x.xx.xx\nxx..x.x.x.x\nx...x.x...x\nx...x.x...x"
TIN = "wwwwwwww\ncCccccck\ncccccckk"


def cart(state: str, frame: int) -> np.ndarray:
    f = Thing(48, 40)
    flying = state != "parked"
    up = (3, 4, 5, 4)[frame] if flying else 0
    r, b = COPPER, BRASS

    def y(v: float) -> float:
        return v - up

    layers = []
    if not flying:  # two bent runners from a chair
        for x in (12, 33):
            layers.append(f.limb([(x, 31), (x - 1, 36)], [2.4, 2], "iron"))
            layers.append(f.limb([(x + 5, 31), (x + 6, 36)], [2.4, 2], "iron"))
        layers.append(f.paint((5, 36, 38, 2, IRON[2]), (5, 36, 38, 1, IRON[3]), (3, 34, 3, 2, IRON[2])))
    # The umbrella and its stick.
    lean = (0, 1, 0, -1)[frame] if flying else 0
    layers.append(f.paint((28, int(y(12)), 1, 7, b[3])))
    layers.append(f.grid(UMBRELLA, {"t": TEAL[2], "r": CREAM[3], "c": CREAM[2], "n": b[3], "b": b[3]}, 20 + lean, y(5)))
    # A chair, and the tiller.
    layers.append(f.paint((34, int(y(12)), 3, 9, WHITE[2]), (34, int(y(12)), 1, 9, WHITE[3]), (24, int(y(16)), 11, 3, ROSE[2]), (24, int(y(16)), 11, 1, ROSE[3])))
    layers.append(f.limb([(17, y(21)), (14, y(12))], [2, 2], "crown_brass"))
    layers.append(f.paint((11, int(y(10)), 6, 2, LEATHER[2]), (11, int(y(10)), 6, 1, LEATHER[3])))
    # The hull, its rim, a patch, and a stripe with her name.
    hull = pixel.poly(48, 40, [(4, y(19)), (44, y(19)), (46, y(21)), (44, y(27)), (39, y(32)), (11, y(32)), (6, y(28)), (3, y(22))])
    layers.append(f.fill((hull, r[2]), (hull & (f.yy < y(23)), blend(r[2], r[3], 0.55)), (hull & (f.xx < 9) & (f.yy > y(20)), r[3]), (hull & (f.yy > y(29)), r[1]), (hull & (f.xx > 41), r[1])))
    stripe = hull & (f.yy >= y(23)) & (f.yy < y(28)) & (f.xx > 11) & (f.xx < 27)
    layers.append(f.fill((stripe, TEAL[1]), (stripe & (f.yy == int(y(23))), TEAL[2]), line=False))
    layers.append(f.grid(NAME, {"x": CREAM[3]}, 13, y(23), line=False))
    layers.append(f.paint((31, int(y(23)), 7, 5, STEEL[2]), (31, int(y(23)), 7, 1, STEEL[3]), (32, int(y(24)), 1, 1, STEEL[1]), (36, int(y(24)), 1, 1, STEEL[1]), (32, int(y(26)), 1, 1, STEEL[1]), (36, int(y(26)), 1, 1, STEEL[1])))
    layers.append(f.paint((2, int(y(18)), 44, 3, b[2]), (2, int(y(18)), 44, 1, b[4]), (2, int(y(20)), 44, 1, b[1])))
    # A lamp on the nose, a propeller at the back.
    lamp = f.oval(4, y(24), 3, 3)
    layers.append(f.fill((lamp, b[2]), (f.oval(3.4, y(24), 1.9, 2.1), "#fff6d8" if flying else GLASS[1])))
    blade = (5, 3, 1, 3)[frame] if flying else 4
    layers.append(f.paint((45, int(y(23)), 2, 3, b[3]), (46, int(y(24)) - blade, 2, blade * 2 + 1, STEEL[2]), (46, int(y(24)) - blade, 1, blade * 2 + 1, STEEL[4])))
    # Two rings that ought to hold it up.
    for cx in (14, 35):
        ring, heart = f.oval(cx, y(33), 7, 2.6), f.oval(cx, y(33.4), 5, 1.4)
        layers.append(f.fill((ring, b[2]), (ring & (f.yy < y(32)), b[3]), (ring & (f.xx > cx + 3), b[1]), (heart, CRYSTAL[3] if flying else GLASS[0])))
    if state == "lunch":  # three boxes on the back, and not one of them tied down
        sway = (0, 0, 1, 1)[frame]
        for k, ramp in enumerate((RED, AMBER, BLUE)):
            layers.append(f.grid(TIN, {"w": ramp[3], "C": "#ffffff", "c": ramp[2], "k": ramp[1]}, 37 + (sway if k else 0) + (k == 1), y(15 - k * 4)))
    out = pixel.stack(layers, _line())
    glow = pixel.new(48, 40)
    if flying:
        for cx in (14, 35):
            for k in range(6):
                x, low = cx - 5 + k * 2, 36 - up + (frame + k * 3) % 4
                pixel.rect(glow, x, low, 1, 2, CRYSTAL[2 if (k + frame) % 2 else 3])
    near = f.oval(25, 38.2, 20 if not flying else 17, 1.7)
    pixel.paint(glow, near & (out[..., 3] == 0) & (glow[..., 3] == 0) & ((f.xx + f.yy) % 2 == 0), SHADOW)
    pixel.over(glow, out)
    return glow


def _line() -> dict:
    from houses import LINE
    return LINE | {pixel.rgb(c): OLD[0] for c in OLD}


# The Tide-Core Relay ---------------------------------------------------------------------------------
# As large as a soup plate: a ring of brass, five small sockets, and a heart of the vault's own glass. Four
# sockets hold a light. The fifth, at the top, waits for the one that has not been asked yet.

LIGHTS = (MOSS, GOLD, AMBER, CRYSTAL)
PLACES = [(12, 3), (19, 8), (17, 17), (6, 17), (4, 8)]  # of the five sockets, the empty one first


def relay(state: str, frame: int) -> np.ndarray:
    f, b = Thing(24, 24), BRASS
    if state == "parts":
        return relay_parts(f, frame)
    running = state == "running"
    ring = f.oval(12, 11.5, 11, 11) & ~f.oval(12, 11.5, 6, 6)
    foot = f.paint((7, 21, 10, 2, b[1]), (7, 21, 10, 1, b[3]), (5, 22, 14, 1, b[1]))
    hoop = f.fill((ring, b[2]), (ring & (f.xx + f.yy < 18), b[3]), (ring & (f.xx + f.yy < 18) & ~f.oval(12, 11.5, 10, 10), b[4]), (ring & (f.xx + f.yy > 29), b[1]))
    arms = f.paint((5, 11, 14, 1, b[1]), (11, 5, 2, 13, b[1]), line=False)
    beat = (0, 0.4, 0.8, 0.4)[frame] if running else 0
    glass = CRYSTAL if running else GLASS
    heart = f.fill((f.oval(12, 11.5, 4.6, 4.6), glass[2]), (f.oval(11.4, 10.8, 2.4 + beat, 2.8 + beat), glass[3]), (f.oval(10.8, 10, 1.1, 1.3), "#ffffff"))
    layers = [foot, arms, hoop, heart]
    for k, (x, y) in enumerate(PLACES):
        light = LIGHTS[k - 1] if k and (running or k < 3) else ["#241a2e", "#2f2740", "#3a3048", "#544866", "#544866"]
        layers.append(f.fill((f.oval(x, y + 0.5, 2.5, 2.5), b[0]), (f.oval(x, y + 0.5, 1.6, 1.6), light[2]), (f.box(x - 1, y - 1, 1, 1), light[4]), line=False))
    if state == "half":  # a wire that has not been told where it belongs
        layers.append(f.fill((f.stroke((17, 13), (20, 14)) | f.stroke((20, 14), (20, 19)) | f.stroke((20, 19), (22, 21)), RED[2]), line=False))
    out = pixel.stack(layers, _line())
    if running:  # one light after the other flares
        x, y = PLACES[frame + 1]
        for sx, sy in ((2, 0), (-3, 0), (0, 2), (0, -3), (0, 0), (-1, -1), (0, -1), (-1, 0)):
            pixel.put(out, x + sx, y + sy, LIGHTS[frame][4])
    return out


def relay_parts(f: Thing, frame: int) -> np.ndarray:
    """Everything it will be made of, on a cloth, in the order in which it will be needed."""
    b = BRASS
    cloth = f.paint((1, 8, 22, 15, CREAM[2]), (1, 8, 22, 1, CREAM[3]), (1, 22, 22, 1, CREAM[1]), (2, 9, 20, 1, TEAL[2]), (2, 21, 20, 1, TEAL[2]))
    ring = f.oval(8, 14, 5.4, 5) & ~f.oval(8, 14, 2.6, 2.2)
    left, right = ring & (f.xx < 8), pixel.shift(ring & (f.xx >= 8), 3, 0)
    halves = f.fill((left | right, b[2]), ((left | right) & (f.yy < 12), b[4]), ((left | right) & (f.yy > 16), b[1]))
    gem = f.oval(19.4, 13.5, 2, 2.8)
    heart = f.fill((gem, CRYSTAL[2]), (f.oval(18.8, 12.8, 1.1, 1.4), CRYSTAL[4] if frame % 2 else CRYSTAL[3]))
    dots = [f.paint((3 + k * 4, 19, 2, 2, color), line=False) for k, color in enumerate((MOSS[2], GOLD[2], AMBER[2], CRYSTAL[2], "#5a4c68"))]
    return pixel.stack([cloth, halves, heart, *dots], _line())


# The beacon ------------------------------------------------------------------------------------------
# A harbor lantern of the old make. Somebody has put a red glass into it, and his mark on its collar.

def beacon(state: str, frame: int, only_light: bool = False) -> np.ndarray:
    """`only_light` leaves everything out but the glass while it shines, for what must stay bright at night."""
    f, o = Thing(16, 24), OLD
    power = {"dark": (0, 0, 0, 0), "red": (2, 3, 4, 3), "dying": (3, 2, 1, 0)}[state][frame]
    glass = f.oval(8, 11.5, 5, 5.6) & (f.yy > 5) & (f.yy < 17)
    dead = ["#2c2433", "#3f3444", "#5b4c5c", "#8d7c88"]
    r = EMBER
    parts = [(glass, dead[1]), (f.oval(6.6, 9.4, 1.4, 2), dead[2])]
    if power:
        parts = [(glass, r[1]), (f.oval(8, 11.8, 2 + power * 0.7, 2.2 + power * 0.75), r[2])]
        if power > 1:
            parts += [(f.oval(8, 12, 0.9 + power * 0.4, 1.2 + power * 0.45), r[3]), (f.oval(8, 12.2, power * 0.36, power * 0.5), r[4])]
        if power == 1:  # the last of it
            parts = [(glass, dead[1]), (f.oval(8, 12, 2, 2.4), r[1]), (f.oval(8, 12.2, 0.9, 1.2), r[2])]
    if only_light:
        bars = (f.yy == 14) | (f.xx == 3) | (f.xx == 12) | (f.yy < 8)
        return f.fill(*[(mask & ~bars, color) for mask, color in parts], line=False) if power > 1 else pixel.new(f.w, f.h)
    lens = f.fill(*parts, line=False)
    cap = f.merge([f.fill((f.oval(8, 2.6, 2.6, 2.4) & ~f.oval(8, 2.8, 1.5, 1.4), o[2])), f.paint((5, 4, 6, 2, o[3]), (5, 4, 3, 1, o[4]), (3, 6, 10, 2, o[2]), (3, 6, 10, 1, o[3]))])
    ribs = f.fill((f.box(3, 8, 1, 9) | f.box(12, 8, 1, 9), o[2]), ((f.xx == 7) & (f.yy >= 8) & (f.yy < 17) & (f.yy % 9 == 8), o[2]))
    band = f.fill((glass & (f.yy == 14), o[2]), (glass & (f.yy == 14) & (f.xx < 6), o[3]), line=False)
    collar = f.merge([f.paint((2, 17, 12, 4, o[2]), (2, 17, 12, 1, o[4]), (2, 20, 12, 1, o[1]), (13, 18, 1, 2, o[1])), f.paint((7, 18, 2, 2, BRASS[3]), (6, 18, 1, 1, o[0]), (9, 19, 1, 1, o[0]), (9, 18, 1, 1, RED[2]), line=False)])
    feet = f.paint((2, 21, 3, 2, o[1]), (11, 21, 3, 2, o[1]), (6, 21, 4, 1, o[1]))
    out = pixel.stack([feet, lens, band, ribs, cap, collar], _line() | {pixel.rgb(c): "#241a2e" for c in dead} | {pixel.rgb(c): r[0] for c in r})
    return out


def main() -> None:
    save("hover_cart", {state: [cart(state, i) for i in range(4)] for state in ("parked", "flying", "lunch")})
    save("core_relay", {state: [relay(state, i) for i in range(4)] for state in ("parts", "half", "running")})
    save("beacon", {state: [beacon(state, i) for i in range(4)] for state in ("dark", "red", "dying")})


if __name__ == "__main__":
    main()
