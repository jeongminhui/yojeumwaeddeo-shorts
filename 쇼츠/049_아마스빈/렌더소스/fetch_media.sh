#!/usr/bin/env bash
# 049 v2(대본 v2 · 8컷) 자료를 다시 받고 SHA-256을 대조한다(원본은 커밋하지 않음). 렌더소스 폴더에서 실행. 출처·이용 조건은 ../라이선스_출처.md
set -euo pipefail
mkdir -p src/img src/mixkit/hd src/mixkit/audio src/voice
get(){ [ -s "$1" ] || curl -fsSL -A 'research-client/1.0' -o "$1" "$2"; }
# 영상은 build.py가 읽는 src/mixkit/hd(Mixkit은 m번호, 나머지는 Pexels), 사진은 src/img에 둔다
P=https://videos.pexels.com/video-files
get src/mixkit/hd/35828801.mp4 $P/35828801/15192340_1440_2560_30fps.mp4
get src/mixkit/hd/41337982.mp4 $P/41337982/17721110_1080_1920_30fps.mp4
get src/mixkit/hd/37641753.mp4 $P/37641753/15955468_1920_1080_30fps.mp4
get src/mixkit/hd/m51124.mp4 https://assets.mixkit.co/videos/51124/51124-1080.mp4
for i in 6412836 12666754; do get src/img/$i.jpg https://images.pexels.com/photos/$i/pexels-photo-$i.jpeg; done
sha256sum -c <<'SUM'
3478d433dcb9925e77204ab68fe214f47b05fb223cd72c392f5b84596594767e  src/mixkit/hd/37641753.mp4
8a554eba58db29aa11120af5097d89a2891e110f6ea5edd6b5a17e3048b2f661  src/mixkit/hd/35828801.mp4
731825e168113429289ce31608abe73fc4331426c0fea17f46936919a416d854  src/mixkit/hd/41337982.mp4
084cf7ea691d98fd91c401cc2cdac39456e959f5a997f8268dab35f2e174e8ce  src/mixkit/hd/m51124.mp4
d4888ba5ac4cb5d88869f95387924dceae5e8ce121fb4d436b39065a8d0e2fc2  src/img/6412836.jpg
fe98de13509c5ad2e1e627fe8148d5888b3b21e73bda9bce4e1243e0ebd09b4c  src/img/12666754.jpg
SUM
# 03a: 전부 뒷모습인 3.05초 한 장면만 쓴다
ffmpeg -v error -y -ss 3.05 -i src/mixkit/hd/41337982.mp4 -frames:v 1 src/img/41337982_f3.05.png
# 글꼴 Pretendard(SIL OFL 1.1). npm이 함께 까는 로컬 Playwright는 지우고 전역 설치본을 쓴다(브라우저 버전 충돌 방지)
[ -d node_modules/pretendard ] || { npm i pretendard@1.3.9 --no-save --no-package-lock; rm -rf node_modules/playwright node_modules/playwright-core; }
# 4B 음악·효과음(커밋하지 않음). 4A 스틸에는 필요 없다: AUDIO=1 bash fetch_media.sh
if [ "${AUDIO:-0}" = 1 ]; then
  get src/mixkit/audio/m529.mp3 https://assets.mixkit.co/music/529/529.mp3
  for s in 1989 1993 2354 2568; do get src/mixkit/audio/s$s.mp3 https://assets.mixkit.co/active_storage/sfx/$s/$s-preview.mp3; done
fi
# 음성(Leda v2 원음 21.34초. 쉼 편집은 build.py가 timeline.json의 trims로 한다): gh run download 51935582338 -R jeongminhui/leda-voice-automation → src/voice/049_amasvin_leda_v2.wav
# SHA-256 743799d46038e1292be586e9bf288a3e7894848a688d016c271541830ae6536b
# 4A 재현: python3 make_timeline.py && python3 build.py . plates && node still.js build/plates ../이미지/4A_스틸 build/layers && node contact.js ../이미지 && node hold_check.js
