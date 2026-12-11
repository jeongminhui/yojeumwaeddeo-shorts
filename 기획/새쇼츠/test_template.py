import json
from pathlib import Path
import tempfile
import unittest

from make_timeline import build, create


class TemplateTest(unittest.TestCase):
    def setUp(self):
        self.spec = dict(series="국내", kicker="첫 줄", title="둘째 줄", cuts=[
            dict(seconds=2.25, clip="a", caption="질문"),
            dict(seconds=3, fact="비교", source="출처", caption="근거"),
            dict(seconds=2, clip="b", caption="결론")])

    def test_no_extra_ending_or_audio(self):
        for series in ("국내", "해외"):
            self.spec["series"] = series
            data = build(self.spec)
            self.assertEqual(data["header"]["chip"], series)
            self.assertEqual(len(data["media"]), 3)
            self.assertEqual(data["media"][-1]["src"], "b")
            self.assertEqual(data["captions"][-1]["text"], "결론")
            self.assertEqual(data["captions"][-1]["end"], data["duration"])
            self.assertEqual(data["duration"] * 30, 218)
            self.assertEqual(data["sfx"], [])
            for key in ("voice", "music"):
                self.assertNotIn(key, data)

    def test_opt_in_audio(self):
        data = build(dict(self.spec, voice="vo.wav", music="bg.mp3"))
        self.assertEqual(data["voice"]["file"], "vo.wav")
        self.assertTrue(data["music"]["duck"])

    def test_rejected_inputs(self):
        for patch in [dict(series="꿀팁"), dict(cuts=[]), dict(voice="../old.wav"),
                      dict(cuts=[dict(seconds=2, fact="근거", caption="출처 없음")]),
                      dict(cuts=[dict(seconds=-2, clip="a", caption="끝")])]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                build(dict(self.spec, **patch))

    def test_create_does_not_overwrite(self):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name) / "render"
            source = Path(name) / "input.json"
            source.write_text(json.dumps(self.spec), encoding="utf-8")
            create(source, folder)
            with self.assertRaises(FileExistsError):
                create(source, folder)
            self.assertEqual(set(x.name for x in folder.iterdir()), {"overlay.html", "timeline.json"})
            overlay = (folder / "overlay.html").read_text(encoding="utf-8")
            for term in ("function init(", "window.READY", "function render("):
                self.assertIn(term, overlay)
            for term in ("g4", "댓글", "칼국수"):
                self.assertNotIn(term, overlay)


if __name__ == "__main__":
    unittest.main()
