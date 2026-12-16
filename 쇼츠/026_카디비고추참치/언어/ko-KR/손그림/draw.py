"""026편의 동작과 자막을 한 장씩 그린다."""

import argparse
import math
import random
from contextlib import contextmanager
from math import cos, pi, sin
from pathlib import Path

import skia as sk
from PIL import Image
from timing import animtime, caption_at, is_phone

INK = "#271f1d"
RED = "#f44726"
PAPER = "#fff7e4"
W = "#fffefa"
Y = "#ffd648"
DARK = "#253632"


def setc(cl):
    return 0xFF000000 + int(cl[1:], 16)


def sat(v):
    return min(1, max(0, v))


def ease(v):
    v = sat(v)
    return v * v * (3 - 2 * v)


def bump(v):
    return sin(pi * sat(v))


def spring(v):
    v = sat(v)
    return 1 - (1 - v) ** 3 * cos(v * 6)


def blend(a, b, t):
    return a + (b - a) * t


@contextmanager
def at(x=0, y=0, s=1, a=0, sy=None):
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.scale(s, sy if sy is not None else s)
    yield
    c.restore()


def paint(col, w=None):
    p = sk.Paint(Color=setc(col), AntiAlias=True)
    if w:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    return p


def draw(path, col=None, w=4, ink=INK, rough=1.0, closed=False):
    if col:
        c.drawPath(path, paint(col))
    if not w:
        return
    pm = sk.PathMeasure(path, False)
    L = pm.getLength()
    if L < 0.001:
        return
    # hand traced nib
    offset = R.random() * 2 * pi
    n = max(4, round(L / 6))
    line = sk.Path()
    for i in range(n + 1):
        t = i / n
        x, y = pm.getPosTan(t * L)[0]
        l = t * L
        u = sin(pi * t) ** 0.45
        x += (
            rough
            * u
            * (sin(l * 0.154 + offset) * 0.61 + 0.69 * sin(l * 0.051 + offset) + R.uniform(-0.42, 0.42))
        )
        y += (
            rough * u * (cos(l * 0.12 + offset) * 0.63 + 0.76 * cos(l * 0.04 + offset) + R.uniform(-0.5, 0.5))
        )
        if i == 0:
            line.moveTo(x, y)
        else:
            line.lineTo(x, y)
    if closed:
        line.close()
    c.drawPath(line, paint(ink, w * R.uniform(0.91, 1.08)))


def pts(A):
    return list(zip(A[::2], A[1::2]))


def shape(A, col=None, w=4, ink=INK, k=0.9, close=True, r=1):
    A = pts(A)
    p = sk.Path()
    p.moveTo(*A[0])
    n = len(A)
    for i in range(n if close else n - 1):
        b = A[i]
        d = A[(i + 1) % n]
        a = A[i - 1] if close or i > 0 else b
        e = A[(i + 2) % n] if close or i + 2 < n else d
        if k == 0:
            p.lineTo(*d)
        else:
            p.cubicTo(
                b[0] + (d[0] - a[0]) * k / 6,
                b[1] + (d[1] - a[1]) * k / 6,
                d[0] - (e[0] - b[0]) * k / 6,
                d[1] - (e[1] - b[1]) * k / 6,
                *d,
            )
    if close:
        p.close()
    draw(p, col, w, ink, r, close)


def ln(*A, w=4, col=INK, k=0.8, r=1):
    shape(A, None, w, col, k, False, r)


def oval(x, y, rx, ry, col=W, w=4, ink=INK, r=1, a=0):
    with at(x, y, 1, a):
        p = sk.Path()
        p.addOval(sk.Rect.MakeLTRB(-rx, -ry, rx, ry))
        draw(p, col, w, ink, r, True)


def dot(x, y, rad, cl=INK):
    oval(x, y, rad, rad, cl, 0)


def shine(x, y, s, a=0, cl=Y, ww=2.7):
    with at(x, y, s, a):
        shape([0, -26, 6, -7, 19, 0, 6, 6, -1, 28, -6, 7, -19, 1, -6, -6], cl, ww, INK, 0.38, r=0.4)


def star(x, y, s, a=0, cl=Y):
    with at(x, y, s, a):
        shape(
            [0, -23, 7, -7, 23, -6, 11, 6, 17, 21, 1, 13, -14, 22, -11, 5, -23, -5, -6, -7],
            cl,
            2.7,
            INK,
            0.24,
            r=0.38,
        )


def bg(cl):
    c.clear(setc(cl))


def lines(x, y, ang, s=1, cl=INK):
    with at(x, y, s, ang):
        ln(0, -14, 15, -33, w=4, col=cl)
        ln(7, -3, 36, -12, w=5, col=cl)
        ln(9, 8, 29, 14, w=3.5, col=cl)


def title(txt, x, y, size, angle=0, col=INK):
    letters = {
        "고": [[14, 16, 80, 12, 72, 60], [44, 46, 44, 79], [4, 84, 90, 77]],
        "추": [
            [34, 6, 63, 3],
            [14, 22, 77, 19],
            [48, 22, 38, 38, 11, 51],
            [46, 29, 75, 48],
            [3, 64, 88, 59],
            [46, 64, 45, 95],
        ],
        "참": [
            [20, 7, 40, 4],
            [5, 22, 52, 18],
            [31, 19, 23, 36, 3, 53],
            [28, 30, 53, 48],
            [68, 6, 66, 55],
            [71, 29, 90, 27],
            [21, 66, 23, 94, 70, 91, 70, 63, 20, 67],
        ],
        "치": [[21, 10, 42, 6], [6, 29, 57, 24], [37, 27, 28, 51, 4, 79], [33, 44, 61, 70], [77, 7, 74, 93]],
        "한": [
            [17, 7, 40, 4],
            [3, 21, 56, 19],
            [30, 32, 14, 38, 14, 52, 28, 57, 43, 51, 44, 38, 29, 32],
            [67, 7, 66, 65],
            [68, 33, 89, 31],
            [21, 70, 22, 92, 73, 90],
        ],
        "캔": [
            [4, 15, 38, 12, 28, 40, 6, 55],
            [5, 34, 32, 30],
            [54, 8, 53, 58],
            [55, 32, 74, 30],
            [78, 3, 78, 63],
            [22, 71, 22, 91, 80, 89],
        ],
        "더": [[48, 19, 9, 22, 10, 74, 48, 69], [47, 44, 77, 41], [77, 5, 74, 95]],
        "입": [
            [27, 9, 9, 18, 12, 37, 28, 42, 44, 33, 42, 16, 27, 9],
            [69, 3, 68, 46],
            [20, 56, 20, 93, 70, 90, 69, 53],
            [22, 73, 68, 70],
        ],
        "만": [
            [8, 12, 9, 51, 47, 47, 46, 10, 8, 13],
            [67, 5, 65, 60],
            [68, 30, 89, 27],
            [19, 67, 20, 93, 74, 90],
        ],
        ".": [[10, 84, 12, 85]],
    }

    def adv(t):
        return 39 if t == " " else 31 if t == "." else 99

    with at(x, y, size / 100, angle):
        pos = -sum(adv(i) for i in txt) / 2
        for j, i in enumerate(txt):
            with at(pos + 2, (-47, -49, -43, -50, -48, -48)[j % 6], 1, (-4, 3, 2, -3, 4, 2)[j % 6]):
                for l in letters.get(i, []):
                    ln(*l, w=(18 if i == "." else 10.6), col=col, k=(0.94 if len(l) > 10 else 0.24), r=0.85)
            pos += adv(i)


