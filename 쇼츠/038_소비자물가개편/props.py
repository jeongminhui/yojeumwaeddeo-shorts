"""식탁 위 소품. 손이 닿는 좌표는 각 물건 안에서 정한다."""

from drawing import (
    GOLD,
    MINT,
    NAVY,
    RED,
    B,
    C,
    I,
    O,
    P,
    R,
    W,
    Y,
    at,
    box,
    dash,
    dot,
    hatch,
    layer,
    ln,
    oval,
    poly,
    shape,
    shine,
    tag,
    txt,
)


def lens(p):
    with layer("magnifier", p):
        ln(0, 56, 0, 116, w=23)
        ln(0, 56, 0, 114, w=14, col="#995638")
        ln(-4, 61, -4, 105, w=3, col="#e59556")
        box(0, 60, 23, 14, 3, Y, 3.3)
        oval(0, 0, 53, 53, None, 16)
        oval(0, 0, 53, 53, None, 8, "#a2b9bf")
        ln(-34, -15, -29, -25, -15, -34, w=5, col="#b1dce4")
        ln(24, 27, 32, 17, w=3, col="#b1dce4")
        ln(7, -54, 29, -45, 39, -34, w=3.2, col=W)


def pencil(p):
    with layer("red_pencil", p):
        poly(R, -10, -123, 10, -121, 10, -23, 0, 0, -10, -24)
        ln(3, -106, 3, -24, w=3, col=RED)
        poly("#ffdd9e", -10, -24, -4, -20, 1, -24, 10, -22, 0, -1, w=2.4)
        poly(I, -3, -8, 3, -8, 0, -1, w=1.6)
        box(0, -114, 21, 10, 1, Y, 2.3)


def noodles():
    # 휘어진 사발 안에 불규칙한 면, 청경채와 고추 조각.
    shape([-37, -6, -27, 20, -10, 29, 15, 28, 35, 8, 37, -5], R, 3.5)
    ln(-26, 11, -3, 17, 26, 10, w=4, col=P)
    oval(0, -6, 37, 13, P, 3.1)
    oval(0, -5, 32, 9, RED, 0)
    for j in range(3):
        ln(
            -28 + j * 4,
            -4 + j * 3,
            -18,
            -10 + j * 4,
            2,
            -5 + j * 3,
            13,
            -10 + j * 4,
            25,
            -4 + j * 3,
            col=GOLD,
            w=2.4,
        )
    for x, y, a in [(-20, -12, -40), (-10, -13, 24), (19, -7, 50)]:
        oval(x, y, 5, 10, "#78a659", 1.6, a=a)
    ln(2, -7, 13, -25, 34, -36, w=3.8)
    ln(10, -6, 22, -22, 43, -29, w=3.6)
    ln(-1, -17, -5, -26, 0, -34, col=O, w=2.8)


def chat():
    shape(
        [-33, -16, -24, -26, 20, -27, 32, -14, 29, 12, 12, 20, -7, 19, -23, 31, -21, 17, -32, 9],
        MINT,
        3.3,
        k=0.63,
    )
    shine(-4, -4, 0.67, 4, W, 2.5)
    shine(16, -12, 0.24, 5, GOLD, 1.5)


def statement(p, circles=2):
    with layer("card_statement", p):
        edge = [v for j in range(17) for v in (124 - j * 15.5, 108 - 7 * (j % 2))]
        poly(W, -124, -103, -54, -108, 100, -106, 123, -85, *edge, -121, 19, w=3.6)
        poly(C, 99, -105, 100, -82, 123, -85, w=2.6)
        ln(-119, -98, -118, 27, -120, 97, col="#f3e3c9", w=5)
        tag("카드 명세서", 0, -79, 25, NAVY)
        ln(-110, -58, 0, -57, 108, -59, col=B, w=2.4)
        for y, icon, text in [(-27, noodles, "마라탕"), (28, chat, "챗GPT 구독료")]:
            with at(-84, y, 0.68):
                icon()
            tag(text, 25, y, 26, I, 159)
        dash(-108, 0, 111, "#c3aa8d")
        dash(-108, 60, 110, "#c3aa8d")
        for j in range(16):
            ln(-36 + 5 * j, 72, -36 + 5 * j, 90, w=3 if j % 3 else 1.6, col=NAVY, r=0.1)
        hatch(81, 86, 4, "#baa893", 0.8)
    if circles:
        with layer("pencil_circles", p):
            oval(24, -27, 60, 23, None, 3.7, RED, a=-5)
            ln(-17, -42, 18, -53, 51, -50, w=2.1, col=R)
            if circles == 2:
                oval(25, 28, 88, 25, None, 3.6, RED, a=-2)
                ln(65, 49, 100, 42, 114, 31, w=2.6, col=R)


