"""035 고정 배경, 독립 캐릭터·관절과 소품. 각 부품을 새 캔버스에 다시 그린다."""

from bisect import bisect_right
from math import pi, cos
from pathlib import Path
import sys
from PIL import Image
from timeline import (
    START,
    N,
    CUTS,
    KEYS,
    HERE,
    PLAN,
    STORY,
    WAV,
    check_timing,
    caption,
    write,
    gate,
    ink as k,
)
from drawing import (
    layer,
    parts,
    at,
    ln,
    oval,
    shape,
    box,
    shine,
    txt,
    tag,
    dash,
    hatch,
    poly,
    title,
    palm,
    arm,
    face,
    tear,
    waves,
    backdrop,
    paper,
    shadow,
    I,
    P,
    W,
    D,
    B,
    L,
    R,
    G,
    M,
    S,
    H,
)
import props as p
from ink import dot, ease, bump


class Motion:
    def __init__(self, i):
        self.n = bisect_right(START, i)
        a, b, key, _, _, heading, *_ = CUTS[self.n - 1]
        end = START[self.n] - 1
        self.i = i
        self.t = (i - a) / (end - a)
        self.u = ease((i - a) / (b - a))  # 손이 닿는 순간 1
        self.v = ease((i - b) / (end - b))
        self.hit = bump((i - b) / 7)
        self.look = ease((i - b - 2) / 8)
        self.blink = i - a in (4, 5)
        self.heading = heading


def newsdesk(m):
    n, u, v, h, q = m.n, m.u, m.v, m.hit, m.look
    home = n == 16
    close = n == 2
    backdrop("sun" if close else "port")
    title(m.heading)
    # 같은 신문과 통장. 마지막에는 돋보기 대신 두 물건 사이를 잰다.
    x = 224 if home else 251
    a = -8 + 12 * u - 8 * v
    if close:
        x = 215 + 19 * u
        a = 6 - 14 * u + 12 * q
    y = 349 - 19 * u + 25 * v
    if home:
        y = 347 + 16 * v
    surprised = close and m.i >= 66
    face(
        "roll",
        x,
        y,
        1.06 if close else 0.92,
        a,
        (-12 + 26 * u if not home else 10 - 6 * v),
        "shock" if surprised else ("grin" if n == 1 and q > 0.3 else "hmm"),
        m.blink,
        8 * h,
    )
    if surprised:
        k.lines(380, 300, -6, 1, R)
        tear(122, 329, 1.02)
    shadow(167, 641, 1.48)
    shadow(373, 624, 0.98)
    nx = 133 if close or home else 156
    ny = 605 if close else 557 + 52 * (1 - u) * (not home) - 10 * h
    ns = 0.69 if close or home else 0.99
    left = (nx - 116 * ns, ny + 9)
    arm(x - 90, 434, *left, "roll")
    with layer("newspaper", nx, ny, ns, -9 + 4 * u if not home else -6):
        p.news()
    palm(*left, 0.89, -23)
    if not home:
        lx = x + 46 + 83 * u + 14 * v
        ly = y - 30 + 55 * u + 28 * v
        if close:
            lx, ly = x + 53 + 16 * u + 3 * q, y - 25 - 12 * u + 8 * q
        arm(x + 80, 445, lx + 32, ly + 101, "roll")
        with layer("lens", lx, ly, 1, -3):
            p.lens()
        palm(lx + 34, ly + 101, 0.92, -16)
    with layer(
        "passbook",
        381 if not close else 333,
        566 if not close else 550,
        0.91 if not close else 1.24,
        6 - 7 * h,
    ):
        p.bank(1 if home else (0.09 + 0.91 * u if close else 0))
        if close and u < 1:
            with at(0, 58, 1, 0, max(0.002, 1 - u)):
                box(0, -68, 206, 127, 9, B, 3)
                tag("내 통장", 0, -71, 30, W)
    if n == 1 and u > 0.8:
        with layer("ink_spark", 372, 465, 0.61 + 0.33 * h):
            shine(0, 0, 0.88)
    if home:
        gx, gy = 402 - 143 * u + 7 * h, 435 + 131 * u - 12 * h
        ax, ay = gx + 39 + 265 * ease(v * 1.3), gy - 48 - 115 * v
        arm(574, 423, ax, ay, "why", 1.14)
        with layer("glass", gx, gy, 0.96, 15 * (1 - u)):
            p.glass(m.t)
        palm(ax, ay, 1.06)
        with layer("forecast_note", 390, 579, 0.63, 6):
            p.memo()
        if m.i >= 635:
            f = 1 - ease((m.i - 635) / 3)
            with layer("seal", 257, 827 - 168 * f, 1 + 0.38 * f, -5):
                p.stamp()
            if 638 <= m.i < 644:
                k.lines(422, 816, 32, 0.66, R)
                k.lines(87, 831, 202, 0.6, R)


