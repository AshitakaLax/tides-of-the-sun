"""The music of Mistwood Isle, milestone 3, as note data. Every tune here was written for this game.

The forest climbs, and the frogs keep the time. Its town hums the same tune at supper. The village in
the clouds sings a round. The temple holds one chord, and drops fall into it until they are a melody.
And Kate never takes a breath.
"""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from motifs import (HOME, HOME_RETURN, KATE_CHORDS, KATE_HOOK, KATE_TUNE, MISTWOOD_TUNE, VERBENA_CHORDS)
from score import Channel, Note, Part, Song, bass, chords, drums, hold, pick, pitch, rest, tune

SEEDS = {"x": ("shake", 0.9), "o": ("brush", 0.5)}
HANDS = {"P": ("claps", 1.0), "p": ("claps", 0.5)}
SKINS = {"L": ("low", 1.0), "l": ("low", 0.6), "H": ("open", 0.85), "h": ("tap", 0.5), "S": ("slap", 0.8)}
STOMPS = {"B": ("tom_big", 1.0), "b": ("tom_big", 0.6), "T": ("tom", 0.9), "t": ("tom", 0.5), "S": ("tom_small", 0.9)}
PARADE = {"S": ("snare", 0.9), "s": ("snare", 0.4), "C": ("crash", 0.9)}

# Frogs, sixteen signs to the bar. 0 and 1 are fat frogs on the ground, who take the second and the
# fourth beat, where a drummer would have the snare. 7 and 8 are tree frogs with two notes each.
FROGS = "....0.....78....  ....0.......1...  ....0..0..78....  ....0.......1..0."
FROGS_FAR = "................  ....0.........78  ................  ............1..."
FROGS_ALL = "....0.0...78..8.  ....0.0..0..1...  ....0.0...78..8.  ....0..0..0.1.10"


def frogs(text: str, pattern: str = FROGS) -> Part:
    """Every frog sits on a tone of the chord."""
    return pick(chords(text), pattern, "E4", "1/4").short("1/2")


def logs(text: str, low: str = "R..R..5...R.5...", high: str = ".2..1..2.1...21.") -> dict[str, Part]:
    """Two people at two hollow logs. The gaps of one are the strokes of the other."""
    h = chords(text)
    return {"log": bass(h, low, "G2", "1/4").short("1"),
            "log_high": pick(h, high, "G3", "1/4").short("1/2").accents("x..x..x.", "1/4", 1.2, 0.85)}


