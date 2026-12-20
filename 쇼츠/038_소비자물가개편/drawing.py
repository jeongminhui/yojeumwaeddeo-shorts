"""038 / 026 v2의 손선으로 그린 고정 방사광과 세 친구. 좌표는 540×960, 출력은 두 배."""

from contextlib import contextmanager
from dataclasses import dataclass
from functools import lru_cache
from math import atan2, cos, degrees, hypot, radians, sin

import numpy as np
import skia
from PIL import Image
from timeline import ink as k

from tools.handdrawn_v3.ink import at, dot, ln, oval, shape, shine, txt

I, P, W = k.INK, "#fff7e4", "#fffdf5"
RED, CORAL, GOLD = "#f44726", "#ff7054", "#ffd648"
MINT, TEAL, BLUE = "#51cfb8", "#007665", "#2278ce"
FUR, TABBY = "#ffca75", "#ef851f"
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


def burst(base="#ffe783", ray="#fff2b4", centre=(237, 449), turn=0, n=18):
    with layer("background"):
        k.bg(base)
        for j in range(n):
            with at(*centre, 1, turn + j * 360 / n):
                shape([-1, 56, -75, 700, 66, 700], ray, 0, k=0)


def wood():
    """026의 아주 낮은 나무 띠. 소품은 이 선을 경계로 앞뒤가 바뀐다."""
    with layer("counter"):
        shape([-8, 830, 130, 831, 551, 825, 548, 970, -9, 970], "#edbf87", 5, k=0.04)
        for x, y, length in [
            (22, 851, 84),
            (90, 878, 104),
            (24, 932, 43),
            (258, 855, 130),
            (335, 865, 87),
            (471, 847, 60),
            (303, 892, 75),
            (467, 907, 112),
            (220, 941, 172),
            (165, 910, 101),
            (401, 920, 55),
            (37, 914, 123),
        ]:
            ln(x, y, x + length * 0.6, y - 2, x + length, y - 1, w=2.1, col="#d99a60")
            ln(x + 9, y + 3, x + length * 0.79, y + 2, w=1.8, col="#fbd199")


def _letters(text, y, size, max_width, *, lead=False, red_until=0):
    # 026 title의 한 글자씩 기울어진 활자. 흰 바탕을 먼저 전부 칠해 이웃 글자를 지키고
    # 자소가 뭉개지지 않게 안쪽은 같은 위치에 한 번 더 찍는다.
    font = 0 if lead else 1
    widths = [k._layout(ch, size, font)[0] for ch in text]
    width = sum(widths)
    scale = min(1, max_width / width)
    for outline in (True, False):
        x = -width / 2
        for j, (char, advance) in enumerate(zip(text, widths)):
            u = (x + advance / 2) / width
            x += advance
            if char == " ":
                continue
            tilt = 13 * u + (-3, 2, -1, 3, -2)[j % 5]
            dy = 39 * u * u + (0, -2, 1, 0, 2)[j % 5]
            col = "#e63112" if j < red_until else "#301a10"
            if outline:
                col = W
            weight = (size * 0.14 if lead else size * 0.18) if outline else size * (0.046 if lead else 0.022)
            with at(234 + scale * width * u, y + dy, scale, tilt):
                txt(char, 0, 0, size, col, font=font, border=weight, bcl=col)


def heading(title, lead, red, compact=False):
    """분할은 원제의 어절 경계에만 둔다. 엔딩 질문 자체가 두 줄 제목이다."""
    with layer("heading"):
        if lead:
            main = title.removeprefix(lead + " ")
            assert lead + " " + main == title
            size = 55 if compact else 60
            _letters(lead, 64, size, 312, lead=True)
            offset = min(156, k._layout(lead, size, 0)[0] / 2) + 17
            for d in (-1, 1):
                with at(234 + d * offset, 78, d, 0, 1):
                    for col, w in [(W, 12), ("#ffac06", 7)]:
                        ln(0, -5, 14, -24, col=col, w=w, r=0.5)
                        ln(9, 3, 29, -7, col=col, w=w, r=0.4)
        else:
            main = title
        assert main.startswith(red)
        y = 91 if not lead else 135 if compact else 145
        size = 74 if compact else 92
        width = min(397, k._layout(main, size, 1)[0])
        length = min(185, width * 0.5 + 9)
        line_y = y + min(54, size * width / k._layout(main, size, 1)[0] * 0.47 + 11)
        for col, w in [(W, 19), ("#ffaf03", 11)]:
            ln(
                234 - length,
                line_y + 7,
                152,
                line_y - 1,
                255,
                line_y - 4,
                337,
                line_y - 2,
                234 + length,
                line_y + 6,
                col=col,
                w=w,
                k=1,
                r=0.53,
            )
        _letters(main, y, size, 397, red_until=len(red))


