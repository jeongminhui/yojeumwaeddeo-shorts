"""실제 Skia 원화로 점검. 출력은 임시 폴더에만 쓴다."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

import bite026
import ink
import proof026
from still_review import verify
from tools.style_profile import resolve, write_lock


class ProofTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.story = self.root / "story.json"
        self.story.write_text("fixture")
        lock = self.root / "style-lock.json"
        data, profile = resolve("character-ink@3")
        write_lock(lock, data)
        for context in (patch.dict(os.environ, YOJEUM_STYLE_LOCK=str(lock)),
                        patch.object(ink, "art", profile["production"]["art"], create=True)):
            context.start()
            self.addCleanup(context.stop)
        self.voice = np.zeros(24 * 3200, dtype=np.float32)
        self.rows = {role: (list(range(i, i+4)), i+2, "손 · 떡 · 볼")
                     for role, i in zip(proof026.ROLES, (0, 7, 13, 20))}

    @staticmethod
    def scene(t):
        def food(fold, eaten):
            ink.oval(0, 0, 127-30*fold, 60, "#ffb5aa")
        bite026.bite(round(t*15), 0, 16, 24, food, lambda p: ink.dot(83+24*p, 80, 6, ink.RED))

    def test_one_scene_for_board_and_film(self):
        # No text in this fixture, so no system font dependencies.
        with patch.object(ink, "load_fonts"):
            path = proof026.prepare(self.root/"v1", ".", self.scene, [], self.voice,
                                    self.story, self.rows)
        with Image.open(path.parent/"poses.png") as board:
            self.assertEqual(board.size, (824, 1560))
        raw = json.loads(path.read_text(encoding="utf8"))
        self.assertFalse(raw["approved"])
        with self.assertRaisesRegex(ValueError, "명시적 승인"):
            verify(path, self.story, self.voice.tobytes())
        raw.update(approved=True, reviewer="test fixture")
        path.write_text(json.dumps(raw), encoding="utf8")
        verify(path, self.story, self.voice.tobytes())
        expected = proof026.approved_frames(path, 24)
        for i in expected:
            proof026.check_frame(expected, i, ink.frame(i, self.scene))
        with self.assertRaisesRegex(ValueError, "승인본"):
            proof026.check_frame(expected, 15, ink.frame(16, self.scene))
        with self.assertRaises(FileExistsError):
            proof026.prepare(self.root/"v1", ".", self.scene, [], self.voice, self.story, self.rows)

    def test_wrong_episode_and_missing_environment(self):
        other = self.root / "other"
        other.mkdir()
        with self.assertRaisesRegex(ValueError, "같은 편"):
            proof026.active(other/"story.json")
        del os.environ["YOJEUM_STYLE_LOCK"]
        with self.assertRaisesRegex(ValueError, "YOJEUM_STYLE_LOCK"):
            proof026.active(self.story)

    def test_bad_index_does_not_create_output(self):
        self.rows["hook"] = ([0, 1, 2, 24], 2, "손")
        with self.assertRaisesRegex(ValueError, "hook"):
            proof026.prepare(self.root/"v1", ".", self.scene, [], self.voice, self.story, self.rows)
        self.assertFalse((self.root/"v1").exists())

    def test_bite_handoff_and_stationary_background(self):
        seen = []
        def scene(t):
            bite026.bite(round(t*15), 0, 16, 24, lambda f, g: seen.append("food"),
                         lambda p: seen.append("trace"))
        images = [np.asarray(ink.frame(i, scene, scale=1)) for i in (0, 15, 16, 23)]
        self.assertEqual(seen, ["food", "food", "trace", "trace"])
        for image in images[1:]:
            np.testing.assert_array_equal(images[0][:160], image[:160])
        self.assertFalse(np.array_equal(images[1], images[2]))
