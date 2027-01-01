"""The music of milestone 1 as note data, and the list of all tracks. Every tune here was written
for this game. Later milestones have a file of their own, such as songs_port_brass.py.

Section names in a form: capital letters are melodies, a mark such as A' is a variation.
"""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from motifs import (DOG_CHORDS_A, DOG_CHORDS_B, DOG_TUNE_A, DOG_TUNE_B, HOME, HOME_RETURN, SHIELD,
                    VERBENA_CHORDS, VERBENA_TUNE)
import songs_crownhaven
import songs_mistwood
import songs_port_brass
import songs_starlight
from score import Channel, Part, Song, bass, chords, drums, hold, pick, rest, tune

HAND = {"L": ("low", 1.0), "l": ("low", 0.6), "H": ("open", 0.85), "h": ("tap", 0.5),
        "S": ("slap", 0.8)}
SHAKER = {"x": ("shake", 0.9), "o": ("brush", 0.5)}
KIT = {"B": ("boom", 1.0), "b": ("boom", 0.6), "S": ("snare", 1.0), "s": ("snare", 0.4),
       "H": ("open", 0.8), "h": ("tap", 0.6), "C": ("crash", 0.9), "P": ("clap", 0.9)}
MACHINE = {"K": ("clank", 0.8), "t": ("tick", 0.6), "T": ("tick", 1.0), "o": ("block", 0.6)}


def opening(part: Part, beats: int) -> Part:
    """The first beats of a part."""
    return Part(tuple(n for n in part.notes if n.start < beats), Fraction(beats))


def mus_title() -> Song:
    """The main motif in full dress, with Caelen's notes under Ellie's at the top."""
    s = Song("mus_title", 84, 2, "D major", "intro 4, A 8, B 8, A' 8, coda 4", {
        "flute": Channel("flute", 0, 0.05, 0.4, True),
        "horn": Channel("horn", -2, -0.25, 0.35, True),
        "violins": Channel("strings", -4, 0.35, 0.35, True),
        "violas": Channel("strings", -10, -0.4, 0.3),
        "cellos": Channel("strings", -10, 0.2, 0.3),
        "pan": Channel("steel_pan", -6, 0.45, 0.45),
        "bass": Channel("plucked_bass", -6, 0.0, 0.1),
        "drum": Channel("drums", -9, 0.0, 0.25),
    }, echo_time=0.27)

    def bed(text: str, busy: bool) -> dict[str, Part]:
        h = chords(text)
        return {"violas": hold(h, 1, "G3"), "cellos": hold(h, 0, "E3"),
                "pan": pick(h, "0 1 2 3 4 3 2 1" if busy else "0 . 2 . 3 . 2 .", "E4").vel(0.8),
                "bass": bass(h, "R . . 5 R . 5 ." if busy else "R . . . 5 . . .", "A1")}

    intro = "C | F | Am | G"
    quiet = bed(intro, False)
    quiet["pan"] = tune(f"{HOME} -:2.5 | E5:1.5 D5:.5 C5:2 | D5:3 -:1")
    quiet["bass"] = rest(3) + tune("G2:4")
    s.add(intro, intro=True, **quiet, drum=rest(3) + drums("........b...b.b.", KIT, 1))

    a = "C | F | Am | G | F | C/E | Dm7 | Gsus4 G"
    s.add(a, **bed(a, True), flute=tune(
        f"""{HOME} C6:.5 F5:2 | E5:1.5 A5:.5 C6:2 | B5:1.5 A5:.5 G5:2 |
        A5:1 F5:1 C6:1.5 A5:.5 | G5:2 E5:1 C5:1 | F5:1.5 E5:.5 D5:1 A5:1 | G5:3 -:1"""),
        horn=rest(3) + tune("""-:2 D4:1 G4:1 | F4:3 A4:1 | G4:3 -:1 | A4:2 F4:2 | G4:2 B4:2"""),
        drum=drums("B.....b.b.....b.", KIT, 8))

    # The sea opens: two chords borrowed from the minor key
    b = "Am | Em | F | C | Ab | Bb | Gsus4 | G"
    s.add(b, **bed(b, True), horn=tune(
        """A4:1 C5:1 E5:2 | G5:1.5 E5:.5 B4:2 | A4:1 C5:1 F5:1.5 E5:.5 | E5:1.5 D5:.5 C5:2 |
        C5:1 Eb5:1 Ab5:2 | D5:1 F5:1 Bb5:2 | G5:3 C5:1 | D5:4"""),
        violins=tune("""C5:2 A4:2 | B4:2 G4:2 | A4:2 C5:2 | G4:2 E4:2 | Eb5:2 C5:2 | F5:2 D5:2 |
        C5:1 D5:1 G5:2 | B5:2 D6:2""").grow(0.8, 1.2),
        flute=rest(4) + tune("""-:2 C6:1 Ab5:1 | -:2 D6:1 Bb5:1 | C6:2 G5:2 | B5:2 D6:2"""),
        drum=drums("B.....b.b.....b.", KIT, 8, fill="B...b.b.b.bbbbbb"))

    c = "C | Dm7 | Am | Em | F | C/E | F G | C"
    top = tune(f"""{HOME} C6:.5 D6:2 | C6:1.5 A5:.5 E5:2 | G5:3 B5:1 |
        A5:1.5 G5:.5 F5:1 C6:1 | G5:2 E5:2 | {HOME_RETURN} -:1""")
    s.add(c, **bed(c, True), flute=top, violins=top.up(-12),
          horn=tune(f"""{SHIELD}:2 F4:2 | E4:2 A4:2 | B4:3 G4:1 | A4:2 C5:2 | C5:2 G4:2 |
              C5:1.5 C5:.5 B4:1.5 B4:.5 | G4:3 -:1"""),
          drum=drums("B..b..b.B...b.b.", KIT, 8, fill="B.......b...b..."))

    d = "F | G | F | Gsus4 G"
    s.add(d, **bed(d, False), flute=tune("-:2 C6:1 A5:1 | B5:3 -:1 | -:2 A5:1 C6:1 | D6:3 -:1"),
          horn=tune("A4:3 F4:1 | G4:3 -:1 | A4:2 F4:2 | G4:4"),
          drum=drums("b...............", KIT, 4, fill="b.......b...b.b."))
    return s


