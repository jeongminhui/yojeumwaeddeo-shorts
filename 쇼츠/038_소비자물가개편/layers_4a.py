"""038의 키 포즈와 4B 동작 레이어. CLI는 4A 장면표만 만든다. 기존 검수 기록은 덮어쓰지 않는다.

저장소 루트에서 python -B 쇼츠/038_소비자물가개편/layers_4a.py work/038-proof
"""

import argparse
import hashlib
import json
from pathlib import Path
from random import Random

import props as p
from motion_4b import Motion
from drawing import (
    BLUE,
    CORAL,
    GOLD,
    MINT,
    RED,
    SIZE,
    TEAL,
    Grip,
    I,
    P,
    Pose,
    W,
    blush,
    burst,
    composite,
    face,
    grain,
    hands,
    heading,
    images,
    layer,
    ln,
    parts,
    profile,
    register,
    reset,
    sleeves,
    source,
    tag,
    tail,
    torso,
)
from PIL import Image
from timeline import (
    CUTS,
    FPS,
    HERE,
    ITEMS,
    KEYS,
    PLAN,
    QUESTION,
    START,
    STORY,
    WAV,
    caption,
    check_timing,
    still_review,
)
from timeline import ink as k

from tools.handdrawn_v3.ink import at, box, dot, oval, shape


def boards(top=0, seam=240, tilt=0):
    """바닥과 상판의 고정된 나뭇결. 세트마다 판 폭과 기울기가 다르다."""
    rng = Random(38)
    with at(0, top, 1, tilt):
        for y in range(seam, 1100 - top, seam):
            ln(-15, y, 233, y + 4, 630, y - 2, w=3, col="#bc7644")
            ln(-15, y + 4, 261, y + 8, 610, y + 2, w=2.5, col="#ffda97")
        for y in range(18, 1090 - top, 27):
            x = rng.randint(-60, 470)
            for a in (x, x + 291 if x < 200 else x - 284):
                w = rng.randint(52, 190)
                ln(a, y, a + w * 0.45, y - 3, a + w, y + 1, w=2.5, col="#cf8652")
                ln(a + 14, y + 4, a + w * 0.62, y + 2, w=2, col="#ffdb9e")
        for x, y in [(69, 88), (367, 316), (91, 644), (416, 884)]:
            oval(x, y, 36, 7, None, 2.4, "#c98045")
            oval(x, y, 17, 3, "#c98045", 0)


def inspect_bill(m=Motion(CUTS[0].key)):
    with layer("background"):
        k.bg("#f3bb77")
        boards(seam=231)
    bowl = Pose(119, 311, 0.91)
    p.top_bowl(bowl)
    p.utensils(Pose(335, 259, 0.98, 14))
    p.pen(Pose(426, 493, 1.02, 3))
    bill = m.pose(Pose(209, 525, 1.14, 6), (24, 45, -10), (6, 3, -3), (-3, -3, 1))
    scan = 1 - m.ease(0, 15)
    lens = Pose(*bill.point(53 - 151 * scan, -51 + 18 * scan), 0.98 - 0.13 * scan, -70 + m.value(12, 5, -4))
    grips = Grip(bill, -128, 60, 0.95, -21), Grip(lens, 0, 119, 0.84, 37)
    p.statement(bill, 0, under_lens=True)
    p.lens(lens, enlarge=m.i >= 13, focus=0.77 + 0.23 * m.ease(13, 26))
    sleeves("roll", grips, ((-35, 765), (595, 760)))
    hands("roll", *grips)
    # 딱지가 종이 아래쪽에서 렌즈 안을 들여다보는 옆얼굴.
    peek = m.pose(Pose(373, 660, 0.63, -31), (14, 60, 12), (8, 27, 5), (-5, -5, -5))
    with layer("roll_torso", peek):
        shape([-100, 39, 70, 24, 76, 626, -99, 656], W, 6, k=0.08)
        for y in (136, 162, 188):
            ln(-66, y, 35, y, w=5, col="#826041")
    with layer("roll_head", peek):
        shape([-105, -63, 87, -73, 54, 126, -102, 92, -114, 9], W, 6, k=0.44)
        box(-6, -75, 214, 47, 21, W, 6)
        oval(79, -75, 23, 24, "#ffe5a9", 5)
        ln(77, -53, 90, -65, 83, -81, 73, -76, 77, -71, w=5)
        blush(21, 10, 1)
    with layer("roll_eyes", peek.child(m.value(-15, -8, 3), -6 * m.pulse(8, 24))):
        oval(-57, -5, 19, 24, I, 2)
        dot(-62, -14, 6, W)
        ln(-84, -33, -70, -41, -48, -39, w=6)
    with layer("roll_mouth", peek):
        oval(-83, 40, 12, 15 - 9 * (1 - m.ease(11, 25)), "#8c3629", 5)
    m.accents((34, 422, 0.7), (421, 236, 0.52), ticks=((348, 415, -23, 0.84),))


def second_circle(m=Motion(CUTS[1].key)):
    with layer("background"):
        k.bg("#e7a460")
        boards(seam=235)
        shape([-30, 202, 555, 105, 561, 941, -33, 978], "#ffe9b7", 4, k=0.05)
    roll = m.pose(Pose(316, 244, 0.62, 6), (-52, 26, -14), (4, -8, 6), (-9, 7, -6))
    torso("roll", roll)
    face(
        "roll",
        roll,
        "focus" if m.i >= 46 else "watch",
        m.value(-10, 10),
        opening=1 - 0.82 * m.pulse(42, 45),
    )
    bill = m.pose(Pose(211, 484, 0.98, -9), (7, 13, 3), (-3, -5, -1), (1, 2, 1))
    tip = p.close_bill(bill, m.ease(32, 49), m.ease(48, 52))
    pen = Pose(tip[0], tip[1] - m.value(0, 0, 30), 1.32, 6 + m.value(30, -8, -6) + 11 * m.pulse(33, 45))
    grips = Grip(bill, -135, -146, 0.94, -12), Grip(pen, 0, -68, 1.04, 22)
    sleeves("roll", grips, ((-28, 192), (521, 297)))
    p.pen(pen)
    p.lens(Pose(86, 670, 0.73, -68))
    hands("roll", *grips)
    m.accents((98, 239, 0.89), (335, 616, 0.62), ticks=((423, 526, 26, 0.93), (162, 278, 197, 0.85)))


