"""영상별 움직임의 넓이와 다시 볼 시각을 집계한다. 자동 승인용 점수가 아니다."""

import argparse
import json
from pathlib import Path
import subprocess

import numpy as np


def measure(frame, prev):
    # 크기와 화면비에 관계없이 상대 위치를 비교한다. 위아래 자막 공간을 덜어 낸다.
    changed = np.abs(frame[27:224].astype(np.int16) - prev[27:224]) > 22
    tiles = changed[:192].reshape(8, 24, 12, 40).mean(axis=(1, 3))
    return changed.mean(), (tiles >= 0.03).mean()


def audit(path):
    command = [
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(path.resolve()),
        "-map", "0:v:0", "-vf", "fps=10,scale=480:270,format=gray",
        "-an", "-f", "rawvideo", "-pix_fmt", "gray", "-",
    ]
    values = []
    prev = None
    with subprocess.Popen(command, stdout=subprocess.PIPE) as proc:
        while block := proc.stdout.read(480 * 270):
            frame = np.frombuffer(block, dtype=np.uint8).reshape(270, 480)
            if prev is not None:
                values.append(measure(frame, prev))
            prev = frame
        if proc.wait():
            raise subprocess.CalledProcessError(proc.returncode, command)
    if not values:
        raise ValueError(f"비교할 프레임이 부족합니다. {path}")
    summary = np.array(values) * 100
    pixels, tiles = np.median(summary, axis=0)
    # 한 번의 컷 전환보다 1초 내내 넓게 움직이는 구간을 먼저 찾아본다.
    seconds = [
        (round(float(np.median(summary[i:i + 10, 1])), 2), i // 10)
        for i in range(0, len(values) - 9, 10)
    ]
    return {
        "file": path.name,
        "pairs": len(values),
        "median_changed_pixels_pct": round(float(pixels), 2),
        "median_active_tiles_pct": round(float(tiles), 2),
        "review_1s": [
            {"start_s": t, "median_active_tiles_pct": pct}
            for pct, t in sorted(seconds, key=lambda v: -v[0])[:5] if pct > 0
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("videos", type=Path, nargs="+")
    args = parser.parse_args()
    print(json.dumps([audit(p) for p in args.videos], indent=2, ensure_ascii=False))