def basket_back(p, handle=True, wheels=False):
    with layer("basket_back", p):
        if wheels:
            for x in (-62, 62):
                ln(x, 64, x, 89, w=8)
                oval(x, 94, 15, 14, NAVY, 3)
                dot(x, 94, 6, C)
        if handle:
            ln(-88, -38, -68, -121, -54, -134, 46, -135, 64, -127, 88, -40, w=17)
            ln(-88, -38, -68, -121, -54, -134, 46, -135, 64, -127, 88, -40, w=9, col=B)
            box(-1, -135, 76, 20, 9, NAVY, 3.5)
            ln(-30, -138, 17, -138, col="#90b7c8", w=3.6)
        shape([-111, -50, -95, -78, -69, -83, 88, -82, 111, -54, 99, 18, -96, 20], O, 4, k=0.47)
        poly("#954d31", -105, -45, -90, -72, 87, -72, 105, -45, 93, 12, -93, 10, w=2.6)


def basket_front(p, label="물가 바구니"):
    with layer("basket_front", p):
        poly(Y, -111, -45, 109, -46, 88, 71, 57, 78, -83, 76, -92, 62, w=4.3)
        poly("#f6bc44", -107, -40, 104, -42, 85, 58, 72, 65, -86, 63, w=0)
        for j in range(-4, 5):
            with at(j * 21, 15, 1, 1.9 * j):
                box(0, 0, 10, 70, 5, "#ac643e", 2, "#945332")
                ln(-5, -22, -5, 24, col="#ffdf76", w=2)
        box(0, -43, 236, 26, 7, "#ffd45b", 4.2)
        ln(-107, -50, -47, -50, 79, -51, col="#fff0a5", w=3)
        for x in (-87, 87):
            oval(x, -43, 8, 8, B, 3)
            dot(x - 2, -45, 2, W)
        hatch(56, 71, 4, "#ae6035", 0.75)
    if label:
        with layer("basket_sign", p.child(0, 14, 1, -2)):
            tall = label == "소비자물가"
            h = 73 if tall else 49
            poly(P, -87, -h / 2, 87, -h / 2 - 2, 85, h / 2, -85, h / 2 + 2, w=3.5)
            if tall:
                tag(label, 0, -15, 28, NAVY, 155)
                tag("바구니", 0, 15, 27, RED)
            else:
                tag(label, 0, 0, 27, NAVY, 157)


def item_icon(name):
    if name == "챗GPT 구독료":
        chat()
    elif name == "밀키트":
        poly(MINT, -36, -18, 33, -19, 27, 24, -30, 25)
        box(0, -14, 77, 14, 5, P, 3.2)
        oval(-13, -15, 13, 8, RED, 2)
        for x in (4, 12, 20):
            oval(x, -15, 5, 8, "#94c55c", 1.7, a=35)
        ln(-20, 7, 18, 7, w=6, col=P)
    elif name == "전기차 충전료":
        box(-7, 0, 41, 58, 6, B, 3.2)
        ln(12, -18, 26, -9, 31, 20, 22, 21, 14, 9, w=4)
        poly(GOLD, 1, -20, -18, 4, -8, 4, -14, 23, 6, -5, -4, -5, w=1.9)
        ln(21, -24, 27, -18, w=4)
    elif name == "고사리":
        for j in range(3):
            with at(-17 + j * 16, 2, 1, -25 + j * 19):
                ln(-3, 25, 1, 0, -4, -17, 0, -27, 12, -26, 14, -16, 6, -13, 6, -19, w=6.2)
                ln(-3, 25, 1, 0, -4, -17, 0, -27, 12, -26, 14, -16, 6, -13, 6, -19, w=3, col="#ab704e")
        ln(-19, 14, 20, 16, w=6, col=Y)
    elif name == "부탄가스":
        box(0, -27, 11, 12, 2, B, 2.6)
        box(0, 2, 31, 54, 7, W, 3)
        box(0, 4, 31, 27, 2, R, 2)
        ln(-8, 4, 6, 4, col=P, w=3.5)
    else:
        raise ValueError(name)


