"""Run from a scratch directory. Tests do not dispatch narration jobs."""

from pathlib import Path
import tempfile
from unittest import TestCase, mock
import numpy as np
import json

import narrate
import prepare
from timeline import Clock, EDITS, srt_clock, stamp
from sound import Band, BOOK, parse
from performance import perform, READINGS, SR


class TestTiming(TestCase):
    def test_multiple_edits(self):
        c = Clock([(1, 0.3), (2, -0.2), (4, 0.3)])
        self.assertAlmostEqual(c.at(2.12), 2.3)
        self.assertAlmostEqual(c.source(1.15)[1], 0.5)
        for t in (0, 1.1, 2.5, 4.15, 9):
            self.assertAlmostEqual(c.source(c.at(t))[0], t)

    def test_reject_overlap(self):
        with self.assertRaises(ValueError):
            Clock([(1, -0.6), (1.4, 0.3)])

    def test_srt_round_trip(self):
        for t in (0.0, 3.123, 59.9997, 3600.476):
            self.assertLessEqual(abs(t - srt_clock(stamp(t))), 0.00051)

    def test_no_time_stretch(self):
        t = np.arange(SR) / SR
        v = 0.1 * np.sin(2 * 220 * np.pi * t)
        result = perform(v, [(0.1, 0.9, "예시")], {0: (0.5, 1.1, 1.5)})
        self.assertEqual(len(result), len(v))
        self.assertGreater(np.std(result - v), 0.001)
        np.testing.assert_allclose(result[:1500], v[:1500], atol=1e-6)

    def test_contact_cues(self):
        kinds = set()
        for n in BOOK:
            seq = parse(n)
            times = [t for t, _ in seq]
            self.assertEqual(times, sorted(times))
            kinds.update(k for _, k in seq)
        for k in kinds:
            b = Band(SR, 1)
            b.action(0.01, k)
            self.assertGreater(np.max(abs(b.fx)), 0.0001, k)

    def test_delivery_set(self):
        ids = {23, 24, 25, 29, 30, 31, 32}
        self.assertEqual(set(EDITS), ids)
        self.assertEqual(set(READINGS), ids)
        self.assertEqual(set(BOOK), ids | set(range(1, 7)))
        for record in json.loads(
            (prepare.HERE / "inputs.json").read_text("utf-8")
        ).values():
            self.assertNotIn("쇼츠/027_", record["path"])

    def test_directions(self):
        for fmt in ["long", "shorts"]:
            with self.subTest(fmt=fmt), tempfile.TemporaryDirectory() as tmp:
                m = narrate.backend()
                m.run = mock.Mock()
                script = Path(tmp) / "input.txt"
                output = Path(tmp) / "take02.wav"
                script.write_text("처음 듣는 이야기네요.", "utf8")
                d = "첫 단어에 강세"
                plan = narrate.plan(m, script, fmt, d)
                self.assertIn(d, plan["direction"])
                self.assertNotIn(d, plan["script"])
                m.run.assert_not_called()
                narrate.plan(m, script, fmt, d, output)
                m.run.assert_called_once_with(
                    plan["script"],
                    plan["direction"],
                    False,
                    output,
                    video_format=fmt,
                    style=None,
                )
                output.touch()
                with self.assertRaises(ValueError):
                    narrate.plan(m, script, fmt, d, output)
                with self.assertRaises(ValueError):
                    narrate.plan(m, script, fmt, "  ")

    def test_input_changed(self):
        with self.assertRaises(ValueError):
            prepare.check(b"changed", {"path": "example.wav", "sha256": "bad"})
