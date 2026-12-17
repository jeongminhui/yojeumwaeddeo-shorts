"""033 근본이즘 · 15fps 손그림 쇼츠. 026 공통 엔진(tools/handdrawn_v3)을 그대로 쓴다.

장면·포즈·소품·접촉음·엔딩은 이 편에서 새로 그린다. 기존 편 파일을 복제하지 않았다.
화면 구성: 동작은 y 150~690, 자막은 700~790, 화면 아래 이름표는 800~900.
"""
from pathlib import Path
import argparse
import sys
from math import sin, cos, pi

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/handdrawn_v3"))
import ink as k
from ink import at, oval, shape, ln, dot, txt, box, shine, hand, ease, bump, star
from sound import narration
from build import render

WOOD = "#c98a55"
WOOD_D = "#9c6438"
CREAM = "#fff3d2"
RED = "#d9502f"
YEL = "#ffd648"
TEAL = "#2f6f6b"
SLATE = "#3a4a55"
ROSE = "#e8826c"
OIL = "#e0a63c"
PALE = "#eadfc6"


def d1(t, period=1.7):
    """장면이 서 있지 않도록 계속 흔드는 기준값(0~1)."""
    return 0.5 - 0.5 * cos(2 * pi * t / period)


def grow(t, start, span=1.1):
    return ease(min(1, max(0, (t - start) / span)))


def packet(x, y, s=1, a=0, body=RED, band=YEL, mark=CREAM, label=None):
    with at(x, y, s, a):
        shape([-58, 58, -64, -26, -62, -70, -34, -84, 34, -84, 62, -70, 64, -26, 58, 58,
               28, 70, -28, 70], body, 5, k=0.4, r=1.1)
        shape([-63, -20, 0, -26, 63, -20, 62, 10, 0, 16, -62, 10], band, 3, k=0.22)
        oval(-2, -52, 24, 18, mark, 3.4)
        ln(-34, 40, -6, 34, 22, 40, w=3.6, col=mark)
        ln(-30, 54, 10, 49, w=3, col=mark)
        if label:
            txt(label, -2, 34, 17, mark, 0, 1, 0)


def arm(x, y, a=0, s=1, sleeve=TEAL, tail=None, w=32):
    if tail:
        ln(tail[0], tail[1], x, y, w=w, col=sleeve)
        oval(tail[0], tail[1], 18, 18, sleeve, 4)
    oval(x - 5 * cos(a * pi / 180), y - 5 * sin(a * pi / 180), 20, 18, sleeve, 4)
    hand(x, y, a, s)


def dust(t, x, y, n=4, col=CREAM):
    for i in range(n):
        u = (t * .7 + i / n) % 1
        dot(x + 34 * sin(i * 2.3 + u * 4), y - u * 60, 4 - 2.6 * u, col)


def shelf(t):
    """편의점 라면 매대. 손이 새 봉지를 지나 옛 봉지를 집는다."""
    k.bg("#f8e6c4")
    for i in range(5):
        ln(56 + i * 112, 92, 62 + i * 112, 150, w=3, col="#e7cfa4")
    shape([-24, 250, 564, 242, 564, 274, -24, 284], "#c8996a", 4, k=0.05)
    shape([-24, 524, 564, 516, 564, 548, -24, 558], "#c8996a", 4, k=0.05)
    for i in range(7):
        packet(34 + i * 79, 172, .5, -3 + i % 3, ["#e0553a", "#d8b23c", "#4f8f7a"][i % 3], CREAM, CREAM)
    for i in range(6):
        if abs(i - 3) < 2:
            continue
        packet(46 + i * 90, 446, .5, -4 + i % 2, ["#d8b23c", "#4f8f7a", "#e0553a"][i % 3], CREAM, CREAM)
    d = d1(t)
    near = grow(t, 0, 1.2)
    lift = grow(t, 1.2, 1.3)
    hx = 268 + 14 * d + 96 * (1 - near) - 36 * lift
    hy = 452 + 7 * d + 104 * (1 - near) - 88 * lift
    packet(hx - 4, hy + 26, 1.0, 6 - 12 * lift, "#f3d49b", "#b4462c", "#8b2418", "1963")
    arm(hx + 116, hy + 92, -24, 1, TEAL, (604, 930))
    with at(116, 630, 1, -6 + 5 * d):
        box(0, 0, 158, 96, 8, CREAM, 4)
        txt("1,538원", 0, -18, 31, RED, 0, 1, 0)
        txt("1.5배", 0, 28, 26, SLATE, 0, 1, 0)
    txt("삼양1963 · 프리미엄", 270, 846, 27, WOOD_D, 0, 1, 0)


