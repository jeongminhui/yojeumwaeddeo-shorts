import unittest
from pathlib import Path

from timing import animtime, caption_at, is_phone


class TimingTest(unittest.TestCase):
    def test_phone_and_caption_appear_once_at_three_seconds(self):
        times = [animtime(i) for i in range(408)]
        expected = list(range(45, 64))
        self.assertEqual([i for i, t in enumerate(times) if is_phone(t)], expected)
        self.assertEqual(
            [i for i, t in enumerate(times) if caption_at(t) == "미국 래퍼 *카디비*가"], expected
        )
        srt = Path(__file__).with_name("026_ko_handdrawn_v2.srt").read_text(encoding="utf-8")
        self.assertEqual(srt.count("미국 래퍼 카디비가"), 1)
        self.assertIn("00:00:03,000 --> 00:00:04,267\n미국 래퍼 카디비가", srt)

    def test_both_reactions_hold_five_drawings(self):
        for start, t in [(40, 2.65), (153, 9.871)]:
            self.assertLess(animtime(start - 1), t)
            self.assertEqual([animtime(i) for i in range(start, start + 5)], [t] * 5)
            self.assertAlmostEqual(animtime(start + 5), (start + 5) / 15 - (1 / 3 if start == 40 else 2 / 3))
            self.assertIsNone(caption_at(t))


if __name__ == "__main__":
    unittest.main()
