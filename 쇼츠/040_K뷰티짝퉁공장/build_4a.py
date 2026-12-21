#!/usr/bin/env python3
"""040 K-뷰티 짝퉁 공장 · 게이트 4A 실사+그래픽 대표 스틸·7컷 장면표 생성.

입력 자산은 work/040_assets (또는 YOJEUM_040_ASSETS)에서 읽고,
결과물은 이 폴더의 stills_4a/, 040_4a_storyboard.png 와 downloads/ 에 저장한다.
4A 시안 단계: 실제 렌더(4B)·업로드는 하지 않는다.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ASSETS = Path(os.environ.get("YOJEUM_040_ASSETS", REPO / "work" / "040_assets"))
FONT_DIR = Path(os.environ.get("YOJEUM_FONT_DIR", "/workspace/work/fonts"))
DOWNLOADS = Path(os.environ.get("YOJEUM_DOWNLOADS", REPO.parent / "downloads"))
OUT_STILLS = HERE / "stills_4a"
OUT_CUTS = OUT_STILLS / "cuts"

W, H = 1080, 1920
Y = (255, 212, 0)
WHITE = (255, 255, 255)
K = (11, 12, 15)
SKY = (56, 189, 248)
GRAY = (201, 203, 208)
SUB = (142, 147, 160)
RED = (239, 68, 68)
GREEN = (74, 222, 128)
ORANGE = (255, 170, 120)

TITLE_FONT = "Pretendard-ExtraBold.otf"
BOLD_FONT = "Pretendard-Bold.otf"
SEMI_FONT = "Pretendard-SemiBold.otf"

_font_cache: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    key = (name, size)
    if key not in _font_cache:
        path = FONT_DIR / name
        if not path.exists():
            path = Path("/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf")
        _font_cache[key] = ImageFont.truetype(str(path), size)
    return _font_cache[key]


def fit_size(text: str, size: int, maxw: int, name: str = TITLE_FONT, min_size: int = 18) -> int:
    while size > min_size and font(name, size).getlength(text) > maxw:
        size -= 1
    return size


def fit_font(text: str, size: int, maxw: int, name: str = TITLE_FONT, min_size: int = 18) -> ImageFont.FreeTypeFont:
    return font(name, fit_size(text, size, maxw, name, min_size))


def cover(img: Image.Image, w: int, h: int, fx: float = 0.5, fy: float = 0.5, zoom: float = 1.0) -> Image.Image:
    scale = max(w / img.width, h / img.height) * zoom
    nw, nh = max(w, int(img.width * scale + 0.5)), max(h, int(img.height * scale + 0.5))
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    left = int(round((nw - w) * min(max(fx, 0), 1)))
    top = int(round((nh - h) * min(max(fy, 0), 1)))
    return resized.crop((left, top, left + w, top + h))


def rounded_paste(canvas: Image.Image, img: Image.Image, xy: tuple[int, int], radius: int = 24,
                  border: int = 0, border_color=WHITE, shadow: bool = False) -> None:
    x, y = xy
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, img.width - 1, img.height - 1), radius, fill=255)
    if shadow:
        sh = Image.new("RGBA", (img.width + 40, img.height + 40), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((20, 26, img.width + 20, img.height + 26), radius, fill=(0, 0, 0, 140))
        sh = sh.filter(ImageFilter.GaussianBlur(12))
        canvas.paste(sh, (x - 20, y - 20), sh)
    canvas.paste(img, (x, y), mask)
    if border:
        ImageDraw.Draw(canvas).rounded_rectangle((x, y, x + img.width - 1, y + img.height - 1), radius,
                                                 outline=border_color, width=border)


def gradient_dark(canvas: Image.Image, box: tuple[int, int, int, int], side: str = "bottom", alpha: int = 230) -> None:
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    grad = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(grad)
    span = h if side in ("bottom", "top") else w
    for i in range(span):
        t = i / max(1, span - 1)
        a = int(alpha * (t if side in ("bottom", "right") else 1 - t))
        if side == "bottom":
            d.line((0, i, w, i), fill=(4, 6, 12, a))
        elif side == "top":
            d.line((0, i, w, i), fill=(4, 6, 12, a))
        elif side == "right":
            d.line((i, 0, i, h), fill=(4, 6, 12, a))
        else:
            d.line((i, 0, i, h), fill=(4, 6, 12, a))
    canvas.paste(grad, (x0, y0), grad)


def parse_rich(text: str) -> list[tuple[str, bool]]:
    parts = text.split("*")
    return [(p, i % 2 == 1) for i, p in enumerate(parts) if p]


def rich_width(text: str, f: ImageFont.FreeTypeFont) -> float:
    return sum(f.getlength(p) for p, _ in parse_rich(text))


def draw_rich(d: ImageDraw.ImageDraw, x: float, y: float, text: str, f: ImageFont.FreeTypeFont,
              base=WHITE, hi=Y, stroke: int = 0, stroke_fill=WHITE) -> None:
    cursor = x
    for part, highlighted in parse_rich(text):
        col = hi if highlighted else base
        d.text((cursor, y), part, font=f, fill=col, anchor="lm",
               stroke_width=stroke, stroke_fill=(stroke_fill if not highlighted else col))
        cursor += f.getlength(part)


def draw_centered_rich(d: ImageDraw.ImageDraw, cx: float, y: float, text: str, size: int, maxw: int,
                       base=WHITE, hi=Y, stroke: int = 0, min_size: int = 34) -> None:
    while size > min_size and rich_width(text, font(TITLE_FONT, size)) > maxw:
        size -= 1
    f = font(TITLE_FONT, size)
    x = cx - rich_width(text, f) / 2
    draw_rich(d, x, y, text, f, base=base, hi=hi, stroke=stroke)


def pill(d: ImageDraw.ImageDraw, x: int, y: int, text: str, fg, bg, size: int = 32, h: int = 62,
         pad: int = 22, name: str = BOLD_FONT) -> int:
    f = font(name, size)
    w = int(round(f.getlength(text))) + pad * 2
    d.rounded_rectangle((x, y, x + w, y + h), radius=h // 2, fill=bg)
    d.text((x + w / 2, y + h / 2 - 2), text, font=f, fill=fg, anchor="mm")
    return w


def header(canvas: Image.Image, title_lines: list[str] | None, kicker: str, first: bool) -> int:
    """상단 노랑 띠 + 검정 헤더. media_top을 돌려준다."""
    d = ImageDraw.Draw(canvas)
    d.rectangle((0, 0, W, 18), fill=Y)
    d.rectangle((0, 18, W, 407 if first else 214), fill=K)
    pill(d, 68, 87, "해외", K, SKY, size=35, h=65, pad=27)
    d.text((225, 117), "요즘왜떠", font=font(BOLD_FONT, 39), fill=WHITE, anchor="lm", stroke_width=1,
           stroke_fill=WHITE)
    if first and title_lines:
        for j, line in enumerate(title_lines):
            f = fit_font(line, 94, 939)
            d.text((534, 222 + j * 111), line, font=f, fill=WHITE, anchor="mm", stroke_width=2,
                   stroke_fill=WHITE)
    else:
        f = fit_font(kicker, 38, 620, BOLD_FONT)
        d.text((1012, 116), kicker, font=f, fill=GRAY, anchor="rm")
    return 408 if first else 215


def credit_badge(canvas: Image.Image, text: str, first: bool, maxw: int = 620) -> None:
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f = fit_font(text, 29, maxw, BOLD_FONT, 22)
    cw = int(f.getlength(text)) + 40
    y = 439 if first else 248
    d.rounded_rectangle((52, y, 52 + cw, y + 53), radius=26, fill=(9, 11, 17, 205))
    d.text((72, y + 26), text, font=f, fill=WHITE, anchor="lm")
    canvas.paste(ov, (0, 0), ov)


def label_box(canvas: Image.Image, xy: tuple[int, int], text: str, size: int = 26, fill=(9, 11, 17, 220),
              fg=WHITE, pad: int = 16, h: int = 48, right: int | None = None) -> None:
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f = font(BOLD_FONT, size)
    w = int(f.getlength(text)) + pad * 2
    x, y = xy
    if right is not None:
        x = right - w
    d.rounded_rectangle((x, y, x + w, y + h), radius=12, fill=fill)
    d.text((x + w / 2, y + h // 2 - 1), text, font=f, fill=fg, anchor="mm")
    canvas.paste(ov, (0, 0), ov)


def tag(canvas: Image.Image, y: int, text: str, x: int = 52, bg=Y, fg=K) -> None:
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f = fit_font(text, 31, 620, BOLD_FONT, 22)
    w = int(f.getlength(text)) + 40
    d.rounded_rectangle((x, y, x + w, y + 56), radius=12, fill=bg)
    d.text((x + w / 2, y + 27), text, font=f, fill=fg, anchor="mm")
    canvas.paste(ov, (0, 0), ov)


def caption(canvas: Image.Image, lines: list[str]) -> None:
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    mid = 1466
    n = len(lines)
    for i, line in enumerate(lines):
        y = mid + (i - (n - 1) * 0.5) * 99
        draw_centered_rich(d, 540, y, line, 75, 980, base=WHITE, hi=Y, stroke=1, min_size=48)
    canvas.paste(ov, (0, 0), ov)


def source_line(canvas: Image.Image, text: str) -> None:
    d = ImageDraw.Draw(canvas)
    f = fit_font(text, 25, 980, SEMI_FONT, 18)
    d.text((540, 1648), text, font=f, fill=SUB, anchor="mm")


def base_frame(kicker: str, first: bool, title_lines: list[str] | None = None) -> Image.Image:
    canvas = Image.new("RGB", (W, H), K)
    header(canvas, title_lines, kicker, first)
    return canvas


def load(name: str, bg=K) -> Image.Image:
    im = Image.open(ASSETS / name)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        under = Image.new("RGBA", im.size, tuple(bg) + (255,))
        under.alpha_composite(im)
        im = under
    return im.convert("RGB")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- cut 1: hook
def cut1_hook() -> Image.Image:
    canvas = base_frame("아마존 1위 K-뷰티", True, ["아마존 1위 메디큐브,", "중국 짝퉁이?"])
    # 검정 배경 위 정품 제로모공패드 단독 컷 (메디큐브 공식몰 제품 이미지)
    big = load("medicube_big1.png")
    pad = big.crop((105, 690, 545, 1215))
    pad = pad.resize((int(pad.width * 710 / pad.height), 710), Image.Resampling.LANCZOS)
    canvas.paste(pad, (14, 500))

    # 인스타그램 'skincraftfactory' 홍보 게시물 갈무리 (대한경제 2026-12-20 사진)
    ig = load("dnews_main.jpg")
    post = ig.crop((0, 250, 315, 605))            # 계정 핸들·홍보 문구
    pw, ph = 400, int(400 * 355 / 315)
    post = post.resize((pw, ph), Image.Resampling.LANCZOS)
    px, py = W - pw - 40, 440
    rounded_paste(canvas, post, (px, py), radius=16, border=3, border_color=WHITE, shadow=True)
    screen = ig.crop((315, 0, 700, 605))          # 생산 설비 영상 화면
    sw, sh = 240, int(240 * 605 / 385)
    screen = screen.resize((sw, sh), Image.Resampling.LANCZOS)
    rounded_paste(canvas, screen, (W - sw - 40, 910), radius=16, border=3, border_color=WHITE, shadow=True)

    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle((34, 1226, 502, 1288), radius=14, fill=(255, 212, 0, 255))
    d.text((268, 1257), "미국 아마존 프라임데이 1위", font=font(BOLD_FONT, 32), fill=K, anchor="mm")
    # skincraftfactory 핸들 강조 (post 카드 기준)
    d.rounded_rectangle((px + 34, py + 26, px + 198, py + 82), radius=10, outline=(255, 212, 0, 255), width=4)
    canvas.paste(ov, (0, 0), ov)
    label_box(canvas, (0, 394), "인스타그램 'skincraftfactory' 갈무리", size=24, h=42, right=W - 40)
    credit_badge(canvas, "자료 · medicube 공식몰 · 대한경제", True, maxw=480)

    caption(canvas, ["중국 *짝퉁* 업체가", "직접 만든다고요?"])
    source_line(canvas, "사진: 대한경제 2026-12-20(인스타그램 갈무리) · medicube 공식몰")
    return canvas


# ---------------------------------------------------------------- cut 2: Encoss vs China
def cut2_origin() -> Image.Image:
    canvas = base_frame("전량 국내 생산, 그런데…", False)
    top = 215
    d = ImageDraw.Draw(canvas)
    # 국내 OEM 엔코스 제2공장 실사 (신흥뉴스 2026-12-09)
    fac = load("encoss_factory.png")
    fw, fh = 960, 520
    fac = cover(fac, fw, fh, fx=0.5, fy=0.64)
    rounded_paste(canvas, fac, (60, 235), radius=20, border=2, border_color=(48, 52, 60))
    tag(canvas, 235 + fh - 68, "국내 OEM 엔코스 · 오산 제2공장")

    # 비교 그래픽: 왼쪽 국내 생산 / 오른쪽 중국 SNS 주장
    y0, y1 = 778, 1316
    box_h = y1 - y0
    half = 452
    left = (52, y0, 52 + half, y1)
    right = (W - 52 - half, y0, W - 52, y1)
    d.rounded_rectangle(left, radius=22, fill=(18, 22, 28), outline=Y, width=3)
    d.rounded_rectangle(right, radius=22, fill=(18, 22, 28), outline=SKY, width=3)
    cxm, cym = W // 2, y0 + box_h // 2
    d.ellipse((cxm - 36, cym - 36, cxm + 36, cym + 36), fill=K, outline=(120, 124, 136), width=3)
    d.text((cxm, cym - 2), "VS", font=font(TITLE_FONT, 33), fill=WHITE, anchor="mm")

    lx, rx = left[0] + 26, right[0] + 24
    d.text((lx, y0 + 44), "국내 OEM", font=font(BOLD_FONT, 30), fill=Y, anchor="lm")
    d.text((lx, y0 + 104), "전량 국내 생산", font=font(TITLE_FONT, 50), fill=WHITE, anchor="lm")
    d.text((lx, y0 + 164), "제조국 대한민국", font=font(SEMI_FONT, 29), fill=GRAY, anchor="lm")
    d.text((lx, y0 + 206), "(주)엔코스 · 화장품제조업자", font=font(SEMI_FONT, 26), fill=GRAY, anchor="lm")
    d.rounded_rectangle((left[0] + 22, y0 + 240, left[2] - 22, y1 - 22), radius=14, fill=(12, 14, 19),
                        outline=(70, 74, 84), width=2)
    d.text((lx, y0 + 274), "medicube 공식몰 제품 정보", font=font(BOLD_FONT, 23), fill=Y, anchor="lm")
    d.text((lx, y0 + 320), "화장품제조업자  (주)엔코스", font=font(SEMI_FONT, 26), fill=WHITE, anchor="lm")
    d.text((lx, y0 + 360), "제조국  대한민국", font=font(SEMI_FONT, 26), fill=WHITE, anchor="lm")
    d.text((lx, y0 + 400), "품명  메디큐브 제로 모공 패드 2.0", font=font(SEMI_FONT, 24), fill=GRAY, anchor="lm")

    d.text((rx, y0 + 44), "중국 'skincraftfactory'", font=font(BOLD_FONT, 28), fill=SKY, anchor="lm")
    d.text((rx, y0 + 104), "'직접 양산' 홍보", font=font(TITLE_FONT, 48), fill=WHITE, anchor="lm")
    d.text((rx, y0 + 164), "인스타그램 홍보", font=font(SEMI_FONT, 29), fill=GRAY, anchor="lm")
    d.text((rx, y0 + 204), "광저우 캔톤페어 바이어 상담", font=font(SEMI_FONT, 27), fill=GRAY, anchor="lm")
    cf = load("canton_fair_20.png")
    cf = cover(cf, half - 48, 164, fx=0.5, fy=0.42)
    cfx, cfy = right[0] + 24, y0 + 236
    rounded_paste(canvas, cf, (cfx, cfy), radius=12)
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rectangle((cfx, cfy + 124, cfx + half - 48, cfy + 164), fill=(0, 0, 0, 200))
    od.text((cfx + 10, cfy + 144), "광저우 캔톤페어 2023 · China News Service CC BY 4.0",
            font=font(SEMI_FONT, 16), fill=WHITE, anchor="lm")
    canvas.paste(ov, (0, 0), ov)
    d.text((rx, y1 - 42), "※ 직접 양산은 해당 계정의 홍보 주장", font=font(SEMI_FONT, 22), fill=ORANGE, anchor="lm")

    credit_badge(canvas, "자료 · 신흥뉴스 2026-12-09 / 대한경제 2026-12-20", False)
    caption(canvas, ["인스타로 홍보하고", "*바이어 상담*까지 열었어요."])
    source_line(canvas, "사진: 신흥뉴스 2026-12-09 · 대한경제 2026-12-20 · China News Service CC BY 4.0")
    return canvas


# ---------------------------------------------------------------- cut 3: 30-40 factories + KIPO stats
def cut3_evidence() -> Image.Image:
    canvas = base_frame("가품 제조사 30~40곳+", False)
    top = 215
    bg = load("kipo/image4.jpg")
    bg = cover(bg, W, 1320 - top, fx=0.5, fy=0.4, zoom=1.05).point(lambda p: int(p * 0.64))
    canvas.paste(bg, (0, top))
    gradient_dark(canvas, (0, top, W, 700), "top", 70)

    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle((52, 292, W - 52, 1292), radius=30, fill=(6, 9, 16, 228))
    d.rectangle((92, 334, 100, 398), fill=Y)
    d.text((120, 346), "국내 브랜드가 파악해 관리하는", font=font(SEMI_FONT, 35), fill=GRAY, anchor="lm")
    d.text((120, 394), "가품 제조사", font=font(BOLD_FONT, 40), fill=WHITE, anchor="lm")
    fs = fit_size("30~40곳+", 118, 470, TITLE_FONT, 70)
    d.text((116, 506), "30~40곳+", font=font(TITLE_FONT, fs), fill=Y, anchor="lm")

    # 40칸 그리드: 34칸 채움 + 6칸 외곽
    cols, rows = 10, 4
    tw, th, gap = 32, 25, 6
    gx0, gy0 = 620, 366
    for i in range(40):
        r, c = divmod(i, cols)
        x = gx0 + c * (tw + gap)
        y = gy0 + r * (th + gap)
        if i < 34:
            d.rounded_rectangle((x, y, x + tw, y + th), radius=5, fill=Y)
        else:
            d.rounded_rectangle((x, y, x + tw, y + th), radius=5, outline=(120, 128, 140), width=2)

    d.line((112, 618, W - 112, 618), fill=(70, 76, 88), width=2)
    d.text((118, 672), "해외 K-뷰티 위조 판매게시물", font=font(SEMI_FONT, 37), fill=GRAY, anchor="lm")
    d.text((116, 764), "6만 1천여 건 차단", font=font(TITLE_FONT, 82), fill=WHITE, anchor="lm")
    d.rounded_rectangle((112, 828, 770, 896), radius=12, fill=(255, 212, 0, 36), outline=Y, width=2)
    d.text((134, 862), "올해 10월까지 · 전년 대비 약 71%↑", font=font(BOLD_FONT, 35), fill=Y, anchor="lm")
    d.text((118, 964), "지식재산처: 해외 온라인 위조 판매게시물 6만 1천여 건 차단,", font=font(SEMI_FONT, 28), fill=GRAY, anchor="lm")
    d.text((118, 1008), "아랍에미리트 현장 단속으로 위조 화장품 8천여 점 압수", font=font(SEMI_FONT, 28), fill=GRAY, anchor="lm")
    src_in = "자료 사진: 지식재산처 보도자료 2026-12-09(공공누리 출처표시) · 연합뉴스 2026-12-10"
    d.text((118, 1120), src_in, font=fit_font(src_in, 25, 860, SEMI_FONT, 18), fill=SUB, anchor="lm")
    canvas.paste(ov, (0, 0), ov)

    credit_badge(canvas, "자료 · 지식재산처 보도자료 2026-12-09", False)
    tag(canvas, 1228, "자료 · 지식재산처 단속 자료")
    caption(canvas, ["브랜드가 파악한 가품 업체만", "*서른 곳*이 넘죠."])
    source_line(canvas, "출처: 지식재산처 2026-12-09 · 연합뉴스 2026-12-10 · 대한경제 2026-12-20")
    return canvas


# ---------------------------------------------------------------- cut 4: reaction (stock b-roll + graphic)
def cut4_reaction() -> Image.Image:
    canvas = base_frame("인기↑ → 가품↑", False)
    top = 215
    bg = load("pexels_cotton.jpg")
    bg = cover(bg, W, 1320 - top, fx=0.5, fy=0.42)
    canvas.paste(bg, (0, top))
    gradient_dark(canvas, (0, top, 660, 1320), "left", 175)
    gradient_dark(canvas, (0, 960, W, 1320), "bottom", 140)

    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    pill_y = 310
    w1 = pill(d, 58, pill_y, "인기↑", K, SKY, size=46, h=84, pad=28, name=TITLE_FONT)
    d.text((58 + w1 + 20, pill_y + 40), "→", font=font(TITLE_FONT, 54), fill=WHITE, anchor="lm")
    pill(d, 58 + w1 + 76, pill_y, "가품↑", K, Y, size=46, h=84, pad=28, name=TITLE_FONT)
    d.text((60, pill_y + 128), "잘 팔릴수록 따라붙는 가짜", font=font(BOLD_FONT, 36), fill=WHITE, anchor="lm")

    stamp = Image.new("RGBA", (640, 220), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stamp)
    sd.rounded_rectangle((10, 10, 630, 210), radius=28, fill=(11, 12, 15, 190), outline=(239, 68, 68, 255), width=9)
    sd.text((320, 86), "K-뷰티 = 가짜?", font=font(TITLE_FONT, 76), fill=(255, 255, 255, 255), anchor="mm")
    sd.text((320, 164), "한 번 가짜로 겪은 소비자의 기억", font=font(BOLD_FONT, 30), fill=(255, 150, 150, 255), anchor="mm")
    stamp = stamp.rotate(7, expand=True, resample=Image.Resampling.BICUBIC)
    ov.alpha_composite(stamp, (380, 760))
    canvas.paste(ov, (0, 0), ov)

    credit_badge(canvas, "자료화면 · Pexels(Sarah Chai)", False)
    tag(canvas, 1228, "자료화면 · 해외 직구 제품 사용(연출)")
    caption(canvas, ["가짜를 쓴 사람은", "*K-뷰티 전체*를 가짜로 기억해요."])
    source_line(canvas, "사진: Pexels Sarah Chai (Pexels License) · 자료화면(연출)")
    return canvas


# ---------------------------------------------------------------- cut 5: check genuine
def cut5_check() -> Image.Image:
    canvas = base_frame("정품 확인", False)
    top = 215
    bg = load("pexels_qr.jpg")
    bg = cover(bg, W, 1320 - top, fx=0.5, fy=0.5)
    canvas.paste(bg, (0, top))
    gradient_dark(canvas, (0, top, W, 1320), "bottom", 200)
    gradient_dark(canvas, (0, top, 760, 1320), "left", 170)

    prod = load("medicube_extra2.jpg")
    prod = cover(prod, 330, 330, fx=0.5, fy=0.5)
    rounded_paste(canvas, prod, (W - 372, 292), radius=22, border=3, border_color=WHITE, shadow=True)

    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    pill(d, 56, 300, "정품 인증 QR", K, Y, size=40, h=76, pad=26, name=TITLE_FONT)
    d.text((60, 420), "단상자 QR을 스캔해", font=font(TITLE_FONT, 62), fill=WHITE, anchor="lm")
    d.text((60, 502), "medicubeverify.com", font=font(TITLE_FONT, 58), fill=Y, anchor="lm")
    d.text((60, 580), "연결되는지 확인", font=font(TITLE_FONT, 58), fill=WHITE, anchor="lm")
    d.rounded_rectangle((56, 640, 1020, 736), radius=18, fill=(10, 24, 18, 215), outline=GREEN, width=3)
    d.text((88, 688), "✓  정품 확인", font=font(TITLE_FONT, 58), fill=GREEN, anchor="lm")
    d.text((88, 820), "·  공식 판매처에서 사기", font=font(SEMI_FONT, 38), fill=WHITE, anchor="lm")
    d.text((88, 884), "·  QR이 다른 주소로 연결되면 구매 중단", font=font(SEMI_FONT, 38), fill=WHITE, anchor="lm")
    d.rounded_rectangle((56, 960, 1020, 1130), radius=18, fill=(8, 10, 16, 220))
    d.text((84, 1000), "medicube.us 공식 위조품 안내 번역(2026-12-21 확인)", font=font(BOLD_FONT, 27), fill=Y, anchor="lm")
    d.text((84, 1050), "“단상자 안쪽 QR코드로 정품 여부를 확인하고,", font=font(SEMI_FONT, 28), fill=GRAY, anchor="lm")
    d.text((84, 1090), "medicubeverify.com으로 연결되는지 확인하세요.”", font=font(SEMI_FONT, 28), fill=GRAY, anchor="lm")
    canvas.paste(ov, (0, 0), ov)

    credit_badge(canvas, "자료화면 · Pexels(iMin Technology)", False)
    tag(canvas, 1228, "자료화면 · QR 정품 인증(연출)")
    caption(canvas, ["*정품인지 확인*해 사야", "K-뷰티가 안 망가져요."])
    source_line(canvas, "출처: medicube.us 공식 위조품 안내 번역 · 사진: Pexels iMin Technology (Pexels License)")
    return canvas


# ---------------------------------------------------------------- cut 6: question
def cut6_question() -> Image.Image:
    canvas = base_frame("가품이면?", False)
    top = 215
    split = top + 555
    # 위: 정품 제로모공패드 공식 제품 실사 (흰 배경 제품컷에서 패드 병만)
    d = ImageDraw.Draw(canvas)
    d.rectangle((0, top, W, split), fill=(240, 242, 245))
    prod = load("medicube_extra3.jpg")
    jar = prod.crop((100, 500, 770, 1170))  # ZERO PORE PAD 병
    jh = 520
    jar = jar.resize((int(jar.width * jh / jar.height), jh), Image.Resampling.LANCZOS)
    canvas.paste(jar, (44, top + 18))
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    pill(d, 600, top + 54, "정품", K, GREEN, size=40, h=74, pad=28, name=TITLE_FONT)
    d.text((604, top + 190), "제로모공패드 2.0", font=font(TITLE_FONT, 46), fill=K, anchor="lm")
    d.text((604, top + 250), "155 g · 70매", font=font(SEMI_FONT, 31), fill=(55, 62, 74), anchor="lm")
    d.text((604, top + 298), "제조국 대한민국", font=font(SEMI_FONT, 31), fill=(55, 62, 74), anchor="lm")
    d.text((604, top + 346), "(주)엔코스 생산", font=font(SEMI_FONT, 31), fill=(55, 62, 74), anchor="lm")
    d.rounded_rectangle((596, top + 408, 1036, top + 456), radius=12, fill=(9, 11, 17, 220))
    d.text((612, top + 432), "제로모공패드 공식 제품 실사", font=font(BOLD_FONT, 25), fill=WHITE, anchor="lm")
    canvas.paste(ov, (0, 0), ov)

    # 아래: 메디큐브 공식 위조품 안내 (정품 vs 가품 비교, 다른 제품 자료화면)
    guide = load("medicube_counterfeit.png")
    cmp_ = guide.crop((1870, 790, 3601, 1480))
    cw = W
    ch = int(cmp_.height * cw / cmp_.width)
    cmp_ = cmp_.resize((cw, ch), Image.Resampling.LANCZOS)
    canvas.paste(cmp_, (0, split + (1320 - split - ch) // 2))

    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.line((0, split, W, split), fill=WHITE, width=5)
    pill(d, 52, split + 18, "가품", WHITE, RED, size=38, h=68, pad=24, name=TITLE_FONT)
    d.rounded_rectangle((52, split + 96, 660, split + 144), radius=12, fill=(9, 11, 17, 225))
    d.text((68, split + 120), "메디큐브 공식 위조품 안내 자료화면(다른 제품)", font=font(BOLD_FONT, 24), fill=WHITE, anchor="lm")

    q = Image.new("RGBA", (520, 140), (0, 0, 0, 0))
    qd = ImageDraw.Draw(q)
    qd.rounded_rectangle((6, 6, 514, 134), radius=70, fill=(255, 212, 0, 255))
    qd.text((260, 68), "가품이면?", font=font(TITLE_FONT, 70), fill=K, anchor="mm")
    q = q.rotate(-4, expand=True, resample=Image.Resampling.BICUBIC)
    ov.alpha_composite(q, (516, split - 76))
    canvas.paste(ov, (0, 0), ov)

    credit_badge(canvas, "자료 · medicube 공식몰 · medicube.us", False, maxw=460)
    caption(canvas, ["이 패드가 *가품인 줄 알면*,", "그냥 쓰시겠어요?"])
    source_line(canvas, "사진: medicube 공식몰 · medicube.us 공식 위조품 안내(다른 제품 자료화면)")
    return canvas


# ---------------------------------------------------------------- cut 7: ending
def cut7_ending() -> Image.Image:
    canvas = base_frame("다음 편 예고", False)
    top = 215
    big = load("medicube_big1.png").crop((80, 600, 1200, 1280))
    bw = 1000
    bh = int(big.height * bw / big.width)
    big = big.resize((bw, bh), Image.Resampling.LANCZOS)
    canvas.paste(big, ((W - bw) // 2, 350))
    gradient_dark(canvas, (0, 930, W, 1090), "bottom", 200)

    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.text((540, 1052), "다음 편에서 또 짚어줄게요", font=font(TITLE_FONT, 62), fill=WHITE, anchor="mm",
           stroke_width=2, stroke_fill=WHITE)
    bx, bw2, by, bh2 = (W - 280) // 2, 280, 1108, 86
    d.rounded_rectangle((bx, by, bx + bw2, by + bh2), radius=22, fill=(239, 68, 68, 255))
    d.text((bx + bw2 / 2, by + bh2 / 2 - 2), "▶  구독", font=font(TITLE_FONT, 46), fill=WHITE, anchor="mm")
    canvas.paste(ov, (0, 0), ov)

    credit_badge(canvas, "자료 · medicube 공식몰", False)
    tag(canvas, 1232, "제로모공패드 2.0 · 공식 제품 실사")
    caption(canvas, ["*다음 편*에서 또 짚어줄게요."])
    source_line(canvas, "사진: medicube 공식몰 · 040 K-뷰티 짝퉁 공장")
    return canvas


CUTS = [
    ("cut1", 0.0, 3.666667, 42, cut1_hook, "01_hook.png", "hook"),
    ("cut2", 3.666667, 8.533333, 144, cut2_origin, None, None),
    ("cut3", 8.533333, 11.366667, 294, cut3_evidence, "02_evidence.png", "evidence"),
    ("cut4", 11.366667, 17.0, 438, cut4_reaction, "03_reaction.png", "reaction"),
    ("cut5", 17.0, 19.666667, 546, cut5_check, None, None),
    ("cut6", 19.666667, 22.4, 627, cut6_question, None, None),
    ("cut7", 22.4, 23.866667, 690, cut7_ending, "04_ending.png", "ending"),
]


def storyboard(thumbs: list[tuple[int, float, float, int, Image.Image, str | None]]) -> Image.Image:
    """7컷 한눈에 보는 시트 (4×2: 7컷 + 안내 패널)."""
    cell_w, cell_h = 540, 960
    pad, top_h, label_h = 28, 130, 104
    cols, rows = 4, 2
    sheet_w = cols * cell_w + (cols + 1) * pad
    sheet_h = top_h + rows * (cell_h + label_h) + (rows + 1) * pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (23, 25, 31))
    d = ImageDraw.Draw(sheet)
    d.rectangle((0, 0, sheet_w, 12), fill=Y)
    d.text((pad, 62), "040 K-뷰티 짝퉁 공장 · 게이트 4A 7컷 장면표", font=font(TITLE_FONT, 54), fill=WHITE, anchor="lm")
    d.text((sheet_w - pad, 68), "실사+그래픽 · 23.87초 · 30fps · 716프레임 · Kore 1.06배 · 승인 대기",
           font=font(BOLD_FONT, 28), fill=GRAY, anchor="rm")
    titles = {
        1: ("01 · 훅", "0.00–3.67초 · 실물", "아마존 1위 메디큐브, 중국 짝퉁이?"),
        2: ("02 · 증거①", "3.67–8.53초 · 실물", "전량 국내 생산 vs '직접 양산' 홍보"),
        3: ("03 · 증거②", "8.53–11.37초 · 해설", "가품 제조사 30~40곳+ · 6만 1천여 건 차단"),
        4: ("04 · 반전", "11.37–17.00초 · 스톡", "인기↑ → 가품↑ · K-뷰티 = 가짜?"),
        5: ("05 · 행동", "17.00–19.67초 · 해설", "정품 인증 QR → medicubeverify.com"),
        6: ("06 · 질문", "19.67–22.40초 · 실물", "정품 패드 옆 가품 비교 · '가품이면?'"),
        7: ("07 · 여운", "22.40–23.87초 · 실물", "다음 편에서 또 짚어줄게요"),
    }
    for idx, (no, start, end, frame, img, _still) in enumerate(thumbs):
        col, row = idx % cols, idx // cols
        x = pad + col * (cell_w + pad)
        y = top_h + pad + row * (cell_h + label_h + pad)
        sheet.paste(img.resize((cell_w, cell_h), Image.Resampling.LANCZOS), (x, y))
        t1, t2, t3 = titles[no]
        d.text((x + 4, y + cell_h + 18), t1, font=font(TITLE_FONT, 30), fill=Y, anchor="lm")
        d.text((x + 4, y + cell_h + 58), t2, font=font(BOLD_FONT, 24), fill=GRAY, anchor="lm")
        d.text((x + 4, y + cell_h + 90), t3, font=fit_font(t3, 24, cell_w - 8, SEMI_FONT, 18), fill=WHITE, anchor="lm")

    # 마지막 칸: 4A 안내
    col, row = 3, 1
    x = pad + col * (cell_w + pad)
    y = top_h + pad + row * (cell_h + label_h + pad)
    d.rounded_rectangle((x, y, x + cell_w, y + cell_h + label_h), radius=18, fill=(15, 17, 22),
                        outline=(70, 76, 88), width=2)
    maxw = cell_w - 52
    lines = [
        ("4A 검수 포인트", Y, 34, TITLE_FONT),
        ("· 실사 70% + 비교 그래픽 30% 방향", WHITE, 26, BOLD_FONT),
        ("· 컷 1·2·6·7: 공식 제품·현장·뉴스 사진", GRAY, 23, SEMI_FONT),
        ("· 컷 3·5: 지식재산처·공식 안내 기반 그래픽", GRAY, 23, SEMI_FONT),
        ("· 컷 4: Pexels 자료화면(연출 표기)", GRAY, 23, SEMI_FONT),
        ("· 대표 스틸 4장: 01 훅 · 03 증거 ·", GRAY, 23, SEMI_FONT),
        ("  04 반전 · 07 여운", GRAY, 23, SEMI_FONT),
        ("", WHITE, 16, SEMI_FONT),
        ("승인 대기", Y, 30, TITLE_FONT),
        ("still_review_v1.json approved=false", Y, 23, BOLD_FONT),
        ("4B 본편 렌더·업로드는 승인 뒤 진행", WHITE, 24, BOLD_FONT),
        ("", WHITE, 16, SEMI_FONT),
        ("출처 전문: 라이선스_출처.md", GRAY, 22, SEMI_FONT),
        ("장면표: scenes_4a.json", GRAY, 22, SEMI_FONT),
    ]
    ty = y + 54
    for txt, colr, sz, fname in lines:
        if txt:
            f = fit_font(txt, sz, maxw, fname, 16)
            d.text((x + 26, ty), txt, font=f, fill=colr, anchor="lm")
            ty += sz + 14
        else:
            ty += 22
    return sheet


def main() -> None:
    OUT_STILLS.mkdir(parents=True, exist_ok=True)
    OUT_CUTS.mkdir(parents=True, exist_ok=True)
    DOWNLOADS.mkdir(parents=True, exist_ok=True)
    thumbs = []
    still_hashes = {}
    for i, (cut_id, start, end, frame, fn, still_name, key) in enumerate(CUTS, 1):
        img = fn()
        img.save(OUT_CUTS / f"{i:02d}_{cut_id}.png", optimize=True)
        thumbs.append((i, start, end, frame, img, still_name))
        if still_name:
            path = OUT_STILLS / still_name
            img.save(path, optimize=True)
            still_hashes[key] = {"file": still_name, "sha256": sha256(path), "frame": frame,
                                 "cut": i, "time_s": round(frame / 30, 3)}
    sheet = storyboard(thumbs)
    sheet.save(HERE / "040_4a_storyboard.png", optimize=True)

    for key, num in (("hook", 1), ("evidence", 2), ("reaction", 3), ("ending", 4)):
        src = OUT_STILLS / still_hashes[key]["file"]
        (DOWNLOADS / f"040_4a_still_{num}.png").write_bytes(src.read_bytes())
    (DOWNLOADS / "040_4a_storyboard.png").write_bytes((HERE / "040_4a_storyboard.png").read_bytes())

    story = HERE / "story_v2.json"
    voice = DOWNLOADS / "040_kore_narration_v2_fast.wav"
    review = {
        "style": "실사+그래픽",
        "reviewer": "",
        "approved": False,
        "status": "게이트 4A 검수 대기 — 정민희 님 승인 전",
        "story": "story_v2.json",
        "story_sha256": sha256(story),
        "voice": "downloads/040_kore_narration_v2_fast.wav",
        "voice_sha256": sha256(voice) if voice.exists() else "",
        "seconds": 23.866667,
        "frames": 716,
        "fps": 30,
        "cuts": 7,
        "stills": still_hashes,
        "notes": [
            "01_hook: 검정 배경 위 제로모공패드 공식 제품 실사 + 인스타그램 'skincraftfactory' 게시물 갈무리(대한경제 2026-12-20). 상단 타이틀 '아마존 1위 메디큐브, 중국 짝퉁이?'.",
            "02_evidence: 지식재산처 보도자료 단속 사진 위로 '가품 제조사 30~40곳+'와 '6만 1천여 건 차단(올해 10월까지·전년 대비 약 71%↑)' 그래픽.",
            "03_reaction: 해외 직구 제품을 쓰는 손 실사(Pexels 자료화면·연출 표기) 위로 '인기↑ → 가품↑' 화살표와 'K-뷰티 = 가짜?' 딱지.",
            "04_ending: 제로모공패드 공식 제품 실사 위로 '다음 편에서 또 짚어줄게요' 예고와 구독 버튼.",
            "4A 단계에서는 렌더·업로드하지 않는다. 4B 전에 컷 4의 Pexels 자료화면 대체 여부와 뉴스 사진 인용 범위를 최종 확인한다.",
        ],
    }
    (OUT_STILLS / "still_review_v1.json").write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"stills": still_hashes, "storyboard": str(HERE / "040_4a_storyboard.png")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
