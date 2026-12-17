"""Gather early consumer-trend leads; never treat search popularity as sales."""
import argparse
from datetime import datetime, timedelta, timezone
import html
import json
import os
from pathlib import Path
import re
import sys
import subprocess
import unicodedata
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from xml.etree import ElementTree

KST = timezone(timedelta(hours=9))
RSS = "https://trends.google.com/trending/rss"
REGIONS = ("KR", "JP", "US")
SIGNALS = {
    "가격": 4, "할인": 3, "출시": 3, "편의점": 2, "리필": 3, "가격표": 4,
    "팝업": 3, "콜라보": 3, "품절": 3, "가성비": 2, "신상": 2, "구독료": 3,
    "price": 4, "sale": 2, "launch": 2, "sold out": 3, "limited edition": 3,
    "costco": 2, "ikea": 2, "starbucks": 2, "ダイソー": 2, "コンビニ": 2,
    "新発売": 3, "値上げ": 4, "価格": 4, "限定": 2, "화장품": 2, "굿즈": 2,
}
BLOCKED = (
    "태권도", "헬스장", "마샬아츠", "martialarts", "taekwondo", "gym",
    "대만k뷰티", "선거", "대통령", "사망", "살인", "총격", "폭행", "혐오",
    "election", "shooting", "murder", "accident", "選挙", "殺人",
)


def normalized(value):
    return "".join(c for c in unicodedata.normalize("NFKC", value).casefold() if c.isalnum())


def get(url, *, headers=None, data=None):
    req = Request(url, data=data, headers={"User-Agent": "yojeumwaeddeo-topic-radar", **(headers or {})})
    with urlopen(req, timeout=8) as reply:
        return reply.read(2_000_000)


def child(node, name):
    return next((x for x in node if x.tag.rsplit("}", 1)[-1] == name), None)


def node_text(node, name):
    elem = child(node, name)
    return (elem.text or "").strip() if elem is not None else ""


def rss_rows(raw, region):
    for i, item in enumerate(ElementTree.fromstring(raw).findall("./channel/item")[:24]):
        title = node_text(item, "title")
        article = child(item, "news_item")
        context = node_text(article, "news_item_title") if article is not None else ""
        yield dict(title=title, context=context, source="Google Trends", region=region, rank=i)


def youtube_rows(api_key, region):
    url = "https://www.googleapis.com/youtube/v3/videos?" + urlencode(
        dict(part="snippet", chart="mostPopular", regionCode=region, maxResults=20))
    raw = get(url, headers={"X-Goog-Api-Key": api_key})
    for i, item in enumerate(json.loads(raw).get("items", [])):
        snip = item.get("snippet", {})
        yield dict(title=snip.get("title", ""), context="", source="YouTube", region=region, rank=i)


def naver_scores(rows, now, client, secret):
    keywords = [r["title"] for r in rows if "KR" in r["regions"] and len(r["title"]) <= 60][:5]
    if not (keywords and client and secret):
        return {}
    end = now.date() - timedelta(days=1)
    start = end - timedelta(days=13)
    data = json.dumps(dict(startDate=start.isoformat(), endDate=end.isoformat(), timeUnit="date",
                           keywordGroups=[dict(groupName=t, keywords=[t]) for t in keywords])).encode()
    payload = get("https://openapi.naver.com/v1/datalab/search", data=data,
                  headers={"Content-Type": "application/json", "X-Naver-Client-Id": client,
                           "X-Naver-Client-Secret": secret})
    scores = {}
    for result in json.loads(payload).get("results", []):
        points = {r["period"]: float(r["ratio"]) for r in result["data"]}
        old = sum(points.get((start + timedelta(days=i)).isoformat(), 0) for i in range(11)) / 11
        new = sum(points.get((end - timedelta(days=i)).isoformat(), 0) for i in range(3)) / 3
        if old >= 1 and new > old:
            scores[normalized(result["title"])] = min(4, new / old)
    return scores


