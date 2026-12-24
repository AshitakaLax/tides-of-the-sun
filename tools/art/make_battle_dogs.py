"""Champ and Sophie in battle: 32x32 frames, facing left, unlit and lit, and Sophie in the Ironwood Collar."""

from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np

import palette
import pixel
import steady
from make_dogs import ink
from rig import Point, Rig, add

W, H = 32, 32
GROUND = 30
RAMP = palette.RAMPS

CHAMP_HEAD = """
..dd......dd..
.ddde....eddd.
.dDdeefeeedDd.
.d.efewweed.d.
..eefewweede..
..eddewwedde..
..eEEwweEEed..
..fEEwweEEde..
..eewwwwweed..
.wwwwwwwweed..
.NNNwwwvvede..
.NNNwwvvudd...
..mmmmmuud....
...uuuuu......
"""
SOPHIE_HEAD = """
.ddd.......ddd.
dddee.fee.eeddd
dDdeeffeeeeedDd
dD.effffeeeeeDd
d.eefffeeeeeedd
..eddfeeeddeed.
..eEEffeeEEeed.
..fEEffeeEEeed.
..effffeeeeeed.
.NNNNfffeeeeed.
.NNNNvvveeeed..
.mmmmmmmmmDed..
..mmmmmmmDeed..
...mmmmmDdee...
....mmmDddd....
"""
# Far eye and near eye, two rows each, and the rows of the mouth.
EYES = {"open": ("WX YX", "WX YX"), "fierce": ("dX YX", "Xd WX"), "half": ("dd XX", "dd XX"), "shut": ("ee XX", "ee XX"), "hurt": ("Xe eX", "eX Xe")}
CHAMP_MOUTH = {"calm": "DDDDD", "bark": "WkkkD", "pant": "DkKKD"}
SOPHIE_MOUTH = {
    "calm": ("DDDDDDDDD", "eeeeeee", "ddddd", "DDD"),
    "grin": ("DkWkkkWkk", "DkKKKkk", "kKKKk", "KKk"),
    "bark": ("DWkkkkkWk", "DkkkkkW", "WkkkD", "DDD"),
}
CHARTS = """
.vwwwv..
vwuwwuv.
qmnqnnqo
pnnqnnqm
pmnqnnqm
zmnTnnTm
.mmmmmm.
"""
CUFF = "pqqp\nszzt\npqqp"
GUARD = "tTtts\ntyZyt\nszyzs\n.tts."
MEDAL = ".y.\nyZz\n.z."
ROSE = ".t.\ntTs\n.s."
SUN = ".TTt.\nTyzyT\ntzZzt\ntyzys\n.sss."


@dataclass
class Dog:
    head: Point
    chest: Point
    rump: Point
    paws: tuple[Point, Point, Point, Point]  # front near, front far, hind near, hind far
    tail: tuple[Point, ...]
    eyes: str = "open"
    mouth: str = "calm"
    fur: dict = field(default_factory=dict)  # sparks, scarf lift and other extras


F = Rig(W, H)
TAIL = (2.8, 2.6, 2.2, 1.6)  # how thick it is, from root to tip


