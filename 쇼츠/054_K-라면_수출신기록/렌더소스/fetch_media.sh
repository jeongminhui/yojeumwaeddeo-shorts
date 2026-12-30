#!/usr/bin/env bash
# 054 K-라면_수출신기록 자료를 다시 받고 SHA-256을 대조한다(원본은 커밋하지 않음). 렌더소스 폴더에서 실행. 출처·이용 조건은 ../라이선스_출처.md
set -euo pipefail
mkdir -p src/img src/mixkit/hd src/mixkit/audio src/voice
get(){ [ -s "$1" ] || curl -fsSL -A 'research-client/1.0' -o "$1" "$2"; }
# 영상은 build.py가 읽는 src/mixkit/hd(Pexels 번호), 표지 사진은 src/img에 둔다
P=https://videos.pexels.com/video-files
get src/mixkit/hd/12837556.mp4 $P/12837556/12837556-uhd_2160_3840_25fps.mp4
get src/mixkit/hd/33914594.mp4 $P/33914594/14392427_2160_3840_30fps.mp4
get src/mixkit/hd/38052460.mp4 $P/38052460/16152481_1080_1920_30fps.mp4
get src/mixkit/hd/4518676.mp4 $P/4518676/4518676-hd_1920_1080_25fps.mp4
get src/mixkit/hd/6170316.mp4 $P/6170316/6170316-uhd_2160_3840_25fps.mp4
get src/mixkit/hd/32312826.mp4 $P/32312826/13781051_1920_1080_30fps.mp4
get src/img/40000086.jpg 'https://images.pexels.com/photos/40000086/pexels-photo-40000086.jpeg?auto=compress&cs=tinysrgb&w=1600'
sha256sum -c <<'SUM'
f3760017b213f309779a5394182b36be1efe59969be8921bb3642bc4896f73ee  src/mixkit/hd/12837556.mp4
713cf1bb0f5f92fa03e5ba77268726e37fb11f54714c1dab1b5b603b8557a340  src/mixkit/hd/33914594.mp4
c727528701f29fd10e947936b1a8306356f3fcb0102c465905f21a7da13e6f63  src/mixkit/hd/38052460.mp4
333d5be3a570f7a4c4dc06547d9ae4e179cd323c5704e5c1c4b7be4075e77978  src/mixkit/hd/4518676.mp4
b4cdf444cf51f21bfc1f909680be238129730301c28b69fd648c2deb7e4a6ca8  src/mixkit/hd/6170316.mp4
8a403c7873e2b154e9d881aac7082024c472e8b17d99fdeb43f7b8fd2dcd6437  src/mixkit/hd/32312826.mp4
c6d1aa2506e1b8bd323414548313e8db7492f9857ef0988aaffad02f8ead5b14  src/img/40000086.jpg
SUM
# 글꼴 Pretendard(SIL OFL 1.1). npm이 함께 까는 로컬 Playwright는 지우고 전역 설치본을 쓴다(브라우저 버전 충돌 방지)
[ -d node_modules/pretendard ] || { npm i pretendard@1.3.9 --no-save --no-package-lock; rm -rf node_modules/playwright node_modules/playwright-core; }
# 4B 음악·효과음(커밋하지 않음). 4A 스틸에는 필요 없다: AUDIO=1 bash fetch_media.sh  (4B 확정: m852.mp3 + s1989·s1993·s2354·s2568 4종 16회)
if [ "${AUDIO:-0}" = 1 ]; then
  get src/mixkit/audio/m852.mp3 https://assets.mixkit.co/music/852/852.mp3
  for s in 1989 1993 2354 2568; do get src/mixkit/audio/s$s.mp3 https://assets.mixkit.co/active_storage/sfx/$s/$s-preview.mp3; done
fi
# 음성(Leda 정규화본 29.440초 · 쉼 편집 없음 · trims []): /workspace/downloads/054_kramen_leda.wav → src/voice/054_kramen_leda.wav
# SHA-256 3252feea39f1640cb08e5080f3692d95421adf161915500df674814d85acd060
# 4A 재현: python3 make_timeline.py && python3 build.py . plates && node still.js build/plates ../이미지/4A_스틸 build/layers && node cover.js ../이미지/054_live-action_cover_v1.png && node contact.js ../이미지 && node hold_check.js
# 4B 재현(2026-12-30 실행: build.py amix duration=longest — duration=first는 mix가 29.362초로 0.071초 짧아 목소리 꼬리가 잘림. 최종 −14.0 LUFS · −4.4 dBTP · 오디오 29.433초): AUDIO=1 bash fetch_media.sh && python3 make_timeline.py && python3 build.py . voice && python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final build/054_kramen_exports_final_v1.mp4 && node hold_check.js && node sheet_4b.js build/054_kramen_exports_final_v1.mp4 ../이미지/4B_검수시트.png && node sheet_4b.js build/054_kramen_exports_final_v1.mp4 ../이미지/4B_프레임샘플시트.png --samples
# 4B 음악·효과음 SHA-256(2026-12-30 다운로드 대조 · 053 4B 기록과 일치): m852 fef223df741e918b1f5e77c131fe8dd277b076e097e675e5bb9f88b8efc728f3 · s1989 7cd5f58d6a98d8cbd68a765b4b037d86aa63ac4aaff8d476bde651e14eb44eb5 · s1993 17c875a7bd16c05cba029fa4967c2eba4b1974c8ef85c75f0169ec427c053d04 · s2354 58ecb2df40864551fd8aa7f770c13646187854df7fe4ca74497997b24f7669cd · s2568 1b41ec99c2791eb1d292e0f1b09355a3cf0c184db42458d34cd041e249951e4b
# 이 샌드박스에서 Playwright 실행에 필요했던 환경: PATH=/workspace/.tooling/node-v22.11.0-linux-x64/bin:$PATH · PLAYWRIGHT_BROWSERS_PATH=/workspace/.cache/ms-playwright · LD_LIBRARY_PATH=/workspace/.tooling/apt2/root/usr/lib/x86_64-linux-gnu:/workspace/.tooling/sysroot/usr/lib/x86_64-linux-gnu · TMPDIR=/workspace/.cache/pwtmp · NODE_PATH=$PWD/node_modules
