# L04 v2 재현

원본과 출력이 다른 경로에 놓이도록 저장소 외부의 새 디렉터리를 지정한다. 상용 배포 조건을 확인한 Pexels 27개와 독일 게른하임 공방의 CC BY 영상 3개를 다운로드하고 체크섬을 대조한다. 사진 세 원본은 프로젝트 내의 프록시를 사용한다. 제3자 스톡 원본은 저장소에 포함하지 않는다.

- Linux, Python 3.12, Pillow, NumPy, SciPy, FFmpeg/ffprobe, libx264, libfluidsynth.so.3, TimGM6mb.sf2, Noto Sans CJK. 패키지 경로는 Debian 기준이다.
- 기존 L04 한국어 내레이션 4개, 편집 타임라인 v1, 다이소 매장 사진 pcc51~53을 읽는다. 기존 v1의 입력 대본·녹음·썸네일은 그대로 쓴다.
- plan.py가 본편 시간과 원본 시각을 연결하고 film.py가 영상과 설명 그래픽을 합성한다. score.py는 해당 장면에 맞춰 직접 작곡한 반주, mix.py는 공방 현장음과 합성 효과음, 덕킹과 믹스를 맡는다. 음향 시각표는 초 단위 시작점, 종류, 지속 시간, 소스별 레벨 순이다.
- 완성 MP4를 다시 디코딩하고 이미지와 음량, 원고와 자막, 편집 원본의 중복 여부를 점검한다. 실행 환경별 인코딩 차이가 있으므로 재출력 파일은 새 버전에서 따로 검증한다. 업로드를 실행하는 코드는 포함하지 않는다.

```bash
python3 -B tools/l04v2/render_v2.py /tmp/l04v2-review
python3 -B tools/longform/video_audit.py /tmp/l04v2-review/timeline_v2.json tools/l04v2/manifest.json
```

[본편 이력](../../롱폼/L04_다이소가격/README.md) · [참고 구조](../../기획/시장노트/롱폼_가격해설_20261215.md) · [소스 이용 기록](../../롱폼/L04_다이소가격/공통/라이선스_출처_v2.md)
