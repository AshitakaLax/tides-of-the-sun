"""The houses of Skein. Light ones: boards, rope, and a sail for a roof, all of it hung from a pole that somebody checks
every morning. `night` lights the windows, and `townhouses.both` cuts the light out as an object of its own.
"""

from __future__ import annotations

import numpy as np

import pixel
import steady
from skein_kit import (BRASS, CORAL, CREAM, GOLD, IRON, MINT_SAIL, PEARL, PINK, PLANK, POLE, RED, SHALLOW, TAR, VIOLET, WOOD, YELLOW, Rigging, curve,
                       mix, tones)

# Tarred boards of the loft, and the inside of a house seen through its door.
TARRED = tones(TAR[0], TAR[1], mix(TAR[2], WOOD[1], 0.35), mix(TAR[3], WOOD[1], 0.3), TAR[4])
ROOM = tones("#2c1d22", "#4a3230", "#7a5038", "#c98a48", "#ffd37a")
PANE = tones(TAR[0], "#1d4a62", "#2f7390", "#7cc0cc", "#d2f3ee")


class House(Rigging):
    def striped(self, points: list[tuple[float, float]], a: list[str], b: list[str], wide: float, slant: float = 0.0, middle: float = 64) -> np.ndarray:
        """A sail sewn from two others. The stripes run apart from the ridge to the eave."""
        one, two = self.sail(points, a), self.sail(points, b)
        top = min(p[1] for p in points)
        spread = 1 + (self.yy - top) * slant
        stripe = np.floor((self.xx + 0.5 - middle) / (wide * spread) + 200.5).astype(int) % 2 == 1
        out = one.copy()
        out[stripe] = two[stripe]
        return out

    def door(self, x: int, y: int, w: int, h: int, cloth: list[str]) -> np.ndarray:
        """An open door with a curtain tied back. `y` is its lowest row."""
        img = self.blank()
        pixel.rect(img, x - 2, y - h - 2, w + 4, h + 2, PLANK[3])
        pixel.rect(img, x - 2, y - h - 2, w + 4, 1, PLANK[4])
        pixel.rect(img, x + w + 1, y - h - 1, 1, h + 1, PLANK[1])
        pixel.rect(img, x - 1, y - h - 1, w + 2, h + 1, TAR[0])
        pixel.rect(img, x, y - h, w, h, ROOM[1])
        warm = (ROOM[3], ROOM[4]) if self.night else (ROOM[2], ROOM[3])
        pixel.rect(img, x + 5, y - h + 6, w - 7, h - 6, warm[0] if self.night else ROOM[2])
        pixel.rect(img, x, y - 4, w, 4, warm[0])
        pixel.rect(img, x + 3, y - 2, w - 4, 2, warm[1])
        for k in range(h - 3):
            n = 6 - k // 3 if k < 12 else 3
            pixel.rect(img, x, y - h + k, max(2, n), 1, cloth[2])
            pixel.put(img, x, y - h + k, cloth[3])
            pixel.put(img, x + max(2, n) - 1, y - h + k, cloth[1])
        pixel.rect(img, x, y - h + 12, 4, 1, TAR[3])
        return self.layer(img)

    def curtain(self, x: int, y: int, w: int, h: int, cloth: list[str]) -> np.ndarray:
        """A doorway behind a drawn curtain: somebody is at home, or asleep. By night a little light comes through."""
        img = self.blank()
        pixel.rect(img, x - 2, y - h - 2, w + 4, h + 2, PLANK[3])
        pixel.rect(img, x - 2, y - h - 2, w + 4, 1, PLANK[4])
        pixel.rect(img, x + w + 1, y - h - 1, 1, h + 1, PLANK[1])
        pixel.rect(img, x - 1, y - h - 1, w + 2, h + 1, TAR[0])
        for k in range(w):
            fold = (3, 2, 2, 1)[(k + 1) % 4]
            pixel.rect(img, x + k, y - h + 1, 1, h - 3 - (k % 4 == 1), cloth[fold])
        for k in range(0, w, 3):
            pixel.rect(img, x + k, y - h, 2, 1, TAR[3])
        for band in (y - 10, y - 7):
            pixel.rect(img, x, band, w, 1, cloth[4] if len(cloth) > 4 else cloth[3])
        pixel.rect(img, x, y - 2, w, 2, GOLD[2] if self.night else ROOM[1])
        if self.night:
            pixel.rect(img, x + w - 1, y - h + 1, 1, h - 2, GOLD[2])
        return self.layer(img)

    def porthole(self, cx: float, cy: float, r: float) -> np.ndarray:
        """A round window in a ring of rope."""
        img = self.blank()
        d = (self.xx + 0.5 - cx) ** 2 + (self.yy + 0.5 - cy) ** 2
        ring, glass = d < (r + 2) * (r + 2), d < r * r
        pixel.paint(img, ring, TAR[3])
        pixel.paint(img, ring & ((self.xx + self.yy) % 3 == 0), TAR[4])
        pixel.paint(img, ring & (self.xx + self.yy > cx + cy + r), TAR[2])
        pixel.paint(img, pixel.grow(glass) & ~glass, TAR[0])
        g = (GOLD[2], GOLD[3], GOLD[1]) if self.night else (PANE[2], PANE[3], PANE[1])
        pixel.paint(img, glass, g[0])
        pixel.paint(img, glass & (self.yy + self.xx + 1 < cx + cy - 1), g[1])
        pixel.paint(img, glass & (self.yy + self.xx + 1 > cx + cy + r), g[2])
        pixel.paint(img, glass & ((self.xx == int(cx)) | (self.yy == int(cy))), PLANK[1])
        return self.layer(img)

    def coil(self, cx: float, cy: float, rx: float, ry: float, r: list[str] = TAR, hole: float = 0.16) -> np.ndarray:
        """A coil of rope, lying or hanging."""
        img = self.blank()
        far = steady.hypot((self.xx + 0.5 - cx) / rx, (self.yy + 0.5 - cy) / ry)
        body = (far <= 1) & (far * far > hole)
        turns = np.floor(far * min(rx, ry) / 1.5).astype(int)
        pixel.paint(img, body, r[2])
        pixel.paint(img, body & (turns % 2 == 0), r[3])
        pixel.paint(img, body & (turns % 2 == 0) & (self.xx + self.yy + 1 < cx + cy), r[4])
        pixel.paint(img, body & (self.xx + self.yy + 1 > cx + cy + min(rx, ry)), r[1])
        return self.layer(img)


