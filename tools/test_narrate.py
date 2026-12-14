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
        self.assertEqual(body["inputs"], dict(channel="요즘왜떠", script="첫 줄\n둘째 줄",
                                               direction="살짝 쉬기", preview=True))


if __name__ == "__main__":
    unittest.main()