def mus_mistwood() -> Song:
    """Flute, shaker and log drums under very tall trees, and frogs for a drummer."""
    s = Song("mus_mistwood", 92, -4, "A flat major", "intro 4, A 8, A' 8, B 8, C 12 (quiet, A in long notes), "
             "A'' 8, coda 4", {
                 "flute": Channel("flute", 0, 0.05, 0.45, True),
                 "answer": Channel("flute", -7, -0.5, 0.6, True),
                 "log": Channel("log_drum", -5, 0.0, 0.12),
                 "log_high": Channel("log_drum", -9.5, 0.4, 0.25),
                 "strings": Channel("strings", -13, -0.35, 0.35),
                 "strings_low": Channel("strings", -12, 0.25, 0.3),
                 "frogs": Channel("frog", -8.5, -0.65, 0.4),
                 "shaker": Channel("drums", -14, 0.55, 0.15),
             }, echo_time=0.326)

    def forest(text: str, bars: int, chorus: str = FROGS, fill: str = "") -> dict[str, Part]:
        h = chords(text)
        return {**logs(text), "strings": hold(h, 1, "G3"), "strings_low": hold(h, 0, "E3"),
                "frogs": frogs(text, chorus), "shaker": drums("x.o.x.o.x.o.x.oo", SEEDS, bars, fill=fill)}

    # The frogs are there first. Then somebody finds out what they are counting
    vamp = "C | C | Bb | F"
    start = forest(vamp, 4)
    s.add(vamp, intro=True, frogs=start["frogs"], strings_low=start["strings_low"].grow(0.6, 1.0),
          log=rest(1) + logs("C | Bb | F")["log"], log_high=rest(2) + logs("Bb | F")["log_high"],
          shaker=rest(2) + drums("x.o.x.o.x.o.x.oo", SEEDS, 2))

    a = VERBENA_CHORDS
    s.add(a, **forest(a, 8), flute=tune(MISTWOOD_TUNE),
          answer=rest(3) + tune("-:2 B4:.5 D5:.5 G5:1 | E5:1 -:3 | -:4 | -:4 | -:1 G4:.5 C5:.5 E5:1.5 -:.5"))

    a2 = "Am7 | Dm7 | C/E | Gsus4 G | F | Dm7 | C/G G7 | Ab"
    s.add(a2, **forest(a2, 8, fill="x.o.x.o.x...x..."), flute=tune(MISTWOOD_TUNE), answer=tune(
        """-:1 A4:1 C5:2 | D5:2 C5:2 | E5:2 G4:2 | -:1 C5:1 B4:2 | A4:1 C5:1 F5:2 | F5:2 D5:2 | E5:2 F5:2 |
        Eb5:2 Ab4:1 -:1"""))

    # Above the leaves there is light: twice the sixth step is raised
    b = "Am7 | D | F | C | Am7 | D | F | Gsus4 G"
    top = forest(b, 8, "..........78....  ............1...")
    s.add(b, **{**top, **logs(b, "R.....5...R.....", "..1.2..3..2.1..2")}, flute=tune(
        """E5:1 A5:1 C6:1.5 B5:.5 | A5:3 F#5:1 | F5:1 A5:1 C6:1.5 D6:.5 | E6:2 C6:1 G5:1 |
        A5:1 C6:1 E6:1.5 D6:.5 | D6:2.5 C6:.5 A5:1 | C6:1.5 A5:.5 F5:1 E5:1 | G5:2 D6:1 B5:1"""),
        answer=tune("""C5:2 E5:2 | D5:3 -:1 | C5:2 A4:2 | G4:1 C5:1 E5:2 | C5:1 E5:1 A5:2 | F#5:3 -:1 |
        F5:2 C5:2 | C5:2 B4:2"""))

    # Mist. The first two stairs again, in notes twice as long, and the answer comes from far below
    c = "C | C | F | F | Am7 | Am7 | Em7 | Em7 | F | C/E | Dm7 | Gsus4 G"
    h = chords(c)
    s.add(c, strings=hold(h, 1, "G3").vel(1.25), strings_low=hold(h, 0, "E3").vel(1.25),
          log=bass(h, "R.......5.....5.", "G2", "1/4").short("1").vel(0.7), frogs=frogs(c, FROGS_FAR).vel(0.7),
          shaker=rest(8) + drums("o.......o...o...", SEEDS, 4, fill="o.o.o.o.o.x.xxxx"),
          flute=tune("""G4:1 C5:1 E5:3 D5:1 G5:2 | A4:1 C5:1 F5:3 E5:1 A5:2 | C5:1 E5:1 A5:3 G5:1 E5:2 |
          B4:1 E5:1 G5:3 D5:1 B4:2 | C5:1 F5:1 A5:2 | G5:3 E5:1 | F5:2 D5:2 | C5:2 D5:2""").vel(0.8),
          answer=rest(3) + tune("""-:2 F4:1 C5:1 | A4:4 | -:2 C5:1 G4:1 | B4:2 G4:2 | -:2 E4:1 D5:1 | C5:2 A4:2 |
          C5:2 G4:2 | A4:2 F4:2 | G4:2 B4:1 G4:1""").vel(0.9))

    a3 = "C | F | C/E | G | Am7 | F | C/G G7 | C"
    s.add(a3, **forest(a3, 8, FROGS_ALL), flute=tune(MISTWOOD_TUNE).vel(1.05), answer=tune(
        """E4:1 G4:1 C5:2 | F4:1 A4:1 C5:2 | -:1 C5:1 E5:1 G4:1 | B4:.5 D5:.5 G5:1.5 D5:.5 B4:1 |
        E4:1 A4:1 C5:2 | A5:1 F5:1 C5:2 | E5:2 G5:1 F5:1 | E5:1 G4:.5 C5:.5 E5:1.5 -:.5"""))

    # The frogs have the last word
    s.add(vamp, **forest(vamp, 4, FROGS_ALL),
          flute=tune("-:4 | -:2 G5:.5 E5:.5 C5:1 | -:4 | -:2 F5:.5 C5:.5 A4:1").vel(0.6))
    return s


