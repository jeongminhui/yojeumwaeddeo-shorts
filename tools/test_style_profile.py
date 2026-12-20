import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools import narrate
from tools.style_profile import check, for_story, resolve, runtime_config, start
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

    def test_character_profile_per_format(self):
        from tools.style_profile import catalog
        for fmt, version in (("long", 2), ("shorts", 4)):
            ids = [p["id"] for p in catalog(fmt)]
            self.assertEqual([k for k in ids if k.startswith("character-ink@")],
                             [f"character-ink@{version}"])
            self.assertIn("live-action@2", ids)
            self.assertEqual("editorial-svg@2" in ids, fmt == "shorts")
        path = self.root / "style-lock.json"
        self.lock("character-ink@3", path)
        with self.assertRaisesRegex(ValueError, "검증되지"):
            check(path, format="long")
        with patch.dict(os.environ, YOJEUM_STYLE_LOCK=str(path)):
            config = runtime_config("handdrawn_v3")
            art = config["art"]
            self.assertEqual((art["paper"], art["line"], art["accent"]),
                             ("#fff7e4", "#271f1d", "#f44726"))
            self.assertEqual((config["motion"]["art_fps"], config["render"]["output_fps"]), (15, 30))
        self.assertEqual(resolve("character-ink@2")[1]["production"]["art"]["line"], "#231F20")

    def test_026_unstructured_episode(self):
        self.plan.pop("level")
        self.plan.pop("why")
        self.plan.update(topic="장면", seconds=12, cues=[
            dict(at=3, who="덥석", action="멈춤", say="응?"),
            dict(at=9, who="손님", action="멈춤", say="응?", source="검사용 가정")])
        path = self.episode("drawing", "character-ink@4")
        for command in (("-m", "tools.story_v1", path), ("기획/대본검사.py", path, "--strict")):
            result = invoke(*command)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn("권장", result.stdout)
            self.assertNotIn("손은 이미", result.stdout)
        with patch.object(sys, "argv", ["narrate", str(path), "--preview"]), \
             patch.object(narrate, "run") as run, patch.object(narrate.subprocess, "run"):
            narrate.main()
            self.assertEqual(run.call_args.args[0], "응?\n응?")
            self.assertEqual(run.call_args.args[1], "")
        with self.assertRaises(ValueError):
            read(self.episode("legacy", "character-ink@3"))
        self.plan["cues"][1].pop("source")
        with self.assertRaisesRegex(ValueError, "출처"):
            read(self.episode("no-source", "character-ink@4"))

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

    def test_start_requires_choice_and_writes_only_one_lock(self):
        with patch("tools.style_profile.ROOT", self.root):
            a, b = Path("쇼츠/038_주제"), Path("롱폼/L10_주제")
            with self.assertRaisesRegex(ValueError, "선택"):
                start(a)
            self.assertFalse((self.root / a).exists())
            with self.assertRaisesRegex(ValueError, "검증되지"):
                start(b, "editorial-svg@2")
            self.assertFalse((self.root / b).exists())
            self.assertEqual(start(a, "editorial-svg@2")["id"], "editorial-svg@2")
            path = self.root / a / "style-lock.json"
            self.assertEqual(check(path)["id"], "editorial-svg@2")
            with self.assertRaises(FileExistsError):
                start(a, "character-ink@2")
            self.assertEqual(check(path)["id"], "editorial-svg@2")

    def test_new_production_story_stops_before_narration_without_lock(self):
        with patch("tools.style_profile.ROOT", self.root):
            new = self.root / "쇼츠/999_신규편/story_v1.json"
            legacy = self.root / "쇼츠/026_카디비고추참치/story_v1.json"
            for path in (new, legacy):
                path.parent.mkdir(parents=True)
                path.write_text(json.dumps(self.plan), encoding="utf-8")
            self.assertIsNone(for_story(self.plan, legacy))
            with self.assertRaisesRegex(ValueError, "새 편에 style-lock"):
                for_story(self.plan, new)
            for path in (new, new.with_suffix(".txt")):
                with patch.object(sys, "argv", ["narrate", str(path), "--preview"]), \
                     patch.object(narrate, "run") as run, patch("sys.stderr"):
                    with self.assertRaises(SystemExit) as stop:
                        narrate.main()
                    self.assertEqual(stop.exception.code, 2)
                    run.assert_not_called()
            self.lock("editorial-svg@2", new.with_name("style-lock.json"))
            self.assertEqual(for_story(self.plan, new)["id"], "editorial-svg@2")

    def test_v2_presets_and_render_engine_are_isolated(self):
        profiles = {key: resolve(key + "@2")[1]["production"] for key in (
            "character-ink", "editorial-svg", "live-action")}
        self.assertEqual(len({p["render"]["engine"] for p in profiles.values()}), 3)
        for key, bundle in profiles.items():
            episode = self.episode(key, key + "@2")
            lock = episode.with_name("style-lock.json")
            with patch.dict(os.environ, {"YOJEUM_STYLE_LOCK": str(lock)}):
                self.assertEqual(runtime_config(bundle["render"]["engine"]), bundle)
                with self.assertRaisesRegex(ValueError, "cannot run"):
                    runtime_config("wrong-engine")
        for key in ("character-ink", "editorial-svg"):
            path = self.root / key / "story_v1.json"
            with patch.object(sys, "argv", ["narrate", str(path), "--preview"]), \
                 patch.object(narrate, "run") as run, patch.object(narrate.subprocess, "run"):
                narrate.main()
                self.assertIsNone(run.call_args.kwargs["style"])
                self.assertIn(profiles[key]["voice"]["shorts"], run.call_args.args[1])
                if key == "editorial-svg":
                    self.assertNotIn(profiles["character-ink"]["voice"]["shorts"], run.call_args.args[1])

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
