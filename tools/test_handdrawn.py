"""실제 합성이나 워크플로 실행 없이 두 음성 경로와 입력 검사를 확인한다."""

import importlib.util
import json
import struct
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

import narrate

STYLE = narrate.PRESET_PATH.parent / "손그림"


def load_module(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class HanddrawnTest(unittest.TestCase):
    def setUp(self):
        self.local = load_module(STYLE.parent / "make_narration.py")
        self.preset = json.loads(narrate.PRESET_PATH.read_text(encoding="utf-8"))
        self.profile = json.loads((STYLE / "profile.json").read_text(encoding="utf-8"))

    @patch.object(narrate.subprocess, "run", side_effect=OSError)
    def test_same_voice_brief_only_when_selected(self, gh):
        note = "한 박자 쉬기"
        with self.assertRaises(OSError):
            narrate.run("대본", note, True, None, style="handdrawn")
        inputs = json.loads(gh.call_args.kwargs["input"])["inputs"]
        self.assertEqual(inputs["script"], "대본")
        self.assertEqual(inputs["format"], "shorts")
        self.assertEqual(inputs["direction"], self.profile["direction"] + "\n" + note)
        self.assertEqual(
            self.local.style_for(self.preset, "shorts", note, style="handdrawn"),
            self.local.style_for(self.preset, "shorts", inputs["direction"]),
        )
        for fmt in ["shorts", "tiktok", "long"]:
            self.assertNotIn(self.profile["direction"], self.local.style_for(self.preset, fmt))

    @patch.object(narrate.subprocess, "run")
    def test_other_formats_reject_style_before_dispatch(self, gh):
        for fmt in ["tiktok", "long"]:
            with self.assertRaises(ValueError):
                narrate.run("대본", "", True, None, video_format=fmt, style="handdrawn")
            with self.assertRaises(ValueError):
                self.local.style_for(self.preset, fmt, style="handdrawn")
        gh.assert_not_called()

    def test_frame_numbers_dimensions_and_duration(self):
        renderer = load_module(STYLE / "render.py")
        video = self.profile["video"]
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            mix = root / "test.wav"
            with wave.open(str(mix), "wb") as wav:
                wav.setparams((1, 2, 48000, 0, "NONE", ""))
                wav.writeframes(bytes(6400))
            header = b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" + struct.pack(">II", 1080, 1920)
            frame = root / "0000.png"
            frame.write_bytes(header)
            self.assertEqual(renderer.check_inputs(root, mix, video), 1)
            with self.assertRaises(ValueError):
                renderer.check_inputs(root, mix, dict(video, width=1920))
            frame.rename(root / "0001.png")
            with self.assertRaisesRegex(ValueError, "연속 번호"):
                renderer.check_inputs(root, mix, video)
            frame.write_bytes(header)
            with self.assertRaisesRegex(ValueError, "길이"):
                renderer.check_inputs(root, mix, video)


if __name__ == "__main__":
    unittest.main()