def tuna(x, y, s=1, seed=5):
    rng = random.Random(seed)
    with at(x, y, s):
        shape(
            [
                -78,
                10,
                -69,
                -5,
                -54,
                -10,
                -42,
                -24,
                -21,
                -22,
                -4,
                -32,
                14,
                -26,
                24,
                -29,
                43,
                -16,
                60,
                -14,
                65,
                -6,
                79,
                4,
                76,
                17,
                42,
                26,
                12,
                29,
                -23,
                28,
                -62,
                24,
            ],
            RED,
            3.3,
            INK,
            0.76,
        )
        for i in range(22):
            a = rng.uniform(-56, 57)
            b = rng.uniform(-15, 19) + abs(a) * 0.10
            with at(a, b, rng.uniform(0.55, 1.06), rng.uniform(-38, 34)):
                if i % 5 == 0:
                    shape([-7, -7, 6, -6, 7, 6, -7, 7], "#ffc74b", 1.8, "#af3a16", 0.3)
                elif i % 5 == 1:
                    oval(0, 0, 4, 5, "#66782e", 1.4, "#834322", r=0.3)
                else:
                    shape(
                        [-15, 1, -9, -6, 2, -8, 14, -4, 13, 2, 0, 8, -11, 6],
                        "#ff8654" if i % 3 else "#fc642e",
                        1.5,
                        "#a4311a",
                        0.3,
                        r=0.35,
                    )
                    ln(-7, 2, 4, -2, w=1.5, col="#b73d22", r=0.25)
        for a, b in [(-59, -1), (-35, -16), (10, -19), (24, 8), (63, 2)]:
            ln(a, b, a + 6, b - 2, w=3.4, col="#fff5b2")


def can(x, y, s=1, ang=0, opened=False):
    with at(x, y, s, ang):
        shape(
            [-144, -72, 145, -72, 143, 55, 134, 75, 89, 93, 11, 105, -77, 99, -130, 84, -145, 65],
            "#bcbeb6",
            4.6,
            k=0.36,
        )
        shape(
            [-144, -58, 0, -22, 144, -58, 142, 62, 109, 78, 25, 92, -72, 88, -120, 79, -144, 65],
            "#ef3923",
            3.4,
            k=0.42,
        )
        shape(
            [-142, -24, -59, -16, 40, -14, 144, -29, 143, 39, 111, 57, 50, 65, -43, 65, -110, 55, -144, 47],
            Y,
            0,
            k=0.31,
        )
        title("고추참치", 2, 25, 63, -1)
        oval(0, -70, 145, 45, "#dbded8", 4.4)
        oval(0, -70, 132, 36, "#8f8e7e" if not opened else "#8d2415", 2.7)
        if opened:
            oval(0, -67, 129, 32, "#f95028", 0)
            tuna(0, -68, 1.43, 9)
        else:
            oval(0, -70, 117, 29, "#e8e7df", 2.3)
            oval(0, -70, 93, 22, None, 1.8, "#77756b")
            oval(39, -71, 44, 15, "#b8bdb5", 3)
            oval(48, -71, 23, 8, "#fbfcf0", 2)
            dot(9, -71, 4)
        ln(-130, 66, -114, 74, -80, 81, w=3, col="#ffb345")
        ln(58, 95, 88, 91, 110, 85, w=3, col=W)


def spoon(x, y, ang=0, s=1, full=True):
    with at(x, y, s, ang):
        shape([63, -7, 289, -19, 326, -16, 330, -3, 323, 4, 80, 11], "#c1d1d1", 4.1, k=0.28)
        ln(137, -2, 252, -9, w=3, col="#fffdf5")
        shape([-93, 2, -66, -21, -18, -28, 44, -21, 93, -3, 70, 17, 21, 32, -48, 28, -82, 17], "#b1c3ca", 4.3)
        ln(-71, 14, -42, 22, -11, 24, w=4, col="#f9ffff")
        if full:
            tuna(-3, -21, 1.1)


def rice(x, y, s=1):
    with at(x, y, s):
        shape(
            [
                -122,
                20,
                -133,
                3,
                -121,
                -13,
                -119,
                -27,
                -103,
                -34,
                -95,
                -46,
                -77,
                -48,
                -70,
                -61,
                -48,
                -61,
                -35,
                -68,
                -14,
                -66,
                0,
                -75,
                23,
                -70,
                40,
                -71,
                56,
                -62,
                75,
                -61,
                85,
                -49,
                106,
                -43,
                109,
                -31,
                123,
                -22,
                124,
                -9,
                136,
                5,
                129,
                23,
                106,
                41,
                54,
                57,
                -22,
                59,
                -69,
                55,
                -108,
                43,
            ],
            W,
            3.3,
        )
        rng = random.Random(7)
        for i in range(40):
            u = rng.uniform(-112, 110)
            v = rng.uniform(-37, 36) * (1 - abs(u) / 210) + 6
            with at(u, v, 1, rng.uniform(0, 360)):
                ln(-5, 2, 1, -2, 6, 0, col=("#e6d8b9" if i % 4 else "#9f8c68"), w=2.4, r=0.5)


def sea(f=0):
    # fold the two corners towards the centre
    a = 203 - 109 * f
    b = -57 - 41 * f
    z = 89 - 27 * f
    A = [
        -a,
        b,
        -a + 18,
        b + 1,
        -80,
        -91,
        9,
        -104,
        72,
        -94,
        a - 18,
        b - 4,
        a,
        b,
        157 - 34 * f,
        16,
        137 - 34 * f,
        68,
        82 - 23 * f,
        z - 2,
        33,
        z + 5,
        -11,
        z,
        -63,
        z + 6,
        -118 + 27 * f,
        z - 8,
        -162 + 36 * f,
        34,
    ]
    shape(A, DARK, 4.5, k=0.21)
    for i in range(48):
        rnd = random.Random(i + 77)
        u = rnd.uniform(-0.97, 0.97)
        v = rnd.uniform(-67, 64)
        x = u * blend(a - 26, 102 - 10 * f, (v + 67) / 131)
        ln(x, v, x + 3, v + 4, x + 12, v + 2, w=2.8, col=("#4a6450" if i % 3 else "#192423"))
    rice(0, -3, 0.98 - 0.24 * f)


def seaFront(f):
    if f < 0.02:
        return
    for j in [-1, 1]:
        with at(0, 0, j, 0, 1):
            a = 203 - 109 * f
            b = -57 - 41 * f
            z = 89 - 27 * f
            shape(
                [
                    a,
                    b,
                    164 - 37 * f,
                    -24 - 32 * f,
                    100 - 55 * f,
                    54 - 83 * f,
                    48 - 49 * f,
                    z - 20 - 53 * f,
                    -7,
                    z - 2 - 32 * f,
                    8,
                    z + 3,
                    48,
                    z + 1,
                    91 - 8 * f,
                    z - 1,
                    139 - 36 * f,
                    61,
                    161 - 30 * f,
                    14,
                ],
                "#334937",
                3.6,
                k=0.25,
            )
            for x, y in [(76, 38), (33, 48), (86, 8), (61, 21), (58, 49)]:
                ln(x, y, x + 6, y + 2, x + 13, y - 1, col="#637853", w=3.4)


def first(t):
    bg("#ffe698")
    a = cl = t / 0.866
    with at(270, 489, 1 + 0.1 * a, -8):
        oval(-3, 182, 172, 32, "#f4b453", 0)
        can(0, 39 + 9 * bump(a * 2), 1.39, 0, True)
        b = ease((t - 0.055) / 0.49)
        z = ease((t - 0.66) / 0.21)
        xx = -16 + 42 * b + 126 * z
        yy = -59 - 142 * b - 184 * z - 8 * bump(a * 2.2)
        if t > 0.11 and t < 0.29:
            shape([-47, -54, -15, yy - 12, 15, yy - 4, 27, -63, 0, -51], RED, 0)
            for j in range(3):
                oval(-38 + 46 * j, -73 - (yy * -1 - 72) * 0.35, 5, 12, RED, 0)
        spoon(xx, yy, -14 + 8 * b - 7 * z, 1.24, True)
        for j in range(3):
            u = sat((t - 0.28 - 0.10 * j) / 0.25)
            if u > 0 and u < 1:
                oval(xx - 64 + j * 46, yy + 30 + 105 * u * u, 6, 9, RED, 1.8, "#a62115")
        lines(-194, -126 - 66 * b, 187, 0.92)
        lines(199, -79 - 39 * b, -9, 0.81)
        shine(-156, -250, 1.2 + 0.29 * sin(t * 10), 7, "#fffdf1")
        shine(146, 153, 0.83 + 0.26 * sin(t * 15), 12, "#fffdf1")
        shine(-191, 120, 0.71 + 0.2 * sin(t * 13), -6, W)


