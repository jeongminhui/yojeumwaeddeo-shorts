"""저장된 034 검수본과 레이어 대조. 파일 생성이나 승인 변경 없이 실행한다."""

import hashlib
import json
from pathlib import Path
import sys

from PIL import Image, ImageChops

from layers_4a import HERE, KEYS, SIZE, STORY, WAV, compose, still_review, voice_pcm


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def verify(folder):
    scenes = read(folder / "scenes_4a.json")
    stills = folder / "stills_4a"
    review = read(stills / "still_review_v1.json")
    layers = folder / "layers"
    assert scenes["voice_sha256"] == still_review.digest(WAV)
    assert scenes["speed"] == 1 and scenes["seconds"] == read(STORY)["seconds"] == 44.1
    assert review["story_sha256"] == still_review.digest(STORY)
    assert review["voice_pcm_sha256"] == hashlib.sha256(voice_pcm().tobytes()).hexdigest()
    if review["approved"] is True:
        still_review.verify(stills / "still_review_v1.json", STORY, voice_pcm().tobytes())
        status = "승인 확인"
    else:
        assert review["approved"] is False and review["reviewer"] == ""
        status = "승인 대기"
    assert set(review["stills"]) == set(still_review.ROLES)
    files = set()
    time = 0
    assert len(scenes["cuts"]) == 16
    with Image.open(folder / "034_storyboard_4x4.png") as sheet:
        assert sheet.size == (1600, 3180)
        for n, row in enumerate(scenes["cuts"], 1):
            assert n == row["cut"] and time == row["start"] < row["end"]
            time = row["end"]
            items = row["layers"]
            assert len(items) == len({i["id"] for i in items})
            for item in items:
                path = layers / item["file"]
                files.add(path)
                with Image.open(path) as img:
                    x, y = item["xy"]
                    assert 0 <= x <= SIZE[0] - img.width and 0 <= y <= SIZE[1] - img.height
                    assert img.mode == "RGBA" and img.getbbox()
                    if item["id"] != "paper":
                        assert img.getextrema()[3][0] < 255, path
            frame = compose(layers, items)
            x, y = 32 + 388 * ((n - 1) % 4), 120 + 761 * ((n - 1) // 4)
            thumb = sheet.crop((x, y, x + 360, y + 640))
            assert not ImageChops.difference(
                frame.resize(thumb.size, Image.Resampling.LANCZOS), thumb
            ).getbbox(), n
            if n in KEYS:
                rec = review["stills"][KEYS[n]]
                path = stills / row["still"]
                assert path.name == rec["file"] and still_review.digest(path) == rec["sha256"]
                with Image.open(path) as img:
                    assert img.size == SIZE and img.format == "PNG"
                    assert not ImageChops.difference(img, frame).getbbox(), path
    assert time == scenes["seconds"]
    assert files == set(layers.glob("*.png"))
    print(f"{time:.2f}초 · {len(files)}개 레이어 · 16컷과 스틸 4장 RGB 일치 · {status}")


if __name__ == "__main__":
    verify(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE)
