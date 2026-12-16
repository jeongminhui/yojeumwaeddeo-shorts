"""L04 v4 · 다이소엔 왜 1,100원짜리가 없을까? 손그림 상황극. 960x540 논리 무대, 2배 출력.

덥석이 유리컵을 덥석 집고, 왜콩이 고개를 갸웃하고, 딱지가 영수증으로 계산한다.
장면은 v3 녹음에 맞춘 자막 69줄의 번호(N)로 고른다. 그림은 초당 12장, 출력은 24fps.
"""
import ink6 as k
from ink6 import *
import json, sys, subprocess, bisect, math, time, os, re
from pathlib import Path

D = json.loads(Path('timing.json').read_text('utf8'))
CUE = D['cue']
END = D['frames'] / 12
starts = [z[0] for z in CUE] + [END]

navy = '#222341'; sea = '#106458'; berry = '#d13a53'; ice = '#d7edf5'; rose = '#ffe0d2'
paper = '#fff5db'; peach = '#ffd5ad'; oak = '#c97a4d'; glass = '#cdeef6'; fire = '#ff8a2a'
brick = '#c85a3f'; mint = '#bfe8d8'; lav = '#e4dcff'; pink = '#ffb3c1'; grey = '#9c99a3'


# ---------- 시간 도우미 ----------
def cut(i, j): return sat((T - starts[i]) / (starts[j] - starts[i]))
def dtime(i): return T - starts[i]
def pair(a, b): return smooth(cut(a, b))
def bounce(i, d=0): return max(.01, pop((dtime(i) - d) / .42))
def word(n, s):
    """자막 n에서 s가 시작하는 대략의 시각(글자 비율)."""
    a, b, c = CUE[n]
    flat = c.replace(' ', '')
    i = flat.find(s.replace(' ', ''))
    return a + (b - a) * max(0, i) / max(1, len(flat))
def after(n, s, d=.0): return T >= word(n, s) + d
def popw(n, s, d=0): return max(.01, pop((T - word(n, s) - d) / .40))


# ---------- 공통 그림 ----------
def bg(c): k.d.rectangle((0, 0, k.img.width, k.img.height), c)
def page(c=paper, grid=False):
    bg(c)
    if grid:
        for y in range(24, 540, 37): line([(0, y), (960, y)], 1, '#eddabe')
        line([(71, 0), (71, 540)], 2, '#f5ada1')
SYM = '÷×↓↑'
def symbol(c, x, y, h, col):
    r = h * .26; w = max(2.4, h * .09)
    if c == '÷':
        line([(x - r, y), (x + r, y)], w, col); el(x, y - r * .72, w * .75, w * .75, col, 0); el(x, y + r * .72, w * .75, w * .75, col, 0)
    elif c == '×':
        line([(x - r * .75, y - r * .75), (x + r * .75, y + r * .75)], w, col); line([(x + r * .75, y - r * .75), (x - r * .75, y + r * .75)], w, col)
    else:
        d_ = 1 if c == '↓' else -1
        line([(x, y - d_ * r * 1.1), (x, y + d_ * r * 1.1)], w, col)
        line([(x - r * .8, y + d_ * r * .3), (x, y + d_ * r * 1.1), (x + r * .8, y + d_ * r * .3)], w, col)
def label(x, y, s, col=I, h=34, mw=560, hw=False):
    s = str(s).replace('…', '..').replace('·', ',')
    if not any(c in s for c in SYM): return txt(x, y, s, h, col, mw, hw)
    parts = [z.strip() for z in re.split('([÷×↓↑])', s) if z.strip()]
    f = font(h, hw); gap = h * .22
    widths = [h * .62 + 2 * gap if len(z) == 1 and z in SYM else f.getlength(z) for z in parts]
    tot = sum(widths); sc = min(1, mw / max(1, tot))
    with at(x, y, sc):
        cur = -tot / 2
        for z, w in zip(parts, widths):
            if len(z) == 1 and z in SYM: symbol(z, cur + w / 2, 0, h, col)
            elif z: txt(cur + w / 2, 0, z, h, col, 9999, hw)
            cur += w
def comic(x, y, s, h=43, c=I, mw=420): txt(x, y, s.replace('…', '..'), h, c, mw, True, 3.3, W)
def tag(x, y, s, w=144, c=navy, fg=W, h=23):
    box(x - w / 2, y - 19, w, 38, c, 16, 0); label(x, y, s, fg, h, w - 18)
def bubble(x, y, s, w=274, h=77, c=W, fg=I, side=1, size=34, gain=1):
    if gain < .04: return
    with at(x, y, gain):
        box(-w / 2 + 3, -h / 2 + 6, w, h, '#d89a7e', 20, 0)
        box(-w / 2, -h / 2, w, h, c, 20, 3)
        if side:
            xx = side * w * .27
            poly([(xx - 14, h * .5 - 4), (xx + side * 21, h * .5 + 20), (xx + 15, h * .5 - 4)], c, 0)
            line([(xx - 14, h * .5 - 1), (xx + side * 21, h * .5 + 19), (xx + 15, h * .5 - 1)], 3)
        label(0, 0, s, fg, size, w - 27)
def think(x, y, w, h, gain=1):
    if gain < .04: return
    with at(x, y, gain):
        for j in range(9):
            a = j * 2 * pi / 9
            el(cos(a) * w * .45, sin(a) * h * .42, w * .2, h * .22, W, 3)
        el(0, 0, w * .47, h * .44, W, 0)
        el(-w * .28, h * .62, 14, 11, W, 3); el(-w * .38, h * .8, 8, 7, W, 3)
def source(s):
    w = min(758, font(32, False).getlength(s) / 2 + 23)
    box(938 - w, 16, w, 28, navy, 9, 0); label(938 - w / 2, 30, s, W, 16, w - 12)
def chapter(s):
    w = min(400, font(32, False).getlength(s) / 2 + 28)
    box(18, 16, w, 30, Y, 10, 2.4); label(18 + w / 2, 31, s, I, 17, w - 14)
def coin(x, y, r=38):
    el(x, y + 3, r, r, '#d89032', 3); el(x, y, r, r, Y, 3); el(x, y, r * .81, r * .81, None, 1.8, '#e99921')
    with at(x, y, r / 32): line([(-16, -11), (-8, 12), (0, -12), (8, 12), (16, -11)], 4); line([(-18, -2), (18, -2)], 3)
def xmark(x, y, s=1, c=R):
    with at(x, y, s):
        line([(-30, -30), (30, 30)], 9, c); line([(30, -30), (-30, 30)], 9, c)
def check(x, y, s=1, c=G):
    with at(x, y, s): line([(-26, 0), (-8, 18), (28, -22)], 9, c)
def arrow(x0, y0, x1, y1, w=5, c=I):
    line([(x0, y0), (x1, y1)], w, c)
    a = atan2(y1 - y0, x1 - x0)
    for s in (-1, 1):
        line([(x1, y1), (x1 - 22 * cos(a + s * .5), y1 - 22 * sin(a + s * .5))], w, c)
def sweat(x, y, s=1):
    with at(x, y, s): curve([(0, -14), (-9, 4), (0, 13), (9, 4)], 2.6, I, '#92dbee')