def mus_fernhollow() -> Song:
    """The tune of the forest around a cooking pot. Somebody hums it, and everybody has hands."""
    s = Song("mus_fernhollow", 104, -2, "B flat major", "intro 2, A 8, A' 8, B 8 (the flute tells a story), "
             "C 8 (hum and clap in turn), A'' 8, coda 2", {
                 "singer": Channel("hum", 0, 0.05, 0.3, True),
                 "others": Channel("hum", -5, -0.4, 0.35, True),
                 "flute": Channel("flute", -4, 0.4, 0.4, True),
                 "guitar": Channel("nylon_guitar", -8, -0.3, 0.15),
                 "chop": Channel("marimba", -12, 0.5, 0.2),
                 "log": Channel("log_drum", -6, 0.0, 0.08),
                 "claps": Channel("drums", -8, -0.5, 0.25),
                 "drum": Channel("drums", -10, 0.2, 0.15),
             }, swing=0.1, echo_time=0.216)

    step, dance = "....P.......P.P.", "P..P..P...P.P..."
    beat, last = "L..hh.H.l.hhH.h.", "L..hh.H.LhH.SSS."

    def supper(text: str, bars: int, clap: str = step, fill: str = last) -> dict[str, Part]:
        h = chords(text)
        return {"guitar": pick(h, "0 2 1 3 1 2 1 3", "E3").short("1").accents("x..x..x.", "1/2", 1.15, 0.85),
                "chop": pick(h, "x 1 x 2 x 1 2 x", "E4").short("1/2"),
                "log": bass(h, "R..R..5...R.5...", "G2", "1/4").short("1"),
                "claps": drums(clap, HANDS, bars), "drum": drums(beat, SKINS, bars, fill=fill)}

    hummed = tune(MISTWOOD_TUNE).up(-12)
    s.add("C | C", intro=True, claps=drums(dance, HANDS, 2), drum=rest(1) + drums(beat, SKINS, 1),
          log=rest(1) + supper("C", 1)["log"])
    a = VERBENA_CHORDS
    s.add(a, **supper(a, 8), singer=hummed,
          flute=rest(3) + tune("-:2 G5:.5 B5:.5 D6:1 | C6:1 -:3 | -:4 | -:4 | -:1 G5:.5 E5:.5 G5:1 -:1").vel(0.8))
    s.add(a, **supper(a, 8, "....P.......P.P. ....P..P....P..."), singer=hummed, others=tune(
        """E3:.5 G3:.5 C4:1.5 G3:.5 E4:1 | F3:.5 A3:.5 A3:1.5 C4:.5 F4:1 | E4:2.5 C4:.5 G3:1 | B3:3 -:1 |
        A3:.5 C4:.5 E4:1.5 E4:.5 C5:1 | A4:1.5 F4:.5 C4:1 F4:1 | E4:1 G4:1 F4:1.5 D4:.5 | E4:3 -:1"""),
        flute=rest(3) + tune("""-:1 G5:.5 A5:.5 B5:.5 G5:.5 D5:1 | -:4 | -:4 | -:4 | -:1 G5:.5 A5:.5 G5:.5 E5:.5 C5:1""")
        .vel(0.8))

    # A story buys a bowl of supper. The flute tells one, and the table says mm-hm
    b = "F | C | F | G | Am | Em | F | G"
    tale = supper(b, 8, "................ ........P...P...")
    tale["drum"] = drums("l..hh...l.h.h...", SKINS, 8, fill="l..hh.H.LhH.SSS.")
    s.add(b, **tale, flute=tune(
        """C6:.5 A5:.5 C6:.5 D6:.5 C6:1 A5:1 | G5:.5 E5:.5 G5:.5 A5:.5 G5:2 | A5:.5 F5:.5 A5:.5 B5:.5 C6:1 D6:1 |
        B5:1.5 A5:.5 G5:1 -:1 | E6:.5 C6:.5 A5:.5 C6:.5 E6:1 D6:.5 C6:.5 | B5:.5 G5:.5 E5:.5 G5:.5 B5:2 |
        C6:.5 A5:.5 F5:.5 A5:.5 C6:.5 D6:.5 C6:.5 A5:.5 | D6:1 B5:1 G5:1 -:1"""),
        singer=tune("""-:4 | -:2 E4:1 C4:1 | -:4 | -:2 D4:1 B3:1 | -:4 | -:2 G4:1 E4:1 | -:2 A4:1 F4:1 | G4:3 -:1"""),
        others=tune("""-:4 | -:2 C4:1 G3:1 | -:4 | -:2 B3:1 G3:1 | -:4 | -:2 E4:1 B3:1 | -:2 F4:1 C4:1 | D4:3 -:1"""))

    # One bar of humming, one bar of hands. The spoons are down, so nobody can say no
    c = "C | C | F | C | Am | D7 | G | G7"
    h = chords(c)
    quiet, loud = "........P.......", "P..P..P.P.P.PPP."
    s.add(c, singer=tune("""C4:.5 E4:.5 G4:1 E4:.5 G4:.5 A4:1 | G4:1 -:3 | A4:.5 C5:.5 A4:1 F4:.5 A4:.5 G4:1 | E4:1 -:3 |
        C5:.5 C5:.5 E4:1 A4:.5 C5:.5 B4:1 | A4:1 -:3 | B4:1 D5:1 B4:1 G4:1 | F4:1 G4:1 B4:1 -:1"""),
        others=tune("""-:4 | E4:1 -:3 | -:4 | C4:1 -:3 | A4:.5 A4:.5 C4:1 E4:.5 A4:.5 G4:1 | F#4:1 -:3 | G4:1 B4:1 G4:1 D4:1 |
        D4:1 D4:1 G4:1 -:1"""),
        claps=(drums(quiet, HANDS, 1) + drums(loud, HANDS, 1)) * 3 + drums(step, HANDS, 1) + drums("P...P...P.P.P.P.", HANDS, 1),
        drum=drums("L.....h.l.....h. L..hS.hhL.hhSSS.", SKINS, 8, 16, fill="L..hS.hhLhHhSSS."),
        log=bass(h, "R..R..5.....R... R...............", "G2", "1/4").short("1"),
        guitar=pick(h, "0 2 1 3 1 2 1 3 0 x x x x x x x", "E3").short("1"))

    s.add(a, **supper(a, 8, dance), singer=hummed, others=tune(
        """C4:1 G3:1 C4:1 E4:1 | C4:2 A3:1 C4:1 | E4:2 C4:1 E4:1 | B3:1 D4:1 B3:1 -:1 | A3:1 C4:1 E4:1 A4:1 |
        F4:2 A3:1 C4:1 | E4:1 E4:1 G4:1 F4:1 | E4:3 -:1"""),
        flute=tune("""-:1 G5:.5 C6:.5 E6:1 D6:1 | C6:2 A5:1 C6:1 | -:1 C6:.5 D6:.5 E6:2 | D6:.5 B5:.5 G5:.5 B5:.5 D6:1 -:1 |
        C6:1 A5:1 E5:1 A5:1 | A5:.5 C6:.5 F6:1 C6:1 A5:1 | E6:1 C6:1 B5:1 D6:1 | E6:1 D6:.5 C6:.5 G5:1 -:1"""))
    s.add("C | G7", claps=drums(dance, HANDS, 2), drum=drums(beat, SKINS, 2, fill=last),
          log=supper("C | G7", 2)["log"], guitar=supper("C | G7", 2)["guitar"])
    return s


