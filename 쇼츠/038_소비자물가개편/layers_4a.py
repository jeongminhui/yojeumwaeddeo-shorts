"""038의 13개 대표 포즈와 4A 검수 자료만 생성한다.

저장소 루트에서 python -B 쇼츠/038_소비자물가개편/layers_4a.py work/038-proof
독립 PNG도 필요하면 --layers를 붙인다. 기존 검수 기록은 덮어쓰지 않는다.
"""

import argparse
import hashlib
import json
from pathlib import Path

import props as p
from drawing import (
    NAVY,
    RED,
    SIZE,
    TEAL,
    P,
    Pose,
    W,
    actor,
    box,
    burst,
    composite,
    glints,
    grain,
    heading,
    images,
    kitchen,
    layer,
    ln,
    mitten,
    parts,
    poly,
    register,
    reset,
    shadow,
    sleeve,
    source,
    table,
    tag,
    txt,
)
from PIL import Image
from timeline import (
    CUTS,
    FPS,
    HERE,
    ITEMS,
    KEYS,
    PLAN,
    QUESTION,
    START,
    STORY,
    WAV,
    caption,
    check_timing,
    still_review,
)
from timeline import ink as k


def inspector():
    kitchen()
    roll = Pose(210, 326, 1.05, -6)
    actor("roll", roll, "hmm", 5)
    table()
    bill = Pose(223, 562, 1.28, -6)
    pen = Pose(*bill.point(-36, -25), 1.12, -49)
    lens = Pose(*roll.point(51, 2), 1.18, -30)
    left, right = pen.point(0, -68), lens.point(0, 94)
    sleeve("roll", "L", roll.point(-86, 54), left)
    sleeve("roll", "R", roll.point(84, 24), right)
    p.statement(bill, 1)
    p.pencil(pen)
    p.lens(lens)
    mitten("roll", "L", left, 1.06, -30)
    mitten("roll", "R", right, 1.08, 26)
    glints((400, 340, 0.57), ticks=[(342, 253, -8, 0.96)])


def red_line():
    table(0, True)
    bill = Pose(234, 425, 1.50, -8)
    pen = Pose(*bill.point(108, 34), 1.6, 31)
    lens = Pose(*bill.point(-94, 30), 0.95, 29)
    left, right = lens.point(0, 97), pen.point(0, -66)
    p.statement(bill)
    sleeve("roll", "L", (-20, 644), left, 1.25)
    sleeve("roll", "R", (560, 378), right, 1.25)
    p.lens(lens)
    p.pencil(pen)
    mitten("roll", "L", left, 1.42, -15)
    mitten("roll", "R", right, 1.38, 34)
    glints((373, 213, 0.6), ticks=[(421, 470, 53, 0.83)])


def cart_arrives():
    kitchen()
    roll = Pose(185, 325, 0.99, 6)
    actor("roll", roll, "wow", 7)
    table()
    bill = Pose(153, 561, 1.04, -6)
    cart = Pose(369, 559, 0.87, 4)
    lens = Pose(360, 367, 1.01, 27)
    pen = Pose(*bill.point(-34, -29), 0.90, -56)
    left, right = pen.point(0, -77), lens.point(0, 95)
    sleeve("roll", "L", roll.point(-83, 44), left)
    sleeve("roll", "R", roll.point(85, 49), right)
    p.lens(lens)
    mitten("roll", "R", right, 0.97, 7)
    with layer("cast_shadows"):
        shadow(351, 650, 121)
        shadow(175, 666, 134)
    p.basket_back(cart, False, True)
    p.basket_front(cart, "소비자물가")
    p.statement(bill)
    p.pencil(pen)
    mitten("roll", "L", left, 1.02, -16)
    glints((319, 212, 0.61), ticks=[(294, 270, -9, 0.94), (456, 481, 14, 0.8)])


