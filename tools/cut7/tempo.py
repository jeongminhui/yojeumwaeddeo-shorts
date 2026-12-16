"""Offline dialogue edit. Run through rebuild.py in a clean directory."""
from pathlib import Path
import os,sys,math,json,re,ctypes as c
import numpy as np
from scipy.io import wavfile
from scipy import signal,ndimage
from functools import lru_cache
import warnings
warnings.filterwarnings('ignore',message='Chunk .*')
sys.path.insert(0,'source')
from sound import album_edit
episodes='023 024 025 026 027 L03 L04'.split()
R=24000
# 쇼츠·롱폼 음향·속도 기준(기획/음향_속도_기준.md). 배속은 편당 하나만 쓴다.
AUDIO=Path(__file__).resolve().parents[1]/'audio'
PACE={e:json.loads((AUDIO/'profiles'/('long.json' if e[0]=='L' else 'shorts.json')).read_text(encoding='utf-8')) for e in episodes}
def chars(t):return len(re.findall(r'[0-9A-Za-z가-힣]',t))
def save(f,d):
 Path(f).write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
lib=c.CDLL('librubberband.so.2')
P,I,F=c.c_void_p,c.c_int,c.c_double
def sym(name,ret,*args):
 f=getattr(lib,'rubberband_'+name);f.argtypes=args;f.restype=ret;return f
new=sym('new',P,I,I,I,F,F)
study=sym('study',None,P,P,I,I);run=sym('process',None,P,P,I,I)
take=sym('retrieve',I,P,P,I);available=sym('available',I,P);free=sym('delete',None,P)
def stretch(x,rate,sr=R):
 # Two passes with the fine engine. No resampling for the tempo change.
 x=np.ascontiguousarray(x,dtype='f')
 h=new(sr,1,0x20000000|0x10000,1/rate,1.)
 assert sym('get_engine_version',I,P)(h)==3
 sym('set_expected_input_duration',None,P,I)(h,len(x))
 sym('set_max_process_size',None,P,I)(h,2048)
 ret=[]
 for f in (study,run):
  for j in range(0,len(x),2048):
   z=x[j:j+2048]
   f(h,(P*1)(z.ctypes.data),len(z),int(j+len(z)==len(x)))
   if f==run:
    while (n:=available(h))>0:
     b=np.empty(n,'f');m=take(h,(P*1)(b.ctypes.data),n);ret.append(b[:m])
 free(h)
 return np.concatenate(ret)
