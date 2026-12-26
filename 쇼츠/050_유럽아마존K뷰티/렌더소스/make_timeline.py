#!/usr/bin/env python3
"""050 유럽아마존K뷰티 4A 타임라인(대본 v1 5줄 · Leda 원음 21.450초 → 쉼 편집 20.200초 · 606프레임).
원음에서 문장 경계 쉼 4곳만 약 0.30초로 다듬는다(TRIMS, 합 1.25초). 배속·재합성 없음. 484,800샘플 = 20.200초 = 606프레임이라 끝에 무음을 채우지 않는다.
CUE는 편집본의 문장 경계 무음 중점을 30fps로 맞춘 값(story_v2.json과 같다)이고, 줄이 바뀌는 컷·자막은 모두 그 무음 안에서 바뀐다. assert로 강제한다.
그래픽·오버레이 컷은 done(컷 안에서 모든 요소가 멈추는 초)을 적고, 완성 후 홀드 2.2~2.8초(엔딩 1.0~1.5초)를 강제한다(hold_check.js가 실제 픽셀로 다시 확인)."""
import json
RATE, RAW_N, FRAMES = 24000, 514800, 606
TRIMS = [(3.67, .47), (9.66, .36), (15.35, .37), (18.96, .05)]  # 원음 기준 (시작, 길이) 초. 후보보다 0.02초씩 앞당겨 다음 문장 첫소리 앞에 0.02~0.03초를 남긴다
SIL = [(3.39, 4.17), (9.38, 10.04), (15.07, 15.74), (18.67, 19.04)]  # 원음의 문장 경계 쉼(-35dB, 10ms. 앞의 셋째·넷째·첫째에는 숨소리가 섞여 있다)
fr = lambda n: round(n / 30, 6)
F = lambda s: round(round(s * 30) / 30, 6)
END, EDIT_N = fr(FRAMES), RAW_N - sum(round(d * RATE) for _, d in TRIMS)
CUT_SUM = [round(sum(d for _, d in TRIMS[:i]), 3) for i in range(5)]  # 0 / .47 / .83 / 1.20 / 1.25
GAP = [(round(a - CUT_SUM[i], 3), round(b - CUT_SUM[i + 1], 3)) for i, (a, b) in enumerate(SIL)]  # 편집본의 문장 경계 무음
Q = [0, 106, 272, 432, 529]  # 큐 = 줄마다 첫 컷이 시작하는 프레임
CL = dict(type='clip', label='자료화면')
M = [  # 컷, 시작 프레임, 스틸을 뽑는 초(컷 안), 내용
 ('01a', 0, .5, dict(CL, src='m4348', cx=.62, cy=.5, deco='eu', **{'in': 7.2})),
 ('01b', 27, 1.8, dict(type='graphic', id='g1', done=.4)),
 ('02a', 106, 1.8, dict(CL, src='7316385', cx=.5, cy=.86, bright=.02, deco='tp', done=.4, **{'in': .3})),
 ('02b', 195, 1.8, dict(CL, src='6595373', cx=1.0, cy=.2, deco='ex', done=.333, **{'in': 3.0})),
 ('03a', 272, 1.8, dict(CL, src='7305326', cx=.62, cy=.5, deco='why', done=.4, **{'in': 3.0})),
 ('03b', 352, 1.8, dict(type='graphic', id='g3', done=.4)),
 ('04a', 432, 2.2, dict(CL, src='40383470', cx=.5, cy=.5, deco='nx', done=1.0, **{'in': 2.0})),
 ('05a', 529, 2.1, dict(type='graphic', id='g7', askAt=.9, done=1.2)),  # 전용 엔딩 카드. 가운데 질문이 자막을 대신한다
]
C = [(0, '**유럽 5개국**'), (.94, '아마존 뷰티 **1위**가'), (2.13, '전부 **한국 화장품**?'),
 (fr(106), '각국 상위 10개 중'), (4.8, '**절반 넘게**가 한국 제품이고'), (fr(195), '유럽 수출은'), (7.33, '**중국까지** 넘어섰어요'),
 (fr(272), '브랜드보다'), (9.77, '**성분과 기능**을 보는'), (11.1, '유럽 소비자들이'), (12.3, '**가성비** 좋은 한국 제품을'), (13.77, '고른 거죠'),
 (fr(432), 'K-뷰티 세계편 **첫 편**,'), (16.0, '다음 편은 **브라질** 얘기예요')]
