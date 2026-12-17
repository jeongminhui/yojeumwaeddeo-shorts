"""요즘왜떠 쇼츠의 48시간·7일 수치와 롱폼의 7일 성과를 요약한다. 외부 서비스에 접근하지 않는다."""
import argparse
import csv
import re
from datetime import date
from math import isfinite
from pathlib import Path
from statistics import median

OLD_FIELDS = ("번호,시리즈,소재군,엔딩,게시일,참여조회48h,구독증가48h,계속시청률48h,평균조회율48h,"
          "엔딩직전유지율48h,마지막유지율48h,공유48h,평균시청초48h,확인지인구독48h,외부문의48h,관련롱폼,제작분,메모").split(",")
VIEWS, SUBS, STAY, AVG, BEFORE, LAST, SHARES, SECONDS, KNOWN, LEADS = OLD_FIELDS[5:15]
EXPERIENCE = "유효경험댓글48h"
METRICS = OLD_FIELDS[5:15] + [EXPERIENCE]
WEEK = [name.replace("48h", "7d") for name in METRICS]
PILOT_FIELDS = OLD_FIELDS + ["연계계획", "영상ID", "버전", "엔딩시작초", "관련동영상연결일", "행동유도", "실용정보"] + WEEK[:-1]
PREVIOUS_FIELDS = PILOT_FIELDS + [EXPERIENCE, WEEK[-1]]
FEED, QUARTER, HALF = FUNNEL = ["피드표시48h", "25%지점유지율48h", "50%지점유지율48h"]
WEEK_FUNNEL = [field.replace("48h", "7d") for field in FUNNEL]
FIELDS = PREVIOUS_FIELDS + FUNNEL + WEEK_FUNNEL
METRICS += FUNNEL
WEEK += WEEK_FUNNEL
GROUPS = {"실용정보": ("있음", "없음"), "행동유도": ("없음", "댓글", "구독", "관련동영상")}
SERIES, ENDINGS = ("국내", "해외", "글로벌"), ("결론형", "경험질문형", "선택형", "후속예고형")
# 2026-12-14 2축 개편 전 기록은 지우지 않고 그대로 읽는다. 생활경제는 현행 서식에도, 꿀팁은 이전 48시간 서식에만 남아 있다.
LEGACY_SERIES = ("생활경제",)
OLD_SERIES = ("꿀팁",)
DEFAULT_FILE = Path(__file__).with_name("성과실험.csv")


def number(key, value):
    key48 = key.replace("7d", "48h")
    if value.lower() in ("", "-", "—", "n/a", "null"):
        return None
    integer = key48 in (VIEWS, SUBS, SHARES, KNOWN, LEADS, EXPERIENCE, FEED) or key in ("7일쇼츠유입조회", "7일전체조회", "7일구독증가")
    if key48 in (STAY, AVG, BEFORE, LAST, QUARTER, HALF) and value.endswith("%"):
        value = value[:-1].strip()
    pattern = r"(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)" + ("" if integer else r"(?:\.[0-9]+)?")
    if not re.fullmatch(pattern, value):
        raise ValueError(f"{key} 입력값 오류 ({value!r})")
    n = (int if integer else float)(value.replace(",", ""))
    if not isfinite(n) or (key48 == STAY and n > 100):
        raise ValueError(f"{key} 범위 오류 ({value!r})")
    return n


