"""새 편에 쓸 원고를 015의 렌더러가 읽는 타임라인과 오버레이로 변환한다."""
import argparse
import json
import math
from pathlib import Path
import shutil

FPS = 30


def line(value, name, max_lines=1):
    if not isinstance(value, str) or not value.strip() or len(value.strip().splitlines()) > max_lines:
        raise ValueError(f"{name}은 비어 있지 않은 {max_lines}줄 이내의 문구로 입력하세요.")
    return value.strip()


def number(value, name):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError(f"{name}은 0 이상의 유한한 숫자로 입력하세요.")
    return value


def filename(value):
    value = line(value, "파일명")
    if value in (".", "..") or any(c in value for c in "/\\:"):
        raise ValueError("경로를 제외한 파일명만 입력하세요.")
    return value


def build(spec):
    if not isinstance(spec, dict) or spec.get("series") not in ("국내", "해외"):
        raise ValueError("series에는 국내 또는 해외를 지정하세요.")
    cuts = spec.get("cuts")
    if not isinstance(cuts, list) or not cuts:
        raise ValueError("cuts에 영상 컷을 하나 이상 입력하세요.")
    header = dict(chip=spec["series"], kicker=line(spec.get("kicker"), "첫 줄"),
                  titleHTML=line(spec.get("title"), "둘째 줄"))
    media, captions = [], []
    frame = 0
    for i, cut in enumerate(cuts, 1):
        if not isinstance(cut, dict) or ("clip" in cut) == ("fact" in cut):
            raise ValueError(f"{i}컷에 clip 또는 fact 중 하나만 넣으세요.")
        frames = round(FPS * number(cut.get("seconds"), f"{i}컷 길이"))
        if frames < 1:
            raise ValueError(f"{i}컷이 한 프레임보다 짧습니다.")
        timing = dict(start=frame / FPS, end=(frame + frames) / FPS)
        if "clip" in cut:
            seg = dict(timing, type="clip", src=filename(cut["clip"]))
            seg["in"] = number(cut.get("in", 0), "클립 시작")
            if "label" in cut:
                seg["label"] = line(cut["label"], "자료 표시")
        else:
            seg = dict(timing, type="graphic", id=f"fact{i}",
                       fact=line(cut["fact"], "근거", 2), source=line(cut.get("source"), "출처"))
        media.append(seg)
        captions.append(dict(timing, text=line(cut.get("caption"), f"{i}컷 자막", 2)))
        frame += frames

    timeline = dict(fps=FPS, duration=frame / FPS, header=header, media=media,
                    captions=captions, sfx=[])
    if "voice" in spec:
        timeline["voice"] = dict(file=filename(spec["voice"]))
    if "music" in spec:
        timeline["music"] = dict(file=filename(spec["music"]), offset=0, gainDb=-18,
                                 duck="voice" in spec)
    return timeline


def create(source, work):
    data = build(json.loads(source.read_text(encoding="utf-8-sig")))
    work.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(Path(__file__).with_name("overlay.html"), work / "overlay.html")
    (work / "timeline.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("work", type=Path, help="새로 만들 렌더소스 폴더")
    options = parser.parse_args()
    try:
        create(options.source, options.work)
    except (OSError, ValueError, OverflowError) as error:
        parser.error(str(error))
