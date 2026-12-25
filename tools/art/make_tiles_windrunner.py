"""The *Windrunner* from above: the sea she sails on, her hull in pieces, her deck, and the cabin below.

The hull is one drawing of 40 by 18 tiles, the size of `map_windrunner_deck`, cut into pieces. The far
rail and the bow are laid on the ground. The near rail and the ship's side stand in front of whoever
leans on them. The middle pieces repeat every four tiles. `python make_tiles_windrunner.py cells`
prints which cells of that map are deck.
"""

from __future__ import annotations

import sys

import numpy as np

import pixel
import steady
import tiles
from houses import RAMP, blend
from rooms import BRASS, DARK, Room, fewer_colors, rim_tile, shaded_floor, wall_rim
from tiles import T, Page
from windrunner_things import furnish

SEA, HULL, DECK, WOOD, CREAM, TEAL = (RAMP[n] for n in ("deep", "ship_hull", "ship_deck", "wood", "room_cream", "paint_teal"))
FOAM, FROTH = "#e2faec", "#8accd6"


# Ground ----------------------------------------------------------------------------------------------

def sea(variant: int, frame: int) -> np.ndarray:
    """Open water that passes by. A dash is born on the right, runs to the left and is gone before it
    reaches the next tile, so any tile fits beside any other."""
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, SEA[1])
    lit, low = blend(SEA[1], SEA[3], 0.55), blend(SEA[1], SEA[0], 0.55)
    for y, phase, bright in (((3, 0, 0), (11, 2, 0)), ((6, 1, 0),), ((2, 3, 0), (13, 1, 1)), ())[variant]:
        x, n = ((11, 3), (6, 7), (2, 7), (1, 3))[(frame + phase) % 4]
        pixel.rect(img, x, y, n, 1, lit)
        pixel.rect(img, x + 1, y + 1, n, 1, low)
        if bright and n > 3:
            pixel.rect(img, x + 1, y, 2, 1, SEA[4])
    return img


def deck(variant: int) -> np.ndarray:
    """Narrow boards that somebody has scrubbed for two years though nobody asked her to."""
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, DECK[2])
    seam, soft = blend(DECK[2], DECK[1], 0.75), blend(DECK[2], DECK[1], 0.35)
    for y in (4, 9, 15):
        pixel.rect(img, 0, y, T, 1, seam)
    for x, y, n in ((), ((3, 2, 5),), ((8, 12, 5),), ((2, 7, 4), (10, 1, 3)), ((5, 13, 4),))[variant]:
        pixel.rect(img, x, y, n, 1, soft)
        pixel.rect(img, x + 2, y - 1, n - 1, 1, DECK[3])
    if variant in (1, 4):
        x, y, h = (12, 5, 4) if variant == 1 else (4, 10, 5)
        pixel.rect(img, x, y, 1, h, seam)
        for dx in (-2, 2):
            pixel.put(img, x + dx, y + 2, DECK[1])
    if variant == 3:
        pixel.rect(img, 7, 10, 6, 5, blend(DECK[2], DECK[3], 0.6))  # a new board
    return img


def side(variant: int) -> np.ndarray:
    """The ship's side."""
    img = pixel.new(T, T)
    for y in range(T):
        pixel.rect(img, 0, y, T, 1, HULL[1] if y % 6 == 5 else HULL[3] if y % 6 == 0 else HULL[2])
    if variant:
        pixel.rect(img, 9, 6, 1, 5, HULL[1])
    return img


def cabin_floor(variant: int) -> np.ndarray:
    """Broad old boards, darker than the deck, worn pale where feet go."""
    r, img = HULL, pixel.new(T, T)
    base, seam, light = blend(r[3], r[2], 0.35), blend(r[2], r[1], 0.25), blend(r[3], r[4], 0.25)
    pixel.rect(img, 0, 0, T, T, base)
    for y in (7, 15):
        pixel.rect(img, 0, y, T, 1, seam)
    for x, y, n in ((), ((3, 3, 6),), ((8, 11, 5),), ((2, 12, 4), (10, 4, 3)))[variant]:
        pixel.rect(img, x, y, n, 1, blend(base, seam, 0.5))
        pixel.rect(img, x + 2, y - 1, n - 1, 1, light)
    if variant in (1, 3):
        x, y = (12, 0) if variant == 1 else (4, 8)
        pixel.rect(img, x, y, 1, 7, seam)
        for dx in (-2, 2):
            pixel.put(img, x + dx, y + 3, seam)
    return img


