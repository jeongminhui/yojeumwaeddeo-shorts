"""Fit Korean text without splitting written words or separated numeric units."""
import re
import unicodedata

CAPTION_WIDTH = 418
LANDSCAPE_CAPTION_WIDTH = 852
MIN_SCALE = .78
OPENING = "([{〈《「『“‘"
CLOSING = ".,!?…:;)]}〉》」』”’%·"
NUMBER = re.compile(r"[0-9０-９](?:천|백|만|억|조)?$")
UNIT = re.compile(r"(?:만원|억원|원|명|개|건|곳|초|분|시간|일|주|달|개월|년|회|편|장|종|배|위|층|만|억|조|퍼센트|뷰|그램|킬로|달러|%|kg|km|cm|mm|mL|ml|g|m|L)(?:[이가은는을를도에와과만의로씩까지부터]*)(?=$|[\s.,!?:…])")


def _break_allowed(left, right):
    return (left[-1] not in OPENING and right[0] not in CLOSING
            and not (NUMBER.search(left) and UNIT.match(right)))


def fit_lines(text, measure, width, *, min_scale=MIN_SCALE):
    """Return one or two intact lines and their shared scale.

    Manual line breaks are kept. For automatic wrapping prefer balanced lines
    that fit at normal size, and never invent a break inside an unspaced word.
    """
    if not 0 < min_scale <= 1 or width <= 0:
        raise ValueError("텍스트 폭과 최소 크기를 확인하세요.")
    for char in text:
        if char != "\n" and unicodedata.category(char) in {"Cc", "Cf", "Zl", "Zp"}:
            raise ValueError(f"화면 문구의 제어 문자 U+{ord(char):04X}를 확인하세요.")
    text = text.strip()
    if not text:
        raise ValueError("빈 화면 문구입니다.")
    rows = tuple(row.strip() for row in text.split("\n"))
    if len(rows) > 2 or not all(rows):
        raise ValueError("화면 문구는 빈 줄 없이 두 줄 이내로 나누세요.")
    scale = lambda rows: min(1, width / max(measure(row) for row in rows))
    if len(rows) == 2:
        if not _break_allowed(*rows):
            raise ValueError("줄바꿈이 괄호·문장부호 또는 숫자와 단위를 갈랐습니다.")
        actual = scale(rows)
    else:
        actual = scale(rows)
        if actual < 1:
            options = []
            for whitespace in re.finditer(r" +", text):
                pair = (text[:whitespace.start()], text[whitespace.end():])
                if not _break_allowed(*pair):
                    continue
                lengths = tuple(measure(line) for line in pair)
                shrunk = min(1, width / max(lengths))
                if shrunk >= min_scale:
                    # A one-word tail is rarely a useful reading chunk.
                    short_tail = len(pair[1].split()) == 1 and len(pair[0].split()) > 1
                    open_phrase = any(pair[0].count(a) > pair[0].count(b) and b in pair[1]
                                      for a, b in zip("([{〈《「『“‘", ")]}〉》」』”’"))
                    options.append((-shrunk, open_phrase, short_tail, abs(lengths[0]-lengths[1]), pair))
            if options:
                best = min(options)
                rows, actual = best[-1], -best[0]
    if actual < min_scale:
        raise ValueError("단어를 쪼개지 않고 읽기 어렵습니다. 문구를 줄이거나 자막 큐를 의미 단위로 나누세요.")
    return rows, actual
