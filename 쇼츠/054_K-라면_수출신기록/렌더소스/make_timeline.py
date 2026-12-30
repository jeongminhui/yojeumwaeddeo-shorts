#!/usr/bin/env python3
"""054 K-라면_수출신기록 4A 타임라인(대본 v2 5줄 · Leda 정규화본 29.440초 · 쉼 편집 없음 · 883프레임 29.433초).
원음(706,560샘플 = 29.440초)을 그대로 쓴다(trims 없음). 883프레임 = 29.4333초라 끝 0.0067초(160샘플)는 build.py의 apad/atrim이 자른다(원음 끝은 이미 무음).
CUE는 정규화본의 문장 경계 무음을 30fps로 맞춘 값(story_v2.json과 같다: 0 / 152 / 296 / 473 / 713프레임)이고, 줄이 바뀌는 컷·자막은 모두 그 무음 안에서 바뀐다. assert로 강제한다.
그래픽·오버레이 컷은 done(컷 안에서 모든 요소가 멈추는 초)을 적고, 완성 후 홀드 2.2~2.8초(엔딩 1.0~1.5초)를 강제한다(hold_check.js가 실제 픽셀로 다시 확인).
"""
import json
RATE, RAW_N, FRAMES = 24000, 706560, 883
SIL = [(4.96, 5.33), (9.75, 10.03), (15.53, 16.25), (23.61, 23.94)]  # 문장 경계 −35dB 침묵(README 게이트 3 · 053은 0.5초 이상/0.30초 이상만 적었으나 054는 L2→L3가 0.28+0.23초로 나뉘어 있다)
fr = lambda n: round(n / 30, 6)
END = fr(FRAMES)
GAP = SIL
Q = [0, 152, 296, 473, 713]  # 큐 = 줄마다 첫 컷이 시작하는 프레임 (0 / 5.066667 / 9.866667 / 15.766667 / 23.766667)
CL = dict(type='clip')  # '자료화면' 라벨은 상단 띠가 없는 01a 한 컷에만 둔다(띠·카드가 있는 컷은 라벨과 겹친다)
M = [  # 컷, 시작 프레임, 스틸을 뽑는 초(컷 안), 내용
 ('01a', 0, .30, dict(CL, label='자료화면', src='12837556', cx=.5, cy=.60, **{'in': .30})),                      # 실사: 어두운 톤 - 끓는 냄비에 라면을 넣는 손
 ('01b', 17, 1.8, dict(type='graphic', id='g1', done=.45)),                                    # 전용 그래픽: 라면 수출 17억 5,152만 달러 · 멕시코 +190.4%
 ('01c', 113, .6, dict(CL, src='33914594', cx=.5, cy=.24, deco='mex', **{'in': 4.0})),         # 실사: 멕시코시티 소칼로의 멕시코 국기와 대성당 + '멕시코만 190%'
 ('02a', 152, 2.9, dict(CL, src='38052460', cx=.5, cy=.30, deco='split', done=2.45, bright=-.02, **{'in': 1.5})),  # 실사: 공장 자동화 컨베이어 + 라면 3사 성적표 갈림
 ('03a', 296, 1.6, dict(type='graphic', id='g3', done=.75)),                                   # 전용 그래픽: 3분기 영업이익 증감률 삼양 +49.9% vs 농심 −8.6% · 오뚜기 −34.5%
 ('03b', 395, 1.5, dict(CL, src='4518676', cx=.5, cy=.5, deco='three', done=.35, bright=-.06, **{'in': .8})),  # 실사: 마른 라면 사리에 뜨거운 물 + 3사 영업이익 3칸
 ('04a', 473, 1.9, dict(type='graphic', id='g4', done=1.10)),                                  # 전용 그래픽: 삼양식품 해외 매출 비중 83.5% · 면류 공장 가동률 102.2%
 ('04b', 585, 1.9, dict(CL, src='6170316', cx=.5, cy=.45, deco='cost', done=1.70, **{'in': .5})),    # 실사: 창고 선반과 상자 + 농심 가동률 74.2% · 원가 부담
 ('05a', 713, 1.2, dict(CL, src='32312826', cx=.5, cy=.5, deco='shift', done=.60, **{'in': 1.0})),   # 실사: 산업단지 공사 현장 항공뷰 + '누가 많이 파느냐 → 공장을 어디에 먼저 세우느냐'
 ('05b', 800, 2.2, dict(type='graphic', id='g7', askAt=.70, done=1.40)),                       # 어두운 톤 전용 엔딩 카드
]
C = [  # 자막 시작 프레임, 문구(노랑 강조는 **)
 (0, '한국 라면 **수출이**'),
 (31, '**17억 5천만 달러,**'),
 (82, '올해 **멕시코만**'),
 (106, '**190%** 뛰었습니다.'),
 (152, '그런데 같은 **호황인데**'),
 (208, '라면 **3사 성적표는**'),
 (251, '**정반대로** 갈렸습니다.'),
 (296, '삼양은 **영업이익이**'),
 (343, '**50%** 가까이 늘었지만,'),
 (397, '농심과 **오뚜기는**'),
 (428, '오히려 **줄었습니다.**'),
 (473, '**해외 비중**이 83%인'),
 (536, '**삼양은** 공장을'),
 (569, '**102%** 돌렸지만,'),
 (620, '국내 비중이 **높은 곳은**'),
 (665, '**원가 부담**에 눌렸습니다.'),
 (713, '이제 **라면 전쟁은**'),
 (758, '누가 많이 **파느냐가** 아니라,'),
]
CAP_END = 800  # 엔딩 카드(05b)에서는 자막 대신 카드 문장이 나온다. 05b 시작 = '아니라,' 끝(원음 26.70초) 무렵
START = {c: fr(f) for c, f, *_ in M}
X = lambda cut, u, s, g, why: dict(t=round(START[cut] + u, 3), file=f's{s}.mp3', gainDb=g, why=why)
SFX = [  # 16개, 전부 -11~-15dB. 컷 전환음은 넣지 않는다
 X('01b', .05, 2354, -13, "'17억 5,152만 달러' 카드 등장"),
 X('01b', .26, 1993, -11, "'역대 최대' 도장"),
 X('02a', .05, 2354, -14, "'같은 호황, 정반대로' 배지"),
 X('02a', 1.90, 2568, -14, "삼양식품 ↑ 행 등장"),
 X('02a', 2.16, 1993, -13, "'농심·오뚜기 ↓' 행 등장"),
 X('03a', .05, 2568, -14, '영업이익 증감률 막대가 자람'),
 X('03a', .27, 1989, -12, "'+49.9%' 도달"),
 X('03a', .58, 1993, -13, "'−34.5%' 도달"),
 X('03b', .05, 2354, -14, '3사 영업이익 3칸 카드'),
 X('04a', .05, 2354, -14, "'삼양식품 해외 비중 83.5%' 카드"),
 X('04a', .55, 1989, -12, "'83.5%' 도넛 도달"),
 X('04a', .98, 2568, -14, '가동률 막대가 자람'),
 X('04b', .05, 2354, -14, "'국내 비중 높은 곳은 원가 부담' 배지"),
 X('04b', 1.30, 1993, -13, "'가동률 74.2%' 카드"),
 X('05a', .05, 2354, -14, "'이제 라면 전쟁은' 카드"),
 X('05b', .70, 1993, -14, '엔딩 문장 밑줄'),
]
nxt = [f for _, f, *_ in M[1:]] + [FRAMES]
media = [dict(cut=c, start=fr(f), end=fr(n), still=st, **d) for (c, f, st, d), n in zip(M, nxt)]
caps = [dict(start=fr(s), end=fr(C[i + 1][0]) if i + 1 < len(C) else fr(CAP_END), text=t) for i, (s, t) in enumerate(C)]
assert RAW_N == 706560 and abs(RAW_N / RATE - 29.44) < 1e-9  # 29.440초 원음 그대로(trims 없음)
starts = [f for _, f, *_ in M]
assert all(f in starts for f in Q)
assert all(a <= f / 30 <= b for f, (a, b) in zip(Q[1:], GAP)), GAP  # 줄이 바뀌는 컷은 무음 안에서만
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
json.dump(dict(fps=30, duration=END, frames=FRAMES, header=dict(chip='해외', lines=['라면 수출 17억 5천만 달러', '삼양만 50% 늘었다']),
               media=media, captions=caps,
               music=dict(file='m852.mp3', offset=0, matchDb=-2.8, gainDb=-3,  # 4B 계획: 050~053과 같은 곡(m852). 정본 gainDb -3은 그대로
                          duck=True, duckThreshold=.1, duckRatio=2, fadeOut=1.0),
               sfx=SFX, voice=dict(file='054_kramen_leda.wav', gainDb=3, holds=[], trims=[])),
          open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
dur = lambda f: sum(n30(m) for m in media if f(m)) / 30
live, tot = dur(lambda m: m['type'] != 'graphic'), FRAMES / 30
print(len(media), '컷', FRAMES, '프레임', round(tot, 3), f"초 · 실사(전부 무료 스톡) {live:.2f}초 {live / tot:.1%} · 전용 그래픽 화면 {tot - live:.2f}초 {1 - live / tot:.1%} · SFX {len(SFX)}개")
print({m['cut']: m['hold'] for m in media if 'hold' in m}, '무음', GAP)
print('caps', [(c['start'], c['end']) for c in caps])
