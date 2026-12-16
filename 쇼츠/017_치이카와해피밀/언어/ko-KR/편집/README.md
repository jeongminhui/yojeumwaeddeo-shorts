# 치이카와 해피밀 · 한국어 v8

영상은 2026년 12월 14일 기준이다. 12월 17일 이후에는 2차 출시일을 말하는 시제와 실제 판매 상황을 확인한 뒤 음성·화면·설명을 갱신한다.

## 편집한 내용

- B안 v7 Leda 원음 중 1~4번과 6~9번을 사용했다. 5번은 중고 매물의 호가와 실거래가가 혼동될 수 있어 덜어냈다. [낭독문](../대본/narration_v8.txt)과 [자막](../자막/HappyMeal_v8.srt)에 반영했다.
- 첫 문장은 1.085배, 다음 두 문장은 각각 1.062배와 1.055배로 맞췄다. 음높이를 유지하며 각 구간의 여백을 줄였다. 문장별 타이밍과 속도는 [timeline.json](timeline.json)의 segments에 원래 문장 번호, 편집 시작·종료 초, 원음 시작·종료 초, 배속 순으로 기록했다.
- 원고의 한글 음절 수를 공백 포함 재생 시간으로 나누면 원음은 154음절 / 31.51초, 속도 참고용 019 CU 원이 도시락은 138음절 / 27.43초, 편집본은 138음절 / 25.20초다. 개별 단어의 발음 길이는 다르다.
- 오프닝 세트 → 빗속 대기 줄 → 상자와 증정품 → 일부 매장의 품절 → 4종씩 두 차례 출시 → 한정판 구매 경험을 묻는 순서다. 거리는 특정 지점이나 실제 현장 사진이 아닌 자체 제작 미니어처다. 증정품은 선물 상자로 표현했다.
- 상단에 3D 재구성을 표시했고, 가격과 출시일은 말하는 시점에 맞췄다. 자막은 영상에 넣었고 19개 구간의 SRT도 따로 보관했다. [15장 미리보기](../미리보기/preview.jpg)에서 컷 구성을 볼 수 있다.

## 입력 및 출처

| 항목 | 자료 |
|---|---|
| 내레이션 | [기존 Leda 원음](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-011-020.zip) · Git 객체 `37ba618ba9f8ec15e89b6a5862603051a9c7e6e9` · 한국어 48 kHz 모노 |
| 배경음악 | [기존 Mixkit 음원](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-011-020.zip) · Git 객체 `43ada4c221c9eb095efcaf84ce4fd3a4f7f7529e` · [Mixkit Stock Music Free License](https://mixkit.co/license/modal/musicFree/) · 원음 0.49초부터 25.20초 사용 |
| 화면과 효과음 | sets.py의 자체 제작 3D 모델, edit.cjs의 자막·비·도형·일정 그래픽, sound.py의 차임·빗소리·타격음. 외부 사진과 스톡 영상은 사용하지 않았다. |
| 국내 출시와 세트 구성 | [프라임경제, 12월 11일](https://www.newsprime.co.kr/news/article/?no=758904) |
| 새벽 대기와 품절 및 2차 출시 | [머니투데이, 12월 13일](https://www.mt.co.kr/living/2026/12/13/2026121113543556110) · [기존 자료 조사](../../../라이선스_출처.md) |

## 다시 만들기

이 폴더에서 실행한다. Linux에서 Blender 4.3.2 Cycles CPU, Python 3 및 NumPy 2.3.5, Node.js 24, FFmpeg 7.1.6을 사용했다. sets.py는 Liberation Sans Bold, edit.cjs는 Noto Sans CJK Bold, Inter Bold, DM Mono Regular를 읽는다. 설치 경로가 다르면 해당 파일의 폰트 경로를 맞춘다.

```bash
npm install
SAMPLES=32 blender -b -t 8 -P sets.py -- food
SAMPLES=22 blender -b -t 4 -P sets.py -- food onlyLunch
SAMPLES=19 blender -b -t 6 -P sets.py -- street
SAMPLES=19 blender -b -t 7 -P sets.py -- toys
python3 sound.py
bash export.sh
```

sound.py는 기본적으로 이 편의 렌더소스_B안에서 원음과 음악을 읽는다. 다른 위치의 파일을 쓰려면 첫 인수에 내레이션 WAV, 두 번째 인수에 음악 MP3를 넣는다. 스크립트가 편집 폴더에 만든 결과물을 검수한 뒤 대본·내레이션·자막·영상·미리보기 폴더에 버전별로 보관한다. 3D 장면을 다시 렌더하면 렌더 환경과 소품 위치 미세 조정에 따라 픽셀 단위 차이가 생길 수 있다. 정확한 배포본은 아래 체크섬으로 확인한다.

## 검수 기록

- H.264 / 1080×1920 / 30 fps / BT.709 / 756프레임 / 25.2초. AAC 스테레오 48 kHz. 통합 음량 −14.0 LUFS, 피크 −3.4 dBFS.
- 자막 19구간의 시작·종료·내용을 영상 타임라인과 대조했다. 마지막 자막은 25.200초에 끝난다.
- [MP4](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-011-020.zip) SHA-256 `793e1f1b1897714977f634a2f4e0e5feef6c23ae844f332b8d4fade0f2f92f09`
- [내레이션](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-011-020.zip) SHA-256 `8d0d52d8647561345b52ce2bbae277e9a1cc46856e189c5f5e97659ead505368`
