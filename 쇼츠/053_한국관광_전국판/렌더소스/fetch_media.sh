#!/usr/bin/env bash
# 053 한국관광_전국판 자료를 다시 받고 SHA-256을 대조한다(원본은 커밋하지 않음). 렌더소스 폴더에서 실행. 출처·이용 조건은 ../라이선스_출처.md
set -euo pipefail
mkdir -p src/img src/mixkit/hd src/mixkit/audio src/voice
get(){ [ -s "$1" ] || curl -fsSL -A 'research-client/1.0' -o "$1" "$2"; }
# 영상은 build.py가 읽는 src/mixkit/hd(Pexels 번호), 표지 사진은 src/img에 둔다
P=https://videos.pexels.com/video-files
get src/mixkit/hd/30641139.mp4 $P/30641139/13114557_2160_3840_60fps.mp4
get src/mixkit/hd/36603607.mp4 $P/36603607/15519666_1080_1920_30fps.mp4
get src/mixkit/hd/35843625.mp4 $P/35843625/15199057_2160_3840_60fps.mp4
get src/mixkit/hd/37419711.mp4 $P/37419711/15848196_2160_3840_60fps.mp4
get src/mixkit/hd/36947447.mp4 $P/36947447/15652355_2160_3840_30fps.mp4
get src/img/32211619.jpg 'https://images.pexels.com/photos/32211619/pexels-photo-32211619.jpeg?auto=compress&cs=tinysrgb&w=1600'
sha256sum -c <<'SUM'
5b4919924c5bd37a42bcf21d3613fcec71e6db2908d54b6960f6bb6a40814355  src/mixkit/hd/30641139.mp4
60658dec84035cd138961dcc2875ddba9970bc32ec8a30b8d363c2caf94a012a  src/mixkit/hd/36603607.mp4
1ac789247c7c9802ddfe7412e5a88ba4eb3f12936c5ce8defb8540e80a366704  src/mixkit/hd/35843625.mp4
544920fec637e835b0f71147016a716b5ef26bdf10b1c0818c2ea919730b362b  src/mixkit/hd/37419711.mp4
2f707f0fbeac7a1d0bb214b813cd3ef7beff31238ee513d6478fac4048b31a52  src/mixkit/hd/36947447.mp4
894ddf8475860001d62fe5f14f581b27e711b55bcfd3db575b4da721c1eba4fc  src/img/32211619.jpg
SUM
# 글꼴 Pretendard(SIL OFL 1.1). npm이 함께 까는 로컬 Playwright는 지우고 전역 설치본을 쓴다(브라우저 버전 충돌 방지)
[ -d node_modules/pretendard ] || { npm i pretendard@1.3.9 --no-save --no-package-lock; rm -rf node_modules/playwright node_modules/playwright-core; }
# 4B 음악·효과음(커밋하지 않음). 4A 스틸에는 필요 없다: AUDIO=1 bash fetch_media.sh  (4A 타임라인 계획: m852.mp3 + s1989·s1993·s2354·s2568 4종 16회)
if [ "${AUDIO:-0}" = 1 ]; then
  get src/mixkit/audio/m852.mp3 https://assets.mixkit.co/music/852/852.mp3
  for s in 1989 1993 2354 2568; do get src/mixkit/audio/s$s.mp3 https://assets.mixkit.co/active_storage/sfx/$s/$s-preview.mp3; done
fi
# 음성(Leda 정규화본 22.960초 · 쉼 편집 없음 · trims []): /workspace/downloads/053_leda_voice.wav → src/voice/053_leda_voice.wav
# SHA-256 012c9e74ea31d9a00582b65e09c9410082bfca2fd87b3762b94273767fae6dec
# 4A 재현: python3 make_timeline.py && python3 build.py . plates && node still.js build/plates ../이미지/4A_스틸 build/layers && node cover.js ../이미지/053_live-action_cover_v1.png && node contact.js ../이미지 && node hold_check.js
# 4B 재현: AUDIO=1 bash fetch_media.sh && python3 make_timeline.py && python3 build.py . voice && python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final build/053_korea_tourism_final_v1.mp4 && node hold_check.js && node sheet_4b.js build/053_korea_tourism_final_v1.mp4 ../이미지/4B_검수시트.png && node sheet_4b.js build/053_korea_tourism_final_v1.mp4 ../이미지/4B_프레임샘플시트.png --samples  (053 4B 2026-12-29 실행: build.py 리미터 상한 0.60 — 0.77은 AAC 뒤 17.3초 트루피크 −0.5 dBTP여서 0.60으로 낮춤. 최종 −14.0 LUFS · −2.4 dBTP)
# 4B 음악·효과음 SHA-256: m852 fef223df741e918b1f5e77c131fe8dd277b076e097e675e5bb9f88b8efc728f3 · s1989 7cd5f58d6a98d8cbd68a765b4b037d86aa63ac4aaff8d476bde651e14eb44eb5 · s1993 17c875a7bd16c05cba029fa4967c2eba4b1974c8ef85c75f0169ec427c053d04 · s2354 58ecb2df40864551fd8aa7f770c13646187854df7fe4ca74497997b24f7669cd · s2568 1b41ec99c2791eb1d292e0f1b09355a3cf0c184db42458d34cd041e249951e4b
# 이 샌드박스에서 Playwright 실행에 필요했던 환경: PATH=/workspace/.tooling/node-v22.11.0-linux-x64/bin:$PATH · PLAYWRIGHT_BROWSERS_PATH=/workspace/.cache/ms-playwright · LD_LIBRARY_PATH=/workspace/.tooling/apt2/root/usr/lib/x86_64-linux-gnu:/workspace/.tooling/sysroot/usr/lib/x86_64-linux-gnu · TMPDIR=/workspace/.cache/pwtmp
