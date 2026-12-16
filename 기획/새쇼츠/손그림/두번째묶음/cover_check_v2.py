"""손그림 쇼츠의 전용 표지를 게시 기록과 인코딩한 영상에 대조한다."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image


def load_cover(number, version=2, root=None):
    """두 번째 묶음의 표지와 편별 게시 기록을 읽는다. 예전 추출본으로 대체하지 않는다."""
    if root is None:
        root = Path(__file__).resolve().parents[4]
    (episode,) = (root / "쇼츠").glob(f"{number:03d}_*")
    ko = episode / "언어" / "ko-KR"
    stem = f"{number:03d}_handdrawn_cover_v{version}"
    record = json.loads((ko / "게시" / f"{stem}.json").read_text(encoding="utf-8"))
    video = json.loads((ko / "손그림" / "youtube.json").read_text(encoding="utf-8"))
    if record["video_id"] != video["video_id"] or record["cover_version"] != version:
        raise ValueError(f"{stem}의 영상 ID 또는 표지 버전이 맞지 않습니다.")
    cover = ko / "미리보기" / f"{stem}.jpg"
    if not cover.is_file():
        raise FileNotFoundError(f"전용 썸네일이 없습니다. {cover}")
    if record["cover"] != f"../미리보기/{cover.name}":
        raise ValueError(f"{stem}의 표지 경로를 확인하세요.")
    digest = hashlib.sha256(cover.read_bytes()).hexdigest()
    if digest != record["sha256"] or digest == record["previous_cover_sha256"]:
        raise ValueError(f"{stem}의 파일이 기록과 다르거나 기존 표지와 같습니다.")
    with Image.open(cover) as image:
        if image.format != "JPEG" or image.size != (1080, 1920) or image.mode != "RGB":
            raise ValueError(f"{cover.name}은 1080×1920 RGB JPEG여야 합니다.")
        image.load()
        preview = np.asarray(image.resize((135, 240), Image.Resampling.LANCZOS))
    return cover, digest, preview


def check_frames(preview, frames):
    """같은 크기의 RGB 영상과 비교해 JPEG 재압축된 캡처도 찾는다."""
    if not len(frames) or frames.shape[1:] != preview.shape:
        raise ValueError("비교할 영상 프레임 크기나 개수를 확인하세요.")
    target = preview.astype(np.int16)
    for start in range(0, len(frames), 32):
        errors = np.abs(frames[start : start + 32].astype(np.int16) - target).mean(axis=(1, 2, 3))
        if errors.min() <= 6:
            index = start + int(errors.argmin())
            raise ValueError(f"영상 {index}번 프레임과 거의 같습니다. 전용 표지를 확인하세요.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episodes", nargs="+", type=int)
    parser.add_argument("--cover-version", type=int, default=2)
    args = parser.parse_args()
    seen = set()
    for episode_id in args.episodes:
        path, sha, _ = load_cover(episode_id, args.cover_version)
        if sha in seen:
            parser.error(f"서로 다른 편에 같은 표지가 있습니다. {path.name}")
        seen.add(sha)
        print(path.name, sha)
