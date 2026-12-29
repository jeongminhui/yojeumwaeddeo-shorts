#!/usr/bin/env python3
"""053 한국관광_전국판 4A 타임라인(대본 v2 5줄 · Leda 정규화본 22.960초 · 쉼 편집 없음 · 688프레임 22.933초).
원음(551,040샘플 = 22.960초)을 그대로 쓴다(trims 없음). 688프레임 = 22.9333초라 끝 0.0267초는 build.py의 apad/atrim이 자른다(원음 끝은 이미 무음).
CUE는 정규화본의 문장 경계 무음 중점을 30fps로 맞춘 값(story_v2.json과 같다: 0 / 109 / 206 / 373 / 578프레임)이고, 줄이 바뀌는 컷·자막은 모두 그 무음 안에서 바뀐다. assert로 강제한다.
그래픽·오버레이 컷은 done(컷 안에서 모든 요소가 멈추는 초)을 적고, 완성 후 홀드 2.2~2.8초(엔딩 1.0~1.5초)를 강제한다(hold_check.js가 실제 픽셀로 다시 확인).
"""
import json
RATE, RAW_N, FRAMES = 24000, 551040, 688
SIL = [(3.45, 4.05), (6.70, 7.01), (12.29, 12.58), (19.11, 19.42)]  # 정규화본의 문장 경계 −35dB 침묵(README 게이트 3)
fr = lambda n: round(n / 30, 6)
END = fr(FRAMES)
GAP = SIL
Q = [0, 109, 206, 373, 578]  # 큐 = 줄마다 첫 컷이 시작하는 프레임 (0 / 3.633333 / 6.866667 / 12.433333 / 19.266667)
CL = dict(type='clip', label='자료화면')
M = [  # 컷, 시작 프레임, 스틸을 뽑는 초(컷 안), 내용
 ('01a', 0, .25, dict(CL, src='30641139', cx=.5, cy=.30, **{'in': .5})),                      # 실사: 새벽 공항 터미널 창 너머 여객기
 ('01b', 15, 1.8, dict(type='graphic', id='g1', done=.35)),                                    # 전용 그래픽: 외국인 2,000만 처음 넘었다
 ('02a', 109, 1.7, dict(CL, src='36603607', cx=.5, cy=.44, deco='seoul', done=.50, **{'in': 1.0})),  # 실사: 경복궁 + '서울이 아니다'
 ('03a', 206, 1.5, dict(type='graphic', id='g3', done=.35)),                                   # 전용 그래픽: 인천공항 입국 비중 83.0% → 62.4%
 ('03b', 290, 1.4, dict(CL, src='35843625', cx=.5, cy=.30, deco='air', done=.50, **{'in': 3.6})),   # 실사: 착륙하는 여객기 + 인천공항 62.4%
 ('04a', 373, 1.7, dict(CL, src='37419711', cx=.5, cy=.50, deco='local', done=.75, **{'in': 4.5})),  # 실사: 부산 해상 교량 + 지방 공항 입국 +36.6%
 ('04b', 479, 1.6, dict(CL, src='36947447', cx=.5, cy=.50, deco='card', done=.55, **{'in': 6.5})),  # 실사: 전통 한옥 마을 길 + 카드 결제 증가율 52.8% vs 46.4%
 ('05a', 578, 2.9, dict(type='graphic', id='g7', askAt=1.75, done=2.33)),                      # 어두운 톤 전용 엔딩 카드
]
C = [  # 자막 시작 프레임, 문구(노랑 강조는 **)
 (0, '한국 온 **외국인,**'),
 (28, '올해 **처음으로**'),
 (57, '**2,000만 명** 넘었습니다.'),
 (109, '더 무서운 **반전은,**'),
 (153, '서울이 **아니라는**\n겁니다.'),
 (206, '**인천공항** 입국 비중이'),
 (266, '**83%**에서 **62%**로'),
 (338, '뚝 **떨어졌습니다.**'),
 (373, '지방 공항 **입국이**'),
 (416, '**37%** 가까이'),
 (460, '**급증하고,**'),
 (479, '지방 **카드 결제**'),
 (518, '**증가율도** 수도권을'),
 (554, '**앞질렀죠.**'),
]
CAP_END = 578  # 엔딩 카드(05a)에서는 자막 대신 카드 문장이 나온다. 05a 시작 = '앞질렀죠' 뒤 침묵(19.11–19.42초) 안
START = {c: fr(f) for c, f, *_ in M}
X = lambda cut, u, s, g, why: dict(t=round(START[cut] + u, 3), file=f's{s}.mp3', gainDb=g, why=why)
SFX = [  # 16개, 전부 -11~-15dB. 컷 전환음은 넣지 않는다
 X('01b', .05, 2354, -13, "'2,000만 명' 카드 등장"),
 X('01b', .30, 1993, -11, "'첫 2,000만 돌파' 도장"),
 X('02a', .05, 2354, -14, "'서울이 아니다' 카드"),
 X('02a', .38, 1993, -13, "'서울이 아닌, 지방' 강조"),
 X('03a', .05, 2568, -14, '인천공항 비중 막대가 자람'),
 X('03a', .28, 1989, -12, "'62.4%' 도달"),
 X('03b', .05, 2354, -14, "'인천공항 62.4%' 배지"),
 X('04a', .05, 2568, -14, '지방 공항 입국 막대가 자람'),
 X('04a', .50, 1989, -12, "'+36.6%' 도달"),
 X('04a', .70, 2354, -14, "'항만 포함 591만 명' 배지"),
 X('04b', .05, 2568, -14, '카드 결제 증가율 막대가 자람'),
 X('04b', .30, 1993, -12, "'+52.8%' 도달"),
 X('04b', .46, 2354, -14, "'증가율 비교(비중 아님)' 배지"),
 X('05a', .05, 2354, -13, '엔딩 카드 등장'),
 X('05a', .55, 2568, -15, '댓글·구독 바'),
 X('05a', 1.75, 1993, -14, '문장 밑줄'),
]
nxt = [f for _, f, *_ in M[1:]] + [FRAMES]
media = [dict(cut=c, start=fr(f), end=fr(n), still=st, **d) for (c, f, st, d), n in zip(M, nxt)]
caps = [dict(start=fr(s), end=fr(C[i + 1][0]) if i + 1 < len(C) else fr(CAP_END), text=t) for i, (s, t) in enumerate(C)]
assert RAW_N == 551040 and abs(RAW_N / RATE - 22.96) < 1e-9  # 22.960초 원음 그대로(trims 없음)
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
json.dump(dict(fps=30, duration=END, frames=FRAMES, header=dict(chip='해외', lines=['외국인 2,000만 첫 돌파', '그런데 서울이 아닙니다']),
               media=media, captions=caps,
               music=dict(file='m852.mp3', offset=0, matchDb=-2.8, gainDb=-3,  # 4B 계획: 050~052와 같은 곡(m852). 정본 gainDb -3은 그대로
                          duck=True, duckThreshold=.1, duckRatio=2, fadeOut=1.0),
               sfx=SFX, voice=dict(file='053_leda_voice.wav', gainDb=3, holds=[], trims=[])),
          open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
dur = lambda f: sum(n30(m) for m in media if f(m)) / 30
live, tot = dur(lambda m: m['type'] != 'graphic'), FRAMES / 30
print(len(media), '컷', FRAMES, '프레임', round(tot, 3), f"초 · 실사(전부 무료 스톡) {live:.2f}초 {live / tot:.1%} · 전용 그래픽 화면 {tot - live:.2f}초 {1 - live / tot:.1%} · SFX {len(SFX)}개")
print({m['cut']: m['hold'] for m in media if 'hold' in m}, '무음', GAP)
print('caps', [(c['start'], c['end']) for c in caps])
