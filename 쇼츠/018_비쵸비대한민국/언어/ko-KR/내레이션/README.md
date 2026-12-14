# 비쵸비 018편 한국어 내레이션 v1

- 채택 음성: `Bichobi_Leda_v1.wav` — 33.9068초, PCM 16-bit, 24 kHz, mono.
- 생성 원본: `Bichobi_Leda_raw_v1.wav` — 35.20초. 원본은 변경하지 않았다.
- 목소리: Leda / gemini-3.8-flash-tts. 실제 사용 연출은 `leda_v1.json`, 실제 낭독문은 `../대본/낭독문_v1.txt`.
- 기존 원안의 `상자에 대한민국이 적혀` 부분은 실제 확인한 포장에 맞춰 `한국적인 포장이라`로 최소 수정했다. 숫자와 K푸드는 발음대로 적었다.

## 생성과 재현

기존 비공개 음성 저장소의 `Leda narration jobs` 작업을 사용했다. `claude/018-bichobi-ko-1214`에 새 낭독문을 넣어 기존 push 워크플로가 새 WAV만 생성하도록 했다. 기본 브랜치나 다른 편의 대본·음성은 수정하지 않았다. API 키는 기존 Actions 비밀값으로만 사용되고 이 폴더에 저장되지 않는다.

- [생성 실행](https://github.com/jeongminhui/leda-voice-automation/actions/runs/49268958735)
- [생성된 원본 커밋](https://github.com/jeongminhui/leda-voice-automation/commit/83be40d744a41a6cf9d3f41f663bfbf337798607)
- 상세 생성 이력: `generation_v1.json`.
- 편집 재현: 이 폴더에서 `python edit_voice.py`. Python 3, NumPy, FFmpeg가 필요하다.

## 호흡과 속도

실제 파형의 무음 구간에서 4.17~4.27, 16.99~17.24, 25.834~25.934초를 제거했다. 총 0.45초이며, 각 무음의 양 끝에 발음 보호 여유를 남겼다. 이후 음높이를 유지한 1.03배 속도 보정과 앞 0.06초·뒤 0.10초 여유를 적용했다. ASR 타임스탬프 사이의 빈 구간 전체를 무음으로 간주하지 않았다.

최종 측정 음량은 -16.09 LUFS, true peak -2.32 dBTP이다. 생성 원본의 PCM 포화 샘플은 없었다. `audio_edit_v1.json`에 시간·해시·변환 값을 보관했다.

## 검수 범위

Whisper small과 medium으로 문장과 숫자를 대조했다. small의 `1일을`, `시야시` 표기는 medium에서 `1위를`, `씨앗이`로 정상 인식됐다. `낱개`가 `낮게`로 인식된 부분은 한국어 음가가 유사해 표기 오인 가능성이 있으며, 자막은 확정 원고의 `낱개`를 사용한다. 최종 문장별 발화 위치는 `speech_timing_v1.json`, medium 인식 원문은 `Bichobi_Leda_v1_asr.json`에 있다.

Video Tool은 오디오 트랙을 반환했으나 현재 모델에 오디오 입력이 지원되지 않아 직접 청취 완료로 기록하지 않았다. ASR·파형·음량 검수와 사람의 청취 평가는 구분한다. 타임스탬프는 약 ±0.15초 오차를 예상한 편집 기준이다.
