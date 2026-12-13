import base64
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import wave

from make_timeline import build, create, ending_report


class TemplateTest(unittest.TestCase):
    def setUp(self):
        self.spec = dict(series="국내", kicker="첫 줄", title="둘째 줄", cuts=[
            dict(seconds=2.25, clip="a", caption="질문"),
            dict(seconds=3, fact="비교", source="출처", caption="근거"),
            dict(seconds=2, clip="b", caption="결론")])

    def test_no_extra_ending_or_audio(self):
        for series in ("국내", "해외", "생활경제"):
            self.spec["series"] = series
            data = build(self.spec)
            self.assertEqual(data["header"]["chip"], series)
            self.assertEqual(len(data["media"]), 3)
            self.assertEqual(data["media"][-1]["src"], "b")
            self.assertEqual(data["captions"][-1]["text"], "결론")
            self.assertEqual(data["captions"][-1]["end"], data["duration"])
            self.assertEqual(data["duration"] * 30, 218)
            self.assertEqual(data["sfx"], [])
            for key in ("voice", "music"):
                self.assertNotIn(key, data)

    def test_opt_in_audio(self):
        data = build(dict(self.spec, voice="vo.wav", music="bg.mp3"))
        self.assertEqual(data["voice"]["file"], "vo.wav")
        self.assertTrue(data["music"]["duck"])

    def test_script_generates_leda_audio_for_the_existing_renderer(self):
        transcript = "다이소는 어떻게 오천 원에 옷을 팔까요?\n가격표부터 볼게요."
        audio = io.BytesIO()
        with wave.open(audio, "wb") as wav:
            wav.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
            wav.writeframes(b"\x00\x00" * 48000)
        response = {"status": "completed", "steps": [{"type": "model_output", "content": [{
            "type": "audio", "data": base64.b64encode(audio.getvalue()).decode("ascii"),
        }]}]}

        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            source = root / "input.json"
            source.write_text(json.dumps(dict(self.spec, narration=transcript, music="bg.mp3")),
                              encoding="utf-8")
            work = root / "render"
            with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}), patch(
                "make_narration.urllib.request.urlopen",
                side_effect=lambda *args, **kwargs: io.BytesIO(json.dumps(response).encode("utf-8")),
            ) as urlopen:
                create(source, work)
                with self.assertRaises(FileExistsError):
                    create(source, work)
                urlopen.assert_called_once()
                source.write_text(json.dumps(dict(self.spec, narration=transcript)), encoding="utf-8")
                no_music = root / "no-music"
                create(source, no_music)
                self.assertEqual((no_music / "build" / "mix.wav").read_bytes(), audio.getvalue())

            request = json.loads(urlopen.call_args.args[0].data)
            self.assertEqual(request["model"], "gemini-3.8-flash-tts")
            self.assertEqual(request["generation_config"]["speech_config"], [{"voice": "Leda"}])
            speech = request["input"][0]["content"][0]
            self.assertEqual(speech["text"], transcript)
            self.assertIn("밝은 에너지", speech["annotations"][0]["style"])
            self.assertNotIn("3,900원", speech["annotations"][0]["style"])
            timeline = json.loads((work / "timeline.json").read_text(encoding="utf-8"))
            self.assertTrue(timeline["music"]["duck"])
            wav_path = work / "src" / "voice" / timeline["voice"]["file"]
            self.assertEqual(wav_path.read_bytes(), audio.getvalue())

    def test_narration_does_not_replace_an_existing_recording_or_get_cut_off(self):
        with self.assertRaisesRegex(ValueError, "하나만 지정"):
            build(dict(self.spec, narration="안녕하세요", voice="recording.wav"))
        with tempfile.TemporaryDirectory() as name:
            parent = Path(name)
            source = parent / "input.json"
            source.write_text(json.dumps(dict(self.spec, narration="안녕하세요")), encoding="utf-8")
            work = parent / "render"
            with patch("make_timeline.synthesize", return_value=(b"wav", 25)):
                with self.assertRaisesRegex(ValueError, "컷을 늘리거나"):
                    create(source, work)
            self.assertFalse(work.exists())

    def test_rejected_inputs(self):
        for patch in [dict(series="꿀팁"), dict(cuts=[]), dict(voice="../old.wav"),
                      dict(cuts=[dict(seconds=2, fact="근거", caption="출처 없음")]),
                      dict(cuts=[dict(seconds=-2, clip="a", caption="끝")])]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                build(dict(self.spec, **patch))

    def test_create_does_not_overwrite(self):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name) / "render"
            source = Path(name) / "input.json"
            source.write_text(json.dumps(self.spec), encoding="utf-8")
            create(source, folder)
            with self.assertRaises(FileExistsError):
                create(source, folder)
            self.assertEqual(set(x.name for x in folder.iterdir()), {"overlay.html", "timeline.json"})
            overlay = (folder / "overlay.html").read_text(encoding="utf-8")
            for term in ("function init(", "window.READY", "function render("):
                self.assertIn(term, overlay)
            for term in ("g4", "댓글", "칼국수"):
                self.assertNotIn(term, overlay)

    def test_ending_file_matches_checker_without_changing_render(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            source = root / "input.json"
            source.write_text(json.dumps(self.spec), encoding="utf-8")
            create(source, root / "plain")
            self.spec["ending"] = dict(type="경험질문형", action="댓글")
            source.write_text(json.dumps(self.spec), encoding="utf-8")
            folder = root / "report"
            create(source, folder)
            for target in ("overlay.html", "timeline.json"):
                self.assertEqual((folder / target).read_bytes(), (root / "plain" / target).read_bytes())
            info = json.loads((folder / "ending.json").read_text(encoding="utf-8"))
            self.assertEqual(info["엔딩"], "경험질문형")
            self.assertEqual(info["행동유도"], "댓글")
            self.assertEqual(info["엔딩시작초"], 5.267)
            self.assertEqual(info["엔딩길이초"], 2)
            self.assertEqual(info["참여요청점검"], "2~3초 범위")
            checker = Path(__file__).resolve().parents[1] / "쇼츠편집검수.py"
            output = subprocess.check_output(
                [sys.executable, "-X", "utf8", str(checker), str(folder / "timeline.json"),
                 *info["검수인자"]], encoding="utf-8")
            self.assertIn("참여 화면 2.000초", output)
            self.assertIn("fact2 완성 후 3.000초", output)

    def test_choice_is_metadata_and_action_is_optional(self):
        self.spec["cuts"][-1]["caption"] = "포장할까요, 배달시킬까요?"
        data = build(self.spec)
        for kind in ("선택형", "A/B"):
            for action in (None, "댓글"):
                ending = {"type": kind}
                if action:
                    ending["action"] = action
                spec = dict(self.spec, ending=ending)
                self.assertEqual(build(spec), data)
                info = ending_report(spec, data)
                self.assertEqual(info["엔딩"], "선택형")
                self.assertEqual(info["행동유도"], action or "없음")
                self.assertEqual(info["검수인자"][0], "--cta-start" if action else "--no-cta")

    def test_only_explicit_requests_have_a_length_target(self):
        self.spec["cuts"][-1]["seconds"] = 4
        data = build(self.spec)
        for ending in (dict(type="결론형"), dict(type="후속예고형", confirmed=True, action="없음")):
            info = ending_report(dict(self.spec, ending=ending), data)
            self.assertEqual(info["참여요청점검"], "해당 없음")
            self.assertEqual(info["검수인자"][0], "--no-cta")
        for offset, expected in ((0, False), (1, True), (2.5, False)):
            ending = dict(type="후속예고형", confirmed=True, action="구독", actionOffset=offset)
            info = ending_report(dict(self.spec, ending=ending), data)
            self.assertEqual(info["참여요청초"], 4 - offset)
            self.assertEqual(info["참여요청점검"] == "2~3초 범위", expected)
            self.assertAlmostEqual(float(info["검수인자"][1]), data["media"][-1]["start"] + offset)

    def test_invalid_ending_does_not_leave_a_folder(self):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name) / "render"
            source = Path(name) / "input.json"
            for ending in (None, dict(type="투표형"), dict(type="결론형", action=["댓글", "구독"]),
                           dict(type="후속예고형"), dict(type="후속예고형", confirmed=False),
                           dict(type="후속예고형", confirmed=1),
                           dict(type="결론형", action="관련동영상", actionOffset=2)):
                source.write_text(json.dumps(dict(self.spec, ending=ending)), encoding="utf-8")
                with self.subTest(ending=ending), self.assertRaises(ValueError):
                    create(source, folder)
                self.assertFalse(folder.exists())


if __name__ == "__main__":
    unittest.main()