def loft(night: bool) -> np.ndarray:
    """The Riggers' Loft: tarred boards under two sewn-up sails, with the greatest pulley in the village for a sign."""
    f = House(9, 8, night, 5)
    layers = [f.pole(9, 34, 5, 92), f.pole(130, 34, 5, 92)]
    layers += [f.slats(15, 66, 114, 56, TARRED, 6), f.beam(12, 118, 120, 5)]
    # What hangs on the wall: coils in three kinds of rope, a net bag of floats, a mallet.
    for cx, r in ((96, TAR), (110, CREAM), (123, POLE)):
        layers.append(f.grid("k\nk\nk", {"k": IRON[3]}, cx - 1, 72))
        layers.append(f.coil(cx, 84, 5.6, 8.6, r, 0.2))
    layers += [f.tag(98, 92), f.tag(112, 92, YELLOW), f.tag(120, 92, PINK)]
    layers += [f.board(91, 101, 36, 4), f.grid("rR..tTt..yY\nrr.tTtTt.yy\nrr.tTtTt.yy", {"r": RED[2], "R": RED[3], "t": TAR[3], "T": TAR[4], "y": YELLOW[2], "Y": YELLOW[3]}, 95, 98)]
    layers += [f.porthole(35, 88, 8.5), f.board(22, 102, 27, 4)]
    pots = f.blank()
    for k, x in enumerate((25, 33, 41)):
        c = (CORAL, VIOLET, YELLOW)[k]
        pixel.rect(pots, x, 99, 5, 3, PLANK[1])
        pixel.rect(pots, x, 99, 5, 1, PLANK[3])
        pixel.grid(pots, x, 95, ".fg..\nfFgf.\n.gGg.\ngGgG.", {"f": c[2], "F": c[3], "g": "#3f8f6c", "G": "#74c48c"})
    layers.append(f.layer(pots))
    layers.append(f.door(63, 122, 17, 28, SHALLOW))
    # The roof: two old sails over a ridge pole, tied down at the corners.
    layers += [f.beam(18, 24, 108, 5)]
    eave = [(4, 66)] + [p for x in range(4, 140, 17) for p in curve((x, 66), (x + 17, 66), 2.4, 4)[1:]]
    layers.append(f.striped([(24, 24), (120, 24), (140, 66)] + eave[::-1], YELLOW, PINK, 13, 0.0115, 72))
    lash = f.blank()
    for x in (4, 38, 72, 106, 138):
        pixel.rect(lash, x, 63, 2, 7, TAR[3])
        pixel.rect(lash, x + 1, 63, 1, 7, TAR[1])
    layers.append(f.layer(lash))
    patch = f.blank()
    pixel.rect(patch, 34, 44, 11, 9, SHALLOW[2])
    pixel.rect(patch, 34, 44, 11, 1, SHALLOW[3])
    for k in range(0, 13, 2):
        pixel.put(patch, 33 + k, 43, TAR[2])
        pixel.put(patch, 33 + k, 53, TAR[2])
    for k in range(1, 10, 2):
        pixel.put(patch, 33, 43 + k, TAR[2])
        pixel.put(patch, 45, 43 + k, TAR[2])
    layers.append(patch)
    # The sign: a pulley as tall as Kip.
    layers += [f.rope([(72, 6), (72, 22)], thick=3, line=True), f.pole(69, 2, 6, 24), f.pulley(72, 42, 14)]
    hub = f.blank()
    d = (f.xx + 0.5 - 72) ** 2 + (f.yy + 0.5 - 42) ** 2
    pixel.paint(hub, d < 30, PEARL[2])
    pixel.paint(hub, (d < 30) & (f.xx + f.yy + 1 < 112), PEARL[4])
    pixel.paint(hub, (d < 30) & (f.xx + f.yy + 1 > 117), PEARL[1])
    pixel.paint(hub, d < 5, BRASS[2])
    pixel.put(hub, 71, 41, BRASS[4])
    layers.append(f.layer(hub))
    layers += [f.rope([(58, 42), (58, 62), (57, 74)]), f.rope([(86, 42), (86, 70)]), f.grid("ii.\n.iI\n.iI\niI.", {"i": IRON[2], "I": IRON[4]}, 84, 70)]
    layers += [f.paper(52, 74, "gold", night), f.grid("PyP\nyYy\nPyP", {"P": RED[2], "y": RED[3], "Y": BRASS[3]}, 71, 3)]
    return f.done(layers)


