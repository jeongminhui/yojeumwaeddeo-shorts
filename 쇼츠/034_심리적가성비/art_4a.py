"""034 전용 고정 원화. 각 layer 안에서 원점을 옮겨도 선의 결은 고정한다."""

from random import Random
from math import sin, cos, pi
import ink as k
from ink import at, ln, shape, oval, dot, box, shine, txt, hand, INK as I, W, Y

P = "#fff5df"
R = "#ee5837"
B = "#344f70"
M = "#65bbae"
G = "#608769"
O = "#f9bc70"
D = "#b26032"


def poly(c, *v, w=3.6, ink=I):
    shape(v, c, w, ink, k=0.12)


def hatch(x, y, n, cl=I, s=1, a=0):
    with at(x, y, s, a):
        for j in range(n):
            ln(j * 6, 0, j * 6 + 6, -9 - j % 3, w=1.6, col=cl, r=0.42)


def blush(x, y, s=1):
    with at(x, y, s, -7):
        oval(0, 0, 21, 11, "#ffab89", 0)
        hatch(-10, 5, 4, "#ef7656", 0.87)


def sweat(x, y, s=1):
    with at(x, y, s):
        shape([0, -23, -12, 7, -8, 17, 2, 21, 12, 14, 11, 3], "#95dced", 3)
        ln(-5, 6, -4, 12, w=4, col=W)


def heart(x, y, s=1, a=0):
    with at(x, y, s, a):
        shape([0, 19, -19, -1, -17, -13, -8, -16, 0, -10, 10, -17, 19, -10, 17, 2], R, 2.5)
        ln(-13, -6, -10, -9, w=2.5, col=W)


def rays(x, y, color):
    for j in range(22):
        a = j * pi / 11
        poly(
            color,
            x,
            y,
            x + 1200 * cos(a),
            y + 1200 * sin(a),
            x + 1200 * cos(a + 0.137),
            y + 1200 * sin(a + 0.137),
            w=0,
        )


def cafe():
    # 창 밖의 가로수, 볕이 들어오는 차양과 창틀
    for side in [-1, 1]:
        with at(270 + side * 268, 0, -side, 0, 1):
            poly("#fffdf4", -10, 116, 115, 110, 113, 512, -10, 508, w=4, ink="#dfb787")
            poly("#cce5df", -10, 125, 101, 130, 98, 386, -10, 420, w=0)
            for x, y, s in [(25, 261, 46), (75, 275, 35), (1, 350, 36)]:
                oval(x, y, s, 18, "#fff9e9", 0)
            for j in range(4):
                oval(9 + 30 * j, 403 + 31 * sin(j + side), 36, 53, "#b9ce94", 0)
                oval(10 + 24 * j, 440 + 18 * cos(j), 41, 42, "#94b89a", 0)
                ln(8 + 26 * j, 411, 16 + 26 * j, 402, w=4, col="#f8f1b5")
            for x in (39, 102):
                ln(x, 175, x - 2, 500, w=10, col="#fff7e1")
            ln(0, 318, 101, 319, w=9, col="#fff7e1")
            ln(0, 493, 116, 496, w=16, col="#e3ae76")
            for j in range(3):
                x = j * 43 - 5
                shape(
                    [x, 103, x + 43, 90, x + 43, 189, x + 22, 205, x, 193],
                    "#f69769" if j % 2 == 0 else "#fff3d9",
                    2,
                    "#c98057",
                    k=0.35,
                )
    # 상단의 여백
    shape([-44, -68, 589, -57, 607, 148, 424, 191, 249, 216, 67, 199, -56, 162], P, 0, k=0.65)
    for x, y in [(12, 510), (521, 489)]:
        for j in (-1, 0, 1):
            with at(x, y, 1, 32 * j):
                shape([0, 1, -10, -44, 2, -71, 12, -43], "#81ab85", 2, G)
                ln(0, -8, 2, -44, w=1.8, col=G)
        poly("#e39a65", x - 39, y, x + 39, y, x + 28, y + 76, x - 26, y + 76, ink=D, w=2)


def desk():
    poly("#f1bf7c", -15, 563, 151, 559, 354, 562, 560, 558, 560, 977, -15, 976, w=4)
    rng = Random(34)
    for y in (578, 687, 837, 952):
        ln(-5, y, 189, y + 3, 566, y - 4, w=2, col="#c88b52")
    for _ in range(88):
        x, y = rng.randint(-22, 530), rng.randint(570, 965)
        ln(
            x,
            y,
            x + 20,
            y + 1,
            x + rng.randint(26, 81),
            y - 1,
            w=rng.uniform(1, 2),
            col=rng.choice(["#db9e5d", "#ffda93"]),
        )
    with at(18, 914, 1, -15):
        poly("#ffefc9", -80, -36, 620, -35, 634, 280, -80, 250, w=2, ink="#af6741")
        for j in range(13):
            x = j * 49 - 20
            ln(x, -27, x, 209, w=18, col="#fab18a")
        for j in range(4):
            y = j * 49 - 12
            ln(-55, y, 605, y + 1, w=18, col="#fab18a")
            for i in range(12):
                box(i * 49 - 20, y, 18, 18, 1, "#ee8660", 0)


