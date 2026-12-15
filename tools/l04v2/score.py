"""Original cue sheet, stereo at 48 kHz. All times refer to the final cut."""
from plan import *
import numpy as np, ctypes as ct, wave
from scipy import signal,ndimage
from scipy.io import wavfile
PROFILE=json.loads(Path(__file__).with_name('longform_audio.json').read_text(encoding='utf-8'))
assert PROFILE['format']=='long' and PROFILE['narration_speed']==1 and PROFILE['mix']['channels']==2
MIX=PROFILE['mix']
R=MIX['sample_rate_hz'];N=int(D*R);rng=np.random.default_rng(1989)
def read(f):
 rate,a=wavfile.read(f)
 assert a.dtype==np.int16
 return signal.resample_poly(a.astype('f')/32768,R//rate,1) if R!=rate else a.astype('f')/32768
def db(x):return 10**(x/20)
def rms(x):return np.sqrt(np.mean(x*x)+1e-13)
def save(p,x):
 print(p,'rms/peak',round(20*np.log10(rms(x)),1),round(20*np.log10(abs(x).max()),1),flush=True)
 wavfile.write(p,R,x.astype('f'))
def voice():
 y=np.zeros(N,'f')
 for i,(s,lead) in enumerate(zip(OLD,LEAD)):
  a=read('L04-%d.wav'%(i+1));k=round((s+lead)*R)
  a*=db(MIX["voice_rms_dbfs"])/rms(a)
  a[:24]*=np.linspace(0,1,24);a[-120:]*=np.linspace(1,0,120)
  y[k:k+len(a)]=a
 return y
class Synth:
 def __init__(self):
  lib=ct.CDLL('libfluidsynth.so.3');P,I,F,C=ct.c_void_p,ct.c_int,ct.c_double,ct.c_char_p
  def bind(s,ret,*args):
   a=getattr(lib,s);a.restype=ret;a.argtypes=args;return a
  conf=bind('new_fluid_settings',P)()
  for k,v in [('synth.gain',.68),('synth.sample-rate',R)]:
   bind('fluid_settings_setnum',I,P,C,F)(conf,k.encode(),v)
  for k,v in [('synth.chorus.active',0),('synth.polyphony',96)]:
   bind('fluid_settings_setint',I,P,C,I)(conf,k.encode(),v)
  f=bind('new_fluid_synth',P,P)(conf);self.handle=f
  assert bind('fluid_synth_sfload',I,P,C,I)(f,b'/usr/share/sounds/sf2/TimGM6mb.sf2',1)>=0
  self.cc=bind('fluid_synth_cc',I,P,I,I,I)
  self.on=bind('fluid_synth_noteon',I,P,I,I,I)
  self.off=bind('fluid_synth_noteoff',I,P,I,I)
  self.write=bind('fluid_synth_write_float',I,P,I,P,I,I,P,I,I)
  # grand, pizzicato strings, double bass, vibraphone, nylon guitar, EP, muted guitar, cello, marimba, drum set, strings, celesta
  for c,(pr,pan) in enumerate(zip([0,45,32,11,24,4,28,42,12,0,48,8],[63,44,64,82,85,46,34,57,80,64,68,42])):
   if c!=9:bind('fluid_synth_program_change',I,P,I,I)(f,c,pr)
   self.cc(f,c,10,pan);self.cc(f,c,91,[25,12,2,11,17,16,9,23,11,3,28,16][c])
 def run(self,events):
  y=np.zeros((N,2),np.float32);f=self.handle;pos=0
  for t,c,p,v in sorted(events+[(D,0,10,0)]):
   k=min(N,max(0,round(t*R)))
   if k>pos:
    ptr=y.ctypes.data+pos*8
    self.write(f,k-pos,ptr,0,2,ptr,1,2);pos=k
   if v>0:self.on(f,c,p,v)
   else:self.off(f,c,p)
  return y
def music():
 ev=[]
 def note(s,c,n,d,v):
  if v>0 and s<D:
   ev.extend([(s,c,n,int(np.clip(v+rng.integers(-3,4),2,122))),(s+max(.04,d),c,n,0)])
 # Bass note, then a close voicing above it
 chords={'D':[38,54,57,61,64],'Bm':[35,54,57,62,66],'G':[31,54,57,59,62],'A':[33,52,55,59,61],'F#m':[30,52,57,61,66],'Em':[40,55,59,62,66],'F#':[30,52,58,61,67],'C':[36,55,59,62,64],'B':[35,51,57,60,66],'As':[33,55,57,62,64]}
 # Each entrance, break and downbeat follows an action, not a repeating loop.
 sections=[
  (.25,7.52,102,'find','D G Em A'),(8.23,14.9,103,'find','Bm Em A'),
  (15.52,24.94,121,'shop','D Bm G A D'),(25.29,32.24,105,'doubt','Bm Em F#'),
  (32.83,39.63,107,'doubt','G F#m Bm'),(40.86,43.68,90,'find','As'),
  (44.77,54.97,94,'sneak','Bm F#m Em F#'),(55.44,62.77,95,'sneak','Bm G F#'),
  (65.66,76.99,105,'mill','Bm Bm G F# Bm'),(81.82,84.37,96,'mill','F#'),
  (84.8,96.1,106,'drive','Bm G D A Bm'),(97,102,96,'sum','Em As'),
  (102.89,114.02,108,'count','D G Em A D'),(114.77,121.78,104,'count','Bm G F#'),
  (122.37,131.17,109,'count','G A F#m Bm'),(134.94,147.39,116,'drive','G D Em Bm G A'),
  (148.84,153.89,95,'sneak','Em F#'),(155.61,162.79,100,'risk','Bm G F#'),
  (164.1,167.09,82,'risk','Bm'),(168.21,171.32,77,'risk','Em'),
  (175.99,182.48,75,'air','Bm G'),(183,192.01,105,'home','D F#m G A'),
  (192.19,201.12,107,'home','Bm G Em A'),(202.75,212.32,100,'wide','D G F#m Bm'),
  (212.41,217.4,95,'air','Em A')]
 for start,end,bpm,theme,names in sections:
  b=60/bpm
  def n(c,pos,m,d,v):
   l=s+pos*b+rng.uniform(-.010,.010)
   if l+.04<end:note(l,c,m,min(d*b,end-l),v)
  for i,root in enumerate(names.split()):
   s=start+4*i*b
   low,*ch=chords[root]
   if theme in ['find','shop','doubt','sneak']:
    n(2,0,low,1,84);n(2,2.53,low+7,.43,65)
    for k in [0,1,2]:
     n(1,.5+.015*k,ch[k],.39,70)
     if i%3!=2:n(1,2+.012*k,ch[k],.31,57)
    if theme!='sneak':
     for q,v in zip([0,.73,1.49,3.03],([2,3,1,0] if i%2==0 else [0,2,3,2])):
      if q<2 and i%2==1:continue
      n(8 if theme=='shop' else 3,q,ch[v]+12,.62,57 if theme!='doubt' else 48)
    else:
     n(7,0,low+12,2.82,43)
     n(11,3.48,ch[0]+12,.4,60)
    if theme in ('shop','find'):
     n(9,1,37,.16,63);n(9,3,37,.17,67)
     for u in [.54,2.5,3.56]:n(9,u,42,.14,47)
   if theme in ['drive','mill','count','sum','home']:
    if theme=='mill':
     n(7,.02,low+12,2.42,57)
     for l in (0,1.5,2.5,3.25):
      n(1,l,ch[(i+int(l*2))%4],.3,57)
      n(9,l,41 if l==0 else 45,.21,71 if l==0 else 46)
     for k in (0,2):n(10,k,ch[k],1.7,38)
    else:
     n(2,0,low,1.34,91);n(2,1.82,low+7,.50,62);n(2,2.55,low+12,.68,72)
     for ii,q in enumerate(ch):
      n(5 if theme!='home' else 0,.025*ii,q,1.52,55)
      n(6 if theme!='home' else 4,2.54+.035*ii,q,.59,62)
     for k,val in enumerate([0,2,1,3,1,2,3,1]):
      if (k+i)%4==0 or (i%2==1 and k<3):continue
      n(4 if theme=='home' else 8 if theme=='count' else 6,k*.5+[0,.025][k%2],ch[val]+(12 if val<2 else 0),.36,61)
     if theme!='sum':
      for r in [0,2.52]:n(9,r,36,.28,76)
      for r in [1,3]:n(9,r,37 if theme in ('count','home') else 38,.22,63 if theme!='drive' else 53)
      for r in [.52,1.52,2.55,3.52]:n(9,r,42,.16,43 if r<2 else 50)
      if i%2==0:n(3,3.5,ch[3]+12,.74,46)
   if theme in ('air','wide','risk'):
    n(7,0,low+12,3.65,45)
    for z,q in enumerate(ch):
     if theme=='risk':
      n(1,z+.045,q,.58,69);n(2,z+.045,low,.65,69 if z%2==0 else 48)
      n(9,z+.5,37,.16,45)
     else:
      n(0,.083*z,q,3.34,53)
      if theme=='wide':n(10,.03*z,q+12,3.88,38 if z<3 else 28)
      if z!=2:n(4,z+.5,q+12,.82,60)
    if theme!='risk':n(3,2.53,ch[3]+12,.67,52)
 for i,m in enumerate([38,54,57,62,64,69,78]):
  note(217.62+.074*i,0 if i!=6 else 3,m,1.34,55 if i!=6 else 42)
 p=Synth().run(ev)
 # Short-window gain by cue. Preserve designed stops and accent tails.
 env=np.mean(p.reshape(-1,2400,2)**2,axis=(1,2))
 lev=np.sqrt(ndimage.gaussian_filter1d(env,sigma=10)+1e-9)
 control=ndimage.gaussian_filter1d(np.clip(db(MIX["music_rms_dbfs"])/np.maximum(lev,.003),.6,6),3)
 p*=np.interp(np.arange(N)/2400,np.arange(len(lev)),control).astype('f')[:,None]
 for a,b in [(7.65,8.08),(43.91,44.50),(63.18,65.23),(77.43,81.52),(131.39,134.83),(147.8,148.72),(163,164.02),(171.71,175.59),(201.3,202.63)]:
  k,l=round(a*R),round(b*R)
  p[k-7200:k]*=np.linspace(1,0,7200)[:,None];p[k:l]=0
  p[l:l+2400]*=np.linspace(0,1,2400)[:,None]
 p[-R:]*=np.linspace(1,0,R)[:,None]
 return p
if __name__=='__main__':
 save('score.wav',music())