def mus_verbena_cay() -> Song:
    """Steel pan, nylon guitar and hand drum, small and sunny."""
    s = Song("mus_verbena_cay", 108, 2, "D major", "intro 2, A 8, A' 8, B 8, A'' 8", {
        "pan": Channel("steel_pan", 0, 0.1, 0.35, True),
        "answer": Channel("steel_pan", -7, -0.5, 0.45, True),
        "guitar": Channel("nylon_guitar", -6, -0.35, 0.2),
        "guitar_high": Channel("nylon_guitar", -8, 0.4, 0.2),
        "bass": Channel("plucked_bass", -5, 0.0, 0.05),
        "drum": Channel("drums", -6, 0.15, 0.15),
        "shaker": Channel("drums", -16, 0.5, 0.1),
    })

    def band(text: str, bars: int, wide: bool = False, fill: str = "") -> dict[str, Part]:
        h = chords(text)
        return {"guitar": pick(h, "0 1 2 1 0 1 2 1" if wide else "0 . . 1 0 . 1 .", "E3"),
                "guitar_high": pick(h, ". x 3 . x 3 . 4" if wide else "x . 2 3 x 2 3 .", "E3"),
                "bass": bass(h, "R . . 5 R . 5 .", "C2"),
                "drum": drums("L..hh.H.L.h.H.hh", HAND, bars, fill=fill),
                "shaker": drums("x.o.x.o.x.o.x.oo", SHAKER, bars)}

    s.add("C | G7", intro=True, **band("C | G7", 2, fill="L..hh.H.LhhHSHhH"))
    s.add(VERBENA_CHORDS, **band(VERBENA_CHORDS, 8, fill="L..hh.H.L.S.H.hh"),
          pan=tune(VERBENA_TUNE),
          answer=tune("""-:2.5 C5:.5 E5 C5 | -:4 | -:4 | -:1 G4:.5 B4 D5 -:1.5 | -:2.5 A4:.5 C5 A4 |
          -:4 | -:4 | -:.5 G4 C5 E5 G5:1 -:1"""))

    a = "C | F Dm7 | Em | Am | F | C/E | F G | C"
    s.add(a, **band(a, 8, fill="L..hh.H.L.hhHHSS"), pan=tune(
        f"""{HOME} C6:.5 D6:1 C6:1 | B5:1.5 G5:1.5 E5:1 | A5:3 -:.5 G5:.5 |
        A5:1 C6:.5 A5:.5 F5:1 A5:1 | G5:1.5 E5:.5 C5:1 E5:1 | {HOME_RETURN} -:1"""),
        answer=tune("""C5:1.5 B4:.5 E5:2 | F5:1.5 A5:.5 F5:1 A5:1 | G5:1.5 E5:1.5 B4:1 |
        C5:1 E5:.5 C5:.5 A4:1 -:1 | F5:1 A5:.5 F5:.5 C5:1 F5:1 | E5:1.5 C5:.5 G4:1 C5:1 |
        F5:1.5 D5:.5 B4:2 | E4:1 G4:.5 E4:.5 G4:1 -:1"""))

    b = "F | G | Em | Am | Dm | F | G | G7"
    s.add(b, **band(b, 8, wide=True, fill="L.hhH.hhL.H.S.S."), pan=tune(
        """C6:2 A5:1 F5:1 | D6:2 B5:1 G5:1 | B5:1.5 G5:.5 E5:1 G5:1 | A5:3 -:.5 E5:.5 |
        F5:1.5 E5:.5 F5:1 A5:1 | C6:1.5 A5:.5 F5:1 C6:1 | D6:1.5 B5:.5 G5:1 B5:1 | D6:2 -:2"""),
        answer=tune("""A4:2 C5:2 | B4:2 D5:2 | G4:2 B4:2 | C5:1 E5:1 A4:1 -:1 | A4:2 D5:2 |
        A4:2 C5:2 | B4:2 D5:2 | -:2 G4:.5 B4 D5 F5"""))

    # The tune comes home, and Caelen's four notes answer it from below
    c = "C | Dm7 | C/E | G | Am | F | C G7 | C"
    s.add(c, **band(c, 8, fill="L..hh.H.L.S.H.HH"), pan=tune(VERBENA_TUNE),
          answer=tune(f"""{SHIELD}:3 F4:1 | G4:2 C5:1 G4:1 | B4:2 G4:1 B4:1 | E5:1.5 D5:.5 C5:2 |
          C5:1.5 C5:.5 A4:1 C5:1 | E5:1 C5:1 B4:1 B4:1 | -:.5 G4 C5 E5 G5 E5 -:1"""))
    return s


def mus_verbena_quiet() -> Song:
    """The same tune with the drum removed and every third note missing.

    Speed and length are those of `mus_verbena_cay`, so the game may fade from one to the other
    at the same moment.
    """
    s = mus_verbena_cay()
    s.name, s.form = "mus_verbena_quiet", s.form + ", no drum, every third note missing"
    s.channels = {name: replace(channel, echo=channel.echo + 0.15)
                  for name, channel in s.channels.items() if channel.voice != "drums"}
    s.notes = {name: [n for i, n in enumerate(s.notes[name]) if i % 3 != 2] for name in s.channels}
    return s


