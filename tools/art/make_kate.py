"""Kate on the map: golden hair in all directions, an orange coat, and a backpack nearly as big as she is."""

from __future__ import annotations

import numpy as np

import palette
import pixel
import walker
from walker import part

R = palette.RAMPS
AMBER = R["amber_glow"]
# 1 to 3 boots, 4 to 7 the lenses of her goggles, m to o trousers, v to x tan cloth, P her cheeks.
INK = walker.colors(hair="hair_gold", main="coat", second="sweater", third="cargo", leather="backpack", wood="tan_cuff", glow="amber") | {
    "1": R["hiking_boot"][1], "2": R["hiking_boot"][2], "3": R["hiking_boot"][3], "4": "#8fe4ee", "5": "#d8f7c0", "6": "#f08fb4", "7": "#ffb45a",
    "y": AMBER[1], "z": AMBER[2], "Z": AMBER[3], "!": AMBER[4], "P": palette.mix(R["skin"][2], R["coral_pink"][2], 0.55), "M": "#a83c48", "T": R["brass"][3]}

HEAD = {
    "down": """
.....effffe.....
...ettffffttee..
..pt45sppt45sp..
..es67SffS67Sd..
..eeSSbbbbSSed..
.efeebXbbXbeed..
..eefPXbbXPeeed.
.ef.ebbMMbaeed..
""",
    "left": """
....efffe.......
...ettffeee.....
..et45sfeeee....
..ss67sqqqed....
..ebbbbeefeed...
..bXbbbefeeed...
..bXbPbeefeed...
...MMbbdeefed...
""",
    "up": """
.....effffe.....
...eeffffeeed...
..eefffeefeedd..
..eqqqqqqqqqpd..
..effeeeefeeed..
.eefeefeefeefed.
.efeeeeeeeeeded.
.ef..........d..
""",
}


def flip(rows: str) -> str:
    return "\n".join(row[::-1] for row in rows.strip("\n").split("\n"))


HEAD["right"] = flip(HEAD["left"])
# Her hair below the chin, as it hangs and as it flies up between two steps.
LOCKS = ("""
.eed.......eed..
..e.........d...
""", """
eed.........eed.
................
""")
SIDE_LOCKS = ("""
efe
fed
.ed
.d.
""", """
efe
.fed
..d
...
""")
BODY = {
    "down": """
.....wkkjjv.....
....ihwkjvhg....
....ihhkThhg....
....ihhqThgg....
....hhgnmhgg....
""",
    "left": """
.....jwhhg......
.....wihhg......
.....hihhg......
.....hihhgg.....
.....hhhhgg.....
""",
    "up": """
.....hhhhhh.....
....ihhhhhhg....
....ihhhhhhg....
....hhhhhhhg....
....hihhhhgg....
""",
}
BODY["right"] = flip(BODY["left"])
WIDE_SLEEVE = """
.ih
ihh
xw.
bb.
"""
SLEEVE = """
ih
hg
xv
bb
"""
# The rolled map, then the pack.
PACK_FRONT = """
............kkj.
............kJj.
............qqp.
.rq.........qqqp
.qq.........xTvp
.qq.........qqqp
.qp.........qpp.
"""
PACK_BACK = """
..........lk....
..........lkj...
..........kkj...
....rrrrrrrq....
...rqqqqqqqqp...
...rqqqqqqqqp...
...wTxxxxxxTv...
...qppppppppp...
...rqrrrrrqqp...
...rqqpTppqqp...
....qqqqqqpp....
"""
PACK_SIDE = """
.kkj.
.kJj.
rrqqp
rqqqp
rqqqp
wwxTv
ppppp
rqrqp
qqqpp
"""
CRYSTAL = """
.q
!Z
zy
"""
LEGS = walker.steps(
    ("""
.....on..nm.....
.....22..21.....
.....3t..2s.....
""", """
.....on..mm.....
.....22..11.....
.....3t.........
""", """
.....nm..nm.....
.....11..21.....
.........2s.....
""", """
.....on..nm.....
.....on..nm.....
.....22..21.....
.....3t..2s.....
"""),
    ("""
......onm.......
......221.......
.....t321.......
""", """
.....on..mm.....
....322...11....
...t32....1.....
""", """
......onm.......
......onm11.....
......22111.....
.....t321.......
""", """
.....mm..nm.....
....11...221....
...s11....2.....
"""))


def frames(facing: str) -> list[np.ndarray]:
    out = []
    for i, bob in enumerate(walker.BOB):
        legs = part(LEGS["front" if facing in ("down", "up") else "side"][i], INK, foot=True)
        if facing == "right":
            legs = pixel.flip(legs)
        up = i % 2  # hair and crystals are still in the air when a foot comes down
        wave = (0, 1, 0, -1, 0)[i]
        body = part(BODY[facing], INK, 0, 15 + bob)
        head = part(HEAD[facing], INK, 0, 7 + bob, line=True)
        if facing in ("down", "up"):
            arms = [part(WIDE_SLEEVE, INK, 1, 15 + bob - max(-wave, 0)), part(flip(WIDE_SLEEVE), INK, 12, 15 + bob - max(wave, 0))]
            if facing == "down":
                gem = part(CRYSTAL, INK, 13, 19 + bob - up, line=True)
                layers = [part(PACK_FRONT, INK, 0, 11 + bob), legs, *arms, gem, body, part(LOCKS[up], INK, 0, 15 + bob, line=True), head]
            else:
                gems = [part(CRYSTAL, INK, 2 + wave, 17 + bob - up, line=True), part(CRYSTAL, INK, 4 + wave, 18 + bob - up, line=True)]
                layers = [legs, *arms, body, head, part(PACK_BACK, INK, 0, 10 + bob, line=True), *gems]
        else:
            pack = part(PACK_SIDE, INK, 10, 11 + bob, line=True)
            arm = part(SLEEVE, INK, 7 + wave * 2, 16 + bob, line=True)
            gems = part(CRYSTAL, INK, 12 + max(wave, 0), 19 + bob - up, line=True)
            locks = part(SIDE_LOCKS[up], INK, 8, 14 + bob, line=True)
            if facing == "right":
                pack, arm, gems, locks = map(pixel.flip, (pack, arm, gems, locks))
            layers = [legs, body, head, pack, gems, locks, arm]
        out.append(walker.stack(layers))
    return out


def main() -> None:
    pixel.save(pixel.sheet([frames(f) for f in walker.FACINGS], 5), "characters/kate/field_kate_default.png")


if __name__ == "__main__":
    main()
