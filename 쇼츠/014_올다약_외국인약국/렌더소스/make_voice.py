#!/usr/bin/env python3
"""본인 녹음(m4a) → 문장별로 잘라 쉼·숨소리·끝 잡음 빼고 이어 붙인 뒤 1.1배속(음 높이 유지).

usage: python3 make_voice.py ../녹음/올다약_녹음_261211.m4a
출력: src/voice/narration_v2.wav, src/voice/cuts.json (속도 적용 후 조각·자막 나눔 시점)
말끝 규칙: 10ms 소리 크기가 노이즈 바닥(-50dB)까지 줄어든 지점 + 0.15초, 앞은 0.1초(ㅅ 시작은 0.15초), 끝 0.08초 페이드.

녹음은 원안 2문장 '사상 첫 백화점·면세점 결제액 역전에'로 읽혀 있다(사실 확인에서 걸린 구절).
→ '사상 첫'(원본 7.00~7.58초)과 '면세점'(8.01~8.55초)을 잘라 '백화점 결제액 역전에'로 이었다.
   잇는 곳은 각 소리 사이의 짧은 무음·닫힘 지점(10ms 소리 크기로 찾음), 0.015초 크로스페이드.
"""
import json, math, os, struct, subprocess, sys, wave

SRC = sys.argv[1]
OUT = os.path.join('src', 'voice')
os.makedirs(OUT, exist_ok=True)
SR = 48000
TEMPO = 1.1
GAP = 0.22      # 조각 사이 쉼 (원래 속도 기준)
LEAD = 0.12     # 영상 시작 전 여유

# 조각(원본 녹음 기준 초). auto=True면 말 시작·끝을 소리 크기로 찾고, False면 a·b를 그대로 씀.
# gap: 다음 조각까지 쉼, split: 조각 안 자막 나눔 지점, xf: 다음 조각과 크로스페이드로 붙임
PARTS = [
    dict(a=1.2, b=6.5, split=[2.85, 4.10], pre=0.1),             # 요즘 서울 온 외국인들이 | 명품관 대신 | 올리브영이랑 동네 약국으로 몰려요
    dict(a=7.58, b=8.01, auto=False, xf=True),                   # 백화점 ('사상 첫' 뺌)
    dict(a=8.55, b=12.6, auto=False, endauto=True, split=[9.72]), # 결제액 역전에, | 약국 결제만 2년 새 10배 뛰었거든요 ('면세점' 뺌)
    dict(a=13.1, b=19.35, split=[14.78, 17.34], pre=0.1),        # 해외에선 처방전 필요한 | 여드름 연고·PDRN 재생크림을 | 약국에서 바로 살 수 있어서 그래요
    dict(a=19.9, b=24.3, pre=0.1),                               # 외국인한테 딱 하나 추천한다면 약국템인가요, 올리브영템인가요?
    dict(a=24.4, b=26.3, pre=0.1),                               # 댓글로 알려주세요! (그 뒤 26.1초~ 잡음은 버림)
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


segs = []
for p in PARTS:
    if p.get('auto', True):
        st = onset(p['a'], p['b']) - p.get('pre', 0.1)
        en = min(offset(p['a'], p['b']) + 0.15, p['b'])
    else:
        st = p['a']
        en = min(offset(p['a'], p['b']) + 0.15, p['b']) if p.get('endauto') else p['b']
    segs.append((st, en))

XF = 0.015
cuts, t = [], LEAD
chains, labs = [], []
for k, (p, (st, en)) in enumerate(zip(PARTS, segs)):
    d = en - st
    xf = p.get('xf')
    gap = 0 if xf else GAP
    fin = XF if k > 0 and PARTS[k - 1].get('xf') else 0.02
    fout = XF if xf else 0.08
    chains.append(f"[0:a]atrim={st:.3f}:{en:.3f},asetpts=PTS-STARTPTS,afade=t=in:d={fin},"
                  f"afade=t=out:st={d - fout:.3f}:d={fout}" + (f",apad=pad_dur={gap:.3f}" if gap else '') + f"[p{k}]")
    labs.append(f'[p{k}]')
    cuts.append(dict(start=round(t / TEMPO, 3), end=round((t + d) / TEMPO, 3),
                     splits=[round((t + x - st) / TEMPO, 3) for x in p.get('split', [])],
                     src=[round(st, 2), round(en, 2)]))
    t += d + gap
fc = (f"anullsrc=r={SR}:cl=mono:d={LEAD}[lead];" + ';'.join(chains) + ';[lead]' + ''.join(labs) +
      f"concat=n={len(labs) + 1}:v=0:a=1,atempo={TEMPO}[v]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-filter_complex', fc, '-map', '[v]',
                '-ar', str(SR), os.path.join(OUT, 'narration_v2.wav')], check=True)
os.remove(raw)
json.dump(cuts, open(os.path.join(OUT, 'cuts.json'), 'w'), indent=1)
for c in cuts:
    print(c)
print('total', round(t / TEMPO, 2))