# ---------- 소품 ----------
def cup(x, y, s=1, mood=None, water=0, a=0, thin=0, crack=0):
    """유리컵. mood가 있으면 얼굴을 그린다."""
    with at(x, y, s, a):
        el(0, 49, 30, 6, '#bfd9dd', 0)
        poly([(-31, -46), (31, -46), (25, 46), (-25, 46)], glass, 4.2 - 2.6 * thin)
        if water > .02:
            h = 86 * water
            poly([(-24 - 2 * (1 - water), 44 - h), (24 + 2 * (1 - water), 44 - h), (23, 44), (-23, 44)], '#8fd3ec', 0)
            line([(-24, 44 - h), (24, 44 - h)], 2.4, '#5fb5d6')
        el(0, -46, 31, 7, '#e9fafd', 3.2 - 2 * thin)
        line([(-19, -30), (-15, 28)], 5, W)
        line([(14, -33), (15, -24)], 4, W)
        if mood:
            if mood == 'panic':
                el(-10, 4, 6, 7, W, 2.4); el(10, 4, 6, 7, W, 2.4)
                el(-10, 5, 2.5, 3.5, I, 0); el(10, 5, 2.5, 3.5, I, 0)
                el(0, 21, 5, 6, I, 0)
            elif mood == 'joy':
                curve([(-15, 6), (-10, 0), (-5, 6)], 3); curve([(5, 6), (10, 0), (15, 6)], 3)
                curve([(-7, 15), (0, 21), (7, 15)], 3)
            elif mood == 'sad':
                curve([(-15, 2), (-10, 6), (-5, 2)], 3); curve([(5, 2), (10, 6), (15, 2)], 3)
                curve([(-6, 21), (0, 17), (6, 21)], 3)
            else:
                el(-10, 5, 3.4, 4.8, I, 0); el(10, 5, 3.4, 4.8, I, 0)
                curve([(-5, 16), (0, 19), (5, 16)], 2.6)
            el(-19, 13, 5, 2.6, '#ffab91', 0); el(19, 13, 5, 2.6, '#ffab91', 0)
        if crack > .02:
            line([(8, -40), (2, -20), (12, -8), (4, 12)][:1 + int(3 * crack)], 3, I)
def pricetag(x, y, s, txt_, col=Y, a=0, fg=I, wide=150):
    with at(x, y, s, a):
        w = wide
        poly([(-w / 2 + 18, -33), (w / 2, -33), (w / 2, 33), (-w / 2 + 18, 33), (-w / 2, 0)], col, 3.6)
        el(-w / 2 + 20, 0, 7, 7, W, 2.6)
        label(10, 1, txt_, fg, 33, w - 44)
def stickertag(x, y, s, txt_, a=0, col=R):
    with at(x, y, s, a):
        poly([(cos(i * pi / 9) * (48 if i % 2 else 40), sin(i * pi / 9) * (48 if i % 2 else 40)) for i in range(18)], col, 3)
        label(0, 1, txt_, W, 27, 70)
def shelfboard(x, y, w, col=W):
    box(x, y, w, 14, col, 4, 3)
def store(tilt=0):
    bg('#ffe9c8')
    for j in range(0, 960, 48): line([(j, 0), (j, 400)], 1.2, '#f6d7aa')
    box(-10, 392, 980, 160, '#f2cf9d', 0, 0); line([(-10, 392), (970, 392)], 4)
    for i in range(10): line([((i * 133) % 960, 420 + (i * 37) % 100), ((i * 133) % 960 + 30, 420 + (i * 37) % 100)], 2, '#ddb07a')
    # 진열대 두 개
    for sx in (40, 560):
        box(sx, 60, 360, 330, '#f8f1e3', 12, 4)
        for r, yy in enumerate([150, 250, 350]):
            shelfboard(sx + 8, yy, 344, '#e2c49b')
            for i in range(5):
                xx = sx + 22 + i * 66; hh = 46 + (i * 7 + r * 11) % 30
                colr = [F, B, C, O, '#c7a4f2', Y][(i + r * 2 + (sx > 100)) % 6]
                if (i + r) % 3 == 0:
                    box(xx, yy - hh, 48, hh, colr, 8, 2.6); box(xx + 8, yy - hh + 10, 32, 10, W, 3, 0)
                elif (i + r) % 3 == 1:
                    box(xx + 10, yy - hh, 28, hh, colr, 10, 2.6); box(xx + 14, yy - hh - 10, 20, 12, W, 3, 2)
                else:
                    el(xx + 24, yy - hh / 2, 23, hh / 2, colr, 2.6)
            for i in range(3):
                pp = ['1,000원', '1,500원', '2,000원', '3,000원', '5,000원', '500원'][(r * 3 + i + (sx > 100)) % 6]
                box(sx + 30 + i * 112, yy + 13, 70, 22, Y, 4, 2); label(sx + 65 + i * 112, yy + 24, pp, I, 13, 64)
    box(380, 20, 200, 44, sea, 12, 3); label(480, 42, '생활용품 매장', W, 22, 180)
def furnace(x, y, s=1, heat=1, shake=0):
    """유리를 녹이는 전기로. heat 0~1."""
    with at(x + shake * sin(T * 40) * 3, y, s):
        box(60, -200, 46, 90, '#8b6b62', 6, 3)
        if heat > .3:
            for j in range(3):
                ph = (T * .7 + j / 3) % 1
                el(83 + 14 * sin(T * 2 + j), -214 - 90 * ph, 18 + 22 * ph, 14 + 16 * ph, '#e9e2dc' if heat > .6 else '#d1cbc6', 0)
        box(-140, -130, 280, 250, brick, 22, 4.4)
        for r in range(6):
            yy = -110 + r * 38
            for c in range(5):
                xx = -125 + c * 56 + (28 if r % 2 else 0)
                if xx < 115: box(xx, yy, 50, 30, '#d66d50', 5, 1.6, '#a54733')
        glow = [int(lerp(a, b, heat)) for a, b in zip((74, 59, 59), (255, 160, 60))]
        gc = '#%02x%02x%02x' % tuple(glow)
        box(-82, -62, 164, 112, '#3b2b2b', 50, 4)
        box(-70, -50, 140, 92, gc, 42, 0)
        if heat > .2:
            for j in range(5):
                xx = -50 + j * 25; hh = 26 + 18 * heat * (1 + sin(T * 9 + j * 1.7)) / 2
                curve([(xx - 12, 40), (xx - 6, 40 - hh * .6), (xx + 1, 40 - hh), (xx + 6, 40 - hh * .5), (xx + 12, 40)], 0, I, '#ffd84a' if j % 2 else '#ffb13d')
        box(-150, 116, 300, 26, '#6d4b44', 8, 4)
        # 온도계
        box(108, -96, 24, 120, W, 12, 3)
        box(114, 18 - 108 * heat, 12, 108 * heat + 2, R, 6, 0)
        el(120, 28, 15, 15, R, 3)
def factory(x, y, s=1, mood='ok', shake=0):
    with at(x + shake * 6 * sin(T * 22), y, s):
        box(70, -150, 34, 80, '#8b6b62', 5, 3)
        poly([(-130, -60), (-130, -110), (-70, -70), (-70, -110), (-10, -70), (-10, -110), (50, -70), (50, -110), (130, -70), (130, -60)], '#9bc2d6', 4)
        box(-130, -64, 260, 170, '#dfe9ef', 10, 4)
        box(-28, 30, 56, 76, oak, 6, 3)
        with at(0, -10, .62):
            face(0, 0, mood, T, False)
def order(x, y, s=1, a=0, txt_='주문서', big=False, col=W):
    with at(x, y, s, a):
        w, h = (150, 190) if big else (90, 116)
        box(-w / 2, -h / 2, w, h, col, 8, 3.4)
        label(0, -h / 2 + 22, txt_, I, 22 if big else 16, w - 16)
        for j in range(4 if big else 3):
            yy = -h / 2 + 50 + j * (26 if big else 18)
            line([(-w / 2 + 16, yy), (w / 2 - 16 - (j % 2) * 20, yy)], 2.4, '#b9a99a')
def moneybag(x, y, s=1, txt_='100,000원', a=0):
    with at(x, y, s, a):
        curve([(-20, -64), (0, -54), (20, -64), (14, -42), (-14, -42)], 3.6, I, '#e5b56a')
        curve([(-56, 20), (-48, -26), (-18, -46), (18, -46), (48, -26), (58, 20), (40, 54), (-40, 54)], 4, I, '#f2c879')
        line([(-18, -44), (18, -44)], 6, oak)
        with at(0, 8, 1.3): line([(-16, -11), (-8, 12), (0, -12), (8, 12), (16, -11)], 4, '#a7681e'); line([(-18, -2), (18, -2)], 3, '#a7681e')
        if txt_: tag(0, 82, txt_, 156, navy, W, 21)
