#!/usr/bin/env python3
"""v5 원안 세트: 사용자 원안(12월 31일 끝 / 연말정산 막차 3가지) 대본·자막·흐름 그대로, 틀린 문장만 고침.
timeline_v1.json(그래픽 시간축) + voice_v5/words.json(TTS 단어 타이밍) -> timeline_v5.json
usage: python3 make_v5_timeline.py"""
import json

GAP, TAIL, LEAD = 0.22, 1.05, 0.04
v1 = json.load(open('timeline_v1.json', encoding='utf-8'))
W = json.load(open('voice_v5/words.json', encoding='utf-8'))

# (문장 index, 단어, 몇 번째 등장) -> 자막 / None = 문장 시작
CAPS = [
 ((0, None, 0),       "**12월 31일** 지나면\n20만 원 날립니다", None),
 ((0, '연말정산', 0),   "연말정산 막차 **딱 3가지**", None),
 ((1, None, 0),       "첫째, **고향사랑기부금**", None),
 ((1, '십만', 0),       "10만 원 초과 구간\n공제율 **40%**로", None),
 ((1, '이십만', 1),     "20만 원 내면\n세액공제 **14.4만 원**", None),
 ((1, '답례품', 0),     "+ 답례품 **6만 원**까지", None),
 ((1, '사실상', 0),     "20만 원 내고 **20.4만 원** 돌려받기", None),
 ((2, None, 0),       "둘째, **연금저축·IRP**", None),
 ((2, '합산', 0),       "합산 **900만 원** 한도", None),
 ((2, '금융사마다', 0),  "**마감 시간** 주의", None),
 ((2, '며칠', 0),       "며칠 전엔 넣어야 **안전**", None),
 ((3, None, 0),       "셋째, **주말부부** 등\n다른 시·군·구 맞벌이도", None),
 ((3, '올해부터', 0),    "올해부터 **각각** 월세 공제", None),
]
SEG_CAP = {1: 2, 2: 7, 3: 11}                 # media segment -> caption that opens it
# 패널 애니메이션(v1 시간축)에 맞출 지점: (문장, 단어, n) -> v1 시각
ANCH = [((0, '연말정산', 0), 1.9),
        ((1, None, 0), 3.6), ((1, '사십', 0), 5.1), ((1, '이십만', 1), 6.35),
        ((1, '답례품', 0), 8.6), ((1, '사실상', 0), 9.8),
        ((2, None, 0), 11.0), ((2, '합산', 0), 12.4), ((2, '금융사마다', 0), 13.8),
        ((3, None, 0), 18.6), ((3, '다른', 0), 20.2), ((3, '무주택', 0), 21.0), ((3, '올해부터', 0), 22.0)]

P, t = [], LEAD
for m in W:
    P.append(t); t += m['words'][-1]['e'] + GAP
dur = round(P[4] + W[4]['words'][-1]['e'] + TAIL, 2)

def at(seg, word, n):
    if word is None: return round(P[seg], 3) if seg else 0.0
    hits = [x for x in W[seg]['words'] if x['w'].startswith(word)]
    return round(max(P[seg], P[seg] + hits[n]['s'] - LEAD), 3)

tl = json.loads(json.dumps(v1))
tl['header'] = {"chip": "요즘왜떠", "kicker": "12월 31일 끝", "titleHTML": "연말정산 <b>막차</b> 3가지"}
starts = [at(*c[0]) for c in CAPS]
ending = round(P[4], 3)
nxt = starts[1:] + [ending]
tl['captions'] = []
for k, (_, text, sub) in enumerate(CAPS):
    c = {"start": starts[k], "end": nxt[k], "text": text}
    if sub: c["sub"] = sub
    tl['captions'].append(c)
seg_new = [0.0] + [starts[SEG_CAP[i]] for i in (1, 2, 3)] + [ending, dur]
for k, m in enumerate(tl['media']):
    m['start'], m['end'] = seg_new[k], seg_new[k + 1]
tl['duration'] = dur
anchors = sorted({(0.0, 0.0), (ending, 24.6), (dur, v1['duration'])} | {(at(*a), o) for a, o in ANCH})
tl['warp'] = [[a, b] for a, b in anchors]
def old2new(x):
    for (n0, o0), (n1, o1) in zip(anchors, anchors[1:]):
        if o0 <= x <= o1: return n0 + (x - o0) * (n1 - n0) / (o1 - o0)
    return x
for s in tl['sfx']:
    s['t'] = round(old2new(s['t']), 3); s['gainDb'] -= 4
tl['music'] = None
tl['voice'] = [{'file': 'voice_v5/' + m['file'], 't': round(P[i], 3)} for i, m in enumerate(W)]
tl['loudnorm'] = True
json.dump(tl, open('timeline_v5.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('duration', dur)
for c in tl['captions']: print(f"{c['start']:6.2f}-{c['end']:6.2f}  {c['text']!r}")
print('warp', tl['warp'])
