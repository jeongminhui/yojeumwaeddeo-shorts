"""녹음 전 낭독문을 읽고 제작 지침과 어긋날 수 있는 곳을 표시한다. 원본은 바꾸지 않는다.

python3 -B 기획/대본검사.py 쇼츠/026_카디비고추참치/언어/ko-KR/내레이션/낭독문.txt
python3 -B 기획/대본검사.py 낭독문.txt --title "카디비가 고추참치를 김에 싸 먹은 방법, 우리 집에도 다 있네"
python3 -B 기획/대본검사.py 본편.txt --format long
종료 코드 0은 검사 완료(경고 포함), 1은 --strict에서 경고가 있을 때, 2는 입력 오류다.

경고는 판단용이다. 맥락상 맞는 문장이면 고치지 않고 그대로 둔다.
"""
import argparse
import importlib.util
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import story_v1 as story
NUMBER_CAP = 2  # 소리로 읽는 대비 숫자, 프로젝트지침 '숫자 상한'
LONG_NUMBER_CAP = 12  # 롱폼 전체에서 소리로 읽는 대비 숫자, 롱폼/README '롱폼 7가지 기준'

# 초는 연출표의 권장 범위. 아래는 쇼츠 낭독의 밀도 상한으로 독립 적용한다.
SHORT_BUDGET = {"유행": (230, 9), "반전": (330, 13), "서사": (430, 17)}
HOOK_CAP = 32
SENTENCE_HANGUL_CAP = 38
CONNECTOR_CAP = 3
CONNECTORS = re.compile(r"(?<![가-힣])(?:사실|그런데|그래서|그러니까|실제로|게다가|즉|결국)(?![가-힣])")

TIME_UNITS = ("개월", "시간", "년", "월", "일", "주", "달", "시", "분", "초")
AMOUNT_UNITS = ("퍼센트", "프로", "달러", "위안", "유로", "군데", "번째", "%", "배", "억", "만", "천",
                "원", "엔", "개", "명", "위", "장", "잔", "곳", "뷰", "회", "건", "톤", "kg", "km",
                "평", "대", "종", "팀", "살", "L", "m")
UNIT = "|".join(sorted(TIME_UNITS + AMOUNT_UNITS, key=len, reverse=True))
NATIVE = "두|세|네|다섯|여섯|일곱|여덟|아홉|열|스물|서른|마흔|쉰|예순|일흔|여든|아흔"
# 단위 뒤에는 조사만 허용한다(“아흔 개나”, “오천 원짜리”는 세고 “천천히”, “세 배우”는 세지 않는다).
AFTER = (r"(?:(?![가-힣])|(?=대(?:에|로|부|가|는|였|인|$|\s)|짜리|째|씩|가량|쯤|정도|이상|이하|까지|부터|이나|한테|으로|입니다|에서|이에요|예요|이죠|이었|였"
         r"|이|가|은|는|을|를|에|의|도|나|로|과|와|죠|요|만))")
DIGITS = "영공일이삼사오육칠팔구"
SINO = rf"[{DIGITS}]*[십백천만억][{DIGITS}십백천만억]*(?:[ \t]+[{DIGITS}십백천만억]+)*"
FRACTION = rf"(?:[ \t]*점[ \t]*[{DIGITS}]+)"
KOREAN = rf"(?:{SINO}|[{DIGITS}])(?:{FRACTION})?"
COUNT_WORD = rf"(?:{NATIVE})(?:\s?(?:하나|한|두|세|네|다섯|여섯|일곱|여덟|아홉))?"
BAD_PRICE = re.compile(rf"(?<![가-힣])({COUNT_WORD})\s?(천|만|억)\s?원")
CAUSE = re.compile(r"(?:때문에|하나로|덕분에|효과로|터지면서).{0,65}(?:매출|수출|증가|판매|급등|폭증|배)")
NUMBER = re.compile(
    rf"(?<![A-Za-z\d])\d[\d,]*(?:\.\d+)?(?:\s?(?:천|만|억)(?=\s?(?:원|달러|명|개|장|회)))?(?:\s?(?:{UNIT}))?"
    rf"|(?<![가-힣]){KOREAN}여?\s?(?:{UNIT}){AFTER}"
    rf"|(?<![가-힣]){COUNT_WORD}\s?(?:[천만억]\s?원|퍼센트|프로|배(?:\s반)?|개|명|잔|곳|장|달|살|시간|군데|번째|종){AFTER}")
