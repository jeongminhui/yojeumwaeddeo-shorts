"""Dialogue, distinct scores, spot effects and side-chain level automation."""
from tempo import *
import subprocess as sp
R=48000
root=Path.cwd()
os.chdir('source/L04');sys.path.insert(0,str(Path.cwd()))
import score
os.chdir(root)
def db(g):return 10**(g/20)
def rms(x):return np.sqrt((x*x).mean()+1e-12)
def compose(e):
 pace=PACE[e]  # 쇼츠·롱폼 음향·속도 기준(tools/audio/profiles)
 p=Path('out')/e;a=json.loads((p/'timeline.json').read_text())
 D=a['duration'];N=round(D*R);idx=episodes.index(e)
 score.N=N;score.D=D
 shots=a['shots'];cue=[];vo=signal.resample_poly(wavfile.read(p/'voice.wav')[1].astype('f')/32768,2,1)[:N]
 rng=np.random.default_rng(409+idx)
 def sec(i):
  if e=='L03' and i>=3:i+=1
  return a['captions'][i]['at']
 if e=='L04':
  def track(f,flt):
   y=sp.check_output(['ffmpeg','-v','error','-i','source/L04/'+f+'.wav','-af',flt,'-f','f32le','-'])
   x=np.frombuffer(y,'f').reshape(-1,2);return np.pad(x[:N],((0,max(0,N-len(x))),(0,0)))
  bed=track('bed','atempo=1.091');fx=track('foley','atempo=1.091')
  cue=[[round(t/1.091,3),k,round(d/1.091,3),g-1] for t,k,d,g in json.load(open('source/L04/cue_v2.json'))]
  fx*=.87;bed*=.91
  for center,kind,lo,hi in [(71.84,'kiln cool',123,720),(120.67,'transition',175,1290)]:
   t=np.arange(2*R)/R;v=signal.sosfilt(signal.butter(2,[lo,hi],fs=R,btype='bandpass',output='sos'),rng.standard_normal(len(t)))
   v=v/rms(v)*np.sin(t*np.pi/2)**2*db(-36);pos=round((center-1)*R)
   fx[pos:pos+len(v)]+=v[:,None];cue.append((center-1,kind,2,-36))
 else:
  bpm=[126,132,120,135,128,110][idx]
  chan=[4,1,0,6,5,5][idx];transpose=[2,-2,0,5,3,-3][idx]
  ev=[];fx=np.zeros((N,2),'f');marks=[]
  def note(t,c,n,d,v):
   if 0<=t<D and v>0:
    k=0 if c==9 else transpose;ev.extend([(t,c,n+k,int(v)),(t+d,c,n+k,0)])
  chords=[[38,54,57,61,64],[33,52,55,59,61],[35,54,57,62,66],[31,54,57,59,62],[40,55,59,62,66],[30,52,57,61,66]]
  order=[[0,5,3,1,4,1,0],[2,3,4,5,2,1,0],[3,0,4,1,5,3,0],[4,1,2,5,4,1,0],[5,3,0,1,2,3,0],[0,2,3,5,4,1,0]][idx]
  splits=[[2,5,10,13,14,17],[2,6,9,12,14,17],[2,6,10,12,16,18],[2,5,8,12,15,18],[2,5,8,10,13,16],[4,7,12,16,18,22,26,29,33,35,40,43,46,51,54,58,62,65,68,71]][idx]
  boundaries=[.056]+[sec(k) for k in splits]+[D]
  for q,(start,end) in enumerate(zip(boundaries,boundaries[1:])):
   acc=1+(0,.03,-.019,.015)[q%4]
   if e=='L03':
    bpm=[96,102,105,110,88,115,117,119,114,104,98,110,122,96,111,105,114,108,89,85,83][q]
    chan=[4,11,5,0,1,4,1,8,4,11,2,6,0,1,4,5,8,0,4,5,0][q]
   beat=60/(bpm*acc);t=start;part=0
   if q>0 and q%3==0:t+=min(.23,beat*.42)
   while t<end-.06:
    chord=chords[order[(q+part)%len(order)]]
    for pch in chord[1:]:
     note(t,chan,pch,min(beat*1.32,end-t),52+(q%3)*5)
     if t+beat*1.57<end-.05:note(t+beat*1.53,chan,pch,min(beat*.35,end-t-1.55*beat),41)
    note(t,2,chord[0],beat*1.3,76);b=t+beat*2.5
    if b<end-.05:note(b,2,chord[0]+(7 if q%2 else 12),.36*beat,61)
    quiet=(e=='L03' and q in [0,1,4,10,13,18,19,20]) or q==len(boundaries)-2
    for i in range(8):
     st=t+i*beat*.5
     if st>=end-.09:break
     if not quiet:
      if i%4==0:note(st,9,36,.09,72+(i==0)*12)
      if i%4==2:note(st,9,37 if idx in (0,2,4,5) else 38,.1,54)
      if i!=2:note(st+.008*(i%2),9,42,.04,30+13*(i%2))
     if i in [1,4,7] and not (q==0 and part==0):
      note(st,11 if quiet else [8,6,11,1,4,11][idx],chord[1+(q+i+part)%4]+12,.54*beat,44 if i!=1 else 50)
    t+=beat*4;part+=1
  bed=score.Synth().run(ev)
  # 음악은 음성 RMS에서 기준만큼 아래로 내린다(쇼츠 -19dB, 롱폼 같음). 덕킹은 아래 env가 맡는다.
  bed*=db(20*np.log10(rms(vo))+sum(pace['mix']['music_rel_db'])/2)/max(1e-9,rms(bed))
  def put(t,k,g=-19,d=.24,f=840,pan=0):
   t=max(t,0);m=min(N-round(t*R),round(d*R))
   if m<=0:return
   x=np.arange(m)/R;u=x/d;noise=rng.normal(size=m)
   def band(lo,hi):
    v=signal.sosfilt(signal.butter(2,[lo,hi],fs=R,btype='bandpass',output='sos'),noise);return v/rms(v)
   P=np.pi*2
   if k=='lift':
    y=(band(100,1170)+.17*band(1500,5000))*np.sin(u*np.pi)**3
   elif k in ('ice','glass','bell'):
    y=sum(w*np.sin(P*f*j*x)*np.exp(-b*x) for j,w,b in [(1,1,9),(1.019,.21,12),(2.71,.28,18),(4.32,.12,26)])+.26*band(2100,9300)*np.exp(-x*148)
   elif k=='zip':
    y=(band(1030,7000)*(.7+.35*np.sin(P*(48*x+56*x*x)))+.4*band(155,840))*np.sin(u*np.pi)**.45
   elif k in ('pour','foil','paper','sea'):
    y=(band(450,3680)+.47*band(1800,7700))*(.42+.21*np.sin(59*x)+.31*np.sin(25*x)**2)*np.sin(u*np.pi)**.54
    if k=='pour':
     for offset in rng.uniform(0,d,round(d*103)):
      z=int(offset*R);w=x[:min(2100,m-z)]
      y[z:z+len(w)]+=np.sin(P*rng.uniform(350,1400)*w*(1+3*w))*np.exp(-w*89)*1.6
   elif k=='pop':
    y=np.sin(P*(f*x-2.7*np.exp(-48*x)))*np.exp(-14*x)+.26*band(120,790)*np.exp(-65*x)
   elif k=='open':
    y=band(2200,11000)*np.exp(-x*16)+.6*band(370,4500)*np.exp(-x*7)+1.6*np.sin(P*1240*x)*np.exp(-38*x)
   else:
    y=band(780,5600)*np.exp(-x*102)+np.sin(P*f*x)*np.exp(-x*37)
    if k=='camera':y[2950:]+=y[:-2950]*.72
   y*=np.clip((d-x)/.024,0,1)*np.minimum(1,x/.001)
   if k in ('zip','foil','paper','pour','lift'):g-=4
   y*=db(g)/max(.0001,abs(y).max());s=round(t*R)
   fx[s:s+m,0]+=y*(1-pan*.6);fx[s:s+m,1]+=y*(1+pan*.6);cue.append((round(t,3),k,round(m/R,3),g))
  arrangements=[
   [(0,'ice',.015,1110),(0,'ice',.15,1430),(2,'bell',.06,988),(3,'ice',.28,1380),(4,'pour',.02),(5,'pour',.03),(6,'camera',.4),(9,'click',.06),(10,'lift',-.20),(12,'tap',.02),(13,'pop',-.02,154),(14,'lift',-.12),(16,'tap',0),(17,'glass',.03,988)],
   [(0,'zip',.02),(0,'tap',.35),(2,'lift',-.18),(2,'pop',.04,124),(6,'tap',0),(8,'lift',-.18),(9,'sea',0),(12,'zip',.07),(13,'tap',0),(14,'pop',0,160),(17,'lift',-.14),(18,'bell',0,740)],
   [(0,'glass',.04,1194),(2,'cut',.2),(2,'cut',.59),(4,'tap',.05),(5,'pop',.01,111),(6,'lift',-.13),(9,'open',.04),(11,'tap',0),(12,'pop',-.02,160),(13,'lift',-.2),(14,'foil',.05),(17,'tap',0),(18,'glass',.04,940)],
   [(0,'open',.025),(1,'foil',.015),(2,'lift',-.18),(4,'tap',.08),(5,'pop',.02,232),(6,'pop',.02,311),(7,'paper',.01),(8,'lift',-.15),(10,'open',.15),(12,'sea',.02),(14,'lift',-.24),(15,'pop',0,120),(16,'tap',0),(18,'bell',.07,664)],
   [(0,'tap',.08),(1,'pop',0,244),(3,'tap',.05),(5,'lift',-.14),(6,'bell',.02,940),(7,'sea',0),(8,'foil',.04),(9,'tap',.01),(10,'lift',-.17),(12,'tap',0),(13,'pop',0,122),(14,'paper',.01),(17,'tap',0),(18,'bell',.05,788)],
   [(0,'tap',0),(1,'foil',0),(2,'paper',.1),(4,'pop',0,263),(6,'lift',-.21),(7,'tap',0),(10,'lift',-.23),(12,'bell',0,988),(13,'tap',0),(14,'tap',0),(15,'pop',.02,128),(16,'lift',-.2),(18,'bell',.08,788),(20,'paper',.02),(22,'lift',-.18),(23,'tap',0),(26,'paper',0),(28,'pop',0,231),(30,'tap',0),(32,'lift',-.14),(33,'paper',.14),(34,'camera',.45),(35,'lift',-.23),(36,'paper',0),(37,'tap',.09),(38,'bell',0,660),(40,'tap',1.35),(41,'lift',-.15),(42,'pop',.03,121),(44,'tap',0),(45,'paper',0),(47,'bell',.02,988),(49,'foil',0),(51,'lift',-.2),(54,'tap',0),(55,'paper',0),(56,'paper',0),(57,'pop',0,163),(59,'tap',0),(62,'lift',-.16),(63,'bell',.05,775),(65,'tap',.04),(67,'paper',0),(68,'tap',0),(70,'tap',0),(71,'camera',.16),(72,'glass',.08,700)]]
  # 전환음은 2~3컷에 한 번만, -22dB 이하로. 컷마다 넣지 않는다(음향_속도_기준.md 4절).
  step=pace['mix']['transition_sfx_every_cuts'][0];kept=[];last=-99
  for z in sorted(arrangements[idx],key=lambda u:u[0]):
   if kept and z[0]-last<step:continue
   kept.append(z);last=z[0]
  arrangements[idx]=kept
  sfx_max=pace['mix']['transition_sfx_max_db']
  for ix,z in enumerate(arrangements[idx]):
   i,k,b,*ps=z
   put(sec(i)+b,k,min(sfx_max,dict(ice=-18,bell=-22,glass=-20,lift=-18,open=-17,tap=-19,zip=-20,sea=-29,foil=-19,pop=-15,pour=-21).get(k,-19)),dict(ice=.42,bell=.63,glass=.69,zip=.38,pour=.86,sea=1.42,foil=.41,lift=.29,paper=.41).get(k,.23),ps[0] if ps else 412,.2*(2*(ix%2)-1))
  for ci in [[13],[2,17],[12,18],[15],[13],[15,28,42,51,57,65,72]][idx]:
   s=sec(ci);marks+=[s];l=max(0,round((s-.30)*R));r=min(N,round((s+.17)*R))
   bed[l:r]*=(1-.78*np.sin(np.linspace(0,np.pi,r-l))**1.3)[:,None]
  block=960;det=np.sqrt(np.mean(np.pad(vo,(0,(-len(vo))%block)).reshape(-1,block)**2,axis=1))
  att=ndimage.gaussian_filter1d(ndimage.maximum_filter1d(np.minimum(1,det/.117),7),4.5)
  duck=-sum(pace['mix']['duck_db'])/2  # 쇼츠 -7dB, 롱폼 -5dB
  env=np.interp(np.arange(N)/block,np.arange(len(att)),db(duck*att)).astype('f')
  bed*=env[:,None]
 bed[-round(R*.29):]*=np.linspace(1.,0,round(R*.29))[:,None]
 mx=vo[:,None]+bed+fx
 # soft lookahead limiter, then measured integrated trim in package.py
 step=96;pk=np.max(abs(np.pad(mx,((0,(-len(mx))%step),(0,0))).reshape(-1,step,2)),axis=(1,2))
 limiter=ndimage.gaussian_filter1d(np.minimum(1,.68/np.maximum(.02,ndimage.maximum_filter1d(pk,19))),3.)
 mx*=np.interp(np.arange(N)/step,np.arange(len(limiter)),limiter).astype('f')[:,None]
 wavfile.write(p/'master.wav',R,mx.astype('f'))
 save(p/'cue.json',dict(events=cue,short_or_album_bpm=bpm if e!='L04' else None,rate=R,voice_dbfs=round(float(20*np.log10(rms(vo))),2),bed_dbfs=round(float(20*np.log10(rms(bed))),2),fx_dbfs=round(float(20*np.log10(rms(fx))),2)))
 print(e,len(cue),rms(mx),abs(mx).max(),flush=True)
if __name__=='__main__':
 for e in sys.argv[1:] or episodes:compose(e)