def snatch():
    kitchen()
    cat = Pose(309, 305, 0.92, -10)
    actor("cat", cat, "look", -9)
    table()
    cart = Pose(165, 548, 1.12, -8)
    bill = Pose(350, 547, 0.74, 10)
    left, right = cart.point(3, -134), bill.point(106, -42)

    sleeve("cat", "R", cat.point(76, 92), right, 0.9)
    with layer("cart_shadow"):
        shadow(191, 665, 141)
    p.basket_back(cart, True, True)
    sleeve("cat", "L", cat.point(-77, 101), left, 0.9)
    p.basket_front(cart)
    p.statement(bill)
    mitten("cat", "L", left, 1.1, -18)
    mitten("cat", "R", right, 1, -4)
    glints((119, 288, 0.56), ticks=[(49, 550, 160, 0.9), (48, 577, 160, 0.5)])


def new_items():
    burst()
    cat = Pose(228, 309, 0.97, -6)
    actor("cat", cat, "stars")
    table(498)
    cart = Pose(241, 616, 1.04)
    meal, ev, chat = Pose(140, 451, 0.91, -8), Pose(324, 454, 1, 8), Pose(244, 517, 1.08, -4)
    left, right = meal.point(-93, 23), ev.point(97, 18)
    sleeve("cat", "L", cat.point(-74, 106), left, 0.95)
    sleeve("cat", "R", cat.point(80, 91), right, 0.95)
    p.basket_back(cart, False)
    p.placard(meal, "밀키트", "meal_kit")
    p.placard(ev, "전기차 충전료", "ev_charge")
    p.placard(chat, "챗GPT 구독료", "chat_subscription")
    p.basket_front(cart)
    mitten("cat", "L", left, 1, -24)
    mitten("cat", "R", right, 1, 41)
    glints((68, 286, 0.6), (388, 249, 0.82), (418, 299, 0.32), ticks=[(395, 396, 7, 0.8)])


def sweep():
    kitchen()
    cat = Pose(223, 294, 0.82, 7)
    actor("cat", cat, "smile", 5)
    table(410)
    # 식탁 끝에서 손등을 따라 두 장만 기울어 떨어진다.
    with layer("table_edge"):
        poly("#bd7953", -12, 588, 553, 563, 555, 677, -10, 696, w=2.3, ink="#95533b")
        ln(-5, 592, 555, 569, w=6, col="#f7d396")
        poly(P, 37, 395, 263, 402, 254, 608, 32, 600, w=2.5, ink="#a3724f")
    meal, ev, chat = Pose(147, 438, 1, -3), Pose(146, 502, 1, 2), Pose(145, 564, 1, -3)
    fern, gas = Pose(366, 494, 1, 12), Pose(365, 576, 1, 19)
    left, right = meal.point(-91, -17), fern.point(-73, -22)
    sleeve("cat", "L", cat.point(-77, 95), left, 0.88)
    sleeve("cat", "R", cat.point(70, 95), right, 0.93)
    p.placard(meal, "밀키트", "meal_kit")
    p.placard(ev, "전기차 충전료", "ev_charge")
    p.placard(chat, "챗GPT 구독료", "chat_subscription")
    p.placard(fern, "고사리", "bracken", 152, True)
    p.placard(gas, "부탄가스", "butane", 152, True)
    mitten("cat", "L", left, 0.88, 20)
    mitten("cat", "R", right, 0.98, 48)
    with layer("item_legend"):
        for t, x, cl in [("새로 담김", 143, TEAL), ("빠짐", 380, RED)]:
            box(x, 388, 118 if x < 300 else 85, 37, 16, cl, 0)
            tag(t, x, 388, 23, W)
        box(238, 670, 432, 71, 11, P, 2.5, NAVY)
        for j, text in enumerate(ITEMS):
            tag(text, 238, 654 + 30 * j, 21, TEAL if j == 0 else RED, 403)
    glints((69, 301, 0.58), ticks=[(292, 538, 132, 0.66), (429, 445, 44, 0.8)])


