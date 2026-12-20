"""038 본편 재검사. 승인 원화, 원음, 각 트랙, 디코딩한 본편을 대조한다."""

import re
import sys
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageOps
from scipy.io import wavfile

from timeline import (
    BEATS,
    CAPTIONS,
    CONTACTS,
    CUTS,
    FILM,
    FPS,
    HERE,
    KEYS,
    N,
    PLAN,
    ROOT,
    STORY,
    WAV,
    story_v1,
)
from audio_038 import SETTINGS, VOICE_FADER_DB, sound, voice_pcm
from layers_4a import write
from verify_4a import read, same, verify
from tools.handdrawn_v3 import gate, motion_audit_v1
from tools.story_v1.review import inspect_media

sys.path.insert(0, str(ROOT / "tools/handdrawn_v3"))


def pace():
    log = subprocess.run(
        [
            "ffmpeg",
            "-nostats",
            "-hide_banner",
            "-i",
            WAV,
            "-af",
            "silencedetect=n=-42dB:d=0.25",
            "-f",
            "null",
            "-",
        ],
        text=True,
        capture_output=True,
        check=True,
    ).stderr
    pauses = [float(s) for s in re.findall(r"silence_duration: ([.0-9]+)", log)]
    chars = sum(len("".join(cue["say"].split())) for cue in PLAN["cues"])
    length = PLAN["voice"]["seconds"]
    return dict(
        chars=chars,
        full_cps=round(chars / length, 3),
        speech_cps=round(chars / (length - sum(pauses)), 3),
        silence_rule="ffmpeg -42 dBFS, 0.25초 이상",
        pauses=pauses,
    )


def contact_sheet(video, dest):
    # 13개 대표 원화 뒤에 첫 화면과 두 무언 반응을 따로 싣는다.
    poses = [(f"CUT {j:02}", c.key) for j, c in enumerate(CUTS, 1)]
    poses.append(("OPEN", 0))
    poses.extend(("CAST", i) for i, *_ in story_v1.track(PLAN))
    indices = sorted(i for _, i in poses)
    pick = "+".join(f"eq(n\\,{2 * i})" for i in indices)
    frames = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            video,
            "-an",
            "-vf",
            f"select={pick},scale=270:480:flags=lanczos",
            "-fps_mode",
            "passthrough",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    stride = 270 * 480 * 3
    assert len(frames) == stride * len(indices)
    sheet = Image.new("RGB", (1140, 2076), "#201d1b")
    pen = ImageDraw.Draw(sheet)
    for j, (label, i) in enumerate(poses):
        offset = indices.index(i) * stride
        x, y = 9 + j % 4 * 284, 10 + j // 4 * 516
        sheet.paste(Image.frombytes("RGB", (270, 480), frames[offset : offset + stride]), (x, y))
        pen.text(
            (x + 3, y + 487),
            f"{label}    /    #{i:03}    /    {i / FPS:.2f}s",
            fill="#ffdf63" if j >= 13 else "#fffae9",
            font_size=15,
        )
    if dest.exists():
        with Image.open(dest) as old:
            same(sheet, old, dest)
    else:
        sheet.save(dest)


def drawings(dest, rows):
    assert len(list((dest / "art").glob("*.png"))) == N
    for no in KEYS:
        row = rows[no - 1]
        with (
            Image.open(dest / f"art/{row['key']:04}.png") as art,
            Image.open(HERE / "stills_4a" / row["still"]) as approved,
        ):
            same(art, approved, row["key"])
    with Image.open(dest / "cover.png") as cover:
        assert cover.format == "PNG" and cover.mode == "RGB" and cover.getexif()[274] == 1
        for size in ((144, 256), (236, 393), (236, 354)):
            with Image.open(dest / f"cover_{size[0]}x{size[1]}.png") as tile:
                same(tile, ImageOps.fit(cover, size, method=Image.Resampling.LANCZOS), size)


