"""python3 -B 기획/본편점검_테스트_v1.py"""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from 본편점검_v1 import DEFAULT, report


class ReportTest(unittest.TestCase):
    def render(self, *rows):
        with DEFAULT.open(encoding="utf-8-sig", newline="") as source:
            fields = next(csv.reader(source))
        with TemporaryDirectory() as folder:
            path = Path(folder) / "test.csv"
            with path.open("w", newline="", encoding="utf-8-sig") as out:
                writer = csv.DictWriter(out, fieldnames=fields)
                writer.writeheader()
                for i, values in enumerate(rows):
                    writer.writerow({"기획번호": f"L{i}", "공개일": "2026-01-01", **values})
            before = path.read_bytes()
            result = report(path)
            self.assertEqual(path.read_bytes(), before)
            return result

    def test_windows_and_percent(self):
        result = self.render({"제목": "커피 | 예시", "7일쇼츠유입조회": "120", "7일전체조회": "1,200",
                              "30초유지율": "55.5%", "7일시청시간_시간": 9, "28일시청시간_시간": 18, "제작분": 90})
        self.assertIn("커피 ｜ 예시 | 120 / 1,200 | 10.00% | 55.50% | 9.00 | 6.00 | 18.00 | 12.00", result)

    def test_unpublished(self):
        self.assertIn("측정 전", self.render({"공개일": "", "제작분": 5, "7일전체조회": 800}))

    def test_missing_and_zero(self):
        result = self.render({"7일전체조회": 10, "7일시청시간_시간": 0, "제작분": 60},
                             {"7일전체조회": 10, "7일쇼츠유입조회": 0, "30초유지율": "71"})
        self.assertIn("L0 | — | — | — | 0.00 | 0.00 | — | —", result)
        self.assertIn("L1 | 0 / 10 | 0.00% | 71.00%", result)

    def test_zero_denominators(self):
        result = self.render({"7일전체조회": 0, "7일쇼츠유입조회": 0, "제작분": 0, "28일시청시간_시간": 2})
        self.assertIn("0 / 0 | — | — | — | — | 2.00 | —", result)

    def test_bad_values(self):
        for row in ({"7일쇼츠유입조회": 11, "7일전체조회": 10},
                    {"공개일": "2026-02-31"}, {"7일전체조회": "1.5"},
                    {"제작분": -4}, {"7일시청시간_시간": 2, "28일시청시간_시간": 1}):
            with self.subTest(row=row), self.assertRaisesRegex(ValueError, "2행"):
                self.render(row)

    def test_duplicate(self):
        with self.assertRaisesRegex(ValueError, "중복"):
            self.render({"기획번호": "L06"}, {"기획번호": "L06"})


if __name__ == "__main__":
    unittest.main()
