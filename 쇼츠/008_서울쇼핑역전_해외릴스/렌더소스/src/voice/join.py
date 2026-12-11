import json, subprocess, sys
OUT = sys.argv[1]
START, GAP, PRE, POST = 0.12, 0.22, 0.06, 0.20
t = START; words = []; parts = []; inputs = []
for i in range(1, 6):
    w = json.load(open(f'wb/l{i}.json'))
    a = max(0, w[0]['s'] - PRE); b = w[-1]['e'] + POST
    for x in w: words.append({'w': x['w'], 's': round(t + x['s'] - a, 3), 'e': round(t + x['e'] - a, 3), 'line': i})
    inputs += ['-i', f'wb/l{i}.mp3']
    parts.append((i - 1, a, b, t))
    t += (b - a) + GAP
total = t - GAP
fc = []
for k, a, b, st in parts:
    ms = int(round(st * 1000))
    fc.append(f"[{k}:a]aresample=48000,atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=out:st={b-a-0.06:.3f}:d=0.06,adelay={ms}|{ms}[p{k}]")
fc.append(''.join(f'[p{k}]' for k in range(5)) + f"amix=inputs=5:normalize=0,atrim=0:{total+0.05:.3f}[a]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(fc), '-map', '[a]', '-ac', '1', OUT], check=True)
json.dump(words, open('words.json', 'w'), indent=0)
print('total', round(total, 2))
for i in range(1, 6):
    ws = [x for x in words if x['line'] == i]; print(i, ws[0]['s'], ws[-1]['e'])
