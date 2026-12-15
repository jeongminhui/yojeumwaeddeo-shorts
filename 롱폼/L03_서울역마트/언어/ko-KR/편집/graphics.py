"""L03 화면 레이어: 배지·자막·현장의 말 꼬리표·사진 크레딧과 까만 전용 그래픽 화면.

실사 위에는 배지와 하단 자막, 꼬리표만 얹는다(글자 카드 없음). 숫자·순위는 까만 화면에서만 보여 준다.
"""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
YELLOW = (255, 212, 0)
SKY = (56, 189, 248)
WHITE = (255, 255, 255)
GRAY = (150, 150, 150)
DIM = (70, 70, 72)
BG = (11, 11, 12)
FONTS = Path('.')  # render.py가 자료 폴더로 바꾼다


@lru_cache(None)
def font(size, weight='Bold'):
    return ImageFont.truetype(str(FONTS / f'Pretendard-{weight}.otf'), size)


def text_w(d, s, f):
    return d.textlength(s, font=f)


def badge(d, step=None):
    f = font(30, 'ExtraBold')
    x, y = 48, 40
    for label, fill, ink in [('요즘왜떠', YELLOW, (0, 0, 0)), ('해외', SKY, (0, 0, 0))]:
        w = text_w(d, label, f) + 36
        d.rounded_rectangle([x, y, x + w, y + 52], 26, fill=fill)
        d.text((x + 18, y + 9), label, font=f, fill=ink)
        x += w + 12
    if step:
        f2 = font(30, 'Bold')
        w = text_w(d, step, f2) + 36
        d.rounded_rectangle([x, y, x + w, y + 52], 26, fill=(0, 0, 0, 170), outline=(255, 255, 255, 90), width=2)
        d.text((x + 18, y + 9), step, font=f2, fill=WHITE)


def wrap(d, s, f, width):
    words, lines, cur = s.split(' '), [], ''
    for word in words:
        trial = (cur + ' ' + word).strip()
        if cur and text_w(d, trial, f) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    lines.append(cur)
    return lines


def caption(d, s, highlight=()):
    """하단 자막: 반투명 검정 띠 위 흰 글자, 핵심어만 노랑."""
    if not s:
        return
    f = font(50, 'Bold')
    lines = wrap(d, s, f, 1500)[-2:]
    lh = 66
    top = 1040 - lh * len(lines)
    for i, line in enumerate(lines):
        w = text_w(d, line, f)
        x = (W - w) / 2
        y = top + i * lh
        d.rounded_rectangle([x - 22, y - 4, x + w + 22, y + lh - 6], 12, fill=(0, 0, 0, 150))
        spans = [(line, WHITE)]
        for word in highlight:
            out = []
            for chunk, color in spans:
                if color == WHITE and word in chunk:
                    a, _, b = chunk.partition(word)
                    out += [(a, WHITE), (word, YELLOW), (b, WHITE)]
                else:
                    out.append((chunk, color))
            spans = out
        cx = x
        for chunk, color in spans:
            if chunk:
                d.text((cx, y), chunk, font=f, fill=color, stroke_width=2, stroke_fill=(0, 0, 0))
                cx += text_w(d, chunk, f)


def tag(d, s, lines=1):
    """현장의 말 꼬리표: 자막 위 왼쪽."""
    f1, f2 = font(26, 'ExtraBold'), font(30, 'SemiBold')
    x, y = 60, 1040 - 66 * lines - 84
    w = text_w(d, '현장의 말', f1) + text_w(d, s, f2) + 70
    d.rounded_rectangle([x, y, x + w, y + 56], 14, fill=(0, 0, 0, 175))
    d.text((x + 20, y + 13), '현장의 말', font=f1, fill=YELLOW)
    d.text((x + 20 + text_w(d, '현장의 말', f1) + 22, y + 10), s, font=f2, fill=WHITE)


def credit(d, s):
    f = font(22, 'Medium')
    w = text_w(d, s, f)
    d.text((W - 40 - w, H - 34), s, font=f, fill=(235, 235, 235), stroke_width=2, stroke_fill=(0, 0, 0))