def turned(part: Part, beats: int) -> Part:
    """The same part, that many beats later. What passes the end goes on at the start, as in a loop."""
    late = [replace(n, start=(n.start + beats) % part.length) for n in part.notes]
    return Part(tuple(sorted(late, key=lambda n: n.start)), part.length)


# The round of High Ceiba: four phrases over the same eight bars. The step before each phrase belongs
# to whoever comes in, so every voice begins while the one before is still singing.
ROUND_CHORDS = "C | Em | F | C | Am | Dm7 | F | G"
ROUND_BARS = 8  # how much later the next voice begins
ROUND = """C5:1 E5:1.5 D5:.5 | G5:2.5 -:.5 | F5:1.5 E5:.5 C5:1 | E5:2 -:1 | C5:1 E5:1 A5:1 | F5:2 D5:1 | C5:2 A4:1 | B4:3 |
    G4:2 A4:1 | B4:3 | A4:2 C5:1 | C5:2 G4:1 | E4:3 | D4:3 | F4:1 A4:1 C5:1 | G4:2 -:1 |
    E5:3 | E5:1.5 D5:.5 E5:1 | C5:1 D5:1 E5:1 | G5:3 | A5:6 | F5:2 E5:1 | D5:2 -:1 |
    C5:.5 D5:.5 E5:1 C5:1 | G5:.5 A5:.5 G5:2 | A5:1 F5:1 G5:1 | E5:1 D5:.5 C5:.5 E5:1 | C5:1.5 D5:.5 C5:1 |
    F5:1.5 E5:.5 D5:1 | A4:1 C5:2 | B4:3"""


