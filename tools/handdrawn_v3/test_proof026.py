"""실제 Skia 원화로 점검. 출력은 임시 폴더에만 쓴다."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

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
        # An episode owns its drawings and the frames they occupy.
        i = round(t * 15)
        ink.ln(42, 633, 453, 636)
        if i < 8:
            ink.shape([90, 540, 134, 499, 168, 529, 170, 603, 114, 630], ink.W)
        elif i < 15:
            ink.shape([97, 503, 159, 388, 198, 394, 181, 436, 144, 544], ink.W)
        elif i < 21:
            ink.shape([93, 499, 168, 354, 207, 378, 163, 478, 144, 523], ink.W)
        else:
            ink.shape([96, 548, 183, 526, 193, 590, 135, 626], ink.W)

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
            proof026.check_frame(expected, 15, ink.frame(14, self.scene))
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

    def test_authored_holds_no_mirror_or_intermediate_pose(self):
        images = [np.asarray(ink.frame(i, self.scene, scale=1)) for i in (8, 14, 15, 20)]
        np.testing.assert_array_equal(images[0], images[1])
        np.testing.assert_array_equal(images[2], images[3])
        self.assertFalse(np.array_equal(images[1], images[2]))
        for image in images[1:]:
            np.testing.assert_array_equal(images[0][:620, 270:], image[:620, 270:])

    def test_raw_canvas_and_direct_holds(self):
        data, profile = resolve("character-ink@4")
        lock = self.root / "style-lock_v2.json"
        write_lock(lock, data)
        def scene(t):
            ink.c.drawCircle(77, 202, 66, ink.paint(ink.RED))

        with patch.dict(os.environ, YOJEUM_STYLE_LOCK=str(lock)), \
             patch.object(ink, "art", profile["production"]["art"]), patch.object(ink, "load_fonts"):
            path = proof026.prepare(self.root/"v2", ".", scene, [], self.voice,
                                    self.story, layers="도형과 바탕")
            self.assertEqual(ink.strokes, 0)
            raw = json.loads(path.read_text(encoding="utf8"))
            self.assertFalse(raw["approved"])
            self.assertNotIn("mode", raw)
            self.assertEqual(len({e["sha256"] for e in raw["stills"].values()}), 1)
            raw.update(approved=True, reviewer="test fixture")
            path.write_text(json.dumps(raw), encoding="utf8")
            verify(path, self.story, self.voice.tobytes(), style=profile["id"])
            with self.assertRaisesRegex(ValueError, "녹음"):
                verify(path, self.story, b"changed", style=profile["id"])
            raw["stills"]["01"]["layers"] = ""
            path.write_text(json.dumps(raw), encoding="utf8")
            with self.assertRaisesRegex(ValueError, "레이어"):
                verify(path, self.story, self.voice.tobytes(), style=profile["id"])
