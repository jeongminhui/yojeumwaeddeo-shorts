# 디자인소스 (세션②)

프로필 2종·배너를 만든 HTML 원본입니다. Playwright로 렌더링합니다.

1. `fonts/` 폴더를 만들고 [Pretendard](https://github.com/orioncactus/pretendard/releases) 릴리스의 `Pretendard-Black.otf`, `Pretendard-Bold.otf`, `Pretendard-SemiBold.otf`를 넣습니다 (SIL OFL, 상업 이용 무료 — 저장소에는 넣지 않음).
2. 이 폴더에서 `node render.js` → 상위 폴더에 PNG 3장이 다시 만들어집니다.

- 배너 글자는 안전 영역(가운데 1546×423) 안에 배치되어 있습니다 (`.safe` 박스).
- 색: 노랑 #FFD400 / 블랙 #111 / 화이트.
