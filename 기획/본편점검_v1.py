"""롱폼성과.csv에서 쇼츠 유입 비중과 본편 제작 시간당 시청 시간을 읽는다.

저장소 루트에서 python3 -B 기획/본편점검_v1.py [롱폼성과.csv]
실제 게시·연결 여부나 개별 쇼츠 클릭 수는 추론하지 않는다. 원본 파일은 읽기만 한다.
"""
import argparse
import csv
from datetime import date
from pathlib import Path

from 성과요약 import number

DEFAULT = Path(__file__).with_name("롱폼성과.csv")
MEASURES = ("7일쇼츠유입조회", "7일전체조회", "30초유지율", "7일시청시간_시간", "28일시청시간_시간")
REQUIRED = {"기획번호", "제목", "공개일", "제작분", *MEASURES}


def metrics(row):
    def value(key):
        raw = row[key].strip()
        if key == "30초유지율":
            raw = raw.removesuffix("%").strip()
        return number(key, raw)

    source, views, retention, week, month = map(value, MEASURES)
    minutes = value("제작분")
    if source is not None and views is not None and source > views:
        raise ValueError("7일 쇼츠 유입 조회가 전체 조회보다 큽니다.")
    if week is not None and month is not None and month < week:
        raise ValueError("28일 누적 시청 시간이 7일보다 작습니다. 집계 구간과 정정 여부를 확인하세요.")

    def show(n, suffix=""):
        return "—" if n is None else f"{n:,.2f}{suffix}"

    def efficiency(hours):
        return show(hours * 60 / minutes if hours is not None and minutes else None)

    fraction = f"{source:,} / {views:,}" if None not in (source, views) else "—"
    share = 100 * source / views if source is not None and views else None
    return [fraction, show(share, "%"), show(retention, "%"),
            show(week), efficiency(week), show(month), efficiency(month)]


def report(path=DEFAULT):
    lines = [
        "| 본편 | 7일 쇼츠 유입 / 전체 조회 | 유입 비중 | 30초 유지율 | 7일 시청(h) | 7일 시청(h) / 제작(h) | 28일 시청(h) | 28일 시청(h) / 제작(h) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    seen = set()
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        data = csv.DictReader(stream, strict=True)
        fields = data.fieldnames or []
        if not REQUIRED.issubset(fields) or len(fields) != len(set(fields)):
            raise ValueError("롱폼성과.csv의 필수 열과 중복 헤더를 확인하세요.")
        for row in data:
            if None in row or None in row.values():
                raise ValueError(f"{data.line_num}행의 열 개수를 확인하세요.")
            if not row["공개일"].strip():
                continue
            key = row["기획번호"].strip()
            if not key or key in seen:
                raise ValueError(f"{data.line_num}행의 기획번호 누락 또는 중복 ({key})")
            seen.add(key)
            try:
                date.fromisoformat(row["공개일"].strip())
                cells = metrics(row)
            except ValueError as error:
                raise ValueError(f"{data.line_num}행 {key} · {error}") from error
            title = " ".join(f'{key} {row["제목"]}'.split()).replace("|", "｜")
            lines.append("| " + " | ".join([title, *cells]) + " |")
    if not seen:
        return "공개일이 기록된 본편이 없습니다. 측정 전입니다."
    lines += ["", "—는 미확인 또는 분모가 0인 경우입니다. 7일과 28일은 각각 공개 후 누적값입니다.",
              "유입 비중은 본편 전체 조회 중 쇼츠에서 온 비율입니다. 개별 링크 클릭률은 알 수 없습니다."]
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, nargs="?", default=DEFAULT)
    args = parser.parse_args()
    try:
        print(report(args.path))
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
