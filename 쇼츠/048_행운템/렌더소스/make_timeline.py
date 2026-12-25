#!/usr/bin/env python3
"""048 게이트 4A 타임라인(27.12초 · 814프레임). 컷·자막은 whisper 단어 시점(src/voice/leda_words_raw.json)에 맞춘 30fps 경계다.
게이트 3 큐 경계 6곳은 그대로 쓴다. 쉼 편집·재합성·배속 없음(trims·holds 빈 목록).
그래픽 컷은 done(컷 안에서 모든 요소가 멈추는 초)을 적고, 완성 후 홀드 2.2~2.8초(엔딩 1.0~1.5초)를 여기서 강제한다(hold_check.js가 실제 픽셀로 다시 확인)."""
import json
F = lambda s: round(round(s * 30) / 30, 6)
END = 27.12  # 원음 길이 그대로. 30fps로 814프레임(마지막 프레임은 27.100초에 시작)
Q = [F(c) for c in (0, 3.3, 5.833333, 10.6, 17.166667, 22.8)]
CL, IM = dict(type='clip', label='자료화면'), dict(type='image', label='자료화면')
M = [  # 컷, 시작, 스틸을 뽑는 초(컷 안), 내용
 ('01a', 0, .5, dict(CL, src='5964115', cx=0, cy=0, zoom=1.35, bright=.05, deco='ey', **{'in': .3})),
 ('01b', .7667, 1.4, dict(CL, src='1795797', place=[1190, -50, 118], deco='ct', done=.3, **{'in': 1.0})),
 ('02a', Q[1], 1.6, dict(IM, src='6057129.jpg', crop=[300, 0, 3000, 2400], z0=1.0, z1=1.05, fx=.65, fy=.5, deco='gf', done=.3)),
 ('03a', Q[2], 1.0, dict(CL, src='4378032', cx=.74, cy=.42, zoom=1.2, deco='dc', **{'in': 4.0})),
 ('03b', 7.3, 1.6, dict(type='graphic', id='g3', done=.57)),
 ('04a', Q[3], 2.6, dict(CL, src='6573522', cx=.45, cy=.5, deco='pt', **{'in': 1.6})),  # 1.5초에 공을 치고 3.2초에 홀에 들어간다
 ('04b', 13.9, 1.8, dict(type='graphic', id='g4', done=.97)),
 ('05a', Q[4], 1.8, dict(IM, src='16043337.jpg', crop=[250, 700, 3850, 3900], z0=1.0, z1=1.05, fx=.45, fy=.6, deco='tm')),
 ('05b', 19.5, 1.8, dict(type='graphic', id='g5', done=1.0)),
 ('06a', Q[5], .8, dict(IM, src='705310.jpg', crop=[216, 669, 2336, 2553], z0=1.0, z1=1.05, fx=.5, fy=.5, deco='cv')),
 ('06b', 23.9667, 2.4, dict(type='graphic', id='g6', done=1.87, askAt=1.57)),  # 전용 엔딩 카드. 가운데 질문이 자막을 대신한다
]
C = [(0, '**액막이** 상품 판매가'), (1.4, '**29배**나 뛰었습니다'), (Q[1], '연말연초라서'), (4.6333, '그런 거 **아니냐고요?**'), (Q[2], '**아닙니다**'),
 (7.3, '**1월부터 10월**'), (8.2333, '작년 **같은 기간** 대비'), (9.6, '숫자거든요'), (Q[3], '독일 연구진은'), (12.1, '‘**행운의 공**’이라'), (13.1, '**믿은 것만으로**'),
 (13.9, '퍼팅 성공률이'), (14.9667, '**35%** 오른 걸'), (16.2667, '확인했습니다'), (Q[4], '물건이 운을'), (18.4333, '바꾸는 게 **아니라**'),
 (19.5, '‘**잘 될 거야**’라는'), (20.5667, '**자신감**이'), (21.1333, '**집중력**을 끌어올리는 거죠'), (Q[5], '여러분이 **올해**')]
