# 렌더 소스 — 003 다이소 조끼

002와 같은 화면 템플릿. `timeline.json`과 `overlay.html`의 그래픽 패널만 바꿨다. 화면 구조는 [`../../001_머랭롤/렌더소스/README.md`](../../001_머랭롤/렌더소스/README.md) 참고.

- 헤더: 지침대로 배지 `트렌드`(노랑), 1줄차 노랑 · 2줄차 흰색
- 첫 컷 위 장식(`deco: "sold"`): 5,000원 가격표 + SOLD OUT 도장
- 그래픽: `g1` 출시 → +6일 품절 → 12/7 재입고 예약 수천 명, `g2` 연말결산 뷰티 1위 메달, `g3` 리뷰 123만→992만 막대 + ×8 + 대기업 전용 브랜드, `g4` 까만 엔딩 '올해 다이소 1픽은?'

## 다시 렌더하기

```bash
npm install
mkdir -p src/mixkit/hd && curl -L -o src/mixkit/hd/51186.mp4 https://assets.mixkit.co/videos/51186/51186-1080.mp4 && for i in 33167 23327 49137 47017; do curl -L -o src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-720.mp4; done
python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/다이소조끼_쇼츠_v2.mp4
```

v1(자막만)을 다시 만들려면 `timeline_v1.json`을 `timeline.json`으로 복사해서 같은 명령을 돌린다.

## 내레이션 (v2)

- `src/voice/narration_v2.wav`: `../녹음/내레이션_원본_261209.m4a`에서 문장 5개를 잘라 `atempo=1.1`, 문장 사이 0.25초로 붙인 것 (원본 기준 문장 구간 1.97–6.94 / 8.84–15.17 / 16.55–23.02 / 25.05–33.48 / 34.53–41.42초)
- `timeline.json`의 `voice` 항목이 있으면 `build.py audio`가 목소리 트랙(하이패스 80Hz + 가벼운 컴프레서)을 넣고, `music.duck`이 true면 목소리에 맞춰 음악을 자동으로 낮춘다(sidechaincompress)
- 첫 컷 SOLD OUT 도장 시점은 `media[0].stampAt`(2.5초, "6일 만에" 나오는 순간)
