# 렌더 소스 — 017 치이카와 해피밀

015·016 엔진(`build.py`·`render.js`)을 실행 도구로만 재사용. 화면은 새로 씀.

- `make_timeline.py`: 컷 길이·자막(원안 문장 그대로)·효과음 → `timeline.json`. v1은 녹음 없이 자막 읽기 시간 기준. 마지막 컷 뒤 여백 없음
- `overlay.html`: 헤더(배지 `국내` + 1줄차 노랑 `새벽 4시 오픈런` + 2줄차 흰색 `맥도날드에 무슨 일?` — 훅의 '뭘 사려는 걸까요?'에 미리 답하지 않게 캐릭터 이름은 뺌, 두 줄 끝까지 고정), 자막(넓으면 76px에서 줄임), 까만 그래픽 4개
  - `g1` 정체 공개: `aAt`~`aDur` 해피밀 세트 1개 4,800원 카운트, `eAt` '= 장난감 1개', `tAt` '한국 첫 출시 · 2026.12.10'
  - `g2` 1차 판매: `cAt`부터 1차 4종 칩, `lAt` '1인 구매 제한 없음', `xAt` '일부 매장 품절' 도장
  - `g3` 기업의 셈법: `r0`·`r1`·`r2` 로열티 비용↑ / 광고·마케팅 비용↓ / 매장 방문↑ (업계 설명)
  - `g4` 2차 일정: `aAt` 12.10 1차 4종, `bAt` 12.17 2차 4종, `lAt` '2차 1인 구매 제한 여부: 12월 13일 기준 미정'
- `photo2clip.py`: 실사 사진을 1080×960 짧은 클립(천천히 확대)으로 바꿔 `src/mixkit/hd/p_*.mp4`로 둔다. 원본 사진은 `src/photo/`, 출처·라이선스는 `../라이선스_출처.md`
- 패널 내용은 자막과 안 겹치게 패널 안 y 690px 위에만 둔다

## 다시 렌더하기
```bash
npm install
mkdir -p src/mixkit/hd && for i in 4331 1294 3537 4915; do curl -L -o src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-1080.mp4; done
# 실사 사진 클립(사진은 라이선스_출처.md의 원본 URL에서 받아 src/photo/에 둔다)
python3 photo2clip.py src/photo/tram.jpg p_tram 0.47 0.6 0.72 4.5 1.07
python3 make_timeline.py && python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/치이카와해피밀_쇼츠_v1.mp4
# 검수 (저장소 루트에서)
python3 -B 기획/쇼츠편집검수.py 쇼츠/017_치이카와해피밀/렌더소스/timeline.json --no-cta --graph-ready g1=1.97 --graph-ready g2=3.36 --graph-ready g3=1.8 --graph-ready g4=1.62 --answer "치이카와" --reveal-at 4.3
```

## 녹음이 오면 (v2)
015의 `make_voice.py`를 복사해 문장별로 자른 뒤(`src/voice/narration_v2.wav`·`cuts.json`), `make_timeline.py`의 컷 길이를 문장 시점으로 바꾸고 `voice`와 `music.duck`(threshold 0.1, ratio 2)을 켠다.
