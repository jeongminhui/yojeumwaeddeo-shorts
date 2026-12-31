"""저장된 4B 완성본의 기술 검사. 게시 심사 및 업로드는 실행하지 않는다."""

from pathlib import Path
import sys
import subprocess

from PIL import Image, ImageOps
from render_4b import HERE, STORY, REVIEW, N, ROWS, pose, START, gate, read, write
from story_v1.review import inspect_media
from verify_4a import verify
from motion_audit_v1 import audit


def check(dest):
    verify(HERE)
    meta = read(dest / "meta.json")
    video = dest / meta["file"]
    take = read(dest / "take.json")
    plan = read(STORY)
    if read(REVIEW)["approved"] is not True or take["still_review"]["manifest_sha256"] != gate.digest(REVIEW):
        raise ValueError("렌더 당시 4A 승인 기록과 불일치")
    if take["layers"] != gate.digest(HERE / "scenes_4a.json"):
        raise ValueError("장면표 불일치")
    used = set()
    for n, row in enumerate(ROWS, 1):
        for item in row["layers"]:
            for i in range(START[n - 1], START[n]):
                p = pose(n, i, item["id"])
                if p is not None and p.get("s", 1) > 0:
                    used.add(item["file"])
                    break
    if used != {p.name for p in (HERE / "layers").glob("*.png")}:
        raise ValueError("미사용 레이어 확인")
    playback = inspect_media(plan, video)
    files = gate.check(meta, dest)
    # gate.check의 동일한 검사기로 수치를 JSON에도 기록한다.
    lufs, peak = gate.sound_check(video, take, N)
    if abs(lufs + 14) > 0.1:
        raise ValueError(f"목표 음량 확인 {lufs}")
    streams = gate.probe(video)
    (v,) = [s for s in streams if s["codec_type"] == "video"]
    (a,) = [s for s in streams if s["codec_type"] == "audio"]
    with Image.open(dest / meta["cover"]) as img:
        for size in [(144, 256), (236, 393), (236, 354)]:
            ImageOps.fit(img.convert("RGB"), size, method=Image.Resampling.LANCZOS).save(
                dest / f"cover_{size[0]}x{size[1]}.png"
            )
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
        input_seconds=plan["seconds"],
        input_speed=1.0,
        source_sha256=read(HERE / "scenes_4a.json")["voice_sha256"],
        approval_4a=take["still_review"],
        layers=len(used),
        cuts=len(ROWS),
        beats=len(take["beats"]),
        captions=len(take["captions"]),
        contacts=len(take["contacts"]),
        reactions=take["reactions"],
        cast_track_checked=playback["cast_track_checked"],
        technical_gate="gate.check passed",
        upload_approved=False,
        motion=audit(video),
    )
    write(dest / "technical_4b.json", report)
    sheet = dest / "contact_4b.png"
    if not sheet.exists():
        subprocess.run(
            [
                sys.executable,
                "-B",
                str(Path(gate.__file__)),
                "--contact-sheet",
                str(video),
                "--out",
                str(sheet),
            ],
            check=True,
        )
    print(f"{video.name} · 기술 검사 통과 · 게시 승인과 별개")


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve())
