"""Re-stage the winter episode. Retain the source graphics, readings and pauses."""

from studio import *
from math import pi, sin, cos

sys.path.insert(0, str(SRC / "fortune"))
os.chdir(SRC / "fortune")
import movie6 as m, ink6 as k

os.chdir(ROOT)
safe_type(k, m)
s = m.starts
stages = (m.first, m.trial, m.sale, m.again, m.last)


def over_shoulder(n, quote, other=False):
    # The thumb hovers instead of pressing send.
    u, t = m.u, m.t
    m.room(True)
    with k.at(479, 245, 1.38 + 0.10 * k.smooth(u), -4 + 3 * sin(t * 2)):
        k.box(-170, -239, 340, 508, m.navy, 38, 5)
        k.box(-159, -224, 318, 463, "#ffe9d4" if other else "#dfe6fb", 32, 0)
        k.box(-44, -209, 88, 11, m.navy, 5, 0)
        m.label(0, -138, "받은 메시지" if not other else "엄마", m.navy, 21)
        k.box(-139, -85, 278, 85, k.W, 18, 2.4)
        m.label(0, -43, quote, k.I, 28, 254)
        k.box(-136, 95, 272, 53, k.W, 16, 2)
        if t % 0.82 < 0.48:
            k.line([(-113, 111), (-113, 133)], 2, m.blue)
        k.poly([(97, 109), (121, 120), (97, 133), (101, 120)], m.blue, 0)
        k.paw(
            146 + 12 * cos(t * 4), 174 - 36 * k.smooth(u) + 7 * sin(5 * t), 46, m.peach
        )
        k.paw(-166, 78 + sin(t * 5) * 5, 40, m.peach)
    for x, d in [(78, 1), (883, -1)]:
        k.el(x, 435, 183, 137, "#ffb665", 5)
        for j in range(3):
            k.line(
                [(x + 19 * d * j, 328 + j * 5), (x + 15 * d * j, 357 + j * 4)],
                8,
                "#dc7536",
            )


