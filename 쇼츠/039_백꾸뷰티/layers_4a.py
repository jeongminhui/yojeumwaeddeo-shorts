"""039 고정 배경, 독립 캐릭터·관절과 소품. 각 부품을 새 캔버스에 다시 그린다."""

from bisect import bisect_right
from math import pi, sin, cos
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
    sparkle,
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
    O,
    Y,
    G,
    M,
    A,
    S,
    H,
    K,
    V,
    E,
    Q,
    C,
)
import props as p
from ink import dot, ease, bump, heart, star


class Motion:
    def __init__(self, i):
        self.n = bisect_right(START, i)
        a, b, key, _, _, heading, *_ = CUTS[self.n - 1]
        end = START[self.n] - 1
        self.i = i
        self.a, self.b, self.key, self.end = a, b, key, end
        self.t = (i - a) / (end - a)
        self.u = ease((i - a) / (b - a))  # 손이 닿는 순간 1
        self.v = ease((i - b) / (end - b))
        self.hit = bump((i - b) / 7)
        self.look = ease((i - b - 2) / 8)
        self.blink = i - a in (4, 5)
        self.heading = heading


def hung_bag(bx, by, bs, ang=0, swing=0, lift=0, lip=1, cream=1, pin=1):
    """벽에 걸린 가방과 옆 고리에 매단 선크림·립밤. 매단 물건의 중심 좌표를 돌려준다."""
    with layer("bag", bx, by - lift, bs, ang):
        p.bag(pin=pin)
    rx, ry = bx + 118 * bs * cos(ang * pi / 180), by - lift + 30 * bs + 118 * bs * sin(ang * pi / 180)
    lx, ly = bx - 118 * bs * cos(ang * pi / 180), by - lift + 30 * bs - 118 * bs * sin(ang * pi / 180)
    sc = 1.02 * bs
    sx, sy = rx + 4, ry + 12 + 76 * sc
    with layer("charm_suncream", sx, sy, sc, 5 * swing):
        p.suncream()
    p.chain(rx, ry, rx, ry + 14)
    lc = 0.9 * bs
    mx, my = lx - 4, ly + 12 + 50 * lc
    with layer("charm_lipbalm", mx, my, lc, -5 * swing):
        p.lipbalm()
    p.chain(lx, ly, lx, ly + 14)
    return (sx, sy, sc), (mx, my, lc)


def hang(m):
    """1컷 · 12컷: 현관 벽에 걸린 가방과 매달린 화장품."""
    n, u, v, h, q = m.n, m.u, m.v, m.hit, m.look
    first = n == 1
    backdrop("wall")
    title(m.heading)
    bx, by, bs = 300, 404, 1.04
    ang = -3 + 4 * u - 3 * v + 3 * h if first else 1.5 * sin(m.i * 0.16)
    lift = 0 if first else 12 * v
    (sx, sy, sc), (mx, my, lc) = hung_bag(bx, by, bs, ang, swing=(1 if first else 0) * (1 + 2 * v) + (0.4 * sin(m.i * 0.35) if not first else 0), lift=lift)
    if first:
        x, y = 116 + 14 * u, 356 + 8 * v
        mood = "shock" if q > 0.42 else "hmm"
        face("roll", x, y, 0.84, 5 - 9 * u + 5 * h, 10 + 12 * u, mood, m.blink)
        shadow(x + 10, 648, 1.2)
        arm(x - 74, 448, x - 112, 556, "roll")
        palm(x - 112, 556, 0.94, 16)
        gx = x + 70 + 176 * u + 10 * h
        gy = y + 46 + 92 * u - 22 * v - 12 * h
        arm(x + 54, 444, gx - 30, gy + 86, "roll")
        with layer("lens", gx, gy, 1.0, -10 + 14 * u - 12 * v):
            p.lens()
        palm(gx - 34, gy + 88, 1.0, -14)
        if u > 0.7:
            sparkle(gx + 22, gy - 46, 0.5 + 0.5 * h + 0.2 * v, 12, Y)
        if q > 0.42:
            k.lines(x + 96, y - 92, -10, 0.9, R)
            tear(x - 84, y + 18, 0.85)
    else:
        # 마무리: 왜콩이 가방을 들어 보이고 화장품 키링이 함께 반짝인다
        x, y = 148 + 12 * u, 352 + 8 * v
        face("why", x, y, 0.86, 6 - 8 * u + 5 * h, 10 + 10 * u, "joy" if q > 0.3 else "grin", m.blink)
        shadow(x + 8, 650, 1.3)
        arm(x + 62, 442, x + 120 + 26 * u, 452 + 26 * u, "why")
        palm(x + 120 + 26 * u, 452 + 26 * u, 1.0, 22)
        arm(x - 62, 446, x - 96, 560 + 8 * v, "why")
        palm(x - 96, 560 + 8 * v, 0.98, -18)
        for j, (fx, fy, cl) in enumerate(((404, 300, K), (466, 356, Y), (398, 258, M))):
            with layer("float_lipbalm" + str(j), fx + 8 * sin(m.t * 3 + j), fy - 16 * v - 6 * j + 6 * sin(m.t * 2 + j), 0.62, -14 + j * 16):
                p.lipbalm(c=[K, Y, M][j], cap=[V, O, G][j])
            sparkle(fx + 26, fy - 30 - 6 * j, 0.42 + 0.16 * sin(m.t * 3 + j), 8 * j, Y)
        if m.i >= m.key - 4:
            f = 1 - ease((m.i - (m.key - 4)) / 4)
            with layer("seal", 257, 832 - 170 * f, 1 + 0.4 * f, -5):
                p.stamp()
            if m.key <= m.i < m.key + 6:
                k.lines(436, 818, 30, 0.7, R)
                k.lines(76, 834, 204, 0.66, R)