def cart_surprise(m=Motion(CUTS[2].key)):
    with layer("background"):
        k.bg("#ffe168")
        box(260, 611, 610, 64, 0, "#82dfbd", 4)
        ln(0, 589, 540, 589, w=5, col="#d0ffda")
        box(270, 818, 580, 359, 0, "#f1b470", 4)
        boards(643, 104)
        for x in (64, 239, 433):
            ln(x, 645, x + (x - 290) * 0.65, 961, w=3, col="#ac6533")
        oval(234, 733, 171, 18, "#cf8644", 0)
    roll = m.pose(Pose(177, 327, 0.71, -6), (-13, 10, 10, -0.10), (12, 18, 6, -0.08), (-4, -6, -4, 0.014))
    leap = m.pulse(85, 93)
    roll = Pose(roll.x, roll.y - 10 * leap, roll.s + 0.038 * leap, roll.a + 4 * leap)
    torso("roll", roll)
    face(
        "roll",
        roll,
        "shock" if m.i >= 75 else "focus",
        10 - 14 * (1 - m.ease(74, 81)),
        2,
        opening=1 + 0.14 * leap - 0.85 * m.pulse(72, 75),
        mouth=1 + 0.22 * leap - 0.42 * (1 - m.ease(75, 81)),
        drop_size=m.ease(74, 81) + 0.26 * leap,
    )
    desk = Pose(223, 434, 1, -2)
    with layer("desk_edge", desk):
        for x in (-184, 245):
            shape([x - 16, 12, x + 19, 12, x + 35, 252, x - 4, 254], "#b96a38", 5, k=0.06)
            ln(x + 2, 52, x + 14, 240, w=4, col="#ee9f58")
        box(16, 27, 659, 58, 2, "#b7602f", 5)
        box(13, 2, 654, 26, 5, "#ffbf71", 5)
        ln(-230, -4, 225, -5, w=5, col="#ffdf95")
    bill = m.pose(Pose(185, 482, 0.83, -5), (25, -17, 8, -0.1), (-6, 14, -5), (6, -4, 3))
    grips = Grip(bill, -135, -73, 0.70, -12), Grip(desk, 76, -12, 0.69, 12)
    sleeves("roll", grips, ((60, 376), (278, 387)))
    p.mala(Pose(368, 376, 0.61, -2))
    p.statement(bill)
    hands("roll", *grips)
    slip = 1 - m.ease(73, 81)
    lens = Pose(
        396 - 31 * slip - 9 * m.ease(81, 92),
        505 - 62 * slip + 16 * m.pulse(81, 92),
        0.654,
        157 - 46 * slip + 21 * m.ease(81, 92),
    )
    p.lens(lens)
    with layer("speed"), at(383, 442, m.ease(73, 78), 0), at(-383, -442):
        ln(332, 440, 337, 456, 348, 466, w=4)
        ln(400, 432, 412, 444, 419, 459, w=3)
        ln(428, 439, 435, 451, w=3.5)
    # 제동 후 뒷바퀴를 축으로 앞바퀴가 들렸다가 마루로 내려온다.
    travel = 1 - m.ease(63, 74)
    tilt = -8 * m.ease(73, 81) * (1 - m.ease(81, 91))
    cart = Pose(230 - 124 * travel, 636 + 1.25 * tilt, 0.95, tilt)
    p.trolley(cart, spin=-318 * travel)
    p.dust(cart)
    m.accents(
        (40, 298, 0.72),
        (419, 249, 0.78),
        (445, 625, 0.81),
        ticks=((383, 690, 22, 0.94),),
        surprise=(338, 265, 1.1, 17),
    )


def pull_cart(m=Motion(CUTS[3].key)):
    p.market()
    cat = m.pose(Pose(346, 466, 0.479, 22), (2, -26, -22), (-39, 3, -37), (5, 8, 3))
    pull = 1 - m.ease(108, 119)
    cart = Pose(141 - 27 * pull + 6 * m.ease(119, 122), 588 + 12 * pull, 0.745, 11 - 11 * pull)
    reach = 1 - m.ease(94, 108)
    grips = (
        Grip(cart, 157 + 67 * reach, -99 - 44 * reach, 0.61, -40),
        Grip(cart, 265 + 77 * reach, -99 + 45 * reach, 0.61, 6),
    )
    tail(m.pose(Pose(367, 629, 0.93, 11), (-13, -1, -29), (-15, 0, -42), (0, 0, -8)))
    with layer("cat_legs"):
        for x, y, a in [(262 + 41 * reach, 658 - 28 * m.pulse(94, 109), 41 - 24 * reach), (380, 662, -23)]:
            with at(x, y, 1, a):
                box(0, -24, 43, 85, 21, "#ffca75", 4)
                oval(0, 15, 26, 20, W, 4)
                ln(-10, 0, -9, 6, w=2.5)
    torso("cat", m.pose(Pose(352, 459, 0.53, 13), (-4, -4, -6), (-28, 4, -19), (4, 5, 2)))
    sleeves("cat", grips, ((282, 552), (380, 539)), ((266, 558), (374, 573)))
    face("cat", cat, "stars" if m.i >= 110 else "peek", -12, sweat=1, drop_size=m.ease(106, 116))
    p.trolley(cart, True, spin=-85 * pull)
    hands("cat", *grips)
    with layer("speed"):
        for x, y in ((8, 486), (34, 461), (26, 504)):
            ln(x, y, x + 68 * m.ease(106, 111), y + 13 * m.ease(106, 111), w=4)
        ln(411, 681, 411 + 32 * m.ease(106, 111), 681, w=4)
    m.accents((64, 440, 0.77), (475, 388, 0.6), ticks=((460, 494, 14, 0.79), (51, 693, 141, 0.7)))


