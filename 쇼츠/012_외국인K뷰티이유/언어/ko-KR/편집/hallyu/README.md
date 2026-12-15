# 한류와 제품력

원음은 [Leda 녹음 프로젝트](https://github.com/jeongminhui/leda-voice-automation/tree/claude/012-kbeauty-hallyu-1215/jobs)에서 생성했다. 음성 속도는 1.0배로 두고 긴 호흡만 정리했다. 15.40초부터 휴대폰으로 촬영하는 장면과 시트 마스크를 착용하는 장면을 잇고 18.43초에 첫 인물로 돌아온다.

## 재현

Python 3, scipy, numpy, opencv-python, Pillow, curl, ffmpeg(libx264)를 갖춘 환경에서 이 폴더를 기준으로 실행한다.

```bash
python ../prepare.py
mkdir -p cut
ln -sfn ../assets assets
cp ../../내레이션/KBeauty_hallyu_Leda.wav voice.wav
python mix.py
python render.py --test
python render.py
```

## 출처와 검수

[기사, Mixkit 원본 및 라이선스](../../../../공통/추가판_출처.md)를 참조한다. 출하 기간은 보도에 나온 제조사 사례이고, 엔딩은 편집자의 해석이다. 자료화면은 특정 제품이나 실제 고객을 나타내지 않는다.

| 시간(초) | Mixkit ID 또는 제작 방식 |
| --- | --- |
| 0–3.07 | 51177 |
| 3.07–6.60 | 51185 |
| 6.60–9.23 | 4719 |
| 9.23–12.13 | 자체 기간 그래픽 |
| 12.13–13.40 | 50406 |
| 13.40–15.40 | 42129 및 자체 검색창 |
| 15.40–16.83 | 50410 |
| 16.83–18.43 | 50412 |
| 18.43–21.80 | 51177 |

음악 983, 효과음 3005, 166, 2568, 2364, 1464. 완성본 1080×1920 30fps 654프레임, 음량 -14.3 LUFS, 피크 -2.9 dBTP. 한국어 자막 14구간. SHA-256 `39f5c908d914c421b8e0d82bb49014181eb7cbc6d804392a94a411a592cf6439`.
