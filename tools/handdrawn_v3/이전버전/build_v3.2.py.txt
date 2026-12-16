"""원화·개별 트랙·렌더 이력을 새 폴더에 보관한다."""

import json
from pathlib import Path
import subprocess
import sys

import ink
import sound
from gate import digest as sha


def render(
    dest, fonts, frames, scene, captions, voice, score, foley, reactions, contacts, *, beats, sample=True
):
    dest = Path(dest)
    ink.load_fonts(Path(fonts))
    if len(voice) != frames * 3200:
        raise ValueError("음성과 그림 길이가 다릅니다")
    prev = 0
    for a, b, line in captions:
        if not prev <= a < b <= frames or not line.strip() or line.count("*") % 2:
            raise ValueError(f"자막 확인 {a} {line}")
        try:
            ink.caption_layout(line)
        except ValueError as error:
            raise ValueError(f"{a}번 그림부터 나오는 자막 / {error}") from error
        prev = b
    dest.mkdir(parents=True, exist_ok=False)
    art = dest / "art"
    art.mkdir()
    sound.mix(dest, voice, score, foley, reactions)
    counts = []
    for i in range(frames):
        line = next((s for a, b, s in captions if a <= i < b), "")
        try:
            image = ink.frame(i, scene, line)
        except ValueError as error:
            raise ValueError(f"{i}번 그림 / {error}") from error
        image.save(art / f"{i:04}.png", compress_level=1)
        counts.append(ink.strokes)
    script = sound.ROOT / "기획/새쇼츠/손그림/render.py"
    video = dest / ("sample.mp4" if sample else "film.mp4")
    subprocess.run(
        [sys.executable, str(script), str(art), str(dest / "mix.wav"), str(video)], check=True
    )
    report = dict(
        version="026-v3",
        sample=sample,
        video=sha(video),
        strokes=counts,
        reactions=reactions,
        contacts=contacts,
        beats=beats,
        captions=captions,
        glyphs=ink.fonts.report(),
        stems={k: sha(dest / (k + ".wav")) for k in ("voice", "music", "cast", "foley", "mix")},
    )
    (dest / "take.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8")
