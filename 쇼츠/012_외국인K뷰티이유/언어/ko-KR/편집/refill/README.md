# 크림 한 통 편 재현

Python 3, numpy, scipy, Pillow, opencv-python, ffmpeg(libx264), curl을 준비한다. 이 폴더에서 실행한다.

```bash
python ../prepare.py
mkdir -p cut
ln -sfn ../assets assets
cp ../../내레이션/KBeauty_refill_Leda.wav voice.wav
python mix.py
python render.py --test
python render.py
```

- 음성은 [Leda 제작 기록](https://github.com/jeongminhui/leda-voice-automation/commit/d8e28a8ed2683e5757ba3c909ddec97e0c4a085f)의 한국어 원음이다. mix.py에서 15.30~17.64초의 연결 문장을 덜어냈다. 재생 속도는 원속이다.
- jar.py에서 직접 그린 크림 통을 render.py에서 합성한다. 실사용자 발언이나 통계 대신 예시 장면으로 처리했다. 영상 자막과 별도 SRT는 14구간이다.
- cut/KBeauty_refill.mp4는 1080×1920, 30fps, 672프레임, 22.4초다. 최종본은 -14.2 LUFS, -2.5 dBTP다.
- SHA-256 `08d7632d7fafb3e64bc260800401d1d7e999c0887c30c307c94dbafd482dc0d3`
