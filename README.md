# Tides of the Sun-Key

An offline 16-bit style JRPG for Android. Ellie, her two dogs and a boy with a shield sail seven
islands to wake the voices that hold back the Static Tide.

![The title screen](docs/screenshots/m0_title_2400x1080.png)

![Teapot Plaza on a neon evening](docs/screenshots/m2_neon_2400x1080.png)

![Kate says goodbye to three small raptors](docs/screenshots/m3_raptors_2400x1080.png)

![The reef before Crownhaven](docs/screenshots/m4_reef_2400x1080.png)

The game is in development. [docs/PROGRESS.md](docs/PROGRESS.md) shows what is playable, and
[docs/android_build.md](docs/android_build.md) explains how to install a build.

## Run it

Open the folder with [Godot 4.8-stable](https://godotengine.org/download/archive/4.8-stable/)
(Standard) and press play, or:

```bash
godot --path .
godot --headless --path . --script res://tests/run_tests.gd   # tests
```

Arrow keys or WASD move, Enter confirms, Escape goes back. A gamepad or a touch screen works too.

The art, music and data are made by scripts in `tools/`, and the results are committed, so Python is
not needed to play or build. The story and world design is in `story/`; it spoils everything.