NUMERAL_UNITS = ("만", "억", "천")  # 같은 수를 단위 유무로 두 번 세지 않도록 남겨 두는 단위
MISHEAR = re.compile(r"(?<![가-힣])(?:쉰|예순|일흔|여든|아흔)")

COUNT = r"(?:\d+|두|세|네|다섯|여섯|일곱|여덟|아홉|열)\s?가지"
LIST_HEAD = re.compile(rf"{COUNT}|정리|체크리스트")  # 제목·첫 문장
LIST_BODY = re.compile(rf"(?:이유|비결|방법|포인트|특징|팁)[은는이가]?\s?(?:딱\s?)?{COUNT}|총정리|체크리스트")
PRESS = [
    (re.compile(r"에\s?따르면"), "“~에 따르면”"),
    (re.compile(r"(?:으로|로)\s?나타났"), "“~로 나타났다”"),
    (re.compile(r"시사(?:한다|합니다|하는)"), "“~를 시사한다”"),
    (re.compile(r"(?:것으로|걸로)\s?(?:알려졌|집계됐|조사됐|전해졌)"), "“~것으로 알려졌다”"),
    (re.compile(r"밝혔(?:다|습니다)"), "“밝혔다”"),
    (re.compile(r"전망(?:이다|입니다)"), "“~할 전망이다”"),
    (re.compile(r"(?:씨앗|발판|청신호|신호탄|원동력)이\s?되고\s?있"), "“~의 씨앗이 되고 있다”식 교훈형 결말"),
]
SURVEY = re.compile(r"🅰|🅱|(?<![A-Za-z])A\s?(?:/|vs\.?|VS|대)\s?B(?![A-Za-z])|A냐\s?B냐|투표"
                    r"|댓글로\s?(?:골라|투표|알려)")
# 롱폼 L01·L02 진단(2026-12-15): 가상 설정과 조사 과정 설명이 실제 장면을 밀어냈다.
FICTION = re.compile(r"가상(?:의|으로)?\s?(?:매장|가게|카페|인물|손님|사례|장부)|상상(?:해\s?(?:보|봐|본)|한\s?(?:장면|가게))"
                     r"|계산을\s?위해\s?만든|지어낸")
PROCESS = re.compile(r"자료를\s?(?:보면|읽|찾아|살펴)|후기를\s?(?:읽어|살펴)|(?:두|세)\s?관점|검색해\s?보(?:면|니)")
EMPTY_QUESTION = re.compile(r"여러분\s?(?:의\s?)?생각은|어떻게\s?생각하(?:세요|시나요|시죠)")


