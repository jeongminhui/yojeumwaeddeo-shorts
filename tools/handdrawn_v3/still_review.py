"""Bind approval of four versioned phone-size stills to the locked inputs."""
import hashlib
import json
from pathlib import Path

ROLES = ("hook", "evidence", "reaction", "ending")
MODES = ("A", "B")


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify(path, story, voice_pcm, *, theme=None):
    from PIL import Image

    path = Path(path)
    review = json.loads(path.read_text(encoding="utf-8"))
    if (review.get("approved") is not True or review.get("mode") not in MODES
            or not isinstance(review.get("reviewer"), str) or not review["reviewer"].strip()):
        raise ValueError("4A 검수자, 작화 모드, 명시적 승인 필요")
    if review.get("theme") != theme:
        raise ValueError("4A 승인 이후 작화 테마/캐릭터 시트 변경")
    if review.get("story_sha256") != digest(story):
        raise ValueError("4A 승인 이후 연출표 변경")
    if review.get("voice_pcm_sha256") != hashlib.sha256(voice_pcm).hexdigest():
        raise ValueError("4A 승인 이후 녹음 데이터 변경")
    stills = review.get("stills")
    if not isinstance(stills, dict) or set(stills) != set(ROLES):
        raise ValueError("4A 훅·증거·반전·여운 스틸 4장 필요")
    hashes = set()
    for role in ROLES:
        item = stills[role]
        name = item.get("file", "")
        if not name.endswith(".png") or Path(name).name != name:
            raise ValueError(f"4A 파일명 확인: {role}")
        still = path.parent / name
        sha = digest(still)
        if sha != item.get("sha256") or sha in hashes:
            raise ValueError(f"4A 스틸 중복 또는 변경: {role}")
        with Image.open(still) as img:
            if img.format != "PNG" or img.size != (1080, 1920):
                raise ValueError(f"4A 1080×1920 PNG 필요: {role}")
            img.verify()
        hashes.add(sha)
    return {"mode": review["mode"], "manifest_sha256": digest(path)}