def title(text, sz=58, accent=R):
    with at(253, 135, 1, -4):
        width = min(k._layout(text, sz, 0)[0], 414)
        ln(-width * 0.44, 27, -9, 30, width * 0.46, 26, w=12, col="#ffdb72", r=2)
        ln(-width * 0.32, 38, 22, 36, width * 0.37, 38, w=3, col=accent)
        txt(text, 0, -6, sz, I, mw=414)


def body(cat):
    shape(
        [-110, 264, -98, 109, -58, 58, 48, 56, 95, 94, 114, 264, 11, 276], M if cat else "#f76043", 5, k=0.74
    )
    if cat:
        ln(-92, 132, -79, 166, -77, 200, w=10, col="#4ba49c")
        hatch(53, 180, 5, "#308779", 1.2)
    else:
        for j in range(5):
            y = 103 + j * 34
            x = 84 + j * 5
            ln(-x, y, -5, y + 7, x, y + 2, w=11, col=P)
    ln(-60, 81, 5, 115, 64, 78, w=5)


def head(cat):
    if cat:
        for sign in (-1, 1):
            with at(0, 0, sign, 0, 1):
                shape([45, -80, 99, -129, 123, -45], O, 5, k=0.4)
                poly("#f08a64", 78, -84, 98, -112, 109, -65, w=0)
        shape(
            [-114, -66, -43, -99, 47, -99, 119, -59, 147, 9, 118, 62, 33, 86, -69, 82, -137, 45, -144, -8],
            O,
            5,
            k=1,
        )
        for x in (-28, -5, 18):
            ln(x, -95, x + 6, -71, w=9, col="#de7d26")
        for side in (-1, 1):
            with at(0, 0, side, 0, 1):
                for j in (0, 1):
                    ln(139, -12 + j * 21, 116, -6 + j * 23, w=7, col="#df812e")
    else:
        shape(
            [
                -126,
                -15,
                -109,
                -58,
                -63,
                -93,
                0,
                -104,
                74,
                -88,
                114,
                -50,
                128,
                -10,
                149,
                29,
                126,
                72,
                51,
                91,
                -60,
                89,
                -131,
                69,
                -151,
                31,
            ],
            W,
            5.3,
            k=1,
        )
        for pts in [
            (-23, -102, -38, -127, -64, -132),
            (-18, -104, -21, -133, -12, -152),
            (-11, -104, 3, -124, 24, -128),
        ]:
            ln(*pts, w=5.2)
    for sign in (-1, 1):
        blush(sign * 98, 37, 1.03)


def eyes(mode):
    for side in (-1, 1):
        with at(side * 56, 0, side, 0, 1):
            if mode == "stars":
                oval(0, 0, 29, 32, I, 2)
                shine(-2, -2, 0.92, -2, W, 0)
            elif mode in ("smile", "warm"):
                ln(-17, 4, -4, -10, 8, -9, 17, 3, w=5.5)
            elif mode == "squint":
                ln(15, -12, -11, 1, 14, 11, w=5.2, k=0.05)
            else:
                oval(0, 5, 5.8, 8.7, I, 0)
            if mode == "focus":
                ln(-17, -17, 2, -19, 15, -25, w=4.5)
            elif mode == "hmm" and side == 1:
                ln(-13, -27, 6, -20, 20, -26, w=4.6)


def mouth(mode):
    if mode == "stars":
        shape([-22, 21, 0, 25, 22, 19, 13, 59, -2, 69, -16, 53], "#792f22", 4, k=0.6)
        shape([-14, 48, 2, 40, 16, 43, 9, 60, -4, 65], "#ff8669", 0)
    elif mode in ("smile", "squint"):
        ln(-21, 29, -13, 39, -1, 33, 11, 40, 20, 29, w=4.3)
    elif mode == "warm":
        ln(-15, 27, -4, 39, 9, 37, 17, 30, w=4.6)
    elif mode == "focus":
        ln(-4, 24, 6, 26, 5, 33, -3, 36, 7, 40, 5, 48, -5, 48, w=4.3)
    else:
        oval(0, 36, 11, 8, "#732f21", 4)


def friend(layer, cat, x, y, s, a, mode, tail=True):
    who = "deopseok" if cat else "waekong"

    def part(label, fn, *args, angle=a):
        with layer(who + "_" + label), at(x, y, s, angle):
            fn(*args)

    if cat and tail:
        with layer("deopseok_tail"), at(x, y, s):
            shape([80, 184, 140, 150, 157, 82, 181, 65, 204, 81, 185, 113, 150, 184, 94, 214], O, 5)
            for u, v in [(163, 82), (147, 110), (135, 145)]:
                ln(u, v, u + 20, v + 9, col="#d87927", w=8)
    part("shirt", body, cat, angle=0)
    part("head", head, cat)
    part("eyes", eyes, mode)
    part("mouth", mouth, mode)


