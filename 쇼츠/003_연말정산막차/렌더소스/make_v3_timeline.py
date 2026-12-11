#!/usr/bin/env python3
"""본인 녹음(voice_rec/rec_2026-12-09.m4a) -> 다듬은 음성(voice_rec/voice_clean.wav) + timeline.json(v3).

- 녹음에서 말소리 구간(CHUNKS)만 잘라 문장 사이 쉼을 0.2~0.3초로 줄이고, 전체를 TEMPO배 빠르게(음높이 유지)
- 자막은 녹음 속 해당 말이 시작되는 시각(CUES, 원본 녹음 기준 초)에 맞춤
- 패널 애니메이션·효과음은 v1 시간축을 구간별로 늘이고 줄여(warp) 맞춤
usage: python3 make_v3_timeline.py
"""
import json, os, subprocess

SRC = 'voice_rec/rec_2026-12-09.m4a'
OUT = 'voice_rec/voice_clean.wav'
TEMPO = 1.15
LEAD, TAIL = 0.12, 1.3
# (gap before, start, end) in original recording seconds — silencedetect 결과로 잡음
CHUNKS = [
    (0.00, 1.10, 4.62),    # 20만 원 내고, 20만 4천 원 돌려받는 법.
    (0.22, 5.38, 7.42),    # 12월 31일에 끝나요.
    (0.30, 8.36, 9.88),    # 하나, 고향사랑기부.
    (0.18, 10.76, 16.82),  # 20만 원 기부하면, 세금 … 받아요.
    (0.32, 17.68, 20.28),  # 둘, 연금저축 IRP.
    (0.22, 20.78, 27.40),  # 100만 원 넣으면 … 많아요.
    (0.32, 28.06, 28.45),  # 셋,
    (0.18, 28.98, 32.05),  # 주말부부는 올해부터 … 공제돼요.
    (0.18, 32.70, 35.40),  # 배우자 주소가 … 확인하세요.
    (0.32, 36.08, 39.10),  # 저장해 두고, … 남겨 주세요!
]
# caption k starts when this word starts (original seconds); same order as timeline_v1 captions
CUES = [None, 5.45, 8.40, 10.82, 12.14, 14.60, 17.74, 20.86, 22.01, 24.21, 28.11, 29.97, 32.77]
ENDING_START = 36.14     # 까만 엔딩 패널 시작 = '저장해' 시작

# original -> new (before tempo) mapping
pos, segs = LEAD, []
for gap, s, e in CHUNKS:
    pos += gap
    segs.append((s, e, pos))
    pos += e - s
voice_len = pos / TEMPO

def o2n(t):
    for s, e, p in segs:
        if s - 0.35 <= t <= e:
            return max(p, p + (t - s)) / TEMPO
    raise ValueError(t)

# --- audio: cut, join, tempo, clean ---
parts, labels = [], []
for k, (gap, s, e) in enumerate(CHUNKS):
    g = LEAD if k == 0 else gap
    parts.append(f"anullsrc=r=48000:cl=mono,atrim=0:{g:.3f}[z{k}];"
                 f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={e - s - 0.03:.3f}:d=0.03[c{k}]")
    labels += [f'[z{k}]', f'[c{k}]']
fc = ';'.join(parts) + ';' + ''.join(labels) + f'concat=n={len(labels)}:v=0:a=1,' \
     f'atempo={TEMPO},highpass=f=80,afftdn=nf=-58,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120:makeup=3[a]'
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', SRC, '-filter_complex', fc,
                '-map', '[a]', '-ar', '48000', '-ac', '1', OUT], check=True)

# --- timeline ---
v1 = json.load(open('timeline_v1.json', encoding='utf-8'))
tl = json.loads(json.dumps(v1))
dur = round(voice_len + TAIL, 2)
starts = [0.0] + [round(o2n(c), 3) for c in CUES[1:]]
end_new = round(o2n(ENDING_START), 3)
seg_new = [0.0, starts[2], starts[6], starts[10], end_new, dur]
tl['duration'] = dur
for k, m in enumerate(tl['media']):
    m['start'], m['end'] = seg_new[k], seg_new[k + 1]
nxt = starts[1:] + [end_new]
seg_firsts = {2: starts[2], 6: starts[6], 10: starts[10]}
for k, c in enumerate(tl['captions']):
    c['start'] = starts[k]
    c['end'] = nxt[k]
old_starts = [c['start'] for c in v1['captions']]
anchors = sorted(set(zip(starts, old_starts)) | {(end_new, 24.6), (dur, v1['duration'])})
tl['warp'] = [[a, b] for a, b in anchors]

def old2new(x):
    for (n0, o0), (n1, o1) in zip(anchors, anchors[1:]):
        if o0 <= x <= o1:
            return n0 + (x - o0) * (n1 - n0) / (o1 - o0)
    return x
for s in tl['sfx']:
    s['t'] = round(old2new(s['t']), 3)
    s['gainDb'] -= 4                      # 목소리 아래로
tl['music'] = None
tl['voice'] = [{'file': OUT, 't': 0}]
tl['loudnorm'] = True
json.dump(tl, open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('voice', round(voice_len, 2), 'duration', dur)
for c in tl['captions']:
    print(f"{c['start']:6.2f}-{c['end']:6.2f}  {c['text']!r}")
