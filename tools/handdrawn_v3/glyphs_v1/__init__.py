"""한 줄씩 NFC로 조합하고 실제 글리프가 있는 글꼴로만 나눈다."""

from itertools import groupby
import os
from pathlib import Path
import unicodedata

import skia as sk


def _fallbacks(directory):
    # 기호는 운영체제와 무관하게 같은 모양으로 출력한다.
    yield Path(__file__).with_name("InkMarks.otf"), 0
    if os.getenv("INK_FALLBACK"):
        yield Path(os.environ["INK_FALLBACK"]), int(os.getenv("INK_FALLBACK_INDEX", "0"))
    yield directory / "NotoSansKR-Bold.ttf", 0
    yield directory / "NotoSansCJK-Bold.ttc", 1
    yield Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"), 1
    yield Path(os.getenv("WINDIR", "C:/Windows")) / "Fonts/malgunbd.ttf", 0
    yield Path("/System/Library/Fonts/AppleSDGothicNeo.ttc"), 0
    yield Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"), 0


class Face:
    def __init__(self, path, index):
        self.path, self.index = path, index
        self.typeface = sk.Typeface.MakeFromFile(str(path), index)
        if self.typeface is None:
            raise ValueError(f"글꼴을 불러올 수 없습니다 {path} (index={index})")


class Fonts:
    def __init__(self, directory):
        directory = Path(directory)
        self.faces = [Face(directory / name, 0) for name in ("Gaegu-Bold.ttf", "Jua-Regular.ttf")]
        self.extra = iter(dict.fromkeys(_fallbacks(directory)))
        self.checked = set()
        self.used = {}

    def _choose(self, char, primary):
        key = (char, primary)
        if key in self.used:
            return self.used[key]
        code = ord(char)
        # 원문에 이미 섞인 깨짐 표시와 한 줄로 그릴 수 없는 조합은 조용히 버리지 않는다.
        if char in "□�" or unicodedata.category(char)[0] in "CM" or char in "\u2028\u2029":
            raise ValueError(f"표시할 수 없는 문자 {char!r} U+{code:04X}")
        face = self.faces[primary]
        if not face.typeface.unicharToGlyph(code):
            face = self._fallback(code)
            if face is None:
                raise ValueError(f"글꼴 미지원 {char!r} U+{code:04X} (INK_FALLBACK 확인)")
        self.used[key] = face
        return face

    def _fallback(self, code):
        for face in self.faces[2:]:
            if face.typeface.unicharToGlyph(code):
                return face
        for path, index in self.extra:
            if not path.is_file():
                continue
            face = Face(path, index)
            self.faces.append(face)
            if face.typeface.unicharToGlyph(code):
                return face
        return None

    def runs(self, text, primary):
        text = unicodedata.normalize("NFC", text)
        try:
            groups = groupby(text, lambda c: self._choose(c, primary))
            runs = [(face, "".join(chars)) for face, chars in groups]
        except ValueError as error:
            raise ValueError(f"{error} / 화면 문구 {text!r}") from error
        if text.strip():
            self.checked.add((primary, text))
        return runs

    def report(self):
        return {
            "version": 1,
            "lines": len(self.checked),
            "fallback": {
                face.path.name: "".join(sorted({c for (c, _), used in self.used.items() if used is face}))
                for face in self.faces[2:]
                if face in self.used.values()
            },
        }