def mus_high_ceiba() -> Song:
    """A child begins, a woman follows, a man comes last and an octave lower. All three sing the same."""
    s = Song("mus_high_ceiba", 78, -1, "B major", "intro 2, one voice 8, two 8, three 8, three 8, two 8, one 8", {
        "child": Channel("child_voice", 0, -0.35, 0.5, True),
        "woman": Channel("woman_voice", 0, 0.35, 0.45, True),
        "man": Channel("man_voice", 0, 0.0, 0.4, True),
        "guitar": Channel("nylon_guitar", -8, -0.15, 0.35),
        "bass": Channel("plucked_bass", -9, 0.0, 0.15),
        "strings": Channel("strings", -13, 0.2, 0.4),
        "bell": Channel("hand_bell", -13, 0.6, 0.9),
    }, beats=3, echo_time=0.385, room=2.0)

    h = chords(ROUND_CHORDS, 3)
    harp, plain = pick(h, "0 1 2 3 2 3", "C3").vel(0.9), pick(h, "0 . 2 . 3 .", "C3").vel(0.8)
    low, pad = bass(h, "R . . . 5 .", "C2"), hold(h, 1, "G3")
    lead_in = tune("-:2 G4:1", 3)
    s.add("C | G", intro=True, child=rest(1, 3) + lead_in, guitar=pick(chords("C | G", 3), "0 1 2 3 2 3", "C3").vel(0.8),
          bell=tune("G6:3 | D6:3", 3).vel(0.8))

    # One singer has four phrases and two rests, six times eight bars. The others are one and two rests behind
    first = tune(ROUND, 3) + rest(15, 3) + lead_in
    late = ROUND_BARS * 3
    s.add(" | ".join([ROUND_CHORDS] * 6), child=first, woman=turned(first, late), man=turned(first, 2 * late).up(-12),
          guitar=plain + harp * 4 + plain, bass=rest(8, 3) + low * 4 + low.vel(0.7),
          strings=rest(8, 3) + pad.grow(0.5, 0.9) + pad * 2 + pad.grow(0.9, 0.5) + rest(8, 3),
          bell=(tune("G6:3", 3) + rest(6, 3) + tune("B6:3", 3)) * 6)
    return s


# What the temple has kept: Ellie's four notes, a walk around them, and the way back. The five tones all
# belong to the one chord the stones hold.
TEMPLE_TUNE = f"""{HOME} G5:.5 E5:1 C6:1 | D6:1.5 C6:.5 A5:2 | G5:1 E5:.5 G5:.5 D5:2 | E5:1.5 G5:.5 C6:2 |
    A5:1 C6:.5 A5:.5 G5:1 E5:1 | {HOME_RETURN} -:1"""
# For each note of it the time around, 1 to 4, when it first falls
TEMPLE_DROPS = "231 2431 341 2441 231 24431 2313 2"


def drops(time: int) -> Part:
    """The tune of the temple as far as it has fallen by now.

    A drop that is new comes down in the wrong octave and finds its place the next time. The fourth time
    all of them are there, and all are at home.
    """
    notes, first = tune(TEMPLE_TUNE), TEMPLE_DROPS.replace(" ", "")
    assert len(first) == len(notes.notes)
    fallen = []
    for note, turn in zip(notes.notes, map(int, first)):
        if turn == time < 4:
            note = replace(note, pitch=note.pitch + (12 if note.pitch < 81 else -12), velocity=0.85)
        if turn <= time:
            fallen.append(note)
    return Part(tuple(fallen), notes.length)


def bounce(note: str, late: str) -> Part:
    """A drop that jumps on the stone, each time lower and sooner. One bar, begun `late` beats in."""
    at, out = Fraction(late), []
    for gap, strength in (("3/4", 0.9), ("1/2", 0.65), ("3/8", 0.48), ("1/4", 0.34), ("1/8", 0.24)):
        out.append(Note(at, Fraction(gap), pitch(note), strength))
        at += Fraction(gap)
    assert at <= 4
    return Part(tuple(out), Fraction(4))


