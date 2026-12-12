#!/usr/bin/env python3
"""016 K-뷰티 가정용 미용기기 수출 — timeline.json 생성.

v1: 내레이션 없음. 자막은 사용자 대본 문장 그대로(사실 확인으로 고친 3번 문장만 수정본).
엔딩은 사용자 대본의 경험질문형(댓글 요청 1개). 까만 투표 화면·로고 없음, 마지막 컷 여백 없음.
"""
import json

FPS = 30


def fr(x):
    return round(round(x * FPS) / FPS, 3)


# 컷 길이(초): 자막 읽기 기준. 녹음이 오면 문장 시점으로 다시 잡는다(v2)
plan = [
    # (길이, 화면, 자막들[(컷 안 시작, 문구)])
    (1.5, dict(type='clip', src='50422', **{'in': 2.0}, cx=.5, cy=.5),
     [(0.05, '한국 **화장품**도 대박인데,')]),
    (2.4, dict(type='clip', src='52163', **{'in': 0.2}, cx=.45, cy=.5),
     [(0, "요즘 외국인들이 **'이 기계'**까지\n싹쓸이하고 있대요.")]),
    (5.6, dict(type='graphic', id='g1', aAt=0.3, bAt=0.7, bDur=1.2, xAt=2.65, pAt=3.05),
     [(0, '지난달 한국 **가정용 미용기기**\n수출이 **4,300만 달러**로'),
      (2.6, '**사상 처음** 4,000만 달러를\n넘겼어요.')]),
    (5.4, dict(type='graphic', id='g2', aAt=0.3, aDur=1.0, sAt=2.45, xAt=2.85),
     [(0, '에이피알 **메디큐브** 기기는\n누적 판매 **800만 대** 중'),
      (2.4, '**60% 이상**이\n해외에서 팔렸고,')]),
    (2.8, dict(type='clip', src='42133', **{'in': 0.0}, cx=.5, cy=.26),
     [(0, '미국 아마존 블프 **미용기기 부문**\n**2위**까지 올랐어요.')]),
    (5.0, dict(type='graphic', id='g3', r0=0.2, r1=2.45, r2=2.65),
     [(0, '미국 **세포라 580여 개 매장**엔\n**앳홈** 기기가,'),
      (2.4, '**얼타뷰티·월마트**엔\n**메디큐브** 기기가 깔리며')]),
    (1.9, dict(type='clip', src='50426', **{'in': 3.0}, cx=.55, cy=.5),
     [(0, '**기초화장품**과 묶여\n팔리고 있어요.')]),
    (3.1, dict(type='clip', src='52163', **{'in': 3.6}, cx=.55, cy=.5),
     [(0, '바르는 화장품 다음은\n집에서 쓰는 **홈케어 기기**까지'),
      (1.8, '**K-뷰티**가 잡은 셈이죠.')]),
    (3.0, dict(type='clip', src='51170', **{'in': 4.0}, cx=.5, cy=.42),
     [(0, '여러분은 집에서 쓰는 뷰티 기기,\n**효과** 보신 거 있나요?'),
      (1.8, '**댓글로 추천**해 주세요!')]),
]

media, captions, sfx = [], [], [(0.02, 's3005.mp3', -8)]
t = 0.0
for k, (dur, seg, caps) in enumerate(plan):
    a, b = fr(t), fr(t + dur)
    m = dict(start=a, end=b, **seg)
    if m['type'] == 'clip':
        m['label'] = '자료화면'
    media.append(m)
    for i, (off, text) in enumerate(caps):
        end = fr(a + caps[i + 1][0]) if i + 1 < len(caps) else b
        captions.append(dict(start=fr(a + off), end=end, text=text))
    if k:
        sfx.append((a - 0.03, 's166.mp3', -10))
    t += dur
D = fr(t)

g = {m['id']: m for m in media if m['type'] == 'graphic'}
g1, g2, g3 = g['g1'], g['g2'], g['g3']
sfx += [(g1['start'] + g1['aAt'], 's2568.mp3', -10), (g1['start'] + g1['bAt'], 's2354.mp3', -8),
        (g1['start'] + g1['xAt'], 's1133.mp3', -7), (g1['start'] + g1['pAt'], 's2568.mp3', -9)]
sfx += [(g2['start'] + g2['aAt'], 's2354.mp3', -8), (g2['start'] + g2['sAt'], 's2568.mp3', -9),
        (g2['start'] + g2['xAt'], 's1133.mp3', -7)]
sfx += [(g3['start'] + g3[k], 's2568.mp3', -10) for k in ('r0', 'r1', 'r2')]

tl = dict(fps=FPS, duration=D,
          header=dict(chip='해외', kicker='K-뷰티, 화장품 다음은', titleHTML="'가정용 미용기기'",
                      compactAt=media[2]['start']),
          media=media, captions=captions,
          music=dict(file='m983.mp3', offset=0.49, gainDb=-3, fadeOut=0.9),
          sfx=[dict(t=round(x, 3), file=f, gainDb=gn) for x, f, gn in sorted(sfx)])
json.dump(tl, open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', D, 's,', len(media), 'cuts,', len(captions), 'captions,', len(tl['sfx']), 'sfx')
