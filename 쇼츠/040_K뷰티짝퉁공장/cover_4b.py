#!/usr/bin/env python3
"""040 K-뷰티 짝퉁 공장 · 9:16 전용 표지(1080×1920) 제작.

사용(저장소 루트에서):
    python3 -B 쇼츠/040_K뷰티짝퉁공장/cover_4b.py [출력폴더]

출력: <출력폴더>/cover.png (기본 work/040_4b_final), downloads/040_kbeauty_cover.png
- 본편 첫 장면 캡처가 아닌 별도 구도. 굵은 카피 '아마존 1위 메디큐브, / 중국 짝퉁?' +
  정품 제로모공패드 실사(녹색 '정품' 배지) vs 중국 'skincraftfactory' 인스타그램 갈무리·생산 설비
  화면(빨간 '짝퉁?' 딱지)의 대비.
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_4a as A  # noqa: E402

W, H = A.W, A.H
K, Y, WHITE, SKY, GRAY, GREEN, RED, ORANGE = A.K, A.Y, A.WHITE, A.SKY, A.GRAY, A.GREEN, A.RED, A.ORANGE
FONT = A.font
TITLE, BOLD, SEMI = A.TITLE_FONT, A.BOLD_FONT, A.SEMI_FONT


def rounded_paste(canvas, img, xy, radius=18, border=4, border_color=WHITE, shadow=True):
    A.rounded_paste(canvas, img, xy, radius=radius, border=border, border_color=border_color, shadow=shadow)


def stamp_overlay(size=(470, 176), text="짝퉁?", sub="'직접 양산' 홍보"):
    st = Image.new("RGBA", size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    sd.rounded_rectangle((8, 8, size[0] - 8, size[1] - 8), radius=28, fill=(11, 12, 15, 214),
                         outline=(239, 68, 68, 255), width=10)
    sd.text((size[0] / 2, size[1] * 0.42), text, font=FONT(TITLE, 86), fill=(255, 255, 255, 255), anchor="mm")
    sd.text((size[0] / 2, size[1] * 0.80), sub, font=FONT(BOLD, 30), fill=(255, 150, 150, 255), anchor="mm")
    return st.rotate(-8, expand=True, resample=Image.Resampling.BICUBIC)


def build_cover() -> Image.Image:
    c = Image.new("RGB", (W, H), K)
    d = ImageDraw.Draw(c)
    d.rectangle((0, 0, W, 26), fill=Y)

    # 브랜드 줄
    A.pill(d, 60, 64, "해외", K, SKY, size=34, h=64, pad=26)
    d.text((206, 96), "요즘왜떠", font=FONT(BOLD, 38), fill=WHITE, anchor="lm", stroke_width=1, stroke_fill=WHITE)

    # 굵은 카피
    f1 = A.fit_font("아마존 1위 메디큐브,", 86, 990, TITLE, 60)
    d.text((540, 210), "아마존 1위 메디큐브,", font=f1, fill=WHITE, anchor="mm", stroke_width=2, stroke_fill=WHITE)
    f2 = A.fit_font("중국 짝퉁?", 156, 990, TITLE, 90)
    d.text((540, 356), "중국 짝퉁?", font=f2, fill=Y, anchor="mm", stroke_width=3, stroke_fill=Y)

    # 왼쪽: 정품 제로모공패드 실사
    big = A.load("medicube_big1.png")
    pad = big.crop((105, 690, 545, 1215))
    jh = 720
    pad = pad.resize((int(pad.width * jh / pad.height), jh), Image.Resampling.LANCZOS)
    c.paste(pad, (2, 470))

    # 오른쪽: 생산 설비 영상 화면 + 인스타그램 갈무리
    ig = A.load("dnews_main.jpg")
    screen = ig.crop((315, 0, 700, 605))
    sw = 344
    sh = int(sw * 605 / 385)
    screen = screen.resize((sw, sh), Image.Resampling.LANCZOS)
    sx, sy = W - sw - 36, 470
    rounded_paste(c, screen, (sx, sy), radius=18, border=4)
    post = ig.crop((0, 250, 315, 605))
    pw = 344
    ph = int(pw * 355 / 315)
    post = post.resize((pw, ph), Image.Resampling.LANCZOS)
    py = 1072
    rounded_paste(c, post, (sx, py), radius=18, border=4)

    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    # 인스타 계정 핸들 강조
    k = pw / 400.0
    od.rounded_rectangle((sx + 34 * k, py + 26 * k, sx + 198 * k, py + 82 * k), radius=10,
                         outline=(255, 212, 0, 255), width=5)
    # 생산 설비 라벨(오른쪽 아래 — 딱지와 겹치지 않게)
    w_lab = int(FONT(BOLD, 25).getlength("생산 설비 영상 화면")) + 34
    lx = sx + sw - w_lab - 14
    od.rounded_rectangle((lx, sy + sh - 52, lx + w_lab, sy + sh - 6), radius=12, fill=(9, 11, 17, 215))
    od.text((lx + 17, sy + sh - 29), "생산 설비 영상 화면", font=FONT(BOLD, 25), fill=WHITE, anchor="lm")
    # 왼쪽 정품 배지
    A.pill(od, 36, 1206, "정품", K, GREEN, size=46, h=86, pad=32, name=TITLE)
    od.text((214, 1249), "전량 국내 생산", font=FONT(TITLE, 50), fill=WHITE, anchor="lm")
    od.text((44, 1330), "제조국 대한민국 · (주)엔코스 · medicube 공식몰", font=FONT(SEMI, 27), fill=GRAY, anchor="lm")
    # 오른쪽 중국 홍보 라벨
    w_cn = int(FONT(BOLD, 26).getlength("중국 'skincraftfactory'")) + 36
    od.rounded_rectangle((sx + 14, sy + 14, sx + 14 + w_cn, sy + 62), radius=12, fill=(56, 189, 248, 245))
    od.text((sx + 32, sy + 37), "중국 'skincraftfactory'", font=FONT(BOLD, 26), fill=K, anchor="lm")
    c.paste(ov, (0, 0), ov)

    # 빨간 '짝퉁?' 딱지 (두 카드 경계에 걸쳐)
    st = stamp_overlay(size=(430, 160), text="짝퉁?", sub="'직접 양산' 홍보")
    cx, cy = 540, 1000
    c.paste(st, (int(cx - st.width / 2), int(cy - st.height / 2)), st)

    # 아래 카피
    d = ImageDraw.Draw(c)
    f3 = A.fit_font("가품인 줄 알면,", 74, 980, TITLE, 48)
    d.text((540, 1548), "가품인 줄 알면,", font=f3, fill=WHITE, anchor="mm", stroke_width=2, stroke_fill=WHITE)
    f4 = A.fit_font("그냥 쓰시겠어요?", 92, 980, TITLE, 56)
    d.text((540, 1654), "그냥 쓰시겠어요?", font=f4, fill=Y, anchor="mm", stroke_width=2, stroke_fill=Y)
    src = "제품 사진: medicube 공식몰 · 인스타그램 갈무리: 대한경제 2026-12-20"
    d.text((540, 1800), src, font=A.fit_font(src, 25, 980, SEMI, 18), fill=A.SUB, anchor="mm")

    # 모서리 둥근 마감 없음(9:16 원본). 저장.
    return c


def main() -> None:
    dest = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else (HERE.parents[1] / "work" / "040_4b_final")
    dest.mkdir(parents=True, exist_ok=True)
    cover = build_cover()
    out = dest / "cover.png"
    cover.save(out, optimize=True)
    downloads = A.DOWNLOADS
    downloads.mkdir(parents=True, exist_ok=True)
    (downloads / "040_kbeauty_cover.png").write_bytes(out.read_bytes())
    small = cover.resize((270, 480), Image.Resampling.LANCZOS)
    small.save(dest / "cover_small.png")
    print(out, out.stat().st_size)


if __name__ == "__main__":
    main()
