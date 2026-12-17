import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from PIL import Image
from still_review import ROLES, digest, verify


class StillReviewTest(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.folder = Path(d.name)
        self.story = self.folder / "story.json"
        self.story.write_text("locked", encoding="utf8")
        self.voice = b"pcm"
        self.form = self.folder / "approval.json"
        self.record = dict(mode="B", reviewer="reviewer", approved=True, story_sha256=digest(self.story),
                           voice_pcm_sha256=hashlib.sha256(self.voice).hexdigest(), stills={})
        for i, role in enumerate(ROLES):
            path = self.folder / f"{role}.png"
            Image.new("RGB", (1080, 1920), (i, i, i)).save(path)
            self.record["stills"][role] = dict(file=path.name, sha256=digest(path))

    def run_check(self, voice=None):
        self.form.write_text(json.dumps(self.record), encoding="utf8")
        return verify(self.form, self.story, self.voice if voice is None else voice)

    def test_human_approved_four_distinct_stills(self):
        self.assertEqual(self.run_check()["mode"], "B")

    def test_no_approval(self):
        self.record["approved"] = False
        with self.assertRaisesRegex(ValueError, "명시적 승인"):
            self.run_check()

    def test_changed_voice(self):
        with self.assertRaisesRegex(ValueError, "녹음"):
            self.run_check(b"changed")

    def test_changed_story(self):
        self.story.write_text("changed", encoding="utf8")
        with self.assertRaisesRegex(ValueError, "연출표"):
            self.run_check()

    def test_changed_frame(self):
        self.record["stills"]["ending"]["sha256"] = "x"
        with self.assertRaisesRegex(ValueError, "스틸"):
            self.run_check()

    def test_missing_frame(self):
        del self.record["stills"]["ending"]
        with self.assertRaisesRegex(ValueError, "4장"):
            self.run_check()
