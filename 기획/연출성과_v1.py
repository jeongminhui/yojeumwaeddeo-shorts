"""실제로 공개된 버전의 연출과 반응·정산을 대조한다. 원본과 게시 상태는 변경하지 않는다."""
import argparse
import csv
from datetime import date
import json
from pathlib import Path
import re
import sys

from 본편점검_v1 import metrics
from 성과요약 import number

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from story_v1 import duration_label, require, validate
from story_v1.review import moments


def rows(path, required):
    with path.open(encoding="utf-8-sig", newline="") as f:
        table = csv.DictReader(f, strict=True)
        keys = table.fieldnames or []
        require(set(required) <= set(keys) and len(keys) == len(set(keys)), f"{path.name} 열 확인")
        result = []
        for r in table:
            require(None not in r and None not in r.values(), f"{path.name} {table.line_num}행 확인")
            if any(v.strip() for v in r.values()):
                result.append({k: v.strip() for k, v in r.items()})
        return result


def show(x, unit=""):
    return "—" if x is None else f"{x:g}{unit}"


def money(ledger, video, month, minutes):
    items = [r for r in ledger if r["영상또는공통"] == video and r["정산월"] == month
             and r["플랫폼"].casefold() in ("유튜브", "youtube")]
    if not items or any(r["상태"] != "입금완료" for r in items):
        return "정산 미확인"
    sources = [r["수익원"] for r in items]
    require(all(sources) and len(set(sources)) == len(items), "같은 월·영상의 수익원 중복 또는 누락")
    total = 0
    for r in items:
        received, cost = (number(k, r[k]) for k in ("실제순입금원화", "별도지출원화"))
        if received is None or cost is None:
            return "정산 미확인"
        total += received - cost
    rate = f"{total*60/minutes:,.0f}원" if minutes else "—"
    return f"{month} 귀속 현금 {total:,.0f}원 / 제작 1시간당 {rate}"


def retention(entry, plan):
    at = number("관찰초", entry["관찰초"])
    a, b = (number(k, entry[k].removesuffix("%")) for k in ("직전유지율7d", "직후유지율7d"))
    if at is None:
        require(a is None and b is None, "유지율에 해당하는 관찰초를 적으세요.")
        return "반응 구간 미측정"
    match = next((name for t, name, _ in moments(plan) if abs(t - at) < .05), None)
    require(match is not None, "관찰초와 연출표의 받아치기·반응음 시점 불일치")
    diff = "—" if a is None or b is None else f"{b-a:+.1f}%p"
    return f"{at:g}초 {match} 전후 {diff}"


def report(folder, month=None):
    if month:
        require(re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", month), "정산월은 YYYY-MM")
    entries = rows(folder / "연출기록_v1.csv", (
        "영상ID", "버전", "기획번호", "공개일", "검수기록", "영상SHA256", "연기확인메모",
        "관찰초", "직전유지율7d", "직후유지율7d", "다음편한가지"))
    shorts = rows(folder / "성과실험.csv", ("영상ID", "버전", "게시일", "제작분"))
    longs = rows(folder / "롱폼성과.csv", ("기획번호", "제목", "공개일", "제작분"))
    ledger = rows(folder / "월별정산.csv", ("정산월", "플랫폼", "영상또는공통", "수익원", "상태",
                                               "실제순입금원화", "별도지출원화")) if month else []
    seen, files, linked, checked = set(), set(), set(), 0
    output = []
    for entry in entries:
        key, sha = entry["영상ID"], entry["영상SHA256"]
        require(re.fullmatch(r"[\w-]{11}", key, re.ASCII) and key not in seen, "영상ID 누락·중복·형식")
        require(re.fullmatch("[a-f0-9]{64}", sha) and sha not in files, "완성본 지문 누락·중복·형식")
        seen.add(key)
        files.add(sha)
        date.fromisoformat(entry["공개일"])
        item = json.loads((folder / entry["검수기록"]).read_text(encoding="utf-8-sig"))
        require(item["schema"] == "story-v1" and item["video"] == sha, "공개 파일과 검수 기록 지문 불일치")
        plan = item["plan"]
        profile = {"id": item.get("style_profile")}
        validate(plan, profile=profile)
        require(entry["버전"] == plan["version"] and abs(plan["seconds"] - item["seconds"]) <= .1,
                "공개 버전·길이와 검수 기록 불일치")
        short = plan["format"] == "shorts"
        if short and plan["style"] == "손그림":
            require(item["cast_track_checked"] is True, "손그림 반응 트랙 확인 필요")
        actual = duration_label(plan, item["seconds"], profile)
        cast = "·".join(dict.fromkeys(c["who"] for c in plan["cues"] if "who" in c)) or "인물 없음"
        output.append(f"\n{plan['title']} [{key} / {entry['버전']}] {plan['group']} / {actual} / {cast}")
        checked += bool(entry["연기확인메모"])
        output.append(f"  연기 {entry['연기확인메모'] or '확인 대기'} / 7일 {retention(entry, plan)}")
        if short:
            found = [r for r in shorts if r["영상ID"] == key]
            if found:
                require(len(found) == 1 and found[0]["버전"] == entry["버전"]
                        and found[0]["게시일"] == entry["공개일"], "쇼츠 중복·버전·게시일 확인")
                for window in ("48h", "7d"):
                    parts = [k + " " + show(number(k + window, found[0][k + window]), unit)
                             for k, unit in (("참여조회", ""), ("계속시청률", "%"), ("평균조회율", "%"),
                                             ("평균시청초", "초"), ("구독증가", ""))]
                    output.append(f"  {window} " + " / ".join(parts))
        else:
            code = entry["기획번호"]
            require(code and code not in linked, "본편 기획번호 누락·중복")
            linked.add(code)
            found = [r for r in longs if r["기획번호"] == code and r["공개일"]]
            if found:
                require(len(found) == 1 and found[0]["제목"] == plan["title"]
                        and found[0]["공개일"] == entry["공개일"], "본편 중복·제목·공개일 확인")
                r = found[0]
                _, share, start, week, wph, month_h, mph = metrics(r)
                output.extend([f"  7일 쇼츠 유입 {share} / 30초 유지율 {start} / 시청 {week}h / 제작 1시간당 {wph}h",
                               f"  28일 시청 {month_h}h / 제작 1시간당 {mph}h / 신규 구독 " +
                               show(number("28일신규구독", r["28일신규구독"]))])
        if not found:
            output.append("  성과표 미연결")
        if month:
            minutes = number("제작분", found[0]["제작분"]) if found else None
            output.append("  " + money(ledger, key, month, minutes))
        output.append("  다음 편 " + (entry["다음편한가지"] or "판단 보류"))
    published = {r["영상ID"] for r in shorts if r["게시일"] and r["영상ID"]}
    published_long = {r["기획번호"] for r in longs if r["공개일"]}
    summary = (f"연출 기록 {len(entries)}편 / 실물 검수 메모 {checked}편 / 성과표에만 있는 공개작 "
               f"쇼츠 {len(published-seen)}편·본편 {len(published_long-linked)}편")
    return "\n".join([summary, "— 는 미측정. 관찰값만으로 연출의 효과나 수익성을 단정하지 않습니다.", *output])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--month", help="입금 내역과 대조할 한 달(YYYY-MM)")
    args = parser.parse_args()
    try:
        print(report(args.folder, args.month))
    except (ValueError, TypeError, OSError, csv.Error, KeyError) as error:
        parser.error(str(error))
