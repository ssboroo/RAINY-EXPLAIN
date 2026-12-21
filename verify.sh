#!/bin/sh
set -eu
node --check static/app.js
node --check static/arcade.js
node --check static/activities.js
node game.test.mjs
python -m unittest -v
if [ -n "${ESPEAK_BIN:-}" ]; then
    python demo.py
    ffprobe -v error -select_streams a:0 -show_entries stream=codec_name -of csv=p=0 data/demo/lesson.mp4 | grep -x aac
fi
if [ -n "${GA_CLI:-}" ]; then python check_ga.py; fi
