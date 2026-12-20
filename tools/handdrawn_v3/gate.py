"""고추참치 v2와 비교할 검수표를 준비하고 최종 파일을 대조한다. 승인 기능은 없다."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess

REFERENCE = "ccacd8a9f8370f6b565c75b9012c558bf49e4b7ed3312f26cefac1e81c4c905b"
RUBRIC = (
    "선과 종이 질감",
    "얼굴과 시선",
    "몸동작과 손·소품 접촉",
    "구도와 재질",
    "캐릭터별 행동과 소리",
    "첫 장면과 반전·마무리",
    "해설 말맛과 쉼",
    "음악·효과음·전환",
    "자막과 화면 연속성",
    "전용 표지와 모바일 잘림",
)


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def probe(path):
    return json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path.resolve())]
        )
    )["streams"]


def needs_review(meta, path):
    # 가로형 및 명시한 실사 쇼츠는 기존 절차를 쓴다. 분류 불명인 세로본은 보류한다.
    style = meta.get("style")
    signals = f"{path} {meta.get('file', '')} {meta.get('title', '')}".casefold()
    if style == "handdrawn" or (path.parent / "take.json").exists():
        return True
    (v,) = [s for s in probe(path) if s["codec_type"] == "video"]
    vertical = v["width"] <= v["height"]
    for side in v.get("side_data_list", []):
        if side.get("rotation", 0) % 180:
            vertical = v["height"] <= v["width"]
    if not vertical:
        return False
    if meta.get("review") or any(
        k in signals for k in ("손그림", "handdrawn", "애니메이션", "animation", "_ink_", "시연")
    ):
        return True
    require(
        style == "live-action", "세로본의 style을 확인하세요. 손그림은 handdrawn, 실사는 live-action"
    )
    return False


def freeform(take):
    """The new take format is bound to four verified drawings from the same episode."""
    if take.get("version") != "026-v4":
        return False
    proof = take.get("still_review") or {}
    story = take.get("story") or {}
    ids = proof.get("frames", [])
    sha = proof.get("manifest_sha256", "")
    require(
        take.get("sample") is False and story.get("format") == "shorts"
        and story.get("style") == "손그림" and proof.get("style") == "character-ink@4"
        and isinstance(sha, str) and len(sha) == 64 and all(c in "0123456789abcdef" for c in sha)
        and len(ids) == 4 and all(type(i) is int and 0 <= i < len(take["strokes"]) for i in ids)
        and ids == sorted(set(ids)), "편별 작화 4A 검수 기록 불일치",
    )
    return True


def optional_cast_reactions(take):
    if freeform(take):
        return True
    proof = take.get("still_review") or {}
    story = take.get("story") or {}
    return (take.get("sample") is False and story.get("format") == "shorts"
            and story.get("style") == "손그림" and proof.get("style") == "character-ink@3"
            and len(proof.get("frames", ())) == 4)


def sound_check(video, take, n):
    import numpy as np
    from scipy.io.wavfile import read as wav
    from sound import CAST, settings

    def rms(x):
        return np.sqrt(np.mean((x.astype(float) / 32768) ** 2))

    direct = freeform(take)
    optional = direct or optional_cast_reactions(take)
    silent = set(take.get("silent_stems", []))
    allowed = {"music", "foley"} if direct else set()
    if direct and not any("say" in c for c in take["story"]["cues"]):
        allowed.add("voice")
    require(silent <= allowed, "생략할 수 없는 음향 트랙")

    def track(kind):
        path = video.parent / (kind + ".wav")
        require(digest(path) == take["stems"][kind], f"{kind} 파일 변경")
        sr, s = wav(path, mmap=True)
        shape = (n * 3200,) if kind == "voice" else (n * 3200, 2)
        empty = kind in silent or (optional and kind == "cast" and not take["reactions"])
        require(
            sr == 48000 and s.dtype == np.int16 and s.shape == shape
            and (not np.any(s) if empty else rms(s) > 0.0005),
            f"{kind}의 길이·음량·형식",
        )
        return s

    voice = track("voice")
    cast = track("cast")
    foley = track("foley")
    music = track("music")
    mix = track("mix")
    last = -1
    for i, name, tone in take["reactions"]:
        require(
            type(i) is int and last < i <= n - 3 and name in CAST and tone in ("의심", "놀람", "만족")
            and (not optional or last < 0 or last + 3 <= i),
            "반응 시점·배역·억양",
        )
        section = slice(i * 3200, (i + 3) * 3200)
        require(
            rms(cast[section]) > 0.004 and rms(voice[section]) < 0.004,
            f"{i}번 반응음 누락 또는 해설이 겹침",
        )
        last = i
    require(optional or len(take["reactions"]) >= 2, "두 차례 이상의 실제 무언 반응 확인 필요")
    last = -1
    for i, action in take["contacts"]:
        require(type(i) is int and last < i < n and action.strip(), "접촉음 순서")
        require(rms(foley[max(i - 1, 0) * 3200 : (i + 2) * 3200]) > 0.001, f"{i}번 {action} 소리 없음")
        last = i
    if not direct:
        require(take["contacts"] and take["contacts"][0][0] < 30, "첫 2초 행동음 없음")

    # 네 트랙을 합친 파형과 리미터를 거친 최종 믹스를 정합한다.
    def similarity(a, b):
        return np.sum(a * b) / max(1e-10, np.sqrt(np.sum(a * a) * np.sum(b * b)))

    src = voice[::8, None].astype(float) + music[::8] + foley[::8] + cast[::8]
    require(similarity(src, mix[::8].astype(float)) > 0.985, "분리 트랙과 믹스 불일치")
    r = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-nostats",
            "-xerror",
            "-i",
            str(video),
            "-map",
            "0:a",
            "-f",
            "s16le",
            "pipe:1",
            "-map",
            "0:a",
            "-af",
            "loudnorm=I=-14.5:TP=-1.1:LRA=7:print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        check=True,
    )
    audio = np.frombuffer(r.stdout, dtype="<i2").reshape(-1, 2)
    require(len(mix) <= len(audio) < len(mix) + 2048, "AAC 길이 불일치")
    for start in range(0, len(mix), 48000):
        end = min(start + 48000, len(mix))
        block = mix[start:end]
        if rms(block) > 0.001:
            require(
                similarity(block.astype(float), audio[start:end].astype(float)) > 0.97,
                f"{start // 48000}초 AAC와 믹스 불일치",
            )
    log = r.stderr.decode("utf8", errors="replace")
    values = json.loads(log[log.rfind("{") : log.rfind("}") + 1])
    volume, peak = float(values["input_i"]), float(values["input_tp"])
    require(
        abs(volume - settings["target_lufs"]) <= 1 and peak <= settings["peak_limit_dbtp"],
        f"음량 또는 피크 재조정 {volume} LUFS, {peak} dBTP",
    )
    return volume, peak


def acting(frames, beats, contacts):
    # 선만 떨리거나 자막만 바뀌는 장면은 준비·동작·결과로 세지 않는다.
    import numpy as np

    n = len(frames)
    last = -1
    angles = set()
    actions = set()
    hits = {i for i, _ in contacts}
    for a, b, c, angle, note in beats:
        require(all(type(i) is int for i in (a, b, c)) and last < a < b < c < n, "행동 구간 순서")
        require(
            angle.strip() and note.strip() and note.strip() not in actions and b in hits,
            f"{b}번 구도·고유 행동·접촉음 확인",
        )
        angles.add(angle.strip())
        actions.add(note.strip())
        before, impact, after = frames[[a, b, c], :121].astype(np.int16)
        for one, two in [(before, impact), (impact, after)]:
            require(abs(one - two).mean() > 3, f"{b}번 준비·동작·결과 차이가 작음")
        last = c
    require(
        len(angles) >= 3 and beats[0][1] < 30 and n - last <= 30, "첫 행동·구도 변화·마지막 연기 확인"
    )


def screen_check(video, cover, n, take):
    import numpy as np
    from PIL import Image

    streams = probe(video)
    (v,) = [s for s in streams if s["codec_type"] == "video"]
    (a,) = [s for s in streams if s["codec_type"] == "audio"]
    require(
        (v["width"], v["height"], v["codec_name"], v["avg_frame_rate"]) == (1080, 1920, "h264", "30/1")
        and (a["sample_rate"], a["channels"], a["codec_name"]) == ("48000", 2, "aac")
        and all(
            abs(float(s["duration"]) - n / 15) < 0.034 and abs(float(s["start_time"])) < 0.034
            for s in (v, a)
        ),
        "인코딩 규격·길이·시작 시점",
    )
    with Image.open(cover) as c:
        require(
            c.size == (1080, 1920) and c.format in ("PNG", "JPEG") and c.getexif().get(274, 1) == 1,
            "표지 규격",
        )
        small = np.asarray(c.convert("RGB").resize((90, 160)), dtype=np.int16)
        require(small.std() > 10, "빈 표지")
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(video),
            "-an",
            "-vf",
            "scale=90:160",
            "-fps_mode",
            "passthrough",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    frames = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 160, 90, 3)
    require(len(frames) == n * 2, "원화 수와 최종 프레임 불일치")
    direct = freeform(take)
    if not direct:
        acting(frames[::2], take["beats"], take["contacts"])
    prev = older = None
    still = 0
    for i, pair in enumerate(frames.reshape(-1, 2, 160, 90, 3)):
        f = pair[0].astype(np.int16)
        require(abs(f - pair[1]).mean() < 1, f"{i}번 원화의 두 프레임 불일치")
        require(abs(f - small).mean() > 6, "영상 캡처 표지 의심")
        f = f[:121]
        require(f.std() > 8, f"{i}번 빈 화면")
        if prev is not None:
            delta = abs(f - prev).mean()
            if not direct:
                still = still + 1 if delta < 0.45 else 0
                require(still < 15, f"{i}번까지 화면 정지")
            if older is not None and delta > 18 and abs(prev - older).mean() > 18:
                require(abs(f - older).mean() >= 3, f"{i - 1}번 한 장 깜빡임")
        older, prev = prev, f


def check(meta, base):
    require(meta.get("style") == "handdrawn", "손그림 전용 검수가 필요합니다")
    video = (base / meta["file"]).resolve()
    cover = (base / meta["cover"]).resolve()
    record = video.parent / "take.json"
    record_hash = digest(record)
    take = read(record)
    require(take["version"] in ("026-v3", "026-v4") and take["sample"] is False,
            "시연본 또는 이전 버전은 업로드 금지")
    direct = freeform(take)
    require(digest(video) == take["video"], "렌더 뒤 영상 변경")
    require(
        not any(k in video.name.casefold() for k in ("sample", "시연", "demo")), "시연본은 업로드 금지"
    )
    n = len(take["strokes"])
    require(
        0 < n <= 2700 and all(type(k) is int and k >= (0 if direct else 1) for k in take["strokes"]),
        "손선 기록 또는 길이 누락",
    )
    prev = 0
    for start, end, line in take["captions"]:
        require(
            prev <= start < end <= n and line.strip() and not line.count("*") % 2, "자막 구간·강조 표시"
        )
        prev = end
    if not direct or any("say" in c for c in take["story"]["cues"]):
        require(prev > 0, "자막 누락")
    cover_hash = digest(cover)
    screen_check(video, cover, n, take)
    vol, peak = sound_check(video, take, n)
    require(
        record_hash == digest(record) and cover_hash == digest(cover) and take["video"] == digest(video),
        "검사 중 자료 변경",
    )
    print(f"{n}장, {n / 15:.2f}초, {vol} LUFS, {peak} dBTP")
    return dict(
        video=take["video"],
        cover=cover_hash,
        take=record_hash,
        reference=REFERENCE,
        title=meta["title"],
        drawings=n,
        **({"style": "character-ink@4"} if direct else {}),
    )


def rubric(files):
    return ("026 원본과 전체 재생 비교",) if files.get("style") == "character-ink@4" else RUBRIC


def template(files):
    return dict(
        files=files,
        reviewer="",
        watched_full=False,
        heard_full=False,
        compared_with_026=False,
        approved=False,
        items={key: dict(grade="", frame=None, note="") for key in rubric(files)},
    )


def review(files, form):
    require(form["files"] == files, "검수 후 파일이나 제목 변경")
    require(
        all(form[k] is True for k in ("watched_full", "heard_full", "compared_with_026", "approved"))
        and isinstance(form["reviewer"], str)
        and form["reviewer"].strip(),
        "전체 시청·청취·원본 대조 또는 검수자 승인 누락",
    )
    seen = set()
    for key in rubric(files):
        item = form["items"][key]
        note = item["note"]
        i = item["frame"]
        require(
            item["grade"] in ("동등", "우수")
            and type(i) is int
            and 0 <= i < files["drawings"]
            and isinstance(note, str)
            and note.strip()
            and note.strip() not in seen,
            f"{key} 보류 또는 장면별 근거 누락",
        )
        seen.add(note.strip())


def approve_check(meta, base):
    files = check(meta, base)
    review(files, read(base / meta["review"]))
    return files["video"]


def prepare(meta, base, reference):
    from PIL import Image, ImageOps
    from compare import sheets

    require(digest(reference) == REFERENCE, "026 v2 원본 MP4 불일치")
    files = check(meta, base)
    path = base / meta["review"]
    require(not path.exists(), "검수표를 덮어쓸 수 없습니다. 새 버전 경로를 쓰세요")
    video = (base / meta["file"]).resolve()
    take = read(video.parent / "take.json")
    rows = take["beats"]
    if freeform(take):
        rows = [(max(0, i-1), i, min(files["drawings"]-1, i+1))
                for i in take["still_review"]["frames"]]
    sheets(path.with_suffix(".poses"), reference, video, rows)
    with Image.open(base / meta["cover"]) as img:
        for size in [(144, 256), (236, 393), (236, 354)]:
            with path.with_suffix(f".{size[0]}x{size[1]}.png").open("xb") as f:
                ImageOps.fit(img.convert("RGB"), size, method=Image.Resampling.LANCZOS).save(f, "PNG")
    with path.open("x", encoding="utf8") as f:
        json.dump(template(files), f, ensure_ascii=False, indent=2)
    print("미승인 검수표와 모바일 축소·중앙 잘림 예시 생성", path)


if __name__ == "__main__" and "--contact-sheet" in __import__("sys").argv[1:]:
    p = argparse.ArgumentParser(description="16장 검수 시트 (승인 기능 없음)")
    p.add_argument("--contact-sheet", type=Path, required=True, metavar="VIDEO")
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    try:
        from contact_sheet import make_sheet
        print(make_sheet(a.contact_sheet, a.out))
    except (ValueError, OSError, KeyError, IndexError, subprocess.SubprocessError) as e:
        p.error(str(e))
elif __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("meta", type=Path)
    p.add_argument("--prepare", type=Path, metavar="고추참치_v2.mp4")
    a = p.parse_args()
    try:
        data = read(a.meta)
        if a.prepare:
            prepare(data, a.meta.resolve().parent, a.prepare)
        else:
            print("검수 일치", approve_check(data, a.meta.resolve().parent))
    except (KeyError, ValueError, OSError, TypeError, subprocess.SubprocessError) as e:
        p.error(f"업로드 보류 · {e}")
