#!/usr/bin/env python3
"""017 B안 AI 내레이션(사용자 요청, 2026-12-14) — edge-tts ko-KR-SunHiNeural, +10%(1.1배 상당).

문장(자막 단위)마다 따로 생성 → 앞뒤 무음 정리 → 문장 사이 GAP초로 이어 붙여 src/voice/narration_tts.wav,
각 문장의 시작·끝을 src/voice/cuts.json에 적는다. make_timeline.py가 이 시점으로 컷·자막을 맞춘다.
실행: <edge-tts가 깔린 python> make_voice_tts.py   (네트워크: speech.platform.bing.com)
"""
import asyncio, json, os, subprocess, sys
try:
    import certifi
    if os.path.exists('/root/.ccr/ca-bundle.crt'):
        certifi.where = lambda: '/root/.ccr/ca-bundle.crt'
except ImportError:
    pass
import edge_tts

VOICE, RATE = 'ko-KR-SunHiNeural', '+10%'
# (자막과 같은 문장, 읽는 대로 적은 TTS 입력, 다음 문장까지 쉼[, 이 문장만 다른 속도])
# 2번 뒤 쉼 0.55초: 치이카와 사진 두 장을 각 2.4초 이상 보여 주려고. 9번은 엔딩 질문 화면 3초 안쪽으로 맞추려고 +16%
LINES = [
    ('햄버거 세트 사려고 비 오는 새벽 4시부터 줄을 섰대요.', '햄버거 세트 사려고, 비 오는 새벽 네 시부터 줄을 섰대요.', 0.30),
    ('지난 10일 한국에 처음 나온 맥도날드 치이카와 해피밀이에요.', '지난 10일, 한국에 처음 나온, 맥도날드 치이카와 해피밀이에요.', 0.55),
    ('4,800원 세트에 피규어가 하나씩인데,', '사천팔백 원 세트에, 피규어가 하나씩인데,', 0.12),
    ('문 열자마자 품절된 매장도 있었어요.', '문 열자마자 품절된 매장도 있었어요.', 0.25),
    ('중고로는 장난감만 만 원 넘게 팔리고요.', '중고로는 장난감만, 만 원 넘게 팔리고요.', 0.25),
    ('8종을 두 번에 나눠 4종씩 파니까,', '여덟 종을 두 번에 나눠, 네 종씩 파니까,', 0.12),
    ('모으려는 사람들이 첫날 몰린 거죠.', '모으려는 사람들이 첫날 몰린 거죠.', 0.25),
    ('남은 4종은 17일에 나와요.', '남은 네 종은, 17일에 나와요.', 0.35),
    ('여러분은 한정판이면 줄 서서라도 사시나요?', '여러분은 한정판이면 줄 서서라도 사시나요?', 0.0, '+16%'),
]
OUT = 'src/voice'
SR = 48000


async def gen(i, text, rate=RATE):
    path = f'{OUT}/tts_{i:02d}.mp3'
    for t in range(4):
        try:
            c = edge_tts.Communicate(text, VOICE, rate=rate, proxy=os.environ.get('HTTPS_PROXY'))
            await c.save(path)
            return path
        except Exception as e:
            print('retry', i, e)
            await asyncio.sleep(2)
    sys.exit(f'TTS 실패: {i}')


def trimmed(path, i):
    """앞뒤 무음(-50dB) 정리. 앞 0.05초·뒤 0.12초 여유, 끝 0.06초 페이드."""
    wav = f'{OUT}/tts_{i:02d}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-ar', str(SR), '-ac', '1',
                    '-af', 'silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.05,'
                           'areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.12,areverse,'
                           'afade=t=in:d=0.02', wav], check=True)
    d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                       '-of', 'csv=p=0', wav]).decode())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-af', f'afade=t=out:st={d - 0.06:.3f}:d=0.06',
                    f'{OUT}/tts_{i:02d}_f.wav'], check=True)
    return f'{OUT}/tts_{i:02d}_f.wav', d


async def main():
    os.makedirs(OUT, exist_ok=True)
    LEAD = 0.25  # 영상 시작 후 첫 말까지
    parts, cuts, t = [], [], LEAD
    for i, (cap, tts, gap, *opt) in enumerate(LINES, 1):
        f, d = trimmed(await gen(i, tts, *(opt or [RATE])), i)
        cuts.append(dict(i=i, caption=cap, tts=tts, start=round(t, 3), end=round(t + d, 3)))
        parts.append((f, gap))
        t += d + gap
    # 이어 붙이기: 앞 LEAD 무음 + 문장 + 쉼
    inputs, chains, labs = [], [], []
    for k, (f, gap) in enumerate(parts):
        inputs += ['-i', f]
        chains.append(f'[{k}:a]apad=pad_dur={gap}[p{k}]')
        labs.append(f'[p{k}]')
    fc = ';'.join(chains) + ';' + ''.join(labs) + f'concat=n={len(parts)}:v=0:a=1,adelay={int(LEAD * 1000)}[a]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', fc, '-map', '[a]',
                    '-ar', str(SR), f'{OUT}/narration_tts.wav'], check=True)
    json.dump(dict(voice=VOICE, rate=RATE, lead=LEAD, total=round(t, 3), lines=cuts),
              open(f'{OUT}/cuts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for c in cuts:
        print(f"{c['i']} {c['start']:6.2f}~{c['end']:6.2f} ({c['end'] - c['start']:.2f}s) {c['caption']}")
    print('total', round(t, 2))

asyncio.run(main())
