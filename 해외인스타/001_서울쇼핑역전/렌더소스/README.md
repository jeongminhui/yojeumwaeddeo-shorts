# 렌더 소스 — 해외인스타 001 서울 쇼핑 역전 (영문 릴스)

요즘왜떠 012(011 v4) 엔진(build.py·render.js) 그대로, 001·002 방식 그래픽. 영문용으로 글자 간격·라벨(`Stock footage`)만 바꿈.

- `overlay.html`: 그래픽 `g1` 10월 역전(`bAt` 파란 막대, `tagAt` 매장 칩 3개, `aAt` 회색 막대, `winAt` BEAT 도장), `g2` 0.9초 링(`tickAt`부터 0.9초마다 한 바퀴) + ₩1 TRILLION+ 카운트(`cntAt`) + BY AUGUST 도장(`augAt`), `g3` 약국 막대(`aAt`·`bAt`) + 2.5x 도장(`xAt`)
- `make_timeline.py`: `src/voice/words_v1.json`(TTS 단어별 시각)에서 자막·그래픽 시점·효과음을 계산해 `timeline.json`을 씀. 대본이 바뀌면 TTS → join → make_timeline 순서로 다시
- 음악: 요즘왜떠 008 v3 기준 약한 덕킹 (`gainDb -3`, `duckThreshold 0.1`, `duckRatio 2`), 루프형이라 끝 페이드 0.12초

## 내레이션 다시 만들기 (edge-tts)
```bash
pip install edge-tts
cd src/voice && python3 tts_wb.py en-US-AndrewNeural +8% && python3 join.py narration_v1.wav && cp words.json words_v1.json && cd ../..
python3 make_timeline.py
```
(프록시 환경이면 `tts_wb.py`가 `/root/.ccr/ca-bundle.crt`와 `HTTPS_PROXY`를 씀)

## 다시 렌더하기
```bash
npm install
mkdir -p src/mixkit/hd && for i in 4650 39909 18264 50427 52153 40176; do curl -L -o src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-1080.mp4; done
python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/서울쇼핑역전_릴스_v1.mp4
```
