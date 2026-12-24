"""Kate in battle. She is the shortest, her pack is the biggest, and her crystal is up in the air before anybody says go."""

from __future__ import annotations

from dataclasses import replace

import numpy as np

import make_kate
import palette
import pixel
import steady
from fighter import GROUND, H, W, Fighter, Pose
from portrait import Easel
from rig import Point, add, between

RAMP = palette.RAMPS
AMBER = RAMP["amber_glow"]
SKIN = RAMP["skin"]
INK = make_kate.INK | {"Y": "#4d8f5a", "K": "#e8737a", "M": "#8a2c3a", "U": RAMP["copper"][2], "u": RAMP["copper"][1], "I": RAMP["copper"][3], "Q": palette.mix(SKIN[1], RAMP["coral_pink"][1], 0.35),
                       "S": RAMP["brass"][0], "J": RAMP["sweater"][0], "H": RAMP["coat"][0], "V": RAMP["tan_cuff"][0], "E": RAMP["brass"][4]}
F = Fighter(INK)
E = Easel(W, H, INK)

HEAD = """
.....effffe.....
...eef**fffee...
..eSSSffSSSSfee.
.eSstTSSstTTSee.
.S445sqS4455sqe.
.S567sqS5677sqd.
.eSSSSeSSSSSqqdd
.efebbbbbbeefeed
.feebbbbbbbeeff.
.ebbbbbbbbbeeff.
.ebbbbbbbbbbeef.
.bbbbbbbbbbbeef.
.PPQbQbQPPPbeef.
..bbbbbbbbbae...
...bbbbbbbad....
.....aaaa.......
"""
# Three rows for the far and the near eye, then the mouth: rows from the thirteenth down, at column 4.
FACES = {
    "grin": ("XX XW YW", "XX XW YW", ("MWWM", ".MM.")),
    "smile": ("XX XW YW", "XX XW YW", ("M..M", ".MM.")),
    "laugh": ("bb XX Xb", "bb XX bX", ("MWWWM", "MKKKM", ".MMM.")),
    "fierce": ("bX XX YW", "XX XW YW", ("MWWWM", ".MMM.")),
    "roar": ("bX XX YW", "XX XW YW", ("MWWWM", "MKKKM", ".MWM.")),
    "call": ("XX XW YW", "XX XW YW", ("MWWWM", "MKKKM", ".MMM.")),
    "hurt": ("Xb bX Xb", "bX Xb bX", (".MMM", ".MKM")),
    "dizzy": ("Xb bX Xb", "bb XX bX", (".MMM.", ".MKM.")),
    "grit": ("bb XX YW", "bX XX YW", ("MWMWM", ".MMM.")),
    "shut": ("bb bb XX", "bb bb XX", (".MM.",)),
}
PACK = """
...lkkkkkkj..
..lkkkkkkjkj.
..kkkkkkjJjk.
...jjjjjjkkj.
.rrrrrrrrqqp.
rqqqqqqqqqqpp
rqqqqqqqqqqpp
wxxxxxxxxxxwv
qqqtTqqqqqqpp
pppStpppppppp
.qrrrqqpIUup.
.qrqqqqUIUUu.
.qqqqqpUIUUu.
.qqqqqpUUUuu.
..qqqqpuUuu..
...ppppppp...
"""
# The front of the pack, which she hides behind.
SHIELD = """
...kkkkkkkkkkj..
..kkjkkkkkjkkkj.
..jkjjjjjjjkjjj.
.rrrrrrrrrrrrqp.
rrqqqqqqqqqqqqpp
rqqqqqqqqqqqqqpp
rqqqqqqqqqqqqqpp
wxxxxxxxxxxxxxwv
qqqtTqqqqqqtTqpp
pppStppppppStppp
.qrrrrrrrrrqqpp.
.qrqqqqqqqqpqpp.
.qrqqqtTqqqpqpp.
.qrqqqqqqqqpqpp.
.qqppppppppqqpp.
..qqqqqqqqqqpp..
...pppppppppp...
"""
CRYSTAL = """
.q.
.!.
!ZZ
ZZz
Zzz
zzy
.y.
"""
FOCUS = """
..!.
.!Zz
.!Zz
!ZZz
!Zzy
.Zy.
"""
TOOTH = """
kk
kj
k.
"""


