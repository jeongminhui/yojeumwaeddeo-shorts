# 렌더 소스 — 015 닭한마리 칼국수

014 올다약 엔진(build.py·render.js) 그대로, 001·002 방식 그래픽 + 까만 A/B 엔딩.

- `make_timeline.py`: 화면·자막·효과음 시점을 적어 `timeline.json`을 만듦 (`python3 make_timeline.py`)
- `overlay.html`: 헤더(배지 `해외` + 1줄차 하늘색 `서울역 마트 라면 1위` + 2줄차 흰색 `'닭한마리 칼국수'`), `g1` 서울역 마트 8~11월 라면 매출 1위(`rowAt`·`rowStep` 줄 4개, `winAt` 4개월 연속 도장), `g2` 누적 판매량(`aAt` 50만 개 막대, `bAt` 400만 개 막대·숫자 카운트, `xAt` 400만 개 돌파 도장), `g4` 까만 A/B 엔딩(`aAt`·`bAt` 카드, `cmAt` 댓글 문구)
- 패널 내용은 자막과 안 겹치게 패널 안 y 690px 위에만 둔다
- 내레이션 없음. 음악 m983 -3dB, 끝 페이드 0.9초

## 다시 렌더하기
```bash
npm install
mkdir -p src/mixkit/hd && for i in 51255 51257 4390 41350 43041 12158; do curl -L -o src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-1080.mp4; done
python3 make_timeline.py && python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/닭한마리칼국수_쇼츠_v1.mp4
```

## 내레이션을 넣을 때
녹음(m4a)을 주면 숨소리·쉼을 빼고 1.1배속(음 높이 유지)으로 `src/voice/narration_v2.wav`를 만들고, `timeline.json`에 `"voice": {"file": "narration_v2.wav"}`와 음악 `"duck": true`(기본값이 008 v3 기준 약한 덕킹 — `duckThreshold 0.1`, `duckRatio 2`)을 넣은 뒤 녹음 길이에 맞춰 `make_timeline.py`의 자막·화면 시점을 다시 잡아 v2로 뽑는다. 문장 끝은 노이즈 바닥까지 줄어든 뒤 0.15초 여유.
