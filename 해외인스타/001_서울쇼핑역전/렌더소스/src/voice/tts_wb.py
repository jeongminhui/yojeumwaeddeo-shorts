import sys, os, asyncio, json, certifi
certifi.where = lambda: '/root/.ccr/ca-bundle.crt'
import edge_tts
async def one(text, voice, out, rate):
    c = edge_tts.Communicate(text, voice, rate=rate, boundary='WordBoundary', proxy=os.environ.get('HTTPS_PROXY'))
    words = []
    with open(out, 'wb') as f:
        async for ch in c.stream():
            if ch['type'] == 'audio': f.write(ch['data'])
            elif ch['type'] == 'WordBoundary':
                words.append({'w': ch['text'], 's': ch['offset']/1e7, 'e': (ch['offset']+ch['duration'])/1e7})
    json.dump(words, open(out.replace('.mp3', '.json'), 'w'))
async def main():
    voice, rate = sys.argv[1], sys.argv[2]
    lines = open('tts_lines.txt').read().strip().split('\n')
    os.makedirs('wb', exist_ok=True)
    for i, l in enumerate(lines, 1):
        for t in range(4):
            try:
                await one(l, voice, f'wb/l{i}.mp3', rate); break
            except Exception as e:
                print('retry', i, e); await asyncio.sleep(2)
asyncio.run(main())