def second(t):
    bg(PAPER)
    a = ease((t - 0.86) / 0.26)
    d = ease((t - 1.16) / 0.26)
    with at(270, 533 + 18 * bump((t - 1.10) / 0.18), 1.18, -6):
        shape(
            [
                -234,
                249,
                -148,
                90,
                -203,
                23,
                -197,
                -12,
                -173,
                -20,
                -136,
                1,
                51,
                16,
                109,
                63,
                70,
                118,
                -65,
                183,
                -122,
                292,
            ],
            W,
            4.6,
        )
        shape([-292, 203, -173, 125, -46, 231, -105, 390, -280, 390], "#fe6950", 4, k=0.2)
        ln(-175, 152, -78, 236, col="#fff5d7", w=14)
        sea(0.08)
        u = sat((t - 1.00) / 0.16)
        yy = -232 + 136 * a + 76 * u**1.6
        if t < 1.1:
            spoon(-7 - 24 * a, -233 + 135 * a, -10 - 9 * a, 1.16, False)
        else:
            spoon(-26 + 365 * d, -115 - 183 * d, -27 - 12 * d, 1.15, False)
        tuna(-10, yy - 23, (1.3 + 0.17 * bump((t - 1.14) / 0.2)))
        if t > 1.16:
            lines(-155, -108, 227, 0.94)
            lines(138, -111, -34, 1.08)
            for j in range(5):
                z = sat((t - 1.14) / 0.38)
                x = (-1) ** j * (63 + (45 + 9 * j) * z)
                y = -46 - (77 + 15 * j) * sin(z * pi)
                if z < 0.8:
                    oval(x, y, 4, 7, RED, 1.5, INK, a=(-1) ** j * 29)


def face(t):
    # key poses from the reach through the crunch and double take
    smile = spring((t - 3.52) / 0.30)
    chew = sin((t - 2.57) * 23) * bump((t - 2.57) / 0.77)
    open_ = ease((t - 1.89) / 0.41) * (1 - ease((t - 2.439) / 0.106))
    puff = spring((t - 2.47) / 0.23)
    if t >= 3.55:
        bg("#ffda55")
    else:
        bg(PAPER)
    if t > 3.53:
        for j in range(18):
            with at(271, 491, 1, j * 20 + int((t - 3.53) * 6) * 1.5):
                shape([-6, 143, -75, 670, 64, 665], "#ffe88e", 0, k=0)
    lift = ease((t - 2.10) / 0.41)
    show = spring((t - 3.49) / 0.37)
    zoom = (
        1
        + 0.08 * ease((t - 1.47) / 0.58)
        + 0.145 * open_
        + 0.167 * ease((t - 2.49) / 0.16)
        - 0.235 * ease((t - 3.45) / 0.17)
    )
    with at(270, 469 + 21 * open_ + 10 * chew - 21 * show, zoom):
        oval(0, 240, 132, 194, "#ff7054", 4.6)
        for j in range(5):
            y = 125 + j * 41
            ln(-102 - min(24, j * 11), y, -21, y + 6, 99 + min(29, j * 11), y + 1, col="#fff4dd", w=13)
        shape([-360, 307, -133, 302, 355, 299, 350, 623, -360, 617], "#edbf87", 4, k=0.02)
        for x, y in [(-157, 356), (-27, 414), (92, 347), (-240, 457), (25, 323), (-59, 369)]:
            ln(x, y, x + 49, y - 2, w=2, col="#c49061")
        # head, loose wonky outline and three hairs
        with at(
            0,
            -40 - 21 * open_ + 9 * bump((t - 1.42) / 0.49) + 7 * chew,
            1,
            4 * (1 - puff) - 6 * smile + 12 * ease((t - 4.18) / 0.35),
        ):
            p = 48 * puff + chew * 6 - 13 * smile
            q = 14 * chew
            shape(
                [
                    -163,
                    16,
                    -153,
                    -61,
                    -117,
                    -111,
                    -48,
                    -133,
                    28,
                    -130,
                    99,
                    -110,
                    145,
                    -66,
                    160,
                    -5,
                    159 + p * 0.85,
                    30,
                    161 + p,
                    75,
                    135 + p * 0.83,
                    108 + q * 0.23,
                    82,
                    123 + q * 0.4,
                    6,
                    132 + q,
                    -73,
                    126 + q * 0.3,
                    -131 - p * 0.72,
                    106,
                    -164 - p,
                    70 - q * 0.23,
                    -159 - p * 0.87,
                    31,
                ],
                W,
                5.2,
                k=1.02,
                r=1.38,
            )
            ln(-29, -126, -44, -160, -67, -170, w=4.6)
            ln(-22, -129, -21, -168, -11, -184, w=4.7)
            ln(-16, -132, 6, -156, 24, -154, w=4.1)
            for side in [-1, 1]:
                with at(side * (109 + p * 0.83), 56 + side * 3 + chew * 4, 1, -side * 12):
                    oval(0, 0, 25 + 6 * smile, 12 + 5 * puff, "#ffb192", 0)
                    for m in [-11, 0, 11]:
                        ln(m - 3, 6, m + 3, -6, w=2, col="#ef7159")
            for side in [-1, 1]:
                ex = side * (67 + 12 * open_ + 10 * smile)
                ey = 2 + side * 3 + 11 * (1 - puff) - 24 * open_
                if t >= 4.415:
                    with at(ex, ey, side, 0, 1):
                        ln(-22, 5, 0, -13, 23, 6, w=6)
                        oval(19, 17, 6, 7, "#90ddec", 2)
                elif t >= 3.53:
                    with at(ex, ey - 5, 1 + 0.05 * sin(t * 13), side * 4):
                        oval(0, 0, 33, 40, INK, 3)
                        shine(-4, -6, 1.03, 0, W, 0)
                        dot(15, 18, 5, W)
                        shape(
                            [-24, 28, -27, 37, -21, 47, -11, 47, 0, 38, 12, 37, 24, 28, 10, 31, -10, 28],
                            "#96dced",
                            1.8,
                            k=0.68,
                        )
                elif open_ > 0.72 or (2.535 <= t < 2.71):
                    with at(ex, ey, side, 0, 1):
                        ln(14, -12, -12, 1, 14, 9, w=5, k=0.18)
                elif (1.78 < t < 1.88) or (3.18 < t < 3.27):
                    ln(ex - 9, ey, ex + 8, ey - 1, w=4.2)
                else:
                    oval(ex, ey, 5.6 + puff, 8.4 + puff, INK, 0)
            if open_ > 0.065:
                with at(0, 61, 1, 0):
                    oval(0, 0, 12 + 86 * open_, 3 + 67 * open_, "#4e1f1b", 4.6)
                    if open_ > 0.5:
                        oval(-2, 43 * open_, 52 * open_, 20 * open_, "#fb6e5a", 2.3)
            elif puff < 0.33:
                ln(-10, 53, -1, 57, 12, 52, w=4.3)
            elif t < 3.53:
                with at(0, 56 + q * 0.7, 1 + chew * 0.2, chew * 13):
                    ln(-9, -3, 0, 1, 8, -4, w=4.1)
                    ln(-4, 9, 3, 9, w=3)
            else:
                ln(-22, 44, -15, 55, -4, 56, 0, 49, 7, 57, 18, 54, 24, 43, w=4.5)
            if t >= 2.533:
                oval(101 + p * 0.72, 77, 6, 12, W, 2.5, INK, 0.39, -31)
                oval(87 + p * 0.72, 85, 5, 9, W, 2.2, INK, 0.4, 25)
                ln(-76, 80, -63, 84, -53, 80, w=5, col=RED)
        if t < 2.533:
            f = ease((t - 1.45) / 0.57)
            g = ease((t - 2.339) / 0.204)
            with at(-3, 176 - 174 * lift + 290 * ease((t - 2.49) / 0.28), 1, -5 + 6 * lift):
                for side in (-1, 1):
                    with at(0, 0, side, 0, 1):
                        xx = 147 - 49 * f - 53 * g
                        shape(
                            [
                                84,
                                117 + 155 * lift - 20 * g,
                                156,
                                116 + 157 * lift - 20 * g,
                                xx + 33,
                                14,
                                xx + 17,
                                -18,
                                xx - 8,
                                -26,
                                xx - 26,
                                23,
                            ],
                            W,
                            4.1,
                        )
                if g < 0.99:
                    with at(0, 0, (0.77 + 0.14 * lift) * (1 - g * 0.86), -6 + 5 * f):
                        sea(f)
                        tuna(0, -68, 1.0 - 0.17 * f)
                        seaFront(f)
                for side in (-1, 1):
                    with at(side * (136 - 43 * f - 35 * g), 6, 0.89, side * 23):
                        oval(0, 0, 32, 43, W, 4.5)
                        ln(-8, -36, -10, -29, w=2.5)
        elif t < 3.53:
            for side in (-1, 1):
                with at(0, 0, side, 0, 1):
                    shape([92, 154, 135, 157, 158, 257, 121, 286, 91, 264], W, 4)
                    oval(119, 277, 41, 32, W, 4)
            if t < 2.86:
                for j in range(8):
                    u = (t - 2.60) / 0.35
                    with at(0, 11, 1, j * 45 + 10):
                        oval(0, 168 + 69 * u, 3, 13 * (1 - u), ("#ef562c" if j % 2 else "#183e2f"), 0)
        if t >= 3.53:
            # magically produces a fresh tin
            z = spring((t - 3.59) / 0.41)
            hug = ease((t - 4.24) / 0.245)
            with at(
                -7 + 14 * hug, 429 - 231 * z + 5 * sin(11 * t) - 48 * hug, 0.83, 5 + 3 * sin(9 * t) - 14 * hug
            ):
                for j in [-1, 1]:
                    oval(j * 127, 58, 53, 76, W, 5, a=-j * 29)
                can(0, 0, 1, -2)
                for j in [-1, 1]:
                    oval(j * 149, 32, 24, 47, W, 5, a=-j * 14)
            if 3.84 < t < 4.34:
                lines(142, 170, 1, 0.9)
                lines(-152, 150, 184, 0.9)
    if 1.44 <= t < 2.10:
        title("한 입만..", 269, 141, 76, -7)
    if 2.75 <= t < 3.50:
        for i in range(3):
            if t > 2.75 + i * 0.135:
                dot(235 + 35 * i, 133 - 4 * i, 6)
    if t >= 3.53:
        for j, ((x, y), sz) in enumerate(
            zip(
                [(61, 246), (462, 194), (472, 586), (49, 630), (134, 207), (420, 749)],
                [1.03, 0.75, 1.3, 0.81, 0.56, 0.64],
            )
        ):
            shine(x, y, sz * (1 + 0.26 * sin(13 * t + j * 1.7)), 12 * sin(t * 10 + j), W)
        title("한 캔 더.", 271, 139, 87 * (0.66 + 0.34 * smile), -7, INK)
        ln(164, 211, 252, 196, 397, 180, col=RED, w=6)


