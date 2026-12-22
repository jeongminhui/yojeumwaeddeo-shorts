#!/usr/bin/env python3
"""043 v2 타임라인(v1 = ac5b048). 아래 M·C의 초는 승인 원음 기준이고, HOLDS만큼 H()가 뒤를 전부 민다. 큐 시작은 story_v2 실측값 그대로, 컷·자막은 whisper 단어 시점(src/voice/leda_v4_words_raw.json)과 -35dB 무음 구간에 맞춘 30fps 경계."""
import json
F = lambda s: round(round(s * 30) / 30, 6)
# v2: 문장 사이 무음에만 넣는 홀드 (원음 초, 늘리는 초). 03b·05b·06 뒤. 발화는 자르거나 늘리지 않는다
HOLDS = [(12.266667, .8), (21.1, .9), (24.266667, 1.0)]
H = lambda s: s + sum(d for at, d in HOLDS if s >= at - 1e-4)
YT = '뮷즈 공식 유튜브 (조회 2026.12.22)'
M = [  # cut, start, still(컷 안에서 스틸을 뽑는 초), 내용
 ('01a', 0, 1.5, dict(type='image', src='wm_nmk_2026.jpg', fx=.35, fy=.5, z0=1.0, z1=1.04, label='국립중앙박물관 · 2026년 3월', deco='z1', stampAt=.35)),
 ('01b', 1.8667, 1.6, dict(type='image', src='cap_article.png', z0=1.0, z1=1.0, label='기사 제목 인용', deco='n1', box=[0, 0, 10, 10], credit='')),
 ('02a', 3.8, 1.8, dict(type='image', src='wm_nmk_entrance.jpg', fx=.2, fy=.5, z0=1.0, z1=1.04, label='국립중앙박물관 · 2019년', deco='rk')),
 ('02b', 6.2, 1.2, dict(type='graphic', id='g2')),
 ('03a', 7.733333, 1.8, dict(type='graphic', id='g3', aAt=.4, bAt=.8)),
 ('03b', 9.866667, 2.0, dict(type='graphic', id='g4', zeroAt=.25)),
 ('04a', 12.266667, .9, dict(type='image', src='yt_mcRMXkBeMwg_1.jpg', crop=[128, 180, 830, 612], fit=True, z0=1.0, z1=1.0, label='공식 영상 화면', deco='c1')),
 ('04b', 13.4, 1.4, dict(type='image', src='yt_mcRMXkBeMwg_0.jpg', crop=[30, 235, 830, 712], fit=True, z0=1.0, z1=1.05, label='공식 영상 화면', deco='c2')),
 ('04c', 15.1, .8, dict(type='image', src='goods_najeon.jpg', fit=True, z0=1.0, z1=1.04, label='제품 사진', deco='ja', name='자개소반 무선충전기', price='11만 원', priceX=640, credit='')),
 ('04d', 16.7, .9, dict(type='image', src='goods_tiger.jpg', fit=True, z0=1.0, z1=1.04, label='제품 사진', deco='bd', credit='')),
 ('05a', 17.866667, .9, dict(type='image', src='wm_nmk_exterior.jpg', fx=.3, fy=1, z0=1.0, z1=1.03, label='국립중앙박물관 · 2019년', deco='tk')),
 ('05b', 18.9, 1.9, dict(type='graphic', id='g5', aAt=.15, bAt=.45)),
 ('06', 21.1, 2.9, dict(type='graphic', id='g6', growAt=.4)),
 ('07', 24.266667, 3.0, dict(type='graphic', id='g7', ctaAt=.7, askAt=2.0)),  # 전용 엔딩 카드. 가운데 질문이 자막을 대신한다
]
C = [(0, '입장료 **공짜**인 박물관이,'), (1.8667, '한 해 **413억**을 벌었습니다'), (3.8, '**세계 3위** 국중박,'), (6.2, '비결은 ‘**뮷즈**’예요'),
 (7.733333, '루브르·바티칸이\n표값 받을 때,'), (9.866667, '여긴 **무료**로\n문턱부터 없앴죠'), (12.266667, '찬 술 따르면'), (13.4, '**얼굴 빨개지는** 잔,'),
 (15.1, '**자개 충전기** 같은'), (16.1, '위트로 지갑을 열었습니다'), (17.866667, '표값 대신'), (18.9, '**발길** 모으고'), (19.8, '**굿즈**로 버는 구조'),
 (21.1, '관람객보다'), (22.1, '굿즈 매출이\n**더 빨리** 커졌죠')]
END = 31.3  # 원음 27.39 + 홀드 2.7 + 엔딩 여운
# v2 음향: 009·010 균형(목소리 +3 / 음악 -3, 효과음 16~18개)을 기준으로 목소리를 앞에 두고 효과음은 포인트만 남긴다
MUSIC = dict(file='m983.mp3', offset=.49, gainDb=-3, duck=True, duckThreshold=.1, duckRatio=2.5, fadeOut=1.2)
START = {c: H(t) for c, t, *_ in M}
# (컷, 컷 시작에서의 초, 파일, gainDb, v1 gainDb, 용도). 최대점이 화면 접촉 순간에 오도록 앞당긴 값
X = lambda cut, u, s, g, v1, why, **k: dict(t=round(START[cut] + u, 3), file=f's{s}.mp3', gainDb=g, v1GainDb=v1, why=why, **k)
SFX = [
 X('01a', .40, 1989, -5, -1, "'0원' 도장"),
 X('01b', .133, 1993, -3, 1, "'413억' 등장, 동전"),
 X('02a', .08, 2354, -12, -8, "'세계 3위' 카드"),
 X('03a', .417, 2568, -13, -9, '루브르 가격표'),
 X('03a', .817, 2568, -13, -9, '바티칸 가격표'),
 X('03b', .28, 2354, -11, -8, "3위 '0원' 줄"),
 X('04a', -.037, 1310, -10, -7, '무언 반응: 술 따르는 소리', **{'in': .4, 'dur': 1.25}),
 X('04b', 0, 2836, -18, -14, '변색: 잔 부딪힘'),
 X('04b', .05, 866, -5, -1, '변색: 얼굴 붉어짐'),
 X('05a', .053, 166, -16, -12, '무언 반응: 표값에 취소선'),
 X('05a', .513, 1989, -5, -1, "'0원' 도장"),
 X('05b', .33, 1993, -3, 1, "'413억' 칸, 동전"),
 X('06', .9, 2354, -11, -8, '+94.2% 막대 도달'),
 X('07', .02, 2354, -12, -8, '엔딩 카드 등장'),
]
import os
over = json.load(open('assets.json', encoding='utf-8')) if os.path.exists('assets.json') else {}
media = [dict(cut=c, start=F(H(s)), end=F(H(M[i + 1][1]) if i + 1 < len(M) else END), still=st, **{**d, **over.get(c, {})}) for i, (c, s, st, d) in enumerate(M)]
caps = [dict(start=F(H(s)), end=F(H(C[i + 1][0]) if i + 1 < len(C) else START['07']), text=t) for i, (s, t) in enumerate(C)]
assert round(END * 30) == 939
json.dump(dict(fps=30, duration=END, header=dict(chip='국내', kicker='입장료 0원인데', titleHTML='한 해 413억?'), media=media, captions=caps,
               music=MUSIC, sfx=SFX, voice=dict(file='043_muds_leda_v4.wav', gainDb=3, holds=[dict(at=a, dur=d) for a, d in HOLDS])), open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(media), '컷')