def arm(x, y, u, v, cat=False, s=1):
    # 소매와 손목을 한 축으로 잇는다. 주먹은 소품 앞에서 따로 그린다.
    from math import atan2, degrees, hypot

    length = hypot(u - x, v - y) / s
    with at(x, y, s, degrees(atan2(v - y, u - x))):
        p = length * 0.56
        shape([0, -27, length, -21, length + 8, 11, p, 30, 0, 29, -18, 11], W, 4.5)
        shape([-5, -30, p, -31, p + 3, 27, -3, 34, -23, 17, -24, -9], M if cat else R, 4.5, k=0.55)
        ln(p - 10, -27, p - 9, 0, p - 8, 27, col="#378f86" if cat else P, w=7)
        hatch(-11, 23, 3, "#318878" if cat else "#bc3825", 0.75)


def coin(gold=False):
    rim, face, light, mark = (
        ("#df8523", "#ffd55a", "#fff5a5", "#944723") if gold else ("#869aa9", "#e1e7e3", "#ffffff", "#364355")
    )
    oval(1, 6, 56, 54, rim, 4)
    oval(0, 0, 56, 54, face, 4)
    oval(0, 0, 47, 45, None, 2.3, mark, r=0.45)
    ln(-44, -21, -33, -36, -13, -45, w=5, col=light)
    for j in range(6):
        with at(0, 0, 1, 10 * j - 25):
            ln(0, 35, 0, 40, w=2, col=mark)
    if gold:
        shine(0, -4, 1.12, 7, light, 3)
    else:
        txt("500", 0, -4, 37, mark, font=1)


def bento():
    # 밥알, 오이, 계란말이, 방울토마토를 각각 다른 결로
    oval(2, 42, 164, 30, "#c88a4e", 0)
    shape(
        [-143, -14, -122, -54, 115, -55, 144, -15, 139, 40, 111, 60, -115, 58, -142, 36],
        "#8eb56d",
        4.5,
        k=0.65,
    )
    shape([-143, -14, -118, -58, 117, -58, 144, -16, 123, 23, -118, 24], "#e1e99b", 4, k=0.58)
    shape([-132, -12, -110, -49, 111, -49, 133, -12, 113, 13, -113, 14], "#487956", 2.4, k=0.56)
    shape(
        [-126, -6, -120, -35, -104, -53, -82, -53, -56, -63, -38, -55, -13, -49, -4, -32, -4, 11, -114, 12],
        W,
        3,
    )
    rng = Random(53)
    for j in range(52):
        x, y = rng.randint(-112, -15), rng.randint(-42, 5)
        ln(x, y, x + 3, y - 3, w=2.2, col=rng.choice(["#e8d8b7", "#f1e8db", "#e7d4b8"]))
    for j in range(12):
        oval(rng.uniform(-93, -46), rng.uniform(-38, -12), 1.6, 3, I, 0, a=rng.uniform(-45, 45))
    for x, y in [(10, -50), (40, -52), (113, -28)]:
        shape(
            [
                x - 24,
                y + 22,
                x - 22,
                y - 1,
                x - 11,
                y - 14,
                x - 1,
                y - 10,
                x + 15,
                y - 17,
                x + 21,
                y - 5,
                x + 14,
                y + 21,
            ],
            "#75ae49",
            2.7,
        )
        ln(x - 11, y - 3, x, y + 14, x + 9, y - 5, w=2, col="#375f3a")
    for x, y in [(80, -49), (102, -31)]:
        oval(x, y, 21, 20, R, 3)
        oval(x - 6, y - 9, 6, 3, W, 0, a=-31)
        ln(x - 12, y - 17, x, y - 13, x + 3, y - 20, col="#275732", w=3)
    for x in (26, 68):
        with at(x, -13, 1, 5):
            shape([-26, 18, -24, -9, -11, -25, 15, -24, 25, -12, 25, 17], "#efa635", 3)
            shape([-26, 18, -22, -7, -8, -17, 11, -14, 21, -2, 21, 17], "#ffdf70", 2.4)
            ln(-17, 10, -10, -6, 5, -4, 10, 8, 1, 12, -6, 5, w=3, col="#d57928")
    ln(-128, 27, -102, 34, -46, 34, w=5, col="#dee599")
    hatch(94, 48, 5, "#507b42")


