# 012 한국어 편집 재현

완성본은 [영상](../영상), 한국어 Leda 원음과 공백을 조정한 파일은 [내레이션](../내레이션)에 있다. 기존 WAV를 사용하면 음성을 새로 합성할 필요가 없다.

## 준비

저장소를 내려받고 이 폴더에서 실행한다. Python 3.12, FFmpeg·FFprobe, curl, Node와 Chromium이 필요하다. 소스 원본을 내려받는 과정에서 [자료별 이용 범위](../../../공통/추가판_출처.md)를 확인한다. 주소·SHA-256·비디오 라이선스 페이지는 [assets.json](assets.json)에 있다. 파일 지문이 다르면 받아 온 원본을 비교한 뒤 계속한다.

```sh
python -m pip install -r requirements.txt
npm install
npx playwright install chromium
python prepare.py
python mix.py
python v2/build.py v2 media
node v2/render.js v2 v2/build/ov all 4
python v2/build.py v2 final ../영상/KBeauty_ko-KR_v2.mp4
python v3/render.py --preview
python v3/render.py
python check.py
```

- 시스템 Chromium은 CHROMIUM_PATH로 지정할 수 있다. 제작 시 Chromium 158, Playwright 1.62.1을 사용했다. Windows에서 curl 실행 파일은 PATH에 둔다.
- 음원은 012 구버전 렌더소스에 들어 있는 파일을 사용한다. mix.py가 두 timeline.json의 edits에 기록한 구간만 덜어낸 뒤 시작·끝을 짧게 다듬고 배경음을 낮춘다. 편집한 음성과 SRT를 함께 쓴다. v2/build.py의 단독 audio 단계는 구버전용이다.
- v2는 012의 초기 렌더러와 레이아웃을 사용했다. 재생성 시 v2/build/ov 폴더에 다른 버전의 프레임을 섞지 않는다. v3의 실제 장면 구간은 render.py의 frame 함수에 있다. 자막·효과음·음성 편집점은 각 timeline.json에서 초 단위로 바꾼다.
- check.py가 내보낸 두 영상의 전체 프레임을 디코딩하고 화면 크기와 길이, 오디오, 자막 공백, 음량과 피크를 검사한다. 검수용 장면 모음은 완성된 MP4에서 뽑는다. 플랫폼·인코더 버전에 따라 재렌더한 파일의 해시는 달라질 수 있다.
