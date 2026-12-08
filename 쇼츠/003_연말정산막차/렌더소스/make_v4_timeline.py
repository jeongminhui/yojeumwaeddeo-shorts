#!/usr/bin/env python3
"""v4 생활꿀팁 세트: timeline_v1.json(그래픽 시간축) + voice_v4/words.json(TTS 단어 타이밍) -> timeline_v4.json
자막은 (문장, 단어, 몇 번째) 시작 시각에 바뀌고, 패널 애니메이션·효과음은 v1 시간축을 warp해서 맞춘다.
usage: python3 make_v4_timeline.py"""
import json

GAP, TAIL, LEAD = 0.22, 1.3, 0.04
v1 = json.load(open('timeline_v1.json', encoding='utf-8'))
W = json.load(open('voice_v4/words.json', encoding='utf-8'))

# (문장 index, 단어, 몇 번째 등장) -> 자막 / None = 문장 시작
CAPS = [
 ((0, None, 0),        "**12월 31일** 지나면\n올해 공제는 끝!", None),
 ((0, '이천이십육년', 0), "**2026** 연말정산\n막차 **3가지**", None),
 ((1, None, 0),        "① **고향사랑기부금**", None),
 ((1, '올해부터', 0),    "10만 원 넘는 구간\n공제율 **40%**로", None),
 ((1, '이십만', 1),      "20만 원 내면\n세금 **14.4만 원**", None),
 ((1, '답례품', 0),      "+ 답례품 **6만 원**까지", "본인 주민등록 주소지 지자체는 제외"),
 ((2, None, 0),        "② **연금저축·IRP**", None),
 ((2, '합산', 0),        "합산 **900만 원**까지 세액공제", None),
 ((2, '금융사마다', 0),   "금융사별 **31일 마감 시간** 주의", None),
 ((2, '며칠', 0),        "**며칠 전**엔 넣어야 안전", None),
 ((3, None, 0),        "③ 따로 사는 **주말부부**", None),
 ((3, '서로', 0),        "**다른 시·군·구**에 살면", "무주택 · 총급여 8천만 원 이하"),
 ((3, '올해부턴', 0),     "부부 **각자** 월세 공제", None),
]
P, t = [], LEAD
for m in W:
    P.append(t); t += m['words'][-1]['e'] + GAP
dur = round(P[4] + W[4]['words'][-1]['e'] + TAIL, 2)

def at(seg, word, n):
    if word is None: return round(P[seg], 3) if seg else 0.0
    hits = [x for x in W[seg]['words'] if x['w'].startswith(word)]
    return round(max(P[seg], P[seg] + hits[n]['s'] - LEAD), 3)

tl = json.loads(json.dumps(v1))
tl['header'] = {"chip": "생활꿀팁", "kicker": "12월 31일 지나면 끝", "titleHTML": "연말정산 막차 3가지"}
starts = [at(*c[0]) for c in CAPS]
ending = round(P[4], 3)
nxt = starts[1:] + [ending]
seg_first = {2: 1, 6: 2, 10: 3}            # caption index that opens media segment
tl['captions'] = []
for k, (_, text, sub) in enumerate(CAPS):
    c = {"start": starts[k], "end": nxt[k], "text": text}
    if sub: c["sub"] = sub
    tl['captions'].append(c)
seg_new = [0.0, starts[2], starts[6], starts[10], ending, dur]
for k, m in enumerate(tl['media']):
    m['start'], m['end'] = seg_new[k], seg_new[k + 1]
tl['duration'] = dur
old_starts = [c['start'] for c in v1['captions']]
anchors = sorted(set(zip(starts, old_starts)) | {(ending, 24.6), (dur, v1['duration'])})
tl['warp'] = [[a, b] for a, b in anchors]
def old2new(x):
    for (n0, o0), (n1, o1) in zip(anchors, anchors[1:]):
        if o0 <= x <= o1: return n0 + (x - o0) * (n1 - n0) / (o1 - o0)
    return x
for s in tl['sfx']:
    s['t'] = round(old2new(s['t']), 3); s['gainDb'] -= 4
tl['music'] = None
tl['voice'] = [{'file': 'voice_v4/' + m['file'], 't': round(P[i], 3)} for i, m in enumerate(W)]
tl['loudnorm'] = True
json.dump(tl, open('timeline_v4.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('duration', dur)
for c in tl['captions']: print(f"{c['start']:6.2f}-{c['end']:6.2f}  {c['text']!r}")
