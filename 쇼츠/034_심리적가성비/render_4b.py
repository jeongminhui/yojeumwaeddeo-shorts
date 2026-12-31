"""034 승인 원화의 관절과 소품을 15fps로 연기하고 공통 4B 엔진으로 출력한다."""

from functools import lru_cache
import json
from math import sin, pi
from pathlib import Path
import subprocess
import sys

import skia as sk
from layers_4a import HERE, STORY, FONTS, voice_pcm, ink as k, sound, write
import art_4a as art
import build
import gate
import story_v1
from verify_4a import verify, read

ROWS = read(HERE / "scenes_4a.json")["cuts"]
REVIEW = HERE / "stills_4a/still_review_v1.json"
N = round(ROWS[-1]["end"] * 15)
# 원화 번호. 각 컷의 대표 자막은 승인 PNG, 녹음의 앞뒤 어절은 공통 자막기로 그린다.
START = [round(row["start"] * 15) for row in ROWS] + [N]
RANGE = {
    2: (30, 48),
    5: (110, 135),
    6: (154, 178),
    7: (186, 206),
    8: (215, 235),
    10: (333, 353),
    11: (382, 408),
    13: (459, 475),
    14: (525, 558),
    16: (627, 658),
}
EXTRA = [
    (15, 30, "점심 *500원엔*"),
    (104, 110, "점심엔"),
    (135, 154, "저녁엔 *예약 전쟁* 뚫고"),
    (179, 186, "내 커피는"),
    (206, 215, "강아지한텐"),
    (235, 246, "사주는 사람들"),
    (249, 267, "주변에 꼭 있죠"),
    (312, 333, "실제로 *열에 여덟은*"),
    (353, 367, "*절반 가까이는*"),
    (367, 382, "비싼 브랜드를"),
    (440, 459, "내 기분을 지켜주는"),
    (475, 506, "나머지를 *독하게 깎는* 거예요"),
    (513, 525, "요즘 지갑은"),
    (603, 627, "오늘 점심 아껴서 지키고 싶은"),
]
ART_CAPS = [(*RANGE.get(i, (START[i - 1], START[i])), r["caption"]) for i, r in enumerate(ROWS, 1)]
BEATS = [
    (0, 8, 17, "식탁 정면", "동전을 치켜들고 돋보기로 들여다본다"),
    (68, 84, 98, "결제대", "카드를 단말기에 내리긋고 튕겨 올린다"),
    (104, 118, 133, "도시락 앞", "포크로 한입 먹고 두 볼을 오므린다"),
    (206, 218, 240, "봉투 밀착", "덥석이 가격표가 붙은 간식을 받아 안는다"),
    (312, 323, 337, "영수증 정면", "조사 용지를 펴고 여덟 응답을 짚는다"),
    (410, 484, 505, "가위 옆면", "종이를 자르자 동전이 상자 쪽으로 떨어진다"),
    (513, 527, 553, "선물 정면", "왜콩이 상자를 당겨 품에 안는다"),
    (564, 631, 657, "둘과 강아지", "간식을 내밀고 강아지가 받아 먹는다"),
]
CONTACTS = [
    (8, "동전"),
    (33, "동전 떨림"),
    (54, "카드 꺼내기"),
    (84, "카드 긁기"),
    (118, "밥 한입"),
    (143, "접시"),
    (186, "얼음 컵"),
    (218, "봉투 바스락"),
    (293, "동전 착지"),
    (323, "조사 용지"),
    (361, "다음 장"),
    (424, "가위 벌리기"),
    (484, "싹둑"),
    (494, "첫 동전"),
    (498, "두 번째 동전"),
    (502, "마지막 동전"),
    (527, "상자 끌어안기"),
    (578, "식탁에 동전 놓기"),
    (631, "간식 한입"),
    (653, "도감 도장"),
]