def head(face: str) -> str:
    far, near, mouth = FACES[face]
    lines = [list(row) for row in HEAD.strip("\n").split("\n")]
    for i, (a, b) in enumerate(zip(far.split(), near.split())):
        lines[9 + i][2:4], lines[9 + i][7:9] = a, b
    for i, row in enumerate(mouth):
        for j, ch in enumerate(row):
            if ch != ".":
                lines[13 + i][4 + j] = ch
    return "\n".join("".join(row) for row in lines)


def mane(x: float, y: float, sway: float = 0, lift: float = 0) -> np.ndarray:
    """All the hair behind her: it falls to her waist in waves and ends in tips."""
    def at(px: float, py: float, *corner: int) -> tuple:
        k = max(0, py - 8) / 16
        return (x + px + sway * k, y + py - lift * k * 2, *corner)

    hair = E.part("hair_gold", at(1, 6), at(-1, 11), at(0.6, 15.6), at(-1.8, 19.4), at(-3, 23.4, 0), at(1.4, 22), at(3, 25.6, 0), at(5, 21), at(10.4, 20), at(11.4, 25.4, 0), at(14, 22.6), at(17.4, 26, 0),
                  at(18, 20), at(17, 15.6), at(19, 10.4), at(15, 4))
    hair.strand(1, 2, at(3, 14), at(1, 19), at(2, 24))
    hair.strand(1, 2.2, at(14, 12), at(13, 17), at(16.4, 21), at(16.6, 25))
    hair.strand(1, 1.6, at(17.6, 10), at(16, 14), at(18, 19))
    hair.strand(3, 1.8, at(0, 11), at(1.6, 15), at(-0.4, 19), at(-1.6, 23))
    hair.strand(3, 1.8, at(12.6, 13), at(11.4, 17), at(13.6, 21), at(12, 24))
    return hair.layer()


def locks(x: float, y: float, sway: float = 0, lift: float = 0) -> list[np.ndarray]:
    """The two waves that fall over her shoulders in front."""
    def at(px: float, py: float, *corner: int) -> tuple:
        k = max(0, py - 9) / 12
        return (x + px + sway * k, y + py - lift * k * 2, *corner)

    far = E.part("hair_gold", at(0.4, 9), at(2.6, 10), at(2.2, 13.6), at(0.8, 16), at(2.2, 18.6), at(3.4, 20.6, 0), at(0.2, 19.6), at(-1.2, 16.4), at(-0.4, 13.6), at(-2.2, 12, 0), at(-0.6, 11))
    far.strand(3, 1.4, at(0.8, 11), at(0.4, 14), at(0, 17), at(1.6, 19.6))
    near = E.part("hair_gold", at(11.4, 7), at(15, 4.6), at(17.4, 8.6), at(16.4, 12.4), at(18.6, 15.4, 0), at(15.4, 15), at(15.6, 18), at(14.6, 21), at(11.4, 23, 0), at(12.6, 19.6), at(11.6, 16.4), at(12.4, 12.6))
    near.strand(1, 1.6, at(16.6, 8), at(15, 12), at(14.6, 16), at(13.6, 20))
    near.strand(1, 1.4, at(13.4, 6), at(13.6, 10), at(12.6, 13))
    near.strand(3, 1.6, at(15, 6), at(14.4, 10), at(13, 14), at(13.4, 18))
    return [far.layer(), near.layer()]