def load_fonts(path):
    global fonts
    fonts = [sk.Typeface.MakeFromFile(str(path / name)) for name in ("Gaegu-Bold.ttf", "Jua-Regular.ttf")]
    if any(font is None for font in fonts):
        raise ValueError("글꼴 두 개를 확인해주세요.")


def txt(a, x, y, sz, col=INK, rot=0, font=0, border=0, bcl=PAPER, mw=455):
    with at(x, y, 1, rot):
        f = sk.Font(fonts[font], sz)
        f.setSubpixel(True)
        f.setEdging(sk.Font.Edging.kAntiAlias)
        f.setLinearMetrics(True)
        b = sk.Rect()
        v = f.measureText(a, bounds=b)
        if v > mw:
            c.scale(mw / v, mw / v)
        u = -b.centerX()
        v = -b.centerY()
        if border:
            c.drawString(a, u, v, f, paint(bcl, border))
        c.drawString(a, u, v, f, paint(col))


def box(x, y, w, h, r, col, sw=3.8, ink=INK):
    p = sk.Path()
    p.addRoundRect(sk.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), r, r)
    draw(p, col, sw, ink, 0.8, True)


def heart(x, y, s=1, a=0, col="#ff544a"):
    with at(x, y, s, a):
        shape([0, 22, -22, 1, -24, -13, -14, -20, -3, -15, 0, -10, 9, -19, 20, -18, 23, -2], col, 2.7, k=1.13)
        ln(-17, -8, -15, -13, -11, -14, col=W, w=3)


def burst(t, cl="#ffe484", light="#fff3be", x=270, y=470):
    bg(cl)
    for j in range(16):
        with at(x, y, 1, j * 22.5 + t * 5):
            shape([0, 80, -83, 690, 67, 690], light, 0, k=0)


def whitebits(t):
    for i in range(7):
        a = 2 * pi * i / 7 + t * 0.081
        shine(
            270 + 218 * sin(a),
            440 + 272 * cos(a),
            0.62 + 0.2 * sin(t * 11 + i * 1.71),
            sin(i * 4 + t * 4) * 14,
            W,
            2.2,
        )


def phone(t):
    burst(t, "#ffd6c1", "#ffe4d5")
    u = t - 2.65
    k = spring((u + 0.03) / 0.30)
    with at(262, 426 + (1 - k) * 359, 0.84 + 0.14 * k + u * 0.045, -13 + 5 * k + 5 * u):
        box(0, 0, 299, 525, 40, "#4e4045", 5)
        box(0, 0, 273, 496, 31, W, 3.8)
        box(0, -225, 64, 9, 4, INK, 0)
        txt("카디비 먹방", -1, -161, 53, INK, 0, 0, 0, mw=243)
        ln(-110, -128, 16, -125, 108, -133, w=5, col=RED)
        box(0, 23, 241, 252, 12, "#fff0bd", 0)
        with at(0, 39 - 12 * bump(u / 0.44), 0.795, -8 + sin(t * 8) * 4):
            sea(0.88)
            tuna(0, -68, 0.94)
            dressing(1, 1, 0.65, 0, -69)
            seaFront(0.88)
        heart(-95, 188, 0.8 + sin(u * 9) * 0.14, -6)
        ln(-54, 183, 16, 182, 45, 184, col=INK, w=5)
        ln(-54, 198, 9, 199, col="#c7c0b8", w=5)
        ln(79, 170, 106, 170, 106, 201, 93, 189, 79, 201, 79, 171, k=0.04)
        shape(
            [
                -120,
                813,
                -178,
                297,
                -187,
                134,
                -173,
                74,
                -149,
                77,
                -114,
                166,
                -94,
                208,
                -37,
                241,
                87,
                251,
                149,
                148,
                179,
                169,
                180,
                256,
                139,
                352,
                141,
                790,
            ],
            W,
            4.3,
            k=0.75,
        )
        for j in range(3):
            oval(150, 82 + j * 49, 38, 27, W, 3.9, a=-21)
        ln(-100, 212, -65, 232, -44, 290, w=3)
        ln(-86, 328, -20, 341, 121, 333, w=20, col="#ff765c")
    for j in range(4):
        g = sat((u - 0.05 - j * 0.20) / 0.75)
        if 0 < g < 1:
            heart(425 + 43 * sin(g * 3), 488 - 302 * g, 0.25 + 0.68 * bump(g), g * 38 - 14)
    lines(84, 253, 204)
    shine(413, 154, 0.86 + 0.2 * sin(16 * u), 7)


