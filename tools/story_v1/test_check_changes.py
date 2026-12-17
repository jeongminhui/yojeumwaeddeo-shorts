from pathlib import Path
import sys
import unittest
from unittest.mock import patch

if __name__ == "__main__" and not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.story_v1 import check_changes as gate


class Changes(unittest.TestCase):
    def test_production_plan_names(self):
        for path in ["episodes/032/v1/story.json", "쇼츠/032/연출표_v2.json", "롱폼/L07/story-en.json"]:
            self.assertTrue(gate.is_plan(path))
        for path in ["templates/golden_shorts.json", "쇼츠/032/youtube.json", "tools/story_v1/shorts.json"]:
            self.assertFalse(gate.is_plan(path))

    def test_media_scope_ignores_trackable_sources(self):
        for path in ["쇼츠/032/voice.WAV", "work/tmp.json", "롱폼/L07/final.mp4"]:
            self.assertTrue(gate.is_work_output(path))
        for path in ["쇼츠/032/cover.png", "episodes/032/v1/story.json", "network/job.py"]:
            self.assertFalse(gate.is_work_output(path))

    def test_git_paths_are_nul_delimited_and_not_rename_detected(self):
        with patch.object(gate.subprocess, "check_output", return_value="쇼츠/032/연출표_v2.json\0롱폼/L07/story.json\0".encode()) as run:
            self.assertEqual(len(gate.changed("a" * 40, "b" * 40, "AMT")), 2)
            self.assertIn("--no-renames", run.call_args.args[0])
            self.assertIn("--diff-filter=AMT", run.call_args.args[0])


if __name__ == "__main__":
    unittest.main()
