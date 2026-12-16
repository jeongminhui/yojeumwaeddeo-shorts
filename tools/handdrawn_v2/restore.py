"""Restore the complete review files from the versioned Git archive offline."""

import hashlib
import json
from pathlib import Path
import argparse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def assemble(base, entry, dest):
    dest.parent.mkdir(exist_ok=True, parents=True)
    h = hashlib.sha256()
    try:
        stream = dest.open("xb")
    except FileExistsError:
        if hashlib.sha256(dest.read_bytes()).hexdigest() == entry["sha256"]:
            return
        raise
    try:
        with stream:
            for part in entry["paths"]:
                buf = (base / part).read_bytes()
                h.update(buf)
                stream.write(buf)
            if h.hexdigest() != entry["sha256"]:
                raise ValueError("복원 결과가 원본과 다릅니다. " + str(dest))
    except BaseException:
        dest.unlink(missing_ok=True)
        raise


def restore(folder, repo=ROOT):
    assets = json.loads((HERE / "archive.json").read_text("utf8"))
    for record in assets:
        target = folder / record["output"]
        assemble(repo, record, target)
        print(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    restore(parser.parse_args().folder.resolve())
