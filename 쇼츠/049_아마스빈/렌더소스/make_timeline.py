#!/usr/bin/env python3
"""049 아마스빈 4A·4B v2 타임라인(대본 v2 5줄 · Leda v2 원음 21.34초 → 쉼 편집 19.69초 · 591프레임).
원음에서 문장 경계 쉼 4곳만 0.30초로 다듬는다(TRIMS). 배속·재합성 없음. 591프레임 = 19.700초라 마지막 0.010초만 build.py의 apad가 무음으로 채운다.
CUE는 원음(v2) whisper 문장 경계 중점에서 누적 트림을 빼고 30fps로 맞춘 값(story_v2.json과 같다)이고, 그 자리는 앞 문장 끝소리와 겹친다.
그래서 컷·자막은 큐에서 0.30초 안으로 늦춰 실제 무음 GAP 안에서만 바꾼다. 여기서 assert로 강제한다.
그래픽·오버레이 컷은 done(컷 안에서 모든 요소가 멈추는 초)을 적고, 완성 후 홀드 2.2~2.8초(엔딩 1.0~1.5초)를 강제한다(hold_check.js가 실제 픽셀로 다시 확인)."""
import json
RATE, RAW_N, FRAMES = 24000, 512160, 591
TRIMS = [(3.029, .28), (8.38, .41), (14.87, .49), (17.52, .47)]  # 원음 기준 (시작, 길이) 초. 앞뒤에 0.11~0.19초씩 남겨 말끝·첫소리를 건드리지 않는다
SIL = [(2.86, 3.44), (8.23, 8.94), (14.68, 15.47), (17.37, 18.14)]  # 원음의 문장 경계 쉼(-35dB, 10ms)
CUE0 = [0, 3.033333, 8.4, 14.966667, 17.7]  # 원음 기준 큐
fr = lambda n: round(n / 30, 6)
F = lambda s: round(round(s * 30) / 30, 6)
END, EDIT_N = fr(FRAMES), RAW_N - sum(round(d * RATE) for _, d in TRIMS)
CUT_SUM = [round(sum(d for _, d in TRIMS[:i]), 3) for i in range(5)]  # 0 / .28 / .69 / 1.18 / 1.65
Q = [round((c - x) * 30) for c, x in zip(CUE0, CUT_SUM)]  # 0 83 231 414 482
GAP = [(round(a - CUT_SUM[i], 3), round(b - CUT_SUM[i + 1], 3)) for i, (a, b) in enumerate(SIL)]  # 편집본의 문장 경계 무음
LINE = [0, 86, 240, 420, 490]  # 줄마다 첫 컷이 시작하는 프레임
CL, IM = dict(type='clip', label='자료화면'), dict(type='image', label='자료화면')
M = [  # 컷, 시작 프레임, 스틸을 뽑는 초(컷 안), 내용
 ('01a', 0, 1.8, dict(IM, src='6412836.jpg', crop=[745, 1590, 3578, 4108], z0=1.0, z1=1.04, fx=.3, fy=.5, deco='up', done=.4)),
 ('02a', 86, 1.8, dict(type='graphic', id='g2', done=.333)),
 ('02b', 162, 1.8, dict(CL, src='m51124', cx=.42, cy=.5, deco='fa', done=.4, **{'in': .8})),
 ('03a', 240, 1.0, dict(IM, src='41337982_f3.05.png', crop=[0, 10, 940, 846], z0=1.0, z1=1.07, fx=.45, fy=.6, deco='cr')),  # 영상 41337982의 3.05초 한 장면. 앞뒤에는 옆얼굴이 나와서 전부 뒷모습인 이 프레임만 천천히 민다
 ('03b', 297, 3.0, dict(type='graphic', id='g6', done=1.833)),
 ('04a', 420, 1.3, dict(CL, src='35828801', cx=.45, cy=1.0, zoom=1.56, deco='me', done=.133, **{'in': 2.0})),
 ('05a', 490, .45, dict(CL, src='37641753', cx=.93, cy=.72, zoom=1.12, bright=.05, deco='ho', **{'in': 6.6})),
 ('05b', 516, 2.1, dict(type='graphic', id='g7', askAt=1.1, done=1.4)),  # 전용 엔딩 카드. 가운데 질문이 자막을 대신한다
]
C = [(0, '망해가던 **아마스빈**'), (1.1, '매출이 갑자기 **2배** 뛰었습니다'),
 (fr(86), '매장 **절반 넘게** 닫자'), (4.85, '**대학생 둘**이'), (5.7, '**팬 계정** 열고'), (6.45, '살리자는 글을 올렸거든요'),
 (fr(240), '사람들이 **진짜로** 몰려가자'), (fr(297), '폐점이 **확정됐던**'), (11.2, '**경북대 북문점**은'), (12.6, '그 **결정을 철회**했습니다'),
 (fr(420), '**광고 없이도**,'), (14.97, '**추억이 살린** 셈이죠'),
 (fr(490), '여러분 **마음속**')]