START = {c: F(t) for c, t, *_ in M}
X = lambda cut, u, s, g, why: dict(t=round(START[cut] + u, 3), file=f's{s}.mp3', gainDb=g, why=why)
SFX = [  # 4B 계획. 15개, 전부 -11~-15dB. 컷 전환음은 넣지 않는다
 X('01b', .25, 1993, -11, "'29배' 카운터 도달"),
 X('02a', .05, 2354, -13, "'연말연초 특수 아니야?' 말풍선"),
 X('02a', .22, 2568, -14, '물음표'),
 X('03a', .29, 1989, -11, "12월 달력 X 도장('아닙니다' 시작과 같은 시점)"),
 X('03b', .1, 2568, -15, '1~10월 칸 채움'),
 X('03b', .5, 1993, -12, "'+74%'·'29배' 도달"),
 X('04a', 1.5, 1989, -13, '퍼터가 공을 치는 순간'),
 X('04a', 3.17, 2568, -14, '공이 홀에 들어가는 순간'),
 X('04b', .9, 1993, -11, "'+35.2%' 카운터 도달"),
 X('05a', 1.2, 1989, -12, "'운을 바꾸는 물건' X 도장"),
 X('05b', .3, 2354, -14, "'잘 될 거야' 말풍선"),
 X('05b', .85, 2568, -14, "'성과' 칸"),
 X('06b', .05, 2354, -13, '엔딩 카드 등장'),
 X('06b', .7, 2568, -15, '댓글·구독 바'),
 X('06b', 1.6, 1989, -14, '질문 밑줄'),
]
media = [dict(cut=c, start=F(s), end=F(M[i + 1][1]) if i + 1 < len(M) else END, still=st, **d) for i, (c, s, st, d) in enumerate(M)]
caps = [dict(start=F(s), end=F(C[i + 1][0] if i + 1 < len(C) else START['06b']), text=t) for i, (s, t) in enumerate(C)]
assert round(END * 30) == 814 and all(q in START.values() for q in Q)
assert 12 <= len(SFX) <= 16 and all(-15 <= s['gainDb'] <= -11 for s in SFX)
for m in media:
    if 'done' in m:
        m['hold'] = round((round(m['end'] * 30) - round(m['start'] * 30)) / 30 - m['done'], 2)
        lo, hi = (1.0, 1.5) if m.get('id') == 'g6' else (2.2, 2.8)
        assert lo <= m['hold'] <= hi, (m['cut'], m['hold'])
json.dump(dict(fps=30, duration=END, header=dict(chip='국내', lines=['액막이 상품 판매 29배', '2030이 행운템에 지갑']), media=media, captions=caps,
               music=dict(file='m852.mp3', offset=0, matchDb=-3.5, gainDb=-3,  # matchDb: 곡 자체 음량을 기준 곡 m983(-17.9 LUFS)에 먼저 맞춘다. 정본 gainDb -3은 그대로
               duck=True, duckThreshold=.1, duckRatio=2, fadeOut=1.0),
               sfx=SFX, voice=dict(file='048_lucky_charm_leda.wav', gainDb=3, holds=[], trims=[])), open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
dur = lambda f: sum(round(m['end'] * 30) - round(m['start'] * 30) for m in media if f(m)) / 30
live, mix, tot = dur(lambda m: m['type'] != 'graphic'), dur(lambda m: m['type'] != 'graphic' and 'done' in m), 814 / 30
print('큐', Q)
print(len(media), '컷', round(END * 30), '프레임 · 실사 화면', round(live, 2), f'초 {live / tot:.1%} (그중 숫자·말풍선을 얹은 컷 {mix:.2f}초 {mix / tot:.1%})')
print({m['cut']: m['hold'] for m in media if 'hold' in m})
