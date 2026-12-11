"""python3 -B 기획/성과요약_테스트.py"""
import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import 성과요약 as summary


class SummaryTests(unittest.TestCase):
    def read(self, *rows, fields=summary.FIELDS):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "실험.csv"
            with path.open("w", newline="", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(f, fieldnames=fields)
                writer.writeheader()
                for i, row in enumerate(rows, 1):
                    writer.writerow({"번호": str(i), "시리즈": "국내", "엔딩": "결론", **row})
            return summary.read_rows(path)

    def test_plans_and_missing(self):
        rows = self.read({}, {"참여조회48h": "null", "제작분": 40}, {"엔딩": "질문", "메모": "예약"})
        self.assertFalse(rows)
        self.assertEqual(summary.stats(rows), [(None, 0)] * 8)
        self.assertIn("| 전체 | 0 | — |", summary.report(rows))

    def test_weighted_pairs_and_medians(self):
        rows = self.read(
            {"참여조회48h": 100, "구독증가48h": 2, "계속시청률48h": "70%", "평균조회율48h": 120,
             "엔딩직전유지율48h": 71, "마지막유지율48h": 69},
            {"참여조회48h": 900, "구독증가48h": 0, "계속시청률48h": 40, "평균조회율48h": 40,
             "엔딩직전유지율48h": 59, "마지막유지율48h": 63, "시리즈": "해외", "엔딩": "질문"},
            {"참여조회48h": "2,000", "구독증가48h": "—", "엔딩직전유지율48h": 50},
            {"구독증가48h": 4}, {"참여조회48h": 0, "구독증가48h": 0})
        self.assertEqual(summary.stats(rows), [(500, 4), (2, 2), (55, 2), (80, 2), (-1, 2)] + [(None, 0)] * 3)
        result = summary.report(rows)
        self.assertIn("| 해외 · 질문 | 1 | 900.00 (1) | 0.00 (1)", result)
        self.assertIn("| 국내 · 결론 | 4 |", result)

    def test_known_people_vs_missing(self):
        rows = self.read(
            {"참여조회48h": 200, "구독증가48h": 3, "확인지인구독48h": 2, "평균시청초48h": 15.5, "외부문의48h": 1},
            {"참여조회48h": 300, "구독증가48h": 1, "확인지인구독48h": 0, "평균시청초48h": 20, "외부문의48h": 0},
            {"참여조회48h": 500, "구독증가48h": 2})
        self.assertEqual(summary.stats(rows)[1], (6, 3))
        self.assertEqual(summary.stats(rows)[-3:], [(17.75, 2), (4, 2), (1, 2)])
        with self.assertRaisesRegex(ValueError, "확인지인"):
            self.read({"구독증가48h": 0, "확인지인구독48h": 1})

    def test_three_series_and_endings(self):
        entries = []
        for series, counts in (("국내", (5, 4)), ("해외", (3, 3)), ("꿀팁", (2, 3))):
            for ending, count in zip(("결론", "질문"), counts):
                entries.extend({"시리즈": series, "엔딩": ending, "참여조회48h": 100}
                               for _ in range(count))
        entries[-1]["시리즈"] = "생활꿀팁"
        result = summary.report(self.read(*entries))
        for label, expected in (("전체", 20), ("국내", 9), ("해외", 6), ("꿀팁", 5),
                                ("결론", 10), ("질문", 10), ("꿀팁 · 결론", 2), ("꿀팁 · 질문", 3)):
            self.assertIn(f"| {label} | {expected} | 100.00 ({expected}) |", result)

    def test_workload_and_shares(self):
        rows = self.read(
            {"시리즈": "꿀팁", "소재군": "생활|식품", "참여조회48h": 100, "공유48h": 1, "제작분": 20},
            {"시리즈": "해외", "소재군": "생활|식품", "참여조회48h": 900, "공유48h": 3, "제작분": 40},
            {"참여조회48h": 0, "공유48h": 0, "제작분": 60},
            {"참여조회48h": 2000, "제작분": 0},
            {"공유48h": 30, "제작분": 15})
        self.assertEqual(summary.efficiency(rows), [(500, 3), (4, 2)])
        self.assertEqual(summary.efficiency(rows[-2:]), [(None, 0), (None, 0)])
        self.assertIn("| 소재 · 생활｜식품 | 2 | 1,000.00 (2) | 4.00 (2) |", summary.report(rows))

    def test_invalid_data(self):
        for bad in ({"계속시청률48h": 101}, {"평균조회율48h": "NaN"}, {"공유48h": -1},
                    {"구독증가48h": "0.5"}, {"번호": ""}, {"시리즈": "기타"}, {"엔딩": "기타"},
                    {"게시일": "2026-02-29"}, {"참여조회48h": "2,0,0"}):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "2행"):
                self.read({"참여조회48h": 50, **bad})
        with self.assertRaisesRegex(ValueError, "번호 중복"):
            self.read({"번호": "016", "참여조회48h": 10}, {"번호": "16", "참여조회48h": 100})
        with self.assertRaisesRegex(ValueError, "헤더"):
            self.read(fields=summary.FIELDS[:-1])


if __name__ == "__main__":
    unittest.main()