def mus_sea_cave() -> Song:
    """Slow marimba, held strings and water that drips when it likes."""
    s = Song("mus_sea_cave", 72, -5, "E minor", "intro 2, A 8, B 8, A' 8, coda 4", {
        "marimba": Channel("marimba", 0, -0.1, 0.5, True),
        "low": Channel("marimba", -7, 0.3, 0.4),
        "bells": Channel("music_box", 0, 0.35, 0.6, True),
        "strings": Channel("strings", -11, -0.4, 0.3),
        "strings_low": Channel("strings", -11, 0.4, 0.3),
        "bass": Channel("plucked_bass", -7, 0.0, 0.2),
        "drip_left": Channel("drip", -11, -0.8, 0.8),
        "drip_right": Channel("drip", -13, 0.8, 0.8),
    }, beats=3, echo_time=0.3)

    def cave(text: str) -> dict[str, Part]:
        h = chords(text, 3)
        return {"low": pick(h, "0 1 2 3 2 1", "A3").vel(0.8), "strings": hold(h, 1, "G3"),
                "strings_low": hold(h, 0, "C3"), "bass": bass(h, "R . . . . .", "A1")}

    # Drops fall off the beat, in two patterns of different length, so they seldom meet
    left = tune("-:2.25 E6:.75 | -:3 | -:.75 A6:2.25 | -:3 | -:1.5 D6:.25 E6:1.25 | -:3 | -:3 | -:2.5 G6:.5", 3)
    right = tune("-:3 | -:1.25 E6:1.75 | -:3 | -:3 | -:2.75 A6:.25 | -:3 | -:.5 E6:2.5 | -:3", 3)
    drops = {"drip_left": left, "drip_right": right}

    def few(bars: int) -> dict[str, Part]:
        return {name: opening(part, bars * 3) for name, part in drops.items()}

    s.add("Am | Am", intro=True, **cave("Am | Am"), **few(2))
    a = "Am | Am | F | Fmaj7 | Dm7 | Dm7 | Em7 | Em7"
    melody = """A4:1 E5:1 D5:1 | C5:2 B4:1 | A4:1 E5:1 F5:1 | C5:2 -:1 | D5:1 A5:1 G5:1 | F5:2 E5:1 |
        D5:1 B4:1 G4:1 | B4:2 -:1"""
    s.add(a, **cave(a), **drops, marimba=tune(melody, 3))

    # The moss lights up: Ellie's notes, far away, on bells
    b = "C | F | C/E | G | Dm7 | Am | F | G"
    s.add(b, **cave(b), **drops, bells=tune(
        """E5:1.5 D5:.5 G5:1 | A5:2 G5:1 | E5:3 | D5:2 B4:1 | C5:1.5 D5:.5 F5:1 | E5:2 C5:1 |
        A4:1 C5:1 F5:1 | D5:2 -:1""", 3),
        marimba=tune("""-:2 C5:1 | -:1 F4:1 A4:1 | -:1 G4:1 C5:1 | B4:2 -:1 | -:1 A4:1 D5:1 |
        C5:2 -:1 | -:1 F4:1 A4:1 | B4:1 G4:1 D4:1""", 3).vel(0.8))

    s.add(a, **cave(a), **drops, marimba=tune(melody, 3), bells=tune(
        """-:3 | -:1 E5:1 D5:1 | C5:2 -:1 | -:1 E5:1 G5:1 | A5:3 | -:1 A5:1 G5:1 | -:1 E5:2 | -:1 D5:1 G5:1""", 3))
    c = "Fmaj7 | Em7 | Dm7 | Esus4"
    s.add(c, **cave(c), **few(4),
          marimba=tune("A4:1 C5:1 E5:1 | D5:2 B4:1 | A4:1 F4:1 D4:1 | E4:3", 3))
    return s


def mus_theme_ellie() -> Song:
    """Wooden flute and soft steel pan."""
    s = Song("mus_theme_ellie", 80, -5, "G major", "A 8, B 8, A' 8", {
        "flute": Channel("flute", 0, 0.0, 0.4, True),
        "pan": Channel("steel_pan", -7, 0.35, 0.4),
        "pan_answer": Channel("steel_pan", -7, -0.45, 0.45, True),
        "guitar": Channel("nylon_guitar", -11, -0.3, 0.25),
        "strings": Channel("strings", -12, 0.4, 0.3),
        "strings_low": Channel("strings", -12, -0.4, 0.3),
        "bass": Channel("plucked_bass", -8, 0.0, 0.1),
    }, echo_time=0.28)

    def bed(text: str, full: bool) -> dict[str, Part]:
        h = chords(text)
        out = {"pan": pick(h, "0 2 1 3 2 4 3 1", "G4").vel(0.7),
               "bass": bass(h, "R . . . 5 . . ." if not full else "R . . 5 R . . .", "C2"),
               "strings": hold(h, 1, "E4").vel(0.8), "strings_low": hold(h, 0, "B3").vel(0.8)}
        if full:
            out["guitar"] = pick(h, "0 . 1 2 . 1 2 1", "G3")
        return out

    a = "C | F | Am | G | F | C/E | Dm7 | G"
    first = bed(a, False)
    # She starts alone, and the others come in during the second bar
    first = {k: Part(tuple(n for n in p.notes if n.start >= 4 or k == "pan" and n.start >= 2), p.length)
             for k, p in first.items()}
    s.add(a, **first, flute=tune(
        f"""{HOME} B5:.5 C6:2 | C6:1 B5:.5 A5:.5 E5:2 | D5:3 -:1 | F5:1 A5:1 C6:1.5 B5:.5 |
        G5:2.5 E5:.5 G5:1 | A5:1.5 F5:.5 D5:1 C5:1 | D5:3 -:1"""),
        pan_answer=rest(3) + tune("""-:1 B4:.5 D5 G5:1 -:1 | -:4 | -:4 | -:4 | -:1 G4:.5 B4 D5:1 F5:1"""))

    b = "Am | Em | F | C | Dm7 | Am | F | G"
    s.add(b, **bed(b, True), flute=tune(
        """A5:1 C6:1 E6:1.5 D6:.5 | B5:3 G5:1 | A5:1 G5:.5 F5:.5 A5:2 | G5:3 E5:1 |
        F5:1 E5:.5 D5:.5 A5:1.5 G5:.5 | E5:2 C5:1 D5:1 | F5:1.5 G5:.5 A5:1 C6:1 | B5:2 D6:2"""),
        pan_answer=tune("""C5:2 E5:2 | G5:1 E5:1 B4:2 | F5:2 C5:2 | -:1 C5:.5 E5 G5:1 C5:1 | A4:2 F5:2 |
        C5:2 E5:2 | A4:2 F5:2 | D5:2 G5:2"""))

    c = "C | F | Am | Em | F | C/E | F G | C"
    s.add(c, **bed(c, True), flute=tune(
        f"""{HOME} C6:.5 F6:1 E6:.5 D6:.5 | C6:1.5 B5:.5 A5:1 E5:1 | G5:3 -:1 | A5:1.5 G5:.5 F5:1 E5:1 |
        G5:1 C6:1 E5:2 | {HOME_RETURN} -:1"""),
        pan_answer=tune("""C5:1.5 G4:.5 E5:2 | F5:1.5 A5:.5 C6:1 A5:1 | A5:1.5 G5:.5 E5:1 C5:1 |
        -:.5 B4 E5 G5 B5:1 G5:1 | F5:1.5 E5:.5 C5:1 C5:1 | E5:1 G5:1 C5:2 |
        F5:1.5 D5:.5 B4:2 | G4:.5 C5 E5 G5 C6:1 -:1"""))
    return s


