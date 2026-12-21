# 040 K-뷰티 짝퉁 공장 · 실사(live-action@2) v2

- 상태: **완성본 v2(음성·영상·표지) · 정민희 님 검토 대기 · 미업로드** (`게시정보.json` privacy private, upload_approved false, syntheticMedia false)
- 형식: 009 캪틴큐·010 칸쵸초코호빵의 실사+그래픽 흐름. 상단 헤더(해외 칩·노란 키커·흰 제목) + 1080×960 실사 창 + 하단 흰/노랑 자막 + 검은 그래픽 화면 + 음악 덕킹·효과음·loudnorm.
- feat/040-kbeauty-counterfeit-factory 초안(Kore 음성·영상·표지·레이아웃)은 재사용하지 않았다. 사실·출처 기록만 참고했다.

## v2에서 바뀐 것 (PR #79 리뷰·CI 반영)

- 엔딩의 A·B 선택 카드를 지우고 질문 한 줄 + '다음 편에서 또 짚어줄게요' 예고만 남겼다(AGENTS: 설문형 A/B 금지).
- `대본검사.py --strict`가 '공장'을 숫자로 읽는 오탐을 피하도록 낭독문에서 '공장'을 뺐다(화면 제목 '짝퉁 공장?'은 유지).
  - 1번: 중국 공장이 만든다고요? → **중국 업체가 직접 만든다고요?**
  - 2번: 중국 업체가 인스타에 직접 만든다고 홍보했는데, → **실제로 인스타에 이렇게 홍보했는데,** (1번과 겹침 방지)
  - 3번: 정품은 전부 국내 공장에서 만들어요. → **정품은 전부 국내에서 만들어요.**
- 음성 다시 만들기 → 쉼 편집 → 타임라인·자막·효과음 재배치 → 다시 렌더.
- `package.json`에 playwright 의존성 추가, `voice_edit*.py`는 인자 없이 실행하면 스크립트 폴더를 쓴다.
- v1(연출표_v1·narration_v1·MP4 v1)은 커밋 `bec68b3`과 비공개 보관 브랜치 기록에 남아 있다.

## 대본 (연출표_v2.json, 공백 제외 158자)

| 시각 | 대사 | 화면 |
|---|---|---|
| 0.00 | 아마존 1위 메디큐브 패드, 중국 업체가 직접 만든다고요? | 공식몰 제품 실사 · '아마존 뷰티 1위' 태그 · '짝퉁?' 도장 |
| 4.50 | 실제로 인스타에 이렇게 홍보했는데, | 대한경제 인스타그램 갈무리 · 핸들·용기 강조 · '업체 주장' |
| 6.50 | 정품은 전부 국내에서 만들어요. | 엔코스 오산 제2공장 · 국내 OEM 카드 |
| 9.56 | 브랜드가 파악한 가품 업체만 수십 군데고, | 공식 안내의 가품 공장 내부 · 30~40곳 타일 |
| 12.66 | 올해 해외에서 막힌 가짜 판매글도 6만 건이 넘어요. | 검은 그래픽 3만 6천 → 6만 1천여 건 +71% |
| 16.16 | 잘 팔릴수록 가짜가 따라붙는 거죠. | 택배 상자 자료화면 |
| 18.21 | 해외 직구면, 박스 속 QR부터 꼭 찍어 보세요. | 휴대폰 자료화면 + QR 카드 |
| 21.86 | 가품인 거 알아도, 싸면 사실 거예요? | 검은 엔딩 질문 |
| 24.66 | 다음 편에서 또 짚어줄게요. | 빨간 예고 알약(끝 2.1초) |

## 결과물 (v2)

| 파일 | 규격 | SHA-256 |
|---|---|---|
| `영상/K뷰티짝퉁공장_쇼츠_v2.mp4` (커밋 안 함) | 26.80초 · H.264 1080×1920 30fps(804프레임) · AAC 48kHz 스테레오 · 6,231,306 B · −14.5 LUFS · −3.7 dBTP · LRA 1.9 | `85552c32c992c64f4454c85536baaf80d8993d51f7b896bda0478c3846b2e202` |
| `렌더소스/src/voice/narration_v2.wav` (커밋 안 함) | 48kHz 모노 26.085초 | `88a39a2258cadf47cb884fae8916bb883f9bdedf92edb838587801c3f32f453b` |
| `언어/ko-KR/미리보기/040_live-action_cover_v1.png` | 1080×1920 전용 표지(프레임 캡처 아님). 바뀐 대사와 무관해 v1 그대로 | `b0d474a3fa69072459597428da2b97ad56728d443a5b1d72fffadf8cbd93de6d` |
| `이미지/미리보기/v2_프레임12장.jpg` | 0.8초부터 2.2초 간격 12컷 | |

