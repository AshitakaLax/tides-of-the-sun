"""Renders the note data of songs.py to assets/music/*.ogg and writes assets/music/loops.json.

    python tools/audio/make_music.py                 every track
    python tools/audio/make_music.py mus_gullrest    only these; the others stay as they are
"""

from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor

import dsp
import songs
import synth


def make(index: int) -> tuple[str, float, float | None]:
    song = songs.SONGS[index]()
    sound, loop_start = synth.render(song)
    dsp.save(f"music/{song.name}", sound)
    return song.name, len(sound) / dsp.RATE, loop_start / dsp.RATE if song.loops else None


if __name__ == "__main__":
    names = [song.__name__ for song in songs.SONGS]
    only = sys.argv[1:] or names
    unknown = [name for name in only if name not in names]
    if unknown:
        sys.exit(f"no such track: {', '.join(unknown)}")
    loops = {}
    if only != names:
        loops = json.loads((dsp.ASSETS / "music" / "loops.json").read_text(encoding="utf-8"))
    with ProcessPoolExecutor() as pool:
        for name, seconds, loop_start in pool.map(make, [names.index(name) for name in only]):
            if loop_start is not None:
                loops[name] = round(loop_start, 6)
            print(f"{name}: {seconds:.1f} s")
    dsp.save_loops("music/loops.json", loops)
