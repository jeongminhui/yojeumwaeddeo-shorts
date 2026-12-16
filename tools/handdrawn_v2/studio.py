"""Ink v2. Run in the prepared scratch directory. Source artwork is read-only."""

import json, math, os, subprocess, sys
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw
from fontTools.ttLib import TTFont

ROOT = Path.cwd()
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)
SRC = ROOT / "sources"
os.environ["INK_FONTS"] = str(SRC / "fortune")
FF = os.environ.get("FFMPEG", "ffmpeg")


def data(p):
    return json.loads(Path(p).read_text("utf-8-sig"))


def safe_type(k, *mods):
    cm = [
        TTFont(SRC / "fortune" / s).getBestCmap()
        for s in ("Jua-Regular.ttf", "Gaegu-Bold.ttf")
    ]
    original = k.txt

    @lru_cache(None)
    def clean(s, hand):
        t = s.translate(
            str.maketrans(
                {
                    "│": "|",
                    "…": "...",
                    "×": "x",
                    "·": "/",
                    "‘": "'",
                    "’": "'",
                    "“": '"',
                    "”": '"',
                    "÷": "/",
                    "₩": "W",
                    "〜": "~",
                    "→": ">",
                    "↓": "감소",
                    "↑": "증가",
                    "–": "-",
                    "−": "-",
                    "•": "/",
                    "~": "-",
                }
            )
        )
        missing = {c for c in t if ord(c) not in cm[int(hand)]}
        if missing:
            raise ValueError((s, missing))
        return t

    def put(x, y, s, sz=32, col=k.I, mw=450, hand=False, outline=0, edge=k.W):
        original(x, y, clean(str(s), hand), sz, col, mw, hand, outline, edge)

    for m in (k, *mods):
        m.txt = put


def movie(name, frames, hz, draw, portrait=False):
    # Render from scene coordinates twice per output pair. No motion interpolation.
    W, H = (1080, 1920) if portrait else (1920, 1080)
    temp = OUT / (name + ".partial.mp4")
    args = [
        FF,
        "-y",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{W}x{H}",
        "-r",
        str(hz),
        "-i",
        "-",
        "-vf",
        "scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p,fps=" + str(hz * 2),
        "-threads",
        "3",
        "-c:v",
        "libx264",
        "-g",
        str(hz * 6),
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-preset",
        "veryfast",
        "-tune",
        "animation",
        "-crf",
        "18",
        "-an",
        str(temp),
    ]
    proc = subprocess.Popen(args, stdin=subprocess.PIPE)
    try:
        for i in range(frames):
            im = draw(i, 2)
            if im.size != (W, H):
                raise ValueError(im.size)
            proc.stdin.write(im.tobytes())
            if not i % 450:
                print(name, i, frames, flush=True)
    finally:
        proc.stdin.close()
        rc = proc.wait()
    if rc:
        raise RuntimeError(args)
    temp.replace(OUT / (name + ".silent.mp4"))


def checkbook(name, times, draw, portrait=False, cols=5):
    w, h = (180, 320) if portrait else (288, 162)
    canvas = Image.new("RGB", (w * cols, h * math.ceil(len(times) / cols)), "#272032")
    for j, i in enumerate(times):
        im = draw(i, 1).resize((w - 2, h - 2), Image.Resampling.LANCZOS)
        canvas.paste(im, ((j % cols) * w, (j // cols) * h))
    canvas.save(OUT / (name + ".jpg"), quality=92)
