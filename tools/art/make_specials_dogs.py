"""Special animations of Champ and Sophie on the map, facing left. The last frame of each stays on the screen.

They are used before and after the dogs' gear lights up, so the gear is plain iron here.
Coordinates are those of the 24x24 map frame, which lies at (4, 8) of the 32x32 frame; the ground is row 22.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
from make_dogs import CHAMP, SOPHIE, frames, ink
from posing import Spot, Stage, lean, look, save, tilt

RAMP = palette.RAMPS
GROUND = 22
Point = tuple[float, float]
CHAMP_INK = ink("brindle", "teal", "canvas", "cyan", False)
SOPHIE_INK = ink("redbrown", "red", "iron", "amber", False)
D = {"champ": Stage(32, 32, CHAMP_INK, (4, 8)), "sophie": Stage(32, 32, SOPHIE_INK, (4, 8))}

SNIFFING = """
......ddd.dd............
.....ddeddeedd..........
....feedeededd..........
...fffeedeedee..........
...wfXffdeeded..........
..wwwffeedeed...........
.vwwwffeeded............
NNvwwuueed..............
NNvkuu..................
"""
CHAMP_GLAD = CHAMP["left"]["head"][1].replace("..kkuueded..............", ".KKkuueded..............").replace("....uudd................", ".KK.uudd................")
CHAMP_CURLED = """
..............eeeeed....
...........hgdeedeedee..
..........ihhgmnnneedee.
.........ihhhgvwwvmmdeed
.........hhhgqmnnmnmeede
.........hhgpqnmmnmqeede
.......ghgqpqqpqqdeedeed
.......gggdeeddeedeedeed
......deedeedeedeedeedee
...wvvueedddeddeedeeddd.
..wwvuwwvudddeeddeeddd..
"""
CHAMP_SHUT = CHAMP["left"]["head"][1].replace("..kkuueded", "..vuuueded")
SOPHIE_CALM = """
.....ddd..ddd...........
....ddeddeeedd..........
...effddeeeddd..........
...effXeeeedd...........
..effeXeeeeed...........
.NNfffeeeeeed...........
.NfffeeeeDed............
..DDDDDDDeed............
..feeeeeedd.............
...ddddddd..............
"""
SOPHIE_SITTING = """
............hg..hh......
...........ihhghhg......
...........hhhhgg.......
..........ihhhghge......
.........iihhgpqtsee....
.....ihhhhhhgqqttspeed..
....eihhhhgpqpqsspeeeed.
....eqtyggqqpeeeqeeeeeed
....etyzytqpeedffeeeeeed
....dtzZztqpedfeeeeeeeed
....dvvqqpeddfeeeeeeeeed
....tnmoeedddfeeeeeeeedd
....tzyoedd.deeeeeeeeed.
"""
SITTING_PAWS = "...wvve.uuuwvvveddddd..."


def tail(who: str, points: list[Point]) -> np.ndarray:
    s, ramp = D[who], RAMP["brindle" if who == "champ" else "redbrown"]
    spots = [(x + 4, y + 8) for x, y in points]
    mask = s.limb_mask(spots, [2.2, 1.9, 1.7, 1.5][:len(spots)] if who == "champ" else [3, 2.6, 2.2, 1.6][:len(spots)])
    img = pixel.new(32, 32)
    pixel.paint(img, mask, ramp[2])
    if who == "champ":
        yy, xx = np.mgrid[0:32, 0:32]
        pixel.paint(img, mask & ((xx // 2 + yy) % 3 == 0), ramp[1])
        pixel.paint(img, mask & s.limb_mask([spots[-1]], [3.4]), ramp[1])
    else:
        pixel.paint(img, mask & ~pixel.shift(mask, 0, -1), ramp[1])
    return img


def leg(who: str, points: list[Point], far: bool = False, cuff: bool = False) -> list[np.ndarray]:
    """Hip, knee and paw. Front legs carry the cuffs and guards."""
    s, champ = D[who], who == "champ"
    ramp = RAMP["brindle" if champ else "redbrown"]
    spots = [(x + 4 + 0.5, y + 8 + 0.5) for x, y in points]
    x, y = points[-1]
    widths = ([3.4, 2.4, 2.0] if champ else [4.6, 3.6, 3.2] if far else [5.4, 4.4, 3.8])[:len(spots)]
    mask = s.limb_mask(spots, widths)
    img = pixel.new(32, 32)
    pixel.paint(img, mask, ramp[1] if far else ramp[2])
    if not far:
        pixel.paint(img, mask & ~pixel.shift(mask, -1, 0), ramp[1])
    out = [img if far else s.layer(img)]
    if cuff:
        kx, ky = points[-2][0] * 0.45 + x * 0.55, points[-2][1] * 0.45 + y * 0.55
        out.append(s.part("qpp\ntzp" if champ else "tnmo\ntzyo\ntnmo", round(kx) - (1 if champ else 2), round(ky) - 1))
    out.append(s.part(("uu" if far else "wvu") if champ else ("uuu" if far else "wvve"), round(x) - (1 if champ else 2), round(y)))
    return out


def stand(who: str, which: int = 0) -> np.ndarray:
    legs = (CHAMP if who == "champ" else SOPHIE)["left"]["legs"][which]
    return D[who].foot(legs)


def dog(who: str, head: Point = (0, 0), body: Point = (0, 0), face: str | None = None, eyes: str = "open", legs: list[np.ndarray] | None = None, tail_: list[Point] | None = None,
        tip: float = 0, pivot: int = 20, side: float = 0, front: list[np.ndarray] | None = None, over: list[Spot] | None = None, under: list[Spot] | None = None) -> np.ndarray:
    """`tip` lowers the nose end of the body and lifts the other, `side` leans everything but the paws."""
    s = D[who]
    view = (CHAMP if who == "champ" else SOPHIE)["left"]
    head_y, rows = view["head"]
    body_y, trunk = view["body"]
    rump = [(19.6, 14.4), (21, 11), (21, 7), (19.6, 4.6)] if who == "champ" else [(21, 14.4), (22.6, 16), (23, 18.4)]
    parts = [tail(who, tail_ or [(x + body[0], y + body[1]) for x, y in rump]), None, tilt(s.part(trunk, body[0], body_y + body[1]), tip, pivot + 4),
             s.part(look(face or rows, eyes, "e", "d"), head[0], head_y + head[1])]
    if side:
        parts = [p if p is None else lean(p, side, 30) for p in parts]
    parts[2][31:] = 0
    layers = [parts[0], *(legs or [stand(who)]), parts[2], *(front or []), s.layer(parts[3])]
    out = pixel.stack(layers, palette.LINE_OF)
    if under:
        base = s.dots([(x + 4, y + 8, c) for x, y, c in under])
        pixel.over(base, out)
        out = base
    pixel.over(out, s.dots([(x + 4, y + 8, c) for x, y, c in over or []]))
    return out


PUFF = (".ww.\nwwwv\nvvuv", "..ww..\n.wwww.\nwwvwwv\nvvuvvu", "w..v\n.v.u")


def dust(*spots: tuple[float, float, int]) -> list[Spot]:
    """Small pale clouds. Each spot is the left end, the lowest row and the size: 0, 1, or 2 for the last scraps."""
    rock = dict(zip("uvw", RAMP["rock"][1:]))
    out = []
    for x, y, size in spots:
        rows = PUFF[size].split("\n")
        out += [(x + c, y - len(rows) + 1 + r, rock[v]) for r, row in enumerate(rows) for c, v in enumerate(row) if v != "."]
    return out


def lines(color: str, *runs: tuple[float, float, float, float]) -> list[Spot]:
    """Thin strokes of motion from x and y, by dx and dy."""
    out = []
    for x, y, dx, dy in runs:
        n = round(max(abs(dx), abs(dy)))
        out += [(x + dx * i / n, y + dy * i / n, color) for i in range(n + 1)]
    return out


CREAM = RAMP["cream"][3]
SCENT = "#f8e9a0"

# Champ ---------------------------------------------------------------------------------------------


def sniff_trail() -> list[np.ndarray]:
    """Nose down, tail up. The rest of him is only there to carry the nose."""
    d = lambda **k: dog("champ", **k)
    down = dict(face=SNIFFING, tip=0.14, tail_=[(19.6, 13.6), (22, 10.6), (22.6, 6.6), (21.4, 3.6)])
    curl = lambda x, y: [(x, y, SCENT), (x - 1, y - 1, SCENT), (x, y - 2, SCENT), (x + 1, y - 3, SCENT)]
    return [
        d(head=(-1, 3), tip=0.06),
        d(head=(-2, 9), **down),
        d(head=(-3, 10), **down, over=curl(-3, 18)),
        d(head=(-2, 9), **down | dict(tail_=[(19.6, 13.6), (21.4, 10.4), (20.6, 6.4), (18.6, 4)]), legs=[stand("champ", 1)], over=curl(-3, 16) + curl(0, 13)[:2]),
        d(head=(-3, 10), **down, legs=[stand("champ", 1)], over=curl(-4, 14)[:3] + curl(-1, 11)[:2]),
        d(head=(-3, 10), **down | dict(tail_=[(19.6, 13.6), (22, 10.4), (23.4, 6.6), (23.4, 3.4)]), over=curl(-3, 18)),
    ]


def point_with_paw() -> list[np.ndarray]:
    """There. No, there. He points with his paw, his tail and his whole face."""
    d = lambda **k: dog("champ", **k)
    behind = [*leg("champ", [(10, 16), (9.6, 19), (9, GROUND)], far=True), *leg("champ", [(18.6, 16), (20.6, 19), (19.6, GROUND)], far=True), *leg("champ", [(20.4, 16), (22.6, 19), (21.6, GROUND)])]
    straight = [(19.6, 13.6), (22, 12), (24, 11.2), (25.6, 10.8)]
    bent = leg("champ", [(7.4, 16), (3.6, 16.6), (4.2, 19)], cuff=True)
    out = leg("champ", [(7.4, 15.6), (3.4, 15.4), (-0.6, 14.4)], cuff=False) + [D["champ"].part("qp\ntz\nqp", 2, 14)]
    return [
        d(),
        d(head=(0, -1), tail_=[(19.6, 14), (22, 11), (23, 7.6), (23.4, 4)]),
        d(head=(0, -1), legs=behind, front=bent, tail_=[(19.6, 13.8), (22.4, 11.6), (24.4, 9), (25.6, 6.4)]),
        d(head=(-2, 0), body=(-0, 0), legs=behind, front=out, tail_=straight),
        d(head=(-2, 0), legs=behind, front=out, tail_=straight, over=lines(CREAM, (-4, 11, 0, -2), (-3, 18, -1, 1), (-2, 11, 1, -1))),
        d(head=(-2, 0), legs=behind, front=out, tail_=straight),
    ]


def smear(img: np.ndarray, start: int, long: int) -> np.ndarray:
    """What is left of a dog at full speed: his front, and flat lines of his colors where the rest was."""
    out = img.copy()
    out[:, start:] = 0
    for y in range(32):
        row = img[y]
        colors = [tuple(c) for c in row[start:start + 9] if c[3] and (y * 3) % 2 == 0]
        if colors:
            color = max(sorted(set(colors)), key=colors.count)
            stop = min(start + long - (y * 7) % 11, 31)
            out[y, start:stop] = color
    for y in range(1, 32):  # the outline goes with him only as far as he is whole
        out[y, start:][(out[y, start:, 3] > 0) & (img[y, start:, 3] == 0)] = out[y, start]
    return out


def dash_blur() -> list[np.ndarray]:
    """Crouched, gone, and back in the same place as if nothing had happened."""
    d = lambda **k: dog("champ", **k)
    crouch = [*leg("champ", [(8, 18), (9.4, 20), (8, GROUND)], far=True), *leg("champ", [(18, 18), (22, 20), (18.6, GROUND)], far=True), *leg("champ", [(20, 18), (24, 20), (21, GROUND)])]
    near = leg("champ", [(6.6, 18), (5, 20), (3.6, GROUND)], cuff=False)
    flying = [*leg("champ", [(8, 14), (4, 16.6), (0, 17.6)], far=True), *leg("champ", [(18, 14), (21, 17), (23, 18.4)], far=True), *leg("champ", [(19, 14), (21.6, 15.4), (24.2, 16)])]
    ahead = leg("champ", [(6.6, 14), (2.6, 15), (-1.6, 14.6)], cuff=False)
    back = [(18.6, 11), (21.4, 10), (23.6, 9.6), (25.6, 9.8)]
    run = d(head=(-2, -2), body=(-2, -2), legs=flying, front=ahead, tail_=back)
    skid = [*leg("champ", [(8, 17), (4.6, 19.6), (1.6, GROUND)], far=True), *leg("champ", [(18, 17), (19, 20), (16, GROUND)], far=True), *leg("champ", [(20, 17), (21.4, 20), (18.6, GROUND)])]
    brake = leg("champ", [(6.6, 17), (3, 19.4), (-0.6, GROUND)], cuff=True)
    return [
        d(head=(1, 4), body=(1, 3), legs=crouch, front=near, tail_=[(20.6, 16.6), (23, 15), (25, 13), (26, 10.6)], eyes="soft"),
        run,
        smear(run, 17, 14),
        smear(run, 12, 20),
        d(head=(1, 1), body=(1, 1), legs=skid, front=brake, tail_=[(20.6, 14.6), (22.6, 11), (21.4, 7.4), (18.6, 5.4)], under=dust((-5, 22, 0), (3, 22, 0), (12, 22, 1))),
        d(tail_=[(19.6, 14.4), (21.4, 11), (22, 7), (21.2, 4)], under=dust((22, 21, 0), (-4, 22, 2))),
    ]


def spin_before_lying() -> list[np.ndarray]:
    """Once around, twice around, down."""
    s = D["champ"]
    turned = []
    for facing, step in (("left", 1), ("up", 3), ("right", 1), ("down", 3)):
        img = pixel.new(32, 32)
        pixel.over(img, frames(CHAMP, facing, CHAMP_INK)[step], *s.at)
        turned.append(img)
    low = [*leg("champ", [(9, 19), (6, 20.6), (3.6, GROUND)], far=True), *leg("champ", [(18, 19), (20, 21), (15.6, GROUND)])]
    sinking = dog("champ", head=(-1, 7), body=(0, 4), legs=low, eyes="shut", tail_=[(19.6, 18.6), (23, 18.6), (24.4, 20.4), (22, 22)])
    curled = s.stack([s.foot(CHAMP_CURLED), s.layer(tail("champ", [(23, 17.4), (22.6, 20.4), (18.6, 21.6), (13.6, 21.6)])), s.part(look(CHAMP_SHUT, "shut", "e", "d"), 0, 13, line=True)])
    return turned + [sinking, curled]


def tail_wag() -> list[np.ndarray]:
    """The tail wags the dog."""
    out = []
    spots = ([(19.6, 14), (22.4, 11.6), (24.6, 8.6), (26.4, 5.6)], [(19.6, 14), (21, 10.4), (21.6, 7), (21.4, 3.2)], [(19.6, 14), (19.4, 10.4), (17.6, 7.4), (15, 5.4)],
             [(19.6, 14), (21, 10.4), (21.6, 7), (21.4, 3.2)], [(19.6, 14), (22.4, 11.6), (24.6, 8.6), (26.4, 5.6)], [(19.6, 14), (21.8, 11), (23.2, 7.6), (23.6, 3.8)])
    hint = (lines(CREAM, (24, 3, -2, -2)), lines(CREAM, (25, 4, 1, 1), (18, 2, -1, 0)), lines(CREAM, (17, 3, 2, -1), (12, 6, 0, 2)), lines(CREAM, (25, 4, 1, 1), (18, 2, -1, 0)), lines(CREAM, (24, 3, -2, -2)), [])
    for i, points in enumerate(spots):
        hop = -1 if i in (1, 3) else 0
        out.append(dog("champ", head=(0, hop), body=(0, hop), face=CHAMP_GLAD, legs=[stand("champ", 2 if hop else 0)], tail_=[(x, y + hop) for x, y in points], over=hint[i]))
    return out


# Sophie --------------------------------------------------------------------------------------------


def lean_on_ally() -> list[np.ndarray]:
    """She does not ask. She leans, with all of it, and shuts her eyes."""
    d = lambda **k: dog("sophie", **k)
    low = [(21, 14.4), (22.8, 16.4), (23.4, 19)]
    braced = [*leg("sophie", [(11, 17), (12, 20), (12, GROUND)], far=True), *leg("sophie", [(18, 17), (20, 19), (18.6, GROUND)], far=True),
              *leg("sophie", [(8.4, 17), (9, 19.4), (9, GROUND)], cuff=True), *leg("sophie", [(20, 17), (22.6, 19), (23, GROUND)])]
    return [
        d(face=SOPHIE_CALM),
        d(face=SOPHIE_CALM, side=-0.08),
        d(legs=braced, face=SOPHIE_CALM, side=-0.18, eyes="soft", tail_=low),
        d(legs=braced, face=SOPHIE_CALM, side=-0.26, head=(-1, 0), eyes="soft", tail_=low),
        d(legs=braced, face=SOPHIE_CALM, side=-0.26, head=(-1, 1), eyes="shut", tail_=[(21, 14.4), (23, 15.6), (24.6, 17)]),
        d(legs=braced, face=SOPHIE_CALM, side=-0.26, head=(-1, 1), eyes="shut", tail_=low),
    ]


def haul_log() -> list[np.ndarray]:
    """Head low, shoulder first. Whatever it is, it moves."""
    out = []
    for i, (push, step) in enumerate(((0, 0), (-1, 0), (-2, 1), (-1, 1), (-2, 0), (-2, 0))):
        far = [*leg("sophie", [(8 + push, 18), (6 + push, 20), (6 - step, GROUND)], far=True), *leg("sophie", [(17 + push, 17), (21, 19.6), (21 + step, GROUND)], far=True)]
        near = leg("sophie", [(19 + push, 17), (22, 19), (23.4 - step * 1.6, GROUND)])
        front = leg("sophie", [(8 + push, 18), (6.6 + push, 20), (4 + push + step * 3, GROUND)], cuff=False)
        spots = dust((25, 22, 0)) if i in (1, 3, 5) else dust((24, 22, 1), (-3, 22, 2)) if i else []
        sweat = [(7, 5, RAMP["shallow"][3]), (8, 4, RAMP["shallow"][4])] if i in (2, 4) else []
        out.append(dog("sophie", head=(push - 1, 5 if i else 3), body=(push, 1), face=SOPHIE_CALM, eyes="shut" if i in (2, 4) else "soft" if i else "open", legs=far + near, front=front, tip=0.1 if i else 0.05,
                       tail_=[(21 + push, 14), (23.4 + push, 12.6), (25.4 + push, 12)], under=spots, over=sweat))
    return out


def slam() -> list[np.ndarray]:
    """Up, up, and down with everything she has."""
    hind = [*leg("sophie", [(16.6, 17), (17, 19.6), (15.6, GROUND)], far=True), *leg("sophie", [(19.6, 17), (20.6, 19.6), (19.4, GROUND)])]

    def rear(tip: float, up: float, far: list[Point], near: list[Point], **k) -> np.ndarray:
        return dog("sophie", head=(1, -up), body=(0, 0), legs=[*leg("sophie", far, far=True), *hind], front=leg("sophie", near, cuff=False), tip=tip, pivot=19, tail_=[(21, 15), (23.4, 17), (25, 19)], **k)

    lines_down = lines(CREAM, (1, -2, 0, 5), (12, -5, 0, 4), (6, -7, 0, 3))
    stones = lambda up: [(x + dx, 20 - up * k + dy, RAMP["rock"][s]) for x, k in ((-4, 1.2), (12, 3.6), (17, 2.6), (24, 1.4)) for dx, dy, s in ((0, 0, 3), (1, 0, 2), (0, 1, 1), (1, 1, 1))]
    down = dict(head=(-1, 3), body=(0, 1), tip=0.08, tail_=[(21, 14), (23.4, 12.6), (25, 10.6)])
    wide = [*leg("sophie", [(9, 18), (9, 20), (8.6, GROUND)], far=True), *hind]
    paw = leg("sophie", [(6.6, 18), (4.4, 20), (2.6, GROUND)], cuff=True)
    return [
        dog("sophie", head=(1, 3), body=(1, 2), face=SOPHIE_CALM, legs=[stand("sophie")], eyes="soft"),
        rear(-0.3, 5, [(9, 14), (5, 15), (3, 18)], [(7, 13), (3, 14), (1.6, 17)], face=SOPHIE_CALM),
        rear(-0.5, 8, [(9, 11), (6, 10), (4, 7)], [(7, 10), (3, 10), (0, 7.6)]),
        dog("sophie", **down, legs=wide, front=paw, under=dust((-5, 22, 1), (4, 22, 1), (12, 22, 0)), over=lines_down + lines("#fff6c4", (-3, 17, -1, -3), (0, 15, 0, -2))),
        dog("sophie", **down, legs=wide, front=paw, under=dust((-4, 20, 0), (13, 21, 1), (24, 21, 0)), over=stones(5)),
        dog("sophie", **down | dict(head=(-1, 2)), face=SOPHIE_CALM, legs=wide, front=paw, under=dust((-4, 20, 2), (25, 20, 2))),
    ]


def plant_feet() -> list[np.ndarray]:
    """One paw, the other paw, and the discussion is over."""
    far = [*leg("sophie", [(8.4, 18), (8, 20), (7.4, GROUND)], far=True), *leg("sophie", [(18, 17), (17.8, 20), (17, GROUND)], far=True)]
    hind = leg("sophie", [(19.6, 17), (21.6, 19.6), (22, GROUND)])
    planted = leg("sophie", [(7, 18), (4.6, 19.6), (2.6, GROUND)], cuff=True)
    lifted = leg("sophie", [(7, 17), (3.6, 17.4), (2.6, 19)], cuff=False)
    hind_up = leg("sophie", [(19.6, 17), (22, 18), (22.6, 20)])
    d = lambda **k: dog("sophie", **{"face": SOPHIE_CALM} | k)
    firm = dict(head=(-1, 2), body=(0, 1), tail_=[(21, 15), (23.4, 15), (25, 14.6)])
    return [
        d(),
        d(legs=[*far, *hind], front=lifted, head=(0, -1)),
        d(legs=[*far, *hind], front=planted, **firm, under=dust((-5, 22, 0), (5, 22, 0))),
        d(legs=[*far, *hind_up], front=planted, head=(-1, 1), body=(0, 0), tail_=firm["tail_"]),
        d(legs=[*far, *hind], front=planted, **firm, under=dust((17, 22, 0), (24, 22, 0), (-5, 21, 2))),
        d(legs=[*far, *hind], front=planted, **firm),
    ]


def sit_on_someone() -> list[np.ndarray]:
    """Sophie sits on the problem."""
    s = D["sophie"]

    def sitting(up: float, face: str, wag: list[Point], head: float = 0, eyes: str = "open", under: list[Spot] | None = None, over: list[Spot] | None = None) -> np.ndarray:
        trunk = s.part(SOPHIE_SITTING, 0, 9 - up)
        trunk[31 - max(round(up), 0):] = 0
        layers = [tail("sophie", [(x, y - up) for x, y in wag]), trunk, s.part(SITTING_PAWS, 0, GROUND - max(up, 0)), s.part(look(face, eyes, "e", "d"), 0, 4 - up + head, line=True)]
        out = s.stack(layers, [(x + 4, y + 8, c) for x, y, c in over or []])
        back = s.dots([(x + 4, y + 8, c) for x, y, c in under or []])
        pixel.over(back, out)
        return back

    grin = SOPHIE["left"]["head"][1]
    return [
        dog("sophie", face=SOPHIE_CALM),
        dog("sophie", face=SOPHIE_CALM, head=(0, -2), body=(0, -2), legs=[stand("sophie", 2)], tail_=[(21, 12), (23.4, 10.6), (25, 8.6)]),
        sitting(4, SOPHIE_CALM, [(21, 18), (24, 16), (25.4, 13.6)], over=lines(CREAM, (3, 21, 0, 1), (13, 21, 0, 1), (20, 21, 0, 1))),
        sitting(-1, SOPHIE_CALM, [(21, 18), (24, 17.4), (25.6, 15.6)], head=1, eyes="shut", under=dust((22, 22, 1), (-2, 22, 1)), over=lines(CREAM, (24, 9, 1, -2), (26, 13, 1, 0), (-2, 14, -1, 0), (-1, 9, -1, -1))),
        sitting(0, grin, [(21, 20), (24, 19.4), (25.4, 17)], under=dust((24, 21, 2), (-3, 22, 2))),
        sitting(0, grin, [(21, 20), (24, 20.4), (25.6, 19)]),
    ]


def main() -> None:
    save("champ", [("sniff_trail", sniff_trail()), ("point_with_paw", point_with_paw()), ("dash_blur", dash_blur()), ("spin_before_lying", spin_before_lying()), ("tail_wag", tail_wag())])
    save("sophie", [("lean_on_ally", lean_on_ally()), ("haul_log", haul_log()), ("slam", slam()), ("plant_feet", plant_feet()), ("sit_on_someone", sit_on_someone())])


if __name__ == "__main__":
    main()