def mart(t):
    bg("#c9e9ef")
    u = t - 3.9
    box(265, 530, 460, 566, 6, "#fff3cd", 4.5)
    box(267, 294, 441, 110, 16, W, 4)
    txt("한인 마트", 266, 294, 65, INK, 0, 0)
    for j in range(3):
        x = 116 + j * 144
        box(x, 559, 128, 310, 3, "#a9d5d7")
        ln(x - 44, 530, x + 32, 457, w=12, col="#ddf7f2")
        ln(x - 48, 578, x + 46, 485, w=6, col="#ddf7f2")
    for j in range(9):
        with at(54 + j * 53, 350, 1, 0):
            shape(
                [-26, 0, 26, 0, 34, 56, 29, 73, 8, 83, -17, 79, -26, 63], RED if j % 2 == 0 else W, 3, k=0.3
            )
    box(270, 836, 720, 369, 0, "#edd1a1")
    x = -161 + 430 * spring(u / 0.67) + 443 * ease((u - 1.09) / 0.5)
    with at(x, 546 + 3 * sin(20 * u), 1.04, -3 * bump(u / 0.45)):
        oval(0, 142, 170, 13, "#dfb98c", 0)
        ln(-176, -67, -120, -60, -91, 70, -119, 107, 98, 107, k=0.13, w=7)
        ln(-174, -67, -137, -62, w=16, col=RED)
        for a in [-89, 76]:
            oval(a, 123, 19, 19, INK, 2)
            oval(a, 123, 10, 10, W, 1)
            with at(a, 123, 1, u * 360):
                ln(0, -10, 0, 10, w=3)
        v = sat((u - 0.25) / 0.54)
        can(2 + 50 * (1 - v), -562 + 522 * v * v - 27 * bump((u - 0.79) / 0.27), 0.76, -16 - 106 * (1 - v))
        shape([-112, -45, 142, -52, 112, 67, -87, 70], "#83babc", 4.4, k=0)
        for j in range(5):
            ln(-79 + j * 44, -40, -64 + j * 38, 65, w=3.2, col="#36696e")
        for j in range(2):
            ln(-101 + 5 * j, -12 + j * 36, 132 - j * 8, -16 + 36 * j, w=3.2, col="#36696e")
        ln(-115, -46, 142, -52, w=8)
        if 0.74 < u < 1.19:
            lines(-129, -110, 203)
            lines(125, -96, -33)


def dressing(w1, w2, sz=1, x=0, y=0):
    with at(x, y, sz):
        for i, q in enumerate([w1, w2]):
            if q <= 0.02:
                continue
            a = []
            for j in range(1, 2 + int(q * 55)):
                p = j / 56
                a.extend([(p * 2 - 1) * 108 * (1 - 2 * i), sin(p * 5 * pi + 0.19) * 39 + 18 * i - 9])
            ln(*a, w=18 - i * 5, col=("#c19d5e" if i == 0 else "#8f221c"), k=0.6, r=0.24)
            ln(*a, w=13 - i * 4, col=("#fffadc" if i == 0 else "#e32512"), k=0.6, r=0.24)


def chili(x, y, s, a=0):
    with at(x, y, s, a):
        shape([-32, -3, -15, -14, 3, -8, 22, -10, 37, -21, 30, -3, 11, 10, -11, 16, -30, 12], RED, 3.4, k=1.2)
        shape(
            [-33, 11, -35, -1, -49, -8, -49, -15, -29, -9, -20, -15, -15, -9, -25, 0, -24, 14],
            "#78a548",
            3,
            k=0.4,
        )
        ln(-13, -4, -6, -6, 1, -4, col=W, w=2.7)


def bottle(x, y, s, a, hot):
    with at(x, y, s, a):
        cl = "#f55132" if hot else "#fff1a8"
        shape(
            [-24, -77, -38, -44, -46, 34, -41, 77, 0, 85, 41, 78, 44, 26, 37, -42, 23, -77], cl, 4.3, k=0.76
        )
        ln(-29, -33, -32, 11, col="#ff9983" if hot else W, w=6)
        box(0, -81, 54, 26, 7, "#4c9961" if hot else RED)
        shape([-13, -94, -6, -127, 7, -127, 15, -94], "#4c9961" if hot else RED, 3, k=0.14)
        oval(0, 19, 38, 39, W, 2.8)
        if hot:
            chili(1, 21, 0.78, -16)
        else:
            txt("마요", 1, 19, 31, INK, -8)


def bowl(t):
    u = t - 5.322
    bg("#f5ce9a")
    for j in range(10):
        ln(-25, 26 + j * 104, 202, 39 + j * 104, 566, 23 + j * 104, col="#daac7d", w=2.5)
        ln(j * 77 % 470, 67 + j * 104, j * 77 % 470 + 85, 66 + j * 104, col="#e2b37f", w=2.5)
    with at(259, 476 + 8 * sin(u * 6), 1.04 + 0.06 * bump(u / 1.05), -8 + 7 * ease((u - 0.63) / 0.54)):
        oval(7, 21, 220, 209, "#cd966c", 0)
        oval(0, 0, 213, 208, "#f9fcf4", 5.1)
        oval(0, 0, 198, 192, "#aacee8", 3.5)
        oval(1, 1, 183, 177, W, 3.6)
        rr = random.Random(2812)
        a = ease((u - 0.06) / 0.72)
        ang = 760 * ease(u / 1.07)
        oval(0, 0, 166, 162, ("#fff8e1" if a < 0.3 else "#ffb87d" if a < 0.82 else "#ff9d62"), 1, "#e9d6a9")
        with at(0, 0, 1, ang):
            for j in range(206):
                theta = rr.uniform(0, pi * 2)
                r = rr.uniform(0, 153**2) ** 0.5
                color = (
                    rr.choice(["#ffebbf", "#ef6429", "#ffb655", "#ffdfab", "#f77d41"])
                    if rr.random() < a * 1.13
                    else W
                )
                oval(
                    r * cos(theta),
                    r * sin(theta),
                    rr.uniform(6, 12),
                    rr.uniform(3, 5),
                    color,
                    1,
                    "#d09857",
                    r=0.19,
                    a=rr.uniform(0, 180),
                )
            if a < 0.92:
                tuna(-53 * a, -32 * (1 - a), 1.45 - a * 0.77)
            for i in range(8):
                with at(0, 0, 1, 45 * i):
                    if a > 0.06:
                        tuna(0, (68 + i % 3 * 31) * a, 0.28 + 0.14 * sin(i), i * 10 + 1)
        if u < 1.02:
            aa = ang * pi / 180
            spoon(
                75 * sin(aa) + 235 * ease((u - 0.81) / 0.20),
                -76 * cos(aa) - 194 * ease((u - 0.81) / 0.20),
                -45 + 26 * cos(aa),
                0.88,
                False,
            )
            for j in range(3):
                with at(0, 0, 1, t * 469 + j * 120):
                    ln(-64, -203, -3, -218, 59, -202, w=5, col=INK)
        else:
            g = sat((u - 0.99) / 0.67)
            h = sat((u - 1.64) / 0.7)
            dressing(g, h, 1.23)
            for j, q in enumerate([g, h]):
                if 0.001 <= q < 1:
                    x = (q * 2 - 1) * 132 * (1 - j * 2)
                    y = (sin(q * 5 * pi + 0.19) * 39 + 18 * j - 9) * 1.23
                    ln(x, y, x + 9, y - 48, w=14 - 2 * j, col="#fffbd6" if not j else "#d33117")
                    with at(x + 9, y - 45, 1, 155 if j == 0 else 205):
                        bottle(0, 160, 1.28, 0, j)
            if h >= 1:
                shine(-177, -129, 1.1)
                shine(163, 147, 0.8)
                lines(184, -112, -28, 0.78)
    if u < 1.02:
        txt("슥슥", 121, 207, 65, INK, -15, 0, 7, PAPER)
    elif u < 1.67:
        txt("쭈욱", 407, 192, 65, INK, 11, 0, 7, PAPER)
    elif u < 2.49:
        txt("한 번 더!", 157, 183, 55, INK, -10, 0, 9, PAPER)