def look_inside():
    kitchen()
    bean = Pose(231, 298, 0.91, 9)
    actor("bean", bean, "hmm", 8)
    table()
    cart = Pose(235, 577, 1.13, -4)
    left, right = cart.point(-120, -42), cart.point(119, -39)
    with layer("basket_shadow"):
        shadow(235, 664, 116, 9)
    p.basket_back(cart, False)
    sleeve("bean", "L", bean.point(-89, 106), left, 0.83)
    sleeve("bean", "R", bean.point(89, 100), right, 0.82)
    p.inside(cart.child(0, -4, 0.78))
    p.basket_front(cart)
    mitten("bean", "L", left, 1, -35)
    mitten("bean", "R", right, 1, 24)
    glints((389, 345, 0.66), ticks=[(80, 485, 189, 0.69)])


def rent_weight():
    table(0, True)
    slip, notice, track = Pose(116, 351, 1.03, -9), Pose(167, 537, 1.18, 7), Pose(371, 433, 1.24)
    left, right = notice.point(-57, 24), track.point(14, -43)
    p.phone(Pose(241, 325, 1.04, 9))
    p.subscription(slip)
    p.rent(notice)
    p.rent_scale(track)
    sleeve("bean", "L", (-20, 595), left, 1.14)
    sleeve("bean", "R", (559, 479), right, 1.15)
    mitten("bean", "L", left, 1.16, -22)
    mitten("bean", "R", right, 1.13, 28)
    glints((414, 238, 0.55), ticks=[(324, 237, 207, 0.76)])


def flip():
    kitchen()
    bean = Pose(214, 302, 0.94, -12)
    actor("bean", bean, "hmm", 8)
    table(489)
    board = Pose(239, 566, 1.01, -2)
    left, right = board.point(-176, -11), board.point(146, -135)
    sleeve("bean", "L", bean.point(-91, 108), left)
    sleeve("bean", "R", bean.point(77, 91), right)
    p.board(board, False)
    mitten("bean", "L", left, 1.04, -14)
    mitten("bean", "R", right, 1, 26)
    glints((399, 314, 0.56), ticks=[(59, 401, 198, 0.93)])


def reveal():
    burst(223, 437)
    bean = Pose(155, 310, 0.83, -11)
    actor("bean", bean, "wow", 7)
    table(475)
    cart, board = Pose(351, 400, 0.72, 7), Pose(239, 569, 1.04)
    left, right = board.point(-173, -40), cart.point(-91, -23)
    sleeve("bean", "L", bean.point(-78, 99), left, 0.85)
    sleeve("bean", "R", bean.point(76, 91), right, 0.85)
    p.basket_back(cart, False)
    p.inside(cart, comparison=True)
    p.basket_front(cart)
    mitten("bean", "R", right, 0.85, 39)
    p.board(board, True)
    mitten("bean", "L", left, 0.95, -11)
    glints((328, 225, 0.64), (389, 210, 0.39), ticks=[(50, 247, 207, 0.82), (442, 544, -6, 0.84)])


def revisit():
    kitchen()
    bean = Pose(233, 312, 0.97, 5)
    actor("bean", bean, "look", -8)
    table()
    bill = Pose(177, 542, 1.13, -6)
    lens = Pose(382, 439, 1.06, 22)
    left, right = bill.point(-109, 60), lens.point(0, 97)
    sleeve("bean", "L", bean.point(-78, 91), left)
    sleeve("bean", "R", bean.point(75, 96), right)
    p.statement(bill)
    p.lens(lens)
    mitten("bean", "L", left, 1, -26)
    mitten("bean", "R", right, 1.02, 31)
    glints((336, 596, 0.59), ticks=[(391, 356, 6, 0.66)])


def choices():
    table(0, True)
    bill, movie, music = Pose(161, 439, 1.05, -7), Pose(359, 337, 1.34, 5), Pose(371, 515, 1.28, -3)
    left, right = bill.point(-82, 68), music.point(42, -28)
    p.statement(bill)
    p.tent(movie, False)
    p.tent(music, True)
    sleeve("bean", "L", (-20, 639), left, 1.21)
    sleeve("bean", "R", (555, 584), right, 1.18)
    mitten("bean", "L", left, 1.2, -32)
    mitten("bean", "R", right, 1.15, 34)
    glints((70, 268, 0.72), (103, 254, 0.35), ticks=[(385, 589, 95, 0.73)])


