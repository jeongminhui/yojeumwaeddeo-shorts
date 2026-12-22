#!/usr/bin/env python3
"""041 내레이션 v2: 게이트 3 확정 Leda 원음 한 테이크를 1.0배 그대로 두고 문장 사이 긴 쉼 6곳만 줄인다.

040 v3 voice_edit_v3.py와 같은 방식(atrim + 10ms 교차 페이드). 테이크 이어 붙이기·atempo·정규화 없음.
PAUSES = 원음 파형에서 잰 쉼(10ms RMS가 -33dB 아래로 내려간 때 ~ 다시 올라온 때), 값은 원음 시각(초).
쉼마다 말끝 TAIL초와 다음 말 앞 나머지를 남겨 결과 쉼을 TARGET초로 맞춘다.
usage: voice_edit_v2.py
"""
import json, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, '..', 'work')
SRC = os.path.join(WORK, '041_leda_narration.wav')
OUT = os.path.join(WORK, '041_leda_narration_v2.wav')
V = os.path.join(HERE, 'src', 'voice')
XF, TARGET = 0.01, 0.245
# (쉼 시작, 쉼 끝, 말끝에 남길 길이). 3·7번째 문장 뒤는 숨이 다음 말에 바로 붙어 있어 앞쪽을 더 남긴다.
PAUSES = [(6.485, 7.105, .12), (12.055, 12.725, .09), (14.055, 14.595, .12),
          (18.010, 18.565, .12), (23.645, 24.255, .12), (26.840, 27.510, .09)]
# 교차 페이드가 XF만큼 겹치므로 앞 조각은 말끝+tail+XF까지 남긴다.
CUTS = [(round(s + tail + XF, 3), round(e - (TARGET - tail), 3)) for s, e, tail in PAUSES]


def mapt(t):
    s = 0.0
    for a, b in CUTS:
        if t >= b:
            s += b - a + XF
        elif t > a:
            return a - s
    return t - s


def dur(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))


def main():
    keep, prev = [], 0.0
    for a, b in CUTS:
        keep.append((prev, a)); prev = b
    keep.append((prev, dur(SRC)))
    chains = [f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS[p{k}]" for k, (a, b) in enumerate(keep)]
    cur = 'p0'
    for k in range(1, len(keep)):
        chains.append(f"[{cur}][p{k}]acrossfade=d={XF}:c1=tri:c2=tri[x{k}]"); cur = f'x{k}'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-filter_complex', ';'.join(chains),
                    '-map', f'[{cur}]', '-ar', '48000', '-ac', '1', '-c:a', 'pcm_s16le', OUT], check=True)
    words = json.load(open(os.path.join(V, 'leda_v1_words_raw.json'), encoding='utf-8'))
    json.dump([[round(mapt(a), 3), round(mapt(b), 3), w] for a, b, w in words],
              open(os.path.join(V, 'narration_v2_words.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('cuts', CUTS); print(os.path.normpath(OUT), dur(OUT))


if __name__ == '__main__':
    main()
