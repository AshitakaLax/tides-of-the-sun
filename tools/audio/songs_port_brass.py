"""The music of Port Brass, milestone 2, as note data. Every tune here was written for this game.

The city is a son: the clave, a tres that never stops, a bass that is always early, and a clock.
Its two children have their own tunes. Tessa jumps and always lands on the home note. Corin's jig
touches the home note and steps away from it.
"""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from motifs import (CORIN_CHORDS_A, CORIN_CHORDS_B, CORIN_HOOK, CORIN_TUNE_A, CORIN_TUNE_B, PORT_BRASS_CHORDS_B,
                    PORT_BRASS_TUNE, PORT_BRASS_TUNE_B, TESSA_CHORDS, TESSA_TUNE, VERBENA_CHORDS)
from score import Channel, Note, Part, Song, bass, chords, drums, hold, pick, rest, tune

CLOCK = {"t": ("clock_tick", 0.75), "T": ("clock_tock", 1.0), "s": ("shake", 0.55), "P": ("claps", 1.0)}
WOOD = {"x": ("clave", 1.0), "C": ("cowbell", 0.9), "c": ("cowbell_short", 0.7)}
BONGO = {"H": ("open", 0.85), "h": ("tap", 0.5), "L": ("low", 0.9), "l": ("low", 0.5), "S": ("slap", 0.8)}
WHEELS = {"K": ("cog", 1.0), "k": ("cog_small", 0.8), "C": ("clank", 0.9), "S": ("steam", 0.9)}
TEETH = {"t": ("clock_tick", 0.6), "T": ("clock_tock", 0.9), "r": ("ratchet", 1.0)}
YARD = {"g": ("gull", 1.0), "G": ("gull", 0.6), "h": ("clank", 0.28)}
FEET = {"F": ("foot", 1.0), "f": ("foot", 0.6), "P": ("claps", 0.9), "p": ("claps", 0.5)}

CLAVE = "x..x..x...x.x..."


def tumbao(text: str) -> Part:
    """The bass of a son. It skips the first beat and steps onto the next chord half a beat early."""
    h = chords(text)
    line = bass(h, ". . . 5 . . R . . . . 5 . . R .", "C2", "1/4", "1/2")
    first = Note(Fraction(0), Fraction(3, 4), bass(h[:1], "R", "C2", "1").notes[0].pitch)
    return Part((first, *line.notes), line.length)


def guajeo(text: str, pattern: str = ". 2 . 1 . 3 . 2 3 . 1 2 . 3 . 4") -> Part:
    """What the tres plays all day long: broken chords around the clave, a little early as well."""
    return pick(chords(text), pattern, "C4", "1/4", "1/4").short("1/2")


