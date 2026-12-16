# 손그림 애니메이션 쇼츠

실사 쇼츠와 별도로 선택할 수 있는 9:16 손그림 스타일이다. [026 고추참치 편](../../../쇼츠/026_카디비고추참치/언어/ko-KR/손그림/README.md)에서 실제 그림, 목소리 편집, 음악과 효과음을 확인할 수 있다.

## 화면과 소리

- 따뜻한 종이색 바탕에 짙고 살짝 흔들리는 선을 쓴다. 사물에 손을 뻗는 순간, 동작, 표정이 바뀌는 순간을 나눠 그린다. 예를 들어 첫 장면에 한입만 먹겠다던 캐릭터가 마지막에 새 캔을 끌어안는다.
- 1080×1920 그림을 초당 15장 그리고 30fps로 출력한다. 대사와 강조어는 그림에 넣고 실사 템플릿의 자막과 진행 바는 겹쳐 올리지 않는다.
- [profile.json](profile.json)에 손그림용 Leda 연출, 색상과 글꼴, 음향 값을 모았다. 주요 동작 뒤에는 짧게 쉬어 효과음과 반응이 들리게 한다. 목소리가 들어오면 반주를 최대 3.7dB 낮춘다. 최종 음량 목표는 -14.5 LUFS, 트루 피크 상한은 -1.1 dBTP다.
- 026의 음정, 발화 강세, 쉼의 위치와 효과음 시점은 그 편의 녹음과 그림에 맞춰져 있다. 다른 편에서는 새 장면에 맞게 정한다.

## 사용법

저장소 루트에서 실행한다. 두 음성 도구 모두 `--style handdrawn`을 지정한 쇼츠에만 연출을 더한다. 옵션을 생략하면 종전 음성을 사용한다. 첫 명령은 원격 설정을 확인한다. 녹음이 필요할 때만 두 번째 명령으로 합성한다.

~~~sh
python tools/narrate.py 낭독문.txt --format shorts --style handdrawn --preview
python tools/narrate.py 낭독문.txt 새녹음.wav --format shorts --style handdrawn --direction "마지막 한마디는 웃으며 짧게."
~~~

로컬 합성 도구를 사용할 때는 `python 기획/새쇼츠/make_narration.py 낭독문.txt 새녹음.wav --style handdrawn`으로 같은 연출을 보낸다.

장면별 PNG를 0000.png부터 빠짐없이 저장하고, 음성·음악·효과음을 섞은 PCM WAV를 준비한다. [render.py](render.py)는 그림 번호와 크기, 길이를 확인한 뒤 FFmpeg로 묶는다. 음량은 최종 MP4에서 따로 측정한다.

~~~sh
python 기획/새쇼츠/손그림/render.py art mix.wav 손그림.mp4
python tools/test_handdrawn.py
~~~
