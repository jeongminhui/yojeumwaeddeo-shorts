# 렌더 소스 — 요즘왜떠 쇼츠 화면 템플릿

이 폴더 하나로 머랭롤 v2 영상을 다시 만들 수 있다. 다음 편은 `timeline.json`(헤더·자막·컷·효과음)과 `overlay.html`의 그래픽 패널(g1~g4)만 바꿔서 쓴다.

## 화면 구조 (1080×1920)

| 영역 | 위치 | 내용 |
|---|---|---|
| 헤더 | y 198–460 | 채널 칩 `요즘왜떠` · 윗줄(회색) · 제목(핵심어 노랑 #FFD60A) |
| 영상 칸 | y 560–1520 (1080×960) | 자료화면 / 사진 / 그래픽 패널. 왼쪽 위에 `자료화면`·사진 출처 표시 |
| 자막 | 아래 끝 y 1448 | 76px Pretendard Black, 검은 외곽선, `**강조**`는 노랑, 등장 시 살짝 튀는 애니메이션 |
| 아래 여백 | y 1520 아래 | 유튜브·클립 UI(제목, 버튼)에 가리는 영역이라 비워 둠 |

## 파일

| 파일 | 역할 |
|---|---|
| `timeline.json` | 길이, 헤더 문구, 영상 칸 구간(clip/photo/graphic), 자막, 음악·효과음 |
| `overlay.html` | 헤더·자막·그래픽 패널·사진 레이어를 그리는 HTML/CSS (투명 배경) |
| `render.js` | Playwright(Chromium)로 overlay를 프레임별 투명 PNG로 저장 |
| `build.py` | ffmpeg로 영상 칸 트랙, 오디오 믹스, 최종 합성 |
| `assets/` | 사진(CC BY 2.0, 2배 업스케일본) |
| `src/mixkit/audio/` | 배경음악·효과음 (Mixkit Free License) |
| `package.json` | 글꼴 패키지(pretendard) |

## 다시 렌더하기

필요한 것: Node.js, Python 3, ffmpeg, Playwright + Chromium.

```bash
npm install
```

```bash
mkdir -p src/mixkit/hd && for i in 41120 50037 43257 42123; do curl -L -o src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-1080.mp4; done
```

(v2에 쓰는 영상은 위 4개. v1까지 다시 만들려면 51024 3581 41235도 받는다.)

```bash
python3 build.py . media
```

```bash
node render.js . build/ov all 4
```

```bash
python3 build.py . audio
```

```bash
python3 build.py . final 머랭롤_쇼츠_v2.mp4
```

- `media`: 영상 칸 트랙 → `build/media.mp4`
- `render.js`: 오버레이 780장(26초×30fps) → `build/ov/00000.png…` (마지막 숫자는 동시 작업 수)
- `audio`: 음악·효과음 믹스, 라우드니스 -14 LUFS → `build/mix.wav`
- `final`: 검은 바탕 + 영상 칸 + 오버레이 + 오디오 → mp4 (H.264 CRF 17, AAC 192k)
- 미리보기: `node render.js . build/pv 1.0,5.0,12.0` 처럼 몇 초만 뽑아 확인

## 컷 종류 (`timeline.json`의 `media`)

- `clip`: 자료화면. `src`(Mixkit ID), `in`(시작 초), `speed`, `cx`/`cy`(자를 중심, 0~1), `label`
- `photo`: 사진. `layout`이 `full`이면 한 장, `split`이면 좌우 분할 + 화살표. 사진마다 `fx`/`fy`(초점 %), `z0`→`z1`(느린 확대), `tag`
- `graphic`: `overlay.html` 안의 패널 `g1`~`g4`

컷 길이는 박자(0.4644초)의 배수로 맞췄다. 음악을 바꾸면 박자도 다시 재서 맞춘다.
