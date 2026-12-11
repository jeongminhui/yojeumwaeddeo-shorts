#!/usr/bin/env python3
"""010 닭한마리 칼국수 timeline.json 생성 (내레이션 없음 · 자막은 대본 문장 그대로)."""
import json
D = 27.2
media = [
    dict(start=0, end=1.7, type='clip', src='51255', **{'in': 0.6}, cx=.5, cy=.42, label='자료화면'),
    dict(start=1.7, end=3.4, type='clip', src='51257', **{'in': 3.2}, cx=.5, cy=.55, label='자료화면'),
    dict(start=3.4, end=5.2, type='clip', src='4390', **{'in': 0.3}, cx=.5, cy=.5, label='자료화면'),
    dict(start=5.2, end=8.6, type='graphic', id='g1', rowAt=0.25, rowStep=0.28, winAt=1.75),
    dict(start=8.6, end=11.2, type='clip', src='41350', **{'in': 1.6}, cx=.5, cy=.5, label='자료화면'),
    dict(start=11.2, end=15.4, type='graphic', id='g2', aAt=0.3, bAt=0.9, xAt=2.2),
    dict(start=15.4, end=17.6, type='clip', src='43041', **{'in': 1.0}, cx=.5, cy=.5, label='자료화면'),
    dict(start=17.6, end=20.8, type='clip', src='12158', **{'in': 0.8}, cx=.5, cy=.5, label='자료화면'),
    dict(start=20.8, end=D, type='graphic', id='g4', aAt=0.55, bAt=0.95, cmAt=1.5),
]
captions = [
    (0.1, 1.7, '**외국인들**이\n한국에서'),
    (1.7, 3.4, '**매운 불닭**만 쓸어갈 줄\n아셨죠?'),
    (3.4, 5.2, '**서울역 마트**에서'),
    (5.2, 8.6, '넉 달째 라면 **일등**은\n따로 있습니다'),
    (8.6, 11.2, '오뚜기 **동대문식**\n**닭한마리 칼국수**인데요'),
    (11.2, 15.4, '7월 출시 후 **5달 만에**\n**400만 개** 넘게 팔렸습니다'),
    (15.4, 17.6, '진한 **닭육수**와\n**마늘·후추** 향에'),
    (17.6, 20.8, '시식한 관광객들이\n**바로 집어 간다**네요'),
]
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
          music=dict(file='m983.mp3', offset=0.49, gainDb=-3),
          sfx=[dict(t=round(t, 3), file=f, gainDb=g) for t, f, g in sorted(sfx)])
json.dump(tl, open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', len(tl['sfx']), 'sfx')
