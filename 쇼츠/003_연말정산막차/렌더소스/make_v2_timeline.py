#!/usr/bin/env python3
"""timeline_v1.json(무음 가이드) + voice/words.json(TTS 단어 타이밍) -> timeline.json(v2).

자막은 단어 시작 시각에 맞추고, 패널 안 애니메이션·효과음은 v1 시간축을 구간별로 늘리거나 줄여(warp) 맞춘다.
usage: python3 make_v2_timeline.py
"""
import json

GAP, TAIL, LEAD = 0.2, 1.25, 0.04
v1 = json.load(open('timeline_v1.json', encoding='utf-8'))
W = json.load(open('voice/words.json', encoding='utf-8'))

# caption k starts at: (voice segment, word index) ; None = start of that segment
CUE = [(0, None), (0, '12월 31일에'),
       (1, None), (1, '20만'), (1, '세금'), (1, '6만'),
       (2, None), (2, '100만'), (2, '16만'), (2, '아이알피는'),
       (3, None), (3, '올해부터'), (3, '배우자')]

P, t = [], 0.0
for m in W:
    P.append(t)
    t += m['words'][-1]['e'] + GAP
dur = round(P[4] + W[4]['words'][-1]['e'] + TAIL, 2)

def word_t(seg, word):
    if word is None:
        return P[seg]
    w = next(x for x in W[seg]['words'] if x['w'] == word)
    return max(P[seg], P[seg] + w['s'] - LEAD)

new_starts = [round(word_t(s, w), 3) for s, w in CUE]
old_starts = [c['start'] for c in v1['captions']]
assert len(old_starts) == len(new_starts)

tl = json.loads(json.dumps(v1))
tl['duration'] = dur
seg_new = [P[0], P[1], P[2], P[3], P[4], dur]
for k, m in enumerate(tl['media']):
    m['start'], m['end'] = round(seg_new[k], 3), round(seg_new[k + 1], 3)
for k, c in enumerate(tl['captions']):
    c['start'] = new_starts[k]
    c['end'] = new_starts[k + 1] if k + 1 < len(new_starts) else round(P[4], 3)
# segment boundaries inside the caption list: last caption of a segment ends at next segment start
for k, (s, w) in enumerate(CUE):
    if k + 1 < len(CUE) and CUE[k + 1][1] is None:
        tl['captions'][k]['end'] = round(P[CUE[k + 1][0]], 3)

# warp anchors new -> old
anchors = sorted(set(zip(new_starts, old_starts)) | {(round(P[4], 3), 24.6), (dur, v1['duration'])})
tl['warp'] = [[a, b] for a, b in anchors]

def old2new(x):
    a = anchors
    for (n0, o0), (n1, o1) in zip(a, a[1:]):
        if o0 <= x <= o1:
            return n0 + (x - o0) * (n1 - n0) / (o1 - o0)
    return x
for s in tl['sfx']:
    s['t'] = round(old2new(s['t']), 3)
    s['gainDb'] = s['gainDb'] - 4          # 목소리 아래로
tl['music'] = None
tl['voice'] = [{'file': 'voice/' + m['file'], 't': round(P[i], 3)} for i, m in enumerate(W)]
tl['loudnorm'] = True
json.dump(tl, open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('duration', dur)
for c in tl['captions']:
    print(f"{c['start']:6.2f}-{c['end']:6.2f}  {c['text']!r}")
