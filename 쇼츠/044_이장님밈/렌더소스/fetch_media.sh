#!/usr/bin/env bash
# 044 스틸 자료를 다시 받고 SHA-256을 대조한다(원본은 커밋하지 않음). 렌더소스 폴더에서 실행. 출처·이용 조건은 ../라이선스_출처.md
# 위키미디어·Mixkit이 429를 내면 반복 호출하지 말고 브라우저로 파일 페이지에서 직접 받아 같은 이름으로 둔다.
set -euo pipefail
mkdir -p src/img src/mixkit/hd src/mixkit/audio src/voice
get(){ [ -s "$1" ] || curl -fsSL -A 'research-client/1.0' -o "$1" "$2"; }
get src/img/wm_ulsan_raw.jpg 'https://upload.wikimedia.org/wikipedia/commons/thumb/e/eb/Hyundai_Heavy_Industries_Ulsan_Shipyard_from_Jujeon_Beacon_Mound_-_2023-07-24.jpg/1280px-Hyundai_Heavy_Industries_Ulsan_Shipyard_from_Jujeon_Beacon_Mound_-_2023-07-24.jpg'
for i in 3874 51295 44069 43257; do get src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-1080.mp4; done
sha256sum -c <<'SUM'
c7da41a7304a57b3942e3a40d6c175897e63a0c6162311470b80e26ad21eaec7  src/img/wm_ulsan_raw.jpg
c20c0fc72f457999793c1ff377b189f513026887e422531a0757df49e0cb2c58  src/mixkit/hd/3874.mp4
2fa88961d137cb9a33ecb1728ffd24241d96959b06ccec07cef18a789b5bf63d  src/mixkit/hd/51295.mp4
65ed2fb3f757cf036482c27f07830d53bdde4c4a70bb4ddbb85b9af6ecdd107b  src/mixkit/hd/44069.mp4
ba1ebc209de7d832ee190d0135bb9a3c1edba4f42f6cfd2ae8d0c6a798fca2b5  src/mixkit/hd/43257.mp4
SUM
python3 prep_photo.py
# 4B 음악·효과음(Mixkit License, 커밋하지 않음)
get src/mixkit/audio/m983.mp3 https://assets.mixkit.co/music/983/983.mp3
for s in 166 1989 1993 2354 2568; do get src/mixkit/audio/s$s.mp3 https://assets.mixkit.co/active_storage/sfx/$s/$s-preview.mp3; done
# 음성: gh run download 51216745848 -R jeongminhui/leda-voice-automation -n leda → src/voice/044_ijangnim_meme_leda_v2.wav
# SHA-256 9f078d7251e1e1e615c20d5cccd2a96c5d2dad6ad23ba1d0986e56726a102e16
# 4A 재현: python3 make_timeline.py && python3 build.py . plates && node still.js build/plates build/stills build/layers && node cover.js ../이미지/044_live-action_cover_v1.png && node contact.js ../이미지