def fan_cards(m=Motion(CUTS[4].key)):
    p.basket_interior()
    cat = m.pose(Pose(232, 359, 0.851, -5), (6, -21, 10, -0.19), (-6, 5, -4, 0.021), (3, -6, 3))
    with layer("ceiling_lights"):
        for x, y, r in [(156, 223, 27), (284, 217, 25)]:
            oval(x, y, r + 8, r * 0.58 + 6, "#6dbda9", 3.3, a=-17 if x < 230 else 20)
            oval(x, y, r, r * 0.58, "#fffccb", 3, a=-17 if x < 230 else 20)
    torso("cat", cat)
    face(
        "cat",
        cat,
        "stars" if m.i >= 139 else "peek",
        m.value(-9, 7),
        opening=1 - 0.9 * m.pulse(136, 139),
        mouth=1 - 0.4 * (1 - m.ease(137, 149)),
    )
    meal = m.pose(Pose(106, 572, 1.12, -20), (83, 35, 22, -0.21), (54, 1, 16, -0.05), (-2, -6, -3))
    ev = m.pose(Pose(355, 560, 1.12, 18), (-79, 42, -22, -0.21), (-28, 21, -10, -0.07), (3, -7, 2))
    chat = m.pose(Pose(230, 548, 1.23, -1), (4, 78, 9, -0.28), (6, -12, 6, -0.02), (0, 3, -1))
    grips = Grip(meal, -43, 78, 0.91, -11), Grip(ev, 44, 89, 0.84, 11)
    sleeves(
        "cat",
        grips,
        ((98 + m.value(64, 11), 478 + m.value(-32, 5)), (368 + m.value(-51, -7), 468 + m.value(-23, 9))),
        ((55 + m.value(51, 13), 572), (422 + m.value(-54, -6), 550)),
    )
    p.item_card(meal, "meal_kit", ["밀키트"])
    p.item_card(ev, "ev_charge", ["전기차", "충전료"])
    p.item_card(chat, "chat_subscription", ["챗GPT", "구독료"])
    hands("cat", *grips)
    m.accents(
        (73, 291, 0.71),
        (429, 422, 0.65),
        (253, 674, 0.6),
        hearts=((41, 345, 0.83, -15), (408, 249, 0.81, 18)),
        ticks=((32, 433, 173, 0.7),),
    )


def sort_items(m=Motion(CUTS[5].key)):
    p.display_wall()
    cat = m.pose(Pose(324, 275, 0.48, 7), (16, -3, 6), (-20, 6, -16), (-9, -3, -8))
    tail(m.pose(Pose(407, 388, 0.83, 8), (-13, -1, -28), (-4, 0, -17), (1, -7, 11)))
    grin = m.pulse(179, 187)
    cat = cat.child(0, -16 * grin, 1 + 0.052 * grin, 7 * grin)
    torso("cat", cat)
    face("cat", cat, "smile" if m.i >= 173 else "watch", m.value(-8, 10), mouth=1 + 0.37 * grin)
    rail = Pose(0, 470, 1, 8)

    def insert(x, angle, delay):
        h = 1 - m.ease(153 + delay, 162 + delay)
        return rail.child(x + 12 * h, -98 - 46 * h, 0.96, angle + 10 * h)

    meal = insert(59, -12, 0)
    ev = insert(163, -10, 3)
    chat = insert(267, -6, 6)
    fall = m.ease(168, 176)
    # 손등이 밀어낸 뒤에는 두 팻말의 낙하 속도와 회전 방향을 달리한다.
    fern = Pose(
        346 + 48 * fall - 48 * m.ease(176, 186),
        411 + 50 * fall**2 + 114 * m.ease(176, 186),
        0.73,
        4 + 51 * fall + 88 * m.ease(176, 186),
    )
    gas = Pose(
        322 + 30 * fall - 173 * m.ease(176, 186),
        469 + 110 * fall**2 - 6 * m.ease(176, 186),
        0.87,
        10 - 30 * fall + 46 * m.ease(176, 186),
    )
    wrist = fern if m.i <= 176 else Pose(394, 461, 0.73, 55).child(-101, -38 * m.ease(176, 186))
    grips = (
        Grip(chat, 48, -56, 0.58, -8),
        Grip(wrist, -101 if wrist is fern else 0, -54 * (1 - m.ease(156, 168)), 0.62, 24),
    )
    sleeves("cat", grips, ((282, 345), (384, 354)), ((305, 352), (414, 376)))
    p.shelf(rail)
    p.item_card(meal, "meal_kit", ["밀키트"], stand=True)
    p.item_card(ev, "ev_charge", ["전기차", "충전료"], stand=True)
    p.item_card(chat, "chat_subscription", ["챗GPT", "구독료"], stand=True)
    p.placard(fern, "bracken", "고사리", 151, True)
    p.placard(gas, "butane", "부탄가스", 176, True)
    hands("cat", *grips)
    with layer("speed"), at(387, 445, m.ease(167, 174), 0), at(-387, -445):
        ln(418, 392, 437, 416, 443, 439, w=4)
        ln(440, 401, 453, 425, w=3.5)
        ln(347, 470, 353, 485, 365, 499, w=4)
        ln(330, 490, 336, 509, w=3.5)
    with layer("item_legend"):
        box(231, 678, 426, 83, 13, W, 4)
        tag(ITEMS[0], 231, 661, 23, TEAL, 409)
        tag(ITEMS[1], 231, 696, 25, "#d53412", 395)
    m.accents((212, 218, 0.62), (448, 275, 0.7), (96, 588, 0.67), ticks=((436, 504, 17, 0.7),))


