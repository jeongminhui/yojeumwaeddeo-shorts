"""038의 13개 키 포즈만 만든다. 기존 검수 기록은 덮어쓰지 않는다.

저장소 루트에서 python -B 쇼츠/038_소비자물가개편/layers_4a.py work/038-proof
"""

import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image

import props as p
from drawing import (
    I,
    P,
    W,
    TEAL,
    SIZE,
    Pose,
    Grip,
    actor,
    burst,
    wood,
    composite,
    glints,
    grain,
    heading,
    images,
    layer,
    ln,
    parts,
    register,
    reset,
    hands,
    sleeves,
    source,
    tag,
)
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
from tools.handdrawn_v3.ink import box


def inspect_bill():
    burst("#ffe485", "#fff4c9", (312, 367), 7)
    roll = Pose(229, 388, 1.01, -3)
    actor("roll", roll, "lens", 5)
    wood()
    bill = Pose(225, 598, 1.04, 4)
    pen = bill.child(-52, -25, 1.09, -53)
    lens = roll.child(82, 2, 1.04, -48)
    grips = Grip(pen, 0, -86, 1.04, 30), Grip(lens, 0, 106, 1.04, 52)
    sleeves("roll", roll, *grips)
    p.statement(bill, 1)
    p.pen(pen)
    p.lens(lens)
    hands("roll", *grips)
    p.mala(Pose(117, 881, 0.92, -2))
    glints((42, 406, 0.72), (458, 571, 0.72), (392, 854, 0.62), ticks=((420, 305, -7, 1.05),))


def second_circle():
    burst("#ffe9a5", "#fff8e1", (341, 557), -3, 16)
    roll = Pose(204, 312, 0.91, 9)
    actor("roll", roll, "focus", 10)
    wood()
    bill = Pose(218, 545, 1.26, -8)
    pen = Pose(*bill.point(133, 32), 1.19, 33)
    lens = Pose(*bill.point(-115, 34), 0.79, 19)
    grips = Grip(lens, 0, 99, 1.06, -25), Grip(pen, 0, -83, 1.13, -4)
    sleeves("roll", roll, *grips)
    p.statement(bill)
    p.lens(lens)
    p.pen(pen)
    hands("roll", *grips)
    p.mala(Pose(121, 887, 0.9, 4))
    glints(
        (423, 203, 0.87),
        (467, 637, 0.7),
        (281, 871, 0.59),
        ticks=((407, 569, 43, 0.98), (51, 222, 201, 0.84)),
    )


def cart_surprise():
    burst("#ffde58", "#fff2a7", (227, 424), 4)
    roll = Pose(219, 369, 1, 4)
    actor("roll", roll, "shock", 9, sweat=True)
    wood()
    bill = Pose(220, 566, 1.02, -5)
    lens = Pose(427, 478, 0.79, -9)
    pen = Pose(*bill.point(-51, -26), 1.01, -48)
    grips = Grip(pen, 0, -88, 0.98, 29), Grip(lens, 0, 103, 0.96, 37)
    sleeves("roll", roll, *grips)
    p.statement(bill)
    p.pen(pen)
    p.lens(lens)
    hands("roll", *grips)
    cart = Pose(357, 682, 0.78, 4)
    p.cart_back(cart)
    p.cart_front(cart)
    p.mala(Pose(100, 669, 0.748, 1), resting=False)
    glints(
        (32, 208, 0.72),
        (452, 388, 0.62),
        (235, 684, 0.64),
        (488, 742, 0.46),
        ticks=((480, 637, 1, 0.87), (47, 302, 200, 0.85)),
        surprise=(431, 290, 1.14, 16),
    )


