import subprocess as sp,json,sys,hashlib,os,wave,re
from PIL import Image
from pathlib import Path
import numpy as np
F=os.environ['FFMPEG'];f=next(Path().glob('032_*.mp4'))
t=json.loads(Path('timing_v2.json').read_text(encoding='utf8'))
p=sp.run([F,'-i',str(f),'-hide_banner','-af','loudnorm=I=-14.5:TP=-1.1:LRA=8:print_format=json','-f','null','-'],capture_output=True,check=True)
info=p.stderr.decode('utf8','ignore');print(info[:936]);print(info[-627:])
meas=json.loads(info[info.rindex('{'):info.rindex('}')+1])
assert float(meas['input_tp'])<=-1.1
d=sp.check_output([F,'-v','error','-i',str(f),'-an','-vf','fps=15,scale=270:480:flags=lanczos','-pix_fmt','rgb24','-f','rawvideo','-'])
v=np.frombuffer(d,np.uint8).reshape((-1,480,270,3))
assert len(v)==t['frames']
print('frames',len(v),'unique frames',len(set(hashlib.sha256(vv).digest() for vv in v)))
di=np.array([np.mean(np.abs(x.astype('i2')-y)) for x,y in zip(v[1:],v[:-1])])
print('scene changes',np.where(di>19)[0]/15)
print('overlap',[(k/15,int(di[k])) for k in range(1,len(di)) if di[k-1]>15 and di[k]>15])
sel=[0,1.83,3.6,6.52,7.61,8.81,10.2,11.55,12.59,14.1,15.7,17.47,19.76,20.97,23.76,24.63,26.33,28.62,29.91,32.15]
im=Image.new('RGB',(270*5,480*4))
for j,s in enumerate(sel):im.paste(Image.fromarray(v[round(s*15)]),(j%5*270,j//5*480))
im.save('검수_v2.jpg',quality=91)
audio=np.frombuffer(sp.check_output([F,'-v','error','-i',str(f),'-vn','-f','f32le','-ac','1','-ar','48000','-']),'<f4')
with wave.open('032_voice_v2.wav') as ff:y=np.frombuffer(ff.readframes(ff.getnframes()),'<i2')/32768.
print('audio length',len(audio)/48000,'voice',len(y)/48000)
corr=[round(float(np.corrcoef(y[i:i+24000],audio[i:i+24000])[0,1]),3) for i in range(0,len(y)-24000,24000) if np.std(y[i:i+24000])>.03];print('waveform correlation with narration',min(corr),np.median(corr))
print('sha256',hashlib.sha256(f.read_bytes()).hexdigest(),f.stat().st_size)
print('nvoice',hashlib.sha256(Path('../take01/narration.wav').read_bytes()).hexdigest())
assert len(audio)/48000>=len(y)/48000
assert abs(len(audio)/48000-len(v)/15)<.06
