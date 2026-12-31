"""Gate 4A: Independent transparent layers & 4 key 1080x1920 stills for 034_심리적가성비 (Mode B)."""
import hashlib
import json
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
BASE = Path(__file__).resolve().parent
LAYERS_DIR = BASE / "layers"
STILLS_DIR = BASE / "stills_4a"
LAYERS_DIR.mkdir(parents=True, exist_ok=True)
STILLS_DIR.mkdir(parents=True, exist_ok=True)

# Mode B Warm Editorial Palette
PAPER = (250, 245, 234, 255)
INK = (34, 29, 26, 255)
BLUSH = (242, 162, 148, 210)
TERRACOTTA = (224, 96, 68, 255)
MUSTARD = (244, 198, 72, 255)
MUSTARD_SOFT = (249, 224, 134, 255)
DENIM = (72, 118, 168, 255)
TEAL = (78, 152, 138, 255)
CORAL = (236, 114, 96, 255)
GINGER = (242, 168, 86, 255)
GINGER_STRIPE = (212, 124, 46, 255)
WHITE = (255, 253, 248, 255)
WOOD = (226, 206, 178, 255)
WOOD_LINE = (182, 156, 124, 255)
GOLD = (245, 202, 78, 255)
GOLD_DARK = (198, 148, 36, 255)


def get_font(size, bold=True):
    candidates = [
        "/workspace/yjd-geunbon/work/fonts/Jua-Regular.ttf" if bold else "/workspace/yjd-geunbon/work/fonts/Gaegu-Bold.ttf",
        "/workspace/yjd-geunbon/work/fonts/Gaegu-Bold.ttf",
        "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def jitter_pts(pts, amp=2.2, seed=42):
    rng = random.Random(seed)
    out = []
    for x, y in pts:
        out.append((x + rng.uniform(-amp, amp), y + rng.uniform(-amp, amp)))
    return out


def draw_ink_poly(draw, pts, fill=None, outline=INK, width=9, seed=42, amp=2.0):
    jpts = jitter_pts(pts, amp=amp, seed=seed)
    if fill:
        draw.polygon(jpts, fill=fill)
    if outline:
        draw.line(jpts + [jpts[0]], fill=outline, width=width, joint="curve")


def draw_ink_ellipse(draw, bbox, fill=None, outline=INK, width=9, seed=11, steps=28):
    x0, y0, x1, y1 = bbox
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    pts = []
    for i in range(steps):
        a = 2 * math.pi * i / steps
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    draw_ink_poly(draw, pts, fill=fill, outline=outline, width=width, seed=seed, amp=1.8)


def draw_ink_roundrect(draw, bbox, r=32, fill=None, outline=INK, width=9, seed=7):
    x0, y0, x1, y1 = bbox
    if fill:
        draw.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=fill)
    if outline:
        draw.rounded_rectangle([x0, y0, x1, y1], radius=r, outline=outline, width=width)


