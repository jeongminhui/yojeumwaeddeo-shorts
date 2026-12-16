"""023 도입 연기 연습. 7초짜리 검수 전용 파일."""

import argparse
from math import sin, cos, pi
from pathlib import Path
import ink as k
from ink import at, oval, shape, ln, dot, txt, box, shine, hand, ease, bump, spring, W, PAPER, INK
from sound import narration
from build import render

CAFE = "#6b361e"
GOLD = "#ffca54"
TEAL = "#197569"
ICE = "#fff6cf"


def cube(x, y, a, s):
    with at(x, y, s, a):
        shape([-32, -30, 20, -34, 33, -18, 29, 24, 18, 33, -29, 27, -35, 0], ICE, 2.7, "#ba7a42", 0.42)
        shape([-30, 12, 11, 16, 30, -15, 26, 21, 12, 28, -27, 24], "#eec589", 0)
        ln(-25, 0, -23, -19, -6, -25, w=6, col=W)
        dot(12, -16, 4, W)


def cup(x, y, s, a, t, straw=False, fill=1.0):
    with at(x, y, s, a):
        shape([-110, -74, -88, 120, -74, 142, 0, 152, 75, 142, 89, 121, 110, -74], W, 4.9, k=0.29)
        shape([-102, -68, -81, 119, -61, 136, 18, 145, 79, 127, 101, -68], "#ffe5a6", 0, k=0.23)
        for j, col in enumerate(["#f6b660", "#d58437", "#a35225"] if fill > 0.03 else []):
            with at(0, -52 - 10 * j, 1, 0, fill * (1 - 0.2 * j)):
                shape(
                    [
                        -100,
                        0,
                        -90,
                        80 - j * 7,
                        -67,
                        30,
                        -28,
                        46 + 32 * sin(t * 5 + j),
                        6,
                        113 - j * 13,
                        33,
                        38,
                        63,
                        52 + 20 * cos(7 * t),
                        96,
                        23,
                        98,
                        -8,
                    ],
                    col,
                    0,
                    k=0.59,
                )
        oval(0, -72, 112, 36, W, 4.8)
        oval(0, -72, 103, 29, "#ffedb4", 2.4)
        if fill > 0.03:
            oval(0, -72, 103 * fill, 29 * fill, CAFE, 0)
        for j in range(3):
            cube(-61 + 60 * j, -76 + 9 * sin(j * 5 + 6 * t), -20 + 14 * j + 7 * sin(t * 6), 0.55)
        ln(-82, -21, -78, 21, -72, 39, col=W, w=9)
        ln(83, 6, 77, 71, col=W, w=5)
        for u, v in [(-61, 84), (54, 47), (62, 72), (-68, 62), (42, 110)]:
            oval(u, v, 4, 6, "#fff9e6", 1.4, "#a76b36")
        if straw:
            ln(20, -63, 32, -188, 51, -230, w=22)
            ln(20, -63, 32, -188, 51, -230, w=15, col="#ff7054")
            for j in range(4):
                ln(20 + 3 * j, -83 - 28 * j, 24 + 3 * j, -92 - 28 * j, w=12, col=W)
        ln(-96, -58, -42, -40, 35, -39, 96, -58, w=3.4)


