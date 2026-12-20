"""038 전용 9:16 표지. 큰 사발과 구독료 영수증을 같은 바구니에 든 왜콩."""

from pathlib import Path
import sys

from PIL import Image, ImageOps
from timeline import FONTS, ink as k
from drawing import (
    Pose,
    Grip,
    I,
    W,
    GOLD,
    RED,
    TEAL,
    MINT,
    layer,
    register,
    images,
    reset,
    grain,
    composite,
    burst,
    face,
    torso,
    sleeves,
    hands,
    glints,
    tag,
)
from props import mala, cart_front, cart_back
from tools.handdrawn_v3.ink import at, box, ln, oval, shape, shine, txt


def title(text, y, size, width, red=0):
    advances = [k._layout(g, size, 1)[0] for g in text]
    total = sum(advances)
    scale = width / total
    for outline in (True, False):
        offset = 0
        for j, (char, advance) in enumerate(zip(text, advances)):
            pos = (offset + 0.5 * advance) / total - 0.5
            offset += advance
            color = W if outline else "#e62e0b" if j < red else "#321b0e"
            angle = 12 * pos + (-2, 3, -3, 1, 1, -2, 3, -1)[j]
            with at(234 + pos * width, y + 39 * pos**2 + (-1, 1, -2, 1)[j % 4], scale, angle):
                txt(char, 0, 0, size, color, font=1, border=size * (0.19 if outline else 0.025), bcl=color)


def paper_tag():
    with layer("receipt", Pose(357, 588, 0.934, 8)):
        # 접힌 영수증에 붙은 청록색 말풍선
        shape([-83, -55, 59, -55, 87, -28, 88, 74, -86, 74], W, 5, k=0.08)
        shape([58, -54, 58, -27, 85, -27], GOLD, 4, k=0.04)
        with at(-20, -49, 0.94, -11):
            shape(
                [-35, -14, -22, -25, 21, -25, 36, -15, 35, 9, 17, 21, -14, 33, -11, 21, -34, 13],
                MINT,
                4,
                k=0.64,
            )
            shine(-7, -3, 0.55, 7, W, 1.8)
            shine(13, -9, 0.26, 8, W, 1.6)
        tag("챗GPT", 0, -3, 45, TEAL, 144)
        tag("구독료", 0, 38, 42, I, 139)
        ln(-68, 62, 4, 59, 70, 62, w=5, col=RED)


def price_label():
    with layer("rate_label", Pose(234, 749, 1, -1)):
        box(0, 4, 362, 115, 17, "#eb9227", 5)
        box(0, 0, 362, 115, 17, W, 5)
        box(0, -36, 246, 38, 16, "#114f60", 0)
        tag("11월 물가상승률", 0, -36, 31, W, 219)
        txt("2.7%", -98, 18, 67, "#096bc7", font=1, border=1.5, bcl="#096bc7", mw=143)
        txt("2.8%", 96, 15, 74, "#e62e0b", font=1, border=1.8, bcl="#e62e0b", mw=154)
        with at(-4, 18, 0.88, -27):
            shape([-26, -9, 0, -9, 0, -23, 30, 0, 0, 24, 0, 10, -26, 10], GOLD, 4, k=0.12)


def illustration():
    reset()
    burst("#fff3af", "#ffdb54", (243, 505), -4, 20)
    with layer("counter"):
        box(270, 913, 620, 212, 3, "#f4b475", 6)
        for x, y, w in (
            (-10, 853, 110),
            (10, 916, 206),
            (137, 882, 97),
            (29, 940, 125),
            (366, 937, 157),
            (437, 874, 98),
        ):
            ln(x, y, x + w * 0.42, y - 3, x + w, y + 1, col="#ce8249", w=3)
            ln(x + 7, y + 4, x + w * 0.56, y + 2, col="#ffda97", w=2)
        oval(246, 858, 210, 22, "#c47640", 0)
    with layer("headline"):
        title("마라탕에", 131, 80, 277)
        title("챗GPT까지?", 208, 100, 399, 4)
        for color, w in ((W, 21), ("#ff9c03", 12)):
            ln(49, 264, 137, 255, 241, 253, 340, 255, 426, 266, col=color, w=w, k=1)
            for side in (-1, 1):
                with at(234 + side * 169, 136, side, 0, 1):
                    ln(0, -3, 15, -24, w=w * 0.65, col=color)
                    ln(9, 9, 32, -2, w=w * 0.65, col=color)
    bean = Pose(237, 439, 1.013, 4)
    basket = Pose(234, 722, 1.48, 0)
    grips = Grip(basket, -115, -25, 1.07, -18), Grip(basket, 115, -25, 1.07, 18)
    torso("bean", bean)
    sleeves("bean", grips, ((129, 554), (358, 558)), ((52, 623), (421, 616)))
    face("bean", bean, "wow", sweat=1)
    cart_back(basket)
    paper_tag()
    mala(Pose(149, 621, 1.103, -6), resting=False)
    cart_front(basket)
    price_label()
    hands("bean", *grips)
    with layer("chopsticks"):
        with at(320, 915, 1, -7):
            for y in (-9, 9):
                shape([-170, y - 3, 149, y - 7, 150, y + 6, -170, y + 3], "#b76332", 3.6, k=0.07)
                ln(-86, y - 1, 64, y - 2, w=2.7, col="#ffbc70")
                for x in (88, 114):
                    ln(x, y - 4, x, y + 4, w=7, col=GOLD)
                ln(130, y - 4, 145, y - 4, w=5, col=RED)
    glints(
        (34, 399, 0.75),
        (443, 379, 0.63),
        (473, 587, 0.91),
        (26, 748, 0.74),
        (461, 801, 0.71),
        hearts=((67, 321, 1.04, -19), (411, 311, 0.93, 16)),
        surprise=(472, 448, 1.6, 18),
        stars=((485, 248, 0.87),),
    )
    for key in ("headline", "bean_head", "bean_eyes", "bean_mouth", "rate_label", "receipt"):
        x, y, r, b = images[key].getbbox()
        assert x >= 24 and y >= 62 and r <= 900 and b <= 1640, (key, (x, y, r, b))
    register("paper_grain", grain())
    return composite(images.values())


def cover(dest):
    k.load_fonts(FONTS)
    pic = illustration()
    exif = Image.Exif()
    exif[274] = 1
    with (dest / "cover.png").open("xb") as fp:
        pic.save(fp, "PNG", exif=exif)
    for size in ((144, 256), (236, 393), (236, 354)):
        tile = ImageOps.fit(pic, size, method=Image.Resampling.LANCZOS)
        tile.save(dest / f"cover_{size[0]}x{size[1]}.png")


if __name__ == "__main__":
    cover(Path(sys.argv[1]))
