"""Frame-accurate delivery. Decode and measure each complete master, including audio peaks."""

from timeline import *
from scipy.io import wavfile
import numpy as np
import hashlib

DEST = ROOT / "release"
DEST.mkdir(exist_ok=True)
names = {
    "winter": "AI사주_롱폼_v2",
    "gym": "헬스장_롱폼_v2",
    "23": "023_바나나라떼_v2",
    "24": "024_동묘패딩_v2",
    "25": "025_치즈플래터_v2",
    "29": "029_헬스장24회_v2",
    "30": "030_위험회원_v2",
    "31": "031_복귀보너스_v2",
    "32": "032_성인태권도_v3",
}


def ff(*args):
    return subprocess.run(
        [FF, "-nostdin", "-hide_banner", "-nostats", "-y", *map(str, args)],
        check=True,
        capture_output=True,
    ).stderr.decode("utf8", "replace")


def measure(f, video=False):
    args = ["-i", f]
    if video:
        args += ["-vf", "blackdetect=d=0.09:pix_th=.05,freezedetect=n=-54dB:d=2.5"]
    report = ff(
        *args,
        "-af",
        "loudnorm=I=-14.5:TP=-1.85:LRA=8:print_format=json",
        "-f",
        "null",
        "-",
    )
    if "black_start" in report or "Error while decoding" in report:
        raise ValueError(report[-1800:])
    return json.loads(report[report.rindex("{") : report.rindex("}") + 1]), [
        s.split("freeze_start: ")[1].strip()
        for s in report.splitlines()
        if "freeze_start: " in s
    ]


def merge_gym():
    seconds = 0
    caps = []
    clips = []
    waves = []
    for n in range(1, 7):
        _, _, _, _, frames, _, cue, _ = load(n)
        stem = OUT / f"{n}.mix.wav"
        rate, v = wavfile.read(stem)
        assert rate == 48000 and len(v) == frames * 3200
        clips.append(f"file '{n}.silent.mp4'\nduration {frames / 15:.8f}\n")
        caps.extend([[a + seconds, b + seconds, s] for a, b, s in cue])
        seconds += frames / 15
        waves.append(v)
    (OUT / "sequence.txt").write_text("".join(clips), "utf8")
    ff(
        "-loglevel",
        "error",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        OUT / "sequence.txt",
        "-c",
        "copy",
        OUT / "gym.silent.mp4",
    )
    wavfile.write(OUT / "gym.mix.wav", 48000, np.concatenate(waves))
    write_srt("gym", caps)


def finish(n):
    if n == "gym":
        merge_gym()
    raw = OUT / (n + ".mix.wav")
    stat, _ = measure(raw)
    af = "loudnorm=I=-14.5:TP=-1.85:LRA=8:linear=true:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}".format(
        **stat
    )
    if n == "winter":
        duration = data(SRC / "fortune" / "timing.json")["frames"] / 12
        af += f",afade=t=out:st={duration - 0.16}:d=0.15,atrim=end={duration}"
        af += ",aresample=192000,alimiter=limit=0.56:attack=5:release=85:level=false:latency=true,aresample=48000"
    dest = DEST / (names[n] + ".mp4")
    ff(
        "-i",
        OUT / (n + ".silent.mp4"),
        "-i",
        raw,
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-af",
        af,
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-ar",
        "48000",
        "-movflags",
        "+faststart",
        dest,
    )
    st, freezes = measure(dest, True)
    lufs, peak = float(st["input_i"]), float(st["input_tp"])
    if abs(lufs + 14.5) > 0.8 or peak > -1.1:
        raise ValueError((n, st))
    # The count follows from the source drawings; validate the encoded time base too.
    from fractions import Fraction

    meta = json.loads(
        subprocess.check_output(
            [
                FF.replace("ffmpeg", "ffprobe"),
                "-v",
                "error",
                "-show_entries",
                "stream=codec_type,duration,width,height,nb_frames,avg_frame_rate",
                "-of",
                "json",
                str(dest),
            ]
        )
    )["streams"]
    vid, aud = meta
    size = [vid["width"], vid["height"]]
    fps = int(Fraction(vid["avg_frame_rate"]))
    assert size == ([1080, 1920] if n.isdigit() else [1920, 1080])
    assert (
        aud["codec_type"] == "audio"
        and abs(float(aud["duration"]) - float(vid["duration"])) < 0.045
    )
    subs = (OUT / (n + ".srt")).read_text("utf8")
    rows = [
        (srt_clock(a), srt_clock(b))
        for a, b in re.findall(r"(\d\d:\d\d:\d\d,\d+) --> (\d\d:\d\d:\d\d,\d+)", subs)
    ]
    assert len(rows) > 5 and rows[-1][1] <= float(vid["duration"]) + 0.002
    assert all(
        a < b and (i == 0 or a >= rows[i - 1][1] - 0.001)
        for i, (a, b) in enumerate(rows)
    )
    dest.with_suffix(".srt").write_text(subs, "utf8")
    rec = dict(
        file=dest.name,
        duration=float(vid["duration"]),
        size=size,
        frames=int(vid["nb_frames"]),
        fps=fps,
        LUFS=lufs,
        dBTP=peak,
        black=False,
        review_holds=freezes,
        subtitles=len(rows),
        sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),
    )
    (OUT / (n + ".check.json")).write_text(
        json.dumps(rec, ensure_ascii=False, indent=2), "utf8"
    )
    print(n, lufs, peak, freezes, flush=True)


if __name__ == "__main__":
    for n in sys.argv[1:]:
        finish(n)
