"""Select one versioned production profile without inheriting another style."""
import argparse
import hashlib
import json
from pathlib import Path
import re

STYLES = Path(__file__).resolve().parents[1] / "styles"


def resolve(key):
    match = re.fullmatch(r"([a-z]+(?:-[a-z]+)*)@([1-9][0-9]*)", key) if isinstance(key, str) else None
    if not match:
        raise ValueError("스타일은 버전을 포함한 단일 키여야 합니다. 예: editorial-svg@1")
    slug, version = match.groups()
    path = STYLES / slug / f"v{version}.json"
    if not path.is_file():
        raise ValueError(f"등록되지 않은 스타일: {key}")
    raw = path.read_bytes()
    profile = json.loads(raw)
    if profile.get("id") != key:
        raise ValueError(f"프로필 키 불일치: {key}")
    return {"id": key, "sha256": hashlib.sha256(raw).hexdigest()}, profile


def check(path, *, format=None, story_style=None):
    def unique(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError("잠금 파일에 중복 키가 있습니다.")
        return result

    lock = json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    if not isinstance(lock, dict) or set(lock) != {"id", "sha256"}:
        raise ValueError("스타일 잠금 파일에는 id와 sha256만 필요합니다.")
    expected, profile = resolve(lock["id"])
    if lock != expected:
        raise ValueError("스타일 설정이 변경됐습니다. 기존 버전을 고치지 말고 새 버전을 선택하세요.")
    if format is not None and format not in profile["formats"]:
        raise ValueError(f"{profile['id']}은 {format}에서 검증되지 않았습니다.")
    if story_style is not None and story_style != profile["story_style"]:
        raise ValueError("연출표 style과 편별 스타일 잠금이 일치하지 않습니다.")
    return profile


def for_story(plan, story_path, lock_path=None):
    path = lock_path if lock_path is not None else Path(story_path).with_name("style-lock.json")
    if lock_path is not None or path.exists():
        if path.resolve().parent != Path(story_path).resolve().parent:
            raise ValueError("연출표와 같은 편 폴더의 스타일 잠금만 사용할 수 있습니다.")
        return check(path, format=plan["format"], story_style=plan["style"])
    return None  # Existing episodes keep their original behavior.


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    lock = sub.add_parser("lock")
    lock.add_argument("id")
    lock.add_argument("path", type=Path)
    read = sub.add_parser("check")
    read.add_argument("path", type=Path)
    read.add_argument("--format", choices=("shorts", "long"))
    args = parser.parse_args()
    try:
        if args.command == "lock":
            data, profile = resolve(args.id)
            with args.path.open("x", encoding="utf-8", newline="\n") as file:
                file.write(json.dumps(data, indent=2) + "\n")
        else:
            profile = check(args.path, format=args.format)
        print(json.dumps(profile, ensure_ascii=False, indent=2))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