def mus_port_brass() -> Song:
    """A quick son with trumpet and tres, and a clock that keeps the time. No bells: they are silent."""
    s = Song("mus_port_brass", 118, -7, "F major", "intro 4, A 8, A' 8, B 8, break 4, C 16, A'' 8", {
        "trumpet": Channel("trumpet", 0, 0.1, 0.3, True),
        "mute": Channel("muted_trumpet", -5, -0.45, 0.35, True),
        "tres": Channel("tres", -4, 0.4, 0.2),
        "guitar": Channel("nylon_guitar", -10, -0.4, 0.15),
        "bass": Channel("plucked_bass", -4, 0.0, 0.05),
        "bongo": Channel("drums", -9, -0.2, 0.12),
        "clock": Channel("drums", -10, 0.55, 0.12),
        "wood": Channel("drums", -12, -0.6, 0.2),
    }, echo_time=0.19)

    def band(text: str, bars: int, wood: str = CLAVE, fill: str = "", clock: str = "tsTstsTs") -> dict[str, Part]:
        return {"tres": guajeo(text), "bass": tumbao(text),
                "guitar": pick(chords(text), "x 1 2 1 x 2 3 2", "C4").short("1/2"),
                "bongo": drums("H.hhH.lhH.hhH.Lh", BONGO, bars, fill=fill),
                "clock": drums(clock * 2, CLOCK, bars), "wood": drums(wood, WOOD, bars)}

    # The clock is first, before anybody is awake. Then the clave, then the tres
    s.add("C | C | F | G7", intro=True,
          clock=drums("t.T.t.T.t.T.t.T.", CLOCK, 4), wood=rest(1) + drums(CLAVE, WOOD, 3),
          tres=rest(2) + guajeo("F | G7"), bass=rest(2) + tumbao("F | G7"),
          bongo=rest(3) + drums("H.hhH.lhHhHhLlSS", BONGO, 1))

    first = band(VERBENA_CHORDS, 8, fill="H.hhH.lhH.H.L.SS")
    del first["guitar"]
    first["bongo"] = drums("h.hhh.lhh.hhh.Lh", BONGO, 8, fill="H.hhH.lhH.H.L.SS")
    s.add(VERBENA_CHORDS, **first, trumpet=tune(PORT_BRASS_TUNE))

    s.add(VERBENA_CHORDS, **band(VERBENA_CHORDS, 8, fill="S.hhS.lhHHhhLLSS"), trumpet=tune(PORT_BRASS_TUNE),
          mute=tune("""C5:.75 E5:.75 C5:1 G4:.5 C5:1 | A5:1 F5:.5 C5:1 C5:.5 F5:1 | C5:.75 E5:.75 C5:1 G4:.5 E5:1 |
          G5:1 F5:.5 D5:1 G5:.5 B5:1 | C6:.75 A5:.75 E5:1 A5:.5 G5:1 | A5:1 A5:.5 A5:1 F5:.5 C5:1 |
          C5:.5 E5:.5 G5:1 G5:.5 F5:.5 D5:.5 D5:.5 | C5:.75 B4:.75 G4:.5 E5:.5 G5:.5 C6:.5 -:.5"""))

    # The street in the shade: the tres sings, the clock is close, the trumpets answer over the wall
    b = PORT_BRASS_CHORDS_B
    s.add(b, tres=tune(PORT_BRASS_TUNE_B).vel(1.35), guitar=pick(chords(b), "0 1 2 3 2 1 2 3", "E3").vel(1.2),
          bass=bass(chords(b), "R . . 5 . . 8 .", "C2"), bongo=drums("h...h.l.h...h.L.", BONGO, 8, fill="h.h.H.h.HhHhLlSS"),
          clock=drums("t.T.t.T.t.T.t.T.", CLOCK, 8).vel(1.2), wood=drums(CLAVE, WOOD, 8).vel(0.6),
          mute=tune("""-:4 | -:2.5 G#5:.5 B5:.5 D6:.5 | C6:1.5 -:2.5 | -:2.5 G5:.5 B5:.5 D6:.5 | C6:1.5 -:2.5 |
          -:4 | -:4 | -:4"""),
          trumpet=rest(7) + tune("-:2 F5:.5 G5:.5 B5:.5 D6:.5").vel(0.8))

    # Everybody stops. Only the clock did not get the message
    hits = "Dm7 | G7 | Dm7 G7 | G7"
    s.add(hits, trumpet=tune("""A5:.5! -:.25 A5:.5! -:.25 C6:.5! -:2 | B5:.5! -:.25 B5:.5! -:.25 D6:.5! -:2 |
          A5:.5! -:.25 A5:.5! -:.25 D6:.5! -:.5 B5:.5! F6:.5! -:.5 | D6:1! -:1 G5:.5 A5:.5 B5:.5 D6:.5"""),
          mute=tune("""F5:.5! -:.25 F5:.5! -:.25 A5:.5! -:2 | G5:.5! -:.25 G5:.5! -:.25 B5:.5! -:2 |
          F5:.5! -:.25 F5:.5! -:.25 A5:.5! -:.5 G5:.5! B5:.5! -:.5 | B5:1! -:3"""),
          tres=tune("""D4:.5! -:.25 D4:.5! -:.25 F4:.5! -:2 | D4:.5! -:.25 D4:.5! -:.25 G4:.5! -:2 |
          D4:.5! -:.25 D4:.5! -:.25 F4:.5! -:.5 G4:.5! D4:.5! -:.5 | G4:1! -:3"""),
          bass=tune("""D2:.5 -:.25 D2:.5 -:.25 A2:.5 -:2 | G2:.5 -:.25 G2:.5 -:.25 D2:.5 -:2 |
          D2:.5 -:.25 D2:.5 -:.25 A2:.5 -:.5 G2:.5 G2:.5 -:.5 | G2:1 -:1 G2:.5 A2:.5 B2:1"""),
          bongo=drums("S..S..S.........", BONGO, 2) + drums("S..S..S...S.S...", BONGO, 1)
          + drums("S...h.hhHhHhLLSS", BONGO, 1).grow(0.8, 1.2),
          clock=drums("t.T.t.T.t.T.t.T.", CLOCK, 4).vel(1.3), wood=drums(CLAVE, WOOD, 4))

    # Trumpet calls, the street answers, always the same. The calls get bolder every time
    ask = "C F | G F | C F | G F"
    c = " | ".join([ask] * 4)
    answer = "E5:.75 G5:.75 A5:1 F5:.5 C6:1 | B5:.75 G5:.75 A5:1.5 -:1"
    below = "C5:.75 E5:.75 F5:1 C5:.5 A5:1 | G5:.75 D5:.75 F5:1.5 -:1"
    calls = ["G5:.5 C6:.5 E6:1 C6:.5 A5:.5 C6:1 | D6:1.5 C6:.5 A5:1 -:1",
             "E6:.75! E6:.75! C6:.5 A5:.5 C6:.5 F5:1 | B5:.5 D6:1 B5:.5 C6:1 -:1",
             "C6:.5! C6:.25 C6:.25 E6:.5 C6:.5 F6:1 C6:.5 A5:.5 | D6:.5! D6:.25 D6:.25 B5:.5 G5:.5 A5:1 -:1",
             "E5:.5 G5:.5 C6:.5 E6:.5 F6:1.5! E6:.5 | D6:1.5! B5:.5 C6:1 -:1"]
    lead = sum((tune(call) + (rest(2) if i < 2 else tune(answer)) for i, call in enumerate(calls)), Part((), Fraction(0)))
    choir = sum((rest(2) + (tune(answer) if i < 2 else tune(below)) for i in range(4)), Part((), Fraction(0)))
    full = band(c, 16, "C.ccC.c.C.ccC.c.", "S.hhS.lhHhHhLLSS")
    full["clock"] = (drums("tsTstsTstsTstsTs", CLOCK, 2) + drums("PsTPtsPstsPsPsTs", CLOCK, 2)) * 4
    full["bongo"] = drums("H.hhH.lhH.hhH.Lh H.hhH.lhH.hhHhLl", BONGO, 16, fill="S.hhS.lhHhHhLLSS")
    s.add(c, **full, trumpet=lead, mute=choir)

    s.add(VERBENA_CHORDS, **band(VERBENA_CHORDS, 8, "C.ccC.c.C.ccC.c.", "S..S..S...S.S..."), trumpet=tune(PORT_BRASS_TUNE),
          mute=tune("""G4:1.5 C5:2.5 | A4:1.5 C5:1 F5:1.5 | E5:1.5 G4:1 C5:1.5 | D5:1.5 B4:1 D5:.5 G5:1 |
          C5:1.5 E5:1 A5:1.5 | A5:1 F5:1.5 C5:.5 A4:1 | G4:.5 C5:.5 E5:1 D5:.5 D5:.5 B4:.5 D5:.5 |
          C5:.75 B4:.75 C5:.5 E5:.5 G5:.5 C6:.5 -:.5"""))
    return s