def living_room():
    with layer("background"):
        k.bg("#cfe9dd")
        shape([-8, 383, 552, 322, 550, 980, -6, 982], "#f3bb80", 4, k=0.02)
        ln(-5, 370, 545, 310, w=17, col="#fff4ca")
        ln(-5, 360, 545, 300, w=3)
        boards(390, 119, -6)
        # 소파의 팔걸이와 접혀 넘어간 주황 담요
        with at(456, 348, 1, 11):
            box(-35, 108, 31, 84, 6, "#83512e", 3.4)
            box(53, -21, 294, 174, 29, "#60bda2", 4.6)
            box(57, 61, 270, 92, 22, "#41a489", 4)
            box(59, 30, 262, 75, 24, "#93e2ba", 4.6)
            with at(10, -34, 1, -26):
                box(0, 0, 109, 100, 24, CORAL, 4.4)
                ln(-39, -28, -18, -35, 22, -34, w=4, col="#ffb17e")
                ln(-4, -5, 5, 2, w=3.2)
            box(-79, 44, 60, 124, 20, "#80d8b6", 4)
            shape([54, -2, 140, -1, 144, 90, 71, 122, 60, 37, 12, 34], "#ff962c", 4, k=0.27)
            for y in (56, 78):
                ln(69, y, 121, y - 12, w=7, col="#ffe778")
        # 벽 액자, 스탠드
        with at(474, 172, 0.83, -6):
            box(0, 0, 97, 111, 4, "#dd894a", 4.4)
            box(0, 0, 78, 91, 2, P, 3)
            k.heart(0, 2, 1.05, -10)
        oval(59, 432, 48, 16, "#c17b4c", 0)
        oval(54, 423, 45, 15, GOLD, 4)
        ln(54, 425, 54, 256, w=11)
        ln(54, 425, 54, 256, w=5, col="#fffad5")
        oval(54, 299, 20, 23, "#fff691", 3)
        shape([18, 227, 85, 226, 113, 296, -5, 301], "#ffb042", 4.5, k=0.12)
        ln(20, 285, 89, 281, w=6, col=P)
    with layer("rug"):
        for i, c in enumerate(("#d88b4d", P, "#ffac53", P, "#ffb158", P)):
            oval(251, 637 - i, 306 - i * 25, 177 - i * 15, c, 3.5 if i == 0 else 0, a=-8)
        oval(221, 555, 156, 45, "#e8be85", 0, a=-9)


def lift_cart(m=Motion(CUTS[6].key)):
    living_room()
    bean = m.pose(Pose(202, 321, 0.64, 10), (26, -8, -16), (-9, 17, -9), (-6, 9, 5))
    with layer("bean_legs"):
        for x, y, a in ((117, 528, -12), (284, 503, -33)):
            oval(x - 34, y - 12, 45, 28, W, 4, a=a)
            oval(x, y, 46, 41, W, 4.6)
    torso("bean", Pose(199, 329, 0.59, -7))
    face(
        "bean",
        bean,
        "worried" if m.i >= 202 else "peek",
        8 + m.value(-18, -6, -9),
        1,
        drop_size=m.ease(202, 211),
        opening=1 - 0.86 * m.pulse(199, 202),
    )
    cart = m.pose(Pose(225, 476, 0.81, 12), (0, 34, -21), (-10, -7, -12), (4, 6, 4))
    grips = Grip(cart, -142, -24, 0.75, -26), Grip(cart, 140, -24, 0.75, 32)
    sleeves("bean", grips, ((121, 406), (272, 414)), ((83, 474), (320, 449)))
    p.cart_back(cart)
    p.cart_front(cart)
    hands("bean", *grips)
    p.payment_roll(
        cart.child(12, -5, 1.13, -15 + m.value(22, 16, -6)),
        0.33 + 0.67 * m.ease(198, 211) + 0.031 * m.pulse(211, 216),
    )
    p.phone(Pose(79, 597, 0.78, -17))
    p.rent(Pose(361, 614, 0.9, 14))
    m.accents((92, 224, 0.67), (406, 504, 0.61), ticks=((299, 280, -41, 0.79), (281, 610, 158, 0.6)))


def raise_rent(m=Motion(CUTS[7].key)):
    with layer("background"):
        k.bg("#fff0cf")
        shape([-9, 762, 549, 700, 553, 971, -9, 971], "#f7d392", 4, k=0.02)
        ln(0, 747, 550, 685, w=7, col="#ffba6a")
        oval(391, 711, 131, 19, "#da9950", 0)
        for y in (187, 728, 911):
            ln(475, y, 534, y - 15, w=5, col="#ffdda5")
        for x in (38, 89, 132):
            ln(x, 819, x + 15, 956, w=3, col="#ffdda5")
    graph = Pose(166, 417, 0.9, -3)
    lift = 93 * (1 - m.ease(228, 238)) - 6 * m.pulse(238, 245)
    p.wall_chart(graph, lift)
    bean = m.pose(Pose(363, 371, 0.593, 3), (-8, 32, -12), (-7, 39, -10), (-5, -8, 6))
    with layer("bean_legs"):
        for x, a in ((344, 12), (418, -13)):
            with at(x, 630, 1, a):
                box(0, 0, 54, 165, 26, W, 4.7)
    torso("bean", Pose(376, 389, 0.657, -4))
    profile(bean)
    notice = m.pose(Pose(359, 594, 0.84, 12), (-29, -4, -18), (-14, -26, 4), (-7, 9, -6))
    grips = (
        Grip(graph, 91 + 8 * (1 - m.ease(218, 228)), -23 + lift, 0.76, -39 + m.value(55, 19, 5)),
        Grip(notice, 77, 12, 0.75, 15),
    )
    sleeves("bean", grips, ((347, 489), (435, 506)), ((301, 491), (466, 575)))
    p.rent(notice)
    hands("bean", *grips)
    m.accents((43, 331, 0.6), (431, 254, 0.8), ticks=((300, 282, -27, 0.95), (189, 332, 208, 0.61)))


