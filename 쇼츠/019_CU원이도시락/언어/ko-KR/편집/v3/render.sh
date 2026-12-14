#!/bin/bash
set -euo pipefail
node render.cjs | ffmpeg -v error -y -f rawvideo -pixel_format rgba -video_size 1080x1920 -framerate 30 -i - -i mix.m4a -map 0:v -map 1:a -c:v libx264 -crf 16 -preset veryfast -threads 5 -pix_fmt yuv420p -c:a copy -movflags +faststart CU_Woni_ko-KR_v3.mp4