def cabin_face(variant: int) -> np.ndarray:
    """The upper half of the cabin's wall: a deck beam, then white-washed planks."""
    c, img = CREAM, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, c[2])
    for y, color in enumerate((DARK[0], HULL[4], HULL[3], HULL[2], HULL[0], c[1], blend(c[2], c[1], 0.5))):
        pixel.rect(img, 0, y, T, 1, color)
    for x in (3, 11):
        pixel.rect(img, x, 6, 1, 10, blend(c[2], c[1], 0.75))
        pixel.rect(img, x + 1, 7, 1, 9, blend(c[2], c[3], 0.7))
    if variant == 1:
        pixel.put(img, 7, 9, c[1])
        pixel.put(img, 7, 13, c[1])
    return img


def cabin_foot(variant: int) -> np.ndarray:
    c, img = CREAM, pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, c[2])
    for x in (3, 11):
        pixel.rect(img, x, 0, 1, 6, blend(c[2], c[1], 0.75))
        pixel.rect(img, x + 1, 0, 1, 6, blend(c[2], c[3], 0.7))
    pixel.rect(img, 0, 5, T, 1, HULL[4])
    pixel.rect(img, 0, 6, T, 1, HULL[1])
    pixel.rect(img, 0, 7, T, 6, TEAL[2])
    for x in range(0, T, 4):
        pixel.rect(img, x, 7, 1, 6, TEAL[1])
        pixel.rect(img, x + 1, 7, 1, 6, blend(TEAL[2], TEAL[3], 0.5))
    if variant == 1:
        pixel.rect(img, 9, 9, 3, 2, blend(TEAL[2], CREAM[1], 0.45))  # paint has come off
    pixel.rect(img, 0, 13, T, 1, HULL[3])
    pixel.rect(img, 0, 14, T, 1, HULL[1])
    pixel.rect(img, 0, 15, T, 1, HULL[0])
    return img


def ladder() -> np.ndarray:
    """The steep stair between the cabin and the deck, lit from above."""
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, "#5a3134")
    for y in range(0, T, 4):
        pixel.rect(img, 3, y, 10, 1, WOOD[4])
        pixel.rect(img, 3, y + 1, 10, 1, WOOD[3])
        pixel.rect(img, 3, y + 2, 10, 1, HULL[0])
    for x, light, dark in ((1, WOOD[4], WOOD[2]), (13, WOOD[3], WOOD[1])):
        pixel.rect(img, x, 0, 1, T, light)
        pixel.rect(img, x + 1, 0, 1, T, dark)
    pixel.rect(img, 0, 0, 1, T, HULL[0])
    pixel.rect(img, 15, 0, 1, T, HULL[0])
    return img


# The hull --------------------------------------------------------------------------------------------

W, H = 640, 288
STERN, MIDDLE, TIP, STEM = 50, 480, 606, 592
CENTER, HALF, RAIL, INNER, SIDE = 129.0, 87.0, 5, 22, 39


