"""Select one versioned production profile without inheriting another style."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
STYLES = ROOT / "styles"
EPISODE_FORMATS = {"쇼츠": "shorts", "롱폼": "long"}
PRODUCTION_ROOTS = {*EPISODE_FORMATS, "episodes"}
SECTIONS = {"art", "motion", "voice", "audio", "render", "review"}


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
    if int(version) >= 2:
        bundle = profile.get("production", {})
        if set(bundle) != SECTIONS or not all(isinstance(v, dict) and v for v in bundle.values()):
            raise ValueError(f"{key}: 독립 작화·모션·낭독·음향·렌더·검수 설정이 필요합니다.")
        if set(bundle["voice"]) != set(profile["formats"]):
            raise ValueError(f"{key}: 지원 형식마다 독립 낭독 설정이 필요합니다.")
        raw = raw.replace(b"\r\n", b"\n")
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


def requires_lock(input_path):
    """Only production directories present when styles were introduced can opt out."""
    path = Path(input_path).resolve()
    if not path.is_relative_to(ROOT):
        return False  # standalone tooling and test fixtures are not episode folders
    parts = path.relative_to(ROOT).parts
    if len(parts) < 3 or parts[0] not in PRODUCTION_ROOTS:
        return False
    existing = (STYLES / "legacy-episodes.txt").read_text(encoding="utf-8").splitlines()
    return "/".join(parts[:2]) not in existing


def for_story(plan, story_path, lock_path=None):
    path = lock_path if lock_path is not None else Path(story_path).with_name("style-lock.json")
    if lock_path is not None or path.exists():
        if path.resolve().parent != Path(story_path).resolve().parent:
            raise ValueError("연출표와 같은 편 폴더의 스타일 잠금만 사용할 수 있습니다.")
        return check(path, format=plan["format"], story_style=plan["style"])
    if requires_lock(story_path):
        raise ValueError("새 편에 style-lock.json이 없습니다. 제작 스타일을 먼저 선택하세요.")
    return None  # Existing episodes and standalone fixtures keep their original behavior.


def catalog(format):
    latest = {}
    for path in sorted(STYLES.glob("*/v*.json")):
        m = re.fullmatch(r"v([1-9][0-9]*)", path.stem)
        if m:
            slug = path.parent.name
            # The latest shorts preset may not support long-form. Resolve per format.
            version = int(m[1])
            if slug in latest and latest[slug][0] >= version:
                continue
            profile = resolve(f"{slug}@{version}")[1]
            if format in profile["formats"]:
                latest[slug] = (version, profile)
    return [profile for _, profile in latest.values()]


def runtime_config(engine):
    """Only explicit, matching locks supply runtime configuration; legacy remains untouched."""
    path = os.environ.get("YOJEUM_STYLE_LOCK")
    if not path:
        return {}
    profile = check(path)
    settings = profile.get("production", {})
    if settings.get("render", {}).get("engine") != engine:
        raise ValueError(f"{profile['id']} cannot run with {engine}")
    return settings


def write_lock(path, data):
    with path.open("x", encoding="utf-8", newline="\n") as file:
        file.write(json.dumps(data, indent=2) + "\n")


def start(episode, key=None):
    if (len(episode.parts) != 2 or episode.parts[0] not in EPISODE_FORMATS
            or not re.fullmatch(r"(?:L)?[0-9]+_[\w -]+", episode.name)
            or (ROOT / episode).resolve() != ROOT / episode):
        raise ValueError("저장소 기준 편 폴더가 필요합니다. 예: 쇼츠/038_주제, 롱폼/L10_주제")
    fmt = EPISODE_FORMATS[episode.parts[0]]
    if key is None:
        candidates = catalog(fmt)
        if not sys.stdin.isatty():
            raise ValueError("--style로 하나를 선택해야 합니다. 기본 스타일은 없습니다.")
        for i, profile in enumerate(candidates, 1):
            print(f"{i}. {profile['name']} ({profile['id']})")
        answer = input("이 편의 스타일 번호 (취소: Enter): ").strip()
        if not answer.isascii() or not answer.isdecimal() or not 1 <= int(answer) <= len(candidates):
            raise ValueError("스타일을 확정하지 않았습니다.")
        key = candidates[int(answer) - 1]["id"]
    data, profile = resolve(key)
    if fmt not in profile["formats"]:
        raise ValueError(f"{key}은 {fmt}에서 검증되지 않았습니다.")
    directory = ROOT / episode
    if any(directory.glob("story*.json")) or any(directory.glob("*연출표*.json")):
        raise ValueError("기존 연출표가 있는 편은 start로 다시 설정하지 않습니다.")
    directory.mkdir(parents=True, exist_ok=True)
    write_lock(directory / "style-lock.json", data)
    return profile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    begin = sub.add_parser("start", help="새 편의 스타일 선택을 받아 잠금 파일 생성")
    begin.add_argument("episode", type=Path)
    begin.add_argument("--style")
    lock = sub.add_parser("lock")
    lock.add_argument("id")
    lock.add_argument("path", type=Path)
    read = sub.add_parser("check")
    read.add_argument("path", type=Path)
    read.add_argument("--format", choices=("shorts", "long"))
    args = parser.parse_args()
    try:
        if args.command == "start":
            profile = start(args.episode, args.style)
        elif args.command == "lock":
            data, profile = resolve(args.id)
            write_lock(args.path, data)
        else:
            profile = check(args.path, format=args.format)
        print(json.dumps(profile, ensure_ascii=False, indent=2))
    except (EOFError, OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