def pull_cart():
    burst("#ffefb0", "#fff9dc", (143, 499), 5, 16)
    cat = Pose(255, 321, 0.91, -9)
    actor("cat", cat, "rush")
    wood()
    cart = Pose(171, 621, 1.02, -9)
    bill = Pose(341, 533, 0.75, 11)
    grips = Grip(cart, -22, -143, 1.05, -12), Grip(bill, 137, -51, 0.91, 9)
    sleeves("cat", cat, *grips)
    p.cart_back(cart, True)
    p.cart_front(cart)
    p.statement(bill)
    hands("cat", *grips)
    glints(
        (446, 393, 0.71),
        (49, 389, 0.68),
        (412, 628, 0.64),
        ticks=((51, 567, 174, 0.89), (404, 214, -5, 0.94)),
        stars=((73, 212, 0.72),),
    )


def fan_cards():
    burst("#ffdc51", "#fff1ae", (224, 420), 4)
    cat = Pose(227, 361, 0.976, 4)
    actor("cat", cat, "stars")
    wood()
    cart = Pose(241, 659, 1.17)
    meal = Pose(134, 506, 0.94, -12)
    ev = Pose(312, 503, 0.91, 8)
    chat = Pose(225, 575, 1.15, -1)
    grips = Grip(meal, -97, 15, 0.8, -13), Grip(ev, 141, -4, 0.75, 17)
    sleeves("cat", cat, *grips)
    p.cart_back(cart)
    p.placard(meal, "meal_kit", "밀키트", 183)
    p.placard(ev, "ev_charge", "전기차 충전료")
    p.placard(chat, "chat_subscription", "챗GPT 구독료")
    p.cart_front(cart, "short")
    hands("cat", *grips)
    glints(
        (21, 337, 0.6),
        (438, 306, 0.75),
        (446, 610, 0.51),
        hearts=((37, 260, 0.93, -16), (444, 202, 1.03, 18)),
        ticks=((454, 455, -23, 0.79),),
    )


def sort_items():
    burst("#ffeb95", "#fff7d2", (208, 428), 10, 16)
    cat = Pose(222, 334, 0.845, -2)
    actor("cat", cat, "smile")
    wood()
    cart = Pose(151, 602, 0.858)
    meal, ev, chat = Pose(150, 439, 0.91, -5), Pose(144, 494, 0.94, 2), Pose(142, 548, 0.96, -3)
    fern, gas = Pose(372, 496, 0.95, 17), Pose(361, 570, 0.97, 25)
    grips = Grip(meal, -122, -17, 0.77, 6), Grip(fern, -91, -12, 0.83, 23)
    sleeves("cat", cat, *grips, elbows=((94, 414), None))
    p.cart_back(cart)
    p.placard(meal, "meal_kit", "밀키트")
    p.placard(ev, "ev_charge", "전기차 충전료")
    p.placard(chat, "chat_subscription", "챗GPT 구독료")
    p.cart_front(cart, "short")
    p.placard(fern, "bracken", "고사리", 158, True)
    p.placard(gas, "butane", "부탄가스", 168, True)
    hands("cat", *grips)
    with layer("item_legend"):
        box(232, 678, 426, 74, 13, W, 4)
        tag(ITEMS[0], 232, 662, 22, TEAL, 407)
        tag(ITEMS[1], 232, 693, 24, "#d53412", 395)
    glints(
        (36, 316, 0.85),
        (392, 241, 0.91),
        (425, 282, 0.42),
        (462, 555, 0.49),
        ticks=((381, 434, 1, 0.84), (323, 600, 129, 0.64)),
        stars=((41, 221, 0.78),),
    )


def lift_cart():
    burst("#ffdf5d", "#fff2b2", (242, 441), 8)
    bean = Pose(240, 374, 0.95, 7)
    actor("bean", bean, "hmm", -4, sweat=True)
    wood()
    cart = Pose(232, 626, 1.08, -3)
    grips = Grip(cart, -145, -24, 1.06, -25), Grip(cart, 145, -23, 1.06, 30)
    sleeves("bean", bean, *grips, elbows=((62, 565), (415, 556)))
    p.cart_back(cart)
    p.bills(cart.child(-4, -10, 0.883))
    p.cart_front(cart, "short")
    hands("bean", *grips)
    glints(
        (62, 219, 0.77),
        (438, 426, 0.83),
        (462, 648, 0.53),
        ticks=((410, 283, -28, 0.85), (449, 540, 7, 0.81)),
    )