def reaction_windows(dest, take):
    pcm = voice_pcm()
    sr, voice = wavfile.read(dest / "voice.wav")
    _, music = wavfile.read(dest / "music.wav")
    assert sr == 48000 and take["voice_fader_db"] == VOICE_FADER_DB
    # 4A 입력 전체를 일정 레벨로 믹스했는지 모든 샘플을 16비트로 양자화해 대조한다.
    expected = np.int16(pcm * sound.linear(VOICE_FADER_DB) * 32767)
    assert np.array_equal(voice, expected)
    assert not music[(CUTS[9].start - 3) * 3200 : CUTS[9].start * 3200].any()
    windows = []
    for i, who, tone in take["reactions"]:
        section = slice(i * 3200, (i + 3) * 3200)
        rms = np.sqrt(np.mean((voice[section].astype(float) / 32768) ** 2))
        assert rms < 0.004 and not music[section].any()
        windows.append(
            dict(
                frame=i,
                who=who,
                tone=tone,
                voice_rms=round(float(rms), 6),
                approved_pcm_rms=round(float(np.sqrt(np.mean(pcm[section] ** 2))), 6),
            )
        )
    return windows


def check(dest):
    approved = verify()
    meta = read(dest / "게시정보.json")
    assert meta == dict(
        style="handdrawn",
        file=FILM,
        title=PLAN["title"],
        cover="cover.png",
        review="review_4b.json",
        privacy="private",
        upload_approved=False,
    )
    video = dest / FILM
    take = read(dest / "take.json")
    assert approved and approved == take["still_review"]
    assert take["layers"] == gate.digest(HERE / "scenes_4a.json") and take["mix_settings"] == SETTINGS
    assert len(take["strokes"]) == N and take["story"] == PLAN
    for key, ref in (
        ("beats", BEATS),
        ("contacts", CONTACTS),
        ("captions", CAPTIONS),
        ("reactions", story_v1.track(PLAN)),
    ):
        assert list(map(tuple, take[key])) == ref, key
    rows = read(HERE / "scenes_4a.json")["cuts"]
    drawings(dest, rows)
    windows = reaction_windows(dest, take)
    result = inspect_media(PLAN, video)
    files = gate.check(meta, dest)
    lufs, peak = gate.sound_check(video, take, N)
    assert -14.5 <= lufs <= -13.5 and peak <= -1.5, (lufs, peak)
    streams = {s["codec_type"]: s for s in gate.probe(video)}
    v, a = streams["video"], streams["audio"]
    assert int(v["nb_frames"]) == 2 * N and a["codec_name"] == "aac"
    contact_sheet(video, dest / "contact_4b.png")
    report = dict(
        file=FILM,
        bytes=video.stat().st_size,
        **files,
        video_stream={
            key: v[key]
            for key in ("codec_name", "width", "height", "avg_frame_rate", "nb_frames", "duration")
        },
        audio_stream={key: a[key] for key in ("codec_name", "sample_rate", "channels", "duration")},
        lufs=lufs,
        true_peak_dbtp=peak,
        master_gain_db=take["master_gain_db"],
        voice_fader_db=take["voice_fader_db"],
        input_seconds=PLAN["voice"]["seconds"],
        input_speed=PLAN["voice"]["speed"],
        source_sha256=gate.digest(WAV),
        story_sha256=gate.digest(STORY),
        approval_4a=approved,
        layers=sum(len(row["layers"]) for row in rows),
        layer_type="코드 레이어 · 컷별 대표 포즈 기준 합계",
        cuts=len(rows),
        beats=len(BEATS),
        captions=len(CAPTIONS),
        contacts=len(CONTACTS),
        reactions=take["reactions"],
        reaction_windows=windows,
        pace=pace(),
        mix=take["mix_settings"],
        cast_track_checked=result["cast_track_checked"],
        technical_gate="gate.check passed",
        upload_approved=False,
        motion=motion_audit_v1.audit(video),
    )
    path = dest / "technical_4b.json"
    if path.exists():
        assert report == read(path)
    else:
        write(path, report)
    print("검사 통과", gate.digest(path))


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve())