def mus_gullrest() -> Song:
    """The same tune, slow, on an accordion on somebody's porch. Gulls, water and a hammer far away."""
    s = Song("mus_gullrest", 74, -10, "D major", "intro 2, A 8, B 8, A' 8, coda 4", {
        "accordion": Channel("accordion", 0, 0.1, 0.35, True),
        "second": Channel("accordion", -9, -0.3, 0.4, True),
        "guitar": Channel("nylon_guitar", -6, 0.35, 0.3),
        "bass": Channel("plucked_bass", -6, 0.0, 0.15),
        "drum": Channel("drums", -14, -0.2, 0.3),
        "yard": Channel("drums", -19, 0.7, 1.4),
        "sea": Channel("drums", -17, -0.6, 0.5),
    }, echo_time=0.33, room=1.5)

    def porch(text: str, bars: int, yard: str, busy: bool = True) -> dict[str, Part]:
        h = chords(text)
        return {"guitar": pick(h, "0 . 2 3 . 2 4 . 1 . 2 3 . 2 3 .", "E3", "1/4").short("1"),
                "bass": bass(h, "R . . 5 . . R ." if busy else "R . . . . . 5 .", "C2"),
                "drum": drums("L..h..h.l..h..h.", BONGO, bars),
                "yard": drums(yard, YARD, bars, 4), "sea": drums("w...", {"w": ("wash", 1.0)}, bars, 2, 4)}

    s.add("C | F", intro=True, **porch("C | F", 2, ".g.. ...."))
    a = "C | F | C/E | G | Am | Dm7 | C/G G7 | C"
    s.add(a, **porch(a, 8, ".... .... .... .h.h .... ...G .... .g.."), accordion=tune(PORT_BRASS_TUNE),
          second=rest(3) + tune("-:2.5 D5:.5 G5:1 | C5:3 -:1 | A4:3 -:1 | G4:2 F4:2 | E4:3 -:1"))
    b = PORT_BRASS_CHORDS_B
    s.add(b, **porch(b, 8, ".... .... ..g. .... .... .h.h .... ...."), accordion=tune(PORT_BRASS_TUNE_B),
          second=tune("""-:4 | G#4:3 -:1 | C5:2 A4:2 | B4:3 -:1 | A4:3 C5:1 | C5:2 G4:2 | A4:2 F4:2 |
          -:2 D4:.5 F4:.5 G4:.5 B4:.5"""))
    s.add(a, **porch(a, 8, ".... ...G .... .... .g.. .... .... .h.h"), accordion=tune(PORT_BRASS_TUNE),
          second=tune("""C5:1.5 G4:1 C5:1.5 | A4:1.5 C5:1 F5:1.5 | C5:1.5 G4:1 E5:1.5 | G5:1.5 D5:1 D5:.5 G5:1 |
          C5:1.5 E5:1 A5:.5 G5:1 | F5:1 F5:.5 A5:1 F5:.5 D5:1 | C5:.5 E5:.5 E5:1 D5:.5 F5:.5 D5:.5 D5:.5 |
          C5:.75 B4:.75 G4:1.5 -:1"""))
    # The first notes once more, and the player looks out over the yard
    d = "F | C/E | Dm7 G7 | C"
    s.add(d, **porch(d, 4, ".... g... .... .G..", False),
          accordion=tune("A5:3 C5:.5 F5:.5 | E5:.75 G5:.75 E5:2.5 | D5:1.5 A4:.5 B4:1 D5:1 | C5:3 -:1").vel(0.85),
          second=tune("F4:4 | G4:3 -:1 | F4:4 | E4:3 -:1"))
    return s