def whirl(t):
    k.bg("#ffe791")
    with at(246, 451, 1 + 0.11 * ease(t / 0.7), -6):
        oval(-3, 21, 194, 190, "#e8a357", 0)
        oval(0, 0, 189, 190, W, 6)
        oval(0, 0, 172, 172, "#fbe8ad", 3.5)
        for j in range(3):
            pts = []
            for i in range(20):
                r = 6 + i * 7.6
                a = 0.3 * i + 2 * pi * j / 3 + 3 * t
                pts.extend((r * cos(a), r * sin(a)))
            ln(*pts, w=(31, 18, 9)[j], col=(CAFE, "#ba682e", "#fff4c2")[j])
        for j in range(5):
            a = 1.257 * j + 0.82 * t
            r = 116 + 6 * sin(7 * t + j)
            cube(r * cos(a), r * sin(a), 38 * j + 60 * t, 0.76 + 0.11 * sin(t * 8 + j))
        with at(25 * sin(6 * t), 8 * cos(7 * t), 1, -20 + 25 * ease(t / 0.75)):
            shape([-11, 4, -2, -43, 42, -190, 138, -578, 213, -600, 64, -187, 20, -17], CAFE, 3, k=0.23)
            ln(2, -34, 47, -183, 164, -554, w=6, col="#d99052")
        for j in range(7):
            a = j * 2.4 + 2 * t
            dot(43 * cos(a), 43 * sin(a), 2 + j % 4, "#fff2c8")
    for j in range(3):
        a = (t * 2.65 + j * 0.33) % 1
        oval(247 + (-1) ** j * (13 + 65 * a), 430 - 95 * bump(a), 4 + 4 * bump(a), 9, CAFE, 2, a=27 * j)
    shine(407, 253, 0.87 + 0.18 * sin(t * 12), 5)
    k.lines(67, 331, -89, 0.9)


def table(y):
    shape([-6, y + 7, 545, y, 560, 999, -14, 999], "#efbf86", 4, k=0)
    for x, z in [(46, 30), (295, 54), (186, 14), (421, 31), (104, 99)]:
        ln(x, y + z, x + 60, y + z - 4, w=2, col="#be865f")


def taste(t):
    u = t - 0.8
    draw = ease((u - 0.1) / 0.44)
    swallow = bump((u - 0.5) / 0.36)
    wonder = spring((u - 0.8) / 0.39)
    k.bg(PAPER)
    k.torso(232, 348, 1.08)
    with at(
        231 - 17 * draw, 344 + 16 * draw - 17 * wonder, 1.12 + 0.064 * swallow, 5 - 3 * draw - 9 * wonder
    ):
        k.closeup(
            t,
            puff=0.86 * swallow,
            chew=0.25 * swallow,
            open_=0.12 if 0.41 < u < 0.76 else 0.26 * bump((u - 1.66) / 0.39),
            eyes="squeeze"
            if 0.46 < u < 0.74
            else "blink"
            if 0.74 < u < 0.86
            else "stars"
            if 0.86 < u < 1.36
            else "look",
            smile=1 if 0.86 < u < 1.35 else 0,
            look=(10, -13) if u > 0.88 else (6, 8),
        )
    table(646)
    x = 321 - 143 * draw + 161 * wonder
    y = 546 + 33 * draw + 4 * wonder
    cup(x, y, 0.75, 10 * (1 - draw) - 3 * wonder, t, True)
    hand(x - 73, y + 21, 24, 0.85)
    hand(x + 69, y + 19, -19, 0.85)
    if 0.48 < u < 0.75:
        k.lines(425, 328, 24, 0.85)
    if u > 1.39:
        txt("…?", 385, 180, 90 * max(0.1, wonder), INK, 12)
    if 1.65 < u:
        k.lines(67, 277, -81, 0.76)