def shop(m):
    n, u, v, h, q = m.n, m.u, m.v, m.hit, m.look
    if n == 4:
        backdrop("pad")
        title(m.heading, True)
        with layer("receipt", 246, 426 + 97 * (1 - u) - 9 * h, 1, -8 + 6 * u):
            poly(
                W,
                -162,
                -198,
                165,
                -196,
                165,
                199,
                *[z for j in range(19) for z in (164 - j * 18, 202 + (j % 2) * 12)],
            )
            tag("지갑 속 경제", 0, -155, 36, D)
            dash(-143, -119, 144, -119, D, 2.2)
            tag("10월 소매판매", 0, -76, 34, I)
            tag("전월 대비", 0, -33, 25, B)
            tag("-4.2%", 0, 39, 83, R, 224)
            dash(-140, 112, 140, 112, D, 1.8)
            for j in range(24):
                ln(-74 + j * 6, 136, -74 + j * 6, 178, w=1.7 + (j % 3))
            if v > 0:
                ln(-103, 92, -102 + 213 * ease(v * 2), 92, col=R, w=5.5)
        arm(-5, 662, 88, 512 + 89 * (1 - u), "cat", 1.32)
        palm(88, 512 + 89 * (1 - u), 1.45)
        tx, ty = 417 - 272 * u + 213 * ease(v * 2), 686 - 159 * u - 48 * ease((v - 0.55) / 0.45)
        arm(547, 698, tx + 69, ty + 18, "cat", 1.16)
        with layer("pencil", tx, ty, 1.16, 103 + 9 * v):
            with at(0, -24):
                p.pencil()
        palm(tx + 78, ty + 22, 1.26, 20)
        return
    backdrop("shop" if n == 3 else "lemon")
    title(m.heading)
    catx = 199 + 28 * u if n == 3 else 254
    caty = 371 - 26 * u + 12 * h if n == 3 else 341 + 15 * v
    mood = ("stars" if q > 0.32 else "hmm") if n == 3 else ("joy" if m.i >= 193 else "worried")
    face("cat", catx, caty, 1.05, 7 - 14 * v, -13 + 25 * u if n == 3 else -7 + 11 * q, mood, m.blink, 6 * h)
    if n == 3:
        bx = 392 - 63 * v
        shadow(bx, 644, 1.19)
        px, py = 168 + 130 * u - 64 * v, 473 + 100 * u + 12 * h
        arm(catx + 73, caty + 118, px, py, "cat")
        with layer("croissant", bx, 578 + 8 * h, 1.23, -4 * v):
            p.bread()
        palm(px, py, 1.07, 16)
        arm(catx - 77, caty + 118, 98, 553, "cat")
        with layer("bank_card", 118, 564, 0.92, -13 + 18 * u):
            p.card()
        palm(77, 567, 0.91)
        for j in range(3):
            with layer("aroma", bx - 36 + j * 32, 500 - 30 * m.t, 1):
                ln(0, 0, 6, -17, -3, -31, 3, -54, w=3.4, col=W)
        if q > 0.1:
            shine(400, 273, q * 0.85)
            shine(68, 333, q * 0.69)
    else:
        shadow(260, 643, 1.39)
        tx, ty = 124 + 115 * u, 446 + 101 * u
        arm(165, 462, tx - 60, ty - 18, "cat")
        arm(335, 457, 361 - 16 * v, 564, "cat")
        with layer("card", tx, ty, 1, -21 + 18 * u):
            p.card()
        with layer("wallet", 260, 572 - 13 * v + 7 * h, 1.22, -5 + 6 * q):
            p.purse(0.1 + 0.9 * ease(v * 2))
            box(0, 4, 151, 72, 6, P, 2.6)
            tag("11월 카드 승인액", 0, -13, 19, D, 141)
            tag("+0.7%", 0, 17, 29, R)
        palm(tx - 82 - 27 * v, ty - 22 + 27 * v, 1.13)
        palm(378 - 1 * v, 556 - 9 * v, 1.07)
        if m.i >= 193:
            k.heart(426, 251, 0.8 + 0.2 * v, 14, R)


