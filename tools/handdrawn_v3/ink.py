"""026 v2 선, 채색, 자막, 표정. 좌표는 540×960. 한 프로세스에서 한 장씩 그린다."""

import os
import random
from contextlib import contextmanager
from math import ceil, sin, cos, pi
import skia as sk
from PIL import Image

if __package__:
    from .glyphs_v1 import Fonts
    from .linebreak import CAPTION_WIDTH, LANDSCAPE_CAPTION_WIDTH, MIN_SCALE, fit_lines
else:
    from glyphs_v1 import Fonts
    from linebreak import CAPTION_WIDTH, LANDSCAPE_CAPTION_WIDTH, MIN_SCALE, fit_lines

strokes = 0
INK = "#271f1d"
RED = "#f44726"
PAPER = "#fff7e4"
W = "#fffefa"
Y = "#ffd648"
DARK = "#253632"

art = None
if os.environ.get("YOJEUM_STYLE_LOCK"):
    from tools.style_profile import runtime_config
    art = runtime_config("handdrawn_v3")["art"]
    INK, PAPER, RED = art["line"], art["paper"], art["accent"]


def setc(cl):
    return 0xFF000000 + int(cl[1:], 16)


def sat(v):
    return min(1, max(0, v))


def ease(v):
    v = sat(v)
    return v * v * (3 - 2 * v)


def bump(v):
    return sin(pi * sat(v))


def spring(v):
    v = sat(v)
    return 1 - (1 - v) ** 3 * cos(v * 6)


def blend(a, b, t):
    return a + (b - a) * t


@contextmanager
def at(x=0, y=0, s=1, a=0, sy=None):
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.scale(s, sy if sy is not None else s)
    try:
        yield
    finally:
        c.restore()


def paint(col, w=None):
    p = sk.Paint(Color=setc(col), AntiAlias=True)
    if w:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    return p


def draw(path, col=None, w=4, ink=INK, rough=1.0, closed=False):
    if col:
        c.drawPath(path, paint(col))
    if not w:
        return
    pm = sk.PathMeasure(path, False)
    L = pm.getLength()
    if L < 0.001:
        return
    # 획의 구조로 결을 고정한다. 시각, 위치, 길이, 앞서 그린 소품 수는 키에 넣지 않는다.
    # 같은 모양을 옮기거나 손을 더 그려도 주변 사물의 굴곡과 굵기가 유지된다.
    global strokes
    if rough > 0:
        strokes += 1
    pen = random.Random(330 + 97 * path.countVerbs() + 31 * path.countPoints())
    offset = pen.random() * 2 * pi
    width = w * pen.uniform(0.91, 1.08)
    step = min(6.0, L / 4)
    n = max(4, ceil(L / step))
    line = sk.Path()
    for i in range(n + 1):
        # 끝점이 늘어날 때 기존 표본을 다시 등분하면 선 전체가 미끄러진다.
        l = L if i == n else i * step
        t = l / L
        x, y = pm.getPosTan(l)[0]
        u = sin(pi * t) ** 0.45
        x += (
            rough
            * u
            * (sin(l * 0.154 + offset) * 0.61 + 0.69 * sin(l * 0.051 + offset) + pen.uniform(-0.42, 0.42))
        )
        y += (
            rough
            * u
            * (cos(l * 0.12 + offset) * 0.63 + 0.76 * cos(l * 0.04 + offset) + pen.uniform(-0.5, 0.5))
        )
        if i == 0:
            line.moveTo(x, y)
        else:
            line.lineTo(x, y)
    if closed:
        line.close()
    c.drawPath(line, paint(ink, width))


def pts(A):
    return list(zip(A[::2], A[1::2]))


