# 003 한국어 v3 재현

이 폴더에서 실행한다. Node.js, Python 3, FFmpeg, ffprobe, curl을 사용한다. 화면은 기존 003 편의 렌더 소스를 바탕으로 만들었다. 이전 편집본의 오디오는 입력하지 않는다.

```bash
npm install --no-save pretendard@1.3.9 playwright@1.62.1
npx playwright install chromium
mkdir -p src/mixkit/hd src/mixkit/audio
for id in 41229 3574 223; do
  curl --fail --location "https://assets.mixkit.co/videos/${id}/${id}-1080.mp4" -o "src/mixkit/hd/${id}.mp4"
done
cp ../../../../렌더소스/src/mixkit/audio/*.mp3 src/mixkit/audio/
sha256sum -c hd.sha256
sha256sum -c audio.sha256
python3 sound.py ../../내레이션/Starbucks_Leda_take01.wav
python3 build.py . media
python3 build.py . audio
node render.js . build/ov all 4
python3 build.py . final build/Starbucks_ko-KR_v3.mp4
```

로컬 렌더에는 Chromium 143.0.7499.0을 사용했다. 설치된 다른 Chromium을 쓸 때는 CHROME_PATH를 실행 파일 경로로 지정한다. 글꼴은 Pretendard 1.3.9다.

## 음성

- [원음](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-001-010.zip)은 [요즘왜떠 Leda 003 실행](https://github.com/jeongminhui/leda-voice-automation/actions/runs/49229113952)에서 받았다. 원문과 연출은 [설정](../../내레이션/leda_v3.json)에 있다.
- 속도는 원음 그대로다. 시작 100ms, 끝 610ms를 추가했다. [배경음 없는 편집본](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-001-010.zip)은 24kHz 단일 채널이다. 다른 테이크를 쓸 때는 sound.py의 끝 처리와 timeline.json을 다시 맞춘다.
- 자막, 화면 전환 및 효과음은 timeline.json 기준이다. 25초부터는 자막 대신 같은 문장을 엔딩에 표시한다. 30fps 기준 843프레임이며 별도 SRT도 있다.
- 음악만 내레이션에 따라 감쇠한다. 음악과 효과음은 기존 원본을 다시 사용한다.
