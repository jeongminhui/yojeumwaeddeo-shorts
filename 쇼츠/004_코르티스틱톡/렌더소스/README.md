# 렌더 소스 — 004 코르티스 틱톡

003과 같은 엔진(build.py·render.js). 해외반응 시리즈라 포인트 컬러가 하늘색(#38BDF8)이고 자막 강조도 하늘색.

- 장식: `deco: "rank1"`(첫 컷 1위 도장, `stampAt`), `deco: "headline"`(해외 기사 헤드라인 카드)
- 그래픽: `g1` Year on TikTok 카드 → `revealAt`초에 CORTIS 공개, `g2` 1~4위 순위표 + REDRED 세계 9위, `g4` A/B 엔딩
- 내레이션 `src/voice/narration_v1.wav`: `../녹음/내레이션_원본_261209.m4a`에서 말하는 구간 10개를 원래 속도로 잘라 쉼을 0.12~0.25초 무음으로 붙임 (쉼 속 숨소리 제거)

```bash
npm install
mkdir -p src/mixkit/hd && for i in 50479 42315; do curl -L -o src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-1080.mp4; done && curl -L -o src/mixkit/hd/48081.mp4 https://assets.mixkit.co/videos/48081/48081-720.mp4
python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/코르티스틱톡_쇼츠_v1.mp4
```
