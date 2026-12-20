"""038의 소품 원화. 숫자, 펜 자국, 앞뒤로 겹치는 물건도 각기 다른 판에 그린다."""

from math import cos, pi, sin
from random import Random

from drawing import (
    BLUE,
    CORAL,
    GOLD,
    MINT,
    RED,
    TEAL,
    I,
    P,
    W,
    layer,
    tag,
)
from timeline import ink

from tools.handdrawn_v3.ink import at, box, dot, ln, oval, shape, shine, txt

SCARLET = "#ea2b12"


def lens(p, enlarge=False, focus=1):
    with layer("magnifier", p):
        ln(0, 58, 0, 129, w=30)
        ln(0, 58, 0, 127, w=20, col="#ad4b25")
        ln(-4, 72, -4, 117, w=4.6, col="#ff9762")
        box(0, 68, 28, 16, 4, GOLD, 4)
        oval(0, 0, 60, 60, None, 20)
        oval(0, 0, 60, 60, None, 10, "#94dff5")
        if enlarge:
            oval(0, 0, 51, 51, "#fffceb", 0)
        ln(-43, -8, -32, -28, -14, -40, w=6, col="#a3e5f9")
        ln(25, 34, 35, 26, 41, 15, w=4, col="#ace7f8")
        ln(-49, -34, -34, -49, -7, -59, w=5, col=W, r=0.5)
        if enlarge:
            tag("마라탕", 0, 0, 38 * focus, I, 94 * focus, 6 - p.a)


def pen(p):
    """원점이 빨간 펜촉이다."""
    with layer("red_pen", p):
        shape([-13, -148, 10, -149, 13, -123, 12, -21, 0, -3, -13, -22], RED, 4.7, k=0.26)
        box(0, -136, 26, 13, 3, GOLD, 3)
        ln(-6, -120, -6, -33, col="#ffb082", w=4)
        shape([-12, -27, 13, -27, 5, -9, -6, -9], P, 3.3, k=0.13)
        ln(0, -10, 0, 0, w=8, col=SCARLET)


def _greens():
    for x, y, a in ((-12, 0, -24), (11, -1, 28), (1, 4, 4)):
        with at(x, y, 1, a):
            shape([-4, 9, -15, -10, -11, -22, -1, -25, 11, -18, 12, -4, 6, 14], "#74b12a", 2.7, "#36530f")
            ln(0, 11, 2, -2, 1, -15, w=3.9, col="#d8e959")
            ln(0, -4, -7, -10, w=2.3, col="#d8e959")


def _chili():
    shape([-20, -7, -3, -7, 9, 0, 24, -3, 14, 7, 2, 10, -18, 5], "#f82612", 2.7, "#842710", k=0.83)
    ln(-20, -1, -23, -6, -30, -6, col="#305726", w=5)
    ln(-13, -3, -5, -2, 0, 1, col="#ffbe75", w=2.6)


def mala(p, *, resting=True):
    """붉은 기름 위에 두부·청경채·숙주·면·파를 여러 깊이로 쌓은 사발."""
    with layer("malatang", p):
        if resting:
            oval(5, 74, 97, 14, "#bd7748", 0)
        box(0, 68, 97, 19, 8, "#fff2bd", 5)
        shape(
            [-116, -7, -101, 32, -73, 57, -41, 69, 42, 69, 78, 55, 104, 28, 116, -9], "#f54b24", 5.5, k=1.02
        )
        shape([-106, 12, -79, 48, -44, 63, 38, 66, 81, 49, 104, 18, 68, 42, -26, 45], "#cd311a", 0)
        ln(-95, 22, -54, 41, -8, 46, 46, 43, 92, 24, col="#fff097", w=7, k=1)
        for x in (-36, 0, 36):
            oval(x, 56 - abs(x) / 12, 7, 4, GOLD, 0)
        oval(0, -10, 117, 45, W, 5.2, r=1.1)
        oval(0, -8, 106, 36, "#cf3011", 3.1, "#9d3013")
        rr = Random(26038)
        for _ in range(94):
            a, r = rr.uniform(0, pi * 2), rr.random() ** 0.5
            x, y = 95 * r * cos(a), 29 * r * sin(a) - 9
            oval(
                x,
                y,
                rr.uniform(2, 10),
                rr.uniform(1, 4),
                rr.choice(["#ff6616", "#ff9c24", "#a7210d", "#ffcf4d"]),
                0,
            )
        for x, y, angle in [(-56, -42, -31), (48, -38, 28), (-19, -33, 15)]:
            with at(x, y, 1, angle):
                _greens()
        for x, y, angle in [(73, -27, 38), (-34, -27, -28), (7, -45, 20), (-75, -14, 14)]:
            with at(x, y, 1, angle):
                shape([-17, -9, 6, -16, 17, -6, 13, 14, -10, 13], "#ffa533", 2.5, "#a6370c", k=0.3)
                shape([-17, -9, 6, -16, 16, -7, -7, -2], "#fff2b8", 1.6, "#d56c1f", k=0.2)
                ln(-7, 2, -6, 10, w=3, col="#ffd97c")
        for x, y, a in [(42, -12, 23), (-52, -14, -22), (6, 1, 7)]:
            with at(x, y, 1, a):
                for j in range(3):
                    for w, c in ((9, "#af340b"), (6.5, "#ffbd37"), (3, "#fff4b9")):
                        with at(j * 5, j * 5):
                            ln(
                                -30,
                                0,
                                -17,
                                -14,
                                4,
                                -18,
                                16,
                                -11,
                                25,
                                -9,
                                32,
                                -17,
                                w=w,
                                col=c,
                                k=1.2,
                                r=0.45,
                            )
        for x, y, a in [(-2, -28, -20), (66, -7, -24), (-57, 6, 11)]:
            with at(x, y, 0.9, a):
                _chili()
        for x, y, a in [
            (-41, -26, -10),
            (-12, -13, 10),
            (12, -22, 32),
            (35, 9, -25),
            (48, -26, 17),
            (-27, 10, -19),
            (16, -2, -9),
            (82, 0, 25),
        ]:
            with at(x, y, 0.87, a):
                oval(0, 0, 10, 7, "#8dcb23", 2.4, "#275016")
                oval(0, -1, 5, 3, "#446411", 0)
                ln(-5, -4, 1, -6, col="#f9ff9d", w=2)
        for x, y in ((-90, -1), (-52, -35), (38, -36), (49, 11), (-18, 17)):
            ln(x, y, x + 7, y - 2, w=3.5, col=W)
        ln(-99, 10, -95, 19, -86, 25, w=5, col=W)
    with layer("steam", p):
        for x, y in [(-47, -79), (-14, -76), (28, -78)]:
            ln(
                x,
                y,
                x + 6,
                y - 11,
                x - 2,
                y - 24,
                x + 2,
                y - 33,
                w=5,
                col=W if resting else "#ffbc68",
                r=0.75,
                k=1.44,
            )