def first_rate(m=Motion(CUTS[8].key)):
    with layer("background"):
        k.bg("#1c8a83")
        for j in range(27):
            for i in range(16):
                x, y = 36 * i + 18 * (j % 2), 36 * j
                dot(x, y, 2 + abs(x - 248) / 78, "#359f94")
        for x, y, r in (
            (450, 109, 21),
            (27, 306, 16),
            (508, 524, 32),
            (100, 871, 21),
            (423, 761, 15),
            (332, 910, 9),
        ):
            oval(x, y, r, r, None, 3, "#83dbb2")
            dot(x - 0.32 * r, y - 0.35 * r, 0.23 * r, W)
    bean = m.pose(Pose(288, 368, 0.72, 4), (-24, 48, -9), (14, 8, 8), (0, 1, 0))
    # 판 위로 나온 부분만 그려서 얼굴을 사각형으로 잘라내지 않는다.
    with layer("bean_head", bean):
        shape(
            [
                -177,
                52,
                -169,
                -42,
                -128,
                -96,
                -66,
                -131,
                17,
                -137,
                101,
                -118,
                156,
                -74,
                176,
                32,
                176,
                77,
                -175,
                88,
            ],
            W,
            6.1,
            k=0.72,
        )
        ln(-7, -134, -17, -171, -45, -181, w=6)
        ln(-4, -134, 14, -168, 36, -167, w=6)
        for d in (-1, 1):
            blush(123 * d, 41, d)
    with layer("bean_eyes", bean):
        for d in (-1, 1):
            with at(69 * d, -8):
                oval(0, 0, 38, 40, W, 5.5)
                dx = 4 - 18 * (1 - m.ease(272, 290)) + 6 * m.pulse(286, 298)
                dy = 16 - 20 * (1 - m.ease(268, 283))
                oval(dx, dy, 17, 20, I, 0)
                dot(dx - 7, dy - 8, 5, W)
                ln(-23, -50, 1, -62, 26, -59, w=6)
    panel = m.pose(Pose(233, 555, 0.99), (0, 38, -1), (-2, -10, 1))
    grips = Grip(panel, -183, -22, 0.81, -16), Grip(panel, 184, -22, 0.81, 16)
    sleeves(
        "bean",
        grips,
        ((101 + m.value(48, 0), 430 + m.value(50, -9)), (386, 422 + m.value(50, -9))),
        ((40, 470 + m.value(54, -9)), (438, 473 + m.value(54, -9))),
    )
    p.calendar(m.pose(Pose(114, 329, 1, -12), (0, 18, 14), (3, -15, -8)), m.ease(259, 272))
    p.november(
        panel, 0.01 + 0.99 * m.ease(267, 282), 0.02 + 0.98 * m.ease(279, 296) + 0.13 * m.pulse(288, 298)
    )
    hands("bean", *grips)
    m.accents((39, 222, 0.64), (427, 319, 0.75), (477, 662, 0.86), ticks=((416, 260, -36, 0.81),))


def new_rate(m=Motion(CUTS[9].key)):
    burst("#ffb676", "#fff396", (233, 400), -3)
    with layer("confetti"):
        for j, (x, y, a) in enumerate(
            [
                (56, 167, 16),
                (487, 217, 47),
                (122, 244, 54),
                (421, 158, 19),
                (23, 473, -45),
                (471, 492, 14),
                (71, 737, 31),
                (455, 778, -25),
                (83, 873, 44),
                (425, 921, 16),
                (331, 851, -23),
                (163, 935, -17),
            ]
        ):
            with at(x, y + m.value(-55, -39, 28), 1, a + m.value(-57, -24, 45)):
                box(0, 0, 12, 27, 2, (MINT, RED, BLUE, GOLD)[j % 4], 2.2)
    bean = m.pose(Pose(229, 349, 0.969, 4), (-8, 42, -12, -0.16), (6, 24, 6, -0.11), (1, 10, -5, -0.03))
    torso("bean", bean)
    face(
        "bean",
        bean,
        "wow" if m.i >= 318 else "peek",
        m.value(-13, 13),
        1,
        opening=1 - 0.74 * m.pulse(315, 318),
        mouth=1 - 0.5 * (1 - m.ease(318, 332)) - 0.28 * m.ease(332, 343),
        drop_size=m.ease(318, 329),
    )
    cart = m.pose(Pose(295, 540, 0.82, -4), (-33, -27, -7), (-14, -21, 4), (-8, 4, 3))
    panel = m.pose(Pose(233, 633, 0.95), (0, 14, 2), (3, -4, -2), (-2, -4, 1))
    grips = Grip(panel, -193, -50, 0.81, -19), Grip(cart, 145, -20, 0.74, 19)
    sleeves("bean", grips, ((115, 470), (361, 463)), ((64, 500), (399, 474)))
    p.cart_back(cart)
    p.contents(cart)
    p.cart_front(cart)
    p.rate_step(panel, 0.001 + 0.999 * m.ease(309, 316) + 0.061 * m.pulse(316, 324))
    hands("bean", *grips)
    m.accents(
        (39, 230, 0.87),
        (421, 409, 0.72),
        (468, 590, 0.76),
        (377, 891, 0.68),
        (132, 487, 0.91),
        hearts=((55, 435, 1.2, -19), (375, 225, 0.96, 18), (65, 853, 1, 14)),
        surprise=(440, 290, 1.17, 19),
        ticks=((463, 644, 4, 0.94),),
    )


