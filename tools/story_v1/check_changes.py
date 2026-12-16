"""Check changed production plans and reject newly tracked render outputs."""
import argparse
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import unicodedata


def changed(base, head, kinds):
    output = subprocess.check_output([
        "git", "diff", "--name-only", "--no-renames", f"--diff-filter={kinds}",
        "-z", base, head, "--",
    ])
    return output.decode("utf-8").rstrip("\0").split("\0") if output else []


def is_plan(path):
    part = PurePosixPath(unicodedata.normalize("NFC", path))
    if not part.parts:
        return False
    return (
        part.parts[0] in {"episodes", "쇼츠", "롱폼"}
        and re.fullmatch(r"(?:story.*|.*연출표.*)\.json", part.name, re.IGNORECASE)
        is not None
    )


def is_work_output(path):
    part = PurePosixPath(path)
    return part.parts[0] == "work" or part.suffix.lower() in {".mp4", ".wav", ".m4a", ".mp3", ".ttf", ".otf", ".ttc"}


def check_plan(path):
    print("연출표 검사:", repr(path), flush=True)
    failed = False
    for command in (
        ["-m", "tools.story_v1", path],
        ["기획/대본검사.py", path, "--strict"],
    ):
        failed |= subprocess.run([sys.executable, "-B", *command]).returncode != 0
    return failed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", nargs="?")
    parser.add_argument("head", nargs="?")
    parser.add_argument("--plan")
    args = parser.parse_args()
    if args.plan is not None:
        name = args.plan
        path = Path(name)
        if (args.base or args.head or not name or not is_plan(name)
            or "\\" in name or ":" in name or ".." in path.parts or path.is_absolute()
            or not path.is_file() or not path.resolve().is_relative_to(Path.cwd())):
            parser.error("저장소 내부의 연출표 JSON 경로가 필요합니다.")
        tracked = subprocess.run(
            ["git", "--literal-pathspecs", "ls-files", "--error-unmatch", "--", name],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        if tracked.returncode:
            parser.error("커밋에 있는 연출표만 검사할 수 있습니다.")
        return int(check_plan(name))
    refs = (args.base, args.head)
    if not all(ref and re.fullmatch(r"[0-9a-f]{40}", ref) for ref in refs):
        parser.error("두 개의 전체 Git 커밋 SHA가 필요합니다.")
    if args.head != subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip():
        parser.error("검사 대상 커밋과 체크아웃이 다릅니다.")
    added = [p for p in changed(*refs, "A") if is_work_output(p)]
    plans = [p for p in changed(*refs, "AMT") if is_plan(p)]
    for path in added:
        print("새 생성물 커밋 금지:", repr(path))
    failed = bool(added)
    for path in plans:
        failed |= check_plan(path)
    print(f"변경 연출표 {len(plans)}개, 새 생성물 {len(added)}개")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