def phone(m):
    """2컷: 스마트폰 뒷면에 붙은 립밤을 톡 건드린 딱지가 놀란다."""
    u, v, h, q = m.u, m.v, m.hit, m.look
    backdrop("sun")
    title(m.heading)
    px, py, ps = 334 - 10 * v, 372 - 6 * v + 6 * h, 1.22
    stuck = 1.0 - 0.75 * h + 0.0 * v
    with layer("phone", px, py, ps, -6 + 10 * u - 8 * v + 4 * h):
        p.phone_back(stuck=stuck)
    x, y = 140 + 26 * u, 334 + 10 * v
    shocked = m.i >= m.b + 10
    face(
        "roll",
        x,
        y,
        0.86,
        4 - 12 * u + 6 * v,
        -8 + 16 * u,
        "shock" if shocked else "hmm",
        m.blink,
    )
    shadow(x, 660, 1.2)
    arm(x - 70, 446, x - 104, 566, "roll")
    palm(x - 104, 566, 0.94, 16)
    tx, ty = 224 + 62 * u + 6 * h, 366 + 56 * u - 8 * h
    arm(x + 60, 438, tx - 30, ty + 32, "roll")
    palm(tx, ty, 0.96, 20)
    if h > 0.05:
        for j in range(3):
            ln(tx + 34 + 16 * j, ty - 26 - 8 * j, tx + 50 + 24 * j, ty - 42 - 14 * j, w=4, col=R)
    if shocked:
        k.lines(x + 104, y - 98, -8, 1.0, R)
        k.lines(x - 4, y - 122, -64, 0.72, R)
        tear(x - 92, y + 22, 0.95)
    if v > 0.1:
        sparkle(px + 96 - 14 * v, py - 112, 0.5 * v + 0.2, 16, Y)


def pop(m):
    """3컷: 덥석이 끼어들어 티르티르 키링형 아이섀도우를 꺼내 흔든다."""
    u, v, h, q = m.u, m.v, m.hit, m.look
    backdrop("pad")
    title(m.heading)
    x, y = 214 + 44 * u, 392 - 34 * u + 10 * v
    face(
        "cat",
        x,
        y,
        0.98,
        9 - 14 * u + 8 * v,
        14 - 18 * u,
        "stars" if (u >= 1 and v > 0.2) else ("grin" if q > 0.3 else "hmm"),
        m.blink,
        7 * h,
    )
    shadow(x + 40, 652, 1.5)
    # 왼손: 가방에서 꺼내는 시늉
    with layer("tote", 106, 560 + 14 * (1 - u), 0.72, -6):
        p.bag(pin=0)
    arm(x - 78, 452, 122 + 20 * u, 470 + 46 * (1 - u), "cat")
    palm(122 + 20 * u, 470 + 46 * (1 - u), 1.0, 12)
    # 오른손: 키링형 아이섀도우를 위로 든다
    kx = 392 - 30 * u + 8 * v
    ky = 508 - 196 * u - 14 * v + 10 * h
    arm(x + 74, 440, kx - 2, ky - 108, "cat", 1.05)
    with layer("tirtir", kx, ky, 1.12, -14 + 22 * u + 12 * v):
        p.tirtir(spin=40 * v)
    palm(kx, ky - 112, 0.98, 8)
    if u > 0.6:
        shine(kx - 52, ky - 26, 0.56 + 0.3 * h, -12, Y)
        sparkle(kx + 56, ky - 66, 0.5 + 0.3 * h, 10, W)
    if v > 0.2:
        k.lines(470, 262, 12, 0.8, R)


