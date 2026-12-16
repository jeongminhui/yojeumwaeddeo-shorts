
"""Restore archived production media to their original paths without overwriting."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import tempfile
import zipfile

REPO = "jeongminhui/yojeumwaeddeo-media"
TAG = "legacy-media-20261217"
SOURCE_COMMIT = "5d5d2f57dc070390c5dae7b1b36be8a050a6a2a1"
INDEX_SHA256 = "0193b40cd67c213cae9a2d572a26668ee1b4e7e92bba7de5f19981d4d1412c64"
ROOT = Path(__file__).resolve().parents[1]


def download(name, directory):
    subprocess.run(
        ["gh", "release", "download", TAG, "--repo", REPO, "--pattern", name, "--dir", str(directory)],
        check=True,
    )
    return directory / name


def file_hash(path):
    with path.open("rb") as src:
        return hashlib.file_digest(src, "sha256").hexdigest()


def verify_file(path, details):
    if path.stat().st_size != details["bytes"] or file_hash(path) != details["sha256"]:
        raise ValueError(f"SHA-256 or size mismatch: {path}")


def file_target(name, root=ROOT):
    relative = PurePosixPath(name)
    if not relative.parts or relative.is_absolute() or ".." in relative.parts or chr(92) in name or ":" in name:
        raise ValueError(f"Invalid archive path: {name}")
    path = root.joinpath(*relative.parts)
    if not path.resolve().is_relative_to(root):
        raise ValueError(f"Path leaves the repository: {name}")
    cursor = path
    while cursor != root:
        if cursor.is_symlink():
            raise ValueError(f"Symbolic link is not a restore target: {cursor}")
        cursor = cursor.parent
    return path


def restore_one(package, details, scratch, root=ROOT):
    target = file_target(details["path"], root)
    if target.exists():
        verify_file(target, details)
        return False
    temp = scratch / "verified-media"
    with package.open(details["path"]) as src, temp.open("wb") as dest:
        shutil.copyfileobj(src, dest)
    verify_file(temp, details)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as dest, temp.open("rb") as src:
        shutil.copyfileobj(src, dest)
    verify_file(target, details)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selector = parser.add_mutually_exclusive_group(required=True)
    selector.add_argument("--all", action="store_true")
    selector.add_argument("--prefix", help="original repository-relative file or folder")
    selector.add_argument("--list", action="store_true")
    args = parser.parse_args()
    visibility = subprocess.check_output(
        ["gh", "repo", "view", REPO, "--json", "visibility", "--jq", ".visibility"], text=True
    ).strip()
    if visibility != "PRIVATE":
        parser.error("Archive repository is not verified as private.")
    with tempfile.TemporaryDirectory(prefix="yojeum-restore-") as directory:
        scratch = Path(directory)
        index = download("media-index.json", scratch)
        if file_hash(index) != INDEX_SHA256:
            parser.error("Archive index SHA-256 does not match this migration.")
        data = json.loads(index.read_text(encoding="utf8"))
        if data["commit"] != SOURCE_COMMIT:
            parser.error("Archive snapshot does not match this migration.")
        if args.list:
            for row in data["files"]:
                print(row["path"])
            return
        prefix = args.prefix.rstrip("/") if args.prefix else None
        selected = [
            row for row in data["files"]
            if args.all or (prefix and (row["path"] == prefix or row["path"].startswith(prefix + "/")))
        ]
        if not selected:
            parser.error("No files match that path.")
        restored = 0
        for bundle in data["bundles"]:
            entries = [row for row in selected if row["archive"] == bundle["name"]]
            if not entries:
                continue
            name = bundle["name"]
            if Path(name).name != name or not name.endswith(".zip"):
                parser.error("Invalid ZIP name in archive index.")
            zip_path = download(name, scratch)
            verify_file(zip_path, bundle)
            with zipfile.ZipFile(zip_path) as package:
                for entry in entries:
                    restored += restore_one(package, entry, scratch)
        print(f"{len(selected)} files verified, {restored} restored.")


if __name__ == "__main__":
    main()
