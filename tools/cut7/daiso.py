"""Alternate production process sequence for L04. Keep the existing design and continuous cue sheet."""
from pathlib import Path
import sys,os,multiprocessing as mp,json,subprocess as sp,math
root=Path.cwd(); out=root/'out/L04';os.chdir(root/'source/L04')
sys.path.insert(0,str(Path.cwd()))
import film as f
from film import box,text,put,circle,line,cup,lim,ease,yel,ink,white,aqua,red
from PIL import Image,ImageDraw
rate=1.091
data=json.loads((out/'timeline.json').read_text())
changes={'offer':('p855185',9.14,1.19,.51),'price':('cash4',3.3,1.07,.52),'refusal':('fo4',.5,1.06,.5),'clue':('p10679318',2,1.34,.5),'heat':('fo5',4.1,1.,.5),'running':('body',54.6,1.2,.48),'work':('rim',123.35,1,.5),'saving':('p4622861',.38,1.52,.5),'risk':('p6169414',5.,1.42,.5),'more':('market4',4.,1.12,.54),'people':('korea1',10,1.34,.5),'finish':('cup0',.1,1.07,.465)}
def update():
 for j in f.shots:
  n=j['name']
  if n in changes:
   src,ins,vel,x=changes[n]
   file='raw/'+src+'.mp4' if src.startswith('p') and src[1:].isdigit() else 'raw/'+src+'.webm' if src in ('body','rim') else '../../raw/'+src+'.mp4'
   j.update(src=src,ins=ins,speed=vel,file=file,x=x,y=.32 if n=='finish' else .58 if n=='offer' else .46,zoom=1.015)
  if n in ('stop','waste','relight'):
   j.update(type='animation',src=n,file=None)
  j['oldAt']=j['at'];j['oldEnd']=j['end']/30
  j['start']=round(j['start']/rate);j['end']=round(j['end']/rate)
  j['at']=j['start']/30;j['duration']=(j['end']-j['start'])/30
  if j['type']=='clip':
   j['speed']*=rate;j['out']=round(j['ins']+j['duration']*j['speed'],4)
   d=float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',j['file']]))
   assert j['out']<=d,(j,d)
 for j in f.shots:
  if j['type']!='clip':j['out']=None
 data['shots']=f.shots
 assert f.shots[-1]['end']==round(data['duration']*30)
 assert len(set(j['file'] for j in f.shots if j['file']))==sum(bool(j['file']) for j in f.shots)
 (out/'timeline.json').write_text(json.dumps(data,ensure_ascii=False,indent=1))
def furnace(j,t,d):
 # A single chronological view. Heat, material left over, power spent again.
 if j['name'] not in ('stop','waste','relight'):
  original(j,t,d)
  # Follow the comparison being read, with the caption and title locked to the frame.
  n=j['name'];p=lim(d/j['duration']);sw=math.sin(math.pi*p)
  focus={'jump':(.66,.45),'six':(.42,.52),'fixed':(.61,.47),'grid':(.65,.47),'ledger':(.52,.48),'hundred':(.6,.44),'thousand':(.59,.44)}.get(n,(.5,.5))
  k=.085 if n in ('switch','merge') else .068
  z=k*(.5-.5*math.cos(math.pi*p));x=.5*math.sin(1.9*math.pi*p-.5)*.32+focus[0]
  width=1920*z;height=1080*z
  rect=(round(width*x),round(height*focus[1]),1920-round(width*(1-x)),1080-round(height*(1-focus[1])))
  f.im=f.im.resize((1920,1080),Image.Resampling.BILINEAR,box=rect)
  f.draw=ImageDraw.Draw(f.im);return
 u=t-75.795
 f.im=f.bg('#102335').copy();f.draw=ImageDraw.Draw(f.im)
 text(86,134,'작은 주문이 끊겨 들어오면',42,white,'lm')
 s=ease((u-.55)/1.03);up=ease((u-5.22)/2.27)
 label='가동 중' if u<.66 else '생산 중단' if u<2.12 else '남은 원료' if u<5.18 else '다시 가열'
 text(88,210,label,62,yel,'lm')
 # Transparent crucible with hot liquid and a cooling surface
 box(79,309,390,204,'#506173',16);box(97,327,354,161,ink,7)
 heat=1-s*.75+up*.73
 col=(round(94+155*heat),round(53+95*heat),round(53-28*heat))
 for k in range(85):
  h=81+4*math.sin(.22*k+u*6)+2.5*math.sin(.46*k-u*5)
  box(105+k*4,480-h,5,h,col)
 for k in range(24):
  y=477-((k*3+u*(20+3*(k%4)))%68)
  circle(119+(57*k)%313,y,1.8+1.7*math.sin(k+u*3),yel if heat>.44 else '#C2715C')
 if 2<u<5.33:
  f.arrow(275,278,275,382,yel)
  text(279,545,'쓰지 못한 유리',27,white)
 for k in range(3):
  line([(174+k*83+10*math.sin(m*.31+u*8),402-m*heat*3) for m in range(1,20)],'#FF8341' if heat>.4 else '#4C667B',4)
 text(559,222,'가열 상태',24,aqua,'lm')
 for y in (285,361,437,513):line([(558,y),(1180,y)],'#344958',1)
 trail=[]
 for k in range(0,max(2,min(301,int(u*36.54)))):
  v=k/36.54;x=558+k*2.07;y=278+203*ease((v-.55)/2.38)-203*ease((v-5.22)/2.27)
  trail.append((x,y))
 line(trail,yel,7);x,y=trail[-1];circle(x,y,10+2*math.sin(7*u),yel)
 text(558,548,'첫 주문',24,white,'lm');text(1171,548,'다음 주문',24,white,'rm')
 if up>.48:text(1068,438,'전력 추가',35,yel)
original=f.art;f.art=furnace
def encode(j):
 dest=out/'cuts'/('%02d.mp4'%j['i'])
 if dest.exists():return
 g={**j,'at':j['oldAt'],'duration':j['oldEnd']-j['oldAt']}
 n=j['end']-j['start'];W,H=1920,1080
 src=sp.Popen(f.base(j),stdout=sp.PIPE,bufsize=W*H*3) if j['type']=='clip' else None
 enc=sp.Popen(['ffmpeg','-v','error','-nostdin','-y','-filter_threads','1','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-threads','2','-preset','veryfast','-crf','19','-maxrate','2950k','-bufsize','3200k','-g','60','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',str(dest.with_suffix('.tmp.mp4'))],stdin=sp.PIPE)
 try:
  for i in range(n):
   if src:
    x=src.stdout.read(W*H*3);assert len(x)==W*H*3,(j['name'],i,n)
    f.im=Image.frombytes('RGB',(W,H),x)
   im=f.overlay(g,min(g['at']+g['duration']-.001,g['at']+i*rate/30))
   enc.stdin.write(im.tobytes())
 finally:
  enc.stdin.close();enc.wait()
  if src:src.stdout.close();src.wait()
 assert not enc.returncode
 dest.with_suffix('.tmp.mp4').replace(dest);print(j['i'],j['name'],flush=True)
if __name__=='__main__':
 update();(out/'cuts').mkdir(exist_ok=True)
 with mp.get_context("fork").Pool(3) as pool:pool.map(encode,f.shots,chunksize=1)

