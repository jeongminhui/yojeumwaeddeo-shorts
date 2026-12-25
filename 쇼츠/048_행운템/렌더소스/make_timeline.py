#!/usr/bin/env python3
"""048 게이트 4B v2 타임라인(대본 v3 · Leda v3 · 28.96초 · 869프레임).
원음 30.85초에서 문장 경계 6곳의 쉼만 0.30초로 다듬는다(TRIMS, 배속·재합성 없음). 자르는 자리는 클릭(10.340~10.341초)을 피하고,
숨소리 중간에서 툭 끊기지 않게 이음매 양쪽 파형이 가장 가까운 샘플로 잡았다.
큐 경계는 whisper 문장 경계(원음 시각)에서 누적 트림을 뺀 뒤 앞뒤 중점을 30fps에 맞춘 값이고, 컷·자막도 같은 방식으로 단어 시각에 맞춘다.
그래픽 컷은 done(컷 안에서 모든 요소가 멈추는 초)을 적고, 완성 후 홀드 2.2~2.8초(엔딩 1.0~1.5초)를 여기서 강제한다(hold_check.js가 실제 픽셀로 다시 확인)."""
import json
F = lambda s: round(round(s * 30) / 30, 6)
RAW, RATE = 740400, 24000
TRIMS = [(3.033, .17), (5.626, .13), (10.092, .23), (10.404, .16), (14.546, .41), (20.657, .34), (26.391, .45)]  # 원음 기준 (시작, 길이)
END = (RAW - sum(round(d * RATE) for _, d in TRIMS)) / RATE
E = lambda s: s - sum(d for a, d in TRIMS if a < s)  # 원음 시각 → 편집본 시각
LINES = [(0, 2.74), (3.32, 5.42), (5.94, 9.68), (10.68, 14.22), (15.00, 20.26), (21.02, 26.02), (26.90, 30.54)]  # 원음 whisper 문장 경계
Q = [0.0] + [F((E(a[1]) + E(b[0])) / 2) for a, b in zip(LINES, LINES[1:])]
fr = lambda n: n / 30
CL, IM = dict(type='clip', label='자료화면'), dict(type='image', label='자료화면')
M = [  # 컷, 시작, 스틸을 뽑는 초(컷 안), 내용
 ('01a', 0, .3, dict(CL, src='5964115', cx=0, cy=0, zoom=1.35, bright=.05, deco='ey', **{'in': .3})),
 ('01b', .5, 1.4, dict(CL, src='1795797', place=[1190, -50, 118], deco='ct', done=.2, **{'in': 1.0})),
 ('02a', Q[1], 1.6, dict(IM, src='6057129.jpg', crop=[300, 0, 3000, 2400], z0=1.0, z1=1.05, fx=.65, fy=.5, deco='gf', done=.3)),
 ('03a', Q[2], .8, dict(CL, src='4378032', cx=.74, cy=.42, zoom=1.2, deco='dc', **{'in': 4.0})),
 ('03b', fr(198), 1.6, dict(type='graphic', id='g3', done=.57)),
 ('04a', Q[3], 3.3, dict(type='graphic', id='g4', done=1.77)),  # v3 새 4번 줄. '불안할수록'은 말과 같은 시점(컷 안 1.10초)에 뜬다
 ('05a', Q[4], 1.8, dict(CL, src='6573522', cx=.45, cy=.5, deco='pt', **{'in': 2.5})),  # 0.6초에 공을 치고 2.27초에 홀에 들어간다
 ('05b', fr(485), 1.8, dict(type='graphic', id='g5', done=.97)),
 ('06a', Q[5], 1.6, dict(IM, src='16043337.jpg', crop=[250, 700, 3850, 3900], z0=1.0, z1=1.05, fx=.45, fy=.6, deco='tm')),
 ('06b', fr(647), 1.8, dict(type='graphic', id='g6', done=1.0)),
 ('07a', Q[6], .8, dict(IM, src='705310.jpg', crop=[216, 669, 2336, 2553], z0=1.0, z1=1.05, fx=.5, fy=.5, deco='cv')),
 ('07b', E(27.76), 2.4, dict(type='graphic', id='g7', done=1.87, askAt=1.57)),  # 전용 엔딩 카드. '책상에'부터는 가운데 질문이 자막을 대신한다
]
C = [(0, '**액막이** 상품 판매가'), (E(1.32), '**29배**나 뛰었습니다'), (Q[1], '연말연초라서'), (E(4.46), '그런 거 **아니냐고요?**'), (Q[2], '**아닙니다**'),
 (fr(198), '**1월부터 10월**'), (E(7.84), '작년 **같은 기간** 대비'), (E(9.16), '숫자거든요'),
 (Q[3], '경기·진로가'), (E(11.5), '**불안할수록**'), (E(12.3), '사람들은 작은'), (E(13.32), '‘**확신**’을 찾습니다'),
 (Q[4], '독일 연구진도'), (E(15.86), '‘**행운의 공**’이라'), (E(16.88), '**믿은 것만으로**'), (E(17.66), '퍼팅 성공률이'), (E(18.66), '**35%** 오른 걸'), (E(19.72), '**확인했죠**'),
 (Q[5], '물건이 운을'), (E(21.82), '바꾸는 게 **아니라**'), (fr(647), '‘**잘 될 거야**’라는'), (E(23.88), '**자신감**이'), (E(24.48), '**집중력**을 끌어올리는 겁니다'),
 (Q[6], '여러분 **가방이나**')]
