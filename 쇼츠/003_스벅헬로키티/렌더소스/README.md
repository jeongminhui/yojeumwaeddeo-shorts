# 렌더 소스 — 003 스벅 헬로키티 (v2)

015 엔진의 `build.py`(내레이션·약한 덕킹 지원) + 003 v1의 `overlay.html`(001·002 방식 까만 그래픽). `make_timeline.py`로 시점을 잡는다.

- `overlay.html`: 헤더(배지 `국내` + 1줄차 노랑 `컵 하나 받으려 오픈런?` + 2줄차 흰색 `스벅 헬로키티, 왜 떠?`, 2026-12-11 기준 형식), `g1` 매장 앞 줄 + 오픈런 도장(`stampAt`), `g2` 빨간 뚜껑 컵·오후 2시 선착순, `g3` 중고 매물 가격(`topAt` = '4만 원' 말하는 순간), `g4` 결제액 막대(`nAt` 카운트 시작, `badgeAt` '올해 최대'), `g5` 까만 A/B 엔딩(`aAt`·`bAt`·`cmAt`)
- 컵 그림은 캐릭터·로고 없는 단순 도형
- 패널 내용은 자막과 안 겹치게 패널 안 y 680px 위에만

## 내레이션
`src/voice/narration_v2.wav`: `../녹음/내레이션_원본_261211.m4a`에서 10구간을 잘라(구간은 `make_timeline.py`의 `PIECES`) 1.1배속(atempo), 앞 0.12초·문장 사이 0.22초(문장 안 쉼 0.25초) 무음으로 붙인 것. 32.0초. 말끝은 소리가 -50dB까지 줄어든 뒤 0.15초, 앞은 0.1초('스·편'으로 시작하는 문장은 0.18초) 여유, 끝 0.08초 페이드. 음악 m983 -3dB, 덕킹 threshold 0.1 · ratio 2.

## 다시 렌더하기
```bash
npm install
mkdir -p src/mixkit/hd && for i in 41229 3574 42124 50477 2710 223; do curl -L -o src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-1080.mp4; done
python3 make_timeline.py && python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/스벅헬로키티_쇼츠_v2.mp4
```
v1(내레이션 없음, 720 클립 포함)의 렌더 소스는 git 기록(커밋 '003 스벅 헬로키티 v1 영상 렌더')에 있다.