def _chat():
    shape([-28, -13, -21, -21, 22, -20, 29, -9, 25, 13, 5, 17, -15, 25, -14, 14, -26, 9], MINT, 3, k=0.65)
    shine(-3, -2, 0.62, 4, W, 1.6)
    shine(13, -9, 0.22, 2, GOLD, 1)


def statement(p, circles=2, under_lens=False):
    with layer("card_statement", p):
        edge = [v for i in range(15) for v in (147 - i * 21, 108 - 9 * (i % 2))]
        shape([-147, -104, -51, -108, 115, -106, 147, -77, *edge, -146, -14], W, 4.7, k=0.12)
        shape([114, -105, 114, -77, 146, -77], "#ffd972", 3.6, k=0.08)
        ln(-139, -95, -139, 0, -140, 94, w=5, col="#ffe9b5")
        tag("카드 명세서", -61 if under_lens else 0, -82, 25 if under_lens else 27, "#534039")
        ln(-121, -61, -51, -60, 10 if under_lens else 124, -62, w=2.6)
        for y in (-1, 65):
            for j in range(20):
                x = -125 + j * 13
                ln(x, y, x + 5, y, col="#d69e6b", w=1.8, r=0.24)
        for j in range(19):
            x = -54 + 6 * j
            ln(x, 75, x, 92, w=4 if j % 3 else 2, r=0.2)
        # 음식과 앱 아이콘은 종이의 왼쪽 난에 인쇄한다.
        with at(-105, -30, 0.8):
            shape([-27, -1, -16, 16, 14, 16, 26, -2], RED, 3.5, k=0.71)
            oval(0, -2, 27, 8, "#f97b21", 3)
            ln(-13, -16, -10, -21, -12, -27, w=3.2, col=RED)
            ln(3, -16, 6, -22, 3, -29, w=3.2, col=RED)
            ln(10, -4, 32, -27, w=3.4)
        with at(-106, 32, 0.73):
            _chat()
        if under_lens:
            tag("마라탕", 70 if circles else 53, -61 if circles else -51, 33 if circles else 25, I, 73)
        else:
            tag("마라탕", 24, -31, 35, I, 153)
        tag("챗GPT 구독료", 23, 32, 34, I, 186)
    for j in range(circles):
        if under_lens and j == 0:
            with layer("mala_ring", p.child(70, -61, 1, -3)):
                oval(0, 0, 46, 26, None, 5, SCARLET)
            continue
        with layer(
            ("mala_ring", "subscription_ring")[j],
            p.child(23, -31 if j == 0 else 32, 1, -3 if j == 0 else -1),
        ):
            r = (73, 114)[j]
            oval(0, 0, r, 27, None, 5.8, SCARLET, r=1.28)
            ln(-r + 5, -6, -r * 0.61, -25, -5, -29, r * 0.69, -21, r - 2, -5, col=RED, w=2.2, k=1.15)
            ln(r * 0.57, 23, r * 0.92, 14, r + 5, 0, col=SCARLET, w=3)


def cart_back(p):
    with layer("basket_back", p):
        shape([-143, -20, -124, -63, 112, -66, 140, -24, 128, 28, -118, 21], "#ff9e19", 4.9, k=0.39)
        shape(
            [-133, -15, -110, -52, 103, -51, 131, -14, 115, 31, -120, 29], "#b54b10", 3, "#843817", k=0.29
        )


def cart_front(p):
    with layer("basket_front", p):
        shape([-138, -23, 140, -24, 118, 69, 104, 84, -104, 86, -121, 69], GOLD, 5.6, k=0.33)
        shape([-134, -10, 133, -10, 128, 6, -130, 8], "#ff981a", 0, k=0.22)
        ln(-117, 68, -99, 76, 90, 76, 108, 68, w=8, col="#ffae14")
        for j in range(-5, 6):
            with at(j * 20, 37, 1, 1.85 * j):
                box(0, 0, 11, 62, 5, "#d7690e", 2.5, "#934619")
                ln(-6, -20, -6, 24, col="#fff27d", w=2.8)
        box(0, -24, 299, 30, 10, "#ffcb18", 5.4)
        ln(-136, -32, -58, -33, 129, -32, w=5, col="#fff9ae")
        for x in (-121, 121):
            oval(x, -24, 9, 9, BLUE, 3.3)
            dot(x - 2, -27, 2.6, W)


