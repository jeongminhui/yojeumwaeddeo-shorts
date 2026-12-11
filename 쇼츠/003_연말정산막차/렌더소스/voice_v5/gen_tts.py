#!/usr/bin/env python3
"""v5(원안) TTS: 문장 5개를 따로 생성하고 단어 타이밍을 words.json으로 저장.
usage: cd voice_v4 && python3 gen_tts.py +25% +8Hz   (edge-tts 필요, 들어 보기용 음성)"""
import sys, asyncio, json, os, certifi
if os.path.exists('/root/.ccr/ca-bundle.crt'):
    certifi.where = lambda: '/root/.ccr/ca-bundle.crt'   # 프록시 환경
import edge_tts
LINES = [
 "십이월 삼십일일 지나면 이십만 원 그냥 날립니다. 연말정산 막차 딱 세 가지만 저장해 두세요.",
 "첫째, 고향사랑기부금! 올해부터 십만 원 초과, 이십만 원 이하 구간 공제율이 사십 퍼센트로 뛰어서, 이십만 원 내면 세액공제 십사만 사천 원에 답례품 육만 원까지, 사실상 공짜예요.",
 "둘째, 연금저축, 아이알피. 합산 구백만 원까지 세액공제 되는데, 금융사마다 삼십일일 마감 시간이 달라서, 며칠 전엔 넣어야 안전합니다.",
 "셋째, 주말부부 등 다른 시군구에 따로 사는 무주택 맞벌이도, 올해부터 각각 월세 공제 가능해요!",
 "지금 바로 저장해 두고, 삼십일일 전에 꼭 챙기세요.",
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
        open(f'v5_{i}.mp3', 'wb').write(audio)
        meta.append({'file': f'v5_{i}.mp3', 'text': t, 'words': words})
    json.dump(meta, open('words.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for m in meta: print(m['file'], round(m['words'][-1]['e'], 2), ' '.join(w['w'] for w in m['words']))
    print('speech total', round(sum(m['words'][-1]['e'] for m in meta), 2))
asyncio.run(main())