def leg(hip: Point, foot: Point, bend: float) -> list[np.ndarray]:
    """Baggy trousers with a patch on the knee, and a big boot with a brass toe."""
    fx, fy = foot
    ankle = (fx + 0.7, fy - 2.4)
    knee = between(hip, ankle, bend)
    shoe = pixel.poly(W, H, [(fx - 3.4, fy + 1), (fx - 3, fy - 1), (fx - 1, fy - 2.6), (fx + 2.6, fy - 2.6), (fx + 2.8, fy + 1)])
    boot = F.tone(shoe | F.limb_mask([ankle, (fx + 0.7, fy - 1)], [4, 4]), RAMP["hiking_boot"])
    pixel.paint(boot, F.limb_mask([add(ankle, -1.4, 0), add(ankle, 1.4, 0)], [1.2, 1.2]), RAMP["hiking_boot"][3])
    toe = [(fx - 2.6, fy, INK["t"]), (fx - 2.6, fy - 1, INK["T"]), (fx - 1.6, fy, INK["s"])]
    return [F.limb([hip, knee, ankle], [5.2, 5, 4.2], "cargo"), F.dots([(knee[0] - 1, knee[1], RAMP["leather"][2]), (knee[0], knee[1], RAMP["leather"][2]), (knee[0] - 1, knee[1] + 1, RAMP["leather"][1]),
                                                                       (knee[0], knee[1] + 1, RAMP["leather"][1])]), F.layer(boot), F.dots(toe)]


def arm(shoulder: Point, hand: Point, bend: float) -> list[np.ndarray]:
    """An orange sleeve rolled up over a bare forearm, and a glove without fingers. The last layer is the hand."""
    elbow = between(shoulder, hand, bend)
    cuff = (shoulder[0] * 0.15 + elbow[0] * 0.85, shoulder[1] * 0.15 + elbow[1] * 0.85)
    wrist = (elbow[0] * 0.3 + hand[0] * 0.7, elbow[1] * 0.3 + hand[1] * 0.7)
    n = max(((hand[0] - elbow[0]) ** 2 + (hand[1] - elbow[1]) ** 2) ** 0.5, 1)
    tip = add(hand, (hand[0] - elbow[0]) / n * 1.4, (hand[1] - elbow[1]) / n * 1.4)
    fist = F.tone(F.limb_mask([wrist, hand], [3.0, 3.4]), RAMP["leather"])
    pixel.over(fist, F.tone(F.limb_mask([tip, tip], [2.6, 2.6]), SKIN, dark=0))
    return [F.limb([cuff, elbow, wrist], [2.8, 2.8, 2.6], "skin"), F.limb([cuff, (elbow[0] * 0.8 + wrist[0] * 0.2, elbow[1] * 0.8 + wrist[1] * 0.2)], [4.4, 4.2], "tan_cuff"), F.limb([shoulder, cuff], [5.0, 4.8], "coat"),
            F.layer(fist)]


def light(*points: Point, wide: bool = True) -> np.ndarray:
    """Gold-orange light that swirls along a curve."""
    img = pixel.new(W, H)
    line = E.curve([(x, y) for x, y in points], closed=False)
    n = len(line)
    for low in (True, False):
        for i, (a, b) in enumerate(zip(line, line[1:])):
            steep = abs(b[1] - a[1]) > abs(b[0] - a[0]) * 1.4
            stroke = F.stroke(a, b)
            if low and wide and n * 0.15 < i < n * 0.85:
                pixel.paint(img, pixel.shift(stroke, 1, 0) if steep else pixel.shift(stroke, 0, 1), AMBER[2])
            elif not low:
                pixel.paint(img, stroke, AMBER[4] if n * 0.3 < i < n * 0.7 else AMBER[3])
    return img


def spark(x: float, y: float, large: bool = False) -> list[tuple[float, float, str]]:
    arms = [(x + dx, y + dy, AMBER[3]) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))] if large else []
    return arms + [(x, y, "#ffffff" if large else AMBER[3])]


