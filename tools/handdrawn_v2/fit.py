"""The gym stories. Use action-first inserts on the source recording clock."""

from timeline import *
from math import sin, cos, pi

sys.path.insert(0, str(SRC / "gym"))
import ink as k, art as a
from ink import (
    at,
    el,
    txt,
    spark,
    hero,
    face,
    curve,
    box,
    poly,
    line,
    paw,
    smooth,
    pop,
    sat,
    streak,
    heart,
    lerp,
    I,
    W,
    O,
    F,
    P,
    Y,
    R,
    G,
    C,
    B,
)

safe_type(k, a)
navy = "#1b3450"


def mark(x, y, text, size=44, color=R, w=438):
    txt(x, y, text, size, color, w, False, 5, W)


def scribble(x, y, text, size=40, w=436):
    txt(x, y, text, size, I, w, True, 4)


def stamp(p):
    # The stamp handle overshoots the paper, the impression stays.
    v = smooth(p / 0.48) - smooth((p - 0.57) / 0.32)
    with at(0, 0, 1, -7):
        box(-175, -171, 350, 381, "#fffaf1", 14, 4)
        box(-175, -171, 350, 74, navy, 12, 4)
        txt(0, -133, "헬스장 출석부", 32, W, 300)
        for j in range(4):
            for i in range(6):
                x = -124 + i * 50
                y = -66 + j * 40
                el(x, y, 17, 17, "#ffd9cc", 2.7, R)
                line([(x - 8, y), (x - 1, y + 7), (x + 9, y - 6)], 3, R)
        if p >= 0.43:
            with at(0, 127, 1 + 0.12 * sin(pi * sat((p - 0.43) * 6)), -6):
                box(-127, -45, 254, 92, None, 12, 6, R)
                txt(0, 0, "24회 출석", 44, R, 220)
    with at(143 * (1 - v), -158 + v * 284, 1, 21 - 28 * v):
        box(-76, -168, 152, 176, navy, 40, 4)
        box(-129, -42, 258, 53, O, 12, 4)
        box(-132, 4, 263, 14, R, 5, 3)
        el(-14, -158, 65, 28, "#497396", 4)
        line([(-52, -161), (-26, -170)], 5, W)
        paw(64, -95, 61)
    if 0.43 <= p < 0.65:
        streak(-171, 120, 178)
        streak(159, 82, -13)


def receipt(t, p, word):
    s = smooth(p * 3)
    hop = sin(pi * sat((p - 0.32) * 2.4))
    hero(
        0,
        -82 - 20 * hop,
        1.54,
        ("joy" if "절약" in word else "panic") if p > 0.3 else "huh",
        False,
        6 - 13 * hop,
        ((-79, 91), (77, 91)),
        0,
        0,
    )
    with at(0, 129 + 112 * (1 - s), 1, -6 + 6 * s):
        poly(
            [(-177, -64), (177, -64), (177, 62)]
            + [(170 - 17 * i, 73 if i % 2 == 0 else 62) for i in range(21)]
            + [(-177, 62)],
            W,
        )
        txt(0, 0, word, 54, R, 300)
        paw(-169, 7, 31)
        paw(169, 7, 31)
    for j in range(4):
        a.coin(
            (-1) ** j * (169 + 32 * sin(t * 4 + j)),
            -120 + j * 46 - 160 * hop,
            0.92,
            t * 5 + j,
        )


def medal(t, p):
    hero(
        0,
        -76,
        1.49,
        "joy" if p < 0.36 else "star",
        False,
        4 * sin(t * 4),
        ((-100, 45), (100, 45)),
    )
    with at(0, 137 - 40 * pop(p * 2), 0.5 + 0.55 * pop(p * 2), 9 * sin(t * 4)):
        poly([(-49, 53), (-25, 69), (-38, 139), (-67, 119), (-93, 130)], B)
        poly([(49, 53), (25, 69), (38, 139), (67, 119), (93, 130)], R)
        el(0, 4, 88, 88, O)
        el(0, -4, 88, 88, Y)
        el(0, -4, 75, 75, "#fff0ab", 3, O)
        poly(
            [
                (
                    cos(i * pi / 5 - pi / 2) * (62 if i % 2 == 0 else 28),
                    -3 + sin(i * pi / 5 - pi / 2) * (62 if i % 2 == 0 else 28),
                )
                for i in range(10)
            ],
            O,
            3,
        )
        spark(62, -68, 21, W)
    for j in range(6):
        spark(
            172 * cos(j * pi / 3 + t * 0.1),
            163 * sin(j * pi / 3 + t * 0.1),
            14 + j % 3 * 4,
        )


