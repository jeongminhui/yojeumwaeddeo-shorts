"""편집본의 실제 길이, 형식, 반응 지점을 기록한다. 화면에 보이는 연기는 사람이 검수한다."""
import hashlib
import json
from pathlib import Path
import subprocess

from . import bind, duration_label, freeform, require, seconds, validate


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def inspect_media(plan, media, *, profile=None):
    validate(plan, profile=profile)
    media = Path(media)
    info = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-of", "json", str(media.resolve())
    ]))
    video, = [s for s in info["streams"] if s["codec_type"] == "video" and not s["disposition"]["attached_pic"]]
    audio, = [s for s in info["streams"] if s["codec_type"] == "audio"]
    width, height = video["width"], video["height"]
    if any(s.get("rotation", 0) % 180 for s in video.get("side_data_list", [])):
        width, height = height, width
    short = plan["format"] == "shorts"
    require((height >= width) == short, "화면 방향과 형식 불일치")
    for stream in (video, audio):
        duration = seconds(float(stream.get("duration", "nan")), "스트림")
        require(abs(duration - plan["seconds"]) <= .1 and abs(float(stream.get("start_time", 0))) <= .1,
                "완성본의 화면·음성과 연출표 시간이 다릅니다. 최종 편집 시각으로 갱신하세요.")
    actual = float(video["duration"])
    require(plan["cues"][-1]["at"] < actual, "마지막 행동이 잘렸습니다.")
    fingerprint = digest(media)
    take_path = media.with_name("take.json")
    checked = False
    svg = profile is not None and profile.get("id", "").startswith("editorial-svg@")
    if svg:
        require(not take_path.exists(), "SVG 완성본은 캐릭터 렌더의 take.json과 같은 폴더에 둘 수 없습니다.")
    elif short and (plan["style"] == "손그림" or take_path.exists()):
        take = json.loads(take_path.read_text(encoding="utf8"))
        require(take["video"] == fingerprint and take["sample"] is False and take.get("story") == plan,
                "손그림 완성본과 렌더 당시 연출표를 대조하세요.")
        optional = profile is not None and profile.get("id") == "character-ink@3"
        if optional or freeform(profile):
            proof = take.get("still_review") or {}
            require(proof.get("style") == profile["id"] and len(proof.get("frames", ())) == 4,
                    "캐릭터 손그림 원화 검수 기록 불일치")
        require((take.get("version") == "026-v4") == freeform(profile), "편별 작화 버전 불일치")
        bind(plan, len(take["strokes"]), take["beats"], take["reactions"],
             optional_reactions=optional, profile=profile)
        checked = True
    return dict(schema="story-v1", video=fingerprint, plan=plan, seconds=actual,
                timing=duration_label(plan, actual, profile),
                cast_track_checked=checked, **({"style_profile": profile["id"]} if profile else {}))


def moments(plan):
    """영상 재생과 공개 후 유지율 그래프에서 다시 볼 장면."""
    for cue in plan["cues"]:
        if "reply" in cue or "tone" in cue:
            yield cue.get("react", cue["at"]), cue["who"], cue.get("change", cue["action"])
