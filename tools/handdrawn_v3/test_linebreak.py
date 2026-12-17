import unittest

from linebreak import fit_lines


class KoreanWrapTest(unittest.TestCase):
    def test_reported_banana_caption(self):
        self.assertEqual(fit_lines("바나나우유에 커피를 부어?", len, 7),
                         (("바나나우유에", "커피를 부어?"), 1))

    def test_short_caption_keeps_one_line(self):
        self.assertEqual(fit_lines("커피를 부어?", len, 15), (("커피를 부어?",), 1))

    def test_manual_meaningful_break_wins(self):
        self.assertEqual(fit_lines("바나나우유에\n커피를 부어?", len, 20)[0],
                         ("바나나우유에", "커피를 부어?"))

    def test_number_with_unit(self):
        rows, _ = fit_lines("본사가 500만 원을 줬어요.", len, 10)
        self.assertTrue(any("500만 원을" in row for row in rows))
        with self.assertRaisesRegex(ValueError, "단위"):
            fit_lines("본사가 500만\n원을 줬어요.", len, 20)

    def test_keeps_brackets_and_punctuation(self):
        self.assertTrue(any("( 새 제품 )" in row for row in
                            fit_lines("이제 ( 새 제품 ) 출시", len, 11)[0]))
        with self.assertRaises(ValueError):
            fit_lines("부어\n?", len, 20)

    def test_very_long_unbroken_word_fails_until_edited(self):
        with self.assertRaisesRegex(ValueError, "의미 단위"):
            fit_lines("초장문무공백고유명사를그대로살립니다", len, 8)

    def test_width_is_measured_not_character_count(self):
        measure = lambda row: sum(2 if c == "W" else 1 for c in row)
        self.assertEqual(fit_lines("WWW 가나", measure, 6)[0], ("WWW", "가나"))

    def test_cannot_request_three_rows(self):
        with self.assertRaisesRegex(ValueError, "두 줄"):
            fit_lines("한 줄\n두 줄\n세 줄", len, 20)


if __name__ == "__main__":
    unittest.main()
