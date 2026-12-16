import hashlib
from pathlib import Path
import tempfile
import unittest
import zipfile

from tools.restore_legacy_media import file_target, restore_one


class Restore(unittest.TestCase):
    def test_restore_preserves_bytes_and_does_not_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            scratch = Path(directory)
            root = scratch / "repo"
            root.mkdir()
            payload = b"original video bytes"
            name = "episode/version/video.mp4"
            details = {"path": name, "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()}
            path = scratch / "test.zip"
            with zipfile.ZipFile(path, "w") as z:
                z.writestr(name, payload)
            with zipfile.ZipFile(path) as z:
                self.assertTrue(restore_one(z, details, scratch, root))
                self.assertFalse(restore_one(z, details, scratch, root))
                (root / name).write_bytes(b"user edit")
                with self.assertRaises(ValueError):
                    restore_one(z, details, scratch, root)
            self.assertEqual((root / name).read_bytes(), b"user edit")

    def test_rejects_escaping_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            for name in ("/tmp/video.mp4", "../video.mp4", "nested/../../video.mp4", "C:/video.mp4", r"nested\..\video.mp4"):
                with self.subTest(name=name), self.assertRaises(ValueError):
                    file_target(name, Path(directory))