class Ship(Room):
    """Her lines: for every column of pixels, where the rails run and where the water begins."""

    def __init__(self) -> None:
        super().__init__(40, 18)
        x = np.arange(W) + 0.5
        curve = lambda t: steady.power(1 - steady.power(np.clip(t, 0, 1), 2.2), 0.8)
        broad = curve((x - MIDDLE) / (TIP - MIDDLE))
        corner = 9 * (1 - np.sqrt(1 - np.clip((STERN + 14 - x) / 14, 0, 1) ** 2))
        self.far = np.round(CENTER - HALF * broad + corner)
        self.near = np.round(CENTER + HALF * broad - corner)
        deep = np.round(172 + (CENTER + HALF + SIDE - 172) * curve((x - MIDDLE) / (STEM - MIDDLE)))
        stem = np.round(172 - (x - STEM) / (TIP - STEM) * 34)
        self.water = np.where(x > STEM, stem, deep) - corner
        self.along = (x > STERN) & (x < TIP)
        self.x = x

    def flat(self) -> np.ndarray:
        """The far rail from inside, the boards at the bow, the rail across the stern."""
        img, y, h = pixel.new(W, H), self.yy, HULL
        far, near, on = self.far, self.near, self.along
        boards = on & (y >= far + INNER) & (y < near + 2)
        whole = np.tile(deck(0), (18, 40, 1))
        img[boards] = whole[boards]
        pixel.paint(img, boards & (y < far + INNER + 3), blend(DECK[2], DECK[1], 0.75))
        wall = on & (y >= far + RAIL) & (y < np.minimum(far + INNER, near))
        depth = y - far - RAIL
        pixel.paint(img, wall, blend(h[3], h[2], 0.35))
        for seam in (5, 11):
            # Where the rail turns steeply, the seams would only flicker.
            pixel.paint(img, wall & (depth == seam) & (self.xx < 572), h[1])
            pixel.paint(img, wall & (depth == seam + 1) & (self.xx < 556), h[3])
        pixel.paint(img, wall & (depth < 2), h[1])
        post = self.xx % 32
        pixel.paint(img, wall & (post > 12) & (post < 18), h[2])
        pixel.paint(img, wall & (post == 13), h[4])
        pixel.paint(img, wall & (post == 17), h[1])
        pixel.paint(img, wall & (depth == INNER - RAIL - 1), h[0])
        # Across the stern: only the top of the rail shows.
        across = (self.xx >= STERN - 6) & (self.xx < STERN) & (y >= far[STERN] + 2) & (y < near[STERN] + RAIL)
        for k, tone in enumerate((h[0], h[4], h[3], h[3], h[2], h[0])):
            pixel.paint(img, across & (self.xx == STERN - 6 + k), tone)
        self.cap(img, far, on)
        return img

    def cap(self, img: np.ndarray, line: np.ndarray, on: np.ndarray) -> None:
        """The top of a rail, with a brass stud now and then."""
        h, d = HULL, self.yy - line
        pixel.paint(img, on & (d == -1), h[0])
        for k, tone in enumerate((h[4], h[3], h[3], h[2], h[0])):
            pixel.paint(img, on & (d == k), tone)
        pixel.paint(img, on & (d == 1) & (self.xx % 32 > 13) & (self.xx % 32 < 16), BRASS[4])

    def front(self) -> np.ndarray:
        """The near rail and the ship's side down to the water."""
        img, y, h = pixel.new(W, H), self.yy, HULL
        on = self.along | ((self.xx >= STERN - 6) & (self.xx <= STERN))
        near = np.where(self.x < STERN, self.near[STERN], self.near)
        water = np.where(self.x < STERN, self.water[STERN], self.water)
        plank = on & (y >= near + RAIL) & (y < water)
        depth, up = y - near - RAIL, water - y
        pixel.paint(img, plank, h[2])
        pixel.paint(img, plank & (depth < 15), h[3])
        for seam in (14, 20, 26, 32):
            pixel.paint(img, plank & (depth == seam), h[1])
            if seam < 26:
                pixel.paint(img, plank & (depth == seam + 1), h[3])
        pixel.paint(img, plank & (depth < 2), h[1])
        pixel.paint(img, plank & (depth >= 3) & (depth < 9), TEAL[2])
        pixel.paint(img, plank & (depth == 3), TEAL[3])
        pixel.paint(img, plank & (depth == 9), BRASS[2])
        pixel.paint(img, plank & (depth == 10), h[1])
        chips = plank & (depth > 3) & (depth < 9) & ((self.xx * 7 + (y - near) * 13) % 64 < 5)
        pixel.paint(img, chips, blend(TEAL[2], h[3], 0.5))
        pixel.paint(img, plank & (up < 6), h[1])
        pixel.paint(img, plank & (up < 3), h[0])
        # The bow turns away from the light.
        turn = plank & (self.xx > 560) & (depth > 10)
        for old, new in ((h[3], h[2]), (h[2], blend(h[2], h[1], 0.6))):
            pixel.paint(img, turn & (img[..., :3] == pixel.rgb(old)).all(axis=2), new)
        pixel.paint(img, plank & (self.xx >= TIP - 4), h[4])
        # Portholes of the cabin.
        for cx in range(128, 480, 64):
            cy = self.near[cx] + RAIL + 20
            ring, glass = self.oval(cx, cy, 5, 5), self.oval(cx, cy, 3.4, 3.4)
            pixel.paint(img, ring, BRASS[1])
            pixel.paint(img, ring & (self.xx + y < cx + cy - 1), BRASS[3])
            pixel.paint(img, glass, "#e9d6a2")
            pixel.paint(img, glass & (self.xx + y < cx + cy - 1), "#fff2c8")
        self.cap(img, near, on)
        for k, tone in enumerate((h[0], h[4])):
            pixel.paint(img, on & (self.xx == STERN - 6 + k) & (y > near) & (y < water), tone)
        return img

    def foam(self, frame: int) -> np.ndarray:
        """White water along her side, high at the bow, and a wake that opens behind her."""
        img, x, y = pixel.new(W, H), self.xx, self.yy
        slide = (x + frame * 4) % 16
        wave = np.array([0, 0, 1, 1, 2, 2, 2, 1, 1, 0, 0, -1, -1, -1, 0, 0])[slide]
        water = np.where(self.x < STERN, self.water[STERN], self.water)
        bow = np.clip((x - 530) / 60, 0, 1) * 2
        on = (x >= STERN - 6) & (x < STEM + 10)
        line = y - water
        pixel.paint(img, on & (line >= -1 - bow / 2) & (line < 2 + wave + bow), FOAM)
        pixel.paint(img, on & (line >= 2 + wave + bow) & (line < 4 + wave + bow) & (slide % 8 < 5), FROTH)
        pixel.paint(img, on & (np.abs(line - 9 - bow - wave) < 1) & (slide > 2) & (slide < 10), blend(SEA[1], SEA[4], 0.55))
        # On the far side only the crest shows over the rail.
        crest = self.far - y
        pixel.paint(img, self.along & (x < 596) & (crest > 1) & (crest < 3 + wave + bow * 0.8) & (slide > 5), FOAM)
        pixel.paint(img, self.along & (crest >= 3) & (crest < 6) & (slide < 4), FROTH)
        # The bow wave stands off from the stem.
        d = steady.hypot((x - 604) / 1.1, y - 160)
        ring = (d > 13 + wave * 0.6) & (d < 15.4 + wave * 0.6) & (x > 606) & (y > 158)
        pixel.paint(img, ring, FOAM)
        pixel.paint(img, (d >= 18 + wave) & (d < 19.6 + wave) & (x > 604) & (y > 164) & (slide > 5), FROTH)
        for px, py in (((612, 150), (618, 158), (608, 143)), ((615, 146), (621, 160), (610, 141)), ((611, 144), (619, 153), (606, 141)), ((614, 151), (622, 156), (609, 146)))[frame]:
            pixel.rect(img, px, py, 2, 2, FOAM)
        # The wake.
        for sign, start in ((-1, self.far[STERN] + 8), (1, self.water[STERN])):
            away = (STERN - 6 - x) * 0.34 * sign + start
            near_line = np.abs(y - away - wave * sign) < 2.4 - (STERN - x) * 0.02
            pixel.paint(img, (x < STERN - 6) & near_line, FOAM)
            pixel.paint(img, (x < STERN - 6) & (np.abs(y - away + sign * 7) < 1) & (slide < 9), FROTH)
        churn = (x < STERN - 6) & (y > self.far[STERN] + 20) & (y < self.water[STERN] - 12)
        pixel.paint(img, churn & ((x * 3 + frame * 12 + y * 5 % 48) % 48 < 13) & (y % 9 == 4), FROTH)
        pixel.paint(img, churn & ((x * 3 + frame * 12 + y * 7 % 48) % 48 < 8) & (y % 18 == 9), FOAM)
        return img


