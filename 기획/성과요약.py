"""요즘왜떠 쇼츠별 게시 후 48시간 수치를 요약한다. 외부 서비스에 접근하지 않는다."""
import argparse
import csv
import re
from datetime import date
from math import isfinite
from pathlib import Path
from statistics import median

FIELDS = ("번호,시리즈,소재군,엔딩,게시일,참여조회48h,구독증가48h,계속시청률48h,평균조회율48h,"
          "엔딩직전유지율48h,마지막유지율48h,공유48h,평균시청초48h,확인지인구독48h,외부문의48h,관련롱폼,제작분,메모").split(",")
VIEWS, SUBS, STAY, AVG, BEFORE, LAST, SHARES, SECONDS, KNOWN, LEADS = METRICS = FIELDS[5:15]
SERIES, ENDINGS = ("국내", "해외", "꿀팁"), ("결론", "질문")
DEFAULT_FILE = Path(__file__).with_name("성과실험.csv")


def number(key, value):
    if value.lower() in ("", "-", "—", "n/a", "null"):
        return None
    integer = key in (VIEWS, SUBS, SHARES, KNOWN, LEADS)
    if key in (STAY, AVG, BEFORE, LAST) and value.endswith("%"):
        value = value[:-1].strip()
    pattern = r"(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)" + ("" if integer else r"(?:\.[0-9]+)?")
    if not re.fullmatch(pattern, value):
        raise ValueError(f"{key} 입력값 오류 ({value!r})")
    n = (int if integer else float)(value.replace(",", ""))
    if not isfinite(n) or (key == STAY and n > 100):
        raise ValueError(f"{key} 범위 오류 ({value!r})")
    return n


def read_rows(path):
    rows, seen = [], set()
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        if reader.fieldnames != FIELDS:
            raise ValueError("성과실험.csv의 헤더 이름과 순서를 확인하세요.")
        for raw in reader:
            try:
                if None in raw or None in raw.values():
                    raise ValueError("열 개수가 헤더와 다릅니다.")
                row = {k: v.strip() for k, v in raw.items()}
                for key in METRICS + ["제작분"]:
                    row[key] = number(key, row[key])
                if row[KNOWN] is not None and (row[SUBS] is None or row[KNOWN] > row[SUBS]):
                    raise ValueError("확인지인구독48h는 구독증가48h를 넘을 수 없습니다. 원수치를 확인하세요.")
                if row["게시일"]:
                    date.fromisoformat(row["게시일"])
                label = row["번호"]
                uid = str(int(label)) if label.isdecimal() else label
                if uid and uid in seen:
                    raise ValueError(f"번호 중복 ({label})")
                seen.add(uid)
                if all(row[k] is None for k in METRICS):
                    continue
                if row["시리즈"] == "생활꿀팁":
                    row["시리즈"] = "꿀팁"
                if not uid or row["시리즈"] not in SERIES or row["엔딩"] not in ENDINGS:
                    raise ValueError("번호, 시리즈(국내/해외/꿀팁), 엔딩(결론/질문)을 확인하세요.")
                rows.append(row)
            except ValueError as error:
                raise ValueError(f"{reader.line_num}행 오류 — {error}") from error
    return rows


def stats(rows):
    """각 지표에 (값, 해당 지표를 계산할 수 있는 영상 수)를 반환한다."""
    def middle(values):
        return (median(values) if values else None, len(values))

    # 조회가 양수이며 구독 증가도 기록된 영상만 분자·분모 양쪽에 사용한다.
    pairs = [r for r in rows if r[VIEWS] and r[SUBS] is not None]
    rate = 1000 * sum(r[SUBS] for r in pairs) / sum(r[VIEWS] for r in pairs) if pairs else None
    drops = [r[BEFORE] - r[LAST] for r in rows if r[BEFORE] is not None and r[LAST] is not None]
    medians = [middle([r[k] for r in rows if r[k] is not None]) for k in (VIEWS, STAY, AVG)]
    checked = [r for r in pairs if r[KNOWN] is not None]
    adjusted = (1000 * sum(r[SUBS] - r[KNOWN] for r in checked) / sum(r[VIEWS] for r in checked)
                if checked else None)
    leads = [r[LEADS] for r in rows if r[LEADS] is not None]
    return [medians[0], (rate, len(pairs)), *medians[1:], middle(drops),
            middle([r[SECONDS] for r in rows if r[SECONDS] is not None]),
            (adjusted, len(checked)), (sum(leads) if leads else None, len(leads))]


def efficiency(rows):
    """제작 시간과 공유가 각각 기록된 행만 묶어 합계끼리 나눈다."""
    timed = [r for r in rows if r[VIEWS] is not None and r["제작분"]]
    shared = [r for r in rows if r[VIEWS] and r[SHARES] is not None]
    per_hour = (60 * sum(r[VIEWS] for r in timed) / sum(r["제작분"] for r in timed)
                if timed else None)
    per_thousand = (1000 * sum(r[SHARES] for r in shared) / sum(r[VIEWS] for r in shared)
                    if shared else None)
    return [(per_hour, len(timed)), (per_thousand, len(shared))]


def table_line(label, group, values):
    cells = ["—" if val is None else f"{val:,.2f} ({n})" for val, n in values]
    return f"| {label} | {len(group)} | " + " | ".join(cells) + " |"


def report(rows):
    lines = [
        "## 쇼츠 게시 후 48시간 성과", "",
        "| 구분 | 기록 편수 | 참여조회 | 구독 증가/참여조회 1천 회 | 계속시청률(%) | 평균조회율(%) | 엔딩 하락(%p) | 평균시청(초) | 확인 지인 제외/1천 회 | 외부 문의 합계 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for series in (None, *SERIES):
        for ending in (None, *ENDINGS):
            group = [r for r in rows if (not series or r["시리즈"] == series)
                     and (not ending or r["엔딩"] == ending)]
            label = " · ".join(filter(None, (series, ending))) or "전체"
            lines.append(table_line(label, group, stats(group)))
    lines += [
        "", "괄호는 계산에 포함한 편수입니다. 빈칸은 제외하며 —는 계산할 자료가 없다는 뜻입니다.",
        "구독 지표는 참여조회가 양수이고 구독 증가가 기록된 영상의 합계로 계산합니다.",
        "지인 제외 값은 확인 건수를 입력한 영상만 집계합니다. 구독자 관계가 모두 확인된 것은 아닙니다.",
        "문의는 합계이며 구독·문의 외 지표는 영상별 중앙값입니다. 엔딩 하락은 직전 유지율에서 마지막 유지율을 뺀 값입니다.",
        "", "## 소재와 제작 시간", "",
        "| 구분 | 기록 편수 | 제작 1시간당 참여조회 | 참여조회 1천 회당 공유 |",
        "|---|---:|---:|---:|",
    ]
    for series in SERIES:
        group = [r for r in rows if r["시리즈"] == series]
        lines.append(table_line(series, group, efficiency(group)))
    for topic in sorted({r["소재군"] for r in rows if r["소재군"]}):
        group = [r for r in rows if r["소재군"] == topic]
        lines.append(table_line("소재 · " + topic.replace("|", "｜"), group, efficiency(group)))
    lines += [
        "", "시리즈와 소재군은 같은 영상을 따로 집계합니다. 두 분류를 더하지 마세요.",
        "각 열은 해당 수치가 모두 있고 분모가 양수인 영상들의 합계로 계산합니다.",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path, nargs="?", default=DEFAULT_FILE, help="성과실험.csv 경로")
    args = parser.parse_args()
    try:
        print(report(read_rows(args.csv_path)))
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