def beat(n):
    t, u = m.t, m.u
    if n == 0 and m.T < 0.8:
        over_shoulder(n, "새해 복 많이 받아")
        m.tag(111, 40, "12월 31일 밤", 167)
    elif n == 3 and u < 0.52:
        m.rays(m.T, "#ffeaba", "#ffd990", 480, 232)
        m.cast(472, 240 - 15 * sin(u * pi * 2), 2.17, True, "joy", "read", 1, -6, True)
        m.comic(798, 120, "응!", 68, m.berry)
    elif n == 16 or n == 20:
        over_shoulder(n, "새해 복 많이 받아")
    elif n in (22, 39, 86, 112, 137, 145) and u > 0.39:
        # Hold the expressively changing eyes, not a card, for the punch line.
        cat = n not in (112,)
        p = k.smooth((u - 0.39) / 0.38)
        m.room(n in (39, 145))
        mood = {
            22: "huh",
            39: "squint",
            86: "panic",
            112: "panic",
            137: "huh",
            145: "sad",
        }[n]
        m.cast(
            465,
            233 + 9 * sin(t * 5),
            1.85 + 0.44 * p,
            cat,
            mood,
            "worry" if n == 112 else ("hug" if n in (145, 137) else "read"),
            -6,
            6 - 12 * p,
            n in (22, 112, 137),
        )
        if n in (86, 112, 22):
            k.streak(770, 142, -35, 1.5)
            m.comic(
                140, 258, {86: "멈칫!", 112: "어?", 22: "마침표?"}[n], 46, m.berry, 202
            )
        if n == 86:
            m.source("광고 문구 재구성")
    elif n == 59 and u > 0.48:
        m.room(True)
        m.cast(482, 222, 1.82, True, "squint" if u < 0.68 else "panic", "read", 2, -10)
        m.tag(151, 88, "밤  1시 48분", 192, m.navy)
        for j in range(3):
            k.line([(731 + j * 21, 136), (749 + j * 21, 112)], 4, m.ice)
    elif n == 148 and u < 0.73:
        over_shoulder(n, "근데 왜? 무슨 일 있어?", True)
    else:
        fun = stages[sum(n >= x for x in (34, 63, 100, 133))]
        fun(n)
        if n in (43, 48, 79):
            # Move the pointer between the two real choices, keeping labels clear.
            if n == 43:
                x = 310 + 342 * k.smooth(u * 1.4) - 171 * k.smooth((u - 0.68) / 0.30)
                y = 327 + 8 * sin(9 * t)
            elif n == 48:
                x = 365 + 405 * k.smooth((u - 0.26) / 0.50)
                y = 353 + 7 * sin(8 * t)
            else:
                x = 353 + 421 * k.smooth((u - 0.23) / 0.54)
                y = 229 + 10 * sin(6 * t)
            with k.at(x, y, 1, 8 * sin(7 * t)):
                k.poly(
                    [(0, 0), (8, 51), (19, 39), (33, 61), (46, 52), (31, 31), (51, 28)],
                    k.Y,
                    3,
                )
        if n == 45:
            with k.at(815, 245 + 13 * sin(t * 9), 0.86, 7 * sin(12 * t)):
                k.box(-28, 46, 65, 141, m.blue, 15, 3)
                k.paw(0, 40, 43)
                k.box(-69, 1, 75, 32, k.W, 15, 3)
                k.el(-12, 25, 21, 16, k.W, 0)
            k.streak(810 + 10 * sin(t * 12), 174, -60, 0.8 + 0.24 * sin(t * 11))
        if n == 101:
            # Pull out each year as the reader names it.
            for j in (0, 1):
                p = k.smooth((u - j * 0.41) * 2.4)
                if p:
                    with k.at(183, 201 + 105 * j, p, 8 * sin(pi * p)):
                        k.el(0, 0, 72, 32, None, 5, m.berry)
        if n == 103:
            for j in (0, 1):
                p = k.smooth((u - j * 0.40) * 2.5)
                if p:
                    with k.at(862, 201 + 105 * j, p, -7):
                        k.el(0, 0, 55, 34, None, 5, m.berry)
        if n == 104:
            # Underline "본 적" and mark that the question is about lifetime experience.
            k.line([(512, 126), (512 + 156 * k.smooth(u * 1.7), 127)], 6, m.berry)
            if u > 0.46:
                with k.at(676, 254, k.pop((u - 0.46) * 2.4), -4):
                    m.tag(0, 0, "평생 한 번이라도", 239, m.berry, k.W, 24)
        if n == 128:
            with k.at(476, 278, 1 + 0.1 * sin(7 * t) ** 2, 14 * sin(6 * t)):
                k.el(0, 0, 75, 75, k.Y, 4)
                m.label(0, 0, "?", m.berry, 90)
        if n == 129:
            with k.at(183, 221, k.pop(u * 2.2), -5):
                k.el(0, 0, 62, 32, None, 5, m.berry)
            if u > 0.43:
                with k.at(825, 323, 1, -7):
                    k.paw(37 + 10 * sin(t * 7), 26, 34)
                    k.box(-32 + 10 * sin(t * 7), 4, 66, 27, k.W, 13, 3)
                    k.el(22 + 10 * sin(t * 7), 21, 14, 12, k.W, 0)
        if n == 47:
            # Keep chart data fully visible. A moving pencil invites the eye.
            x = 276 + 394 * u
            with k.at(x, 428, 1, -27):
                k.poly([(0, 0), (13, -8), (13, 8)], "#f0b273", 2)
                k.box(12, -8, 50, 16, k.Y, 3, 2)
                k.box(60, -8, 14, 16, k.F, 2, 2)
        if n in (30, 65, 67, 93, 113):
            for j in range(3):
                k.el(58 + j * 24, 393 - 12 * max(0, sin(t * 7 - j)), 6, 6, m.berry, 1.5)


m.first = m.trial = m.sale = m.again = m.last = beat
if __name__ == "__main__":
    if "test" in sys.argv:
        checkbook(
            "winter",
            [round((a + (b - a) * 0.62) * 12) for a, b, c in m.D["cue"]],
            m.frame,
            False,
            9,
        )
    else:
        movie("winter", m.D["frames"], 12, m.frame)
