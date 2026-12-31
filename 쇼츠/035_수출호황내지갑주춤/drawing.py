"""035 전용 펜과 독립 작화 부품. 움직임과 무관한 고정 질감만 캐시한다."""

from contextlib import contextmanager
from math import atan2, degrees, hypot
from random import Random
import numpy as np
import skia
from timeline import ink as k
from ink import at, box, ln, oval, shape, shine, txt

I, P, W = "#282121", "#fff4dc", "#fffdfa"
D, B, L = "#294861", "#527a96", "#c9e3df"
R, O, Y = "#db5036", "#f39153", "#ffcd54"
G, M, A = "#376e65", "#74bcac", "#ffc579"
S, H = "#ad663c", "#e6a669"
parts = []
hidden = set()


@contextmanager
def layer(name, x=0, y=0, s=1, a=0, sy=None):
    """이름을 붙인 캔버스마다 변환과 가림을 격리한다. 검수 때 개별 부품을 숨길 수 있다."""
    parts.append(name)
    with at(x, y, s, a, sy):
        if name in hidden:
            k.c.clipRect(skia.Rect.MakeEmpty())
        yield


def poly(c, *v, w=3.6, ink=I):
    shape(v, c, w, ink, k=0.12)


def hatch(x, y, n, c, s=1, a=0):
    with at(x, y, s, a):
        for j in range(n):
            ln(j * 5, 0, j * 5 + 5, -8 - j % 3, col=c, w=1.6, r=0.45)


def dash(x, y, x2, y2, c, w=2, step=9):
    n = max(1, round(hypot(x2 - x, y2 - y) / step))
    for j in range(n):
        ln(
            *(z for t in (j / n, (j + 0.56) / n) for z in (x + (x2 - x) * t, y + (y2 - y) * t)),
            col=c,
            w=w,
            r=0.4
        )


def tag(t, x, y, sz=30, c=I, mw=390, rot=0):
    txt(t, x, y, sz, c, rot, font=1, mw=mw)


def title(t, small=False):
    with layer("heading", 257, 125, 1, -3):
        width = min(425, k._layout(t, 56, 0)[0])
        ln(-width * 0.48, 25, 2, 19, width * 0.48, 21, col="#ffdb73", w=17, r=2)
        ln(-width * 0.38, 36, 6, 33, width * 0.35, 34, w=2.6, col=R)
        txt(t, 0, -5, 56 if not small else 49, I, mw=424)
        for j in range(2):
            with at(width * 0.49, -18, 1, j * 33):
                ln(0, -4, 4, -19, w=3.8, col=R)


def texture():
    # 종이 섬유의 명암을 고정한 투명 레이어
    rng = np.random.default_rng(350)
    mask = rng.normal(0, 1, (960, 540))
    a = np.empty((960, 540, 4), np.uint8)
    a[:, :, :3] = np.where((mask > 0)[:, :, None], np.array([255, 250, 225]), np.array([101, 50, 20]))
    a[:, :, 3] = np.clip(abs(mask) * 6, 0, 20)
    return skia.Image.fromarray(a, colorType=skia.ColorType.kRGBA_8888_ColorType)


GRAIN = texture()


def paper():
    with layer("paper_grain"):
        k.c.drawImage(GRAIN, 0, 0)


def cloud(x, y, s):
    with at(x, y, s):
        shape([-67, 6, -55, -10, -32, -12, -14, -34, 7, -32, 24, -15, 42, -19, 63, 2, 39, 9, -21, 8], W, 0)


def crane(x, y, s, cl):
    with at(x, y, s):
        for j in [-1, 1]:
            ln(j * 35, 0, j * 18, -150, w=9, col=cl)
        ln(-87, -116, 83, -116, -2, -169, -87, -116, w=5, col=cl, k=0)
        ln(-76, -115, -76, -52, -68, -50, -68, -116, col=cl, w=2, k=0)
        box(-72, -41, 45, 24, 2, cl, 0)
        box(0, -108, 55, 29, 2, cl, 0)


