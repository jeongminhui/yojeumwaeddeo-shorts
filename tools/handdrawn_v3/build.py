"""원화·개별 트랙·렌더 이력을 새 폴더에 보관한다."""

import json
from pathlib import Path
import subprocess
import sys

import ink
import sound
from gate import digest as sha


def render(
    dest, fonts, frames, scene, captions, voice, score, foley, reactions, contacts, *, beats, sample=True, story=None, still_review=None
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
            ink.caption_blocks(line)
        except ValueError as error:
            raise ValueError(f"{a}번 그림부터 나오는 자막 / {error}") from error
        prev = b
    optional_reactions = False
    if story is not None or not sample:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        from story_v1 import bind, read, track
        if story is None:
            raise ValueError("새 완성본에는 story=연출표 경로를 지정하세요.")
        story_path = story
        story = read(story)
        if story["style"] != "손그림":
            raise ValueError("손그림 연출표가 필요합니다.")
        if reactions is None:
            reactions = track(story)
        from proof026 import active
        optional_reactions = active(story_path)
        bind(story, frames, beats, reactions, optional_reactions=optional_reactions)
        for i, name, _ in reactions:
            if i > frames - 3 or (voice[i*3200:(i+3)*3200] ** 2).mean() >= .004**2:
                raise ValueError(f"{i}번 {name}의 반응음과 해설이 겹치거나 잘립니다.")
    approval = None
    expected = {}
    if not sample:
        from still_review import verify
        if still_review is None:
            raise ValueError("본 렌더 전에 4A 스틸 4장 승인 기록을 지정하세요.")
        approval = verify(still_review, story_path, voice.tobytes())
        from proof026 import approved_frames, check_frame
        if optional_reactions:
            expected = approved_frames(still_review, frames)
            approval.update(style="character-ink@3", frames=sorted(expected))
    dest.mkdir(parents=True, exist_ok=False)
    art = dest / "art"
    art.mkdir()
    sound.mix(dest, voice, score, foley, reactions, optional_reactions=optional_reactions)
    counts = []
    for i in range(frames):
        line = next((s for a, b, s in captions if a <= i < b), "")
        try:
            image = ink.frame(i, scene, line)
        except ValueError as error:
            raise ValueError(f"{i}번 그림 / {error}") from error
        if expected:
            check_frame(expected, i, image)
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
    if story is not None:
        report["story"] = story
    if approval is not None:
        report["still_review"] = approval
    (dest / "take.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8")
