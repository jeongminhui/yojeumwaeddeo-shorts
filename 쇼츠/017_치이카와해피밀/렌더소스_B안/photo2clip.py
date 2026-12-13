#!/usr/bin/env python3
"""실사 사진 → 1080×960 짧은 클립(가운데로 천천히 확대). build.py가 일반 클립처럼 쓴다.

python3 photo2clip.py <사진> <출력 id> <cx 0~1> <cy 0~1> <창 너비 비율 0~1> [초=6] [확대=1.08]
- cx, cy: 보여 줄 부분의 가운데(사진 비율 좌표)
- 창 너비 비율: 사진 너비 중 화면에 담을 비율(작을수록 크게 확대)
출력: src/mixkit/hd/<id>.mp4 (git에 안 올림 — 원본 사진 URL·라이선스는 ../라이선스_출처.md)
"""
import subprocess
import sys

src, oid = sys.argv[1], sys.argv[2]
cx, cy, wr = map(float, sys.argv[3:6])
sec = float(sys.argv[6]) if len(sys.argv) > 6 else 6.0
zoom = float(sys.argv[7]) if len(sys.argv) > 7 else 1.08
FPS, W, H = 30, 1080, 960
w, h = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height',
                                          '-of', 'csv=p=0', src]).decode().strip().split(','))
cw = w * wr
ch = cw * H / W
if ch > h:
    ch, cw = h, h * W / H
x0 = max(0, min(w - cw, cx * w - cw / 2))
y0 = max(0, min(h - ch, cy * h - ch / 2))
n = int(sec * FPS)
vf = (f"crop={int(cw)}:{int(ch)}:{int(x0)}:{int(y0)},scale={W * 2}:{H * 2}:flags=lanczos,"
      f"zoompan=z='1+({zoom}-1)*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s={W}x{H}:fps={FPS},"
      f"setsar=1,format=yuv420p")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', src, '-vf', vf, '-frames:v', str(n),
                '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', f'src/mixkit/hd/{oid}.mp4'], check=True)
print('ok', oid, f'{sec}s', f'crop {int(cw)}x{int(ch)} @ {int(x0)},{int(y0)}')