def waves(y, c, top=False):
    for j in range(4):
        y0 = y + j * 42
        v = [p for i in range(23) for p in (i * 27 - 23, y0 - (12 if i % 2 else 0))]
        shape(v + [564, 990, -27, 990], c[j], 2.2 if top else 0, D, k=0.46)
        for i in range(8):
            x = i * 76 + (j % 3) * 19
            ln(x, y0 + 12, x + 13, y0 + 14, x + 28, y0 + 10, col=L, w=2)


def wood(y):
    poly("#eeb97c", -25, y, 220, y + 2, 560, y - 2, 573, 996, -45, 997, w=3.2, ink=S)
    rand = Random(354)
    for j in range(4):
        h = y + 55 + 117 * j
        ln(-30, h, 220, h + 2, 580, h - 1, col="#c18552", w=1.8)
        for _ in range(19):
            u, b = rand.randrange(-40, 530), h + rand.randrange(6, 106)
            ln(
                u,
                b,
                u + 26,
                b + 1,
                u + rand.randrange(36, 116),
                b - 2,
                w=rand.uniform(0.9, 2.4),
                col=rand.choice(["#ffda99", "#d99760"]),
            )
    # 사선 데님 테이블 매트와 박음질
    with at(256, 865, 1, -7):
        box(0, 107, 690, 227, 12, B, 3, D)
        dash(-300, 6, 315, 6, P, 2.2)
        for j in range(-6, 7):
            ln(j * 54, 14, j * 54 + 5, 169, w=4, col="#6c91a9")


def backdrop(style):
    with layer("background_" + style):
        box(270, 480, 555, 986, 0, P, 0)
        if style in ("port", "sea", "shop"):
            box(270, 445, 577, 520, 6, "#bedfdc" if style != "shop" else "#f6ddb6", 0)
            for x, y, s in [(61, 281, 1.03), (446, 237, 0.78), (322, 345, 1.45), (508, 389, 1.1)]:
                cloud(x, y, s)
            if style == "shop":
                for h in (344, 470, 592):
                    for j in range(6):
                        x = j * 105 - 6
                        box(x, h - 25, 77, 57, 9, "#d8a168", 2, S)
                        for z in range(3):
                            oval(x - 26 + z * 23, h - 70, 11, 39, "#ffcb76", 2, S, a=z * 11 - 10)
                    box(270, h, 580, 15, 2, "#c8875c", 2, S)
                for j in range(-1, 9):
                    x = j * 69
                    shape(
                        [x, 165, x + 68, 166, x + 69, 244, x + 39, 261, x + 2, 244],
                        O if j % 2 else W,
                        2,
                        S,
                        k=0.35,
                    )
            else:
                crane(42, 477, 0.94, "#7da4a7")
                crane(490, 487, 0.82, "#7da4a7")
                for j in range(9):
                    x = j * 66
                    box(x, 463, 63, 54 + (j % 4) * 12, 3, "#96b9b4", 2, "#76a5a2")
                waves(489, ["#72b8b7", "#79c3c0", B, D])
                if style == "port":
                    for x in (58, 483):
                        box(x, 351, 13, 403, 0, P, 2, "#c19569")
                    box(270, 496, 569, 26, 3, "#efc392", 2, S)
            shape([-35, -12, 591, -3, 600, 150, 289, 208, -45, 174], P, 0, k=0.5)
        elif style in ("sun", "lemon"):
            for j in range(20):
                with at(265, 440, 1, j * 18):
                    poly("#ffe3a1" if style == "sun" else "#fbe9bd", 0, 0, -53, -740, 53, -740, w=0)
        elif style == "pad":
            for j in range(19):
                ln(-12, 205 + j * 43, 554, 203 + j * 43, w=1.2, col="#e5cfaa")
            ln(56, 194, 54, 983, col="#f2b5a0", w=1.8)
        if style not in ("pad", "sea", "sky"):
            wood(546 if style != "shop" else 524)


