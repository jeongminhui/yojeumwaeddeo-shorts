# 렌더 소스 — 003 스벅 헬로키티

002 연말정산의 화면 템플릿(헤더·자막·자료화면 표기·까만 A/B 엔딩)을 그대로 쓰고, `timeline.json`과 `overlay.html`의 그래픽 패널만 바꿨다. 화면 구조는 [`../../001_머랭롤/렌더소스/README.md`](../../001_머랭롤/렌더소스/README.md)와 같다.

- 그래픽 패널: `g1` 후킹 — 매장 문 앞 대기 줄 + '오후 2:00' + '오픈런' 도장, `g2` 빨간 뚜껑 컵 + 오후 2시 선착순·증정 조건, `g3` 중고 매물 가격(1만 6천 → 4만 원 최고 호가), `g4` 월별 카드 결제액 막대(4월 1,343 · 6월 1,004 · 11월 1,385억 카운트업 + 올해 최대), `g5` 까만 A/B 엔딩
- 컵 그림은 캐릭터·로고 없이 CSS로 그린 단순 도형 (헬로키티·스타벅스 상표 이미지 사용 안 함)
- 패널 내용은 자막과 안 겹치게 패널 안 y 680px 위에만 둔다

## 다시 렌더하기

```bash
npm install
```

```bash
mkdir -p src/mixkit/hd && for i in 41229 15914 46549 46551 223; do curl -L -o src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-720.mp4; done
```

```bash
python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/스벅헬로키티_쇼츠_v1.mp4
```

## 바꿔 넣으면 좋은 것
- **0~3초 후킹**: 매장 앞 줄을 직접 찍은 영상이 있으면 `media` 첫 구간을 `"type": "clip"`으로 바꾸고 `src/mixkit/hd/`에 넣은 파일 이름을 `src`에 적는다 (무료 영상에 매장 앞 대기 줄 장면이 없어서 v1은 그래픽으로 대신함)
- **3~5초**: 직접 받은 컵 영상으로 바꾸면 현장감이 훨씬 산다
- 내레이션: 녹음 파일을 주면 `captions`·`media` 구간을 문장 길이에 맞추고 음악을 -12dB 정도 덕킹해서 v2로 뽑는다