def _icon(name):
    if name == "chat_subscription":
        _chat()
    elif name == "meal_kit":
        shape([-29, -6, 30, -6, 24, 21, -22, 21], MINT, 3.8, k=0.28)
        oval(-11, -11, 11, 10, "#ff633c", 2.8)
        with at(11, -6, 0.59, 25):
            _greens()
        box(0, -4, 66, 10, 4, P, 3)
        ln(-12, 10, 12, 10, col=W, w=5)
    elif name == "ev_charge":
        box(0, 0, 38, 50, 7, BLUE, 3.8)
        ln(17, 10, 28, 16, 30, -8, w=4)
        ln(26, -7, 26, -14, 32, -14, 32, -7, w=4)
        shape([6, -19, -13, 3, -2, 3, -6, 18, 13, -5, 2, -5], GOLD, 1.8, k=0.09)
    elif name == "bracken":
        for x, a in ((0, -24), (-12, 12), (6, 23)):
            with at(x, 0, 0.92, a):
                for w, col in ((10, I), (5, "#72bd24")):
                    ln(-3, 23, -5, -10, 0, -23, 10, -21, 12, -11, 6, -9, w=w, col=col, k=1.23)
    elif name == "butane":
        box(0, -22, 11, 12, 3, BLUE, 2)
        box(0, 0, 28, 44, 6, RED, 3.4)
        box(0, 1, 29, 23, 1, W, 2)
        shape([-7, 6, 3, -9, 9, 5], RED, 0, k=0.45)
    else:
        raise ValueError(name)


def placard(p, name, label, width=237, out=False):
    with layer(name, p):
        box(0, 3, width, 58, 12, "#fa7644" if out else MINT, 4.6)
        box(0, -2, width, 54, 11, "#fff0d8" if out else W, 3.9)
        with at(-width / 2 + 30, -2, 0.69):
            _icon(name)
        tag(label, 23, -1, 31, I, width - 76)


def phone(p):
    with layer("delivery_app", p):
        box(0, 0, 105, 166, 18, "#493535", 5)
        box(0, 0, 90, 150, 13, "#85eedc", 2)
        box(0, -70, 38, 9, 5, I, 0)
        # 뚜껑 달린 배달 그릇
        shape([-31, -15, 0, -44, 31, -16, 22, -7, -23, -6], RED, 3.5, k=0.78)
        dot(0, -46, 6)
        ln(-34, -10, 34, -10, w=8)
        ln(-28, -10, 30, -10, w=4, col=W)
        ln(-15, -30, -9, -35, col=W, w=5)
        tag("배달", 0, 22, 34)
        ln(-11, 59, 11, 59, w=4)


def rent(p):
    with layer("rent_notice", p):
        shape([-69, -78, 48, -78, 69, -56, 69, 73, -68, 74], "#ff5742", 4.6, k=0.2)
        shape([46, -77, 47, -56, 68, -55], W, 2.9, k=0.17)
        box(0, -36, 43, 37, 3, W, 3.6)
        shape([-33, -43, 0, -69, 33, -43, 26, -36, 0, -54, -26, -36], GOLD, 3.4, k=0.21)
        box(1, -27, 11, 15, 1, BLUE, 2)
        tag("월세", 0, 9, 41, W, 120)
        for j in (0, 1):
            ln(-48, 31 + j * 13, 39, 31 + j * 13, w=3, col="#ffbd99")


def contents(p):
    """숫자판 뒤 바구니에서 보이는 세 물건. 윗단에만 품목명을 적는다."""
    with layer("subscription_slip", p.child(-100, -60, 1, -6)):
        box(0, 0, 114, 74, 6, W, 4)
        box(0, -30, 117, 16, 5, MINT, 3.5)
        tag("구독료", 0, -3, 30)
    with layer("rent_notice", p.child(105, -65, 1, 8)):
        box(0, 0, 103, 77, 6, "#ffea93", 3.8)
        shape([-33, -21, 0, -45, 34, -21, 27, -15, 0, -33, -27, -15], RED, 3, k=0.2)
        tag("월세", -5, -3, 29)
    with layer("delivery_app", p.child(0, -51, 1, 3)):
        box(0, 0, 103, 106, 14, "#39241b", 4.5)
        box(0, 0, 90, 92, 10, "#8beed9", 2.5)
        ln(-14, -40, 14, -40, w=7)
        tag("배달", 0, -15, 32)


def resting_lens(p):
    """왜콩이 첫 장면의 돋보기를 내려놓은 자리."""
    with layer("resting_lens", p):
        oval(-1, 17, 86, 31, "#c58250", 0)
        ln(47, 18, 151, 37, w=27, col="#c58250")
        ln(45, 11, 151, 30, w=29)
        ln(45, 9, 151, 28, w=18, col="#ad4b25")
        ln(78, 10, 143, 22, w=4, col="#ff9762")
        with at(71, 12, 1, 12):
            box(0, 0, 16, 28, 4, GOLD, 3.4)
        oval(0, 8, 72, 30, "#38a6d4", 5)
        oval(0, 0, 72, 30, "#9fe4ff", 5)
        oval(0, 0, 58, 20, "#ffe7b4", 3.7)
        ln(-43, 3, -36, -4, -19, -9, w=5, col=W, k=1.2)
        ln(-23, 6, -8, -3, 0, -5, w=3, col=W)
        ln(7, -25, 27, -23, 47, -18, w=4, col=W)
        shine(59, -25, 0.69, 4, W, 3.5)


