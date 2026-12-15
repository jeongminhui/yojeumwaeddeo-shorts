#!/usr/bin/env bash
# Run from the v2 editing directory. Temporary inputs and frames stay in a new directory.
set -euo pipefail
cd "$(dirname "$0")"
work=$(mktemp -d)
printf 'Output directory %s\n' "$work"
cp build.py overlay.html render.py record_mix.sh timeline.json input.sha256 "$work/"
cp ../../내레이션/Cake_Leda_take01.wav "$work/"
mkdir -p "$work/src/mixkit/hd" "$work/font"
cp -R ../../../../렌더소스/src/mixkit/audio "$work/src/mixkit/"
cd "$work"
for w in Black Bold ExtraBold Medium SemiBold
do
  curl -fsSL --retry 2 "https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/public/static/Pretendard-$w.otf" -o "font/$w.otf"
done
for id in 50053 5036 41124
do
  curl -fsSL --retry 2 "https://assets.mixkit.co/videos/$id/$id-1080.mp4" -o "src/mixkit/hd/$id.mp4"
done
sha256sum -c input.sha256
python3 build.py . media
bash record_mix.sh
python3 render.py
python3 build.py . final Cake_ko-KR_v2.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,duration,nb_frames Cake_ko-KR_v2.mp4
