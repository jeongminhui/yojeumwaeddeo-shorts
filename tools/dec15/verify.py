"""Check signed-off delivery files against metadata without using external services."""
from pathlib import Path
import hashlib,json,subprocess
catalogue=Path('기획/제작게시_023-027_L03-L04.json')
entries=json.loads(catalogue.read_text())['episodes']
assert len(entries)==7 and len({x['episode'] for x in entries})==7
links=set()
for item in entries:
    ep=item['episode']
    p=Path(item['file'])
    base=p.parent.parent
    assert p.is_file() and p.stat().st_size>1_000_000
    info=json.loads((base/'편집/검증_v1.json').read_text())
    pub=json.loads((base/'게시/youtube_v1.json').read_text())
    tl=json.loads((base/'편집/timeline_v1.json').read_text())
    assert item['sha256']==info['sha256']==pub['sha256']==hashlib.sha256(p.read_bytes()).hexdigest(),ep
    assert item['video_id']==pub['video_id'] and item['url']==pub['video_url']
    if pub['video_id']:
        assert pub['video_id'] not in links and pub['visibility']==item['visibility']=='private'
        links.add(pub['video_id'])
    media=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams']
    video,audio=media
    long=item['format']=='long'
    assert (video['width'],video['height'])==((1920,1080) if long else (1080,1920))
    assert video['avg_frame_rate']=='30/1' and audio['codec_name']=='aac'
    dur=float(video['duration'])
    assert abs(dur-float(audio['duration']))<.1
    assert (180<dur<360 if long else 20<dur<35)
    if long:assert (base/'미리보기/thumbnail_v1.jpg').is_file()
    assert len(list((base/'내레이션').glob('*.wav')))==(4 if long else 1)
    assert (base/'미리보기/storyboard_v1.jpg').is_file()
    assert (base/'대본/낭독문_v1.txt').is_file()
    captions=(base/'자막'/f'{ep}_ko-KR_v1.srt').read_text()
    assert all(c['text'] in captions for c in tl['captions'])
    for seq in (tl['captions'],tl['shots']):
        assert seq[0]['at']==0 and abs(seq[-1]['end']-dur)<.05
        assert all(a['at']<a['end']==b['at'] for a,b in zip(seq,seq[1:]))
    for key in {s['photo'] for s in tl['shots']}:
        if key.startswith(('c','d')):
            path=Path(__file__).parent/'commons'/('pc'+key)
            assert path.with_suffix('.jpg').is_file()
            credit=json.loads(path.with_suffix('.json').read_text())
            assert credit['url'] in pub['description']
    print(ep, 'OK',round(dur,2),pub['video_id'])