def coat(c: Point, h: Point, sway: float) -> list[np.ndarray]:
    """The open coat over the turtleneck, with its tan collar, and the tooth on its cord."""
    (cx, cy), (hx, hy) = c, h
    w = sway * 0.4
    lining = F.cloth([(cx - 4, cy), (cx + 4.6, cy), (hx + 5 + w, hy + 3), (hx - 5 + w, hy + 3)], "coat", line=False)
    lining[lining[..., 3] > 0, :3] = pixel.rgb(RAMP["coat"][0])
    sweater = F.cloth([(cx - 3.4, cy - 1), (cx + 2.6, cy - 1), (hx + 2.6, hy + 0.6), (hx - 3.6, hy + 0.6)], "sweater", line=False)
    belt = F.limb([(hx - 3.2, hy + 0.6), (hx + 2.4, hy + 0.8)], [1.8, 1.8], "leather", line=False, lit=0)
    left = F.cloth([(cx - 5, cy), (cx - 2, cy), (cx - 2.4, cy + 4), (hx - 2.8 + w, hy + 3.4), (hx - 6.6 + w, hy + 3)], "coat")
    right = F.cloth([(cx + 1.4, cy), (cx + 5.4, cy), (hx + 7 + w, hy + 3), (hx + 1.8 + w, hy + 4)], "coat", folds=[((hx + 4 + w, hy), (hx + 5 + w, hy + 3))])
    marks = [(cx - 3, cy, "x"), (cx - 3, cy + 1, "x"), (cx - 2, cy + 1, "w"), (cx - 3, cy + 2, "w"), (cx + 2, cy, "x"), (cx + 3, cy, "x"), (cx + 2, cy + 1, "w"), (cx + 3, cy + 1, "x"), (cx + 3, cy + 2, "w"),
             (cx - 1, cy + 1, "Q"), (cx + 1, cy + 1, "Q"), (cx + 0, cy + 2, "S"), (cx, cy + 3, "l"), (cx, cy + 4, "k"), (hx - 0.6, hy + 0.6, "T"), (hx + 3.4 + w, hy + 1, "T"), (cx + 4, cy + 4, "i")]
    return [lining, sweater, belt, left, right, F.dots([(x, y, INK[c]) for x, y, c in marks])]


def crystal(x: float, y: float) -> list[np.ndarray]:
    """The amber focus above a fist at (x, y), and the loop that hangs from it."""
    return [F.grid(FOCUS, INK, x - 2, y - 7)]


def sling(hand: Point, end: Point, rows: str = CRYSTAL) -> list[np.ndarray]:
    """The crystal at the end of its leather loop, flying."""
    img = pixel.new(W, H)
    pixel.paint(img, F.stroke(hand, end), RAMP["leather"][3])
    return [F.layer(img), F.grid(rows, INK, end[0] - 1, end[1] - 1)]


def draw(p: Pose) -> np.ndarray:
    hx, hy = p.hip
    cx, cy = p.chest
    head_x, head_y = round(p.head[0]), round(p.head[1])
    ex = p.extra
    s, lift = p.sway, ex.get("lift", 0)
    layers: list[np.ndarray] = []
    pack = ex.get("pack", (0, 0))
    if pack is not None:
        px, py = cx + 1.6 + pack[0], cy - 6 + pack[1]
        swing = ex.get("swing", (0, 0))
        layers += [F.grid(CRYSTAL, INK, px + 6 + swing[0], py + 14 + swing[1]), F.grid(CRYSTAL, INK, px + 10 + swing[0], py + 12 + swing[1]), F.grid(PACK, INK, px, py)]
    layers.append(mane(head_x, head_y, s, lift))
    layers += leg((hx - 2, hy + 1.6), p.far_foot, p.bend[0]) + leg((hx + 2, hy + 1.6), p.near_foot, p.bend[1])
    far_arm = arm((cx - 4, cy + 1.6), p.far_hand, p.bend[2])
    near_arm = arm((cx + 4.4, cy + 1.8), p.near_hand, p.bend[3])
    held = ex.get("held", "far")
    hold = crystal(*(p.far_hand if held == "far" else p.near_hand)) if held in ("far", "near") else []
    behind_arm = ex.get("far_behind", True)
    if behind_arm:
        layers += (hold if held == "far" else []) + far_arm
    layers += coat(p.chest, p.hip, s)
    raised = ex.get("raised", False)  # then the near arm lies over her hair, but never over her face
    if not raised:
        layers += (hold if held == "near" else []) + near_arm
    layers += locks(head_x, head_y, s, lift)
    if raised:
        layers += (hold if held == "near" else []) + near_arm
    layers.append(F.grid(head(p.face), INK, head_x, head_y))
    if not behind_arm:
        layers += (hold if held == "far" else []) + far_arm
    layers += ex.get("top", [])
    out = pixel.new(W, H)
    for line in ex.get("behind", []):
        pixel.over(out, light(*line))
    pixel.over(out, pixel.stack(layers, palette.LINE_OF))
    for line in ex.get("before", []):
        pixel.over(out, light(*line))
    pixel.over(out, F.dots(ex.get("sparks", [])))
    return out


