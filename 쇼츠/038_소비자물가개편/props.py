"""038의 소품 원화. 숫자, 펜 자국, 앞뒤로 겹치는 물건도 각기 다른 판에 그린다."""

from math import cos, sin, pi
from random import Random

from drawing import (
    BLUE,
    GOLD,
    I,
    MINT,
    P,
    RED,
    TEAL,
    W,
    layer,
    tag,
)
from tools.handdrawn_v3.ink import at, box, dot, ln, oval, shape, shine, txt

SCARLET = "#ea2b12"


def lens(p):
    with layer("magnifier", p):
        ln(0, 58, 0, 129, w=30)
        ln(0, 58, 0, 127, w=20, col="#ad4b25")
        ln(-4, 72, -4, 117, w=4.6, col="#ff9762")
        box(0, 68, 28, 16, 4, GOLD, 4)
        oval(0, 0, 60, 60, None, 20)
        oval(0, 0, 60, 60, None, 10, "#94dff5")
        ln(-43, -8, -32, -28, -14, -40, w=6, col="#a3e5f9")
        ln(25, 34, 35, 26, 41, 15, w=4, col="#ace7f8")
        ln(-49, -34, -34, -49, -7, -59, w=5, col=W, r=0.5)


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
                            ln(-30, 0, -17, -14, 4, -18, 16, -11, 25, -9, 32, -17, w=w, col=c, k=1.2, r=0.45)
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


def statement(p, circles=2):
    with layer("card_statement", p):
        edge = [v for i in range(15) for v in (147 - i * 21, 108 - 9 * (i % 2))]
        shape([-147, -104, -51, -108, 115, -106, 147, -77, *edge, -146, -14], W, 4.7, k=0.12)
        shape([114, -105, 114, -77, 146, -77], "#ffd972", 3.6, k=0.08)
        ln(-139, -95, -139, 0, -140, 94, w=5, col="#ffe9b5")
        tag("카드 명세서", 0, -82, 27, "#534039")
        ln(-121, -61, -4, -60, 124, -62, w=2.6)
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
        tag("마라탕", 24, -31, 35, I, 153)
        tag("챗GPT 구독료", 23, 32, 34, I, 193)
    for j in range(circles):
        with layer(
            ("mala_ring", "subscription_ring")[j], p.child(23, -31 if j == 0 else 32, 1, -3 if j == 0 else -1)
        ):
            r = (73, 109)[j]
            oval(0, 0, r, 27, None, 5.8, SCARLET, r=1.28)
            ln(-r + 5, -6, -r * 0.61, -25, -5, -29, r * 0.69, -21, r - 2, -5, col=RED, w=2.2, k=1.15)
            ln(r * 0.57, 23, r * 0.92, 14, r + 5, 0, col=SCARLET, w=3)


def cart_back(p, handle=False):
    with layer("basket_back", p):
        shape([-143, -20, -124, -63, 112, -66, 140, -24, 128, 28, -118, 21], "#ff9e19", 4.9, k=0.39)
        shape([-133, -15, -110, -52, 103, -51, 131, -14, 115, 31, -120, 29], "#b54b10", 3, "#843817", k=0.29)
        for x in (-81, 81):
            ln(x, 76, x, 104, w=17)
            oval(x, 111, 20, 20, I, 3.4)
            dot(x, 111, 10, W)
            dot(x, 111, 5, "#ff9c14")
    if handle:
        with layer("basket_handle", p):
            for c, w in ((I, 23), ("#49c2ff", 12)):
                ln(-111, -30, -88, -125, -67, -143, 65, -143, 90, -124, 113, -26, w=w, col=c)
            box(0, -143, 111, 27, 12, BLUE, 4.8)
            ln(-43, -149, 25, -150, w=4, col="#94ebff")


def cart_front(p, sign="tall"):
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
    if sign:
        if sign == "short":
            with layer("basket_sign", p.child(0, 15)):
                box(0, 0, 235, 43, 9, BLUE, 4.5)
                tag("소비자물가 바구니", 0, 0, 28, W, 219)
        else:
            with layer("basket_sign", p.child(0, 31, 1, -1)):
                box(0, 0, 214, 76, 11, BLUE, 4.5)
                tag("소비자물가", 0, -15, 34, W, 191)
                tag("바구니", 0, 17, 34, "#fff78d", 167)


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
                for w, col in ((10, I), (5, "#ba6a29")):
                    ln(-3, 23, -5, -10, 0, -23, 10, -21, 12, -11, 6, -9, w=w, col=col, k=1.23)
    elif name == "butane":
        box(0, -22, 11, 12, 3, BLUE, 2)
        box(0, 0, 28, 44, 6, W, 3.4)
        box(0, 1, 29, 23, 1, RED, 2)
        shape([-7, 6, 3, -9, 9, 5], GOLD, 0, k=0.45)
    else:
        raise ValueError(name)


def placard(p, name, label, width=237, out=False):
    with layer(name, p):
        box(0, 3, width, 58, 12, "#fa7644" if out else MINT, 4.6)
        box(0, -2, width, 54, 11, "#fff0d8" if out else W, 3.9)
        with at(-width / 2 + 30, -2, 0.69):
            _icon(name)
        tag(label, 23, -1, 31, I, width - 76)


