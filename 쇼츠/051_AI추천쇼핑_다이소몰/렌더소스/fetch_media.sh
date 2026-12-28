#!/usr/bin/env bash
# 051 AI추천쇼핑_다이소몰 자료를 다시 받고 SHA-256을 대조한다(원본은 커밋하지 않음). 렌더소스 폴더에서 실행. 출처·이용 조건은 ../라이선스_출처.md
set -euo pipefail
mkdir -p src/img src/mixkit/hd src/mixkit/audio src/voice
get(){ [ -s "$1" ] || curl -fsSL -A 'research-client/1.0' -o "$1" "$2"; }
# 영상은 build.py가 읽는 src/mixkit/hd(Pexels 번호), 표지 사진은 src/img에 둔다
P=https://videos.pexels.com/video-files
get src/mixkit/hd/6898100.mp4 $P/6898100/6898100-hd_1080_1920_25fps.mp4
get src/mixkit/hd/7647812.mp4 $P/7647812/7647812-hd_1920_1080_30fps.mp4
get src/mixkit/hd/7316102.mp4 $P/7316102/7316102-uhd_2160_3840_25fps.mp4
get src/mixkit/hd/7560581.mp4 $P/7560581/7560581-uhd_3840_2160_25fps.mp4
get src/mixkit/hd/40047465.mp4 $P/40047465/17094905_2160_3840_24fps.mp4
get src/mixkit/hd/35071672.mp4 $P/35071672/14856340_3840_2160_30fps.mp4
get src/img/5556311.jpg 'https://images.pexels.com/photos/5556311/pexels-photo-5556311.jpeg?auto=compress&cs=tinysrgb&w=2400'
sha256sum -c <<'SUM'
be45628106d0c55c02680e01a020a3b61e03a483838b3b7b14656a612a75ccd6  src/mixkit/hd/6898100.mp4
1e661e99cc804ffff69cda40462b4e3e43ed1701ee7425ef1d6bca45d7cbfe17  src/mixkit/hd/7647812.mp4
4073133fd20ed952ed9a46c6400f471cfb4ebdcb81d0ed8f2f574c16ce855417  src/mixkit/hd/7316102.mp4
0ad42c0f60ead0f8e372db945c7bde3a4bb417ffe99c31c098418a02e795c9a2  src/mixkit/hd/7560581.mp4
4b76a507a62a22cf24430c61f0d4c9f7f4aea67e22058195ec60461998c5735b  src/mixkit/hd/40047465.mp4
f72368ee0aa181856e22ee6bfb881ede79259f85005523d05bb217a633cc2d04  src/mixkit/hd/35071672.mp4
3b5bb7abb57b03d43514f3ef3937ceef1d27d5818baa8efcc0ef23136699ef1d  src/img/5556311.jpg
SUM
# 글꼴 Pretendard(SIL OFL 1.1). npm이 함께 까는 로컬 Playwright는 지우고 전역 설치본을 쓴다(브라우저 버전 충돌 방지)
[ -d node_modules/pretendard ] || { npm i pretendard@1.3.9 --no-save --no-package-lock; rm -rf node_modules/playwright node_modules/playwright-core; }
# 4B 음악·효과음(커밋하지 않음). 4A 스틸에는 필요 없다: AUDIO=1 bash fetch_media.sh  (4A 타임라인 계획: m852.mp3 + s1989·s1993·s2354·s2568 4종 16회)
if [ "${AUDIO:-0}" = 1 ]; then
  get src/mixkit/audio/m852.mp3 https://assets.mixkit.co/music/852/852.mp3
  for s in 1989 1993 2354 2568; do get src/mixkit/audio/s$s.mp3 https://assets.mixkit.co/active_storage/sfx/$s/$s-preview.mp3; done
fi
# 음성(Leda 원음 30.670초. 쉼 편집은 build.py가 timeline.json의 trims로 한다): /workspace/downloads/051_leda_voice.wav → src/voice/051_leda_voice.wav
# SHA-256 26201d1ec4a8bc4dd1ed02229ec55aec84632b070ac75372115e43e300530c4f
# 4A 재현: python3 make_timeline.py && python3 build.py . plates && node still.js build/plates ../이미지/4A_스틸 build/layers && node cover.js ../이미지/051_live-action_cover_v1.png && node contact.js ../이미지 && node hold_check.js
# 4B 재현: AUDIO=1 bash fetch_media.sh && python3 make_timeline.py && python3 build.py . voice && python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final build/051_ai_shopping_daiso_final_v1.mp4 && node hold_check.js && node sheet_4b.js build/051_ai_shopping_daiso_final_v1.mp4 ../이미지/4B_검수시트.png && node sheet_4b.js build/051_ai_shopping_daiso_final_v1.mp4 ../이미지/4B_프레임샘플시트.png --samples
# 4B 음악·효과음 SHA-256: m852 fef223df741e918b1f5e77c131fe8dd277b076e097e675e5bb9f88b8efc728f3 · s1989 7cd5f58d6a98d8cbd68a765b4b037d86aa63ac4aaff8d476bde651e14eb44eb5 · s1993 17c875a7bd16c05cba029fa4967c2eba4b1974c8ef85c75f0169ec427c053d04 · s2354 58ecb2df40864551fd8aa7f770c13646187854df7fe4ca74497997b24f7669cd · s2568 1b41ec99c2791eb1d292e0f1b09355a3cf0c184db42458d34cd041e249951e4b
# 이 샌드박스에서 Playwright 실행에 필요했던 환경: PATH=/workspace/.tooling/node-v22.11.0-linux-x64/bin:$PATH · PLAYWRIGHT_BROWSERS_PATH=/workspace/.cache/ms-playwright · LD_LIBRARY_PATH=/workspace/.tooling/apt2/root/usr/lib/x86_64-linux-gnu:/workspace/.tooling/sysroot/usr/lib/x86_64-linux-gnu · TMPDIR=/workspace/.cache/pwtmp