def behind_the_pack(low: int) -> np.ndarray:
    """She swings the pack around and looks over the top of it."""
    p = Pose(head=(14, 17 + low), chest=(21.6, 33 + low), hip=(23, 38), far_foot=(18, GROUND), near_foot=(26.6, GROUND), bend=(-1.6, -1.4, 0, 0))
    hands = [F.limb([(x, y + low)], [3.4], "leather") for x, y in ((9.6, 30), (20, 32))] + [F.limb([(x - 1, y + 1 + low)], [2.4], "skin", dark=0) for x, y in ((9.6, 30), (20, 32))]
    top = [F.grid(CRYSTAL, INK, 1, 37 + low), F.grid(SHIELD, INK, 3, 29), *hands]
    return draw(replace(p, face="fierce", far_hand=(14, 34), near_hand=(20, 35), extra={"pack": None, "held": "", "lift": low * 0.6, "top": top, "sparks": spark(3, 26 - low * 2, bool(low)) + spark(7, 24 + low)}))


def sitting(sway: int) -> np.ndarray:
    """Fallen: she sits down with a bump, the pack holds her up, and the room goes round."""
    x, y = 9 + sway, 20
    boots = []
    for bx, by in ((6.4, 43), (10, 44)):
        boots += [F.limb([(bx + 1.6, by + 1.2), (bx, by - 2.6)], [4.4, 4], "hiking_boot"), F.dots([(bx - 1, by - 4, INK["T"]), (bx, by - 4, INK["t"]), (bx - 1, by - 3, INK["t"])])]
    layers = [F.grid(CRYSTAL, INK, 27, 40), F.grid(PACK, INK, 18, 29), mane(x, y, sway, 0), F.limb([(18, 43), (13, 41.6), (8.6, 43.4)], [5, 4.6, 4.2], "cargo"), *boots[:2],
              *arm((14.4, 37.6), (12, 44), -1), *coat((18.4, 36), (19, 41), 0), F.limb([(21, 44.4), (16, 43.4), (12, 45)], [5.2, 5, 4.4], "cargo"), *boots[2:],
              *locks(x, y, sway, 0), F.grid(head("dizzy"), INK, x, y), *arm((23, 37.8), (24.4 + sway, 24), 4)]
    out = pixel.stack(layers, palette.LINE_OF)
    for k in range(3):
        a = 0.52 + k * 2.094 + sway * 1.05
        sx, sy = 16 + sway + steady.cos(a) * 9, 15.6 + steady.sin(a) * 2.4
        star = E.stamp(".T.\nTET\n.T.", float(sx) - 1, float(sy) - 1)
        pixel.over(out, pixel.outline(star, palette.LINE_OF))
    return out


