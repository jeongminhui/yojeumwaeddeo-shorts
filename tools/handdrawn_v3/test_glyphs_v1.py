"""글꼴 검사와 실제 렌더 경로의 회귀 테스트. 네트워크나 게시 권한은 필요 없다."""

import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import unicodedata

from PIL import Image, ImageDraw, ImageFont

import build
import ink
from glyphs_v1 import Fonts
from glyphs_v1.pillow import LineFont, draw_centered
from prepare_pillow_v2 import LONG, prepare


DIRECTORY = LONG / "v1"
MARKS = Path(__file__).with_name("glyphs_v1") / "InkMarks.otf"


class GlyphTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, INK_FONTS=str(DIRECTORY))
        env.start()
        self.addCleanup(env.stop)
        # 운영체제 글꼴 없이도 문제가 재현된 문구를 전부 표시해야 한다.
        fallback = patch("glyphs_v1._fallbacks", return_value=[(MARKS, 0)])
        fallback.start()
        self.addCleanup(fallback.stop)
        ink.load_fonts(DIRECTORY)

    def test_original_problem_and_real_mieum(self):
        jua = ImageFont.truetype(str(DIRECTORY / "Jua-Regular.ttf"), 48)
        self.assertEqual(bytes(jua.getmask("…")), bytes(jua.getmask("□")))
        self.assertNotEqual(bytes(jua.getmask("ㅁ")), bytes(jua.getmask("□")))
        self.assertFalse(ink.fonts.faces[0].typeface.unicharToGlyph(ord("…")))
        for primary in (0, 1):
            runs = ink.fonts.runs(unicodedata.normalize("NFD", "한글 ㅁ"), primary)
            self.assertEqual(runs, [(ink.fonts.faces[primary], "한글 ㅁ")])

    def test_pillow_and_skia_share_supported_characters(self):
        for text in ("점·사주", "‘AI’와 ‘사주’ 동시 언급량", "…?", "하나, 둘… 다섯!", "₩ × ÷ ↓ │"):
            for primary in (0, 1):
                pil = LineFont(48, primary == 0)
                pieces = pil.runs(text)
                _, _, runs = ink._layout(text, 48, primary)
                self.assertEqual("".join(p for p, _, _ in runs), text)
                self.assertEqual([p for _, p in pieces], [p for p, _, _ in runs])
                for part, _, font in runs:
                    self.assertTrue(all(font.textToGlyphs(part)))
                for font, part in pieces:
                    if part.strip():
                        self.assertIsNotNone(font.getmask(part).getbbox())
        self.assertEqual(ink.fonts.report()["fallback"], {"InkMarks.otf": "·×÷‘’…₩↓│"})

    def test_highlight_width_and_alignment(self):
        width, runs = ink.caption_layout("처음 *점·사주* 봤어요…")
        self.assertEqual("".join(s for s, _, _, col in runs if col == ink.Y), "점·사주")
        offset = 0
        for s, x, f, _ in runs:
            self.assertAlmostEqual(offset, x)
            offset += f.measureText(s)
        self.assertAlmostEqual(width, offset)
        self.assertRaises(ValueError, ink.caption_layout, "**")

    def test_original_style_when_covered(self):
        for hand in (False, True):
            text = "우리 집에선?"
            f = ImageFont.truetype(str(DIRECTORY / ("Gaegu-Bold.ttf" if hand else "Jua-Regular.ttf")), 42)
            a = Image.new("L", (450, 100))
            b = a.copy()
            l, t, r, bot = f.getbbox(text)
            ImageDraw.Draw(a).text((225-(l+r)/2, 50-(t+bot)/2), text, font=f, fill=255)
            draw_centered(ImageDraw.Draw(b), (225, 50), text, 42, 255, 450, hand, 0, 0)
            self.assertEqual(a.tobytes(), b.tobytes())

    def test_pillow_fits_mixed_line_and_ink_is_visible(self):
        im = Image.new("L", (600, 120))
        draw_centered(ImageDraw.Draw(im), (300, 60), "점·사주  ‘AI’… " * 3, 55, 255, 400, False, 2, 100)
        l, t, r, b = im.getbbox()
        self.assertTrue(96 < l < 150 and 450 < r < 504 and 0 < t < b < 120)
        im = Image.new("L", (120, 120))
        draw_centered(ImageDraw.Draw(im), (60, 60), "…", 55, 255, 110, True, 0, 0)
        self.assertIsNotNone(im.getbbox())

    def test_bad_caption_stops_before_mix(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(build.sound, "mix") as mix:
            dest = Path(tmp) / "take"
            for char in ["□", "�", "🫠", "\u200b", "\t", "\r"]:
                with self.assertRaisesRegex(ValueError, f"U\\+{ord(char):04X}"):
                    build.render(dest, DIRECTORY, 1, None, [(0, 1, "한"+char+"글")],
                                 bytes(3200), None, None, [], [], beats=[])
            mix.assert_not_called()
            self.assertFalse(dest.exists())

    def test_caption_wrap_keeps_emphasis_on_both_lines(self):
        ink.load_fonts(DIRECTORY)
        rows, scale = ink.caption_blocks("*바나나우유에\n커피를* 부어?")
        words = ["".join(run[0] for run in line) for _, line in rows]
        self.assertEqual(words, ["바나나우유에", "커피를 부어?"])
        self.assertEqual(rows[0][1][0][-1], ink.Y)
        self.assertEqual(rows[1][1][0][-1], ink.Y)
        self.assertEqual(rows[1][1][-1][-1], ink.W)
        self.assertEqual(scale, 1)

    def test_too_long_caption_stops_before_mix(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(build.sound, "mix") as mix:
            dest = Path(tmp) / "take"
            with self.assertRaisesRegex(ValueError, "의미 단위"):
                build.render(dest, DIRECTORY, 1, None, [(0, 1, "한" * 80)],
                             bytes(3200), None, None, [], [], beats=[])
            mix.assert_not_called()
            self.assertFalse(dest.exists())

    def test_bad_dynamic_label_or_cover_stops(self):
        with self.assertRaisesRegex(ValueError, "U\\+1FAE0"):
            ink.frame(3, lambda t: ink.txt("얼굴🫠", 100, 100, 40))
        with self.assertRaisesRegex(ValueError, "U\\+1FAE0"):
            draw_centered(None, (0, 0), "표지🫠", 50, 255, 100, True, 0, 0)

    def test_standalone_folder_preserves_old_versions(self):
        with tempfile.TemporaryDirectory() as tmp:
            for module in ("ink", "ink6"):
                dest = Path(tmp) / module
                prepare(dest, module)
                self.assertTrue((dest / (module + ".py")).is_file())
                self.assertEqual((dest / "glyphs_v1/InkMarks.otf").read_bytes(), MARKS.read_bytes())
                self.assertTrue(Fonts(dest).runs("점·사주", 1))
                self.assertRaises(FileExistsError, prepare, dest, module)


if __name__ == "__main__":
    unittest.main()