def offday(t, p):
    # Empty shoes, tied laces, then a foot finds the shoe again.
    for j in [-1, 1]:
        with at(j * 95, 40 + j * 29, 1, 12 * j):
            el(6, 94, 91, 18, "#d9a77b", 0)
            curve(
                [
                    (-66, 87),
                    (-56, -40),
                    (-41, -116),
                    (45, -117),
                    (62, -34),
                    (69, 86),
                    (0, 116),
                ],
                4,
                I,
                B if j > 0 else F,
            )
            el(0, -73, 42, 37, navy, 3)
            for y in [-20, 3, 26]:
                line([(-36, y + 4), (36, y - 4)], 8, W)
            curve(
                [(-62, 68), (-68, 94), (0, 123), (68, 96), (63, 68), (0, 53)], 4, I, W
            )
            for i in range(8):
                el(
                    -67 + i * 20,
                    -150 - (i * 43 - 27 * t) % 95,
                    2 + i % 3,
                    2 + i % 3,
                    "#a28c79",
                    0,
                )
            if p > 0.36:
                line([(-50, -38), (26, -48)], 3, "#efd7c0")


def act(kind, t, p):
    if kind == "stamp":
        stamp(p)
    elif kind == "cash":
        receipt(t, p, "30만 원 더?")
    elif kind == "save":
        receipt(t, p, "49,000원 절약")
    elif kind == "difference":
        receipt(t, p, "30만 원 차이")
    elif kind == "medal":
        medal(t, p)
    elif kind == "offday":
        offday(t, p)
    elif kind == "start":
        a.runner(-23, -6, 1.28, False, "joy")
        for j in range(3):
            line(
                [(-235, -54 + 39 * j), (-157 - 14 * sin(t * 9 + j), -54 + 39 * j)],
                5,
                navy,
            )
    elif kind == "cold":
        hero(
            0,
            0,
            1.57,
            "huh" if p < 0.4 else "panic",
            False,
            -8 + 13 * smooth(p * 2),
            ((-91, 34), (93, 45)),
        )
        if p > 0.37:
            streak(184, -94, -44, 1.25)
    elif kind == "relief":
        hero(
            0,
            -36,
            1.55,
            "star" if p < 0.62 else "joy",
            False,
            -7 + 11 * p,
            ((-91, 42), (95, 40)),
        )
        heart(168, -139, 1.48)
        spark(-176, -160, 20)
    elif kind == "pocket":
        with at(0, 16, 1.2, -8):
            box(-157, -45, 314, 170, "#97462f", 16, 5)
            for j in range(3):
                y = -47 - 112 * smooth((p - 0.09 * j) * 2) + 28 * j
                box(-115, y, 226, 146, [G, C, "#a1cf86"][j], 7, 3)
                el(0, y + 55, 43, 42, W, 2)
                txt(0, y + 53, "만 원", 26, G, 80)
            box(-157, 6, 316, 139, "#b86747", 13, 5)
            for j in range(17):
                line([(-136 + 16 * j, 127), (-128 + 16 * j, 127)], 3, "#ffe6a2")
            box(62, 38, 114, 61, O, 8, 3)
            el(94, 68, 11, 11, Y, 3)
            paw(-152, 88, 33)
        for i in range(4):
            spark((-1) ** i * 174, -176 + 54 * i, 16)
    else:
        a.paint(kind, p)


# Inserts are tied to performed words, not evenly spaced.
special = {
    29: [
        (0, 1.49, "stamp", "똑같이 24번", "paper"),
        (1.49, 2.62, "start", "열심히 갔는데", "gym"),
        (2.62, 5.08, "cash", "같은 횟수인데", "worry"),
        (9.08, 10.78, "start", "한 달에 두 번씩", "gym"),
        (13.12, 16.08, "save", "일 년 내내 가면", "idea"),
        (19.44, 20.32, "cold", "어?", "worry"),
        (20.32, 22.34, "offday", "봄부터 안 갔네", "room"),
        (26.44, 30.08, "difference", "같은 24번인데", "burst"),
        (30.08, 31.97, "stamp", "지난 출석부를 보면", "paper"),
        (32.92, 36, "huh", "마지막 도장은 몇 월?", "idea"),
    ],
    30: [
        (0, 1.95, "offday", "헬스장 2주 결석", "room"),
        (1.95, 2.93, "blank", "출석부가 텅", "paper"),
        (4.29, 5.25, "cold", "내가 위험 회원?", "worry"),
        (8.63, 10.89, "zoom", "가지 않았으니까", "burst"),
        (13, 15.26, "blank", "14일째 빈칸", "data"),
        (21.8, 24.98, "donate", "그냥 기부한 건가?", "burst"),
        (28.6, 30.75, "offday", "떠나버린 단골", "room"),
    ],
    31: [
        (0, 1.56, "medal", "개근상보다", "idea"),
        (1.56, 3.49, "cold", "더 탐나는 상?", "burst"),
        (9.36, 11.1, "offday", "하루 빠졌는데", "home"),
        (12.93, 14.09, "huh", "보너스는 언제?", "worry"),
        (16.46, 18.57, "start", "다시 온 날", "gym"),
        (18.57, 20.51, "medal", "복귀 보너스!", "burst"),
        (25.47, 27.65, "start", "하루 쉬어도", "gym"),
        (29.2, 31, "relief", "다시 온 나에게", "idea"),
    ],
}
WIDE = {
    "lift",
    "water",
    "zoom",
    "huh",
    "donate",
    "run",
    "laugh",
    "party",
    "movie",
    "card",
    "laptop",
    "walk",
    "pair",
    "cook",
    "duck",
    "share",
    "towel",
    "empty",
    "send",
    "friend",
    "work",
    "door",
    "desk",
    "solo",
    "idea",
    "star",
    "late",
    "queue",
    "timer",
    "money",
    "shock",
    "invite",
    "txt",
    "sorry",
    "delete",
    "welcome",
}
wide_inserts = {
    1: [
        (0, 1.72, "offday", "2주 쉬었더니", "room"),
        (3.22, 4.33, "cold", "내가 위험 회원?", "worry"),
        (15.6, 17.9, "offday", "14일째 빈칸", "room"),
    ],
    2: [
        (4.7, 6.57, "start", "앞사람을 보니", "gym"),
        (19.38, 21.07, "pocket", "돈이 더 들어오나?", "idea"),
    ],
    3: [(7.95, 10.98, "cold", "잠깐만...", "worry")],
    4: [
        (6.62, 8.66, "cold", "반값도 안 돼요", "worry"),
        (48.8, 51.23, "stamp", "24번의 출석", "paper"),
        (58.0, 59.7, "save", "꾸준히 다니면", "idea"),
        (66.62, 68.59, "offday", "봄부터는?", "home"),
        (75.15, 77.25, "difference", "같은 24회", "burst"),
    ],
    5: [
        (8.49, 11.53, "offday", "끊긴 발길", "home"),
        (55.8, 58.03, "cold", "혹시 나도?", "worry"),
    ],
    6: [
        (18.88, 21.38, "friend", "같이 가는 사람", "room"),
        (51.66, 54.43, "huh", "같이 갈래?", "idea"),
    ],
}


