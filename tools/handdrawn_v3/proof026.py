"""캐릭터 손그림 쇼츠 @3. 같은 scene에서 4A와 4B를 뽑고 원화 번호로 대조한다."""

import hashlib
import json
import os
from pathlib import Path

from PIL import Image, ImageDraw

import ink
from still_review import MODES, ROLES, digest


def active(story):
    """편별 설정과 작화 모듈이 읽은 설정이 일치할 때만 새 검수 방법을 쓴다."""
    default = Path(story).resolve().with_name("style-lock.json")
    env = os.getenv("YOJEUM_STYLE_LOCK")
    if not env and not default.exists():
        return False
    from tools.style_profile import check

    lock = Path(env).resolve() if env else default
    profile = check(lock, format="shorts", story_style="손그림")
    if profile["id"] != "character-ink@3":
        return False
    if not env or lock.parent != default.parent or getattr(ink, "art", None) != profile["production"]["art"]:
        raise ValueError("같은 편의 YOJEUM_STYLE_LOCK을 지정하고 새 프로세스로 시작하세요.")
    return True


def frame(i, scene, captions):
    line = next((s for a, b, s in captions if a <= i < b), "")
    return ink.frame(i, scene, line)


def prepare(dest, fonts, scene, captions, voice, story, rows, *, mode="A"):
    """rows[role] = (원화 번호 4개, 대표 원화 번호, 움직일 레이어와 행동)."""
    if not active(story):
        raise ValueError("character-ink@3 쇼츠 전용입니다.")
    if mode not in MODES or set(rows) != set(ROLES):
        raise ValueError("4A 모드와 훅·증거·반전·여운을 확인하세요.")
    n, remainder = divmod(len(voice), 3200)
    if remainder or voice.ndim != 1:
        raise ValueError("48 kHz 모노 음성과 원화 수를 맞추세요.")
    for role in ROLES:
        indices, key, note = rows[role]
        if (len(indices) != 4 or any(type(i) is not int or not 0 <= i < n for i in indices)
                or sorted(set(indices)) != list(indices) or type(key) is not int
                or key not in indices or not note.strip()):
            raise ValueError(f"{role} 원화 번호·대표 그림·레이어 확인")
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=False)
    ink.load_fonts(Path(fonts))
    board = Image.new("RGB", (4 * 206, 4 * 390), ink.INK)
    pen = ImageDraw.Draw(board)
    record = dict(mode=mode, approved=False, reviewer="", story_sha256=digest(story),
                  voice_pcm_sha256=hashlib.sha256(voice.tobytes()).hexdigest(), stills={})
    for y, role in enumerate(ROLES):
        indices, key, note = rows[role]
        for x, i in enumerate(indices):
            pic = frame(i, scene, captions)
            if i == key:
                path = dest / f"{y+1:02}_{role}.png"
                pic.save(path)
                record["stills"][role] = dict(file=path.name, sha256=digest(path), frame=i,
                                              poses=list(indices), layers=note)
            pos = (x * 206 + 2, y * 390)
            board.paste(pic.resize((202, 359), Image.Resampling.LANCZOS), pos)
            pen.text((pos[0]+6, pos[1]+366), f"{role}   #{i}   {i/15:.2f}s" + ("   *" if i == key else ""),
                     fill=ink.Y if i == key else ink.W, font_size=13)
    board.save(dest / "poses.png")
    manifest = dest / "review.json"
    manifest.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    return manifest


def approved_frames(manifest, frames):
    """Call after still_review.verify. Compare pixels, independent of PNG compression."""
    manifest = Path(manifest)
    stills = json.loads(manifest.read_text(encoding="utf8"))["stills"]
    expected = {}
    for role in ROLES:
        entry = stills[role]
        i = entry.get("frame")
        if type(i) is not int or not 0 <= i < frames or i in expected:
            raise ValueError(f"4A 대표 그림 번호 오류 / {role}")
        with Image.open(manifest.parent / entry["file"]) as pic:
            expected[i] = hashlib.sha256(pic.convert("RGB").tobytes()).hexdigest()
    return expected


def check_frame(expected, i, pic):
    if i in expected and hashlib.sha256(pic.tobytes()).hexdigest() != expected[i]:
        raise ValueError(f"{i}번 원화가 4A 승인본과 다릅니다. 장면·글꼴·자막·타이밍을 확인하세요.")
