import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import narrate


class NarrationTest(unittest.TestCase):
    def test_episode(self):
        root = Path(__file__).resolve().parents[1]
        text = narrate.read_script(root / "쇼츠/017_치이카와해피밀/B안_대본_업로드세트.md")
        self.assertTrue(text.startswith("햄버거 세트 사려고,"))
        self.assertTrue(text.endswith("줄 서서라도 사시나요?"))
        self.assertNotIn("https:", text)
        self.assertNotIn("#", text)

    def test_only_one_script(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "대본.md"
            section = "## AI 내레이션 입력 문장\n> 설명\n```\n첫 줄\n다음 줄\n```\n"
            path.write_text(section + "## 자막\n화면", encoding="utf-8-sig")
            self.assertEqual(narrate.read_script(path), "첫 줄\n다음 줄")
            for invalid in ("", "## 제목\n다른 내용", section * 2, section.replace("첫 줄\n다음 줄", "")):
                path.write_text(invalid, encoding="utf-8")
                with self.assertRaises(ValueError):
                    narrate.read_script(path)

    @patch.object(narrate.subprocess, "run", side_effect=OSError)
    def test_dispatch(self, gh):
        with self.assertRaises(OSError):
            narrate.run("첫 줄\n둘째 줄", "살짝 쉬기", True, None)
        body = json.loads(gh.call_args.kwargs["input"])
        self.assertEqual(body["inputs"], dict(channel="요즘왜떠", format="shorts", script="첫 줄\n둘째 줄",
                                               direction="살짝 쉬기", preview=True))
        with self.assertRaises(OSError):
            narrate.run("첫 줄", "", False, Path("예시.wav"), video_format="long")
        self.assertEqual(json.loads(gh.call_args.kwargs["input"])["inputs"],
                         dict(channel="요즘왜떠", format="long", script="첫 줄", direction="", preview=False))

    @patch.object(narrate.subprocess, "run", side_effect=OSError)
    def test_voice_dispatch(self, gh):
        with self.assertRaises(OSError):
            narrate.run("첫 줄", "", True, None, voice="zephyr")
        self.assertEqual(json.loads(gh.call_args.kwargs["input"])["inputs"]["voice"], "Zephyr")
        with self.assertRaises(OSError):
            narrate.run("첫 줄", "", True, None, video_format="tiktok", voice="Kore")
        inputs = json.loads(gh.call_args.kwargs["input"])["inputs"]
        self.assertEqual((inputs["format"], inputs["voice"]), ("shorts", "Kore"))
        # 비우거나 생략하면 기존 요청과 같은 입력을 보낸다.
        for blank in (None, "", "  "):
            with self.assertRaises(OSError):
                narrate.run("첫 줄", "", True, None, voice=blank)
            self.assertNotIn("voice", json.loads(gh.call_args.kwargs["input"])["inputs"])
        with self.assertRaisesRegex(ValueError, "지원하지 않는 목소리"):
            narrate.run("첫 줄", "", True, None, voice="Unknown")
        self.assertEqual(gh.call_count, 5)

    def test_local_styles(self):
        source = Path(__file__).resolve().parents[1] / "기획" / "새쇼츠" / "make_narration.py"
        spec = importlib.util.spec_from_file_location("local_leda", source)
        local = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(local)
        preset = json.loads(local.PRESET_PATH.read_text(encoding="utf-8"))
        short = local.style_for(preset, "shorts", "  숫자를 강조하세요. ")
        self.assertEqual(short.count("친구에게 방금 발견한 이야기를 들려주듯"), 1)
        self.assertIn("끝 음절을 짧고 선명하게", short)
        self.assertTrue(short.endswith("이번 편 연출: 숫자를 강조하세요."))
        self.assertNotIn("친구에게 방금 발견한 이야기를 들려주듯", local.style_for(preset, "long"))

    @patch.object(narrate.subprocess, "run", side_effect=OSError)
    def test_tiktok_uses_same_style_in_both_paths(self, gh):
        spec = importlib.util.spec_from_file_location("local_leda", narrate.PRESET_PATH.with_name("make_narration.py"))
        local = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(local)
        preset = json.loads(local.PRESET_PATH.read_text(encoding="utf-8"))
        for preview, note in ((True, ""), (False, "  비교 금액을 강조하세요. ")):
            with self.assertRaises(OSError):
                narrate.run("첫 문장.\n마지막 답.", note, preview, None, video_format="tiktok")
            inputs = json.loads(gh.call_args.kwargs["input"])["inputs"]
            self.assertEqual(inputs["format"], "shorts")
            self.assertEqual(inputs["script"], "첫 문장.\n마지막 답.")
            self.assertEqual(inputs["preview"], preview)
            style = local.style_for(preset, "tiktok", note)
            self.assertEqual(local.style_for(preset, "shorts", inputs["direction"]), style)
            self.assertEqual(style.count("친구에게 방금 발견한 이야기를 들려주듯"), 1)
            self.assertEqual(style.count(preset["tiktok_direction"]), 1)
            self.assertTrue(style.endswith(note.strip() or preset["tiktok_direction"]))

    @patch("builtins.print")
    def test_pace(self, output):
        narrate.report_pace("오늘은,\n여기요!", 1.0)
        self.assertIn("6.00음절/초", output.call_args.args[0])
        narrate.report_pace("3.2배예요.", 1.0)
        self.assertIn("한글", output.call_args.args[0])


if __name__ == "__main__":
    unittest.main()