def tent(p, music):
    with layer("music_tag" if music else "play_tag", p):
        shape([-44, -50, -30, -68, 42, -69, 63, 59, -40, 58], "#ffa927", 4.5, k=0.16)
        shape([-47, -58, -34, -71, 40, -69, 52, -56, 43, 61, -56, 63], W, 4.5, k=0.25)
        dot(1, -57, 5)
        if music:
            ln(-27, -9, -26, -26, -9, -40, 12, -39, 26, -25, 27, -8, w=8, k=1.15)
            for d in (-1, 1):
                box(24 * d, -7, 17, 30, 7, GOLD, 3.7)
        else:
            box(0, -16, 75, 53, 13, "#ff503b", 3.9)
            shape([-8, -32, -8, 0, 16, -16], W, 0, k=0.22)
        tag("구독료", -4, 35, 28, I, 88)
        box(-4, 63, 116, 9, 4, "#ffae26", 3.2)


def top_bowl(p):
    """첫 식탁의 국물. 탑뷰에서 면과 건더기를 겹치고 참깨를 마지막에 올린다."""
    with layer("mala_top", p):
        oval(6, 12, 108, 107, "#c58045", 0)
        oval(0, 0, 107, 106, W, 5.4)
        oval(0, 0, 98, 97, "#8edce6", 3)
        oval(0, 0, 90, 89, W, 2.6)
        oval(0, 0, 84, 83, "#eb3919", 2.7, "#9b2c1a")
        rng = Random(3801)
        for _ in range(74):
            a, r = rng.random() * 2 * pi, 77 * rng.random() ** 0.5
            oval(
                r * cos(a),
                r * sin(a),
                rng.uniform(3, 9),
                4,
                rng.choice(("#ff8922", "#ffad26", "#b82719")),
                0,
                a=a * 57,
            )
        for x, y, a in ((-35, 28, 18), (17, -45, -20), (28, 40, 156)):
            with at(x, y, 0.9, a):
                for j in range(4):
                    with at(0, j * 7):
                        for w, c in ((9, "#b33411"), (5.8, "#fff4bd")):
                            ln(-36, 0, -17, -13, 8, 1, 28, 0, 42, -18, w=w, col=c, k=1.35, r=0.35)
        for x, y, a in ((-46, -25, -33), (40, 6, 39)):
            with at(x, y, 1.12, a):
                _greens()
        for x, y, a in ((-15, -7, -18), (12, 13, 28), (-36, -50, 13)):
            with at(x, y, 1, a):
                box(0, 0, 26, 25, 4, "#fff2bd", 2.6, "#973a0e")
                ln(-9, 8, 8, 8, 9, -5, col="#ffc449", w=5)
        for x, y, a in ((17, -24, -8), (-42, 17, 55)):
            with at(x, y, 1, a):
                _chili()
        for x, y, a in (
            (-8, 44, 12),
            (-3, -30, 44),
            (49, -34, -35),
            (-59, 4, 33),
            (25, 54, 18),
            (35, 19, -6),
        ):
            oval(x, y, 12, 8, "#88c124", 2.6, "#335415", a=a)
            oval(x, y, 6, 3, "#38580c", 0, a=a)
        for _ in range(31):
            a, r = rng.random() * 2 * pi, rng.uniform(12, 77)
            oval(r * cos(a), r * sin(a), 3.7, 1.8, "#fff8bd", 0, a=rng.randint(1, 180))
    with layer("steam", p):
        for x in (-49, -10, 24):
            ln(x, -66, x - 5, -85, x + 5, -102, x, -122, w=6, col=W, k=1.52)


def utensils(p):
    with layer("utensils", p):
        for y in (0, 17):
            shape([-91, y - 3, 86, y - 6, 87, y + 6, -91, y + 3], "#ae4829", 3.1, k=0.14)
            ln(49, y, 74, y, w=6, col=RED)
            ln(64, y - 4, 64, y + 4, w=4, col=GOLD)
        with at(0, 52, 1, -3):
            for col, w in ((I, 18), ("#b9dfea", 11)):
                ln(-47, 3, 91, 0, col=col, w=w)
            oval(-57, 3, 32, 21, "#b9dfea", 3.6)
            ln(-80, 2, -65, -10, -45, -9, w=5, col=W)


def close_bill(p, written=1, splash=1):
    """종이 아래쪽은 프레임 밖으로 나간다. 마지막 원호의 끝이 펜촉 원점이다."""
    with layer("card_statement", p):
        shape([-245, -149, 309, -149, 321, 575, -244, 571], P, 5, k=0.03)
        ln(-232, -138, -231, 42, -229, 492, w=7, col="#ffdd9b")
        tag("카드 명세서", -14, -119, 39)
        ln(-206, -90, 213, -92, w=4.5)
        for y in (27, 145):
            for j in range(22):
                x = -204 + j * 20
                ln(x, y, x + 9, y, w=2.5, col="#cc9254")
        tag("마라탕", -20, -32, 56)
        tag("챗GPT 구독료", -11, 84, 53, I, 315)
        with at(-170, -35, 0.92):
            shape([-26, 0, 26, 0, 18, 17, -18, 17], RED, 3.5, k=0.45)
            oval(0, 0, 26, 8, "#ff9331", 3.5)
            ln(6, 0, 32, -24, w=3.7)
        for j in range(26):
            x = -54 + 9 * j
            ln(x, 173, x, 220, w=(7, 4, 3, 5)[j % 4], r=0.2)
    with layer("mala_ring", p):
        oval(-18, -34, 112, 47, None, 7.7, SCARLET, a=-3)
        ln(-126, -44, -48, -78, 55, -81, 103, -50, col=RED, w=4, k=1.19)
    with layer("subscription_ring", p):
        # 보이는 호와 펜촉이 같은 타원 위에서 만난다.
        def point(j):
            angle = (j - 24) * pi / 16
            return -10 + 184 * cos(angle), 84 + 51 * sin(angle)

        stop = 24 * written
        arc = [v for j in range(int(stop) + 1) for v in point(j)]
        if stop > int(stop):
            arc.extend(point(stop))
        if stop > 0:
            ln(*arc, w=8.7, col=SCARLET)
    with layer("ink_drops", p):
        dot(174, 84, 8 * splash, SCARLET)
        for x, y, r in [(184, 99, 4), (199, 87, 3), (191, 106, 2.6)]:
            dot(174 + (x - 174) * splash, 84 + (y - 84) * splash, r * splash, RED)
    return p.point(*point(stop))


