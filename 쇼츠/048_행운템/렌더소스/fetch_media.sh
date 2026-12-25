#!/usr/bin/env bash
# 048 4A 스틸 자료를 다시 받고 SHA-256을 대조한다(원본은 커밋하지 않음). 렌더소스 폴더에서 실행. 출처·이용 조건은 ../라이선스_출처.md
set -euo pipefail
mkdir -p src/img src/mixkit/hd src/mixkit/audio src/voice
get(){ [ -s "$1" ] || curl -fsSL -A 'research-client/1.0' -o "$1" "$2"; }
# 이번 편 실사는 모두 Pexels다. 영상은 build.py가 읽는 src/mixkit/hd, 사진은 src/img에 둔다
P=https://videos.pexels.com/video-files
for i in 1795797:30 4378032:25 6573522:30 5964115:25; do get src/mixkit/hd/${i%:*}.mp4 $P/${i%:*}/${i%:*}-hd_1920_1080_${i#*:}fps.mp4; done
for i in 6057129 16043337 705310 6573247; do get src/img/$i.jpg https://images.pexels.com/photos/$i/pexels-photo-$i.jpeg; done
sha256sum -c <<'SUM'
28d714dcd80725866620a8e48d79d01b23100ef9394acd834fc1bec70365279a  src/mixkit/hd/5964115.mp4
5fdbe8ec2581275fddc4944a8bd822b47bc66f28f6d8bc6689d2057c08d4b02c  src/mixkit/hd/1795797.mp4
efa9b15ea02a7c18a224fea2881d3eab0465ea59b86ddd8e52dbdbf6036ae2b7  src/mixkit/hd/4378032.mp4
ea3a557915d26c4346b8294d01e56134e78dd3e52c5dc5b53221690fcacbb8d5  src/mixkit/hd/6573522.mp4
cf5f93b0d68cd8d7d3f11e5caf148a4dbb1fc111ac4a339e206639a7197de5ba  src/img/6057129.jpg
9c6b475c7270bb482e8b703759a04daa4cb7c21e12430d6f84f51baced9c84f1  src/img/16043337.jpg
47bc673c81c9f979c7316dc7357db1f6b5b61080783ee7507b173b2f6d0fdbb8  src/img/705310.jpg
e3c79b6c0c27e3da4138385904d4a95882bf580506e73cddc672e1ce48fef4ef  src/img/6573247.jpg
SUM
# 표지 배경: 6573247(본편에는 쓰지 않는 사진)
ffmpeg -v error -y -i src/img/6573247.jpg -vf "crop=3000:3472:1420:416,scale=1080:1250:flags=lanczos" -q:v 2 src/img/cover_ball.jpg
# 글꼴 Pretendard(SIL OFL 1.1). npm이 함께 까는 로컬 Playwright는 지우고 전역 설치본을 쓴다(브라우저 버전 충돌 방지)
[ -d node_modules/pretendard ] || { npm i pretendard@1.3.9 --no-save --no-package-lock; rm -rf node_modules/playwright node_modules/playwright-core; }
# 4B 음악·효과음(커밋하지 않음). 4A 스틸에는 필요 없다: AUDIO=1 bash fetch_media.sh
if [ "${AUDIO:-0}" = 1 ]; then
  for m in 852 595 443 983; do get src/mixkit/audio/m$m.mp3 https://assets.mixkit.co/music/$m/$m.mp3; done
  for s in 1989 1993 2354 2568; do get src/mixkit/audio/s$s.mp3 https://assets.mixkit.co/active_storage/sfx/$s/$s-preview.mp3; done
fi
# v3 새 04a 컷은 외부 자료 없이 overlay.html의 SVG로만 그렸다(추가로 받을 파일 없음)
# 음성(v3 원음 30.85초): gh run download 51822104382 -R jeongminhui/leda-voice-automation → src/voice/048_lucky_charm_leda_v3.wav
# SHA-256 5e1cbfd7db90619480b0466fe175289e841f1853b1823616e96aba9c33240760 · 쉼 편집은 make_timeline.py의 TRIMS를 build.py가 적용한다
# 4A 재현: python3 make_timeline.py && python3 build.py . plates && node still.js build/plates ../이미지/4A_스틸 build/layers && node cover.js ../이미지/048_live-action_cover_v1.png && node contact.js ../이미지 && node hold_check.js
