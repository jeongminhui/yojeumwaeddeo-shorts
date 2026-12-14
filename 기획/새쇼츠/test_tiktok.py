import contextlib
import io
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

from check_tiktok import check_audio, check_streams
from make_timeline import build


def episode(seconds=75):
    return dict(format="tiktok", series="해외", voice="take01.wav", kicker="해외", title="질문",
                cuts=[dict(seconds=2, clip="open", caption="질문"),
                      dict(seconds=seconds - 2, clip="detail", caption="답")])


def tracks(seconds=75):
    return [dict(codec_type="video", width=1080, height=1920, codec_name="h264",
                 avg_frame_rate="30/1", nb_read_frames=str(round(seconds * 30)),
                 start_time="0", duration=str(seconds)),
            dict(codec_type="audio", codec_name="aac", start_time="0", duration=str(seconds))]


class TikTokTest(unittest.TestCase):
    def test_frame_accurate_minimum_and_soft_target(self):
        with self.assertRaises(ValueError):
            build(episode(60 - 1 / 30))
        for seconds in (60, 64, 65, 75, 90, 91):
            with self.subTest(seconds=seconds), contextlib.redirect_stderr(io.StringIO()) as err:
                timeline = build(episode(seconds))
                self.assertEqual(timeline["format"], "tiktok")
                self.assertEqual(check_streams(tracks(seconds), timeline), seconds)
                self.assertEqual(bool(err.getvalue()), seconds < 65 or seconds > 90)

    def test_short_template_is_unchanged(self):
        spec = episode(26)
        del spec["voice"]
        with self.assertRaises(ValueError):
            build(spec)
        del spec["format"]
        self.assertNotIn("format", build(spec))
        self.assertEqual(build(spec), build(dict(spec, format="shorts")))

    def test_voice_series_and_format(self):
        for change in ({"series": "생활경제"}, {"format": "tikok"}, {"voice": ""}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                build(dict(episode(), **change))
        spec = episode()
        del spec["voice"]
        with self.assertRaises(ValueError):
            build(spec)

    def test_stream_and_timeline_mismatch(self):
        v, a = tracks()
        for streams in ([v], [a], [v, dict(a, start_time="2")], [v, dict(a, duration="42")],
                        [dict(v, width=1920), a], [dict(v, avg_frame_rate="24"), a],
                        [dict(v, side_data_list=[{"rotation": 90}]), a],
                        [dict(v, nb_read_frames="1799"), a], [dict(v, duration="59.99"), a],
                        tracks(74)):
            with self.subTest(streams=streams), self.assertRaises(ValueError):
                check_streams(streams, build(episode()))

    @patch("check_tiktok.subprocess.run")
    def test_silent_or_unreadable_audio(self, run):
        for log in (b"max_volume: -91.0 dB", b"max_volume: -inf dB", b""):
            run.return_value = subprocess.CompletedProcess([], 0, stderr=log)
            with self.assertRaises(ValueError):
                check_audio(Path("final.mp4"))
        run.return_value = subprocess.CompletedProcess([], 0, stderr=b"max_volume: -2.5 dB")
        check_audio(Path("final.mp4"))


if __name__ == "__main__":
    unittest.main()
