#!/usr/bin/env python3
"""017 B안 내레이션 — 저장된 Leda 설정(기획/새쇼츠/leda.json, Gemini TTS)으로 대본 전체를 한 번에 생성.

AGENTS.md 7: 한국어 대본 AI 영상 자동화는 저장된 Leda 설정을 쓴다.
1) 대본 전체(읽는 대로 적은 문장 9개)를 기획/새쇼츠/make_narration.py의 synthesize()로 생성
2) 앞에 0.25초 무음을 붙여 src/voice/narration_leda.wav 저장(원본 응답은 src/voice/leda_raw.wav)
3) 무음 구간을 찾아 문장 경계 8곳을 고른다(문장 길이 비율로 예상한 위치에 가깝고 긴 쉼 우선)
4) src/voice/cuts.json에 문장별 시작·끝과 1번 문장 안 쉼(hook_split)을 적는다 → make_timeline.py가 읽음
실행: GEMINI_API_KEY 필요(키는 코드·파일에 넣지 않음). python3 make_voice_leda.py [--reuse]
--reuse: API를 다시 부르지 않고 src/voice/leda_raw.wav로 3~4만 다시 한다.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / '기획' / '새쇼츠'))

OUT = Path('src/voice')
LEAD = 0.25
# (화면 자막과 같은 문장, 읽는 대로 적은 낭독 문장)
LINES = [
    ('햄버거 세트 사려고 비 오는 새벽 4시부터 줄을 섰대요.', '햄버거 세트 사려고, 비 오는 새벽 네 시부터 줄을 섰대요.'),
    ('지난 10일 한국에 처음 나온 맥도날드 치이카와 해피밀이에요.', '지난 십일, 한국에 처음 나온 맥도날드 치이카와 해피밀이에요.'),
    ('4,800원 세트에 피규어가 하나씩인데,', '사천팔백 원 세트에 피규어가 하나씩인데,'),
    ('문 열자마자 품절된 매장도 있었어요.', '문 열자마자 품절된 매장도 있었어요.'),
    ('중고로는 장난감만 만 원 넘게 팔리고요.', '중고로는 장난감만 만 원 넘게 팔리고요.'),
    ('8종을 두 번에 나눠 4종씩 파니까,', '여덟 종을 두 번에 나눠 네 종씩 파니까,'),
    ('모으려는 사람들이 첫날 몰린 거죠.', '모으려는 사람들이 첫날 몰린 거죠.'),
    ('남은 4종은 17일에 나와요.', '남은 네 종은 십칠 일에 나와요.'),
    ('여러분은 한정판이면 줄 서서라도 사시나요?', '여러분은 한정판이면, 줄 서서라도 사시나요?'),
]


def dur(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                          '-of', 'csv=p=0', str(f)]).decode())


def silences(f, db=-40, d=0.10):
    log = subprocess.run(['ffmpeg', '-nostats', '-i', str(f), '-af', f'silencedetect=n={db}dB:d={d}', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
    return list(zip(st, en))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    raw = OUT / 'leda_raw.wav'
    if '--reuse' not in sys.argv:
        from make_narration import synthesize
        text = '\n'.join(t for _, t in LINES)
        audio, sec = synthesize(text)
        raw.write_bytes(audio)
        print(f'Leda 생성 {sec:.2f}초')
    total = dur(raw)
    sil = silences(raw)
    speech_start = sil[0][1] if sil and sil[0][0] < 0.05 else 0.0
    speech_end = sil[-1][0] if sil and sil[-1][1] > total - 0.05 else total
    inner = [(a, b) for a, b in sil if a > speech_start + 0.3 and b < speech_end - 0.3]
    # 문장 길이(글자 수) 비율로 경계 예상 위치
    n = [len(re.sub(r'[\s,.?]', '', t)) for _, t in LINES]
    span = speech_end - speech_start
    exp, acc = [], 0
    for k in n[:-1]:
        acc += k
        exp.append(speech_start + span * acc / sum(n))
    # DP: 무음 구간에서 단조 증가하는 8곳 선택 — 예상 위치와의 거리는 벌점, 쉼 길이는 가점
    K, M = len(exp), len(inner)
    if M < K:
        sys.exit(f'문장 경계로 쓸 쉼이 부족합니다({M}곳). 출력 확인 필요')
    INF = 1e9
    cost = [[INF] * (M + 1) for _ in range(K + 1)]
    back = [[None] * (M + 1) for _ in range(K + 1)]
    for j in range(M + 1):
        cost[0][j] = 0
    for k in range(1, K + 1):
        for j in range(k, M + 1):
            a, b = inner[j - 1]
            c = abs((a + b) / 2 - exp[k - 1]) * 1.0 - (b - a) * 3.0
            best = min(range(k - 1, j), key=lambda i: cost[k - 1][i])
            take = cost[k - 1][best] + c
            skip = cost[k][j - 1]
            if take <= skip:
                cost[k][j], back[k][j] = take, ('t', best)
            else:
                cost[k][j], back[k][j] = skip, ('s', j - 1)
    chosen, k, j = [], K, M
    while k > 0:
        kind, i = back[k][j]
        if kind == 't':
            chosen.append(inner[j - 1])
            k, j = k - 1, i
        else:
            j = i
    chosen.reverse()
    starts = [speech_start] + [b for a, b in chosen]
    ends = [a for a, b in chosen] + [speech_end]
    # 1번 문장 안 쉼(첫 쉼표) — 밤거리 → 맥도날드 컷 전환 위치
    # 쉼표 앞 글자 비율로 예상한 위치에 가장 가까운 짧은 쉼(0.06초 이상)을 고른다
    t1 = LINES[0][1]
    ratio = len(re.sub(r'[\s,.?]', '', t1.split(',')[0])) / len(re.sub(r'[\s,.?]', '', t1))
    guess = starts[0] + (ends[0] - starts[0]) * ratio
    in1 = [(a, b) for a, b in silences(raw, d=0.06) if starts[0] + 0.4 < a and b < ends[0] - 0.4]
    hook = min(in1, key=lambda x: abs((x[0] + x[1]) / 2 - guess)) if in1 else None
    hook_split = (hook[1] - 0.05) if hook else guess
    # 앞에 LEAD 무음
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(raw), '-af', f'adelay={int(LEAD * 1000)}:all=1',
                    '-ar', '48000', str(OUT / 'narration_leda.wav')], check=True)
    lines = [dict(i=i + 1, caption=c, tts=t, start=round(LEAD + starts[i], 3), end=round(LEAD + ends[i], 3))
             for i, (c, t) in enumerate(LINES)]
    json.dump(dict(voice='Leda (기획/새쇼츠/leda.json)', file='narration_leda.wav', lead=LEAD,
                   total=round(LEAD + total, 3), hook_split=round(LEAD + hook_split, 3), lines=lines),
              open(OUT / 'cuts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for c in lines:
        print(f"{c['i']} {c['start']:6.2f}~{c['end']:6.2f} ({c['end'] - c['start']:.2f}s) {c['caption']}")
    print('hook_split', round(LEAD + hook_split, 2), '| 전체', round(LEAD + total, 2), '| 쉼 후보', len(inner))


if __name__ == '__main__':
    main()