def cut(img: np.ndarray, col: int, row: int, w: int, h: int) -> np.ndarray:
    return img[row * T:(row + h) * T, col * T:(col + w) * T]


# Pieces: name, column, row, width, height. The middle pieces are laid from column 6 to 29.
FLAT = (("hull_stern", 2, 2, 4, 12), ("hull_middle", 6, 2, 4, 3), ("hull_bow", 30, 2, 8, 12))
FRONT = (("side_stern", 2, 12, 4, 5), ("side_middle", 6, 13, 4, 4), ("side_bow", 30, 7, 8, 10))
WATER = (("foam_stern", 2, 14, 4, 3), ("foam_middle", 6, 15, 4, 2), ("foam_bow_a", 30, 14, 4, 3), ("foam_bow_b", 34, 8, 4, 9),
         ("foam_wake_a", 0, 1, 3, 6), ("foam_wake_b", 0, 7, 3, 6), ("foam_wake_c", 0, 13, 3, 5), ("foam_bow_c", 38, 8, 2, 4), ("foam_far", 6, 2, 4, 1), ("foam_far_bow", 34, 3, 4, 5), ("foam_far_turn", 30, 1, 4, 3))


def cells(ship: Ship) -> None:
    """Prints the deck as a grid: d where a whole cell can be walked on."""
    boards = ship.along & (ship.yy >= ship.far + INNER - 2) & (ship.yy < ship.near + 9)
    for row in range(18):
        print("".join("d" if cut(boards, col, row, 1, 1).all() else "O" if cut(boards, col, row, 1, 1).any() else "~" for col in range(40)))


