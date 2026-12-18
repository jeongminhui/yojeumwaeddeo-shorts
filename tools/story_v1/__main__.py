"""python3 -B -m tools.story_v1 연출표.json [--media 최종.mp4 --out 검수_v1.json]"""
import argparse
import json
from pathlib import Path
import subprocess

from . import read, sheet
from ..style_profile import for_story
from .review import inspect_media, moments


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--media", type=Path)
    parser.add_argument("--style-lock", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.out and not args.media:
        parser.error("검수 기록에는 완성본이 필요합니다.")
    try:
        plan = read(args.plan)
        profile = for_story(plan, args.plan, args.style_lock)
        print(sheet(plan))
        if profile:
            print("제작 스타일", profile["id"])
        if args.media:
            report = inspect_media(plan, args.media, profile=profile)
            print("실측", report["timing"])
            for t, name, note in moments(plan):
                print(f"{t:.2f}초 {name} · 화면과 소리로 확인할 변화 · {note}")
            if args.out:
                with args.out.open("x", encoding="utf8") as f:
                    json.dump(report, f, ensure_ascii=False, indent=2)
                    f.write("\n")
            print("기술 대조 완료. 실제 연기와 내용은 완성본을 보고 들어 검수하세요.")
    except (KeyError, ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
