#!/usr/bin/env python3
"""본인 녹음(m4a) → 문장별로 잘라 쉼·숨소리 빼고 이어 붙인 뒤 1.1배속(음 높이 유지).

usage: python3 make_voice.py ../녹음/닭한마리칼국수_녹음_261211.m4a
출력: src/voice/narration_v2.wav, src/voice/cuts.json (속도 적용 후 문장·자막 나눔 시점)
말끝 규칙: 10ms 소리 크기가 노이즈 바닥(-50dB)까지 줄어든 지점 + 0.15초, 앞은 0.1초(ㅅ 시작은 0.15초), 끝 0.08초 페이드.
"""
import json, math, os, struct, subprocess, sys, wave

SRC = sys.argv[1]
OUT = os.path.join('src', 'voice')
os.makedirs(OUT, exist_ok=True)
SR = 48000
TEMPO = 1.1
GAP = 0.22      # 문장 사이 쉼 (원래 속도 기준)
LEAD = 0.12     # 영상 시작 전 여유

# 문장별 대략 구간(초, 원본 녹음 기준)과 문장 안 자막 나눔 지점
SENT = [
    dict(a=1.3, b=5.2, split=[2.86], pre=0.1),    # 외국인들이 한국에서 | 매운 불닭만 쓸어갈 줄 아셨죠?
    dict(a=5.3, b=9.2, split=[6.48], pre=0.15),   # 서울역 마트에서 | 넉 달째 라면 일등은 따로 있습니다
    dict(a=9.3, b=12.6, split=[], pre=0.1),       # 오뚜기 동대문식 닭한마리 칼국수인데요
    dict(a=12.7, b=17.2, split=[], pre=0.15),     # 칠 월 출시 후 다섯 달 만에 사백만 개 넘게 팔렸습니다
    dict(a=17.3, b=22.95, split=[20.3], pre=0.1), # 진한 닭육수와 마늘·후추 향에 | 시식한 관광객들이 바로 집어 간다네요
    dict(a=23.6, b=28.5, split=[], pre=0.1),      # 외국인 친구한텐 불닭과 닭한마리 칼국수 중 뭘 추천하실래요?
]

raw = os.path.join(OUT, 'rec_48k.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-ac', '1', '-ar', str(SR), raw], check=True)
w = wave.open(raw)
n = w.getnframes()
data = struct.unpack('<%dh' % n, w.readframes(n))
hop = SR // 100
env = []
for i in range(0, n, hop):
    seg = data[i:i + hop]
    env.append(20 * math.log10(math.sqrt(sum(x * x for x in seg) / max(1, len(seg))) / 32768 + 1e-9))


def onset(a, b):
    for k in range(int(a * 100), int(b * 100)):
        if env[k] > -40:
            return k / 100
    raise ValueError(a)


def offset(a, b):
    k = int(b * 100)
    while k > a * 100 and env[k] < -45:
        k -= 1
    while k < len(env) - 1 and env[k] > -50 and k < b * 100:
        k += 1
    return k / 100


parts, cuts, t = [], [], LEAD
for s in SENT:
    st = onset(s['a'], s['b']) - s['pre']
    en = min(offset(s['a'], s['b']) + 0.15, s['b'])
    parts.append((st, en))
    cuts.append(dict(start=round(t / TEMPO, 3), end=round((t + en - st) / TEMPO, 3),
                     splits=[round((t + x - st) / TEMPO, 3) for x in s['split']],
                     src=[round(st, 2), round(en, 2)]))
    t += en - st + GAP

inputs, chains, labs = [], [], []
for k, (st, en) in enumerate(parts):
    d = en - st
    chains.append(f"[0:a]atrim={st:.3f}:{en:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,"
                  f"afade=t=out:st={d - 0.08:.3f}:d=0.08,apad=pad_dur={GAP:.3f}[p{k}]")
    labs.append(f'[p{k}]')
fc = (f"anullsrc=r={SR}:cl=mono:d={LEAD}[lead];" + ';'.join(chains) + ';[lead]' + ''.join(labs) +
      f"concat=n={len(labs) + 1}:v=0:a=1,atempo={TEMPO}[v]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-filter_complex', fc, '-map', '[v]',
                '-ar', str(SR), os.path.join(OUT, 'narration_v2.wav')], check=True)
os.remove(raw)
json.dump(cuts, open(os.path.join(OUT, 'cuts.json'), 'w'), indent=1)
for c in cuts:
    print(c)
print('total', round(t / TEMPO, 2))
