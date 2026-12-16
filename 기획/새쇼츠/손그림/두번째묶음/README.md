# 왜콩과 덥석의 소비 이야기

023 바나나 라떼, 024 동묘 패딩, 025 편의점 플래터, 027 대만 K뷰티의 한국어 손그림 v1. 026편은 기존 공개본을 유지하며 별도 표지를 준비했다.

Python 3.14, Pillow, NumPy, FFmpeg 9.x로 제작했다. 각 편은 초당 15장씩 새로 그린 뒤 30fps로 내보낸다. 헤드라인과 그림은 첫 프레임부터 함께 나오고, 하단 문장은 이전 편집본의 실제 발화를 따른다. 원본 목소리와 자막은 저장소에서 복사하며 수정하지 않는다.

빈 작업 폴더에서 아래 순서대로 실행한다. Jua-Regular.ttf와 Gaegu-Bold.ttf를 작업 폴더에 준비하거나 INK_FONTS로 해당 폴더를 지정한다. FFmpeg 실행 파일 경로는 FFMPEG로 지정할 수 있다.

~~~sh
python -m pip install Pillow numpy
src="/path/to/yojeumwaeddeo-shorts/기획/새쇼츠/손그림/두번째묶음"
python "$src/prepare.py"
python "$src/make.py" sheet 23 24 25 27
python "$src/make.py" render 23 24 25 27
python "$src/verify.py" 23 24 25 27
~~~

[주아](https://github.com/google/fonts/tree/main/ofl/jua)와 [개구쟁이](https://github.com/google/fonts/tree/main/ofl/gaegu)는 SIL OFL 글꼴이다. 캐릭터는 요즘왜떠의 [기존 시안](../캐릭터/README.md)을 바탕으로 매 장면에 맞게 그렸다. 배경음악과 효과음은 score.py에서 음을 합성한다. 새 영상에 기존 실사 사진, 영상, 음원 샘플은 넣지 않았다.

검사 항목은 H.264, 크기, 30fps, 전체 프레임 디코딩, 움직임이 멈춘 구간, 자막 겹침, 음량과 트루 피크다. 각 편의 손그림 폴더에서 첫 7초와 후반을 포함한 인코딩본의 표본 24장을 볼 수 있다. 재인코딩 시 버전에 따라 해시는 달라질 수 있다.
