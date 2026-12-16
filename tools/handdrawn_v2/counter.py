"""Shorts 023-025 + optional 032. New poses are drawn in scene space."""

from timeline import *

sys.path[:0] = [str(SRC / "gift"), str(ROOT)]
import ink as k, latte as l, cheese as c, parka as d
from ink import *

safe_type(k, l, c, d)


def panel(msg, y=767):
    if not msg:
        return
    width = min(466, font(round(34 * scale()), False).getlength(msg) / scale() + 37)
    box(252 - width / 2, y - 32, width, 64, "#31211c", 15, 0)
    txt(252, y, msg, 34, W, width - 28)


def rub(t, delight=False, cat=False):
    rays(t, "#fff1b5" if delight else "#ffeada", "#ffdf7e" if delight else "#ffc8b2")
    hero(
        267,
        422,
        1.86,
        "star" if delight else "panic",
        cat,
        -5 + 4 * sin(5 * t),
        ((-81, 52), (86, 50)),
    )
    if delight:
        heart(61, 239, 1.15)
        heart(475, 216, 1.33)
    else:
        streak(460, 301, -32)
        streak(73, 300, -145)


def gum(t, p):
    floor(656)
    gar = 1 if p > 0.65 else 0
    hero(
        266,
        385,
        1.76,
        "joy" if gar else "huh",
        False,
        -7 + 8 * p,
        ((-104, 51), (98, 84)),
    )
    y = 612 - 177 * smooth(p * 1.8)
    c.wedge(263, y, 1.15 if not gar else 0.05, Y, -10)
    if not gar:
        line([(291, y + 5), (391, y + 83)], 13)
        line([(291, y + 5), (391, y + 83)], 6, "#ccd5e1")
    paw(389, y + 85, 30)
    if gar:
        for i in [-1, 1]:
            spark(250 + i * 191, 195 + 21 * i, 24)
        for j in range(4):
            el(238 + j * 18, 469 + (j % 2) * 13 + 24 * p, 3 + j, 3 + j, Y, 1)
    c.platter(269, 653, 0.88, t)


