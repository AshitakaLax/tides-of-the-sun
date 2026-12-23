#!/usr/bin/env bash
# Saves a screenshot of one screen on a virtual display.
#   tools/shot.sh <screen> <width>x<height> <file.png> [--beat=b01 ...]
# Set GODOT if the engine is not on the PATH as `godot`.
set -euo pipefail
screen=$1 size=$2 out=$(realpath -m "$3")
shift 3
cd "$(dirname "$0")/.."
xvfb-run -a -s "-screen 0 ${size}x24" "${GODOT:-godot}" --path . --rendering-method gl_compatibility \
  --audio-driver Dummy --resolution "$size" --position 0,0 -- "--shot=$screen" "--out=$out" "$@"