def _wheels(text: str, big: str = "0 2 1 3 2 1 4 3 2 1") -> dict[str, Part]:
    """Two wheels that turn into each other. The big one has ten teeth, a tooth for every half beat.

    The small one has eight, so they only stand as they stood after four bars.
    """
    h = chords(text, 5)
    return {"wheel": pick(h, big, "D4").accents("x..x..x.x."),
            "small": pick(h, "x 2 x 3 2 x 4 x", "D4").short("1/2"),
            "bass": bass(h, "R . . 5 . . R . 5 .", "D2")}


def mus_undertow() -> Song:
    """Gears in 5/4. A lever turns them around, and then the tune itself runs backwards."""
    s = Song("mus_undertow", 132, -2, "C Dorian", "intro 4, A 8, A' 8, B 8, break 4, C 8 (A backwards), A'' 8", {
        "clarinet": Channel("clarinet", 0, -0.1, 0.4, True),
        "box": Channel("music_box", -3, 0.4, 0.5, True),
        "wheel": Channel("marimba", -5, 0.25, 0.25),
        "small": Channel("tres", -10, -0.55, 0.25),
        "bass": Channel("plucked_bass", -5, 0.0, 0.1),
        "strings": Channel("strings", -13, -0.3, 0.35),
        "cogs": Channel("drums", -8, 0.0, 0.3),
        "teeth": Channel("drums", -13, 0.6, 0.35),
    }, beats=5, echo_time=0.23)

    def cogs(bars: int, fill: str = "") -> Part:
        return drums("K..k..K.k.", WHEELS, bars, 10, 5, fill)

    def teeth(bars: int, fill: str = "") -> Part:
        return drums("t.tTt.tT" * 5, TEETH, bars, 10, 5, fill)

    # One wheel after another begins to turn
    one = "Dm | Dm | Dm | Dm"
    turning = _wheels(one)
    s.add(one, intro=True, teeth=teeth(4), cogs=rest(1, 5) + cogs(3),
          wheel=rest(2, 5) + _wheels("Dm | Dm")["wheel"], small=rest(3, 5) + _wheels("Dm")["small"],
          bass=rest(3, 5) + _wheels("Dm")["bass"])
    del turning

    a = "Dm | Dm | G/D | Dm | F | C | Bb | A7"
    question = tune("""A4:1.5 D5:.5 C5:1 A4:2 | F4:1 A4:1 G4:1 D4:2 | B4:1.5 D5:.5 C5:1 B4:2 | A4:3 -:2 |
        A4:1.5 C5:.5 D5:1 C5:2 | G4:1 C5:1 D5:1 E5:2 | F5:1.5 D5:.5 Bb4:1 F4:2 | E4:1 G4:1 C#5:1 E5:2""", 5)
    s.add(a, **_wheels(a), cogs=cogs(8), teeth=teeth(8, "t.tTt.tTr."), clarinet=question.up(-12))
    counter = tune("""-:3 F5:.5 E5:.5 D5:1 | -:3 A5:.5 G5:.5 F5:1 | -:3 G5:.5 F5:.5 D5:1 | -:2 D5:.5 E5:.5 F5:1 A5:1 |
        C6:3 -:2 | -:3 G5:.5 E5:.5 C6:1 | D6:3 -:2 | -:2 C#6:1 A5:1 G5:1""", 5)
    pad = hold(chords(a, 5), 1, "D3")
    s.add(a, **_wheels(a), cogs=cogs(8), teeth=teeth(8, "t.tTt.tTr."), clarinet=question, box=counter, strings=pad)

    # Round the wheel of fifths, one tooth a bar, until it comes back to where it was
    b = "Dm7 | G7 | C | F | Bb | Edim | A7 | Dm"
    h = chords(b, 5)
    s.add(b, wheel=pick(h, "0 1 2 3 2 1 2 3 2 1", "D4").accents("x..x..x.x."), bass=bass(h, "R . 3 . 5 . R . 5 .", "D2"),
          strings=hold(h, 1, "D3"), cogs=cogs(8, "K..k..C..."), teeth=teeth(8, "t.tTr....."),
          clarinet=tune("""F5:1 E5:.5 D5:.5 C5:1 A4:2 | B4:1.5 D5:.5 F5:1 D5:2 | E5:1 D5:.5 C5:.5 B4:1 G4:2 |
          A4:1.5 C5:.5 E5:1 C5:2 | D5:1 C5:.5 Bb4:.5 A4:1 F4:2 | G4:1.5 Bb4:.5 D5:1 Bb4:2 |
          C#5:1 B4:.5 A4:.5 G4:1 E4:2 | D4:3 -:2""", 5),
          box=tune("""-:5 | -:5 | -:5 | -:3 C6:.5 A5:.5 F5:1 | -:5 | -:3 Bb5:.5 G5:.5 E5:1 | -:5 | -:3 A5:.5 F5:.5 D5:1""", 5))

    # Somebody pulls the lever
    stop = "Dm | Dm | A7 | A7"
    s.add(stop, cogs=drums("C.........", WHEELS, 1, 10, 5) + drums("..S.......", WHEELS, 1, 10, 5)
          + drums("k.k...K.k.", WHEELS, 2, 10, 5).grow(0.6, 1.0),
          teeth=drums("..r.....r.", TEETH, 1, 10, 5) + drums("......t...", TEETH, 1, 10, 5) + teeth(2),
          bass=tune("D2:2.5 -:2.5", 5) + rest(1, 5) + tune("A2:3 -:2 | A2:1.5 E2:1.5 A2:1 C#3:1", 5),
          strings=tune("D3:5 | F3:5 | E3:5 | G3:5", 5).grow(0.6, 1.0),
          wheel=rest(2, 5) + pick(chords("A7 | A7", 5), "1 2 3 4 1 2 3 1 2 0", "D4").accents("x..x..x.x.").grow(0.5, 1.0))

    # Now all of it runs the other way: chords, wheels and tune. The two fit in both directions
    back = " | ".join(reversed(a.split(" | ")))
    reversed_wheels = _wheels(back, "1 2 3 4 1 2 3 1 2 0")
    s.add(back, **reversed_wheels, cogs=drums(".k.K..k..K", WHEELS, 8, 10, 5), teeth=teeth(8).backwards(),
          box=question.up(12).backwards(), strings=hold(chords(back, 5), 1, "D3"),
          clarinet=tune("""-:5 | -:5 | -:3 G4:2 | A4:3 -:2 | -:3 A4:2 | B4:3 -:2 | -:3 F4:2 | D4:3 -:2""", 5).vel(0.7))

    s.add(a, **_wheels(a), cogs=cogs(8, "K..k..K.C."), teeth=teeth(8, "t.tTt.tTr."), clarinet=question,
          box=tune("""D5:1 -:2 F5:1 A5:1 | -:3 A5:1 F5:1 | -:3 G5:1 B5:1 | A5:1 G5:1 F5:1 D5:2 | F5:1 -:2 A5:1 C6:1 |
          -:3 C6:1 G5:1 | D6:1.5 Bb5:.5 F5:1 D5:2 | C#6:1.5 A5:.5 G5:1 E5:2""", 5), strings=pad)
    return s