def raise_rent():
    burst("#ffcd8b", "#ffedaa", (329, 522), 3, 16)
    bean = Pose(205, 309, 0.89, -9)
    actor("bean", bean, "peek", 13)
    wood()
    notice = Pose(153, 601, 1.32, -7)
    bar = Pose(346, 530, 1.24, 5)
    grips = Grip(notice, -73, -32, 0.94, -32), Grip(bar, 47, -41, 1, 32)
    sleeves("bean", bean, *grips, elbows=((55, 527), (429, 545)))
    p.subscription(Pose(104, 467, 0.99, -14))
    p.phone(Pose(211, 492, 0.88, 9))
    p.rent(notice)
    p.rent_bar(bar)
    hands("bean", *grips)
    glints(
        (34, 330, 0.65),
        (461, 526, 0.8),
        (288, 691, 0.64),
        ticks=((416, 367, 0, 0.89),),
        surprise=(422, 221, 1, 13),
    )


def first_rate():
    burst("#ffdf9e", "#fff5cb", (217, 498), -4)
    bean = Pose(227, 385, 0.98, -9)
    actor("bean", bean, "focus", 9)
    wood()
    panel = Pose(234, 595, 0.959, -3)
    grips = Grip(panel, -201, -36, 0.922, -12), Grip(panel, 182, -92, 0.96, 33)
    sleeves("bean", bean, *grips, elbows=((63, 515), None))
    p.board(panel, False)
    hands("bean", *grips)
    glints(
        (58, 268, 0.86),
        (449, 377, 0.82),
        (400, 715, 0.57),
        ticks=((39, 501, 190, 0.86), (450, 452, -46, 0.73)),
    )


def new_rate():
    burst("#ffb272", "#ffe796", (228, 445), -3)
    bean = Pose(222, 353, 0.90, 5)
    actor("bean", bean, "stars")
    wood()
    cart = Pose(234, 540, 0.998)
    panel = Pose(234, 628, 0.926)
    grips = Grip(panel, -205, -52, 0.86, -20), Grip(panel, 205, -52, 0.86, 25)
    sleeves("bean", bean, *grips, elbows=((65, 520), (402, 518)))
    p.cart_back(cart)
    p.contents(cart)
    p.cart_front(cart, False)
    p.board(panel, True)
    hands("bean", *grips)
    glints(
        (40, 239, 0.88),
        (422, 422, 0.69),
        (472, 354, 0.54),
        ticks=((38, 344, 209, 0.95), (459, 627, 4, 1.07)),
        surprise=(421, 277, 1.19, 19),
    )


def borrow_lens():
    burst("#ffe783", "#fff3ba", (309, 371), 7)
    bean = Pose(221, 390, 1.012, -4)
    actor("bean", bean, "lens", 2)
    wood()
    bill = Pose(211, 579, 1.015, -4)
    lens = bean.child(78, 0, 1.13, -49)
    grips = Grip(bill, -149, -3, 0.94, -24), Grip(lens, 0, 113, 1.03, 76)
    sleeves("bean", bean, *grips, elbows=((84, 490), None))
    p.statement(bill)
    p.lens(lens)
    hands("bean", *grips)
    p.mala(Pose(125, 880, 0.89, 1))
    glints(
        (34, 355, 0.64), (425, 268, 0.86), (416, 613, 0.61), ticks=((59, 274, 201, 0.81), (407, 368, 3, 0.82))
    )


def pick_tags():
    burst("#ffea9e", "#fff8d5", (287, 502), 12, 16)
    bean = Pose(229, 327, 0.91, 11)
    actor("bean", bean, "look", 9, sweat=True)
    wood()
    bill = Pose(154, 577, 0.88, -8)
    movie = Pose(330, 493, 0.91, 8)
    music = Pose(360, 630, 1.12, -6)
    grips = Grip(bill, -116, -75, 1, -10), Grip(music, 63, -38, 0.91, 22)
    sleeves("bean", bean, *grips)
    p.statement(bill)
    p.tent(movie, False)
    p.tent(music, True)
    hands("bean", *grips)
    p.resting_lens(Pose(108, 886, 0.975, 3))
    glints((37, 297, 0.8), (393, 240, 0.88), (273, 694, 0.6), ticks=((391, 506, 6, 0.93),))


