"""v3 자막(녹음에 맞춘 69줄)을 손그림 v4의 장면 시각표로 옮긴다."""
import json,re,sys,wave,numpy as np,subprocess,os
from pathlib import Path
F=os.getenv('FFMPEG','ffmpeg')
src=Path('../../자막/L04_ko-KR_v3.srt').read_text('utf8').strip().split('\n\n')
def sec(s):h,m,x=s.split(':');return int(h)*3600+int(m)*60+float(x.replace(',','.'))
cue=[]
for b in src:
    l=b.split('\n');a,z=l[1].split(' --> ');cue.append([round(sec(a),3),round(sec(z),3),' '.join(l[2:])])
assert len(cue)==69
v=np.frombuffer(subprocess.check_output([F,'-v','error','-i','../../내레이션/L04_ko-KR_편집음성_v3.wav','-ac','1','-ar','48000','-f','f32le','-']),'<f4')
dur=len(v)/48000
frames=int(np.ceil((max(dur,cue[-1][1])+2.2)*12))
Path('timing.json').write_text(json.dumps(dict(cue=cue,frames=frames,voice=dur),ensure_ascii=False),'utf8')
print(len(cue),dur,frames)