def diagnosis(m):
    n, u, v, h, q = m.n, m.u, m.v, m.hit, m.look
    backdrop("port" if n == 6 else "lemon")
    title(m.heading)
    x = 242 + 29 * u - 20 * v
    face(
        "roll" if n == 6 else "why",
        x,
        340 + 22 * v,
        0.78 if n == 6 else 0.91,
        7 - 13 * u + 10 * q,
        9 - 17 * q,
        "hmm" if n == 6 or q < 0.28 else "worried",
        m.blink,
    )
    if n == 7 and q > 0.3:
        tear(x + 86, 304, 1)
    shadow(258, 648, 1.92)
    cy = 529 + 52 * (1 - u) if n == 6 else 528 + 12 * h + 14 * v
    for side in (-1, 1):
        tx = 255 + side * 186
        with layer("pivot_post", tx, cy):
            box(0, 34, 20, 187, 8, S, 3)
            box(0, 117, 62, 17, 5, H, 3.5)
        arm(x + side * 61, 445, tx, cy, "roll" if n == 6 else "why", 0.9)
    turn = 1 if n == 6 else cos(pi * u)
    with layer("turning_sign", 255, cy, 1, -6 + 6 * u - 4 * h, max(0.018, abs(turn))):
        box(0, 0, 350, 153, 16, D if turn > 0 else R, 4)
        box(0, 0, 332, 135, 12, P, 2.1)
        tag("정부의 소비 진단", 0, -37, 25, D)
        tag("완만한 개선" if turn > 0 else "다소 주춤", 0, 18, 54, G if turn > 0 else R, 303)
    for side in (-1, 1):
        palm(255 + side * 182, cy, 1.03, 13 * side)
    if n == 7 and u == 1:
        k.lines(446, 445, 8, 0.95 - h * 0.34, R)


def diverge(m):
    u, v, h = m.u, m.v, m.hit
    backdrop("pad")
    title(m.heading)
    with layer("split_path"):
        dash(260, 211, 260, 653, B, 2)
        for j, (x, label, number, col) in enumerate(
            [(135, "11월 수출", "+100.2%", R), (384, "10월 소매판매", "-4.2%", D)]
        ):
            tag(label, x, 257, 30, I, 206)
            tag(number, x, 313, 45, col, 207)
        tag("11월 소비자심리지수   103.1", 255, 654, 27, D, 410)
    with layer("ship_up", 123 + 20 * v, 535 - 71 * u - 8 * h - 11 * v, 0.68, -6 * u + 7 * v):
        p.ship()
    with layer("up_marks", 135, 548 - 36 * u):
        for j in range(3):
            ln(-40 + 36 * j, 53, -40 + 36 * j, 8 - 28 * v, col=R, w=4)
    with layer("basket_down", 388 - 13 * v, 469 + 74 * u + 8 * h + 8 * v, -1, 10 * v, 1):
        with at(0, 0, 1, 0, 1 - v * 0.81):
            ln(-52, -31, -34, -93, 31, -92, 49, -31, col=D, w=10)
        poly(M, -92, -46, 87, -46, 68, 57, -69, 57)
        box(-3, -45, 185, 16, 5, D, 3)
        for j in range(5):
            box(-48 + 24 * j, 5, 10, 59, 5, P, 2)
    if u == 1:
        k.lines(468, 564, 49, 0.64 + 0.23 * h, R)