def mus_temple() -> Song:
    """The stones hold one chord. Drops fall into it, a few at first, until they turn out to be a tune."""
    s = Song("mus_temple", 63, 1, "D flat major", "intro 2, then the same 8 bars four times: 7, 14, 21 and 27 notes", {
        "right_hand": Channel("marimba", 0, 0.3, 0.55, True),
        "left_hand": Channel("marimba", -6, -0.4, 0.5, True),
        "box": Channel("music_box", -9, 0.5, 0.7, True),
        "water": Channel("drip", -14, -0.8, 0.9),
        "stone_1": Channel("stone_hum", -9, -0.1, 0.3),
        "stone_2": Channel("stone_hum", -10, 0.5, 0.3),
        "stone_3": Channel("stone_hum", -12, -0.6, 0.3),
        "stone_4": Channel("stone_hum", -13, 0.7, 0.3),
    }, echo_time=0.357, room=2.4)

    # Four stones take turns, so that the chord never stops and never begins
    stones = {"stone_1": tune("C3:12 -:4 | A2:12 -:4")}
    for i, (name, tones) in enumerate((("stone_2", "G3 E3"), ("stone_3", "D4 E4"), ("stone_4", "A4 G4")), 1):
        one, two = (pitch(t) for t in tones.split())
        stones[name] = Part((Note(Fraction(4 * i), Fraction(12), one), Note(Fraction(4 * i + 16), Fraction(12), two)),
                            Fraction(32))
    held = "C69 | C69 | C69 | C69 | C69/A | C69/A | C69/A | C69"

    # The chord stands in the middle of its turn, as it does when the loop comes round to here
    s.add("C69/A | C69/A", intro=True, stone_1=tune("A2:4 -:4"), stone_2=tune("E3:8"),
          stone_3=Part((Note(Fraction(0), Fraction(12), pitch("E4")),), Fraction(8)),
          stone_4=Part((Note(Fraction(4), Fraction(12), pitch("G4")),), Fraction(8)), water=tune("-:4 | -:2.25 E6:1.75"))

    # At first the left hand only lets a drop bounce now and then. Later it begins to rock
    alone = rest(2) + bounce("G4", "3/2") + rest(2) + bounce("A4", "2") + rest(1) + tune("-:2 C4:2")
    twice = rest(1) + bounce("A4", "2") + rest(1) + tune("C4:2 G4:2 | -:4") + bounce("E4", "2") + tune("A3:2 E4:2 | -:4")
    rocking = tune("""C4:1.5 G4:2.5 | C4:1.5 A4:2.5 | C4:1.5 G4:2.5 | C4:1.5 E4:2.5 | A3:1.5 E4:2.5 | A3:1.5 G4:2.5 |
        A3:1.5 E4:1.5 G4:1 | C4:1.5 G4:.5 E4:2""")
    dancing = tune("""C4:.75 G4:.75 E4:1 G4:.5 C4:1 | C4:.75 A4:.75 E4:1 A4:.5 G4:1 | C4:.75 G4:.75 E4:1 G4:.5 A4:1 |
        C4:.75 G4:.75 E4:1 C4:.5 G4:1 | A3:.75 E4:.75 G4:1 E4:.5 A4:1 | A3:.75 G4:.75 E4:1 A4:.5 G4:1 |
        A3:.75 E4:.75 G4:1 E4:.5 G4:1 | C4:.75 G4:.75 E4:.5 C4:2""")
    water = (tune("-:4 | -:3.25 A5:.75 | -:4 | -:4 | -:1.75 E6:2.25 | -:4 | -:4 | -:2.75 G5:1.25"),
             tune("-:4 | -:4 | -:.75 D6:3.25 | -:4 | -:4 | -:2.25 G6:1.75 | -:4 | -:4"),
             tune("-:4 | -:4 | -:4 | -:3.25 E6:.75 | -:4 | -:4 | -:4 | -:1.75 A5:2.25"),
             tune("-:4 | -:4 | -:4 | -:4 | -:4 | -:4 | -:4 | -:3.25 D6:.75"))
    box = (None, None, rest(6) + tune("A6:1.5 G6:.5 D6:1.5 E6:.5 | C6:3 -:1").vel(0.7), tune(TEMPLE_TUNE).up(12).vel(0.8))
    for i, left in enumerate((alone, twice, rocking.vel(0.8), dancing.vel(0.85))):
        extra = {} if box[i] is None else {"box": box[i]}
        s.add(held, **stones, right_hand=drops(i + 1), left_hand=left, water=water[i], **extra)
    return s