def sentences(text):
    parts = re.split(r"(?<=[.?!…])\s+|\n+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def numbers(text):
    """소리로 읽는 숫자를 대비 숫자와 시점 표현으로 나눈다. 같은 표현은 한 번만 센다."""
    amount, time, seen = [], [], set()
    for match in NUMBER.finditer(text):
        token = match.group().strip()
        unit = re.search(rf"(?:{UNIT})$", token)
        target = time if unit and unit.group() in TIME_UNITS else amount
        core = token[:unit.start()] if unit and unit.group() not in NUMERAL_UNITS else token
        kind = unit.group() if unit and unit.group() not in NUMERAL_UNITS else ""
        value = re.sub(r"[\s,]", "", core)
        if not kind and any(prior == value for _, prior in seen):
            continue
        key = (kind, value)
        if key not in seen:
            seen.add(key)
            target.append(token)
    return amount, time


def inspect_script(text, fmt="shorts", title=None, *, topic=None, duration=None, reason=""):
    if fmt not in ("shorts", "long"):
        raise ValueError("--format은 shorts 또는 long입니다.")
    text = text.strip()
    if not text:
        raise ValueError("낭독문이 비어 있습니다.")
    lines, warn = [], []
    chars = len(re.sub(r"\s", "", text))
    lines.append(f"분량: 공백 제외 {chars}자 · 편집 시간은 원음과 무언 반응을 포함해 결정")
    if topic is None:
        if duration is not None:
            raise ValueError("--seconds에는 --topic을 함께 지정하세요.")
        lines.append("소재별 참고(초) " + " / ".join(
            f"{name} {a}~{b}" for name, (a, b) in story.BANDS[fmt].items()))
    elif topic not in story.BANDS[fmt]:
        raise ValueError("형식과 소재를 확인하세요.")
    elif duration is None:
        lo, hi = story.BANDS[fmt][topic]
        lines.append(f"{topic} 권장 {lo}~{hi}초 · 아직 실측 전")
    else:
        lines.append(story.timing(fmt, topic, duration, reason))

    amount, time = numbers(text)
    lines.append(f"읽는 대비 숫자 {len(amount)}개: " + (", ".join(amount) or "없음")
                 + (f" (상한 {NUMBER_CAP}개)" if fmt == "shorts" else ""))
    if time:
        lines.append("시점 표현(상한에서 제외): " + ", ".join(time))
    if fmt == "shorts" and len(amount) > NUMBER_CAP:
        warn.append(f"소리로 읽는 대비 숫자가 {len(amount)}개입니다. {NUMBER_CAP}개를 넘는 숫자는 화면·자막으로 옮깁니다.")
    if fmt == "long" and len(amount) > LONG_NUMBER_CAP:
        warn.append(f"롱폼에서 소리로 읽는 대비 숫자가 {len(amount)}개입니다. 막마다 1~2개(전체 {LONG_NUMBER_CAP}개 안팎)만 "
                    "말하고 나머지는 체감 비유나 그래픽 화면으로 옮깁니다.")

    for match in BAD_PRICE.finditer(text):
        example = " ‘삼십만 원’으로 읽습니다." if match.group(1, 2) == ("서른", "만") else ""
        warn.append(f"금액 발음 ‘{match.group()}’을 확인하세요.{example}")
    if re.search(r"(?:퍼센트|프로|%)[^.?!]{0,25}(?:늘|증가|올)[^.?!]*[.?!]\s*[^.?!]{0,18}배", text):
        warn.append("증가율과 배수를 연달아 읽습니다. 같은 지표라면 하나만 말하세요.")
    if title and CAUSE.search(title):
        warn.append("제목의 인과 표현에 별도 근거가 있는지 확인하세요.")

    found = sentences(text)
    if fmt == "shorts":
        char_cap, sentence_cap = SHORT_BUDGET[topic or "유행"]
        if chars > char_cap:
            warn.append(f"쇼츠 낭독이 {chars}자입니다. {topic or '유행'} 상한은 {char_cap}자입니다.")
        if len(found) > sentence_cap:
            warn.append(f"쇼츠 낭독이 {len(found)}문장입니다. {topic or '유행'} 상한은 {sentence_cap}문장입니다.")
        if len(re.sub(r"\s", "", found[0])) > HOOK_CAP:
            warn.append(f"첫 훅은 공백 제외 {HOOK_CAP}자 이내로 다듬습니다.")
        count = len(CONNECTORS.findall(text))
        if count > CONNECTOR_CAP:
            warn.append(f"설명 접속어가 {count}회입니다. {CONNECTOR_CAP}회 이하로 줄입니다.")
    heads = [("제목", title)] if title else []
    heads.append(("첫 문장", found[0]))
    for name, value in heads:
        if LIST_HEAD.search(value):
            warn.append(f"{name}이 목록형입니다(“정리”·“N가지”): {value}")
    for i, sentence in enumerate(found, 1):
        if fmt == "shorts" and len(re.findall("[가-힣]", sentence)) > SENTENCE_HANGUL_CAP:
            warn.append(f"{i}번째 문장은 한글 {SENTENCE_HANGUL_CAP}자 이내로 나눕니다.")
        if CAUSE.search(sentence):
            warn.append(f"{i}번째 문장에 인과 표현이 있습니다. 원인을 입증하는 별도 근거를 확인하세요.")
        if i > 1 and LIST_BODY.search(sentence):
            warn.append(f"{i}번째 문장에 목록형 표현: {sentence}")
        for pattern, label in PRESS:
            if pattern.search(sentence):
                warn.append(f"{i}번째 문장에 보도자료식 표현 {label}: {sentence}")
        if re.search(r"(?<!니)다[.!]?$", sentence):
            warn.append(f"{i}번째 문장이 보고서식 “~다.”로 끝납니다: {sentence}")
        if SURVEY.search(sentence):
            warn.append(f"{i}번째 문장에 설문형 A/B·댓글 요청 흔적: {sentence}")
        if fmt == "long" and FICTION.search(sentence):
            warn.append(f"{i}번째 문장이 가상 설정입니다. 롱폼은 실제 장소·제품·사람으로 엽니다: {sentence}")
        if fmt == "long" and PROCESS.search(sentence):
            warn.append(f"{i}번째 문장이 조사 과정을 설명합니다. 찾은 결과와 장면을 바로 말합니다: {sentence}")
        if EMPTY_QUESTION.search(sentence):
            warn.append(f"{i}번째 문장이 빈 질문입니다. 영상 속 장면을 콕 집어 묻습니다: {sentence}")

    for word in dict.fromkeys(MISHEAR.findall(text)):
        lines.append(f"[청취] ‘{word}’ — 생성 후 들어 보고 다른 수로 들리면 화면에 숫자를 크게 둡니다.")
    lines.extend(f"[주의] {w}" for w in warn)
    lines.append("마무리: " + ("목소리 질문형" if found[-1].endswith("?") else "여운형(서술로 닫음)"))
    return lines


def read_text(path):
    """tools/narrate.py와 같은 방식으로 .txt 또는 업로드세트 .md의 낭독 영역을 읽는다."""
    narrate = Path(__file__).resolve().parents[1] / "tools" / "narrate.py"
    spec = importlib.util.spec_from_file_location("narrate", narrate)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.read_script(path)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("script", type=Path, help="낭독문 .txt, 업로드세트 .md 또는 연출표 .json")
    parser.add_argument("--format", choices=tuple(story.BANDS))
    parser.add_argument("--topic", choices=[t for group in story.BANDS.values() for t in group])
    parser.add_argument("--seconds", type=float, help="무언 연기를 포함한 편집 시간(초)")
    parser.add_argument("--style-lock", type=Path, help="연출표와 같은 편의 스타일 잠금")
    parser.add_argument("--title", help="유튜브 제목 후보(목록형 여부 확인)")
    parser.add_argument("--strict", action="store_true", help="경고가 있으면 종료 코드 1")
    args = parser.parse_args(argv)
    try:
        if args.script.suffix.lower() == ".json":
            if any(v is not None for v in (args.format, args.topic, args.seconds)):
                parser.error("형식·소재·시간은 연출표에서 읽습니다.")
            plan, profile = story.read_with_profile(args.script, args.style_lock)
            if story.freeform(profile):
                # Check the facts and pronunciation without imposing a writing template.
                title = args.title or plan["title"]
                text = " ".join(c["say"] for c in plan["cues"] if "say" in c)
                print(story.duration_label(plan, plan["seconds"], profile))
                issues = [f"금액 발음 ‘{m.group()}’ 확인" for m in BAD_PRICE.finditer(text)]
                if CAUSE.search(title) or any(CAUSE.search(c.get("say", "")) for c in plan["cues"]):
                    issues.append("인과 표현의 근거 확인")
                for issue in issues:
                    print("[주의]", issue)
                return int(args.strict and bool(issues))
            script, _ = story.voice(plan)
            report = inspect_script(script, plan["format"], args.title or plan["title"],
                                    topic=plan["topic"], duration=plan["seconds"],
                                    reason=plan.get("exception", ""))
        else:
            if args.style_lock:
                parser.error("--style-lock에는 연출표 JSON이 필요합니다.")
            report = inspect_script(read_text(args.script), args.format or "shorts", args.title,
                                    topic=args.topic, duration=args.seconds)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print("\n".join(report))
    return 1 if args.strict and any(line.startswith("[주의]") for line in report) else 0


if __name__ == "__main__":
    sys.exit(main())