def ending():
    kitchen()
    actor("roll", Pose(82, 351, 0.60, 9), "nod")
    actor("cat", Pose(377, 349, 0.59, -8), "nod")
    bean = Pose(228, 321, 0.70, 4)
    actor("bean", bean, "smile")
    table()
    bill, movie, music = Pose(162, 550, 1.01, -6), Pose(328, 511, 0.88, 1), Pose(409, 517, 0.88, 8)
    left, right = bill.point(-105, -83), movie.point(28, -53)
    sleeve("bean", "L", bean.point(-81, 100), left, 0.75)
    sleeve("bean", "R", bean.point(75, 92), right, 0.76)
    p.statement(bill)
    p.tent(music, True)
    p.tent(movie, False)
    mitten("bean", "L", left, 0.85, -18)
    mitten("bean", "R", right, 0.84, 15)
    p.stamp(bill.child(44, 83, 0.97, 2))
    glints((315, 231, 0.52), ticks=[(24, 252, 218, 0.5), (452, 268, -8, 0.6), (365, 619, 9, 0.69)])


DRAW = (
    inspector,
    red_line,
    cart_arrives,
    snatch,
    new_items,
    sweep,
    look_inside,
    rent_weight,
    flip,
    reveal,
    revisit,
    choices,
    ending,
)


def frame(i):
    """4A는 키 포즈만 지원한다. 전체 타임라인이나 중간 모션은 만들지 않는다."""
    j = [c.key for c in CUTS].index(i)
    reset()
    DRAW[j]()
    heading(CUTS[j].title)
    if j == 12:
        with layer("question"):
            txt(QUESTION, 236, 688, 29, NAVY, font=1, mw=409, border=4, bcl=P)
    with layer("caption"):
        k.caption(caption(i), x=237, y=749, max_width=384)
    source()
    register("paper_grain", grain())
    return composite(images.values())


SHEET = "038_storyboard_4x4.png"
SHEET_SIZE = (1512, 2728)
THUMB = (360, 640)


def groups(names):
    """폴더만 묶고 합성 순서는 바꾸지 않는다. 구성원은 항상 개별 RGBA다."""
    families = {
        "statement": ("card_statement", "pencil_circles"),
        "basket": ("basket_back", "basket_front", "basket_sign"),
        "bills": ("delivery_app", "rent_notice", "subscription_slip"),
        "rates": ("rate_before", "rate_after", "rate_arrow"),
        "added": ("meal_kit", "ev_charge", "chat_subscription"),
        "removed": ("bracken", "butane"),
        "subscriptions": ("music_tag", "play_tag"),
    }
    for who in ("roll", "bean", "cat"):
        if who + "_head" in names:
            families[who] = tuple(who + "_" + n for n in ("torso", "head", "eyes", "mouth"))
            for pair in ("hand", "sleeve"):
                families[f"{who}_{pair}s"] = tuple(f"{who}_{pair}_{side}" for side in "LR")
    lookup = {member: key for key, members in families.items() for member in members}
    folders = {}
    previous = None
    for name in names:
        family = lookup.get(name, name)
        if family != previous:
            # 바구니 뒷벽과 앞벽 사이에 소품이 있을 때는 같은 폴더로 옮기지 않는다.
            folder = family if family not in folders else name
            folders[folder] = []
        folders[folder].append(name)
        previous = family
    return folders


