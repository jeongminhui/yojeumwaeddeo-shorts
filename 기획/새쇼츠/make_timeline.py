"""새 편에 쓸 원고를 015의 렌더러가 읽는 타임라인과 오버레이로 변환한다."""
import argparse
import json
import math
from pathlib import Path
import shutil
import sys

FPS = 30
SERIES = ("국내", "해외")
# 2026-12-14 2축 확정 전 실험 슬롯(생활경제)은 그대로 렌더한다.
LEGACY_SERIES = ("생활경제",)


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


def check_tiktok_duration(seconds):
    if number(seconds, "틱톡 해설형 길이") < 60:
        raise ValueError(f"틱톡 해설형은 60초 이상이어야 합니다. 현재 {seconds:.3f}초")
    if not 65 <= seconds <= 90:
        print(f"편집 참고 · {seconds:.3f}초, 틱톡 해설형 권장 범위는 65~90초입니다.", file=sys.stderr)


def build(spec):
    if not isinstance(spec, dict) or spec.get("series") not in SERIES + LEGACY_SERIES:
        raise ValueError("series에는 국내(국내 소비) 또는 해외(해외 판매·역수출)를 지정하세요. 2축 개편 전 슬롯은 생활경제도 읽습니다.")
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
    if spec.get("format", "shorts") not in ("shorts", "tiktok"):
        raise ValueError("세로 편집 서식의 format은 shorts 또는 tiktok입니다.")
    if spec.get("format") == "tiktok":
        if spec["series"] not in SERIES or "voice" not in timeline:
            raise ValueError("틱톡 해설형에는 국내 또는 해외 배지와 내레이션 파일명(voice)이 필요합니다.")
        # 원고에 적힌 초의 합이 아니라 프레임으로 환산한 실제 편집 길이를 쓴다.
        check_tiktok_duration(timeline["duration"])
        timeline["format"] = "tiktok"
    elif "duration_topic" in spec:
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
        from story_v1 import timing
        print(timing("shorts", line(spec["duration_topic"], "소재 유형"), timeline["duration"]), file=sys.stderr)
    return timeline


def ending_report(spec, data):
    """마지막 컷을 기준으로 편집 기록만 만든다. 렌더 데이터는 건드리지 않는다."""
    if "ending" not in spec:
        return None
    ending = spec["ending"]
    kind = ending.get("type") if isinstance(ending, dict) else None
    if kind == "A/B":
        kind = "선택형"
    if kind not in ("결론형", "경험질문형", "선택형", "후속예고형"):
        raise ValueError("ending.type에 결론형, 경험질문형, 선택형(A/B), 후속예고형 중 하나를 지정하세요.")
    action = ending.get("action", "없음")
    if action not in ("없음", "댓글", "구독", "관련동영상"):
        raise ValueError("ending.action에 없음, 댓글, 구독, 관련동영상 중 하나를 지정하세요.")
    if "confirmed" in ending and not isinstance(ending["confirmed"], bool):
        raise ValueError("ending.confirmed에는 true 또는 false를 사용하세요.")
    if kind == "후속예고형" and ending.get("confirmed") is not True:
        raise ValueError("후속 근거와 공개 일정을 확인한 뒤 ending.confirmed를 true로 지정하세요.")

    fps = data["fps"]
    start = round(data["media"][-1]["start"] * fps)
    frames = round(data["duration"] * fps) - start
    report = {"엔딩": kind, "엔딩시작초": round(start / fps, 3),
              "행동유도": action, "엔딩길이초": round(frames / fps, 3),
              "마지막자막": data["captions"][-1]["text"]}
    if action == "없음":
        args = ["--no-cta"]
        report["참여요청점검"] = "해당 없음"
    else:
        # 마지막 자막 도중 음성으로만 요청한다면 그 부분의 길이만 확인한다.
        offset = round(number(ending.get("actionOffset", 0), "ending.actionOffset") * fps)
        if offset >= frames:
            raise ValueError("ending.actionOffset은 마지막 컷 길이보다 짧아야 합니다.")
        args = ["--cta-start", str((start + offset) / fps)]
        span = (frames - offset) / fps
        report["참여요청초"] = round(span, 3)
        report["참여요청점검"] = "2~3초 범위" if 2 <= span <= 3 else "2~3초 범위 밖 · 직접 확인"
    for cut in data["media"]:
        if cut["type"] == "graphic":
            args.extend(["--graph-ready", f"{cut['id']}=0"])
    report["검수인자"] = args
    return report


def create(source, work):
    spec = json.loads(source.read_text(encoding="utf-8-sig"))
    data = build(spec)
    ending = ending_report(spec, data)
    work.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(Path(__file__).with_name("overlay.html"), work / "overlay.html")
    (work / "timeline.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if ending is not None:
        (work / "ending.json").write_text(
            json.dumps(ending, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("work", type=Path, help="새로 만들 렌더소스 폴더")
    options = parser.parse_args()
    try:
        create(options.source, options.work)
    except (OSError, ValueError, OverflowError) as error:
        parser.error(str(error))
