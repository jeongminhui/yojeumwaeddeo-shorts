"""썸네일: 실제 서울역(공항철도 서울역·도심공항터미널) 사진 + 큰 글자 2줄. 대비 단어만 노랑.

python3 -B cover.py 자료폴더
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

import graphics as art

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / '미리보기' / 'L03_SeoulMart_cover.jpg'


def main(assets):
    art.FONTS = assets
    img = Image.open(assets / 'wm_Seoul_Station_West_Side.jpg').convert('RGB')
    scale = 1280 / img.width
    img = img.resize((1280, round(img.height * scale)), Image.LANCZOS)
    top = (img.height - 720) // 2
    img = img.crop((0, top, 1280, top + 720)).convert('RGBA')
    shade = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(shade)
    for x in range(760):
        alpha = int(205 * (1 - x / 760) ** 1.3)
        d.line([(x, 0), (x, 720)], fill=(0, 0, 0, alpha))
    img.alpha_composite(shade)
    d = ImageDraw.Draw(img)
    f = art.font(132, 'ExtraBold')
    d.text((56, 250), '면세점 말고', font=f, fill=art.WHITE, stroke_width=6, stroke_fill=(0, 0, 0))
    d.text((56, 410), '서울역 마트?', font=f, fill=art.YELLOW, stroke_width=6, stroke_fill=(0, 0, 0))
    small = art.font(44, 'Bold')
    d.rounded_rectangle([56, 150, 56 + d.textlength('외국인 캐리어가 향하는 곳', font=small) + 40, 222], 16, fill=art.SKY)
    d.text((76, 160), '외국인 캐리어가 향하는 곳', font=small, fill=(0, 0, 0))
    img.convert('RGB').save(OUT, quality=92)
    print(OUT)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