def mus_theme_caelen() -> Song:
    """Solo horn over low strings. His four notes are Ellie's turned upside down."""
    s = Song("mus_theme_caelen", 76, -2, "B flat major", "A 8, B 8, A' 8", {
        "horn": Channel("horn", 0, 0.0, 0.4, True),
        "cello": Channel("strings", -6, 0.35, 0.3, True),
        "strings": Channel("strings", -10, -0.45, 0.3),
        "strings_low": Channel("strings", -10, 0.2, 0.3),
        "basses": Channel("strings", -8, -0.1, 0.2),
        "guitar": Channel("nylon_guitar", -11, 0.5, 0.35),
        "drum": Channel("drums", -12, 0.0, 0.3),
        "flute": Channel("flute", -4, -0.3, 0.5, True),
    }, echo_time=0.29)

    def low(text: str) -> dict[str, Part]:
        h = chords(text)
        return {"strings": hold(h, 1, "E3"), "strings_low": hold(h, 0, "D3"),
                "basses": hold([replace(c, tones=(c.bass,)) for c in h], 0, "E2")}

    a = "C | G | Am | F | C/E | F | Dm7 G | C"
    s.add(a, **low(a), horn=tune(
        f"""{SHIELD}:3 G4:1 | C5:1.5 B4:.5 A4:1 E4:1 | F4:3 -:1 | G4:1.5 A4:.5 C5:2 |
        A4:1.5 G4:.5 F4:1 A4:1 | F4:1 D4:1 G4:1 B3:1 | C4:3 -:1"""),
        cello=rest(1) + tune("""-:2 B3:1 D4:1 | E4:2 C4:2 | A3:1 C4:1 F4:1 E4:1 | C4:2 E4:2 | C4:3 F4:1 |
        A3:2 D4:2 | -:1 E4:1 G4:1 -:1"""))

    b = "F | G | C/E | F | Dm7 | Am | F | Gsus4 G"
    h = chords(b)
    s.add(b, **low(b), horn=tune(
        """C5:1.5 A4:.5 F4:1 C5:1 | D5:2 B4:1 G4:1 | E5:2.5 D5:.5 C5:1 | A4:3 G4:1 |
        F4:1.5 G4:.5 A4:1 D5:1 | C5:2 A4:1 E4:1 | A4:1.5 G4:.5 F4:1 A4:1 | G4:2 D4:1 -:1""").grow(0.95, 1.1),
        cello=tune("""A3:2 F4:2 | G4:2 D4:2 | G4:1 E4:1 C4:2 | F4:1 E4:1 C4:2 | D4:2 F4:2 | E4:2 C4:2 |
        F4:2 A3:2 | C4:2 B3:1 D4:1"""),
        guitar=pick(h, "0 1 2 3 4 3 2 1", "C4").vel(0.8),
        drum=drums("b.........b.b...", KIT, 8, fill="b...b...b.b.b.b."))

    # Her tune above his. Neither gets in the other's way
    c = "C | Dm | Am | Em | F | C/E | Dm7 G | C"
    s.add(c, **low(c), horn=tune(
        f"""{SHIELD}:3 F4:1 | C5:2 A4:1 E4:1 | G4:3 -:1 | A4:1.5 C5:.5 A4:1 F4:1 |
        G4:2 E4:1 C4:1 | F4:1.5 E4:.5 D4:1 B3:1 | C4:3 -:1"""),
        flute=tune(f"""{HOME} F5:.5 A5:2 | E5:3 -:1 | -:1 B5:1 G5:2 | C6:2 A5:2 | G5:1.5 E5:.5 C5:2 |
        A5:2 D5:2 | E5:3 -:1"""),
        cello=tune("""C4:2 G3:2 | A3:2 D4:2 | E4:2 C4:2 | B3:2 E4:2 | C4:2 F4:2 | E4:2 G3:2 | A3:2 B3:2 |
        C4:3 -:1"""),
        guitar=pick(chords(c), "0 1 2 3 4 3 2 1", "C4").vel(0.8),
        drum=drums("b.........b.b...", KIT, 8, fill="b..............."))
    return s


