# 12월 한국어 쇼츠 음성 재편집

원본 브랜치 main, production/dec14-mega-onnuri-skz, production/016-kbeauty-leda-v2, codex/017-happymeal-v8, codex/012-kbeauty-narrated 의 Git blob을 inputs.json에서 참조한다. 합성 원본은 각 편의 내레이션 폴더에 보존한다. Leda 연출은 각 편의 편집 JSON에 기록했다. 배경음은 render.py의 자체 합성 코드와 마침음이다.

Python 3, OpenCV, Pillow, NumPy, SciPy, FFmpeg, Noto Sans CJK Bold TTC를 쓴다. 이 폴더에서 아래 명령을 실행한다.

```sh
python prepare.py
python render.py
python qa.py mega tax Onnuri skz happy device beauty2 beauty3 weather
```

plan.json 항목은 순서대로 음높이 유지 배속, 원음 기준 자막 시작 초, 기존 영상의 사용 구간, 강조 문구다. out 폴더에 음원 믹스, MP4와 SRT를 만든다. 기존 영상과 음원은 보존한다. QA 출력은 영상과 음성의 길이, RMS와 피크(dBFS), 발화 신호 구간의 근사치, 최대 간격과 초당 대본 음절 수다. 공개 여부는 Studio에서 확인한다.
