"""Extract timestamped frames for review, not automated approval."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import subprocess


def make_sheet(video, output):
    from PIL import Image, ImageDraw

    video = Path(video).resolve()
    output = Path(output).resolve()
    if output.suffix.lower() != ".png" or output == video:
        raise ValueError("출력은 다른 PNG 경로여야 합니다.")
    info = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=duration:format=duration", "-of", "json", str(video),
    ]))
    stream = info["streams"][0]
    total = stream.get("duration")
    if not total or total == "N/A":
        total = info["format"]["duration"]
    duration = Fraction(total)
    if duration <= 0:
        raise ValueError("영상 길이 확인 필요")
    sheet = Image.new("RGB", (4 * 196, 4 * 348), "#271f1d")
    draw = ImageDraw.Draw(sheet)
    for i in range(16):
        t = float(duration * i / 16)
        raw = subprocess.check_output([
            "ffmpeg", "-v", "error", "-xerror", "-ss", f"{t:.6f}", "-i", str(video),
            "-frames:v", "1", "-vf",
            "scale=180:320:force_original_aspect_ratio=decrease,pad=180:320:(ow-iw)/2:(oh-ih)/2",
            "-threads", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
        ])
        if len(raw) != 180 * 320 * 3:
            raise ValueError(f"프레임을 읽지 못했습니다: {t:.3f}s")
        x, y = i % 4 * 196 + 8, i // 4 * 348 + 4
        sheet.paste(Image.frombytes("RGB", (180, 320), raw), (x, y))
        draw.text((x, y + 323), f"{i+1:02d}   {t:06.2f}s", fill="white")
    with output.open("xb") as f:
        sheet.save(f, "PNG")
    return output


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    print(make_sheet(a.video, a.output))
