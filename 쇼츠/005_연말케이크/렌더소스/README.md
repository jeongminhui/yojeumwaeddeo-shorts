# 렌더 소스 — 005 연말 케이크 대란

002 연말정산의 렌더 파이프라인(`build.py`, `render.js`)을 그대로 쓰고, `timeline.json`과 `overlay.html`의 그래픽 패널만 새로 만들었다. 화면 구조·사용법은 [`../../001_머랭롤/렌더소스/README.md`](../../001_머랭롤/렌더소스/README.md)와 같다.

- 헤더: `kickerColor`(윗줄 노랑), `titleSize`(제목 104px, 한 줄에 맞춤) 옵션 추가
- 자막은 사용자 TTS 대본 문장을 그대로 나눠서 씀. 컷5 자막만 `lift`로 40px 위로
- 컷1 자료화면에 반짝이(`sparkle`), 0~3초 상단 노랑 타이틀 강조(살짝 커졌다 작아짐)
- 구성 원칙: **가격은 컷1 후킹(`stamp`)에서만 크게**, 브랜드 컷은 '먹고 나면 남는 것'이 주인공이고 가격은 오른쪽 위 작은 태그
- 그래픽 패널
  - `g1` 워커힐: 딸기 케이크 위 순금 명함 → 전용 케이스·보증서 → '먹고 나면 남는 것 → 순금 명함 + 보증서' (가격 태그 55만 원)
  - `g2` JW 메리어트 동대문: 턴테이블·LP 모양 초콜릿 조형을 크게 (태그 40만 원 · 50개 한정)
  - `g3` 할리스: 한지 갓 아래 초코 케이크 → 다 먹고 켠 갓 무드등 인테리어 → '먹고 나면 남는 것 → 갓 무드등' → '사전예약 마감 → 일부 매장 추가 판매' (태그 7만 9천 원)
  - `g4` 반반 비교: 먹고 나면 남는 것 — 순금 명함 vs 갓 무드등 (가격은 아래 작게)
  - `g5` 까만 A/B 엔딩: 호텔 순금·조형 케이크 / 갓 무드등 케이크 (고정댓글과 같은 문구)
- 길이 29.5초 (컷 구간은 대본의 5컷 시간표를 따름)

## 실제 제품 사진으로 바꾸기

허락받은 사진이나 직접 찍은 사진을 `assets/`에 넣고, `timeline.json`의 `photos`에 `photos_예시`처럼 적으면 해당 패널의 일러스트가 사진으로 바뀐다 (칩·자막·태그는 그대로, 위아래 어둡게 깔림, 왼쪽 아래에 `credit` 표기).

```json
"photos": {
  "g1": {"src": "assets/walkerhill.jpg", "credit": "사진: 워커힐 제공", "fx": 50, "fy": 50},
  "g2": {"src": "assets/jw_dongdaemun.jpg", "credit": "사진: JW 메리어트 동대문 스퀘어 서울 제공"},
  "g3": {"src": "assets/hollys_cake.jpg", "src2": "assets/hollys_lamp.jpg", "switchAt": 1.6, "credit": "직접 촬영"}
}
```

- `fx`/`fy`: 자를 때 중심(%) · `src2`+`switchAt`: 패널 시작 후 n초에 두 번째 사진으로 넘어감 (할리스 케이크 → 무드등)
- 사진은 1080×960 이상 권장. 직접 찍은 **영상**은 `media`에 `clip`으로 넣는 게 더 자연스러움

## 다시 렌더하기

```bash
npm install
```

```bash
mkdir -p src/mixkit/hd && for i in 50053 5036 41124; do curl -L -o src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-1080.mp4; done
```

```bash
python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/연말케이크_쇼츠_v1.mp4
```

## 내레이션(TTS)을 넣을 때

`timeline.json`에 `"voice": {"file": "assets/narration.mp3", "offset": 0.0, "gainDb": 0}`을 넣으면 `build.py . audio`가 음성 트랙을 섞고, 음악은 음성이 나올 때 자동으로 낮아진다(sidechain 덕킹). 음성 길이에 맞춰 `captions`·`media` 구간을 다시 맞춘 뒤 `final`로 v2를 뽑는다.
