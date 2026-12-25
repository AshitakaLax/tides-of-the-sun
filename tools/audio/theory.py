"""Checks on the note data: channels in use, shared motifs, and whether melody and chords agree.

Nobody can hear the music while it is made here, so these rules stand in for a first listen.
"""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from motifs import (CORIN_HOOK, CORIN_LEAN, DOG_TUNE_A, DOG_TUNE_B, HOME, HOME_RETURN, KATE_HOOK, KATE_TUNE,
                    MISTWOOD_TUNE, PORT_BRASS_TUNE, SHIELD, TESSA_TUNE, VERBENA_CHORDS, VERBENA_TUNE)
from score import Channel, Chord, Note, Song, tune

SCALE = {0, 2, 4, 5, 7, 9, 11}
STRONG = {3: (0,), 4: (0, 2), 5: (0, 3), 6: (0, 3)}  # beats to the bar: where the weight falls
NAMES = ("C", "C#", "D", "Eb", "E", "F", "F#", "G", "G#", "A", "Bb", "B")


def named(pitch: int) -> str:
    return f"{NAMES[pitch % 12]}{pitch // 12 - 1}"


def notes_at_once(song: Song) -> int:
    """The largest number of notes held at the same time, drums included."""
    changes = []
    for notes in song.notes.values():
        for n in notes:
            changes += [(n.start, 1), (n.start + n.length, -1)]
    most = now = 0
    for _, step in sorted(changes):
        now += step
        most = max(most, now)
    return most


def overlaps(song: Song) -> list[str]:
    """A channel is one console channel: it may never hold two notes."""
    out = []
    for name, notes in song.notes.items():
        for a, b in zip(notes, notes[1:]):
            if a.start + a.length > b.start:
                out.append(f"{name} holds two notes at beat {float(b.start)}")
    return out


def _chord_at(song: Song, beat: Fraction) -> Chord:
    return next(c for c in song.harmony if c.start <= beat < c.start + c.length)


def _place(song: Song, beat: Fraction) -> str:
    bar, rest = divmod(beat, song.beats)
    return f"bar {int(bar) + 1} beat {float(rest) + 1:g}"