def existing(repo):
    names = {child.name for root in ("쇼츠", "롱폼") for child in (repo / root).glob("*") if child.is_dir()}
    try:
        folders = subprocess.check_output(
            ["git", "-C", str(repo), "ls-tree", "-d", "-z", "HEAD:쇼츠"], stderr=subprocess.DEVNULL
        ).decode("utf-8").split("\0")
        names.update(row.split("\t", 1)[1] for row in folders if "\t" in row)
        folders = subprocess.check_output(
            ["git", "-C", str(repo), "ls-tree", "-d", "-z", "HEAD:롱폼"], stderr=subprocess.DEVNULL
        ).decode("utf-8").split("\0")
        names.update(row.split("\t", 1)[1] for row in folders if "\t" in row)
    except (OSError, subprocess.CalledProcessError):
        pass
    return {normalized(re.sub(r"^(?:L)?\d+_", "", name)) for name in names
            if re.match(r"^(?:L)?\d+_", name)}


def lead_score(row):
    copy = normalized(row["title"] + " " + row["context"])
    if any(normalized(term) in copy for term in BLOCKED):
        return 0
    return max((w for t, w in SIGNALS.items() if normalized(t) in copy), default=0)


def combine(rows, prior):
    merged = {}
    for row in rows:
        key = normalized(row["title"])
        score = lead_score(row)
        if len(key) < 2 or not score or any(len(k) >= 3 and k in key for k in prior):
            continue
        item = merged.setdefault(key, dict(title=row["title"], evidence=set(), regions=set(), score=0))
        item["evidence"].add(row["source"])
        item["regions"].add(row["region"])
        # Relative position is a small tiebreaker; do not compare raw country search counts.
        item["score"] = max(item["score"], score * 4 + max(0, 1 - row["rank"] / 24))
    return sorted(merged.values(), key=lambda x: (-x["score"] - len(x["evidence"]), normalized(x["title"])))


def safe(value):
    # Display plain text only: avoid mentions, links/images and table injection from feeds.
    value = re.sub(r"(?:https?://|www\.)\S+", "", " ".join(str(value).split()), flags=re.I)
    return "".join(c if c.isalnum() or c in " -·,?!()/“”‘’" else " " for c in value)[:110]


def render(rows, now):
    lines = [f"# 요즘왜떠 소비 트렌드 후보 · {now.date()}", "",
             "검색·영상 순위 기반 탐색 후보입니다. 사실·가격·판매량·추천 효과는 검증 전입니다. 국내외 할당은 없습니다.",
             "", "|순위|주제 후보|발견 지역·출처|", "|---|---|---|"]
    for i, item in enumerate(rows, 1):
        lines.append(f"|{i}|{html.escape(safe(item['title']))}|{', '.join(sorted(item['regions']))} · "
                     f"{', '.join(sorted(item['evidence']))}|")
    lines += ["", "다음 단계: 1차 출처에서 수치와 날짜를 확인한 뒤 가격·유통·소비심리의 이유를 검토하세요."]
    return "\n".join(lines) + "\n"


def collect(repo, now):
    data = []
    key = os.environ.get("YOUTUBE_API_KEY", "")
    for region in REGIONS:
        for name, fetch in [("Trends", lambda: rss_rows(get(RSS + "?" + urlencode({"geo": region})), region)),
                            *(([("YouTube", lambda: youtube_rows(key, region))]) if key else [])]:
            try:
                data.extend(list(fetch()))
            except (OSError, ValueError, ElementTree.ParseError, KeyError, TypeError) as error:
                print(f"{name} {region}: {type(error).__name__}", file=sys.stderr)
    rows = combine(data, existing(repo))
    try:
        boosts = naver_scores(rows, now, os.environ.get("NAVER_CLIENT_ID"), os.environ.get("NAVER_CLIENT_SECRET"))
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Naver: {type(error).__name__}", file=sys.stderr)
        boosts = {}
    return sorted(rows, key=lambda x: (-x["score"] - len(x["evidence"])
                      - boosts.get(normalized(x["title"]), 0), normalized(x["title"])))[:5]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, default=Path("."))
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--count", type=Path, required=True)
    a = p.parse_args()
    now = datetime.now(KST)
    rows = collect(a.repo, now)
    a.out.write_text(render(rows, now), encoding="utf-8")
    a.count.write_text(str(len(rows)), encoding="ascii")