def shadow(x, y, s=1):
    oval(x, y, s * 105, 13 * s, "#bd8254", 0)


def cheek(x, y):
    oval(x, y, 19, 10, "#ffa28a", 0, a=-8)
    hatch(x - 9, y + 4, 4, "#e77660", 0.82)


def tear(x, y, s=1):
    with at(x, y, s):
        shape([0, -19, -10, 6, -5, 17, 6, 17, 11, 7], "#8ad4e1", 3)
        ln(-5, 5, -4, 10, col=W, w=3)


def arm(x, y, u, v, who="why", s=1):
    with layer(who + "_sleeve", x, y, s, degrees(atan2(v - y, u - x))):
        l = hypot(v - y, u - x) / s
        if who == "roll":
            ln(0, 0, l * 0.48, 17, l, 0, w=6)
            return
        c = M if who == "cat" else R
        shape([-13, -18, l * 0.22, -24, l, -19, l + 5, 17, l * 0.4, 25, -10, 24, -22, 3], W, 4.7, k=0.65)
        p = l * 0.68
        shape([-16, -21, 1, -27, p, -27, p + 3, 0, p, 24, 3, 29, -17, 20, -23, 2], c, 4.2, k=0.64)
        ln(p - 9, -23, p - 7, 0, p - 9, 22, w=6, col=G if who == "cat" else P)
        hatch(-10, 17, 3, G if who == "cat" else "#a73526", 0.65)


def palm(x, y, s=1, a=0):
    with layer("mitten", x, y, s, a):
        shape([-25, 11, -24, -9, -12, -21, 10, -23, 24, -10, 24, 12, 5, 22, -12, 22], W, 4.1)
        ln(-17, 12, -5, 17, 8, 15, col="#efdfca", w=3.6)