def stage(n, t, gap, view):
    if gap is not None:
        rub(view, n == 24 and t > 18 or n == 23 and t > 8, n == 23 and t > 8)
        return
    if n == 23:
        if t < 1.06:
            rays(t, "#ffedbd", "#ffd96d")
            floor(666)
            note("이 바나나 라떼", 263, 130, 51, 440)
            l.cup(289, 478, 1.81 + 0.07 * sin(6 * t), t, straw=False)
            l.milk(87, 566, 0.99, -9)
            for j in range(4):
                spark(85 + (j % 2) * 360, 304 + (j // 2) * 95, 15 + j * 2, W)
        elif 4.24 <= t < 5.84:
            p = smooth((t - 4.24) * 1.45)
            rays(t, "#dbf6f4", "#b7ebe0")
            note("손님이 직접!", 260, 140, 61, 448, G)
            hero(
                263,
                388,
                1.53,
                "joy" if p > 0.6 else "huh",
                True,
                5,
                ((-92, 124), (83, 113)),
            )
            l.milk(141, 663 - p * 134, 1.36, -12 * p)
            l.pouch(387, 650 - p * 131, 1.25, 20 * p)
            paw(74, 580, 29)
            paw(445, 568, 28)
        elif 8.14 <= t < 9.16:
            p = t - 8.14
            floor(663)
            note("휘리릭!", 269, 135, 58)
            el(263, 448, 196, 196, "#e1faf5", 5)
            el(263, 448, 181, 181, "#edbf6a", 3)
            for j in range(4):
                points = []
                for ix in range(34):
                    a = ix * 0.095 + j * pi / 2 + 5 * p
                    r = 21 + ix * 4.23
                    points.append((263 + cos(a) * r, 448 + sin(a) * r))
                curve(points, 17 if j % 2 else 21, ["#844028", "#fff9c9"][j % 2])
            for j in range(5):
                with at(
                    263 + 121 * cos(j * 1.25 + 4 * p),
                    448 + 123 * sin(j * 1.25 + 4 * p),
                    1,
                    75 * p + 13 * j,
                ):
                    box(-24, -23, 49, 46, "#fff4cc", 10, 2)
                    line([(-12, -9), (6, -9)], 5, W)
            line([(263 + 78 * cos(6 * p), 448 + 78 * sin(6 * p)), (447, 255)], 21, I)
            line([(263 + 78 * cos(6 * p), 448 + 78 * sin(6 * p)), (447, 255)], 13, F)
            paw(450, 254, 41)
        elif 23.15 <= t:
            p = smooth((t - 23.15) / 0.65)
            rays(t, "#fff1c7", "#ffe59d")
            note("내가 만든 한 잔", 266, 139, 47, 419)
            hero(
                267,
                362,
                1.65,
                "joy" if t < 24.35 else "star",
                True,
                -5,
                ((-72, 124), (72, 123)),
            )
            h = 620 - 82 * p + 81 * smooth((t - 24.33) * 3)
            l.cup(266, h, 1.3, t, straw=False)
            paw(181, h, 28)
            paw(351, h, 28)
            if t > 24.32:
                heart(454, 209, 1.53)
                heart(72, 268, 1.15)
        else:
            l.latte(t)
    if n == 24:
        if t < 1.46:
            rays(t, "#d0efff", "#b1dff7")
            note("동묘에서 발견!", 260, 114, 53, 444)
            d.coat(218, 467, 1.61, -6 + 4 * sin(t * 5), False, t)
            line([(257, 398), (371, 499)], 4)
            with at(366, 534, 1.16, 2 * sin(t * 4)):
                d.tag(0, 0, "동묘", "2만 원대", G)
            paw(470, 534, 30)
        elif 9.92 <= t < 11.68:
            p = t - 9.92
            d.mountain(t)
            hero(271, 449, 1.27, "squint", False, -5, ((-98, 54), (95, 50)))
            d.snow(t)
            note("어디 입고 갈까?", 252, 123, 47, 420)
            for j in range(5):
                x = (t * 604 + j * 157) % 799 - 100
                y = 197 + j * 94
                curve([(x, y), (x + 64, y - 17), (x + 135, y - 24)], 5, W)
        elif 17.15 <= t < 19.96:
            rays(t, "#c3e6ff", "#a0d6f6")
            p = pop((t - 17.15) * 1.56)
            d.coat(266, 559 + 57 * p, 1.53 + 0.45 * p, 3 * sin(4 * t), True, t)
            d.snow(t)
            note("후드가 이만큼!", 260, 126, 53, 441)
            if t > 18.63:
                for x in (63, 450):
                    spark(x, 206, 21)
        elif t > 25.83:
            d.rack(t)
            hero(258, 466, 1.13, "star", False, -4, ((-102, 31), (89, 33)))
            note("아빠, 잠깐만!", 260, 134, 51, 433)
            spark(96, 317, 23)
            spark(421, 350, 28)
        else:
            d.parka(t)
    if n == 25:
        if t < 0.87:
            rays(t, "#ffead6", "#ffcfbe")
            floor(694)
            note("친구 한 명 오는데", 258, 124, 46, 451)
            hero(265, 389, 1.25, "joy", False, -4, ((-101, 40), (99, 40)))
            c.platter(268, 609, 1.34, t, pop(t * 1.6))
        elif 6.38 < t < 7.79:
            p = t - 6.38
            hero(261, 396, 1.39, "panic", False, 9 * sin(t * 5), ((-106, 44), (85, 44)))
            floor(673)
            for j in range(5):
                x = 66 + j * 99
                c.pack(
                    x,
                    625 - 51 * sin(j * 0.82) - abs(61 * sin(4 * p + j)) * (1 - sat(p)),
                    0.90,
                    j,
                    12 * cos(j + t),
                )
            note("남은 건 누가...", 260, 146, 53, 427)
        elif 10.08 < t < 11.95:
            rays(t, "#ffe6da", "#ffceca")
            c.garland(t)
            c.platter(267, 476, 1.43, t, smooth((t - 10.08) / 0.83))
            note("둘이 딱 한 접시", 259, 185, 51, 430)
            glints(t)
        elif 22.02 < t < 23.28:
            gum(t, (t - 22.02) / 1.26)
        elif t >= 24.85:
            rays(t)
            c.garland(t)
            hero(143, 425, 1.03, "joy", False, 6, ((-105, 22), (94, 49)))
            hero(396, 426, 1.04, "star", True, -6, ((-76, 50), (99, 45)))
            floor(609)
            c.platter(266, 633, 1.09, t)
            heart(270, 240, 1.8)
        else:
            c.cheese(t)


def run(n, test):
    path, begin, end, clock, frames, cap, captions, _ = load(n)
    if n == 32:
        import draw_v2 as tk

        safe_type(k, tk)
        frames = tk.frames
        tk.cues[-1][1] = 31.43
        captions = tk.cues

        def frame(i, sz):
            t = i / 15
            if 1.67 < t < 2.42 or 31.4 < t:
                k.begin(t, sz)
                rays(t, "#fff3ce", "#ffdf81")
                tag = (
                    "회사로도 와요?"
                    if t < 3
                    else "그땐 부러웠는데"
                    if t < 26
                    else "이제는 내가!"
                )
                note(tag, 257, 168, 51, 464)
                tk.dob(
                    267,
                    443,
                    1.52,
                    "huh" if t < 26 else "star",
                    False,
                    W,
                    0,
                    0,
                    -7 + sin(t * 5) * 6,
                )
                if t > 31:
                    heart(453, 244, 1.3)
                    spark(62, 301, 27)
                else:
                    streak(431, 321, -52)
                return k.img
            return tk.paint(t, sz)
    else:

        def frame(i, sz):
            view = i / 15
            t, gap = clock.source(view)
            k.begin(view, sz)
            stage(n, t, gap, view)
            if gap is None:
                panel(subtitle(captions, view))
            return k.img

    write_srt(str(n), captions)
    if test:
        checkbook(str(n), list(range(4, frames, 16)), frame, True, 6)
    else:
        movie(str(n), frames, 15, frame, True)


if __name__ == "__main__":
    for x in sys.argv[2:]:
        run(int(x), sys.argv[1] == "test")
