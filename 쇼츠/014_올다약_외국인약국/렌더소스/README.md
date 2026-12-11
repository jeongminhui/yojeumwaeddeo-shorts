# 렌더 소스 — 014 올다약

013 엘니뇨 v2(011 v4) 엔진(build.py·render.js) 그대로, 001·002 방식 그래픽. overlay.html은 해외인스타 001 그래픽(막대·도장)을 한국어로 바꾸고 013 v2의 까만 A/B 엔딩을 붙임.

- `make_timeline.py`: 화면·자막·효과음 시점을 적어 `timeline.json`을 만듦 (`python3 make_timeline.py`)
- `overlay.html`: 헤더(배지 `해외` + 1줄차 하늘색 + 2줄차 흰색), `g1` 10월 역전(`tagAt` 칩 4개, `bAt` 하늘색 막대, `aAt` 회색 막대, `winAt` 역전! 도장), `g2` 약국 2년 새 10배(`aAt`·`bAt` 막대, `xAt` 10배 도장), `g3` 약국 인기 품목 TOP 5(`rowAt`·`rowStep`, `hotAt` 1·2위 강조), `g4` 까만 A/B 엔딩(`aAt`·`bAt` 카드, `cmAt` 댓글 문구)
- 패널 내용은 자막과 안 겹치게 패널 안 y 690px 위에만 둔다
- v2: 본인 녹음. `make_voice.py`가 조각 6개를 잘라(숨소리·긴 쉼·끝 잡음 빼고 조각 사이 0.22초) 1.1배속으로 `src/voice/narration_v2.wav`를 만들고, 조각·자막 나눔 시점을 `src/voice/cuts.json`에 적는다. 2문장은 녹음에서 '사상 첫'(원본 7.00~7.58초)과 '면세점'(8.01~8.55초)을 빼고 '백화점 | 결제액 역전에'를 0.015초 크로스페이드로 이음. `make_timeline.py`는 이 시점으로 컷을 말보다 0.1초 먼저 바꾼다. 음악 m983 -3dB + 약한 덕킹(threshold 0.1, ratio 2), 끝 페이드 0.9초. 잘라 이은 '백' 소리가 묻히지 않게 g1 컷의 휙 소리만 -17dB
- v1(내레이션 없음, 25.8초) 시점은 git 기록의 첫 014(옛 009) 커밋 `make_timeline.py`

## 다시 렌더하기
```bash
npm install
mkdir -p src/mixkit/hd && for i in 3428 40746 39907 2856 50426; do curl -L -o src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-1080.mp4; done
python3 make_voice.py ../녹음/올다약_녹음_261211.m4a
python3 make_timeline.py && python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/올다약_쇼츠_v2.mp4
```

## 내레이션을 넣을 때
녹음(m4a)을 주면 숨소리·쉼을 빼고 1.1배속(음 높이 유지)으로 `src/voice/narration_v2.wav`를 만들고, `timeline.json`에 `"voice": {"file": "narration_v2.wav"}`와 음악 `"duck": true`(기본값이 008 v3 기준 약한 덕킹 — `duckThreshold 0.1`, `duckRatio 2`)을 넣은 뒤 녹음 길이에 맞춰 `make_timeline.py`의 자막·화면 시점을 다시 잡아 v2로 뽑는다.