def piggy(x, y, s=1, flip=0, mood='ok'):
    with at(x, y, s, 180 * flip):
        for xx in (-38, 36):
            box(xx - 10, 38, 22, 30, '#ff9fb3', 8, 3)
        el(0, 0, 92, 62, '#ffb7c5', 4.4)
        poly([(-58, -42), (-46, -76), (-26, -50)], '#ff9fb3', 3.4)
        poly([(28, -54), (46, -80), (56, -44)], '#ff9fb3', 3.4)
        el(76, 6, 22, 24, '#ff9fb3', 3.6); el(70, 2, 3.5, 5, I, 0); el(82, 2, 3.5, 5, I, 0)
        box(-18, -64, 36, 9, I, 4, 0)
        box(-70, 2, 34, 14, W, 3, 2.4, I)  # 반창고
        line([(-62, 2), (-62, 16)], 1.6, '#c9a'); line([(-44, 2), (-44, 16)], 1.6, '#c9a')
        if mood == 'sad':
            curve([(20, -10), (30, -4), (40, -10)], 3.6); line([(30, 0), (28, 26 + 8 * sin(T * 6))], 3, '#88cfee')
            curve([(28, 22), (38, 18), (48, 22)], 3)
        elif mood == 'panic':
            el(30, -12, 10, 12, W, 3); el(30, -11, 4, 5, I, 0); el(36, 22, 6, 7, I, 0)
        else:
            el(30, -10, 5, 7, I, 0); curve([(26, 20), (34, 26), (44, 20)], 3)