def overlay(cue_text='', highlight=(), step=None, tag_text=None, credit_text=None):
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    badge(d, step)
    if tag_text:
        lines = len(wrap(d, cue_text, font(50, 'Bold'), 1500)[-2:]) if cue_text else 0
        tag(d, tag_text, lines)
    if credit_text:
        credit(d, credit_text)
    caption(d, cue_text, highlight)
    return layer


# ---------- 까만 전용 그래픽 화면 ----------

def source(d, s):
    d.text((80, 842), s, font=font(26, 'Medium'), fill=GRAY)


def center(d, y, s, f, fill=WHITE):
    d.text(((W - text_w(d, s, f)) / 2, y), s, font=f, fill=fill)


def g_share40(d, phase):
    center(d, 150, '롯데마트 제타플렉스 서울역점 매출', font(48, 'Bold'), GRAY)
    size, gap = 120, 22
    x0 = (W - (10 * size + 9 * gap)) / 2
    for i in range(10):
        x = x0 + i * (size + gap)
        d.rounded_rectangle([x, 300, x + size, 300 + size], 18, fill=YELLOW if i < 4 else DIM)
    d.text((x0, 450), '외국인', font=font(40, 'ExtraBold'), fill=YELLOW)
    center(d, 540, '열에 넷이 외국인 손님', font(96, 'ExtraBold'))
    center(d, 680, '외국인 매출 비중 40% 돌파 (2025년)', font(44, 'SemiBold'), YELLOW)
    source(d, '자료: 롯데마트 · 더팩트 2026.2.16')


def g_title(d, phase):
    center(d, 330, '면세점도, 명동도 있는데', font(80, 'Bold'), GRAY)
    f = font(128, 'ExtraBold')
    a, b = '왜 ', '서울역 마트'
    c = '일까?'
    total = text_w(d, a + b + c, f)
    x = (W - total) / 2
    for chunk, color in [(a, WHITE), (b, YELLOW), (c, WHITE)]:
        d.text((x, 470), chunk, font=f, fill=color)
        x += text_w(d, chunk, f)


def g_onestore(d, phase):
    center(d, 150, '롯데마트가 외국인에게 판 매출', font(48, 'Bold'), GRAY)
    x0, x1, y = 160, W - 160, 330
    split = x0 + (x1 - x0) * 0.675
    d.rounded_rectangle([x0, y, x1, y + 140], 20, fill=DIM)
    d.rounded_rectangle([x0, y, split, y + 140], 20, fill=YELLOW)
    d.text((x0 + 36, y + 38), '서울역점 한 곳', font=font(56, 'ExtraBold'), fill=(0, 0, 0))
    d.text((split + 30, y + 44), '나머지 지점', font=font(44, 'Bold'), fill=WHITE)
    d.text((x0, y + 166), '65~70%', font=font(56, 'ExtraBold'), fill=YELLOW)
    center(d, 640, '셋 중 둘 이상이 한 매장에서', font(88, 'ExtraBold'))
    source(d, '업계 추정 · MTN 2026.2.24')


def g_twist(d, phase):
    f = font(84, 'ExtraBold')
    s1 = '뭘 싸게 파느냐'
    center(d, 300, s1, f, GRAY if phase else WHITE)
    if phase:
        w = text_w(d, s1, f)
        d.line([((W - w) / 2 - 10, 352), ((W + w) / 2 + 10, 352)], fill=GRAY, width=8)
        center(d, 440, '↓', font(70, 'Bold'), YELLOW)
        center(d, 560, '여행의 몇 번째 날에 들르느냐', f, YELLOW)