def mus_theme_tessa() -> Song:
    """Accordion, hand claps and bells. It skips over the roofs, and once it stops at a window."""
    s = Song("mus_theme_tessa", 152, -3, "A major", "intro 2, A 8, A' 8, B 8, C 8 (tender), A'' 8", {
        "accordion": Channel("accordion", 0, 0.1, 0.25, True),
        "second": Channel("accordion", -8, -0.4, 0.3, True),
        "bells": Channel("hand_bell", -7, 0.45, 0.4, True),
        "chop": Channel("nylon_guitar", -9, -0.3, 0.15),
        "chop_high": Channel("nylon_guitar", -10, 0.3, 0.15),
        "bass": Channel("plucked_bass", -4, 0.0, 0.05),
        "claps": Channel("drums", -8, -0.55, 0.25),
        "drum": Channel("drums", -9, 0.15, 0.12),
    }, swing=0.24, echo_time=0.2)

    def skip(text: str, fill: str = "", claps: str = "....P.......P...", last: str = "....P...P.P.....") -> dict[str, Part]:
        h = chords(text)
        return {"bass": bass(h, "R . . 5 5 . R .", "C2").short("1"),
                "chop": pick(h, "x 1 1 x x 1 1 x", "E3").short("1/2"), "chop_high": pick(h, "x 3 3 x x 3 3 x", "E3").short("1/2"),
                "claps": drums(claps, FEET, 8, fill=last), "drum": drums("L...h.H.l.h.H.h.", BONGO, 8, fill=fill)}

    s.add("C | G7", intro=True, claps=drums("P...P...P.P.P...", FEET, 2),
          bells=tune("G6:.5 E6 C6 E6 G6:1 -:1 | F6:.5 D6 B5 D6 G6:1 -:1"),
          bass=rest(1) + tune("-:2 G2:1 B2:1"), drum=rest(1) + drums("L...h.H.L.H.L.H.", BONGO, 1))
    ends = """-:4 | -:3 F6:.5 A6 | -:4 | -:3 E6:.5 G6 | -:4 | -:4 | -:4 | -:2 G6:.5! C7! -:1"""
    s.add(TESSA_CHORDS, **skip(TESSA_CHORDS, "L...h.H.L.L....."), accordion=tune(TESSA_TUNE), bells=tune(ends))
    s.add(TESSA_CHORDS, **skip(TESSA_CHORDS, "L...h.H.L.L.HhHh", "..p.P..p..p.P..p"), accordion=tune(TESSA_TUNE),
          second=tune("""E4:.5 C5:1 C5:.5 C5:.5 E5:.5 E5:1 | F5:.5 A5:1 F5:.5 C5:1 -:1 | B4:.5 D5:1 D5:.5 B4:.5 B4:.5 G4:1 |
          C5:.5 E5:.5 C5:.5 G4:.5 E4:1 -:1 | E4:.5 C5:1 C5:.5 C5:.5 E5:.5 E5:1 | A4:.5 F5:1 A5:.5 F5:.5 A5:.5 C5:1 |
          D5:.5 F5:.5 A4:1 G4:.5 B4:.5 D5:1 | C5:.5 B4:.5 G4:1 E5:.5! G5:.5! -:1"""),
          bells=tune("""G6:1 -:1 G6:1 -:1 | A6:1 -:1 -:1 F6:.5 A6 | F6:1 -:1 G6:1 -:1 | -:3 E6:.5 G6 | G6:1 -:1 G6:1 -:1 |
          A6:1 -:1 A6:1 -:1 | -:4 | -:2 G6:.5! C7! -:1"""))

    # Over the awnings, always in eighths, with a bell on every landing
    b = "Am | Em | F | C | Am | D7 | G | G7"
    s.add(b, **skip(b, "L.H.L.H.L...S...", "............P...", "P...P...P......."), accordion=tune(
        """A5:.5 B5 C6 B5 A5 E5 A5:1 | G5:.5 A5 B5 A5 G5 E5 G5:1 | F5:.5 G5 A5 G5 F5 C5 F5:1 | E5:1 G5:1 C6:1 -:1 |
        C6:.5 D6 E6 D6 C6 A5 C6:1 | A5:.5 B5 C6 B5 A5 F#5 A5:1 | B5:1 D6:1 G5:1 B5:1 | D6:.5 B5 G5 F5 D5:1 -:1"""),
        bells=tune("""-:3 A6:1 | -:3 G6:1 | -:3 F6:1 | -:2 E6:.5 G6 C7:1 | -:3 C7:1 | -:3 A6:1 | -:3 B6:1 | D6:1 F6:1 G6:1 -:1"""),
        second=tune("""C5:2 E5:2 | B4:2 E5:2 | A4:2 C5:2 | G4:1 E5:1 G5:1 -:1 | E5:2 A5:2 | F#5:2 D5:2 | D5:2 B4:2 |
        B4:2 G4:1 -:1"""))

    # The ribbon shop. Somebody inside folds the same ribbon again and again, and the bells fold with her
    c = "Am | F | C/E | Dm7 | F | Am | Dm7 | G"
    h = chords(c)
    s.add(c, bells=tune("C6:1 A5:1 C6:1 -:1") * 7 + rest(1), accordion=tune(
        """E5:2.5 D5:.5 C5:1 | F5:2.5 E5:.5 C5:1 | G5:2.5 F5:.5 E5:1 | D5:3 -:1 | A5:2.5 G5:.5 F5:1 | E5:2 C5:2 |
        D5:1 E5:1 F5:1 A5:1 | G5:3 -:1""").vel(0.62),
        second=tune("C5:2 A4:2 | A4:4 | G4:4 | A4:2 F4:2 | C5:2 A4:2 | A4:4 | A4:2 D5:2 | B4:3 -:1").vel(0.8),
        bass=bass(h, "R . . . . . 5 .", "C2").vel(0.7), chop=pick(h, "0 . 1 . 2 . 1 .", "E3").vel(0.8),
        claps=rest(7) + drums("........P...P.P.", FEET, 1).vel(0.8))

    s.add(TESSA_CHORDS, **skip(TESSA_CHORDS, "L...h.H.L.L.....", "..p.P..p..p.P..p"), accordion=tune(TESSA_TUNE),
          second=tune("""G4:2 E5:2 | F5:2 C5:2 | D5:2 B4:2 | C5:2 E5:1 -:1 | E5:2 C5:2 | A4:2 F5:2 | A4:2 D5:2 |
          C5:2 E5:.5! G5:.5! -:1"""),
          bells=tune("""C6:.5 A6:1 -:2.5 | C6:.5 F6:1 -:2.5 | D6:.5 B6:1 -:2.5 | E6:.5 G6 E6 C6 G6:1 -:1 | C6:.5 A6:1 -:2.5 |
          F6:.5 D7:1 -:2.5 | -:4 | -:2 G6:.5! C7! -:1"""))
    return s