def borrow_lens(m=Motion(CUTS[10].key)):
    with layer("background"):
        k.bg("#fff1cf")
        with at(74, 252, 1, -7):
            box(0, 0, 108, 107, 5, "#e69344", 4)
            box(0, 0, 88, 86, 2, W, 3.8)
            oval(1, 0, 33, 30, None, 6, RED, a=11)
            shape([-22, 1, 22, 1, 14, 16, -12, 16], RED, 2.8, k=0.3)
            oval(0, 1, 22, 6, GOLD, 2.8)
            ln(9, 1, 27, -18, w=3)
        for x in (483, 517):
            ln(x, 0, x - 7, 472, w=14, col="#ffe5aa")
        shape([-8, 567, 546, 404, 549, 969, -8, 980], "#ffe096", 4, k=0.03)
    p.pendant()
    roll = m.pose(Pose(363, 367, 0.39, 7), (4, 46, -15), (-6, 32, -9), (5, 11, 5))
    torso("roll", roll)
    face("roll", roll, "smile" if m.i >= 369 else "watch", -7, mouth=1 - 0.3 * m.pulse(377, 391))
    chair = Pose(366, 448, 1, -8)
    watch = Grip(chair, -60, -9, 0.45, -16), Grip(chair, 59, -10, 0.45, 15)
    sleeves("roll", watch, ((318, 406 + m.value(31, 20)), (414, 412 + m.value(30, 19))))
    with layer("chair", chair):
        for x in (-67, 67):
            box(x, 54, 22, 158, 8, "#b85c2c", 4)
        box(0, 12, 184, 56, 14, "#df8539", 4.8)
        ln(-76, -6, 68, -6, w=5, col="#ffbd74")
    hands("roll", *watch)
    bean = m.pose(Pose(151, 389, 0.59, 23), (-11, -68, -26), (-4, -17, -13), (6, 9, 5))
    torso("bean", m.pose(Pose(114, 400, 0.69, 16), (0, -59, -17), (2, -17, -9), (2, 12, 3)))
    face(
        "bean",
        bean,
        "peek",
        12 + m.value(-15, -7, -6),
        opening=1 - 0.9 * m.pulse(365, 368),
        mouth=1 - 0.38 * m.pulse(379, 392),
    )
    with layer("counter"):
        shape([-50, 583, 517, 431, 625, 687, 17, 988, -74, 920], "#f4bf80", 5, k=0.075)
        for j in range(7):
            ln(-28, 600 + j * 58, 580, 428 + j * 44, w=2.5, col="#d99254")
        shape([-55, 957, 569, 645, 561, 706, -25, 1003], "#b76132", 5, k=0.03)
        ln(12, 939, 560, 668, w=7, col="#ffdf9a")
        shape([418, 773, 461, 746, 450, 962, 407, 980], "#a6542c", 4, k=0.06)
    bill = m.pose(Pose(267, 587, 0.913, -8), (-25, 26, 11), (1, 10, 4), (-5, -2, -2))
    lens = m.pose(Pose(*bill.point(70, -61), 0.93, 134), (-108, -74, -25), (-42, 15, -14), (-12, 25, 14))
    grips = Grip(bill, -141, -61, 0.63, -15), Grip(lens, 0, 113, 0.61, -134)
    sleeves("bean", grips, ((70, 481), (139, 497)), ((78, 533), (191, 501)))
    p.statement(bill, under_lens=True)
    p.lens(lens)
    hands("bean", *grips)
    p.finished_bowl(Pose(85, 635, 0.56, 3))
    m.accents((267, 304, 0.63), (450, 346, 0.6), (433, 608, 0.72), ticks=((408, 519, -17, 0.68),))


def pick_tags(m=Motion(CUTS[11].key)):
    with layer("background"):
        k.bg("#ffcfaa")
        shape([-5, 478, 544, 399, 556, 973, -11, 968], "#f1af62", 4, k=0.04)
        for y in (519, 582, 687, 840):
            ln(-15, y, 566, y - 66, w=2.6, col="#c27847")
    bean = m.pose(Pose(158, 274, 0.617, 14), (19, -6, -20), (19, 21, -12), (-7, 6, -4))
    torso("bean", Pose(141, 287, 0.63, -5))
    face(
        "bean",
        bean,
        "pout" if m.i >= 412 else "peek",
        10 + m.value(-18, 2, -10),
        1,
        drop_size=m.ease(411, 422),
        opening=1 - 0.88 * m.pulse(409, 412),
        mouth=1 + 0.15 * m.pulse(423, 430),
    )
    sheet = m.pose(Pose(226, 594, 1, -7), (6, 25, 4), (1, 8, 1), (3, 0, 0))
    play = Pose(156, 467, 1.28, -8)
    music = m.pose(Pose(323, 431, 1.48, 3), (12, -81, 25, -0.23), (-16, 1, -12), (-2, 1, 2))
    grips = Grip(music, 55, 55 - 39 * (1 - m.ease(402, 413)), 0.89, 18), Grip(sheet, -168, -95, 0.84, -22)
    p.paper_plane(sheet)
    sleeves("bean", grips, ((209, 376), (71, 363)), ((417, 346), (43, 438)))
    p.tent(play, False)
    p.tent(music, True)
    hands("bean", *grips)
    m.accents(
        (325, 235, 0.85),
        (435, 299, 0.58),
        (44, 621, 0.72),
        ticks=((430, 548, 49, 0.83), (337, 539, 150, 0.43)),
    )


