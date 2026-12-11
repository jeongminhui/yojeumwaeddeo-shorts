#!/usr/bin/env python3
"""009 올다약 timeline.json 생성 (내레이션 없음 · 자막은 대본 문장 그대로)."""
import json
D = 25.8
media = [
    dict(start=0, end=1.9, type='clip', src='3428', **{'in': 3.0}, cx=.5, cy=.5, label='자료화면'),
    dict(start=1.9, end=3.5, type='clip', src='40746', **{'in': 2.0}, cx=.5, cy=.45, label='자료화면'),
    dict(start=3.5, end=5.8, type='clip', src='39907', **{'in': 0.5}, cx=.4, cy=.5, label='자료화면'),
    dict(start=5.8, end=8.9, type='graphic', id='g1', tagAt=[0.25, 0.40, 0.55, 0.70], bAt=0.45, aAt=1.35, winAt=2.15),
    dict(start=8.9, end=11.6, type='graphic', id='g2', aAt=0.2, bAt=0.65, xAt=1.6),
    dict(start=11.6, end=13.4, type='clip', src='2856', **{'in': 2.0}, cx=.5, cy=.5, label='자료화면'),
    dict(start=13.4, end=16.6, type='graphic', id='g3', rowAt=0.2, rowStep=0.12, hotAt=1.0),
    dict(start=16.6, end=19.4, type='clip', src='50426', **{'in': 2.0}, cx=.6, cy=.4, label='자료화면'),
    dict(start=19.4, end=D, type='graphic', id='g4', aAt=0.55, bAt=0.95, cmAt=1.5),
]
captions = [
    (0.1, 1.9, '요즘 서울 온\n**외국인들**이'),
    (1.9, 3.5, '**명품관** 대신'),
    (3.5, 5.8, '**올리브영**이랑\n동네 **약국**으로 몰려요'),
    (5.8, 8.9, '**10월** 백화점 결제액\n**역전**에,'),
    (8.9, 11.6, '약국 결제만\n**2년 새 10배** 뛰었거든요'),
    (11.6, 13.4, '해외에선\n**처방전** 필요한'),
    (13.4, 16.6, '**여드름 연고**·\n**PDRN 재생크림**을'),
    (16.6, 19.4, '약국에서 **바로**\n살 수 있어서래요'),
]
sfx = [(0.02, 's3005.mp3', -8)]
for m in media[1:]:
    sfx.append((m['start'] - 0.03, 's166.mp3', -10))
g1, g2, g3, g4 = (m for m in media if m['type'] == 'graphic')
sfx += [(g1['start'] + a, 's2568.mp3', -10) for a in g1['tagAt']]
sfx += [(g1['start'] + g1['bAt'], 's2354.mp3', -9), (g1['start'] + g1['winAt'], 's1133.mp3', -8)]
sfx += [(g2['start'] + g2['aAt'], 's2568.mp3', -10), (g2['start'] + g2['bAt'], 's2354.mp3', -8),
        (g2['start'] + g2['xAt'], 's1133.mp3', -7)]
sfx += [(g3['start'] + g3['rowAt'] + i * g3['rowStep'], 's2568.mp3', -10) for i in range(5)]
sfx += [(g3['start'] + g3['hotAt'], 's2356.mp3', -9)]
sfx += [(g4['start'], 's1464.mp3', -10), (g4['start'] + 0.15, 's2364.mp3', -8),
        (g4['start'] + g4['aAt'], 's2568.mp3', -8), (g4['start'] + g4['bAt'], 's2568.mp3', -8),
        (g4['start'] + g4['cmAt'], 's2356.mp3', -9)]
tl = dict(fps=30, duration=D,
          header=dict(chip='해외', kicker="명품 대신 '올·다·약'", titleHTML='가는 외국인들'),
          media=media,
          captions=[dict(start=a, end=b, text=t) for a, b, t in captions],
          music=dict(file='m983.mp3', offset=0.49, gainDb=-3),
          sfx=[dict(t=round(t, 3), file=f, gainDb=g) for t, f, g in sorted(sfx)])
json.dump(tl, open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', len(tl['sfx']), 'sfx')
