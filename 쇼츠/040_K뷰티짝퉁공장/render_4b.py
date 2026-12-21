#!/usr/bin/env python3
"""040 K-뷰티 짝퉁 공장 · 게이트 4B 본편 렌더.

사용(저장소 루트에서):
    python3 -B 쇼츠/040_K뷰티짝퉁공장/render_4b.py work/040_4b_final

- 입력: `work/040_assets`(또는 YOJEUM_040_ASSETS), `downloads/040_kore_narration_v2_fast.wav`,
        `timeline_4b.json`, `scenes_4a.json`
- 출력(폴더): `040_kbeauty_counterfeit_ko-KR_v1.mp4`, `mix.wav`, `cover.png`, `contact_4b.png`,
        `technical_4b.json`, `review_4b.json`, `take.json`, `게시정보.json`
- 4A 승인 스틸의 레이아웃·문구를 유지하고, 4A subshot 설명을 승인 원음 시각에 맞춘 줌/패닝·전환·
  자막 줄 동기화로 구현한다. 승인 원음(`040_kore_narration_v2_fast.wav`)은 바꾸지 않는다.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
from scipy.signal import resample_poly

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(HERE))

import build_4a as A  # noqa: E402  (4A 레이아웃 도우미·자산 경로 재사용)
from tools.handdrawn_v3 import sound as S  # noqa: E402

W, H = A.W, A.H
FPS = 30
TOTAL = 716
K = A.K
Y = A.Y
WHITE = A.WHITE
SKY = A.SKY
GRAY = A.GRAY
SUB = A.SUB
ORANGE = A.ORANGE
GREEN = A.GREEN
RED = A.RED
FONT = A.font
TITLE_FONT = A.TITLE_FONT
BOLD_FONT = A.BOLD_FONT
SEMI_FONT = A.SEMI_FONT

VOICE = A.DOWNLOADS / "040_kore_narration_v2_fast.wav"
if not VOICE.exists():
    VOICE = REPO / "work" / "040_kore_narration_v2_fast.wav"

SR = 48000
MIX_WAV = "mix.wav"
VIDEO_ONLY = "video_040.mp4"
FILM = "040_kbeauty_counterfeit_ko-KR_v1.mp4"
FINAL_NAME = "040_kbeauty_final.mp4"

# 본편 인코딩: 1080x1920 30fps H.264 High / AAC 48k stereo. 원격 업로드 한도(약 24~25MB) 아래로.
import os as _os
CRF = int(_os.environ.get("YOJEUM_040_CRF", "17"))
MAXRATE = _os.environ.get("YOJEUM_040_MAXRATE", "8600k")
BUFSIZE = "17200k"
AUDIO_BITRATE = "160k"
TARGET_SIZE_MB = 21.0
MAX_SIZE_MB = 23.0
TARGET_LUFS = -14.0
MAX_TP = -1.5


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_json(path: Path, obj) -> None:
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# ------------------------------------------------------------------ timeline
def load_timeline():
    tl = json.loads((HERE / "timeline_4b.json").read_text(encoding="utf-8"))
    assert tl["fps"] == FPS and tl["frames"] == TOTAL
    cuts = {c["cut"]: c for c in tl["cuts"]}
    subs = []
    cursor = 0
    for c in tl["cuts"]:
        assert c["start"] == cursor, c
        cursor = c["end"]
        for s in c["subshots"]:
            assert s["start"] >= c["start"] and s["end"] <= c["end"] and s["end"] > s["start"]
            s["cut"] = c["cut"]
            s["media_top"] = c["media_top"]
            subs.append(s)
    assert cursor == TOTAL
    for a, b in zip(subs, subs[1:]):
        assert a["end"] == b["start"], (a["id"], b["start"])
    trans = {t["frame"]: t["half"] for t in tl["transitions"]}
    caps = tl["captions"]
    cursor = 0
    for c in caps:
        assert c["start"] == cursor and c["end"] > c["start"], c
        cursor = c["end"]
    assert cursor == TOTAL
    tl["_cuts"] = cuts
    tl["_subs"] = subs
    tl["_trans"] = trans
    return tl


def sub_at(tl, i):
    for s in tl["_subs"]:
        if s["start"] <= i < s["end"]:
            return s
    raise ValueError(i)


def sub_by_id(tl, sid):
    for s in tl["_subs"]:
        if s["id"] == sid:
            return s
    raise KeyError(sid)


def sub_ending(tl, frame):
    for s in tl["_subs"]:
        if s["end"] == frame:
            return s
    raise KeyError(frame)


def sub_starting(tl, frame):
    for s in tl["_subs"]:
        if s["start"] == frame:
            return s
    raise KeyError(frame)


def caption_lines(tl, i):
    for c in tl["captions"]:
        if c["start"] <= i < c["end"]:
            return [ln["text"] for ln in c["lines"] if i >= ln["at"]] or None
    return None


def ease(kind, p):
    p = min(max(p, 0.0), 1.0)
    if kind == "smooth":
        return p * p * (3 - 2 * p)
    return p


def progress(sub, i):
    return (i - sub["start"]) / max(1, sub["end"] - sub["start"])


def transform(sub, i):
    p = ease(sub.get("ease", "linear"), progress(sub, i))
    (z0, z1) = sub["zoom"]
    (f0, f1) = sub["focus"]
    z = z0 + (z1 - z0) * p
    fx = f0[0] + (f1[0] - f0[0]) * p
    fy = f0[1] + (f1[1] - f0[1]) * p
    return z, fx, fy


# ------------------------------------------------------------------ 4A layouts (header / caption helpers)
def overlay():
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return ov, ImageDraw.Draw(ov)


def mask_bottom(im: Image.Image) -> Image.Image:
    """4A 대표 프레임 함수가 합성한 하단 자막·출처 줄을 지워 미디어 판만 남긴다."""
    d = ImageDraw.Draw(im)
    d.rectangle((0, 1326, W, H), fill=K)
    return im


# ------------------------------------------------------------------ cut 1
def draw_hook(glow: float = 0.0) -> Image.Image:
    c = Image.new("RGB", (W, H), K)
    big = A.load("medicube_big1.png")
    pad = big.crop((105, 690, 545, 1215))
    pad = pad.resize((int(pad.width * 710 / pad.height), 710), Image.Resampling.LANCZOS)
    c.paste(pad, (14, 500))
    ig = A.load("dnews_main.jpg")
    post = ig.crop((0, 250, 315, 605))
    pw, ph = 400, int(400 * 355 / 315)
    post = post.resize((pw, ph), Image.Resampling.LANCZOS)
    px, py = W - pw - 40, 440
    A.rounded_paste(c, post, (px, py), radius=16, border=3, border_color=WHITE, shadow=True)
    screen = ig.crop((315, 0, 700, 605))
    sw, sh = 240, int(240 * 605 / 385)
    screen = screen.resize((sw, sh), Image.Resampling.LANCZOS)
    A.rounded_paste(c, screen, (W - sw - 40, 910), radius=16, border=3, border_color=WHITE, shadow=True)
    ov, d = overlay()
    d.rounded_rectangle((34, 1226, 502, 1288), radius=14, fill=(255, 212, 0, 255))
    d.text((268, 1257), "미국 아마존 프라임데이 1위", font=FONT(BOLD_FONT, 32), fill=K, anchor="mm")
    d.rounded_rectangle((px + 34, py + 26, px + 198, py + 82), radius=10, outline=(255, 212, 0, 255), width=4)
    if glow > 0:
        a = int(round(40 + 190 * glow))
        d.rounded_rectangle((px + 20, py + 12, px + 212, py + 96), radius=16, outline=(255, 212, 0, a), width=6)
        d.rounded_rectangle((px + 32, py + 24, px + 200, py + 84), radius=12,
                            outline=(255, 240, 140, min(255, a + 30)), width=3)
    c.paste(ov, (0, 0), ov)
    A.credit_badge(c, "자료 · medicube 공식몰 · 대한경제", True, maxw=480)
    return c


# ------------------------------------------------------------------ cut 2
def draw_instagram_big() -> Image.Image:
    c = Image.new("RGB", (W, H), K)
    ig = A.load("dnews_main.jpg")
    post = ig.crop((0, 250, 315, 605))
    pw = 548
    ph = int(pw * 355 / 315)
    post = post.resize((pw, ph), Image.Resampling.LANCZOS)
    px, py = 44, 316
    A.rounded_paste(c, post, (px, py), radius=18, border=4, border_color=WHITE, shadow=True)
    screen = ig.crop((315, 0, 700, 605))
    sw = 400
    sh = int(sw * 605 / 385)
    screen = screen.resize((sw, sh), Image.Resampling.LANCZOS)
    sx = W - sw - 44
    A.rounded_paste(c, screen, (sx, py), radius=18, border=4, border_color=WHITE, shadow=True)
    ov, d = overlay()
    k = pw / 400.0
    d.rounded_rectangle((px + 34 * k, py + 26 * k, px + 198 * k, py + 82 * k), radius=12,
                        outline=(255, 212, 0, 255), width=5)
    d.rounded_rectangle((44, 1010, W - 44, 1204), radius=22, fill=(18, 22, 28, 255), outline=SKY, width=3)
    d.text((76, 1042), "인스타그램 게시물의 홍보 문구", font=FONT(BOLD_FONT, 28), fill=Y, anchor="lm")
    d.text((76, 1090), "• Private label packaging", font=FONT(SEMI_FONT, 31), fill=WHITE, anchor="lm")
    d.text((76, 1136), "• Professional OEM / ODM manufacturing", font=FONT(SEMI_FONT, 31), fill=WHITE, anchor="lm")
    d.text((76, 1180), "※ '직접 양산'은 해당 계정의 홍보 주장", font=FONT(SEMI_FONT, 24), fill=ORANGE, anchor="lm")
    c.paste(ov, (0, 0), ov)
    A.label_box(c, (sx, py + sh + 12), "생산 설비 영상 화면", size=22, h=40, pad=14)
    A.credit_badge(c, "자료 · 대한경제 2026-12-20(인스타그램 갈무리)", False, maxw=680)
    A.tag(c, 1228, "자료 · 인스타그램 'skincraftfactory' 게시글 갈무리")
    return c


def draw_canton() -> Image.Image:
    c = Image.new("RGB", (W, H), K)
    cf = A.load("canton_fair_20.png")
    cf = A.cover(cf, 964, 500, fx=0.5, fy=0.42)
    A.rounded_paste(c, cf, (58, 308), radius=20, border=2, border_color=(48, 52, 60))
    A.label_box(c, (76, 308 + 500 - 60), "광저우 캔톤페어 2023 · China News Service CC BY 4.0",
                size=22, h=44, fill=(9, 11, 17, 205), fg=WHITE)
    A.tag(c, 320, "자료화면 · 2023 광저우 캔톤페어", x=78)
    ov, d = overlay()
    d.rounded_rectangle((52, 822, W - 52, 1300), radius=24, fill=(18, 22, 28, 255), outline=SKY, width=3)
    d.text((88, 862), "중국 'skincraftfactory'", font=FONT(BOLD_FONT, 30), fill=SKY, anchor="lm")
    d.text((88, 920), "인스타그램 홍보 +", font=FONT(TITLE_FONT, 50), fill=WHITE, anchor="lm")
    d.text((88, 982), "광저우 캔톤페어", font=FONT(TITLE_FONT, 50), fill=WHITE, anchor="lm")
    d.text((88, 1044), "바이어 공장 방문 상담", font=FONT(TITLE_FONT, 50), fill=Y, anchor="lm")
    d.text((88, 1120), "※ 해당 업체 상담 실사는 공개 자료 없음", font=FONT(SEMI_FONT, 26), fill=ORANGE, anchor="lm")
    d.text((88, 1158), "   — 캔톤페어 2023 자료화면으로 대신함", font=FONT(SEMI_FONT, 26), fill=ORANGE, anchor="lm")
    d.text((88, 1230), "'직접 양산'은 해당 계정의 홍보 주장", font=FONT(SEMI_FONT, 23), fill=GRAY, anchor="lm")
    c.paste(ov, (0, 0), ov)
    A.credit_badge(c, "자료 · 대한경제 2026-12-20 / China News Service", False, maxw=680)
    return c


# ------------------------------------------------------------------ cut 3
def draw_evidence(tile_n: int = 34, glow: float = 0.0) -> Image.Image:
    c = Image.new("RGB", (W, H), K)
    top = 215
    bg = A.load("kipo/image4.jpg")
    bg = A.cover(bg, W, 1320 - top, fx=0.5, fy=0.4, zoom=1.05).point(lambda p: int(p * 0.64))
    c.paste(bg, (0, top))
    A.gradient_dark(c, (0, top, W, 700), "top", 70)
    ov, d = overlay()
    d.rounded_rectangle((52, 292, W - 52, 1292), radius=30, fill=(6, 9, 16, 228))
    if glow > 0:
        d.rounded_rectangle((112, 828, 770, 896), radius=12, fill=(255, 212, 0, int(20 + 60 * glow)))
    d.rectangle((92, 334, 100, 398), fill=(255, 212, 0, 255))
    d.text((120, 346), "국내 브랜드가 파악해 관리하는", font=FONT(SEMI_FONT, 35), fill=GRAY, anchor="lm")
    d.text((120, 394), "가품 제조사", font=FONT(BOLD_FONT, 40), fill=WHITE, anchor="lm")
    fs = A.fit_size("30~40곳+", 118, 470, TITLE_FONT, 70)
    d.text((116, 506), "30~40곳+", font=FONT(TITLE_FONT, fs), fill=Y, anchor="lm")
    cols = 10
    tw, th, gap = 32, 25, 6
    gx0, gy0 = 620, 366
    for i in range(40):
        r, col = divmod(i, cols)
        x = gx0 + col * (tw + gap)
        y = gy0 + r * (th + gap)
        if i < tile_n:
            d.rounded_rectangle((x, y, x + tw, y + th), radius=5, fill=(255, 212, 0, 255))
        else:
            d.rounded_rectangle((x, y, x + tw, y + th), radius=5, outline=(120, 128, 140), width=2)
    d.line((112, 618, W - 112, 618), fill=(70, 76, 88), width=2)
    d.text((118, 672), "해외 K-뷰티 위조 판매게시물", font=FONT(SEMI_FONT, 37), fill=GRAY, anchor="lm")
    d.text((116, 764), "6만 1천여 건 차단", font=FONT(TITLE_FONT, 82), fill=WHITE, anchor="lm")
    d.rounded_rectangle((112, 828, 770, 896), radius=12, fill=(255, 212, 0, 36), outline=Y, width=2)
    d.text((134, 862), "올해 10월까지 · 전년 대비 약 71%↑", font=FONT(BOLD_FONT, 35), fill=Y, anchor="lm")
    d.text((118, 964), "지식재산처: 해외 온라인 위조 판매게시물 6만 1천여 건 차단,",
           font=FONT(SEMI_FONT, 28), fill=GRAY, anchor="lm")
    d.text((118, 1008), "아랍에미리트 현장 단속으로 위조 화장품 8천여 점 압수",
           font=FONT(SEMI_FONT, 28), fill=GRAY, anchor="lm")
    src_in = "자료 사진: 지식재산처 보도자료 2026-12-09(공공누리 출처표시) · 연합뉴스 2026-12-10"
    d.text((118, 1120), src_in, font=A.fit_font(src_in, 25, 860, SEMI_FONT, 18), fill=SUB, anchor="lm")
    if glow > 0:
        a = int(round(70 + 160 * glow))
        d.rounded_rectangle((100, 652, 986, 916), radius=26, outline=(255, 212, 0, a), width=5)
    c.paste(ov, (0, 0), ov)
    A.credit_badge(c, "자료 · 지식재산처 보도자료 2026-12-09", False)
    A.tag(c, 1228, "자료 · 지식재산처 단속 자료")
    return c


# ------------------------------------------------------------------ cut 4
_STAMP: dict = {}


def stamp_image() -> Image.Image:
    if "img" not in _STAMP:
        stamp = Image.new("RGBA", (640, 220), (0, 0, 0, 0))
        sd = ImageDraw.Draw(stamp)
        sd.rounded_rectangle((10, 10, 630, 210), radius=28, fill=(11, 12, 15, 190),
                             outline=(239, 68, 68, 255), width=9)
        sd.text((320, 86), "K-뷰티 = 가짜?", font=FONT(TITLE_FONT, 76), fill=(255, 255, 255, 255), anchor="mm")
        sd.text((320, 164), "한 번 가짜로 겪은 소비자의 기억", font=FONT(BOLD_FONT, 30),
                fill=(255, 150, 150, 255), anchor="mm")
        _STAMP["img"] = stamp.rotate(7, expand=True, resample=Image.Resampling.BICUBIC)
    return _STAMP["img"]


def draw_unbox() -> Image.Image:
    c = Image.new("RGB", (W, H), K)
    top = 215
    bg = A.load("pexels_unbox.jpg")
    bg = A.cover(bg, W, 1320 - top, fx=0.5, fy=0.42)
    c.paste(bg, (0, top))
    A.gradient_dark(c, (0, top, 660, 1320), "left", 170)
    A.gradient_dark(c, (0, 960, W, 1320), "bottom", 140)
    ov, d = overlay()
    A.pill(d, 58, 310, "해외 직구 박스", K, Y, size=44, h=84, pad=28, name=TITLE_FONT)
    d.text((60, 438), "해외에서 산 K-뷰티 제품", font=FONT(BOLD_FONT, 36), fill=WHITE, anchor="lm")
    c.paste(ov, (0, 0), ov)
    A.credit_badge(c, "자료화면 · Pexels(ArtHouse Studio)", False)
    A.tag(c, 1228, "자료화면 · 해외 직구 제품 사용(연출)")
    return c


def draw_reaction(stamp_state=None) -> Image.Image:
    c = Image.new("RGB", (W, H), K)
    top = 215
    bg = A.load("pexels_cotton.jpg")
    bg = A.cover(bg, W, 1320 - top, fx=0.5, fy=0.42)
    c.paste(bg, (0, top))
    A.gradient_dark(c, (0, top, 660, 1320), "left", 175)
    A.gradient_dark(c, (0, 960, W, 1320), "bottom", 140)
    ov, d = overlay()
    pill_y = 310
    w1 = A.pill(d, 58, pill_y, "인기↑", K, SKY, size=46, h=84, pad=28, name=TITLE_FONT)
    d.text((58 + w1 + 20, pill_y + 40), "→", font=FONT(TITLE_FONT, 54), fill=WHITE, anchor="lm")
    A.pill(d, 58 + w1 + 76, pill_y, "가품↑", K, Y, size=46, h=84, pad=28, name=TITLE_FONT)
    d.text((60, pill_y + 128), "잘 팔릴수록 따라붙는 가짜", font=FONT(BOLD_FONT, 36), fill=WHITE, anchor="lm")
    if stamp_state is not None:
        s, a = stamp_state
        st = stamp_image()
        sw = max(1, int(round(st.width * s)))
        sh = max(1, int(round(st.height * s)))
        st2 = st.resize((sw, sh), Image.Resampling.BICUBIC)
        if a < 1.0:
            alpha = st2.split()[3].point(lambda p: int(p * a))
            st2.putalpha(alpha)
        cx = 380 + st.width / 2
        cy = 760 + st.height / 2
        ov.alpha_composite(st2, (int(round(cx - sw / 2)), int(round(cy - sh / 2))))
    c.paste(ov, (0, 0), ov)
    A.credit_badge(c, "자료화면 · Pexels(Sarah Chai)", False)
    A.tag(c, 1228, "자료화면 · 해외 직구 제품 사용(연출)")
    return c


# ------------------------------------------------------------------ cut 5
def draw_check(reveal: float = 0.0) -> Image.Image:
    c = Image.new("RGB", (W, H), K)
    top = 215
    bg = A.load("pexels_qr.jpg")
    bg = A.cover(bg, W, 1320 - top, fx=0.5, fy=0.5)
    c.paste(bg, (0, top))
    A.gradient_dark(c, (0, top, W, 1320), "bottom", 200)
    A.gradient_dark(c, (0, top, 760, 1320), "left", 170)
    prod = A.load("medicube_extra2.jpg")
    prod = A.cover(prod, 330, 330, fx=0.5, fy=0.5)
    A.rounded_paste(c, prod, (W - 372, 292), radius=22, border=3, border_color=WHITE, shadow=True)
    ov, d = overlay()
    A.pill(d, 56, 300, "정품 인증 QR", K, Y, size=40, h=76, pad=26, name=TITLE_FONT)
    d.text((60, 420), "단상자 QR을 스캔해", font=FONT(TITLE_FONT, 62), fill=WHITE, anchor="lm")
    d.text((60, 502), "medicubeverify.com", font=FONT(TITLE_FONT, 58), fill=Y, anchor="lm")
    d.text((60, 580), "연결되는지 확인", font=FONT(TITLE_FONT, 58), fill=WHITE, anchor="lm")
    c.paste(ov, (0, 0), ov)
    if reveal > 0:
        a1 = min(1.0, reveal / 0.45)
        a2 = min(1.0, max(0.0, (reveal - 0.25) / 0.45))
        a3 = min(1.0, max(0.0, (reveal - 0.45) / 0.55))
        ov2, d2 = overlay()
        dx = int(round(-26 * (1 - a1)))
        d2.rounded_rectangle((56 + dx, 640, 1020 + dx, 736), radius=18, fill=(10, 24, 18, int(215 * a1)),
                             outline=(74, 222, 128, int(255 * a1)), width=3)
        d2.text((88 + dx, 688), "✓  정품 확인", font=FONT(TITLE_FONT, 58),
                fill=(74, 222, 128, int(255 * a1)), anchor="lm")
        dx2 = int(round(-22 * (1 - a2)))
        d2.text((88 + dx2, 820), "·  공식 판매처에서 사기", font=FONT(SEMI_FONT, 38),
                fill=(255, 255, 255, int(255 * a2)), anchor="lm")
        d2.text((88 + dx2, 884), "·  QR이 다른 주소로 연결되면 구매 중단", font=FONT(SEMI_FONT, 38),
                fill=(255, 255, 255, int(255 * a2)), anchor="lm")
        if a3 > 0:
            d2.rounded_rectangle((56, 960, 1020, 1130), radius=18, fill=(8, 10, 16, int(220 * a3)))
            d2.text((84, 1000), "medicube.us 공식 위조품 안내 번역(2026-12-21 확인)", font=FONT(BOLD_FONT, 27),
                    fill=(255, 212, 0, int(255 * a3)), anchor="lm")
            d2.text((84, 1050), "“단상자 안쪽 QR코드로 정품 여부를 확인하고,", font=FONT(SEMI_FONT, 28),
                    fill=(201, 203, 208, int(255 * a3)), anchor="lm")
            d2.text((84, 1090), "medicubeverify.com으로 연결되는지 확인하세요.”", font=FONT(SEMI_FONT, 28),
                    fill=(201, 203, 208, int(255 * a3)), anchor="lm")
        c.paste(ov2, (0, 0), ov2)
    A.credit_badge(c, "자료화면 · Pexels(iMin Technology)", False)
    A.tag(c, 1228, "자료화면 · QR 정품 인증(연출)")
    return c


# ------------------------------------------------------------------ cut 6
def draw_genuine() -> Image.Image:
    c = Image.new("RGB", (W, H), K)
    d0 = ImageDraw.Draw(c)
    d0.rectangle((0, 215, W, 1320), fill=(240, 242, 245))
    prod = A.load("medicube_extra3.jpg")
    jar = prod.crop((100, 500, 770, 1170))
    jh = 560
    jar = jar.resize((int(jar.width * jh / jar.height), jh), Image.Resampling.LANCZOS)
    c.paste(jar, (14, 350))
    ov, d = overlay()
    A.pill(d, 600, 360, "정품", K, GREEN, size=42, h=78, pad=30, name=TITLE_FONT)
    d.text((604, 500), "제로모공패드 2.0", font=FONT(TITLE_FONT, 46), fill=K, anchor="lm")
    d.text((604, 562), "155 g · 70매", font=FONT(SEMI_FONT, 32), fill=(55, 62, 74), anchor="lm")
    d.text((604, 612), "제조국 대한민국", font=FONT(SEMI_FONT, 32), fill=(55, 62, 74), anchor="lm")
    d.text((604, 662), "(주)엔코스 생산", font=FONT(SEMI_FONT, 32), fill=(55, 62, 74), anchor="lm")
    d.rounded_rectangle((596, 736, 1036, 786), radius=12, fill=(9, 11, 17, 225))
    d.text((612, 761), "제로모공패드 공식 제품 실사", font=FONT(BOLD_FONT, 25), fill=WHITE, anchor="lm")
    d.rounded_rectangle((44, 1016, 1036, 1300), radius=22, fill=(11, 12, 15, 240), outline=(70, 74, 84), width=2)
    d.text((76, 1054), "medicube 공식몰 제품 정보(2026-12-21 확인)", font=FONT(BOLD_FONT, 25), fill=Y, anchor="lm")
    d.text((76, 1102), "품명 메디큐브 제로 모공 패드 2.0 · 70매 / 155 g", font=FONT(SEMI_FONT, 27),
           fill=WHITE, anchor="lm")
    d.text((76, 1146), "화장품제조업자 (주)엔코스", font=FONT(SEMI_FONT, 27), fill=WHITE, anchor="lm")
    d.text((76, 1190), "화장품책임판매업자 주식회사 에이피알 · 제조국 대한민국", font=FONT(SEMI_FONT, 25),
           fill=GRAY, anchor="lm")
    c.paste(ov, (0, 0), ov)
    A.credit_badge(c, "자료 · medicube 공식몰 · medicube.us", False, maxw=460)
    return c


_Q: dict = {}


def q_image() -> Image.Image:
    if "img" not in _Q:
        q = Image.new("RGBA", (520, 140), (0, 0, 0, 0))
        qd = ImageDraw.Draw(q)
        qd.rounded_rectangle((6, 6, 514, 134), radius=70, fill=(255, 212, 0, 255))
        qd.text((260, 68), "가품이면?", font=FONT(TITLE_FONT, 70), fill=K, anchor="mm")
        _Q["img"] = q.rotate(-4, expand=True, resample=Image.Resampling.BICUBIC)
    return _Q["img"]


def draw_question(badge_state=None) -> Image.Image:
    c = Image.new("RGB", (W, H), K)
    top = 215
    split = top + 555
    d = ImageDraw.Draw(c)
    d.rectangle((0, top, W, split), fill=(240, 242, 245))
    prod = A.load("medicube_extra3.jpg")
    jar = prod.crop((100, 500, 770, 1170))
    jh = 520
    jar = jar.resize((int(jar.width * jh / jar.height), jh), Image.Resampling.LANCZOS)
    c.paste(jar, (44, top + 18))
    ov, d = overlay()
    A.pill(d, 600, top + 54, "정품", K, GREEN, size=40, h=74, pad=28, name=TITLE_FONT)
    d.text((604, top + 190), "제로모공패드 2.0", font=FONT(TITLE_FONT, 46), fill=K, anchor="lm")
    d.text((604, top + 250), "155 g · 70매", font=FONT(SEMI_FONT, 31), fill=(55, 62, 74), anchor="lm")
    d.text((604, top + 298), "제조국 대한민국", font=FONT(SEMI_FONT, 31), fill=(55, 62, 74), anchor="lm")
    d.text((604, top + 346), "(주)엔코스 생산", font=FONT(SEMI_FONT, 31), fill=(55, 62, 74), anchor="lm")
    d.rounded_rectangle((596, top + 408, 1036, top + 456), radius=12, fill=(9, 11, 17, 220))
    d.text((612, top + 432), "제로모공패드 공식 제품 실사", font=FONT(BOLD_FONT, 25), fill=WHITE, anchor="lm")
    c.paste(ov, (0, 0), ov)

    guide = A.load("medicube_counterfeit.png")
    cmp_ = guide.crop((1870, 790, 3601, 1480))
    cw = W
    ch = int(cmp_.height * cw / cmp_.width)
    cmp_ = cmp_.resize((cw, ch), Image.Resampling.LANCZOS)
    c.paste(cmp_, (0, split + (1320 - split - ch) // 2))

    ov2, d2 = overlay()
    d2.line((0, split, W, split), fill=WHITE, width=5)
    A.pill(d2, 52, split + 18, "가품", WHITE, RED, size=38, h=68, pad=24, name=TITLE_FONT)
    d2.rounded_rectangle((52, split + 96, 660, split + 144), radius=12, fill=(9, 11, 17, 225))
    d2.text((68, split + 120), "메디큐브 공식 위조품 안내 자료화면(다른 제품)", font=FONT(BOLD_FONT, 24),
            fill=WHITE, anchor="lm")
    if badge_state is not None:
        s, a = badge_state
        q = q_image()
        qw = max(1, int(round(q.width * s)))
        qh = max(1, int(round(q.height * s)))
        q2 = q.resize((qw, qh), Image.Resampling.BICUBIC)
        if a < 1.0:
            alpha = q2.split()[3].point(lambda p: int(p * a))
            q2.putalpha(alpha)
        cx = 516 + q.width / 2
        cy = (split - 76) + q.height / 2
        ov2.alpha_composite(q2, (int(round(cx - qw / 2)), int(round(cy - qh / 2))))
    c.paste(ov2, (0, 0), ov2)
    A.credit_badge(c, "자료 · medicube 공식몰 · medicube.us", False, maxw=460)
    return c


# ------------------------------------------------------------------ cut 7
_BTN: dict = {}


def button_image() -> Image.Image:
    if "img" not in _BTN:
        b = Image.new("RGBA", (280, 86), (0, 0, 0, 0))
        bd = ImageDraw.Draw(b)
        bd.rounded_rectangle((0, 0, 279, 85), radius=22, fill=(239, 68, 68, 255))
        bd.text((140, 42), "▶  구독", font=FONT(TITLE_FONT, 46), fill=WHITE, anchor="mm")
        _BTN["img"] = b
    return _BTN["img"]


def draw_ending(btn_scale: float = 1.0) -> Image.Image:
    c = Image.new("RGB", (W, H), K)
    top = 215
    big = A.load("medicube_big1.png").crop((80, 600, 1200, 1280))
    bw = 1000
    bh = int(big.height * bw / big.width)
    big = big.resize((bw, bh), Image.Resampling.LANCZOS)
    c.paste(big, ((W - bw) // 2, 350))
    A.gradient_dark(c, (0, 930, W, 1090), "bottom", 200)
    ov, d = overlay()
    d.text((540, 1052), "다음 편에서 또 짚어줄게요", font=FONT(TITLE_FONT, 62), fill=WHITE, anchor="mm",
           stroke_width=2, stroke_fill=WHITE)
    if abs(btn_scale - 1.0) < 1e-6:
        bx, by = 400, 1108
        d.rounded_rectangle((bx, by, bx + 280, by + 86), radius=22, fill=(239, 68, 68, 255))
        d.text((bx + 140, by + 42), "▶  구독", font=FONT(TITLE_FONT, 46), fill=WHITE, anchor="mm")
    else:
        b = button_image()
        bw2 = int(round(b.width * btn_scale))
        bh2 = int(round(b.height * btn_scale))
        b2 = b.resize((bw2, bh2), Image.Resampling.BICUBIC)
        cx, cy = 540, 1108 + 43
        ov.alpha_composite(b2, (int(round(cx - bw2 / 2)), int(round(cy - bh2 / 2))))
    c.paste(ov, (0, 0), ov)
    A.credit_badge(c, "자료 · medicube 공식몰", False)
    A.tag(c, 1232, "제로모공패드 2.0 · 공식 제품 실사")
    return c


# ------------------------------------------------------------------ drawing dispatch
_STATIC: dict = {}


def static_draw(name: str) -> Image.Image:
    if name not in _STATIC:
        if name == "hook":
            _STATIC[name] = draw_hook(0.0)
        elif name == "origin":
            _STATIC[name] = mask_bottom(A.cut2_origin())
        elif name == "instagram_big":
            _STATIC[name] = draw_instagram_big()
        elif name == "canton":
            _STATIC[name] = draw_canton()
        elif name == "unbox":
            _STATIC[name] = draw_unbox()
        elif name == "genuine":
            _STATIC[name] = draw_genuine()
        else:
            raise KeyError(name)
    return _STATIC[name]


def draw_canvas(sub, i, t, p) -> Image.Image:
    name = sub["draw"]
    if name in ("hook", "origin", "instagram_big", "canton", "unbox", "genuine"):
        return static_draw(name)
    if name == "hook_highlight":
        pulse = 0.5 + 0.5 * math.sin(2 * math.pi * 1.2 * (t - 1.5))
        return draw_hook(max(0.0, pulse))
    if name == "evidence_count":
        frac = min(1.0, max(0.0, (t - 8.62) / 0.88))
        frac = frac * frac * (3 - 2 * frac)
        return draw_evidence(int(round(34 * frac)), 0.0)
    if name == "evidence_stats":
        glow = 0.5 + 0.5 * math.sin(2 * math.pi * 1.4 * (t - 9.733) - math.pi / 2)
        return draw_evidence(34, max(0.0, glow))
    if name == "reaction_base":
        return draw_reaction(None)
    if name == "reaction_stamp":
        t0 = 443 / FPS
        q = min(1.0, max(0.0, (t - t0) / 0.26))
        if q <= 0:
            return draw_reaction(None)
        if q < 0.62:
            e = (q / 0.62)
            e = e * e * (3 - 2 * e)
            s = 0.72 + (1.07 - 0.72) * e
        else:
            e = (q - 0.62) / 0.38
            s = 1.07 + (1.0 - 1.07) * e
        if t > t0 + 0.30:
            s *= 1.0 + 0.012 * math.sin(2 * math.pi * 1.2 * (t - t0 - 0.30))
        a = min(1.0, q / 0.35)
        return draw_reaction((s, a))
    if name == "check_qr":
        return draw_check(0.0)
    if name == "check_done":
        reveal = min(1.0, max(0.0, (t - 553 / FPS) / 0.30))
        return draw_check(reveal)
    if name == "question":
        t0 = 639 / FPS
        q = min(1.0, max(0.0, (t - t0) / 0.24))
        if q <= 0:
            return draw_question(None)
        if q < 0.60:
            e = q / 0.60
            e = e * e * (3 - 2 * e)
            s = 0.62 + (1.09 - 0.62) * e
        else:
            e = (q - 0.60) / 0.40
            s = 1.09 + (1.0 - 1.09) * e
        if t > t0 + 0.30:
            s *= 1.0 + 0.012 * math.sin(2 * math.pi * 1.5 * (t - t0 - 0.30))
        a = min(1.0, q / 0.35)
        return draw_question((s, a))
    if name == "ending":
        t0 = 672 / FPS
        s = 1.0 + 0.06 * math.exp(-((t - (t0 + 0.40)) / 0.10) ** 2) \
            + 0.05 * math.exp(-((t - (t0 + 1.00)) / 0.10) ** 2)
        return draw_ending(s)
    raise KeyError(name)


# ------------------------------------------------------------------ compose
_HEAD: dict = {}


def head_for(tl, cut_no: int) -> Image.Image:
    if cut_no not in _HEAD:
        cut = tl["_cuts"][cut_no]
        canvas = Image.new("RGB", (W, H), K)
        A.header(canvas, cut["title_lines"], cut["kicker"], cut["first"])
        _HEAD[cut_no] = canvas
    return _HEAD[cut_no]


def compose(tl, sub, i: int) -> Image.Image:
    t = i / FPS
    cut_no = sub["cut"]
    top = sub["media_top"]
    mh = 1320 - top
    p = progress(sub, i)
    canvas = head_for(tl, cut_no).copy()
    raw = draw_canvas(sub, i, t, p)
    media = raw.crop((0, top, W, 1320))
    z, fx, fy = transform(sub, i)
    if z > 1.0001:
        sw = W / z
        sh = mh / z
        left = min(max(fx * W - sw / 2, 0.0), W - sw)
        ttop = min(max(fy * mh - sh / 2, 0.0), mh - sh)
        media = media.resize((W, mh), Image.Resampling.LANCZOS, box=(left, ttop, left + sw, ttop + sh))
    canvas.paste(media, (0, top))
    if cut_no == 1:
        A.label_box(canvas, (0, 394), "인스타그램 'skincraftfactory' 갈무리", size=24, h=42, right=W - 40)
    A.source_line(canvas, sub["source"])
    lines = caption_lines(tl, i)
    if lines:
        A.caption(canvas, lines)
    return canvas


# ------------------------------------------------------------------ audio
def load_voice() -> np.ndarray:
    rate, x = wavfile.read(VOICE)
    assert rate == 24000 and x.ndim == 1 and x.dtype == np.int16, (rate, x.shape, x.dtype)
    v = resample_poly(x.astype(np.float64) / 32768.0, 2, 1)
    n = round(TOTAL / FPS * SR)
    voice = np.zeros(n)
    voice[: min(n, len(v))] = v[:n]
    return voice


CHORDS = {
    # name: (bass midi, chord tones midi, high tones)
    "Dm": (50, (62, 65, 69, 74, 77)),
    "Bb": (46, (58, 62, 65, 70, 74)),
    "Gm": (43, (55, 58, 62, 67, 70)),
    "A": (45, (57, 61, 64, 69, 73)),
    "F": (41, (57, 60, 65, 69, 72)),
    "G": (43, (55, 59, 62, 67, 71)),
    "D": (50, (57, 62, 66, 69, 74)),
}
PROGRESSION = ["Dm", "Bb", "Dm", "Bb", "Gm", "A", "Dm", "Bb", "F", "G", "A", "D"]


def motif(m):
    """040 호기심·반전 반주 — 120 BPM, 2초 마디 12개. 반복 대신 컷마다 밀도와 음색이 바뀐다."""
    for bar, name in enumerate(PROGRESSION):
        t0 = 2.0 * bar
        root, tones = CHORDS[name]
        if bar < 2:  # 훅: 가볍게
            g = 0.040
            pat = ((0.25, 0), (0.50, 1), (0.75, 2), (1.25, 1), (1.50, 2), (1.75, 3))
            m.pluck(t0, root, 0.62, 0.100, -0.05, 2)
            m.pluck(t0 + 1.0, root, 0.5, 0.072, 0.05, 2)
            m.brush(t0 + 0.5, 0.015)
            m.tick(t0 + 0.75, 1240, 0.020, 0.09, -0.28)
        elif bar < 4:  # 증거 ①
            g = 0.048
            pat = ((0.25, 2), (0.50, 1), (0.75, 3), (1.25, 2), (1.50, 1), (1.75, 2))
            m.pluck(t0, root, 0.62, 0.108, -0.05, 2)
            m.pluck(t0 + 1.0, root, 0.5, 0.08, 0.05, 2)
            m.pluck(t0 + 1.5, root + 7, 0.34, 0.05, 0.1, 2)
            m.brush(t0 + 0.5, 0.018)
            m.brush(t0 + 1.5, 0.013)
            m.tick(t0 + 0.75, 1240, 0.022, 0.09, -0.28)
            m.tick(t0 + 1.75, 990, 0.018, 0.09, 0.28)
        elif bar < 6:  # 증거 ②·반전 직전 긴장
            g = 0.052
            pat = ((0.25, 0), (0.50, 2), (0.75, 1), (1.00, 3), (1.50, 2), (1.75, 4))
            m.pluck(t0, root, 0.55, 0.118, -0.05, 2)
            m.pluck(t0 + 1.0, root, 0.5, 0.086, 0.05, 2)
            m.brush(t0 + 0.5, 0.02)
            m.brush(t0 + 1.5, 0.016)
            m.tick(t0 + 0.75, 1180, 0.024, 0.09, -0.3)
            m.tick(t0 + 1.75, 1040, 0.02, 0.09, 0.3)
        elif bar < 8:  # 반전: 조금 더 또렷하게
            g = 0.050
            pat = ((0.25, 1), (0.50, 3), (0.75, 2), (1.25, 3), (1.50, 1), (1.75, 2))
            m.pluck(t0, root, 0.6, 0.112, -0.05, 2)
            m.pluck(t0 + 1.0, root, 0.5, 0.082, 0.05, 2)
            m.brush(t0 + 0.5, 0.019)
            m.brush(t0 + 1.5, 0.014)
            m.tick(t0 + 0.75, 1220, 0.021, 0.09, -0.28)
        elif bar < 10:  # 정품 확인: 밝게
            g = 0.054
            pat = ((0.25, 2), (0.50, 4), (0.75, 3), (1.00, 4), (1.50, 2), (1.75, 1))
            m.pluck(t0, root, 0.62, 0.112, -0.05, 2)
            m.pluck(t0 + 1.0, root, 0.5, 0.084, 0.05, 2)
            m.pluck(t0 + 1.5, root + 7, 0.34, 0.05, 0.1, 2)
            m.brush(t0 + 0.5, 0.02)
            m.brush(t0 + 1.5, 0.015)
            m.tick(t0 + 0.75, 1320, 0.022, 0.09, -0.28)
            m.bell(t0 + 0.25, tones[4] + 12, 0.45, 0.020, 0.2)
        elif bar == 10:  # 질문: 숨을 고르듯 성기게
            g = 0.044
            pat = ((0.5, 1), (1.0, 2), (1.5, 3))
            m.pluck(t0, root, 0.62, 0.104, -0.05, 2)
            m.pluck(t0 + 1.0, root, 0.55, 0.082, 0.05, 2)
            m.brush(t0 + 1.5, 0.016)
        else:  # 엔딩: 밝은 D 코드로 닫기
            g = 0.056
            pat = ((0.20, 0), (0.40, 1), (0.60, 2), (0.80, 3), (1.00, 4), (1.20, 3), (1.40, 2))
            m.pluck(t0, root, 0.66, 0.116, -0.05, 2)
            m.pluck(t0 + 0.5, root + 7, 0.45, 0.07, 0.05, 2)
            m.brush(t0 + 1.5, 0.016)
        for j, (dt, idx) in enumerate(pat):
            m.pluck(t0 + dt, tones[idx], 0.40 if j % 2 else 0.50, g, (-1) ** j * 0.22, 0 if idx < 3 else 1)
    # 컷 경계의 종소리 포인트
    m.bell(0.06, 74, 0.55, 0.028, 0.0)
    m.bell(3.70, 70, 0.45, 0.020, 0.12)
    m.bell(8.56, 74, 0.50, 0.026, -0.15)
    m.bell(11.38, 69, 0.55, 0.028, 0.18)
    m.bell(17.03, 81, 0.55, 0.034, -0.18)
    m.bell(17.15, 86, 0.45, 0.026, 0.18)
    m.bell(19.69, 76, 0.45, 0.022, 0.0)
    m.bell(22.43, 78, 0.62, 0.032, -0.12)
    m.bell(22.56, 81, 0.62, 0.027, 0.12)
    m.bell(22.69, 86, 0.62, 0.026, 0.0)


def effects(f):
    # 3a 타일 차오름
    for k, tt in enumerate((8.68, 8.90, 9.12, 9.34)):
        f.tick(tt, 840 + 70 * k, 0.028, 0.09, -0.25 + 0.17 * k, 0.35)
    # 전환·강조
    f.tick(0.02, 1320, 0.032, 0.14, 0.0, 0.3)
    f.tick(1.50, 990, 0.028, 0.11, 0.25)
    f.sw(5.58, 0.14, 0.013, 700, 4500, 0.15)
    f.sw(6.87, 0.16, 0.013, 520, 3800, 0.18)
    f.sw(8.55, 0.16, 0.014, 500, 3900, -0.2)
    f.sw(11.30, 0.22, 0.020, 420, 3600, -0.15)
    f.tick(13.18, 700, 0.028, 0.12, -0.2)
    f.sw(16.93, 0.20, 0.017, 600, 4200, 0.15)
    f.sw(22.32, 0.20, 0.015, 500, 4000, 0.0)
    # 도장·체크·배지
    t0 = 443 / FPS
    f.thud(t0 + 0.06, 0.15)
    f.slide(t0, 340, 95, 0.15, 0.10)
    f.crisp(t0 + 0.03, 0.032, 0.09)
    t1 = 553 / FPS
    f.bell(t1 + 0.04, 86, 0.42, 0.055, 0.18)
    f.bell(t1 + 0.125, 90, 0.38, 0.042, -0.18)
    f.tick(t1 + 0.035, 880, 0.05, 0.12, 0.0)
    t2 = 639 / FPS
    f.slide(t2, 540, 180, 0.12, 0.055, 0.12)
    f.tick(t2 + 0.02, 760, 0.055, 0.16, 0.1)


def build_mix() -> dict:
    voice = load_voice()
    n = len(voice)
    vr = float(np.sqrt(np.mean(voice ** 2)))
    music = np.zeros((n, 2))
    motif(S.instruments(music, 40))
    mr = float(np.sqrt(np.mean(music ** 2)))
    rel = 10 ** (-19 / 20)  # 반주 −19 dB(해설 대비) 기준
    gain = vr * rel / max(mr, 1e-9)
    env = np.sqrt(np.maximum(0.0, uniform_filter1d(voice ** 2, int(SR * 0.101))))
    duck = 10 ** (-7 / 20 * np.clip(env / 0.102, 0, 1))  # 발화 시 최대 −7 dB
    music = music * gain * duck[:, None]
    fin = int(0.25 * SR)
    music[:fin] *= np.linspace(0, 1, fin)[:, None]
    fout = int(0.60 * SR)
    music[-fout:] *= np.linspace(1, 0, fout)[:, None]
    fx = np.zeros((n, 2))
    effects(S.instruments(fx, 41))
    mix = np.repeat(voice[:, None], 2, axis=1) + music + fx
    return dict(voice=voice, music=music, fx=fx, mix=mix, voice_rms=vr,
                voice_lufs_approx=20 * math.log10(vr), music_gain_db=20 * math.log10(gain))


def wav_float(path: Path, x: np.ndarray) -> None:
    wavfile.write(str(path), SR, x.astype(np.float32))


def ebur128(path: Path) -> dict:
    out = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    ).stderr
    tail = out[out.rfind("Integrated loudness"):]
    i_match = re.search(r"I:\s+(-?[\d.]+)\s+LUFS", tail)
    tp_match = re.search(r"Peak:\s+(-?[\d.]+)\s+dBFS", tail)
    lra_match = re.search(r"LRA:\s+(-?[\d.]+)\s+LU", tail)
    if not (i_match and tp_match):
        raise RuntimeError("ebur128 측정 실패")
    return dict(integrated_lufs=float(i_match.group(1)), true_peak_dbtp=float(tp_match.group(1)),
                lra=float(lra_match.group(1)) if lra_match else None)


def measure_file(path: Path) -> dict:
    info = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=index,codec_type,codec_name,width,height,avg_frame_rate,nb_frames,duration,sample_rate,channels,pix_fmt:format=size,duration,bit_rate",
         "-of", "json", str(path)]))
    return info


def master(raw: Path, out: Path, ceiling_dbfs: float, gain_db: float) -> tuple[float, dict]:
    limit = 10 ** (ceiling_dbfs / 20)
    for _ in range(6):
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af",
             f"volume={gain_db:.2f}dB,alimiter=limit={limit:.5f}:attack=5:release=50:level=disabled",
             "-c:a", "pcm_s16le", "-ar", str(SR), str(out)], check=True)
        m = ebur128(out)
        if abs(m["integrated_lufs"] - TARGET_LUFS) <= 0.05:
            break
        gain_db += TARGET_LUFS - m["integrated_lufs"]
    return gain_db, m


# ------------------------------------------------------------------ render
def render_frames(tl: dict, dest: Path, crf: int = CRF, maxrate: str = MAXRATE, progress_cb=None) -> None:
    video_only = dest / VIDEO_ONLY
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-c:v", "libx264", "-profile:v", "high", "-level", "4.1", "-preset", "medium",
        "-crf", str(crf), "-maxrate", maxrate, "-bufsize", BUFSIZE, "-g", "60", "-bf", "2",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-an", str(video_only),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    trans = tl["_trans"]
    for i in range(TOTAL):
        window = None
        for b, half in trans.items():
            if b - half <= i < b + half:
                window = (b, half)
                break
        if window is None:
            frame = compose(tl, sub_at(tl, i), i)
        else:
            b, half = window
            a = (i - (b - half) + 0.5) / (2 * half)
            fa = compose(tl, sub_ending(tl, b), i)
            fb = compose(tl, sub_starting(tl, b), i)
            frame = Image.blend(fa, fb, a)
        proc.stdin.write(frame.tobytes())
        if progress_cb and i % 60 == 0:
            progress_cb(i)
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError("ffmpeg 비디오 인코딩 실패")


def mux(video_only: Path, audio_wav: Path, out: Path) -> None:
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(video_only), "-i", str(audio_wav),
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
         "-af", f"atrim=0:{TOTAL / FPS:.6f},asetpts=N/SR/TB",
         "-c:a", "aac", "-ar", str(SR), "-ac", "2", "-b:a", AUDIO_BITRATE,
         "-movflags", "+faststart", "-shortest", str(out)], check=True)


def main() -> None:
    dest = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else (REPO / "work" / "040_4b_final")
    dest.mkdir(parents=True, exist_ok=True)
    tl = load_timeline()
    assert sha256(HERE / tl["story"]) == tl["story_sha256"]
    assert sha256(VOICE) == tl["voice_sha256"], VOICE

    # 1) 음성 믹스 (원음 + 반주 덕킹 + 효과음)
    parts = build_mix()
    raw = dest / "mix_raw.wav"
    wav_float(raw, parts["mix"])
    wav_float(dest / "voice_stem.wav", np.repeat(parts["voice"][:, None], 2, axis=1))
    wav_float(dest / "music_stem.wav", parts["music"])
    wav_float(dest / "fx_stem.wav", parts["fx"])
    raw_m = ebur128(raw)
    gain_db = TARGET_LUFS - raw_m["integrated_lufs"]
    ceiling = -1.9
    mix_wav = dest / MIX_WAV
    gain_db, mix_m = master(raw, mix_wav, ceiling, gain_db)
    print("음성 믹스:", {"raw": raw_m, "mastered": mix_m, "gain_db": round(gain_db, 2), "ceiling": ceiling}, flush=True)

    # 2) 영상 프레임 → H.264 (용량 확인 후 필요하면 CRF 조정)
    crf, maxrate = CRF, MAXRATE
    for attempt in range(5):
        render_frames(tl, dest, crf, maxrate)
        size_mb = (dest / VIDEO_ONLY).stat().st_size / 1e6
        print(f"비디오 인코딩 시도 {attempt + 1}: CRF={crf} MAXRATE={maxrate} → {size_mb:.2f} MB", flush=True)
        if size_mb <= TARGET_SIZE_MB - 0.6:
            break
        crf += 1
        if crf >= 21:
            maxrate = "6800k"
    # 3) 영상+음성 합성, 최종 MP4 음량·피크 재측정 후 필요하면 음량만 다시 맞춰 재합성
    film = dest / FILM
    for attempt in range(4):
        mux(dest / VIDEO_ONLY, mix_wav, film)
        final = ebur128(film)
        size = film.stat().st_size
        ok_i = abs(final["integrated_lufs"] - TARGET_LUFS) <= 0.15
        ok_tp = final["true_peak_dbtp"] <= MAX_TP
        ok_sz = size <= MAX_SIZE_MB * 1e6
        print(f"최종 합성 시도 {attempt + 1}: {final} · {size / 1e6:.2f} MB", flush=True)
        if ok_i and ok_tp and ok_sz:
            break
        if not ok_sz:
            # 영상만 더 압축
            crf = max(crf + 1, 22)
            render_frames(tl, dest, crf, maxrate)
        if not ok_tp:
            ceiling -= 0.3
            gain_db, mix_m = master(raw, mix_wav, ceiling, gain_db)
        elif not ok_i:
            gain_db += TARGET_LUFS - final["integrated_lufs"]
            gain_db, mix_m = master(raw, mix_wav, ceiling, gain_db)
    write_json(dest / "mix_info.json", {
        "voice_source": str(VOICE), "voice_sha256": sha256(VOICE),
        "voice_rms_dbfs": round(20 * math.log10(parts["voice_rms"]), 2),
        "music_gain_db_rel_voice": round(parts["music_gain_db"], 2),
        "music_relative_db": -19.0, "voice_duck_db": 7.0,
        "master_gain_db": round(gain_db, 2), "limiter_ceiling_dbfs": round(ceiling, 2),
        "raw": raw_m, "mastered_wav": mix_m, "final_mp4": ebur128(film),
    })
    print("렌더 완료:", film, flush=True)


if __name__ == "__main__":
    main()