def g_route(d, phase):
    center(d, 150, '출국 전 마지막 동선', font(48, 'Bold'), GRAY)
    y = 470
    xs = [300, 960, 1620]
    d.line([(xs[0], y), (xs[2], y)], fill=SKY, width=14)
    labels = [('호텔', '체크아웃', WHITE), ('서울역', '롯데마트 제타플렉스', YELLOW), ('인천공항', '출국', WHITE)]
    for x, (name, sub, color) in zip(xs, labels):
        r = 34 if color == YELLOW else 26
        d.ellipse([x - r, y - r, x + r, y + r], fill=color, outline=BG, width=6)
        center_x = lambda s, f: x - text_w(d, s, f) / 2
        f1, f2 = font(64, 'ExtraBold'), font(36, 'SemiBold')
        d.text((center_x(name, f1), y + 70), name, font=f1, fill=color)
        d.text((center_x(sub, f2), y + 160), sub, font=f2, fill=GRAY)
    f3 = font(36, 'Bold')
    s = '공항철도 출발역'
    d.text(((xs[1] + xs[2]) / 2 - text_w(d, s, f3) / 2, y - 80), s, font=f3, fill=SKY)
    source(d, '공항철도는 서울역에서 출발해 인천공항까지 간다')


def g_services(d, phase):
    center(d, 140, '서울역점에서 출국 준비까지', font(52, 'Bold'), GRAY)
    items = ['무료 짐 보관', '캐리어 포장대', '외화 환전기', '무인 즉시 환급기']
    for i, item in enumerate(items):
        x = 230 + (i % 2) * 760
        y = 300 + (i // 2) * 220
        color = YELLOW if i >= 2 else WHITE
        d.rounded_rectangle([x, y, x + 700, y + 170], 24, outline=color, width=4)
        f = font(64, 'ExtraBold')
        d.text((x + 350 - text_w(d, item, f) / 2, y + 46), item, font=f, fill=color)
    source(d, '자료: 롯데마트 · 뉴스1·한국경제 2026.1.15, 더팩트 2026.2.16')


def g_musthave(d, phase):
    center(d, 150, '서울역점 외국인 전용 대형 매대', font(48, 'Bold'), GRAY)
    center(d, 250, 'Must-Haves of Korea : K-Food', font(76, 'ExtraBold'))
    f = font(200, 'ExtraBold')
    center(d, 360, '20m', f, YELLOW)
    center(d, 620, '조미김 · 과자 · 커피 · 견과류 · 라면', font(56, 'Bold'))
    source(d, '자료: 더팩트 2026.2.16 [TF현장]')


TOP5 = ['오리온 비쵸비', '팔도 미역국 라면', '롯데 제로 후르츠젤리', 'HBAF 허니버터 아몬드', '농심 빵부장 소금빵']


def g_top5(d, phase):
    center(d, 120, '2025년 서울역점 외국인 인기 상품', font(52, 'Bold'), GRAY)
    for i, name in enumerate(TOP5):
        y = 230 + i * 118
        shown = i < phase or (phase == 2 and i >= 2)
        main = i < phase
        color = YELLOW if main and i == 0 else WHITE if main else DIM
        fr = font(64, 'ExtraBold')
        d.text((520, y), f'{i + 1}위', font=fr, fill=YELLOW if main else DIM)
        if shown:
            d.text((700, y), name, font=font(64 if main else 48, 'ExtraBold' if main else 'Bold'),
                   fill=color if main else (120, 120, 122))
        else:
            d.rounded_rectangle([700, y + 8, 1300, y + 68], 14, fill=(32, 32, 34))
    source(d, '자료: 롯데마트 · 더팩트 2026.2.16')


def g_slogan(d, phase):
    center(d, 200, '2025년 10월 · 도쿄 시부야 스크램블 교차로 옥외광고', font(44, 'Bold'), GRAY)
    center(d, 360, '“한국 여행의 빈틈을', font(104, 'ExtraBold'))
    center(d, 500, '롯데마트로 채우자”', font(104, 'ExtraBold'), YELLOW)
    source(d, '자료: 롯데마트 · 뉴스1·한국경제 2026.1.15')


def g_japan6(d, phase):
    center(d, 130, '2025년 11월 한국에 온 일본인', font(52, 'Bold'), GRAY)
    size, gap = 150, 40
    x0 = (W - (6 * size + 5 * gap)) / 2
    for i in range(6):
        x = x0 + i * (size + gap)
        color = YELLOW if i == 0 else DIM
        d.ellipse([x + 35, 250, x + size - 35, 330], fill=color)
        d.rounded_rectangle([x + 10, 345, x + size - 10, 480], 40, fill=color)
    center(d, 540, '여섯 명 중 한 명 넘게 롯데마트로', font(84, 'ExtraBold'))
    center(d, 670, '17% 이상 방문 (전월 14%대)', font(44, 'SemiBold'), YELLOW)
    source(d, '한국관광공사 입국자 수와 롯데마트 내점객 비교 · 한국경제 2026.1.15')


def g_visitors(d, phase):
    center(d, 120, '한 해 한국을 찾은 외국인', font(52, 'Bold'), GRAY)
    base, left, right = 760, 360, 1640
    scale = 400 / 1893
    bars = [('2025년', 1893, '1,893만 명 · 역대 최대', YELLOW), ('2021년', 96.7, '96만 7천 명', WHITE)]
    for i, (year, value, label, color) in enumerate(bars):
        if i == 1 and not phase:
            continue
        x = left + i * 640
        top = base - max(8, value * scale)
        d.rectangle([x, top, x + 360, base], fill=color)
        d.text((x, base + 20), year, font=font(52, 'ExtraBold'), fill=WHITE)
        d.text((x, top - 74), label, font=font(48, 'ExtraBold'), fill=color)
    if phase:
        d.text((left + 640, base - 200), '약 20분의 1', font=font(72, 'ExtraBold'), fill=YELLOW)
    d.line([(left - 40, base), (right, base)], fill=GRAY, width=3)
    source(d, '자료: 한국관광공사 · MTN 2026.2.24')


def g_miyeok(d, phase):
    center(d, 110, '팔도&양반 미역국 라면 · 서울역점 외국인 판매 순위', font(48, 'Bold'), GRAY)
    points = [('1월', 1), ('3월', 2), ('4월', 3), ('5월', 5)]
    shown = points if phase else points[:3]
    x0, gap, top, step = 360, 400, 340, 90
    xy = [(x0 + i * gap, top + (rank - 1) * step) for i, (_, rank) in enumerate(shown)]
    if len(xy) > 1:
        d.line(xy, fill=YELLOW, width=10, joint='curve')
    for (x, y), (month, rank) in zip(xy, shown):
        d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=YELLOW)
        f = font(56, 'ExtraBold')
        s = f'{rank}위'
        d.text((x - text_w(d, s, f) / 2, y - 100), s, font=f, fill=WHITE)
        f2 = font(40, 'Bold')
        d.text((x - text_w(d, month, f2) / 2, 760), month, font=f2, fill=GRAY)
    source(d, '2026년 · 자료: 롯데마트 · 한국경제 2026.6.19 (같은 기간 2~5월 1위는 비쵸비 대한민국)')