SAILS = {"pink": (PINK, YELLOW), "yellow": (YELLOW, SHALLOW), "mint": (MINT_SAIL, PINK)}


def hut(night: bool, color: str = "pink") -> np.ndarray:
    """A round cabin under a sail that is hoisted like on a ship. The rope at the top holds all of it."""
    f = House(5, 7, night, 7)
    a, b = SAILS[color]
    layers = [f.pole(38, 0, 4, 30)]
    layers += [f.slats(12, 64, 56, 42, PLANK, 5), f.beam(9, 102, 62, 5)]
    round_ = f.blank()  # the wall turns away at both sides
    for k, part in enumerate((0.75, 0.5, 0.28)):
        for x in (12 + k * 2, 66 - k * 2):
            pixel.rect(round_, x, 64, 2, 38, mix(PLANK[2], PLANK[0], part))
    layers.append(round_)
    layers += [f.curtain(43, 106, 13, 25, b), f.porthole(27, 84, 6)]
    layers.append(f.grid("tttttttttttttt\nggfgGgFggfgGgf\n.g..g..g...g..", {"t": PLANK[1], "g": "#3f8f6c", "G": "#74c48c", "f": CORAL[2], "F": YELLOW[2]}, 20, 94))
    eave = [p for x in range(3, 76, 15) for p in curve((x, 66 - abs(x - 32.5) * 0.06), (x + 15, 66 - abs(x + 15 - 32.5 - 15) * 0.06), 2.2, 4)[1:]]
    layers.append(f.striped([(40, 18), (50, 34), (77, 66)] + eave[::-1] + [(3, 66), (30, 34)], a, b, 5.5, 0.032, 40))
    layers += [f.wrap(36, 18, 8, 6), f.pulley(40, 9, 5), f.rope([(45, 9), (46, 30), (60, 52)], thick=2)]
    layers.append(f.paper(60, 72, {"pink": "violet", "yellow": "pink", "mint": "gold"}[color], night))
    layers.append(f.tag(15, 72, YELLOW if color == "pink" else CREAM))
    return f.done(layers)


def pod(night: bool, color: str = "yellow") -> np.ndarray:
    """A cabin like a barrel that hangs below a deck. Whoever lives there likes to be rocked."""
    f = House(3, 5, night, 9)
    a, b = SAILS[color]
    layers = [f.rope([(8, 0), (14, 30)], thick=3, line=True), f.rope([(39, 0), (33, 30)], thick=3, line=True)]
    d = ((f.xx + 0.5 - 24) / 18) ** 2 + ((f.yy + 0.5 - 50) / 22) ** 2
    body = (d < 1) & (f.yy > 32)
    img = f.blank()
    dx = (f.xx + 0.5 - 24) / 18
    pixel.paint(img, body, PLANK[2])
    k = np.floor(dx * 5 + 20).astype(int)
    pixel.paint(img, body & (k % 2 == 0), mix(PLANK[2], PLANK[3], 0.5))
    pixel.paint(img, body & (dx > 0.45), mix(PLANK[2], PLANK[1], 0.6))
    pixel.paint(img, body & (dx > 0.75), PLANK[1])
    pixel.paint(img, body & (np.floor(dx * 25 + 100).astype(int) % 5 == 0), mix(PLANK[1], PLANK[2], 0.3))
    for y in (41, 61):
        band = body & (f.yy >= y) & (f.yy < y + 3)
        pixel.paint(img, band, TAR[3])
        pixel.paint(img, band & (f.yy == y + 2), TAR[1])
        pixel.paint(img, band & (f.xx % 4 == 0), TAR[4])
    layers.append(f.layer(img))
    layers.append(f.porthole(24, 51, 6.5))
    layers.append(f.striped([(24, 14), (45, 34), (40, 37), (34, 35), (28, 38), (22, 35), (15, 38), (9, 35), (3, 35)], a, b, 4, 0.05, 24))
    layers += [f.wrap(21, 11, 6, 6), f.rope([(24, 72), (24, 79)], thick=1), f.pearl(22, 74, True)]
    return f.done(layers)
