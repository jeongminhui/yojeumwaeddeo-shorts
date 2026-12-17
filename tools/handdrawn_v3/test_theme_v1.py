"""Actual pixels against the pinned pre-theme ink, plus new-theme invariants."""
import hashlib
import json
import subprocess
import tempfile
import types
import unittest
from pathlib import Path

import numpy as np
from PIL import Image
import ink
from theme_v1 import PROFILE, ROOT, load_brand, use_theme
from theme_stills_v1 import generate, hook, reaction
from still_review import verify

BASE = "6a1f196aa8833eeb3ab50efc62ee0a90957e397a"


def original_ink():
    source = subprocess.check_output(
        ["git", "show", BASE + ":tools/handdrawn_v3/ink.py"], cwd=ROOT)
    module = types.ModuleType("legacy_ink_snapshot")
    module.__file__ = str(ROOT / "tools/handdrawn_v3/ink.py")
    exec(compile(source, module.__file__, "exec"), module.__dict__)
    return module


def pose(k, t):
    k.bg(k.PAPER)
    k.buddy(152, 397, .73, -12, t, "wow")
    k.buddy(370, 455, .60, 7, t, "chomp", True, .35)
    k.ln(10, 650, 258, 649, 510, 652)
    k.box(250, 688, 60, 32, 4, k.Y)


class ThemeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.theme = load_brand()

    def test_legacy_pixels_against_pinned_source(self):
        old = original_ink()
        for index in (0, 3, 15, 49):
            for name in ("frame", "landscape_frame"):
                a = getattr(old, name)(index, lambda t: pose(old, t), scale=1)
                b = getattr(ink, name)(index, lambda t: pose(ink, t), scale=1)
                np.testing.assert_array_equal(np.asarray(a), np.asarray(b))
                self.assertEqual(old.strokes, ink.strokes)

    def test_palette_and_character_identity(self):
        video = json.loads((ROOT / PROFILE).read_text(encoding="utf-8"))["video"]
        theme = self.theme
        with use_theme(theme):
            for old, role in ((ink.INK, "line"), (ink.PAPER, "paper"), (ink.Y, "accent")):
                self.assertEqual(ink.setc(old), int("FF" + video[role][1:], 16))
            for role, colors in video["palette"].items():
                for i, color in enumerate(colors):
                    self.assertEqual(ink.setc(ink.token(role, i)), int("FF" + color[1:], 16))
            # White faces, coral stripes, orange cat fur and teal shirt stay on-model.
            for color in ("#fffefa", "#ff7054", "#fe7660", "#ffc978", "#6eb6aa", "#ffab93"):
                self.assertEqual(ink.setc(color), int("FF" + color[1:], 16))
        a = np.asarray(ink.frame(0, lambda t: pose(ink, t), scale=1))
        b = np.asarray(ink.frame(0, lambda t: pose(ink, t), scale=1, theme=theme))
        self.assertFalse(np.array_equal(a, b))
        np.testing.assert_array_equal(b[0, 0], [int(theme.paper[i:i+2], 16) for i in (1, 3, 5)])
        for color in ("#fffefa", "#fe7660", "#ffc978", "#6eb6aa"):
            rgb = [int(color[i:i+2], 16) for i in (1, 3, 5)]
            mask = np.all(a == rgb, axis=2)
            self.assertGreater(mask.sum(), 0)
            # Pixels on antialiased edges may change; pure fill interiors must remain.
            self.assertGreater(np.all(b[mask] == rgb, axis=1).mean(), .97)

    def test_scope_and_failure_dont_leak(self):
        baseline = ink.frame(0, hook, scale=1).tobytes()
        ink.frame(0, hook, scale=1, theme=self.theme)
        with self.assertRaises(RuntimeError):
            def bad(t):
                raise RuntimeError("scene failed")
            ink.frame(0, bad, scale=1, theme=self.theme)
        self.assertEqual(baseline, ink.frame(0, hook, scale=1).tobytes())
        self.assertEqual(ink.INK, "#271f1d")
        with use_theme(self.theme):
            with use_theme(None):
                self.assertEqual(ink.setc(ink.INK), 0xFF271F1D)
            self.assertEqual(ink.setc(ink.INK), int("FF" + self.theme.line[1:], 16))

    def test_fixed_pen_and_moving_hand(self):
        def scene(t):
            ink.hand(90 + t * 100, 170, 15)
            ink.buddy(260, 525, .60, 7, t, "wow", True)
            ink.ln(10, 740, 270, 739, 500, 741)
        a = np.asarray(ink.frame(0, scene, scale=1, theme=self.theme))
        b = np.asarray(ink.frame(15, scene, scale=1, theme=self.theme))
        self.assertFalse(np.array_equal(a[:300], b[:300]))
        np.testing.assert_array_equal(a[300:], b[300:])
        for mode in (None, self.theme):
            self.assertEqual(ink.frame(0, hook, scale=1, theme=mode).tobytes(),
                             ink.frame(15, hook, scale=1, theme=mode).tobytes())

    def test_profile_pin_sheet_and_validation(self):
        self.assertEqual(load_brand(expected=self.theme.manifest()), self.theme)
        self.assertEqual(hashlib.sha256(self.theme.reference_bytes()).hexdigest(),
                         self.theme.sheet_sha256)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            profile = root / PROFILE
            profile.parent.mkdir(parents=True)
            source = json.loads((ROOT / PROFILE).read_text(encoding="utf-8"))
            sheet = root / source["video"]["character_sheet"]
            sheet.parent.mkdir(parents=True)
            sheet.write_bytes(self.theme.reference_bytes())
            def save():
                profile.write_text(json.dumps(source), encoding="utf-8")
            save()
            cloned = load_brand(root, expected=self.theme.manifest())
            source["video"]["line"] = "#000000"
            save()
            with self.assertRaises(ValueError):
                load_brand(root, expected=self.theme.manifest())
            source["video"]["line"] = "not-a-color"
            save()
            with self.assertRaises(ValueError):
                load_brand(root)
            source["video"]["line"] = self.theme.line
            source["video"]["character_sheet"] = "../outside.png"
            save()
            with self.assertRaises(ValueError):
                load_brand(root)
            sheet.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                cloned.reference_bytes()

    def test_approval_cannot_switch_theme(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "review.json"
            base = {"approved": True, "mode": "B", "reviewer": "test"}
            path.write_text(json.dumps(base), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "테마"):
                verify(path, "missing", b"", theme=self.theme.manifest())
            path.write_text(json.dumps(dict(base, theme=self.theme.manifest())), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "테마"):
                verify(path, "missing", b"")

    def test_sample_no_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder) / "new"
            report = generate(dest)
            self.assertFalse(report["approved"])
            self.assertEqual(report["theme"], self.theme.manifest())
            self.assertEqual((dest / "reference.png").read_bytes(), self.theme.reference_bytes())
            for file, sha in report["files"].items():
                self.assertEqual(hashlib.sha256((dest / file).read_bytes()).hexdigest(), sha)
                if file != "comparison.png":
                    with Image.open(dest / file) as img:
                        self.assertEqual(img.size, (1080, 1920))
            with self.assertRaises(FileExistsError):
                generate(dest)


if __name__ == "__main__":
    unittest.main()
