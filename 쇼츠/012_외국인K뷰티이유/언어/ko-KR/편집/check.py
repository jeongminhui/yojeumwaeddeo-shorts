"""Check frame counts, captions, sound and produce contact sheets."""
import subprocess as sp, json,os,hashlib,wave,re
from pathlib import Path
import cv2
from PIL import Image
os.chdir(Path(__file__).resolve().parent)
for v,at in [('v2',[.44,1.7,3.9,5.3,7.63,9.6,12,14.45,16.18,19.33,21.72,23.65]),('v3',[.67,3.92,5.6,6.78,9.15,11.8,13.12,14.37,15.4,16.78,19.65,21.54,22.8,24.3,25.32,26.5])]:
    tl=json.loads(Path(v,'timeline.json').read_text(encoding='utf8'))
    cs=tl['captions'];dur=tl['duration']
    assert cs[0]['start']==0 and cs[-1]['end']==dur
    assert all(a['end']==b['start'] for a,b in zip(cs,cs[1:]))
    assert all(a['end']>a['start'] for a in cs)
    p=Path('../영상/KBeauty_ko-KR_'+v+'.mp4')
    streams=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',str(p)]))['streams']
    s,a=streams
    assert (s['width'],s['height'],s['r_frame_rate'],s['codec_name'],a['codec_name'])==(1080,1920,'30/1','h264','aac')
    assert abs(float(a['duration'])-dur)<.035 and abs(float(s['duration'])-dur)<.035
    with wave.open('../내레이션/KBeauty_'+v+'_edited.wav') as wf:assert abs(wf.getnframes()/wf.getframerate()-dur)<.001
    stat=sp.run(['ffmpeg','-hide_banner','-i',str(p),'-af','ebur128=peak=true','-vn','-f','null','-'],capture_output=True,check=True).stderr.decode().split('Summary:')[-1]
    loudness=float(re.search(r'I:\s+(-?[0-9.]+) LUFS',stat)[1])
    peak=float(re.search(r'Peak:\s+(-?[0-9.]+) dBFS',stat)[1])
    assert -14.6<=loudness<=-13.4 and peak<=-1.
    vid=cv2.VideoCapture(str(p))
    frames=[round(t*30) for t in at]
    grid=Image.new('RGB',(4*270,480*(len(at)//4)))
    n=0
    while True:
        ok,b=vid.read()
        if not ok:break
        if n in frames:
            i=frames.index(n)
            grid.paste(Image.fromarray(cv2.resize(b,(270,480),interpolation=cv2.INTER_AREA)[:,:,::-1]),(270*(i%4),480*(i//4)))
        n+=1
    vid.release()
    assert n==round(dur*30) and n>frames[-1]
    grid.save('../미리보기/'+v+'.jpg',quality=92)
    print(v,n,'frames',len(cs),'captions',dur,'s',loudness,'LUFS',peak,'dBTP',hashlib.sha256(p.read_bytes()).hexdigest())
