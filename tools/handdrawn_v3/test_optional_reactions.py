"""Regression tests for the versioned reaction policies; no video render or upload."""
import copy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np
from scipy.io import wavfile

import gate
import sound
from tools import story_v1
from tools.story_v1.review import inspect_media


class OptionalReactions(unittest.TestCase):
    def test_story_binding_and_media_readback(self):
        original = story_v1.read(Path(story_v1.__file__).with_name("shorts.json"))
        beats = [(i - 1, i, i + 2, "손", c["action"]) for c in original["cues"]
                 for i in [round(c["at"] * 15)]]
        for count in (0, 1):
            with self.subTest(count=count), TemporaryDirectory() as temp:
                plan = copy.deepcopy(original)
                with_reaction = [c for c in plan["cues"] if "react" in c]
                for cue in with_reaction[count:]:
                    del cue["react"], cue["tone"]
                reactions = story_v1.track(plan)
                story_v1.bind(plan, 480, beats, reactions, optional_reactions=True)
                with self.assertRaises(ValueError):
                    story_v1.bind(plan, 480, beats, reactions)
                if count:
                    for actual in ([], [(reactions[0][0] + 1, *reactions[0][1:])]):
                        with self.assertRaises(ValueError):
                            story_v1.bind(plan, 480, beats, actual, optional_reactions=True)
                media = Path(temp) / "film.mp4"
                media.write_bytes(b"fixture")
                record = dict(video=gate.digest(media), sample=False, story=plan,
                              strokes=[1]*480, beats=beats, reactions=reactions,
                              still_review=dict(style="character-ink@3", frames=[4, 50, 120, 450]))
                media.with_name("take.json").write_text(json.dumps(record), encoding="utf-8")
                streams = {"streams": [
                    dict(codec_type="video", disposition={"attached_pic": 0}, width=1080,
                         height=1920, duration=32),
                    dict(codec_type="audio", duration=32)]}
                with patch("tools.story_v1.review.subprocess.check_output",
                           return_value=json.dumps(streams).encode()):
                    self.assertTrue(inspect_media(plan, media, profile={"id":"character-ink@3"})
                                    ["cast_track_checked"])
                    with self.assertRaises(ValueError):
                        inspect_media(plan, media, profile={"id":"character-ink@2"})

    def test_mix_and_gate_with_zero_and_one(self):
        n = 30
        for count in (0, 1):
            with self.subTest(count=count), TemporaryDirectory() as temp:
                base = Path(temp)
                video = base / "film.mp4"
                voice = np.sin(np.arange(n*3200) * .045) * .10
                voice[13*3200:16*3200] = 0
                reactions = [(13, "덥석", "놀람")][:count]
                score = lambda a: a.tick(.40, 140, .13)
                foley = lambda a: a.tick(.13, 500, .15)
                if not count:
                    with self.assertRaisesRegex(ValueError, "cast"):
                        sound.mix(base, voice, score, foley, reactions)
                sound.mix(base, voice, score, foley, reactions, optional_reactions=True)
                cast = wavfile.read(base / "cast.wav")[1]
                self.assertEqual(bool(np.any(cast)), bool(count))
                mix = wavfile.read(base / "mix.wav")[1]
                record = dict(sample=False, story=dict(format="shorts", style="손그림"),
                              still_review=dict(style="character-ink@3", frames=[1, 4, 12, 20]),
                              reactions=reactions, contacts=[(2, "접촉")],
                              stems={k: gate.digest(base / (k + ".wav"))
                                     for k in ("voice", "cast", "foley", "music", "mix")})
                result = SimpleNamespace(stdout=mix.astype("<i2").tobytes(),
                                         stderr=b'{"input_i":"-14.5","input_tp":"-2.0"}')
                with patch.object(gate.subprocess, "run", return_value=result):
                    self.assertEqual(gate.sound_check(video, record, n), (-14.5, -2.0))
                    legacy = dict(record, still_review=dict(style="character-ink@2"))
                    with self.assertRaises(ValueError):
                        gate.sound_check(video, legacy, n)
                    if count:
                        bad = wavfile.read(base / "voice.wav")[1].copy()
                        bad[13*3200:16*3200] = 1300
                        wavfile.write(base / "voice.wav", 48000, bad)
                        record["stems"]["voice"] = gate.digest(base / "voice.wav")
                        with self.assertRaisesRegex(ValueError, "해설이 겹침"):
                            gate.sound_check(video, record, n)

    def test_freeform_audio_is_optional_but_matches_the_take(self):
        n = 45
        with TemporaryDirectory() as temp:
            base = Path(temp)
            video = base / "film.mp4"
            sound.mix(base, np.zeros(n * 3200), None, lambda fx: fx.tick(2.3, 600, .2),
                      [], direct=True, optional_reactions=True, silent_stems=["music", "voice"])
            mix = wavfile.read(base / "mix.wav")[1]
            record = dict(version="026-v4", sample=False, strokes=[0]*n,
                          story=dict(format="shorts", style="손그림", cues=[{}]),
                          still_review=dict(style="character-ink@4", frames=[2, 8, 15, 38],
                                            manifest_sha256="a"*64),
                          reactions=[], contacts=[(34, "기술 시험")], silent_stems=["music", "voice"],
                          stems={k: gate.digest(base / (k+".wav"))
                                 for k in ("voice", "cast", "foley", "music", "mix")})
            result = SimpleNamespace(stdout=mix.astype("<i2").tobytes(),
                                     stderr=b'{"input_i":"-14.5","input_tp":"-2.0"}')
            with patch.object(gate.subprocess, "run", return_value=result):
                self.assertEqual(gate.sound_check(video, record, n), (-14.5, -2.0))
                with self.assertRaisesRegex(ValueError, "소리 없음"):
                    gate.sound_check(video, dict(record, contacts=[(2, "누락")]), n)
                with self.assertRaisesRegex(ValueError, "생략"):
                    gate.sound_check(video, dict(record, silent_stems=["mix"]), n)
                record["story"]["cues"][0]["say"] = "대사"
                with self.assertRaisesRegex(ValueError, "생략"):
                    gate.sound_check(video, record, n)
                record["still_review"]["frames"][0] = 8
                with self.assertRaisesRegex(ValueError, "4A"):
                    gate.sound_check(video, record, n)


if __name__ == "__main__":
    unittest.main()
