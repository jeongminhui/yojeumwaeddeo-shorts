# 비쵸비 018 · 한국어 v1 편집 소스

실제 코리아 에디션 자료 사진과 자체 그래픽으로 구성한 1080×1920, 30fps 영상이다. `timeline.json`이 장면과 자막의 시간 기준이다. 최종 낭독 뒤 시간과 문장을 다시 대조하고 렌더한다.

## 준비

Python 3.10 이상, FFmpeg, `requirements.txt`의 라이브러리가 필요하다.

```sh
python -m pip install -r requirements.txt
python prepare.py
python render.py --preview
python render.py --output work/silent.mp4
```

이미 확보한 원자료와 글꼴을 쓸 때:

```sh
python prepare.py --product-file /absolute/path/bichobi-lotte.jpg --packages-file /absolute/path/bichobi-korea.jpg --font-dir /absolute/path/fonts
```

음성을 붙일 때는 별도 믹스가 끝난 WAV를 `--audio`로 지정한다. 원래 음성의 말끝을 유지하도록 타임라인의 종료 시간을 맞춰야 한다. 내레이션 생성이나 음성 속도 변경은 이 스크립트가 수행하지 않는다.

```sh
python render.py --audio ../../내레이션/Bichobi_ko-KR_v1.wav --output ../../영상/Bichobi_ko-KR_v1.mp4
```

## 장면 구성

1. 상품명을 숨긴 여행 가방과 서울역점 범위 표시로 질문을 연다.
2. 비쵸비의 실제 코리아 에디션 패키지로 답한다.
3. 2025년 매출 비중 40%와 월별 판매량 순위를 각각 별도 장면으로 보여준다.
4. 낱개 포장, 한국적 디자인, 선물하기 좋은 가격 특성을 서로 다른 구성으로 설명한다.
5. 2026년 1~10월 과자류 전체 수출 수치와 단위·기간을 함께 제시한다.
6. 여행 선물에서 해외 수요로 연결되는 해설로 끝낸다.

제품 이미지는 설명 구간에 한해 인용한다. 제품명 소개·한국적 포장 장면은 롯데마트 제타의 비쵸비 대한민국125g 제품 사진을 쓰고, 낱개포장 장면은 오리온의 2024년 코리아에디션 보도사진을 쓴다. 두 자료의 크레딧을 장면마다 표시한다. 사진은 실제 서울역점 매대·현재 재고·특정 구매자의 행동을 보여주는 자료가 아니다. 이미지별 파일은 타임라인의 `assets`에서 교체할 수 있다. 외부 원본은 `work/` 캐시에만 두며 `sources.json`에 복원 URL과 SHA-256을 기록한다.

`--preview`는 장면당 JPG와 10컷 콘택트시트를 만든다. `--frame 12.3 --output frame.png`로 특정 시점도 확인할 수 있다. 전체 음성·영상 검수는 최종 MP4를 재생해 별도로 수행한다.