def read_rows(path):
    rows, seen = [], set()
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        if reader.fieldnames not in (FIELDS, PREVIOUS_FIELDS, PILOT_FIELDS, OLD_FIELDS):
            raise ValueError("성과실험.csv의 헤더 이름과 순서를 확인하세요.")
        for raw in reader:
            try:
                if None in raw or None in raw.values():
                    raise ValueError("열 개수가 헤더와 다릅니다.")
                row = {k: v.strip() for k, v in raw.items()}
                for field, options in GROUPS.items():
                    if row.get(field) and row[field] not in options:
                        raise ValueError(f"{field} 입력값 오류. {'/'.join(options)} 중 하나만 입력하세요.")
                for key in METRICS + WEEK + ["제작분", "엔딩시작초"]:
                    row[key] = number(key, row.get(key, ""))
                for metrics in (METRICS, WEEK):
                    known, subs = metrics[8], metrics[1]
                    if row[known] is not None and (row[subs] is None or row[known] > row[subs]):
                        raise ValueError(f"{known}는 {subs}를 넘을 수 없습니다. 원수치를 확인하세요.")
                for key in ("게시일", "관련동영상연결일"):
                    if row.get(key):
                        date.fromisoformat(row[key])
                label = row["번호"]
                uid = str(int(label)) if label.isdecimal() else label
                if uid and uid in seen:
                    raise ValueError(f"번호 중복 ({label})")
                seen.add(uid)
                if all(row[k] is None for k in METRICS + WEEK):
                    continue
                # 이전 48시간 파일의 측정값은 원래 분류를 보존한다.
                if reader.fieldnames == OLD_FIELDS and row["시리즈"] == "생활꿀팁":
                    row["시리즈"] = "꿀팁"
                allowed = SERIES + LEGACY_SERIES + (OLD_SERIES if reader.fieldnames == OLD_FIELDS else ())
                row["엔딩"] = {"결론": "결론형", "질문": "경험질문형", "A/B": "선택형"}.get(row["엔딩"], row["엔딩"])
                if not uid or row["시리즈"] not in allowed or (row["엔딩"] and row["엔딩"] not in ENDINGS):
                    raise ValueError("번호, 시리즈(해외/국내 — 과거 기록은 생활경제·꿀팁), 엔딩(결론형·경험질문형·선택형(A/B)·후속예고형)을 확인하세요.")
                rows.append(row)
            except ValueError as error:
                raise ValueError(f"{reader.line_num}행 오류 — {error}") from error
    return rows


def stats(rows):
    """각 지표에 (값, 해당 지표를 계산할 수 있는 영상 수)를 반환한다."""
    def middle(values):
        return (median(values) if values else None, len(values))

    drops = [r[BEFORE] - r[LAST] for r in rows if r[BEFORE] is not None and r[LAST] is not None]
    medians = [middle([r[k] for r in rows if r[k] is not None]) for k in (VIEWS, STAY, AVG)]
    leads = [r[LEADS] for r in rows if r[LEADS] is not None]
    return [medians[0], per_thousand(rows, SUBS), *medians[1:], middle(drops),
            middle([r[SECONDS] for r in rows if r[SECONDS] is not None]),
            adjusted_subs(rows), (sum(leads) if leads else None, len(leads))]


def adjusted_subs(rows):
    """지인 구독 건수가 미확인인 편은 참여조회 분모에서도 뺀다."""
    checked = [r for r in rows if r[VIEWS] and r[SUBS] is not None and r[KNOWN] is not None]
    if not checked:
        return (None, 0)
    return (1000 * sum(r[SUBS] - r[KNOWN] for r in checked) / sum(r[VIEWS] for r in checked), len(checked))


def per_thousand(rows, key):
    """참여조회와 해당 건수가 모두 기록된 영상에서 참여조회 1천 회당 값을 계산한다."""
    pairs = [r for r in rows if r[VIEWS] and r[key] is not None]
    if not pairs:
        return (None, 0)
    return (1000 * sum(r[key] for r in pairs) / sum(r[VIEWS] for r in pairs), len(pairs))


def efficiency(rows):
    """제작 시간과 공유가 각각 기록된 행만 묶어 합계끼리 나눈다."""
    timed = [r for r in rows if r[VIEWS] is not None and r["제작분"]]
    per_hour = (60 * sum(r[VIEWS] for r in timed) / sum(r["제작분"] for r in timed)
                if timed else None)
    return [(per_hour, len(timed)), per_thousand(rows, SHARES)]


def table_line(label, group, values):
    cells = ["—" if val is None else f"{val:,.2f} ({n})" for val, n in values]
    return f"| {label} | {len(group)} | " + " | ".join(cells) + " |"


def window(rows, period):
    """한 시점의 자료만 공통 계산 함수에 전달해 누적치 중복을 막는다."""
    keys = METRICS if period == "48h" else WEEK
    return [{**r, **{dst: r[src] for dst, src in zip(METRICS, keys)}}
            for r in rows if any(r[k] is not None for k in keys)]