def source():
    with layer("source"):
        txt(
            "국가데이터처 2025년 기준 소비자물가지수 개편 2026.12.18",
            233,
            807,
            17,
            I,
            font=1,
            mw=415,
            border=4.8,
            bcl=W,
        )


def glints(*points, hearts=(), ticks=(), surprise=None, stars=()):
    with layer("accents"):
        for x, y, s in points:
            shine(x, y, s, 8, W, 3.2)
        for x, y, s, a in hearts:
            k.heart(x, y, s, a, "#ff4b3c")
        for x, y, angle, s in ticks:
            k.lines(x, y, angle, s, RED)
        for x, y, s in stars:
            k.star(x, y, s, -13, "#ffce25")
        if surprise:
            with at(*surprise):
                shape([-11, -31, 0, -35, 11, -30, 6, 7, -2, 11, -8, 6], RED, 3.3, k=0.59)
                oval(0, 26, 8, 8, RED, 3.1)
                ln(-5, -25, -4, -14, w=2.8, col=W)


def drop(x, y, s=1, a=0):
    with at(x, y, s, a):
        shape([0, -27, 7, -13, 16, 7, 12, 20, -1, 24, -14, 17, -14, 2], "#7ddff8", 3.6, k=0.75)
        ln(-7, 5, -7, 10, -3, 14, w=4.4, col=W, r=0.3)


def _bean():
    shape(
        [
            -171,
            -9,
            -149,
            -70,
            -109,
            -111,
            -58,
            -132,
            8,
            -137,
            91,
            -118,
            151,
            -75,
            170,
            -16,
            171,
            18,
            200,
            71,
            194,
            98,
            165,
            119,
            92,
            134,
            9,
            137,
            -82,
            132,
            -150,
            119,
            -193,
            95,
            -199,
            62,
            -183,
            29,
        ],
        W,
        5.8,
        k=1.06,
        r=1.28,
    )
    # 말린 세 가닥과 한 톨처럼 붙은 볼 하이라이트
    ln(-8, -134, -25, -153, -31, -172, w=5.5)
    ln(-6, -134, -6, -161, 1, -178, w=5.9)
    ln(-4, -135, 12, -153, 35, -159, w=5.5)


def _cat():
    shape(
        [
            -180,
            14,
            -169,
            -41,
            -152,
            -65,
            -150,
            -136,
            -140,
            -146,
            -73,
            -105,
            -17,
            -116,
            53,
            -109,
            84,
            -101,
            138,
            -145,
            152,
            -141,
            158,
            -62,
            181,
            -10,
            190,
            43,
            180,
            85,
            131,
            118,
            41,
            133,
            -63,
            130,
            -146,
            111,
            -182,
            81,
            -191,
            50,
        ],
        FUR,
        5.8,
        k=0.71,
        r=1.27,
    )
    for d in (-1, 1):
        with at(0, 0, d, 0, 1):
            shape([109, -92, 138, -120, 141, -68], "#ff9371", 0, k=0.37)
            ln(83, -102, 111, -94, 132, -81, w=4.9)
            for j in range(2):
                shape(
                    [
                        174 + 6 * j,
                        -17 + 29 * j,
                        140,
                        -6 + 29 * j,
                        126,
                        6 + 27 * j,
                        150,
                        1 + 29 * j,
                        179 + 5 * j,
                        -4 + 29 * j,
                    ],
                    TABBY,
                    0,
                    k=0.55,
                )
            ln(158, 54, 202, 46, w=4.3)
            ln(161, 69, 198, 77, w=4.2)
    for j in (-1, 0, 1):
        x = 26 * j
        ln(x - 3, -104 + 3 * abs(j), x, -92, x + 4, -69 - 11 * abs(j), col=TABBY, w=13)


def _roll():
    # 머리 아랫변은 열어 두고 몸의 양쪽 외곽선에 잇는다.
    contour = [
        -155,
        101,
        -162,
        54,
        -173,
        -9,
        -164,
        -81,
        -122,
        -104,
        121,
        -137,
        170,
        -122,
        165,
        -43,
        151,
        28,
        158,
        101,
    ]
    shape(contour + [1, 105], W, 0, k=0.32)
    ln(*contour, w=5.8, k=0.9, r=1.23)
    shape(
        [
            -165,
            -65,
            -181,
            -88,
            -168,
            -130,
            -132,
            -140,
            122,
            -155,
            170,
            -145,
            180,
            -115,
            165,
            -84,
            128,
            -87,
            76,
            -88,
            -76,
            -75,
        ],
        W,
        5.8,
        k=0.79,
        r=1.25,
    )
    shape([137, -151, 164, -144, 177, -120, 162, -88, 135, -88, 119, -104, 119, -128], "#ffe2a1", 0)
    ln(
        147,
        -153,
        124,
        -145,
        116,
        -118,
        125,
        -94,
        147,
        -86,
        161,
        -102,
        157,
        -121,
        143,
        -126,
        136,
        -115,
        139,
        -108,
        w=5.1,
        k=1.14,
    )
    ln(-157, -83, -98, -94, 32, -101, 105, -103, w=4, col="#ffe7ac")


