"""Archive an exact MP4 in the owner's private, version-tagged Releases."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
import re
import subprocess

REPO = "jeongminhui/yojeumwaeddeo-media"
TAG = re.compile(r"(?:[0-9]{3,}|L[0-9]{2,})-[a-z0-9]+(?:-[a-z0-9]+)*-v[1-9][0-9]*")
ASSET = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\.mp4", re.IGNORECASE)


def gh(*args):
    return subprocess.check_output(["gh", *args], encoding="utf-8").strip()


def assert_private():
    repo = json.loads(gh("repo", "view", REPO, "--json", "nameWithOwner,visibility"))
    if repo != {"nameWithOwner": REPO, "visibility": "PRIVATE"}:
        raise ValueError("소유자 또는 비공개 여부가 일치하지 않아 보관하지 않습니다.")


def releases(tag):
    # List tags first: an API/auth failure is not treated as a missing release.
    result = gh("api", "--paginate", f"repos/{REPO}/releases?per_page=100",
                "--jq", f'.[] | select(.tag_name == "{tag}") | .id')
    return result.splitlines()


def verify(asset, size, sha):
    if (asset["state"], asset["size"], asset.get("digest")) != ("uploaded", size, f"sha256:{sha}"):
        raise ValueError("Release 파일 크기나 SHA-256 불일치. 덮어쓰지 말고 확인하세요.")


def archive(tag, path):
    if not TAG.fullmatch(tag) or not ASSET.fullmatch(path.name):
        raise ValueError("예: 032-sehsin-ko-kr-v1 / 032_sehsin_ko-KR_v1.mp4")
    size = path.stat().st_size
    if not 0 < size < 2**31:
        raise ValueError("MP4는 0바이트 초과, 2GiB 미만이어야 합니다.")
    with path.open("rb") as src:
        if src.read(12)[4:8] != b"ftyp":
            raise ValueError("MP4 헤더가 아닙니다.")
        src.seek(0)
        sha = file_digest(src, "sha256").hexdigest()
    assert_private()
    ids = releases(tag)
    if not ids:
        gh("release", "create", tag, "--repo", REPO, "--title", tag, "--latest=false",
           "--notes", "Private video archive. This does not upload or publish anything on YouTube.")
        ids = releases(tag)
    if len(ids) != 1:
        raise ValueError("릴리스 태그를 하나로 확인할 수 없습니다.")
    endpoint = f"repos/{REPO}/releases/{ids[0]}/assets"
    def lookup():
        raw = gh("api", "--paginate", endpoint + "?per_page=100",
                 "--jq", f'.[] | select(.name == "{path.name}")')
        return json.loads(raw) if raw else None

    asset = lookup()
    if asset is None:
        assert_private()
        gh("release", "upload", tag, str(path.resolve()), "--repo", REPO)
        asset = lookup()
    if asset is None:
        raise ValueError("업로드 후 파일을 찾지 못했습니다.")
    verify(asset, size, sha)
    print(json.dumps({"release": f"https://github.com/{REPO}/releases/tag/{tag}",
                      "asset": asset["name"], "bytes": size, "sha256": sha}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag")
    parser.add_argument("video", type=Path)
    args = parser.parse_args()
    try:
        archive(args.tag, args.video)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
