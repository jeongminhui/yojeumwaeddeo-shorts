import unittest
from datetime import datetime
from tools import daily_topics as radar


def row(title, region="KR", source="Google Trends", rank=0):
    return dict(title=title, region=region, source=source, rank=rank, context="")


class RadarTest(unittest.TestCase):
    def test_region_quota_not_applied(self):
        rows = [row(f"가격 비교 {i}", "JP") for i in range(7)]
        rows += [row("할인 정보", "KR", rank=23)]
        self.assertEqual([x["regions"] for x in radar.combine(rows, set())[:5]], [{"JP"}] * 5)

    def test_duplicate_and_exclusions(self):
        rows = [row("헬스장 가격"), row("고추 참치 출시"), row("다이소 신상"), row("다이소신상", "JP", "YouTube")]
        result = radar.combine(rows, {"고추참치"})
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["evidence"], {"Google Trends", "YouTube"})

    def test_source_text_cannot_inject_links_or_mentions(self):
        s = radar.safe("가격 | @octocat ![img](https://test.invalid)\n새 문장")
        self.assertNotRegex(s, r"[|@\[\n]")
        self.assertNotIn("test.invalid", s)

    def test_rss_namespaces(self):
        xml = b'<rss xmlns:ht="abc"><channel><item><title>hello</title><ht:news_item><ht:news_item_title>price</ht:news_item_title></ht:news_item></item></channel></rss>'
        self.assertEqual(list(radar.rss_rows(xml, "KR"))[0]["context"], "price")

    def test_empty_report_is_not_fabricated(self):
        self.assertNotIn("80점", radar.render([], datetime(2026, 12, 17)))
