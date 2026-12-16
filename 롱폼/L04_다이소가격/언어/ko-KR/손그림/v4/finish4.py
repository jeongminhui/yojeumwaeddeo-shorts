"""다섯 구간을 이어 붙이고 mix4.wav를 얹는다. 자막 SRT와 검수 이미지를 함께 만든다."""
from pathlib import Path
import subprocess, os, json, hashlib, re
F = os.getenv('FFMPEG', 'ffmpeg')
D = json.loads(Path('timing.json').read_text('utf8'))
movie = '../../영상/L04_ko-KR_v4.mp4'
def run(*a):
    c = subprocess.run([F, '-nostdin', '-hide_banner', '-y', *a], capture_output=True)
    log = c.stderr.decode('utf8', 'replace')
    if c.returncode: raise RuntimeError(log[-1200:])
    return log
Path('parts.txt').write_text(''.join(f"file 'part{i}.mp4'\n" for i in range(5)), 'ascii')
run('-f', 'concat', '-safe', '0', '-i', 'parts.txt', '-i', 'mix4.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', movie)
def stamp(t):
    s = round(t * 1000); return f'{s//3600000:02}:{s//60000%60:02}:{s//1000%60:02},{s%1000:03}'
Path('../../자막/L04_ko-KR_v4.srt').write_text(''.join(f'{i+1}\n{stamp(a)} --> {stamp(b)}\n{c}\n\n' for i, (a, b, c) in enumerate(D['cue'])), 'utf8')
log = run('-nostats', '-i', movie, '-vf', 'freezedetect=n=-60dB:d=4', '-af', 'ebur128=peak=true', '-map', '0:v:0', '-map', '0:a:0', '-f', 'null', '-')
print([r for r in log.splitlines() if 'freeze_start' in r][:5])
print(log[-420:])
print('sha256', hashlib.sha256(Path(movie).read_bytes()).hexdigest())
