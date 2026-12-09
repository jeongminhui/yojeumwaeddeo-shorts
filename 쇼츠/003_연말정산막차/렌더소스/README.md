# 렌더 소스 — 003 연말정산 막차

002 렌더소스(render.js·build.py)를 그대로 쓰고 `timeline.json`·`overlay.html`만 새로 만들었다. **정보형 모드**라 가운데는 전부 모션그래픽이고 스톡 영상은 없다.

- 바뀐 점: 오른쪽 위 진행 표시(`1/3·2/3·3/3`, 미디어 구간의 `step`), 까만 엔딩을 A/B 대신 저장 + 실천 질문으로, `build.py` 오디오에 loudnorm 뒤 리미터 추가(AAC 인코딩 후 피크가 0dB 넘던 문제)
- **자막 위치: 001·002보다 80px 위** (자막 아래끝 y 1448 → 1368). 쇼츠 하단 제목·설명 오버레이와 안 겹치게. 패널 내용도 그만큼 위로 당김
- **배경음악 없음** (`"music": null`). 목소리 + 효과음만. 음악을 다시 넣으려면 `"music": {"file": "m983.mp3", "offset": 0.49, "gainDb": -18}`처럼 낮게
- 지금 v1은 효과음뿐이라 `"loudnorm": false`(조용함, 녹음 가이드용). 목소리를 넣으면 `true`로 바꿔 -14 LUFS로 맞춤
- 그래픽 패널: `g0` 후킹(20만 원 → 20만 4천 원 카운트업 + 12/31 마감 도장), `g1` 고향사랑기부(구간별 공제 → 14만 4천 원 + 답례품 6만 원), `g2` 연금저축·IRP(100만 → 16.5만 + IRP 마감 시계), `g3` 주말부부 월세(두 집 ≠ + 체크리스트), `g4` 까만 엔딩(저장 + 뭐부터 할 거예요? 1·2·3)
- 패널 내용은 자막과 안 겹치게 패널 안 y 680px 위에만 둔다

## v4 (생활꿀팁 세트) — 2026-12-09

- `overlay_v4.html`(연두 #4ADE80, 생활꿀팁 배지, 달력 후킹, 900만 원 + 마감 시계) + `make_v4_timeline.py` + `voice_v4/`(TTS, 들어 보기용)
- render.js·build.py는 `TIMELINE`, `OVERLAY` 환경변수로 다른 타임라인·화면을 고를 수 있음 (기본은 timeline.json, overlay.html)

```bash
(cd voice_v4 && python3 gen_tts.py +25% +8Hz) && python3 make_v4_timeline.py
export TIMELINE=timeline_v4.json OVERLAY=overlay_v4.html
python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/연말정산막차_쇼츠_v4_생활꿀팁_AI음성.mp4
```

## v3 (본인 녹음) — 2026-12-09 ⭐ 업로드 후보

- 원본: `voice_rec/rec_2026-12-09.m4a` (폰 음성메모, 39.8초, 잡음 바닥 -62dB로 깨끗함)
- `make_v3_timeline.py`: 녹음에서 말소리 구간만 잘라 문장 사이 쉼을 0.2~0.3초로 줄이고, 전체 1.15배속(음높이 유지), 저음 잡음 컷·가벼운 잡음 제거·컴프레서 → `voice_rec/voice_clean.wav`(29.5초). 자막은 녹음에서 찾은 말 시작 시각(`CUES`)에, 패널·효과음은 v1 시간축을 warp해서 맞춤
- 다시 녹음하면 `CHUNKS`(말소리 구간)와 `CUES`(자막 바뀌는 말의 시작)만 새 녹음에 맞게 고치면 됨 (`ffmpeg -i 녹음 -af silencedetect=noise=-38dB:d=0.12 -f null -`로 쉼 위치 확인)

```bash
python3 make_v3_timeline.py && python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/연말정산막차_쇼츠_v3_본인녹음.mp4
```

## v2 (AI 음성 시험본) — 2026-12-08

- 음성: Microsoft 신경망 음성 `ko-KR-SunHiNeural`(20대 여성 톤), 속도 +25%, 피치 +8Hz. `voice/gen_tts.py`로 문장 5개를 따로 생성하고 단어별 시작 시각(`voice/words.json`)을 같이 받음
  - `pip install edge-tts` 후 `cd voice && python3 gen_tts.py +25% +8Hz`
- `make_v2_timeline.py`: `timeline_v1.json`(무음 가이드) + `voice/words.json` → `timeline.json`(v2). 자막은 해당 단어가 시작될 때 바뀌고, 패널 애니메이션·효과음은 v1 시간축을 구간별로 늘이고 줄여(`warp`) 맞춤. 효과음은 목소리 아래로 -4dB
- ⚠️ **들어 보기용.** edge-tts는 Edge 브라우저 '소리 내어 읽기' 서버를 쓰는 비공식 도구라 상업 이용 허락이 없음. 같은 목소리로 올리려면 Azure Speech(정식 유료·무료 구간 있음)에서 다시 생성하거나, 타입캐스트 등으로 교체. 파일 이름(`voice/003_1~5.mp3`)만 같으면 `make_v2_timeline.py` 다음 단계부터 그대로 다시 렌더됨 (단어 타이밍은 새 음성에 맞춰 다시 필요 → 없으면 구간 시작만 맞춰도 됨)

```bash
python3 make_v2_timeline.py && python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/연말정산막차_쇼츠_v2_AI음성.mp4
```

## 다시 렌더하기 (v1)

v1은 `timeline_v1.json`. 아래 명령 전에 `cp timeline_v1.json timeline.json`.


```bash
npm install
python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/연말정산막차_쇼츠_v1.mp4
```

(영상 소스를 안 써서 다운로드 단계 없음. Playwright·ffmpeg 필요)

## 내레이션 녹음 가이드 (v2용)

자막 구간에 맞춰 읽으면 그대로 얹을 수 있다. 조금 어긋나도 녹음 파일에 맞춰 구간을 다시 맞추면 되니 편하게 한 번에 읽기.

| 구간 | 읽을 문장 |
|---|---|
| 0.0~3.6초 | 20만 원 내고 20만 4천 원 돌려받는 법, 12월 31일에 끝나요. |
| 3.6~11.0초 | 하나, 고향사랑기부. 20만 원 기부하면 세금 14만 4천 원 덜 내고, 6만 원어치 답례품까지 받아요. |
| 11.0~18.6초 | 둘, 연금저축·IRP. 100만 원 넣으면 16만 5천 원 돌려받는데, 31일은 증시가 쉬어서 30일까지 넣는 게 안전해요. (v3 녹음은 옛 문장 'IRP는 31일 오후에 마감되는 곳이 많아요' — 이 문장만 다시 녹음하면 교체) |
| 18.6~24.6초 | 셋, 주말부부는 올해부터 각자 월세 공제돼요. 배우자 주소가 다른 시·군·구인지 확인하세요. |
| 24.6~28.5초 | 저장해 두고, 뭐부터 할지 댓글로 남겨 주세요. |

녹음 파일(폰 음성메모 m4a 그대로 OK)을 `렌더소스/voice.m4a`로 두고 `timeline.json`에 `"voice": {"file": "voice.m4a", "offset": 0}`, `"loudnorm": true`를 넣은 뒤 audio·final 단계를 다시 돌리면 v2. 문장 길이가 다르면 `captions`·`media` 구간을 녹음에 맞춰 조정한다.
