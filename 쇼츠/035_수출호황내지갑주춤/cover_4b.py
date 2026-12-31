"""본문과 다른 구도의 9:16 표지. 표정·통장·화물선을 세로로 겹친다."""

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
    waves,
    face,
    arm,
    palm,
    paper,
    tear,
    P,
    W,
    D,
    Y,
    R,
    B,
    I,
)
import props as p


def illustration(_):
    k.bg("#ffe8a5")
    for j in range(20):
        with at(217, 590, 1, 18 * j):
            poly("#ffda77", 0, 0, -68, -850, 68, -850, w=0)
    cloud(24, 410, 1.52)
    cloud(490, 339, 1)
    cloud(480, 517, 1.36)
    with at(125, 431, 0.76, -14):
        p.ship()
    waves(509, ["#93d5cc", "#67c1ba", B, D], True)
    shape([-15, -20, 560, -11, 579, 227, 389, 292, 160, 310, -31, 281], P, 0, k=0.42)
    with at(267, 142, 1, -4):
        txt("수출 두 배↑", 0, 0, 89, R, font=1, border=0, mw=423)
    with at(267, 249, 1, -4):
        ln(-188, 22, -26, 12, 189, 17, col=Y, w=43, r=3)
        txt("내 통장은?", 0, -6, 99, I, font=1, border=0, mw=433)
    # 표지에는 시차의 답이나 번호를 넣지 않는다.
    face("roll", 288, 573, 1.27, 9, -6, "shock")
    tear(177, 470, 1.27)
    arm(388, 609, 426, 635, "roll", 1.24)
    with at(360, 529, 1.15, -15):
        p.lens()
    palm(428, 635, 1.31, -7)
    arm(164, 580, 69, 737, "roll", 1.26)
    with at(221, 751, 1.49, -7):
        p.bank()
    palm(69, 737, 1.19, 19)
    k.lines(468, 469, -25, 1.06, R)
    txt("?", 90, 563, 135, R, -16, 1, 10, P)
    shine(80, 649, 0.69, 9, Y)
    shine(450, 774, 1.02, -9, Y)
    shine(404, 839, 0.54, 8, W)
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
