#!/usr/bin/env python3
"""003 스벅 헬로키티 v2 timeline.json 생성 (본인 내레이션 · 1.1배속).

녹음 원본 ../녹음/내레이션_원본_261211.m4a 를 아래 PIECES 구간으로 잘라 1.1배속으로 붙인 것이
src/voice/narration_v2.wav. 화면·자막 시점은 원본 녹음의 단어 시점(받아쓰기)을 out()으로 옮겨 잡는다.
"""
import json

TEMPO = 1.1
# (원본 시작, 원본 끝, v2 파일 안의 시작) — narration_v2.wav를 만들 때 쓴 구간
PIECES = [
    (1.22, 4.10, 0.120),    # 스타벅스 매장 앞에, 다시 오픈런 줄이 섰대요.
    (4.47, 9.04, 2.969),    # 오후 2시, 음료를 사면 … 헬로키티 컵 때문인데요.
    (9.28, 12.88, 7.353),   # 점심때부터 줄을 서고, 중고로는 4만 원까지 올라와요.
    (12.88, 17.36, 10.851), # 헬로키티에 겨울 프리퀀시까지 겹치면서, 11월 카드 결제액이
    (17.55, 20.31, 15.178), # 1,385억 원, 올해 최대를 찍었어요.
    (20.89, 24.13, 17.915), # 편의점 빼빼로 세트까지 캐릭터 협업이 휩쓸면서,
    (24.35, 27.09, 21.125), # 유통가에선 '귀여워야 팔린다'는 말까지 나와요.
    (27.64, 29.40, 23.853), # 결국 귀여운 건 못 참는 거죠.
    (29.91, 33.29, 25.678), # 여러분은 굿즈 받으려고 오픈런, 해본 적 있어요?
    (33.36, 36.31, 28.981), # 있으면 A, 절대 안 간다면 B!
]


def out(t):
    """원본 녹음 시점 → v2 영상 시점"""
    for s, e, o in PIECES:
        if s <= t <= e:
            return round(o + (t - s) / TEMPO, 3)
    raise ValueError(t)


def start(k):
    return round(PIECES[k][2] + 0.1 / TEMPO, 3)   # 앞 여유 0.1초 지나 말이 시작


D = round(out(36.16) + 1.2, 2)          # 마지막 'B!' 뒤 1.2초

S2, S3, S4, S5a, S6, S7, S8 = (round(PIECES[k][2], 3) for k in (1, 2, 3, 5, 7, 8, 9))
t_first = out(6.08)        # 선착순으로
t_eleven = out(15.48)      # 11월
t_bill = out(17.65)        # 1,385억 원
t_max = out(18.80)         # 올해 최대
t_yu = out(24.45)          # 유통가에선
t_A, t_B = out(33.76), out(35.14)

media = [
    dict(start=0, end=S2, type='graphic', id='g1', stampAt=round(out(2.70) - 0, 3)),
    dict(start=S2, end=t_first, type='clip', src='41229', **{'in': 0.8}, cx=.5, cy=.5, label='자료화면'),
    dict(start=t_first, end=S3, type='graphic', id='g2'),
    dict(start=S3, end=S4, type='graphic', id='g3', topAt=round(out(11.26) - S3, 3)),
    dict(start=S4, end=t_eleven, type='clip', src='3574', **{'in': 1.0}, cx=.5, cy=.5, label='자료화면'),
    dict(start=t_eleven, end=S5a, type='graphic', id='g4', nAt=round(t_bill - 1.0 - t_eleven, 3),
         badgeAt=round(t_max - t_eleven, 3)),
    dict(start=S5a, end=t_yu, type='clip', src='42124', **{'in': 4.6}, cx=.62, cy=.5, label='자료화면'),
    dict(start=t_yu, end=out(25.78), type='clip', src='50477', **{'in': 3.0}, cx=.5, cy=.5, label='자료화면'),
    dict(start=out(25.78), end=S7, type='clip', src='2710', **{'in': 2.0}, cx=.5, cy=.5, label='자료화면'),
    dict(start=S7, end=S8, type='clip', src='223', **{'in': 2.0}, cx=.5, cy=.5, label='자료화면'),
    dict(start=S8, end=D, type='graphic', id='g5', aAt=round(t_A - S8, 3), bAt=round(t_B - S8, 3),
         cmAt=round(out(36.10) - S8, 3)),
]
# 1번 컷 도장은 '오픈런' 말하는 순간
media[0]['stampAt'] = out(2.70)

captions = [
    (start(0), out(2.34), '스타벅스 매장 앞에,'),
    (out(2.34), S2, '다시 **오픈런** 줄이 섰대요'),
    (S2 + 0.09, t_first, '오후 2시, **음료를 사면**'),
    (t_first, S3, '선착순으로 담아 주는\n**헬로키티 컵** 때문인데요'),
    (S3 + 0.09, out(10.68), '점심때부터 **줄을 서고**,'),
    (out(10.68), S4, '중고로는 **4만 원**까지\n올라와요'),
    (S4 + 0.09, t_eleven, '헬로키티에 **겨울 프리퀀시**까지\n겹치면서'),
    (t_eleven, t_bill, '11월 카드 결제액이'),
    (t_bill, S5a, '**1,385억 원**,\n**올해 최대**를 찍었어요'),
    (S5a + 0.15, t_yu, '편의점 빼빼로 세트까지\n**캐릭터 협업**이 휩쓸면서'),
    (t_yu, S7, "유통가에선 '**귀여워야 팔린다**'는\n말까지 나와요"),
    (S7 + 0.09, S8, '결국 **귀여운 건**\n못 참는 거죠'),
]

sfx = [(0.02, 's3005.mp3', -8)]
g1 = media[0]
sfx += [(0.35, 's2568.mp3', -12), (0.65, 's2568.mp3', -12), (0.95, 's2568.mp3', -12),
        (g1['stampAt'], 's2364.mp3', -7)]
for m in media[1:]:
    if m.get('id') != 'g5':
        sfx.append((m['start'] - 0.03, 's166.mp3', -11))
g2, g3, g4, g5 = (m for m in media if m['type'] == 'graphic' and m['id'] != 'g1')
sfx += [(g2['start'] + 0.25, 's2364.mp3', -9)]
sfx += [(g3['start'] + 0.35 + 0.25 * i, 's2568.mp3', -11) for i in range(3)]
sfx += [(g3['start'] + g3['topAt'], 's2356.mp3', -8)]
sfx += [(g4['start'] + g4['nAt'], 's2354.mp3', -8), (g4['start'] + g4['badgeAt'], 's1133.mp3', -8)]
sfx += [(g5['start'] - 0.03, 's1464.mp3', -11), (g5['start'] + g5['aAt'], 's2568.mp3', -9),
        (g5['start'] + g5['bAt'], 's2568.mp3', -9)]

tl = dict(fps=30, duration=D,
          header=dict(chip='국내', kicker='컵 하나 받으려 오픈런?', titleHTML='스벅 헬로키티, 왜 떠?'),
          media=media,
          captions=[dict(start=round(a, 3), end=round(b, 3), text=t) for a, b, t in captions],
          voice=dict(file='narration_v2.wav', gainDb=3),
          music=dict(file='m983.mp3', offset=0.49, gainDb=-3, duck=True, duckThreshold=0.1, duckRatio=2),
          sfx=[dict(t=round(t, 3), file=f, gainDb=g) for t, f, g in sorted(sfx)])
json.dump(tl, open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok D =', D, '|', len(tl['sfx']), 'sfx')
for m in media:
    print(f"  {m['start']:6.2f}-{m['end']:6.2f} {m.get('id') or m.get('src')}")
