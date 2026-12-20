"""Bind approval of four versioned phone-size stills to the locked inputs."""
import hashlib
import json
from pathlib import Path

ROLES = ("hook", "evidence", "reaction", "ending")
MODES = ("A", "B")
SLOTS = ("01", "02", "03", "04")


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify(path, story, voice_pcm, *, style=None):
    from PIL import Image

    path = Path(path)
    review = json.loads(path.read_text(encoding="utf-8"))
    direct = style == "character-ink@4"
    keys = SLOTS if direct else ROLES
    if direct and review.get("style") != style:
        raise ValueError("4A 스타일 불일치")
    if (review.get("approved") is not True or (not direct and review.get("mode") not in MODES)
            or not isinstance(review.get("reviewer"), str) or not review["reviewer"].strip()):
        raise ValueError("4A 검수자와 명시적 승인 필요")
    if review.get("story_sha256") != digest(story):
        raise ValueError("4A 승인 이후 연출표 변경")
    if review.get("voice_pcm_sha256") != hashlib.sha256(voice_pcm).hexdigest():
        raise ValueError("4A 승인 이후 녹음 데이터 변경")
    stills = review.get("stills")
    if not isinstance(stills, dict) or set(stills) != set(keys):
        raise ValueError("4A 대표 원화 4장 필요")
    hashes = set()
    for role in keys:
        item = stills[role]
        if direct and (not isinstance(item.get("layers"), str) or not item["layers"].strip()):
            raise ValueError(f"4A 레이어 기록 누락: {role}")
        name = item.get("file", "")
        if not name.endswith(".png") or Path(name).name != name:
            raise ValueError(f"4A 파일명 확인: {role}")
        still = path.parent / name
        sha = digest(still)
        identity = name if direct else sha
        if sha != item.get("sha256") or identity in hashes:
            raise ValueError(f"4A 스틸 중복 또는 변경: {role}")
        with Image.open(still) as img:
            if img.format != "PNG" or img.size != (1080, 1920):
                raise ValueError(f"4A 1080×1920 PNG 필요: {role}")
            img.verify()
        hashes.add(identity)
    result = {"manifest_sha256": digest(path)}
    if not direct:
        result["mode"] = review["mode"]
    return result