def make_paper_bg(name, table_y=1240, accent="desk"):
    img = Image.new("RGBA", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    rng = random.Random(101)
    # Subtle warm paper grain dots
    for _ in range(420):
        px = rng.randint(0, W - 1)
        py = rng.randint(0, H - 1)
        d.ellipse([px, py, px + 3, py + 3], fill=(228, 218, 200, 120))
    if accent == "desk":
        # Wooden desk / counter in middle-bottom
        draw_ink_poly(d, [(-10, table_y), (W + 10, table_y - 12), (W + 10, H + 10), (-10, H + 10)],
                      fill=WOOD, outline=INK, width=9, seed=3, amp=2.5)
        for yline in (table_y + 90, table_y + 230):
            d.line([(20, yline), (W - 20, yline - 6)], fill=WOOD_LINE, width=4)
    elif accent == "split":
        # Vertical hand-drawn divider for 02_evidence
        d.line([(W // 2 - 4, 270), (W // 2 + 4, 1380)], fill=(195, 182, 162, 220), width=6)
        draw_ink_poly(d, [(-10, 1360), (W + 10, 1360), (W + 10, H + 10), (-10, H + 10)],
                      fill=(242, 234, 218, 255), outline=INK, width=7, seed=9, amp=2.0)
    elif accent == "focus":
        # Soft mustard spotlight circle behind center
        d.ellipse([180, 440, 860, 1120], fill=(252, 240, 200, 180))
        draw_ink_poly(d, [(-10, table_y), (W + 10, table_y), (W + 10, H + 10), (-10, H + 10)],
                      fill=WOOD, outline=INK, width=9, seed=19, amp=2.2)
    path = LAYERS_DIR / f"{name}.png"
    img.save(path)
    return path


def make_ttakji(variant="tremble"):
    """Receipt character 딱지 (curled top, angry/shocked brow, barcode, pencil/hand)."""
    img = Image.new("RGBA", (540, 680), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Receipt jagged body
    body = [
        (140, 130), (395, 130), (402, 505),
        (372, 485), (344, 512), (312, 484), (282, 512),
        (252, 484), (222, 512), (192, 484), (156, 510), (138, 486)
    ]
    draw_ink_poly(d, body, fill=WHITE, outline=INK, width=10, seed=21, amp=2.0)
    # Curled top roll
    draw_ink_roundrect(d, (132, 84, 412, 152), r=28, fill=(244, 239, 228, 255), outline=INK, width=10)
    d.arc([356, 86, 412, 150], start=270, end=90, fill=INK, width=9)

    # Eyes & expression
    if variant == "tremble":
        # Sweating nervous eyes looking down-left at 500 won coin
        d.ellipse([212, 232, 236, 258], fill=INK)
        d.ellipse([306, 232, 330, 258], fill=INK)
        d.line([(198, 212), (242, 224)], fill=INK, width=8)
        d.line([(344, 212), (298, 224)], fill=INK, width=8)
        # Wavy nervous mouth
        d.line([(250, 290), (266, 282), (282, 292), (298, 284)], fill=INK, width=7)
        # Sweat drop
        draw_ink_poly(d, [(416, 178), (434, 212), (416, 228), (398, 212)], fill=(140, 200, 240, 255), outline=INK, width=6)
    else:
        # Confident / sharp brow
        d.ellipse([212, 228, 236, 254], fill=INK)
        d.ellipse([306, 228, 330, 254], fill=INK)
        d.line([(198, 214), (244, 214)], fill=INK, width=8)
        d.line([(300, 214), (344, 214)], fill=INK, width=8)
        d.line([(256, 286), (294, 286)], fill=INK, width=7)

    # Receipt lines & barcode
    d.line([(190, 344), (345, 344)], fill=INK, width=7)
    d.line([(190, 372), (310, 372)], fill=INK, width=7)
    for bx, bw in [(188, 6), (204, 10), (224, 5), (240, 12), (262, 6), (280, 9), (300, 5), (318, 10), (338, 6)]:
        d.rectangle([bx, 404, bx + bw, 456], fill=INK)

    # Legs (match-stick + shoes)
    d.line([(225, 504), (220, 575), (195, 582)], fill=INK, width=9)
    d.line([(312, 504), (318, 575), (345, 582)], fill=INK, width=9)

    # Separate arm pose (reaching out left for 500w / right for 100k card)
    if variant == "tremble":
        # Left trembling arm holding coin spot, right arm raised
        d.line([(142, 310), (74, 340), (54, 326)], fill=INK, width=9)
        d.line([(398, 310), (464, 272), (488, 286)], fill=INK, width=9)
    path = LAYERS_DIR / f"char_ttakji_{variant}.png"
    img.save(path)
    return path


def make_deopseok(variant="happy"):
    """Ginger striped cat 덥석 (teal shirt, blush, star eyes or happy eyes)."""
    img = Image.new("RGBA", (540, 620), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Tail
    draw_ink_poly(d, [(360, 420), (455, 360), (476, 378), (456, 412), (370, 455)], fill=GINGER, outline=INK, width=9, seed=31)
    # Body (teal shirt)
    draw_ink_ellipse(d, (165, 330, 365, 505), fill=TEAL, outline=INK, width=10, seed=32)
    # Legs
    draw_ink_ellipse(d, (186, 468, 246, 560), fill=GINGER, outline=INK, width=9, seed=33)
    draw_ink_ellipse(d, (284, 468, 344, 560), fill=GINGER, outline=INK, width=9, seed=34)

    # Ears
    draw_ink_poly(d, [(135, 195), (125, 92), (210, 145)], fill=GINGER, outline=INK, width=10, seed=35)
    draw_ink_poly(d, [(395, 195), (405, 92), (320, 145)], fill=GINGER, outline=INK, width=10, seed=36)
    # Head
    draw_ink_ellipse(d, (110, 125, 420, 365), fill=GINGER, outline=INK, width=10, seed=37)
    # Forehead stripes
    for sx in (242, 265, 288):
        d.line([(sx, 134), (sx, 168)], fill=GINGER_STRIPE, width=8)
    # Blush
    d.ellipse([146, 268, 194, 298], fill=BLUSH)
    d.ellipse([336, 268, 384, 298], fill=BLUSH)

    if variant == "stars":
        # Star eyes
        for cx, cy in [(202, 238), (328, 238)]:
            d.ellipse([cx - 32, cy - 32, cx + 32, cy + 32], fill=INK)
            d.polygon([(cx, cy - 22), (cx + 7, cy - 7), (cx + 22, cy), (cx + 7, cy + 7),
                       (cx, cy + 22), (cx - 7, cy + 7), (cx - 22, cy), (cx - 7, cy - 7)], fill=WHITE)
        draw_ink_poly(d, [(248, 268), (282, 268), (265, 306)], fill=TERRACOTTA, outline=INK, width=7)
    else:
        # Dot eyes + happy mouth
        d.ellipse([190, 224, 214, 250], fill=INK)
        d.ellipse([316, 224, 340, 250], fill=INK)
        d.arc([244, 266, 286, 298], start=0, end=180, fill=INK, width=7)

    # Arms
    draw_ink_ellipse(d, (112, 345, 188, 422), fill=TEAL, outline=INK, width=9, seed=38)
    draw_ink_ellipse(d, (342, 345, 418, 422), fill=TEAL, outline=INK, width=9, seed=39)
    path = LAYERS_DIR / f"char_deopseok_{variant}.png"
    img.save(path)
    return path


def make_waekong(variant="focus"):
    """White round 왜콩 (3 head sprouts, red/cream striped shirt, dot eyes, blush)."""
    img = Image.new("RGBA", (540, 620), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Legs
    draw_ink_ellipse(d, (192, 470, 248, 558), fill=WHITE, outline=INK, width=9, seed=41)
    draw_ink_ellipse(d, (286, 470, 342, 558), fill=WHITE, outline=INK, width=9, seed=42)
    # Striped shirt body
    draw_ink_ellipse(d, (168, 336, 368, 495), fill=WHITE, outline=INK, width=10, seed=43)
    for sy in (368, 408, 448):
        d.rectangle([182, sy, 354, sy + 18], fill=TERRACOTTA)
    draw_ink_ellipse(d, (168, 336, 368, 495), fill=None, outline=INK, width=10, seed=43)

    # Head sprouts (3 strands)
    d.line([(265, 125), (246, 78)], fill=INK, width=7)
    d.line([(272, 125), (274, 70)], fill=INK, width=7)
    d.line([(280, 125), (304, 82)], fill=INK, width=7)
    # Head
    draw_ink_ellipse(d, (124, 120, 412, 356), fill=WHITE, outline=INK, width=10, seed=44)
    # Blush
    d.ellipse([156, 266, 202, 294], fill=BLUSH)
    d.ellipse([334, 266, 380, 294], fill=BLUSH)

    if variant == "focus":
        # Determined dot eyes + small o mouth
        d.ellipse([212, 224, 232, 248], fill=INK)
        d.ellipse([304, 224, 324, 248], fill=INK)
        d.ellipse([256, 272, 280, 294], fill=TERRACOTTA, outline=INK, width=6)
    else:
        # Gentle smile + warm eyes (for ending)
        d.arc([198, 222, 236, 250], start=180, end=360, fill=INK, width=7)
        d.arc([298, 222, 336, 250], start=180, end=360, fill=INK, width=7)
        d.arc([248, 266, 288, 294], start=0, end=180, fill=INK, width=7)

    # Arms (striped sleeves + white paws)
    draw_ink_ellipse(d, (118, 345, 192, 418), fill=WHITE, outline=INK, width=9, seed=45)
    draw_ink_ellipse(d, (344, 345, 418, 418), fill=WHITE, outline=INK, width=9, seed=46)
    path = LAYERS_DIR / f"char_waekong_{variant}.png"
    img.save(path)
    return path


def make_props():
    f_big = get_font(44, bold=True)
    f_med = get_font(34, bold=True)
    f_sm = get_font(26, bold=True)

    # 1. 500 won coin
    coin = Image.new("RGBA", (240, 240), (0, 0, 0, 0))
    dc = ImageDraw.Draw(coin)
    draw_ink_ellipse(dc, (24, 24, 216, 216), fill=(224, 228, 232, 255), outline=INK, width=9, seed=51)
    draw_ink_ellipse(dc, (42, 42, 198, 198), fill=None, outline=(140, 146, 154, 255), width=4, seed=52)
    dc.text((120, 120), "500", font=get_font(56, True), fill=INK, anchor="mm")
    coin.save(LAYERS_DIR / "prop_coin500.png")

    # 2. 100k Credit Card
    card = Image.new("RGBA", (360, 240), (0, 0, 0, 0))
    dk = ImageDraw.Draw(card)
    draw_ink_roundrect(dk, (20, 24, 340, 216), r=26, fill=DENIM, outline=INK, width=9)
    draw_ink_roundrect(dk, (52, 66, 114, 114), r=10, fill=GOLD, outline=INK, width=5)
    dk.text((205, 155), "10만 원", font=f_big, fill=WHITE, anchor="mm")
    card.save(LAYERS_DIR / "prop_card100k.png")

    # 3. Lunchbox (도시락통)
    lunch = Image.new("RGBA", (340, 260), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lunch)
    draw_ink_roundrect(dl, (30, 50, 310, 225), r=28, fill=(246, 236, 214, 255), outline=INK, width=9)
    draw_ink_roundrect(dl, (48, 70, 174, 206), r=18, fill=WHITE, outline=INK, width=6)
    draw_ink_roundrect(dl, (186, 70, 292, 134), r=16, fill=MUSTARD_SOFT, outline=INK, width=6)
    draw_ink_roundrect(dl, (186, 144, 292, 206), r=16, fill=CORAL, outline=INK, width=6)
    dl.text((170, 26), "점심 도시락", font=f_sm, fill=INK, anchor="mm")
    lunch.save(LAYERS_DIR / "prop_lunchbox.png")

    # 4. Fine Dining & Dog Perfume (딱 하나)
    lux = Image.new("RGBA", (360, 280), (0, 0, 0, 0))
    dx = ImageDraw.Draw(lux)
    draw_ink_ellipse(dx, (30, 80, 210, 245), fill=WHITE, outline=INK, width=8, seed=61)
    draw_ink_ellipse(dx, (62, 108, 178, 216), fill=TERRACOTTA, outline=INK, width=5, seed=62)
    # Perfume bottle
    draw_ink_roundrect(dx, (220, 100, 326, 236), r=20, fill=GOLD_DARK, outline=INK, width=8)
    draw_ink_roundrect(dx, (250, 58, 296, 102), r=8, fill=INK, outline=INK, width=4)
    dx.text((273, 170), "명품", font=f_sm, fill=WHITE, anchor="mm")
    dx.text((180, 30), "저녁 & 딱 하나", font=f_sm, fill=TERRACOTTA, anchor="mm")
    lux.save(LAYERS_DIR / "prop_luxury.png")

    # 5. '딱 하나' Box (for 03_reaction)
    box = Image.new("RGBA", (380, 300), (0, 0, 0, 0))
    db = ImageDraw.Draw(box)
    draw_ink_roundrect(db, (34, 62, 346, 266), r=28, fill=MUSTARD, outline=INK, width=10)
    draw_ink_roundrect(db, (22, 38, 358, 92), r=18, fill=TERRACOTTA, outline=INK, width=9)
    db.text((190, 176), "딱 하나", font=get_font(56, True), fill=INK, anchor="mm")
    box.save(LAYERS_DIR / "prop_one_box.png")

    # 6. Stamp [요즘왜떠 도감 #034]
    stamp = Image.new("RGBA", (340, 120), (0, 0, 0, 0))
    ds = ImageDraw.Draw(stamp)
    draw_ink_roundrect(ds, (10, 10, 330, 110), r=18, fill=(255, 250, 240, 235), outline=TERRACOTTA, width=7)
    ds.text((170, 60), "요즘왜떠 도감 #034", font=get_font(28, True), fill=TERRACOTTA, anchor="mm")
    stamp.save(LAYERS_DIR / "prop_stamp034.png")


def add_top_header(img, tag, headline, sub=""):
    d = ImageDraw.Draw(img)
    f_tag = get_font(30, True)
    f_head = get_font(54, True)
    f_sub = get_font(32, True)
    # Top pill tag
    draw_ink_roundrect(d, (72, 130, 390, 194), r=26, fill=MUSTARD, outline=INK, width=6)
    d.text((231, 162), tag, font=f_tag, fill=INK, anchor="mm")
    # Two-line clean headline (safe from right UI > 890)
    d.text((76, 234), headline, font=f_head, fill=INK, anchor="la")
    if sub:
        d.text((76, 308), sub, font=f_sub, fill=TERRACOTTA, anchor="la")


def compose_stills():
    bg_desk = make_paper_bg("bg_desk", table_y=1210, accent="desk")
    bg_split = make_paper_bg("bg_split", accent="split")
    bg_focus = make_paper_bg("bg_focus", table_y=1240, accent="focus")

    ttakji_t = make_ttakji("tremble")
    deop_s = make_deopseok("stars")
    deop_h = make_deopseok("happy")
    wae_f = make_waekong("focus")
    wae_w = make_waekong("warm")
    make_props()

    coin = Image.open(LAYERS_DIR / "prop_coin500.png")
    card = Image.open(LAYERS_DIR / "prop_card100k.png")
    lunch = Image.open(LAYERS_DIR / "prop_lunchbox.png")
    lux = Image.open(LAYERS_DIR / "prop_luxury.png")
    box = Image.open(LAYERS_DIR / "prop_one_box.png")
    stamp = Image.open(LAYERS_DIR / "prop_stamp034.png")

    # 01_hook.png: 딱지 trembling at 500 won vs 10만 원 1초 결제
    s1 = Image.open(bg_desk).copy()
    add_top_header(s1, "01 - 훅 (위화감)", "점심 500원엔 떨리고", "딱 하나엔 10만 원 1초 결제")
    s1.alpha_composite(Image.open(ttakji_t), (210, 560))
    s1.alpha_composite(coin.resize((210, 210)), (38, 885))
    s1.alpha_composite(card.resize((324, 216)), (662, 865))
    d1 = ImageDraw.Draw(s1)
    d1.text((145, 1140), "덜덜...", font=get_font(40, False), fill=DENIM, anchor="mm")
    d1.text((824, 1130), "1초 긁음!", font=get_font(40, True), fill=TERRACOTTA, anchor="mm")
    s1.convert("RGB").save(STILLS_DIR / "01_hook.png", format="PNG")

    # 02_evidence.png: 도시락(가성비 84.4%) vs 파인다이닝·명품(47.3%)
    s2 = Image.open(bg_split).copy()
    add_top_header(s2, "02 - 증거 (수치)", "열에 여덟은 가성비,", "절반은 고가 브랜드 인정")
    s2.alpha_composite(lunch, (95, 510))
    s2.alpha_composite(lux, (550, 495))
    s2.alpha_composite(Image.open(wae_f).resize((390, 448)), (60, 880))
    s2.alpha_composite(Image.open(deop_s).resize((390, 448)), (535, 880))
    d2 = ImageDraw.Draw(s2)
    draw_ink_roundrect(d2, (82, 1385, 460, 1465), r=20, fill=WHITE, outline=INK, width=6)
    d2.text((271, 1425), "가성비 중시 84.4%", font=get_font(30, True), fill=INK, anchor="mm")
    draw_ink_roundrect(d2, (520, 1385, 885, 1465), r=20, fill=MUSTARD_SOFT, outline=INK, width=6)
    d2.text((702, 1425), "경제력 인정 47.3%", font=get_font(30, True), fill=TERRACOTTA, anchor="mm")
    s2.convert("RGB").save(STILLS_DIR / "02_evidence.png", format="PNG")

    # 03_reaction.png: 왜콩이 나머지를 깎아 '딱 하나' 상자에 몰아 쌓기
    s3 = Image.open(bg_focus).copy()
    add_top_header(s3, "03 - 반전 (심리)", "돈이 없는 게 아니라", "'딱 하나'에 몰아 쓰는 중")
    s3.alpha_composite(Image.open(wae_f), (120, 620))
    s3.alpha_composite(box, (520, 890))
    d3 = ImageDraw.Draw(s3)
    d3.text((710, 830), "나머지 깎기!", font=get_font(36, True), fill=TERRACOTTA, anchor="mm")
    s3.convert("RGB").save(STILLS_DIR / "03_reaction.png", format="PNG")

    # 04_ending.png: 반루프 여운 + 도감 도장 #034
    s4 = Image.open(bg_desk).copy()
    add_top_header(s4, "04 - 여운 (질문)", "오늘 점심 아껴서", "지키고 싶은 '딱 하나'는?")
    s4.alpha_composite(Image.open(wae_w), (140, 565))
    s4.alpha_composite(Image.open(deop_h).resize((380, 436)), (530, 720))
    s4.alpha_composite(lunch.resize((270, 206)), (200, 1218))
    s4.alpha_composite(stamp, (520, 1235))
    s4.convert("RGB").save(STILLS_DIR / "04_ending.png", format="PNG")


def write_manifest():
    def sha(p):
        h = hashlib.sha256()
        h.update(Path(p).read_bytes())
        return h.hexdigest()

    story_path = BASE / "story_v2.json"
    manifest = {
        "mode": "B",
        "reviewer": "",
        "approved": False,
        "story_sha256": sha(story_path),
        "voice_pcm_sha256": "",
        "stills": {
            "hook": {"file": "01_hook.png", "sha256": sha(STILLS_DIR / "01_hook.png")},
            "evidence": {"file": "02_evidence.png", "sha256": sha(STILLS_DIR / "02_evidence.png")},
            "reaction": {"file": "03_reaction.png", "sha256": sha(STILLS_DIR / "03_reaction.png")},
            "ending": {"file": "04_ending.png", "sha256": sha(STILLS_DIR / "04_ending.png")},
        },
    }
    (STILLS_DIR / "still_review_v1.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    compose_stills()
    write_manifest()
    print("4A layers & 4 stills generated cleanly.")
