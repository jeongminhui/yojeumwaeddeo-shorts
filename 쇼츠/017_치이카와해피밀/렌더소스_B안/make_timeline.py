#!/usr/bin/env python3
"""017 B안 — 제안 대본(2026-12-13) 기준 timeline.json 생성.

v2(실사 최대): 내레이션 없음. 자막은 제안 대본 문장 그대로(줄만 나눔).
v1의 그래픽 3장 중 숫자가 꼭 필요한 g1(4,800원 = 피규어 1개, 품절)과 g3(4종씩 두 번)만 남기고,
나머지는 실사(밤 맥도날드 매장·치이카와 래핑 열차 2장·중고 쇼핑 휴대폰·실제 긴 줄·서울 비 오는 거리)로 바꿨다.
g3는 두 번 나온다: 1차·2차 단계 → (실제 줄 영상) → 2차 강조.
v3(20.5초): 마지막 경험 질문 컷을 빼고 '남은 4종은 17일' + 12.17 강조 그래픽에서 끝낸다(답이 나오는 장면에서 종료).
v4(22.5초): 치이카와 사진 두 장이 너무 빨리 지나간다는 피드백 → 각 1.5초에서 2.6·2.4초로, 얼굴·캐릭터 쪽으로 바짝 크롭, 확대는 1.03배로 거의 고정.
캡션이 없는 컷(caps=[])은 앞 자막을 이어 보여 준다.
"""
import json

FPS = 30


def fr(x):
    return round(round(x * FPS) / FPS, 3)


plan = [
    (1.3, dict(type='clip', src='4331', **{'in': 2.0}, cx=.62, cy=.5),
     [(0.05, '햄버거 세트 사려고\n비 오는 **새벽 4시**부터 줄을 섰대요.')]),
    (1.5, dict(type='clip', src='px19193257', **{'in': 9.0}, cx=.5, cy=.56,
               labelText='자료화면 · 해외 맥도날드 매장'), []),
    (2.6, dict(type='clip', src='p_hankyu', **{'in': 0.0}, cx=.5, cy=.5,
               labelText='자료화면 · 치이카와 래핑 열차 (일본 한큐)'),
     [(0, '지난 10일 한국에 처음 나온\n맥도날드 **치이카와 해피밀**이에요.')]),
    (2.4, dict(type='clip', src='p_tram', **{'in': 0.3}, cx=.5, cy=.5,
               labelText='자료화면 · 치이카와 래핑 트램 (홍콩)'), []),
    (4.4, dict(type='graphic', id='g1', aAt=0.25, aDur=0.7, eAt=0.95, xAt=2.3),
     [(0, '**4,800원** 세트에\n피규어가 하나씩인데,'),
      (2.0, '문 열자마자\n**품절**된 매장도 있었어요.')]),
    (3.4, dict(type='clip', src='42136', **{'in': 1.0}, cx=.5, cy=.5,
               labelText='자료화면 · 중고 매물 호가 1만 원+ (12.11~13 보도)'),
     [(0, '중고로는 장난감만\n**만 원 넘게** 팔리고요.')]),
    (2.6, dict(type='graphic', id='g3', aAt=0.2, bAt=0.6, hAt=99),
     [(0, '8종을 두 번에 나눠\n**4종씩** 파니까,')]),
    (2.0, dict(type='clip', src='px6229548', **{'in': 3.0}, cx=.55, cy=.5,
               labelText='자료화면 · 매장 앞 대기 줄'),
     [(0, '모으려는 사람들이\n**첫날** 몰린 거죠.')]),
    (2.3, dict(type='graphic', id='g3b', view='g3', aAt=-3, bAt=-3, hAt=0.25),
     [(0, '남은 4종은\n**17일**에 나와요.')]),
]

media, captions, sfx = [], [], [(0.02, 's3005.mp3', -8)]
t = 0.0
for k, (dur, seg, caps) in enumerate(plan):
    a, b = fr(t), fr(t + dur)
    m = dict(start=a, end=b, **seg)
    if m['type'] == 'clip':
        m['label'] = m.pop('labelText', '자료화면')
    media.append(m)
    for off, text in caps:
        captions.append(dict(start=fr(a + off), end=None, text=text))
    if k:
        sfx.append((a - 0.03, 's166.mp3', -10))
    t += dur
D = fr(t)
for i, c in enumerate(captions):
    c['end'] = captions[i + 1]['start'] if i + 1 < len(captions) else D

gs = [m for m in media if m['type'] == 'graphic']
for m in gs:
    st = m['start']
    if m['id'] == 'g1':
        sfx += [(st + m['aAt'], 's2354.mp3', -8), (st + m['eAt'], 's2568.mp3', -9), (st + m['xAt'], 's1133.mp3', -7)]
    elif m.get('view', m['id']) == 'g3':
        sfx += [(st + x, f, gn) for x, f, gn in [(m['aAt'], 's2568.mp3', -10), (m['bAt'], 's2568.mp3', -10),
                                               (m['hAt'], 's2354.mp3', -9)] if 0 <= x < m['end'] - st]

tl = dict(fps=FPS, duration=D,
          header=dict(chip='국내', kicker='새벽 4시 오픈런', titleHTML='햄버거 말고 장난감'),
          media=media, captions=captions,
          music=dict(file='m983.mp3', offset=0.49, gainDb=-3, fadeOut=0.9),
          sfx=[dict(t=round(x, 3), file=f, gainDb=gn) for x, f, gn in sorted(sfx)])
json.dump(tl, open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', D, 's,', len(media), 'cuts,', len(captions), 'captions,', len(tl['sfx']), 'sfx')
