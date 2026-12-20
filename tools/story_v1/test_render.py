"""검사용 도형과 정현파만 쓴다. 원본·녹음·게시 서비스에 접근하지 않는다."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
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
            import hashlib
            from still_review import ROLES, digest
            # Exercise the legacy 4A contract with test-only pictures.
            review = Path(d) / "fixture.json"
            stills = {}
            for key, i in zip(ROLES, (0, 3, 6, 9)):
                pic = Path(d) / (key + ".png")
                ink.frame(i, scene).save(pic)
                stills[key] = dict(file=pic.name, sha256=digest(pic))
            review.write_text(json.dumps(dict(mode="A", reviewer="test fixture", approved=True,
                                              story_sha256=digest(plan_path), stills=stills,
                                              voice_pcm_sha256=hashlib.sha256(voice.tobytes()).hexdigest())))
            build.render(dest, fonts, frames, scene, [(0, 14, "기술 검사")], voice,
                         music, foley, None, contacts, beats=beats, sample=False, story=plan_path,
                         still_review=review)
            media = dest / "film.mp4"
            report = inspect_media(plan, media)
            self.assertEqual(report["seconds"], 32)
            self.assertTrue(report["cast_track_checked"])
            with self.assertRaises(ValueError):
                inspect_media(dict(plan, version="다른 버전"), media)
            take = gate.read(dest / "take.json")
            # 실제 AAC와 렌더 트랙 비교. 이 시험용 영상의 전체 품질을 승인하지 않는다.
            gate.sound_check(media, take, frames)

    def test_single_drawing_freeform(self):
        import numpy as np
        import build
        import gate
        import ink
        import proof026
        from tools.style_profile import resolve, write_lock

        def scene(t):
            ink.oval(135, 330, 85, 116, ink.RED)
            ink.ln(74, 524, 109, 483, 130, 422, w=12)

        with TemporaryDirectory() as d:
            path = Path(d)
            dest = path / "render"
            lock = path / "style-lock.json"
            data, profile = resolve("character-ink@4")
            write_lock(lock, data)
            plan_path = path / "story.json"
            plan = dict(read(HERE / "shorts.json"), seconds=3,
                        cues=[dict(at=0, action="한쪽 그림 유지", say="기술 검사", source="시험")])
            plan_path.write_text(json.dumps(plan))
            n = 45
            voice = .20 * np.sin(np.arange(n * 3200) * (600 * 2 * np.pi / 48000))
            fonts = ROOT / "롱폼/L06_AI사주/언어/ko-KR/손그림/v1"
            captions = [(0, n, "기술 검사")]
            with patch.dict(os.environ, YOJEUM_STYLE_LOCK=str(lock)), \
                 patch.object(ink, "art", profile["production"]["art"]):
                review = proof026.prepare(path/"board", fonts, scene, captions, voice,
                                          plan_path, layers="바탕과 시험 도형")
                raw = gate.read(review)
                self.assertNotIn("mode", raw)
                self.assertEqual(list(raw["stills"]), ["01", "02", "03", "04"])
                self.assertEqual(len({s["sha256"] for s in raw["stills"].values()}), 1)
                def render(draw):
                    build.render(dest, fonts, n, draw, captions, voice, sample=False,
                                 story=plan_path, still_review=review)

                with self.assertRaisesRegex(ValueError, "명시적 승인"):
                    render(scene)
                self.assertFalse(dest.exists())
                raw.update(reviewer="test fixture", approved=True)
                review.write_text(json.dumps(raw))
                render(scene)
                media = dest / "film.mp4"
                take = gate.read(dest/"take.json")
                self.assertEqual(set(take["silent_stems"]), {"music", "foley"})
                self.assertEqual(inspect_media(plan, media, profile=profile)["seconds"], 3)
                with self.assertRaises(ValueError):
                    inspect_media(plan, media, profile={"id": "character-ink@3"})
                ink.frame(0, lambda t: ink.oval(288, 430, 222, 211, ink.DARK)).save(path/"cover.png")
                files = gate.check(dict(file="render/film.mp4", cover="cover.png",
                                        title="기술 검사", style="handdrawn"), path)
                form = gate.template(files)
                self.assertEqual(len(form["items"]), 1)
                with self.assertRaisesRegex(ValueError, "승인 누락"):
                    gate.review(files, form)
                expected = proof026.approved_frames(review, n)
                with self.assertRaisesRegex(ValueError, "승인본"):
                    proof026.check_frame(expected, min(expected), ink.frame(0, scene))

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
