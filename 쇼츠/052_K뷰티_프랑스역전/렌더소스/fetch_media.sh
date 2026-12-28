#!/usr/bin/env bash
# 052 K뷰티_프랑스역전 자료를 다시 받고 SHA-256을 대조한다(원본은 커밋하지 않음). 렌더소스 폴더에서 실행. 출처·이용 조건은 ../라이선스_출처.md
set -euo pipefail
mkdir -p src/img src/mixkit/hd src/mixkit/audio src/voice
get(){ [ -s "$1" ] || curl -fsSL -A 'research-client/1.0' -o "$1" "$2"; }
# 영상은 build.py가 읽는 src/mixkit/hd(Pexels 번호), 표지 사진은 src/img에 둔다
P=https://videos.pexels.com/video-files
get src/mixkit/hd/27948821.mp4 $P/27948821/12270216_2160_3840_30fps.mp4
get src/mixkit/hd/7317019.mp4 $P/7317019/7317019-uhd_2160_3840_25fps.mp4
get src/mixkit/hd/38502397.mp4 $P/38502397/16351704_2160_3840_60fps.mp4
get src/mixkit/hd/6801666.mp4 $P/6801666/6801666-uhd_2160_3840_30fps.mp4
get src/mixkit/hd/34508126.mp4 $P/34508126/14620746_2160_3840_30fps.mp4
get src/img/7005937.jpg 'https://images.pexels.com/photos/7005937/pexels-photo-7005937.jpeg?auto=compress&cs=tinysrgb&w=1600'
sha256sum -c <<'SUM'
e09bef69966eef7d77ebe8d7cd72f558c7499c92f5cfbcebae7b60599730904e  src/mixkit/hd/27948821.mp4
e68feede68ad1c3d5360eea245a8446f01357b0c5e454a27291e29032688b7c2  src/mixkit/hd/7317019.mp4
b9c7ccfcf39fcff19e02b2c5891d02a6ca6551a13a11cb9aa2fd9302ab473f81  src/mixkit/hd/38502397.mp4
229274388b9154c765467ac81863f5879ff59670901a42ff18f052a8c31ae7f0  src/mixkit/hd/6801666.mp4
6e274e82192e4edbda3bd82e575738bccfd4b145e38f681e64baeaf8f0e03640  src/mixkit/hd/34508126.mp4
8ece815662ea14e8ae2c486c15f00fc72fddb98cc7646e9797039db0625be45f  src/img/7005937.jpg
SUM
# 글꼴 Pretendard(SIL OFL 1.1). npm이 함께 까는 로컬 Playwright는 지우고 전역 설치본을 쓴다(브라우저 버전 충돌 방지)
[ -d node_modules/pretendard ] || { npm i pretendard@1.3.9 --no-save --no-package-lock; rm -rf node_modules/playwright node_modules/playwright-core; }
# 4B 음악·효과음(커밋하지 않음). 4A 스틸에는 필요 없다: AUDIO=1 bash fetch_media.sh  (4A 타임라인 계획: m852.mp3 + s1989·s1993·s2354·s2568 4종 16회)
if [ "${AUDIO:-0}" = 1 ]; then
  get src/mixkit/audio/m852.mp3 https://assets.mixkit.co/music/852/852.mp3
  for s in 1989 1993 2354 2568; do get src/mixkit/audio/s$s.mp3 https://assets.mixkit.co/active_storage/sfx/$s/$s-preview.mp3; done
fi
# 음성(Leda 정규화본 21.760초 · 쉼 편집 없음 · trims []): /workspace/downloads/052_v2_leda_voice.wav → src/voice/052_v2_leda_voice.wav
# SHA-256 d9c0ef9658fc6e7ca4562ebfcfa6a89f6c05a2f3892fc41caa1158e2d655d06c
# 4A 재현: python3 make_timeline.py && python3 build.py . plates && node still.js build/plates ../이미지/4A_스틸 build/layers && node cover.js ../이미지/052_live-action_cover_v1.png && node contact.js ../이미지 && node hold_check.js  (4A 초안 표지 v1 — 현행 표지 v2는 `node cover.js ../이미지/052_live-action_cover_v2.png`)
# 4B 재현: AUDIO=1 bash fetch_media.sh && python3 make_timeline.py && python3 build.py . voice && python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final build/052_kbeauty_france_tie_final_v1.mp4 && node hold_check.js && node sheet_4b.js build/052_kbeauty_france_tie_final_v1.mp4 ../이미지/4B_검수시트.png && node sheet_4b.js build/052_kbeauty_france_tie_final_v1.mp4 ../이미지/4B_프레임샘플시트.png --samples
# 4B 음악·효과음 SHA-256: m852 fef223df741e918b1f5e77c131fe8dd277b076e097e675e5bb9f88b8efc728f3 · s1989 7cd5f58d6a98d8cbd68a765b4b037d86aa63ac4aaff8d476bde651e14eb44eb5 · s1993 17c875a7bd16c05cba029fa4967c2eba4b1974c8ef85c75f0169ec427c053d04 · s2354 58ecb2df40864551fd8aa7f770c13646187854df7fe4ca74497997b24f7669cd · s2568 1b41ec99c2791eb1d292e0f1b09355a3cf0c184db42458d34cd041e249951e4b
# 이 샌드박스에서 Playwright 실행에 필요했던 환경: PATH=/workspace/.tooling/node-v22.11.0-linux-x64/bin:$PATH · PLAYWRIGHT_BROWSERS_PATH=/workspace/.cache/ms-playwright · LD_LIBRARY_PATH=/workspace/.tooling/apt2/root/usr/lib/x86_64-linux-gnu:/workspace/.tooling/sysroot/usr/lib/x86_64-linux-gnu · TMPDIR=/workspace/.cache/pwtmp
