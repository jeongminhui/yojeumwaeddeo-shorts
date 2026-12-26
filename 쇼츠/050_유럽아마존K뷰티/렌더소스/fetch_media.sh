#!/usr/bin/env bash
# 050 유럽아마존K뷰티 자료를 다시 받고 SHA-256을 대조한다(원본은 커밋하지 않음). 렌더소스 폴더에서 실행. 출처·이용 조건은 ../라이선스_출처.md
set -euo pipefail
mkdir -p src/img src/mixkit/hd src/mixkit/audio src/voice
get(){ [ -s "$1" ] || curl -fsSL -A 'research-client/1.0' -o "$1" "$2"; }
# 영상은 build.py가 읽는 src/mixkit/hd(Mixkit은 m번호, 나머지는 Pexels), 표지 사진은 src/img에 둔다
P=https://videos.pexels.com/video-files
get src/mixkit/hd/m4348.mp4 https://assets.mixkit.co/videos/4348/4348-1080.mp4
get src/mixkit/hd/7316385.mp4 $P/7316385/7316385-uhd_1440_2560_25fps.mp4
get src/mixkit/hd/6595373.mp4 $P/6595373/6595373-uhd_2560_1440_24fps.mp4
get src/mixkit/hd/7305326.mp4 $P/7305326/7305326-uhd_2732_1440_25fps.mp4
get src/mixkit/hd/40383470.mp4 $P/40383470/17254354_2560_1440_30fps.mp4
get src/img/18350885.jpg https://images.pexels.com/photos/18350885/pexels-photo-18350885.jpeg
sha256sum -c <<'SUM'
1ac50de063564485203cfd5488d682b933cf2dae9c624903c7dd8ae3b1f55a18  src/mixkit/hd/m4348.mp4
235d3d80b84a0ff882a02f2797239e0ffb8ed302084d04db8413898a26745930  src/mixkit/hd/7316385.mp4
14b8802ef06d5fdb093925104eedee87153e80ae93b90e5331273ec2871ef1e3  src/mixkit/hd/6595373.mp4
d4054af124a1e9138f2038b6784461e7fc465f5b9ccadadfb9199447b6661e01  src/mixkit/hd/7305326.mp4
0eed0b8a54d7746f3cc670d8421e999db309d05d23e2721f69bcc72f7d0d0cfc  src/mixkit/hd/40383470.mp4
d6cd60b47a68980413acb328fcb82120cabb417fac96e237355a0b78508d7e9b  src/img/18350885.jpg
SUM
# 글꼴 Pretendard(SIL OFL 1.1). npm이 함께 까는 로컬 Playwright는 지우고 전역 설치본을 쓴다(브라우저 버전 충돌 방지)
[ -d node_modules/pretendard ] || { npm i pretendard@1.3.9 --no-save --no-package-lock; rm -rf node_modules/playwright node_modules/playwright-core; }
# 4B 음악·효과음(커밋하지 않음). 4A 스틸에는 필요 없다: AUDIO=1 bash fetch_media.sh
if [ "${AUDIO:-0}" = 1 ]; then
  get src/mixkit/audio/m852.mp3 https://assets.mixkit.co/music/852/852.mp3
  for s in 1989 1993 2354 2568; do get src/mixkit/audio/s$s.mp3 https://assets.mixkit.co/active_storage/sfx/$s/$s-preview.mp3; done
fi
# 음성(Leda 원음 21.45초. 쉼 편집은 build.py가 timeline.json의 trims로 한다): gh run download 51974965188 -R jeongminhui/leda-voice-automation → src/voice/050_europe_amazon_kbeauty_leda.wav
# SHA-256 a6f4ec5f9cb46519b2e9e213269a56729de50e27aba76cdb4fd48e0a0722736b
# 4A 재현: python3 make_timeline.py && python3 build.py . plates && node still.js build/plates ../이미지/4A_스틸 build/layers && node cover.js ../이미지/050_live-action_cover_v1.png && node contact.js ../이미지 && node hold_check.js
