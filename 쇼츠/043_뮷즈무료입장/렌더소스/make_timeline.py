#!/usr/bin/env python3
"""043 4A 타임라인. 큐 시작은 story_v2 실측값 그대로, 컷·자막은 whisper 단어 시점(src/voice/leda_v4_words_raw.json)과 -35dB 무음 구간에 맞춘 30fps 경계."""
import json
F = lambda s: round(round(s * 30) / 30, 6)
YT = '뮷즈 공식 유튜브 (조회 2026.12.22)'
M = [  # cut, start, still(컷 안에서 스틸을 뽑는 초), 내용
 ('01a', 0, 1.5, dict(type='image', src='wm_nmk_2026.jpg', fx=.35, fy=.5, z0=1.0, z1=1.04, label='국립중앙박물관 · 2026년 3월', deco='z1', stampAt=.35)),
 ('01b', 1.8667, 1.6, dict(type='image', src='cap_article.png', z0=1.0, z1=1.0, label='기사 제목 인용', deco='n1', box=[0, 0, 10, 10], credit='')),
 ('02a', 3.8, 1.8, dict(type='image', src='wm_nmk_entrance.jpg', fx=.2, fy=.5, z0=1.0, z1=1.04, label='국립중앙박물관 · 2019년', deco='rk')),
 ('02b', 6.2, 1.2, dict(type='graphic', id='g2')),
 ('03a', 7.733333, 1.8, dict(type='graphic', id='g3', aAt=.4, bAt=.8)),
 ('03b', 9.866667, 2.0, dict(type='graphic', id='g4', zeroAt=.6)),
 ('04a', 12.266667, .9, dict(type='image', src='yt_mcRMXkBeMwg_1.jpg', crop=[128, 180, 830, 612], fit=True, z0=1.0, z1=1.0, label='공식 영상 화면', deco='c1')),
 ('04b', 13.4, 1.4, dict(type='image', src='yt_mcRMXkBeMwg_0.jpg', crop=[30, 235, 830, 712], fit=True, z0=1.0, z1=1.05, label='공식 영상 화면', deco='c2')),
 ('04c', 15.1, .8, dict(type='image', src='goods_najeon.jpg', fit=True, z0=1.0, z1=1.04, label='제품 사진', deco='ja', name='자개소반 무선충전기', price='11만 원', priceX=640, credit='')),
 ('04d', 16.7, .9, dict(type='image', src='goods_tiger.jpg', fit=True, z0=1.0, z1=1.04, label='제품 사진', deco='bd', credit='')),
 ('05a', 17.866667, .9, dict(type='image', src='wm_nmk_exterior.jpg', fx=.3, fy=1, z0=1.0, z1=1.03, label='국립중앙박물관 · 2019년', deco='tk')),
 ('05b', 18.9, 1.9, dict(type='graphic', id='g5', aAt=.35, bAt=.9)),
 ('06', 21.1, 2.9, dict(type='graphic', id='g6', growAt=1.0)),
 ('07a', 24.266667, 1.0, dict(type='image', src='wm_nmk_main.jpg', fx=.5, fy=.85, z0=1.0, z1=1.04, label='국립중앙박물관 · 2019년', deco='ed', ctaAt=1.1333, credit='사진: Tristan Surtel · Wikimedia Commons CC BY-SA 4.0')),
 ('07b', 26.266667, .9, dict(type='image', src='wm_nmk_hall.jpg', fx=.5, fy=.92, z0=1.0, z1=1.03, label='국립중앙박물관 · 자료화면', deco='ed', ctaAt=-1, credit='사진: Allen R Francis · Wikimedia Commons 퍼블릭 도메인')),
]
C = [(0, '입장료 **공짜**인 박물관이,'), (1.8667, '한 해 **413억**을 벌었습니다'), (3.8, '**세계 3위** 국중박,'), (6.2, '비결은 ‘**뮷즈**’예요'),
 (7.733333, '루브르·바티칸이\n표값 받을 때,'), (9.866667, '여긴 **무료**로\n문턱부터 없앴죠'), (12.266667, '찬 술 따르면'), (13.4, '**얼굴 빨개지는** 잔,'),
 (15.1, '**자개 충전기** 같은'), (16.1, '위트로 지갑을 열었습니다'), (17.866667, '표값 대신'), (18.9, '**발길** 모으고'), (19.8, '**굿즈**로 버는 구조'),
 (21.1, '관람객보다'), (22.1, '굿즈 매출이\n**더 빨리** 커졌죠'), (24.266667, '**공짜라서** 더 자주 가는 곳,'), (26.266667, '어디 있으세요?')]
END = 27.4
import os
over = json.load(open('assets.json', encoding='utf-8')) if os.path.exists('assets.json') else {}
media = [dict(cut=c, start=F(s), end=F(M[i + 1][1] if i + 1 < len(M) else END), still=st, **{**d, **over.get(c, {})}) for i, (c, s, st, d) in enumerate(M)]
caps = [dict(start=F(s), end=F(C[i + 1][0] if i + 1 < len(C) else END), text=t) for i, (s, t) in enumerate(C)]
assert round(END * 30) == 822
json.dump(dict(fps=30, duration=END, header=dict(chip='국내', kicker='입장료 0원인데', titleHTML='한 해 413억?'), media=media, captions=caps,
               voice=dict(file='../../../../../work/043_leda_narration_v4.wav', gainDb=0)), open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(media), '컷')