def mus_theme_corin() -> Song:
    """A jig for one fiddle. Everybody comes home on the last bar but him."""
    s = Song("mus_theme_corin", 348, 2, "D major", "intro 2, A 8, A' 8, B 8, C 8 (slow), A'' 8, B' 8", {
        "fiddle": Channel("solo_fiddle", 0, 0.05, 0.3, True),
        "answer": Channel("tres", -7, -0.45, 0.25, True),
        "guitar": Channel("nylon_guitar", -7, 0.35, 0.15),
        "accordion": Channel("accordion", -14, -0.3, 0.3),
        "bass": Channel("plucked_bass", -5, 0.0, 0.05),
        "drum": Channel("drums", -9, 0.2, 0.15),
        "feet": Channel("drums", -9, -0.15, 0.15),
    }, beats=6, echo_time=0.22)

    def jig(text: str, feet: str = "F..f..", fill: str = "") -> dict[str, Part]:
        h = chords(text, 6)
        return {"guitar": pick(h, "0 x 2 1 x 3", "E3", "1"), "bass": bass(h, "R . . 5 . x", "C2", "1"),
                "drum": drums("L.hH.h", BONGO, 8, 6, 6, fill), "feet": drums(feet, FEET, 8, 6, 6)}

    s.add("C | G7", intro=True, feet=drums("F..f..", FEET, 2, 6, 6), guitar=pick(chords("C | G7", 6), "0 x 2 1 x 3", "E3", "1"),
          drum=rest(1, 6) + drums("L.hHhh", BONGO, 1, 6, 6), bass=rest(1, 6) + tune("G2:3 A2:1 B2:2", 6))

    s.add(CORIN_CHORDS_A, **jig(CORIN_CHORDS_A, fill="L.hHhS"), fiddle=tune(CORIN_TUNE_A, 6))

    # Again, showing off, with the tres right behind him
    s.add(CORIN_CHORDS_A, **jig(CORIN_CHORDS_A, "F..P..", "L.HLHS"), fiddle=tune(
        """E5:1 F5:.5 E5:.5 G5:1 E5:1 D5:1 C5:1 | A5:1 B5:.5 A5:.5 F5:1 C6:2 A5:1 | G5:1 A5:.5 G5:.5 E5:1 C5:1 E5:1 G5:1 |
        D5:1 E5:.5 D5:.5 B4:1 G4:1 B4:1 D5:1 | E5:1 F5:.5 E5:.5 G5:1 E5:1 D5:1 C5:1 | A5:1 G5:.5 F5:.5 A5:1 C6:1 B5:1 A5:1 |
        G5:1 E5:1 C5:1 D5:1 F5:1 B4:1 | C5:3 G4:1 C5:1 E5:1""", 6),
        answer=tune("""C5:2 E5:1 C5:1 G4:1 G4:1 | F5:2 C5:1 A5:2 F5:1 | E5:2 C5:1 G4:1 C5:1 E5:1 | B4:2 G4:1 D4:1 G4:1 B4:1 |
        C5:2 E5:1 C5:1 G4:1 G4:1 | F5:2 C5:1 A5:1 G5:1 F5:1 | E5:1 C5:1 G4:1 B4:1 D5:1 G4:1 | E4:3 -:3""", 6))

    # The first time, the tres answers the open end with the hook, as if to ask: are you coming?
    first = jig(CORIN_CHORDS_B)
    s.add(CORIN_CHORDS_B, **first, fiddle=tune(CORIN_TUNE_B, 6),
          accordion=hold(chords(CORIN_CHORDS_B, 6), 1, "G4"),
          answer=tune(f"""A4:3 C5:3 | G4:3 B4:3 | A4:3 F4:3 | E4:3 G4:3 | A4:3 D5:3 | B4:3 D5:3 | C5:3 G4:3 | {CORIN_HOOK}""", 6))

    # The pier, early. The hook in long notes, and nobody dances
    c = "Am | Fmaj7 | C | G | Am | F | Dm7 | G"
    h = chords(c, 6)
    s.add(c, guitar=pick(h, "0 1 2 3 2 1", "E3", "1"), bass=bass(h, "R . . . . .", "C2", "1").vel(0.8),
          accordion=hold(h, 1, "G4").vel(1.2), feet=drums("f.....", FEET, 8, 6, 6, fill="f..f.f").vel(0.6),
          fiddle=tune("""E5:4 G5:2 | E5:2 D5:1 C5:3 | G4:3 C5:3 | D5:6 | E5:4 A5:2 | A5:2 G5:1 F5:3 | D5:3 F5:3 |
          G5:3 B4:1 D5:1 G5:1""", 6).vel(0.75))

    s.add(CORIN_CHORDS_A, **jig(CORIN_CHORDS_A, "F..P..", "L.HLHS"), fiddle=tune(CORIN_TUNE_A, 6).vel(1.1),
          accordion=hold(chords(CORIN_CHORDS_A, 6), 1, "G4"),
          answer=tune("""C5:3 G4:3 | F4:3 A4:3 | C5:3 E5:3 | B4:3 D5:3 | C5:3 G4:3 | A4:3 F5:3 | E5:3 B4:3 |
          C5:1 E5:1 G5:1 C6:3""", 6))

    # The last time the band lands with one stroke and is quiet, and he hangs on alone
    last = jig(CORIN_CHORDS_B, "F..P..")
    home = Fraction(42)
    last = {name: Part((*(n for n in part.notes if n.start < home),
                        *(replace(n, length=Fraction(2)) for n in part.notes if n.start == home)), part.length)
            for name, part in last.items()}
    s.add(CORIN_CHORDS_B, **last, fiddle=tune(CORIN_TUNE_B, 6).vel(1.1),
          accordion=hold(chords(" | ".join(CORIN_CHORDS_B.split(" | ")[:7]), 6), 1, "G4") + rest(1, 6),
          answer=tune("""A4:3 C5:3 | G4:1 B4:1 E5:1 G4:3 | A4:3 F4:3 | E4:1 G4:1 C5:1 G4:3 | A4:3 D5:3 | B4:3 D5:3 |
          C5:3 G4:3 | C5:2 -:4""", 6))
    return s


SONGS = (mus_port_brass, mus_gullrest, mus_undertow, mus_theme_tessa, mus_theme_corin)