def shape(A, col=None, w=4, ink=INK, k=0.9, close=True, r=1):
    A = pts(A)
    p = sk.Path()
    p.moveTo(*A[0])
    n = len(A)
    for i in range(n if close else n - 1):
        b = A[i]
        d = A[(i + 1) % n]
        a = A[i - 1] if close or i > 0 else b
        e = A[(i + 2) % n] if close or i + 2 < n else d
        if k == 0:
            p.lineTo(*d)
        else:
            p.cubicTo(
                b[0] + (d[0] - a[0]) * k / 6,
                b[1] + (d[1] - a[1]) * k / 6,
                d[0] - (e[0] - b[0]) * k / 6,
                d[1] - (e[1] - b[1]) * k / 6,
                *d,
            )
    if close:
        p.close()
    draw(p, col, w, ink, r, close)


def ln(*A, w=4, col=INK, k=0.8, r=1):
    shape(A, None, w, col, k, False, r)


def oval(x, y, rx, ry, col=W, w=4, ink=INK, r=1, a=0):
    with at(x, y, 1, a):
        p = sk.Path()
        p.addOval(sk.Rect.MakeLTRB(-rx, -ry, rx, ry))
        draw(p, col, w, ink, r, True)


def dot(x, y, rad, cl=INK):
    oval(x, y, rad, rad, cl, 0)


def shine(x, y, s, a=0, cl=Y, ww=2.7):
    with at(x, y, s, a):
        shape([0, -26, 6, -7, 19, 0, 6, 6, -1, 28, -6, 7, -19, 1, -6, -6], cl, ww, INK, 0.38, r=0.4)


def star(x, y, s, a=0, cl=Y):
    with at(x, y, s, a):
        shape(
            [0, -23, 7, -7, 23, -6, 11, 6, 17, 21, 1, 13, -14, 22, -11, 5, -23, -5, -6, -7],
            cl,
            2.7,
            INK,
            0.24,
            r=0.38,
        )


def bg(cl):
    c.clear(setc(cl))


def lines(x, y, ang, s=1, cl=INK):
    with at(x, y, s, ang):
        ln(0, -14, 15, -33, w=4, col=cl)
        ln(7, -3, 36, -12, w=5, col=cl)
        ln(9, 8, 29, 14, w=3.5, col=cl)


def load_fonts(path):
    global fonts
    fonts = Fonts(path)


def _layout(a, sz, font):
    """측정과 그리기에 같은 글리프 묶음과 기준선을 사용한다."""
    width, bounds, runs = 0, sk.Rect(), []
    for face, part in fonts.runs(a, font):
        f = sk.Font(face.typeface, sz)
        f.setSubpixel(True)
        f.setEdging(sk.Font.Edging.kAntiAlias)
        f.setLinearMetrics(True)
        b = sk.Rect()
        advance = f.measureText(part, bounds=b)
        b.offset(width, 0)
        bounds.join(b)
        runs.append((part, width, f))
        width += advance
    return width, bounds, runs


def txt(a, x, y, sz, col=INK, rot=0, font=0, border=0, bcl=PAPER, mw=455):
    width, bounds, runs = _layout(a, sz, font)
    with at(x, y, 1, rot):
        if width > mw:
            c.scale(mw / width, mw / width)
        u, v = -bounds.centerX(), -bounds.centerY()
        if border:
            for part, offset, f in runs:
                c.drawString(part, u + offset, v, f, paint(bcl, border))
        for part, offset, f in runs:
            c.drawString(part, u + offset, v, f, paint(col))


def txt_block(a, x, y, sz, col=INK, *, font=0, mw=455, border=0, bcl=PAPER):
    """Multi-line heading with one font size; leaves single labels unchanged."""
    rows, scale = fit_lines(a, lambda row: _layout(row, sz, font)[0], mw)
    with at(x, y, scale):
        for i, row in enumerate(rows):
            txt(row, 0, (i - (len(rows) - 1) / 2) * sz * 1.22,
                sz, col, font=font, border=border, bcl=bcl, mw=float("inf"))


def box(x, y, w, h, r, col, sw=3.8, ink=INK):
    p = sk.Path()
    p.addRoundRect(sk.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), r, r)
    draw(p, col, sw, ink, 0.8, True)