def dining():
    oval(0, 29, 175, 53, "#c88954", 0)
    oval(0, 0, 177, 76, W, 4.5)
    oval(0, -4, 153, 61, None, 3, B)
    oval(0, -3, 117, 45, "#f6e0c1", 2.5, D)
    shape([-82, 4, -55, -37, 7, -51, 81, -28, 87, 7, 33, 25, -50, 26], "#903a21", 4)
    shape([-84, -12, -54, -53, 16, -66, 77, -46, 83, -11, 32, 7, -51, 10], "#d8743b", 3)
    for j in range(5):
        x = -64 + j * 24
        ln(x, -34 - 10 * sin(j), x + 29, -9, w=5, col="#80351e")
    for j in range(3):
        ln(-61 + 26 * j, -12, -21 + 24 * j, -48, w=3, col="#6e311d")
    for j in range(4):
        oval(-16 + 16 * j, -61, 10, 19, "#739f42", 2.5, a=-53 + 29 * j)
    oval(98, -14, 19, 18, R, 2.8)
    dot(94, -22, 4, W)


def coffee():
    # 빨대와 투명한 아이스 컵
    ln(-7, -72, -21, -145, -45, -162, w=13)
    ln(-7, -72, -21, -145, -45, -162, w=7, col="#70c8b1")
    poly("#faeddf", -61, -81, 62, -81, 47, 90, 31, 97, -30, 97, -47, 89, w=4)
    poly("#77402a", -55, -61, 55, -61, 43, 85, -41, 85, w=0)
    for x, y, a in [(-25, -51, -11), (17, -40, 24), (-4, -69, 12), (23, -68, -18), (-14, -22, 38)]:
        with at(x, y, 1, a):
            box(0, 0, 31, 28, 6, "#b87a4d", 2, "#562b25")
            ln(-9, 6, -10, -8, 3, -9, w=3, col="#ffcd8e")
    ln(-43, -56, -40, -14, w=4, col=P)
    box(0, -82, 135, 18, 7, W, 3.8)
    poly("#edac62", -58, -9, 59, -11, 53, 53, -52, 55)
    oval(0, 21, 17, 21, "#7c3720", 2.4, a=28)
    ln(5, 3, -5, 18, 2, 35, w=2.7, col="#ffca8b")


def bone(x, y, s=1, a=0):
    with at(x, y, s, a):
        shape(
            [
                -27,
                -9,
                -40,
                -21,
                -52,
                -14,
                -49,
                0,
                -53,
                11,
                -44,
                20,
                -27,
                10,
                25,
                10,
                40,
                22,
                51,
                13,
                48,
                2,
                53,
                -13,
                42,
                -21,
                28,
                -9,
            ],
            "#f9bc68",
            3.6,
            k=0.84,
        )
        ln(-43, -11, -38, -13, -28, -5, 16, -5, w=3, col="#ffecac")
        for i in (-21, 4, 19):
            dot(i, 2, 1.8, D)


def bag():
    shape(
        [-96, -90, -83, -113, 85, -111, 99, -89, 90, -27, 107, 72, 87, 103, -85, 102, -104, 80, -89, -25],
        "#ffcf56",
        4.5,
        k=0.3,
    )
    poly("#ed7845", -100, -123, 98, -123, 98, -92, -98, -89)
    ln(-89, -113, 86, -114, w=3, col="#fff0bf")
    ln(79, -82, 72, -60, 80, 6, 92, 74, w=6, col="#e79731")
    hatch(52, 93, 6, D)
    txt("수제 간식", -3, -54, 32, I, -4, 1)
    oval(-2, 26, 70, 54, "#fff2ce", 2.5, D)
    bone(-2, 27, 1.05, -15)
    heart(-46, -10, 0.53, -15)
    ln(-88, 74, -81, 90, -38, 94, w=4, col="#fff0a6")


def price(number):
    with at(0, 0):
        poly(P, -63, -23, 52, -25, 64, -5, 58, 22, -62, 24, w=3)
        dot(49, -2, 3.2, D)
        txt(number, -5, 0, 28, I, font=1, mw=94)


def puppy(happy):
    shape([-72, 115, -75, 37, -56, -28, -28, -57, 19, -61, 67, -33, 79, 23, 74, 115], "#fff9e9", 4.6)
    for j in (-1, 1):
        with at(0, 0, j, 0, 1):
            shape([38, -51, 73, -59, 94, -27, 98, 14, 83, 30, 62, 13, 55, -26], "#bb7245", 4)
            ln(83, -16, 86, 4, w=3, col="#86472e")
            blush(45, 28, 0.65)
    ln(-20, -56, -14, -75, 2, -59, 16, -70, 22, -57, w=4, k=0.45)
    ln(-65, 78, -13, 91, 63, 77, w=15, col=R)
    oval(3, 96, 13, 13, Y, 3.5)
    if happy:
        shape([-15, 38, 13, 39, 7, 67, -8, 64], "#fb9079", 3)
        ln(0, 43, 0, 54, w=2)
    ln(-24, 30, -12, 41, 0, 34, 12, 42, 22, 30, w=3.7)
    oval(0, 19, 14, 10, I, 1)
    dot(-4, 16, 2.7, W)