START = {c: fr(f) for c, f, *_ in M}
X = lambda cut, u, s, g, why: dict(t=round(START[cut] + u, 3), file=f's{s}.mp3', gainDb=g, why=why)
SFX = [  # 15개, 전부 -11~-15dB. 컷 전환음은 넣지 않는다
 X('01b', .05, 2354, -13, '5개국 순위판 등장'),
 X('01b', .3, 1993, -11, "'한국 제품 1위' 5칸 완성"),
 X('02a', .08, 2568, -14, '톱10 칸이 채워짐'),
 X('02a', .32, 1989, -12, "'28개 (56%)' 도달"),
 X('02b', .05, 2568, -14, '수출 막대가 자람'),
 X('02b', .28, 1993, -11, "'EU가 중국을 1,000만 달러 앞섬'"),
 X('03a', .05, 2568, -15, "'브랜드 인지도' 지움"),
 X('03a', .28, 2354, -13, "'성분 · 기능' 체크"),
 X('03b', .05, 2568, -14, '코트라 인용 카드'),
 X('03b', .3, 1989, -12, "'현지 수요가 빠르게 늘고 있다'"),
 X('04a', .05, 2354, -14, "'EP.01 유럽'"),
 X('04a', .75, 1993, -12, "'NEXT 브라질'"),
 X('05a', .05, 2354, -13, '엔딩 카드 등장'),
 X('05a', .5, 2568, -15, '댓글·구독 바'),
 X('05a', .95, 1993, -14, '질문 밑줄'),
]
nxt = [f for _, f, *_ in M[1:]] + [FRAMES]
media = [dict(cut=c, start=fr(f), end=fr(n), still=st, **d) for (c, f, st, d), n in zip(M, nxt)]
caps = [dict(start=F(s), end=F(C[i + 1][0]) if i + 1 < len(C) else START['05a'], text=t) for i, (s, t) in enumerate(C)]
assert EDIT_N == 484800 and EDIT_N * 30 == FRAMES * RATE  # 20.200초 = 606프레임 정확
starts = [f for _, f, *_ in M]
assert all(f in starts for f in Q)
assert all(a <= f / 30 <= b and .295 <= b - a <= .325 for f, (a, b) in zip(Q[1:], GAP)), GAP  # 줄이 바뀌는 컷은 무음 안에서만
assert all(not (a['type'] == b['type'] == 'graphic') for a, b in zip(media, media[1:]))  # 전용 그래픽 화면이 연달아 나오지 않는다
assert sum(m['type'] == 'clip' for m in media) >= 5 and len({m['src'] for m in media if 'src' in m}) == sum('src' in m for m in media)  # 실사 5컷 이상, 재사용 없음
assert all(a['end'] > a['start'] for a in media + caps)
assert 14 <= len(SFX) <= 16 and all(-15 <= s['gainDb'] <= -11 for s in SFX)
n30 = lambda m: round(m['end'] * 30) - round(m['start'] * 30)
for m in media:
    if 'done' in m:
        m['hold'] = round(n30(m) / 30 - m['done'], 2)
        lo, hi = (1.0, 1.5) if m.get('id') == 'g7' else (2.2, 2.8)
        assert lo <= m['hold'] <= hi, (m['cut'], m['hold'])
json.dump(dict(fps=30, duration=END, frames=FRAMES, header=dict(chip='해외', lines=['유럽 5개국 아마존 뷰티 1위', '전부 한국 화장품?']), media=media, captions=caps,
               music=dict(file='m852.mp3', offset=0, matchDb=-2.8, gainDb=-3,  # matchDb: 실제로 쓰는 앞 20.2초(-14.9 LUFS)를 기준 곡 m983의 같은 구간(-17.7 LUFS)에 맞춘다. 정본 gainDb -3은 그대로
                          duck=True, duckThreshold=.1, duckRatio=2, fadeOut=1.0),
               sfx=SFX, voice=dict(file='050_europe_amazon_kbeauty_leda.wav', gainDb=3, holds=[], trims=[dict(at=a, dur=d) for a, d in TRIMS])),
          open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
dur = lambda f: sum(n30(m) for m in media if f(m)) / 30
live, tot = dur(lambda m: m['type'] != 'graphic'), FRAMES / 30
print(len(media), '컷', FRAMES, '프레임', round(tot, 3), f"초 · 실사(전부 무료 스톡) {live:.2f}초 {live / tot:.1%} · 전용 그래픽 화면 {tot - live:.2f}초 {1 - live / tot:.1%} · SFX {len(SFX)}개")
print({m['cut']: m['hold'] for m in media if 'hold' in m}, '무음', GAP)
