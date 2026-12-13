#!/usr/bin/env python3
"""017 치이카와 해피밀, 새벽 4시 오픈런 — timeline.json 생성.

v1: 내레이션 없음. 자막은 승인 원안 문장 그대로(쪼개기만 함).
세부(가격·4종 이름·제한·일정)는 까만 그래픽 g1~g4와 설명란이 맡는다.
엔딩은 원안 결론형 그대로. 참여 요청·투표 화면·로고 없음, 마지막 컷 여백 없음.
"""
import json

FPS = 30


def fr(x):
    return round(round(x * FPS) / FPS, 3)


plan = [
    # (길이, 화면, 자막들[(컷 안 시작, 문구)])
    (2.6, dict(type='clip', src='4331', **{'in': 2.0}, cx=.62, cy=.5),
     [(0.05, '**새벽 4시**에\n맥도날드 앞에 줄이 섰대요.')]),
    (1.7, dict(type='clip', src='1294', **{'in': 1.0}, cx=.62, cy=.5),
     [(0, '다들 **뭘 사려는** 걸까요?')]),
    (3.6, dict(type='graphic', id='g1', aAt=0.3, aDur=0.8, eAt=1.2, tAt=1.75),
     [(0, "바로 일본 캐릭터 **'치이카와'**\n해피밀 장난감입니다.")]),
    (5.6, dict(type='graphic', id='g2', cAt=0.3, lAt=2.2, xAt=3.2),
     [(0, '**12월 10일** 국내에 처음\n풀리자마자'),
      (2.1, '**1인 구매 제한**이 없어\n일부 매장은 바로 **품절**됐어요.')]),
    (2.8, dict(type='clip', src='3537', **{'in': 1.0}, cx=.6, cy=.5),
     [(0, '기업 입장에선\n비싼 **로열티**를 내야 하지만,')]),
    (2.4, dict(type='clip', src='4915', **{'in': 2.0}, cx=.55, cy=.5),
     [(0, '굿즈가 알아서\n**입소문**을 내주니')]),
    (4.0, dict(type='graphic', id='g3', r0=0.15, r1=0.45, r2=1.6),
     [(0, '**광고비**가 줄고'),
      (1.5, '**매장 방문**까지\n늘어나는 겁니다.')]),
    (3.4, dict(type='graphic', id='g4', aAt=0.2, bAt=0.7, lAt=1.4),
     [(0, '오는 **17일**엔 우사기 등\n2차 4종이 풀리는데,')]),
    (3.6, dict(type='clip', src='p_tram', **{'in': 0.3}, cx=.5, cy=.5, labelText='자료화면 · 홍콩 치이카와 래핑 트램'),
     [(0, '결국 요즘 유통가는'),
      (1.2, "**'귀여움'**이 매출을 여는\n열쇠가 됐습니다.")]),
]

media, captions, sfx = [], [], [(0.02, 's3005.mp3', -8)]
t = 0.0
for k, (dur, seg, caps) in enumerate(plan):
    a, b = fr(t), fr(t + dur)
    m = dict(start=a, end=b, **seg)
    if m['type'] == 'clip':
        m['label'] = m.pop('labelText', '자료화면')
    media.append(m)
    for i, (off, text) in enumerate(caps):
        end = fr(a + caps[i + 1][0]) if i + 1 < len(caps) else b
        captions.append(dict(start=fr(a + off), end=end, text=text))
    if k:
        sfx.append((a - 0.03, 's166.mp3', -10))
    t += dur
D = fr(t)

g = {m['id']: m for m in media if m['type'] == 'graphic'}
g1, g2, g3, g4 = g['g1'], g['g2'], g['g3'], g['g4']
sfx += [(g1['start'] + g1['aAt'], 's2354.mp3', -8), (g1['start'] + g1['eAt'], 's2568.mp3', -9),
        (g1['start'] + g1['tAt'], 's2568.mp3', -10)]
sfx += [(g2['start'] + g2['cAt'], 's2568.mp3', -10), (g2['start'] + g2['lAt'], 's2568.mp3', -9),
        (g2['start'] + g2['xAt'], 's1133.mp3', -7)]
sfx += [(g3['start'] + g3[k], 's2568.mp3', -10) for k in ('r0', 'r1', 'r2')]
sfx += [(g4['start'] + g4['aAt'], 's2568.mp3', -10), (g4['start'] + g4['bAt'], 's2354.mp3', -9)]

tl = dict(fps=FPS, duration=D,
          header=dict(chip='국내', kicker='새벽 4시 오픈런', titleHTML='맥도날드에 무슨 일?'),
          media=media, captions=captions,
          music=dict(file='m983.mp3', offset=0.49, gainDb=-3, fadeOut=0.9),
          sfx=[dict(t=round(x, 3), file=f, gainDb=gn) for x, f, gn in sorted(sfx)])
json.dump(tl, open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', D, 's,', len(media), 'cuts,', len(captions), 'captions,', len(tl['sfx']), 'sfx')