# The shell of the cabin ------------------------------------------------------------------------------

def shell(frame: int) -> np.ndarray:
    """The cabin as if somebody had lifted the deck off: the ship's side around it, and foam around that."""
    f = Room(20, 12)
    w, h = f.w, f.h
    far = np.maximum(np.abs(f.xx + 0.5 - w / 2) - (w / 2 - 14), 0) ** 2 + np.maximum(np.abs(f.yy + 0.5 - h / 2) - (h / 2 - 14), 0) ** 2
    d = 14 - np.sqrt(far)  # how far inside the rounded outline
    img = pixel.new(w, h)
    along = (f.xx - f.yy + frame * 4) % 16
    ring = d < 9
    pixel.paint(img, ring, SEA[1])
    pixel.paint(img, ring & (d >= 1) & (d < 3) & (along < 9), FROTH)
    pixel.paint(img, ring & (d >= 2.4 - (along > 8)) & (d < 9), FOAM)
    for start, tone in ((4, HULL[0]), (5, HULL[4]), (6, HULL[3]), (8, HULL[2]), (9, HULL[0])):
        pixel.paint(img, (d >= start) & (d < 10), tone)
    return img


SHELL = (("shell_top", 4, 0, 4, 1), ("shell_bottom", 4, 11, 4, 1), ("shell_left", 0, 1, 1, 5), ("shell_right", 19, 1, 1, 5))


def build() -> Page:
    page = Page()
    page.info["tiles"]["deep"] = {"at": page._place(np.hstack([sea(v, f) for v in range(4) for f in range(4)])), "count": 4, "frames": 4}
    page.new_row()
    page.ground("deck", [deck(v) for v in range(5)])
    page.ground("hull", [side(v) for v in range(2)])
    page.ground("floor", [cabin_floor(v) for v in range(4)])
    page.ground("wall", [rim_tile()])
    page.ground("wall_face", [cabin_face(v) for v in range(2)])
    page.ground("wall_foot", [cabin_foot(v) for v in range(2)])
    page.new_row()
    page.ground("ladder", [ladder()])
    page.edge("wall/floor", wall_rim)
    page.same_edge("wall/ladder", "wall/floor")
    page.edge("floor/wall", shaded_floor(cabin_floor(0), "ship_hull"))

    ship = Ship()
    flat, front, foam = ship.flat(), ship.front(), [ship.foam(k) for k in range(4)]
    for name, *box in FLAT:
        piece = cut(flat, *box).copy()
        if name == "hull_middle":
            piece[2 * T + 3:] = 0  # of the deck, only the shade under the rail
        page.thing(name, piece)
    page.new_row()
    for name, *box in FRONT:
        page.thing(name, cut(front, *box))
    page.new_row()
    for name, *box in WATER:
        page.thing(name, [[cut(f, *box) for f in foam]])
        page.new_row()
    rims = [shell(k) for k in range(4)]
    for name, *box in SHELL:
        page.thing(name, [[cut(r, *box) for r in rims]])
    for k, (col, row) in enumerate(((0, 0), (16, 0), (0, 11), (16, 11))):
        page.thing(f"shell_corner_{'abcd'[k]}", [[cut(r, col, row, 4, 1) for r in rims]])
    page.new_row()
    furnish(page)
    fewer_colors(page)
    return page


if __name__ == "__main__":
    if sys.argv[1:] == ["cells"]:
        cells(Ship())
    else:
        build().save("windrunner")
