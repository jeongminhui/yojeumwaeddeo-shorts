# 렌더 소스 — 003 다이소 조끼

002와 같은 화면 템플릿. `timeline.json`과 `overlay.html`의 그래픽 패널만 바꿨다. 화면 구조는 [`../../001_머랭롤/렌더소스/README.md`](../../001_머랭롤/렌더소스/README.md) 참고.

- 헤더: 지침대로 배지 `트렌드`(노랑), 1줄차 노랑 · 2줄차 흰색
- 첫 컷 위 장식(`deco: "sold"`): 5,000원 가격표 + SOLD OUT 도장
- 그래픽: `g1` 출시 → +6일 품절 → 12/7 재입고 예약 수천 명, `g2` 연말결산 뷰티 1위 메달, `g3` 리뷰 123만→992만 막대 + ×8 + 대기업 전용 브랜드, `g4` 까만 엔딩 '올해 다이소 1픽은?'

## 다시 렌더하기

```bash
npm install
mkdir -p src/mixkit/hd && curl -L -o src/mixkit/hd/51186.mp4 https://assets.mixkit.co/videos/51186/51186-1080.mp4 && for i in 33167 23327 49137 47017; do curl -L -o src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-720.mp4; done
python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/다이소조끼_쇼츠_v1.mp4
```

## 내레이션을 넣을 때

녹음 파일을 주면 문장 길이에 맞춰 `captions`·`media` 구간을 다시 맞추고, 오디오 믹스에 음성 트랙을 추가해 v2로 뽑는다 (음악은 음성 아래로 약 -12dB 덕킹).