def cargo(m):
    u, v, h = m.u, m.v, m.hit
    backdrop("sea")
    title(m.heading, True)
    with layer("labels"):
        tag("11월 수출", 255, 232, 27, D)
        tag("반도체 +265%", 247, 274, 42, R, 390)
        tag("화장품 +53%", 249, 317, 29, D)
    with layer("boat", 248 + 22 * v, 584 + 15 * h - 8 * v, 1.4, 3 * h - 4 * v):
        p.ship()
    x, y = 109 + 78 * u + 22 * v, 420 + 26 * u + 15 * h - 7 * v
    with layer("loading", x, y, 0.9, -9 + 9 * u - 4 * v):
        p.chip()
    with layer("hoist", x - 186 * v, y - 50 - 18 * v):
        for side in (-1, 1):
            ln(-198, -30, side * 61, -30, side * 61, 8, side * 52, 8, col=D, w=5, k=0.14)
    with layer("bow_waves", 32 * v, 0):
        waves(645, ["#95dad2", "#55afb6", B, D], True)
    with layer("gull", 416 - 115 * v, 397 - 48 * v, 0.85):
        ln(-28, -12 + 18 * h, 0, 0, 26, -14 + 18 * h, w=4, col=W)


def bridge(m):
    n, u, v, h, q = m.n, m.u, m.v, m.hit, m.look
    two = n == 10
    backdrop("port" if two else "sun")
    title(m.heading, True)
    if two:
        for x, side, who in [(131, 1, "cat"), (378, -1, "why")]:
            face(
                who,
                x,
                357 + 12 * v,
                0.78,
                side * (9 - 16 * v),
                side * (10 - 4 * v),
                "hmm" if q < 0.4 else "worried",
                m.blink and side == 1,
            )
        x = 171 + 69 * u + 65 * v
        arm(180, 431, x - 51 - 66 * v, 471 + 39 * v, "cat", 0.82)
        arm(351, 442, 354 - 67 * u + 62 * v, 457 + 8 * v, "why", 0.85)
        with layer("receipt_pass", x, 455 + 9 * h, 0.79, -10 + 14 * u):
            box(0, 0, 125, 138, 5, W, 3)
            tag("명세서", 0, -43, 28, D, 98)
            for j in range(4):
                ln(-45, -12 + 18 * j, 41, -12 + 18 * j, w=2)
        palm(x - 51 - 66 * v, 469 + 39 * v, 0.79)
        palm(354 - 67 * u + 62 * v, 457 + 8 * v, 0.84)
    else:
        face(
            "why",
            228 + 21 * u,
            333 + 17 * v,
            1.08,
            -13 + 25 * u - 17 * q,
            16 - 19 * v,
            "hmm" if q < 0.36 else "shock",
            m.blink,
        )
        arm(141, 460, 123, 539, "why")
        palm(123, 539)
    with layer("broken_arrow"):
        ln(86, 608, 191, 608, w=13, col=R)
        ln(328, 608, 413, 608, col=R, w=13)
        poly(R, 392, 587, 420, 608, 392, 628, w=0)
        for x in (186, 314):
            dash(x, 572, x, 635, D, 2)
    with layer("export_chip", 91, 590, 0.73, -7):
        p.chip()
    with layer("wallet_goal", 419, 593, 0.74, 5):
        p.purse()
    if two:
        txt("?", 252, 596, 69, R, -8)
    else:
        x, y = 400 - 146 * u + 8 * h, 426 + 149 * u - 15 * h
        arm(329, 447, x + 52 + 48 * v, y - 38 - 39 * v, "why")
        with layer("sand_timer", x, y, 0.99, 19 - 19 * u + 6 * h):
            p.glass(m.t)
        palm(x + 52 + 48 * v, y - 38 - 39 * v, 1.03)
        if u == 1:
            shine(179, 521, 0.54 + 0.42 * h)
            shine(324, 550, 0.32 + 0.24 * h)