def face(who, x, y, s, a, look=0, mood="hmm", blink=False, lift=0):
    cat = who == "cat"
    roll = who == "roll"
    with layer(who + "_torso", x, y, s):
        if cat:
            shape([65, 167, 144, 132, 152, 61, 176, 46, 198, 77, 167, 145, 112, 196], A, 4.5)
            for j in range(3):
                ln(151 - j * 4, 76 + j * 17, 171 - j * 4, 80 + j * 18, w=7, col="#df812f")
        if not roll:
            shape(
                [-107, 225, -98, 106, -48, 60, 49, 54, 100, 108, 111, 215, 6, 229],
                M if cat else R,
                5,
                k=0.7,
            )
            if cat:
                ln(-75, 137, -83, 174, -79, 201, col="#55a19b", w=9)
                hatch(42, 195, 6, G, 1.3)
            else:
                for n in range(4):
                    h = 110 + n * 31
                    ln(-89 - 4 * n, h, 2, h + 4, 90 + 4 * n, h, w=10, col=P)
            ln(-65, 79, 0, 112, 55, 75, w=4)
    with at(x, y + lift, s, a):
        with layer(who + "_head"):
            if roll:
                shape(
                    [-113, -135, 102, -144, 103, -23, 116, 154, -106, 150, -98, 20, -120, -76],
                    W,
                    4.8,
                    k=0.35,
                )
                poly(
                    W,
                    -105,
                    136,
                    115,
                    137,
                    *[q for i in range(13) for q in (115 - 18.4 * i, 152 + (i % 2) * 11)],
                    w=4.5
                )
                ln(-102, 136, 110, 137, col=W, w=8)
                shape([-112, -98, -135, -135, -110, -163, 106, -164, 126, -134, 107, -105], P, 4.4, k=0.43)
                shape([-110, -98, -132, -124, -127, -155, -107, -162, -88, -143, -90, -112], "#f3debd", 4)
                ln(-110, -98, -127, -129, -116, -143, -105, -139, -105, -128, -112, -125, w=3.8)
                ln(-65, -150, 73, -152, col=W, w=5)
                for j in range(10):
                    ln(-38 + 9 * j, 101, -38 + 9 * j, 126, w=3 if j % 3 == 1 else 6)
                for h in (60, 78):
                    ln(-49, h, 37, h - 1, w=3.6)
            elif cat:
                shape(
                    [
                        -136,
                        -30,
                        -115,
                        -126,
                        -51,
                        -96,
                        52,
                        -98,
                        111,
                        -130,
                        137,
                        -38,
                        146,
                        16,
                        114,
                        70,
                        24,
                        92,
                        -81,
                        83,
                        -136,
                        49,
                    ],
                    A,
                    5,
                    k=0.62,
                )
                for side in (-1, 1):
                    with at(0, 0, side, 0, 1):
                        poly("#f28a64", 70, -94, 108, -119, 122, -72, w=0)
                        for j in (0, 1):
                            ln(139, -19 + 22 * j, 115, -12 + 22 * j, w=8, col="#e7882c")
                for h in (-28, -5, 18):
                    ln(h, -93, h - 4, -70, w=9, col="#e7882c")
            else:
                shape(
                    [
                        -129,
                        -12,
                        -108,
                        -57,
                        -65,
                        -92,
                        -7,
                        -105,
                        70,
                        -90,
                        116,
                        -46,
                        129,
                        -12,
                        150,
                        28,
                        128,
                        69,
                        53,
                        92,
                        -62,
                        91,
                        -130,
                        70,
                        -150,
                        33,
                    ],
                    W,
                    5.3,
                    k=1.08,
                )
                for end in ((-43, -132, -71, -127), (-25, -131, -15, -150), (3, -126, 25, -127)):
                    ln(-22, -105, *end, w=5)
            for sign in (-1, 1):
                cheek((71 if roll else 100) * sign, 3 if roll else 35)
        with at(look, -35 if roll else 0):
            with layer(who + "_eyes"):
                for sign in (-1, 1):
                    with at(sign * (49 if roll else 54), 0, sign, 0, 1):
                        if blink:
                            ln(-13, 4, 12, 4, w=4.6)
                        elif mood == "stars":
                            oval(0, 0, 29, 32, I, 2)
                            shine(0, -2, 0.91, 0, W, 0)
                        elif mood == "joy":
                            ln(-16, 4, -4, -6, 6, -6, 15, 4, w=5)
                        elif mood == "shock":
                            oval(0, 1, 14, 18, W, 4)
                            oval(-3, 4, 5, 8, I, 0)
                        else:
                            oval(0, 4, 5.8, 8.4, I, 0, a=3)
                        if roll or mood in ("worried", "shock"):
                            h = -29 if mood == "shock" else (-7 if roll else -20)
                            ln(-19, h + 1, 1, h + 3, 18, h - 4 if mood == "hmm" else h + 6, w=4.3)
                        elif mood == "hmm" and sign == 1:
                            ln(-13, -23, 2, -19, 17, -26, w=4)
            with layer(who + "_mouth", 0, 44 if roll else 33):
                if mood == "stars":
                    shape([-19, -12, 0, -14, 20, -11, 12, 16, 0, 30, -15, 10], "#923b2b", 4)
                    oval(0, 12, 10, 9, "#ff8f7c", 0)
                elif mood in ("joy", "grin"):
                    ln(-18, -4, -9, 6, 0, 2, 9, 7, 18, -4, w=4.3)
                elif mood == "worried":
                    ln(-16, 4, -8, -2, 0, 2, 9, -2, 16, 3, w=4)
                elif mood == "shock" or not roll:
                    oval(0, 4, 11, 12 if mood == "shock" else 7, "#722e21", 3.5)
                else:
                    ln(-9, 5, 3, 2, 11, 4, w=4)