def dog(layer, x, y, s, a, happy):
    with layer("puppy"), at(x, y, s, a):
        puppy(happy)
    with layer("puppy_eyes"), at(x, y, s, a):
        for j in (-1, 1):
            if happy:
                ln(29 * j - 10, 5, 29 * j, -4, 29 * j + 10, 5, w=4)
            else:
                oval(29 * j, -2, 8, 10, I, 0)
                dot(29 * j - 2, -6, 2.6, W)


def gift():
    oval(0, 66, 122, 25, "#bf824d", 0)
    poly("#ffc643", -102, -43, 101, -43, 94, 62, 85, 72, -92, 72, w=4.5)
    poly("#e69631", -96, -22, 96, -21, 92, 3, -95, -7, w=0)
    poly("#ffe172", -115, -63, 111, -64, 111, -21, -111, -19, w=4)
    poly(R, -18, -60, 16, -61, 19, 70, -16, 71, w=3.2)
    ln(-96, -52, -33, -53, w=6, col="#fff8c6")
    hatch(46, 61, 6, D, 1.2)
    for j in [-1, 1]:
        with at(0, -63, j, 0, 1):
            shape([0, 0, 40, -38, 68, -35, 71, -4, 55, 4], R, 4)
            ln(17, -7, 47, -19, 65, -12, col="#9f3421", w=3)
            ln(32, -24, 48, -32, 60, -29, w=3, col="#ffab76")
            poly(R, 12, -5, 54, 19, 40, 21, 42, 36, 2, 5, w=3.4)
    box(0, -62, 33, 30, 10, "#fb7851", 3.5)
    with at(-12, 30, 1, -6):
        box(0, 0, 128, 46, 10, P, 3)
        txt("딱 하나", 0, 1, 32, I, font=1)


def receipt():
    poly(W, -50, -89, 50, -90, 50, 82, 36, 74, 21, 86, 8, 76, -5, 84, -21, 75, -34, 85, -49, 77, w=3.5)
    txt("지출", -14, -63, 25, I)
    for j in range(4):
        y = -35 + 22 * j
        ln(-34, y, -6 + j * 3, y, w=3)
        ln(19, y, 34, y, w=3)
    for x in range(-36, 37, 12):
        ln(x, 49, x + 5, 49, w=2, col=R)


def scissors(rear):
    for j in (1,) if rear else (-1,):
        with at(0, 0, 1, 0, j):
            poly("#b2cbd3", -31, -3, 94, -29, 88, -16, 0, 9, -31, 6, w=3)
            ln(11, -4, 72, -20, col=W, w=2.4)
            oval(-44, 17, 25, 16, None, 15, I, a=-17)
            oval(-44, 17, 25, 16, None, 8, R, a=-17)
    if not rear:
        dot(0, 0, 7, I)
        dot(0, -1, 3, W)


def card():
    box(0, 0, 215, 130, 14, B, 5)
    poly("#486c8f", -101, 43, 20, -61, 73, -61, -66, 61, -98, 59, w=0)
    box(-68, -28, 36, 26, 6, "#ffdb79", 2.5)
    ln(-84, -27, -51, -27, w=2)
    ln(-70, -39, -69, -16, w=2)
    txt("10만 원", 11, 23, 40, W, font=1)
    for j in range(3):
        ln(56 + 10 * j, -37, 60 + 10 * j, -27, 56 + 10 * j, -17, w=3, col=P)


def stamp():
    box(0, 0, 178, 51, 12, "#ffe5bc", 3.6, "#b04025")
    txt("요즘왜떠 도감 #034", 0, 1, 24, "#a5341e", font=0, mw=160)