def trolley(p, pull=False, spin=0):
    """같은 철망 카트. 마트에서는 손잡이가 있는 쪽을 화면 오른쪽으로 돌린다."""
    with layer("axle", p):
        for col, w in ((I, 16), ("#94cde0", 9)):
            ln(-119, 3, -92, 80, 107, 80, 121, 13, w=w, col=col, k=0.13)
    for x, name in ((-94, "wheel_left"), (94, "wheel_right")):
        with layer(name, p.child(x, 99, a=spin)):
            oval(0, 0, 24, 24, RED, 5)
            oval(0, 0, 11, 11, P, 3.5)
            dot(0, 0, 4)
            ln(-16, -5, -9, -13, -3, -15, w=3, col=W)
    with layer("basket_handle", p), at(0, 0, -1 if pull else 1, 0, 1):
        for c, w in ((I, 18), ("#8fcce7", 10)):
            ln(-110, 34, -143, -79, -165, -99, -279 if pull else -188, -99, w=w, col=c, k=0.3)
        box(-217 if pull else -174, -99, 144 if pull else 53, 26, 11, CORAL, 5)
    with layer("basket_front", p):
        shape([-143, -54, 145, -54, 121, 56, -118, 55], "#ffcc18", 5.5, k=0.11)
        for j in range(10):
            with at((j - 4.5) * 25, 1, 1, (j - 4.5) * 2.2):
                for y in (-29, 2, 32):
                    box(0, y, 16, 21, 3, "#e77c20", 2.8, "#a45213")
        for y, w in ((-54, 302), (53, 252)):
            box(0, y, w, 17, 7, GOLD, 5)
            ln(-w / 2 + 9, y - 3, w * 0.37, y - 4, w=4, col="#fff9a7")
    with layer("basket_sign", p):
        box(0, 1, 190, 81, 12, "#155eb1", 5)
        box(0, -3, 186, 77, 10, BLUE, 2.5)
        tag("소비자물가", 0, -18, 36, W, 174)
        tag("바구니", 0, 18, 37, "#fff582", 164)


def dust(p):
    with layer("dust", p):
        for x, y, s in [(-141, 96, 1), (-188, 83, 0.65), (-219, 103, 0.44)]:
            with at(x, y, s):
                shape(
                    [24, 4, 15, -7, 1, -8, -12, -21, -27, -16, -30, -3, -39, 10, -24, 19, 3, 15],
                    W,
                    3.4,
                    k=1.05,
                )
        for x, y, l in ((-142, -34, 96), (-146, -10, 72), (-135, 34, 110), (-139, 59, 68)):
            ln(x, y, x - l, y - 6, w=4)


def item_card(p, name, lines, *, stand=False):
    """부채꼴로 들었던 품목을 같은 색의 받침에 세운다."""
    colour = {"meal_kit": MINT, "ev_charge": "#6bbffc", "chat_subscription": GOLD}[name]
    with layer(name, p):
        if stand:
            oval(3, 96, 47, 9, "#cb7f40", 0)
            box(0, 72, 14, 38, 3, "#df9554", 4)
            box(0, 89, 72, 15, 5, colour, 4)
        else:
            box(0, 98, 21, 96, 6, "#ffba5a", 4)
        box(0, 5, 104, 146, 13, colour, 4.7)
        box(0, 0, 104, 141, 13, W, 4.2)
        oval(0, -31, 32, 29, colour, 0)
        with at(0, -30, 0.84):
            _icon(name)
        for j, t in enumerate(lines):
            tag(t, 0, 34 if len(lines) == 1 else 19 + j * 29, 28, I, 96)