def mus_theme_dogs() -> Song:
    """Champ: hand drum and plucked bass, quick."""
    s = Song("mus_theme_dogs", 132, -5, "G major", "intro 2, A 8, A' 8, B 8, C 8", {
        "bass_tune": Channel("plucked_bass", 0, 0.0, 0.2, True),
        "bass": Channel("plucked_bass", -7, 0.1, 0.05),
        "chop": Channel("marimba", -10, -0.45, 0.2),
        "chop_high": Channel("marimba", -11, 0.45, 0.2),
        "whistle": Channel("whistle", -6, 0.3, 0.4, True),
        "drum": Channel("drums", -3, -0.15, 0.15),
        "shaker": Channel("drums", -15, 0.5, 0.1),
        "clap": Channel("drums", -12, -0.5, 0.25),
    }, swing=0.12, echo_time=0.17)

    def run(text: str, bars: int, fill: str = "") -> dict[str, Part]:
        h = chords(text)
        return {"bass": bass(h, "R . . 5 . 5 R .", "C2"),
                "chop": pick(h, "x 1 x 1 x 1 x 1", "C4"), "chop_high": pick(h, "x 3 x 3 x 3 x 3", "C4"),
                "drum": drums("L.hHh.H.lhL.H.hh", HAND, bars, fill=fill),
                "shaker": drums("x.o.x.o.x.o.x.o.", SHAKER, bars),
                "clap": drums("....P.......P...", KIT, bars)}

    s.add("C | C", intro=True, drum=drums("L.hHh.H.lhL.H.hh", HAND, 2, fill="L.hHh.H.LhHhSSSS"),
          shaker=drums("x.o.x.o.x.o.x.o.", SHAKER, 2), bass=rest(1) + tune("-:2 G2:1 B2:1"))
    s.add(DOG_CHORDS_A, **run(DOG_CHORDS_A, 8, "L.hHh.H.LhLhSShh"), bass_tune=tune(DOG_TUNE_A))
    s.add(DOG_CHORDS_A, **run(DOG_CHORDS_A, 8, "L.hHh.H.LhHhSSSS"), bass_tune=tune(DOG_TUNE_A),
          whistle=tune("""G5:3 -:1 | -:.5 G5 C6 D6 E6:1 C6:1 | A5:3 -:1 | -:.5 G5 E5 G5 C6:1 -:1 |
          E6:1.5 C6:1.5 A5:1 | -:.5 C6 A5 C6 F5:1 -:1 | D6:1.5 B5:1.5 G5:1 | G5:1 E5:1 C6:1 -:1"""))
    s.add(DOG_CHORDS_B, **run(DOG_CHORDS_B, 8, "L.H.L.H.LhHhSSSS"), bass_tune=tune(DOG_TUNE_B),
          whistle=rest(4) + tune("C6:1.5 A5:1.5 F5:1 | G5:3 -:1 | F5:1.5 A5:1.5 D6:1 | B5:2 -:2"))
    # Off after a gull: the tune turns into running, with somebody whistling for him in vain
    c = "Am | Am | F | F | Dm7 | Dm7 | G | G7"
    s.add(c, **run(c, 8, "LhHhLhHhSSSSS..."), bass_tune=tune(
        """A4:.5 C5 E5 C5 A4 C5 E5 C5 | A4:.5 E4 A4 C5 E5:1 -:1 | F4:.5 A4 C5 A4 F4 A4 C5 A4 |
        F4:.5 C4 F4 A4 C5:1 -:1 | D4:.5 F4 A4 F4 D4 F4 A4 C5 | D5:.5 C5 A4 F4 D4:1 -:1 |
        G4:.5 B4 D5 B4 G4 B4 D5 B4 | G4:.5! -:.5 G4:.5! -:1.5 G4:.5! G4:.5!"""),
        whistle=tune("""-:4 | -:2 E6:.5 -:.5 C6:.5 -:.5 | -:4 | -:2 C6:.5 -:.5 A5:.5 -:.5 | -:4 |
        -:2 D6:.5 -:.5 A5:.5 -:.5 | -:4 | -:4"""))
    return s


def mus_theme_dogs_slow() -> Song:
    """Sophie: the same tune, slow. She is in no hurry."""
    s = Song("mus_theme_dogs_slow", 80, -5, "G major", "A 8, B 8, A' 8", {
        "bass_tune": Channel("plucked_bass", 0, 0.0, 0.25, True),
        "bass": Channel("plucked_bass", -9, 0.1, 0.05),
        "chop": Channel("marimba", -11, -0.45, 0.35),
        "strings": Channel("strings", -13, 0.4, 0.3),
        "strings_low": Channel("strings", -13, -0.3, 0.3),
        "drum": Channel("drums", -6, -0.1, 0.2),
        "flute": Channel("flute", -7, 0.3, 0.45, True),
    }, swing=0.26, echo_time=0.27)

    def stroll(text: str, fill: str = "") -> dict[str, Part]:
        h = chords(text)
        return {"bass": bass(h, "R . . . R . 5 .", "C2"), "chop": pick(h, "x . 2 . x . 3 1", "C4"),
                "strings": hold(h, 1, "E4"), "strings_low": hold(h, 0, "E4"),
                "drum": drums("L..h..h.l...H..h", HAND, 8, fill=fill)}

    s.add(DOG_CHORDS_A, **stroll(DOG_CHORDS_A), bass_tune=tune(DOG_TUNE_A))
    s.add(DOG_CHORDS_B, **stroll(DOG_CHORDS_B, "L..h..H.l..hHHhh"), bass_tune=tune(DOG_TUNE_B),
          flute=tune("""C6:2 A5:2 | G5:3 -:1 | B5:2 D6:2 | C6:2 G5:1 -:1 | A5:2 C6:1 D6:1 | C6:2 G5:2 |
          A5:2 F5:2 | D5:2 G5:1 -:1"""))
    s.add(DOG_CHORDS_A, **stroll(DOG_CHORDS_A, "L..h..h.l......."), bass_tune=tune(DOG_TUNE_A),
          flute=tune("""-:2 C6:2 | G5:1.5 E5:.5 -:2 | -:2 A5:2 | G5:1.5 E5:.5 -:2 | C6:2 -:.5 E5:.5 A5:1 |
          -:2 C6:1 A5:1 | B5:2 G5:2 | E5:3 -:1"""))
    return s


