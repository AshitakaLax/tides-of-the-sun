"""Champ and Sophie in battle: 32x32 frames, facing left, unlit and lit."""

from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np

import palette
import pixel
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
..eEEewwEEed..
..fEEwwwEEde..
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
EYES = {"open": ("XX YX", "XX YX"), "fierce": ("dX YX", "Xd YX"), "half": ("dd XX", "dd XX"), "shut": ("ee XX", "ee XX"), "hurt": ("Xe eX", "eX Xe")}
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
GUARD = "tstts\ntnmot\nszmZs\ntnmot\n.tts."
MEDAL = ".y.\nyZz\n.z."
ROSE = ".t.\ntTs\n.s."
SUN = ".t.t.\ntTTTt\n.TZTs\ntTzTs\n.s.s."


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


def stripes(img: np.ndarray, ramp: list[str], origin: Point, across: bool) -> None:
    """Champ's brindle: uneven dark bands that follow the part they lie on."""
    yy, xx = np.mgrid[0:H, 0:W]
    x, y = xx - round(origin[0]), yy - round(origin[1])
    wave = np.array([0, 1, 1, 0, -1, -1])
    bands = (y + wave[x % 6] // 1) % 3 == 0 if across else (x * 2 + y + wave[y % 6]) % 7 < 2
    coat = np.zeros((H, W), bool)
    for shade in ramp[2:4]:
        coat |= (img[..., :3] == pixel.rgb(shade)).all(axis=2) & (img[..., 3] == 255)
    pixel.paint(img, coat & bands, ramp[1])


def leg(points: list[Point], widths: list[float], coat: str, striped: bool, far: bool) -> list[np.ndarray]:
    ramp = RAMP[coat]
    img = F.tone(F.limb_mask(points, widths), ramp, lit=0 if far else 1)
    if far:
        pixel.paint(img, img[..., 3] == 255, ramp[1])
        pixel.paint(img, pixel.shift(img[..., 3] == 255, 1, 0) & (img[..., 3] == 255), palette.mix(ramp[1], ramp[0], 0.35))
    elif striped:
        stripes(img, ramp, points[0], True)
    x, y = points[-1]
    w = widths[-1]
    foot = pixel.poly(W, H, [(x - w / 2 - 1, y + 1), (x - w / 2 - 0.6, y - 1), (x + w / 2, y - 1), (x + w / 2 + 0.4, y + 1)])
    toes = F.tone(foot, RAMP["white"], lit=0 if far else 1)
    if far:
        pixel.paint(toes, foot, RAMP["white"][1])
    return [F.layer(img), F.layer(toes)]


def draw(p: Dog, who: str, colors: dict[str, str]) -> np.ndarray:
    champ = who == "champ"
    coat, scarf = ("brindle", "teal") if champ else ("redbrown", "red")
    ramp = RAMP[coat]
    (cx, cy), (rx, ry) = p.chest, p.rump
    deep, waist, haunch = (10.6, 7.0, 8.6) if champ else (14.4, 12.6, 12.4)
    fw, hw = ([4.6, 3.6, 3.2], [6.4, 4.0, 2.8, 2.8]) if champ else ([6.6, 5.6, 5.2], [8.0, 6.0, 5.0, 5.0])
    front, front_far, hind, hind_far = p.paws
    layers = []
    tail = F.tone(F.limb_mask(list(p.tail), [2.8, 2.6, 2.2, 1.6][:len(p.tail)]), ramp)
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
            layers.append(F.grid(CHARTS, colors, (cx + rx) / 2 - 1.5, (cy + ry) / 2 - 8.4))
    else:
        layers.append(F.grid(SUN, colors, cx - 6.4, cy + 1))
        layers.append(F.grid("tTTt.\nTnntt\ntnnmt\n.ttts", colors, cx + 3.6, cy - 6.4))
    for (sx, sy), paw, far in (((cx - 3 * out, cy + 2), front_far, True), ((cx + 2.2, cy + 2.4), front, False)):
        mid = (sx * 0.28 + paw[0] * 0.72, sy * 0.28 + paw[1] * 0.72)
        layers.insert(len(layers) if not far else 4, F.grid(CUFF if champ else GUARD, colors, mid[0] - (1.4 if champ else 2.2), mid[1] - (1.4 if champ else 2.6)))
    # Bandana around the neck, knotted behind, with two loose ends.
    hx, hy = p.head
    neck = (hx + (10.5 if champ else 11.5), hy + 11)
    lift = p.fur.get("scarf", 0)
    layers.append(F.limb([(hx + 8, hy + 10), (cx - 0.5, cy - 1)], [7 if champ else 9, 9.5 if champ else 12], coat, line=False, lit=0, dark=0))
    for dy in (0, 3):
        layers.append(F.limb([add(neck, 1, 0), add(neck, 4, -1.6 + dy - lift * 0.5), add(neck, 6.6, -0.4 + dy * 1.4 - lift)], [2.0, 2.8, 1.4], scarf))
    kerchief = [(hx + 2, hy + 11.5), (neck[0] + 1.6, neck[1] - 1.8), (neck[0] + 2, neck[1] + 2), (cx + 1, cy + 0.6), (cx - 3 * out, cy + (3.4 if champ else 2.0)), (cx - 5.6 * out, cy - 0.6)]
    layers.append(F.cloth(kerchief, scarf, folds=[((hx + 5, hy + 14), (neck[0], neck[1] + 1)), ((cx - 3, cy), (cx + 1, cy - 1.6))], lights=[((hx + 4, hy + 12.4), (neck[0], neck[1] - 0.6))]))
    if champ:
        layers.append(F.grid(MEDAL, colors, cx - 4.5, cy + 0.2))
    layers.append(F.grid(face(who, p.eyes, p.mouth), colors, hx, hy))
    out_img = pixel.stack(layers, palette.LINE_OF)
    pixel.over(out_img, F.dots(p.fur.get("sparks", [])))
    return out_img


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


CHAMP = Dog(head=(1, 3), chest=(11, 19), rump=(23, 18.5), paws=((13, GROUND), (7, GROUND), (25, GROUND), (20.5, GROUND)),
            tail=((26.5, 16), (29.4, 12.5), (30, 8), (28.4, 4)))
SOPHIE = Dog(head=(0, 4), chest=(12, 19), rump=(23, 19), paws=((14, GROUND), (6.5, GROUND), (25, GROUND), (19.5, GROUND)),
             tail=((28, 18), (30, 21), (30.4, 24)), mouth="grin")


def poses(who: str, colors: dict[str, str]) -> list[list[np.ndarray]]:
    base = CHAMP if who == "champ" else SOPHIE
    return [[draw(base, who, colors)]]


def main() -> None:
    for who, *look in (("champ", "brindle", "teal", "canvas", "cyan"), ("sophie", "redbrown", "red", "iron", "amber")):
        for version, lit in (("unlit", False), ("default", True)):
            colors = ink(*look, lit) | {"Y": "#e08a2e", "W": "#fffaf0"}
            pixel.save(pixel.sheet(poses(who, colors), 4), f"characters/{who}/battle_{who}_{version}.png")


if __name__ == "__main__":
    main()