def market():
    with layer("background"):
        ink.bg("#aee6f2")
        for x, y, s in ((34, 199, 0.81), (488, 115, 1.08), (362, 193, 0.56)):
            with at(x, y, s):
                shape(
                    [
                        -74,
                        14,
                        -79,
                        -7,
                        -53,
                        -22,
                        -35,
                        -20,
                        -11,
                        -53,
                        19,
                        -51,
                        32,
                        -32,
                        63,
                        -25,
                        79,
                        4,
                        56,
                        15,
                        -24,
                        18,
                    ],
                    W,
                    2.9,
                    k=1.24,
                )
        shape([38, 260, 483, 255, 512, 624, 14, 624], "#fff1c9", 4.5, k=0.04)
        for x in (106, 255, 404):
            box(x, 485, 135, 264, 4, "#87d2d7", 4.5)
            ln(x - 47, 483, x + 54, 393, w=12, col="#c7f6f0")
            ln(x - 43, 522, x + 52, 433, w=5, col="#c7f6f0")
            ln(x - 55, 583, x + 54, 582, w=4, col="#479ea7")
            box(x + 46, 508, 11, 60, 4, W, 3)
        for x in (10, 470):
            box(x, 576, 103, 84, 4, "#eca65b", 4)
            ln(x - 40, 559, x + 40, 558, w=3, col="#aa6034")
            for j in range(3):
                oval(x + 26 * j - 25, 537, 16, 16, RED if j % 2 else GOLD, 2.5)
                ln(x + 26 * j - 25, 521, x + 26 * j - 20, 513, w=5, col=TEAL)
            box(x, 557, 107, 24, 3, "#ffca75", 3.5)
        box(270, 793, 670, 355, 0, "#f4d5a1", 4.5)
        for y in (719, 889):
            ln(-5, y, 548, y - 6, w=3, col="#e0b67a")
        for x in (-21, 173, 422, 616):
            ln(x, 620, x + (x - 240) * 0.56, 960, w=3, col="#e0b67a")
        oval(225, 692, 217, 17, "#dfac71", 0)
    with layer("store_sign"):
        box(242, 266, 405, 85, 13, W, 5)
        tag("물가 바구니", 240, 264, 58, I, 347)
    with layer("awning"):
        for j in range(9):
            with at(54 + j * 52, 308):
                c = RED if j % 2 == 0 else W
                dx = (j - 4) * 3
                shape(
                    [-26, 0, 26, 0, 28 + dx, 54, 24 + dx, 71, dx, 80, -23 + dx, 74, -28 + dx, 53],
                    c,
                    3.8,
                    k=0.21,
                )
                ln(-24 + dx, 53, 22 + dx, 54, w=3, col="#c73b23" if j % 2 == 0 else "#e9c9ad")


def basket_interior():
    """바닥 가까이에서 둥글게 휜 격자와 입구를 본다."""
    with layer("background"):
        ink.bg("#ffa925")
        for i in range(30):
            a = 2 * pi * i / 30
            x, y = 257 + 496 * cos(a), 422 + 677 * sin(a)
            ln(257, 422, x, y, w=39)
            ln(257, 422, x, y, w=30, col="#ffdd44")
        for r in (377, 331, 286, 238):
            for w, c in ((26, I), (18, GOLD)):
                oval(257, 422, r, r * 1.31, None, w, c)
        oval(257, 422, 228, 295, "#cff8e6", 7)
        ln(72, 241, 174, 165, 269, 144, 418, 219, col="#fff190", w=8)
    with layer("ribbon"), at(450, 309, 1, 29):
        for d in (-1, 1):
            with at(0, 0, d, 0, 1):
                shape([0, 1, 6, 53, 21, 44, 35, 54, 29, 10], CORAL, 3, k=0.1)
                shape([0, 3, 29, -26, 42, -19, 36, 8, 4, 13], RED, 3, k=0.72)
        box(0, 0, 23, 24, 7, GOLD, 3)
    with layer("basket_floor"):
        shape([-11, 650, 75, 731, 257, 763, 456, 718, 556, 653, 560, 975, -16, 970], "#e69d43", 6, k=0.55)
        for y in (796, 877, 938):
            ln(-8, y - 26, 260, y, 548, y - 32, w=4, col="#ae691d")


def display_wall():
    with layer("background"):
        ink.bg("#b6f0dd")
        for y in (171, 293, 540, 815):
            for j in range(12):
                x = 49 * j
                c = ("#ef7350", "#7bc3e7", "#ffc241", "#56c6a0", "#ff9a78")[j % 5]
                with at(x, y, 1):
                    if j % 3 == 1:
                        shape(
                            [-18, 0, -17, -54, -9, -69, -10, -86, 9, -86, 10, -68, 18, -56, 18, 0],
                            c,
                            2.6,
                            k=0.3,
                        )
                        box(0, -87, 25, 12, 4, W, 2.8)
                    elif j % 3 == 0:
                        box(0, -34, 43, 69, 5, c, 2.9)
                        oval(0, -67, 21, 6, W, 2.6)
                    else:
                        box(0, -42, 41, 85, 2, c, 2.7)
                        ln(-18, -72, 18, -72, col=W, w=4)
                    box(0, -31, 34, 27, 3, "#fff3cc", 0)
                    dot(0, -31, 9, c)
            box(270, y + 9, 600, 22, 2, "#57bea9", 3.4)
            ln(0, y + 4, 545, y + 5, col="#a8f2ce", w=5)
        box(265, 741, 592, 420, 0, "#85d4c0", 0)
        for x in (34, 224, 416):
            ln(x, 529, x, 966, w=3, col="#59b39f")


def shelf(p):
    with layer("shelf", p):
        shape([-62, -111, 295, -110, 349, 3, -53, 3], "#ffce84", 4.9, k=0.04)
        for x, y in ((20, -40), (82, -18), (185, -74), (255, -32)):
            ln(x, y, x + 59, y + 1, w=2.6, col="#be7342")
        shape([-52, 0, 349, 0, 351, 64, -48, 69], "#d57839", 4.7, k=0.04)
        ln(-22, 12, 337, 12, w=6, col="#ffb45b")
    with layer("price_rail", p):
        box(151, 36, 392, 37, 4, "#fff2cb", 4.6)
        for x in (51, 157, 265):
            box(x, 36, 76, 30, 3, GOLD, 3)
            for j in range(9):
                ln(x - 26 + 6 * j, 29, x - 26 + 6 * j, 43, w=2 + j % 3, r=0.2)