def mus_battle() -> Song:
    """Any fight. It runs, and in the middle the home notes push back."""
    s = Song("mus_battle", 152, 2, "B minor", "intro 4, A 8, A' 8, B 8, C 8, D 8", {
        "fiddle": Channel("fiddles", 0, 0.15, 0.25, True),
        "horn": Channel("horn", -2, -0.3, 0.3, True),
        "pan": Channel("steel_pan", -2, 0.4, 0.3, True),
        "marimba": Channel("marimba", -8, -0.5, 0.2),
        "bass": Channel("plucked_bass", -3, 0.0, 0.05),
        "drum": Channel("drums", -3, 0.0, 0.1),
        "snare": Channel("drums", -6, 0.1, 0.15),
        "shaker": Channel("drums", -15, 0.5, 0.05),
    }, echo_time=0.2)

    def drive(text: str, bars: int, fill: str = "", line: str = "R R 8 R R 8 5 8") -> dict[str, Part]:
        h = chords(text)
        return {"bass": bass(h, line, "A1"), "marimba": pick(h, "0 2 1 3 2 1 3 2", "A3"),
                "drum": drums("B.....B.B..B....", KIT, bars),
                "snare": drums("..h.S..h..h.S.hh", KIT, bars, fill=fill),
                "shaker": drums("x.x.x.x.x.x.x.x.", SHAKER, bars)}

    call = "Am | F | Dm | E"
    s.add(call, intro=True, **drive(call, 4, "S.S.SSSSS.S.SSSS"), fiddle=tune(
        """A4:.5! A4 -:1 A4:.5! C5 -:1 | A4:.5! A4 -:1 A4:.5! C5 -:1 |
        D5:.5! D5 -:1 D5:.5! F5 -:1 | E5:1! E5:1! G#5:1! B5:1!"""))

    a = "Am | Am | F | G | Am | Am | F | E"
    s.add(a, **drive(a, 8, "S..sS..sS.S.SsSs"), fiddle=tune(
        """E5:1.5! D5:.5 C5 D5 E5:1 | A4:2.5 -:.5 G4:.5 A4 | C5:1.5! D5:.5 C5 A4 F5:1 | D5:3 B4:.5 D5 |
        E5:1.5! D5:.5 C5 D5 E5:1 | A5:2.5 -:.5 G5:.5 E5 | F5:1! E5:.5 D5 C5:1 A4:1 | B4:2 G#4:1 B4:1"""),
        horn=tune("""A3:3 -:1 | -:1 C4:1 E4:2 | F4:3 -:1 | -:1 G4:1 B3:2 | A3:3 -:1 | -:1 E4:1 A4:2 |
        F4:2 A4:2 | E4:4""").vel(0.8))

    a2 = "Am | G | F | C | Dm | Am | F G | Am"
    s.add(a2, **drive(a2, 8, "S..sS..sS.S.SSSS"), fiddle=tune(
        """E5:.5 A5:1! E5:.5 C5:1 E5:1 | D5:.5 G5:1! D5:.5 B4:1 D5:1 | C5:.5 F5:1! C5:.5 A4:1 C5:1 |
        E5:1.5 G5:1.5 E5:1 | F5:.5 A5:1! F5:.5 D5:1 F5:1 | E5:1.5 C5:1.5 A4:1 | A4:1 C5:1 B4:1 D5:1 |
        A4:2 -:2"""),
        pan=tune("""C6:3 -:1 | B5:3 -:1 | A5:3 -:1 | G5:1 E5:1 C5:1 -:1 | A5:3 -:1 | C6:1.5 A5:1.5 E5:1 |
        F5:2 G5:2 | -:.5 E5 A5 C6 E6:1 -:1""").vel(0.7))

    b = "F | G | Am | Em | F | G | C | E"
    s.add(b, **drive(b, 8, "S.S.S.S.SSSSSSSS", "R . R 8 . 5 R 5"), horn=tune(
        """C5:3 A4:1 | B4:1.5 D5:1.5 B4:1 | C5:2 E5:2 | B4:3 G4:1 | A4:1.5 C5:1.5 F5:1 | D5:1.5 B4:1.5 G4:1 |
        E5:2 G5:2 | G#5:1.5 E5:1.5 B4:1""").vel(1.1),
        fiddle=tune("""F4:.5 A4 C5 A4 F4 A4 C5 A4 | G4:.5 B4 D5 B4 G4 B4 D5 B4 | A4:.5 C5 E5 C5 A4 C5 E5 C5 |
        G4:.5 B4 E5 B4 G4 B4 E5 B4 | A4:.5 C5 F5 C5 A4 C5 F5 C5 | B4:.5 D5 G5 D5 B4 D5 G5 D5 |
        C5:.5 E5 G5 E5 C5 E5 G5 E5 | B4:.5 E5 G#5 E5 B4 E5 G#5 B5""").vel(0.55))

    c = "C | Dm7 | Am | G | C | Dm7 | Dm | E"
    s.add(c, **drive(c, 8, "S..sS..sS.S.SSSS"), pan=tune(
        f"""{HOME} C6:.5 A5:1 F5:1 | E5:1.5 A5:1.5 E5:1 | D5:3 B4:1 | {HOME} C6:.5 A5:1 C6:1 |
        D6:1.5 C6:.5 A5:1 F5:1 | E5:2 G#5:1 B5:1"""),
        horn=tune(f"""{SHIELD}:2 F4:2 | E4:2 C4:2 | D4:3 G4:1 | {SHIELD}:2 F4:2 | F4:2 A4:2 |
        B4:2 E4:2"""),
        fiddle=rest(4) + tune("G4:2 C5:2 | C5:2 F5:2 | F5:2 D5:2 | B4:2 E5:2").vel(0.7))

    d = "Am | Am | Dm | Dm | F | F | E | E"
    s.add(d, **drive(d, 8, "S.SsS.SsSsSsSSSS", "R . . R . . R ."), fiddle=tune(
        """A4:.5! -:1 A4:.5! -:.5 C5:.5 B4 G4 | A4:1! -:3 | D5:.5! -:1 D5:.5! -:.5 F5:.5 E5 C5 | D5:1! -:3 |
        F5:.5 A5 F5 A5 C6:1 A5:1 | F5:.5 C5 F5 C5 A4:1 C5:1 | B4:.5 E5 G#5 E5 B5:1 G#5:1 | E5:2 -:2"""),
        horn=tune("""-:4 | -:1 E4:1 A4:1 C5:1 | -:4 | -:1 F4:1 A4:1 D5:1 | C5:3 A4:1 | A4:3 F4:1 |
        G#4:2 B4:2 | E4:1 G#4:1 B4:1 -:1"""))
    return s


