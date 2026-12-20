"""038 · 저장소 루트에서 render_4b.py work/038_v2_final (새 폴더)."""

import subprocess
import sys
from pathlib import Path

from timeline import (
    BEATS,
    CAPTIONS,
    CONTACTS,
    FILM,
    FONTS,
    HERE,
    N,
    PLAN,
    REVIEW,
    ROOT,
    STORY,
    caption,
    ink,
)
from audio_038 import SETTINGS, VOICE_FADER_DB, foley, prepare_score, sound, voice_pcm
from layers_4a import animate, parts, write
from motion_4b import Motion
from verify_4a import read, verify
from tools.handdrawn_v3 import gate

# 공통 build.py는 단독 실행용 import도 쓴다. 같은 잠금·덕킹 설정을 공유한다.
sys.path.insert(0, str(ROOT / "tools/handdrawn_v3"))
sys.modules.setdefault("sound", sound)
from tools.handdrawn_v3 import build

MASTER_DB = 4.6


class LayeredInk:
    """build의 프레임 인터페이스. 038은 자막과 종이결까지 합성한 RGB를 넘긴다."""

    def __init__(self):
        self.rows = read(HERE / "scenes_4a.json")["cuts"]

    def __getattr__(self, name):
        return getattr(ink, name)

    def frame(self, i, scene, line):
        assert line == caption(i)
        ink.strokes = 0
        pic = scene(i)
        assert parts == self.rows[Motion(i).j]["layers"] and ink.strokes > 0, i
        return pic


def finish(dest):
    # 원화 두 장씩 복제된 비디오는 그대로 복사한다. AAC는 원 믹스에서 한 번만 인코딩한다.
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
    original = dest / "build_take.json"
    (dest / "take.json").rename(original)
    take = read(original)
    take.update(
        video=gate.digest(dest / FILM),
        layers=gate.digest(HERE / "scenes_4a.json"),
        master_gain_db=MASTER_DB,
        mix_settings=SETTINGS,
        cover_glyphs=ink.fonts.report(),
    )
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


def render(dest):
    if not verify():
        raise ValueError("4A 승인 필요")
    voice = voice_pcm()
    original = build.ink
    try:
        build.ink = LayeredInk()
        build.render(
            dest,
            FONTS,
            N,
            animate,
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
            voice_fader_db=VOICE_FADER_DB,
        )
    finally:
        build.ink = original
    finish(dest)


if __name__ == "__main__":
    render(Path(sys.argv[1]).resolve())