def score(m):
    # 동전 세 번을 튕기는 리듬. 설명에서는 저음만 남기고 가위가 오기 전 한 박자 쉰다.
    for bar, root in enumerate(
        [50, 47, 43, 45, 50, 47, 43, 45, 47, 45, 43, 45, 50, 47, 43, 45, 50, 43, 45, 50]
    ):
        t = bar * 2.16
        quiet = 8 <= bar < 13
        if bar == 12:
            continue
        g = 0.041 if quiet else 0.060
        m.pluck(t, root, 0.66, g, -0.11, 1)
        m.pluck(t + 1.08, root + 7, 0.48, g * 0.76, 0.16, 1)
        if not quiet:
            for j, note in enumerate([root + 12, root + 19, root + (16 if root != 47 else 15)]):
                a = t + [0.27, 0.81, 1.62][j]
                m.pluck(a, note, 0.37, 0.035, (-1) ** j * 0.3, 2)
                if bar >= 13 and j == 1:
                    m.bell(a, note + 12, 0.55, 0.018, 0.3)
            m.brush(t + 0.54, 0.021)
            m.brush(t + 1.62, 0.015)
        else:
            m.tick(t + 0.54, 480, 0.010, 0.21, -0.21)
    m.pluck(43.51, 62, 0.5, 0.054, -0.12, 1)
    m.bell(43.63, 78, 0.38, 0.025, 0.15)


def foley(f):
    for i, _ in CONTACTS:
        t = i / 15
        if i in (8, 33, 293, 494, 498, 502, 578):
            f.clink(t, 0.74 if i != 33 else 0.45)
            if i == 33:
                f.clink(t + 0.12, 0.36)
        elif i == 54:
            f.sw(t, 0.12, 0.074)
        elif i == 84:
            f.sw(t - 0.12, 0.17, 0.054, 840, 5600)
            f.tick(t, 1750, 0.09, 0.19)
            f.tick(t + 0.10, 2240, 0.05, 0.16)
        elif i in (118, 631):
            f.crunch(t, 0.48 if i == 118 else 0.65)
        elif i == 143:
            f.clink(t, 0.91)
            f.thud(t, 0.119)
        elif i == 186:
            f.clink(t, 0.53)
            f.clink(t + 0.075, 0.4)
        elif i in (218, 323, 361):
            f.crisp(t, 0.056, 0.14)
            f.sw(t - 0.053, 0.18, 0.043, 600, 6700)
        elif i in (424, 484):
            f.tick(t, 2380, 0.036, 0.12)
            f.crisp(t, 0.06, 0.094)
            if i == 484:
                f.slide(t, 810, 240, 0.087, 0.078)
        elif i == 527:
            f.lidpop(t, 0.6)
            f.thud(t, 0.102)
        elif i == 653:
            f.thud(t, 0.215)
            f.ping(t + 0.02, 0.72)
    f.squeak(2.15, 530, 0.023, 0.155)
    f.bell(10.14, 86, 0.43, 0.046, 0.12)
    f.squeak(19.41, 428, 0.020, 0.13)
    for i in range(8):
        f.tick((323 + i * 2) / 15, 660 + 85 * i, 0.024, 0.11)
    f.sw(27.39, 0.19, 0.042)
    f.sw(34.57, 0.25, 0.042, 150, 2800)


@lru_cache(None)
def png(file):
    return sk.Image.MakeFromEncoded(sk.Data.MakeFromFileName(str(HERE / "layers" / file))).makeRasterImage()


def sprite(img, x, y, dx=0, dy=0, angle=0, s=1, sy=None, pivot=None):
    # 캔버스의 단위는 540×960, 저장된 레이어 좌표와 픽셀은 2배 해상도.
    cx, cy = pivot or (x + img.width() / 4, y + img.height() / 4)
    with k.at(cx + dx, cy + dy, s, angle, sy):
        with k.at(x - cx, y - cy, 0.5):
            k.c.drawImage(img, 0, 0, sk.SamplingOptions(sk.FilterMode.kLinear))


