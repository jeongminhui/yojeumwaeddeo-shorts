# 요즘왜떠 채널 디자인

[기본 배너 v3](../banner_v3_2560x1440.png)는 [원본](banner.svg)에서 출력한다. 채널 공통 질문은 “요즘 뜨는 그거, 도대체 왜 뜰까?”다. [쇼핑 특집 시안 v4](../banner_v4_2560x1440.png)와 [원본](banner_v4.svg)도 보관한다. [소개글](../../01_채널소개글.md)과 함께 검토한다. 계정에는 자동 게시하지 않는다.

1. 이 폴더에서 한글 글꼴 Noto Sans CJK KR과 Node.js, sharp가 있는 환경이면 `node render.js --banner --svg`로 배너만 내보낸다. 업로드 파일은 상위 폴더에 생성된다.
2. Playwright와 Chromium으로 확인하려면 `node render.js --banner`를 쓴다. `node render.js`만 실행하면 기존 프로필도 다시 만든다. 프로필에는 [Pretendard](https://github.com/orioncactus/pretendard/releases)의 Pretendard-Black.otf, Pretendard-Bold.otf, Pretendard-SemiBold.otf 파일을 fonts/에 둔다.
3. 모든 기기에서 채널명과 질문이 보이도록 2560×1440 중앙 1546×423 안쪽에 핵심을 둔다. 글꼴이 다르면 줄바꿈·겹침을 다시 확인한다. 노랑 #FFD400과 하늘색 #38BDF8을 유지한다.
