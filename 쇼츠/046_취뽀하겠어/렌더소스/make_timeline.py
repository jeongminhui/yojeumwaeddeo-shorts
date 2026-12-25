#!/usr/bin/env python3
"""046 게이트 4A 타임라인(29.8초 · 894프레임). 큐 1~5 시작은 story_v2 실측 그대로, 큐 6만 쉼 0.41초를 자른 24.700초다.
컷·자막은 whisper 단어 시점(src/voice/leda_words_raw.json)과 -35dB 무음 구간에 맞춘 30fps 경계다. 큐 6 단어 시점은 원음 - 0.41초.
그래픽 컷은 done(컷 안에서 모든 요소가 멈추는 초)을 적고, 완성 후 홀드 2.2~2.8초를 여기서 강제한다(hold_check.js가 실제 픽셀로 다시 확인)."""
import json
F = lambda s: round(round(s * 30) / 30, 6)
END = 29.8
TRIM = dict(at=24.72, dur=.41)  # 4B: 원음 24.72~25.13초(무음+숨소리)만 제거. 앞뒤가 모두 -50dB 아래라 말소리는 건드리지 않는다
CL = dict(type='clip', label='자료화면')
M = [  # 컷, 시작, 스틸을 뽑는 초(컷 안), 내용
 ('01a', 0, 1.2, dict(CL, src='4743', cx=.55, cy=.5, bright=.04, deco='ar', **{'in': 14.5})),
 ('01b', 1.6333, 1.4, dict(CL, src='3461', cx=.98, cy=.5, zoom=1.12, bright=.03, deco='wi', **{'in': .3})),
 ('02a', 3.4667, 1.1, dict(CL, src='44049', cx=.55, cy=.5, deco='so', **{'in': 10.2})),
 ('02b', 4.9667, 2.0, dict(type='graphic', id='g1', done=.6)),
 ('02c', 7.8667, 1.1, dict(CL, src='43257', cx=.62, cy=.5, deco='mo', **{'in': 3.0})),
 ('03a', 9.3, 2.4, dict(type='graphic', id='g2', done=.65)),
 ('04a', 12.7, 2.3, dict(CL, src='51295', cx=.9, cy=.6, zoom=1.12, bright=.05, deco='dn', xAt=1.75, **{'in': 4.2})),
 ('04b', 15.3, 1.9, dict(type='graphic', id='g3', done=.6)),
 ('05a', 18.2333, 2.2, dict(type='graphic', id='g4', done=.8)),
 ('05b', 21.8, 1.5, dict(CL, src='51539', cx=.9, cy=.5, deco='ck', done=.55, **{'in': 16.8})),
 ('06a', 24.7, 1.0, dict(CL, src='4155', cx=.92, cy=.5, deco='fw', **{'in': 29.3})),
 ('06b', 26.4333, 2.6, dict(type='graphic', id='g5', done=2.05, askAt=1.75)),  # 전용 엔딩 카드. 가운데 질문이 자막을 대신한다
]
C = [(0, '**잡아가겠다는** 노래가'), (1.6333, '갑자기 **소원 비는**\n노래가 됐습니다'), (3.4667, '아일릿 ‘**체포하겠어**’'), (5.2, 'MV **6,500만 회** 찍고도'),
 (7.0667, '**두 달째**'), (7.7, '쇼츠를 **덮고 있는데요**'), (9.3, '시작은 ‘**체포**’가'), (10.4333, '‘**취뽀**’로 들린다는'), (11.4, '**말장난**이었습니다'),
 (12.7, '근데 진짜 뜬 건'), (14.4333, '**춤이 아니라**'), (15.5, '‘**~하겠어**’라는'), (16.5333, '**빈칸** 덕분이에요'), (18.2333, '원곡자도 먼저'),
 (19.3, '‘**취뽀·최초합하겠어**’로'), (20.9333, '판을 깔아주니'), (22.2667, '연말에 **못 이룬 소원**만'), (23.5, '끼워 넣는 **주문**이죠'), (24.7, '여러분이\n**올해 안에 꼭**')]
START = {c: F(t) for c, t, *_ in M}
X = lambda cut, u, s, g, why: dict(t=round(START[cut] + u, 3), file=f's{s}.mp3', gainDb=g, why=why)
SFX = [  # 4B 계획. 14개, 전부 -11~-15dB. 컷 전환음은 넣지 않는다
 X('01a', .1, 1989, -12, "'체포하겠어' + 수갑"),
 X('01b', .1, 2354, -12, "'취뽀하겠어'로 바뀜"),
 X('02b', .45, 1993, -11, "'6,500만 회' 카운터 도달"),
 X('02c', .15, 2568, -15, "'발매 두 달째' 이름표"),
 X('03a', .1, 2568, -14, "'체포' 칸"),
 X('03a', .45, 2354, -12, "'취뽀' 칸"),
 X('04a', 1.8, 166, -14, "'춤' 취소선"),
 X('04b', .1, 2354, -12, "'~하겠어' 빈칸 등장"),
 X('05a', .1, 2568, -15, '흐름 첫 칸'),
 X('05a', .6, 1989, -14, '흐름 마지막 칸'),
 X('05b', .3, 2568, -14, '못 이룬 소원 목록'),
 X('06b', .05, 2354, -13, '엔딩 카드 등장'),
 X('06b', .75, 2568, -15, '댓글·구독 바'),
 X('06b', 1.8, 1989, -14, '질문 밑줄'),
]
media = [dict(cut=c, start=F(s), end=F(M[i + 1][1] if i + 1 < len(M) else END), still=st, **d) for i, (c, s, st, d) in enumerate(M)]
caps = [dict(start=F(s), end=F(C[i + 1][0] if i + 1 < len(C) else START['06b']), text=t) for i, (s, t) in enumerate(C)]
assert round(END * 30) == 894 and 14 <= len(SFX) <= 16 and all(-15 <= s['gainDb'] <= -11 for s in SFX)
for m in media:
    if 'done' in m:
        m['hold'] = round(m['end'] - m['start'] - m['done'], 2)
        lo, hi = (1.0, 1.5) if m.get('id') == 'g5' else (2.2, 2.8)
        assert lo <= m['hold'] <= hi, (m['cut'], m['hold'])
json.dump(dict(fps=30, duration=END, header=dict(chip='국내', lines=['잡아가겠다는 노래가', '소원 비는 노래가 됐다']), media=media, captions=caps,
               music=dict(file='m983.mp3', offset=.49, gainDb=-3, duck=True, duckThreshold=.1, duckRatio=2, fadeOut=1.0),
               sfx=SFX, voice=dict(file='046_chwibbo_leda.wav', gainDb=3, holds=[], trims=[TRIM])), open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
live = sum(m['end'] - m['start'] for m in media if m['type'] == 'clip')
print(len(media), '컷', round(END * 30), '프레임 · 실사', round(live, 2), '초', f'{live / END:.0%}', '·', {m['cut']: m['hold'] for m in media if 'hold' in m})
