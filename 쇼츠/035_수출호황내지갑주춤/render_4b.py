"""저장소 루트에서 python -B 쇼츠/035_수출호황내지갑주춤/render_4b.py work/035-render-v1
원음은 story_v2.json의 voice.file에 둔다. 새 폴더에만 렌더한다.
"""

from pathlib import Path
import subprocess
import sys
from timeline import (
    HERE,
    FILM,
    FONTS,
    N,
    CAPTIONS,
    CONTACTS,
    STORY,
    BEATS,
    PLAN,
    REVIEW,
    gate,
    read,
    write,
    ink,
)
import build
from layers_4a import scene
from audio_035 import voice_pcm, prepare_score, foley, SETTINGS
from verify_4a import verify

MASTER_DB = 0.9


def render(dest):
    verify()
    voice = voice_pcm()
    build.render(
        dest,
        FONTS,
        N,
        scene,
        CAPTIONS,
        voice,
        prepare_score(voice),
        foley,
        None,
        CONTACTS,
        beats=BEATS,
        sample=False,
        story=STORY,
        still_review=REVIEW,
    )
    # 원화와 믹스는 그대로 두고 AAC에만 두 채널 공통의 게인을 준다.
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-n",
            "-i",
            dest / "film.mp4",
            "-i",
            dest / "mix.wav",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:v",
            "copy",
            "-af",
            f"volume={MASTER_DB}dB",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-movflags",
            "+faststart",
            dest / FILM,
        ],
        check=True,
    )
    from cover_4b import cover

    cover(dest)
    take = read(dest / "take.json")
    take.update(
        video=gate.digest(dest / FILM),
        layers=gate.digest(HERE / "scenes_4a.json"),
        master_gain_db=MASTER_DB,
        mix_settings=SETTINGS,
        cover_glyphs=ink.fonts.report(),
    )
    (dest / "take.json").rename(dest / "build_take.json")
    write(dest / "take.json", take)
    meta = dict(
        style="handdrawn",
        file=FILM,
        title=PLAN["title"],
        cover="cover.png",
        review="review_4b.json",
        privacy="private",
        upload_approved=False,
    )
    write(dest / "게시정보.json", meta)
    gate.check(meta, dest)


if __name__ == "__main__":
    render(Path(sys.argv[1]).resolve())
