#!/bin/bash
set -euo pipefail
mkdir -p assets
case "$1" in
  blender)
    blender -b -t 4 --python-exit-code 1 -P orbit.py -- orbit > blender.log || { tail -50 blender.log; exit 1; }
    ffmpeg -v error -framerate 30 -i orbit/%04d.png -pix_fmt yuv420p -crf 17 assets/orbit.mp4 ;;
  bob)
    echo "996f9bdeb44e56fd7c8532d1deaaa36ef7d880e8b76ab030ef9322ab183e7c4e  bob/dist/bob-linux-x86_64" | sha256sum -c -
    bob/dist/bob-linux-x86_64 render --out coffee.y4m coffee.pipe
    ffmpeg -v error -i coffee.y4m -pix_fmt yuv420p -crf 17 assets/coffee.mp4 ;;
  motion)
    npm install --no-audit --no-fund vite@5 @motion-canvas/{core,2d,ui,vite-plugin}@3.17.2 playwright@1.55.1
    CHROME_BIN="$(which google-chrome)" node capture.mjs
    ffmpeg -v error -framerate 30 -i signal/%04d.png -pix_fmt yuv420p -crf 17 assets/signal.mp4 ;;
  hyperframes)
    npm install --no-audit --no-fund gsap@3.13.0 hyperframes
    cp node_modules/gsap/dist/gsap.min.js aurora/
    (cd aurora && ../node_modules/.bin/hyperframes render --output ../assets/aurora.mp4) ;;
  *) exit 2 ;;
esac
for clip in assets/*.mp4; do
  frames=$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$clip")
  test "$frames" -ge 60
  ffmpeg -v error -i "$clip" -vf fps=3 -f framemd5 - > frames.md5
  test "$(grep -v '^#' frames.md5 | cut -d, -f6 | sort -u | wc -l)" -ge 3
done