def friends():
    burst("#ffe370", "#fff3ad", (233, 434), -1)
    bean = Pose(232, 368, 0.94, 3)
    actor("bean", bean, "joy")
    wood()
    bill = Pose(147, 620, 0.822, -4)
    movie = Pose(309, 625, 0.818, -7)
    music = Pose(406, 630, 0.80, 8)
    grips = Grip(bill, -132, -57, 0.78, -14), Grip(movie, 4, -71, 0.737, 16)
    sleeves("bean", bean, *grips)
    actor("roll", Pose(98, 474, 0.386, 12), "nod")
    actor("cat", Pose(366, 477, 0.39, -10), "nod")
    p.statement(bill)
    p.tent(music, True)
    p.tent(movie, False)
    hands("bean", *grips)
    p.resting_lens(Pose(107, 883, 1.025, 2))
    glints(
        (28, 332, 0.7),
        (461, 383, 0.73),
        (487, 493, 0.55),
        hearts=((57, 245, 1.12, -18), (420, 263, 1.19, 20)),
        ticks=((40, 389, 224, 0.65), (403, 378, -41, 0.57)),
    )


DRAW = (
    inspect_bill,
    second_circle,
    cart_surprise,
    pull_cart,
    fan_cards,
    sort_items,
    lift_cart,
    raise_rent,
    first_rate,
    new_rate,
    borrow_lens,
    pick_tags,
    friends,
)

# 각 원제에서 윗줄과 아랫줄의 빨간 부분만 고른다.
TYPE = (
    ("마라탕 옆에", "챗GPT"),
    ("", "내 명세서"),
    ("5년 만에", "바뀐"),
    ("", "바구니를"),
    ("뭘 새로", "담았지"),
    ("들어오고,", "빠지고"),
    ("매달", "빠져나가는"),
    ("", "전월세"),
    ("같은", "11월"),
    ("한 칸", "올랐네"),
    ("바뀐 건", "뭘까"),
    ("", "이번 달"),
    ("이번 달 제일", "아까운"),
)


def frame(i):
    """4A는 키 포즈만 지원한다. 전체 타임라인이나 중간 모션은 만들지 않는다."""
    j = [c.key for c in CUTS].index(i)
    reset()
    DRAW[j]()
    heading(CUTS[j].title, *TYPE[j], compact=j in (4, 5, 6, 9))
    with layer("caption"):
        k.caption(caption(i), x=141 if j == 2 else 234, y=761 if j in (2, 5, 9) else 752, max_width=384)
    source()
    register("paper_grain", grain())
    return composite(images.values())


SHEET = "038_storyboard_4x4.png"
SHEET_SIZE = (1512, 2728)
THUMB = (360, 640)


def groups(names):
    """폴더만 묶고 합성 순서는 바꾸지 않는다. 구성원은 항상 개별 RGBA다."""
    families = {
        "bowl": ("malatang", "steam"),
        "statement": ("card_statement", "mala_ring", "subscription_ring"),
        "basket": ("basket_back", "basket_handle", "basket_front", "basket_sign"),
        "bills": ("delivery_app", "rent_notice", "subscription_slip"),
        "rates": ("rate_before", "rate_after", "rate_arrow"),
        "added": ("meal_kit", "ev_charge", "chat_subscription"),
        "removed": ("bracken", "butane"),
        "subscriptions": ("music_tag", "play_tag"),
    }
    for who in ("roll", "bean", "cat"):
        if who + "_head" in names:
            families[who] = tuple(who + "_" + n for n in ("torso", "head", "eyes", "mouth", "sweat"))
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
        row["on_screen"] = [QUESTION]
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
            I,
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
