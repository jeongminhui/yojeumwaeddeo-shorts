#!/bin/bash
set -euo pipefail
mkdir -p build font
get_asset() {
  if [ ! -s "$1" ]; then curl -fsSL --retry 2 "$2" -o "$1"; fi
}
get_asset product.jpg https://origin.bgf.co.kr/assets/upload/image/editor/202612080817341361623175.jpg
get_asset intro.jpg https://origin.bgf.co.kr/assets/upload/image/editor/202611020820461481511799.jpg
get_asset 18264.mp4 https://assets.mixkit.co/videos/18264/18264-1080.mp4
for w in Black ExtraBold Bold Medium; do get_asset font/$w.otf "https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/public/static/Pretendard-$w.otf"; done
sha256sum -c input.sha256
ffmpeg -v error -threads 3 -i 18264.mp4 -vf "fps=30,scale=1920:1080,crop=1080:1080" -frames:v 300 -q:v 2 -y build/shot%03d.jpg
