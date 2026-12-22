#!/usr/bin/env bash
# 041 스틸에 쓰는 Pexels 소재를 받는다(저장소에는 커밋하지 않음). 렌더소스 폴더에서 실행.
set -euo pipefail
mkdir -p src/mixkit/hd src/mixkit/audio src/img
for v in 3761570:25 4820379:30 8810536:24; do i=${v%%:*}
  curl -fsSL -o src/mixkit/hd/$i.mp4 "https://videos.pexels.com/video-files/$i/$i-hd_1920_1080_${v#*:}fps.mp4"; done
for i in 2290243 983831 4073274 216340 5701204 5538011 6954216; do
  curl -fsSL -o src/img/pexels_$i.jpg "https://images.pexels.com/photos/$i/pexels-photo-$i.jpeg?auto=compress&cs=tinysrgb&w=2400"; done
curl -fsSL -o src/mixkit/audio/m983.mp3 https://assets.mixkit.co/music/983/983.mp3
for s in 3005 2568 1133 166 2354 2364 1464; do curl -fsSL -o src/mixkit/audio/s$s.mp3 https://assets.mixkit.co/active_storage/sfx/$s/$s-preview.mp3; done
echo "음성 원음은 ../work/041_leda_narration.wav (Leda run 50935505644)"
