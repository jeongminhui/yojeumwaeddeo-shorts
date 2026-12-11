"""timeline.json을 읽고 편집자가 다시 볼 지점을 표시한다. 원본은 변경하지 않는다.

python 기획/쇼츠편집검수.py timeline.json --graph-ready g1=1.2
python 기획/쇼츠편집검수.py timeline.json --answer "닭한마리 칼국수" --reveal-at 6.236
종료 코드 0은 검수 실행 완료(경고 포함), 2는 입력 오류다.
"""
import argparse
import html
import json
import math
from pathlib import Path
import re
import unicodedata


def seconds(x, name):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or x < 0:
        raise ValueError(f"{name}에는 0 이상의 유한한 초 단위 숫자가 필요합니다.")
    return x


def intervals(rows, field, duration):
    if not isinstance(rows, list):
        raise ValueError(f"{field}는 배열이어야 합니다.")
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ValueError(f"{field}[{i}]는 객체여야 합니다.")
        start = seconds(row.get("start"), f"{field}[{i}].start")
        end = seconds(row.get("end"), f"{field}[{i}].end")
        if not start < end <= duration + 1e-6:
            raise ValueError(f"{field}[{i}]의 시작·종료 시각을 확인하세요.")
    return rows


def plain(text):
    if not isinstance(text, str):
        raise ValueError("제목과 자막은 문자열이어야 합니다.")
    text = html.unescape(re.sub(r"<[^>]*>", "", text))
    return re.sub(r"[\s*_]+", "", unicodedata.normalize("NFC", text).casefold())


def inspect_timeline(data, *, cta_start=None, no_cta=False, answer=None, reveal_at=None,
                     graph_ready=(), min_read=1.5):
    if not isinstance(data, dict):
        raise ValueError("타임라인은 JSON 객체여야 합니다.")
    duration = seconds(data.get("duration"), "duration")
    if not duration or not seconds(min_read, "--min-read"):
        raise ValueError("영상 길이와 읽기 여유 기준은 0보다 커야 합니다.")
    media = intervals(data.get("media", []), "media", duration)
    captions = intervals(data.get("captions", []), "captions", duration)
    header = data.get("header", {})
    if not isinstance(header, dict):
        raise ValueError("header는 객체여야 합니다.")
    lines = [f"영상 길이 {duration:.3f}초"]
    if no_cta and cta_start is not None:
        raise ValueError("참여 화면 유무를 한 가지만 지정하세요.")
    if no_cta:
        lines.append("참여 화면 없음(직접 지정).")
    else:
        label = "참여 화면"
        if cta_start is None:
            # cmAt은 컷 안에서 안내 문구가 뜨는 시점이다. 화면 용도는 사람이 확인한다.
            last = [m for m in media if abs(m["end"] - duration) <= 1e-6]
            if len(last) == 1 and last[0].get("type") == "graphic" and "cmAt" in last[0]:
                cut = last[0]
                if seconds(cut["cmAt"], "cmAt") < cut["end"] - cut["start"]:
                    cta_start = cut["start"]
                    label = "참여 화면 후보(cmAt 포함 컷 전체, 실제 내용 확인)"
        if cta_start is None:
            lines.append("참여 화면 길이 미확인. 필요할 때만 --cta-start로 직접 지정하세요.")
        else:
            if seconds(cta_start, "--cta-start") >= duration:
                raise ValueError("참여 화면 시작은 영상 끝보다 빨라야 합니다.")
            span = duration - cta_start
            warning = "[주의] 3초 초과 · " if span > 3 + 1e-6 else ""
            lines.append(f"{warning}{label} {span:.3f}초 ({span / duration:.1%})")

    if (answer is None) != (reveal_at is None):
        raise ValueError("--answer와 --reveal-at은 함께 지정하세요.")
    if answer is not None:
        keyword = plain(answer)
        if not keyword or seconds(reveal_at, "--reveal-at") >= duration:
            raise ValueError("정답 문구와 공개 예정 시점을 확인하세요.")
        labels = [header[k] for k in ("chip", "kicker", "title", "titleHTML") if k in header]
        if not any(plain(s) for s in labels):
            lines.append("상단 문구 미확인.")
        elif reveal_at > 0 and any(keyword in plain(s) for s in labels):
            lines.append("[주의] 상단 문구에 정답이 있습니다. 첫 화면 노출을 확인하세요.")
        else:
            lines.append("상단 문구에서 공개 전 정답 일치 없음.")
        matches = [c["start"] for c in captions if c["start"] < reveal_at
                   and keyword in plain(c.get("text", ""))]
        if matches:
            lines.append(f"[주의] 공개 전 자막에서 정답 발견 · {min(matches):.3f}초")
        elif not captions or any(not c.get("text") for c in captions):
            lines.append("자막 일부 또는 전체 미확인.")
        else:
            lines.append("공개 전 자막에서 정답 일치 없음.")
        early = [m["start"] for m in media if m["start"] < reveal_at
                 and any(keyword in plain(m[k]) for k in ("fact", "source", "label") if k in m)]
        if early:
            lines.append(f"[주의] 공개 전 자료 화면 문구에서 정답 발견 · {min(early):.3f}초")
        lines.append("제품 사진, overlay.html의 순위표·그래픽, 실제 공개 시각은 직접 확인하세요.")

    if not graph_ready:
        lines.append("그래프 읽기 여유 미측정. 필요하면 --graph-ready ID=초를 지정하세요.")
    for spec in graph_ready:
        name, sep, offset = spec.partition("=")
        if not sep or not name or not offset:
            raise ValueError("--graph-ready는 g1=1.2 형식으로 지정하세요.")
        cuts = [m for m in media if m.get("id") == name and m.get("type") == "graphic"]
        if len(cuts) != 1:
            raise ValueError(f"그래픽 {name}의 컷이 {len(cuts)}개입니다. 고유한 ID를 지정하세요.")
        ready = seconds(float(offset), "--graph-ready")
        available = cuts[0]["end"] - cuts[0]["start"] - ready
        if available < -1e-6:
            raise ValueError(f"{name} 그래프 완성 시각이 컷을 벗어납니다.")
        warning = "[주의] " if available + 1e-6 < min_read else ""
        lines.append(f"{warning}{name} 완성 후 {max(0, available):.3f}초 (실험 기준 {min_read:g}초)")
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("timeline", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--cta-start", type=float, help="마지막 참여 화면 시작 시각(영상 시작 기준 초)")
    group.add_argument("--no-cta", action="store_true", help="참여 화면이 없는 영상")
    parser.add_argument("--answer", help="미리 노출하면 안 되는 정답 문구")
    parser.add_argument("--reveal-at", type=float, help="정답 공개 예정 시각(영상 시작 기준 초)")
    parser.add_argument("--graph-ready", action="append", default=[], metavar="ID=초",
                        help="그래프 완성 시각(해당 컷 시작 기준 초), 여러 번 지정 가능")
    parser.add_argument("--min-read", type=float, default=1.5, help="완성 후 읽기 여유 실험 기준(기본 1.5초)")
    options = vars(parser.parse_args())
    try:
        data = json.loads(options.pop("timeline").read_text(encoding="utf-8-sig"))
        print("\n".join(inspect_timeline(data, **options)))
    except (OSError, ValueError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