START = {c: F(t) for c, t, *_ in M}
X = lambda cut, u, s, g, why: dict(t=round(START[cut] + u, 3), file=f's{s}.mp3', gainDb=g, why=why)
SFX = [  # 16개, 전부 -11~-15dB. 컷 전환음은 넣지 않는다
 X('01b', .17, 1993, -11, "'29배' 카운터 도달"),
 X('02a', .05, 2354, -13, "'연말연초 특수 아니야?' 말풍선"),
 X('02a', .22, 2568, -14, '물음표'),
 X('03a', .2, 1989, -11, "12월 달력 X 도장('아닙니다' 시작과 같은 시점)"),
 X('03b', .1, 2568, -15, '1~10월 칸 채움'),
 X('03b', .5, 1993, -12, "'+74%'·'29배' 도달"),
 X('04a', 1.5, 2354, -14, "'작은 확신' 칸"),
 X('05a', .6, 1989, -13, '퍼터가 공을 치는 순간'),
 X('05a', 2.27, 2568, -14, '공이 홀에 들어가는 순간'),
 X('05b', .9, 1993, -11, "'+35.2%' 카운터 도달"),
 X('06a', 1.0, 1989, -12, "'운을 바꾸는 물건' X 도장"),
 X('06b', .3, 2354, -14, "'잘 될 거야' 말풍선"),
 X('06b', .85, 2568, -14, "'성과' 칸"),
 X('07b', .05, 2354, -13, '엔딩 카드 등장'),
 X('07b', .7, 2568, -15, '댓글·구독 바'),
 X('07b', 1.6, 1989, -14, '질문 밑줄'),
]
media = [dict(cut=c, start=F(s), end=F(M[i + 1][1]) if i + 1 < len(M) else END, still=st, **d) for i, (c, s, st, d) in enumerate(M)]
caps = [dict(start=F(s), end=F(C[i + 1][0] if i + 1 < len(C) else START['07b']), text=t) for i, (s, t) in enumerate(C)]
FR = [round(q * 30) for q in Q]
assert END == 28.96 and round(END * 30) == 869 and all(q in START.values() for q in Q)
assert FR == [0, 88, 163, 291, 411, 581, 744], FR
assert all(a['end'] > a['start'] for a in media + caps)
assert not any('올해' in c['text'] for c in caps)
assert 12 <= len(SFX) <= 16 and all(-15 <= s['gainDb'] <= -11 for s in SFX)
for m in media:
    if 'done' in m:
        m['hold'] = round((round(m['end'] * 30) - round(m['start'] * 30)) / 30 - m['done'], 2)
        lo, hi = (1.0, 1.5) if m.get('id') == 'g7' else (2.2, 2.8)
        assert lo <= m['hold'] <= hi, (m['cut'], m['hold'])
json.dump(dict(fps=30, duration=END, header=dict(chip='국내', lines=['액막이 상품 판매 29배', '2030이 행운템에 지갑']), media=media, captions=caps,
               music=dict(file='m852.mp3', offset=0, matchDb=-3.5, gainDb=-3,  # matchDb: 곡 자체 음량을 기준 곡 m983(-17.9 LUFS)에 먼저 맞춘다. 정본 gainDb -3은 그대로
               duck=True, duckThreshold=.1, duckRatio=2, fadeOut=1.0),
               sfx=SFX, voice=dict(file='048_lucky_charm_leda_v3.wav', gainDb=3, holds=[], trims=[dict(at=a, dur=d) for a, d in TRIMS])),
          open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
dur = lambda f: sum(round(m['end'] * 30) - round(m['start'] * 30) for m in media if f(m)) / 30
live, mix, tot = dur(lambda m: m['type'] != 'graphic'), dur(lambda m: m['type'] != 'graphic' and 'done' in m), 869 / 30
print('큐', Q, FR)
print(len(media), '컷', round(END * 30), '프레임 · 실사 화면', round(live, 2), f'초 {live / tot:.1%} (그중 숫자·말풍선을 얹은 컷 {mix:.2f}초 {mix / tot:.1%})')
print({m['cut']: m['hold'] for m in media if 'hold' in m})
