#!/usr/bin/env python3
"""049 아마스빈 게이트 4A 타임라인(대본 v1 · Leda 원음 26.75초 · 803프레임).
원음을 그대로 쓴다: 쉼 편집(trims)·무음 삽입(holds) 없음. 803프레임 = 26.767초라 마지막 0.017초만 build.py의 apad가 무음으로 채운다.
큐 경계는 story_v2.json의 7큐(whisper 문장 경계 중점, 30fps)다. 05a 시작만 377f → 371f(-0.2초)로 당겼다. 4번 줄 소리 끝(12.29초)과 5번 줄 소리 시작(13.05초) 사이 무음 안이다.
그래픽 컷은 done(컷 안에서 모든 요소가 멈추는 초)을 적고, 완성 후 홀드 2.2~2.8초(엔딩 1.0~1.5초)를 여기서 강제한다(hold_check.js가 실제 픽셀로 다시 확인)."""
import json
FRAMES, RAW = 803, 642000 / 24000
fr = lambda n: round(n / 30, 6)
F = lambda s: round(round(s * 30) / 30, 6)
END = fr(FRAMES)
Q = [0, 79, 176, 280, 377, 527, 679]  # story_v2 큐(프레임)
CL, IM = dict(type='clip', label='자료화면'), dict(type='image', label='자료화면')
M = [  # 컷, 시작 프레임, 스틸을 뽑는 초(컷 안), 내용
 ('01a', 0, 1.6, dict(IM, src='6412836.jpg', crop=[745, 1590, 3578, 4108], z0=1.0, z1=1.04, fx=.3, fy=.5, deco='up', done=.4)),
 ('02a', 79, .3, dict(CL, src='5404704', cx=.56, cy=.3, zoom=1.0, deco='cs', **{'in': 3.2})),
 ('02b', 97, 1.8, dict(type='graphic', id='g2', done=.4)),
 ('03a', 176, .4, dict(CL, src='m4519', cx=.54, cy=.668, zoom=1.944, deco='st', **{'in': 0.0})),  # 4K 원본에서 두 사람 뒷모습만 자른다
 ('03b', 200, 1.8, dict(CL, src='m51124', cx=.42, cy=.5, deco='fa', done=.45, **{'in': .8})),
 ('04a', 280, 1.9, dict(IM, src='41337982_f3.05.png', crop=[0, 10, 940, 846], z0=1.0, z1=1.05, fx=.45, fy=.6, deco='wy', zeroAt=.05, growAt=.35, done=.8)),  # 영상 41337982의 3.05초 한 장면. 앞뒤에는 옆얼굴이 나와서 전부 뒷모습인 이 프레임만 천천히 민다
 ('05a', 371, 1.8, dict(type='graphic', id='g5', done=.4)),
 ('05b', 449, 1.8, dict(CL, src='35828801', cx=.45, cy=1.0, zoom=1.56, deco='pe', done=.4, **{'in': 2.0})),
 ('06a', 527, 1.8, dict(type='graphic', id='g6', done=.36)),
 ('06b', 604, 2.1, dict(CL, src='6229611', cx=.3, cy=.5, deco='op', done=.3, **{'in': 7.9})),  # 말 '가게를 살렸습니다' 무렵 CLOSED → OPEN
 ('07a', 679, .7, dict(CL, src='5399637', cx=.56, cy=.5, zoom=1.12, deco='ho', **{'in': 3.4})),
 ('07b', 719, 2.4, dict(type='graphic', id='g7', askAt=1.45, done=1.75)),  # 전용 엔딩 카드. '절대'부터는 가운데 질문이 자막을 대신한다
]
C = [(0, '망해가던 **버블티**'), (1.02, '매출이 **2배** 뛰었습니다'),
 (fr(79), '매장 **절반 이상**이'), (4.14, '사라진 **아마스빈**인데요'),
 (fr(176), '**대학생 둘**이'), (6.88, '추억을 지키려고'), (7.78, '**팬 계정**을 열었죠'),
 (fr(280), '왜 사람들은'), (10.44, '**남의 가게**를'), (10.98, '직접 **살리러** 갔을까요?'),
 (fr(371), '**억지 광고**엔'), (13.8, '닫던 지갑이'), (fr(449), '**진심 어린** 추억엔'), (16.12, '**바로** 열렸거든요'),
 (fr(527), '결국 **수억짜리 광고**가'), (19.56, '**아니라**'), (fr(604), '‘**내 추억 지키기**’가'), (21.18, '**가게**를 살렸습니다'),
 (fr(679), '여러분 **마음속**')]