def _torso(who, guest):
    if who == "roll":
        edge = [v for j in range(15) for v in (181 - j * 25, 442 - 15 * (j % 2))]
        paper = [158, 88, 156, 160, 170, 316, *edge, -149, 188, -157, 88]
        shape(paper + [1, 94], W, 0, k=0.16)
        ln(*paper, w=5.8, k=0.16)
        for y in (153, 176, 199):
            ln(-92, y, 82, y - 4, w=4, col="#886954")
        return
    if who == "cat":
        shape(
            [
                83,
                315,
                162,
                273,
                199,
                220,
                189,
                142,
                209,
                117,
                236,
                119,
                255,
                147,
                246,
                244,
                196,
                305,
                110,
                353,
            ],
            FUR,
            5.7,
            k=1,
        )
        for j in range(3):
            ln(198 + 6 * j, 152 + 25 * j, 225, 148 + 25 * j, 251 - 2 * j, 146 + 27 * j, w=10, col=TABBY)
    if guest:
        shape([-91, 80, 89, 84, 130, 280, 111, 335, -97, 339, -127, 296], MINT, 7, k=0.47)
        return
    shape(
        [-103, 83, -143, 167, -147, 292, -132, 548, 1, 651, 127, 548, 148, 288, 132, 144, 95, 85],
        MINT if who == "cat" else CORAL,
        5.8,
        k=0.78,
    )
    if who == "bean":
        for j, span in enumerate([126, 137, 141, 141, 138, 134, 131, 127, 124, 120, 112]):
            y = 146 + j * 43
            ln(-span, y, -30, y + 6, span, y + 3, col="#fff6dc", w=13)
    else:
        ln(-120, 361, -64, 369, 12, 371, 123, 366, w=6, col="#22a994")


def _eyes(mood, gaze):
    for side in (-1, 1):
        x = 72 * side
        with at(x, 0, 1, side * 4):
            if mood in ("stars", "joy") and not (mood == "joy" and side == 1):
                oval(0, 0, 34, 39, "#2d1b13", 2.2, r=0.94)
                shine(-4, -5, 1.05, 9, W, 0)
                dot(15, 17, 5.3, W)
            elif mood in ("smile", "nod", "joy"):
                ln(-27, 4, 0, 14 if mood == "nod" else -13, 27, 5, w=7.5, k=1.33)
            elif mood in ("shock", "lens", "peek"):
                if mood == "lens" and side == -1:
                    ln(-29, -11, 5, -7, 26, -13, w=6)
                    oval(8, 0, 9, 14, I, 0)
                else:
                    oval(0, 0, 37, 40, W, 5.1)
                    oval(gaze, 9, 17, 21, I, 0)
                    dot(gaze - 5, 1, 5, W)
                    ln(-21, -49, -2, -58, 19, -55, w=5.4)
            elif mood == "rush":
                ln(18 * side, -20, -14 * side, 0, 19 * side, 14, k=0.2, w=8)
            else:
                oval(gaze, 6, 10, 15, I, 0)
                if mood in ("hmm", "focus"):
                    f = side if mood == "hmm" else 1
                    ln(-29 * side, -21 + f * 10, 0, -23, 26 * side, -22 - f * 12, w=6.1)


def _mouth(mood):
    if mood in ("stars", "joy", "smile", "rush"):
        s = 0.75 if mood == "smile" else 1
        with at(0, 49, s):
            shape(
                [-31, -21, -16, -15, 1, -22, 16, -14, 31, -20, 28, 11, 16, 32, 0, 38, -18, 32, -29, 11],
                "#f65240",
                5.4,
                k=1.02,
            )
            shape([-25, 12, -8, 3, 11, 4, 25, 13, 14, 30, 0, 35, -15, 29], "#ff9a88", 0)
            if mood == "rush":
                shape([-24, -13, -6, -15, 2, -19, 19, -10, 24, -13, 17, -1, -6, 0, -20, -3], W, 0)
    elif mood in ("shock", "peek", "look"):
        with at(0, 48, 1 if mood == "shock" else 0.66, -8):
            oval(0, 0, 24, 30, "#712218", 5.8)
            shape([-19, 12, -6, 4, 11, 6, 19, 14, 10, 24, -9, 24], "#ff8775", 0)
    elif mood == "nod":
        ln(-23, 38, -12, 48, 0, 42, 12, 48, 23, 37, w=6.6)
    else:
        ln(-18, 47, -5, 41, 15, 44, w=5.4)


