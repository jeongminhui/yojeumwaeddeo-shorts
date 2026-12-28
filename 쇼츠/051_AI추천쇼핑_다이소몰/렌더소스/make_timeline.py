#!/usr/bin/env python3
"""051 AI추천쇼핑_다이소몰 4A 타임라인(대본 v1 5줄 · Leda 원음 30.670초 → 쉼 편집 29.650초 · 890프레임 29.667초).
원음에서 문장 경계의 긴 쉼 4곳(−35dB 침묵)만 약 0.30초로 다듬는다(TRIMS, 합 1.02초 = 24,480샘플). 배속·재합성·숨소리 삭제 없음.
711,600샘플 = 29.650초이고 890프레임 = 29.6667초라 마지막 0.0167초(400샘플)만 build.py의 apad가 무음으로 채운다(원음 끝이 이미 무음).
CUE는 편집본의 문장 경계 무음 중점을 30fps로 맞춘 값(story_v2.json과 같다)이고, 줄이 바뀌는 컷·자막은 모두 그 무음 안에서 바뀐다. assert로 강제한다.
그래픽·오버레이 컷은 done(컷 안에서 모든 요소가 멈추는 초)을 적고, 완성 후 홀드 2.2~2.8초(엔딩 1.0~1.5초)를 강제한다(hold_check.js가 실제 픽셀로 다시 확인)."""
import json
RATE, RAW_N, FRAMES = 24000, 736080, 890
TRIMS = [(5.15, .18), (11.34, .34), (17.97, .34), (23.21, .16)]  # 원음 기준 (시작, 길이) 초. −35dB 침묵 한가운데를 잘라 앞뒤에 0.15초씩 남긴다
SIL = [(5.00, 5.48), (11.19, 11.83), (17.82, 18.46), (23.06, 23.52)]  # 원음의 문장 경계 −35dB 침묵(10ms, max−35dB)
fr = lambda n: round(n / 30, 6)
F = lambda s: round(round(s * 30) / 30, 6)
END, EDIT_N = fr(FRAMES), RAW_N - sum(round(d * RATE) for _, d in TRIMS)
CUT_SUM = [round(sum(d for _, d in TRIMS[:i]), 3) for i in range(5)]  # 0 / .18 / .52 / .86 / 1.02
GAP = [(round(a - CUT_SUM[i], 3), round(b - CUT_SUM[i + 1], 3)) for i, (a, b) in enumerate(SIL)]  # 편집본의 문장 경계 무음
Q = [0, 155, 335, 523, 671]  # 큐 = 줄마다 첫 컷이 시작하는 프레임 (0 / 5.166667 / 11.166667 / 17.433333 / 22.366667)
CL = dict(type='clip', label='자료화면')
M = [  # 컷, 시작 프레임, 스틸을 뽑는 초(컷 안), 내용
 ('01a', 0, .5, dict(CL, src='6898100', cx=.5, cy=.75, **{'in': 10.0})),                     # 실사: 카드를 쥔 채 폰으로 상품을 넘겨 보는 손
 ('01b', 40, 1.8, dict(type='graphic', id='g1', done=1.6)),                                   # 전용 그래픽: 다이소몰 ↑ vs 11번가 ↓
 ('02a', 155, 1.4, dict(CL, src='7647812', cx=.5, cy=.5, deco='tp', done=.55, **{'in': 1.0})),  # 실사: 쇼핑백 + 17곳 신규 설치 막대
 ('02b', 240, 1.5, dict(CL, src='7316102', cx=.5, cy=.43, deco='two', done=.73, **{'in': 1.0})),  # 실사: 화장품 용기·쇼핑백 + 14곳·올리브영·다이소몰 카드
 ('03a', 335, 1.4, dict(CL, src='7560581', cx=.5, cy=.5, deco='ai', done=.55, **{'in': .4})),   # 실사: 폰에 질문을 치는 손 + 검색창→AI 대화창·CU·GS25
 ('03b', 420, 1.8, dict(type='graphic', id='g3', done=.8)),                                    # 전용 그래픽: 쇼핑 앱이 AI 안으로 (4곳 연동 보드)
 ('04a', 523, 2.6, dict(CL, src='40047465', cx=.5, cy=.42, deco='flow', done=2.4, **{'in': 1.2})),  # 실사: 종이봉투에서 삼각김밥 + 4단계 흐름
 ('05a', 671, 1.4, dict(CL, src='35071672', cx=.5, cy=.55, deco='win', done=1.6, **{'in': 1.0})),  # 실사: 검색창이 떠 있는 폰·키보드 + 검색 1등→AI 추천 1등
 ('05b', 790, 2.1, dict(type='graphic', id='g7', askAt=1.7, done=2.0)),                        # 어두운 톤 전용 엔딩 카드. 가운데 질문이 자막을 대신한다
]
C = [  # 자막 시작 프레임, 문구(노랑 강조는 **)
 (0, '다이소 앱 이용자'),
 (28, '**47.7%** 폭증,'),
 (84, '11번가는 **10.8%**\n빠졌습니다.'),
 (155, '쇼핑 앱 **17곳**\n신규 설치는'),
 (220, '**4.6%** 줄었는데,'),
 (262, '올영·다이소 **단골만**\n더 꼈죠.'),
 (335, '이제 **CU·GS25·**\n**올영·무신사**까지'),
 (445, '**챗GPT·클로드** 안에\n들어왔어요.'),
 (523, "'**5천 원 도시락**\n찾아줘' 하면"),
 (570, '재고 있는 옆 매장부터'),
 (624, '**픽업까지** 바로\n연결합니다.'),
 (671, '앞으론 **검색 1등** 말고'),
 (735, '**AI 추천 1등** 싸움.'),
]
CAP_END = 790  # 엔딩 카드(05b)에서는 자막 대신 카드 질문이 나온다. 05b 시작 = '싸움' 뒤 침묵(원음 26.98–27.37초) 안
START = {c: fr(f) for c, f, *_ in M}
X = lambda cut, u, s, g, why: dict(t=round(START[cut] + u, 3), file=f's{s}.mp3', gainDb=g, why=why)
SFX = [  # 16개, 전부 -11~-15dB. 컷 전환음은 넣지 않는다
 X('01b', .05, 2354, -13, '다이소몰·11번가 비교 카드 등장'),
 X('01b', .55, 1993, -11, "다이소몰 'MAU 449만 · +47.7%' 도달"),
 X('01b', 1.15, 1993, -12, "11번가 '−10.8% · 순위 30→46위' 도달"),
 X('02a', .08, 2568, -14, '신규 설치 막대가 자람'),
 X('02a', .35, 1989, -12, "'6,152만 → 5,867만 건 · −4.6%' 도달"),
 X('02b', .05, 2354, -14, "'17곳 중 14곳 MAU 증가' 카드"),
 X('02b', .40, 2568, -14, '올리브영·다이소몰 카드'),
 X('03a', .05, 2354, -13, "'검색창 → AI 대화창' 띠"),
 X('03b', .05, 2568, -14, '4곳 연동 보드'),
 X('03b', .60, 1993, -12, '올리브영·무신사 행 강조'),
 X('04a', .05, 2354, -13, "'5천 원 도시락' 말풍선"),
 X('04a', 2.30, 1993, -12, "'포켓CU 앱 연결 → 배달·픽업'"),
 X('05a', .05, 2354, -14, "'검색 1등' 등장"),
 X('05a', .55, 2568, -15, "'검색 1등' 지움 줄"),
 X('05a', 1.15, 1993, -11, "'AI 추천 1등' 도달"),
 X('05b', 1.70, 1993, -14, '질문 밑줄'),
]
nxt = [f for _, f, *_ in M[1:]] + [FRAMES]
media = [dict(cut=c, start=fr(f), end=fr(n), still=st, **d) for (c, f, st, d), n in zip(M, nxt)]
caps = [dict(start=fr(s), end=fr(C[i + 1][0]) if i + 1 < len(C) else fr(CAP_END), text=t) for i, (s, t) in enumerate(C)]
assert EDIT_N == 711600 and abs(EDIT_N / RATE - 29.65) < 1e-9  # 29.650초 편집본
assert RAW_N - EDIT_N == 24480
starts = [f for _, f, *_ in M]
assert all(f in starts for f in Q)
assert all(a <= f / 30 <= b and .295 <= b - a <= .305 for f, (a, b) in zip(Q[1:], GAP)), GAP  # 줄이 바뀌는 컷은 무음 안에서만
SIL5 = (26.98, 27.37)  # 원음 '싸움.' 뒤 L5 질문 앞 −35dB 침묵. 05b 시작(790프레임)도 이 안에 있어야 한다
assert SIL5[0] - CUT_SUM[4] <= 790 / 30 <= SIL5[1] - CUT_SUM[4], SIL5
assert all(not (a['type'] == b['type'] == 'graphic') for a, b in zip(media, media[1:]))  # 전용 그래픽 화면이 연달아 나오지 않는다
assert sum(m['type'] == 'clip' for m in media) == 6 and len({m['src'] for m in media if 'src' in m}) == sum('src' in m for m in media)  # 실사 6컷, 재사용 없음
assert all(a['end'] > a['start'] for a in media + caps)
assert all(caps[i]['end'] == caps[i + 1]['start'] for i in range(len(caps) - 1))
assert 14 <= len(SFX) <= 18 and all(-15 <= s['gainDb'] <= -11 for s in SFX)
assert not any(SFX[i]['t'] > SFX[i + 1]['t'] for i in range(len(SFX) - 1))  # 시간순
n30 = lambda m: round(m['end'] * 30) - round(m['start'] * 30)
for m in media:
    if 'done' in m:
        m['hold'] = round(n30(m) / 30 - m['done'], 2)
        lo, hi = (1.0, 1.5) if m.get('id') == 'g7' else (2.2, 2.8)
        assert lo <= m['hold'] <= hi, (m['cut'], m['hold'])
