"""검사용 도형과 정현파만 쓴다. 원본·녹음·게시 서비스에 접근하지 않는다."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/handdrawn_v3"))
from story_v1 import read, track
from story_v1.review import inspect_media


@unittest.skipUnless(os.getenv("STORY_MEDIA_TEST") == "1", "전체 렌더는 STORY_MEDIA_TEST=1로 실행")
class Media(unittest.TestCase):
    def test_final_short(self):
        import numpy as np
        import build
        import ink
        import gate
        import sound
        from story_v1 import CAST
        self.assertEqual(set(CAST), set(sound.CAST))
        plan_path = HERE / "shorts.json"
        plan = read(plan_path)
        frames = plan["seconds"] * 15
        voice = np.sin(np.arange(frames * 3200) * (220 * 2 * np.pi / 48000)) * .213
        for i, *_ in track(plan):
            voice[(i - 1) * 3200:(i + 7) * 3200] = 0
        beats = [(i - 2, i, i + 4, str(j), c["action"]) for j, c in enumerate(plan["cues"])
                 for i in [round(c["at"] * 15)]]
        contacts = [(i, "접촉") for _, i, *_ in beats]

        def scene(t):
            ink.box(260, 450, 220, 150, 8, ink.Y)
            ink.hand(150 + 100 * np.sin(3 * t), 400)

        def music(m):
            for i in range(plan["seconds"]):
                m.pluck(i, 65, .25, .05, 0)

        def foley(f):
            for i, _ in contacts:
                f.clink(i / 15, .65)

        with TemporaryDirectory() as d:
            dest = Path(d) / "test"
            fonts = ROOT / "롱폼/L06_AI사주/언어/ko-KR/손그림/v1"
            build.render(dest, fonts, frames, scene, [(0, 14, "기술 검사")], voice,
                         music, foley, None, contacts, beats=beats, sample=False, story=plan_path)
            media = dest / "film.mp4"
            report = inspect_media(plan, media)
            self.assertEqual(report["seconds"], 32)
            self.assertTrue(report["cast_track_checked"])
            with self.assertRaises(ValueError):
                inspect_media(dict(plan, version="다른 버전"), media)
            take = gate.read(dest / "take.json")
            # 실제 AAC와 렌더 트랙 비교. 이 시험용 영상의 전체 품질을 승인하지 않는다.
            gate.sound_check(media, take, frames)

    def test_final_long(self):
        plan = read(HERE / "long.json")
        with TemporaryDirectory() as d:
            media = Path(d) / "test.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=s=96x54:r=12",
                            "-f", "lavfi", "-i", "sine=frequency=200", "-t", str(plan["seconds"]),
                            "-c:v", "libx264", "-c:a", "aac", str(media)], check=True)
            report = inspect_media(plan, media)
            self.assertEqual(report["seconds"], 342)
            self.assertFalse(report["cast_track_checked"])
            with self.assertRaises(ValueError):
                inspect_media(dict(plan, seconds=341), media)


if __name__ == "__main__":
    unittest.main()