def stripes(img: np.ndarray, ramp: list[str], origin: Point, across: bool) -> None:
    """Champ's brindle: uneven dark bands that follow the part they lie on."""
    yy, xx = np.mgrid[0:H, 0:W]
    x, y = xx - round(origin[0]), yy - round(origin[1])
    wave = np.array([0, 1, 1, 0, -1, -1])
    bands = (y + wave[x % 6] // 1) % 4 == 0 if across else (x * 2 + y + wave[y % 6]) % 8 < 2
    coat = np.zeros((H, W), bool)
    for shade in ramp[2:4]:
        coat |= (img[..., :3] == pixel.rgb(shade)).all(axis=2) & (img[..., 3] == 255)
    pixel.paint(img, coat & bands, ramp[1])


def leg(points: list[Point], widths: list[float], coat: str, striped: bool, far: bool) -> list[np.ndarray]:
    ramp = RAMP[coat]
    x, y = points[-1]
    w = widths[-1]
    shin = points[:-1] + [(x, y - w / 2)]  # the foot hides the round end
    img = F.tone(F.limb_mask(shin, widths), ramp, lit=0 if far else 1)
    if far:
        pixel.paint(img, img[..., 3] == 255, ramp[1])
        pixel.paint(img, pixel.shift(img[..., 3] == 255, 1, 0) & (img[..., 3] == 255), palette.mix(ramp[1], ramp[0], 0.35))
    elif striped:
        stripes(img, ramp, points[0], True)
    foot = pixel.poly(W, H, [(x - w / 2 - 1, y + 1), (x - w / 2 - 0.8, y - 0.4), (x + w / 2 - 0.4, y - 0.4), (x + w / 2, y + 1)])
    toes = F.tone(foot, RAMP["white"], lit=0 if far else 1)
    if far:
        pixel.paint(toes, foot, RAMP["white"][1])
    return [F.layer(img), F.layer(toes)]


def inside(p: Dog, low: float) -> Dog:
    """The pose with head, tail and paws a pixel inside the frame, so that its edge never cuts the outline."""
    tail = tuple((min(x, W - 1 - w / 2), y) for (x, y), w in zip(p.tail, TAIL))
    return replace(p, head=(max(p.head[0], 1), max(p.head[1], 1)), tail=tail, paws=tuple((max(x, low), y) for x, y in p.paws))


def draw(p: Dog, who: str, colors: dict[str, str]) -> np.ndarray:
    champ = who == "champ"
    p = inside(p, 3.7 if champ else 4.7)
    coat, scarf = ("brindle", "teal") if champ else ("redbrown", "red")
    ramp = RAMP[coat]
    (cx, cy), (rx, ry) = p.chest, p.rump
    deep, waist, haunch = (9.8, 6.0, 8.0) if champ else (13.6, 11.6, 11.8)
    fw, hw = ([4.6, 3.6, 3.2], [6.4, 4.0, 2.8, 2.8]) if champ else ([6.6, 5.6, 5.2], [8.0, 6.0, 5.0, 5.0])
    front, front_far, hind, hind_far = p.paws
    layers = []
    tail = F.tone(F.limb_mask(list(p.tail), list(TAIL[:len(p.tail)])), ramp)
    if champ:
        stripes(tail, ramp, p.tail[0], True)
        tip = F.limb_mask([p.tail[-1]], [3.4]) & (tail[..., 3] == 255)
        pixel.paint(tail, tip, ramp[1])
    layers.append(F.layer(tail))

    def hind_leg(hip: Point, paw: Point, far: bool) -> list[np.ndarray]:
        drop = paw[1] - hip[1]
        knee = (hip[0] * 0.6 + paw[0] * 0.4 - 1.6, hip[1] + drop * 0.42)
        hock = (paw[0] + 1.6, paw[1] - max(drop * 0.32, 1.5))
        return leg([hip, knee, hock, paw], hw, coat, champ, far)

    def front_leg(shoulder: Point, paw: Point, far: bool) -> list[np.ndarray]:
        elbow = (shoulder[0] * 0.5 + paw[0] * 0.5 + 0.7, shoulder[1] * 0.5 + paw[1] * 0.5)
        return leg([shoulder, elbow, paw], fw, coat, champ, far)

    out = 1.0 if champ else 1.6
    layers += hind_leg((rx - 2.5, ry + 1), hind_far, True)
    layers += front_leg((cx - 3 * out, cy + 2), front_far, True)
    # Trunk: chest, waist and haunch in one shape.
    mask = F.limb_mask([p.chest, ((cx * 0.45 + rx * 0.55), cy * 0.45 + ry * 0.55 - (0.8 if champ else 0)), p.rump], [deep, waist, haunch])
    trunk = F.tone(mask, ramp, lit=1, dark=2)
    if champ:
        stripes(trunk, ramp, p.rump, False)
    layers.append(F.layer(trunk))
    layers += hind_leg((rx + 0.6, ry + 1.2), hind, False)
    # White chest patch, harness and its badge.
    size = 4.2 if champ else 5.4
    layers.append(F.limb([(cx - 2.4 * out, cy + 1), (cx - 1.8 * out, cy + 4.6 * out)], [size, size - 1.2], "white", line=False))
    layers += front_leg((cx + 2.2, cy + 2.4), front, False)
    strap = [(cx + 3.4 * out, cy - deep / 2 + 0.5), (cx + 4.2 * out, cy), (cx + 3 * out, cy + deep / 2 - 1)]
    layers.append(F.limb(strap, [2.0, 2.0, 2.0], "leather", line=False))
    layers.append(F.limb([(cx - 5.4 * out, cy + 1.6), (cx - 2.4 * out, cy + 4), (cx + 3 * out, cy + 1)], [2.0, 2.6 if champ else 4.4, 2.0], "leather", line=False))
    if champ:
        layers.append(F.grid(ROSE, colors, cx - 4, cy + 3))
        if "pack" not in p.fur:
            layers.append(F.grid(CHARTS, colors, (cx + rx) / 2 - 1.5, (cy + ry) / 2 - 8.4 + p.fur.get("low", 0)))
    else:
        layers.append(F.grid("tTTt.\nTnntt\ntnnmt\n.ttts", colors, cx + 3.6, cy - 6.4))
    for (sx, sy), paw, far in (((cx - 3 * out, cy + 2), front_far, True), ((cx + 2.2, cy + 2.4), front, False)):
        mid = (sx * 0.34 + paw[0] * 0.66, sy * 0.34 + paw[1] * 0.66)
        layers.insert(len(layers) if not far else 5, F.grid(CUFF if champ else GUARD, colors, mid[0] - (1.4 if champ else 2.2), mid[1] - (1.6 if champ else 2.2)))
    # Bandana around the neck, knotted behind, with two loose ends.
    hx, hy = p.head
    neck = (hx + (10.5 if champ else 11.5), hy + 11)
    collar, drop = "a" in colors, 0
    if collar:  # the bandana sits below it
        cy, drop = cy + 1.6, 2.4
        neck = add(neck, 2.4, 1.6)
    lift = p.fur.get("scarf", 0)
    layers.append(F.limb([(hx + 8, hy + 10), (cx - 0.5, cy - 1)], [7 if champ else 9, 9.5 if champ else 12], coat, line=False, lit=0, dark=0))
    for dy in (0, 3):
        layers.append(F.limb([add(neck, 1, 0), add(neck, 4, -1.6 + dy - lift * 0.5), add(neck, 6.6, -0.4 + dy * 1.4 - lift)], [2.0, 2.8, 1.4], scarf))
    kerchief = [(hx + 2, hy + 11.5), (neck[0] + 1.6, neck[1] - 1.8), (neck[0] + 2, neck[1] + 2), (cx + 1, cy + 0.6 + drop), (cx - 3 * out, cy + (3.4 if champ else 2.0) + drop), (cx - 5.6 * out, cy - 0.6 + drop)]
    layers.append(F.cloth(kerchief, scarf, folds=[((hx + 5, hy + 14), (neck[0], neck[1] + 1)), ((cx - 3, cy), (cx + 1, cy - 1.6))], lights=[((hx + 4, hy + 12.4), (neck[0], neck[1] - 0.6))]))
    if collar:
        layers += ironwood(hx, hy, colors)
    if champ:
        layers.append(F.grid(MEDAL, colors, cx - 4.5, cy + 0.2))
    else:
        layers.append(F.grid(SUN, colors, cx - 6.4, cy + 1.4))
    layers.append(F.grid(face(who, p.eyes, p.mouth), colors, hx, hy))
    out_img = pixel.stack(layers, palette.LINE_OF)
    pixel.over(out_img, F.dots(p.fur.get("sparks", [])))
    return out_img


def ironwood(hx: float, hy: float, colors: dict[str, str]) -> list[np.ndarray]:
    """The Ironwood Collar: a wide dark band under the jaw, carved with a groove, with brass bars and a stud."""
    curve = [(hx + 2.4, hy + 14), (hx + 6.4, hy + 16), (hx + 11, hy + 15.2), (hx + 14.6, hy + 11.6), (hx + 15.6, hy + 8.4)]
    mask = F.limb_mask(curve, [4.6, 5, 5.4, 5.4, 4.6])
    band = F.tone(mask, RAMP["ironwood"], lit=0, dark=1)
    yy, xx = np.mgrid[0:H, 0:W]
    x, y = xx - round(hx), yy - round(hy)
    groove = F.limb_mask([(a + 0.4, b + 0.2) for a, b in curve], [1.4] * len(curve))
    pixel.paint(band, groove & ((x + y) % 5 != 0), colors["a"])
    pixel.paint(band, pixel.shift(groove, 0, 1) & mask & ~groove, colors["c"])
    for bar in (4, 9):
        pixel.paint(band, mask & (x == bar), colors["t"])
        pixel.paint(band, mask & (x == bar) & ~pixel.shift(mask, 0, 1), colors["T"])
    return [F.layer(band), F.grid(".t.\ntTt\n.ts", colors, hx + 13, hy + 12)]


def face(who: str, eyes: str, mouth: str) -> str:
    rows = [list(r) for r in (CHAMP_HEAD if who == "champ" else SOPHIE_HEAD).strip("\n").split("\n")]
    eye_rows = [i for i, r in enumerate(rows) if "E" in r]
    for i, pair in zip(eye_rows, zip(*(e.split() for e in EYES[eyes]))):
        spots = [c for c, v in enumerate(rows[i]) if v == "E"]
        rows[i][spots[0]:spots[0] + 2], rows[i][spots[2]:spots[2] + 2] = pair
    words = [CHAMP_MOUTH[mouth]] if who == "champ" else list(SOPHIE_MOUTH[mouth])
    for row in rows:
        if "m" in row:
            word = words.pop(0)
            start = row.index("m")
            row[start:start + len(word)] = word
    return "\n".join("".join(r) for r in rows)


CHAMP = Dog(head=(1, 1), chest=(11.5, 17.5), rump=(23, 16.5), paws=((13.5, GROUND), (7.5, GROUND), (25, GROUND), (20.5, GROUND)),
            tail=((26, 14.5), (29, 11.5), (30, 7), (28.4, 3)))
SOPHIE = Dog(head=(1, 1), chest=(12.5, 18), rump=(22, 18.6), paws=((15, GROUND), (7.5, GROUND), (24.5, GROUND), (19.5, GROUND)),
             tail=((27, 16), (29.4, 18.6), (30.4, 22)), mouth="grin")


def moved(p: Dog, dx: float = 0, dy: float = 0, head: Point = (0, 0), **changes) -> Dog:
    """The body shifted by dx and dy over feet that stay where they are; `head` moves on top of that."""
    new = replace(p, head=add(p.head, dx + head[0], dy + head[1]), chest=add(p.chest, dx, dy), rump=add(p.rump, dx, dy),
                  tail=tuple(add(t, dx, dy) for t in p.tail))
    return replace(new, **changes)


def wag(p: Dog, x: float, y: float = 0) -> tuple[Point, ...]:
    """The tail bent so that its tip moves by x and y."""
    n = len(p.tail) - 1
    return tuple(add(t, x * i / n, y * i / n) for i, t in enumerate(p.tail))


def wind(phase: float, rise: float) -> list[tuple[float, float, str]]:
    """Teal and pale gold ribbons around Champ's paws, with leaves caught in them."""
    out = []
    for i in range(46):
        a = i / 45 * 5.2 + phase
        if steady.cos(a) > -0.35:
            x, y = 15 + steady.sin(a) * (14 - i * 0.05), 28 - i / 45 * rise + steady.cos(a) * 2
            out += [(x, y + 1, "#30a59f"), (x, y, ("#b8fbf4", "#7bdcc4", "#f8e9a0")[(i // 6) % 3])]
    for k in range(3):
        x, y = 4 + (k * 11 + phase * 4) % 26, 25 - rise * (0.3 + k * 0.3)
        out += [(x, y, "#8cc454"), (x + 1, y, "#4f9a4a"), (x, y - 1, "#cfe37c")]
    return out


PUFFS = ("..wv.\n.wwwv\nvwwvu", ".wv..\nwwvwv\n.vuvu", "w..v.\n.v..u")


def dust(step: int, spots: tuple[float, ...]) -> list[tuple[float, float, str]]:
    """Plain puffs on the ground around unlit paws. They rise a little and fall apart with each step."""
    pale = dict(zip("uvw", RAMP["rock"][1:]))
    return [(x + c - step, 28 - step + r, pale[v]) for x in spots for r, row in enumerate(PUFFS[step].split("\n")) for c, v in enumerate(row) if v != "."]


def gust(rise: float) -> list[tuple[float, float, str]]:
    """Three short lines of plain air that lift with his bandana."""
    white = RAMP["white"]
    return [(x + i, 27 - rise * k, white[3 if i < n - 2 else 1]) for x, n, k in ((0, 4, 0.3), (24, 7, 0.4), (27, 5, 0.75)) for i in range(n)]


def quake(x: float, r: float, hop: float) -> list[tuple[float, float, str]]:
    """Rings of amber light and jumping stones around Sophie's paw."""
    out = []
    for k, rr in enumerate((r, r * 0.6)):
        for i in range(int(rr * 5)):
            a = 2 * np.pi * i / int(rr * 5)
            y = 30 + steady.sin(a) * rr * 0.24
            if y <= 31:
                out.append((x + steady.cos(a) * rr, y, ("#ffc764", "#fff6d2", "#f08c2a")[(i + k) % 3]))
    for i, dx in enumerate((-6, 3, 7, 11)):
        if hop:
            y = 28 - hop * (1 + i % 2 * 0.7)
            out += [(x + dx, y, "#b9ac9f"), (x + dx + 1, y, "#857a86"), (x + dx, y - 1, "#e2d6b8")]
    return out


def streak(y: float, count: int, colors: tuple[str, str]) -> list[tuple[float, float, str]]:
    """Speed lines behind a lunge."""
    return [(18 + (k * 5) % 9 + i, y + k * 4, colors[k % 2]) for k in range(count) for i in range(5)]


def poses(who: str, colors: dict[str, str], lit: bool) -> list[list[np.ndarray]]:
    champ = who == "champ"
    base = CHAMP if champ else SOPHIE
    rest = "calm" if champ else "grin"
    d = lambda p: draw(p, who, colors)
    t = 1.5 if champ else 0.6
    idle = [d(moved(base, dy=dy, head=(0, h), tail=wag(moved(base, dy=dy), w))) for dy, h, w in ((0, 0, 0), (0.6, 0, -t), (0.6, 1, -2 * t), (0, 1, -t))]
    crouch = moved(base, -0.5, 1.6, (0, 1.4), eyes="fierce", mouth="calm", rump=add(base.rump, 0, 0.4))
    ready = [d(moved(crouch, dy=dy, tail=wag(moved(base, dy=dy), w, 1), fur={"scarf": abs(w)})) for dy, w in ((0, -1), (0.8, -2), (0.8, -1), (0, 0))]
    fnear, ffar, hnear, hfar = base.paws
    back = moved(base, 1.4 if champ else 0.8, 2.4, (0, 1), eyes="fierce", mouth="calm", rump=add(base.rump, 0.6 if champ else 0.2, 2.4), paws=(add(fnear, 1, 0), add(ffar, 1, 0), hnear, hfar))
    leap = moved(base, -1, -0.6, (0, 0), eyes="fierce", mouth="bark", chest=add(base.chest, -0.5, -1.4), rump=add(base.rump, -0.5, 0),
                 paws=((8, 23), (3.5, 25), add(hnear, 1.5, 0), add(hfar, 2, 0)), tail=wag(base, 1, 3), fur={"scarf": 3, "sparks": streak(15, 3, ("#ffffff", "#bfe6dc" if champ else "#ffd9a0"))})
    bite = moved(base, -1, 2.6, (0, 1.6), eyes="fierce", mouth="bark", rump=add(base.rump, 0, -0.6), paws=((9, GROUND), (4.5, GROUND), add(hnear, 1, 0), add(hfar, 1.5, 0)),
                 tail=wag(base, 1, 1), fur={"scarf": 2, "sparks": [(x, y, c) for x, y, c in ((1, 24, "#ffffff"), (0, 27, "#ffffff"), (3, 27, "#fff6c4"), (6, 26, "#fff6c4"), (2, 29, "#ffffff"))]})
    attack = [d(back), d(leap), d(bite), d(moved(crouch, dy=-0.6))]
    # Before the core wakes nothing glows: dust for the ribbons and the rings, and lines for the shield.
    whirl = wind if lit else (lambda phase, rise: dust(int(rise > 8), (22, 8)) + gust(rise) if rise > 3 else [])
    shake = quake if lit else (lambda x, r, hop: dust(int(hop > 3), (-1, 11, 17)) + quake(x, 0, hop))
    if champ:
        cast = [d(moved(crouch, dy=-0.4, eyes="shut", fur={"sparks": whirl(0, 3)})),
                d(moved(base, dy=0.5, eyes="open", fur={"scarf": 1, "sparks": whirl(1.4, 8)})),
                d(moved(base, head=(0, -0.6), mouth="bark", fur={"scarf": 3, "sparks": whirl(2.8, 15)}, paws=((13.5, GROUND), (4.5, 26), hnear, hfar))),
                d(moved(base, head=(0, -0.6), mouth="bark", fur={"scarf": 4, "sparks": whirl(4.2, 21)}, paws=((13.5, GROUND), (4.5, 25), hnear, hfar)))]
    else:
        cast = [d(moved(base, 0.3, 0.6, eyes="fierce", mouth="calm")),
                d(moved(base, 0.3, 0, (0, 0), eyes="fierce", mouth="calm", paws=(fnear, (4.5, 24), hnear, hfar), fur={"scarf": 1})),
                d(moved(base, -0.6, 1.8, (0, 1), eyes="fierce", mouth="bark", paws=(fnear, (6, GROUND), hnear, hfar), fur={"scarf": 3, "sparks": shake(8, 7, 3)})),
                d(moved(base, -0.6, 1.4, (0, 1), eyes="fierce", mouth="bark", paws=(fnear, (6, GROUND), hnear, hfar), fur={"scarf": 2, "sparks": shake(9, 12, 7)}))]
    hurt = [d(moved(base, 1.6 if champ else 1, 0.4, (1, -0.4), eyes="hurt", mouth="bark" if champ else "calm", rump=add(base.rump, 0.2, 1), tail=wag(moved(base, 1), 0, 5), fur={"scarf": 2})),
            d(moved(base, 1 if champ else 0.6, 1, (0.6, 0.6), eyes="hurt", mouth="calm", rump=add(base.rump, 0, 1), tail=wag(moved(base, 1), 0, 6)))]
    brace = moved(base, 0.6, 3.4 if champ else 2.2, (0, 0.6), eyes="fierce", mouth="calm", paws=(add(fnear, 1.6, 0), add(ffar, -2.6, 0), add(hnear, 1.6, 0), add(hfar, -1, 0)), tail=wag(moved(base, 0, 2), 0, 4 if champ else 0))
    spark = "#b8fbf4" if champ else "#ffc764"
    ward = [(1 + abs(i - 8) // 4 + k, 13 + i, "#ffffff" if k == 0 and i % 5 < 2 else spark) for i in range(17) for k in (1, 0)]
    dig = dust(1, (0, 26)) + [(x, y + i, RAMP["white"][3]) for x, y, n in ((0, 17, 4), (2, 23, 3)) for i in range(n)]
    defend = [d(brace), d(moved(brace, dy=0.6, fur={"sparks": ward if lit else dig}))]
    droop = tuple(add(p, 0, dy) for p, dy in zip(base.tail, (3, 7, 13, 18))) if champ else tuple(add(p, 0, dy) for p, dy in zip(base.tail, (2, 3, 4)))
    tired = moved(base, 0, 2.2, (0, 3.4), eyes="half", mouth="pant" if champ else "calm", tail=droop)
    low = [d(moved(tired, dy=dy, head=(0, h), tail=droop)) for dy, h in ((0, 0), (0.6, 0.4), (0.8, 1), (0.2, 0.6))]
    flat = Dog(head=(0, 16), chest=(12.5, 25), rump=(22.5, 25), paws=((13, GROUND), (5, GROUND), (27, GROUND), (20, GROUND)),
               tail=((26, 25), (28.6, 27), (30, 29.4)), eyes="shut", mouth="calm", fur={"low": 2})
    fallen = [d(flat), d(moved(flat, dy=0.5, head=(0, 0)))]
    sit = moved(base, 0.5, -0.4, (0, 0), mouth="pant" if champ else "grin", rump=(21, 23.4 if champ else 22.4), paws=(add(fnear, 0, 0), ffar, (22.5, GROUND), (18, GROUND)))
    ends = ((23.4, 27), (27, 26), (29.6, 23), (30, 19)) if champ else ((25.4, 27), (28.6, 27), (30.4, 25))
    sit = replace(sit, tail=ends)
    hop = moved(base, 0, -1.6, (0, 0.8), eyes="shut", mouth="pant" if champ else "grin", paws=(add(fnear, -1.5, -3), add(ffar, -2, -4), hnear, hfar), fur={"scarf": 2})
    victory = [d(hop), d(sit), d(replace(sit, tail=wag(sit, -2, -4), head=add(sit.head, 0, 1))), d(replace(sit, tail=wag(sit, 0, 4 if champ else 2), eyes="shut"))]
    return [idle, ready, attack, cast, hurt, defend, low, fallen, victory]


def main() -> None:
    for who, *look in (("champ", "brindle", "teal", "canvas", "cyan"), ("sophie", "redbrown", "red", "iron", "amber")):
        for version, lit in (("unlit", False), ("default", True)):
            colors = ink(*look, lit) | {"Y": "#e08a2e", "W": "#fffaf0"}
            pixel.save(pixel.sheet(poses(who, colors, lit), 4), f"characters/{who}/battle_{who}_{version}.png")
    colors = ink("redbrown", "red", "iron", "amber", True, collar=True) | {"Y": "#e08a2e", "W": "#fffaf0"}
    pixel.save(pixel.sheet(poses("sophie", colors, True), 4), "characters/sophie/battle_sophie_ironwood.png")


if __name__ == "__main__":
    main()
