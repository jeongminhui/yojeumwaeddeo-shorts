"""편별로 한 번 정한 연출을 낭독·편집·완성본 검사에서 함께 쓴다. 시간 단위는 초."""
import json
from math import isfinite
from pathlib import Path

BANDS = {
    "shorts": {"유행": (20, 30), "반전": (30, 45), "서사": (45, 60)},
    "long": {"생활": (180, 300), "전략": (300, 420), "산업": (480, 720)},
}
# 같은 화자 안에서 달라지는 호흡과 몸의 순서. 인용 대사를 반복하지 않는다.
CAST = {
    "왜콩": ("남들도 나처럼 느끼나", "눈이 먼 데서 걸리고 뒤늦게 고개가 기운다", "잠깐 멈추고 의문사 하나만 살린다"),
    "줄리": ("앞에서 뭘 하나", "목이 먼저 빠지고 표를 쥔 발은 자리를 지킨다", "대답을 서두르고 끝에서야 되묻는다"),
    "덥석": ("지금 갖고 싶다", "손은 이미 물건을 낚고 눈은 뒤늦게 별이 된다", "첫마디는 붙이고 변명은 작게 흘린다"),
    "텅이": ("얼마 남았지", "동전이 멎은 뒤에야 몸이 기울고 눈이 내려간다", "한 박자 뒤 힘 빠진 짧은 내림"),
    "딱지": ("어떤 조건이 빠졌지", "돋보기는 멈추고 손끝만 단위로 옮긴다", "앞말을 짧게 받고 단위에서 끊는다"),
    "쟁여": ("다음에도 있을까", "볼부터 숨기고 빈손으로 한 봉지 더 당긴다", "작게 중얼대다 품절 단서에서 빨라진다"),
    "두리": ("저기선 어떻게 쓰지", "남의 손을 따라 하다 거꾸로 든 지구본을 바로잡는다", "낯선 사용법에서 밝아지고 범위는 또렷하게"),
    "뒷북": ("나도 끼고 싶다", "모두 멈춘 뒤 도착해 두 번째 북채를 허공에 멈춘다", "늦게 끼어들고 마지막 말은 삼킨다"),
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def string(obj, key):
    value = obj.get(key)
    require(isinstance(value, str) and value.strip(), f"{key} 문구가 필요합니다.")
    return value.strip()


def seconds(value, name):
    require(type(value) in (int, float) and isfinite(value) and value >= 0, f"{name} 시간 오류")
    return value


def timing(fmt, topic, duration, reason=""):
    require(fmt in BANDS and topic in BANDS[fmt], f"형식과 소재 확인 {fmt} / {topic}")
    require(seconds(duration, "분량") > 0, "분량은 양수여야 합니다.")
    lo, hi = BANDS[fmt][topic]
    status = "권장 안" if lo <= duration <= hi else "별도 판단" if reason.strip() else "길이 근거 확인"
    return f"{topic} {duration:.2f}초 · 권장 {lo}~{hi}초 · {status}" + (f" · {reason}" if reason else "")


def freeform(profile):
    return profile is not None and profile.get("id") == "character-ink@4"


def read_with_profile(path, lock_path=None):
    # Resolve the episode before applying any narrative structure, also in direct scripts.
    if "." in (__package__ or ""):
        from ..style_profile import for_story
    else:
        from style_profile import for_story
    plan = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    require(isinstance(plan, dict), "연출표 객체가 필요합니다.")
    string(plan, "format")
    string(plan, "style")
    profile = for_story(plan, path, Path(lock_path) if lock_path is not None else None)
    validate(plan, profile=profile)
    return plan, profile


def read(path, lock_path=None):
    return read_with_profile(path, lock_path)[0]


def validate(plan, *, profile=None):
    direct = freeform(profile)
    require(isinstance(plan, dict), "연출표 객체가 필요합니다.")
    for key in ("title", "version", "group", "format", "topic", "answer", "limit"):
        string(plan, key)
    if not direct or "why" in plan:
        string(plan, "why")
    require(plan.get("style") in ("실사", "손그림"), "스타일은 실사 또는 손그림입니다.")
    if "exception" in plan:
        string(plan, "exception")
    fmt, topic, total = plan["format"], plan["topic"], plan.get("seconds")
    if direct:
        require(fmt == "shorts" and plan["style"] == "손그림", "편별 작화는 손그림 쇼츠 전용입니다.")
        require(seconds(total, "분량") > 0, "분량은 양수여야 합니다.")
    else:
        timing(fmt, topic, total)
    level = plan.get("level")
    if not direct or "level" in plan:
        require(type(level) is int and 2 <= level <= 5, "질문 단계 확인(2~5).")
    if level == 5:
        for field in ("primary", "comparison", "korea"):
            string(plan, field)
    cues = plan.get("cues")
    require(isinstance(cues, list) and cues, "연출 장면이 필요합니다.")
    last, act, names, actions = -1, 0, set(), set()
    proof, replies = [], set()
    for i, cue in enumerate(cues, 1):
        require(isinstance(cue, dict), f"{i}번 장면 형식")
        at = seconds(cue.get("at"), f"{i}번")
        require(last < at < total, f"{i}번 장면이 역순이거나 영상 밖입니다.")
        if i > 1 and "react" in cues[i - 2]:
            require(cues[i - 2]["react"] < at, f"{i-1}번 반응음이 다음 장면까지 밀렸습니다.")
        last = at
        action = string(cue, "action")
        if not direct:
            n = cue.get("act")
            require(type(n) is int and n in (act, act + 1) and n > 0, f"{i}번 막 순서")
            act = n
            require(action not in actions, f"{i}번 행동 반복")
            actions.add(action)
        elif "act" in cue:
            require(type(cue["act"]) is int and cue["act"] > 0, f"{i}번 막 번호")
        if "say" in cue:
            require(len(string(cue, "say").splitlines()) == 1, "한 장면의 낭독은 한 줄로 입력하세요.")
        if "source" in cue:
            string(cue, "source")
            proof.append(at)
        if "who" in cue:
            name = string(cue, "who")
            if not direct or "tone" in cue:
                require(name in CAST, f"배역 확인 {name}")
            names.add(name)
        if "tone" in cue:
            require("who" in cue and cue["tone"] in ("의심", "놀람", "만족"), f"{i}번 반응음 확인")
            t = seconds(cue.get("react"), "반응음")
            require(at <= t and t + 0.2 <= total, f"{i}번 반응음이 동작 전이거나 끝에서 잘립니다.")
        else:
            require("react" not in cue, f"{i}번 반응음 억양 누락")
        if "reply" in cue:
            j = cue["reply"]
            require(type(j) is int and 1 <= j < i, f"{i}번은 앞선 장면을 받아야 합니다.")
            first = cues[j - 1].get("who")
            require(first and cue.get("who") and first != cue["who"], f"{i}번 상대 배역 확인")
            string(cue, "change")
            if not direct:
                require(not cue.get("say") or cue["say"].strip() != cues[j - 1].get("say", "").strip(),
                        f"{i}번 상대 대사 그대로 반복")
            replies.update((first, cue["who"]))
        else:
            require("change" not in cue, f"{i}번에 받아칠 상대 장면을 지정하세요.")
    if not direct and len(names) > 1:
        require(replies == names, "각 배역이 상대의 말이나 행동을 받아 선택을 바꾸는 지점을 적으세요.")
    if direct:
        require(proof, "근거가 있는 장면에 출처를 남겨 주세요.")
    elif fmt == "shorts":
        require(act == 4 and cues[0]["at"] < 2, "쇼츠는 첫 2초 행동과 4단계 전개를 확인하세요.")
        require(any(3 <= p <= 7 for p in proof), "3~7초에 출처와 함께 단서를 보여 주세요.")
    else:
        require(act == 6 and cues[0]["at"] < 15, "롱폼은 첫 15초 행동과 6막을 확인하세요.")
        require(any(c["act"] == 1 and c["at"] < 30 and "source" in c
                    and isinstance(c.get("new"), str) and c["new"].strip() for c in cues),
                "첫 30초에 본편에서 처음 보여 주는 근거와 출처를 적으세요.")
    # 말 없는 답은 연출표에만 둔다. 연출표 전체가 무언인 경우도 허용한다.
    sounds = [c["react"] for c in cues if "tone" in c]
    require(all(a + .2 <= b for a, b in zip(sounds, sounds[1:])), "반응음 순서와 여백 확인")


def voice(plan, act=None, *, profile=None):
    cues = [c for c in plan["cues"] if "say" in c and (act is None or c.get("act") == act)]
    require(cues, "이 구간은 낭독할 문장이 없습니다.")
    text = "\n".join(c["say"].strip() for c in cues)
    if freeform(profile):
        return text, ""
    directions = ["한 화자의 음색을 유지한다. 인물의 마음은 호흡과 강세로만 구분한다."]
    for i, c in enumerate(cues, 1):
        if c.get("who") in CAST:
            directions.append(f"{i}번째 줄은 {CAST[c['who']][2]}.")
    return text, " ".join(directions)


def duration_label(plan, duration, profile=None):
    if freeform(profile):
        return f"{plan['topic']} {duration:.2f}초"
    return timing(plan["format"], plan["topic"], duration, plan.get("exception", ""))


def sheet(plan, *, profile=None):
    lines = [duration_label(plan, plan["seconds"], profile), plan["title"]]
    if "why" in plan:
        lines.append(f"길이 근거 · {plan['why']}")
    lines.extend([f"답 · {plan['answer']}", f"해석의 한계 · {plan['limit']}"])
    if plan.get("level") == 5:
        lines.extend(plan[k] for k in ("primary", "comparison", "korea"))
    for i, cue in enumerate(plan["cues"], 1):
        name = cue.get("who", "장면")
        section = f"{cue['act']}막 / " if "act" in cue else ""
        lines.append(f"{i} / {section}{cue['at']:g}초 / {name} · {cue['action']}")
        if not freeform(profile) and name in CAST:
            goal, move, line = CAST[name]
            lines.append(f"  {goal} → {move}" + (f" · {line}" if "say" in cue else " · 무언"))
        if "reply" in cue:
            lines.append(f"  {cue['reply']}번을 받아 → {cue['change']}")
        if "tone" in cue:
            lines.append(f"  해설 비우기 {cue['react']:g}초 · {cue['tone']}")
        for key in ("say", "source", "new"):
            if key in cue:
                lines.append("  " + cue[key])
    return "\n".join(lines)


def track(plan, fps=15):
    """기존 손그림 음향 엔진이 읽는 (그림, 이름, 억양)."""
    return [(round(c["react"] * fps), c["who"], c["tone"]) for c in plan["cues"] if "tone" in c]


def bind(plan, frames, beats, reactions, *, optional_reactions=False, profile=None):
    """완성 쇼츠에서 연출표의 핵심 행동과 실제 그린 구간, 반응음을 대조한다."""
    validate(plan, profile=profile)
    require(plan["format"] == "shorts", "세로 렌더러에는 쇼츠 연출표를 지정하세요.")
    require(round(plan["seconds"] * 15) == frames, "녹음·편집 뒤 연출표의 초를 맞춰 주세요.")
    expected = track(plan)
    require(all(a[0] + 3 <= b[0] for a, b in zip(expected, expected[1:]))
            and all(i <= frames - 3 for i, *_ in expected), "반응음이 겹치거나 잘립니다.")
    require((freeform(profile) or optional_reactions or len(expected) >= 2) and expected == list(map(tuple, reactions)),
            "배역별 반응음과 시점 불일치")
    if freeform(profile):
        return  # The original draw.py has no prescribed acting triples.
    for cue in plan["cues"]:
        if "who" not in cue:
            continue
        i = round(cue["at"] * 15)
        require(any(a <= i <= b for a, _, b, *_ in beats), f"{i}번 그림에 계획한 연기가 없습니다.")