def heart(x, y, s=1, a=0, col="#ff544a"):
    with at(x, y, s, a):
        shape(
            [0, 22, -22, 1, -24, -13, -14, -20, -3, -15, 0, -10, 9, -19, 20, -18, 23, -2],
            col,
            2.7,
            k=1.13,
        )
        ln(-17, -8, -15, -13, -11, -14, col=W, w=3)


def burst(t, cl="#ffe484", light="#fff3be", x=270, y=470):
    bg(cl)
    for j in range(16):
        with at(x, y, 1, j * 22.5 + t * 5):
            shape([0, 80, -83, 690, 67, 690], light, 0, k=0)


def whitebits(t):
    for i in range(7):
        a = 2 * pi * i / 7 + t * 0.081
        shine(
            270 + 218 * sin(a),
            440 + 272 * cos(a),
            0.62 + 0.2 * sin(t * 11 + i * 1.71),
            sin(i * 4 + t * 4) * 14,
            W,
            2.2,
        )


def buddy(x, y, s, rot, t, mode="hope", cat=False, p=0):
    with at(x, y, s, rot):
        col = "#ffc978" if cat else W
        oval(0, 184, 119, 143, "#6eb6aa" if cat else "#fe7660")
        if not cat:
            for i in range(4):
                ln(-97, 121 + 43 * i, 3, 122 + 43 * i, 103, 120 + 43 * i, col=PAPER, w=11)
        if cat:
            shape([-145, -31, -138, -155, -66, -104, 53, -109, 124, -158, 146, -27], col, 5, k=0.36)
            shape([-128, -93, -124, -131, -86, -103], "#fa8b71", 0, k=0.15)
            shape([87, -99, 116, -130, 123, -85], "#fa8b71", 0, k=0.18)
        shape(
            [
                -149,
                -9,
                -125,
                -78,
                -65,
                -111,
                7,
                -120,
                95,
                -101,
                142,
                -57,
                152,
                10,
                157 + 32 * p,
                58,
                132 + 29 * p,
                96,
                50,
                119,
                -36,
                119,
                -126 - 34 * p,
                98,
                -158 - 32 * p,
                68,
            ],
            col,
            5.3,
            k=1.04,
            r=1.2,
        )
        if not cat:
            for angle in [-39, 0, 52]:
                with at(-17, -114, 1, angle):
                    ln(0, 0, -3, -23, 3, -42, w=5.3)
        else:
            for j in range(3):
                ln(-21 + j * 22, -108, -16 + j * 22, -81 + abs(1 - j) * 10, col="#de884d", w=8)
        for j in (-1, 1):
            oval(j * (103 + 23 * p), 47, 24, 13, "#ffab93" if not cat else "#fa9673", 0)
            if cat:
                for k in range(2):
                    ln(j * 128, 41 + k * 12, j * 184, 36 + 24 * k, w=3.4)
            if mode == "wow":
                oval(j * 68, 4, 29, 34, INK, 2)
                shine(j * 68 - 4, 0, 0.91, 9, W, 0)
                dot(j * 68 + 15, 18, 4.4, W)
            elif mode == "chomp":
                ln(j * 79, -8, j * 53, 6, j * 76, 16, k=0.12, w=5.4)
            elif mode == "yum":
                ln(j * 88, 7, j * 67, -6, j * 47, 8, w=5)
            elif mode == "hmm":
                ln(j * 81, 8, j * 55, 7, w=5.8)
            else:
                oval(j * 67 + 4 * sin(t * 10), 4, 6.1, 8.9, INK, 0)
        if mode == "chomp":
            oval(0, 55, 62, 48, "#552525", 4.8)
            oval(-4, 78, 36, 17, "#fb6b5a", 0)
        elif p < 0.5 and mode in ["hope", "wow"]:
            oval(0, 51, 10, 13, "#592e24", 4)
        elif mode == "hmm":
            ln(-14, 52, 15, 52, w=4)
        else:
            ln(-20, 47, -10, 55, 0, 49, 10, 56, 19, 44, w=4.5)


