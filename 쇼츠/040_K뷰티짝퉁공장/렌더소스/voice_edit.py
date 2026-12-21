#!/usr/bin/env python3
"""Leda 원음(1.0배)에서 문장 사이 긴 숨 구간만 줄여 narration_v1.wav를 만든다.

말소리는 자르지 않는다: 각 무음 구간 앞쪽 0.12초(말끝 여유), 뒤쪽 0.08초(다음 말 시작 여유)를 남기고
가운데만 지운 뒤 10ms 교차 페이드로 잇는다. 단어 시점(words)도 같은 규칙으로 옮긴다.
usage: voice_edit.py [workdir]   (생략하면 이 스크립트가 있는 폴더)
"""
import json, os, subprocess, sys

W = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(W, 'src', 'voice', 'leda_take02_raw.wav')
OUT = os.path.join(W, 'src', 'voice', 'narration_v1.wav')
# (지울 구간 시작, 끝) — 원음 기준 초. silencedetect -40dB 실측 구간에서 앞 0.12 / 뒤 0.08 남김
CUTS = [(3.414, 3.914), (10.189, 10.317), (17.381, 17.920), (19.968, 20.067), (23.708, 23.937), (26.795, 27.128)]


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
    chains, labs = [], []
    for k, (a, b) in enumerate(keep):
        chains.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS[p{k}]")
    cur = 'p0'
    for k in range(1, len(keep)):
        nxt = f'x{k}'
        chains.append(f"[{cur}][p{k}]acrossfade=d=0.01:c1=tri:c2=tri[{nxt}]")
        cur = nxt
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-filter_complex', ';'.join(chains),
                    '-map', f'[{cur}]', '-ar', '48000', '-ac', '1', OUT], check=True)
    words = json.load(open(os.path.join(W, 'src', 'voice', 'leda_take02_words_raw.json'), encoding='utf-8'))
    json.dump([[round(mapt(a), 3), round(mapt(b), 3), w] for a, b, w in words],
              open(os.path.join(W, 'src', 'voice', 'narration_v1_words.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(OUT, subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', OUT]).decode().strip())


if __name__ == '__main__':
    main()