def friends(m=Motion(CUTS[12].key)):
    with layer("background"):
        k.bg("#fff4c9")
        for x, y, r, c in (
            (34, 167, 6, CORAL),
            (153, 231, 7, GOLD),
            (325, 246, 5, MINT),
            (489, 165, 9, GOLD),
            (472, 439, 6, RED),
            (25, 295, 6, GOLD),
            (459, 308, 4, MINT),
            (66, 82, 6, RED),
        ):
            dot(x, y, r, c)
    roll = m.pose(Pose(94, 375, 0.35, 8), (-4, -11, -12), (7, 15, 11), (-4, 7, 6))
    cat = m.pose(Pose(375, 376, 0.342, -6), (3, 17, 14), (-5, -12, -8), (3, 6, 4))
    bean = m.pose(Pose(230, 335, 0.476, 2), (14, 21, 9), (-6, 9, -11), (5, -5, 6))
    tail(m.pose(Pose(414, 489, 0.78, 6), (-5, 1, -18), (1, -3, 12), (-3, 0, -10)))
    torso("cat", Pose(373, 380, 0.45, -4))
    face("cat", cat, "nod" if m.i >= 447 else "stars", mouth=1 + 0.17 * m.pulse(448, 454))
    torso("roll", roll)
    face("roll", roll, "smile" if m.i >= 443 else "watch", 9)
    torso("bean", Pose(230, 343, 0.56))
    face("bean", bean, "joy" if m.i >= 452 else "stars", mouth=1 - 0.56 * (1 - m.ease(444, 454)))
    desk = Pose(226, 487)
    with layer("counter"):
        shape([-10, 489, 202, 486, 553, 489, 555, 978, -8, 972], "#f6be7e", 5.1, k=0.05)
        boards(489, 235)
    bill = m.pose(Pose(229, 637, 0.735, 1), (21, 29, -9), (-6, -10, 4), (-1, 1, -1))
    play = m.pose(Pose(151, 506, 0.81, -8), (-33, 42, -18), (13, -10, 15), (5, 5, 3))
    music = m.pose(Pose(307, 505, 0.82, 8), (36, 42, 18), (-16, -8, -16), (-4, 6, -3))
    grips = Grip(play, -1, -67, 0.51, -15), Grip(music, -5, -65, 0.51, 17)
    roll_grips = Grip(desk, -175, -4, 0.41, -12), Grip(desk, -132, -3, 0.4, 9)
    cat_grips = Grip(desk, 146, -4, 0.41, -13), Grip(desk, 192, -4, 0.42, 10)
    sleeves("roll", roll_grips, ((49, 422), (128, 432)), ((34, 464), (125, 443)))
    hands("roll", *roll_grips)
    sleeves("cat", cat_grips, ((337, 428), (408, 431)), ((340, 447), (435, 463)))
    hands("cat", *cat_grips)
    sleeves("bean", grips, ((178, 411), (283, 414)), ((166, 433), (295, 430)))
    p.statement(bill)
    p.tent(play, False)
    p.tent(music, True)
    hands("bean", *grips)
    p.mala(Pose(81, 618, 0.5, -2))
    p.resting_lens(Pose(377, 610, 0.69, 43))
    m.accents(
        (40, 253, 0.76),
        (192, 243, 0.75),
        (448, 225, 0.8),
        (461, 530, 0.61),
        (38, 689, 0.61),
        hearts=((105, 267, 1, -22), (343, 266, 1.25, 15), (481, 363, 0.83, 18)),
        ticks=((138, 308, 223, 0.46), (307, 322, -13, 0.56)),
        stars=((414, 301, 0.61), (69, 213, 0.57)),
    )


DRAW = (
    inspect_bill,
    second_circle,
    cart_surprise,
    pull_cart,
    fan_cards,
    sort_items,
    lift_cart,
    raise_rent,
    first_rate,
    new_rate,
    borrow_lens,
    pick_tags,
    friends,
)

# 각 원제에서 윗줄과 아랫줄의 빨간 부분만 고른다.
TYPE = (
    ("마라탕 옆에", "챗GPT"),
    ("", "내 명세서"),
    ("5년 만에", "바뀐"),
    ("", "바구니를"),
    ("뭘 새로", "담았지"),
    ("들어오고,", "빠지고"),
    ("매달", "빠져나가는"),
    ("", "전월세"),
    ("같은", "11월"),
    ("한 칸", "올랐네"),
    ("바뀐 건", "뭘까"),
    ("", "이번 달"),
    ("이번 달 제일", "아까운"),
)


def frame(i):
    """4A는 키 포즈만 지원한다. 전체 타임라인이나 중간 모션은 만들지 않는다."""
    j = [c.key for c in CUTS].index(i)
    reset()
    DRAW[j]()
    heading(CUTS[j].title, *TYPE[j], compact=j in (4, 5, 6, 9))
    with layer("caption"):
        k.caption(caption(i), x=305 if j == 2 else 234, y=761, max_width=384)
    source()
    register("paper_grain", grain())
    return composite(images.values())


def animate(i):
    """4B도 4A와 동일한 RGBA 순서와 자막 위치를 사용한다."""
    m = Motion(i)
    if i == m.k:
        return frame(i)
    j = m.j
    reset()
    DRAW[j](m)
    heading(CUTS[j].title, *TYPE[j], compact=j in (4, 5, 6, 9))
    with layer("caption"):
        k.caption(caption(i), x=305 if j == 2 else 234, y=761, max_width=384)
    source()
    register("paper_grain", grain())
    return composite(images.values())


SHEET = "038_storyboard_4x4.png"
SHEET_SIZE = (1512, 2728)
THUMB = (360, 640)


