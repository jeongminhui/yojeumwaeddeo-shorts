"""장별 Leda 원음의 Whisper 단어 시각(asr.json)과 확정 낭독문을 맞춰 자막 조각의 시작·끝을 잡는다.

python3 -B align.py asr.json  →  timing.json
자막 문구는 낭독문 그대로 쓰고, Whisper 결과는 시각 측정에만 쓴다.
"""
import difflib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHAPTERS = HERE.parent / '대본' / 'chapters.json'
KEEP = re.compile(r'[가-힣A-Za-z0-9]')
MAX = 26  # 자막 한 조각의 공백 포함 최대 글자 수


def chunks(line):
    """낭독문 한 줄을 문장 → 쉼표 단위로 나눠 자막 조각을 만든다."""
    parts = []
    for sentence in re.split(r'(?<=[.?!])\s+', line.strip()):
        if len(sentence) <= MAX:
            parts.append(sentence)
            continue
        pieces = re.split(r'(?<=,)\s+', sentence)
        buf = ''
        for piece in pieces:
            if buf and len(buf) + 1 + len(piece) > MAX:
                parts.append(buf)
                buf = piece
            else:
                buf = (buf + ' ' + piece).strip()
        if buf:
            parts.append(buf)
    return parts


def char_times(words):
    chars, times = [], []
    for start, end, word in words:
        letters = KEEP.findall(word)
        for i, c in enumerate(letters):
            chars.append(c)
            times.append(start + (end - start) * i / max(1, len(letters)))
    return ''.join(chars), times


def align(script_lines, words):
    asr, times = char_times(words)
    items = [c for line in script_lines for c in chunks(line)]
    text, owner = [], []
    for k, item in enumerate(items):
        for c in KEEP.findall(item):
            text.append(c)
            owner.append(k)
    mapping = {}
    matcher = difflib.SequenceMatcher(None, ''.join(text), asr, autojunk=False)
    for a, b, n in matcher.get_matching_blocks():
        for i in range(n):
            mapping[a + i] = times[b + i]
    starts = []
    for k in range(len(items)):
        idx = [i for i, o in enumerate(owner) if o == k]
        hit = [mapping[i] for i in idx if i in mapping]
        starts.append(hit[0] if hit else None)
    # 못 찾은 조각은 앞뒤 사이를 글자 수로 나눈다
    for k, s in enumerate(starts):
        if s is None:
            prev = next((starts[j] for j in range(k - 1, -1, -1) if starts[j] is not None), 0.0)
            starts[k] = prev + 0.5
    last_word_end = words[-1][1]
    out = []
    for k, item in enumerate(items):
        start = 0.0 if k == 0 else starts[k]
        out.append({'text': item, 'start': round(start, 3)})
    return out, round(last_word_end, 3)


def main():
    asr = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    chapters = json.loads(CHAPTERS.read_text(encoding='utf-8'))
    result = {}
    for n, chapter in enumerate(chapters, 1):
        key = f'ch{n:02d}'
        cues, speech_end = align(chapter['script'].splitlines(), asr[key])
        result[key] = {'speech_end': speech_end, 'cues': cues}
        for cue in cues:
            print(key, f"{cue['start']:6.2f}", cue['text'])
    (HERE / 'timing.json').write_text(json.dumps(result, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
