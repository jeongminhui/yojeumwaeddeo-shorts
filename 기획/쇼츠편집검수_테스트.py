"""python -B 기획/쇼츠편집검수_테스트.py"""
import unittest

from 쇼츠편집검수 import inspect_timeline


class EditingChecks(unittest.TestCase):
    def setUp(self):
        self.graph = dict(id="g1", type="graphic", start=4.691, end=6.145)
        self.last = dict(id="g4", type="graphic", start=14.4, end=21.2)
        self.data = dict(duration=21.2, media=[self.graph, self.last])

    def report(self, **options):
        return "\n".join(inspect_timeline(self.data, **options))

    def test_no_inference_from_graphic_id(self):
        report = self.report()
        self.assertIn("길이 미확인", report)
        self.assertIn("미측정", report)
        self.assertNotIn("[주의]", report)
        self.assertIn("화면 없음", self.report(no_cta=True))

    def test_014(self):
        self.last["cmAt"] = 1.5
        report = self.report(graph_ready=["g1=1.2"])
        self.assertIn("후보", report)
        self.assertIn("6.800초 (32.1%)", report)
        self.assertIn("0.254초", report)
        self.assertEqual(report.count("[주의]"), 2)

    def test_explicit_start_and_no_false_warning_at_limit(self):
        self.last["cmAt"] = 1.5
        self.assertNotIn("[주의]", self.report(cta_start=18.2))
        self.assertIn("[주의]", self.report(cta_start=18.19))
        self.assertNotIn("[주의]", self.report(no_cta=True))

    def test_graph_limit(self):
        self.assertNotIn("[주의]", self.report(graph_ready=["g1=1.2"], min_read=0.254))

    def test_015_answer_boundary(self):
        self.data["header"] = {"titleHTML": "<b>닭한마리</b>&nbsp;칼국수"}
        self.data["captions"] = [dict(start=6.236, end=9.064, text="**닭한마리**\n칼국수")]
        report = self.report(answer="닭한마리 칼국수", reveal_at=6.236)
        self.assertIn("[주의] 상단", report)
        self.assertIn("자막에서 정답 일치 없음", report)
        self.assertIn("overlay.html", report)
        self.assertIn("[주의] 공개 전 자막", self.report(answer="닭한마리칼국수", reveal_at=6.3))

    def test_fact_and_source_in_new_template(self):
        for key in ("fact", "source", "label"):
            with self.subTest(key=key):
                self.graph[key] = "닭한마리 칼국수"
                self.assertIn("자료 화면 문구", self.report(answer="닭한마리칼국수", reveal_at=6.236))
                self.assertNotIn("자료 화면 문구", self.report(answer="닭한마리칼국수", reveal_at=4.691))
                del self.graph[key]

    def test_missing_text(self):
        report = self.report(answer="칼국수", reveal_at=5)
        self.assertEqual(report.count("미확인"), 3)
        self.assertNotIn("일치 없음", report)

    def test_invalid_options(self):
        for options in [dict(cta_start=21.2), dict(cta_start=-1), dict(cta_start=0, no_cta=True),
                        dict(answer="답"), dict(reveal_at=3), dict(answer="", reveal_at=2),
                        dict(min_read=0), dict(min_read=float("nan")), dict(graph_ready=["g1"]),
                        dict(graph_ready=["g1=1.5"]), dict(graph_ready=["g2=1"]),
                        dict(graph_ready=["g1=inf"]), dict(graph_ready=["g1=-1"])]:
            with self.subTest(options=options), self.assertRaises(ValueError):
                self.report(**options)

    def test_invalid_data(self):
        for data in [[], {}, {"duration": True}, {"duration": 0}, {"duration": float("nan")},
                     {"duration": 3, "media": [None]}, {"duration": 3, "media": [{"start": 1}]},
                     {"duration": 4, "captions": [{"start": 1, "end": 5}]}]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                inspect_timeline(data)


if __name__ == "__main__":
    unittest.main()
