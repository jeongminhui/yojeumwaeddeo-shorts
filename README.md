# 요즘왜떠 · 유튜브 · 네이버 클립 · 틱톡

공통 제작·검수 지침은 [AGENTS.md](AGENTS.md), 스타일별 세부 기준(길이·음향·보이스·모델·레이아웃·엔딩·검수)은 [스타일/README.md](스타일/README.md)에서 관리합니다.

유튜브 [@요즘-왜떠](https://www.youtube.com/channel/UCj7OIquSSLtTcwTVxcYHyNw/shorts) · [틱톡 @mingming8418](https://www.tiktok.com/@mingming8418) · [네이버 클립 @yojeum-why](https://clip.naver.com/@yojeum-why) · [인포크](https://link.inpock.co.kr/yojeumwaeddeo) · [틱톡 운영](기획/틱톡운영.md) · 한국어 채널. 이 소스 저장소는 공개입니다. 신규 영상 파일은 [비공개 Releases](기획/제작자동화_운영_v1.md)에 별도로 보관합니다.

소비 트렌드와 그 뒤의 경제·문화 이야기. [쇼츠·롱폼 편 목록](#편-목록) · [롱폼 기록](롱폼/README.md) · [프로필과 제보함](채널세팅/유튜브프로필/README.md)

기존 MP4·WAV·MP3·M4A는 [비공개 영상·음성 보관본](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/tag/legacy-media-20261217)에서 찾을 수 있습니다. 편집에 다시 필요하면 [원래 경로에 복원](기획/제작자동화_운영_v1.md#기존-미디어-복원)하세요.

## 폴더 구조

| 폴더 | 내용 |
|---|---|
| `스타일/` | 스타일별 독립 문서 — [스타일 인덱스](스타일/README.md), 실사(`live-action@2`), 캐릭터 손그림(`character-ink`), 손선·색면(`editorial-svg@2`), 30초 종이 에세이(`Mode C v7`) |
| `형식/` | 형식별 문서 — [롱폼](형식/롱폼.md) (6막 표준·길이 구간·롱폼 전용 음향) |
| `기획/` | 프로젝트 지침과 20편 실험표, 영상 제작 규칙, 실제 자료 수급·사용 가이드와 `서식/`, 운영 전략·수익화, 지표 기록표, [성과분석](기획/성과분석/README.md)(2026-12-20 채널 정밀분석 · 2026-12-26 30일 성장 기준·전편 지표 포함), 내레이션 목소리 가이드, 월별 주제 후보, 채널 기획 브리프, 초기 제작 원칙, `이전버전/` 지난 지침 |
| `채널세팅/` | 소개글, 프로필·배너 디자인, 제목·설명란·고정댓글·해시태그 템플릿, 계정 세팅 |
| `롱폼/` | 본편별 구성, 새로 취재할 자료와 쇼츠 연결 순서 |
| `쇼츠/NNN_주제/` | 요즘왜떠 편별 산출물 (대본·사실 확인, 렌더 소스, 영상, 업로드 가이드) |
| `해외인스타/NNN_주제/` | 2026-12-11까지 만든 영문 릴스 001 보관 (새 편은 만들지 않는다 — 영어권은 `Ranked Planet`) |
| `음성/` | 2026-12-10 사용자 녹음 원본 |
| `대화기록/` | Claude 세션 대화 기록 (날짜_순번_주제) |

## 편 목록

2026-12-11에 흩어진 작업 브랜치를 모두 합치고, 겹치던 번호(003×4 · 006×3 · 007×2)를 제작 날짜 순으로 다시 매겼다.

2026-12-16 연말연초 특별편 · [헬스장 롱폼과 쇼츠 3편 v1 제작 기록](tools/gym_yearend/v1/README.md) · [헬스장 v2와 성인 태권도 v3 최종 등록 기록 및 비공개 보관](기획/게시보존/태권도_헬스장_20261217.md) · 두 소재는 새 편성 종료

[쇼츠 023–027과 롱폼 L02–L04의 유튜브 검수 내역](tools/cut7/YouTube_8편_검수.md) · [저가커피 v4](롱폼/L02_저가커피/README.md)

[쇼츠 023–027과 롱폼 L03·L04 최신 재편집본](tools/cut7/README.md) · [비공개 검수본별 게시 상태](기획/재편집_023-027_L03-L04.json)

[023~026 v2와 L02 v3 제작·검수 기록](tools/renewal/README.md)에서 수정본을 확인한다. 이전 버전의 YouTube ID는 그대로 보존한다.

2026-12-15에 남아 있던 제작 브랜치를 정리하며 003 v3 · 005 v2 · 012(v2·v3·리필·한류) · 016 v2 · 017 v8과 밝은 톤 재녹음본 · 018 v4 · 롱폼 L01·L02를 main에 넣었다. **아래 표의 영상·업로드 칸보다 각 편 README가 최신이다.** 2026-12-15에 쇼츠 023–027과 [롱폼 L03·L04](롱폼/README.md)를 완성했다. [7편 영상 ID와 파일 대조](기획/제작게시_023-027_L03-L04.json)에서 중복 업로드 여부를 먼저 확인한다. 제작 번호와 실험 슬롯은 별개다. 유튜브 공개 10편의 조회수는 2026-12-11 밤 영상별 조회 시점의 누적값이다. 경과 시간이 다르며 첫 48시간 성과와 구별한다. 이전 시리즈 이름은 제작 당시의 기록으로 보존한다.

| # | 주제 | 시리즈 | 영상 | 업로드 | 옛 번호 |
|---|---|---|---|---|---|
| 001 | 머랭롤, 요즘 왜 떠? | 국내 | v2 | [공개 · 637회](https://www.youtube.com/shorts/8NI2ipWpnLE) | |
| 002 | 연말정산, 왜 12월? | 꿀팁 | v1 (자막·음악) | 대기 — 004와 내용이 겹쳐 보류 권장 | |
| 003 | 스벅 헬로키티 오픈런 | 국내 | v2 (본인 내레이션) | 보류 — 컵 증정 종료. 기한이 지난 혜택을 홍보하지 않는다 | |
| 004 | 연말정산 막차 3가지 (고향사랑기부 등) | 꿀팁 | v5 원안 | [공개 · 1,129회](https://www.youtube.com/shorts/DRxqH9dYb40) | 003 |
| 005 | 케이크에 순금까지? 연말 케이크 대란 | 국내 | v1 (자막·음악) | 후보 — 가격 차이를 설명할 자료 확인 후 사용 | 003 |
| 006 | 다이소 5천원 조끼 & 1위템 | 국내 | v2 (본인 내레이션) | [공개 · 1,251회](https://www.youtube.com/shorts/Heh0M9CnxQc) | 003 |
| 007 | 코르티스, 틱톡 2026 톱 아티스트 1위 | 해외 | v1 (본인 내레이션) | [공개 · 1,806회](https://www.youtube.com/shorts/QvoJjpCSdF0) | 004 |
| 008 | 미국 블프 휩쓴 K-뷰티 (미쟝센 6배·일리윤 30만 개) | 해외 | v3 (본인 내레이션) | [공개 · 371회](https://www.youtube.com/shorts/a1NL84mxr5w) | 005 |
| 009 | 캪틴큐 원액 소진 대란 | 국내 | v1 (본인 내레이션) | [공개 · 1,158회](https://www.youtube.com/shorts/eYZ6SnTSQ-M) | 006 |
| 010 | 칸쵸 초코호빵 폭주 (주문 10배) | 국내 | v2 (본인 내레이션) | [공개 · 1,249회](https://www.youtube.com/shorts/2sbrs5X_hbo) | 006 |
| 011 | 다이소 3천 원 퍼 가방 | 국내 | v4 (본인 내레이션) | [공개 · 658회](https://www.youtube.com/shorts/L37uAF8-Ekw) | 006 |
| 012 | 외국인들이 한국 화장품 사는 진짜 이유 | 해외 | v1 (자막·음악, 루프형) | 보류 — 014와 다른 국가·현지 판매 근거가 있을 때 재구성 | 007 |
| 013 | 12월 겨울 장마와 '슈퍼 엘니뇨' | 국내 | v2 (자막·음악, A/B 엔딩) | 보류 — 날씨와 구체적인 소비 변화의 연결이 확인될 때만 | 007 |
| 014 | 명품 대신 '올·다·약' 가는 외국인들 | 해외 | v2 (본인 내레이션, A/B 엔딩) | [공개 · 746회](https://www.youtube.com/shorts/GQVFVlzHvaI) | 009 |
| 015 | 서울역 마트 라면 1위 '닭한마리 칼국수' | 해외 | v2 (본인 내레이션, A/B 엔딩) | [공개 · 1,286회](https://www.youtube.com/shorts/oILrq7jCbOI) | 010 |
| 016 | K-뷰티, 화장품 이어 '가정용 미용기기' 수출 첫 4,000만 달러 | 해외 | v1 (자막·음악, 경험질문 엔딩) | 대기 — 본인 녹음 오면 v2 | |
| 017 | 치이카와 해피밀, 새벽 4시 맥도날드 오픈런 | 국내 | B안 v7 31.9초 (Leda AI 내레이션·실사 위주·자막·음악, 경험 질문 엔딩) · A안 v1 보관 | 대기 — 2차 판매(12/17) 전 업로드 권장 | |
| [018](쇼츠/018_비쵸비대한민국/README.md) | 서울역 마트 외국인 판매 1위… 비쵸비가 기념품이 된 이유 | 해외 | ko-KR v3 33.907초 (승인된 v1 화면·원래 음성 유지 + Cherry on Top BGM) · v1/v2 보관 | YouTube 비공개 확인 · [v3](https://youtube.com/shorts/qmErsiPSCWI) · [v4 원속 34.27초](https://youtube.com/shorts/PzChPCzQGhg) | |
| [019](쇼츠/019_CU원이도시락/README.md) | 한 사람이 90개 산 CU 원이 도시락, 뭐가 들었길래? | 국내 | ko-KR v3 27.6초 (Leda AI 내레이션·실물 시작·영수증형 수량·정가 설명) · v2 사진 인용본·NoPhoto 보관 | 제작 완료 · 미게시 | |
| [020](쇼츠/020_메가커피컵어묵탕/README.md) | 메가커피는 왜 어묵탕까지 팔까? | 국내 | [Leda 교정본 20.7초](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-011-020.zip) · v1 보관 | YouTube 비공개 확인 (2026-12-15) | |
| [021](쇼츠/021_디지털온누리/README.md) | 온누리상품권, 왜 17만 원이나 할인해 줄까? | 국내 | [Leda 교정본 21.4초](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-021-030.zip) · v1 보관 | YouTube 비공개 확인 (2026-12-15) | |
| [022](쇼츠/022_스키즈일본앨범/README.md) | 스트레이 키즈 앨범, 일본에서 왜 98만 장이나 팔렸을까? | 해외 | [Leda 교정본 22.6초](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-021-030.zip) · v1 보관 | YouTube 비공개 확인 (2026-12-15) | |
| [023](쇼츠/023_북미바나나우유라떼/README.md) | 한국 편의점에서 직접 만든 바나나 라떼, 왜 여행 코스가 됐을까? | 해외 | [Leda v3 24.7초](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-021-030.zip) · [게시 상태](쇼츠/023_북미바나나우유라떼/언어/ko-KR/게시/youtube_v3.json) · [손그림 25.533초](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-021-030.zip) | [손그림 v1 공개](https://youtube.com/shorts/jE-_pk5AZZg) · [표지 v2](쇼츠/023_북미바나나우유라떼/언어/ko-KR/미리보기/023_handdrawn_cover_v2.jpg) · [v1 비공개](https://youtube.com/shorts/G4VrKuCABTY) | |
| [024](쇼츠/024_러시아동묘패딩/README.md) | 동묘에서 2만 원대인 패딩, 모스크바에선 30만 원에 올라왔다고? | 해외 | [Leda v3 26.9초](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-021-030.zip) · [게시 상태](쇼츠/024_러시아동묘패딩/언어/ko-KR/게시/youtube_v3.json) · [손그림 27.733초](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-021-030.zip) | [손그림 v1 공개](https://youtube.com/shorts/RJ1qs0ucC4o) · [표지 v2](쇼츠/024_러시아동묘패딩/언어/ko-KR/미리보기/024_handdrawn_cover_v2.jpg) · [v1 비공개](https://youtube.com/shorts/2dlfNCE-XEc) | |
| [025](쇼츠/025_편의점연말플래터/README.md) | 친구 한 명 오는데 치즈 다섯 팩? CU 플래터 매출이 약 7.5배로 | 국내 | [Leda v3 25.4초](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-021-030.zip) · [게시 상태](쇼츠/025_편의점연말플래터/언어/ko-KR/게시/youtube_v3.json) · [손그림 26.2초](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-021-030.zip) | [손그림 v1 공개](https://youtube.com/shorts/BnOlcxKBaHw) · [표지 v2](쇼츠/025_편의점연말플래터/언어/ko-KR/미리보기/025_handdrawn_cover_v2.jpg) · [v1 비공개](https://youtube.com/shorts/dfimeQz9ah8) | |
| [026](쇼츠/026_카디비고추참치/README.md) | 카디비가 김에 싸 먹은 고추참치, 우리 집에도 재료가 다 있네 | 해외 | [Leda v3 25.5초](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-021-030.zip) · [손그림 27.2초](쇼츠/026_카디비고추참치/언어/ko-KR/손그림/README.md) · [게시 상태](쇼츠/026_카디비고추참치/언어/ko-KR/게시/youtube_v3.json) | [v1 비공개](https://youtube.com/shorts/U_F6QCM4RhE) · [손그림 v2 공개](https://youtube.com/shorts/zhOybMTSmnU) | |
| [027](쇼츠/027_쿠팡대만K뷰티/README.md) | 대만에서 주문한 한국 화장품이 이미 바다를 건넌 이유 | 해외 | [Leda v2 26.0초](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-021-030.zip) · [게시 상태](쇼츠/027_쿠팡대만K뷰티/언어/ko-KR/게시/youtube_v2.json) · [손그림 26.867초](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-021-030.zip) | [손그림 v1 비공개](https://youtube.com/shorts/9lvcuGvi68k) · [표지 v2](쇼츠/027_쿠팡대만K뷰티/언어/ko-KR/미리보기/027_handdrawn_cover_v2.jpg) · [v1 비공개](https://youtube.com/shorts/2XTGKLarI2c) | |
| [028](쇼츠/028_이순채알바대회/제작기록_v4.md) | 이삭토스트 알바 영상, 퇴근하고 왜 볼까? | 국내 | [손그림 v4 검수본 · 31.67초](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/tag/028-isaac-toast-review-ko-kr-v1) | 검수본 · 미게시 | |
| [033](쇼츠/033_근본이즘/README.md) | 1.5배 비싼 라면이 왜 5분 만에 동났을까? | 국내 | [손그림 v2 · 42.00초](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/tag/033-geunbonism-ko-kr-v2) (4.3~7초 손 포즈 수정) · [v1 보관](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/tag/033-geunbonism-ko-kr-v1) | 검수본 · 미게시(사람 검수 대기) |
| [029](쇼츠/029_헬스장24번/README.md) | 헬스장 24번, 날짜에 따라 30만 원이 달라진다? | 국내 | [손그림 v1 · 29.9초](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-021-030.zip) | [YouTube 비공개 · 12/16](https://youtube.com/shorts/Viyss9Q4XrY) | |
| [030](쇼츠/030_헬스장위험회원/README.md) | 헬스장에 2주 안 갔는데 ‘위험 회원’이라고요? | 국내 | [손그림 v1 · 29.2초](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-021-030.zip) | [YouTube 비공개 · 12/16](https://youtube.com/shorts/yB_JsDpeJgg) | |
| [031](쇼츠/031_헬스장복귀보너스/README.md) | 운동을 빼먹고 돌아온 날, 왜 보너스를 줬을까? | 국내 | [손그림 v1 · 29.2초](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-031-040.zip) | [YouTube 비공개 · 12/16](https://youtube.com/shorts/ypIh1cBbUO0) | |
| [L05](롱폼/L05_서울역마트/README.md) | 외국인 관광객은 왜 면세점 대신 서울역 마트에서 캐리어를 채울까? (롱폼) | 해외 | [ko-KR v1 4분 22초](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/l05.zip) (Leda 원음·실사 47컷·인터뷰 인용 5개) | 업로드 준비 | |
| [L06](롱폼/L06_헬스장/README.md) | 헬스장은 우리가 안 갈수록 돈을 벌까? | 국내 | [손그림 v1 · 5분 39초](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/l06-gym.zip) | [YouTube 비공개 · 12/16](https://youtu.be/vXJMpJvv6dE) | |

**보존 기록 — 영문 릴스(종료)**

영문·해외 시청자용 편은 2026-12-14 확정으로 이 저장소에서 만들지 않는다. 영어권 수익화는 `Ranked Planet`(`jeongminhui/ranking-shorts-studio`)에서 따로 한다. 아래 001은 제작 당시 기록이다.

| # | 주제 | 영상 | 상태 | 옛 번호 |
|---|---|---|---|---|
| 001 | 서울 '올다무·약국' 쇼핑 역전 | v1 (AI 영어 내레이션, 루프형) | 종료 — 보관만 | 쇼츠/008 |

- 한국어 014는 [L1 본편](롱폼/README.md)과 함께 본다. [약국](기획/시장노트/일본_약국뷰티.md)·[팬덤](기획/시장노트/팬덤과_방한소비.md) 관련 조사 노트는 자료용이다.
- 대화기록·커밋 메시지에는 옛 번호가 그대로 남아 있다 (위 '옛 번호' 칸으로 찾기).

### 한국어 내레이션 교정본 비공개 등록 · 2026-12-15

요즘왜떠 YouTube Studio에서 아래 9편의 비공개 상태를 확인했다. 위 편 목록의 다른 버전과 공개 계획은 그대로 유지한다.

| 편 | YouTube 비공개 영상 | 저장소 파일 |
|---|---|---|
| 020 | [메가커피에 어묵탕? 1,500원짜리 주문이 4,800원이 되는 순간](https://youtube.com/shorts/pXJ9ZvEVF_M) | `mega_ko-KR_bright_1214.mp4` |
| 002 | [연말정산은 1월인데 왜 12월부터 챙길까? 직장인 체크 3가지](https://youtube.com/shorts/izmPs72Cerw) | `tax_ko-KR_bright_1214.mp4` |
| 021 | [온누리상품권 17만 원 할인, 10만 원만 장 보면 얼마일까?](https://youtube.com/shorts/KPvigVsNd1I) | `Onnuri_ko-KR_bright_1214.mp4` |
| 022 | [일본에서 98만 장 팔린 스키즈 앨범, 한 사람이 두 장 사는 이유](https://youtube.com/shorts/LX03LmtTv2Y) | `skz_ko-KR_bright_1214.mp4` |
| 016 | [한국 화장품 옆에 이게 왜? 미용기기 월 수출 4,300만 달러](https://youtube.com/shorts/_LgkQcwYelQ) | `device_ko-KR_bright_1214.mp4` |
| 017 | [새벽 4시 해피밀 줄, 치이카와 8종을 한 번에 못 모은 이유](https://youtube.com/shorts/fOk0_XkC8oA) | `happy_ko-KR_bright_1214.mp4` |
| 012 | [한국 화장품에 지갑 여는 진짜 이유 3가지](https://youtube.com/shorts/0VCmI-nYAuk) | `beauty2_ko-KR_bright_1214.mp4` |
| 012 | [턱선을 보세요. 하얀 마스크팩이 사라집니다](https://youtube.com/shorts/dUb2hVabFQI) | `beauty3_ko-KR_bright_1214.mp4` |
| 013 | [12월 서울은 엿새 내내 비, 강원 산지엔 왜 폭설이 왔을까?](https://youtube.com/shorts/7gnURle_2fw) | `weather_ko-KR_bright_1214.mp4` |

## 대화 기록

| # | 날짜 | 주제 | 세션 |
|---|---|---|---|
| ① | 2026-12-07 | 쇼츠 콘텐츠 생성 개선 — 머랭롤 편 제작, 화면 템플릿 확정, 채널 세팅 초안 | `session_01DxSudU4wxpG4iaCfcMNeVi` |
| ② | 2026-12-07 | 요즘왜떠 채널 세팅 — 소개글·프로필/배너·템플릿, 계정 세팅 이미지·체크리스트, 12월 주제 후보 5개·업로드 순서 | `session_01DxSudU2KDhLaJjkjX597eV` |
| ③ | 2026-12-07 | 이 저장소 생성·정리 | `session_01DxSudTvMXw8ag44cDi6CTE` |
| ④ | 2026-12-07 ~ 08 | 요즘왜떠 프로젝트 지침 정리 → 최종 통합본(시리즈 3종·팩트체크·TTS 대본) | `session_01DxSudUimJnfphxtGydSwac` |
| ⑤ | 2026-12-08 | 스벅 헬로키티 편(003) 대본 사실 확인·업로드 세트 → [`대화기록/2026-12-08_05_스벅헬로키티.md`](대화기록/2026-12-08_05_스벅헬로키티.md) | `session_01DxSudVJVaYEzRTQ4bSpaDU` |
| — | 2026-12-10 | 미국 블프 K-뷰티 편(008, 옛 005) → [`대화기록/2026-12-10_01_미국블프K뷰티.md`](대화기록/2026-12-10_01_미국블프K뷰티.md) | `session_01DxSudWzUfyPHE9g3rWyoM4` |
| — | 2026-12-10 | 나레이션 기준 음성 교체(사용자 녹음) → [`대화기록/2026-12-10_05_나레이션음성교체.md`](대화기록/2026-12-10_05_나레이션음성교체.md) | `session_01DxSudSsKxHv7wJ61WzHmbJ` |
| — | 2026-12-10 | 다이소 퍼 가방(011) v1~v4, 외국인 K-뷰티(012) v1 | `session_01DxSudVvbjaDZ8H348qY3yt` |
| — | 2026-12-11 | 흩어진 브랜치 합치기·번호 다시 매기기, 시트/저장소 역할 나누기(CLAUDE.md·영상제작규칙) | `session_01DxSudT5HH9AizmmNERJG2p` |

그 밖의 편별 세션은 각 편 README 첫 줄에 적혀 있다.

## 채널 설정 이력

| 날짜 | 적용 내역 | 보관 자료 |
|---|---|---|
| 2026-12-16 | 유튜브 소개글 v3 공개 확인 · 궁금증 제보함 v1을 첫 링크로 연결 · 제품 링크 유지 | [소개글 v1~v3와 링크 순서](채널세팅/유튜브프로필/README.md) · [제보함 v1](채널세팅/유튜브프로필/제보함_v1.md) · [수정 이력 관리 v1](AGENTS.md) |
