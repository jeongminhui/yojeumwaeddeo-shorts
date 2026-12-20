"""완성본, 편집 기록, 독립된 소리 트랙과 4A 입력을 함께 검증한다."""

import re
import subprocess
import sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from PIL import Image, ImageDraw
from timeline import (
    HERE,
    CUTS,
    PLAN,
    N,
    WAV,
    BEATS,
    CONTACTS,
    CAPTIONS,
    gate,
    read,
    write,
)
from verify_4a import verify
from story_v1.review import inspect_media
from motion_audit_v1 import audit


def speech():
    log = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-nostats",
            "-i",
            WAV,
            "-af",
            "silencedetect=n=-42dB:d=0.25",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    ).stderr
    pauses = [float(t) for t in re.findall(r"silence_duration: ([.0-9]+)", log)]
    chars = sum(len("".join(r["say"].split())) for r in PLAN["cues"])
    total = PLAN["voice"]["seconds"]
    return dict(
        chars=chars,
        full_cps=round(chars / total, 3),
        speech_cps=round(chars / (total - sum(pauses)), 3),
        silence_rule="ffmpeg -42 dBFS, 0.25초 이상",
        pauses=pauses,
    )


def contact_sheet(video, dst):
    # 균등 간격 대신 각 컷의 대표 동작을 디코딩해 짧은 컷도 한 번씩 담는다.
    expr = "+".join(f"eq(n\\,{row[2]*2})" for row in CUTS)
    data = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            video,
            "-an",
            "-vf",
            f"select={expr},scale=270:480:flags=lanczos",
            "-fps_mode",
            "passthrough",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    size = 270 * 480 * 3
    assert len(data) == len(CUTS) * size
    cols = 4
    rows = (len(CUTS) + cols - 1) // cols
    sheet = Image.new("RGB", (1128, 6 + rows * 516), "#272121")
    pen = ImageDraw.Draw(sheet)
    for j, row in enumerate(CUTS):
        pic = Image.frombytes("RGB", (270, 480), data[size * j : size * (j + 1)])
        x, y = 6 + 282 * (j % cols), 6 + 516 * (j // cols)
        sheet.paste(pic, (x, y))
        pen.text((x + 6, y + 486), f"{j+1:02}     {row[2]/15:.2f}s    /    #{row[2]:03}", fill="#fff4dc")
    if dst.exists():
        with Image.open(dst) as old:
            assert old.tobytes() == sheet.tobytes()
    else:
        sheet.save(dst)


def check(dest):
    approved = verify()
    meta = read(dest / "게시정보.json")
    video = dest / meta["file"]
    take = read(dest / "take.json")
    assert approved == take["still_review"]
    assert take["layers"] == gate.digest(HERE / "scenes_4a.json")
    for field, values in (("beats", BEATS), ("contacts", CONTACTS), ("captions", CAPTIONS)):
        assert list(map(tuple, take[field])) == values
    playback = inspect_media(PLAN, video)
    files = gate.check(meta, dest)
    lufs, peak = gate.sound_check(video, take, N)
    streams = gate.probe(video)
    v, a = ([s for s in streams if s["codec_type"] == kind][0] for kind in ("video", "audio"))
    _, voice = wavfile.read(dest / "voice.wav")
    gaps = []
    for i, name, tone in take["reactions"]:
        rms = np.std(voice[i * 3200 : (i + 3) * 3200].astype(float)) / 32768
        assert rms < 0.004
        gaps.append(dict(frame=i, who=name, tone=tone, voice_rms=round(float(rms), 6)))
    cuts = read(HERE / "scenes_4a.json")["cuts"]
    report = dict(
        file=video.name,
        bytes=video.stat().st_size,
        **files,
        video_stream={
            k: v[k] for k in ("codec_name", "width", "height", "avg_frame_rate", "nb_frames", "duration")
        },
        audio_stream={k: a[k] for k in ("codec_name", "sample_rate", "channels", "duration")},
        lufs=lufs,
        true_peak_dbtp=peak,
        master_gain_db=take["master_gain_db"],
        input_seconds=PLAN["voice"]["seconds"],
        input_speed=1.0,
        source_sha256=gate.digest(WAV),
        story_sha256=gate.digest(HERE / "story_v2.json"),
        approval_4a=approved,
        layers=sum(len(row["layers"]) for row in cuts),
        layer_type="코드 레이어 · 컷별 대표 포즈 기준 합계",
        cuts=len(CUTS),
        beats=len(BEATS),
        captions=len(CAPTIONS),
        contacts=len(CONTACTS),
        reactions=take["reactions"],
        reaction_windows=gaps,
        pace=speech(),
        mix=take["mix_settings"],
        cast_track_checked=playback["cast_track_checked"],
        technical_gate="gate.check passed",
        upload_approved=False,
        motion=audit(video),
    )
    contact_sheet(video, dest / "contact_4b.png")
    path = dest / "technical_4b.json"
    if path.exists():
        assert report == read(path)
    else:
        write(path, report)
    print("검사 통과", gate.digest(path))


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE)
