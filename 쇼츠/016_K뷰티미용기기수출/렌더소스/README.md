# 렌더 소스 — 016 K-뷰티 가정용 미용기기

015 엔진(`build.py`·`render.js`)을 실행 도구로만 재사용. 화면은 새로 씀.

- `make_timeline.py`: 컷 길이·자막(원안 문장)·효과음을 적어 `timeline.json`을 만듦. v1은 녹음 없이 자막 읽기 시간 기준. 마지막 컷 뒤 여백 없음
- `overlay.html`: 헤더(배지 `해외` + 1줄차 하늘색 `화장품 다음 K-뷰티` + 2줄차 흰색 `월 수출 첫 4천만 달러` — 훅의 '이 기계'를 글자로 미리 말하지 않게 기기 이름은 뺌, 두 줄 끝까지 고정 — `compactAt`을 넣지 않음), 자막(넓으면 76px에서 줄임), 까만 그래픽 3개
  - `g1` 월 수출: `aAt` 1년 전 막대(4,300÷3.75 비율, 금액 표기 없음), `bAt`~`bDur` 2026년 11월 막대·카운트, 월 4,000만 달러 점선, `xAt` '사상 첫 돌파' 도장, `pAt` '+275%'
  - `g2` 누적 판매: `aAt`~`aDur` 800만 대 카운트·막대, `sAt` 해외 500만 대+(62.5%) 구간, `xAt` '해외 60% 이상' 도장
  - `g3` 미국 매장: `r0`·`r1`·`r2` 줄 등장 (세포라 580여 개=앳홈 '톰', 얼타뷰티·월마트=메디큐브)
- 패널 내용은 자막과 안 겹치게 패널 안 y 690px 위에만 둔다

## 다시 렌더하기
```bash
npm install
mkdir -p src/mixkit/hd && for i in 50422 52163 42133 50426 51170; do curl -L -o src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-1080.mp4; done
python3 make_timeline.py && python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/K뷰티미용기기수출_쇼츠_v1.mp4
# 검수 (저장소 루트에서)
python3 -B 기획/쇼츠편집검수.py 쇼츠/016_K뷰티미용기기수출/렌더소스/timeline.json --cta-start 26.2 --graph-ready g1=3.27 --graph-ready g2=3.01 --graph-ready g3=1.3 --answer "가정용 미용기기" --reveal-at 3.9
```

## 녹음이 오면 (v2)
015의 `make_voice.py`를 복사해 문장 6개로 자른 뒤(`src/voice/narration_v2.wav`·`cuts.json`), `make_timeline.py`의 컷 길이를 문장 시점으로 바꾸고 `voice`와 `music.duck`(threshold 0.1, ratio 2)을 켠다.