def poses() -> list[list[np.ndarray]]:
    idle = Pose(head=(8, 13), chest=(16, 29), hip=(16, 35), far_foot=(12, GROUND), near_foot=(20.4, GROUND), far_hand=(3.4, 20), near_hand=(20.6, 33.6), bend=(-0.4, -0.4, -2.6, 3.6), face="grin")
    rows = [[draw(replace(idle, head=(8, 13 + h), chest=(16, 29 + c), far_hand=(3.4, 20 + c + h * 0.5), near_hand=(20.6, 33.6 + c), sway=w, extra={"lift": up, "swing": g}))
             for h, c, w, up, g in ((0, 0, 0, 0, (0, 0)), (1, 1, 0.4, 0.8, (0, -1)), (0, 0, 0.8, 0, (1, 0)), (-1, 0, 0.4, -0.4, (0, 1)))]]
    # Ready: a finger at whoever she wants to meet, and the crystal drawn back like a ball.
    ready = Pose(head=(6, 15), chest=(14.6, 31), hip=(17, 36), far_foot=(8.4, GROUND), near_foot=(24, GROUND), far_hand=(2.4, 33), near_hand=(27, 20), bend=(-1.6, -0.6, 0.4, 2.4), face="fierce", sway=2)
    rows.append([draw(replace(ready, head=(6, 15 + d), chest=(14.6, 31 + d), near_hand=(27, 20 + d), sway=2 + w, extra={"held": "near", "raised": True, "lift": w * 0.5, "sparks": spark(29, 11 + d, True) if d else [], "swing": (w, 0)}))
                 for d, w in ((0, 0), (1, 0.6), (1, 1.2), (0, 0.6))])
    # Attack: round and round over her head, off it goes, bump, and she laughs.
    hit = Pose(head=(4, 16), chest=(13.4, 31.4), hip=(17, 36.4), far_foot=(7, GROUND), near_foot=(26, GROUND), bend=(-2, 0.4, 1, 0.6), face="roar", sway=4)
    rows.append([
        draw(replace(ready, head=(8, 15), chest=(16.4, 31), hip=(16.6, 36), far_foot=(12, GROUND), near_foot=(22, GROUND), sway=-1.6, face="grin", far_hand=(5, 34), near_hand=(27.6, 15), bend=(-0.6, -0.6, 1, 1.6),
                     extra={"held": "", "raised": True, "top": sling((27, 13), (17, 7)), "behind": [[(17, 5), (9, 3), (3, 6), (4, 11)]]})),
        draw(replace(hit, far_hand=(2.6, 28), near_hand=(24, 36), bend=(-2, 0.4, -1, 2), extra={"held": "", "lift": 3, "top": sling((2.4, 26), (2, 18)), "before": [[(28, 6), (18, 2), (7, 4), (2, 14)]]})),
        draw(replace(hit, head=(4, 18), chest=(13.4, 33), hip=(17.4, 37), far_foot=(9, GROUND), far_hand=(4, 36), near_hand=(24, 37), bend=(-2, 0.4, 0.6, 2), sway=5, extra={"held": "", "lift": 2, "top": sling((3, 36), (2, 38)),
                     "before": [[(10, 4), (4, 11), (1, 22), (1, 33)]], "sparks": spark(1, 35, True) + spark(5, 45) + spark(6, 41)})),
        draw(replace(idle, head=(7, 15), chest=(15, 31), hip=(16, 36), face="laugh", far_hand=(3.4, 24), near_hand=(20, 35), extra={"lift": 1.6, "swing": (-1, 0)})),
    ])
    # Cast: both hands around the amber, then up with them, and somebody large hears it.
    call = replace(idle, face="call", far_hand=(3.4, 17), near_hand=(28.4, 18), bend=(-0.4, -0.4, -2, 1.6))
    rows.append([
        draw(replace(idle, face="shut", head=(8, 14), chest=(16, 30), hip=(16, 36), far_hand=(13.4, 38.6), near_hand=(18, 38.6), bend=(-0.8, -0.8, 2.6, 2.6),
                     extra={"held": "", "far_behind": False, "top": [F.grid(FOCUS, INK, 13, 31)], "lift": -0.4, "before": [[(3, 38), (9, 43), (20, 43), (29, 38)]], "sparks": spark(12, 33) + spark(18, 32) + spark(4, 31)})),
        draw(replace(call, head=(8, 14), extra={"raised": True, "lift": 1, "before": [[(1, 38), (8, 43), (22, 42), (30, 35)]], "behind": [[(30, 35), (24, 29), (8, 30), (1, 38)], [(4, 9), (9, 4), (16, 5)]]})),
        draw(replace(call, head=(8, 12), chest=(16, 28), hip=(16, 34.6), far_hand=(3.4, 15), near_hand=(28.4, 16), extra={"raised": True, "lift": 3, "before": [[(1, 34), (8, 40), (22, 40), (30, 31)]],
                     "behind": [[(30, 31), (24, 25), (12, 24)], [(3, 8), (9, 2), (20, 2), (28, 8)]], "sparks": spark(14, 5, True) + spark(1, 27)})),
        draw(replace(call, head=(8, 12), chest=(16, 28), hip=(16, 34.6), far_hand=(3.4, 15), near_hand=(28.4, 16), face="laugh", extra={"raised": True, "lift": 2.4, "before": [[(0.6, 30), (8, 37), (22, 37), (31, 27)]],
                     "behind": [[(31, 27), (26, 22)], [(3, 8), (8, 2), (18, 1), (27, 4), (30, 11)]], "sparks": spark(22, 6, True) + spark(1, 22, True)})),
    ])
    # Hurt: the bump throws her back and the pack goes on without her. The crystal stays on its loop.
    rows.append([
        draw(replace(idle, head=(12, 15), chest=(18.6, 31), hip=(16.4, 37), far_foot=(6, 42), near_foot=(19, GROUND), bend=(0.4, -0.4, -1, -1), sway=-4, face="hurt", far_hand=(8, 27), near_hand=(11, 36),
                     extra={"held": "", "pack": (-1, 1), "lift": 5, "swing": (-1, -2), "top": sling((7, 26), (3, 19))})),
        draw(replace(idle, head=(11, 16), chest=(18, 32), hip=(17, 37), far_foot=(9, 45), near_foot=(20, GROUND), bend=(0.2, -0.6, -1, -1), sway=-2, face="hurt", far_hand=(8, 32), near_hand=(12, 38),
                     extra={"held": "", "pack": (-1, 0), "lift": 2.6, "top": sling((7, 31), (3, 26))})),
    ])
    rows.append([behind_the_pack(0), behind_the_pack(1)])
    # Low health: hands on her knees and out of breath, and still grinning.
    tired = Pose(head=(4, 19), chest=(14.4, 33.6), hip=(19.6, 37.4), far_foot=(12, GROUND), near_foot=(23, GROUND), face="grit", bend=(-0.6, -0.6, 1.6, 1), far_hand=(9.4, 41), near_hand=(18.8, 41.4), sway=1)
    rows.append([draw(replace(tired, head=(4, 19 + h), chest=(14.4, 33.6 + c), extra={"held": "", "pack": (0, -2 + c), "lift": 1, "sparks": drop, "swing": (0, h)}))
                 for h, c, drop in ((0, 0, []), (1, 0, [(3, 26, RAMP["shallow"][3])]), (1, 1, [(2, 29, RAMP["shallow"][3])]), (0, 1, [(2, 33, RAMP["shallow"][3])]))])
    rows.append([sitting(0), sitting(1)])
    # Victory: the portrait. Arms up, eyes shut, both boots off the ground.
    cheer = replace(idle, face="laugh", head=(8, 13), chest=(16, 29), hip=(16, 35), far_foot=(9, GROUND), near_foot=(23, GROUND), far_hand=(3.4, 16), near_hand=(28.4, 17), bend=(-0.8, 0.8, -2, 1.6), sway=0.6)
    swirl = {"before": [[(1, 33), (6, 41), (20, 42), (30, 34)]], "behind": [[(30, 34), (28, 27), (20, 24)], [(4, 9), (9, 4), (18, 4)]]}
    rows.append([
        draw(replace(cheer, face="grin", head=(8, 17), chest=(16, 33), hip=(16, 38), far_hand=(6, 35), near_hand=(25, 37), far_foot=(11, GROUND), near_foot=(21, GROUND), bend=(-1.8, -1.8, 2, -2), extra={"lift": -1, "swing": (0, 1)})),
        draw(replace(cheer, head=(8, 9), chest=(16, 25), hip=(16, 31), far_hand=(3.4, 12), near_hand=(28.4, 13), far_foot=(8, 40), near_foot=(24, 39), bend=(-1.6, 1.6, -2, 1.6),
                     extra={"raised": True, "lift": -2.4, "swing": (0, -2), "before": [[(2, 38), (9, 44), (22, 44), (30, 38)]]})),
        draw(replace(cheer, extra=swirl | {"raised": True, "lift": 3, "swing": (0, 1), "sparks": spark(13, 6, True)})),
        draw(replace(cheer, head=(8, 14), chest=(16, 30), far_hand=(3.4, 17), near_hand=(28.4, 16), extra=swirl | {"raised": True, "lift": 1, "swing": (1, 0), "sparks": spark(21, 7, True) + spark(1, 29)})),
    ])
    return rows


def main() -> None:
    pixel.save(pixel.sheet(poses(), 4), "characters/kate/battle_kate_default.png")


if __name__ == "__main__":
    main()