def fan(m):
    """4컷: 38색 원반이 부채처럼 펼쳐진다."""
    u, v, h, q = m.u, m.v, m.hit, m.look
    backdrop("sun")
    title(m.heading)
    opened = 0.2 + 0.8 * ease(u * 1.15)
    px, py = 300 + 8 * v, 542 + 8 * h
    with layer("color_fan", px, py, 1.02 + 0.04 * v, 8 * v + 10 * (1 - u)):
        p.color_fan(opened=opened)
    x, y = 132 - 8 * u, 356 + 8 * v
    face(
        "cat",
        x,
        y,
        0.78,
        8 - 10 * u + 6 * v,
        14,
        "stars" if (v > 0.25 and u >= 1) else "grin",
        m.blink,
    )
    shadow(x + 12, 652, 1.16)
    arm(x + 60, 432, px - 58, py + 10, "cat", 0.94)
    palm(px - 56, py + 12, 1.0, 20)
    arm(x - 62, 436, x - 98, 560, "cat")
    palm(x - 98, 560, 0.96, 16)
    if u > 0.5:
        for j, (sx, sy) in enumerate(((396, 300), (470, 388), (104, 286), (418, 244))):
            sparkle(sx, sy, (0.34 + 0.24 * v) * (0.7 + 0.3 * sin(m.t * 4 + j)), 10 * j, Y if j % 2 else W)
    if v > 0.15:
        k.lines(482, 306, 16, 0.8, R)


def shop(m):
    """5컷: 세포라 쇼핑백에서 10㎖ 선크림 두 개와 키링을 꺼낸다."""
    u, v, h, q = m.u, m.v, m.hit, m.look
    backdrop("shop")
    title(m.heading)
    x, y = 148 + 16 * u, 352 - 8 * u + 8 * v
    happy = m.i >= m.b + 22
    face(
        "cat",
        x,
        y,
        0.86,
        8 - 10 * u + 6 * v,
        12 - 4 * u,
        "joy" if happy else ("stars" if u > 0.7 else "grin"),
        m.blink,
        6 * h,
    )
    shadow(x + 16, 648, 1.32)
    with layer("sephora_bag", 404 - 10 * u + 6 * h, 486 + 8 * v, 0.78, -4 + 3 * u - 4 * v):
        p.sephora_bag(open_=0.4 + 0.6 * u if u < 1 else 0.2 * (1 - 0.5 * v))
    # 왼팔: 쇼핑백을 잡는다
    arm(x + 60, 444, 336 - 8 * u + 8 * v, 476 + 12 * v, "cat", 0.92)
    palm(336 - 8 * u + 8 * v, 476 + 12 * v, 0.98, 14)
    # 오른팔: 키링을 꺼내 머리 위로 든다
    kx, ky = 306 + 8 * v, 318 - 16 * v + 8 * h
    with layer("keyring", kx, ky, 1.0, 20 * v + 10 * h):
        p.ring()
    arm(x + 82, 430, kx - 4, ky - 18, "cat", 1.0)
    palm(kx, ky - 22, 0.98, 10)
    s1x = kx - 52 - 6 * v + 10 * sin(m.t * 4)
    s2x = kx + 52 + 6 * v + 10 * sin(m.t * 4 + 1.4)
    sy2 = ky + 16 + 60 * 0.78
    with layer("suncream_a", s1x, sy2, 0.78, 12 * v * sin(m.t * 3)):
        p.suncream_mini()
    with layer("suncream_b", s2x, sy2, 0.78, -12 * v * sin(m.t * 3 + 0.8)):
        p.suncream_mini()
    p.chain(kx - 16, ky + 12, s1x + 4, ky + 24)
    p.chain(kx + 16, ky + 12, s2x - 4, ky + 24)
    if u > 0.8:
        sparkle(454, 250 - 8 * v, 0.46 + 0.26 * v, 12, Y)
        shine(410, 572, 0.5 + 0.2 * v, 0, W)
        sparkle(152, 318 - 6 * v, 0.4 + 0.2 * v, -10, W)
    if happy:
        heart(478, 236, 0.74 + 0.2 * v, 14, K)