def setup(n):
    path, begin, end, clock, frames, cap, captions, shots = load(n)
    short = n > 6
    write_srt(str(n), captions)
    times = [q[0] for q in shots] + [end - begin]

    def frame(i, sz=2):
        time = i / 15
        t, _ = clock.source(time)
        idx = max(0, min(len(shots) - 1, bisect_right(times, t) - 1))
        start, scene = shots[idx]
        stop = times[idx + 1]
        kind, first, second, fx, bg, source = scene
        sub = subtitle(captions, time)
        custom = False
        for b, e, v, h, c in (special if short else wide_inserts).get(n, []):
            if b <= t < e:
                start, stop, kind, first, bg = b, e, v, h, c
                custom = True
                if kind not in ("save", "difference", "cash", "card", "cold"):
                    source = ""
                if n == 29 and kind in ("save", "difference"):
                    source = "비앤핏 상시 요금 기준"
                break
        p = sat((t - start) / (stop - start))
        if not custom and (short or kind not in WIDE):
            return a.frame(n if not short else n - 22, scene, t, p, sub, sz)
        k.begin(t, sz)
        a.short = short
        a.t = t
        if not short:
            k.img = Image.new("RGB", (960 * sz, 540 * sz), P)
            k.d = ImageDraw.Draw(k.img)
        a.decor(bg)
        if short:
            mark(258, 119 if kind == "stamp" else 164, first, 46, navy)
            with at(253, 477 if kind == "stamp" else 448, 1.01 + 0.035 * sin(pi * p)):
                act(kind, t, p)
            if source:
                txt(255, 710, source, 18, navy, 451, False, 2, W)
            if sub:
                txt(250, 772, sub, 35, I, 440, False, 4, W)
        else:
            center = 480 + 25 * (p - 0.5)
            with at(center, 247, 1.01 + 0.067 * sin(pi * p)):
                act(kind, t, p)
            if kind in (
                "party",
                "run",
                "cook",
                "walk",
                "pair",
                "start",
                "solo",
                "lift",
                "zoom",
                "friend",
                "card",
                "queue",
                "cold",
                "huh",
                "late",
                "desk",
                "donate",
                "water",
                "money",
                "laptop",
                "empty",
                "timer",
                "share",
                "laugh",
                "star",
                "offday",
            ):
                h = first if custom else second
                if h:
                    mark(153, 96, h, 38, navy, 255)
            if source:
                txt(480, 22, source, 17, navy, 868, False, 2, W)
            if sub:
                width = min(901, k.font(32 * sz, False).getlength(sub) / sz + 48)
                box(480 - width / 2, 457, width, 58, navy, 16, 0)
                txt(480, 486, sub, 32, W, width - 32)
        return k.img

    return (
        frames,
        frame,
        times[:-1]
        + [row[0] for row in (special if short else wide_inserts).get(n, [])],
    )


if __name__ == "__main__":
    for num in sys.argv[2:]:
        n = int(num)
        frames, draw, shots = setup(n)
        if sys.argv[1] == "test":
            checkbook(
                str(n),
                [int((x + 0.67) * 15) for x in sorted(set(shots))],
                draw,
                n > 6,
                5,
            )
        else:
            movie(str(n), frames, 15, draw, n > 6)