def placard(p, name, ident, span=196, out=False):
    with layer(ident, p):
        h = span / 2
        base = "#ffe1cd" if out else "#fff9dd"
        poly("#cd834b" if out else MINT, -h, -23, h + 3, -22, h, 30, -h + 3, 32, w=3)
        poly(base, -h, -26, h - 1, -29, h, 24, -h + 2, 26, w=3.2)
        with at(-h + 26, 0, 0.56):
            item_icon(name)
        tag(name, 20, 0, 23.5, I, span - 58)


def phone(p):
    with layer("delivery_app", p):
        box(0, 0, 99, 160, 15, NAVY, 4)
        box(0, -2, 85, 142, 11, "#a4dfcb", 2.8)
        box(0, -69, 34, 7, 4, I, 0)
        box(0, -10, 64, 61, 14, W, 2.6)
        for x in (-16, 18):
            oval(x, 3, 8, 8, I, 2)
            dot(x, 3, 3, W)
        poly(R, -27, -21, 4, -21, 10, -2, -25, -2, w=2.2)
        ln(6, -11, 20, -15, 17, -25, 11, -25, w=3)
        ln(-36, -14, -26, -14, w=2.7)
        tag("배달", 0, 41, 22, NAVY)
        ln(-14, 62, 14, 62, w=3)


def subscription(p):
    with layer("subscription_slip", p):
        poly(W, -71, -90, 65, -87, 72, 98, -70, 96, w=3.5)
        shape([-70, -75, -85, -90, -74, -105, 58, -108, 76, -100, 68, -77], C, 3.5, k=0.6)
        ln(-75, -105, -61, -95, -69, -78, w=2.7)
        tag("자동결제", 0, -54, 23, B, 125)
        ln(-59, -36, 58, -36, w=2, col=B)
        ln(-47, -10, 43, -12, col=GOLD, w=16)
        tag("구독료", 0, -11, 28, I)
        dash(-60, 14, 60)
        for y in (32, 53, 74):
            ln(-51, y, -3, y - 2, col=B, w=3.6)
            ln(22, y, 29, y + 5, 42, y - 8, col=RED, w=3.1)


def house():
    poly("#f4bd77", -27, 0, 0, -24, 26, 0, 27, 25, -26, 24, w=3)
    poly(R, -36, 2, 0, -32, 37, 0, 31, 8, 0, -19, -32, 9, w=3)
    box(6, 14, 13, 20, 1, B, 2.5)
    box(-13, 9, 10, 10, 1, W, 2.4)


def rent(p, compact=""):
    with layer("rent_notice", p):
        poly("#f6e1ae", -74, -83, 75, -86, 70, 90, -71, 88, w=3.3)
        with at(0, -53, 0.68):
            house()
        if compact:
            tag(compact, 7, -10, 30, NAVY, 110)
        else:
            tag("월세 고지서", 0, -10, 24, NAVY, 132)
        ln(-59, 9, 58, 9, col=NAVY, w=2.6)
        for j in range(3):
            ln(-55, 28 + j * 17, 27 + 9 * (j % 2), 27 + j * 17, col="#a26b4a", w=2.6)


def inside(p, comparison=False):
    phone(p.child(-107, -119, 0.92, -10))
    rent(p.child(99, -97, 0.95, 9), compact="전월세" if comparison else "월세")
    subscription(p.child(-8, -85, 0.91, -4))