def clock(t):return round(t*R)
def speech(e):
 p=Path('source')/e;o=Path('out')/e;o.mkdir(exist_ok=True,parents=True)
 tl=json.loads(sorted(p.glob('timeline_v*.json'))[-1].read_text())
 a=[]
 long=e[0]=='L';old=[]
 for f in sorted(p.glob(e+'-?.wav')):
  sr,y=wavfile.read(f);assert sr==R
  y=y.astype('f')/32768
  if f.stem=='L03-1':y=album_edit(y)
  old.append(sum(len(v) for v in a)/R)
  if e=='L04':a.append(np.zeros(clock([.2,.7,.7,.85][len(old)-1]),'f'))
  y[:80]*=np.linspace(0,1,80);y[-180:]*=np.linspace(1,0,180)
  y*=.135/np.sqrt(np.mean(y*y))
  a.append(y)
  if e!='L04':a.append(np.zeros(clock(.25),'f'))
 y=np.concatenate(a);N=len(y)
 y=signal.sosfilt(signal.butter(2,66,'high',fs=R,output='sos'),y).astype('f')
 u=120;v=np.sqrt(np.mean(y[:N//u*u].reshape(-1,u)**2,axis=1))
 # Breath boundaries and retiming of only the centre of quiet intervals.
 keep=(v>.0065)
 voiced=ndimage.binary_closing(keep,structure=np.ones(11 if long else 16),border_value=1)
 gaps=np.flatnonzero(np.diff(np.r_[0,(~voiced).astype(int),0])).reshape(-1,2)/200
 gaps=[(s,t) for s,t in gaps if t-s>(.34 if long else .185) and .1<s and t<N/R-.04]
 if e=='L04':gaps=[]
 # 편당 단일 배속: 원음 발화 속도를 재어 기준 밴드 가운데로 한 번에 맞춘다.
 pace=PACE[e];tgt=sum(pace['speed']['speech_chars_per_sec'])/2
 factor=max(.9,min(1.2,tgt/(chars(''.join(c['text'] for c in tl['captions']))/max(.1,N/R-sum(b-a for a,b in gaps)))))
 def speed(t):return factor
 start=.0
 if e=='027':start=.167
 chunks=[];sec=0;knots=[(0.,0.)];gv=[]
 def push(x):
  nonlocal sec
  sec+=len(x)/R;chunks.append(x)
 if start:knots.append((start,0.0))
 for j,(lo,hi) in enumerate(gaps+[(N/R,N/R)]):
  last=j==len(gaps)
  b=min(lo+(.075 if long else .042),N/R)
  if not last and b-start<.44:continue
  if not long and last:b=min(b,(np.where(v>.0025)[0][-1]+1)*.005+.096)
  t=speed(start);cut=y[clock(start):clock(b)].copy()
  if not last:cut[-144:]*=np.linspace(1,0,144)
  if j:cut[:120]*=np.linspace(0,1,120)
  trimmed=stretch(cut,t)
  push(trimmed);knots.append((b,sec))
  if last:break
  g=(hi-lo)
  pl,ph=pace['pacing']['pause_sec'];keep=min(max(g,pl),ph)
  if long and g>=1.0:
   cl,ch=pace['pacing']['chapter_silence_sec'];keep=min(max(g,cl),ch)
  gap=max(0.,keep-(.147 if long else .076)/t)
  push(np.zeros(clock(gap),'f'))
  start=hi-(.072 if long else .034)
  knots.append((start,sec));gv.append((round(lo,3),round(hi,3),round(keep,3)))
 x=np.concatenate(chunks)
 # Compression with slow recovery keeps emphatic attacks, no noise gate.
 step=240;v=np.sqrt(np.mean(np.pad(x,(0,(-len(x))%step)).reshape(-1,step)**2,axis=1))
 lev=ndimage.gaussian_filter1d(ndimage.maximum_filter1d(v,8),5)
 g=np.clip((.235/np.maximum(.08,lev))**.50,.69,1.18)
 x*=np.interp(np.arange(len(x))/step,np.arange(len(g)),g)
 x*=.141/np.sqrt(np.mean(x*x))  # 포화 없음. 트루피크 리미터는 mixdown에서 건다.
 def at(t):return round(float(np.interp(t,*zip(*knots))),4)
 cues=tl['captions'];chs=tl.get('chapters',[])
 if e=='025':
  for q in cues:q['text']=q['text'].replace('7.5배이나','7.5배나')
 if e=='026':
  cues[13]['text']='기타 참치캔의 미국 수출액도';cues[14]['text']='작년 같은 기간보다';cues[14]['at']=21.025
  del cues[15]
 if e=='023':
  cues[1]['at']=1.345;cues[2]['at']=3.75;cues[4]['at']=8.04;cues[7]['at']=13.59
 if e=='027':
  cues[5]['at']=8.13
 if e=='L03':
  cues.insert(3,dict(at=5.36,text='자, 여기서 손이 멈춥니다.'));cues[2]['text']='조심조심 책장을 넘기고,'
 if e=='L04':
  chs=[dict(time=t,title=v) for t,v in zip([0,25.215,63.935,96.375,148.115,182.965],['다이소에 없는 가격표','100원만 올리면 안 될까?','유리 공장의 불을 켜 두는 시간','한 번에 100개와 1,000개를 만들 때','절반만 팔린다면?','나도 모르게 참여한 공동구매'])]
 for q in cues:
  q['original']=q['at'];q['at']=at(q['at'])
 cues[0]['at']=0.
 for j,q in enumerate(cues):q['end']=cues[j+1]['at'] if j+1<len(cues) else round(sec+.082,3)
 for q in chs:q['time']=at(q['time'])
 D=(math.ceil((sec+(.45 if long else .18))*30))/30
 if e=='L04':D=round(219.5/1.091*30)/30
 cues[-1]['end']=min(D,cues[-1]['end'])
 x=np.pad(x,(0,clock(D)-len(x)))
 assert all(q['end']>q['at'] for q in cues)
 save(o/'timeline.json',dict(episode=e,duration=D,fps=30,captions=cues,chapters=chs,dialogue_map=knots,gaps=gv))
 wavfile.write(o/'voice.wav',R,(np.clip(x,-.999,.999)*32767).astype('int16'))
 print(e,round(N/R,2),round(D,2),len(gv),round(sum(b-a-c for a,b,c in gv),2),round(20*np.log10(abs(x).max()),1),flush=True)
if __name__=='__main__':
 for e in sys.argv[1:] or episodes:speech(e)

