# 렌더 소스 — 006 다이소 퍼 가방 (v3)

005와 같은 엔진(build.py·render.js).

- `build.py`: 클립에 `sat`(채도)를 줄 수 있게 함 — 첫 컷 분홍 털을 베이지 톤으로. 음악 덕킹 세기를 `music.duckThreshold`·`duckRatio`로 조절 (v3: 0.1·2, 음악이 목소리보다 약 8~10dB 아래로 계속 들림)
- `overlay.html` 장식: `tag0`(몇만 원? 가격표), `new`(12월 둘째 주 신상 배지, `newAt`), `chips`(숄더·토트·핸드백 5,000원, `chipAt`·`eachAt`), `sum`(4종 영수증, `rowAt`·`totalAt`), `note`(품번 4개 카드, `noteAt`), `ab`(A/B 카드·댓글 문구, `aAt`·`bAt`·`cmAt`)
- 그래픽 `g1`: CSS로 그린 퍼 크로스백 + 3,000원 카운트(`numAt`) + 품번(`idAt` = 녹음 '크로스백 삼천 원')

## 내레이션
- `src/voice/narration_v3.wav`: `../녹음/내레이션_원본_261210.m4a`에서 문장 6개를 잘라(원본 기준 1.66–4.41 / 5.10–9.91 / 11.08–16.58 / 17.22–19.77 / 21.22–25.70 / 26.48–30.63초) 1.1배속(atempo), 앞 0.12초·문장 사이 0.22초(4번째 뒤 0.47초) 무음으로 붙인 것. 23.5초. 자를 때 말끝이 노이즈 바닥(약 -50dB)까지 줄어든 뒤 0.15초 여유를 둠

## 다시 렌더하기
```bash
npm install
mkdir -p src/mixkit/hd && for i in 32027 49381 23327 20847 16387 9105; do curl -L -o src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-720.mp4; done
python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/다이소퍼가방_쇼츠_v3.mp4
```
v1(AI 이미지 버전)의 렌더 소스는 git 기록(커밋 '006 다이소 퍼 가방 v1 영상 렌더')에 있다.
