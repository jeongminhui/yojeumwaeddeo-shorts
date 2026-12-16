"""원본과 같은 선·표정·악기를 쓰는지 검사한다. 업로드 요청은 만들지 않는다."""

import ast
import hashlib
import json
from math import pi
import random
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

import numpy as np

import gate
import ink
import sound

ROOT = sound.ROOT
ORIG = ROOT / "쇼츠/026_카디비고추참치/언어/ko-KR/손그림"
CLI = ROOT / "기획/유튜브업로드.py"


class Quality(unittest.TestCase):
    def test_pixels(self):
        with patch.dict(sys.modules), patch.object(sys, "path", [str(ORIG), *sys.path]):
            sys.modules.pop("timing", None)
            sys.modules.pop("draw", None)
            import draw as old

        def scene(k, t):
            k.bg(k.PAPER)
            k.buddy(152, 397, 0.73, -12, t, "wow")
            k.buddy(390, 455, 0.74, 7, t, "chomp", True, 0.35)
            k.ln(1, 600, 258, 599, 540, 602)

        pics = set()
        for i in (0, 2, 3, 4):
            t = i / 15
            old.R = random.Random(330 + int(t * 12) % 4)
            surface = old.sk.Surface(540, 960)
            old.c = surface.getCanvas()
            scene(old, t)
            expected = surface.makeImageSnapshot().toarray(
                colorType=old.sk.ColorType.kRGBA_8888_ColorType
            )[:, :, :3]
            actual = np.asarray(ink.frame(i, lambda t: scene(ink, t), scale=1))
            np.testing.assert_array_equal(actual, expected)
            pics.add(hashlib.sha256(actual.tobytes()).digest())
        self.assertEqual(len(pics), 4)

    def test_original_instruments(self):
        # 합성 함수 정의만 추출한다. 원본의 파일 출력·내레이션 단계는 실행하지 않는다.
        tree = ast.parse((ORIG / "remix.py").read_text(encoding="utf8"))
        names = {k for k in vars(sound.instruments(np.zeros((1, 2)))) if k != "add"}
        nodes = [x for x in tree.body[-1].body if isinstance(x, ast.FunctionDef) and x.name in names]
        original = np.zeros((48000, 2))
        actual = np.zeros_like(original)
        scope = dict(
            np=np,
            pi=pi,
            sr=48000,
            M=original,
            rng=np.random.default_rng(40),
            curve=sound.curve,
            add=sound.instruments(original).add,
            **{k: getattr(sound, k) for k in ("butter", "sosfilt")},
        )
        exec(compile(ast.Module(nodes, []), "026", "exec"), scope)
        self.assertIn("vowel", scope)
        for bank in (scope, vars(sound.instruments(actual))):
            bank["pluck"](0.02, 66, 0.44, 0.06, 0.1, 1)
            bank["clink"](0.1, 0.53)
            bank["vowel"](0.5, 0.24, 0.1, [(0, 245), (1, 473)], [(338, 88, 1.4)])
        np.testing.assert_array_equal(original, actual)

    def test_cast(self):
        waves = set()
        for name in sound.CAST:
            for tone in ("놀람", "만족", "의심"):
                a = np.zeros((24000, 2))
                sound.react(sound.instruments(a, 42), 0.02, name, tone)
                self.assertTrue(np.isfinite(a).all() and abs(a).max() > 0.01)
                waves.add(hashlib.sha256(a.tobytes()).digest())
        self.assertEqual(len(waves), 24)

    def test_no_blank(self):
        with self.assertRaises(ValueError):
            ink.frame(0, lambda t: ink.bg(ink.PAPER))

    def test_acting(self):
        frames = np.zeros((45, 160, 90, 3), np.uint8)
        frames[:, 122:] = np.arange(45)[:, None, None, None] * 5
        beats = [
            (0, 4, 9, "부감", "따르기"),
            (14, 20, 27, "얼굴", "한입"),
            (32, 37, 44, "두 명", "건배"),
        ]
        contacts = [(4, "물"), (20, "꿀꺽"), (37, "컵")]
        with self.assertRaises(ValueError):
            gate.acting(frames, beats, contacts)
        frames[:, :121] = np.arange(45)[:, None, None, None] * 3
        gate.acting(frames, beats, contacts)
        with self.assertRaises(ValueError):
            gate.acting(frames, beats, contacts[:-1])

    def test_review(self):
        files = dict(video="a", cover="b", take="c", title="d", drawings=105)
        t = gate.template(files)
        with self.assertRaises(ValueError):
            gate.review(files, t)
        t.update(
            approved=True, reviewer="test", watched_full=True, heard_full=True, compared_with_026=True
        )
        with self.assertRaises(ValueError):
            gate.review(files, t)
        for i, (key, item) in enumerate(t["items"].items()):
            item.update(grade="동등", frame=i, note=key)
        gate.review(files, t)
        for key in ("video", "cover", "take", "title"):
            with self.assertRaises(ValueError):
                gate.review(dict(files, **{key: "changed"}), t)
        t["items"][gate.RUBRIC[0]]["grade"] = "보류"
        with self.assertRaises(ValueError):
            gate.review(files, t)

    def test_classifier(self):
        with tempfile.TemporaryDirectory() as d:
            video = Path(d) / "item.mp4"
            with patch.object(
                gate, "probe", return_value=[dict(codec_type="video", width=1080, height=1920)]
            ):
                with self.assertRaises(ValueError):
                    gate.needs_review({}, video)
                self.assertFalse(gate.needs_review({"style": "live-action"}, video))
                (video.parent / "take.json").touch()
                self.assertTrue(gate.needs_review({"style": "live-action"}, video))
            with patch.object(
                gate, "probe", return_value=[dict(codec_type="video", width=1920, height=1080)]
            ):
                self.assertFalse(gate.needs_review({}, video.parent / "other/long.mp4"))

    def test_sample_before_auth(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            p = folder / "example.json"
            (folder / "sample.mp4").write_bytes(b"test")
            (folder / "take.json").write_text(json.dumps(dict(sample=True, version="026-v3")))
            p.write_text(
                json.dumps(
                    dict(title="test", description="", file="sample.mp4", cover="x", style="handdrawn")
                )
            )
            for flags in ([], ["--dry-run"], ["--privacy", "public"]):
                with (
                    patch.object(sys, "argv", [str(CLI), str(p), *flags]),
                    patch.object(sys, "path", list(sys.path)),
                    patch("ssl.create_default_context") as ctx,
                    patch("urllib.request.urlopen") as req,
                    patch("sys.stderr") as err,
                ):
                    with self.assertRaises(SystemExit) as result:
                        runpy.run_path(str(CLI), run_name="__main__")
                    self.assertEqual(result.exception.code, 2)
                    self.assertIn("시연본", str(err.write.call_args_list))
                    ctx.assert_not_called()
                    req.assert_not_called()


if __name__ == "__main__":
    unittest.main()
