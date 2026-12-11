#!/usr/bin/env python3
"""015 닭한마리 칼국수 timeline.json 생성 (내레이션 없음 · 자막은 대본 문장 그대로)."""
import json
# v2: 본인 녹음(make_voice.py → src/voice/cuts.json) 시점에 맞춤. 컷은 말보다 0.1초 먼저 바뀜
C = json.load(open('src/voice/cuts.json'))
L = 0.1
b1 = C[0]['splits'][0] - L          # 외국인들이 한국에서 | 매운 불닭만
b2 = C[1]['start'] - L              # 서울역 마트에서
b3 = C[1]['splits'][0] - L          # 넉 달째 라면 일등은
b4 = C[2]['start'] - L              # 오뚜기 동대문식
b5 = C[3]['start'] - L              # 칠 월 출시 후
b6 = C[4]['start'] - L              # 진한 닭육수와
b7 = C[4]['splits'][0] - L          # 시식한 관광객들이
b8 = C[5]['start'] - L              # 외국인 친구한텐 (까만 A/B 엔딩)
D = round(C[5]['end'] + 1.6, 1)
media = [
    dict(start=0, end=b1, type='clip', src='51255', **{'in': 0.6}, cx=.5, cy=.42, label='자료화면'),
    dict(start=b1, end=b2, type='clip', src='51257', **{'in': 3.2}, cx=.5, cy=.55, label='자료화면'),
    dict(start=b2, end=b3, type='clip', src='4390', **{'in': 0.3}, cx=.5, cy=.5, label='자료화면'),
    dict(start=b3, end=b4, type='graphic', id='g1', rowAt=0.15, rowStep=0.2, winAt=1.15),
    dict(start=b4, end=b5, type='clip', src='41350', **{'in': 1.6}, cx=.5, cy=.5, label='자료화면'),
    dict(start=b5, end=b6, type='graphic', id='g2', aAt=0.25, bAt=0.7, xAt=1.9),
    dict(start=b6, end=b7, type='clip', src='43041', **{'in': 1.0}, cx=.5, cy=.5, label='자료화면'),
    dict(start=b7, end=b8, type='clip', src='12158', **{'in': 0.8}, cx=.5, cy=.5, label='자료화면'),
    dict(start=b8, end=D, type='graphic', id='g4', aAt=0.55, bAt=0.95, cmAt=1.5),
]
media = [dict(m, start=round(m['start'], 3), end=round(m['end'], 3)) for m in media]
captions = [
    (0.05, b1, '**외국인들**이\n한국에서'),
    (b1, b2, '**매운 불닭**만 쓸어갈 줄\n아셨죠?'),
    (b2, b3, '**서울역 마트**에서'),
    (b3, b4, '넉 달째 라면 **일등**은\n따로 있습니다'),
    (b4, b5, '오뚜기 **동대문식**\n**닭한마리 칼국수**인데요'),
    (b5, b6, '7월 출시 후 **5달 만에**\n**400만 개** 넘게 팔렸습니다'),
    (b6, b7, '진한 **닭육수**와\n**마늘·후추** 향에'),
    (b7, b8, '시식한 관광객들이\n**바로 집어 간다**네요'),
]
captions = [(round(a, 3), round(b, 3), t) for a, b, t in captions]
sfx = [(0.02, 's3005.mp3', -8)]
for m in media[1:]:
    sfx.append((m['start'] - 0.03, 's166.mp3', -10))
g1, g2, g4 = (m for m in media if m['type'] == 'graphic')
sfx += [(g1['start'] + g1['rowAt'] + i * g1['rowStep'], 's2568.mp3', -10) for i in range(4)]
sfx += [(g1['start'] + g1['winAt'], 's1133.mp3', -8)]
sfx += [(g2['start'] + g2['aAt'], 's2568.mp3', -10), (g2['start'] + g2['bAt'], 's2354.mp3', -8),
        (g2['start'] + g2['xAt'], 's1133.mp3', -7)]
sfx += [(g4['start'], 's1464.mp3', -10), (g4['start'] + 0.15, 's2364.mp3', -8),
        (g4['start'] + g4['aAt'], 's2568.mp3', -8), (g4['start'] + g4['bAt'], 's2568.mp3', -8),
        (g4['start'] + g4['cmAt'], 's2356.mp3', -9)]
tl = dict(fps=30, duration=D,
          header=dict(chip='해외', kicker='서울역 마트 라면 1위', titleHTML="'닭한마리 칼국수'"),
          media=media,
          captions=[dict(start=a, end=b, text=t) for a, b, t in captions],
          music=dict(file='m983.mp3', offset=0.49, gainDb=-3, duck=True, duckThreshold=0.1, duckRatio=2),
          voice=dict(file='narration_v2.wav'),
          sfx=[dict(t=round(t, 3), file=f, gainDb=g) for t, f, g in sorted(sfx)])
json.dump(tl, open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', len(tl['sfx']), 'sfx')
