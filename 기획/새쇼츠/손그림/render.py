"""연속 PNG와 완성 믹스를 손그림 쇼츠 MP4로 묶는다."""

import argparse
import json
import os
import sys
import struct
import subprocess
import wave
from pathlib import Path

PROFILE = Path(__file__).with_name("profile.json")


def check_inputs(art, mix, video):
    frames = sorted(art.glob("*.png"))
    if not frames:
        raise ValueError("그림이 없습니다.")
    size = (video["width"], video["height"])
    for index, frame in enumerate(frames):
        if frame.name != f"{index:04d}.png":
            raise ValueError(f"연속 번호를 확인하세요. 예상 파일 {index:04d}.png")
        with frame.open("rb") as src:
            header = src.read(24)
        if (
            len(header) != 24
            or header[:8] != b"\x89PNG\r\n\x1a\n"
            or struct.unpack(">II", header[16:]) != size
        ):
            raise ValueError(f"{frame.name}의 PNG 형식이나 크기를 확인하세요. 기대 크기 {size}")
    with wave.open(str(mix), "rb") as wav:
        samples = wav.getnframes()
        rate = wav.getframerate()
    if not samples or abs(samples * video["drawing_fps"] - len(frames) * rate) >= rate:
        raise ValueError("그림과 믹스의 길이가 한 그림 이상 차이 납니다.")
    return len(frames)


def video_settings():
    if not os.environ.get("YOJEUM_STYLE_LOCK"):
        return json.loads(PROFILE.read_text(encoding="utf-8"))["video"]

    # Direct script launches must resolve the same locked profile as the mixer.
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    try:
        from tools.style_profile import runtime_config
    finally:
        sys.path.pop(0)
    settings = runtime_config("handdrawn_v3")
    width, height = settings["render"]["shorts"]
    return {
        "width": width,
        "height": height,
        "drawing_fps": settings["motion"]["art_fps"],
        "output_fps": settings["render"]["output_fps"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("art", type=Path)
    parser.add_argument("mix", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.suffix.lower() != ".mp4" or args.output.exists():
        parser.error("새 MP4 경로가 필요합니다.")
    try:
        video = video_settings()
        count = check_inputs(args.art, args.mix, video)
    except (ValueError, OSError, wave.Error, EOFError) as exc:
        parser.error(str(exc))
    print(f"{count}장, {count / video['drawing_fps']:.3f}초")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-n",
            "-framerate",
            str(video["drawing_fps"]),
            "-start_number",
            "0",
            "-i",
            str(args.art / "%04d.png"),
            "-i",
            str(args.mix),
            "-vf",
            f"format=yuv420p,noise=c0s=5:c0f=u:all_seed=8,fps={video['output_fps']}",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "16",
            "-threads",
            "6",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-movflags",
            "+faststart",
            str(args.output),
        ],
        check=True,
    )


if __name__ == "__main__":
    main()
