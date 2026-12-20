"""본문과 다른 구도의 9:16 표지. 가방·선크림·놀란 왜콩과 두 줄 카피를 세로로 겹친다."""

from pathlib import Path
import sys
from PIL import Image, ImageOps
from timeline import ink as k, FONTS
from drawing import (
    at,
    ln,
    poly,
    shape,
    shine,
    txt,
    cloud,
    face,
    arm,
    palm,
    paper,
    sparkle,
    P,
    W,
    D,
    Y,
    R,
    B,
    I,
    K,
)
import props as p


def illustration(_):
    k.bg("#ffe8a5")
    for j in range(20):
        with at(217, 590, 1, 18 * j):
            poly("#ffda77", 0, 0, -68, -850, 68, -850, w=0)
    cloud(30, 420, 1.42)
    cloud(496, 356, 1.0)
    cloud(486, 520, 1.3)
    # 상단 두 줄 카피
    with at(270, 176, 1, -4):
        ln(-190, 42, 0, 35, 192, 39, col=Y, w=50, r=3)
        ln(-152, 64, 24, 58, 170, 62, w=4, col=R)
        txt("가방에 선크림?", 0, 2, 98, R, font=1, border=0, mw=430)
    with at(270, 308, 1, -4):
        ln(-162, 40, 0, 34, 164, 38, col=W, w=46, r=3)
        txt("이유 알고 보니", 0, 0, 92, I, font=1, border=0, mw=430)
    # 가방과 매단 선크림·립밤
    with at(312, 596, 1.34, -4):
        p.bag()
    rng = (312 + 118 * 1.34, 596 + 30 * 1.34)
    p.chain(rng[0], rng[1], rng[0] + 4, rng[1] + 16)
    with at(rng[0] - 16, rng[1] + 16 + 76 * 1.06, 1.06, 8):
        p.suncream()
    p.chain(rng[0] - 2, rng[1] + 4, rng[0] + 26, rng[1] + 26)
    with at(rng[0] + 38, rng[1] + 62, 0.94, -14):
        p.lipbalm()
    # 왜콩: 가방을 올려다보며 깜짝
    face("why", 148, 716, 1.06, 8, 14, "shock")
    arm(212, 812, 300, 786, "why")
    palm(304, 782, 1.12, 18)
    arm(86, 820, 40, 906, "why")
    palm(38, 906, 1.06, 8)
    # 반짝임과 여백 테두리
    sparkle(96, 470, 0.8, 12, W)
    sparkle(460, 430, 0.62, -8, Y)
    sparkle(430, 856, 0.52, 10, W)
    shine(70, 590, 0.54, -8, Y)
    shape([-18, 828, 200, 806, 420, 818, 563, 842, 578, 984, -22, 984], P, 0, "ad663c", 0.4)
    paper()


def cover(dest):
    k.load_fonts(FONTS)
    pic = k.frame(0, illustration)
    with (dest / "cover.png").open("xb") as f:
        pic.save(f, "PNG")
    for w, h in ((144, 256), (236, 393), (236, 354)):
        tile = ImageOps.fit(pic, (w, h), method=Image.Resampling.LANCZOS)
        tile.save(dest / f"cover_{w}x{h}.png")


if __name__ == "__main__":
    cover(Path(sys.argv[1]))
