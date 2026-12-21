#!/usr/bin/env bash
# 040 렌더에 필요한 외부 재료를 받는다(저장소에는 커밋하지 않음). 렌더소스 폴더에서 실행.
set -euo pipefail
mkdir -p src/mixkit/hd src/mixkit/audio src/img
for i in 42122 4915; do curl -fsSL -o src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-1080.mp4; done
curl -fsSL -o src/mixkit/audio/m983.mp3 https://assets.mixkit.co/music/983/983.mp3
for s in 3005 2568 1133 166 2354 2364 1464; do curl -fsSL -o src/mixkit/audio/s$s.mp3 https://assets.mixkit.co/active_storage/sfx/$s/$s-preview.mp3; done
echo "사진(src/img)은 라이선스_출처.md의 파일명·SHA-256대로 권리 검토본을 넣는다."
echo "음성(src/voice/leda_take02_raw.wav)은 비공개 보관본에서 받거나 Leda 워크플로로 다시 만든다."
