#!/usr/bin/env python3
"""Write timeline.json from the TTS word timings (src/voice/words_v1.json)."""
import json
W = json.load(open('src/voice/words_v1.json'))
def at(word, n=1):
    """start time of the n-th occurrence of word"""
    hits = [x for x in W if x['w'] == word]
    return hits[n - 1]['s']
DUR = 26.1
# captions: (start word, n-th, text)
caps = [
    (('Tourists', 1), "Tourists in **Seoul**"),
    (('just', 1), "just ditched\n**luxury malls**"),
    (('In', 1), "In October,\nforeign visitors"),
    (('spent', 1), "spent **MORE** at"),
    (('Olive', 1), "**Olive Young**,\n**Daiso**"),
    (('and', 1), "and convenience\nstores"),
    (('than', 1), "than at\n**department stores**"),
    (('At', 1), "At **Olive Young**\nalone,"),
    (('a', 1), "a tourist pays"),
    (('every', 1), "every\n**0.9 seconds**"),
    (('topping', 1), "topping\n**₩1 trillion**"),
    (('by', 1), "by **August**"),
    (('Even', 1), "Even\n**Seoul pharmacies**"),
    (('jumped', 1), "jumped **2.5x**"),
    (('with', 1), "travelers buying\n**recovery creams**"),
    (('right', 1), "right after\n**skin clinics**"),
    (('The', 1), "The new\n**Seoul flex**?"),
    (('An', 1), "An **Olive Young**\n**tote**,"),
    (('not', 1), "not a\n**designer bag**"),
]
starts = [max(0.05, at(*w) - 0.06) for w, _ in caps]
captions = []
for i, (w, txt) in enumerate(caps):
    end = starts[i + 1] if i + 1 < len(caps) else DUR
    captions.append({'start': round(starts[i], 3), 'end': round(end, 3), 'text': txt})

g1 = 4.75; g2 = 11.4; g3 = 15.75
media = [
    {'start': 0, 'end': 2.65, 'type': 'clip', 'src': '4650', 'in': 2.0, 'cx': 0.5, 'label': 'Stock footage'},
    {'start': 2.65, 'end': g1, 'type': 'clip', 'src': '39909', 'in': 0.3, 'cx': 0.5, 'label': 'Stock footage'},
    {'start': g1, 'end': 9.6, 'type': 'graphic', 'id': 'g1',
     'bAt': 0.12, 'tagAt': [round(at('Olive') - g1, 2), round(at('Daiso') - g1, 2), round(at('convenience') - g1, 2)],
     'aAt': round(at('department') - g1 - 0.1, 2), 'winAt': round(at('stores', 2) - g1 + 0.25, 2)},
    {'start': 9.6, 'end': g2, 'type': 'clip', 'src': '18264', 'in': 0.3, 'cx': 0.5, 'label': 'Stock footage'},
    {'start': g2, 'end': g3, 'type': 'graphic', 'id': 'g2',
     'tickAt': round(at('every') - g2, 2), 'cntAt': round(at('topping') - g2, 2), 'augAt': round(at('August') - g2, 2)},
    {'start': g3, 'end': 18.6, 'type': 'graphic', 'id': 'g3',
     'aAt': 0.15, 'bAt': round(at('jumped') - g3, 2), 'xAt': round(at('times') - g3, 2)},
    {'start': 18.6, 'end': 20.45, 'type': 'clip', 'src': '50427', 'in': 1.0, 'cx': 0.55, 'label': 'Stock footage'},
    {'start': 20.45, 'end': 22.15, 'type': 'clip', 'src': '52153', 'in': 1.0, 'cx': 0.5, 'label': 'Stock footage'},
    {'start': 22.15, 'end': DUR, 'type': 'clip', 'src': '40176', 'in': 0.0, 'speed': 0.75, 'cx': 0.5, 'label': 'Stock footage'},
]
cuts = [m['start'] for m in media[1:]]
sfx = [{'t': 0.02, 'file': 's3005.mp3', 'gainDb': -12}]
sfx += [{'t': round(c - 0.03, 2), 'file': 's166.mp3', 'gainDb': -15} for c in cuts]
m1 = media[2]; sfx += [{'t': round(g1 + a, 2), 'file': 's2568.mp3', 'gainDb': -13} for a in m1['tagAt']]
sfx += [{'t': round(g1 + m1['winAt'], 2), 'file': 's1133.mp3', 'gainDb': -11}]
m2 = media[4]; sfx += [{'t': round(g2 + m2['tickAt'], 2), 'file': 's2354.mp3', 'gainDb': -12},
                       {'t': round(g2 + m2['augAt'], 2), 'file': 's2364.mp3', 'gainDb': -12}]
m3 = media[5]; sfx += [{'t': round(g3 + m3['xAt'], 2), 'file': 's1133.mp3', 'gainDb': -11}]
tl = {
    'fps': 30, 'duration': DUR,
    'header': {'chip': 'K-SHOPPING', 'kicker': 'Why Tourists Skip', 'titleHTML': 'Luxury Malls in Seoul'},
    'media': media, 'captions': captions,
    'music': {'file': 'm983.mp3', 'offset': 0.49, 'gainDb': -3, 'fadeOut': 0.12,
              'duck': True, 'duckThreshold': 0.1, 'duckRatio': 2},
    'sfx': sorted(sfx, key=lambda s: s['t']),
    'voice': {'file': 'narration_v1.wav', 'gainDb': 2},
}
json.dump(tl, open('timeline.json', 'w'), indent=1, ensure_ascii=False)
for m in media: print(m['start'], m['end'], m.get('src', m.get('id')), {k: v for k, v in m.items() if k.endswith('At')})