def ease(i, a, b):
    return k.ease((i - a) / (b - a))


def key(i, *poses):
    for (a, u), (b, v) in zip(poses, poses[1:]):
        if i <= b:
            return u + (v - u) * ease(i, a, b)
    return poses[-1][1]


def pop(i, a, d=6):
    return key(i, (a, 0), (a + d, 1.12), (a + d + 3, 1))


def pulse(i, a, d=6):
    return key(i, (a, 0), (a + d / 2, 1), (a + d, 0))


def cover(dest):
    k.load_fonts(FONTS)

    def poster(_):
        k.bg("#ffcb4c")
        art.rays(253, 557, "#ffe589")
        # 전용 구도. 말린 영수증과 돋보기는 뒤에, 떨리는 동전과 손은 앞으로 당긴다.
        with k.at(254, 580, 1.41, -6):
            for item in ROWS[1]["layers"]:
                name = item["id"]
                if name in (
                    "ttakji_roll",
                    "ttakji_eyes",
                    "ttakji_mouth",
                    "ttakji_arm_R",
                    "loupe",
                    "magnified_eye",
                    "ttakji_grip_R",
                    "sweat",
                ):
                    x, y = item["xy"]
                    sprite(png(item["file"]), x / 2 - 254, y / 2 - 369)
        k.ln(108, 664, 58, 728, 84, 777, w=10)
        with k.at(145, 704, 1.84, -18):
            art.coin()
        k.hand(80, 781, -38, 1.27)
        for x, y in [(44, 590), (63, 583), (222, 795), (243, 802)]:
            k.ln(x, y, x - 9, y + 11, x + 1, y + 20, x - 8, y + 32, w=4)
        k.lines(434, 427, -6, 1.07)
        k.shine(427, 797, 1.18, 10, k.W)
        k.shine(380, 833, 0.62, -14)
        with k.at(261, 210, 1, -6):
            k.txt("500원엔", 0, -26, 104, k.INK, font=1, border=13, bcl=k.W, mw=461)
            k.txt("덜덜!", 4, 71, 111, "#ce381d", font=1, border=14, bcl=k.W, mw=381)
            for side in (-1, 1):
                with k.at(172 * side, 65, side, 0, 1):
                    k.ln(0, -16, 27, -39, w=8)
                    k.ln(5, 8, 43, 5, w=7)
        sprite(png(ROWS[0]["layers"][-1]["file"]), 0, 0)

    k.frame(0, poster).save(dest / "cover.png")


