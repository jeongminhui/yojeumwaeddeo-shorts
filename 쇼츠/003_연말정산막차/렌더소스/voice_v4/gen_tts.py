#!/usr/bin/env python3
"""v4(생활꿀팁) TTS: 문장 5개를 따로 생성하고 단어 타이밍을 words.json으로 저장.
usage: cd voice_v4 && python3 gen_tts.py +25% +8Hz   (edge-tts 필요, 들어 보기용 음성)"""
import sys, asyncio, json, os, certifi
if os.path.exists('/root/.ccr/ca-bundle.crt'):
    certifi.where = lambda: '/root/.ccr/ca-bundle.crt'   # 프록시 환경
import edge_tts
LINES = [
 "십이월 삼십일일 지나면 올해 공제는 끝납니다. 이천이십육년 기준 연말정산 막차 세 가지, 저장해 두세요.",
 "첫째, 고향사랑기부금! 올해부터 십만 원 넘는 이십만 원까지 공제율이 사십 퍼센트로 올랐어요. 이십만 원 내면 세금 십사만 사천 원에, 답례품 육만 원까지 챙길 수 있거든요.",
 "둘째, 연금저축과 아이알피! 합산 구백만 원까지 세액공제 되는데, 금융사마다 삼십일일 마감 시간이 달라서, 며칠 전엔 넣어야 안전합니다.",
 "셋째, 따로 사는 무주택 주말부부! 서로 다른 시군구에 살면, 올해부턴 부부가 각자 월세 공제를 받을 수 있어요.",
 "지금 저장하고, 여러분은 몇 번부터 챙기실 건가요?",
]
rate, pitch = sys.argv[1], sys.argv[2]
async def main():
    meta = []
    for i, t in enumerate(LINES, 1):
        words, audio = [], bytearray()
        async for ch in edge_tts.Communicate(t, 'ko-KR-SunHiNeural', rate=rate, pitch=pitch, boundary='WordBoundary').stream():
            if ch['type'] == 'audio': audio += ch['data']
            elif ch['type'] == 'WordBoundary':
                words.append({'w': ch['text'], 's': ch['offset']/1e7, 'e': (ch['offset']+ch['duration'])/1e7})
        open(f'v4_{i}.mp3', 'wb').write(audio)
        meta.append({'file': f'v4_{i}.mp3', 'text': t, 'words': words})
    json.dump(meta, open('words.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for m in meta: print(m['file'], round(m['words'][-1]['e'], 2), ' '.join(w['w'] for w in m['words']))
    print('speech total', round(sum(m['words'][-1]['e'] for m in meta), 2))
asyncio.run(main())
