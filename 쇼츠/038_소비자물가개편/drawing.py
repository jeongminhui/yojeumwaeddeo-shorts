"""038 전용 고정 종이, 식탁과 세 친구. 좌표는 540×960, 출력은 두 배."""

from contextlib import contextmanager
from dataclasses import dataclass
from functools import lru_cache
from math import atan2, cos, degrees, hypot, radians, sin
from random import Random

import numpy as np
import skia
from PIL import Image
from timeline import ink as k

from tools.handdrawn_v3.ink import at, box, dot, ln, oval, shape, shine, txt

I, P, R = k.INK, k.PAPER, k.RED
W, C, Y, B, O = "#fffcf4", "#F4EAD5", "#E5B24C", "#4F6D8A", "#D97B48"
NAVY, TEAL, MINT, GOLD, RED = "#2d475c", "#387269", "#79c3af", "#ffda58", "#c6452c"
SIZE = (1080, 1920)
parts = []
images = {}


@dataclass(frozen=True)
class Pose:
    x: float
    y: float
    s: float = 1
    a: float = 0

    def point(self, u, v):
        """소품 내부의 손잡이/모서리 위치를 손과 소매도 그대로 사용한다."""
        t = radians(self.a)
        return (
            self.x + self.s * (u * cos(t) - v * sin(t)),
            self.y + self.s * (v * cos(t) + u * sin(t)),
        )

    def child(self, u, v, s=1, a=0):
        return Pose(*self.point(u, v), self.s * s, self.a + a)


def reset():
    parts.clear()
    images.clear()


def register(name, image):
    if name in images:
        raise ValueError(f"레이어 중복 {name}")
    images[name] = image
    parts.append(name)


@contextmanager
def layer(name, pose=Pose(0, 0)):
    # 어느 레이어도 이전 레이어의 픽셀을 읽지 않는다. 알파는 PNG와 같은 straight RGBA.
    surface = skia.Surface(*SIZE)
    k.c = surface.getCanvas()
    k.c.clear(skia.ColorTRANSPARENT)
    k.c.scale(2, 2)
    with at(pose.x, pose.y, pose.s, pose.a):
        yield
    pixels = surface.makeImageSnapshot().toarray(
        colorType=skia.ColorType.kRGBA_8888_ColorType, alphaType=skia.AlphaType.kUnpremul_AlphaType
    )
    register(name, Image.fromarray(pixels))


def composite(stack):
    result = Image.new("RGBA", SIZE)
    for page in stack:
        result.alpha_composite(page)
    return result.convert("RGB")