def wrapped(t):
    bg("#c0e7db")
    a = sat((t - 7.97) / 0.7)
    with at(262, 454 - 63 * ease((a - 0.57) / 0.5), 1.08 + 0.14 * a, -9 * a):
        f = 0.03 + 0.97 * ease(a / 0.86)
        for j in [-1, 1]:
            with at(0, 0, j, 0, 1):
                shape([285, 244, 179, 112, 108, 74, 57, 14, 109, -19, 178, 7, 260, 74, 346, 153], W, 4)
                ln(211, 74, 168, 142, w=16, col="#ff6e5e")
        sea(f)
        tuna(0, -54, 1.17 - 0.37 * f)
        dressing(1, 1, 0.78 - 0.21 * f, 0, -53)
        seaFront(f)
        for j in [-1, 1]:
            with at(j * (177 - 85 * f), 28, 1, j * 39):
                oval(0, 0, 31, 54, W, 4)
        if a > 0.62:
            lines(-130, -59, 200)
            lines(126, -61, -7)
    txt("꾹!", 265, 222, 75 * spring(a + 0.04), INK, -7)


def buddy(x, y, s, rot, t, mode="hope", cat=False, p=0):
    with at(x, y, s, rot):
        col = "#ffc978" if cat else W
        oval(0, 184, 119, 143, "#6eb6aa" if cat else "#fe7660")
        if not cat:
            for i in range(4):
                ln(-97, 121 + 43 * i, 3, 122 + 43 * i, 103, 120 + 43 * i, col=PAPER, w=11)
        if cat:
            shape([-145, -31, -138, -155, -66, -104, 53, -109, 124, -158, 146, -27], col, 5, k=0.36)
            shape([-128, -93, -124, -131, -86, -103], "#fa8b71", 0, k=0.15)
            shape([87, -99, 116, -130, 123, -85], "#fa8b71", 0, k=0.18)
        shape(
            [
                -149,
                -9,
                -125,
                -78,
                -65,
                -111,
                7,
                -120,
                95,
                -101,
                142,
                -57,
                152,
                10,
                157 + 32 * p,
                58,
                132 + 29 * p,
                96,
                50,
                119,
                -36,
                119,
                -126 - 34 * p,
                98,
                -158 - 32 * p,
                68,
            ],
            col,
            5.3,
            k=1.04,
            r=1.2,
        )
        if not cat:
            for angle in [-39, 0, 52]:
                with at(-17, -114, 1, angle):
                    ln(0, 0, -3, -23, 3, -42, w=5.3)
        else:
            for j in range(3):
                ln(-21 + j * 22, -108, -16 + j * 22, -81 + abs(1 - j) * 10, col="#de884d", w=8)
        for j in (-1, 1):
            oval(j * (103 + 23 * p), 47, 24, 13, "#ffab93" if not cat else "#fa9673", 0)
            if cat:
                for k in range(2):
                    ln(j * 128, 41 + k * 12, j * 184, 36 + 24 * k, w=3.4)
            if mode == "wow":
                oval(j * 68, 4, 29, 34, INK, 2)
                shine(j * 68 - 4, 0, 0.91, 9, W, 0)
                dot(j * 68 + 15, 18, 4.4, W)
            elif mode == "chomp":
                ln(j * 79, -8, j * 53, 6, j * 76, 16, k=0.12, w=5.4)
            elif mode == "yum":
                ln(j * 88, 7, j * 67, -6, j * 47, 8, w=5)
            elif mode == "hmm":
                ln(j * 81, 8, j * 55, 7, w=5.8)
            else:
                oval(j * 67 + 4 * sin(t * 10), 4, 6.1, 8.9, INK, 0)
        if mode == "chomp":
            oval(0, 55, 62, 48, "#552525", 4.8)
            oval(-4, 78, 36, 17, "#fb6b5a", 0)
        elif p < 0.5 and mode in ["hope", "wow"]:
            oval(0, 51, 10, 13, "#592e24", 4)
        elif mode == "hmm":
            ln(-14, 52, 15, 52, w=4)
        else:
            ln(-20, 47, -10, 55, 0, 49, 10, 56, 19, 44, w=4.5)


def selfbite(t):
    bg("#ffddc6")
    u = t - 8.645
    e = ease((u - 0.22) / 0.38)
    q = spring((u - 0.54) / 0.30)
    if u > 0.76:
        burst(t)
        whitebits(t)
    txt("나도 해봄", 265, 147, 59, INK, -6)
    ln(140, 197, 238, 188, 382, 170, col=RED, w=6)
    with at(
        268 + 10 * sin(14 * u) * bump(u / 0.55),
        423 - 20 * sin(18 * u) * bump((u - 0.57) / 0.62),
        1.02 + 0.12 * q,
    ):
        mode = "wow" if u > 0.78 else "hmm" if u > 0.54 else "chomp" if u > 0.19 else "hope"
        buddy(0, 0, 1, -11 + 19 * e, t, mode, p=q)
        if u < 0.6:
            with at(-7, 194 - 143 * e, 0.97 - 0.73 * ease((u - 0.36) / 0.24), 6):
                sea(1)
                tuna(0, -65, 0.84)
                dressing(1, 1, 0.59, 0, -61)
                seaFront(1)
                for j in [-1, 1]:
                    oval(j * 98, 24, 28, 42, W, 4, a=-j * 23)
        else:
            oval(129, 63, 8, 14, W, 2, a=-41)
            for j in [-1, 1]:
                oval(j * 138, 131, 39, 48, W, 4.2, a=j * 31)
        box(0, 515, 750, 430, 0, "#ddac7e")
        if u > 0.75:
            for j in [-1, 1]:
                heart(j * 174, -119 + 16 * sin(9 * u), 1 + 0.33 * sin(13 * u), j * 17)


def recipe(t):
    u = t - 9.87
    bg("#fff6dd")
    r = spring((u - 1.41) / 0.3)
    buddy(
        264,
        627 + 7 * sin(u * 8),
        0.98,
        -9 + 17 * ease(u / 1.62) - 6 * r,
        t,
        "wow" if r > 0.3 else "hmm" if 0.56 < u < 1.13 else "hope",
    )
    box(272, 924, 588, 209, 7, "#e6b784")
    for j in [-1, 1]:
        oval(267 + j * 105, 816, 34, 24, W, 4)
    icons = [(105, 261), (293, 254), (398, 350), (131, 419), (252, 385)]
    for j, (x, y) in enumerate(icons):
        h = spring((u - j * 0.245) / 0.33)
        if h < 0.02:
            continue
        with at(x, y + 4 * sin(t * 8 + j * 2), h, 7 * sin(4 * t + j * 2)):
            if j == 0:
                can(0, 0, 0.50, -11)
            if j == 1:
                rice(0, -14, 0.57)
                shape([-77, -15, -42, 27, 5, 34, 39, 28, 74, -12, 7, -3], "#7dc6dc", 3.8, k=0.73)
                ln(-58, 1, -14, 12, 33, 10, 56, 2, col=W, w=6)
            if j == 2:
                for i in range(3):
                    with at(4 * i, -7 * i, 1, 6 * i - 0.9):
                        shape([-50, -49, 53, -43, 43, 57, -55, 53], DARK, 3, k=0.05)
                        for m in range(3):
                            ln(-28, -30 + m * 23, -12, -22 + m * 23, 23, -31 + m * 23, col="#557154", w=4)
            if j == 3:
                bottle(0, 0, 0.68, 13, False)
            if j == 4:
                bottle(0, 0, 0.6, -12, True)
    if r > 0.27:
        txt("어? 집에 다 있네!", 253, 121, 55 * r, INK, -5)
        lines(430, 509, -28)
        shine(65, 529, 1.14)
        for x, y in [(202, 236), (400, 188), (337, 424)]:
            shine(x, y, 0.71 + sin(u * 12) * 0.19, -13)
    else:
        txt("...?", 249, 119, 78, INK, -6)