def mus_boss() -> Song:
    """Old Clamps: iron, a heavy step, and once the tune he gave the children rides to."""
    s = Song("mus_boss", 160, 3, "C minor", "intro 4, A 8, B 8, C 8, D 8, A' 8", {
        "horn": Channel("horn", 0, -0.2, 0.25, True),
        "fiddle": Channel("fiddles", -1, 0.25, 0.25, True),
        "chug": Channel("fiddles", -7, -0.4, 0.1),
        "box": Channel("music_box", -2, 0.35, 0.5, True),
        "bass": Channel("plucked_bass", -4, 0.0, 0.05),
        "drum": Channel("drums", -2, 0.0, 0.1),
        "snare": Channel("drums", -6, 0.1, 0.15),
        "machine": Channel("drums", -9, 0.5, 0.3),
    }, echo_time=0.19)

    def engine(text: str, bars: int, fill: str = "") -> dict[str, Part]:
        h = chords(text)
        return {"chug": pick(h, "0 0 2 0 0 2 0 1", "A2"), "bass": bass(h, "R . R R . R R 8", "A1"),
                "drum": drums("B..B..B.B..B..b.", KIT, bars),
                "snare": drums("....S.......S..s", KIT, bars, fill=fill),
                "machine": drums("t.t.K.t.t.t.K.t.", MACHINE, bars)}

    call = "Am | Am | Bb | E"
    s.add(call, intro=True, **engine(call, 4, "S.S.S.S.SSSSSSSS"),
          horn=tune("A3:4! | -:2 E4:1 A3:1 | Bb3:4! | B3:2! G#3:2!"))

    a = "Am | Am | Bb | Am | F | Dm | E | E"
    crab = tune("""A4:1.5! C5:.5 E5:2 | E5:.5 C5 B4 C5 A4:2 | F5:1.5! D5:.5 Bb4:2 | C5:1 B4:.5 A4 E4:2 |
        A4:1.5! C5:.5 F5:2 | A5:1! F5:1 D5:1 F5:1 | E5:1.5! D5:.5 B4:1 G#4:1 | B4:3 -:1""")
    s.add(a, **engine(a, 8, "S..sS..sS.S.SSSS"), horn=crab,
          fiddle=tune("""-:4 | -:2 E5:.5 E5 A5:1 | -:4 | -:2 A5:.5 A5 E5:1 | -:4 | -:2 A5:1 D6:1 | -:4 |
          -:1 E5:.5 G#5 B5:1 E6:1""").vel(0.8))

    b = "Am | G | F | E | Am | G | F | E"
    s.add(b, **engine(b, 8, "S.S.S.S.SSSSSSSS"), fiddle=tune(
        """E5:.5! E5 A5:1 E5:.5 C5 E5:1 | D5:.5! D5 G5:1 D5:.5 B4 D5:1 | C5:.5! C5 F5:1 C5:.5 A4 C5:1 |
        B4:1 E5:1 G#5:2 | A5:.5! A5 C6:1 A5:.5 E5 C5:1 | G5:.5! G5 B5:1 G5:.5 D5 B4:1 |
        F5:1 A5:1 C6:1 A5:1 | G#5:1 B5:1 E6:2"""),
        horn=tune("""A3:2 C4:2 | B3:2 D4:2 | A3:2 C4:2 | B3:2 E4:2 | C4:2 E4:2 | D4:2 G4:2 | C4:2 F4:2 |
        E4:2 G#4:2""").vel(0.75))

    c = "Am | E/G# | C/G | D/F# | F | Am/E | Dm | E"
    s.add(c, **engine(c, 8, "S..............."), horn=tune(
        """C5:3! E5:1 | B4:3 E4:1 | C5:2 E5:2 | D5:2 F#5:2 | C5:3 A4:1 | C5:2 E5:2 | D5:1 F5:1 A5:2 |
        G#5:2 E5:2"""),
        fiddle=pick(chords(c), "3 5 4 5 3 5 4 5", "A3").vel(0.55))

    # The machine remembers. Half the drums stop, the ticking goes on
    d = "C | G | Am | F | C/E | F | G | E"
    h = chords(d)
    s.add(d, box=tune(
        """G5:1 E5:.5 G5 C6:1 G5:1 | D5:1 G5:1 B5:1 -:1 | C6:1 A5:.5 C6 E6:1 C6:1 | A5:2 F5:2 |
        G5:1 E5:.5 G5 C6:1 E6:1 | C6:1 A5:.5 C6 F5:1 A5:1 | B5:1.5 D6:.5 G5:2 | G#5:2 B5:2"""),
        bass=bass(h, "R . . . 5 . . .", "A1"), chug=pick(h, "x 2 x 3 x 2 x 3", "C4").vel(0.6),
        machine=drums("T.t.o.t.T.t.o.t.", MACHINE, 8), drum=drums("b...............", KIT, 8, fill="b...b...b.b.bbbb"),
        snare=rest(6) + drums("s...s...s...s...", KIT, 2, fill="s.s.s.s.sSsSSSSS"),
        horn=rest(6) + tune("D4:2 G4:2 | E4:4").grow(0.7, 1.0))

    s.add(a, **engine(a, 8, "S..sS..sSSSSSSSS"), fiddle=crab, horn=tune(
        """E4:3! A3:1 | -:1 A3:1 C4:1 E4:1 | F4:3! D4:1 | -:1 E4:1 C4:1 A3:1 | C4:3! F4:1 | D4:2 A4:2 |
        G#4:2 E4:2 | E4:1! E4:1! G#4:1! B4:1!"""))
    return s


