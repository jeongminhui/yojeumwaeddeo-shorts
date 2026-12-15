#!/usr/bin/env bash
set -euo pipefail
# Omit the repeated "순금 명함에 무드등까지" between the sales update and the closing comparison.
ffmpeg -v error -y -i Cake_Leda_take01.wav -filter_complex \
"[0:a]asplit=2[a][b];[a]atrim=end=27.07,afade=t=out:st=27.03:d=0.04,asetpts=PTS-STARTPTS[a0];[b]atrim=start=29.72,asetpts=PTS-STARTPTS,afade=t=in:d=0.025[b0];[a0][b0]concat=n=2:v=0:a=1,highpass=f=65,atempo=1.10,adelay=90:all=1,apad=whole_dur=29.5,atrim=end=29.5[voice]" \
-map '[voice]' -ar 24000 -c:a pcm_s16le Cake_ko-KR_v2_voice.wav
python3 build.py . audio
