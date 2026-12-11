# 렌더 소스 — 012 외국인 K-뷰티

011 v4와 같은 엔진(build.py·render.js), 001·002 방식 그래픽.

- `build.py`: 음악 끝 페이드를 `music.fadeOut`으로 조절 (루프형 마무리라 0.12초)
- `overlay.html`: 실사 컷은 '자료화면' 라벨만. 그래픽 `g1` 가성비(`aAt`·`bAt`·`chipAt`), `g2` 개발 속도 막대(`aAt` 경쟁사 막대, `bAt` 한국 ODM 막대, `odmAt` ODM 설명), `g3` 구매 동선 3단계(`stepAt`)
- 내레이션 없음. 녹음이 오면 `src/voice/`에 넣고 timeline.json에 `voice`, `music.duck`·`duckThreshold: 0.1`·`duckRatio: 2`를 더한 뒤 자막·그래픽 시점을 녹음에 맞춘다 (1.1배속, 말끝 여유 — 011 렌더소스 README 참고)

## 다시 렌더하기
```bash
npm install
mkdir -p src/mixkit/hd && for i in 46044 51185 17493 50406 21331; do curl -L -o src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-720.mp4; done
python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/외국인K뷰티이유_쇼츠_v1.mp4
```