def ttakji(layer, cut):
    with layer("ttakji_roll"), at(254, 386, 1, -5):
        shape(
            [-113, -147, 96, -144, 111, -120, 104, -16, 116, 151, 0, 156, -115, 145, -100, 2, -120, -81],
            W,
            4.6,
            k=0.4,
        )
        poly(
            W,
            -115,
            132,
            117,
            132,
            121,
            169,
            98,
            157,
            79,
            171,
            57,
            157,
            37,
            171,
            18,
            158,
            -5,
            171,
            -24,
            157,
            -46,
            170,
            -70,
            158,
            -94,
            169,
            -120,
            160,
        )
        ln(-112, 132, 115, 132, w=8, col=W)
        shape([-114, -106, -129, -129, -113, -163, 107, -166, 125, -139, 114, -104], P, 4.4, k=0.51)
        shape([-115, -108, -134, -128, -134, -154, -117, -167, -94, -158, -88, -127, -98, -109], "#f7e5c9", 4)
        ln(-116, -108, -130, -128, -123, -146, -110, -147, -107, -133, -113, -132, w=3.5)
        ln(-77, -153, 6, -155, 86, -154, w=4, col=W)
        for x in (-45, -35, -27, -13, -6, 6, 14, 28, 39, 50):
            ln(x, 100, x, 128, w=6 if x % 2 else 3.2)
        for y in (59, 77):
            ln(-52, y, 40, y, w=3.5)
        blush(-69, 4, 0.94)
        blush(67, 4, 0.94)
    with layer("ttakji_eyes"):
        if cut == 2:
            ln(164, 323, 187, 325, 208, 308, w=5)
            ln(278, 308, 300, 318, 323, 312, w=5)
        else:
            ln(159, 328, 211, 320, 212, 310, w=5)
            ln(274, 315, 323, 303, w=5)
        oval(195, 347, 6, 10, I, 0)
        oval(301, 340, 6.4, 10, I, 0)
    with layer("ttakji_mouth"):
        if cut == 2:
            ln(225, 393, 237, 382, 249, 391, 258, 381, 273, 389, w=4.4, k=0.66)
        elif cut == 4:
            ln(224, 384, 240, 397, 258, 386, w=4.6)
        else:
            ln(224, 396, 237, 390, 253, 391, w=4)
    with layer("ttakji_arm_L"):
        ln(152, 467, 103, 503, 75, 465, w=6)
    with layer("coin500"), at(103, 427, 1, -12 if cut == 2 else 4):
        coin()
    with layer("ttakji_grip_L"):
        hand(73, 466, -38, 0.73)
    if cut in (1, 2):
        with layer("ttakji_arm_R"):
            ln(366, 482, 418, 459, 404, 423, w=6)
        with layer("loupe"), at(322, 339, 1, -37):
            box(0, 99, 19, 96, 8, "#485976", 4)
            oval(0, 0, 63, 63, "#cad5d9", 4.8)
            oval(0, 0, 52, 52, "#fffaef", 4)
            ln(-38, -8, -28, -26, -11, -36, w=5, col="#aecfd4")
        with layer("magnified_eye"):
            oval(311, 349, 12, 18, I, 0)
            ln(282, 330, 306, 330, 353, 314, w=6)
        with layer("ttakji_grip_R"):
            hand(389, 429, -33, 0.73)
        if cut == 2:
            with layer("sweat"):
                sweat(148, 304, 0.94)
                sweat(114, 318, 0.56)
            with layer("tremble"):
                for x, y in [(45, 335), (60, 340), (100, 515), (114, 509)]:
                    ln(x, y, x - 7, y + 10, x, y + 21, x - 7, y + 30, w=3.1)
                k.lines(390, 284, -16, 0.94)
    else:
        with layer("ttakji_arm_R"):
            ln(362, 484, 405, 492, 410, 447, w=6)
        with layer("card100k"), at(362, 416 if cut == 3 else 486, 0.79, -19 if cut == 3 else 8):
            card()
        with layer("ttakji_grip_R"):
            hand(424, 448 if cut == 3 else 448, 33, 0.82)
        with layer("swipe"):
            shine(398, 311, 0.93, 8)
            shine(449, 342, 0.53, 1)
            if cut == 4:
                for j in range(3):
                    ln(284, 388 + j * 14, 374, 399 + j * 13, w=3 + j, col=R)
    with layer("desk"):
        desk()
    if cut == 4:
        with layer("terminal"), at(343, 568, 0.83, 7):
            box(0, 0, 269, 71, 12, "#78939a", 4)
            box(0, -28, 235, 13, 6, I, 0)
            for i in range(4):
                box(i * 28 - 49, 9, 17, 17, 3, W if i < 3 else M, 2)
    else:
        with layer("lunchbox"), at(237, 616, 1.13, 1):
            bento()
        with layer("chopsticks"), at(454, 630, 0.91, -18):
            for x in (0, 14):
                ln(x, -61, x + 1, 76, w=9)
                ln(x, -61, x + 1, 76, w=4.5, col=R)
                ln(x, -56, x, -31, w=5, col=Y)


def meal(layer, cut):
    deluxe = cut == 6
    friend(layer, True, 256, 362, 1.17, 6 if deluxe else -6, "stars" if deluxe else "squint")
    with layer("desk"):
        desk()
    with layer("dinner" if deluxe else "lunchbox"), at(251, 585, 1.17 if deluxe else 1.26):
        if deluxe:
            dining()
        else:
            bento()
    for side in (-1, 1):
        with layer("fork" if side == -1 else "knife"), at(255 + side * 173, 460, side, side * 12, 1):
            ln(0, 84, 0, -52, w=15)
            ln(0, 84, 0, -52, w=8, col="#bcd5df")
            if side == -1:
                for x in (-13, 0, 13):
                    ln(0, -43, x, -51, x, -85, w=6, k=0.4)
            else:
                shape([-6, -39, 16, -47, 13, -74, -5, -92], "#cddde0", 3)
        with layer(f"deopseok_sleeve_{side}"):
            arm(255 + side * 102, 480, 255 + side * 163, 496, True, 0.86)
        with layer(f"deopseok_paw_{side}"):
            hand(255 + side * 163, 496, -side * 12, 0.98)
    with layer("appetite"):
        if deluxe:
            shine(60, 302, 0.92, 7)
            shine(447, 323, 0.77, -7)
            shine(457, 261, 0.42, 3)
        else:
            for j in range(3):
                oval(295 + j * 9, 414 - j * 7, 3, 4, W, 1.5)
            k.lines(449, 300, 0, 0.75)


