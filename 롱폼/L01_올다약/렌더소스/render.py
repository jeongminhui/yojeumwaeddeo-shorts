"""Replace the ending on the archived first cut and update its three caption tracks."""
import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile
from scipy.signal import resample_poly

CUT = 296.866667
FPS = 30
SIZE = (1920, 1080)
SAMPLE_RATE = 48000
NARRATION = Path("언어/ko-KR/내레이션/ending.wav")
FINAL = Path("언어/ko-KR/영상/L01_ko-KR_v2.mp4")
FONT_DIR = Path("/usr/share/fonts/opentype/noto")
EPISODE = Path(__file__).resolve().parent.parent


def font(size, weight="Regular"):
    return ImageFont.truetype(str(FONT_DIR / f"NotoSansCJK-{weight}.ttc"), size, index=1)


def run(*args):
    subprocess.run(args, check=True)


def assemble_voice(takes, target):
    audio = [np.zeros(int(.20 * SAMPLE_RATE), dtype=np.float32)]
    spans = []
    for i, pause in enumerate((.38, .40, .55, .95), start=1):
        rate, raw = wavfile.read(takes / f"line-{i}.wav")
        samples = resample_poly(raw.astype(np.float32) / 32768, SAMPLE_RATE, rate)
        # Match the audible body of the archived narration while preserving the new take's peaks.
        active = np.abs(samples) > .012
        if active.any():
            rms = np.sqrt(np.mean(samples[active] ** 2))
            samples *= min(.13 / rms, .69 / np.max(np.abs(samples)))
        if i == 1:
            samples[:960] *= np.linspace(0, 1, 960)
        start = sum(len(part) for part in audio) / SAMPLE_RATE
        audio.append(samples)
        end = start + len(samples) / SAMPLE_RATE
        spans.append((start, end))
        audio.append(np.zeros(round(pause * SAMPLE_RATE), dtype=np.float32))
    result = np.concatenate(audio)
    wavfile.write(target, SAMPLE_RATE, (result * 32767).astype(np.int16))
    return spans, len(result) / SAMPLE_RATE


def timestamp(seconds):
    millis = round(seconds * 1000)
    hours, millis = divmod(millis, 3600000)
    minutes, millis = divmod(millis, 60000)
    seconds, millis = divmod(millis, 1000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{millis:03d}"


def subtitles(original, output, lines, spans, language):
    source = original.read_text(encoding="utf-8-sig").strip()
    blocks = re.split(r"\n\s*\n", source)
    preserved = blocks[:84]
    assert preserved[-1].startswith("84\n")
    for index, (line, (start, end)) in enumerate(zip(lines, spans), start=85):
        preserved.append(f"{index}\n{timestamp(CUT + start)} --> {timestamp(CUT + end)}\n{line[language]}")
    output.write_text("\n\n".join(preserved) + "\n", encoding="utf-8")


def wrap_caption(text):
    words = text.split()
    if len(text) < 36:
        return text
    split = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))))
    return " ".join(words[:split]) + "\n" + " ".join(words[split:])


def backdrop():
    canvas = Image.new("RGB", SIZE)
    pixels = np.zeros((SIZE[1], SIZE[0], 3), dtype=np.uint8)
    yy, xx = np.ogrid[:SIZE[1], :SIZE[0]]
    glow = np.clip(1 - np.hypot((xx - 1390) / 1520, (yy - 390) / 1020), 0, 1)
    for k, (dark, lit) in enumerate(zip((13, 21, 28), (24, 55, 57))):
        pixels[:, :, k] = dark + (lit - dark) * glow
    canvas.paste(Image.fromarray(pixels))
    return canvas


def ease(x):
    return 1 - (1 - min(1, max(0, x))) ** 3


