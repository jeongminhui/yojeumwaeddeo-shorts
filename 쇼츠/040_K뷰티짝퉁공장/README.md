# 040 K-뷰티 짝퉁 공장 · 실사(live-action@2) v1

- 상태: **완성본(음성·영상·표지) · 정민희 님 검토 대기 · 미업로드** (`게시정보.json` privacy private, upload_approved false, syntheticMedia false)
- 형식: 009 캪틴큐·010 칸쵸초코호빵의 실사+그래픽 흐름을 다시 세운 편. 상단 헤더(해외 칩·노란 키커·흰 제목) + 1080×960 실사 창 + 하단 흰/노랑 자막 + 검은 그래픽 화면 + A·B 엔딩 + 음악 덕킹·효과음·loudnorm.
- feat/040-kbeauty-counterfeit-factory 초안(Kore 음성·영상·표지·레이아웃)은 재사용하지 않았다. 사실·출처 기록만 참고했다.

## 대본 (연출표_v1.json, 공백 제외 163자)

| 시각 | 대사 | 화면 |
|---|---|---|
| 0.00 | 아마존 1위 메디큐브 패드, 중국 공장이 만든다고요? | 공식몰 제품 실사 · '아마존 뷰티 1위' 태그 · '짝퉁?' 도장 |
| 3.45 | 중국 업체가 인스타에 직접 만든다고 홍보했는데, | 대한경제 인스타그램 갈무리 · 핸들·용기 강조 · '업체 주장' |
| 7.00 | 정품은 전부 국내 공장에서 만들어요. | 엔코스 오산 제2공장 · 국내 OEM 카드 |
| 10.20 | 브랜드가 파악한 가품 업체만 수십 군데고, | 공식 안내의 가품 공장 내부 · 30~40곳 타일 |
| 13.30 | 올해 해외에서 막힌 가짜 판매글도 6만 건이 넘어요. | 검은 그래픽 3만 6천 → 6만 1천여 건 +71% |
| 16.80 | 잘 팔릴수록 가짜가 따라붙는 거죠. | 택배 상자 자료화면 |
| 18.85 | 해외 직구면, 박스 속 QR부터 꼭 찍어 보세요. | 휴대폰 자료화면 + QR 카드 |
| 22.50 | 가품인 거 알아도, 싸면 사실 거예요? | 검은 A·B 엔딩 |
| 25.30 | 다음 편에서 또 짚어줄게요. | 빨간 예고 알약 |

## 결과물

| 파일 | 규격 | SHA-256 |
|---|---|---|
| `영상/K뷰티짝퉁공장_쇼츠_v1.mp4` (커밋 안 함) | 27.40초 · H.264 1080×1920 30fps(822프레임) · AAC 48kHz 스테레오 · 6,317,391 B · −14.5 LUFS · −4.3 dBTP · LRA 1.7 | `73c9b7c28184a0aafa372d43d276b822f52f1ce702b44bb0d2fe4c92f7b2c943` |
| `렌더소스/src/voice/narration_v1.wav` (커밋 안 함) | 48kHz 모노 26.702초 | `cc4337e60d45c5fbe2251d041d8da1f2f96b2bdd63b200fd3fe59c0a5409ea1f` |
| `언어/ko-KR/미리보기/040_live-action_cover_v1.png` | 1080×1920 전용 표지(프레임 캡처 아님) | `b0d474a3fa69072459597428da2b97ad56728d443a5b1d72fffadf8cbd93de6d` |
| `이미지/미리보기/v1_프레임12장.jpg` | 0.8초부터 2.25초 간격 12컷 | |

비공개 보관: 이 세션은 Release 생성 권한이 없어(HTTP 403) 비공개 저장소 jeongminhui/yojeumwaeddeo-media의 브랜치 `claude/040-kbeauty-counterfeit-v1`(커밋 `9a3b1f6`) 폴더 `040-kbeauty-counterfeit-ko-kr-v1/`에 MP4·WAV·표지와 SHA256SUMS를 보관했다. Release(태그 `040-kbeauty-counterfeit-ko-kr-v1`)로 옮기는 명령은 그 폴더 README에 있다.

## 내레이션

009·010은 정민희 님 육성 녹음이라 새 대본에 쓸 수 없다. AGENTS.md('Leda 또는 승인한 원음 1.0배')와 016~028 실사 편 관행에 따라 Leda로 만들었다(Kore 미사용).

1. 요즘왜떠 프리셋 `기획/새쇼츠/leda.json`으로 `jeongminhui/leda-voice-automation` channel-narration 실행 (run 50710707136, attempt 2) → `src/voice/leda_take02_raw.wav` 28.59초
2. `python3 voice_edit.py` — 1.0배 그대로, 문장 사이 긴 쉼 6곳만 줄임(말 뒤 0.12초·다음 말 앞 0.08초 유지, 10ms 크로스페이드) → 26.702초
3. faster-whisper medium 받아쓰기가 대본과 일치. take01에서 '수십 곳→수직꽃', '상자 안 QR→상장 QR'로 들려 대사를 '수십 군데고', '박스 속 QR부터 꼭 찍어 보세요'로 고쳐 다시 녹음했다.

## 재현

```sh
cd 쇼츠/040_K뷰티짝퉁공장/렌더소스
npm install
./fetch_media.sh                      # Mixkit 영상·음악·효과음
# src/img/ 에 라이선스_출처.md의 사진, src/voice/ 에 leda_take02_raw.wav 를 넣는다
python3 voice_edit.py                 # narration_v1.wav
node render.js . build/ov all 6       # 투명 오버레이 프레임
python3 build.py . media              # 1080×960 실사 창
python3 build.py . audio              # 음악 덕킹·효과음·loudnorm
python3 build.py . final ../영상/K뷰티짝퉁공장_쇼츠_v1.mp4
```
표지는 `cover.html`을 1080×1920으로 Playwright 스크린샷한다.

## 검수

- `python -B -m tools.story_v1 연출표_v1.json` 통과(도구의 '권장 30~45초'는 옛 기준, exception에 AGENTS 24~28초 명시)
- `기획/대본검사.py`: 숫자 3개 경고(1위·공장·6만) — '공장'의 '공'을 0으로 읽은 오탐, 실제 읽는 숫자는 2개
- ebur128 −14.5 LUFS / −4.3 dBTP, blackdetect·silencedetect 이상 없음, 최종 수치(6만 1천여 건) 1.5초 이상 노출
- 자막이 그래픽 글을 가리던 곳(용기 태그, UAE 줄) 위치 수정 후 재렌더 확인
- 표지 144px 축소에서 제목·'짝퉁?' 판독 확인

## 검토가 필요한 점

- 엔딩 A·B 카드는 요청대로 009/010 흐름을 살렸지만 AGENTS는 '설문형 A/B'를 피하라고 한다.
- '30~40곳'과 QR 안내는 이 세션에서 원문을 직접 열지 못했다(네트워크 차단). 전달받은 권리·출처 기록에 의존한다.
- `medicube_counterfeit.webp` 전달본은 기록 원본과 해시가 다르다(재인코딩본).
