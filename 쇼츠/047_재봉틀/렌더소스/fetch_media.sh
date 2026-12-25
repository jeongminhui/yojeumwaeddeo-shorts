#!/usr/bin/env bash
# 047 4A 스틸 자료를 다시 받고 SHA-256을 대조한다(원본은 커밋하지 않음). 렌더소스 폴더에서 실행. 출처·이용 조건은 ../라이선스_출처.md
# Mixkit이 429를 내면 반복 호출하지 말고 브라우저로 개별 페이지에서 직접 받아 같은 이름으로 둔다.
set -euo pipefail
mkdir -p src/img src/mixkit/hd src/mixkit/audio src/voice
get(){ [ -s "$1" ] || curl -fsSL -A 'research-client/1.0' -o "$1" "$2"; }
for i in 51012 51013; do get src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-1080.mp4; done
# Pexels 클립도 build.py가 읽는 같은 폴더에 둔다
P=https://videos.pexels.com/video-files
get src/mixkit/hd/7776743.mp4 $P/7776743/7776743-hd_2048_1080_25fps.mp4
for i in 8170060 6459999 9225588 6460176; do get src/mixkit/hd/$i.mp4 $P/$i/$i-hd_1920_1080_25fps.mp4; done
sha256sum -c <<'SUM'
f49e49447e241448b65e272482740348756c10ddf0a0c81f4ff50e8cbaa7bbee  src/mixkit/hd/51012.mp4
5dc98bd3744c1f536fd99faa6c410ba7743ad58415040bbff67eaddce90b4a6f  src/mixkit/hd/51013.mp4
b395fe8dbd22eec741bfaba311ab3cb23f9dce5bf451b27a7a67aee774232b91  src/mixkit/hd/7776743.mp4
228147a8d6ac75749ae65e326117ef4f8772c60111c8965221e84ee8b564fbcd  src/mixkit/hd/8170060.mp4
88dfaf34ff82fa09b04885a7a82f17d0e22d8e6870ed992d313af0067ec4fa39  src/mixkit/hd/6459999.mp4
a4fe9f93c34ef267b2116c9a041d87cd1a23745dae1d7f8d7348b6ab04cda474  src/mixkit/hd/9225588.mp4
96c8a59695071bba3c9c9930545a6fdb45e66f9f1e18b7ca1f64cbbcf6fe1652  src/mixkit/hd/6460176.mp4
SUM
# 표지 배경: 51013의 3초 프레임(본편에는 쓰지 않는 클립)
ffmpeg -v error -y -ss 3 -i src/mixkit/hd/51013.mp4 -frames:v 1 -vf "crop=690:735:640:345,scale=1080:1150:flags=lanczos" -q:v 2 src/img/cover_needle.jpg
# 글꼴 Pretendard(SIL OFL 1.1). Playwright는 전역 설치본을 쓴다
[ -d node_modules/pretendard ] || npm i pretendard@1.3.9 --no-save --no-package-lock
# 4B 음악·효과음(커밋하지 않음). 4A 스틸에는 필요 없다: AUDIO=1 bash fetch_media.sh
if [ "${AUDIO:-0}" = 1 ]; then
  for m in 13 839 443 983; do get src/mixkit/audio/m$m.mp3 https://assets.mixkit.co/music/$m/$m.mp3; done
  for s in 166 1989 1993 2354 2568; do get src/mixkit/audio/s$s.mp3 https://assets.mixkit.co/active_storage/sfx/$s/$s-preview.mp3; done
fi
# 음성: gh run download 51801909941 -R jeongminhui/leda-voice-automation → src/voice/047_sewing_leda.wav
# SHA-256 960df6d788f3114db2b9a178db0fdf95a6ce90ee3f459553989c30ca3fa94dba
# 4A 재현: python3 make_timeline.py && python3 build.py . plates && node still.js build/plates ../이미지/4A_스틸 build/layers && node cover.js ../이미지/047_live-action_cover_v1.png && node contact.js ../이미지 && node hold_check.js
