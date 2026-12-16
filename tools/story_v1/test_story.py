"""네트워크·업로드 없이 연출표, 녹음 입력, 실적 대조를 시험한다."""
import csv
import json
import io
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PLANNING = ROOT / "기획"
sys.path[:0] = [str(ROOT / "tools"), str(PLANNING), str(PLANNING / "새쇼츠")]
import narrate
import story_v1 as story
import make_timeline
from 대본검사 import main
from 연출성과_v1 import report


class Editing(unittest.TestCase):
    def setUp(self):
        self.plan = story.read(HERE / "shorts.json")
        self.long = story.read(HERE / "long.json")

    def test_six_ranges_and_gap(self):
        for fmt, group in story.BANDS.items():
            for topic, (a, b) in group.items():
                for t in (a, b):
                    self.assertIn("권장 안", story.timing(fmt, topic, t))
        self.assertIn("별도 판단", story.timing("long", "전략", 451, "현장 비교"))
        self.assertRaises(ValueError, story.timing, "shorts", "산업", 40)

    def test_only_speech_reaches_leda(self):
        for name, args, fmt in (("shorts", [], "shorts"), ("long", ["--act", "1"], "long")):
            plan = HERE / (name + ".json")
            with patch.object(sys, "argv", ["narrate", str(plan), "--preview", *args]), \
                    patch.object(narrate, "run") as call:
                narrate.main()
            self.assertEqual(call.call_args.kwargs["video_format"], fmt)
            source = story.read(plan)
            script, direction = call.call_args.args[:2]
            self.assertEqual(script.splitlines(), [c["say"] for c in source["cues"] if "say" in c])
            self.assertNotIn(source["cues"][0]["action"], script)
            self.assertIn(story.CAST[source["cues"][0]["who"]][2], direction)
            with patch("sys.stdout", new=io.StringIO()):
                self.assertEqual(main([str(plan), "--strict"]), 0)
        self.assertRaises(ValueError, story.voice, self.long, 3)

    def test_solo_and_silence(self):
        for c in self.plan["cues"]:
            if "who" in c:
                c["who"] = "텅이"
            for key in ("reply", "change", "say"):
                c.pop(key, None)
        story.validate(self.plan)
        self.assertRaises(ValueError, story.voice, self.plan)
        self.assertIn("무언", story.sheet(self.plan))

    def test_invalid_replies(self):
        c = self.plan["cues"][1]
        for key, value in (("who", "덥석"), ("who", "없는 배역"), ("reply", 2),
                           ("change", ""), ("say", self.plan["cues"][0]["say"])):
            with self.subTest(key=key), patch.dict(c, {key: value}):
                self.assertRaises(ValueError, story.validate, self.plan)
        self.plan["cues"][-1]["who"] = "줄리"
        del self.plan["cues"][-1]["reply"], self.plan["cues"][-1]["change"]
        self.assertRaises(ValueError, story.validate, self.plan)

    def test_evidence(self):
        self.plan["cues"][1]["at"] = 2.5
        self.assertRaises(ValueError, story.validate, self.plan)
        self.long["cues"][1].pop("new")
        self.assertRaises(ValueError, story.validate, self.long)
        self.long["cues"][1]["new"] = "본편 자료"
        self.long["level"] = 5
        self.assertRaises(ValueError, story.validate, self.long)
        self.long.update(primary="원문", comparison="동일 기간·단위", korea="국내 비교")
        story.validate(self.long)

    def test_binding(self):
        track = story.track(self.plan)
        self.assertEqual(track, [(159, "덥석", "의심"), (375, "덥석", "놀람"), (459, "딱지", "의심")])
        beats = [(i - 1, i, i + 2, "손", c["action"]) for c in self.plan["cues"]
                 for i in [round(c["at"] * 15)]]
        story.bind(self.plan, 480, beats, track)
        for n, b, r in ((460, beats, track), (480, beats[1:], track),
                        (480, beats, [(159, "줄리", "의심"), *track[1:]])):
            self.assertRaises(ValueError, story.bind, self.plan, n, b, r)

    def test_real_cut_duration(self):
        spec = dict(series="해외", title="제목", kicker="장면", duration_topic="서사",
                    cuts=[dict(seconds=45.001, clip="a", caption="근거")])
        with patch("sys.stderr", new=io.StringIO()) as out:
            self.assertEqual(make_timeline.build(spec)["duration"], 45)
        self.assertIn("권장 안", out.getvalue())