def row_for(j, names):
    c = CUTS[j]
    row = {
        "cut": j + 1,
        "cue": c.cue,
        "start": round(c.start / FPS, 6),
        "end": round(START[j + 1] / FPS, 6),
        "start_frame": c.start,
        "end_exclusive": START[j + 1],
        "contact": c.contact,
        "key": c.key,
        "angle": c.angle,
        "title": c.title,
        "prepare": c.prepare,
        "action": c.action,
        "result": c.result,
        "foley": c.foley,
        "caption": caption(c.key),
        "draw": DRAW[j].__name__,
        "layers": list(names),
        "layer_groups": groups(names),
    }
    if j + 1 in KEYS:
        role = KEYS[j + 1]
        row["still"] = f"{still_review.ROLES.index(role) + 1:02}_{role}.png"
    if j + 1 == 6:
        row["on_screen"] = list(ITEMS)
    if j + 1 == 13:
        row["on_screen"] = ["[요즘왜떠 도감 #038]", QUESTION]
    return row


def document(rows):
    return {
        "story": STORY.name,
        "story_sha256": still_review.digest(STORY),
        "voice": PLAN["voice"]["file"],
        "voice_sha256": still_review.digest(WAV),
        "seconds": PLAN["seconds"],
        "speed": 1,
        "mode": "B",
        "size": list(SIZE),
        "fps": FPS,
        "layers": "뒤에서 앞으로 합성하는 독립 RGBA. layer_groups는 편집 폴더이며 픽셀 병합 없음.",
        "cuts": rows,
    }


def position(j):
    return 12 + 376 * (j % 4), 12 + 678 * (j // 4)


def label(j):
    # 공통 글리프 검사를 거쳐 장면표의 아래 행도 같은 폰트로 표시한다.
    def draw(_):
        k.bg(P)
        ln(7, 41, 533, 41, col="#d9a372", w=1.5)
        tag(
            f"{j + 1:02}   {CUTS[j].title}   {START[j] / FPS:.2f}–{START[j + 1] / FPS:.2f}초",
            270,
            19,
            24,
            NAVY,
            516,
        )

    return k.frame(0, draw, scale=1).crop((0, 0, 540, 44)).resize((360, 30), Image.Resampling.LANCZOS)


def layer_files(row):
    n = 0
    for index, (group, members) in enumerate(row["layer_groups"].items(), 1):
        for member in members:
            n += 1
            path = f"{row['cut']:02}_{row['draw']}/{index:02}_{group}/{n:02}_{member}.png"
            yield member, path


def write(path, data):
    with path.open("x", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")


def board(dest, export=False):
    from audio_038 import voice_pcm

    check_timing()
    stills = dest / "stills_4a"
    for path in (stills, dest / SHEET, dest / "scenes_4a.json", dest / "layers"):
        if path.exists():
            raise FileExistsError(f"기존 검수본 보존. 새 출력 폴더를 지정하세요. {path}")
    stills.mkdir(parents=True)
    sheet = Image.new("RGB", SHEET_SIZE, P)
    rows, records = [], {}
    for j, c in enumerate(CUTS):
        pic = frame(c.key)
        row = row_for(j, parts)
        rows.append(row)
        if export:
            for name, relative in layer_files(row):
                path = dest / "layers" / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                images[name].save(path, compress_level=2)
        x, y = position(j)
        sheet.paste(pic.resize(THUMB, Image.Resampling.LANCZOS), (x, y))
        sheet.paste(label(j), (x, y + 642))
        if j + 1 in KEYS:
            path = stills / row["still"]
            pic.save(path)
            records[KEYS[j + 1]] = {
                "file": path.name,
                "sha256": still_review.digest(path),
                "frame": c.key,
            }
    sheet.save(dest / SHEET)
    write(dest / "scenes_4a.json", document(rows))
    write(
        stills / "still_review_v1.json",
        {
            "mode": "B",
            "reviewer": "",
            "approved": False,
            "story_sha256": still_review.digest(STORY),
            "voice_pcm_sha256": hashlib.sha256(voice_pcm().tobytes()).hexdigest(),
            "stills": records,
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="038 4A 키 포즈만 새 폴더에 출력")
    parser.add_argument("dest", type=Path, nargs="?", default=HERE)
    parser.add_argument("--layers", action="store_true", help="모든 하위 레이어를 투명 PNG로도 저장")
    args = parser.parse_args()
    board(args.dest, args.layers)
