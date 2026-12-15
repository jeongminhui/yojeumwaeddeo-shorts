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
                    writer.writerow({"번호": str(i), "시리즈": "국내", "엔딩": "결론형", **row})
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
        self.assertIn("| 해외 · 경험질문형 | 1 | 900.00 (1) | 0.00 (1)", result)
        self.assertIn("| 국내 · 결론형 | 4 |", result)

    def test_known_people_vs_missing(self):
        rows = self.read(
            {"참여조회48h": 200, "구독증가48h": 3, "확인지인구독48h": 2, "평균시청초48h": 15.5, "외부문의48h": 1},
            {"참여조회48h": 300, "구독증가48h": 1, "확인지인구독48h": 0, "평균시청초48h": 20, "외부문의48h": 0},
            {"참여조회48h": 500, "구독증가48h": 2})
        self.assertEqual(summary.stats(rows)[1], (6, 3))
        self.assertEqual(summary.stats(rows)[-3:], [(17.75, 2), (4, 2), (1, 2)])
        with self.assertRaisesRegex(ValueError, "확인지인"):
            self.read({"구독증가48h": 0, "확인지인구독48h": 1})

    def test_pilot(self):
        with summary.DEFAULT_FILE.open(encoding="utf-8-sig") as f:
            plans = list(csv.DictReader(f))
        self.assertEqual(len(plans), 20)
        self.assertCountEqual([r["시리즈"] for r in plans], ["해외"] * 12 + ["국내"] * 8)
        self.assertCountEqual([(r["번호"], r["연계계획"]) for r in plans if r["연계계획"]],
                              [("S02", "L1"), ("S04", "L1"), ("S06", "L2"),
                               ("S08", "L2"), ("S11", "L3"), ("S13", "L3")])

    def test_consumer_economy(self):
        rows = self.read({"시리즈": "생활경제", "참여조회48h": 100})
        self.assertIn("| 생활경제 · 결론형 | 1 | 100.00 (1)", summary.report(rows))

    def test_choice_alias_and_action_are_independent(self):
        rows = self.read(
            {"엔딩": "A/B", "행동유도": "댓글", "참여조회48h": 200, "참여조회7d": 500},
            {"엔딩": "선택형", "행동유도": "없음", "참여조회48h": 100, "참여조회7d": 300},
            {"엔딩": "경험질문형", "행동유도": "댓글", "참여조회48h": 50, "참여조회7d": 100})
        for period in ("48h", "7d"):
            report = summary.report(rows, period)
            self.assertIn("| 국내 · 선택형 | 2 |", report)
            self.assertIn("| 엔딩 · 선택형 | 2 |", report)
            self.assertIn("| 엔딩 · 경험질문형 | 1 |", report)
            self.assertIn("| 행동유도 · 없음 | 1 |", report)
            self.assertIn("| 행동유도 · 댓글 | 2 |", report)

    def test_windows_and_endings(self):
        rows = self.read(
            {"참여조회48h": 100, "구독증가48h": 5, "참여조회7d": 200, "구독증가7d": 6},
            {"시리즈": "해외", "엔딩": "경험질문형", "참여조회48h": 100},
            {"엔딩": "후속예고형", "참여조회7d": 0, "연계계획": "L1"},
            {"엔딩": "경험질문형", "엔딩직전유지율7d": "82%", "마지막유지율7d": 70})
        self.assertIn("| 전체 | 2 | 100.00 (2) | 50.00 (1)", summary.report(rows))
        week = summary.report(rows, "7d")
        self.assertIn("| 전체 | 3 | 100.00 (2) | 30.00 (1)", week)
        self.assertIn("| 후속예고형 | 1 | 0.00 (1)", week)
        self.assertIn("12.00 (1)", week)
        self.assertIn("연계 계획 1편, 실제 관련 롱폼 기록 0편", week)
        with self.assertRaisesRegex(ValueError, "확인지인"):
            self.read({"구독증가7d": 0, "확인지인구독7d": 1})

    def test_legacy(self):
        rows = self.read({"시리즈": "생활꿀팁", "엔딩": "질문", "참여조회48h": 8},
                         fields=summary.OLD_FIELDS)
        self.assertIn("| 꿀팁 · 경험질문형 | 1 | 8.00 (1)", summary.report(rows))
        self.assertEqual(summary.window(rows, "7d"), [])
        with self.assertRaisesRegex(ValueError, "시리즈"):
            self.read({"시리즈": "꿀팁", "참여조회48h": 1})

    def test_long(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "본편.csv"
            path.write_text("기획번호,7일쇼츠유입조회,7일전체조회,7일시청시간_시간,7일평균시청초,7일구독증가,제작분\n"
                            "L1,0,30,1.5,180,,100\nL2,,,,,,20\n", encoding="utf-8-sig")
            out = summary.long_report(path)
            self.assertIn("| L1 | 0.00 | 30.00 | 1.50 | 180.00 | — | 100.00 |", out)
            self.assertNotIn("| L2 |", out)

    def test_workload_and_shares(self):
        rows = self.read(
            {"시리즈": "국내", "소재군": "생활|식품", "참여조회48h": 100, "공유48h": 1, "제작분": 20},
            {"시리즈": "해외", "소재군": "생활|식품", "참여조회48h": 900, "공유48h": 3, "제작분": 40},
            {"참여조회48h": 0, "공유48h": 0, "제작분": 60},
            {"참여조회48h": 2000, "제작분": 0},
            {"공유48h": 30, "제작분": 15})
        self.assertEqual(summary.efficiency(rows), [(500, 3), (4, 2)])
        self.assertEqual(summary.efficiency(rows[-2:]), [(None, 0), (None, 0)])
        self.assertIn("| 소재 · 생활｜식품 | 2 | 1,000.00 (2) | 4.00 (2) |", summary.report(rows))

    def test_grouped_periods(self):
        rows = self.read(
            {"실용정보": "있음", "행동유도": "댓글", "엔딩": "경험질문형", "참여조회48h": 200,
             "유효경험댓글48h": 2, "공유48h": 1, "참여조회7d": 400, "유효경험댓글7d": 3},
            {"실용정보": "있음", "행동유도": "없음", "엔딩": "경험질문형", "참여조회48h": 800,
             "유효경험댓글48h": 0, "구독증가48h": 4, "참여조회7d": 1000},
            {"실용정보": "없음", "행동유도": "구독", "참여조회48h": 0, "유효경험댓글48h": 1},
            {"실용정보": "없음", "행동유도": "관련동영상", "참여조회7d": 300, "유효경험댓글7d": 0},
            {"엔딩": "", "참여조회48h": 500, "유효경험댓글48h": 6})
        short = summary.report(rows)
        self.assertIn("| 실용정보 · 있음 | 2 | 5.00 (1) | 5.00 (1) | 2.00 (2) |", short)
        self.assertIn("| 엔딩 · 경험질문형 | 2 | 5.00 (1) | 5.00 (1) | 2.00 (2) |", short)
        self.assertIn("| 행동유도 · 없음 | 1 | 5.00 (1) | — | 0.00 (1) |", short)
        self.assertIn("| 행동유도 · 구독 | 1 | — | — | — |", short)
        week = summary.report(rows, "7d")
        self.assertIn("| 실용정보 · 있음 | 2 | — | — | 7.50 (1) |", week)
        self.assertIn("| 행동유도 · 관련동영상 | 1 | — | — | 0.00 (1) |", week)
        self.assertIn("| 행동유도 · 댓글 | 1 | — | — | 7.50 (1) |", week)

    def test_practical_comparison(self):
        rows = self.read(
            {"소재군": "뷰티", "실용정보": "있음", "참여조회48h": 100, "구독증가48h": 1,
             "확인지인구독48h": 1, "공유48h": 0, "참여조회7d": 200, "공유7d": 2},
            {"소재군": "뷰티", "실용정보": "있음", "참여조회48h": 900, "구독증가48h": 10},
            {"소재군": "뷰티", "실용정보": "없음", "참여조회48h": 500, "구독증가48h": 2,
             "확인지인구독48h": 0, "참여조회7d": 1000, "공유7d": 0},
            {"소재군": "뷰티", "시리즈": "해외", "실용정보": "없음", "참여조회48h": 500, "공유48h": 3},
            {"소재군": "식품", "실용정보": "없음", "참여조회48h": 500, "공유48h": 3},
            {"소재군": "뷰티", "실용정보": "없음", "참여조회48h": 0, "공유48h": 0})
        short = summary.report(rows)
        self.assertIn("| 국내 · 뷰티 | 0.00 (1) | 4.00 (1) | — | — |", short)
        self.assertIn("| 실용정보 · 있음 | 2 | 11.00 (2) | 0.00 (1) | — | — | 0.00 (1) |", short)
        self.assertIn("| 국내 · 뷰티 | — | — | 10.00 (1) | 0.00 (1) |", summary.report(rows, "7d"))
        for subset in (rows[:2] + rows[3:], self.read(
                {"실용정보": "있음", "참여조회48h": 100, "공유48h": 0},
                {"실용정보": "없음", "참여조회48h": 200, "공유48h": 0})):
            self.assertIn("비교할 자료가 아직 없습니다", summary.report(subset))

    def test_partial_and_unmeasured(self):
        for period in ("48h", "7d"):
            self.assertIn("| 실용정보 · 없음 | 0 | — | — | — |", summary.report([], period))
        rows = self.read({"참여조회48h": 120, "행동유도": "댓글"}, fields=summary.PILOT_FIELDS)
        self.assertIn("| 행동유도 · 댓글 | 1 | — | — | — |", summary.report(rows))
        self.assertFalse(self.read({"실용정보": "없음", "행동유도": "없음"}))
        self.assertEqual(len(self.read({"유효경험댓글48h": 0})), 1)

    def test_group_validation(self):
        for bad in ({"실용정보": "있다"}, {"행동유도": "댓글·구독"}, {"행동유도": "공유"},
                    {"유효경험댓글48h": "1.5"}, {"유효경험댓글7d": -2}):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "2행"):
                self.read(bad)

    def test_funnel_windows(self):
        rows = self.read({"피드표시48h": "1,000", "25%지점유지율48h": "111%",
                          "50%지점유지율7d": 42}, {"피드표시48h": 0})
        self.assertIn("500.00 (2)", summary.report(rows))
        self.assertIn("111.00 (1)", summary.report(rows))
        self.assertNotIn("111.00 (1)", summary.report(rows, "7d"))
        self.assertIn("42.00 (1)", summary.report(rows, "7d"))
        old = self.read({"참여조회48h": 20}, fields=summary.PREVIOUS_FIELDS)
        self.assertIsNone(old[0]["피드표시48h"])
        with self.assertRaises(ValueError):
            self.read({"피드표시7d": "2.5"})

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
