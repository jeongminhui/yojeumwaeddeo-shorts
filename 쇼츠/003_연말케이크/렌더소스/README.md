# 렌더 소스 — 003 연말 케이크 대란

002 연말정산의 렌더 파이프라인(`build.py`, `render.js`)을 그대로 쓰고, `timeline.json`과 `overlay.html`의 그래픽 패널만 새로 만들었다. 화면 구조·사용법은 [`../../001_머랭롤/렌더소스/README.md`](../../001_머랭롤/렌더소스/README.md)와 같다.

- 헤더: `kickerColor`(윗줄 노랑), `titleSize`(제목 104px, 한 줄에 맞춤) 옵션 추가
- 그래픽 패널
  - `g1` 워커힐: 딸기 케이크 위로 순금 명함이 떨어짐 → 0.5g 타일 → 55만 원 카운트업
  - `g2` JW 메리어트 동대문: 도는 턴테이블 + 40만 원 + 점 50개가 차례로 켜지며 '딱 50개'
  - `g3` 할리스: 갓이 초코 케이크 위에 씌워짐 → 케이크가 사라지고 갓에 불이 켜짐(무드등 ON) + 7만 9천 원
  - `g4` 비교: 호텔 55만 원(남는 것: 순금 명함) VS 할리스 7.9만 원(남는 것: 갓 무드등)
  - `g5` 까만 A/B 엔딩: 호텔 초고가파 / 갓 무드등파
- 컷 경계는 음악 박자(0.4644초)의 배수. 길이 29.0초

## 다시 렌더하기

```bash
npm install
```

```bash
mkdir -p src/mixkit/hd && for i in 2720 50053 50015 41124 41120 2862 5036; do curl -L -o src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-1080.mp4; done && curl -L -o src/mixkit/hd/24476.mp4 https://assets.mixkit.co/videos/24476/24476-720.mp4
```

```bash
python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/연말케이크_쇼츠_v1.mp4
```

## 내레이션(TTS)을 넣을 때

TTS 음성 파일을 주면 문장 길이에 맞춰 `captions`·`media` 구간을 다시 맞추고, `build.py` 오디오 믹스에 음성 트랙을 넣어 v2로 뽑는다 (음악은 음성 아래로 -12dB 정도 덕킹).
