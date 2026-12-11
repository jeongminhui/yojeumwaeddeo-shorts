import sys, asyncio, json, certifi
# 사내 프록시 환경에서만 필요: certifi.where = lambda: '/root/.ccr/ca-bundle.crt'
import edge_tts
LINES = [
 "20만 원 내고, 20만 4천 원 돌려받는 법. 12월 31일에 끝나요.",
 "하나, 고향사랑기부. 20만 원 기부하면, 세금 14만 4천 원 덜 내고, 6만 원어치 답례품까지 받아요.",
 "둘, 연금저축, 아이알피. 100만 원 넣으면 16만 5천 원 돌려받는데, 아이알피는 31일 오후에 마감되는 곳이 많아요.",
 "셋, 주말부부는 올해부터 각자 월세 공제돼요. 배우자 주소가 다른 시군구인지 확인하세요.",
 "저장해 두고, 뭐부터 할지 댓글로 남겨 주세요!",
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
        open(f'003_{i}.mp3', 'wb').write(audio)
        meta.append({'file': f'003_{i}.mp3', 'text': t, 'words': words})
    json.dump(meta, open('words.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for m in meta: print(m['file'], [(w['w'], round(w['s'],2)) for w in m['words']], round(m['words'][-1]['e'],2))
asyncio.run(main())
