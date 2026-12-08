# 렌더 소스 — 002 연말정산

001 머랭롤의 화면 템플릿을 그대로 쓰고, `timeline.json`(헤더·컷·자막·효과음)과 `overlay.html`의 그래픽 패널만 바꿨다. 사용법·화면 구조는 [`../../001_머랭롤/렌더소스/README.md`](../../001_머랭롤/렌더소스/README.md)와 같다.

- 바뀐 점: 헤더에 `titleHTML`(제목 일부만 노랑) 지원, 제목 116px
- 그래픽 패널: `g1` 카드 공제(25% 기준선 → 15% vs 30%), `g2` 연금저축+IRP(600+300=900만 → 148만 5천 원 카운트업), `g3` 월세(계약서 주소 = 전입신고 주소 + 체크리스트), `g4` 까만 A/B 엔딩
- 패널 내용은 자막과 안 겹치게 패널 안 y 680px 위에만 둔다

## 다시 렌더하기

```bash
npm install
```

```bash
mkdir -p src/mixkit/hd && for i in 2847 21780 47626 6518 22002; do curl -L -o src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-720.mp4; done
```

(2847만 1080p가 받아지고 나머지는 720p만 열려 있어서 720p로 맞춤)

```bash
python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/연말정산_쇼츠_v1.mp4
```

## 내레이션을 넣을 때

본인 녹음 파일을 주면 문장 길이에 맞춰 `captions`·`media` 구간을 다시 맞추고, `build.py`의 오디오 믹스에 음성 트랙을 추가해서 v2로 뽑는다 (음악은 음성 아래로 -12dB 정도 덕킹).