def pose(n, i, name):
    """키포즈 사이에서 손·물체는 같은 축으로 이동한다. 수치가 보이는 동안 가격표는 고정한다."""
    t = i - START[n - 1]
    pos = lambda *args: key(i, *args)
    if name == "caption":
        a, b = ART_CAPS[n - 1][:2]
        return {} if a <= i < b else None
    if name in ("desk", "cafe", "paper", "light", "ruled", "grain", "heading"):
        return {}
    if n <= 4:
        if name in ("ttakji_grip_L", "coin500", "ttakji_arm_L"):
            raise_hand = pos((0, 30), (8, -19), (14, 6), (20, 0))
            shake = sin((i - 18) * 2.15) * 6 * pulse(i, 17, 30)
            lower = pos((48, 0), (61, 26), (84, 5), (96, 28))
            return dict(
                dx=shake + raise_hand * 0.35,
                dy=raise_hand + lower - shake * 0.47,
                angle=shake * 0.64,
                pivot=(119, 461),
            )
        if name in ("magnified_eye", "loupe", "ttakji_grip_R", "ttakji_arm_R") and n <= 2:
            # 확대된 눈과 돋보기를 한 축으로 묶는다.
            x = pos((0, 13), (8, -10), (17, 1), (28, -6), (42, 4), (47, 0))
            return dict(dx=x, dy=-x * 0.49, angle=x * 0.24, pivot=(322, 339))
        if name == "sweat":
            return dict(s=pop(i, 20), dy=14 * ease(i, 28, 46))
        if name == "tremble":
            return dict(s=pop(i, 22, 4), dx=3 * sin(i * 2))
        if name in ("ttakji_roll", "ttakji_mouth", "ttakji_eyes"):
            lean = pos(
                (0, -4),
                (8, 4),
                (17, -2),
                (30, 1),
                (45, 0),
                (57, -4),
                (68, 0),
                (81, -4),
                (85, 3),
                (92, -3),
                (97, 3),
                (103, 0),
            )
            return dict(angle=lean, pivot=(258, 450), dy=5 * pulse(i, 94, 8))
        if name in ("card100k", "ttakji_grip_R", "ttakji_arm_R"):
            if n == 3:
                u = pos((48, 1), (54, -0.16), (60, 0.04), (67, 0))
                return dict(dx=20 * u, dy=48 * u, angle=18 * u, pivot=(425, 448))
            u = pos((68, -1), (77, -1.27), (84, 0), (87, 0.12), (93, 0.55), (98, 0.7), (103, 0.64))
            return dict(dx=56 * u, dy=-abs(u) * 55, angle=u * 8, pivot=(366, 470))
        if name == "swipe":
            return dict(s=pop(i, 54 if n == 3 else 80, 4)) if i < 90 else None
    if n in (5, 6):
        if name in ("dinner", "lunchbox"):
            z = pos((104, 16), (112, 0), (135, 0)) if n == 5 else pos((135, 24), (143, -6), (148, 0))
            return dict(dy=z, dx=0.4 * z)
        if name.startswith(("deopseok_paw", "deopseok_sleeve")) or name in ("fork", "knife"):
            side = -1 if name in ("fork", "deopseok_paw_-1", "deopseok_sleeve_-1") else 1
            reach = (
                pos((104, 0), (110, -0.12), (118, 1), (122, 0.92), (132, 0))
                if side < 0
                else -0.16 * pulse(i, 110, 20)
            )
            if n == 6:
                reach = 0.24 * pulse(i, 147 + side * 2, 16) + 0.19 * pulse(i, 167, 11)
            return dict(dx=115 * reach, dy=35 * reach, angle=32 * reach, pivot=(255 + 163 * side, 496))
        if name == "appetite":
            return dict(s=pop(i, 119 if n == 5 else 148))
        if name == "deopseok_tail":
            return dict(angle=-13 * pulse(i, 148, 21), pivot=(385, 541))
    if n in (7, 8):
        if name in ("coffee", "coffee_price") and n == 7:
            return dict(dy=pos((179, -49), (186, 0), (188, -3), (191, 0)))
        if name == "pup_attention":
            return dict(s=pop(i, 196, 4))
        if n == 7 and name in ("deopseok_arm_L", "deopseok_paw_L"):
            return dict(dy=pos((179, -49), (186, 0), (193, 0), (205, -29)), dx=16 * ease(i, 193, 205))
        if (
            name
            in (
                "snacks",
                "snack_price",
                "deopseok_paw_L",
                "deopseok_paw_R",
                "deopseok_arm_L",
                "deopseok_arm_R",
            )
            and n == 8
        ):
            j = pos((206, 1), (212, 0.82), (218, -0.09), (223, 0))
            return dict(dx=38 * j, dy=22 * j, angle=6 * j, pivot=(286, 561))
        if name == "delight":
            return dict(s=pop(i, 223), angle=5 * pulse(i, 258, 13))
        if name.startswith("puppy"):
            rise = pos(
                (179, 46),
                (193, 40),
                (202, 0),
                (216, -10),
                (226, 4),
                (242, -8),
                (252, 5),
                (266, -14),
                (274, 0),
            )
            return dict(dy=rise, angle=rise * 0.3, pivot=(428, 516))
    if n == 9:
        if name == "question":
            return dict(s=pop(i, 284), angle=-12 * pulse(i, 300, 10))
        if name == "coin500":
            return dict(
                dy=pos((275, -89), (293, 0), (297, -20), (300, 0), (304, -5), (306, 0)),
                angle=pos((275, -135), (293, -6), (299, 13), (307, 0)),
            )
        if name in ("waekong_arm_R", "waekong_hand_R"):
            u = pos((275, 1), (283, 0.2), (289, 0), (304, -0.16), (311, 0))
            return dict(dx=31 * u, dy=52 * u)
    if n in (10, 11):
        if name.startswith("waekong_grip"):
            left = name.endswith("-1")
            u = (
                pulse(i, 331 if left else 340, 10)
                if n == 10
                else pulse(i, 368 if left else 381, 20) + pulse(i, 394 if left else 401, 14)
            )
            return dict(dx=(-6 if left else 6) * u, dy=-90 * u)
        if name in ("survey_slip", "survey_response"):
            u = pos((312, 1), (323, -0.06), (327, 0)) if n == 10 else pos((353, -1), (361, 0.06), (365, 0))
            return dict(dy=32 * u if n == 10 else 18 * u, angle=-5 * u, pivot=(250, 429))
    if n in (12, 13):
        if name in ("receipt", "waekong_hand_R", "waekong_arm_R"):
            u = pos(
                (410, 0.28),
                (424, -0.25),
                (439, 0),
                (446, -0.16),
                (458, 0.12),
                (476, -0.13),
                (484, 0.45),
                (489, -0.25),
                (511, 0.4),
            )
            return dict(dx=17 * u, dy=-22 * u, angle=7 * u, pivot=(360, 410))
        if name in ("scissors_back", "scissors_front", "waekong_arm_L", "waekong_hand_L"):
            u = pos(
                (410, -0.55),
                (424, 0.5),
                (435, 0),
                (440, -0.52),
                (454, -0.18),
                (469, -0.76),
                (484, 0.26),
                (493, -0.26),
                (512, -0.62),
            )
            pivot = (176, 499) if n == 12 else (216, 475)
            close = 16 * pulse(i, 477, 14) if n == 13 else -12 * pulse(i, 418, 12)
            angle = close if name == "scissors_back" else -close if name == "scissors_front" else 0
            return dict(dx=45 * u, dy=-22 * u, angle=angle - 5 * u, pivot=pivot)
        if name == "snips" and n == 13:
            return {} if i >= 484 else None
        if name.startswith("gold_"):
            j = int(name[-1])
            end = 494 + 4 * j
            if i < 484 + j * 2:
                return None
            p = ease(i, 484 + 2 * j, end)
            return dict(
                dx=(1 - p) * (-j * 51) + (59 - 46 * j) * p,
                dy=(1 - p) * (-24 * j) + p * (62 - 19 * j) - 36 * sin(pi * p) - 13 * pulse(i, end, 6),
                angle=195 * p,
                s=0.4 + 0.6 * p,
            )
        if name == "glints":
            return dict(s=pop(i, 489), angle=4 * pulse(i, 501, 11))
        if name == "gift":
            return dict(dy=4 * sum(pulse(i, a, 5) for a in (494, 498, 502)))
    if n == 14:
        if name.startswith("waekong_hand") or name == "gift":
            u = pos((513, 0.28), (522, 0.18), (527, -0.17), (533, 0.16), (543, 0), (551, -0.2), (561, 0))
            return dict(dy=72 * u, angle=9 * u, pivot=(250, 566))
        if name == "glints":
            return dict(s=pop(i, 526), angle=-6 * pulse(i, 540, 17))
    if n >= 15:
        if name == "coin500":
            return dict(dx=pos((564, 45), (578, 0), (584, 5), (594, 0)), angle=-180 * (1 - ease(i, 564, 581)))
        if name == "attention":
            return dict(s=pop(i, 576, 4))
        if name in ("biscuit", "deopseok_paw_L", "deopseok_arm_L"):
            u = (
                pos((564, -0.38), (582, -0.12), (597, 0))
                if n == 15
                else pos(
                    (603, 1), (616, 0.85), (625, 0.32), (631, 0), (635, 0.1), (640, 0), (644, 0.05), (649, 0)
                )
            )
            if name == "biscuit" and i >= 632:
                size = 1 - ease(i, 632, 644)
                return dict(s=size, pivot=(432, 528))
            return dict(
                dx=-31 * u - 37 * ease(i, 638, 651),
                dy=-22 * u + 9 * ease(i, 638, 651),
                angle=u * 12,
                pivot=(350, 509),
            )
        if name.startswith("puppy"):
            return dict(
                dy=12 * pulse(i, 568, 16)
                - 9 * pulse(i, 586, 16)
                + 9 * pulse(i, 622, 13)
                - 8 * pulse(i, 639, 9),
                angle=10 * pulse(i, 613, 18) - 7 * pulse(i, 637, 11),
                pivot=(427, 510),
            )
        if name == "stamp":
            return dict(s=key(i, (650, 0), (652, 1.08), (653, 0.93), (656, 1))) if i >= 651 else None
        if name == "love":
            return dict(s=pop(i, 630), dy=-20 * ease(i, 638, 657))
        if name == "deopseok_tail":
            return dict(angle=-11 * pulse(i, 615, 17), pivot=(450, 522))
    if name.endswith(("_head", "_eyes", "_mouth")):
        cat = name.startswith("deopseok")
        # 시선이 먼저 향하고 턱이 뒤따른다.
        lead = 3 if name.endswith("_eyes") else 0
        gestures = {
            5: [(104, -8), (111, -3), (118, 18), (124, -5), (130, 7), (134, 0)],
            6: [(135, 12), (145, 5), (152, -16), (161, 2), (169, -6), (178, 0)],
            7: [(179, 0), (190, 8), (202, -4)],
            8: [(206, 4), (218, 15), (225, -8), (235, 0), (249, 6), (259, 0), (267, -15), (274, 0)],
            9: [(275, 18), (286, 4), (296, 0), (303, 8), (311, 1)],
            12: [(410, 3), (417, -10), (430, 7), (439, 1)],
            13: [(440, 4), (451, -10), (462, 0), (473, -6), (484, 13), (491, -5), (504, 11), (512, 0)],
            14: [(513, 0), (527, 15), (536, 0), (546, 9), (556, -5), (563, 0)],
            15: [(564, 1), (578, 11), (588, -3), (597, 5), (602, 0)],
            16: [(603, 1), (616, -5), (631, 9), (640, -4), (653, 6), (661, 0)],
        }
        nod = key(i + lead, *gestures[n])
        pivot = (253, 355) if cat else (238, 417) if n == 9 else (248, 357) if n == 14 else (153, 357)
        if n >= 15:
            pivot = (368, 355) if cat else (145, 361)
        tilt = nod * (-0.34 if cat else 0.37)
        if n == 9:
            tilt = nod * 0.78
        p = dict(dy=nod, angle=tilt, pivot=pivot)
        if name.endswith("_eyes"):
            blink = max(pulse(i, b, 4) for b in (144, 194, 216, 251, 302, 417, 469, 549, 581, 610))
            if blink:
                p.update(sy=1 - 0.92 * blink)
            if n in (6, 8) and t < 11:
                return None
        return p
    return {}