def _strong_beats(beats: int, n: Note) -> list[Fraction]:
    """The strong beats on which a note sounds."""
    first, last = int(n.start // beats), int((n.start + n.length) // beats)
    found = [Fraction(bar * beats + s) for bar in range(first, last + 1) for s in STRONG[beats]]
    return [b for b in found if n.start <= b < n.start + n.length]


def faults(song: Song) -> tuple[list[str], list[str]]:
    """(mistakes, intended exceptions). Pitches are named as written, in C major or A minor.

    1. A note outside the key must belong to the chord of the moment.
    2. On strong beats (STRONG) a melody must sound a chord tone.
    3. Two notes a half tone, or an octave and a half tone, apart must not be held together for
       half a beat or longer.
    """
    found: list[tuple[int, str, str]] = []
    pitched = {name: notes for name, notes in song.notes.items() if song.channels[name].voice != "drums"}
    for name, notes in pitched.items():
        for n in notes:
            chord = _chord_at(song, n.start)
            bar = int(n.start // song.beats) + 1
            if n.pitch % 12 not in SCALE and n.pitch % 12 not in chord.tones:
                found.append((bar, name, f"{_place(song, n.start)}: {named(n.pitch)} is outside the "
                                         f"key and the chord {chord.name}"))
            if not song.channels[name].melodic:
                continue
            for beat in _strong_beats(song.beats, n):
                chord = _chord_at(song, beat)
                if n.pitch % 12 not in chord.tones and n.start + n.length - beat >= Fraction(1, 2):
                    found.append((int(beat // song.beats) + 1, name,
                                  f"{_place(song, beat)}: {named(n.pitch)} against {chord.name}"))
    names = list(pitched)
    for i, first in enumerate(names):
        for second in names[i + 1:]:
            found += _rubs(song, first, pitched[first], second, pitched[second])
    wrong, meant = [], []
    for bar, name, text in found:
        reason = next((r for b, c, r in song.exceptions if b == bar and c in name.split(" and ")), None)
        line = f"{song.name}, {name}, {text}"
        if reason:
            meant.append(f"{line} ({reason})")
        else:
            wrong.append(line)
    return wrong, meant


def _rubs(song: Song, first: str, a: list[Note], second: str,
          b: list[Note]) -> list[tuple[int, str, str]]:
    out, j = [], 0
    for x in a:
        while j < len(b) and b[j].start + b[j].length <= x.start:
            j += 1
        k = j
        while k < len(b) and b[k].start < x.start + x.length:
            y, k = b[k], k + 1
            start = max(x.start, y.start)
            shared = min(x.start + x.length, y.start + y.length) - start
            if abs(x.pitch - y.pitch) in (1, 13) and shared >= Fraction(1, 2):
                out.append((int(start // song.beats) + 1, f"{first} and {second}",
                            f"{_place(song, start)}: {named(x.pitch)} with {named(y.pitch)} "
                            f"for {float(shared):g} beats"))
    return out


# --- shared motifs ------------------------------------------------------------------------

def _shape(notes: list[Note]) -> list[tuple[int, Fraction]]:
    """Steps between pitches and between starts: the same in every key."""
    return [(b.pitch - a.pitch, b.start - a.start) for a, b in zip(notes, notes[1:])]


def _opening(song: Song, channel: str, count: int, skip: Fraction = Fraction(0)) -> list[Note]:
    return [n for n in song.notes[channel] if n.start >= skip][:count]


def _port_brass_faults(songs: dict[str, Song]) -> list[str]:
    out = []
    city, yard, gears = songs["mus_port_brass"], songs["mus_gullrest"], songs["mus_undertow"]
    tessa, corin = songs["mus_theme_tessa"], songs["mus_theme_corin"]
    for song, channel, text, beats in ((city, "trumpet", PORT_BRASS_TUNE, 4), (yard, "accordion", PORT_BRASS_TUNE, 4),
                                       (tessa, "accordion", TESSA_TUNE, 4), (corin, "fiddle", CORIN_HOOK, 6)):
        want = list(tune(text, beats).notes)
        if _shape(_opening(song, channel, len(want), song.intro)) != _shape(want):
            out.append(f"motif: {song.name} does not open with its tune")
    if yard.bpm >= city.bpm * 0.75:
        out.append("motif: Gullrest is not slow")

    # In b26 the tunes of the islands sound together, so they may not rub against each other
    both = Song("the tunes of Verbena Cay and Port Brass", 108, 0, "C", "8", {
        "pan": Channel("steel_pan", 0, melodic=True), "trumpet": Channel("trumpet", 0, melodic=True)})
    both.add(VERBENA_CHORDS, pan=tune(VERBENA_TUNE), trumpet=tune(PORT_BRASS_TUNE))
    out += [f"motif: {fault}" for fault in faults(both)[0]]

    # The band is home, on C, and Corin stays on the note above it
    last = corin.notes["fiddle"][-6:]
    if _shape(last) != _shape(list(tune(f"{CORIN_HOOK} | {CORIN_LEAN}", 6).notes)):
        out.append("motif: mus_theme_corin does not close with its hook and the open note")
    if corin.harmony[-1].root != 0 or last[-1].pitch % 12 != 2:
        out.append("motif: Corin's last note resolves")

    # After the lever, the tune of the Undertow runs backwards
    forward = [n for n in gears.notes["clarinet"] if 60 <= n.start < 100]
    backward = [n for n in gears.notes["box"] if 160 <= n.start < 200]
    if [(n.pitch % 12, n.length) for n in reversed(forward)] != [(n.pitch % 12, n.length) for n in backward]:
        out.append("motif: the Undertow does not turn around")
    return out


def _sings(notes: list[Note], beat: Fraction) -> Note | None:
    return next((n for n in notes if n.start <= beat < n.start + n.length), None)


def canon_faults(song: Song, voices: tuple[str, ...], late: Fraction, first_bar: Fraction) -> list[str]:
    """Whether every voice sings the notes of the first one, each `late` beats after the one before.

    The loop runs from `first_bar` to the end of the song. On the first beat of a bar no two voices may
    clash. They may pass a second for one beat at most, never a half tone, and they never move side by
    side in fifths or octaves.
    """
    out, size = [], song.length - first_bar
    parts = {v: [n for n in song.notes[v] if n.start >= first_bar] for v in voices}
    lead = {((n.start - first_bar) % size, n.length): n.pitch for n in parts[voices[0]]}
    for i, voice in enumerate(voices[1:], 1):
        mine = {((n.start - first_bar - i * late) % size, n.length): n.pitch for n in parts[voice]}
        steps = {mine[k] - lead[k] for k in mine if k in lead}
        if mine.keys() != lead.keys() or len(steps) != 1 or steps.pop() % 12:
            out.append(f"canon: {voice} does not sing what {voices[0]} sang")
        enters = min(n.start for n in parts[voice] if n.start >= first_bar + i * late - song.beats)
        if not _sings(parts[voices[i - 1]], enters):
            out.append(f"canon: {voice} enters after {voices[i - 1]} has finished")
    if not _sings(parts[voices[-1]], parts[voices[0]][-1].start):
        out.append(f"canon: {voices[0]} begins again after {voices[-1]} has finished")
    beats = sorted({n.start for notes in parts.values() for n in notes})
    for i, one in enumerate(voices):
        for two in voices[i + 1:]:
            before = None
            for at, after in zip(beats, beats[1:] + [song.length]):
                a, b = _sings(parts[one], at), _sings(parts[two], at)
                now = (a.pitch, b.pitch) if a and b else None
                if now:
                    apart = abs(now[0] - now[1]) % 12
                    where = f"{one} and {two}, {_place(song, at)}: {named(now[0])} with {named(now[1])}"
                    if apart in (1, 11) or apart in (2, 6, 10) and (at % song.beats == 0 or after - at > 1):
                        out.append(f"canon: {where} clash")
                    if before and before[0] != now[0] and before[1] != now[1] and apart in (0, 7) \
                            and (now[0] - now[1]) % 12 == (before[0] - before[1]) % 12:
                        out.append(f"canon: {where} move side by side")
                before = now
    return out


def _mistwood_faults(songs: dict[str, Song]) -> list[str]:
    out = []
    forest, town, village = songs["mus_mistwood"], songs["mus_fernhollow"], songs["mus_high_ceiba"]
    temple, kate = songs["mus_temple"], songs["mus_theme_kate"]
    for song, channel, text, skip in ((forest, "flute", MISTWOOD_TUNE, forest.intro), (town, "singer", MISTWOOD_TUNE, town.intro),
                                      (kate, "kazoo", KATE_HOOK, Fraction(0)), (kate, "trumpet", KATE_TUNE, kate.intro)):
        want = list(tune(text + (" -:1" if text == KATE_HOOK else "")).notes)
        if _shape(_opening(song, channel, len(want), skip)) != _shape(want):
            out.append(f"motif: {song.name} does not open with its tune")

    # In b26 the tunes of the islands sound together
    both = Song("the tunes of three islands", 100, 0, "C", "8", {
        "pan": Channel("steel_pan", 0, melodic=True), "trumpet": Channel("trumpet", 0, melodic=True),
        "flute": Channel("flute", 0, melodic=True)})
    both.add(VERBENA_CHORDS, pan=tune(VERBENA_TUNE), trumpet=tune(PORT_BRASS_TUNE), flute=tune(MISTWOOD_TUNE))
    out += [f"motif: {fault}" for fault in faults(both)[0]]

    out += canon_faults(village, ("child", "woman", "man"), Fraction(24), village.intro)

    # The drops of the temple: no drop is lost again, each time there are more, and in the end it is Ellie's tune
    turns = [[replace(n, start=(n.start - temple.intro) % 32) for n in temple.notes["right_hand"]
              if i == (n.start - temple.intro) // 32] for i in range(4)]
    heard = [{(n.start, n.pitch % 12) for n in turn} for turn in turns]
    if not all(a < b for a, b in zip(heard, heard[1:])):
        out.append("motif: the drops of the temple do not add up")
    if _shape(turns[3][:4]) != _shape(list(tune(HOME + " -:2.5").notes)):
        out.append("motif: the temple does not find the home notes")
    if _shape(turns[3][-5:]) != _shape(list(tune(HOME_RETURN + " -:1").notes)):
        out.append("motif: the temple does not find the way back")
    if any({n.pitch % 12 for n in temple.notes[f"stone_{i}"]} - {0, 2, 4, 7, 9} for i in range(1, 5)):
        out.append("motif: the chord of the temple changes")
    return out


def motif_faults(songs: dict[str, Song]) -> list[str]:
    home, shield = list(tune(HOME + " -:2.5").notes), list(tune(SHIELD + ":4").notes)
    out = []

    def same(what: str, got: list[Note], want: list[Note]) -> None:
        if _shape(got) != _shape(want):
            out.append(f"motif: {what}: {[named(n.pitch) for n in got]}")

    cay, quiet = songs["mus_verbena_cay"], songs["mus_verbena_quiet"]
    ellie, caelen = songs["mus_theme_ellie"], songs["mus_theme_caelen"]
    quick, slow = songs["mus_theme_dogs"], songs["mus_theme_dogs_slow"]
    same("mus_verbena_cay does not open with the home notes", _opening(cay, "pan", 4), home)
    same("mus_theme_ellie does not open with the home notes", _opening(ellie, "flute", 4), home)
    same("mus_title does not open with the home notes", _opening(songs["mus_title"], "pan", 4), home)
    same("mus_theme_caelen does not open with his notes", _opening(caelen, "horn", 4), shield)
    if ellie.notes["flute"][0].start != 0:
        out.append("motif: mus_theme_ellie does not start on its first beat")
    if [a[0] for a in _shape(home)] != [-b[0] for b in _shape(shield)]:
        out.append("motif: Caelen's notes are not Ellie's upside down")
    whole = list(tune(VERBENA_TUNE).notes)
    same("mus_verbena_cay lost its tune", _opening(cay, "pan", len(whole)), whole)

    # The quiet version: drums gone, and in every channel each third note missing, nothing else
    for name, notes in cay.notes.items():
        want = [n for i, n in enumerate(notes) if i % 3 != 2]
        if cay.channels[name].voice == "drums":
            if name in quiet.channels:
                out.append(f"motif: mus_verbena_quiet still has {name}")
        elif quiet.notes[name] != want:
            out.append(f"motif: mus_verbena_quiet differs in {name}")
    if (quiet.bpm, quiet.key, quiet.length, quiet.intro) != (cay.bpm, cay.key, cay.length, cay.intro):
        out.append("motif: mus_verbena_quiet cannot run beside mus_verbena_cay")

    dogs = list((tune(DOG_TUNE_A)).notes)
    both = list((tune(DOG_TUNE_A) + tune(DOG_TUNE_B)).notes)
    same("mus_theme_dogs lost its tune", _opening(quick, "bass_tune", len(dogs), quick.intro), dogs)
    same("mus_theme_dogs lost its second part",
         _opening(quick, "bass_tune", len(both), quick.intro + 32), both)
    same("mus_theme_dogs_slow lost its tune", _opening(slow, "bass_tune", len(both)), both)
    if slow.bpm >= quick.bpm * 0.75:
        out.append("motif: the slow dogs are not slow")
    return out + _port_brass_faults(songs) + _mistwood_faults(songs)