def pot(t):
    """우지 혼합유에 면을 튀기는 공정. 집게가 면을 기름에 넣는다."""
    k.bg("#2f4a46")
    for i in range(6):
        ln(18 + i * 96, 118, 18 + i * 96, 196, w=3, col="#3d5c57")
    oval(268, 596, 204, 136, "#4a827b", 5)
    oval(268, 596, 180, 116, "#2b5c57", 4)
    oval(262, 592, 160, 98, OIL, 4)
    for i in range(11):
        u = (t * .85 + i * .17) % 1
        dot(140 + i * 25 + 14 * sin(i * 2.1 + t * 3), 660 - u * 150, 4 + 6 * (1 - u), "#ffe9a8")
    dip = grow(t, 0, .93)
    ny = 160 + 330 * dip + 12 * bump(min(1, max(0, (t - .93) / 1.4))) + 10 * d1(t, 2.1)
    with at(266 + 8 * sin(t * 2), ny, 1, -8 + 10 * d1(t, 2.1)):
        shape([-118, 24, -92, -44, -10, -62, 92, -38, 120, 22, 92, 58, -88, 58], "#f6dfa4", 4, k=0.5)
        for i in range(4):
            ln(-92 + i * 55, -12, -84 + i * 55, 38, w=4, col="#d8b273")
        for i in range(4):
            ln(-88 + i * 57, 6, -72 + i * 57, 50, w=4, col="#e6c88f")
    if dip > .55:
        for i in range(6):
            a = -0.7 + i * .28
            ln(266 + 118 * sin(a), 552, 266 + 150 * sin(a), 500 - 40 * dip, w=3.6, col="#ffdd8a")
        dust(t, 150, 560, 3, "#ffeebb")
    away = grow(t, .93, 1.2)
    arm(372 + 30 * away + 6 * sin(t * 2), ny + 6 - 200 * away, 148 + 26 * away, 1, ROSE, (600, 78), 30)
    txt("우지 혼합유에 튀긴 면", 270, 848, 27, "#d8f0e6", 0, 1, 0)


