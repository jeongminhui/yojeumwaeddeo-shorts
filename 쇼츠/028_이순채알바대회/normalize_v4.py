"""Apply one measured gain to the mix and all stems; never alter timing or the source."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
import shutil
import subprocess

import numpy as np
from scipy.io import wavfile


def sha(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def level(path):
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
         "-af", "loudnorm=I=-14.5:TP=-1.1:LRA=7:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=True,
    )
    return json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}")+1])


def normalize(source, out):
    take = json.loads((source / "take.json").read_text(encoding="utf-8"))
    if take["video"] != sha(source / "film.mp4") or take["sample"]:
        raise ValueError("입력 렌더와 take 지문이 다르거나 시연입니다.")
    if out.exists():
        raise ValueError("이미 있는 최종 폴더를 덮어쓰지 않습니다.")
    stats = level(source / "mix.wav")
    gain_db = min(-14.5 - float(stats["input_i"]), -1.55 - float(stats["input_tp"]))
    factor = 10 ** (gain_db / 20)
    out.mkdir(parents=True)
    for kind, expected in take["stems"].items():
        name = f"{kind}.wav"
        original = source / name
        if sha(original) != expected:
            raise ValueError(f"{name} 지문이 다릅니다.")
        rate, samples = wavfile.read(original)
        if rate != 48000 or samples.dtype != np.int16:
            raise ValueError(f"{name}은 48kHz PCM16이어야 합니다.")
        derived = np.clip(np.rint(samples.astype(float) * factor), -32767, 32767).astype(np.int16)
        wavfile.write(out / name, rate, derived)
        take["stems"][kind] = sha(out / name)
    shutil.copy2(source / "cover.png", out / "cover.png")
    # Keep the rendered pixels unchanged; only the lossless-stem-derived AAC is replaced.
    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-n", "-i", str(source/"film.mp4"),
                    "-i", str(out/"mix.wav"), "-map", "0:v:0", "-map", "1:a:0",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart",
                    str(out/"film.mp4")], check=True)
    take["video"] = sha(out/"film.mp4")
    after = level(out/"film.mp4")
    take["loudness"] = {"gain_db": round(gain_db, 2), "lufs": float(after["input_i"]), "dbtp": float(after["input_tp"])}
    (out/"take.json").write_text(json.dumps(take, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"sha256": take["video"], **take["loudness"]}))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    normalize(a.source, a.out)