def used(m):
    """6컷: 반만 남은 립밤과 새 립밤을 나란히 세워 본다."""
    u, v, h, q = m.u, m.v, m.hit, m.look
    backdrop("wall")
    title(m.heading)
    x, y = 176 + 16 * u, 350 + 8 * v
    tilted = v > 0.35
    face(
        "why",
        x,
        y,
        0.92,
        7 - 10 * u + 9 * v,
        12 + 6 * u,
        "hmm" if not tilted else "worried" if v > 0.7 else "hmm",
        m.blink,
    )
    shadow(x + 126, 650, 1.42)
    # 테이블 위 새 립밤 세 개
    for j, (cx, c1, c2) in enumerate(((372, K, V), (432, Y, O), (492, M, G))):
        with layer("new_lipbalm" + str(j), cx, 512 + 4 * j + 4 * sin(j * 2), 0.9, 4):
            p.lipbalm(c=c1, cap=c2)
    # 왜콩이 든 반만 남은 립밤
    hx = 232 + 92 * u + 6 * h
    hy = 552 - 64 * u - 10 * v + 6 * h
    arm(x + 62, 440, hx - 30, hy + 40, "why")
    with layer("used_lipbalm", hx, hy, 0.92, 12 - 16 * u + 8 * v):
        p.lipbalm(used=True)
    palm(hx - 32, hy + 44, 0.98, 18)
    arm(x - 62, 446, x - 98, 560, "why")
    palm(x - 98, 560, 0.96, 16)
    if v > 0.3:
        txt("?", 330, 392 - 18 * v, 74 * (0.5 + 0.5 * v), R, 12, border=6, bcl=P)
        dash(268, 540, 362, 540, D, 2.4)
        ln(268, 524, 268, 552, w=3, col=D)
        ln(362, 524, 362, 552, w=3, col=D)


def spin_arrow(m):
    """7컷: 새로 사고 싶게 만드는 화살표 팻말."""
    u, v, h, q = m.u, m.v, m.hit, m.look
    backdrop("pad")
    title(m.heading)
    x, y = 168 + 20 * u, 348 + 8 * v
    face(
        "why",
        x,
        y,
        0.9,
        8 - 10 * u + 6 * v,
        13,
        "joy" if q > 0.4 else "hmm",
        m.blink,
    )
    shadow(x + 8, 652, 1.34)
    # 색 원반 줄
    for j, cl in enumerate((K, Y, M, O, E)):
        with layer("disc" + str(j), 104 + j * 46, 594 + 4 * (j % 2), 0.62, 6 * (j % 3 - 1)):
            oval(0, 0, 21, 21, cl, 2.8)
            ln(-8, -6, 2, -11, 10, -6, col=W, w=2.6)
    ax, ay = 330 - 20 * u, 468 + 10 * h - 8 * v
    arm(x + 60, 438, ax - 58, ay + 66, "why")
    with layer("arrow_board", ax, ay, 0.92, 4 - 6 * u + 4 * h):
        p.arrow_board(spin=180 * v + 24 * u)
    palm(ax - 60, ay + 68, 1.0, 18)
    arm(x - 62, 446, x - 98, 560, "why")
    palm(x - 98, 560, 0.96, 16)
    if v > 0.1:
        sparkle(ax + 106, ay - 78 - 10 * v, 0.46 + 0.3 * v, 12, Y)
        sparkle(ax - 126, ay - 66, 0.34 + 0.24 * v, -10, W)