def reveal(t):
    u = t - 43 / 15
    k.bg("#bfe7d9")
    # 영수증이 내려오자 덥석이 먼저 우유를 내민다.
    for i in range(9):
        box(30 + 60 * i, 31, 60, 122 + 10 * sin(i), 13, [TEAL, PAPER, "#ffaa59", W][i % 4])
    box(268, 152, 234, 70, 14, PAPER)
    txt("편의점", 268, 151, 43, TEAL, 0, 1)
    v = spring(u / 0.46)
    grab = spring((u - 1.02) / 0.42)
    surprise = bump((u - 1.33) / 0.54)
    k.buddy(
        131 - 18 * surprise,
        457 - 27 * surprise,
        0.72,
        -4 - 8 * v + 17 * grab,
        t,
        "hmm" if u < 0.38 else "wow" if u > 1.38 else "hope",
    )
    k.buddy(
        412,
        446 - 22 * bump((u - 0.38) / 0.5) + 25 * bump((u - 0.9) / 0.38),
        0.7,
        10 - 15 * ease((u - 0.4) / 0.3),
        t,
        "chomp" if 0.95 < u < 1.25 else "wow" if u > 0.6 else "yum",
        True,
    )
    table(610)
    with at(274 - 33 * grab, -205 + 566 * v - 63 * grab, 0.84 - 0.10 * grab, -14 + 19 * v - 17 * grab):
        shape(
            [
                -97,
                -145,
                100,
                -144,
                98,
                155,
                72,
                142,
                44,
                155,
                12,
                144,
                -13,
                154,
                -49,
                144,
                -72,
                155,
                -98,
                144,
            ],
            W,
            4,
            k=0.04,
        )
        txt("영수증", 0, -85, 42)
        ln(-70, -46, 72, -45, w=2)
        txt("우유", 0, -8, 36)
        txt("+ 커피", 0, 40, 39, CAFE)
        ln(-66, 79, 65, 79, w=2)
        for j in range(17):
            ln(-56 + 7 * j, 94, -56 + 7 * j, 117, w=1 + j % 4)
        hand(-90, 47, -35, 0.85)
        if u < 1.03:
            hand(85, 26 + 78 * ease((u - 0.92) / 0.16), 18, 0.85)
    if 0.6 < u < 1.1:
        shine(444, 258, bump((u - 0.6) / 0.5), 4)
    if u > 1.02:
        x = 660 - 337 * grab
        y = 540 - 35 * bump((u - 1.02) / 0.43)
        cup(x, y, 0.51, 15 * (1 - grab), t, fill=0)
        hand(x + 49, y + 9, 14, 0.64)
        if u > 1.39:
            k.lines(178, 534, 160, 0.75)


def pour(t):
    u = t - 73 / 15
    k.bg("#ffe8bb")
    table(657)
    k.buddy(420, 442, 0.63, 10 - 16 * ease(u / 0.44), t, "chomp" if u < 0.45 else "wow", True)
    m = ease((u - 0.08) / 0.52)
    with at(142, 268, 1, 10 + 53 * m):
        shape([-80, -118, 76, -116, 80, 100, -76, 96], "#fff1c6", 4, k=0.08)
        shape([-80, -116, 75, -116, 79, -52, -80, -52], CAFE, 3, k=0.06)
        txt("커피", 0, 6, 45, CAFE, 0, 1)
        oval(0, 57, 23, 14, CAFE, 3, a=-32)
        ln(4, 42, -5, 57, 2, 71, col="#ffd690", w=3)
        hand(-71, 17, -34, 0.8)
    p = ease((u - 0.28) / 0.54)
    if 0.28 < u < 1.17:
        angle = (10 + 53 * m) * pi / 180
        x = 142 + 75 * cos(angle) + 111 * sin(angle)
        y = 268 + 75 * sin(angle) - 111 * cos(angle)
        ln(x, y, x - 13, y + 23 + 91 * p, 214, y + 59 + (405 - y) * p, w=21, col=CAFE)
        ln(x + 3, y + 3, x - 5, y + 28 + 102 * p, w=4, col="#dc974b")
    cup(206, 528, 1.05, 0, t, fill=ease((u - 0.62) / 0.43))
    hand(326, 547, 18, 0.9)
    if u > 0.69:
        for j in range(3):
            a = (u - 0.69 - j * 0.09) * 3
            if 0 < a < 1:
                oval(207 + 42 * (j - 1) * a, 446 - 73 * bump(a), 6, 10, CAFE, 2)
    txt("직접!", 389, 186 + 9 * sin(t * 10), 62, k.RED, -9, border=8)


def cheers(t):
    u = t - 92 / 15
    k.burst(t)
    k.buddy(140, 393 - 32 * bump(u / 0.61), 0.76, -9, t, "wow" if u < 0.35 else "yum")
    k.buddy(404, 372 - 31 * bump((u - 0.11) / 0.59), 0.71, 8, t, "yum" if u < 0.09 else "wow", True)
    table(656)
    for j in (-1, 1):
        b = ease(u / 0.23 if j > 0 else (u - 0.09) / 0.19) - 0.48 * spring((u - 0.29) / 0.35)
        x = 270 + j * (139 - 74 * b)
        y = 558 - 43 * bump(u / 0.63)
        cup(x, y, 0.61, j * (6 - 15 * b), t)
        hand(x + j * 53, y + 8, 20 * j, 0.72)
        if j == 1 and u < 0.2:
            k.lines(x + 48, y - 70, 9, 0.76)
    if u > 0.25:
        txt("짠!", 268, 153, 68, k.RED, -9, border=14)
        shine(270, 453, 1.2 * bump((u - 0.24) / 0.48), 0)