def cost(m):
    u, v, h, q = m.u, m.v, m.hit, m.look
    backdrop("shop")
    title(m.heading)
    face(
        "cat",
        182 + 22 * u,
        364 + 18 * u,
        0.96,
        -9 + 9 * u - 11 * q,
        11,
        "worried" if q > 0.26 else "hmm",
        m.blink,
    )
    if q > 0.26:
        tear(90, 371, 0.98)
    shadow(302, 651, 1.5)
    x, y = 263 + 33 * u, 438 + 98 * u + 8 * h
    for side in [-1, 1]:
        arm(188 + side * 67, 473, x + side * 90, y + 15, "cat")
    with layer("groceries", x, y, 1.06, 5 - 6 * u):
        p.fruit()
    for side in [-1, 1]:
        palm(x + side * 89, y + 15, 1.03)
    with layer("price_tag", 404, 387 - 62 * u - 46 * v - 17 * h, 1, -4 + 11 * h):
        ln(-17, 54, -14, 87 + 82 * u + 42 * v, col=I, w=2.6)
        box(0, 0, 177, 118, 10, W, 4)
        dot(-17, 44, 6, D)
        tag("물가", 0, -34, 26, D)
        tag("+2.7%", 0, 6, 43, R, 155)


def steps(m):
    u, v, h, q = m.u, m.v, m.hit, m.look
    backdrop("pad")
    title(m.heading)
    face("why", 161 + 19 * u, 328 + 15 * v, 0.82, -5 + 16 * u - 9 * q, 13, "worried", m.blink)
    with layer("stairs"):
        for j in range(4):
            x, y = 10 + j * 135, 446 + j * 64
            box(x + 55, 941, 140, (941 - y) * 2, 3, [B, "#6189a2", "#81a6b0", "#99b9b8"][j], 3, D)
            ln(x - 10, y + 8, x + 116, y + 7, w=3, col=P)
            hatch(x + 12, y + 39, 7, D, 1.2)
        tag("서른한 달째", 141, 599, 33, W, 205, -2)
        tag("내림세", 136, 642, 44, W)
    x, y = 293 + 90 * u + 27 * v, 438 + 119 * u + 11 * h
    arm(221, 422, 270 + 31 * u, 409 + 42 * u, "why", 0.86)
    with layer("lanyard"):
        ln(
            271 + 31 * u,
            409 + 42 * u,
            x - 14,
            y - 68,
            x + 14,
            y - 68,
            271 + 31 * u,
            409 + 42 * u,
            col=R,
            w=6,
            k=0.15,
        )
    with layer("job_badge", x, y, 0.94, 13 - 18 * u + 10 * v):
        box(0, 0, 119, 148, 9, W, 4)
        box(0, -68, 42, 21, 4, D, 3)
        oval(0, -28, 18, 19, L, 3)
        shape([-29, 11, -20, -5, 21, -4, 29, 13], M, 3)
        tag("일자리", 0, 40, 26, D, 105)
    palm(270 + 31 * u, 409 + 42 * u, 0.94)
    k.lines(396, 364 + 51 * u, 66, 0.82, R)