def caption_layout(ss):
    width, runs = 0, []
    for j, s in enumerate(ss.split("*")):
        advance, _, parts = _layout(s, 35, 1)
        for part, offset, f in parts:
            runs.append((part, width + offset, f, Y if j % 2 else W))
        width += advance
    if not ss.replace("*", "").strip() or width <= 0 or ss.count("*") % 2:
        raise ValueError(f"자막 내용과 강조 확인 {ss!r}")
    return width, runs


def caption_blocks(ss, max_width=CAPTION_WIDTH):
    """Measure two lines before drawing; carry emphasis across the break."""
    if ss.count("*") % 2:
        raise ValueError(f"자막 강조 확인 {ss!r}")
    spans = ss.split("*")
    plain = "".join(spans)
    flags = [i % 2 for i, span in enumerate(spans) for _ in span]
    rows, scale = fit_lines(plain, lambda row: _layout(row, 35, 1)[0], max_width)
    layouts, cursor = [], 0
    for row in rows:
        start = plain.index(row, cursor)
        cursor = start + len(row)
        hot, tokens = 0, []
        for char, flag in zip(row, flags[start:cursor]):
            if hot != flag:
                tokens.append("*")
                hot = flag
            tokens.append(char)
        if hot:
            tokens.append("*")
        layouts.append(caption_layout("".join(tokens)))
    scale = min(scale, max_width / max(w for w, _ in layouts))
    if scale < MIN_SCALE:
        raise ValueError("강조 자막이 너무 깁니다. 의미 단위로 나누세요.")
    return layouts, scale


def caption(ss, *, x=256, y=748, max_width=CAPTION_WIDTH):
    if not ss:
        return
    layouts, scale = caption_blocks(ss, max_width)
    # Keep the bottom baseline fixed; a second row grows upward.
    w = max(w for w, _ in layouts)
    dy = 42 * (len(layouts) - 1)
    with at(x, y, scale):
        box(0, -dy / 2, w + 34, 58 + dy, 14, INK, 0)
        for i, (width, runs) in enumerate(layouts):
            for part, offset, f, color in runs:
                c.drawString(part, offset - width / 2, 12 - dy + 42 * i, f, paint(color))


