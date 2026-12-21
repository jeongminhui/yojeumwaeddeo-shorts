# 038 소비자물가개편 · 챗GPT 구독료가 나라 물가에 들어온 이유

[4A 장면표](038_storyboard_4x4.png) · [레이어와 시점](scenes_4a.json) · [4A 승인](stills_4a/still_review_v1.json) · [본편 검수 시트](contact_4b.png) · [표지](cover.png) · [기술 측정](technical_4b.json) · [자체 검수](review_4b.json)

4A 승인 커밋 `d1de33b`에서 이어진 4B 제작본이다. [게시정보](게시정보.json)의 공개 범위는 비공개이며, 2026-12-21 게이트 5 승인(정민희)으로 `upload_approved`를 true로 갱신했다. 기록된 해시·용량·음량은 로컬 재현 렌더(FFmpeg n9.0.2) 기준이고, Codex 샌드박스(FFmpeg 7.1.5) 렌더와는 MP4 인코딩 바이트만 다르다(원화 461장·5스템·표지·검수 시트 해시는 동일, 음량 −13.96 LUFS).

## 4B 본편

| 항목 | 결과 |
|---|---|
| 파일 | `038_consumer_price_basket_ko-KR_v2.mp4` · 28,521,317바이트 |
| 영상 | H.264 1080×1920 · 30fps · 922프레임 · 30.733초 |
| 작화 | 15fps 461장 · 13컷 · 독립 레이어 318개 · 자막 19개 |
| 음향 | AAC 48kHz 스테레오 · −13.94 LUFS · −1.76 dBTP |
| 표지 | 마라탕에 / 챗GPT까지? · 11월 물가상승률 2.7% → 2.8% |

`layers_4a.frame`은 대표 포즈를 그린다. `animate`는 각 컷의 손·소매·소품에 같은 좌표계를 적용하고 시선과 표정을 따로 그린다. 자막과 출처는 원화에 한 번만 합성한다. 81·176·332·454번 원화는 승인 스틸과 RGB가 같다. 엔딩은 세 친구와 질문 배너, 왜콩의 윙크로 닫는다.

Kore 원음과 `voice_pcm()`은 4A 승인본 그대로다. 183번 반응 구간의 승인 PCM RMS가 0.004663이므로 믹스에서 해설 전 구간을 −2.0 dB로 맞췄다. 공통 렌더러의 `voice_fader_db` 기본값은 0이다. 4A 검사는 원래 PCM을 대조하고 반응 구간 검사는 믹스에 쓰인 음성으로 수행한다. 89·183번의 해설 스템 RMS는 각각 0.000330·0.003693이다.

120 BPM 반주를 해설 대비 −19 dB로 설정하고 발화 시 최대 7 dB 낮춘다. 두 반응 직전 80 ms부터 직후 220 ms까지, 10컷 직전 19.80~20.00초에 반주를 비웠다. 반응음 2개와 접촉음 13개는 각각 별도 트랙이다. 최종 AAC는 믹스 양 채널에 +4.6 dB를 적용했다.

## 재현과 대조

저장소 루트에서 Python 3.12, `tools/handdrawn_v3/requirements.txt`, FFmpeg·ffprobe를 사용한다. 이번 렌더는 Pillow 13.0.0과 FFmpeg 7.1.5를 사용했다. [연출표](story_v2.json)에 지정된 원음 `work/038_kore_narration_v2.wav`와 새 출력 폴더가 필요하다. 기존 렌더를 보존하려면 다른 출력 경로를 쓴다.

```sh
E=쇼츠/038_소비자물가개편
O=work/038_v2_final
python -B -m tools.story_v1 "$E/story_v2.json"
python -B 기획/대본검사.py "$E/story_v2.json" --strict
python -B "$E/verify_4a.py"
python -B "$E/render_4b.py" "$O"
python -B "$E/verify_4b.py" "$O"
```

`render_4b.py`가 원화·5개 WAV·중간본·본편·표지 4종·렌더 기록·게시정보를 만든다. `verify_4b.py`가 본편에서 검수 시트와 기술 기록을 만든다. 원화·음원·동영상은 작업 폴더에만 둔다.

4B 자체 검수에서 026 v2는 보관 음성과 저장소 코드로 재현해 비교했다. 게시본과 재현본의 해시는 [검수표](review_4b.json)에 구분했다. 음향 검수는 전 구간 한국어 자동 인식과 채널별 신호 측정에 한한다.

같은 해시의 제작본을 다시 검사할 때는 해당 검수표를 출력 폴더에 두고 아래 명령을 실행한다. 파일이나 제목이 달라지면 새 검수가 필요하다.

```sh
python -B tools/handdrawn_v3/gate.py "$O/게시정보.json"
```