def payment_roll(p, length=1):
    # 접힌 뒷면, 긴 앞면을 나눠 바닥에 내려앉는 끝과 바구니 입구를 연결한다.
    def curl(xy):
        # 인쇄된 머리 부분의 글자는 그대로 두고 접힌 꼬리만 풀어 준다.
        pts = []
        for x, y in zip(xy[::2], xy[1::2]):
            tail = max(0, y - 85)
            pts.extend((x + (1 - length) * min(74, tail * 0.8), y - tail * (1 - length)))
        return pts

    with layer("paper_loop", p):
        shape(
            curl([-52, 123, -82, 116, -130, 148, -143, 173, -135, 191, -45, 197, 8, 166, 10, 143]),
            "#ffc46b",
            4,
            k=0.56,
        )
    with layer("subscription_slip", p):
        shape(
            curl(
                [
                    -51,
                    -37,
                    27,
                    -48,
                    52,
                    -34,
                    69,
                    42,
                    56,
                    98,
                    25,
                    140,
                    -18,
                    156,
                    -88,
                    148,
                    -110,
                    165,
                    -96,
                    183,
                    -46,
                    189,
                    -50,
                    199,
                    -42,
                    206,
                    -48,
                    216,
                    -42,
                    225,
                    -92,
                    224,
                    -130,
                    207,
                    -144,
                    185,
                    -135,
                    151,
                    -104,
                    117,
                    -69,
                    103,
                    -38,
                    105,
                    -31,
                    83,
                    -37,
                    35,
                ]
            ),
            W,
            4.4,
            k=0.45,
        )
        with at(12, 34, 1, -6):
            tag("자동결제", 0, -27, 21, TEAL, 77)
            tag("구독료", 0, 5, 28, I, 79)
            ln(-35, 24, 33, 23, col=RED, w=4)
            for y in (37, 48):
                ln(-34, y, 23, y - 1, w=3.2, col="#b79375")
        for x, y in ((-93, 110), (-76, 108), (-57, 110), (-38, 111), (-20, 112)):
            ln(*curl([x, y, x - 5, y + 27]), w=3, col="#ad8263")
        ln(*curl([-128, 188, -109, 205, -79, 208]), w=3, col="#ad8263")


def house():
    box(0, 0, 50, 38, 4, "#ffdf92", 4)
    shape([-36, -11, 0, -39, 36, -11, 29, -4, 0, -24, -29, -4], CORAL, 4, k=0.15)
    box(-6, 8, 12, 21, 1, "#4291d8", 2.6)
    box(11, 1, 11, 10, 1, W, 2.4)


def wall_chart(p, offset=0):
    with layer("rent_guide", p):
        shape([-147, -191, 149, -235, 147, 241, -146, 203], W, 4.3, k=0.05)
        for x, y, a in ((-141, -186, -40), (144, -225, 31), (-142, 196, 29), (141, 228, -40)):
            with at(x, y, 1, a):
                box(0, 0, 82, 26, 2, "#ffd263", 2.5, "#c88a25")
                for u in (-28, -10, 8, 26):
                    ln(u, -11, u + 12, 11, col="#fff1ac", w=5)
        for j in range(6):
            ln(-114, 134 - 44 * j, 124, 147 - 50 * j, w=2.2, col="#c1dada")
        for x, h in ((-85, 95), (-30, 125)):
            box(x, 139 - h / 2, 44, h, 4, "#bdced1", 3.8)
            for u in (-12, 1, 14):
                ln(x + u, 129, x + u, 150 - h, w=2.7, col="#8faeb5")
        ln(-116, -119, -117, 138, 120, 148, w=4, k=0.05)
        with at(-71, -63, 0.95):
            house()
        with at(-27, -29, 0.81, -38):
            ln(0, 0, 0, 41, 13, 41, w=14, k=0.05)
            ln(0, 0, 0, 41, 13, 41, w=7, k=0.05, col=GOLD)
            oval(0, 0, 15, 15, GOLD, 3.7)
            dot(0, 0, 6, W)
    with layer("board_title", p):
        tag("전월세 비중", 0, -158, 44, I, 216, -7)
        ln(-95, -124, 99, -145, w=6, col=GOLD)
    with layer("rent_weight", p):
        shape([23, 143, 22, -22 + offset, 101, -28 + offset, 101, 146], CORAL, 4.3, k=0.04)
        for x in (34, 53, 72, 91):
            ln(x, -12 + offset, x, 134, w=4, col="#ea4020")
        box(53, 80 + 0.27 * offset, 109, 48, 8, "#ffeb87", 4)
        tag("전월세", 49, 80 + 0.27 * offset, 32, I, 93)
    with layer("rent_arrow", p.child(0, offset)):
        shape([44, -33, 44, -76, 14, -76, 62, -129, 109, -77, 79, -77, 79, -33], RED, 4, k=0.07)
        ln(41, -87, 61, -109, 79, -90, w=4, col="#ffc588")


def calendar(p, flip=1):
    with layer("calendar", p):
        box(0, 0, 143, 133, 15, "#ffb331", 5)
        box(0, -7, 143, 127, 11, W, 4)
        box(0, -51, 143, 39, 9, RED, 4)
        for x in (-42, 42):
            dot(x, -51, 9)
            box(x, -70, 13, 41, 6, P, 3)
        tag("11월", 0, 8, 46, I, 107)
    with layer("turned_page", p):
        if flip < 1:
            # 위쪽 철심을 축으로 앞장이 들렸다가 뒷면을 보이며 넘어간다.
            h = 96 * cos(pi * flip)
            if h < 0:
                h *= 0.62
            shape([-68, -30, 68, -30, 66, -30 + h, -65, -30 + h], W if h > 0 else "#ffdc89", 3, k=0.04)
            for pos in (0.26, 0.48, 0.70):
                ln(-43, -30 + pos * h, 37, -30 + pos * h, w=2.6, col="#edb578")
        ink.c.translate(0, -12 * sin(pi * flip))
        shape([-68, 30, -20, 42, 24, 37, 57, 18, 70, 2, 69, 35, 46, 62, -66, 58], W, 3.4, k=0.42)
        shape([19, 40, 47, 30, 70, 1, 67, 32, 49, 57], "#ffdb68", 3, k=0.35)


