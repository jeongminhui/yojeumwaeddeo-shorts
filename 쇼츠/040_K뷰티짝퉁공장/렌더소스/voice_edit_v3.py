#!/usr/bin/env python3
"""v3 내레이션: Leda 한 테이크(take05)를 1.0배 그대로 두고 문장 사이 긴 쉼만 줄인다. 테이크 이어 붙이기 없음.

take05 = jeongminhui/leda-voice-automation channel-narration run 50715926016 attempt 6 (v3 대본 전체 한 번에 낭독).
지울 구간은 silencedetect(-40dB, 0.2초) 실측 무음 안에서 말끝 0.12초·다음 말 앞 0.08초를 남긴 가운데. 10ms 교차 페이드.
usage: voice_edit_v3.py [workdir]   (생략하면 이 스크립트가 있는 폴더)
"""
import json, os, subprocess, sys

W = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)))
V = os.path.join(W, 'src', 'voice')
SRC = os.path.join(V, 'leda_take05_raw.wav')
OUT = os.path.join(V, 'narration_v3.wav')
CUTS = [(4.478, 4.839), (13.150, 13.236), (19.676, 19.947), (23.322, 23.960), (27.196, 27.314)]


def mapt(t):
    s = 0.0
    for a, b in CUTS:
        if t >= b:
            s += b - a
        elif t > a:
            return a - s
    return t - s


def main():
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', SRC]))
    keep, prev = [], 0.0
    for a, b in CUTS:
        keep.append((prev, a)); prev = b
    keep.append((prev, dur))
    chains = [f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS[p{k}]" for k, (a, b) in enumerate(keep)]
    cur = 'p0'
    for k in range(1, len(keep)):
        chains.append(f"[{cur}][p{k}]acrossfade=d=0.01:c1=tri:c2=tri[x{k}]"); cur = f'x{k}'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-filter_complex', ';'.join(chains),
                    '-map', f'[{cur}]', '-ar', '48000', '-ac', '1', OUT], check=True)
    words = json.load(open(os.path.join(V, 'leda_take05_words_raw.json'), encoding='utf-8'))
    json.dump([[round(mapt(a), 3), round(mapt(b), 3), w] for a, b, w in words],
              open(os.path.join(V, 'narration_v3_words.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(OUT, subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', OUT]).decode().strip())


if __name__ == '__main__':
    main()
