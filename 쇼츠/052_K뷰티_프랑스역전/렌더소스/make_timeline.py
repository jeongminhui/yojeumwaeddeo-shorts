#!/usr/bin/env python3
"""052 K뷰티_프랑스역전 4A 타임라인(대본 v2 5줄 · Leda 정규화본 21.760초 · 쉼 편집 없음 · 652프레임 21.733초).
원음(522,240샘플 = 21.760초)을 그대로 쓴다(trims 없음). 652프레임 = 21.7333초라 끝 0.0267초는 build.py의 apad/atrim이 자른다(원음 끝은 이미 무음).
CUE는 정규화본의 문장 경계 무음 중점을 30fps로 맞춘 값(story_v2.json과 같다: 0 / 94 / 200 / 387 / 555프레임)이고, 줄이 바뀌는 컷·자막은 모두 그 무음 안에서 바뀐다. assert로 강제한다.
그래픽·오버레이 컷은 done(컷 안에서 모든 요소가 멈추는 초)을 적고, 완성 후 홀드 2.2~2.8초(엔딩 1.0~1.5초)를 강제한다(hold_check.js가 실제 픽셀로 다시 확인)."""
import json
RATE, RAW_N, FRAMES = 24000, 522240, 652
SIL = [(2.88, 3.52), (6.43, 7.13), (12.61, 13.02), (18.39, 18.93)]  # 정규화본의 문장 경계 −35dB 침묵(README 게이트 3 v2)
fr = lambda n: round(n / 30, 6)
END = fr(FRAMES)
CUT_SUM = [0, 0, 0, 0, 0]  # trims 없음
GAP = SIL
Q = [0, 94, 200, 387, 555]  # 큐 = 줄마다 첫 컷이 시작하는 프레임 (0 / 3.133333 / 6.666667 / 12.900000 / 18.500000)
CL = dict(type='clip', label='자료화면')
M = [  # 컷, 시작 프레임, 스틸을 뽑는 초(컷 안), 내용
 ('01a', 0, .25, dict(CL, src='27948821', cx=.5, cy=.47, **{'in': 4.0})),                     # 실사: 파리 발코니 너머 에펠탑
 ('01b', 15, 1.8, dict(type='graphic', id='g1', done=.40)),                                     # 전용 그래픽: '화장품 = 프랑스' 공식이 깨졌다
 ('02a', 94, 1.9, dict(CL, src='7317019', cx=.5, cy=.5, deco='tp', done=.78, **{'in': .05})),  # 실사: 흰 화장품 용기 더미 + 1분기 막대 대결
 ('03a', 200, 1.7, dict(CL, src='38502397', cx=.5, cy=.52, deco='perf', done=.66, **{'in': 1.0})),  # 실사: 핑크 향수병 + 프랑스는 비싼 향수·하이엔드
 ('03b', 303, 1.4, dict(type='graphic', id='g3', done=.46)),                                    # 전용 그래픽: 프랑스 vs 한국, 20~30달러 스킨케어
 ('04a', 387, 1.4, dict(CL, src='6801666', cx=.5, cy=.44, deco='tie', done=.46, **{'in': 1.0})),  # 실사: 세럼병 + 3분기 33억 달러 = 33억 달러 동률
 ('04b', 471, 1.4, dict(CL, src='34508126', cx=.5, cy=.02, deco='surge', done=.52, **{'in': 4.0})),  # 실사: 항만 크레인 + 11월 +53%
 ('05a', 555, 2.6, dict(type='graphic', id='g7', askAt=1.35, done=1.90)),                       # 어두운 톤 전용 엔딩 카드
]
C = [  # 자막 시작 프레임, 문구(노랑 강조는 **)
 (0, '화장품은'),
 (18, '**프랑스라던 공식,**'),
 (57, '올해 **깨졌습니다.**'),
 (94, '불과 **6개월** 전만 해도'),
 (141, '**8억 달러나**'),
 (170, '**밀렸는데요.**'),
 (200, '프랑스가 **비싼 향수에**'),
 (256, '**묶인** 사이,'),
 (285, '한국은 **20~30달러**'),
 (330, '**스킨케어로**\n판을 바꿨죠.'),
 (387, '결국 **3분기**'),
 (422, '**33억 달러**\n**동률,**'),
 (465, '**11월엔 53%**'),
 (523, '**더 뛰었습니다.**'),
]
CAP_END = 555  # 엔딩 카드(05a)에서는 자막 대신 카드 문장이 나온다. 05a 시작 = '뛰었습니다' 뒤 침묵(18.39–18.93초) 안
START = {c: fr(f) for c, f, *_ in M}
X = lambda cut, u, s, g, why: dict(t=round(START[cut] + u, 3), file=f's{s}.mp3', gainDb=g, why=why)
SFX = [  # 16개, 전부 -11~-15dB. 컷 전환음은 넣지 않는다
 X('01b', .05, 2354, -13, "'화장품 = 프랑스' 공식 카드 등장"),
 X('01b', .30, 1993, -11, "'깨졌다' 도장"),
 X('02a', .05, 2568, -14, '1분기 막대가 자람'),
 X('02a', .62, 1989, -12, "'8억 달러 뒤짐' 도달"),
 X('03a', .05, 2354, -14, "'프랑스는 비싼 향수·하이엔드' 카드"),
 X('03a', .46, 1993, -13, "'하이엔드' 배지"),
 X('03b', .05, 2568, -14, '프랑스 vs 한국 대조 보드'),
 X('03b', .28, 1993, -12, "'20~30달러 스킨케어' 도달"),
 X('04a', .05, 2354, -13, "'3분기 33억 달러' 카드"),
 X('04a', .42, 1993, -11, "'동률' 도장"),
 X('04b', .05, 2568, -14, "'11월 화장품 수출' 카드"),
 X('04b', .26, 1993, -12, "'+53%' 도달"),
 X('04b', .40, 2354, -14, "'12월 1~20일 +42%' 배지"),
 X('05a', .05, 2354, -13, '엔딩 카드 등장'),
 X('05a', .50, 2568, -15, '댓글·구독 바'),
 X('05a', 1.35, 1993, -14, '문장 밑줄'),
]
nxt = [f for _, f, *_ in M[1:]] + [FRAMES]
media = [dict(cut=c, start=fr(f), end=fr(n), still=st, **d) for (c, f, st, d), n in zip(M, nxt)]
caps = [dict(start=fr(s), end=fr(C[i + 1][0]) if i + 1 < len(C) else fr(CAP_END), text=t) for i, (s, t) in enumerate(C)]
assert RAW_N == 522240 and abs(RAW_N / RATE - 21.76) < 1e-9  # 21.760초 원음 그대로(trims 없음)
starts = [f for _, f, *_ in M]
assert all(f in starts for f in Q)
assert all(a <= f / 30 <= b for f, (a, b) in zip(Q[1:], GAP)), GAP  # 줄이 바뀌는 컷은 무음 안에서만
assert all(not (a['type'] == b['type'] == 'graphic') for a, b in zip(media, media[1:]))  # 전용 그래픽 화면이 연달아 나오지 않는다
assert sum(m['type'] == 'clip' for m in media) == 5 and len({m['src'] for m in media if 'src' in m}) == sum('src' in m for m in media)  # 실사 5컷, 재사용 없음
assert all(a['end'] > a['start'] for a in media + caps)
assert all(caps[i]['end'] == caps[i + 1]['start'] for i in range(len(caps) - 1))
assert 16 <= len(SFX) <= 18 and all(-15 <= s['gainDb'] <= -11 for s in SFX)
assert not any(SFX[i]['t'] > SFX[i + 1]['t'] for i in range(len(SFX) - 1))  # 시간순
n30 = lambda m: round(m['end'] * 30) - round(m['start'] * 30)
for m in media:
    if 'done' in m:
        m['hold'] = round(n30(m) / 30 - m['done'], 2)
        lo, hi = (1.0, 1.5) if m.get('id') == 'g7' else (2.2, 2.8)
        assert lo <= m['hold'] <= hi, (m['cut'], m['hold'])
json.dump(dict(fps=30, duration=END, frames=FRAMES, header=dict(chip='해외', lines=['화장품은 프랑스라던 공식', '올해 깨졌습니다']),
               media=media, captions=caps,
               music=dict(file='m852.mp3', offset=0, matchDb=-2.8, gainDb=-3,  # 4B 계획: 050·051과 같은 곡(m852). 정본 gainDb -3은 그대로
                          duck=True, duckThreshold=.1, duckRatio=2, fadeOut=1.0),
               sfx=SFX, voice=dict(file='052_v2_leda_voice.wav', gainDb=3, holds=[], trims=[])),
          open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
dur = lambda f: sum(n30(m) for m in media if f(m)) / 30
live, tot = dur(lambda m: m['type'] != 'graphic'), FRAMES / 30
print(len(media), '컷', FRAMES, '프레임', round(tot, 3), f"초 · 실사(전부 무료 스톡) {live:.2f}초 {live / tot:.1%} · 전용 그래픽 화면 {tot - live:.2f}초 {1 - live / tot:.1%} · SFX {len(SFX)}개")
print({m['cut']: m['hold'] for m in media if 'hold' in m}, '무음', GAP)
print('caps', [(c['start'], c['end']) for c in caps])