def stack(t):
    """한 달 700만 개. 봉지가 더미 위로 미끄러져 내려앉는다."""
    k.bg("#f4e8cb")
    for i in range(4):
        ln(70 + i * 130, 96, 78 + i * 130, 146, w=3, col="#e2cba0")
    box(268, 656, 300, 72, 10, "#d9b47d", 5)
    bob = 9 * sin(2 * pi * t / 1.35)
    for n, (x, y) in enumerate(((186, 560), (268, 560), (350, 560), (226, 474), (310, 474))):
        packet(x, y + bob * (0.6 + .2 * (n % 2)), .60, -2 + (x // 70) % 3 + bob * .12,
               "#f3d49b", "#b4462c", "#8b2418")
    slide = grow(t, 0, .87)
    settle = bump(min(1, max(0, (t - .87) / .9)))
    with at(272 + 26 * (1 - slide) + 5 * settle, 240 + 148 * slide - 9 * settle + 7 * d1(t, 1.6),
            .60, -24 + 21 * slide - 4 * settle):
        packet(0, 0, 1, 0, "#f3d49b", "#b4462c", "#8b2418", "1963")
    with at(430, 600, 1, -8):
        box(0, 0, 96, 50, 7, CREAM, 3.4)
        txt("한 달", 0, 0, 26, WOOD_D, 0, 1, 0)
    if slide > .55:
        pop = .62 + .38 * grow(t, .55, .9)
        bar = grow(t, .95, 2.7)
        shape([120, 219, 120 + 250 * bar, 215, 120 + 250 * bar, 233, 120, 239], RED, 0, k=0.06)
        txt("700만 개", 274, 176, 58 * pop, RED, -3, 1, 3, CREAM)
        shine(96 + 60 * (1 - pop), 158, 1.0, 10)
        shine(444 - 60 * (1 - pop), 190, .8, -14)
    txt("출시 30일 누적 판매", 270, 850, 25, SLATE, 0, 1, 0)


def queue(t):
    """성수동 팝업 앞 줄. 마지막 손이 예약 표를 끊는다."""
    k.bg("#ead8b9")
    shape([-30, 150, 570, 140, 566, 246, -26, 258], CREAM, 4, k=0.1)
    for i in range(6):
        shape([-6 + i * 92, 144, 46 + i * 92, 141, 50 + i * 92, 248, 2 + i * 92, 252], RED, 0, k=0.1)
    ln(-26, 258, 566, 250, w=4, col=k.INK)
    box(268, 336, 322, 92, 10, CREAM, 4)
    txt("사전예약 5분 마감", 268, 336, 32, RED, -2, 1, 0)
    ln(-20, 690, 560, 684, w=4, col="#c9ab7d")
    d = d1(t, 1.5)
    for i, x in enumerate((92, 200, 308)):
        k.buddy(x, 552 - 7 * sin(t * 2 + i), .44, -4 + 4 * d, t, "hope", cat=i == 0, p=.3)
    k.buddy(400, 548 + 6 * d, .46, 5, t, "hmm", cat=True, p=.32)
    tear = grow(t, 0, .87) + .45 * grow(t, .87, 1.1)
    with at(456 + 16 * tear, 540 - 26 * tear, 1, 10 - 34 * tear):
        shape([-42, -28, 42, -34, 46, 28, -38, 34], CREAM, 3.4, k=0.12)
        ln(-32, -8, 24, -12, w=3, col="#b9a98b")
        ln(-30, 8, 12, 4, w=3, col="#b9a98b")
    arm(486 + 26 * tear, 596 - 36 * tear, -44, .95, SLATE, (612, 930))
    txt("일주일 · 1만 명 방문", 270, 848, 26, SLATE, 0, 1, 0)


def radio(t):
    """LG A-501. 옛 다이얼을 돌리자 블루투스 표시가 켜진다."""
    k.bg("#ecd9b4")
    for i in range(4):
        ln(64 + i * 138, 128, 72 + i * 138, 186, w=3, col="#ddc59b")
    box(270, 470, 402, 300, 14, WOOD, 6)
    box(270, 470, 358, 256, 10, "#e6c089", 3)
    ln(206, 350, 206, 590, w=5, col="#8c5c30")
    for i in range(6):
        ln(240 + i * 36, 400, 240 + i * 36, 550, w=6, col="#8c5c30")
    oval(136, 452, 44, 44, "#f6e6c4", 4)
    turn = grow(t, 0, .87)
    a = -44 + 78 * turn
    ln(136, 452, 136 + 30 * sin(a * pi / 180), 452 - 30 * cos(a * pi / 180), w=7, col=RED)
    dot(136, 452, 5, k.INK)
    if turn > .3:
        dot(438, 372, 9, "#7ce0b0")
        txt("BT", 404, 371, 22, TEAL, 0, 1, 0)
        shine(456, 350, .8 + .16 * d1(t, 1.6), 0, "#fff6c8")
    reach = grow(t, 0, .87)
    back = grow(t, .87, 4.2)
    tap = 16 * sin(2 * pi * (t - .3) / .85) if t > .87 else 0
    arm(168 + 10 * d1(t, 1.8) - 76 * (1 - reach) - 40 * back + tap,
        512 + 120 * (1 - reach) + 150 * back - 14 * abs(tap) / 16,
        -58 + 10 * turn + 30 * (1 - reach) - 20 * back + 6 * tap / 16, .9, SLATE, (36, 936))
    if turn > .7:
        for i in range(4):
            u = (t * 1.15 + i * .25) % 1
            txt("♪", 318 + 40 * sin(i * 1.7 + u * 4), 360 - 190 * u, 34 + 8 * u, TEAL, 14 * u, 1, 0)
    txt("A-501 · 66년 만의 복각", 270, 850, 26, SLATE, 0, 1, 0)


def waves(t):
    """그릴에서 소리가 퍼진다. 손이 휴대폰을 올린다."""
    k.bg("#f1e2c2")
    box(250, 618, 340, 176, 12, WOOD, 6)
    box(250, 618, 296, 136, 9, "#e6c089", 3)
    for i in range(6):
        ln(130 + i * 40, 570, 130 + i * 40, 666, w=5, col="#8c5c30")
    put = grow(t, 0, .93)
    px = 250 + 6 * d1(t, 1.55)
    py = 452 - 18 * put
    with at(px, py, 1, -4 + 5 * d1(t, 1.55)):
        box(0, 0, 92, 158, 12, SLATE, 4)
        box(0, -6, 72, 118, 7, "#cfe6df", 2)
        txt("♪", 0, -8, 36, TEAL, 0, 1, 0)
    leave = grow(t, .93, 1.1)
    arm(px - 76 - 60 * leave, py + 8 - 120 * leave, 168 - 26 * leave, .8, ROSE, (16, 118), 26)
    if put > .45:
        for i in range(3):
            u = (t * .9 + i * .3) % 1
            sz = 1 + .55 * u
            with at(px + 72, py, sz, 0):
                ln(0, -26, 22, 0, 0, 26, w=4 - 1.6 * u, col=TEAL)
            with at(px + 102, py, sz, 0):
                ln(0, -34, 28, 0, 0, 34, w=3.6 - 1.4 * u, col="#5b9c92")
        for i in range(3):
            u = (t * .75 + i * .33) % 1
            star(px + 96 + 34 * u, 318 - 62 * u, .62 + .2 * u, 18 * u, YEL)
        for i in range(2):
            v = (t * .55 + i * .5) % 1
            txt("♪", px + 132 + 18 * sin(i * 2 + v * 4), 470 - 220 * v, 44, TEAL, 12 * v, 1, 0)
    txt("옛 겉모습 · 새 속", 270, 850, 27, SLATE, 0, 1, 0)


def copies(t):
    """복제된 봉지 더미 사이에서 진짜 한 장만 손에 쥔다."""
    k.bg("#dfe7df")
    for i in range(9):
        x = 104 + (i % 3) * 166
        y = 232 + (i // 3) * 186
        packet(x, y, .60, -14 + i * 4, PALE, "#e3d8bf", "#f7f0de")
    pick = grow(t, 0, 1.0) + .5 * grow(t, 1.0, 1.2)
    hx = 270 - 20 * pick + 10 * d1(t, 1.65)
    hy = 418 - 46 * pick + 6 * d1(t, 1.65)
    packet(hx, hy, .94, -4 - 14 * pick, "#f3d49b", "#b4462c", "#8b2418")
    arm(hx + 114, hy + 96, -26, .95, TEAL, (600, 930))
    if pick > .6:
        shine(hx - 58, hy - 54, .9, 12)
    txt("AI가 찍어낸 사본", 128, 822, 24, "#7d8f86", 0, 1, 0)
    txt("진짜는 하나", 402, 856, 24, RED, 0, 1, 0)


def drawer(t):
    """집. 창고 서랍에서 낡은 카세트를 꺼내 이어폰을 꽂는다."""
    k.bg("#cfc8da")
    for i in range(4):
        ln(64 + i * 136, 156, 72 + i * 136, 210, w=3, col="#bdb5c9")
    ln(-20, 646, 560, 640, w=4, col="#b3a9c2")
    box(232, 486, 296, 320, 12, WOOD_D, 6)
    box(232, 392, 250, 96, 8, WOOD, 3)
    box(232, 392, 108, 13, 6, "#e8cf9c", 2)
    box(232, 566, 236, 88, 6, "#6b4526", 4)
    out = grow(t, 0, 1.0)
    with at(232 + 96 * out, 578, 1, 0):
        box(0, 0, 232, 110, 8, "#b47a48", 4)
        box(0, -12, 190, 54, 5, "#8a5a31", 2)
        box(0, -34, 88, 12, 6, "#e8cf9c", 2)
    lift = grow(t, 1.0, .95)
    with at(220 + 7 * d1(t, 1.75), 600 - 112 * lift - 12 * bump(min(1, max(0, (t - 1.0) / 1.6)))
            + 6 * sin(2 * pi * t / 1.25), 1, -8 + 18 * lift + 5 * sin(2 * pi * t / 1.05)):
        box(0, 0, 116, 68, 9, "#3c4650", 4)
        box(0, -4, 84, 36, 4, "#dde3e2", 2)
        dot(-34, 24, 5.5, "#e6d27a")
        dot(-14, 24, 5.5, "#e6d27a")
        ln(38, 30, 90, 74, w=3.2, col=SLATE)
        ln(90, 74, 116, 44, w=3.2, col=SLATE)
    if lift > .25:
        dust(t, 300, 570, 4, "#f7f1e4")
    arm(368 + 12 * d1(t, 1.9), 654, -34, .9, TEAL, (600, 946))
    txt("묵혀 둔 그 물건", 270, 856, 27, SLATE, 0, 1, 0)


SCENES = [shelf, pot, stack, queue, radio, waves, copies, drawer]
STARTS = (0, 62, 159, 217, 283, 376, 469, 561)


def scene(t):
    j = next((i for i in range(len(SCENES) - 1) if t < STARTS[i + 1] / 15), len(SCENES) - 1)
    SCENES[j](t - STARTS[j] / 15)


def cover(_):
    k.bg("#fff2d0")
    ln(30, 120, 512, 120, w=8, col=RED)
    txt("1.5배 비싼 라면이", 270, 192, 60, k.INK, -2, 1, 2, CREAM)
    txt("왜 5분 만에 동났지?", 270, 286, 64, RED, 1, 1, 3, CREAM)
    with at(372, 606, 1.02, 8):
        box(0, 0, 292, 214, 12, WOOD, 6)
        oval(-92, -14, 50, 50, "#f6e6c4", 4)
        ln(-92, -14, -68, 12, w=7, col=RED)
        for i in range(6):
            ln(-8 + i * 30, -78, -8 + i * 30, 74, w=5, col="#8c5c30")
    packet(196, 636, 1.34, -12, "#f3d49b", "#b4462c", "#8b2418", "1963")
    txt("트렌드 코리아 2026 · 근본이즘", 270, 826, 35, TEAL, 0, 1, 0)
    shine(70, 452, 1.0, 12)
    star(492, 470, .8, -16)


def music(m):
    bass = (41, 45, 48, 43)
    motif = (65, 69, 72, 74, 72, 69, 67, 72, 76, 74, 72, 69, 67, 71, 74, 69)
    for j in range(56):
        t = .35 + j * .74
        if j % 4 == 0:
            m.pluck(t, bass[(j // 4) % 4], .95, .040, 0, 1)
        m.pluck(t, motif[j % len(motif)], .26, .048 if j < 40 else .030, (-1) ** j * .27, 0)
        if j % 4 in (1, 3):
            m.brush(t + .08, .034)
    m.bell(41.0, 69, .7, .040, 0)


BEATS = [
    (0, 18, 55, "매대 정면 부감", "손이 새 봉지를 지나 옛 봉지를 낚아 올린다"),
    (62, 76, 120, "솥 위 대각", "집게가 면 덩어리를 기름 속에 넣는다"),
    (159, 172, 205, "선반 측면", "봉지 한 장이 더미 위로 미끄러져 내려앉는다"),
    (217, 230, 270, "팝업 입구 사선", "마지막 손이 예약 표 한 장을 끊어 든다"),
    (283, 296, 340, "다이얼 밀착", "손이 옛 라디오 다이얼을 돌려 멈춘다"),
    (376, 390, 450, "그릴 위 정면", "휴대폰이 라디오 위에 놓이고 소리가 퍼진다"),
    (469, 484, 540, "복제 더미 전경", "사본 사이에서 진짜 봉지 한 장이 뽑힌다"),
    (561, 576, 610, "서랍 부감", "서랍이 열리고 손이 카세트를 꺼내 든다"),
]

CONTACTS = [
    (18, "봉지가 손에 잡히는 비닐 소리"),
    (76, "면이 기름에 닿는 튀는 소리"),
    (172, "봉지가 더미 위에 내려앉는 소리"),
    (230, "예약 표가 끊기는 종이 소리"),
    (296, "다이얼이 딸깍 돌아가는 소리"),
    (390, "휴대폰이 나무 위에 놓이는 소리"),
    (484, "사본 더미에서 봉지를 뽑는 소리"),
    (576, "서랍이 열리고 카세트를 드는 소리"),
]

CAPS = [
    (0, 32, "1.5배 비싼 라면이"), (32, 62, "왜 *5분 만에* 동났을까요?"),
    (62, 95, "삼양식품이 *1963년*"), (95, 130, "첫 라면의 우지 공법을"),
    (130, 159, "*36년 만에* 되살렸거든요"),
    (159, 190, "그 라면이 한 달 만에"), (190, 217, "*700만 개* 팔렸습니다"),
    (217, 250, "성수동 팝업엔"), (250, 283, "일주일 내내 사람이 몰렸고요"),
    (283, 316, "이 흐름은 레트로가 아니라"), (316, 350, "검증된 본질에"),
    (350, 376, "지금 기술을 얹은 겁니다"),
    (376, 410, "LG전자는 *66년 만에*"), (410, 440, "옛 라디오를"),
    (440, 469, "*블루투스*로 다시 만들었어요"),
    (469, 500, "AI가 뭐든 찍어낼수록"), (500, 530, "사람은 *진짜였던 증거*를"),
    (530, 561, "사는 셈이죠"),
    (561, 592, "오늘 집에 가면"), (592, 624, "묵혀 둔 그 물건부터 꺼내 보시겠어요?"),
]


def foley(f):
    f.sw(0.6, .16, .05, 900, 4200)
    f.crisp(1.2, .13, .2)
    f.crisp(1.34, .07, .16)
    f.dip(5.07)
    f.crunch(5.07, .8)
    f.crisp(5.4, .05, .2)
    f.sw(11.47, .13, .06)
    f.thud(11.6, .1)
    f.sw(15.33, .12, .035, 1500, 6200)
    f.tick(19.73, 940, .05, .16)
    f.clink(19.73, .55)
    f.thud(26.0, .09)
    f.sw(32.27, .15, .05, 700, 3900)
    f.sw(38.4, .2, .05, 300, 2400)
    f.thud(38.55, .12)
    f.brush(39.6, .05)
    for t in (2.4, 8.9, 13.1, 17.5, 23.6, 29.4, 34.2, 41.0):
        f.crisp(t, .04, .15)


def main():
    p = argparse.ArgumentParser()
    for name in ("wav", "fonts", "out", "story"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    n = 630
    voice = narration(a.wav, n, [])
    k.load_fonts(a.fonts)
    render(a.out, a.fonts, n, scene, CAPS, voice, music, foley, None, CONTACTS,
           beats=BEATS, sample=False, story=a.story)
    k.frame(0, cover, "").save(a.out / "cover.png")


if __name__ == "__main__":
    main()