def mus_victory() -> Song:
    """Four proud bars, then something to look at the loot by."""
    s = Song("mus_victory", 116, 2, "D major", "fanfare 4 (once), A 8, B 8, A' 8", {
        "pan": Channel("steel_pan", 0, 0.1, 0.35, True),
        "horn": Channel("horn", -4, -0.3, 0.35, True),
        "marimba": Channel("marimba", -1, -0.15, 0.3, True),
        "guitar": Channel("nylon_guitar", -6, -0.4, 0.2),
        "guitar_high": Channel("nylon_guitar", -8, 0.4, 0.2),
        "bass": Channel("plucked_bass", -5, 0.0, 0.05),
        "drum": Channel("drums", -6, 0.1, 0.15),
        "shaker": Channel("drums", -15, 0.5, 0.1),
    })

    def band(text: str, fill: str = "") -> dict[str, Part]:
        h = chords(text)
        return {"guitar": pick(h, "0 . 1 . 0 . 1 .", "E3"), "guitar_high": pick(h, "x 2 . 3 x 2 . 3", "E3"),
                "bass": bass(h, "R . . . 5 . R .", "C2"),
                "drum": drums("L...h.h.l.H.h.h.", HAND, 8, fill=fill).vel(0.8),
                "shaker": drums("o.x.o.x.o.x.o.x.", SHAKER, 8)}

    top = "E5:.5! D5 G5:1.5! E5:.5 G5:1 | A5:1.5! C6:.5 B5:1 D6:1 | E6:2! C6:1 A5:1 | B5:.5 A5 B5 C6 D6:1! -:1"
    under = "C5:.5! G4 E5:1.5! C5:.5 E5:1 | F5:1.5! A5:.5 G5:1 B5:1 | C6:2! A5:1 F5:1 | G5:.5 F5 G5 A5 B5:1! -:1"
    fanfare = "C | F G | Am F | G"
    h = chords(fanfare)
    s.add(fanfare, intro=True, pan=tune(top).vel(0.8), horn=tune(under).up(-12).vel(0.8),
          bass=bass(h, "R . R . R . R .", "C2"), guitar=pick(h, "0 2 1 2 0 2 1 2", "E3"),
          guitar_high=pick(h, "3 . 4 3 . 4 3 .", "E3"),
          drum=drums("L..hS..hL..hS.hh", HAND, 4, fill="LhhhSHhHL.......").vel(0.8),
          marimba=pick(h, "2 3 4 3 2 3 4 3", "E4").vel(0.5))

    a = "C | Em | F | G | C/E | Am | Dm7 G | C"
    s.add(a, **band(a), marimba=tune(
        """G5:1 E5:.5 G5 C6:1.5 B5:.5 | G5:1.5 E5:.5 B4:2 | A4:.5 C5 F5:1 A5:1 G5:.5 F5 | D5:3 -:1 |
        G5:1 E5:.5 G5 C6:1.5 D6:.5 | E6:1.5 C6:.5 A5:2 | F5:1 A5:1 G5:.5 F5 D5:1 | C5:3 -:1"""),
        pan=rest(1) + tune("""-:4 | -:4 | -:1 G4:.5 B4 D5:1 -:1 | -:4 | -:4 | -:4 |
        -:1 C5:.5 E5 G5:1 -:1""").vel(0.6))
    b = "F | C/E | Dm7 | Am | F | C/E | Dm7 | G"
    s.add(b, **band(b, "L...h.h.l.H.S.S."), pan=tune(
        """A5:1.5 G5:.5 F5:1 C5:1 | E5:3 -:1 | F5:1.5 E5:.5 D5:1 A4:1 | C5:3 -:1 | A4:1 C5:1 F5:1.5 G5:.5 |
        G5:1.5 E5:.5 C5:1 E5:1 | D5:1 F5:1 A5:1 C6:1 | B5:3 -:1""").vel(0.8),
        horn=tune("A3:4 | G3:3 -:1 | A3:4 | E4:3 -:1 | F4:4 | G4:3 -:1 | A4:2 F4:2 | G4:3 -:1").vel(0.6))
    c = "C | Em | F | G | C/E | Am | F G | C"
    s.add(c, **band(c, "L...h.h.l.H.h.hh"), marimba=tune(
        f"""G5:1 E5:.5 G5 C6:1.5 B5:.5 | G5:1.5 E5:.5 B4:2 | A4:.5 C5 F5:1 A5:1 G5:.5 F5 | D5:3 -:1 |
        G5:1 E5:.5 G5 C6:1.5 D6:.5 | E6:1.5 C6:.5 A5:2 | {HOME_RETURN} -:1"""),
        pan=tune("""C5:3 E5:1 | B4:3 G4:1 | C5:2 A4:2 | -:.5 G4 B4 D5 G5:1 -:1 | E5:3 G5:1 | C5:2 E5:2 |
        F5:1.5 D5:.5 B4:2 | -:.5 G4 C5 E5 G5:1 -:1""").vel(0.6))
    return s


def mus_defeat() -> Song:
    """Short and kind. It ends on the notes that come home, so nobody feels scolded."""
    s = Song("mus_defeat", 72, 2, "D major", "one phrase of 4 bars, plays once", {
        "flute": Channel("flute", 0, 0.0, 0.45, True),
        "box": Channel("music_box", -6, 0.35, 0.5),
        "guitar": Channel("nylon_guitar", -8, -0.35, 0.3),
        "strings": Channel("strings", -10, 0.4, 0.3),
        "strings_low": Channel("strings", -10, -0.4, 0.3),
        "bass": Channel("plucked_bass", -7, 0.0, 0.1),
    }, loops=False, echo_time=0.3)
    text = "F | C/E | F G | C"
    h = chords(text)
    box = pick(h, "x . 3 . 4 . 3 .", "G4")
    box = opening(box, 12) + rest(1)
    s.add(text, flute=tune(f"C6:1.5 A5:.5 F5:2 | G5:1.5 E5:.5 C5:2 | {HOME_RETURN} -:1"),
          strings=hold(h, 1, "G3"), strings_low=hold(h, 0, "G3"),
          guitar=pick(chords("F | C/E | F G"), "0 1 2 3 2 1 2 1", "C3") + tune("C3:.5 G3 C4 E4 G4:2"),
          box=box,
          bass=bass(chords("F | C/E | F G"), "R . . . R . . .", "C2") + tune("C2:4"))
    return s


SONGS = (mus_title, mus_verbena_cay, mus_verbena_quiet, mus_sea_cave, mus_theme_ellie, mus_theme_caelen,
         mus_theme_dogs, mus_theme_dogs_slow, mus_battle, mus_boss, mus_victory, mus_defeat,
         *songs_port_brass.SONGS, *songs_mistwood.SONGS, *songs_crownhaven.SONGS,
         *songs_starlight.SONGS)