def treats(layer, cut):
    excited = cut == 8
    friend(layer, True, 253, 354, 1.12, 6 if excited else -8, "stars" if excited else "hmm", tail=False)
    dog(layer, 436, 490, 0.75, -18, False)
    with layer("desk"):
        desk()
    with layer("coffee"), at(105, 548, 1.04, -5):
        coffee()
    with layer("coffee_price"), at(93, 617, 0.98, -6):
        price("1,000원")
    if excited:
        with layer("deopseok_arm_L"):
            arm(169, 478, 190, 548, True, 0.98)
        with layer("deopseok_arm_R"):
            arm(352, 471, 384, 554, True, 0.97)
        with layer("snacks"), at(286, 577, 0.96, 7):
            bag()
        with layer("deopseok_paw_L"):
            hand(194, 560, -49, 0.87)
        with layer("deopseok_paw_R"):
            hand(380, 578, -34, 0.86)
        with layer("snack_price"), at(298, 646, 1.10, 5):
            price("10,000원")
        with layer("delight"):
            shine(62, 280, 1, 7)
            shine(99, 237, 0.46, -6)
            shine(444, 293, 0.81, 8)
            heart(450, 377, 0.66, 16)
    else:
        with layer("deopseok_arm_L"):
            arm(182, 477, 156, 528, True, 0.92)
        with layer("deopseok_arm_R"):
            arm(345, 473, 341, 545, True, 0.91)
        with layer("deopseok_paw_L"):
            hand(156, 528, -15, 0.75)
        with layer("deopseok_paw_R"):
            hand(341, 545, 15, 0.93)
        with layer("snack_sample"), at(313, 634, 1.1, -5):
            bone(0, 0, 1.06)
        with layer("pup_attention"):
            k.lines(453, 401, -42, 0.9)