START = {c: fr(f) for c, f, *_ in M}
X = lambda cut, u, s, g, why: dict(t=round(START[cut] + u, 3), file=f's{s}.mp3', gainDb=g, why=why)
SFX = [  # 14개, 전부 -11~-15dB. 컷 전환음은 넣지 않는다
 X('01a', .32, 1993, -11, "'2배' 카운터 도달"),
 X('02a', .08, 2568, -14, '가게 200칸이 꺼짐'),
 X('02a', .3, 1989, -12, "'-65.8%' 도달"),
 X('02b', .1, 2354, -13, "'그날까지' 말풍선"),
 X('02b', .34, 2568, -15, "팬 계정 '아마스빈아랑해' 이름표"),
 X('03b', .05, 2568, -14, '폐점 안내문'),
 X('03b', .42, 1989, -12, "'폐점이 확정됐던 매장' 표시"),
 X('03b', .8, 2354, -14, '손님 몰림'),
 X('03b', 1.46, 1993, -11, "'폐점 결정 철회'"),
 X('03b', 1.7, 2568, -15, '배달·가맹 수치 띠'),
 X('04a', .05, 2354, -13, "'광고 없이도 추억이 살린 셈'"),
 X('05b', .05, 2354, -13, '엔딩 카드 등장'),
 X('05b', .55, 2568, -15, '댓글·구독 바'),
 X('05b', 1.15, 1993, -14, '질문 밑줄'),
]
nxt = [f for _, f, *_ in M[1:]] + [FRAMES]
media = [dict(cut=c, start=fr(f), end=fr(n), still=st, **d) for (c, f, st, d), n in zip(M, nxt)]
caps = [dict(start=F(s), end=F(C[i + 1][0]) if i + 1 < len(C) else START['05b'], text=t) for i, (s, t) in enumerate(C)]
assert EDIT_N == 472560 and 0 <= END - EDIT_N / RATE < 1 / 30
assert Q == [0, 83, 231, 414, 482], Q
starts = [f for _, f, *_ in M]
assert all(f in starts and abs(f - q) <= 9 for f, q in zip(LINE, Q))  # 큐 ±0.3초
assert all(a <= f / 30 <= b and .295 <= b - a <= .305 for f, (a, b) in zip(LINE[1:], GAP)), GAP  # 줄이 바뀌는 컷은 무음 안에서만
assert 6 <= len(M) <= 8 and all(not (a['type'] == b['type'] == 'graphic') for a, b in zip(media, media[1:]))  # 그래픽 화면이 연달아 나오지 않는다
assert all(a['end'] > a['start'] for a in media + caps)
assert 14 <= len(SFX) <= 16 and all(-15 <= s['gainDb'] <= -11 for s in SFX)
n30 = lambda m: round(m['end'] * 30) - round(m['start'] * 30)
for m in media:
    if 'done' in m:
        m['hold'] = round(n30(m) / 30 - m['done'], 2)
        lo, hi = (1.0, 1.5) if m.get('id') == 'g7' else (2.2, 2.8)
        assert lo <= m['hold'] <= hi, (m['cut'], m['hold'])
json.dump(dict(fps=30, duration=END, frames=FRAMES, header=dict(chip='국내', lines=['아마스빈 매출 2배', '2030이 가게를 살렸다']), media=media, captions=caps,
               music=dict(file='m529.mp3', offset=0, matchDb=-3.9, gainDb=-3,  # matchDb: 곡 자체 음량을 기준 곡 m983(-17.9 LUFS)에 맞춘다. 정본 gainDb -3은 그대로
                          duck=True, duckThreshold=.1, duckRatio=2, fadeOut=1.0),
               sfx=SFX, voice=dict(file='049_amasvin_leda_v2.wav', gainDb=3, holds=[], trims=[dict(at=a, dur=d) for a, d in TRIMS])),
          open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
dur = lambda f: sum(n30(m) for m in media if f(m)) / 30
live, tot = dur(lambda m: m['type'] != 'graphic'), FRAMES / 30
print(len(media), '컷', FRAMES, '프레임', round(tot, 3), f"초 · 실사(전부 무료 스톡) {live:.2f}초 {live / tot:.1%} · 직접 만든 그래픽 {tot - live:.2f}초 {1 - live / tot:.1%} · SFX {len(SFX)}개")
print({m['cut']: m['hold'] for m in media if 'hold' in m}, '무음', GAP)
