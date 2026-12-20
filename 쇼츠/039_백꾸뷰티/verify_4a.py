"""원화와 장면표, 스틸 및 4B에 보낼 PCM을 대조한다. 승인 변경은 하지 않는다."""

from PIL import Image, ImageChops
from timeline import HERE, REVIEW, STORY, START, CUTS, KEYS, WAV, gate, read, check_timing
import still_review
from layers_4a import frame, parts
from audio_039 import voice_pcm


def verify():
    check_timing()
    scenes = read(HERE / "scenes_4a.json")
    assert scenes["voice_sha256"] == gate.digest(WAV)
    assert len(scenes["cuts"]) == len(CUTS)
    review = still_review.verify(REVIEW, STORY, voice_pcm().tobytes())
    assert review["mode"] == "B"
    with Image.open(HERE / "039_storyboard_4x4.png") as sheet:
        for j, (row, cut) in enumerate(zip(scenes["cuts"], CUTS)):
            assert row["cut"] == j + 1 and row["end_exclusive"] == START[j + 1]
            assert (row["start_frame"], row["contact"], row["key"]) == cut[:3]
            pic = frame(row["key"])
            assert parts == row["layers"] and len(parts) >= 5
            x, y = 12 + 376 * (j % 4), 12 + 678 * (j // 4)
            small = pic.resize((360, 640), Image.Resampling.LANCZOS)
            assert not ImageChops.difference(small, sheet.crop((x, y, x + 360, y + 640))).getbbox()
            if j + 1 in KEYS:
                with Image.open(REVIEW.parent / row["still"]) as still:
                    assert not ImageChops.difference(pic, still.convert("RGB")).getbbox()
                assert read(REVIEW)["stills"][KEYS[j + 1]]["file"] == row["still"]
    print(f"{len(CUTS)}컷, 독립 코드 레이어, 4개 스틸 RGB와 원음·4B 음성 해시 일치", review)
    return review


if __name__ == "__main__":
    verify()
