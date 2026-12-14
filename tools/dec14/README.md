# 020~022 검토본 재생성

Python 3.12, Pillow 13, numpy, scipy, FFmpeg, Noto Sans CJK KR Bold가 필요하다. 다른 폰트는 KR_FONT 경로와 KR_INDEX를 설정한다. 원본 사진은 해당 편 자료기록과 사용 조건을 확인하고 편집/assets에 둔다. 아래 예시의 자료 수집은 기록된 URL과 해시가 일치할 때만 저장한다. 021편은 사진이 없어 이 단계를 생략한다.

```bash
p=쇼츠/020_메가커피컵어묵탕/언어/ko-KR
cp tools/dec14/assets.py "$p/편집/assets.py"
python "$p/편집/assets.py"
python tools/dec14/render.py "$p"
```

다른 편은 p에 해당 폴더를 지정한다. 검토용 파일은 편집 폴더에 생성하고 영상 폴더의 기존 검토본은 유지한다. 내레이션/voice.wav는 44.1 kHz mono PCM16이며 frames.json 합계 × 1470 샘플이다. plan.json의 여섯 번째 항목은 대사·자막·장면 순서로 구성된다. 배경음과 효과음은 프레임 시간에 맞춰 생성한다.
