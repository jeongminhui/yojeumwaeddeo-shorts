# 렌더 소스 — 003 연말 케이크 대란

002 연말정산의 렌더 파이프라인(`build.py`, `render.js`)을 그대로 쓰고, `timeline.json`과 `overlay.html`의 그래픽 패널만 새로 만들었다. 화면 구조·사용법은 [`../../001_머랭롤/렌더소스/README.md`](../../001_머랭롤/렌더소스/README.md)와 같다.

- 헤더: `kickerColor`(윗줄 노랑), `titleSize`(제목 104px, 한 줄에 맞춤) 옵션 추가
- 자막은 사용자 TTS 대본 문장을 그대로 나눠서 씀. 컷5 자막만 `lift`로 40px 위로
- 컷1 자료화면에 반짝이(`sparkle`), 0~3초 상단 노랑 타이틀 강조(살짝 커졌다 작아짐)
- 그래픽 패널
  - `g1` 워커힐: 딸기 케이크 위로 순금 명함 → 전용 케이스·보증서 → 55만 원 카운트업
  - `g2` JW 메리어트 동대문: 턴테이블·LP 모양 초콜릿 조형 + 40만 원 + 점 50개 → '딱 50개'
  - `g3` 할리스: 한지 갓 아래 초코 케이크 → 케이크가 사라지고 갓 무드등이 켜진 방 → '사전예약 마감 → 일부 매장 추가 판매'
  - `g4` 반반 비교: 워커힐 순금 케이크 55만 원 vs 할리스 갓 무드등 7.9만 원
  - `g5` 까만 A/B 엔딩: 호텔 순금·조형 케이크 / 갓 무드등 케이크 (고정댓글과 같은 문구)
- 길이 29.5초 (컷 구간은 대본의 5컷 시간표를 따름)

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

TTS 음성 파일을 주면 문장 길이에 맞춰 `captions`·`media` 구간을 다시 맞추고, `build.py` 오디오 믹스에 음성 트랙을 넣어 v2로 뽑는다 (음악은 음성 아래로 -12dB 정도 덕킹).