def feed(m):
    """8컷: SNS 사진 속으로 걸어 들어온 가방이 광고판이 된다."""
    u, v, h, q = m.u, m.v, m.hit, m.look
    backdrop("sns")
    title(m.heading)
    cx, cy, cs = 270 + 4 * v, 430 + 6 * h, 1.0
    with layer("sns_card", cx, cy, cs, -3 + 5 * u - 4 * v):
        p.sns_card()
    # 프레임 안 사진: 가방과 매단 선크림
    bx = cx - 8 + 20 * (1 - u) - 14 * u * (1 - u)
    by = cy - 38 + 4 * v
    with layer("photo_bag", bx, by, 0.42, -6 + 8 * u + 3 * v):
        p.bag()
    with layer("photo_suncream", bx + 52 * 0.42 / 0.9 + 12 * u, by + 26, 0.46, 8 * sin(m.t * 4)):
        p.suncream()
    with layer("photo_lipbalm", bx - 48 * 0.42 / 0.9, by + 30, 0.44, -6 * sin(m.t * 4 + 1)):
        p.lipbalm()
    # 하트 반응
    if v > 0.02:
        for j, (hx, hy, hs, cl) in enumerate(((92, 292, 0.92, K), (456, 262, 0.76, R), (444, 540, 0.62, K), (88, 560, 0.56, O))):
            rise = -34 * ease(v) * (0.6 + 0.2 * j)
            with at(hx + 8 * sin(m.t * 5 + j), hy + rise, hs * (0.5 + 0.55 * ease(v)), 10 * (j - 1.5)):
                heart(0, 0, 1, 0, cl)
        sparkle(148, 214 + 8 * v, 0.5 + 0.4 * v, 12, Y)
        sparkle(420, 634, 0.4 + 0.3 * v, -8, W)
    for j in range(3):
        ln(56 + j * 26, 646 - j * 14, 108 + j * 26, 646 - j * 14, w=4.4, col=D)
    if u < 0.7:
        for j in range(2):
            ln(110 + j * 36, 610, 132 + j * 36, 610, w=5, col=I)


def store(m):
    """9컷: 퓌 일본 직영점의 미니 화장품 꾸미기 체험 공간."""
    u, v, h, q = m.u, m.v, m.hit, m.look
    backdrop("store")
    title(m.heading)
    # 거울 아치
    with layer("mirror", 338, 372, 1.0, 0):
        shape([-112, 168, -112, -32, -88, -116, 0, -156, 88, -116, 112, -32, 112, 168], "#e8f6f2", 4.4, D)
        shape([-92, 152, -92, -30, -72, -100, 0, -134, 72, -100, 92, -30, 92, 152], "#bfe3e6", 2.4, D)
        ln(-62, 136, -62, -40, -46, -88, col=W, w=6)
        ln(58, 78, 58, 124, col=W, w=5)
    with layer("fwee_sign", 462 + 5 * h, 276 + 4 * v, 0.72, 3 + 4 * h):
        p.fwee_sign()
    # 카운터
    box(270, 604, 580, 136, 10, "#e7c18f", 4, S)
    box(270, 556, 600, 30, 8, "#f6e2bd", 3.4, S)
    dash(-268, 590, 268, 590, P, 2.2)
    hatch(-230, 646, 12, S, 1.1)
    # 미니 케이스와 스티커
    with layer("mini_case", 356 + 6 * u, 494 + 8 * h + 6 * v, 0.9, 5 - 4 * u + 3 * h):
        p.mini_case(stick=u)
    # 왜콩
    x, y = 148 + 16 * u, 338 + 8 * v
    face(
        "why",
        x,
        y,
        0.86,
        8 - 10 * u + 5 * v,
        14,
        "joy" if q > 0.35 else "hmm",
        m.blink,
    )
    shadow(x + 6, 648, 1.24)
    tx, ty = 250 + 74 * u + 8 * v, 404 + 70 * u + 6 * h
    arm(x + 58, 438, tx - 24, ty + 20, "why")
    with at(tx + 16, ty - 26, 0.62, 16):
        star(0, 0, 1, 0, Y)
    palm(tx, ty, 0.98, 18)
    arm(x - 62, 446, x - 98, 556, "why")
    palm(x - 98, 556, 0.96, 16)
    if v > 0.1:
        sparkle(406, 336 - 8 * v, 0.44 + 0.3 * v, 12, W)
        sparkle(268, 300, 0.32 + 0.2 * v, -10, Y)
        shine(300, 570, 0.42 + 0.2 * v, 0, W)