def compare(layer, cut):
    if cut == 9:
        friend(layer, False, 239, 421, 1.44, -16, "hmm")
        with layer("question"):
            txt("?", 407, 271, 103, R, 12)
            k.lines(62, 371, 197, 0.8)
        with layer("desk"):
            desk()
        with layer("waekong_arm_R"):
            arm(353, 574, 307, 526, False, 0.97)
        with layer("waekong_hand_R"):
            hand(301, 525, -22, 1)
        with layer("waekong_hand_L"):
            hand(125, 563, -4, 0.86)
        with layer("coin500"), at(205, 632, 0.74, 16):
            coin()
        return
    with layer("survey_slip"), at(250, 429, 1, -2):
        pts = [-201, -203, 196, -203, 200, 196]
        for x in range(180, -201, -20):
            pts.extend([x, 185 if x % 40 else 197])
        poly(W, *pts, w=4.5)
        txt("듀프 소비 인식 조사", 0, -154, 34)
        ln(-164, -119, 165, -118, w=3)
        for j in range(15):
            ln(-165 + j * 22, 99, -155 + j * 22, 99, w=2)
        txt("엠브레인 트렌드모니터", 0, 129, 22)
        txt("2025년 8월", 0, 156, 22)
    with layer("survey_response"), at(250, 429, 1, -2):
        if cut == 10:
            for j in range(10):
                with at(-127 + 63 * (j % 5), -69 + 55 * (j // 5), 0.39):
                    if j < 8:
                        coin(True)
                    else:
                        oval(0, 0, 55, 55, None, 6, B)
            txt("가성비를 따져요", 0, 57, 34, B, font=1)
        else:
            with at(0, -38, 0.9, -5):
                poly("#ee8050", -75, -33, 79, -33, 89, 55, -84, 55)
                ln(-24, -31, -22, -60, 1, -72, 25, -59, 28, -30, w=6)
                shine(0, 11, 0.8)
                shine(90, -59, 0.57)
            txt("비싼 브랜드가 경제력의 표시", 0, 62, 28, B, font=1)
    for j in (-1, 1):
        with layer(f"waekong_grip_{j}"):
            hand(251 + 194 * j, 523 - 17 * j, 60 * j, 0.79)


def savings(layer, cut):
    focus = cut == 13
    friend(layer, False, 153, 357, 0.95, -12 if focus else 9, "focus" if focus else "hmm")
    with layer("waekong_arm_R"):
        arm(217, 472, 374 if focus else 351, 386 if focus else 435, False, 0.83)
    tool = (216, -18) if focus else (176, -46)
    with layer("scissors_back"), at(tool[0], 475 if focus else 499, 1, tool[1]):
        scissors(True)
    with layer("receipt"), at(313, 416 if focus else 466, 0.94, 16 if focus else -9):
        receipt()
    with layer("waekong_hand_R"):
        hand(375 if focus else 354, 377 if focus else 439, -31, 0.66)
    with layer("desk"):
        desk()
    with layer("waekong_arm_L"):
        arm(79, 475, 155 if focus else 139, 501 if focus else 536, False, 0.97)
    with layer("scissors_front"), at(tool[0], 475 if focus else 499, 1, tool[1]):
        scissors(False)
    with layer("waekong_hand_L"):
        hand(158 if focus else 139, 497 if focus else 536, -22, 0.73)
    with layer("snips"):
        for j in range(3):
            with at(95 + 60 * j, 618 + 25 * sin(11 * j), 1, j * 33 - 15):
                poly(W, -21, -13, 14, -10, 21, 7, -9, 13, w=2.7)
                ln(-10, -5, 5, -3, w=2)
        if focus:
            k.lines(374, 448, 8, 0.81, R)
            k.lines(78, 224, 224, 0.86)
    with layer("gift"), at(364, 623, 0.87):
        gift()
    if focus:
        for j, (x, y, s, a) in enumerate([(302, 492, 0.28, 23), (349, 510, 0.32, -17), (413, 527, 0.35, 37)]):
            with layer(f"gold_{j}"), at(x, y, s, a):
                coin(True)
        with layer("glints"):
            shine(435, 488, 0.62, 4)
            shine(261, 547, 0.46, -12)
            shine(466, 577, 0.57, 13)


def finish(layer, cut):
    if cut == 14:
        friend(layer, False, 248, 357, 1.11, -5, "smile")
        with layer("desk"):
            desk()
        with layer("gift"), at(250, 566, 1.4):
            gift()
        for j in (-1, 1):
            with layer(f"waekong_hand_{j}"):
                hand(250 + j * 140, 557, -j * 36, 1.04)
        with layer("glints"):
            for x, y, s in [(76, 376, 1.02), (423, 411, 0.72), (433, 295, 1.12), (94, 254, 0.48)]:
                shine(x, y, s, -4)
        return
    warm = cut == 16
    friend(layer, False, 145, 361, 0.88, 10 if warm else -8, "warm" if warm else "hmm")
    friend(layer, True, 368, 355, 0.82, -11 if warm else 4, "smile" if warm else "look")
    dog(layer, 427, 491, 0.84, -17, warm)
    with layer("desk"):
        desk()
    with layer("waekong_arm_L"):
        arm(73, 478, 94, 530, False, 0.87)
    with layer("waekong_hand_L"):
        hand(98, 539, -12, 0.76)
    with layer("waekong_arm_R"):
        arm(216, 475, 192, 442, False, 0.8)
    with layer("waekong_hand_R"):
        hand(190, 440, -34, 0.69)
    with layer("deopseok_arm_L"):
        arm(287, 456, 337 if warm else 296, 531 if warm else 477, True, 0.81)
    with layer("biscuit"), at(394 if warm else 335, 532 if warm else 487, 0.8, -6 if warm else 13):
        bone(0, 0)
    with layer("deopseok_paw_L"):
        hand(343 if warm else 299, 535 if warm else 477, -26, 0.67)
    with layer("lunchbox"), at(188, 620, 0.95):
        bento()
    with layer("coin500"), at(382, 613, 0.61, 12):
        coin()
    if warm:
        with layer("love"):
            heart(245, 225, 1.11, 12)
            heart(286, 245, 0.48, -7)
        with layer("stamp"), at(334, 836, 1.15, -8):
            stamp()
    else:
        with layer("attention"):
            k.lines(371, 591, 8, 0.59)


def draw(layer, cut, heading, caption):
    with layer("paper"):
        k.bg(P)
    if cut in (1, 2, 5, 7, 15, 16):
        with layer("cafe"):
            cafe()
    elif cut in (3, 4, 6, 8, 12, 13, 14):
        with layer("light"):
            rays(270, 468, "#ffe29a" if cut in (4, 8, 14) else "#ffebbd")
    else:
        with layer("ruled"):
            for y in range(10, 975, 42):
                ln(0, y, 221, y + 1, 542, y - 1, w=1.3, col="#ede0c5")
    if cut <= 4:
        ttakji(layer, cut)
    elif cut <= 6:
        meal(layer, cut)
    elif cut <= 8:
        treats(layer, cut)
    elif cut <= 11:
        compare(layer, cut)
    elif cut <= 13:
        savings(layer, cut)
    else:
        finish(layer, cut)
    with layer("heading"):
        title(heading)
    with layer("caption"):
        k.caption(caption, x=250, y=753, max_width=396)
