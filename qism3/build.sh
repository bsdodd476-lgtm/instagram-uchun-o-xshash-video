#!/usr/bin/env bash
# Render, mix and mux «Raketa — 3-qism» from qism3/crew.json and qism3/audio.
# Run from the repository root: bash qism3/build.sh   ->  qism3/raketa_3-qism.mp4
set -euo pipefail
cd "$(dirname "$0")/.."
[ -d node_modules/three ] || npm ci --no-audit --no-fund
END=$(python3 -c "import json;d=json.load(open('qism3/crew.json'));print(round(30.8+max(0,d['vo2']['dur']-6.53),3))")
echo "names: $(python3 -c "import json;print(', '.join(json.load(open('qism3/crew.json'))['names']))")  length: $END s"
SCENE=qism3/scene.html node render.js video qism3/video_raw.mp4 0 "$END" > qism3/render.log 2>&1
python3 qism3/mix.py
ffmpeg -y -v error -i qism3/video_raw.mp4 -i qism3/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 128k -ar 48000 \
  -movflags +faststart -shortest qism3/raketa_3-qism.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate -show_entries format=duration,size -of compact qism3/raketa_3-qism.mp4
ffmpeg -nostats -i qism3/mix.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):"
ffmpeg -v error -y -i qism3/raketa_3-qism.mp4 -vf "fps=1/2,scale=216:-1,tile=8x2" -frames:v 1 qism3/sheet.jpg
echo "done: qism3/raketa_3-qism.mp4, contact sheet qism3/sheet.jpg"