def lid(t):
    u = t - 12.335
    a = spring((u - 0.36) / 0.52)
    if u < 0.6:
        bg("#b6e0d8")
    else:
        burst(t, "#ffe292", "#fff3cb")
    with at(
        263,
        497 + 12 * bump((u - 0.37) / 0.31),
        1.24 + 0.11 * ease(u / 1.6),
        -3 + 5 * sin(u * 5) * bump(u / 0.55),
    ):
        oval(0, 132, 158, 26, "#dfb67d" if u > 0.6 else "#8bc2b0", 0)
        can(0, 0, 1.04, 0, True)
        if u < 0.737:
            with at(6 + 330 * a, -75 - 258 * a, 1, -63 * a):
                oval(0, 0, 149, 48, "#d6d7ce", 4.3)
                oval(0, 0, 131, 36, None, 2.2, "#7d827b")
                oval(-26, 0, 54, 17, "#a9ada1", 3)
                oval(-40, 1, 24, 9, W, 2.2)
                dot(6, 0, 4.8)
                with at(-39, -5 - spring(u / 0.4) * 18, 1, -28):
                    shape(
                        [-63, -550, 29, -546, 29, -66, 20, -16, 3, -2, -21, -4, -34, -37, -49, -112], W, 4.1
                    )
                    ln(-59, -139, 35, -141, w=19, col="#fa6552")
        if u > 0.58:
            lines(157, -95, -15, 0.78)
            lines(-166, -105, 204, 0.9)
            z = spring((u - 0.59) / 0.37)
            with at(0, -75 - 105 * z + 6 * sin(u * 11), z, 8 * sin(t * 7)):
                chili(3, 8, 1.83, 5)
                oval(-19, 3, 4, 6, INK, 0)
                oval(12, -2, 4, 6, INK, 0)
                ln(-12, 14, -2, 17, 6, 11, w=3.2)
                for j in (-1, 1):
                    ln(28 * j, 17, 47 * j, 23 + 11 * sin(u * 16), 58 * j, 5, w=3.6)
                    oval(58 * j, 4, 8, 9, W, 3)
                    ln(16 * j, 29, 20 * j, 50 + j * 11 * sin(u * 15), 30 * j, 50 + j * 11 * sin(u * 15), w=4)
            for j in range(3):
                v = (u * 1.42 + j * 0.31) % 1
                dot(-110 + 113 * j + 11 * sin(2 * pi * v), -97 - 117 * v, 6 * bump(v), "#f15828")
    if u > 0.8:
        txt("양념 끝!", 260, 126, 64 * spring((u - 0.75) / 0.33), INK, -5)
    elif 0.17 < u < 0.66:
        txt("딸깍", 386, 225, 62, INK, 17, 0, 9, PAPER)


def ship(t):
    u = t - 14.79
    bg("#bce6f0")
    for x, y, s in [(88, 150, 0.88), (573, 240, 1.3), (238, 302, 0.6), (755, 128, 0.85)]:
        with at(x - 96 * u, y, s):
            shape(
                [
                    -74,
                    14,
                    -82,
                    -11,
                    -56,
                    -31,
                    -32,
                    -29,
                    -4,
                    -55,
                    25,
                    -48,
                    36,
                    -27,
                    74,
                    -16,
                    80,
                    6,
                    62,
                    16,
                    7,
                    20,
                ],
                W,
                2.5,
                k=1.2,
            )
    for j in (0, 1, 2):
        if j == 1:
            with at(
                -182 + 389 * ease((u + 0.2) / 1.15) + u * 33 + 322 * ease((u - 2.28) / 0.63),
                496 + 9 * sin(7 * u),
                1,
                4 * sin(t * 5.9),
            ):
                ln(-93, -79, -100, -254, w=5)
                shape(
                    [-99, -249, -173, -262, -224, -239, -201, -207, -230, -179, -165, -192, -97, -181],
                    Y,
                    4,
                    k=0.3,
                )
                txt("미국행", -161, -221, 35, INK, 3)
                buddy(46, -159, 0.39, -7, t, "yum")
                can(0, -16, 1.05, -2)
                oval(19, -113, 13, 12, W, 3)
                oval(76, -118, 14, 12, W, 3)
                shape(
                    [-189, 32, -45, 38, 56, 31, 190, -3, 147, 102, 102, 133, -128, 131, -166, 106],
                    "#485c7c",
                    5,
                    k=0.28,
                )
                ln(-158, 96, 38, 103, 146, 82, col=RED, w=17)
                for a in [-107, -53, 1, 55, 109]:
                    oval(a, 64 - a * 0.069, 13, 13, "#bbeaff", 3.4)
                for i in range(4):
                    g = (u * 1.52 + i * 0.27) % 1
                    oval(-190 - 91 * g, 99 - 76 * bump(g), 7, 5 + 11 * bump(g), W, 2.2, a=-27)
        a = []
        for k in range(16):
            x = k * 58 - 155 - ((u * 90 + j * 37) % 58)
            a.extend([x, 559 + 43 * j + 12 * sin(t * 6 + k), x + 28, 537 + 43 * j + 7 * cos(t * 4 + k)])
        shape(a + [732, 1100, -175, 1100], ["#8ddae9", "#55bfdd", "#39a2cb"][j], 3.2, k=0.1)
        for k in range(4):
            x = (k * 183 - u * (120 + 24 * j)) % 670 - 72
            ln(x, 570 + j * 43, x + 17, 570 + j * 43, x + 32, 562 + j * 43, col=W, w=3.6)
    if 0.72 < u < 2.20:
        txt("둥실", 390, 191 + 9 * sin(t * 6), 59, INK, 12, 0, 7, "#bce6f0")


def stats(t):
    u = t - 17.51
    bg("#fff8e5")
    for j in range(16):
        ln(-5, 60 * j, 550, 60 * j, w=1, col="#eddec3")
    txt("고추참치 포함", 264, 126, 39, INK, -4)
    txt("기타 참치캔 미국 수출액", 262, 193, 47, INK, -3, 1, mw=414)
    ln(75, 232, 256, 225, 447, 214, col=Y, w=10)
    ln(61, 574, 459, 574, w=4.5)
    a = ease(u / 0.5)
    b = ease((u - 0.42) / 0.49)
    h = ease((u - 1) / 0.8)
    for j in [0, 1]:
        x = [156, 350][j]
        height = 102 * [a, b * (1 + 1.411 * h)][j]
        if height > 4:
            box(x, 574 - height / 2, 128, height, 5, "#a9d5d1" if not j else "#ff7155", 4.2)
            for k in range(4):
                ln(
                    x - 42 + k * 28,
                    574 - height + 8,
                    x - 42 + k * 28,
                    566,
                    w=4,
                    col="#76b9b3" if not j else "#f04929",
                )
            txt(["2025년", "2026년"][j], x, 605, 33, INK, 0, 1)
            if j == 0:
                txt("1~11월", x, 641, 26, INK, 0, 1)
            else:
                txt("1~11월", x, 641, 26, INK, 0, 1)
            if j == 0 or h < 0.05:
                can(x, 574 - height - 43, 0.38, 5 * sin(t * 6))
            elif h > 0.91:
                txt("679만", x, 414, 39, W, 0, 1, 3, "#b93a26")
                txt("달러", x, 458, 35, W, 0, 1, 3, "#b93a26")
            else:
                can(x, 574 - height - 43, 0.38, -6 + 9 * h)
    if h > 0.81:
        f = spring((u - 1.58) / 0.34)
        txt("+141.1%", 250, 300, 76 * f, "#e52e19", -7, 1, 8, PAPER)
        lines(425, 294, -32, 0.78)
        shine(66, 325, 0.84)
        ln(191, 402, 218, 369, 263, 350, w=5, col=INK)
        ln(235, 347, 263, 350, 253, 376, w=5, k=0.1)
    txt("관세청 수출입무역통계", 251, 683, 22, "#61544c", 0, 1)


