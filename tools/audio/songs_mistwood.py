"""The music of Mistwood Isle, milestone 3, as note data. Every tune here was written for this game.

The forest climbs, and the frogs keep the time. Its town hums the same tune at supper. The village in
the clouds sings a round. The temple holds one chord, and drops fall into it until they are a melody.
And Kate never takes a breath.
"""

from __future__ import annotations

from fractions import Fraction

from motifs import MISTWOOD_TUNE, VERBENA_CHORDS
from score import Channel, Part, Song, bass, chords, drums, hold, pick, rest, tune

SEEDS = {"x": ("shake", 0.9), "o": ("brush", 0.5)}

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


SONGS = (mus_mistwood,)