def mus_theme_kate() -> Song:
    """First a kazoo, all alone and very sure of itself. Then the whole brass band, and the biggest drums."""
    s = Song("mus_theme_kate", 144, -2, "B flat major", "intro 4 (kazoo and toms), A 8, A' 8, B 8 (something large walks), "
             "break 4, C 8 (tender), A'' 8", {
                 "kazoo": Channel("kazoo", -3, -0.25, 0.25, True),
                 "trumpet": Channel("trumpet", 0, 0.2, 0.25, True),
                 "trombone": Channel("trombone", -5, -0.45, 0.2, True),
                 "horn": Channel("horn", -6, 0.4, 0.25),
                 "horn_low": Channel("horn", -9, -0.1, 0.25),
                 "tuba": Channel("tuba", -5, 0.0, 0.08),
                 "toms": Channel("drums", -3, 0.0, 0.15),
                 "kit": Channel("drums", -9, 0.35, 0.15),
             }, swing=0.12, echo_time=0.208)

    def band(text: str, bars: int, toms: str = "B..tB.T.B..tT.S.", roll: str = "B.tTB.tTB.TTSSSS") -> dict[str, Part]:
        h = chords(text)
        return {"tuba": bass(h, "R . 5 . R . 5 .", "C2").short("3/4"),
                "horn": pick(h, "x 2 x 2 x 2 x 2", "E4").short("1/2").vel(0.85),
                "horn_low": pick(h, "x 1 x 1 x 1 x 1", "E4").short("1/2").vel(1.2),
                "toms": drums(toms, STOMPS, bars, fill=roll),
                "kit": drums("C.s.S.s...s.S.ss", PARADE, 1) + drums("..s.S.s...s.S.ss", PARADE, bars - 1, fill="..s.S.s.S.S.SSSS")}

    # "Hi! I'm Kate!" The drums say boom. "This is Biscuit!" Boom
    s.add("C | C | Dm7 | G7", intro=True,
          kazoo=tune(f"{KATE_HOOK} G5:1 | -:4 | F5:.5! A5:.5! E6:1! D6:1 A5:1 | -:2 G5:.5 A5:.5 B5:.5 D6:.5"),
          toms=drums("................B...B...b.TTB... ................B.B.b.b.TTTTSSSS", STOMPS, 4, 16).vel(1.5),
          kit=rest(3) + drums("........s.s.SsSS", PARADE, 1), tuba=rest(3) + tune("-:2 G2:1! B2:1!"))

    a = KATE_CHORDS
    chatter = tune("""-:4 | -:3 G5:.5 C6:.5 | -:4 | -:3 G5:.5 B5:.5 | -:4 | -:4 | -:4 | -:3 G5:.5! E5:.5!""")
    s.add(a, **band(a, 8), trumpet=tune(KATE_TUNE), kazoo=chatter, trombone=tune(
        """-:2 G3:1 C4:1 | E4:2 C4:1 -:1 | -:2 A3:1 D4:1 | F4:2 D4:1 -:1 | C4:2 A3:2 | G3:2 C4:2 | A3:2 D4:1 F4:1 |
        E4:1! C4:.5! C4:.5! G3:1! -:1"""))
    s.add(a, **band(a, 8), kazoo=tune(KATE_TUNE).vel(1.2), trumpet=tune(
        """C5:.5! E5:.5! G5:1! E5:1 E5:1 | E5:.5 C5:.5 F5:.5 E5:.5 G4:1 -:1 | D5:.5! F5:.5! C6:1! A5:1 F5:1 |
        G5:.5 F5:.5 D5:.5 D5:.5 B4:1 -:1 | F5:.5 F5:.5 A5:.5 F5:.5 C5:1 F5:1 | E5:.5 F5:.5 E5:.5 C5:.5 G4:1 C5:1 |
        A4:.5 D5:.5 F5:.5 A5:.5 G5:1 B5:1 | E5:1! E5:.5! E5:.5! E5:1! -:1""").vel(0.65),
        trombone=tune("""C4:2 G3:2 | C4:1 G3:1 E3:1 G3:.5 A3:.5 | D4:2 A3:2 | D4:1 B3:1 G3:1 B3:1 | A3:2 C4:2 |
        G3:1 C4:1 E4:1 C4:1 | D4:2 G3:1 F4:1 | E4:1! C4:.5! C4:.5! C4:1! -:1"""))

    # A foot. Another foot. Everybody else runs up the trumpet
    b = "Am | Am | F | F | Am | Am | D7 | G7"
    walk = tune("""A2:1! C3:1! E3:1! C3:1! | A2:1! -:1 E3:.5! E3:.5! A2:1! | F2:1! A2:1! C3:1! A2:1! | F2:1! -:1 C3:.5! C3:.5!
        F2:1! |        A2:1! C3:1! E3:1! C3:1! | A2:1! -:1 E3:.5! E3:.5! A2:1! | D3:1! F#3:1! A3:1! F#3:1! | G3:1! D3:1! B2:1! G2:1!""")
    s.add(b, tuba=walk, trombone=walk.up(12),
          toms=drums("B...B...B...B... B.......S.S.B...", STOMPS, 8, fill="B...B...B.TTSSSS").vel(1.15),
          kit=drums("C............... ................", PARADE, 8, fill="....S...S.S.SSSS"),
          horn=hold(chords(b), 2, "E4").vel(0.7), horn_low=hold(chords(b), 1, "E4"),
          trumpet=tune("""-:4 | -:2 A5:.5! G5:.5 E5:.5 C5:.5 | -:4 | -:2 C6:.5! A5:.5 F5:.5 A5:.5 | -:4 |
          -:2 E6:.5! D6:.5 C6:.5 A5:.5 |
          -:1 A5:1 C6:1 D6:1 | B5:.5! D6:.5! B5:.5! G5:.5! F5:1! D5:1!""").vel(0.85),
          kazoo=tune("""-:4 | -:2.5 E6:.5! E6:.5! -:.5 | -:4 | -:2.5 C6:.5! C6:.5! -:.5 | -:4 | -:2.5 E6:.5! E6:.5! -:.5 | -:4 |
          -:2 D6:.5! B5:.5! G5:1!"""))

    # "Good game! You were very scary!"
    c = "C | F | C | G7"
    s.add(c, toms=drums("B.tTS.tTB.TTS.S. B.tTS.tTB.B.S.S.", STOMPS, 4, fill="BBTTSSTTBBTTSSSS").vel(1.1),
          kit=drums("C.......S......." + "....S.......S..." * 2, PARADE, 3) + drums("....S...S.S.S.S.", PARADE, 1),
          tuba=tune("C3:.5! -:3.5 | F2:.5! -:3.5 | C3:.5! -:3.5 | G2:1! -:3"),
          kazoo=tune("""E5:.5! G5:.5! D6:1! C6:1 -:1 | A5:.5! C6:.5! G6:1! F6:1 -:1 |
          -:2 E6:.5! C6:.5 G5:.5 E5:.5 | D5:1.5! -:2.5"""),
          trumpet=tune("""E5:.5! -:3.5 | A5:.5! -:3.5 | G5:.5! -:3.5 | B5:.5! -:3.5"""),
          trombone=tune("""C4:.5! -:2.5 G3:.5 B3:.5 | C4:.5! -:2.5 A3:.5 B3:.5 | C4:.5! -:3.5 | F4:1.5! -:2.5"""))

    # Brave people get sad, too. The hook in notes twice as long, and a horn that knows what she means
    d = "Cadd9 | Am7 | F | Fm | C/E | Am | Dm7 | Gsus4 G"
    h = chords(d)
    s.add(d, horn=tune("""E4:1 G4:1 D5:2 | C5:2 G4:2 | A4:1 C5:1 F5:1.5 E5:.5 | C5:3 Ab4:1 | G4:1 C5:1 E5:2 | C5:1.5 B4:.5 A4:2 |
          F4:1 A4:1 D5:1 C5:1 | C5:2 B4:2"""), horn_low=hold(h, 0, "E3").vel(1.1),
          trombone=hold(h, 1, "G3").vel(0.45), tuba=bass(h, "R . . . 5 . . .", "C2").vel(0.5),
          kazoo=tune("""-:4 | -:3 E5:.5 G5:.5 | -:4 | -:2.5 F5:.5 Ab5:1 | -:4 | -:4 |
          -:2.5 F5:.5 A5:.5 C6:.5 | G5:1 -:3""").vel(0.5),
          toms=drums("b...............", STOMPS, 6).vel(0.6) + drums("b.......b...b...b.b.t.t.TTTTSSSS", STOMPS, 2).grow(0.5, 1.2),
          kit=rest(7) + drums("........s.s.SSSS", PARADE, 1))

    s.add(a, **band(a, 8, "B.tTB.T.B.tTT.S.", "B...B.B.B...SSSS"), trumpet=tune(KATE_TUNE).vel(1.1), kazoo=tune(
        """-:2 E6:1 C6:1 | -:3 G5:.5 C6:.5 | -:2 F6:1 D6:1 | -:3 G5:.5 B5:.5 | F6:2 C6:2 | E6:2 G5:1 C6:1 | F6:2 D6:1 F6:1 |
        E6:1! E6:.5! E6:.5! C6:1! G5:.5! C6:.5!"""),
        trombone=tune("""C4:1 E4:1 G3:1 E4:1 | C4:1 G3:1 E3:1 G3:.5 A3:.5 | D4:1 F4:1 A3:1 F4:1 | D4:1 B3:1 G3:1 B3:1 |
        A3:1 C4:1 F4:1 C4:1 | G3:1 C4:1 E4:1 C4:1 | D4:1 A3:1 G3:1 F4:1 | E4:1! C4:.5! C4:.5! C4:1! -:1"""))
    return s


SONGS = (mus_mistwood, mus_fernhollow, mus_high_ceiba, mus_temple, mus_theme_kate)
