# 렌더 소스 — 006 다이소 퍼 가방

005와 같은 엔진(build.py·render.js). 이번 편은 영상 클립 대신 **사용자가 보낸 정지 이미지 5장**을 쓰므로 이미지를 overlay.html 안에서 그린다.

- `timeline.json`의 `media[].type = "image"`: build.py는 빈 배경만 만들고, overlay.html이 `src/img/<img>`를 미디어 창(1080×960)에 그린다
  - `y: [시작, 끝]` 미디어 창 위쪽에 오는 원본 이미지 y좌표(px, 941×1672 기준) — 컷 동안 천천히 이동
  - `zoom: [시작, 끝]` 확대 (1 = 가로 꽉 채움), `cx` 가로 위치
- 장식: `tag0`(몇만 원? 가격표), `price`(퍼 크로스백 이름표 + 3,000원 도장, `stampAt`), `chips`(숄더·토트·핸드백 5,000원, `chipAt`·`eachAt`), `sum`(4종 영수증, `rowAt`·`totalAt`), `ab`(설명란 안내 + A/B 카드, `noteAt`·`aAt`·`bAt`)
- 내레이션 없음. 녹음이 생기면 `src/voice/`에 넣고 timeline.json에 `"voice": {"file": ..., "gainDb": 3}`, `music.duck: true`를 더한 뒤 자막·장식 시점을 녹음에 맞춘다

## 다시 렌더하기
```bash
npm install
python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/다이소퍼가방_쇼츠_v1.mp4
```