def subscription(p):
    with layer("subscription_slip", p):
        shape([-76, -69, 70, -68, 76, -47, 78, 71, -60, 69, -77, 52], W, 4.7, k=0.15)
        shape([-78, -64, -69, -80, 66, -78, 75, -63, 72, -52, -76, -52], "#b9efda", 3.4, k=0.5)
        tag("자동결제", 0, -31, 25, TEAL)
        tag("구독료", 0, 3, 36)
        ln(-56, 25, 0, 22, 55, 23, w=6, col=RED)
        for y in (38, 51):
            ln(-55, y, 40, y, w=3, col="#c18954")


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
        shape([-69, -78, 48, -78, 69, -56, 69, 73, -68, 74], "#ffeb9d", 4.6, k=0.2)
        shape([46, -77, 47, -56, 68, -55], W, 2.9, k=0.17)
        box(0, -36, 43, 37, 3, W, 3.6)
        shape([-33, -43, 0, -69, 33, -43, 26, -36, 0, -54, -26, -36], RED, 3.4, k=0.21)
        box(1, -27, 11, 15, 1, BLUE, 2)
        tag("월세 고지서", 0, 7, 27, I, 124)
        for j in (0, 1):
            ln(-48, 31 + j * 13, 39, 31 + j * 13, w=3, col="#b77a41")


def bills(p):
    subscription(p.child(-103, -88, 1, -8))
    rent(p.child(121, -86, 1, 7))
    phone(p.child(3, -95, 0.94, 3))


def contents(p):
    """숫자판 뒤 바구니에서 보이는 세 물건. 윗단에만 품목명을 적는다."""
    with layer("subscription_slip", p.child(-100, -60, 1, -6)):
        box(0, 0, 114, 74, 6, W, 4)
        box(0, -30, 117, 16, 5, MINT, 3.5)
        tag("구독료", 0, -3, 30)
    with layer("rent_notice", p.child(105, -65, 1, 8)):
        box(0, 0, 103, 77, 6, "#ffea93", 3.8)
        shape([-33, -21, 0, -45, 34, -21, 27, -15, 0, -33, -27, -15], RED, 3, k=0.2)
        tag("월세", 0, 1, 29)
    with layer("delivery_app", p.child(0, -51, 1, 3)):
        box(0, 0, 103, 106, 14, "#39241b", 4.5)
        box(0, 0, 90, 92, 10, "#8beed9", 2.5)
        ln(-14, -40, 14, -40, w=7)
        tag("배달", 0, -15, 32)


def rent_bar(p):
    with layer("rent_guide", p):
        box(0, 23, 145, 202, 18, W, 5)
        for j in range(6):
            ln(-59, -53 + j * 24, -41, -53 + j * 24, w=3.5)
        tag("비중", 4, 96, 27)
    with layer("rent_weight", p):
        shape([-46, 71, -45, -59, -79, -60, -1, -151, 78, -61, 44, -62, 44, 71], RED, 5, k=0.13)
        ln(-49, -74, -3, -127, 23, -99, w=5, col="#ffba78")
        box(-5, 8, 123, 48, 8, GOLD, 3.8)
        tag("전월세", -5, 7, 32)


def board(p, after):
    with layer("november_board", p):
        box(0, 8, 403, 182, 17, "#f58528", 5.7)
        box(0, 0, 402, 179, 14, W, 5.2)
        for x in (-137, -115, 115, 137):
            dot(x, -73, 8)
            box(x, -87, 13, 34, 6, "#8fdced", 3.5)
        ln(-182, -20, 0, -22, 182, -20, w=3)
    with layer("board_title", p):
        tag("11월 소비자물가 상승률", 0, -49, 33, I, 338)
    with layer("rate_before", p.child(-95, 0)):
        box(0, 69, 125, 15, 5, "#4f91d9", 3)
        tag("2.7%", 0, 26, 59, "#1665b4", 134)
    if after:
        with layer("rate_after", p.child(97, 0)):
            box(0, 62, 144, 29, 6, "#ff6a34", 3.3)
            txt("2.8%", 0, 13, 75, SCARLET, font=1, border=1.4, bcl=SCARLET, mw=156)
            ln(80, -3, 90, -15, w=4, col=SCARLET)
            ln(84, 8, 95, 3, w=4, col=SCARLET)
        with layer("rate_arrow", p.child(-5, 22, 0.94, -19)):
            shape([-24, -7, 1, -7, 1, -20, 27, 0, 1, 20, 1, 7, -24, 7], GOLD, 3.9, k=0.13)
    else:
        with layer("turned_page", p.child(91, 29, 1, 4)):
            shape([-77, -47, 87, -51, 84, 20, 59, 49, -78, 49], "#ffe872", 3.6, k=0.22)
            shape([84, 19, 57, 22, 59, 48], W, 3, k=0.17)
            tag("?", 0, -1, 73, RED)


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
