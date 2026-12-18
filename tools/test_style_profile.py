import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools import narrate
from tools.style_profile import check, resolve
from tools.story_v1 import read
from tools.story_v1.review import inspect_media


def invoke(*args):
    return subprocess.run([sys.executable, "-B", *map(str, args)],
                          text=True, capture_output=True, encoding="utf-8")


class StyleProfileTest(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.plan = read(Path(__file__).parent / "story_v1" / "shorts.json")
        self.plan["style"] = "손그림"

    def episode(self, name, key=None):
        directory = self.root / name
        directory.mkdir()
        story = directory / "story_v1.json"
        story.write_text(json.dumps(self.plan, ensure_ascii=False), encoding="utf-8")
        if key:
            self.lock(key, directory / "style-lock.json")
        return story

    def lock(self, key, path):
        result = invoke("-m", "tools.style_profile", "lock", key, path)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_cli_switch_a_b_a(self):
        a = self.episode("a", "character-ink@1")
        b = self.episode("b", "editorial-svg@1")
        for path, key in [(a, "character-ink@1"), (b, "editorial-svg@1"), (a, "character-ink@1")]:
            result = invoke("-m", "tools.story_v1", path)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(f"제작 스타일 {key}", result.stdout)
        wrong = invoke("-m", "tools.story_v1", a, "--style-lock", b.with_name("style-lock.json"))
        self.assertNotEqual(wrong.returncode, 0)
        self.assertIn("같은 편 폴더", wrong.stderr)
        svg = check(b.with_name("style-lock.json"))
        self.assertNotIn("settings", svg)
        self.assertEqual(svg["design"]["palette"]["blue"], "#2B468B")

    def test_no_overwrite_unknown_multiple_or_mutated_profiles(self):
        path = self.root / "style-lock.json"
        self.lock("editorial-svg@1", path)
        original = path.read_bytes()
        for key in ("live-action@1", "../editorial-svg@1", "editorial-svg@999",
                    "editorial-svg@1,character-ink@1", "editorial-svg"):
            self.assertNotEqual(invoke("-m", "tools.style_profile", "lock", key, path).returncode, 0)
            self.assertEqual(path.read_bytes(), original)
        corrupted = json.loads(original)
        corrupted["sha256"] = "0" * 64
        path.write_text(json.dumps(corrupted), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "설정이 변경"):
            check(path)
        path.write_text('{"id":"editorial-svg@1","id":"live-action@1","sha256":""}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "중복 키"):
            check(path)

    def test_wrong_medium_and_format(self):
        live = self.episode("live", "live-action@1")
        result = invoke("-m", "tools.story_v1", live)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("일치하지 않습니다", result.stderr)
        lock = self.episode("svg", "editorial-svg@1").with_name("style-lock.json")
        with self.assertRaisesRegex(ValueError, "검증되지"):
            check(lock, format="long")

    def test_voice_switch_and_legacy_without_remote_calls(self):
        a = self.episode("a", "character-ink@1")
        b = self.episode("b", "editorial-svg@1")
        legacy = self.episode("legacy")
        outputs = []
        for path in (a, b, a, legacy):
            with patch.object(sys, "argv", ["narrate", str(path), "--preview"]), \
                 patch.object(narrate, "run") as run, patch.object(narrate.subprocess, "run"):
                narrate.main()
                outputs.append(run.call_args)
        self.assertEqual(outputs[0], outputs[2])
        self.assertEqual(outputs[0], outputs[3])
        self.assertEqual(outputs[0].kwargs["style"], "handdrawn")
        self.assertIsNone(outputs[1].kwargs["style"])
        self.assertIn("덤덤하고 따뜻한 한 화자", outputs[1].args[1])
        self.assertEqual(outputs[0].args[0], outputs[1].args[0])

    def test_svg_review_is_not_character_gate(self):
        _, svg = resolve("editorial-svg@1")
        path = self.root / "video.mp4"
        path.write_bytes(b"fixture")
        dur = str(self.plan["seconds"])
        streams = [
            {"codec_type": "video", "width": 1080, "height": 1920,
             "disposition": {"attached_pic": 0}, "duration": dur},
            {"codec_type": "audio", "duration": dur},
        ]
        with patch("tools.story_v1.review.subprocess.check_output",
                   return_value=json.dumps({"streams": streams}).encode()):
            self.assertFalse(inspect_media(self.plan, path, profile=svg)["cast_track_checked"])
            with self.assertRaises(FileNotFoundError):
                inspect_media(self.plan, path)
            path.with_name("take.json").write_text("{}", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "take.json"):
                inspect_media(self.plan, path, profile=svg)


if __name__ == "__main__":
    unittest.main()
