"""Copy the pinned, verified sources into a new empty working directory."""

from pathlib import Path
import hashlib
import json
import subprocess
import argparse

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
TK = "10246dd0039d597036b8ebc7914c64421bcb198c"


def check(raw, record):
    if hashlib.sha256(raw).hexdigest() == record["sha256"]:
        return raw
    if record["path"].endswith((".srt", ".py", ".txt", ".json")):
        normalized = raw.replace(b"\r\n", b"\n")
        if hashlib.sha256(normalized).hexdigest() == record["sha256"]:
            return normalized
    raise ValueError(
        "원본과 일치하지 않습니다. 편집 위치를 다시 맞추세요. " + record["path"]
    )


def prepare(folder, repo, taekwondo=True):
    if folder.exists():
        raise FileExistsError(folder)
    inputs = json.loads((HERE / "inputs.json").read_text("utf-8"))
    for local, record in inputs.items():
        path = record["path"]
        if path.startswith("쇼츠/032_"):
            if not taekwondo:
                continue
            if not (repo / path).exists():
                raw = subprocess.check_output(
                    ["git", "-C", str(repo), "show", TK + ":" + path]
                )
            else:
                raw = (repo / path).read_bytes()
        else:
            raw = (repo / path).read_bytes()
        binary = check(raw, record)
        dest = folder / local
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("xb") as f:
            f.write(binary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--without-032", action="store_true")
    opt = parser.parse_args()
    prepare(opt.folder.resolve(), REPO, not opt.without_032)
