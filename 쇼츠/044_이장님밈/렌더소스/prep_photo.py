#!/usr/bin/env python3
"""울산조선소 사진(CC0)에서 크레인의 상호 글자만 흐린다(로고 노출 최소화). 그 밖의 화면은 그대로 둔다."""
from PIL import Image, ImageFilter
im = Image.open('src/img/wm_ulsan_raw.jpg').convert('RGB')
for b in [(350, 308, 500, 338), (592, 314, 784, 342), (985, 280, 1185, 312)]:
    im.paste(im.crop(b).filter(ImageFilter.GaussianBlur(9)), b[:2])
im.save('src/img/wm_ulsan.jpg', quality=95)