def actor(who, pose, mood, gaze=0, sweat=False):
    with layer(who + "_torso", pose if who == "roll" else Pose(pose.x, pose.y, pose.s)):
        _torso(who, mood == "nod")
    with layer(who + "_head", pose):
        {"cat": _cat, "bean": _bean, "roll": _roll}[who]()
        for d in (-1, 1):
            with at(118 * d, 45, 1, -d * 9):
                oval(0, 0, 27, 14, "#ff9373" if who != "cat" else "#ff855d", 0)
                for j in (-1, 0, 1):
                    ln(j * 10 - 3, 5, j * 10 + 3, -6, w=2.2, col="#f56448", r=0.33)
        if who == "bean":
            oval(139, 39, 13, 9, W, 2.8, a=38)
    with layer(who + "_eyes", pose):
        _eyes(mood, gaze)
    with layer(who + "_mouth", pose):
        _mouth(mood)
    if sweat:
        with layer(who + "_sweat", pose):
            drop(-137, -22, 0.95, -12)


def sleeve(who, side, start, hand, elbow):
    dx, dy = hand[0] - start[0], hand[1] - start[1]
    length = hypot(dx, dy)
    with layer(f"{who}_sleeve_{side}"):
        if who == "roll":
            # 딱지의 가는 팔은 명세서의 바깥으로 둥글게 휘어 장갑으로 이어진다.
            if side == "L" and dy < 0:
                edge = start[0] - 27
                ln(*start, edge, start[1] - 14, edge + 5, hand[1] + 11, *hand, w=6.2, k=1.07)
            else:
                elbow_x = max(start[0], hand[0]) + 27 if side == "R" else max(13, min(start[0], hand[0]) - 27)
                ln(*start, elbow_x, (start[1] + hand[1]) * 0.5 + 13, *hand, w=6.2, k=0.91)
            return
        if elbow:
            # 소품 뒤로 팔꿈치를 빼고 손목은 소품 양옆에 남긴다.
            points = [*start, *elbow, *hand]
            for colour, width in ((I, 64), (MINT if who == "cat" else CORAL, 53)):
                ln(*points, w=width, col=colour, k=0.74)
            with at(*elbow, 1, degrees(atan2(hand[1] - elbow[1], hand[0] - elbow[0]))):
                ln(4, -25, 8, 0, 4, 25, w=9, col="#15ab93" if who == "cat" else P)
            return
        _cuff(who, start, dx, dy, length)


def _cuff(who, start, dx, dy, length):
    with at(*start, 1, degrees(atan2(dy, dx))):
        mint = who == "cat"
        cuff = length * 0.68
        shape([cuff - 13, -21, length, -22, length + 9, 0, length, 23, cuff - 9, 22], W, 5, k=0.47)
        shape(
            [-17, -24, 6, -33, cuff, -30, cuff + 4, -5, cuff, 28, 0, 32, -24, 20, -31, 0],
            MINT if mint else CORAL,
            5.5,
            k=0.67,
        )
        ln(cuff - 21, -26, cuff - 17, 1, cuff - 21, 27, w=7 if mint else 12, col="#1bad99" if mint else P)


def mitten(who, side, point, scale, tilt):
    with layer(f"{who}_hand_{side}", Pose(*point, scale, tilt)):
        shape(
            [-39, 4, -32, -22, -10, -35, 14, -34, 32, -20, 37, 5, 28, 26, 5, 36, -20, 31],
            W,
            5.5,
            k=1.15,
            r=1.15,
        )
        ln(-25, 18, -8, 27, 12, 26, w=5.6, col="#ffeaca", r=0.63)


@dataclass(frozen=True)
class Grip:
    # 손목은 소품의 로컬 좌표에 고정한다. 소품이 기울어도 잡은 곳은 같다.
    prop: Pose
    u: float
    v: float
    size: float = 1
    tilt: float = 0

    @property
    def point(self):
        return self.prop.point(self.u, self.v)


def sleeves(who, pose, left, right, elbows=(None, None)):
    for side, sign, grip, elbow in zip("LR", (-1, 1), (left, right), elbows, strict=True):
        shoulder = (
            pose.point(sign * 155, 187) if who == "roll" else (pose.x + sign * 102, pose.y + pose.s * 155)
        )
        sleeve(who, side, shoulder, grip.point, elbow)


def hands(who, left, right):
    for side, grip in zip("LR", (left, right)):
        mitten(who, side, grip.point, grip.size, grip.tilt + grip.prop.a)
