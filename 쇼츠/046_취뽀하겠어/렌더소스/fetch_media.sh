#!/usr/bin/env bash
# 046 4A 스틸 자료를 다시 받고 SHA-256을 대조한다(원본은 커밋하지 않음). 렌더소스 폴더에서 실행. 출처·이용 조건은 ../라이선스_출처.md
# Mixkit이 429를 내면 반복 호출하지 말고 브라우저로 개별 페이지에서 직접 받아 같은 이름으로 둔다.
set -euo pipefail
mkdir -p src/img src/mixkit/hd src/mixkit/audio src/voice
get(){ [ -s "$1" ] || curl -fsSL -A 'research-client/1.0' -o "$1" "$2"; }
for i in 4743 3461 44049 43257 51295 51539 4155; do get src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-1080.mp4; done
sha256sum -c <<'SUM'
1b54a3cba593b0ba5c5e46aaa4a7d311cdccc43c3c0e1df6208906326bfc6b20  src/mixkit/hd/4743.mp4
c25c2a6ed77743e482c629462753174450cc9f01a5a08d90f729be304b4b1bbf  src/mixkit/hd/3461.mp4
edc69a39c07f865bc633ba115ea28e22d4eb09a0f25e46447e9c87c3ab61ea0a  src/mixkit/hd/44049.mp4
ba1ebc209de7d832ee190d0135bb9a3c1edba4f42f6cfd2ae8d0c6a798fca2b5  src/mixkit/hd/43257.mp4
2fa88961d137cb9a33ecb1728ffd24241d96959b06ccec07cef18a789b5bf63d  src/mixkit/hd/51295.mp4
aeb5042dc7a6ec4a01b6f7f1a6d5ba5ea613725b1f9c8a2c351e78b5608eb981  src/mixkit/hd/51539.mp4
1634dd7ad562c3c4c6f09b56de381ad43414d1b08c587b1040ab8c065d1bc417  src/mixkit/hd/4155.mp4
SUM
# 표지 배경: 3461의 10.6초 프레임(영상 01b와 다른 순간)
ffmpeg -v error -y -ss 10.6 -i src/mixkit/hd/3461.mp4 -frames:v 1 -vf "crop=1220:1080:700:0,scale=1080:-2" -q:v 2 src/img/cover_candle.jpg
# 글꼴 Pretendard(SIL OFL 1.1). Playwright는 전역 설치본을 쓴다
[ -d node_modules/pretendard ] || npm i pretendard@1.3.9 --no-save --no-package-lock
# 4B 음악·효과음(커밋하지 않음). 4A에서는 받지 않는다: AUDIO=1 bash fetch_media.sh
if [ "${AUDIO:-0}" = 1 ]; then
  get src/mixkit/audio/m983.mp3 https://assets.mixkit.co/music/983/983.mp3
  for s in 166 1989 1993 2354 2568; do get src/mixkit/audio/s$s.mp3 https://assets.mixkit.co/active_storage/sfx/$s/$s-preview.mp3; done
fi
# 음성: gh run download 51745895593 -R jeongminhui/leda-voice-automation → src/voice/046_chwibbo_leda.wav
# SHA-256 5f33f0033341225bcac7a643fe52648f0367951ef06451b14c0bf7e95dac2658
# 4A 재현: python3 make_timeline.py && python3 build.py . plates && node still.js build/plates ../이미지/4A_스틸 build/layers && node cover.js ../이미지/046_live-action_cover_v1.png && node contact.js ../이미지 && node hold_check.js