def groups(names):
    """폴더만 묶고 합성 순서는 바꾸지 않는다. 구성원은 항상 개별 RGBA다."""
    families = {
        "bowl": ("malatang", "mala_top", "steam", "spoon"),
        "wheels": ("axle", "wheel_left", "wheel_right"),
        "effects": ("dust", "speed", "accents", "confetti"),
        "lower_text": ("caption", "source"),
        "statement": ("card_statement", "mala_ring", "subscription_ring"),
        "basket": ("basket_back", "basket_handle", "basket_front", "basket_sign"),
        "bills": ("delivery_app", "rent_notice", "subscription_slip"),
        "rates": ("rate_before", "rate_after", "rate_arrow"),
        "added": ("meal_kit", "ev_charge", "chat_subscription"),
        "removed": ("bracken", "butane"),
        "background": ("background", "pendant"),
    }
    for who in ("roll", "bean", "cat"):
        if who + "_head" in names:
            families[who] = tuple(
                who + "_" + n for n in ("tail", "legs", "torso", "head", "eyes", "mouth", "sweat")
            )
            for pair in ("hand", "sleeve"):
                families[f"{who}_{pair}s"] = tuple(f"{who}_{pair}_{side}" for side in "LR")
    if "resting_lens" in names:
        families["statement"] += ("music_tag", "play_tag")
        for who in ("cat", "roll"):
            families[f"{who}_arms"] = families.pop(f"{who}_sleeves") + families.pop(f"{who}_hands")
    lookup = {member: key for key, members in families.items() for member in members}
    folders = {}
    previous = None
    for name in names:
        family = lookup.get(name, name)
        if family != previous:
            # 바구니 뒷벽과 앞벽 사이에 소품이 있을 때는 같은 폴더로 옮기지 않는다.
            folder = family if family not in folders else name
            folders[folder] = []
        folders[folder].append(name)
        previous = family
    return folders


def row_for(j, names):
    c = CUTS[j]
    row = {
        "cut": j + 1,
        "cue": c.cue,
        "start": round(c.start / FPS, 6),
        "end": round(START[j + 1] / FPS, 6),
        "start_frame": c.start,
        "end_exclusive": START[j + 1],
        "contact": c.contact,
        "key": c.key,
        "angle": c.angle,
        "title": c.title,
        "prepare": c.prepare,
        "action": c.action,
        "result": c.result,
        "foley": c.foley,
        "caption": caption(c.key),
        "draw": DRAW[j].__name__,
        "layers": list(names),
        "layer_groups": groups(names),
    }
    if j + 1 in KEYS:
        role = KEYS[j + 1]
        row["still"] = f"{still_review.ROLES.index(role) + 1:02}_{role}.png"
    if j + 1 == 6:
        row["on_screen"] = list(ITEMS)
    if j + 1 == 13:
        row["on_screen"] = [QUESTION]
    return row


def document(rows):
    return {
        "story": STORY.name,
        "story_sha256": still_review.digest(STORY),
        "voice": PLAN["voice"]["file"],
        "voice_sha256": still_review.digest(WAV),
        "seconds": PLAN["seconds"],
        "speed": 1,
        "mode": "B",
        "size": list(SIZE),
        "fps": FPS,
        "layers": "뒤에서 앞으로 합성하는 독립 RGBA. layer_groups는 편집 폴더이며 픽셀 병합 없음.",
        "cuts": rows,
    }


def position(j):
    return 12 + 376 * (j % 4), 12 + 678 * (j // 4)


def label(j):
    # 공통 글리프 검사를 거쳐 장면표의 아래 행도 같은 폰트로 표시한다.
    def draw(_):
        k.bg(P)
        ln(7, 41, 533, 41, col="#d9a372", w=1.5)
        tag(
            f"{j + 1:02}   {CUTS[j].title}   {START[j] / FPS:.2f}–{START[j + 1] / FPS:.2f}초",
            270,
            19,
            24,
            I,
            516,
        )

    return k.frame(0, draw, scale=1).crop((0, 0, 540, 44)).resize((360, 30), Image.Resampling.LANCZOS)


def layer_files(row):
    n = 0
    for index, (group, members) in enumerate(row["layer_groups"].items(), 1):
        for member in members:
            n += 1
            path = f"{row['cut']:02}_{row['draw']}/{index:02}_{group}/{n:02}_{member}.png"
            yield member, path


def write(path, data):
    with path.open("x", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")


def board(dest, export=False):
    from audio_038 import voice_pcm

    check_timing()
    stills = dest / "stills_4a"
    for path in (stills, dest / SHEET, dest / "scenes_4a.json", dest / "layers"):
        if path.exists():
            raise FileExistsError(f"기존 검수본 보존. 새 출력 폴더를 지정하세요. {path}")
    stills.mkdir(parents=True)
    sheet = Image.new("RGB", SHEET_SIZE, P)
    rows, records = [], {}
    for j, c in enumerate(CUTS):
        pic = frame(c.key)
        row = row_for(j, parts)
        rows.append(row)
        if export:
            for name, relative in layer_files(row):
                path = dest / "layers" / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                images[name].save(path, compress_level=2)
        x, y = position(j)
        sheet.paste(pic.resize(THUMB, Image.Resampling.LANCZOS), (x, y))
        sheet.paste(label(j), (x, y + 642))
        if j + 1 in KEYS:
            path = stills / row["still"]
            pic.save(path)
            records[KEYS[j + 1]] = {
                "file": path.name,
                "sha256": still_review.digest(path),
                "frame": c.key,
            }
    sheet.save(dest / SHEET)
    write(dest / "scenes_4a.json", document(rows))
    write(
        stills / "still_review_v1.json",
        {
            "mode": "B",
            "reviewer": "",
            "approved": False,
            "story_sha256": still_review.digest(STORY),
            "voice_pcm_sha256": hashlib.sha256(voice_pcm().tobytes()).hexdigest(),
            "stills": records,
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="038 4A 키 포즈만 새 폴더에 출력")
    parser.add_argument("dest", type=Path, nargs="?", default=HERE)
    parser.add_argument("--layers", action="store_true", help="모든 하위 레이어를 투명 PNG로도 저장")
    args = parser.parse_args()
    board(args.dest, args.layers)