def g_dakhanmari(d, phase):
    center(d, 140, '서울역점 라면 매출 1위 (2026년)', font(52, 'Bold'), GRAY)
    months = ['8월', '9월', '10월', '11월']
    for i, month in enumerate(months):
        x = 300 + i * 340
        d.rounded_rectangle([x, 260, x + 300, 460], 26, outline=YELLOW, width=5)
        f = font(44, 'Bold')
        d.text((x + 150 - text_w(d, month, f) / 2, 285), month, font=f, fill=GRAY)
        f2 = font(80, 'ExtraBold')
        d.text((x + 150 - text_w(d, '1위', f2) / 2, 345), '1위', font=f2, fill=YELLOW)
    center(d, 540, '오뚜기 동대문식 닭한마리 칼국수', font(80, 'ExtraBold'))
    center(d, 670, '쇼츠 015에서 다뤘던 그 라면', font(40, 'SemiBold'), SKY)
    source(d, '내국인 구매 포함 매장 매출 · 오뚜기 발표 · 한국경제 2026.12.11')


def g_outro(d, phase):
    center(d, 380, '요즘왜떠', font(140, 'ExtraBold'), YELLOW)
    center(d, 580, '사람들은 왜 열광하고, 왜 사고, 왜 줄을 설까?', font(56, 'Bold'))


GRAPHICS = {name[2:]: fn for name, fn in globals().items() if name.startswith('g_')}


def graphic(name, phase=0):
    img = Image.new('RGBA', (W, H), BG + (255,))
    d = ImageDraw.Draw(img)
    GRAPHICS[name](d, phase)
    return img
