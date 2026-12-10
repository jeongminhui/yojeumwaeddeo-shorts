# 렌더 소스 — 005 미국 블프 K-뷰티

004와 같은 엔진(build.py·render.js)에 두 가지를 더했다.

- `build.py`: 클립에 `key`가 있으면 초록 화면을 어두운 단색 화면으로 바꾼다(`chromakey`). 첫 컷 노트북 화면용
- `overlay.html`: 2줄차 타이틀이 길면 너비 1000px 안에 들어오게 글자 크기를 자동으로 줄인다

화면 구성
- 장식(실사 위): `stamp`(美 아마존 블프 1위 도장, `stampAt`), `tag`(제품 이름표, `tagAt`), `count`(일리윤 30만 개 카운터, `countAt`·`rankAt`), `device`(메디큐브 63위 카드, `rankAt`), `chips`(스킨케어 → 헤어·두피 → 뷰티 기기, `chipAt`)
- 그래픽: `g1` 미쟝센 매출 작년 vs 올해 막대(`growAt` = "육 배" 나오는 순간, `badgeAt` = "헤어케어"), `g2` 아로마티카 평소 vs 행사 기간 막대 + 1,100% 카운트(`growAt` = "천백"), `g4` A/B 엔딩(`aAt` "스킨케어가", `bAt` "헤어케어가", `cmAt` "댓글로")

## 내레이션

- `src/voice/narration_v2.wav` (v2, 지금 `timeline.json`): `../녹음/내레이션_원본_261210_재녹음.m4a`에서 말하는 구간 7개를 원래 속도로 잘라(원본 기준 1.45–5.24 / 5.91–12.40 / 13.26–22.16 / 22.92–25.82 / 26.16–29.99 / 30.69–35.14 / 35.60–36.90초) 사이를 0.2~0.22초 무음으로 붙인 것. 들숨 소리 빠짐. 33.1초
- `src/voice/narration_v1.wav` (v1, `timeline_v1.json`): `../녹음/내레이션_원본_261210.m4a`에서 말하는 구간 6개를 원래 속도로 잘라(원본 기준 1.07–4.68 / 5.13–12.14 / 12.32–20.80 / 21.45–29.06 / 29.56–33.60 / 34.02–35.66초) 문장 사이를 0.2~0.22초 무음으로 붙인 것. 문장 사이 들숨 소리가 빠짐. 33.6초
- 자막 시점은 무음 구간과 자음 소리 위치로 문장·어절 경계를 잡아 맞췄다

## 다시 렌더하기

```bash
npm install
mkdir -p src/mixkit/hd && for i in 46910 45893 45160 16189; do curl -L -o src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-720.mp4; done && curl -L -o src/mixkit/hd/52154.mp4 https://assets.mixkit.co/videos/52154/52154-1080.mp4
python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/미국블프K뷰티_쇼츠_v2.mp4
```

v1을 다시 만들려면 `timeline_v1.json`을 `timeline.json`으로 복사해서 같은 명령을 돌린다 (마지막 파일 이름만 `_v1.mp4`).
