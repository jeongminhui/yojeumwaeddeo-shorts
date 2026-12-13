# 017 B안 렌더 소스 (Claude 제안 대본, 실사 최대)

A안 `../렌더소스/`의 엔진(`build.py`·`render.js`)을 그대로 쓰고, 화면(`overlay.html`)과 타임라인(`make_timeline.py`)만 B안용으로 바꿨다.

- v1(22.5초, 그래픽 g1·g2·g3 중심): 실사를 더 넣으라는 요청으로 v2로 대체
- v2(23.4초): 그래픽은 숫자가 꼭 필요한 g1·g3만, 나머지는 실사(밤 맥도날드·치이카와 래핑 열차/트램·중고 쇼핑 휴대폰·실제 대기 줄·서울 비 오는 거리). `overlay.html`의 g2는 남아 있지만 쓰지 않음
- v3(20.5초): v2에서 마지막 경험 질문 컷(서울 비 오는 거리)을 빼고 17일 그래픽(g3b)에서 끝냄
- v4(22.5초): 치이카와 사진 두 장을 2.6·2.4초로 늘리고 캐릭터 쪽으로 바짝 크롭(확대 1.03배)
- v5(25.4초): v2 구성(마지막 경험 질문 컷) 복귀 + v4 사진 처리
- v6(29.5초, 현재): AI 내레이션(`make_voice_tts.py`, edge-tts ko-KR-SunHiNeural +10%) → `src/voice/cuts.json` 시점에 컷·자막을 맞춤. 음악 -3dB + 약한 덕킹

## 소스 받기 (git에 안 올림)

```bash
mkdir -p src/mixkit/hd src/photo
for i in 4331 42136; do curl -L -o src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-1080.mp4; done
curl -L -o src/mixkit/hd/px6229548.mp4  https://videos.pexels.com/video-files/6229548/6229548-hd_1920_1080_25fps.mp4
curl -L -o /tmp/19193257.mp4 https://videos.pexels.com/video-files/19193257/19193257-hd_1080_1920_30fps.mp4
ffmpeg -y -i /tmp/19193257.mp4 -vf "eq=gamma=1.35:brightness=0.02:saturation=1.1" -c:v libx264 -crf 15 -an src/mixkit/hd/px19193257.mp4
# 사진: 위키미디어 공용(upload.wikimedia.org 썸네일 경로). 출처·라이선스는 ../라이선스_출처.md M08·M10
python3 photo2clip.py src/photo/tram.jpg p_tram .40 .70 .44 3 1.03
python3 photo2clip.py src/photo/hankyu.jpg p_hankyu .44 .62 .46 3 1.03
```

음악·효과음(`src/mixkit/audio/`)은 A안과 같다.

## 렌더·검수

```bash
# 내레이션(edge-tts가 깔린 python, 네트워크 speech.platform.bing.com) — 이미 있으면 생략
python3 -m venv /tmp/tts && /tmp/tts/bin/pip install edge-tts certifi && /tmp/tts/bin/python make_voice_tts.py
python3 make_timeline.py && python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/치이카와해피밀_쇼츠_B안_v6_내레이션.mp4
cd ../../.. && python3 -B 기획/쇼츠편집검수.py 쇼츠/017_치이카와해피밀/렌더소스_B안/timeline.json --cta-start 26.567 --graph-ready g1=2.46 --graph-ready g3=0.84 --graph-ready g3b=0.4 --answer "치이카와" --reveal-at 4.167
```