json.dump(dict(fps=30, duration=END, frames=FRAMES, header=dict(chip='국내', lines=['다이소 앱 이용자 47.7% 폭증', '11번가는 10.8% 빠졌습니다']),
               media=media, captions=caps,
               music=dict(file='m852.mp3', offset=0, matchDb=-2.8, gainDb=-3,  # 4B 계획: 050과 같은 곡(m852). matchDb로 기준 곡 m983 수준 음량에 맞춘다. 정본 gainDb -3은 그대로
                          duck=True, duckThreshold=.1, duckRatio=2, fadeOut=1.0),
               sfx=SFX, voice=dict(file='051_leda_voice.wav', gainDb=3, holds=[], trims=[dict(at=a, dur=d) for a, d in TRIMS])),
          open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
dur = lambda f: sum(n30(m) for m in media if f(m)) / 30
live, tot = dur(lambda m: m['type'] != 'graphic'), FRAMES / 30
print(len(media), '컷', FRAMES, '프레임', round(tot, 3), f"초 · 실사(전부 무료 스톡) {live:.2f}초 {live / tot:.1%} · 전용 그래픽 화면 {tot - live:.2f}초 {1 - live / tot:.1%} · SFX {len(SFX)}개")
print({m['cut']: m['hold'] for m in media if 'hold' in m}, '무음', GAP)
print('caps', [(c['start'], c['end']) for c in caps])