def future(m):
    u, v, h, q = m.u, m.v, m.hit, m.look
    if m.n == 14:
        backdrop("lemon")
        title(m.heading, True)
        face(
            "why",
            241,
            328 + 11 * h,
            0.92,
            9 - 13 * u + 12 * q,
            -6 + 15 * u,
            "joy" if q > 0.4 else "hmm",
            m.blink,
        )
        shadow(255, 643, 1.72)
        for s in [-1, 1]:
            arm(244 + s * 73, 447, 254 + s * 134, 536 + 56 * (1 - u), "why")
        with layer("envelope", 254, 551 + 44 * (1 - u) + 6 * h, 1.07, 5 - 4 * u):
            p.envelope(ease((u + v) * 0.52))
        for s in [-1, 1]:
            palm(254 + s * 136, 543 + 56 * (1 - u), 1.03)
        if q > 0.4:
            shine(392, 350, 0.73 * q)
    else:
        backdrop("pad")
        title(m.heading, True)
        with layer("open_book", 241, 453, 1.86, -8):
            p.bank()
        tx, ty = 323 - 73 * u, 394 + 134 * u + 6 * h
        arm(575, 423, tx + 151 + 224 * v, ty - 7 - 114 * v, "why", 1.28)
        with layer("bonus_estimate", tx, ty, 1.21, -9 + 13 * u):
            p.memo()
        palm(tx + 151 + 224 * v, ty - 7 - 114 * v, 1.26, 18)
        arm(-19, 649, 77, 551, "roll")
        palm(77, 551, 1.25)
        if q > 0.08:
            txt("?", 396, 338 - 26 * q, 104 * q, R, 12, border=7, bcl=P)


DRAW = [
    newsdesk,
    newsdesk,
    shop,
    shop,
    shop,
    diagnosis,
    diagnosis,
    diverge,
    cargo,
    bridge,
    bridge,
    cost,
    steps,
    future,
    future,
    newsdesk,
]


def scene(t):
    parts.clear()
    m = Motion(round(t * 15))
    DRAW[m.n - 1](m)
    if m.n != 16:
        with layer("source"):
            txt(
                "재정경제부  2026.12 경제동향 · 연합뉴스 12.17",
                253,
                823,
                19,
                P if m.n == 9 else D,
                font=1,
                mw=425,
                border=3,
                bcl=D if m.n == 9 else P,
            )
    paper()


def frame(i):
    return k.frame(i, scene, caption(i))


def board(dest):
    check_timing()
    dest.mkdir(parents=True, exist_ok=True)
    stills = dest / "stills_4a"
    stills.mkdir()
    sheet = Image.new("RGB", (1512, 2728), P)
    rows = []
    for j, row in enumerate(CUTS):
        a, b, key, cue, angle, heading, ready, contact, result, foley = row
        end = START[j + 1]
        pic = frame(key)
        names = list(parts)
        sheet.paste(
            pic.resize((360, 640), Image.Resampling.LANCZOS), (12 + 376 * (j % 4), 12 + 678 * (j // 4))
        )
        label = k.frame(key, lambda t: sheet_label(j + 1, a, end, angle), scale=1).crop((0, 0, 540, 44))
        sheet.paste(
            label.resize((360, 30), Image.Resampling.LANCZOS), (12 + 376 * (j % 4), 654 + 678 * (j // 4))
        )
        r = dict(
            cut=j + 1,
            cue=cue,
            start=round(a / 15, 6),
            end=round(end / 15, 6),
            start_frame=a,
            end_exclusive=end,
            contact=b,
            key=key,
            angle=angle,
            title=heading,
            prepare=ready,
            action=contact,
            result=result,
            foley=foley,
            caption=caption(key),
            draw=DRAW[j].__name__,
            layers=names,
        )
        if j + 1 in KEYS:
            r["still"] = f"{list(KEYS).index(j+1)+1:02d}_{KEYS[j+1]}.png"
            pic.save(stills / r["still"])
        rows.append(r)
    sheet.save(dest / "035_storyboard_4x4.png")
    write(
        dest / "scenes_4a.json",
        dict(
            story=STORY.name,
            voice=PLAN["voice"]["file"],
            voice_sha256=gate.digest(WAV),
            seconds=N / 15,
            speed=1,
            mode="B",
            size=[1080, 1920],
            layers="독립 코드 레이어 · drawing.layer · 대표 원화의 뒤에서 앞으로 그리는 순서",
            cuts=rows,
        ),
    )


def sheet_label(n, a, b, angle):
    k.bg(P)
    ln(7, 40, 528, 40, col=H, w=1.6)
    tag(f"{n:02}   {a/15:.2f}–{b/15:.2f}초   {angle}", 264, 19, 24, D, 507)


if __name__ == "__main__":
    board(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE)