def find(m):
    """10컷: 첫 가방으로 돌아온 왜콩이 매단 화장품을 집어 올린다."""
    u, v, h, q = m.u, m.v, m.hit, m.look
    backdrop("wall")
    title(m.heading)
    bx, by, bs = 300, 404, 1.04
    (sx, sy, sc), (mx, my, lc) = hung_bag(bx, by, bs, 2 * sin(m.i * 0.14), swing=1 + 2 * (u + v) * sin(m.t * 5), lift=0)
    x, y = 142 + 22 * u, 352 + 8 * v
    face(
        "why",
        x,
        y,
        0.86,
        6 - 8 * u + 6 * v,
        10 + 8 * u,
        "hmm" if q < 0.45 else "grin",
        m.blink,
    )
    shadow(x + 6, 650, 1.28)
    tx = x + 96 + 110 * u + 18 * v
    ty = y + 54 + 34 * u - 34 * v + 8 * h
    arm(x + 60, 440, tx - 26, ty + 22, "why")
    palm(tx, ty, 0.98, 22)
    arm(x - 60, 446, x - 98, 560, "why")
    palm(x - 98, 560, 0.96, 16)
    if u > 0.8:
        sparkle(sx + 30, sy - 40 - 10 * v, 0.5 + 0.3 * v, 12, Y)
    if v > 0.3:
        txt("?", 92, 434 - 16 * v, 62 * v + 14, R, -10, border=6, bcl=P)


def jewelry(m):
    """11컷: 화장품 키링이 목걸이·반지처럼 취향을 보여주는 액세서리가 된다."""
    u, v, h, q = m.u, m.v, m.hit, m.look
    backdrop("tray")
    title(m.heading)
    tx, ty, ts = 270, 512 + 6 * h, 1.0
    with layer("jewelry_tray", tx, ty, ts, -3 + 4 * u - 3 * v):
        p.jewelry_tray()
    # 트레이 위 화장품 키링: 고리에 선크림 미니와 립밤이 나란히
    kx = 96 + 52 * u + 8 * v
    ky = 390 + 96 * u + 8 * h - 22 * v
    with layer("charm_ring", kx, ky, 0.92, 16 * u + 10 * v * sin(m.t * 4)):
        p.ring()
        p.chain(-26, 12, -32, 40)
        p.chain(22, 12, 32, 40)
    with layer("charm_suncream_mini", kx - 30, ky + 84 + 4 * sin(m.t * 4), 0.72, -10 * v):
        p.suncream_mini()
    with layer("charm_lipbalm_mini", kx + 30, ky + 94 + 4 * sin(m.t * 4 + 1.2), 0.76, 10 * v):
        p.lipbalm()
    x, y = 268 + 12 * u, 214 - 8 * u + 6 * v
    face(
        "why",
        x,
        y,
        0.68,
        5 - 8 * u + 5 * v,
        8,
        "joy" if q > 0.35 else "hmm",
        m.blink,
    )
    arm(x + 48, 318, kx + 26, ky + 4, "why")
    palm(kx + 28, ky + 4, 0.98, 22)
    arm(x - 48, 322, x - 92, 412, "why")
    palm(x - 92, 412, 0.94, 16)
    if v > 0.05:
        for j, (sx, sy, sz) in enumerate(((86, 408, 0.62), (466, 384, 0.5), (300, 630, 0.42), (138, 596, 0.36))):
            sparkle(sx, sy - 14 * v * (j % 2), sz * (0.6 + 0.45 * v) * (0.75 + 0.25 * sin(m.t * 5 + j)), 10 * j, Y if j % 2 else W)
        shine(kx - 18, ky + 44, 0.54 + 0.3 * v, -8, W)
        shine(446, 470, 0.36 + 0.2 * v, 8, W)


DRAW = [hang, phone, pop, fan, shop, used, feed, store, find, jewelry, hang]


def scene(t):
    parts.clear()
    m = Motion(round(t * 15))
    DRAW[m.n - 1](m)
    if m.n != len(CUTS):
        with layer("source"):
            txt(
                "뉴스1 · 파이낸셜뉴스 2026.12.20",
                253,
                823,
                19,
                P if m.n == 5 else D,
                font=1,
                mw=425,
                border=3,
                bcl=D if m.n == 5 else P,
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
    sheet.save(dest / "039_storyboard_4x4.png")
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