@lru_cache(maxsize=1)
def grain():
    # 미세한 잉크 입자와 조금 긴 섬유. 프레임 번호와 무관한 단일 원지.
    rng = np.random.default_rng(3802)
    h, w = SIZE[::-1]
    v = rng.normal(size=(h, w))
    v += 0.55 * np.roll(v, 1, axis=1) + 0.28 * np.roll(v, 1, axis=0)
    v += rng.normal(0, 0.6, (h // 4, w // 4)).repeat(4, 0).repeat(4, 1)
    data = np.empty((h, w, 4), dtype=np.uint8)
    data[:, :, :3] = np.where(v[:, :, None] > 0, [255, 250, 222], [104, 55, 30])
    data[:, :, 3] = (np.abs(v) * 5).clip(0, 24).astype(np.uint8)
    return Image.fromarray(data)


def tag(t, x, y, sz, color=I, width=400, angle=0):
    txt(t, x, y, sz, color, angle, font=1, mw=width)


def hatch(x, y, n, col, s=1):
    with at(x, y, s):
        for j in range(n):
            ln(j * 5, 2 - j % 3, j * 5 + 6, -8 + (j * 3) % 5, w=1.7, col=col, r=0.4)


def poly(cl, *xy, w=3.5, ink=I):
    shape(xy, cl, w, ink, k=0.13)


def dash(x, y, x2, col=B):
    for i in range(int((x2 - x) / 10)):
        ln(x + i * 10, y, x + i * 10 + 5, y, col=col, w=1.4, r=0.3)


def shadow(x, y, rx, ry=12):
    oval(x, y, rx, ry, "#cb8b5f", 0)
    hatch(x + rx * 0.55, y + ry, 4, "#b97850", 0.7)


def heading(t):
    with layer("heading", Pose(240, 112, 1, -3)):
        w = min(k._layout(t, 55, 0)[0], 394)
        ln(-w * 0.48, 21, -w * 0.2, 18, w * 0.46, 20, col="#FFD400", w=16, r=2)
        ln(-w * 0.33, 35, -5, 30, w * 0.32, 32, col=R, w=3)
        txt(t, 0, -4, 55, I, mw=w)
        ln(w * 0.48, -19, w * 0.49 + 1, -33, w=4, col=R)
        ln(w * 0.48 + 7, -15, w * 0.48 + 20, -24, w=4, col=R)


def source():
    with layer("source"):
        txt(
            "국가데이터처  2025년 기준 소비자물가지수 개편  2026.12.18",
            239,
            809,
            16,
            NAVY,
            font=1,
            mw=405,
            border=3.4,
            bcl=P,
        )


def glints(*points, ticks=()):
    with layer("accents"):
        for x, y, s in points:
            shine(x, y, s, 8, GOLD, 3.6)
        for x, y, angle, s in ticks:
            k.lines(x, y, angle, s, RED)


def kitchen():
    # 햇빛이 닿는 창, 컵과 화분. 첫 장면과 마지막 장면의 소실점은 같다.
    with layer("background"):
        k.bg(P)
        poly(C, -10, 185, 210, 198, 555, 177, 555, 480, -20, 480, w=0)
        for x in range(18, 560, 51):
            ln(x, 199, x, 464, w=1.5, col="#ecdcbb")
        box(145, 325, 342, 258, 13, "#e5bb89", 3.3, "#ba825c")
        box(143, 320, 319, 225, 9, "#b8dcd9", 3, W)
        for x, y, s in [(60, 267, 0.72), (229, 240, 0.68), (189, 325, 0.8)]:
            with at(x, y, s):
                shape(
                    [-74, 7, -56, -4, -28, -10, -2, -27, 23, -22, 38, -6, 72, 3, 49, 9, -48, 11], W, 0
                )
        for x, y, w in [(-4, 361, 49), (52, 332, 57), (125, 371, 70), (223, 351, 77)]:
            poly("#8fbdb9", x, y, x + w, y - 3, x + w, 434, x, 436, w=0)
            for j in range(2):
                for m in range(3):
                    box(x + 14 + 19 * j, y + 14 + 19 * m, 9, 11, 1, "#c5e0d4", 0)
        ln(91, 209, 91, 433, w=10, col=P)
        ln(-5, 308, 299, 308, w=9, col=P)
        ln(3, 427, 305, 426, col="#e7b87f", w=12)
        for x, y, c in [(369, 303, "#aecac0"), (421, 290, "#efb971")]:
            box(x, y, 42, (331 - y) * 2, 10, c, 2.4, "#b3865b")
            box(x, 2 * y - 329, 38, 10, 2, "#c98a60", 2, "#a67254")
            ln(x - 12, y - 5, x - 12, y + 9, col=P, w=3)
        ln(335, 334, 554, 335, col="#bb855e", w=12)
        ln(336, 331, 554, 331, col="#eab778", w=7)
        with at(493, 277):
            for j, a in enumerate((-59, -26, 8, 39, 63)):
                with at(0, 0, 1, a):
                    ln(0, 20, 2, -32 - j * 2, w=3, col="#6e9980")
                    oval(0, -39 - j * 2, 11, 25, ("#74a987", "#a3b977")[j % 2], 0, a=7)
                    ln(0, -15, 1, -42, w=1.5, col="#537c67")
            poly("#e79362", -32, 3, 33, 2, 22, 53, -22, 52, w=2.7, ink="#af6952")
            box(0, 6, 71, 15, 4, "#f6ae79", 2.2, "#af6952")


def burst(x=224, y=414):
    with layer("background"):
        k.bg(P)
        for i in range(18):
            with at(x, y, 1, i * 20):
                poly("#fbe3ad", -3, 0, -92, -890, 73, -890, 4, 0, w=0)
        for i in range(34):
            with at(x, y, 1, 9 + i * 31):
                dot(0, -(210 + 53 * (i % 4)), 1.7 + i % 3, "#e9b669")


def table(top=452, overhead=False):
    with layer("background" if overhead else "table"):
        if overhead:
            k.bg("#f5cf98")
        else:
            poly("#efbd83", -12, top + 1, 271, top - 2, 557, top + 2, 550, 970, -10, 970, ink="#995d3f")
        rand = Random(181)
        for y in range(158 if overhead else top + 2, 960, 106):
            ln(-15, y, 190, y + 3, 342, y, 560, y - 1, w=1.7, col="#d59561")
            ln(-15, y + 3, 250, y + 6, 550, y + 3, w=2, col="#ffdaa0")
            for _ in range(22):
                u, v = rand.randrange(-32, 540), rand.randrange(y + 8, y + 100)
                ln(
                    u,
                    v,
                    u + 16,
                    v - 2,
                    u + rand.randrange(23, 81),
                    v + 1,
                    col=rand.choice(["#dea36d", "#f8d79d"]),
                    w=1.2,
                )
        with at(235, 897, 1, -6):
            poly(B, -290, -33, 347, -35, 345, 250, -310, 250, w=2.5, ink=NAVY)
            for u in range(-300, 340, 36):
                ln(u, -32, u + 2, 209, col="#6e8ca1", w=9)
                ln(u + 11, -34, u + 12, 180, col="#94aeb9", w=1.3)
            for v in range(-6, 161, 36):
                ln(-310, v, 355, v, col="#7896a7", w=7)
            dash(-285, -24, 350, P)
        if overhead:
            with at(243, 425, 1, -4):
                poly("#fff2d5", -220, -248, 220, -253, 229, 258, -212, 260, w=2.4, ink="#bf8d5e")
                for i in range(-224, 260, 28):
                    ln(-212, i, 219, i, col="#e7dabc", w=1.2)
                ln(-175, -249, -168, 256, col="#efb995", w=2)


def cheeks(cat):
    for side in (-1, 1):
        with at(88 * side, 34, 1, -side * 12):
            oval(0, 0, 23, 12, "#fa9274" if cat else "#ffb299", 0)
            for j in (-9, 0, 9):
                ln(j - 2, 5, j + 2, -5, w=2.1, col="#e6654d")


def cat_head():
    shape(
        [
            -117,
            -47,
            -105,
            -117,
            -53,
            -86,
            50,
            -84,
            108,
            -119,
            121,
            -45,
            139,
            12,
            120,
            55,
            67,
            78,
            -15,
            83,
            -98,
            67,
            -136,
            28,
            -132,
            -12,
        ],
        "#ffc67b",
        5.3,
        k=0.61,
    )
    for side in (-1, 1):
        with at(0, 0, side, 0, 1):
            poly("#f39665", 64, -82, 103, -106, 115, -57, w=0)
            ln(58, -83, 82, -73, 95, -61, w=3.2)
            for j in range(2):
                ln(133, -10 + j * 20, 114, -5 + j * 18, w=7, col="#e68b32")
    for j in (-23, -1, 21):
        ln(j, -83, j + 6, -66 + abs(j) * 0.29, col="#e48b31", w=9)
    cheeks(True)


def bean_head():
    shape(
        [
            -113,
            -15,
            -94,
            -57,
            -54,
            -84,
            0,
            -90,
            59,
            -78,
            102,
            -45,
            113,
            -15,
            137,
            11,
            136,
            44,
            115,
            67,
            67,
            81,
            3,
            85,
            -65,
            82,
            -116,
            69,
            -140,
            38,
            -136,
            8,
        ],
        W,
        5.1,
        k=1,
        r=1.35,
    )
    ln(-18, -87, -40, -109, -59, -106, w=5)
    ln(-15, -87, -23, -120, -37, -129, w=5)
    ln(-12, -87, -5, -114, 14, -127, w=5)
    ln(-84, 70, -13, 79, 54, 76, 85, 69, w=5.5, col="#f5e7d3")
    cheeks(False)


def receipt_head():
    shape(
        [
            -92,
            -80,
            -101,
            -112,
            -83,
            -131,
            72,
            -138,
            99,
            -122,
            93,
            -69,
            86,
            -4,
            90,
            53,
            92,
            70,
            -77,
            70,
            -98,
            12,
            -105,
            -37,
        ],
        W,
        0,
        k=0.14,
    )
    ln(-77, 70, -98, 12, -105, -37, -92, -80, w=5)
    ln(93, -94, 86, -4, 90, 53, 92, 70, w=5)
    shape(
        [
            -94,
            -76,
            -110,
            -96,
            -105,
            -120,
            -85,
            -132,
            75,
            -140,
            95,
            -129,
            99,
            -103,
            81,
            -89,
            53,
            -89,
            -34,
            -84,
        ],
        "#fff3da",
        5,
        k=0.68,
    )
    shape([74, -139, 94, -129, 99, -104, 83, -89, 62, -95, 57, -115, 65, -132], "#f1d4aa", 0)
    ln(78, -139, 61, -129, 57, -105, 66, -91, 83, -90, 93, -104, 86, -119, 75, -116, 75, -106, w=4.3)
    ln(-94, -112, -62, -123, -15, -123, w=4, col=W)


def torso(who):
    if who == "roll":
        poly(
            W,
            -77,
            66,
            92,
            66,
            108,
            171,
            *[v for i in range(1, 14) for v in (108 - i * 16, 169 - (i % 2) * 9)],
            -80,
            122,
            w=0,
        )
        ln(
            -77,
            70,
            -78,
            124,
            -100,
            160,
            *[v for i in range(1, 14) for v in (-100 + i * 16, 160 + (i % 2) * 9)],
            92,
            70,
            k=0.21,
            w=5,
        )
        for y in (76, 91, 106):
            ln(-43, y, 10, y - 1, 49, y - 2, w=3.5)
        for j in range(9):
            ln(-34 + 9 * j, 122, -33 + 9 * j, 140, w=3 if j % 3 else 6)
        return
    if who == "cat":
        shape([69, 136, 130, 113, 143, 49, 172, 46, 181, 76, 151, 151, 77, 182], "#ffc67b", 5)
        for j in range(3):
            ln(138 - j * 4, 79 + j * 16, 173 - j * 5, 85 + j * 17, col="#e58a39", w=7)
    shape(
        [-96, 195, -89, 111, -54, 67, 52, 65, 89, 111, 93, 191, 2, 202],
        MINT if who == "cat" else "#ed6041",
        5,
        k=0.55,
    )
    if who == "bean":
        for y, w in [(108, 82), (139, 88), (170, 89)]:
            ln(-w, y, 0, y + 6, w, y - 1, col="#fff1d8", w=10)
    else:
        hatch(-64, 180, 6, TEAL)
    ln(-36, 78, 0, 96, 30, 78, w=3.5)


def actor(who, pose, mood="look", gaze=0):
    # 딱지는 얼굴과 몸이 한 장의 종이처럼 이어지고 왜콩·덥석은 고개만 기울인다.
    with layer(who + "_torso", pose if who == "roll" else Pose(pose.x, pose.y, pose.s)):
        torso(who)
    with layer(who + "_head", pose):
        {"roll": receipt_head, "bean": bean_head, "cat": cat_head}[who]()
    with layer(who + "_eyes", pose):
        for side in (-1, 1):
            x = (45 if who == "roll" else 52) * side
            if mood == "stars":
                oval(x, -4, 29, 31, I, 1)
                shine(x, -4, 0.88, 4, W, 0)
            elif mood in ("smile", "nod"):
                ln(x - 15, 2, x, -8 if mood == "smile" else 8, x + 14, 1, w=5.2)
            elif mood == "wow":
                oval(x, 0, 18, 22, W, 3.8)
                oval(x + gaze, 4, 7.5, 10, I, 0)
                ln(x - 14, -31, x, -36, x + 13, -33, w=3.7)
            else:
                oval(x + gaze, 4, 5.8, 8.2, I, 0)
                if who == "roll" or (mood == "hmm" and side == -1):
                    ln(x - 18, -9 - side * 6, x + 14, -10 + side * 4, w=4)
        if who == "roll" and mood == "wow":
            with at(-94, 15):
                shape([0, -21, 10, 6, 1, 15, -9, 7], "#92d3de", 3.2, k=0.65)
                ln(-4, 1, -3, 7, w=2.3, col=W)
        if mood == "hmm" and who != "roll":
            ln(25, -19, 43, -22, 58, -31, w=4.4)
    with layer(who + "_mouth", pose):
        if mood == "stars":
            shape([-21, 22, -6, 25, 0, 21, 17, 24, 12, 54, 1, 65, -12, 54], "#a83826", 3.6, k=0.54)
            oval(0, 49, 10, 9, "#f98a72", 0)
        elif mood in ("wow", "look"):
            oval(0, 39, 12, 9 if mood == "look" else 14, "#823426", 3.8, a=-9)
        elif mood in ("smile", "nod"):
            ln(-17, 31, -10, 39, 0, 34, 10, 40, 18, 31, w=4.2)
        else:
            ln(-12, 39, 0, 35, 11, 37, w=4.1)


def sleeve(who, side, origin, hand, scale=1):
    dx, dy = hand[0] - origin[0], hand[1] - origin[1]
    length = hypot(dx, dy) / scale
    with layer(f"{who}_sleeve_{side}", Pose(*origin, scale, degrees(atan2(dy, dx)))):
        if who == "roll":
            ln(0, 0, length * 0.36, -17 if side == "L" else 17, length, 0, w=5)
            return
        cloth, seam = (MINT, TEAL) if who == "cat" else ("#ed6041", P)
        cuff = length * 0.63
        shape([cuff - 8, -18, length, -15, length + 2, 14, cuff - 8, 18], W, 4, k=0.5)
        shape([-15, -17, 5, -24, cuff, -21, cuff + 1, 19, 3, 24, -16, 16, -20, -1], cloth, 4.4, k=0.55)
        ln(cuff - 9, -19, cuff - 8, 0, cuff - 9, 19, col=seam, w=5)
        hatch(-6, 15, 3, TEAL if who == "cat" else "#b33925", 0.6)


def mitten(who, side, hand, scale=1, angle=0):
    with layer(f"{who}_hand_{side}", Pose(*hand, scale, angle)):
        shape([-23, 7, -21, -10, -5, -22, 15, -17, 23, -1, 17, 16, -1, 21, -16, 16], W, 4.2)
        ln(-12, 11, -4, 15, 9, 13, col="#f2dcc0", w=3.5)
        ln(-22, -5, -10, -6, -6, 1, w=2.9)