def frame(base, style, elapsed, spans, lines):
    selected = sum(start <= elapsed for start, _ in spans) - 1
    scene = max(0, selected)
    canvas = base.copy()
    draw = ImageDraw.Draw(canvas)
    ice, paper, muted, green = "#ADDFD0", "#FFF7E5", "#A9BEBA", "#79EAC7"

    draw.text((112, 77), "요즘왜떠  /  올다약", fill=ice, font=style["brand"])
    draw.text((1808, 77), "AI 내레이션", fill=muted, font=style["brand"], anchor="ra")

    # Echo the opening's illustrated journey and let the route move only as the thought changes.
    map_layer = Image.new("RGB", SIZE, "#EEE4CF")
    map_draw = ImageDraw.Draw(map_layer)
    map_draw.polygon([(1155, 206), (1245, 206), (1510, 832), (1420, 832)], fill="#DED3BC")
    map_draw.line([(1400, 206), (1653, 832)], width=45, fill="#F7EFDF")
    map_draw.line([(1060, 593), (1795, 375)], width=40, fill="#F7EFDF")
    mask = Image.new("L", SIZE)
    ImageDraw.Draw(mask).rounded_rectangle((1060, 206, 1795, 832), radius=54, fill=255)
    canvas.paste(map_layer, mask=mask)
    route = [(1145, 645), (1281, 645), (1281, 530), (1490, 530), (1490, 414), (1655, 414)]
    draw.line(route, fill="#BDAF95", width=9, joint="curve")
    fractions = (.22, .60, .87, 1)
    prior = fractions[scene - 1] if scene else 0
    runup = prior + (fractions[scene] - prior) * ease((elapsed - spans[scene][0]) / 1.15)
    length = sum(abs(x2-x1) + abs(y2-y1) for (x1,y1),(x2,y2) in zip(route, route[1:]))
    remaining = runup * length
    point = route[0]
    for (x1, y1), (x2, y2) in zip(route, route[1:]):
        distance = abs(x2-x1) + abs(y2-y1)
        step = min(distance, remaining)
        point = (x1+(x2-x1)*step/distance, y1+(y2-y1)*step/distance)
        draw.line([(x1,y1),point], fill="#285B50", width=12, joint="curve")
        remaining -= step
        if remaining <= 0:
            break
    draw.ellipse((1127, 627, 1163, 663), fill="#E68E70", outline="#FFF7E5", width=4)
    draw.ellipse((point[0]-12, point[1]-12, point[0]+12, point[1]+12), fill="#285B50")

    active = scene == 3
    draw.ellipse((1588, 347, 1722, 481), fill=("#CEF9DA" if active else "#D8E3C7"), outline="#F9F2E3", width=6)
    draw.rounded_rectangle((1645, 378, 1665, 450), 4, fill="#285B50")
    draw.rounded_rectangle((1619, 404, 1691, 424), 4, fill="#285B50")

    titles = [("크림 하나 사러", "길을 건넌 이유"), ("이거, 제 피부에", "맞을까요?"), ("휴대폰에", "저장한 후기"), ("“여기선", "물어봐도 돼요.”")]
    first, second = titles[scene]
    draw.text((112, 382), first, fill=paper, font=style["title"])
    draw.text((112, 503), second, fill=green if active else paper, font=style["title"])
    if active:
        draw.rounded_rectangle((112, 682, 466, 689), 3, fill=green)

    start, end = spans[scene]
    if start <= elapsed <= end:
        draw.multiline_text((960, 968), wrap_caption(lines[scene]["ko"]), font=style["caption"],
                            fill="white", anchor="ms", align="center", spacing=10,
                            stroke_width=3, stroke_fill="#0D151C")
    return canvas


def render_ending(path, ending, duration, spans, lines):
    base = backdrop()
    style = {"brand": font(30, "Bold"), "title": font(100, "Bold"), "caption": font(39, "Bold")}
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo",
               "-pix_fmt", "rgb24", "-video_size", "1920x1080", "-r", str(FPS), "-i", "pipe:0",
               "-i", str(ending), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast",
               "-crf", "18", "-c:a", "pcm_s16le", "-ac", "2", "-shortest", str(path)]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as process:
        for i in range(round(duration * FPS)):
            process.stdin.write(frame(base, style, i / FPS, spans, lines).tobytes())
        process.stdin.close()
        if process.wait():
            raise RuntimeError("Could not encode the replacement ending.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original_video", type=Path)
    parser.add_argument("original_assets", type=Path)
    parser.add_argument("voice_takes", type=Path)
    parser.add_argument("--root", type=Path, default=EPISODE)
    args = parser.parse_args()
    root = args.root.resolve()
    lines = json.loads((EPISODE / "언어/ko-KR/대본/ending.json").read_text(encoding="utf-8"))
    for target in (NARRATION, FINAL):
        (root / target).parent.mkdir(parents=True, exist_ok=True)
    spans, duration = assemble_voice(args.voice_takes, root / NARRATION)
    for language, locale in (("ko", "ko-KR"), ("en", "en"), ("ja", "ja")):
        filename = f"L1-{language}.srt"
        output = root / f"언어/{locale}/자막" / filename
        output.parent.mkdir(parents=True, exist_ok=True)
        subtitles(args.original_assets / filename, output, lines, spans, language)

    with tempfile.TemporaryDirectory() as temporary:
        ending = Path(temporary) / "ending.mkv"
        render_ending(ending, root / NARRATION, duration, spans, lines)
        cut = f"{CUT:.6f}"
        filters = (f"[0:v]trim=end={cut},setpts=PTS-STARTPTS[v0];"
                   f"[0:a]atrim=end={cut},afade=t=out:st={CUT-.045:.6f}:d=0.045,asetpts=PTS-STARTPTS[a0];"
                   "[v0][a0][1:v][1:a]concat=n=2:v=1:a=1[v][a]")
        run("ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-i", str(args.original_video), "-i", str(ending), "-filter_complex", filters,
            "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "fast", "-crf", "22",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "88k", "-movflags", "+faststart",
            str(root / FINAL))
    print(f"Final timeline: {CUT + duration:.2f}s. Replacement begins at {CUT:.2f}s.")


if __name__ == "__main__":
    main()