def cupboard(t):
    u = t - 21.08
    bg("#ffebd4")
    g = ease((u - 0.08) / 0.51)
    with at(268, 447, 1 + 0.23 * ease(u / 1.54), -2.3):
        box(0, 0, 474, 485, 4, "#c89569", 5)
        box(0, 0, 437, 447, 2, "#885439", 4)
        for x in [-150, 0, 150]:
            can(x, -69, 0.47, (x / 150) * 5)
        can(-147, -158, 0.43, 2)
        for x, j in [(13, False), (141, True)]:
            bottle(x, 118, 0.98, 5, j)
        shape([-194, 105, -190, 60, -114, 34, -48, 47, -47, 189, -170, 189], "#ecefc2", 4, k=0.18)
        box(-121, 51, 137, 22, 5, "#98c8bb")
        txt("설탕", -120, 124, 42, INK, -5)
        for y in (-5, 204):
            box(0, y, 436, 23, 1, "#eaaf72", 3.4)
        for j in [-1, 1]:
            with at(j * 236, 0, -j * (1 - g * 1.69), 0, 1) if abs(1 - g * 1.69) > 0.027 else at(1000, 0):
                box(117, 0, 233, 475, 4, "#f3c481", 4)
                box(113, 0, 183, 423, 3, "#ffd898", 3.1, ink="#b77747")
                oval(196, 0, 15, 16, "#654637", 3.8)
                dot(190, -5, 4, W)
        if u > 0.57:
            k = ease((u - 0.63) / 0.37)
            l = ease((u - 1.04) / 0.68)
            with at(0, 4 + 94 * l, 0.47 + 0.83 * l, -4 * l):
                can(0, -150 + l * 54, 1, 0)
                for j in [-1, 1]:
                    with at(j * (146 + 353 * (1 - k)), -107 + l * 43, 1, j * 8):
                        with at(0, 0, j, 0, 1):
                            shape([12, -52, 156, 3, 346, 91, 274, 196, 6, 65], W, 4.8)
                            ln(110, -3, 57, 94, col="#ff7853", w=22)
                            oval(0, 3, 30, 54, W, 4.8)
            if u > 0.95:
                shine(-89, -161, 0.85)
                shine(77, -163, 0.7)


def friends(t):
    u = t - 22.916
    burst(t, "#ffe5b6", "#ffefcb")
    g = ease((u - 0.037) / 0.57)
    clink = ease((u - 0.65) / 0.40)
    pull = ease((u - 1.27) / 0.4)
    for j in (-1, 1):
        a = math.sin(7 * u + 1.4 * j)
        x = 267 + j * (138 + 228 * (1 - g)) - j * 12 * clink
        buddy(
            x,
            420 + 10 * a,
            0.777,
            -j * (5 + 10 * clink) + 6 * a,
            t,
            "hope" if u < 0.93 else "chomp" if 1.43 < u < 1.78 else "yum",
            j == 1,
            p=spring((u - 1.7) / 0.3),
        )
        if u < 1.98:
            with at(
                x - j * (28 + 38 * clink - 63 * pull),
                546 - 9 * a - 43 * clink - 51 * pull,
                0.53 - 0.39 * ease((u - 1.58) / 0.28),
                j * (13 + 12 * clink),
            ):
                sea(1)
                tuna(0, -69, 0.90)
                dressing(1, 1, 0.57, 1, -61)
                seaFront(1)
                for l in [-1, 1]:
                    oval(l * 95, 33, 27, 45, W, 5.4, a=l * 17)
        else:
            oval(x + j * 87, 469, 5, 10, W, 2, a=32)
            oval(x + j * 90, 538, 27, 32, W, 3.7)
    box(261, 805, 690, 333, 0, "#edbd86", 4.6)
    oval(267, 660, 103, 17, "#dca06a", 0)
    can(269, 608, 0.53, 2, True)
    if u < 0.99:
        txt("같이 먹을래?", 252, 175, 59, INK, -6)
    else:
        heart(260, 191, 2.01 * spring((u - 0.97) / 0.25) + 0.18 * sin(12 * u), -4)
        lines(327, 169, -10, 0.94)
        lines(187, 167, 205, 0.92)
        if 1 < u < 1.46:
            lines(266, 437, -75, 1.0)
            lines(256, 437, 230, 0.73)
        if u > 1.79:
            for j in [-1, 1]:
                shine(263 + 203 * j, 259, 1 + 0.31 * sin(13 * u + j), 12)


def subtitle(t):
    ss = caption_at(t)
    if not ss:
        return
    f = sk.Font(fonts[1], 35)
    f.setSubpixel(True)
    f.setLinearMetrics(True)
    f.setEdging(sk.Font.Edging.kAntiAlias)
    x = 256
    w = f.measureText(ss.replace("*", ""))
    sc = min(1, 418 / w)
    with at(x, 748, sc):
        box(0, 0, w + 34, 58, 14, INK, 0)
        l = -w / 2
        for j, s in enumerate(ss.split("*")):
            c.drawString(s, l, 12, f, paint(Y if j % 2 else W))
            l += f.measureText(s)


def render(t):
    if t < 0.86:
        first(t)
        with at(-398 * ease((t - 0.63) / 0.16), 0):
            txt("카디비가 이걸?", 259, 129, 60, INK, -6)
            ln(113, 190, 236, 175, 373, 161, w=5, col=RED)
    elif t < 1.45:
        second(t)
    elif t < 2.66:
        face(t if t < 2.645 else 2.69 + min(0.37, raw_t - 2.65) * 1.84)
    elif is_phone(t):
        phone(t)
    elif t < 5.34:
        mart(t)
    elif t < 7.97:
        bowl(t)
    elif t < 8.66:
        wrapped(t)
    elif t < 9.88:
        selfbite(t if t < 9.87 else 9.87 + (raw_t - 10.20))
    elif t < 12.34:
        recipe(t)
    elif t < 14.8:
        lid(t)
    elif t < 17.53:
        ship(t)
    elif t < 21.09:
        stats(t)
    elif t < 22.93:
        cupboard(t)
    elif t < 25.33:
        friends(t)
    else:
        face(3.54 + (t - 25.33) * 1.16)
    subtitle(t)


def getframe(i, sc=2):
    global c, R, raw_t
    raw_t = i / 15
    t = animtime(i)
    R = random.Random(330 + (int(t * 12) % 4))
    surf = sk.Surface(int(540 * sc), int(960 * sc))
    c = surf.getCanvas()
    c.scale(sc, sc)
    render(t)
    return Image.fromarray(
        surf.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)[:, :, :3].copy()
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("font_dir", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    load_fonts(args.font_dir)
    args.output.mkdir(parents=True, exist_ok=False)
    for index in range(408):
        getframe(index).save(args.output / f"{index:04d}.png", compress_level=1)