def closeup(t, *, puff=0, chew=0, smile=0, open_=0, eyes="look", look=(0, 0)):
    """왜콩 얼굴. 볼의 부풀기, 턱 움직임, 웃음, 입 벌리기와 눈을 따로 연기한다."""
    p = 48 * puff + chew * 6 - 13 * smile
    q = 14 * chew
    shape(
        [
            -163,
            16,
            -153,
            -61,
            -117,
            -111,
            -48,
            -133,
            28,
            -130,
            99,
            -110,
            145,
            -66,
            160,
            -5,
            159 + p * 0.85,
            30,
            161 + p,
            75,
            135 + p * 0.83,
            108 + q * 0.23,
            82,
            123 + q * 0.4,
            6,
            132 + q,
            -73,
            126 + q * 0.3,
            -131 - p * 0.72,
            106,
            -164 - p,
            70 - q * 0.23,
            -159 - p * 0.87,
            31,
        ],
        W,
        5.2,
        k=1.02,
        r=1.38,
    )
    ln(-29, -126, -44, -160, -67, -170, w=4.6)
    ln(-22, -129, -21, -168, -11, -184, w=4.7)
    ln(-16, -132, 6, -156, 24, -154, w=4.1)
    for side in [-1, 1]:
        with at(side * (109 + p * 0.83), 56 + side * 3 + chew * 4, 1, -side * 12):
            oval(0, 0, 25 + 6 * smile, 12 + 5 * puff, "#ffb192", 0)
            for m in [-11, 0, 11]:
                ln(m - 3, 6, m + 3, -6, w=2, col="#ef7159")
    for side in [-1, 1]:
        ex = side * (67 + 12 * open_ + 10 * smile)
        ey = 2 + side * 3 + 11 * (1 - puff) - 24 * open_
        if eyes == "laugh":
            with at(ex, ey, side, 0, 1):
                ln(-22, 5, 0, -13, 23, 6, w=6)
                oval(19, 17, 6, 7, "#90ddec", 2)
        elif eyes == "stars":
            with at(ex, ey - 5, 1 + 0.05 * sin(t * 13), side * 4):
                oval(0, 0, 33, 40, INK, 3)
                shine(-4, -6, 1.03, 0, W, 0)
                dot(15, 18, 5, W)
                shape(
                    [-24, 28, -27, 37, -21, 47, -11, 47, 0, 38, 12, 37, 24, 28, 10, 31, -10, 28],
                    "#96dced",
                    1.8,
                    k=0.68,
                )
        elif eyes == "squeeze":
            with at(ex, ey, side, 0, 1):
                ln(14, -12, -12, 1, 14, 9, w=5, k=0.18)
        elif eyes == "blink":
            ln(ex - 9, ey, ex + 8, ey - 1, w=4.2)
        else:
            oval(ex + look[0], ey + look[1], 5.6 + puff, 8.4 + puff, INK, 0)
    if open_ > 0.065:
        with at(0, 61, 1, 0):
            oval(0, 0, 12 + 86 * open_, 3 + 67 * open_, "#4e1f1b", 4.6)
            if open_ > 0.5:
                oval(-2, 43 * open_, 52 * open_, 20 * open_, "#fb6e5a", 2.3)
    elif puff < 0.33 and smile < 0.5:
        ln(-10, 53, -1, 57, 12, 52, w=4.3)
    elif smile < 0.5:
        with at(0, 56 + q * 0.7, 1 + chew * 0.2, chew * 13):
            ln(-9, -3, 0, 1, 8, -4, w=4.1)
            ln(-4, 9, 3, 9, w=3)
    else:
        ln(-22, 44, -15, 55, -4, 56, 0, 49, 7, 57, 18, 54, 24, 43, w=4.5)


def frame(i, scene, subtitle="", scale=2, *, clock=None):
    """장면의 연기 시간만 진행한다. 이전 호출의 clock은 호환용으로 받는다."""
    return _frame(i / 15, scene, subtitle, scale, 540, 960, i)


def landscape_frame(i, scene, subtitle="", scale=2, *, fps=12):
    """가로 손그림 한 장. 원화 번호로 호출하고 인코딩할 때만 프레임을 복제한다."""
    if fps <= 0:
        raise ValueError("원화 fps는 양수여야 합니다")
    return _frame(i / fps, scene, subtitle, scale, 960, 540, i)


def _frame(t, scene, subtitle, scale, width, height, i):
    global c, R, strokes
    R = random.Random(330)  # 기존 장면의 소품용 난수. 손선은 draw 안에서 따로 정한다.
    surf = sk.Surface(int(width * scale), int(height * scale))
    c = surf.getCanvas()
    c.scale(scale, scale)
    bg(PAPER)
    strokes = 0
    scene(t)
    # A scene can also draw directly on the Skia canvas. Filled paths have no stroke counter.
    if not strokes and not (art and art.get("canvas") == "skia"):
        raise ValueError(f"{i}번 그림에 026 손선이 없습니다")
    if width > height:
        caption(subtitle, x=480, y=491, max_width=LANDSCAPE_CAPTION_WIDTH)
    else:
        caption(subtitle)
    return Image.fromarray(
        surf.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)[:, :, :3].copy()
    )


def torso(x, y, s=1, turn=0):
    with at(x, y, s, turn):
        oval(0, 190, 132, 182, "#ff7054", 4.6)
        for j in range(5):
            b = 105 + j * 40
            span = 100 + min(20, j * 12)
            ln(-span, b, -21, b + 6, span, b + 1, col="#fff4dd", w=12)


def hand(x, y, angle=0, s=1):
    with at(x, y, s, angle):
        shape([-40, 18, -35, -11, -16, -30, 12, -31, 37, -13, 39, 16, 10, 33, -18, 32], W, 4.6, r=1.1)