def scene(t):
    from bisect import bisect_right

    i = round(t * 15)
    n = bisect_right(START, i)
    row = ROWS[n - 1]
    for part in row["layers"]:
        name = part["id"]
        x, y = (v / 2 for v in part["xy"])
        if name == "grain":
            # 제목 옆에 짧은 손선 두 획. 구간 시작에서 한 번만 그린다.
            w = min(414, k._layout(row["title"], 58, 0)[0])
            with k.at(260 + w * 0.5, 108, 0.5 + 0.5 * ease(i, START[n - 1], START[n - 1] + 4), -5):
                k.ln(0, 0, 7, -14, w=4, col=art.R)
                k.ln(7, 5, 21, -1, w=3, col=art.R)
            if n == 10:
                for j in range(8):
                    u = pop(i, 323 + 2 * j, 3)
                    if u:
                        with k.at(250, 429, 1, -2):
                            with k.at(-127 + j % 5 * 63, -69 + j // 5 * 55, u):
                                k.ln(-10, 3, -4, 10, 12, -9, w=4.5, col=art.R)
            elif n == 11:
                # 머리글, 조사 기준과 숫자는 그대로 두고 가방의 가격표를 당긴다.
                if i >= 366:
                    with k.at(
                        305, 355, pop(i, 366), key(i, (366, -49), (376, 24), (384, 9), (393, 41), (405, 12))
                    ):
                        k.ln(0, 0, 38, 10, 44, 36, w=3)
                        art.poly(art.Y, 25, 27, 45, 14, 84, 44, 59, 71, 23, 47, w=3)
                        k.dot(37, 34, 3)
                        k.shine(55, 43, 0.45, 3, k.W, 2)
                for j in range(2):
                    u = ease(i, 382 + 14 * j, 395 + 14 * j)
                    if u:
                        k.ln(86 + 163 * j, 518, 86 + 163 * j + 151 * u, 515 - 5 * j, w=4, col=art.R)
            elif n == 4 and 84 <= i < 95:
                k.lines(428, 522, 1, pulse(i, 84, 11), art.R)
        p = pose(n, i, name)
        if n == 3 and name == "ttakji_arm_R":
            u = key(i, (48, 1), (54, -0.16), (60, 0.04), (67, 0))
            k.ln(357, 473, 371 + 12 * u, 480 + 23 * u, w=5)
        if p is not None and p.get("s", 1) > 0:
            sprite(png(part["file"]), x, y, **p)
        if n in (6, 8) and name == "deopseok_eyes" and p is None:
            with k.at(256 if n == 6 else 253, 362 if n == 6 else 354, 1.12, 6):
                art.eyes("look")


def master(dest):
    # 공통 믹스의 스테레오 밸런스를 유지하고 AAC 직전 두 채널에 같은 게인 적용.
    video = dest / "film.mp4"
    final = dest / "034_psychological_value_ko-KR_v1.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-n",
            "-i",
            str(video),
            "-i",
            str(dest / "mix.wav"),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:v",
            "copy",
            "-af",
            "volume=-3.04dB",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-movflags",
            "+faststart",
            str(final),
        ],
        check=True,
    )
    take = read(dest / "take.json")
    take.update(
        video=gate.digest(final),
        master_gain_db=-3.04,
        captions=sorted(ART_CAPS + EXTRA),
        layers=gate.digest(HERE / "scenes_4a.json"),
    )
    write(dest / "take.json", take)
    write(
        dest / "meta.json",
        dict(
            style="handdrawn",
            file=final.name,
            title=take["story"]["title"],
            cover="cover.png",
            review="review.json",
            privacy="private",
        ),
    )
    return final


def render(dest):
    verify(HERE)
    if read(REVIEW)["approved"] is not True:
        raise ValueError("4A 승인 필요")
    for (_, end, _), (start, _, _) in zip(sorted(ART_CAPS + EXTRA), sorted(ART_CAPS + EXTRA)[1:]):
        assert end <= start
    build.render(
        dest,
        FONTS,
        N,
        scene,
        EXTRA,
        voice_pcm(),
        score,
        foley,
        None,
        CONTACTS,
        beats=BEATS,
        sample=False,
        story=STORY,
        still_review=REVIEW,
    )
    cover(dest)
    final = master(dest)
    print(final)
    files = gate.check(read(dest / "meta.json"), dest)
    write(dest / "review.json", gate.template(files))


if __name__ == "__main__":
    render(Path(sys.argv[1]).resolve())
