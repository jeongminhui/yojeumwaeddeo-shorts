#!/usr/bin/env python3
"""047 게이트 4A 타임라인(28.2초 · 846프레임). 컷·자막은 whisper 단어 시점(src/voice/leda_words_raw.json)과 -35dB 무음 구간에 맞춘 30fps 경계다.
말 시점은 모두 '원음 초 - 그 앞에서 잘라 낸 쉼'이다. 4B에서 문장 사이 쉼 4곳(TRIMS, 합계 0.69초)만 자른다. 재합성·배속 없음.
그래픽 컷은 done(컷 안에서 모든 요소가 멈추는 초)을 적고, 완성 후 홀드 2.2~2.8초를 여기서 강제한다(hold_check.js가 실제 픽셀로 다시 확인)."""
import json
F = lambda s: round(round(s * 30) / 30, 6)
END, RAW = 28.2, 28.89
TRIMS = [dict(at=10.38, dur=.15), dict(at=12.86, dur=.12), dict(at=18.42, dur=.22), dict(at=24.28, dur=.2)]  # 원음 기준 초
CUES = [0, 3.933, 10.233, 12.633, 18.667, 24.2]  # 원음 큐 시작(README 게이트 3)
new = lambda t: t - sum(x['dur'] for x in TRIMS if x['at'] + x['dur'] <= t)  # 원음 초 → 쉼 편집 뒤 초
Q = [F(new(c)) for c in CUES]
CL = dict(type='clip', label='자료화면')
M = [  # 컷, 시작, 스틸을 뽑는 초(컷 안), 내용
 ('01a', 0, .9, dict(CL, src='51012', cx=.5, cy=.5, deco='ai', **{'in': .2})),
 ('01b', 1.1667, 1.6, dict(CL, src='7776743', cx=.38, cy=.5, deco='ws', **{'in': 4.6})),
 ('02a', Q[1], 2.2, dict(type='graphic', id='g1', done=.5)),
 ('02b', 7.0333, .6, dict(CL, src='8170060', cx=.5, cy=.5, deco='th', **{'in': 5.4})),
 ('02c', 7.9667, 1.4, dict(type='graphic', id='g2', done=.43)),
 ('03a', 10.6333, 1.5, dict(type='graphic', id='g3', done=.43)),
 ('04a', 13.3, 1.0, dict(type='graphic', id='g4', done=.48)),
 ('04b', 16.0, 1.0, dict(CL, src='6459999', cx=.55, cy=.5, deco='bt', **{'in': 15.8})),
 ('05a', Q[4], 1.8, dict(type='graphic', id='g5', done=.6)),
 ('05b', 21.0333, 1.0, dict(CL, src='9225588', cx=.12, cy=.5, deco='md', done=.43, **{'in': 32.0})),
 ('06a', Q[5], .8, dict(CL, src='6460176', cx=.85, cy=.5, deco='pt', **{'in': 3.6})),
 ('06b', 24.9, 2.6, dict(type='graphic', id='g6', done=2.0, askAt=1.7)),  # 전용 엔딩 카드. 가운데 질문이 자막을 대신한다
]
C = [(0, 'AI가 **다 해줘도**'), (1.1667, '**2030**들은'), (2.1667, '**재봉틀 공방**에 몰립니다'), (Q[1], '틱톡 **바느질 영상**은'), (5.5333, '1년 새 **90%**'),
 (7.0333, '**공예 재료** 매출도'), (8.2, '**55%** 늘었는데요'), (10.4667, '돈 아끼려는'), (11.1667, '**것만은** 아니었습니다'), (12.7333, '한국 성인'), (13.3, '**10명 중 7명**이'),
 (14.8, '“디지털이 늘수록'), (16.0, '아날로그가\n**필요하다**”고'), (17.3333, '답했거든요'), (Q[4], '‘**딸깍**’ 하면'), (19.2333, '남들과 **똑같이** 나오니'),
 (21.0333, '**삐뚤어도** 내 손길이 남은'), (22.4, '**수선**에 끌리는 거죠'), (Q[5], '여러분이 **요즘**')]
START = {c: F(t) for c, t, *_ in M}
X = lambda cut, u, s, g, why: dict(t=round(START[cut] + u, 3), file=f's{s}.mp3', gainDb=g, why=why)
SFX = [  # 4B 계획. 15개, 전부 -11~-15dB. 컷 전환음은 넣지 않는다
 X('01a', .05, 2354, -12, "'AI가 다 해 줘도' 글자"),
 X('01b', .1, 2354, -12, "'퇴근 후 재봉틀 공방' 글자"),
 X('02a', .4, 1993, -11, "'+90%' 카운터 도달"),
 X('02c', .35, 1993, -12, "'+55%' 카운터 도달"),
 X('03a', .1, 2568, -14, "'여가 물가 부담' 칸"),
 X('03a', .3, 2354, -13, "'디지털 피로' 칸"),
 X('04a', .1, 2568, -15, '사람 아이콘 7개 채움'),
 X('04a', .4, 1993, -12, "'69.9%' 카운터 도달"),
 X('05a', .1, 2568, -15, '똑같은 결과물 격자'),
 X('05a', .47, 1989, -11, "'딸깍' 클릭(말과 같은 시점)"),
 X('05b', .1, 166, -14, '삐뚤빼뚤 바느질 선'),
 X('05b', .35, 2354, -14, "'비저블 멘딩' 이름표"),
 X('06b', .05, 2354, -13, '엔딩 카드 등장'),
 X('06b', .75, 2568, -15, '댓글·구독 바'),
 X('06b', 1.75, 1989, -14, '질문 밑줄'),
]
media = [dict(cut=c, start=F(s), end=F(M[i + 1][1] if i + 1 < len(M) else END), still=st, **d) for i, (c, s, st, d) in enumerate(M)]
caps = [dict(start=F(s), end=F(C[i + 1][0] if i + 1 < len(C) else START['06b']), text=t) for i, (s, t) in enumerate(C)]
assert round(END * 30) == 846 and abs(RAW - sum(t['dur'] for t in TRIMS) - END) < 1e-6
assert 14 <= len(SFX) <= 16 and all(-15 <= s['gainDb'] <= -11 for s in SFX)
for m in media:
    if 'done' in m:
        m['hold'] = round(m['end'] - m['start'] - m['done'], 2)
        lo, hi = (1.0, 1.5) if m.get('id') == 'g6' else (2.2, 2.8)
        assert lo <= m['hold'] <= hi, (m['cut'], m['hold'])
json.dump(dict(fps=30, duration=END, header=dict(chip='국내', lines=['AI가 다 해줘도', '2030은 재봉틀 공방으로']), media=media, captions=caps,
               music=dict(file='m13.mp3', offset=0, matchDb=-4.5, gainDb=-3,  # matchDb: 곡 자체 음량을 기준 곡 m983(-18.0 LUFS)에 먼저 맞춘다. 정본 gainDb -3은 그대로
               duck=True, duckThreshold=.1, duckRatio=2, fadeOut=1.0),
               sfx=SFX, voice=dict(file='047_sewing_leda.wav', gainDb=3, holds=[], trims=TRIMS)), open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
live = sum(m['end'] - m['start'] for m in media if m['type'] == 'clip')
print('큐', Q)
print(len(media), '컷', round(END * 30), '프레임 · 실사', round(live, 2), '초', f'{live / END:.1%}', '·', {m['cut']: m['hold'] for m in media if 'hold' in m})
