"""Pillow 손그림 자막·표지. 폭과 실제 출력에 같은 글꼴과 기준선을 쓴다."""

from functools import lru_cache
import os
from pathlib import Path

from PIL import ImageFont

from . import Fonts


@lru_cache(maxsize=2)
def _fonts(directory, fallback, index):
    return Fonts(directory)


@lru_cache(maxsize=100)
def _font(face, size):
    return ImageFont.truetype(str(face.path), size, index=face.index)


class LineFont:
    def __init__(self, size, hand):
        self.size = max(5, size)
        self.primary = 0 if hand else 1
        self.fonts = _fonts(
            Path(os.getenv("INK_FONTS", ".")).resolve(),
            os.getenv("INK_FALLBACK"),
            os.getenv("INK_FALLBACK_INDEX"),
        )

    def runs(self, text):
        return [(_font(face, self.size), part) for face, part in self.fonts.runs(text, self.primary)]

    def getlength(self, text):
        return sum(f.getlength(part) for f, part in self.runs(text))


def draw_centered(draw, xy, text, size, fill, max_width, hand, stroke_width, edge):
    text = str(text)
    if not text:
        return
    line = LineFont(size, hand)
    # 말풍선이 나타나는 순간은 5px보다 작을 수 있다. 원래의 최소 크기를 유지한다.
    while (width := line.getlength(text)) > max_width and line.size > 5:
        line = LineFont(min(line.size - 1, int(line.size * max_width / width)), hand)
    runs = []
    x = 0
    for f, part in line.runs(text):
        left, top, right, bottom = f.getbbox(part, anchor="ls")
        runs.append((x, f, part, x + left, top, x + right, bottom))
        x += f.getlength(part)
    x0 = xy[0] - (min(r[3] for r in runs) + max(r[5] for r in runs)) / 2
    y0 = xy[1] - (min(r[4] for r in runs) + max(r[6] for r in runs)) / 2
    # 여러 글꼴이 만나는 경계에서 다음 글자의 테두리가 앞 글자를 덮지 않도록 한다.
    for outline in ([stroke_width, 0] if stroke_width and len(runs) > 1 else [stroke_width]):
        for x, f, part, *_ in runs:
            draw.text((x0 + x, y0), part, font=f, fill=fill, anchor="ls",
                      stroke_width=outline, stroke_fill=edge)