class Observation(unittest.TestCase):
    def setUp(self):
        d = TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        for f in ("연출기록_v1", "성과실험", "롱폼성과", "월별정산"):
            self.write(f)
        self.key = "test_AV0001"
        self.row = dict(영상ID=self.key, 공개일="2026-12-01", 검수기록="check.json", 영상SHA256="a"*64)

    def write(self, name, *data):
        filename = name + ".csv"
        with (PLANNING / filename).open(encoding="utf-8-sig") as f:
            fields = next(csv.reader(f))
        with (self.root / filename).open("w", encoding="utf8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(data)

    def add(self, name):
        plan = story.read(HERE / (name + ".json"))
        record = dict(schema="story-v1", video="a"*64, plan=plan, seconds=plan["seconds"],
                      cast_track_checked=name == "shorts")
        (self.root / "check.json").write_text(json.dumps(record), encoding="utf8")
        self.row["버전"] = plan["version"]
        self.write("연출기록_v1", self.row)
        return plan

    def test_missing_and_zero(self):
        self.assertIn("연출 기록 0편", report(self.root))
        self.row.update(관찰초="10.6", 직전유지율7d="65%", 직후유지율7d="63")
        self.add("shorts")
        self.assertIn("성과표 미연결", report(self.root))
        row = dict(영상ID=self.key, 게시일="2026-12-01", 버전="예제_v1", 참여조회48h="0", 제작분="120")
        self.write("성과실험", row)
        ledger = dict(정산월="2026-12", 플랫폼="유튜브", 영상또는공통=self.key, 수익원="광고",
                      실제순입금원화="1200", 별도지출원화="200", 상태="입금완료")
        self.write("월별정산", ledger, dict(ledger, 영상또는공통="공통"), dict(ledger, 플랫폼="틱톡"))
        result = report(self.root, "2026-12")
        for value in ("참여조회 0", "계속시청률 —", "제작 1시간당 500원", "-2.0%p"):
            self.assertIn(value, result)
        self.assertIn("정산 미확인", report(self.root, "2026-11"))
        for change in (dict(상태="예상"), dict(별도지출원화="")):
            self.write("월별정산", dict(ledger, **change))
            self.assertIn("정산 미확인", report(self.root, "2026-12"))
        self.write("월별정산", ledger, ledger)
        self.assertRaises(ValueError, report, self.root, "2026-12")
        self.write("성과실험", dict(row, 버전="다른 버전"))
        self.assertRaises(ValueError, report, self.root)

    def test_long_link_and_duplicates(self):
        self.row["기획번호"] = "시험용1"
        plan = self.add("long")
        row = {"기획번호": "시험용1", "제목": plan["title"], "공개일": "2026-12-01",
               "제작분": "120", "7일시청시간_시간": "8", "28일시청시간_시간": "20"}
        self.write("롱폼성과", row)
        self.assertIn("제작 1시간당 10.00h", report(self.root))
        self.write("롱폼성과", row, row)
        self.assertRaises(ValueError, report, self.root)
        self.write("롱폼성과", dict(row, 제목="다른 본편"))
        self.assertRaises(ValueError, report, self.root)

    def test_wrong_fingerprint_and_time(self):
        self.add("shorts")
        for edits in (dict(영상SHA256="b"*64), dict(관찰초="2"), dict(버전="v2")):
            self.write("연출기록_v1", dict(self.row, **edits))
            self.assertRaises(ValueError, report, self.root)


if __name__ == "__main__":
    unittest.main()