def practical_comparison(rows):
    """같은 시리즈·소재에서 실용정보 유무 양쪽에 측정값이 있는 지표만 나란히 보여 준다."""
    groups = {}
    options = GROUPS["실용정보"]
    for row in rows:
        if row["소재군"] and row.get("실용정보") in options:
            key = row["시리즈"], row["소재군"]
            groups.setdefault(key, {choice: [] for choice in options})[row["실용정보"]].append(row)
    lines = ["", "### 같은 시리즈·소재군에서 실용정보 유무 비교", ""]
    comparisons = []
    for (series, topic), buckets in sorted(groups.items()):
        if not all(buckets.values()):
            continue
        cells = []
        for pair in ([adjusted_subs(buckets[c]) for c in options],
                     [per_thousand(buckets[c], SHARES) for c in options]):
            if all(n for _, n in pair):
                cells.extend(f"{value:,.2f} ({n})" for value, n in pair)
            else:
                cells.extend(["—", "—"])
        if any(cell != "—" for cell in cells):
            comparisons.append(f"| {series} · {topic.replace('|', '｜')} | " + " | ".join(cells) + " |")
    if not comparisons:
        return [*lines, "같은 시리즈·소재군에서 실용정보가 있는 편과 없는 편을 비교할 자료가 아직 없습니다."]
    return [*lines, "| 시리즈 · 소재군 | 지인 제외 구독 · 정보 있음 | 지인 제외 구독 · 정보 없음 | 공유 · 정보 있음 | 공유 · 정보 없음 |",
            "|---|---:|---:|---:|---:|", *comparisons, "",
            "있음·없음은 실용정보 유무입니다. 지표별로 양쪽 모두 계산 가능한 경우만 참여조회 1천 회당 값을 표시합니다.",
            "한쪽에만 자료가 있으면 양쪽을 —로 표시합니다. 소재군 미입력분은 제외합니다."]


