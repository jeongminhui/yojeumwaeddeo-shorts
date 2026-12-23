#!/usr/bin/env python3
"""044 게이트 4A 타임라인. 큐 시작은 story_v2 실측값, 컷·자막은 whisper 단어 시점(src/voice/leda_v2_words_raw.json)과
-35dB 무음 구간에 맞춘 30fps 경계다. 원음(23.78초)은 1.0배 그대로 쓰고 뒤에 엔딩 여운만 붙인다."""
import json
F = lambda s: round(round(s * 30) / 30, 6)
END = 24.8  # 744프레임 = 음성 구간 23.8초(714프레임) + 엔딩 여운 1.0초(30프레임)
CL = dict(type='clip', label='자료화면')
M = [  # 컷, 시작, 스틸을 뽑는 초(컷 안), 내용
 ('01a', 0, 1.4, dict(type='image', src='wm_ulsan.jpg', fx=.34, fy=.5, z0=1.0, z1=1.04, label='HD현대중공업 울산조선소 · 2023년 7월', deco='hd', stampAt=.8)),
 ('01b', 1.7333, 1.3, dict(type='graphic', id='g1')),
 ('02a', 3.3, 1.6, dict(type='graphic', id='g2')),
 ('02b', 5.2667, 1.8, dict(type='graphic', id='g3')),
 ('03a', 7.4667, .9, dict(CL, src='3874', cx=.75, cy=.12, zoom=1.7, bright=.12, deco='sg', **{'in': 1.0})),
 ('03b', 8.6, 1.9, dict(type='graphic', id='g4')),
 ('04a', 10.7667, .85, dict(CL, src='51295', cx=.5, cy=.6, zoom=1.12, bright=.05, deco='dn', **{'in': 2.0})),
 ('04b', 11.7333, 2.0, dict(type='graphic', id='g5')),
 ('05a', 14.0667, .8, dict(CL, src='44069', cx=.12, cy=.4, deco='fm', **{'in': 4.0})),
 ('05b', 15.0, 1.8, dict(type='graphic', id='g6')),
 ('05c', 17.0333, 2.0, dict(type='graphic', id='g7')),
 ('06a', 19.3333, 1.6, dict(CL, src='43257', cx=.62, cy=.5, deco='nx', **{'in': 5.0})),
 ('06b', 21.8, 2.6, dict(type='graphic', id='g8', askAt=1.35)),  # 전용 엔딩 카드. 가운데 질문이 자막을 대신한다
]
C = [(0, 'HD현대가 **이장님 한 줄**로'), (1.7333, '**1,500만 뷰** 찍었어요'), (3.3, '원래 해외 **3,600만 뷰**'), (5.2667, '짧은 **상황극**이었는데요'),
 (6.6667, '한국에선'), (7.4667, '‘**우리 동네 이장님**’ 틀로'), (8.9333, '바뀌며 **판이 커졌습니다**'), (10.7667, '**춤 외울** 필요 없이'),
 (11.7333, '**규칙 몇 줄**만\n쓰면 끝나거든요'), (14.0667, '기업 입장에선'), (15.0, '톱배우 광고보다'), (16.2, '**싸고 웃기게**'),
 (17.0333, '자기소개하는'), (17.7333, '**빈칸 템플릿**인 거죠'), (19.3333, '다음 편엔 **더 재밌는**\n**유행** 짚어줄게요')]
START = {c: t for c, t, *_ in M}
X = lambda cut, u, s, g, why: dict(t=round(START[cut] + u, 3), file=f's{s}.mp3', gainDb=g, why=why)
SFX = [  # 4B 계획. 14개, 전부 -11~-15dB. 컷 전환음은 넣지 않는다
 X('01a', .85, 1989, -12, "'이장님 한 줄' 도장"),
 X('01b', .45, 1993, -11, "'1,500만' 카운터 도달"),
 X('02a', .65, 2354, -12, "'3,600만' 카드"),
 X('02b', .35, 2568, -14, "흐름 마지막 칸 'X 이장님'"),
 X('03a', .1, 1989, -13, "'우리 동네 이장님' 팻말"),
 X('03b', .1, 2568, -15, '출마 목록 첫 줄'),
 X('03b', .45, 1989, -13, "'출마' 도장"),
 X('04a', .3, 166, -14, "'춤·고음' 취소선"),
 X('04b', .4, 2568, -14, '① 체크'),
 X('04b', 1.0, 2568, -14, '② 체크'),
 X('05b', .4, 2354, -12, "'이장님 밈' 칸 강조"),
 X('05c', .75, 1989, -12, "'빈칸 템플릿' 강조"),
 X('06b', .05, 2354, -13, '엔딩 카드 등장'),
 X('06b', .9, 2568, -15, '댓글·구독 바'),
]
assert round(END * 30) == 744 and 12 <= len(SFX) <= 16 and all(-15 <= s['gainDb'] <= -11 for s in SFX)
media = [dict(cut=c, start=F(s), end=F(M[i + 1][1] if i + 1 < len(M) else END), still=st, **d) for i, (c, s, st, d) in enumerate(M)]
caps = [dict(start=F(s), end=F(C[i + 1][0] if i + 1 < len(C) else START['06b']), text=t) for i, (s, t) in enumerate(C)]
json.dump(dict(fps=30, duration=END, header=dict(chip='국내', lines=['HD현대 광고가', '이장님 한 줄로 1,500만 뷰']), media=media, captions=caps,
               music=dict(file='m983.mp3', offset=.49, gainDb=-3, duck=True, duckThreshold=.1, duckRatio=2.5, fadeOut=1.0),
               sfx=SFX, voice=dict(file='044_ijangnim_meme_leda_v2.wav', gainDb=3, holds=[])), open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(media), '컷', round(END * 30), '프레임')
