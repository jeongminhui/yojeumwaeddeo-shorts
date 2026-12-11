# 렌더 소스 — 011 다이소 퍼 가방 (v4)

008과 같은 엔진(build.py·render.js).

- `build.py`: 클립에 `sat`(채도)를 줄 수 있게 함 — 첫 컷 분홍 털을 베이지 톤으로. 음악 덕킹 세기를 `music.duckThreshold`·`duckRatio`로 조절 (v3: 0.1·2, 음악이 목소리보다 약 8~10dB 아래로 계속 들림)
- `overlay.html` (v4, 001·002 방식): 실사 컷은 '자료화면' 라벨만, 숫자는 까만 그래픽 화면
  - `g1` 4종 가격표 (`rowAt` = 크로스백·숄더백·토트백·핸드백 말하는 순간, `eachAt` = '각 오천 원')
  - `g2` 합계 (`termAt` = 3,000·5,000·5,000·5,000이 하나씩, `totalAt` = '만 팔천 원')
  - `g3` 품번표, `g4` 까만 A/B 엔딩 (`aAt`·`bAt`·`cmAt`)
  - v3(실사 위 흰 카드 방식)의 overlay는 git 기록에 있음

## 내레이션
- `src/voice/narration_v3.wav`: `../녹음/내레이션_원본_261210.m4a`에서 문장 6개를 잘라(원본 기준 1.66–4.41 / 5.10–9.91 / 11.08–16.58 / 17.22–19.77 / 21.22–25.70 / 26.48–30.63초) 1.1배속(atempo), 앞 0.12초·문장 사이 0.22초(4번째 뒤 0.47초) 무음으로 붙인 것. 23.5초. 자를 때 말끝이 노이즈 바닥(약 -50dB)까지 줄어든 뒤 0.15초 여유를 둠

## 다시 렌더하기
```bash
npm install
mkdir -p src/mixkit/hd && for i in 32027 49381 16387; do curl -L -o src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-720.mp4; done
python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/다이소퍼가방_쇼츠_v4.mp4
```
v1(AI 이미지 버전)의 렌더 소스는 git 기록(커밋 '006 다이소 퍼 가방 v1 영상 렌더')에 있다.