START = {c: fr(f) for c, f, *_ in M}
X = lambda cut, u, s, g, why: dict(t=round(START[cut] + u, 3), file=f's{s}.mp3', gainDb=g, why=why)
SFX = [  # 16개, 전부 -11~-15dB. 컷 전환음은 넣지 않는다
 X('01a', .32, 1993, -11, "'2배' 카운터 도달"),
 X('02b', .1, 2568, -14, '가게 200칸이 꺼짐'),
 X('02b', .34, 1989, -12, "'-65.8%' 도달"),
 X('03b', .1, 2354, -13, "'그날까지' 말풍선"),
 X('03b', .35, 2568, -15, "팬 계정 '아마스빈아랑해' 이름표"),
 X('04a', .08, 2354, -14, "'왜 남의 가게를' 질문"),
 X('04a', .4, 2568, -15, "이유 칩 '공감 소비'(칩 3개에 한 번만)"),
 X('05a', .22, 1989, -11, "'억지 광고' X 도장"),
 X('05b', .28, 1993, -12, '열린 지갑'),
 X('06a', .06, 2568, -14, '폐점 안내문'),
 X('06a', .24, 1989, -12, "'수억짜리 광고' X 도장"),
 X('06b', .16, 2354, -13, "'내 추억 지키기' 체크"),
 X('06b', 1.4, 2568, -13, '간판이 OPEN으로 넘어감'),
 X('07b', .05, 2354, -13, '엔딩 카드 등장'),
 X('07b', .7, 2568, -15, '댓글·구독 바'),
 X('07b', 1.5, 1993, -14, '질문 밑줄'),
]
nxt = [f for _, f, *_ in M[1:]] + [FRAMES]
media = [dict(cut=c, start=fr(f), end=fr(n), still=st, **d) for (c, f, st, d), n in zip(M, nxt)]
caps = [dict(start=F(s), end=F(C[i + 1][0]) if i + 1 < len(C) else START['07b'], text=t) for i, (s, t) in enumerate(C)]
assert round(END * 30) == FRAMES and 0 <= END - RAW < 1 / 30
starts = [f for _, f, *_ in M]
near = {q: min(starts, key=lambda s: abs(s - q)) for q in Q}
assert all(abs(q - s) <= 9 for q, s in near.items()), near  # 큐 ±0.3초
assert {q: s for q, s in near.items() if q != s} == {377: 371}
assert all(a['end'] > a['start'] for a in media + caps)
assert 14 <= len(SFX) <= 16 and all(-15 <= s['gainDb'] <= -11 for s in SFX)
n30 = lambda m: round(m['end'] * 30) - round(m['start'] * 30)
for m in media:
    if 'done' in m:
        m['hold'] = round(n30(m) / 30 - m['done'], 2)
        lo, hi = (1.0, 1.5) if m.get('id') == 'g7' else (2.2, 2.8)
        assert lo <= m['hold'] <= hi, (m['cut'], m['hold'])
json.dump(dict(fps=30, duration=END, frames=FRAMES, header=dict(chip='국내', lines=['아마스빈 매출 2배', '2030이 가게를 살렸다']), media=media, captions=caps,
               music=dict(file='m529.mp3', offset=0, matchDb=-3.9, gainDb=-3,  # matchDb: 곡 자체 음량(앞 27초 -14.0 LUFS)을 기준 곡 m983(-17.9 LUFS)에 맞춘다. 정본 gainDb -3은 그대로
                          duck=True, duckThreshold=.1, duckRatio=2, fadeOut=1.0),
               sfx=SFX, voice=dict(file='049_amasvin_leda.wav', gainDb=3, holds=[], trims=[])),  # 4B에서 쉼 편집 없이 원음 그대로
          open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
dur = lambda f: sum(n30(m) for m in media if f(m)) / 30
live, tot = dur(lambda m: m['type'] != 'graphic'), FRAMES / 30
print(len(media), '컷', FRAMES, '프레임', round(tot, 3), f"초 · 실사(전부 무료 스톡) {live:.2f}초 {live / tot:.1%} · 직접 만든 그래픽 {tot - live:.2f}초 {1 - live / tot:.1%} · SFX {len(SFX)}개")
print({m['cut']: m['hold'] for m in media if 'hold' in m})
