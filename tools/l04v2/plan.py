"""Frame-accurate EDL. First column is the v1 take clock in seconds.
speed, zoom and crop centre belong to the original, never to the narrator."""
from pathlib import Path
import json, bisect, math
FPS=30
OLD=[0,43.95,101.64,153.79]
LEAD=[.2,.65,1.1,1.7]
def when(s):return s+LEAD[max(0,bisect.bisect_right(OLD,s)-1)]
def frame(t):return int(round(when(t)*FPS))
D=219.50
def at(t):return t-LEAD[max(0,bisect.bisect_right([a+b for a,b in zip(OLD,LEAD)],t)-1)]
caps=json.load(open('timeline_v1.json'))['captions']
def opt(i):return caps[i-1]['at']
# id / take / in / speed / zoom / horizontal and vertical framing
cuts=[
(0,'pick',6025260,.12,.92,1,.5,.31),
(2.735,'offer',855185,.25,1,1.18,.48,.69),
(7.945,'search',5847788,2,1.38),
(11.905,'street','pcc52',0),
(15.40,'six','art',0),
(21.585,'till',3970164,7,1.08),
(25.015,'problem',7593891,1,1.04),
(28.695,'coin',7237090,1,1.2),
(32.475,'jump','art',0),
(39.98,'hold',8509028,3.1,1.0,1,.5,.54),
(43.95,'guess',4250584,.25,.92),
(47.265,'thin',5847857,4,.99,1.3,.64,.55),
(49.105,'price',6963484,.3,1.12,1.15),
(52.455,'shop','pcc53',0),
(54.715,'refusal','body',47,1.22,1.23,.52,.49),
(59.575,'clue','rim',29,.97,1.46,.69,.5),
(63.285,'switch','art',0),
(68.315,'heat','glass',.78,.84,1.13,.51,.5),
(71.765,'molten','glass',105.9,1.32,1.36,.62,.52),
(75.795,'stop','body',35.9,.9,1.35,.41,.52),
(77.785,'waste','glass',112.7,1.07,1.77,.56,.50),
(80.925,'relight','rim',6.22,1,1.25,.5,.48),
(84.005,'merge','art',0),
(87.065,'running','body',54.6,1.2,1.16,.52,.5),
(90.185,'work','body',12.0,1.32,1.54,.49,.57),
(92.56,'saving','rim',123.35,.96,1.2,.54,.65),
(95.725,'divide',6963484,7.6,1.12),
(101.64,'setup',4477613,.45,1.28),
(105.855,'fixed','art',0),
(113.575,'hundred','art',0),
(121.145,'thousand','art',0),
(130.475,'margin',8465191,1.8,1.03),
(134.905,'pack',10472351,1.65,1),
(136.235,'truck',5370836,7.2,1.45),
(138.065,'stack',4292581,2.7,1.09,1.14,.46,.55),
(140.165,'ship',6618037,6.5,1.55),
(144.155,'direct',6595371,3.6,1.75),
(147.015,'question',5903898,1.15,1.55),
(149.625,'more',5371527,8.3,1.3),
(153.79,'grid','art',0),
(166.045,'ledger','art',0),
(174.025,'risk',4477613,8.15,.92,1.21,.55,.54),
(177.135,'who',8275531,7.5,1.42),
(181.265,'us',4249559,2.25,1.0,1.22,.48,.60),
(185.065,'form',5240899,3.28,1.0,1.22,.52,.46),
(188.165,'near','pcc51',0),
(189.805,'another',8275451,3.5,1.44),
(191.485,'together',3326258,.08,1.09),
(195.855,'order',5371527,1.11,1.2),
(199.605,'water',8816380,5.5,1.17),
(204.285,'group',18484628,2,1.23),
(208.055,'home',9462945,1.15,1.14,1,.49,.42),
(210.195,'people',8275531,32,1.0,1.1,.6,.54),
(213.505,'finish',855185,14.0,1.18)]
def shot(i):
 c=cuts[i]; s,name,src,ins=c[:4]
 speed,zoom,x,y=(list(c[4:])+[1,1,.5,.5][len(c)-4:])
 a=frame(s) if i else 0
 b=frame(cuts[i+1][0]) if i+1<len(cuts) else round(D*FPS)
 k='clip' if isinstance(src,int) or src in ('glass','rim','body') else 'animation' if src=='art' else 'photo'
 file='raw/p%s.mp4'%src if isinstance(src,int) else 'raw/%s.webm'%src if k=='clip' else str(src)+'.jpg' if k=='photo' else None
 return dict(i=i+1,name=name,src=src,type=k,file=file,start=a,end=b,at=round(a/FPS,3),duration=round((b-a)/FPS,3),ins=ins,out=round(ins+(b-a)*speed/FPS,3) if k=='clip' else None,speed=speed,zoom=zoom,x=x,y=y,clock=s)
shots=list(map(shot,range(len(cuts))))
def caption(i):
 c=caps[i];s=c['at'];e=c['end']
 return dict(at=round(when(s),3),end=round(e+when(s)-s,3),text=c['text'])
captions=[caption(i) for i in range(len(caps))]
def tc(x):
 u=round(x*1000);return f'{u//3600000:02}:{u//60000%60:02}:{u//1000%60:02},{u%1000:03}'
if __name__=='__main__':
 import subprocess as sp,collections
 assets=collections.defaultdict(list)
 for j in shots:
  if j['type']=='clip':
   f=j['file'];d=float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
   if j['out']>d:print('SHORT',j['name'],d,j['out'])
   for ins,out in assets[f]:
    if j['ins']<out and j['out']>ins:print('DUPLICATE',j['name'])
   assets[f].append((j['ins'],j['out']))
 print(len(assets),'distinct recordings')
 for t in ('clip','photo','animation'):
  ss=[j for j in shots if j['type']==t];print(t,len(ss),sum(j['duration'] for j in ss))
 Path('L04_ko-KR_v2.srt').write_text('\n'.join(f"{i+1}\n{tc(c['at'])} --> {tc(c['end'])}\n{c['text']}\n" for i,c in enumerate(captions)))
 Path('timeline_v2.json').write_text(json.dumps(dict(fps=FPS,duration=D,shots=shots,captions=captions),ensure_ascii=False,indent=2))
