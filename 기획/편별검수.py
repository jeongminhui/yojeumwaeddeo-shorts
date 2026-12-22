"""저장소 루트에서 python3 -B 기획/편별검수.py. 편집 완료 후 실제 산출물을 대조한다."""
from pathlib import Path
from hashlib import sha256
import json
import re

from 대본검사 import CAUSE, read_text

ROOT = Path(__file__).resolve().parents[1]
SCOPE = {
    "023": ("GS25 외국인 매출", "북미", "중화권", "35%", "2026년 11월"),
    "024": ("판매 게시가", "26만~32만 원", "SX-RARE"),
    "025": ("CU 플래터 매출", "전체", "2026년 1~11월", "652.6%", "7.5배"),
    "026": ("기타 참치캔", "미국", "2026년 1~11월", "전년 동기", "141.1%"),
    "L02": ("가상", "210잔", "230잔", "500원", "고정비 20만 원", "가정"),
}
UNSUPPORTED = {
    "023": r"35\s*%|객단가|1인당|라떼가 매출",
    "024": r"차익|되팔|이익|수익|팔렸|거래가",
    "025": r"치즈 플래터 매출|7\.5배\s*(?:증가|늘|상승)",
    "026": r"(?:141|수출량|수출액|수출 급증|매출)",
    "L02": r"무조건|순이익|실제 이익|항상",
}


def validated_title(ep, title):
    if not title.strip() or len(title) > 100 or CAUSE.search(title) or re.search(UNSUPPORTED[ep], title):
        raise ValueError(f"{ep} 제목 범위를 출처와 대조하세요. {title}")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(ep):
    long = ep == "L02"
    version = "v3" if long else "v2"
    home, = (ROOT / ("롱폼" if long else "쇼츠")).glob(ep + "_*")
    folder = home / "언어/ko-KR"
    name = ("L02_Coffee" if long else ep) + "_ko-KR_" + version
    movie = folder / "영상" / (name + ".mp4")
    report = load(folder / f"편집/검증_{version}.json")
    target = load(folder / f"게시/youtube_{version}.json")
    tl = load(folder / f"편집/timeline_{version}.json")
    assert sha256(movie.read_bytes()).hexdigest() == report["sha256"] == target["sha256"], ep
    # 업로드 직후 기록은 비공개(private) 또는 일부공개(unlisted, 고정댓글 사전 고정용)일 수 있다. 공개 전환은 별도 기록이다.
    assert target["privacy"] in ("private", "unlisted") and target["target"] in ("private", "unlisted", "public") and target["locale"] == "ko-KR"
    assert target["channel_id"] == "UCj7OIquSSLtTcwTVxcYHyNw"
    assert target["syntheticMedia"] is False and target["synthetic"] is False and target["madeForKids"] is False
    assert (folder / "게시" / target["file"]).resolve() == movie.resolve()
    assert report["opening"]["decoded"] == 210 and min(report["opening"]["rms_dBFS"]) > -48
    assert (folder / f"미리보기/첫7초_{version}.jpg").stat().st_size > 10000
    validated_title(ep, target["title"])
    assert all(word in target["description"] for word in SCOPE[ep]), ep
    srt = (folder / f"자막/{ep}_ko-KR_{version}.srt").read_text(encoding="utf-8").strip()
    subs = [x.splitlines()[2] for x in re.split(r"\n\s*\n", srt)]
    if long:
        assert len(tl["chapters"]) == 6 and tl["cues"][0]["id"] == 105
        assert [x["caption"] for x in tl["cues"]] == subs
        assert "오늘도 따뜻한 거죠?" in subs
        assert sum(c["frames"] for c in tl["cues"]) == int(report["streams"][0]["nb_frames"])
        marks = [int(m)*60 + int(s) for m, s in re.findall(r"(?m)^(\d+):(\d+)", target["description"])]
        assert marks == [int(x["time"]) for x in tl["chapters"]]
    else:
        scene = load(ROOT / f"tools/renewal/{ep}.json")
        plan = load(folder / "편집/plan.json")
        narrator = folder / "내레이션"
        recording = load(narrator / f"{ep}-1.json")["script"]
        assert recording == load(narrator / "Leda.json")["script"] == read_text(narrator / "낭독문.txt")
        assert recording == read_text(folder / "대본/낭독문_v2.txt") == read_text(folder / "대본/대본_업로드세트.md")
        assert recording == " ".join(row[0] for row in plan[5])
        assert subs == [c["text"] for c in tl["captions"]] == "|".join(row[1] for row in plan[5]).split("|")
        assert len(tl["shots"]) == len(plan[5]) and tl["shots"][1]["at"] < 7
        assert plan[3] == scene["t"] == target["title"]
        assert plan[6] == scene["desc"] and target["description"].startswith(plan[6])
        assert target["description"] in (folder / "업로드가이드.md").read_text(encoding="utf-8")
        assert all(link in target["description"] for link in plan[8])
        assert all(s["end"]-s["at"] >= 1.5 for s in tl["shots"] if s["info"])
    print(ep, version, report["format"]["duration"], "초", len(subs), "자막", report["sha256"])


if __name__ == "__main__":
    for code in SCOPE:
        check(code)
