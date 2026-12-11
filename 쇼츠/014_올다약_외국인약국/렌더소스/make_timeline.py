#!/usr/bin/env python3
"""014 올다약 timeline.json 생성.

v2: 본인 녹음(make_voice.py → src/voice/cuts.json) 시점에 맞춤. 컷은 말보다 0.1초 먼저 바뀜.
v1(내레이션 없음, 25.8초) 시점은 git 기록의 첫 014(옛 009) 커밋에 있음.
"""
import json
C = json.load(open('src/voice/cuts.json'))
L = 0.1
b1 = C[0]['splits'][0] - L          # 요즘 서울 온 외국인들이 | 명품관 대신
b2 = C[0]['splits'][1] - L          # 올리브영이랑 동네 약국으로 몰려요
b3 = C[1]['start'] - L              # 백화점 결제액 역전에,
b4 = C[2]['splits'][0] - L          # 약국 결제만 2년 새 10배 뛰었거든요
b5 = C[3]['start'] - L              # 해외에선 처방전 필요한
b6 = C[3]['splits'][0] - L          # 여드름 연고·PDRN 재생크림을
b7 = C[3]['splits'][1] - L          # 약국에서 바로 살 수 있어서 그래요
b8 = C[4]['start'] - L              # 외국인한테 딱 하나 … 댓글로 알려주세요 (까만 A/B 엔딩)
D = round(C[5]['end'] + 1.2, 1)
media = [
    dict(start=0, end=b1, type='clip', src='3428', **{'in': 3.0}, cx=.5, cy=.5, label='자료화면'),
    dict(start=b1, end=b2, type='clip', src='40746', **{'in': 2.0}, cx=.5, cy=.45, label='자료화면'),
    dict(start=b2, end=b3, type='clip', src='39907', **{'in': 0.5}, cx=.4, cy=.5, label='자료화면'),
    dict(start=b3, end=b4, type='graphic', id='g1', tagAt=[0.05, 0.13, 0.21, 0.29], bAt=0.15, aAt=0.5, winAt=0.95),
    dict(start=b4, end=b5, type='graphic', id='g2', aAt=0.15, bAt=0.5, xAt=1.4),
    dict(start=b5, end=b6, type='clip', src='2856', **{'in': 2.0}, cx=.5, cy=.5, label='자료화면'),
    dict(start=b6, end=b7, type='graphic', id='g3', rowAt=0.12, rowStep=0.1, hotAt=0.8),
    dict(start=b7, end=b8, type='clip', src='50426', **{'in': 2.0}, cx=.6, cy=.4, label='자료화면'),
    dict(start=b8, end=D, type='graphic', id='g4', aAt=0.55, bAt=0.95, cmAt=1.5),
]
media = [dict(m, start=round(m['start'], 3), end=round(m['end'], 3)) for m in media]
captions = [
    (0.05, b1, '요즘 서울 온\n**외국인들**이'),
    (b1, b2, '**명품관** 대신'),
    (b2, b3, '**올리브영**이랑\n동네 **약국**으로 몰려요'),
    (b3, b4, '**백화점 결제액**\n**역전**에,'),
    (b4, b5, '약국 결제만\n**2년 새 10배** 뛰었거든요'),
    (b5, b6, '해외에선\n**처방전** 필요한'),
    (b6, b7, '**여드름 연고**·\n**PDRN 재생크림**을'),
    (b7, b8, '약국에서 **바로**\n살 수 있어서 그래요'),
]
captions = [(round(a, 3), round(b, 3), t) for a, b, t in captions]
sfx = [(0.02, 's3005.mp3', -8)]
for m in media[1:]:
    # g1 첫 소리 '백'(잘라 이은 곳)이 묻히지 않게 이 컷 휙 소리만 작게
    sfx.append((m['start'] - 0.03, 's166.mp3', -17 if m.get('id') == 'g1' else -10))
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
          music=dict(file='m983.mp3', offset=0.49, gainDb=-3, duck=True, duckThreshold=0.1, duckRatio=2),
          voice=dict(file='narration_v2.wav'),
          sfx=[dict(t=round(t, 3), file=f, gainDb=g) for t, f, g in sorted(sfx)])
json.dump(tl, open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', len(tl['sfx']), 'sfx', 'D', D)
for m in media: print(m['start'], m['end'], m.get('src', m.get('id')))
