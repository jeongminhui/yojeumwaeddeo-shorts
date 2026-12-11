# 렌더 소스 — 013 슈퍼 엘니뇨

009와 같은 엔진(build.py·render.js)에 두 가지를 더했다. overlay.html은 002 초창기 방식(실사는 '자료화면' 라벨만, 숫자는 까만 전용 그래픽 화면)으로 새로 짰다.

- `build.py`: 미디어 `type: "split"` (왼쪽·오른쪽 클립을 6px 틈으로 나란히, `left`/`right`에 `src`·`in`·`cx`), 음악 `fadeOut`(초, 기본 0.9) — v1 루프형 엔딩 때 0.05초로 썼고, 지금 timeline.json(v2)은 기본값
- 화면: 헤더(배지 `국내` + 1줄차 노랑 + 2줄차 흰색, 2줄차가 넘치면 글자 크기 자동 축소), 2분할 태그(`서울 · 겨울비` / `강원 산지 · 폭설`, `tagRAt`)
- 그래픽: `g1` 서울 12월 연속 강수일수(칸 켜짐 `dayAt`·`dayStep`, 도장 `badgeAt`), `g2` 엘니뇨 감시구역 10월 수온 막대(`hotAt`·`badgeAt`), `g3` 남풍 모식도, `g4` 강원 산지 적설 막대 + 70cm 점선, `g5` 온도계(v1만: 지금 → 1월 급락, `dropAt`·`warnAt`), `g6` 엘니뇨 지속 타임라인 12월→3월 + 100% 카운트업(v2), `g7` 까만 A/B 엔딩(v2)
- 패널 내용은 자막과 안 겹치게 패널 안 y 680px 위에만 둔다

## 다시 렌더하기
```bash
npm install
mkdir -p src/mixkit/hd && for i in 4331 1324 21585 38900 2846 1322 3352; do curl -L -o src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-1080.mp4; done
python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/슈퍼엘니뇨_쇼츠_v2.mp4
```

## 내레이션을 넣을 때
녹음(m4a)을 주면 숨소리·쉼을 빼고 1.1배속(음 높이 유지)으로 `src/voice/narration_v3.wav`를 만들고, `timeline.json`에 `"voice": {"file": "narration_v3.wav"}`와 음악 `duck`을 넣은 뒤 녹음 길이에 맞춰 `captions`·`media` 시점을 다시 잡아 v3로 뽑는다.

> 지금 `timeline.json`은 v2. v1(루프형, 3404·1612 클립 사용)은 git 기록의 첫 엘니뇨 커밋(옛 번호 007)에 있다.
