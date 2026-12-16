"""Mux without recompressing. Decode every frame and inspect the delivered signal."""
import json,hashlib,subprocess as sp,sys,math,re,os
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
def read(cmd):
 r=sp.run(cmd,stderr=sp.PIPE,stdout=sp.PIPE)
 if r.returncode:raise RuntimeError(r.stderr.decode('utf8','ignore')[-520:])
 return r
def probe(f):
 return json.loads(read(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(f)]).stdout)
def inspect(f,video=False):
 r=read(['ffmpeg','-nostdin','-hide_banner','-nostats','-xerror','-threads','3','-filter_threads','1','-i',str(f)]+(['-vf','freezedetect=n=-48dB:d=0.48,blackdetect=d=0.12:pic_th=0.97:pix_th=0.06'] if video else ['-vn'])+['-af','silencedetect=n=-48dB:d=0.52,ebur128=peak=true:framelog=verbose','-f','null','-'])
 s=r.stderr.decode();i=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',s)[-1]);p=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',s)[-1])
 defects=[k.split('] ')[-1] for k in s.splitlines() if any(v in k for v in ['freeze_','silence_start','black_start'])]
 return i,p,defects
def sheets(dst,a,f):
 long=a['episode'].startswith('L');w,h=(303,170) if long else (198,352)
 def board(times,cnt,fn):
  n=len(times)
  raw=read(['ffmpeg','-hide_banner','-v','error','-threads','3','-filter_threads','1','-i',str(f),'-an','-vf',"select='"+'+'.join('eq(n,'+str(k)+')' for k in times)+f"',scale={w}:{h}",'-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-']).stdout
  assert len(raw)==n*w*h*3,(len(raw),n*w*h*3)
  im=Image.new('RGB',(cnt*(w+2),(h+22)*math.ceil(n/cnt)),'#1a2433');d=ImageDraw.Draw(im)
  for j,b in enumerate(np.frombuffer(raw,np.uint8).reshape(n,h,w,3)):
   x=j%cnt*(w+2);y=j//cnt*(h+22);im.paste(Image.fromarray(b),(x,y+20));d.text((x+2,y+2),f'{j+1:02}    {times[j]/30:05.2f}s',fill='#ffde37',font=ImageFont.truetype('DejaVuSans.ttf',14))
  im.save(dst/fn,quality=90)
 board([0,30,60,90,150,207],3,'first7.jpg')
 board([round(.47*j['start']+.53*j['end']) for j in a['shots']],5 if long else 7,'board.jpg')
def tc(x):
 k=round(x*1000);return f'{k//3600000:02d}:{k//60000%60:02d}:{k//1000%60:02d},{k%1000:03d}'
def mux(e,filename=None):
 dst=Path('out')/e;a=json.load(open(dst/'timeline.json'));shots=a['shots'];d=a['duration'];nf=round(d*30)
 src=[dst/'cuts'/('%02d.mp4'%j['i']) for j in shots]
 assert all(z.exists() for z in src)
 assert len(set(j['src'] for j in shots if j['type'] in ['clip','photo']))==sum(j['type'] in ['clip','photo'] for j in shots)
 assert all(j['start']==(shots[k-1]['end'] if k else 0) for k,j in enumerate(shots))
 cat=dst/'concat.txt';cat.write_text("".join("file 'cuts/"+f.name+"'\n" for f in src))
 version=3 if e in ['023','024','025','026','L04'] else 2
 f=dst/(filename or f'{e}_ko-KR_v{version}.mp4')
 cs=a['captions'];f.with_suffix('.srt').write_text('\n'.join(f"{k+1}\n{tc(c['at'])} --> {tc(c['end'])}\n{c['text']}\n" for k,c in enumerate(cs)))
 i,tp,_=inspect(dst/'master.wav');gain=min(-14.0-i,-1.7-tp)  # 음향_속도_기준: -14.0 LUFS, -1.5dBTP
 read(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(cat),'-i',str(dst/'master.wav'),'-map','0:v','-map','1:a','-c:v','copy','-af',f'volume={gain:.2f}dB','-c:a','aac','-b:a','192k','-ar','48000','-metadata:s:a:0','language=kor','-movflags','+faststart',str(f)])
 m=probe(f);v,b=m['streams'];assert int(v['nb_frames'])==nf and v['avg_frame_rate']=='30/1' and abs(float(b['duration'])-d)<.04, (v['nb_frames'],nf,v['avg_frame_rate'],b['duration'])
 i,tp,problems=inspect(f,True)
 def dur(k):return round(sum(j['duration'] for j in shots if j['type']==k),2)
 result=dict(file=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),resolution=[v['width'],v['height']],fps=30,frames=nf,duration=d,seconds={'footage':dur('clip'),'stills':dur('photo'),'graphics':round(sum(j['duration'] for j in shots if j['type'] in ('motion','animation')),2)},shots=len(shots),audio_rate=int(b['sample_rate']),channels=b['channels'],integrated_lufs=i,true_peak_dbtp=tp,scan=problems,bytes=f.stat().st_size)
 (dst/'qa.json').write_text(json.dumps(result,ensure_ascii=False,indent=1))
 print(e,round(d,3),i,tp,problems[:6],f.stat().st_size,flush=True);sheets(dst,a,f)
if __name__=='__main__':
 for e in sys.argv[1:]:mux(e)