비공개 보관: 이 세션은 Release 생성 권한이 없어(HTTP 403) 비공개 저장소 jeongminhui/yojeumwaeddeo-media의 브랜치 `claude/040-kbeauty-counterfeit-v1` 폴더 `040-kbeauty-counterfeit-ko-kr-v2/`(v2)와 `040-kbeauty-counterfeit-ko-kr-v1/`(v1)에 MP4·WAV·표지·SHA256SUMS를 둔다. Release로 옮기는 명령은 각 폴더 README에 있다.

## 내레이션 (v2)

009·010은 정민희 님 육성 녹음이라 새 대본에 쓸 수 없다. AGENTS.md('Leda 또는 승인한 원음 1.0배')에 따라 Leda로 만들었다(Kore 미사용).

1. 요즘왜떠 프리셋 `기획/새쇼츠/leda.json`으로 `jeongminhui/leda-voice-automation` channel-narration 실행
   - take02: run 50710707136 attempt 2 (v1 대본) → `src/voice/leda_take02_raw.wav`
   - take03: run 50712875505 attempt 2 (v2 대본) → `src/voice/leda_take03_raw.wav` 27.59초
2. take03은 받아쓰기에서 '1위'가 '인위/2위', 'QR'이 '투월'로 들렸다. 이후 재생성은 Gemini 503과 결과 저장소 차단으로 받지 못했다. 그래서 `voice_edit_v2.py`가 문장 사이 쉼에서 두 테이크를 잇는다.
   - take02: '아마존 1위 메디큐브 패드,'와 v1과 글자가 같은 4~9번째 대사
   - take03: 새로 바뀐 1번 뒷부분~3번 대사
   - 1.0배 원속 그대로 두고 긴 쉼만 줄였으며, take03은 −0.4 dB로 맞췄다 → 26.085초
3. faster-whisper small·medium 받아쓰기가 대본과 일치한다('QR'·'1위' 정상). medium이 한 번 '수십 권대고'로 받아썼지만, v1에서 정상 판정된 take02 구간과 같은 소리다.

## 재현

```sh
cd 쇼츠/040_K뷰티짝퉁공장/렌더소스
npm install
npx playwright install chromium       # 브라우저가 없을 때만
./fetch_media.sh                      # Mixkit 영상·음악·효과음
# src/img/ 에 라이선스_출처.md의 사진, src/voice/ 에 leda_take02_raw.wav·leda_take03_raw.wav 를 넣는다
python3 voice_edit_v2.py              # narration_v2.wav (인자 생략 시 이 폴더)
node render.js . build/ov all 6       # 투명 오버레이 프레임
python3 build.py . media              # 1080×960 실사 창
python3 build.py . audio              # 음악 덕킹·효과음·loudnorm
python3 build.py . final ../영상/K뷰티짝퉁공장_쇼츠_v2.mp4
```
표지는 `cover.html`을 1080×1920으로 Playwright 스크린샷한다. v1 재현은 커밋 `bec68b3`의 timeline.json과 `voice_edit.py`를 쓴다.

## 검수 (v2)

- `python -B -m tools.story_v1 연출표_v2.json` 통과. 도구가 보여 주는 '권장 30~45초'는 옛 기준이고, 연출표 exception에 AGENTS 24~28초를 적었다.
- `python -B 기획/대본검사.py 연출표_v2.json --strict` exit 0 — 읽는 숫자 2개(1위·6만)
- ebur128 −14.5 LUFS / −3.7 dBTP, 26.80초 804프레임
- 프레임 12장 확인: 자막과 그래픽 글이 겹치지 않음, 엔딩 A·B 카드 없음, 예고 알약 끝 2.1초

## 검토가 필요한 점

- '30~40곳'과 QR 안내는 이 세션에서 원문을 직접 열지 못했다(네트워크 차단). 전달받은 권리·출처 기록에 의존한다.
- `medicube_counterfeit.webp` 전달본은 기록 원본과 해시가 다르다(재인코딩본).
- 내레이션은 두 Leda 테이크를 이은 편집본이다. 이음매 두 곳(1.75초 부근, 9.0초 부근)을 귀로 확인해 주세요.
