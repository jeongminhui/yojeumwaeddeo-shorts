"""손그림 전용 표지 검사. 외부 연결이나 실제 업로드 없이 실행한다."""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

import numpy as np

from cover_check_v2 import check_frames, load_cover

ROOT = Path(__file__).resolve().parents[4]


class CoverTests(unittest.TestCase):
    def test_four_distinct_covers(self):
        covers = [load_cover(n) for n in (23, 24, 25, 27)]
        self.assertEqual(len({sha for _, sha, _ in covers}), 4)
        for _, _, preview in covers:
            self.assertEqual(preview.shape, (240, 135, 3))

    def test_no_fallback_to_frame_or_wrong_video(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            (ep,) = (ROOT / "쇼츠").glob("023_*")
            ko = root / "쇼츠" / ep.name / "언어/ko-KR"
            current, _, _ = load_cover(23)
            name = current.stem
            record = ko / "게시" / f"{name}.json"
            previous = ko / "손그림/023_cover.jpg"
            cover = ko / "미리보기" / current.name
            for target in (record, previous, ko / "손그림/youtube.json"):
                target.parent.mkdir(exist_ok=True, parents=True)
                shutil.copyfile(ROOT / target.relative_to(root), target)
            with self.assertRaises(FileNotFoundError):
                load_cover(23, root=root)
            cover.parent.mkdir()
            shutil.copyfile(previous, cover)
            with self.assertRaises(ValueError):
                load_cover(23, root=root)
            shutil.copyfile(current, cover)
            data = json.loads(record.read_text(encoding="utf-8"))
            data["video_id"] = "wrong-video"
            record.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "영상 ID"):
                load_cover(23, root=root)

    def test_recompressed_frame_in_final_batch_is_rejected(self):
        _, _, preview = load_cover(25)
        frames = np.zeros((35, *preview.shape), dtype=np.uint8)
        check_frames(preview, frames)
        frames[-1] = np.clip(preview.astype(np.int16) + 3, 0, 255)
        with self.assertRaisesRegex(ValueError, "34번"):
            check_frames(preview, frames)


if __name__ == "__main__":
    unittest.main()