def november(p, reveal=1, ask=1):
    with layer("november_board", p):
        box(0, 10, 384, 306, 26, "#ffb53c", 6)
        box(0, 0, 384, 305, 24, P, 5)
        ln(-157, -67, 0, -64, 157, -68, w=4)
        ln(-156, 120, 150, 121, w=4)
    with layer("board_title", p):
        tag("11월 소비자물가", 0, -105, 47, I, 324)
    with layer("rate_before", p), at(-77 * (1 - reveal), 118 * (1 - reveal), reveal):
        box(-77, 79, 119, 77, 6, "#51a7ee", 4)
        for x in range(-120, -25, 21):
            ln(x, 50, x, 109, col=BLUE, w=5)
        tag("2.7%", -76, -9, 60, "#115bb6", 152)
    with layer("question", p):
        for j in range(6):
            y = -30 + j * 25
            for x in (26, 142):
                ln(x, y, x, y + 12, w=4, col=TEAL)
        for j in range(5):
            x = 27 + 24 * j
            ln(x, -37, x + 11, -37, w=4, col=TEAL)
        tag("?", 84, 43, 106 * ask, RED)


def rate_step(p, rise=1):
    with layer("november_board", p):
        box(0, 7, 397, 181, 17, "#ff9838", 5.6)
        box(0, 0, 397, 179, 15, W, 5.2)
        for x in (-151, -126, 126, 151):
            dot(x, -73, 8)
            box(x, -86, 12, 33, 6, "#8fdced", 3.7)
        ln(-185, -25, 0, -27, 184, -25, w=3)
    with layer("board_title", p):
        tag("11월 소비자물가 상승률", 0, -52, 34, I, 337)
    with layer("rate_before", p):
        box(-99, 64, 144, 25, 5, "#55a7f5", 3.8)
        tag("2.7%", -99, 18, 61, "#1263ba", 142)
    with layer("rate_after", p), at(95 * (1 - rise), 76 * (1 - rise), rise):
        box(95, 55, 158, 43, 5, "#ff6148", 3.8)
        txt("2.8%", 95, 3, 70, SCARLET, font=1, border=1.2, bcl=SCARLET, mw=150)
        for j in range(6):
            x = 28 + j * 25
            ln(x, 45, x + 9, 65, w=5, col="#e63928")
    with layer("rate_arrow", p.child(-6, 21, 0.92 * rise, -35 * rise)):
        shape([-25, -7, 1, -7, 1, -21, 28, 0, 1, 21, 1, 7, -25, 7], GOLD, 3.9, k=0.13)


def finished_bowl(p):
    with layer("malatang", p):
        oval(5, 79, 102, 16, "#c98448", 0)
        box(0, 70, 89, 19, 7, P, 5)
        shape([-113, -9, -89, 32, -43, 66, 44, 66, 90, 34, 114, -8], RED, 5.8, k=0.92)
        ln(-92, 23, -47, 44, 8, 49, 71, 37, 92, 21, w=7, col="#ffe383")
        oval(0, -9, 115, 45, W, 5.6)
        oval(0, -8, 103, 34, "#ffdfaa", 3.8)
        oval(-3, 4, 68, 19, "#ed5527", 2.2, "#ac4117")
        for x, y in ((-58, -10), (32, -25), (75, -8), (-33, 3), (6, 10), (15, 0)):
            oval(x, y, 8, 4, "#ffa227", 0)
        with at(-22, 3, 0.9):
            _chili()
    with layer("spoon", p):
        for w, c in [(21, I), (13, "#b6dbef")]:
            ln(17, 1, 62, -106, w=w, col=c)
        oval(8, 1, 28, 14, "#b6dbef", 3.8, a=-21)
        ln(41, -56, 57, -97, w=4, col=W)


def paper_plane(p):
    with layer("card_statement", p):
        shape([-165, -175, 183, -175, 589, 487, -542, 487], P, 5, k=0.025)
        for y in (-38, 107):
            for j in range(-11, 12):
                x = j * 24
                ln(x, y, x + 11, y, w=2.6, col="#d4995b")
    with layer("subscription_line", p):
        tag("챗GPT 구독료", 0, 37, 52, I, 350)

    with layer("subscription_ring", p):
        oval(0, 36, 201, 55, None, 8, SCARLET, a=-2)
        ln(-192, 14, -88, -19, 79, -22, 169, -4, 206, 18, w=4, col=RED, k=1.2)


def pendant():
    with layer("pendant"):
        ln(360, -4, 360, 197, w=7)
        oval(360, 245, 103, 94, "#ffe7a1", 0)
        oval(360, 245, 69, 68, "#fff4ad", 0)
        box(360, 183, 39, 55, 9, "#974421", 4)
        shape([287, 242, 306, 200, 332, 175, 388, 175, 414, 203, 433, 242], "#ff8939", 5, k=0.38)
        ln(312, 216, 325, 196, 342, 188, w=6, col="#ffce6b")
        oval(360, 242, 74, 14, "#ffcc62", 4)
        oval(360, 248, 26, 23, "#fffedc", 4)
        for x, y, a in [(305, 270, 36), (424, 265, -36), (359, 283, -3)]:
            with at(x, y, 1, a):
                ln(0, 0, 0, 16, w=5, col="#fda419")
