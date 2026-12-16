"""이전 그림을 재사용할 때 입력은 보존하고 새 폴더에 글꼴과 작화 모듈만 준비한다."""

import argparse
from pathlib import Path
import shutil


ROOT = Path(__file__).resolve().parents[2]
LONG = ROOT / "롱폼/L06_AI사주/언어/ko-KR/손그림"
SHORT = ROOT / "기획/새쇼츠/손그림/두번째묶음"


def prepare(dest, module):
    source = LONG / "v2/ink6.py" if module == "ink6" else SHORT / "ink.py"
    dest.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(source, dest / source.name)
    for name in ("Gaegu-Bold.ttf", "Jua-Regular.ttf", "Gaegu-OFL.txt", "Jua-OFL.txt"):
        shutil.copyfile(LONG / "v1" / name, dest / name)
    shutil.copytree(Path(__file__).with_name("glyphs_v1"), dest / "glyphs_v1",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("module", choices=("ink", "ink6"))
    parser.add_argument("dest", type=Path)
    args = parser.parse_args()
    prepare(args.dest, args.module)