def scene(t):
    i = round(t * 15)
    (whirl if i < 12 else taste if i < 43 else reveal if i < 73 else pour if i < 92 else cheers)(t)


def music(m):
    for i, n in enumerate([62, 69, 73, 66, 64, 71, 74, 68, 67, 74, 78, 71, 69, 73, 76, 81]):
        a = i * 0.433
        if i in (6, 14):
            continue
        m.pluck(a, n, 0.49, 0.076, (-1) ** i * 0.14, 1)
        m.pluck(a + 0.207, n + 7, 0.22, 0.036, 0, 2)
        if i % 2 == 0:
            m.thud(a, 0.07)
        else:
            m.brush(a, 0.018)
    m.bell(6.53, 86, 0.45, 0.066, 0.18)


def foley(f):
    f.water(0.02, 0.69, 0.084)
    f.clink(0.09, 0.88)
    f.clink(0.37, 0.65)
    f.sw(0.66, 0.19, 0.038)
    f.slide(1.23, 340, 707, 0.135, 0.063)
    f.water(1.29, 0.28, 0.056)
    f.dip(1.54)
    f.tick(1.84, 802, 0.05)
    f.sw(2.87, 0.26, 0.039)
    f.crisp(3.17, 0.038, 0.117)
    f.ping(3.52, 0.64)
    f.sw(3.9, 0.24, 0.03)
    f.thud(4.26, 0.10)
    f.clink(4.28, 0.68)
    f.sw(4.77, 0.18, 0.033, 260, 1700)
    f.crisp(4.92, 0.031, 0.25)
    f.water(5.19, 0.77, 0.113)
    f.clink(5.62, 0.63)
    f.clink(6.4, 1.22)
    f.jingle(6.54, 1058, 0.066, 0.09)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for s in ("wav", "fonts", "out"):
        p.add_argument(s, type=Path)
    a = p.parse_args()
    voice = narration(
        a.wav,
        105,
        [(2.49, 5), (5.76, 5)],
        until=5.81,
        pitch=[
            (0, 0.25),
            (0.6, 0.84),
            (1.1, 0.24),
            (2.23, 1),
            (2.49, 0.5),
            (3, 0.38),
            (4.31, 0.8),
            (5, 0.38),
            (5.76, -0.14),
        ],
        emphasis=[
            (0, -0.6),
            (0.67, 0.4),
            (1.1, -0.4),
            (2.39, 0.5),
            (3, -0.3),
            (4.7, 0.55),
            (5.77, -0.5),
        ],
    )
    voice *= 1.045
    render(
        a.out,
        a.fonts,
        105,
        scene,
        [
            (0, 17, "이 *바나나 라떼,*"),
            (17, 38, "어느 카페에서 파는지 아세요?"),
            (43, 69, "사실 한국 *편의점*에서"),
            (69, 91, "손님이 *직접* 만들어요."),
        ],
        voice,
        music,
        foley,
        [(38, "왜콩", "의심"), (92, "덥석", "만족")],
        [(2, "얼음"), (23, "꿀꺽"), (48, "종이"), (64, "우유"), (84, "컵"), (96, "건배")],
        beats=[
            (0, 2, 8, "부감", "커피가 떨어지자 얼음이 소용돌이를 탄다"),
            (12, 23, 30, "얼굴 밀착", "빨대를 당겨 삼키고 눈에 별이 뜬다"),
            (43, 48, 64, "계산대 두 명", "영수증을 읽기도 전에 덥석이 우유를 내민다"),
            (73, 84, 89, "손과 컵", "팩을 기울이면 노란 우유에 갈색 층이 퍼진다"),
            (92, 96, 102, "건배 두 명", "덥석이 한발 앞서 나가 두 잔이 부딪히고 물러난다"),
        ],
        sample=True,
    )