def calculator(x, y, s=1, disp='0', a=0, press=-1):
    with at(x, y, s, a):
        box(-80, -110, 160, 220, '#3d4a63', 18, 4)
        box(-64, -94, 128, 46, '#cfe8c2', 8, 3)
        label(0, -70, disp, I, 30, 116)
        keys = ['7', '8', '9', '÷', '4', '5', '6', '×', '1', '2', '3', '+']
        for i, kk in enumerate(keys):
            xx = -62 + (i % 4) * 32; yy = -36 + (i // 4) * 40
            dn = 4 if i == press else 0
            box(xx, yy + dn, 26, 32, Y if kk in '÷×+' else W, 7, 2.6)
            label(xx + 13, yy + 16 + dn, kk, I, 20, 24)
def dakji(x, y, s=1, mood='ok', mag=True, arm=0, lines_=None, hl=-1):
    """딱지: 윗부분이 말린 영수증 캐릭터."""
    bob = 3 * sin(T * 5 + 1)
    with at(x, y + bob, s, 2 * sin(T * 3)):
        for side in (-1, 1):
            line([(side * 22, 96), (side * 26, 130)], 5)
            el(side * 33, 134, 15, 7, I, 0)
        zz = [(-62, 96)]
        for i in range(9): zz.append((-62 + i * 15.5 + 7.7, 106 if i % 2 == 0 else 96))
        pts = [(-62, -78), (62, -78), (62, 96)] + zz[::-1][:-1] + [(-62, 96)]
        poly(pts, W, 4)
        el(0, -80, 66, 15, W, 4); el(-48, -80, 13, 12, '#efe9de', 3)
        if lines_:
            for j, s_ in enumerate(lines_):
                if j == hl: box(-56, 22 + j * 22 - 10, 112, 21, Y, 4, 0)
                label(0, 22 + j * 22, s_, I, 15, 106)
        else:
            for j in range(3): line([(-40, 30 + j * 16), (30 - j * 10, 30 + j * 16)], 3, '#b9a99a')
            for j in range(8): line([(-34 + j * 9, 82), (-34 + j * 9, 92)], 3 if j % 3 else 1.6)
        # 얼굴
        if mood == 'joy':
            curve([(-36, -30), (-26, -40), (-16, -30)], 4); curve([(10, -30), (20, -40), (30, -30)], 4)
        elif mood == 'stop':
            line([(-38, -48), (-16, -40)], 4); line([(36, -48), (14, -40)], 4)
            el(-26, -30, 5, 6, I, 0); el(24, -30, 5, 6, I, 0)
        else:
            line([(-38, -44), (-16, -48)], 4); el(-26, -30, 5, 6, I, 0)
            line([(10, -34), (34, -30)], 4)
        if mood == 'stop': el(0, -8, 8, 7, I, 0)
        elif mood == 'joy': curve([(-12, -12), (0, -2), (12, -12)], 3.6, I, '#cf4938')
        else: curve([(-10, -8), (0, -12), (12, -8)], 3)
        # 팔과 돋보기
        if mag:
            line([(60, 6), (92, -22 - 10 * arm)], 5)
            with at(108, -40 - 10 * arm):
                line([(-10, 16), (-24, 34)], 9, oak)
                el(0, 0, 26, 26, '#eefbff', 6, '#777')
        else:
            line([(60, 6), (96, -40 - 30 * arm)], 5); el(98, -46 - 30 * arm, 13, 13, W, 3.4)
        line([(-60, 6), (-88, 26)], 5); el(-92, 30, 13, 13, W, 3.4)
def truck(x, y, s=1):
    with at(x, y, s):
        box(-120, -70, 160, 100, W, 8, 4); label(-40, -20, '물류', sea, 30)
        box(40, -44, 76, 74, '#8bc6ea', 12, 4); box(62, -32, 40, 30, '#e7f6fd', 6, 3)
        for xx in (-80, 70):
            el(xx, 36, 22, 22, I, 0); el(xx, 36, 9, 9, '#cfcfcf', 0)
def parcel(x, y, s=1, a=0):
    with at(x, y, s, a):
        box(-50, -40, 100, 80, '#e8b27a', 6, 4)
        line([(0, -40), (0, 40)], 6, '#c98a4f'); line([(-50, -6), (50, -6)], 3, '#c98a4f')
        label(0, 18, '취급주의', R, 16, 80)
def globe(x, y, s=1):
    with at(x, y, s, T * 6):
        el(0, 0, 80, 80, '#5fb2e6', 4)
        curve([(-50, -38), (-20, -50), (-4, -26), (-30, -6), (-48, -16)], 0, I, '#8bd36c')
        curve([(12, 10), (44, -4), (58, 24), (30, 48), (14, 34)], 0, I, '#8bd36c')
        curve([(-40, 30), (-22, 22), (-16, 46), (-34, 52)], 0, I, '#8bd36c')
        el(0, 0, 80, 80, None, 4)
def house(x, y, s=1, col='#ffd5ad', shop=False):
    with at(x, y, s):
        poly([(-46, -20), (0, -62), (46, -20)], R if not shop else sea, 3.6)
        box(-38, -22, 76, 64, col, 4, 3.6)
        if shop:
            for j in range(4): box(-38 + j * 19, -22, 19, 14, W if j % 2 else Y, 2, 2)
            box(-14, 8, 28, 34, '#cdeef6', 3, 2.6)
        else:
            box(-26, -8, 20, 18, '#cdeef6', 3, 2.4); box(6, 6, 20, 36, oak, 3, 2.4)
def conveyor(x0, x1, y, n=6, run=1, phase=0, cupsz=.45, stop_at=None):
    box(x0, y, x1 - x0, 22, '#56606f', 11, 3.4)
    for j in range(int((x1 - x0) / 34)):
        el(x0 + 17 + j * 34, y + 11, 7, 7, '#9ba6b7', 2)
    gap = (x1 - x0) / max(1, n)
    for j in range(n):
        xx = x0 + ((phase + j * gap) % (x1 - x0))
        if stop_at is not None and xx > stop_at: continue
        cup(xx, y - 24, cupsz)
def town(x, y, s=1, col='#c9ecd7'):
    with at(x, y, s):
        el(0, 30, 92, 26, col, 3)
        house(-38, 0, .62); house(30, -6, .74, '#fff0c8', True)
def plus1(x, y, g=1, txt_='+1', col=berry):
    if g < .04: return
    with at(x, y - 26 * (1 - g), g):
        box(-30, -19, 60, 38, col, 14, 3); label(0, 0, txt_, W, 24, 54)


# ---------- 캐릭터 ----------
AMP = 0
def cast(x, y, s, cat, m='ok', pose='rest', look=0, ang=0, hat=False):
    """cat=True 덥석(고양이), False 왜콩."""
    sy = sin(T * 4.9 + 2 * cat); a = sy * 4; h = sin(T * 7)
    arms = ((-74, 107 + a), (73, 107 - a)); walk = 0
    if pose == 'hold': arms = ((-40, 100 + a), (42, 98 - a))
    if pose == 'ask': arms = ((-90, 72 + a), (112, 65 + 9 * h))
    if pose == 'point': arms = ((-68, 103), (137, 57 + 10 * h))
    if pose == 'reach': arms = ((-70, 104), (148, 24 + 6 * h))
    if pose == 'wow': arms = ((-126, 26 + a), (125, 24 - a))
    if pose == 'cheer': arms = ((-104, -18 + 14 * h), (104, -18 - 14 * h))
    if pose == 'think': arms = ((-70, 106), (34, 52))
    if pose == 'push': arms = ((112, 82 + 4 * h), (126, 112 - 4 * h))
    if pose == 'run': arms = ((-98, 99 + 18 * h), (110, 82 - 18 * h)); walk = sin(T * 9)
    if pose == 'shrug': arms = ((-118, 64 + a), (118, 64 - a))
    if pose == 'carry': arms = ((-58, 42 + a), (58, 42 - a))
    k.speech = 0
    hero(x, y, s, m, cat, ang, arms, walk, look)
    if hat:
        with at(x, y + s * 2 * sy, s, ang + 1.9 * sin(T * 5 + cat * 2)):
            curve([(-96, -46), (-84, -98), (-40, -122), (20, -122), (70, -102), (96, -46)], 4, I, Y)
            box(-112, -54, 224, 22, Y, 10, 4); box(-14, -126, 28, 70, '#ffe48a', 8, 3)
    return arms
def handpos(x, y, s, cat, arm):
    sy = sin(T * 4.9 + 2 * cat)
    return x + arm[0] * s, y + s * 2 * sy + arm[1] * s
def wae(x, y, s=1, m='huh', pose='rest', look=0, ang=0, hat=False): return cast(x, y, s, False, m, pose, look, ang, hat)
def deop(x, y, s=1, m='ok', pose='rest', look=0, ang=0, hat=False): return cast(x, y, s, True, m, pose, look, ang, hat)


# ---------- 막 1 · 가격표 ----------
def act1(n):
    if n == 0:
        store()
        g = smooth(t / .55)
        x = lerp(200, 330, g)
        arms = deop(x, 250, 1.12, 'star', 'reach', 0, -4)
        hx, hy = handpos(x, 250, 1.12, True, arms[1])
        cx = lerp(560, hx + 8, smooth((t - .45) / .5)); cy = lerp(214, hy - 26, smooth((t - .45) / .5))
        cup(cx, cy, 1.0, 'joy' if t > 1.1 else 'ok', a=8 * sin(T * 6) if t > .9 else 0)
        for j in range(4): spark(cx - 70 + j * 46, cy - 80 + 12 * sin(T * 5 + j), 10 + 3 * j % 7, Y)
        if t < .9: streak(x + 120, 200, 0, 1)
    elif n == 1:
        page('#fff0d2')
        flip = after(1, '1,100원')
        z = 1 + .04 * sin(T * 3)
        deop(300, 190, 1.4, ('panic' if flip else 'joy'), 'hold', 0, 4 * sin(T * 50) if flip and dtime(1) < 4.1 else 0)
        cup(298 + (6 * sin(T * 47) if flip else 0), 262, 1.25, 'panic' if flip else 'joy')
        price = '1,100원' if flip else '1,000원'
        g = popw(1, '1,100원') if flip else bounce(1)
        pricetag(640, 220, 1.35 * g, price, R if flip else Y, -6, W if flip else I, 190)
        if flip:
            stickertag(745, 150, .9 * popw(1, '1,100원', .1), '+100', -12)
            comic(640, 350, '어?!', 56, R)
            sweat(392, 120, 1.4); sweat(208, 140, 1.1)
            for j in range(3): line([(430 + j * 14, 70 - j * 8), (440 + j * 14, 50 - j * 8)], 4, R)
        else:
            comic(640, 350, '천 원이면 OK!', 44, sea)
            for j in range(3): spark(500 + j * 70, 110 + 10 * sin(T * 4 + j), 12, Y)
    elif n == 2:
        store()
        sweep = 140 + 520 * ((T * .17) % 1)
        wae(sweep, 255, 1.0, 'huh', 'point', look=6, ang=5 * sin(T * 2))
        with at(sweep + 150, 150 + 8 * sin(T * 3)):
            line([(-24, 34), (-50, 70)], 14, oak); el(0, 0, 46, 46, '#eefbff', 7, '#777')
            label(0, 0, '?', R, 46)
        with at(800, 110, popw(2, '1,100원')):
            pricetag(0, 0, 1.15, '1,100원', W, 8, '#bbb', 170)
            xmark(10, 0, 1.15)
        comic(250, 110, '1,100원은 어디?', 42, berry, 330)
    elif n in (3, 4, 5):
        page(paper, True)
        label(480, 72, '다이소 상품 가격은 딱 6가지', navy, 42, 760)
        curve([(250, 104), (480, 98), (712, 104)], 6, Y)
        prices = ['500원', '1,000원', '1,500원', '2,000원', '3,000원', '5,000원']
        keys = [(4, '500원'), (4, '1,000원'), (4, '1,500원'), (5, '2,000원'), (5, '3,000원'), (5, '5,000원')]
        for j, p in enumerate(prices):
            x = 175 + (j % 3) * 305; y = 190 + (j // 3) * 128
            box(x - 120, y - 46, 240, 92, '#fff', 18, 2.4, '#e2cfb3')
            cn, w = keys[j]
            if n > cn or (n == cn and after(cn, w)):
                g = popw(cn, w) if n == cn else 1
                pricetag(x + 6, y, 1.15 * g, p, Y, (-4, 3, -2, 5, -3, 4)[j], I, 186)
            else:
                label(x, y, '?', '#d8c6aa', 46)
        source('아성다이소 회사 소개  |  500원~5,000원 6개 가격대')
        if n == 3: deop(870, 330, .55, 'huh', 'point', -4)
        if n == 5 and after(5, '5,000원'):
            with at(480, 430, popw(5, '5,000원', .2)):
                box(-200, -24, 400, 48, navy, 16, 0); label(0, 0, '1,100원, 1,200원 같은 칸은 없다', W, 24, 380)
    elif n == 6:
        page('#ffe7c9')
        x = 330 + 6 * sin(T * 4)
        deop(x, 220, 1.2, 'star', 'carry', -4)
        for j, (dx, col) in enumerate([(-60, B), (60, '#c7a4f2')]):
            with at(x + dx, 150 - j * 8 + 4 * sin(T * 6 + j), 1, (-8, 9)[j]):
                box(-52, -46, 104, 92, col, 10, 4); box(-30, -30, 60, 20, W, 4, 0)
                pricetag(0, 30, .52, '5,000원', Y, 0, I, 170)
        dakji(720, 200, 1.15, 'joy', False, .5 + .5 * sin(T * 3), ['5,000원', '5,000원', '합계 10,000원'], 2 if dtime(6) > 1.4 else -1)
        comic(720, 54, '딱 만 원!', 46, sea)
    elif n == 7:
        page('#e4f2f4')
        box(120, 300, 560, 26, oak, 6, 4)
        wae(300, 200, 1.25, 'sigh', 'think', 4, hat=True)
        cup(540, 260, .9, 'ok')
        calculator(640, 220, .65, '1,000', -6)
        tag(220, 60, '만드는 사람', 170, sea)
        sweat(400, 110, 1.6)
        factory(840, 300, .55, 'sigh')
    elif n == 8:
        page('#e4f2f4')
        wae(250, 210, 1.2, 'joy', 'hold', -4, hat=True)
        with at(330, 290, 1.1 * popw(8, '100원'), -10): stickertag(0, 0, 1.25, '+100원', 0)
        # 재료비가 오른다
        with at(670, 300):
            curve([(-90, 60), (-80, -10), (-40, -40), (40, -40), (80, -10), (90, 60)], 4, I, '#e9ddc2')
            label(0, 20, '유리 원료', I, 28, 150)
            arr = smooth(t / 1.2)
            arrow(110, 40, 110, 40 - 150 * arr, 7, R)
            if arr > .5: label(190, -80, '재료비↑', R, 30, 140)
        comic(260, 62, '100원만 올리면…', 40, I)
    elif n in (9, 10):
        page('#eaf6ff')
        steps = [(130, 380, '500원'), (330, 320, '1,000원'), (580, 170, '1,500원')]
        for x, y, p in steps:
            box(x - 10, y, 260 if x < 500 else 300, 470 - y, '#ffe7a8' if p != '1,500원' else '#ffd0b5', 6, 4)
            label(x + 115, y + 34, p, I, 32, 200)
        # 비어 있는 1,100원 칸
        with at(470, 296):
            for j in range(6): line([(-40 + j * 20, -22), (-30 + j * 20, -22)], 3, '#999')
            label(16, 0, '1,100원?', '#999', 22, 110)
            if n == 9 and dtime(9) > 1.2: xmark(16, 0, .6)
        jump = smooth((dtime(9) - 1.0) / 1.3) if n == 9 else 1
        hop = bump((dtime(10) * 1.2) % 1) if n == 10 else 0
        cx = lerp(430, 700, jump if n == 10 else 0); cy = 270 - (0 if n == 9 else 150 * smooth(dtime(10) / .8)) - 40 * hop
        if n == 9:
            cup(430, 270 - 18 * bump(dtime(9) * 1.4 % 1), .9, 'panic')
            arrow(470, 230, 610, 140, 5, R)
        else:
            cup(cx, cy, .9, 'panic')
            with at(700, 70, bounce(10)):
                box(-110, -36, 220, 72, R, 20, 4); label(0, 0, '+50%', W, 52, 200)
            deop(150, 220, .95, 'panic', 'wow', 4)
            comic(170, 54, '갑자기 절반이나?', 34, R, 300)
    else:  # 11, 12
        page('#fff5e4')
        box(270, 110, 420, 260, '#f8f1e3', 14, 4)
        shelfboard(280, 300, 400, '#e2c49b')
        tag(480, 330, '1,000원 칸', 160, Y, I, 24)
        push = sin(T * 6) * 6
        cup(480 + push * .5, 250, 1.05, 'sad' if n == 11 else 'ok')
        wae(160, 230, 1.05, 'huh', 'push', -2, 6)
        deop(800, 230, 1.05, 'panic', 'push', -6, -6)
        with at(800, 0, 1): pass
        if n == 12: comic(480, 62, '계속 여기 있을 방법은?', 40, navy, 600)


# ---------- 막 2 · 공장의 불 ----------
def act2(n):
    if n in (13, 14, 15):
        page(lav)
        wae(200, 236, 1.2, 'huh', 'think', 6, 6 * sin(T * 1.5))
        think(610, 220, 470, 300, bounce(13) if n == 13 else 1)
        if n == 13: comic(610, 220, '싼 데는 이유가…?', 40, I, 380)
        if n == 14:
            th = smooth(dtime(14) / 1.0)
            cup(560, 230, 1.3, 'panic', thin=th, crack=smooth((dtime(14) - .8) / .6))
            label(700, 170, '유리를', I, 30); label(700, 210, '얇게?', R, 44)
        if n == 15:
            factory(520, 250, .8, 'panic', 1)
            with at(700, 200, 1, -8 + 6 * sin(T * 8)):
                pricetag(0, 0, 1.0, '납품가', Y, 0, I, 150)
                line([(-80, -20), (-30, 40)], 4, R); line([(-80, 30), (-30, -10)], 4, R)  # 가위 자국
            comic(640, 90, '더 깎아 주세요!', 36, R)
    elif n in (16, 17, 18):
        page('#e8f3ea')
        factory(700, 280, 1.15, 'sigh' if n == 18 else 'huh', 1 if n == 18 else 0)
        fly = smooth(cut(16, 17))
        x = lerp(140, 560, fly); y = 240 - 120 * bump(fly)
        order(x, y, 1.1, 20 * (1 - fly), '유리컵 주문')
        if n == 16: tag(200, 80, '다이소의 유리컵 주문', 250, sea)
        if n == 18:
            bubble(380, 140, '그 가격으론 어려워요', 330, 70, W, I, 1, 28, bounce(18))
            if dtime(18) > .9:
                with at(560, 240, pop((dtime(18) - .9) / .3), -14):
                    box(-60, -30, 120, 60, None, 6, 5, R); label(0, 0, '곤란', R, 34)
            source('뉴시안 보도  |  회사가 소개한 유리컵 사례')
    elif n == 19:
        page('#fff3c4')
        rays(T, '#fff3c4', '#ffe697', 300, 220)
        wae(300, 230, 1.25, 'star', 'wow', 0, 4)
        with at(300, 50 + 6 * sin(T * 4), bounce(19)):
            el(0, 0, 40, 44, Y, 4); box(-18, 38, 36, 24, '#bbb', 5, 3)
            for j in range(7):
                a = -pi + j * pi / 6
                line([(cos(a) * 54, sin(a) * 54), (cos(a) * 72, sin(a) * 72)], 4)
        dakji(720, 230, 1.0, 'ok', True, .5 * sin(T * 2))
        comic(720, 60, '의외의 곳?', 42, berry)
    elif n in (20, 21):
        page(paper, True)
        # 왼쪽: 컵 두께 (아님)
        box(80, 100, 360, 300, '#fbe9df', 22, 3)
        cup(220, 250, 1.6)
        box(330, 150, 24, 200, Y, 5, 3)
        for j in range(9): line([(330, 160 + j * 20), (342 - (j % 2) * 6, 160 + j * 20)], 2)
        label(260, 370, '컵의 두께', I, 30)
        if dtime(20) > .45: xmark(260, 250, 1.6 * pop((dtime(20) - .45) / .3))
        # 오른쪽: 스위치와 시계
        g = bounce(21) if n == 21 else .01
        with at(700, 250, g):
            box(-160, -150, 320, 300, '#e1f3ea', 22, 3)
            on = (T * .8) % 2 < 1
            box(-90, -100, 92, 150, W, 16, 4)
            box(-74, -84 if on else -24, 60, 60, Y if on else '#9aa', 12, 3)
            label(-44, 64, 'ON' if on else 'OFF', G if on else R, 28)
            el(78, -30, 60, 60, W, 4)
            for j in range(12): line([(78 + 50 * cos(j * pi / 6), -30 + 50 * sin(j * pi / 6)), (78 + 56 * cos(j * pi / 6), -30 + 56 * sin(j * pi / 6))], 2)
            line([(78, -30), (78 + 38 * cos(T * 3), -30 + 38 * sin(T * 3))], 5, R)
            line([(78, -30), (78 + 26 * cos(T * .4), -30 + 26 * sin(T * .4))], 6)
            label(0, 120, '불을 켜고 끄는 시간', I, 28, 300)
            if dtime(21) > 1.6: check(130, -120, 1.2)
    elif n == 22:
        bg('#3a2f4a')
        for j in range(30): el((j * 131) % 960, (j * 67) % 360, 2, 2, '#ffcf91', 0)
        furnace(500, 300, 1.35 * (1 + .03 * sin(T * 2)), 1)
        for j in range(8):
            a = T * 2 + j
            spark(500 + 230 * cos(a) * (.6 + .4 * sin(j)), 230 + 120 * sin(a * 1.3), 9, '#ffd84a')
        wae(130, 300, .75, 'panic', 'wow', 8)
        tag(500, 470 - 40, '유리를 녹이는 전기로', 270, fire, W, 22)
    elif n in (23, 24):
        page('#f3e6dc')
        heat = smooth(dtime(23) / 1.6) if n == 23 else 1 - smooth((dtime(24) - .6) / .8)
        furnace(220, 300, .9, heat)
        order(110, 110, .8, -10, '주문 조금')
        if n == 23:
            conveyor(370, 900, 360, 4, 1, T * 60, .45, stop_at=370 + 530 * smooth((dtime(23) - 1.2) / 2))
            label(640, 120, '조금씩 들어온 주문', I, 34)
        else:
            stopx = 370 + 530 * (1 - smooth(dtime(24) / .6) * 0)
            conveyor(370, 900, 360, 4, 0, 160, .45)
            with at(640, 200, bounce(24)):
                poly([(cos(i * pi / 4 + pi / 8) * 70, sin(i * pi / 4 + pi / 8) * 70) for i in range(8)], R, 4)
                label(0, 0, '멈춤', W, 40)
    elif n == 25:
        page('#e9e4ee')
        furnace(220, 300, .9, .12)
        cool = smooth(dtime(25) / 2.2)
        col = '#%02x%02x%02x' % tuple(int(lerp(a, b, cool)) for a, b in zip((255, 140, 40), (150, 150, 160)))
        with at(640, 300):
            box(-150, -10, 300, 90, '#6d6f7a', 22, 4)
            curve([(-120, 0), (-80, -40 + 10 * cool), (-20, -60 + 20 * cool), (40, -50 + 18 * cool), (110, -10), (120, 6)], 4, I, col)
            if cool > .5:
                el(-30, -24, 5, 7, I, 0); el(20, -24, 5, 7, I, 0); curve([(-12, 0), (-4, -6), (4, 0)], 3)
                line([(-30, -10), (-32, 10)], 3, '#88cfee')
            for j in range(3):
                if cool < .7: curve([(-40 + j * 40, -70), (-46 + j * 40, -100), (-36 + j * 40, -130)], 3, '#bbb')
        tag(640, 440 - 20, '녹여 놓고 못 쓴 원료', 260, navy, W, 22)
    elif n == 26:
        page('#fde3d6')
        heat = smooth(dtime(26) / 2.2)
        furnace(330, 300, 1.0, heat)
        for j in range(6):
            ph = ((T * .9 + j / 6) % 1)
            coin(700 - 260 * ph, 120 + 140 * ph - 60 * bump(ph), 20)
        moneybag(780, 210, .8, '연료비', 6 * sin(T * 5))
        label(330, 54, '다시 열을 올리는 비용', R, 34, 400)
    elif n in (27, 28):
        page('#e7f1fb')
        if n == 27:
            q = smooth(dtime(27) / 2.2)
            for j in range(8):
                sx = 120 + (j % 4) * 240; sy = 110 + (j // 4) * 230
                order(lerp(sx, 480, q), lerp(sy, 250, q), .75 * (1 - q * .6), (j * 37) % 30 - 15, '주문')
            if q > .85: order(480, 250, 1.3 * pop((q - .85) / .15), 0, '큰 주문', True, Y)
            label(480, 60, '주문을 크게 모아서', I, 38)
        else:
            furnace(210, 300, .9, 1)
            conveyor(360, 930, 370, 8, 1, T * 90, .45)
            deop(760, 210, .95, 'joy', 'cheer', -4)
            tag(560, 90, '계속 가동', 160, G, W, 26)
            order(110, 120, .7, -10, '큰 주문', True, Y)
    elif n in (29, 30):
        page(paper)
        for j, (x, title_, col) in enumerate([(245, '켰다 껐다', '#fde6df'), (715, '계속 가동', '#e1f3ea')]):
            box(x - 220, 70, 440, 330, col, 22, 3)
            label(x, 104, title_, I, 32)
            furnace(x - 110, 300, .55, (1 if (T * .6) % 2 < 1 else .1) if j == 0 else 1)
            if j == 0:
                conveyor(x - 20, x + 200, 330, 2, 0, 40, .32)
                el(x + 120, 380, 46, 14, '#8e8f98', 2.6)
            else:
                conveyor(x - 20, x + 200, 330, 5, 1, T * 70, .32)
        if n == 30:
            g = bounce(30, .3)
            for j in range(4):
                ph = (T * .8 + j / 4) % 1
                coin(245 + 60 * sin(j * 2), 180 + 150 * ph, 14)
            with at(480, 450 - 22, g):
                box(-280, -26, 560, 52, navy, 18, 0); label(0, 0, '버리고 다시 시작하는 비용 ↓', W, 28, 540)
    else:  # 31, 32
        page('#eaf2ff')
        dakji(260, 210, 1.25, 'joy', False, .5 + .5 * sin(T * 4))
        calculator(620, 250, 1.3 * (bounce(31) if n == 31 else 1), '÷ 100' if n == 32 else '100000', -4,
                   3 if n == 32 and (T * 3) % 1 < .3 else -1)
        if n == 32: comic(620, 50, '딱 한 번만 나눠 볼게요', 38, sea, 520)


# ---------- 막 3 · 계산 ----------
def act3(n):
    if n == 33:
        page(paper, True)
        factory(480, 250, 1.2 * bounce(33), 'joy')
        with at(740, 170, pop((dtime(33) - .8) / .3), -12):
            box(-110, -40, 220, 80, '#fff0f0', 14, 5, R)
            label(0, 0, '가상의 공장', R, 34)
        label(480, 470 - 30, '원리를 보기 위한 예시예요', navy, 28)
    elif n in (34, 35, 36):
        page('#fff0d6')
        furnace(220, 330, .85, 1)
        drop = smooth(dtime(34) / .7) if n == 34 else 1
        moneybag(220, lerp(-80, 120, drop), 1.0, '준비비 100,000원')
        label(220, 40, '한 번 생산 준비', I, 28)
        if n >= 35:
            g = bounce(35)
            cup(680, 240, 1.6 * g, 'ok')
            if n == 36 or dtime(35) > 1.4:
                with at(680, 380, popw(36, '600원') if n == 36 else .01):
                    box(-150, -30, 300, 60, Y, 18, 4); label(0, 0, '재료+가공 600원', I, 28, 280)
            label(680, 70, '컵 한 개', I, 30)
    elif n in (37, 38):
        page(paper, True)
        label(250, 70, '100개를 만들면', navy, 38)
        q = smooth(dtime(37) / 1.6)
        for i in range(100):
            x = 70 + (i % 10) * 38; y = 120 + (i // 10) * 31
            cup(x, y, .26)
            if q * 100 > i: el(x + 11, y + 10, 6, 6, Y, 1.4)
        with at(690, 140, bounce(37)):
            box(-200, -50, 400, 100, W, 18, 3)
            label(0, -14, '100,000원 ÷ 100', I, 30)
            label(0, 24, '= 개당 1,000원', R, 30)
        if n == 38:
            with at(690, 330, bounce(38)):
                box(-30, -100, 60, 60, '#9fd3ea', 6, 3); label(0, -70, '600', I, 22)
                box(-30, -40, 60, 100, '#ffb3a0', 6, 3); label(0, 10, '1,000', I, 18)
                label(150, -10, '= 1,600원', R, 46, 220)
            deop(540, 360, .5, 'panic', 'wow', -4)
    elif n in (39, 40, 41):
        page(paper, True)
        label(250, 70, '1,000개를 만들면', navy, 38)
        cnt = int(1000 * smooth(dtime(39) / 2.2)) if n == 39 else 1000
        for i in range(cnt):
            x = 60 + (i % 40) * 10.5; y = 110 + (i // 40) * 12.8
            el(x, y, 3.6, 4.6, '#8fcfe4' if (i // 40) % 2 else '#a9def0', 0)
        label(250, 445 - 20, f'{cnt:,}개', I, 34)
        if n >= 40:
            with at(700, 140, bounce(40)):
                box(-200, -50, 400, 100, W, 18, 3)
                label(0, -14, '100,000원 ÷ 1,000', I, 28)
                label(0, 24, '= 개당 100원', G, 30)
        if n == 41:
            with at(700, 330, bounce(41)):
                box(-30, -100, 60, 60, '#9fd3ea', 6, 3); label(0, -70, '600', I, 22)
                box(-30, -40, 60, 10, '#ffb3a0', 3, 3)
                label(150, -50, '= 700원', G, 50, 220)
                label(150, 0, '(아까 1,600원)', '#aaa', 22, 220)
            deop(540, 360, .5, 'star', 'cheer', -4)
    elif n == 42:
        page('#fff0d6')
        deop(300, 210, 1.2, 'star', 'reach', -4)
        with at(530, 120 + 6 * sin(T * 5), bounce(42)):
            coin(0, 0, 48); label(0, 74, '300원 이득?', I, 28, 200)
        if after(42, '아니에요', -.4) or dtime(42) > 2.2:
            dakji(740, 220, 1.15, 'stop', False, 1)
            comic(740, 50, '잠깐!', 50, R)
    elif n in (43, 44):
        page('#eef7f0')
        coinsize = 48 * (1 - .55 * cut(43, 45))
        coin(480, 110, max(14, coinsize)); label(480, 40, '남은 300원', I, 24)
        parcel(170, 320, 1.1 * (bounce(43) if n == 43 else 1), 4 * sin(T * 3))
        label(170, 410, '+ 포장비', R, 28)
        if n == 44:
            with at(480, 330, popw(44, '실어')): truck(0, 0, .95)
            label(480, 410, '+ 운송비', R, 28)
            with at(790, 320, popw(44, '진열')):
                box(-90, -70, 180, 120, '#f8f1e3', 10, 4); shelfboard(-84, 10, 168, '#e2c49b')
                for j in range(4): cup(-60 + j * 40, -14, .4)
            label(790, 410, '+ 진열비', R, 28)
        for j in range(3):
            ph = (T * .7 + j / 3) % 1
            coin(480 + (j - 1) * 220 * ph, 140 + 130 * ph, 12 * (1 - ph) + 4)
    else:  # 45, 46
        page('#e7f3fb')
        globe(480, 230, 1.15)
        pts_ = [(120, 120), (150, 360), (840, 110), (820, 370), (480, 70)]
        for j, (x, y) in enumerate(pts_):
            with at(x, y, pop((dtime(45) - j * .2) / .35)):
                factory(0, 0, .32, 'joy')
            q = ((T * .5 + j * .2) % 1)
            el(lerp(x, 480, q), lerp(y + 20, 300, q), 6, 6, sea, 0)
        with at(480, 420 - 10, 1): house(0, 0, .9, '#fff0c8', True)
        if n == 46:
            with at(480, 470 - 30, bounce(46)):
                box(-150, -24, 300, 48, navy, 16, 0); label(0, 0, '유통 비용 ↓', W, 28)
            for x, y in [(300, 160), (660, 160)]:
                with at(x, y, .6): box(-40, -30, 80, 60, '#ddd', 8, 3); label(0, 0, '중간', '#999', 20)
                xmark(x, y, .7)
        source('아성다이소 회사 소개  |  해외 협력사와 직접 거래')


# ---------- 막 4 · 절반만 팔리면 ----------
def act4(n):
    if n in (47, 48):
        page('#ffe8de')
        deop(300, 210, 1.2, 'star', 'cheer' if n == 47 else 'push', -4)
        if n == 48:
            with at(560, 260, 1 + .05 * sin(T * 8)):
                el(0, 0, 70, 70, R, 5); el(0, -8, 62, 58, '#ff7a5c', 0); label(0, -6, '더!', W, 40)
            for j in range(int(min(14, dtime(48) * 4))):
                cup(660 + (j % 5) * 54, 380 - (j // 5) * 70, .45)
        wae(820, 230, .9, 'huh', 'think', -6, -12)
        comic(820, 60, '무조건…?', 40, berry)
    elif n in (49, 50):
        page('#eceff4')
        for r in range(5):
            for c_ in range(8):
                x = 100 + c_ * 62 + (r % 2) * 12; y = 380 - r * 60
                if r * 8 + c_ < 40 * smooth(dtime(49) / 1.4 + (n == 50)):
                    box(x - 28, y - 26, 56, 52, '#e8b27a', 5, 3); cup(x, y - 2, .28)
        label(330, 60, '컵 1,000개', I, 40)
        if n == 50:
            dakji(760, 210, 1.15, 'ok', False, .4, ['700원', '× 1,000개', '= 70만 원'], 2 if dtime(50) > 1.5 else 0)
    elif n == 51:
        page('#f3efe6')
        for j in range(10):
            x = 90 + j * 80; sold = j % 2 == 0
            if sold:
                q = smooth((dtime(51) - .3 - j * .08) / 1.4)
                cup(x + 300 * q, 330 - 40 * bump(q), .7, 'joy')
            else:
                cup(x, 330, .7, 'sad')
                if dtime(51) > 1.8:
                    for d_ in range(3): el(x - 20 + d_ * 18, 300 - d_ * 6, 3, 3, '#bbb', 0)
        label(300, 120, '절반은 팔리고', sea, 36); label(660, 120, '절반은 남고', R, 36)
        line([(50, 365), (910, 365)], 4)
    elif n in (52, 53):
        page('#fff3e8')
        if n == 52:
            piggy(300, 260, 1.4, 0, 'ok')
            for j in range(5):
                ph = (T * .8 + j / 5) % 1
                coin(300 + 20 * sin(j), 40 + 150 * ph, 20)
            with at(700, 240, bounce(52)):
                box(-170, -60, 340, 120, W, 20, 3)
                label(0, -20, '1,000원 × 500개', I, 28); label(0, 26, '= 50만 원', sea, 40)
        else:
            q = smooth(dtime(53) / 1.0)
            for j, (lab, v, col) in enumerate([('만든 돈', 70, '#ffb3a0'), ('들어온 돈', 50, '#9fd3ea')]):
                y = 160 + j * 110
                label(150, y, lab, I, 28)
                box(250, y - 30, 7 * v * q, 60, col, 10, 3)
                label(250 + 7 * v * q + 70, y, f'{v}만 원', I, 28)
            if q > .9:
                with at(600, 386, bounce(53, 1.0)):
                    box(-160, -32, 320, 64, R, 18, 3); label(0, 0, '-20만 원', W, 38)
            piggy(150, 400, .7 * (1 + .1 * sin(T * 6)), smooth((dtime(53) - 1.4) / .5), 'sad')
            label(820, 470 - 40, '배송비는 아직', '#888', 22)
    else:  # 54, 55
        page('#e9f0fb')
        for r in range(7):
            for c_ in range(9 - r):
                cup(470 + (c_ - (8 - r) / 2) * 52, 410 - r * 52, .42, 'sad' if (r + c_) % 5 == 0 else None)
        wae(140, 250, 1.0, 'panic' if n == 55 else 'huh', 'point', 6, 8)
        if n == 54:
            with at(820, 120, bounce(54)): pricetag(0, 0, 1.1, '개당 700원', G, -6, W, 200)
        else:
            comic(800, 110, '누가 다 사지?', 44, R, 300)


# ---------- 막 5 · 공동구매 ----------
def act5(n):
    if n in (56, 57):
        store()
        box(560, 290, 300, 100, '#7b8ba6', 12, 4)
        box(600, 240, 90, 56, '#3d4a63', 8, 3); label(645, 268, '1,000원', '#cfe8c2', 18)
        deop(400, 240, 1.1, 'joy', 'hold', -4)
        cup(400, 305, .8, 'joy')
        if n == 56 and (dtime(56) % 1.3) < .3: comic(700, 200, '삑!', 36, R)
        if n == 57:
            with at(760, 130, bounce(57), -6):
                order(0, 0, 1.0, 0, '공장 주문서')
                xmark(0, 0, 1.0 * pop((dtime(57) - .5) / .3))
            comic(760, 40, '이건 안 써요', 32, I)
    elif n in (58, 59, 60, 61):
        page('#eaf6ea')
        curve([(80, 120), (200, 60), (420, 80), (640, 40), (880, 110), (900, 300), (820, 440), (560, 470), (300, 450), (110, 380), (60, 240)], 4, I, '#cfeccf')
        spots = [(230, 300), (410, 190), (640, 160), (760, 330), (520, 380), (300, 160), (180, 210), (700, 250), (420, 300), (810, 200)]
        shown = 1 if n == 58 else 2 if n == 59 else 10
        for j, (x, y) in enumerate(spots[:shown]):
            g = pop((T - (starts[58] if j == 0 else starts[59] if j == 1 else starts[60] + (j - 2) * .3)) / .35)
            if g > .02:
                with at(x, y, .62 * g): town(0, 0, 1)
                plus1(x + 40, y - 50, pop((T - (starts[58] if j == 0 else starts[59] if j == 1 else starts[60] + (j - 2) * .3) - .2) / .3))
        if n == 58: tag(230, 400, '우리 동네', 140, sea)
        if n == 59: tag(410, 280, '옆 동네', 120, sea)
        if n == 61:
            q = smooth(dtime(61) / .6)
            for x, y in spots:
                el(lerp(x, 480, q), lerp(y, 280, q), 7, 7, berry, 0)
            order(480, 270, 1.3 * q, 0, '큰 주문', True, Y)
    elif n == 62:
        page('#e7f1fb')
        fly = smooth(dtime(62) / 1.2)
        furnace(230, 320, .9, smooth((dtime(62) - 1.0) / .8))
        if fly < .98: order(lerp(760, 230, fly), 260 - 60 * bump(fly), 1.0 - .7 * fly, 10 * (1 - fly), '큰 주문 1건', True, Y)
        if dtime(62) > 1.6: conveyor(380, 930, 390, 8, 1, T * 90, .4)
        tag(640, 80, '공장에는 한 번에', 220, navy)
    elif n == 63:
        page('#ffe2bc')
        for j in range(29): line([(j * 39, 0), (j * 39 - 1, 380)], 1.2, '#f9d1ae')
        box(-10, 380, 980, 170, '#fac58c', 0, 0); line([(-10, 380), (970, 380)], 4)
        deop(420, 220, 1.25, 'joy', 'hold', -4)
        fill = smooth(dtime(63) / 1.6)
        cup(420, 290, .9, None, fill)
        with at(560, 150, 1, -40 + 20 * fill):
            box(-30, -60, 60, 110, '#bfe3f4', 16, 3); box(-12, -76, 24, 20, B, 5, 3)
        if fill > .1 and fill < .95:
            line([(545, 190), (450, 245)], 5, '#8fd3ec')
        label(780, 120, '물 한 잔', I, 36)
    elif n in (64, 65):
        page('#fff1d0')
        z = 1 - .6 * smooth(cut(64, 66))
        with at(480 - 480 * z, 300 - 300 * z, z):
            for i in range(60):
                x = 60 + (i % 12) * 78 + (i // 12 % 2) * 30; y = 90 + (i // 12) * 92
                with at(x, y + 4 * sin(T * 4 + i), .26):
                    face(0, 0, ['joy', 'ok', 'star'][i % 3], T + i * .3, i % 2 == 0)
                cup(x + 26, y + 30 + 4 * sin(T * 4 + i), .22)
        if n == 65:
            with at(480, 260, bounce(65)):
                box(-260, -50, 520, 100, berry, 26, 5); label(0, 0, '아주 큰 공동구매', W, 50)
    else:  # 66, 67, 68
        store()
        arms = deop(340, 250, 1.12, 'star' if n < 68 else 'joy', 'reach' if n == 66 else 'hold', -4)
        if n == 66:
            cup(560, 214, 1.0, 'ok')
        else:
            cup(340, 305, .8, 'joy')
        with at(480, 100 if n >= 67 else -200):
            box(-230, -44, 460, 88, navy, 18, 4)
            if n == 67:
                cnt = int(1 + 9999 * ((dtime(67) * .4) % 1))
                label(0, 0, f'오늘 이 컵 고른 사람 {cnt:,}명?', W, 30, 430)
            else:
                label(0, 0, '오늘 이 컵 고른 사람 ?명', W, 30, 430)
        if n == 68:
            wae(680, 250, 1.05, 'huh', 'think', -6, -10)
            if dtime(68) > 1.2: comic(850, 420, '몇 명일까?', 36, berry, 200)


def frame(idx, s=2):
    global T, N, u, t
    T = idx / 12; N = max(bisect.bisect_right(starts, T) - 1, 0); N = min(N, 68)
    k.T = T; k.S = s; k.M = (0, 0, s, 0); k.img = Image.new('RGB', (960 * s, 540 * s), P); k.d = ImageDraw.Draw(k.img)
    a, b, c = CUE[N]; u = sat((T - a) / (b - a)); t = max(0, T - a)
    (act1 if N < 13 else act2 if N < 33 else act3 if N < 47 else act4 if N < 56 else act5)(N)
    chapter([z for a_, z in CHAPTERS if N >= a_][-1])
    if 33 <= N <= 44 or 49 <= N <= 53: tag(890, 66 if N not in (45, 46) else 66, '가상 계산', 120, berry, W, 19)
    if a <= T < b:
        length = font(32 * s, False).getlength(c) / s; wid = min(900, length + 50)
        box(480 - wid / 2, 466, wid, 54, navy, 15, 0)
        label(480, 493, c, W, 30, wid - 30)
    if T > END - .7:
        k.img = Image.blend(k.img, Image.new('RGB', k.img.size, navy), smooth((T - END + .7) / .7))
    return k.img


def board(cues, f, cols=6):
    out = Image.new('RGB', (cols * 322, math.ceil(len(cues) / cols) * 183), navy)
    for l, n in enumerate(cues):
        a, b, c = CUE[n]
        z = frame(round((a + (b - a) * .6) * 12), 1).resize((320, 180), Image.Resampling.LANCZOS)
        out.paste(z, ((l % cols) * 322, (l // cols) * 183))
    out.save(f, quality=88)


CHAPTERS = [(0, '다이소에 없는 가격표'), (7, '100원만 올리면 안 될까?'), (20, '유리 공장의 불을 켜 두는 시간'),
            (32, '한 번에 100개와 1,000개를 만들 때'), (47, '절반만 팔린다면?'), (56, '나도 모르게 참여한 공동구매')]
PARTS = [(0, 13), (13, 33), (33, 47), (47, 56), (56, 69)]
def render(i, j, name):
    start = round(starts[i] * 12) if i else 0
    stop = round(starts[j] * 12) if j < 69 else D['frames']
    print(name, start, stop, flush=True); tic = time.time()
    with subprocess.Popen([os.getenv('FFMPEG', 'ffmpeg'), '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '12', '-i', '-',
                           '-vf', 'scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p,fps=24', '-threads', '1', '-c:v', 'libx264',
                           '-preset', 'veryfast', '-crf', '19', '-tune', 'animation', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', name + '.mp4'],
                          stdin=subprocess.PIPE) as p:
        for n in range(start, stop):
            p.stdin.write(frame(n).tobytes())
            if n % 240 == 0: print(name, n, round(time.time() - tic, 1), flush=True)
        p.stdin.close()
        assert p.wait() == 0


if __name__ == '__main__':
    if sys.argv[1] == 'board':
        board(list(range(69)), sys.argv[2] if len(sys.argv) > 2 else 'board4.jpg')
    elif sys.argv[1] == 'still':
        for z in sys.argv[2:]:
            frame(round(float(z) * 12)).resize((960, 540)).save(f'still_{z}.png')
    else:
        for z in sys.argv[2:]:
            i, j = PARTS[int(z)]
            render(i, j, 'part' + z)