def rent_scale(p):
    with layer("rent_track", p):
        poly(W, -57, 95, -55, -108, 50, -109, 57, 95, w=3)
        for j in range(7):
            ln(28, 63 - 24 * j, 43, 63 - 24 * j, col=B, w=2.4)
    with layer("rent_weight", p):
        poly(Y, -41, 83, -42, -48, 10, -50, 11, 83, w=3)
        ln(-36, -43, -36, 74, w=3, col="#ffe693")
        ln(-15, 35, -15, -17, w=4.6, col=NAVY)
        ln(-27, -6, -15, -19, -4, -6, col=NAVY, w=4.6)
        tag("전월세", 0, -80, 27, NAVY, 100)
        box(-2, 82, 125, 32, 6, B, 3.4)
        tag("비중", 0, 82, 22, W)


def board(p, after):
    with layer("november_board", p):
        poly(B, -191, -102, 188, -103, 195, 99, 180, 116, -176, 115, -193, 101, w=4.2)
        poly(W, -180, -95, 179, -94, 181, 98, -182, 101, w=3.4)
        if not after:
            # 위로 넘어간 앞장과 접힌 모서리
            poly("#f1d3a1", -175, -94, -159, -151, 153, -148, 173, -90, w=3.6)
            ln(-129, -130, 111, -128, col="#d7a276", w=3)
        for x in (-137, 137):
            oval(x, -87, 9, 8, NAVY, 2.4)
            ln(x, -87, x - 2, -116, x - 15, -120, x - 19, -104, w=9)
            ln(x, -87, x - 2, -116, x - 15, -120, x - 19, -104, w=4, col=Y)
        tag("11월 소비자물가 상승률", 0, -67, 30, NAVY, 302)
        ln(-159, -42, 159, -42, w=2.1, col="#bdad95")
        ln(-154, 80, 155, 80, w=3.2)
    for j, value in enumerate((27, 28) if after else (27,)):
        x = -85 if j == 0 else 85
        with layer(("rate_before", "rate_after")[j], p.child(x, 0)):
            color = B if j == 0 else RED
            tag(("개편 전", "개편 후")[j], 0, -22, 20, color)
            # 두 막대의 공통 기준선은 80. 상승률 0.1%p마다 세 단위씩 높인다.
            top = 80 - value * 3
            poly(color, -65, 80, -65, top, 65, top, 65, 80, w=2.8)
            if j:
                box(0, top + 2, 127, 3, 0, GOLD, 0)
            tag(f"{value / 10:.1f}%", 0, 40, 46, W, 116)
            hatch(39, 74, 4, "#ef8c68" if j else "#8cb0c5", 0.8)
    if after:
        with layer("rate_arrow", p):
            ln(-13, 44, 13, 35, col=R, w=5)
            ln(1, 30, 14, 35, 9, 48, col=R, w=5)
    else:
        with layer("unturned_leaf", p.child(85, 16)):
            poly(C, -69, -54, 71, -56, 70, 58, -69, 57, w=2.8)
            txt("?", 1, 1, 74, RED, 7)
            poly("#e6b879", 44, 57, 70, 32, 70, 57, w=2)


def tent(p, music):
    with layer("music_tag" if music else "play_tag", p):
        poly("#bd8046", -56, 46, -30, -59, 32, -60, 60, 46, w=3.4)
        poly("#ffe3a3" if music else "#d1e5ed", -50, 50, -42, -59, 42, -60, 49, 49, w=3.5)
        if music:
            ln(-23, -13, -20, -34, 0, -44, 22, -32, 24, -12, w=5, col=NAVY)
            for j in (-1, 1):
                box(j * 21, -12, 15, 23, 6, R, 3.4)
            ln(5, -12, 5, -27, 14, -24, w=2.7)
            oval(0, -10, 7, 5, I, 0)
        else:
            box(0, -22, 60, 44, 10, RED, 2.8)
            poly(W, -6, -34, 13, -22, -6, -10, w=1.4)
        tag("구독료", 0, 24, 23, NAVY, 83)


def stamp(p):
    with layer("catalog_stamp", p):
        box(0, 0, 291, 53, 9, P, 3.8, RED)
        box(0, 0, 278, 41, 5, None, 1.6, RED)
        tag("[요즘왜떠 도감 #038]", 0, 0, 28, RED, 258)
        hatch(-134, 17, 2, R, 0.62)
