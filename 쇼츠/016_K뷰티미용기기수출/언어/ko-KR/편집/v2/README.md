# 016 한국어 v2 재현

019 원이 도시락 v3의 실제 녹음에 사용한 Gemini 3.8 Flash TTS Leda 설정을 기준으로 두 번 녹음했다. 첫 번째는 같은 기본 설정, 두 번째는 요즘왜떠 공통 연출과 숫자·핵심어 강세를 더했다. 수출액 두 개와 순위 발음이 또렷한 두 번째를 채택했다. 채널 공통 설정은 유지했다.

- [첫 번째 작업](https://github.com/jeongminhui/leda-voice-automation/actions/runs/49227199970) · 37.96초 · [낭독문](../../보관/take01.txt) · [설정](../../보관/take01.json)
- [채택 작업](https://github.com/jeongminhui/leda-voice-automation/actions/runs/49227952164) · 41.06초 · [입력](../../대본/take02.txt) · [설정](../../내레이션/take02.json)
- 24kHz 모노 녹음에서 일곱 구간 총 3.46초의 쉼을 줄이고 끝에 0.20초를 남겼다. 배속은 1.0배다. 음악의 볼륨을 말소리에 맞춰 낮추고 효과음을 그래픽과 동기화했다.
- MP4 1080×1920, 30fps, 1,134프레임, 37.80초. AAC 48kHz 스테레오, -14.04 LUFS, 최대 -1.45 dBTP. 자막 19개. 34.9초부터 효과를 묻고 36.23초에 마지막 문구를 보여준다.
- MP4 SHA-256 `13ac0b709afe01737205b46fbe350c1dab26c7aca24bb18c49de434a885417da`

## 다시 만들기

이 디렉터리에서 Bash로 실행한다. Python 3, FFmpeg 7, Node.js 22 이상, npm, curl 및 sha256sum을 사용한다. 재합성할 필요 없이 저장한 WAV를 쓴다. 실사 원본은 [소스 기록](../../../../라이선스_출처.md)의 이용 조건을 확인한 후 내려받는다. 외부 원본 해시가 다르면 같은 파일을 확보한다. 기존 설치된 Chromium을 쓸 때는 CHROMIUM_PATH 환경 변수에 실행 파일의 절대 경로를 지정하면 된다.

```bash
set -e
work=$(mktemp -d)
cp timeline.json hd.sha256 build.py mix.py render.js "$work/"
cp ../../../../렌더소스/overlay.html "$work/"
mkdir -p "$work/src/voice" "$work/src/mixkit/hd"
cp -R ../../../../렌더소스/src/mixkit/audio "$work/src/mixkit/"
cp ../../내레이션/KBeauty_Leda_take02.wav "$work/src/voice/"
cd "$work"
npm install --no-save --ignore-scripts playwright@1.62.1 pretendard@1.3.9
if [ -z "$CHROMIUM_PATH" ]; then npx playwright install chromium; fi
for id in 50422 52163 42133 50426 51170; do
  curl -fsSL -o "src/mixkit/hd/$id.mp4" "https://assets.mixkit.co/videos/$id/$id-1080.mp4"
done
sha256sum -c hd.sha256
python3 build.py . media
node render.js . build/ov all 5
python3 mix.py
python3 build.py . final KBeauty_ko-KR_v2.mp4
ffprobe -v error -show_entries stream=codec_name,nb_frames,duration KBeauty_ko-KR_v2.mp4
```

v1의 배경음만 만드는 명령은 생략하고 mix.py가 마스터 오디오, 무배경 음성, SRT를 함께 만든다. 시각 효과가 멈춘 구간의 투명 레이어만 재사용하고 배경 영상은 계속 재생한다.