def report(rows, period="48h"):
    rows = window(rows, period)
    series_names = SERIES + tuple(s for s in LEGACY_SERIES + OLD_SERIES if any(r["시리즈"] == s for r in rows))
    label_time = "48시간" if period == "48h" else "7일"
    lines = [
        f"## 쇼츠 게시 후 {label_time} 성과", "",
        "| 구분 | 기록 편수 | 참여조회 | 구독 증가/참여조회 1천 회 | 계속시청률(%) | 평균조회율(%) | 엔딩 하락(%p) | 평균시청(초) | 확인 지인 제외/1천 회 | 외부 문의 합계 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for series in (None, *series_names):
        for ending in (None, *ENDINGS):
            group = [r for r in rows if (not series or r["시리즈"] == series)
                     and (not ending or r["엔딩"] == ending)]
            if series and ending and not group:
                continue
            label = " · ".join(filter(None, (series, ending))) or "전체"
            lines.append(table_line(label, group, stats(group)))
    lines += [
        "", "## 시청 단계별 중앙값", "",
        "| 구분 | 기록 편수 | 피드 표시(회) | 계속 시청(%) | 25% 지점 유지율(%) | 50% 지점 유지율(%) | 마지막 유지율(%) |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for series in (None, *series_names):
        group = [r for r in rows if not series or r["시리즈"] == series]
        values = []
        for field in (FEED, STAY, QUARTER, HALF, LAST):
            found = [r[field] for r in group if r[field] is not None]
            values.append((median(found) if found else None, len(found)))
        lines.append(table_line(series or "전체", group, values))
    lines += [
        "", "괄호는 계산에 포함한 편수입니다. 빈칸은 제외하며 —는 계산할 자료가 없다는 뜻입니다.",
        "구독 지표는 참여조회가 양수이고 구독 증가가 기록된 영상의 합계로 계산합니다.",
        "지인 제외 값은 확인 건수를 입력한 영상만 집계합니다. 구독자 관계가 모두 확인된 것은 아닙니다.",
        "문의는 합계이며 구독·문의 외 지표는 영상별 중앙값입니다. 엔딩 하락은 직전 유지율에서 마지막 유지율을 뺀 값입니다.",
        "", "## 소재와 제작 시간", "",
        "| 구분 | 기록 편수 | 제작 1시간당 참여조회 | 참여조회 1천 회당 공유 |",
        "|---|---:|---:|---:|",
    ]
    for series in series_names:
        group = [r for r in rows if r["시리즈"] == series]
        lines.append(table_line(series, group, efficiency(group)))
    for topic in sorted({r["소재군"] for r in rows if r["소재군"]}):
        group = [r for r in rows if r["소재군"] == topic]
        lines.append(table_line("소재 · " + topic.replace("|", "｜"), group, efficiency(group)))
    lines += [
        "", "시리즈와 소재군은 같은 영상을 따로 집계합니다. 두 분류를 더하지 마세요.",
        "각 열은 해당 수치가 모두 있고 분모가 양수인 영상들의 합계로 계산합니다.",
    ]
    lines += [
        "", f"## {label_time} 실용정보·행동유도·엔딩 비교", "",
        "| 구분 | 기록 편수 | 구독/1천 회 | 공유/1천 회 | 유효경험댓글/1천 회 | 엔딩 하락(%p) | 확인 지인 제외 구독/1천 회 |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for field, options in {**GROUPS, "엔딩": ENDINGS}.items():
        for choice in options:
            group = [r for r in rows if r.get(field) == choice]
            values = [per_thousand(group, key) for key in (SUBS, SHARES, EXPERIENCE)]
            summary = stats(group)
            lines.append(table_line(f"{field} · {choice}", group, values + [summary[4], summary[6]]))
    lines += [
        "", "분류 미입력은 해당 분류에서만 제외합니다. ‘없음’은 확인된 선택입니다.",
        "1천 회당 지표의 분모는 해당 건수가 있고 참여조회가 양수인 영상의 참여조회 합계입니다.",
        "유효경험댓글은 운영자와 확인된 지인을 뺀 뒤 구체적인 경험을 전한 사람을 영상당 한 번씩 센 값입니다.",
        "시리즈와 소재 비중이 다르면 합산 결과가 달라질 수 있습니다. 아래 비교를 먼저 확인하세요.",
    ]
    lines.extend(practical_comparison(rows))
    lines.extend(["", "## 연결 상태", "",
                  "계획과 실제 연결 여부를 따로 셉니다. 첫 48시간 이후에 연결하면 48시간 성과는 연결 전일 수 있습니다.",
                  f"측정된 쇼츠 {len(rows)}편 중 연계 계획 {sum(bool(r.get('연계계획')) for r in rows)}편, "
                  f"실제 관련 롱폼 기록 {sum(bool(r['관련롱폼']) for r in rows)}편입니다.",
                  "표본이 적을 때는 순위에 따른 자동 판정을 하지 않습니다."])
    return "\n".join(lines)


def long_report(path):
    """본편별 7일 누적치. 쇼츠 유입을 특정 영상 클릭으로 해석하지 않는다."""
    keys = ["7일쇼츠유입조회", "7일전체조회", "7일시청시간_시간", "7일평균시청초", "7일구독증가", "제작분"]
    lines = ["## 롱폼 공개 후 7일 성과", "",
             "| 본편 | 쇼츠 유입 조회 | 전체 조회 | 시청 시간(h) | 평균 시청(초) | 구독 증가 | 제작(분) |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    seen = set()
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        if not {"기획번호", *keys}.issubset(reader.fieldnames or []):
            raise ValueError("롱폼성과.csv의 헤더를 확인하세요.")
        for raw in reader:
            if None in raw or None in raw.values():
                raise ValueError(f"롱폼 {reader.line_num}행의 열 개수를 확인하세요.")
            label = raw["기획번호"].strip()
            if not label or label in seen:
                raise ValueError(f"롱폼 {reader.line_num}행의 기획번호 누락 또는 중복")
            seen.add(label)
            values = [number(k, raw[k].strip()) for k in keys]
            if all(val is None for val in values[:-1]):
                continue
            cells = ["—" if v is None else f"{v:,.2f}" for v in values]
            lines.append("| " + " | ".join([label.replace("|", "｜"), *cells]) + " |")
    if len(lines) == 4:
        lines.append("| 측정 전 | — | — | — | — | — | — |")
    lines.extend(["", "쇼츠 유입 조회는 본편에서 확인한 유입 경로 집계입니다. 개별 링크의 클릭률은 알 수 없습니다."])
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path, nargs="?", default=DEFAULT_FILE, help="성과실험.csv 경로")
    parser.add_argument("--long", type=Path, help="롱폼성과.csv 경로. 생략하면 기본 파일 사용 시에만 함께 집계")
    args = parser.parse_args()
    try:
        rows = read_rows(args.csv_path)
        reports = [report(rows, period) for period in ("48h", "7d")]
        if args.long or args.csv_path == DEFAULT_FILE:
            reports.append(long_report(args.long or DEFAULT_FILE.with_name("롱폼성과.csv")))
        print("\n\n".join(reports))
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
