#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
node edit.cjs preview
node edit.cjs | ffmpeg -v warning -y -f rawvideo -pixel_format rgba -s 1080x1920 -framerate 30 -i pipe:0 -i mix.wav \
  -map 0:v -map 1:a -vf 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p' -colorspace bt709 -color_trc bt709 -color_primaries bt709 \
  -c:v libx264 -preset fast -threads 5 -crf 17.5 -g 60 -c:a aac -b:a 192k -ar 48000 -movflags +faststart HappyMeal_ko-KR_v8.mp4
