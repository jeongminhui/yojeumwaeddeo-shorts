# 렌더 소스 — 006 칸쵸 초코호빵

005와 같은 엔진(build.py·render.js). `overlay.html`만 트렌드 노랑(#FFD400)과 이 편 장식으로 새로 짰다.

화면 구성
- 장식(실사 위): `stamp`(칸쵸 초코호빵 품절 대란 도장, `stampAt`), `bun`(이름 새긴 호빵 그림 + 제품 이름표 `tagAt` + 이름이 빠르게 바뀌다 '찾았다!' `findAt`), `fac`(하루 생산 계획 300박스, `tagAt`), `names`(이름 종류 300 → 500개 카운트 `growAt` = "오백", 확대 예정 배지 `badgeAt`)
- 그래픽: `g3` 생산 계획 300 vs 주문 3,000박스 막대(`growAt`, 10배 배지 `badgeAt`), `g4` A/B 엔딩(`aAt` "내 이름 찾았다", `bAt` "못 봤다", `cmAt` "댓글로")

## 내레이션
- `src/voice/narration_v1.wav`: `../녹음/내레이션_원본_261210.m4a`(29.9초)에서 말하는 구간 5개를 원래 속도로 잘라(원본 기준 2.10–6.25 / 7.25–11.65 / 12.70–17.55 / 18.90–24.17 / 25.25–29.38초) 문장 사이를 0.3초 무음으로 붙인 것. 24.15초
- 자막 시점은 무음 구간으로 문장·어절 경계를 잡아 맞췄다 (소리를 글자로 바꿔 확인하지는 못함)

- `src/voice/narration_v2.wav`: v1 파일에 `atempo=1.1`(음 높이 유지). 21.95초. `timeline.json`의 모든 시점은 v1 시점 ÷ 1.1
- 음악 덕킹: `music.duckThreshold` 0.1, `duckRatio` 2 (005 v3과 같음, 음악이 목소리 아래에서 들리게)

## 다시 렌더하기
```bash
npm install
mkdir -p src/mixkit/hd && for i in 49137 32101 21795 35993; do curl -L -o src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-720.mp4; done
python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/칸쵸초코호빵_쇼츠_v2.mp4
```
