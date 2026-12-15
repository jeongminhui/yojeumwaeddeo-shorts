from score import *
import math
P=2*np.pi
fx=np.zeros((N,2),'f');cue=[]
def filt(y,lo,hi):
 return signal.sosfilt(signal.butter(2,[lo,hi],fs=R,btype='bandpass',output='sos'),y)
def duration(d):return np.arange(round(d*R))/R
def noise(t,l=400,h=4500):
 a=filt(rng.normal(size=len(t)),l,h);return a/rms(a)
def add(s,y,g,name,pan=0,attack=.002,tail=.013):
 k=round(s*R);m=min(len(y),N-k);v=y[:m].copy();t=np.arange(m)/R
 v=v/np.max([abs(v).max(),.000001])*db(g)*np.minimum(1,t/attack)*np.minimum(1,(m/R-t)/tail)
 fx[k:k+m,0]+=v*np.sqrt(1-pan);fx[k:k+m,1]+=v*np.sqrt(1+pan)
 cue.append([round(s,3),name,round(m/R,3),round(g,2)])
def ping(s,f=987,g=-15,pan=0,glass=True):
 t=duration(1.04 if glass else .37)
 y=np.zeros_like(t)
 for m,k,h in ([(1,1,5.5),(1.007,.38,6.2),(2.68,.44,13),(4.19,.26,21),(5.42,.16,28)] if glass else [(1,1,13),(2,.27,21)]):
  y+=np.sin(P*f*m*t)*k*np.exp(-t*h)
 y+=noise(t,3000,9600)*np.exp(-t*200)*.43
 add(s,y,g,'glass' if glass else 'keytone',pan)
def tap(s,g=-17,pan=0,k=1):
 t=duration(.15)
 y=noise(t,670*k,6500*k)*np.exp(-160*t)+np.sin(P*310*k*t)*np.exp(-49*t)*.78
 y[1460:]+=y[:-1460]*.45
 add(s,y,g,'key',pan,attack=.0006)
def scan(s,g=-23,pan=0):
 t=duration(.115);add(s,np.sin(P*t*1790)*np.minimum(1,(.115-t)/.028),g,'scan',pan)
def bonk(s,g=-12,f=97):
 t=duration(.83);y=np.sin(P*(f*t-1.6*np.exp(-t*55)))*np.exp(-t*10)+.19*noise(t,120,1500)*np.exp(-t*23)
 add(s,y,g,'impact')
def sw(s,g=-15,d=.4):
 t=duration(d);p=t/d
 y=noise(t,220,2150)*np.sin(p*np.pi)**4*.48+noise(t,70,520)*np.sin(p*np.pi)**3
 y+=.12*noise(t,1900,8000)*p**4
 add(s-d*.6,y,g,'pass',-.13,tail=.07)
def no(s):
 t=duration(.32);y=signal.sawtooth(P*(205*t-76*t*t),.63)*np.exp(-3*t)+.56*np.sin(P*(410*t-152*t*t))*np.exp(-6*t)
 add(s,y,-17.5,'wrong')
def wash(s,d,g,lo,hi,name):
 t=duration(d)
 y=noise(t,lo,hi)*(1+.16*np.sin(t*4)+.1*np.sin(t*9))
 add(s,y,g,name,.15,attack=.18,tail=.24)
def room(s,start,d,name,g):
 z=read('raw/'+name+'.wav')[round(start*R):round((start+d)*R)]
 z=filt(z,73,9800);z=np.tanh(z/rms(z)*.48)
 add(s,z,g,'Gernheim/'+name,pan=-.14,attack=.15,tail=.14)
def pour(s):
 t=duration(3.54);u=t/t[-1];y=noise(t,380,9200)*(.32+.045*np.sin(t*48))*np.sin(np.pi*u)**.48
 for ss in rng.uniform(0,3.48,500):
  q=round(ss*R);f=rng.uniform(360,1580)*(1+.19*ss)
  w=t[:min(len(t)-q,2500)]
  y[q:q+len(w)]+=.83*np.sin(P*f*w*(1+1.47*w))*np.exp(-w*rng.uniform(65,190))
 add(s,y,-16,'water stream',.15,attack=.21,tail=.36)
# Sound leads into a place. Silence precedes each numerical reveal.
wash(0,11.9,-34,120,1000,'room')
ping(.18,1108,-13);sw(2.95,-17,.27);tap(3.03,-14);scan(3.12,-22)
sw(5.41,-18,.24);tap(5.53,-16,.17);ping(5.63,740,-21,.15,False)
sw(8.07,-17);no(9.49);wash(12.08,3.17,-29,90,630,'street')
for k,t in enumerate([15.79,16.77,17.58,18.75,19.68,20.64]):
 tap(t,-17,(k%3-1)*.32,1.05);ping(t+.05,[587,659,740,880,987,1175][k],-22,(k%3-1)*.25,False)
scan(22.19);scan(22.75);ping(23.78,1175,-16)
sw(25.19);bonk(25.25,-15);tap(26.35,-17);ping(30.15,1175,-16);ping(30.26,1568,-19)
sw(32.62,-18);no(33.81);sw(34.16,-17,.32);bonk(34.87,-14);ping(36.64,740,-18)
sw(40.11,-17);tap(40.61,-16);sw(44.56,-15,.54);ping(44.87,1318,-17,-.27)
for s in [48.08,50.04,50.29,50.55,52.11]:tap(s,-17)
room(55.09,47,8.32,'body',-22)
bonk(56.71,-15);sw(60.24,-20)
sw(63.86,-15,.33);tap(65.36,-12,0,.67);bonk(65.56,-13,72)
room(65.51,1.1,11.84,'glass',-19.5)
wash(68.7,4.3,-26,80,490,'furnace')
tap(77.45,-13,.1,.7)
room(78.77,110,2.65,'glass',-28);sw(81.64,-15,.65)
room(81.68,6.2,2.68,'rim',-22);sw(84.59,-15)
for u in range(5):tap(85.0+u*.137,-20,.16*u-.32)
bonk(86.21,-14,108);room(87.46,50.9,5.3,'body',-21.5)
room(92.75,120.9,3.33,'rim',-22)
sw(96.29,-14,.46);tap(96.55,-16)
for k in range(7):tap(99.35+.16*k,-18+k%2,.14*(k%3-1),1.05+.11*(k%3))
ping(101.91,880,-16,.19,False);sw(102.64,-16)
wash(102.65,4.1,-31,86,380,'warehouse')
for k in range(10):tap(107+k*.195,-22,.1,(.78+k*.055))
ping(110.15,988,-17);tap(112.34,-15)
for s in [114.68,122.23]:
 sw(s,-19,.23)
 for k in range(5):tap(s+k*.124,-21,k*.12-.25,1.3)
for s,f in [(116.92,660),(119.3,493),(124.97,784),(128.39,880),(128.57,1175)]:ping(s,f,-18,.02,False)
scan(132.14);no(133.63)
for s in [136,137.33,139.17]:tap(s,-15,.1,.7);bonk(s,-16,128)
wash(136,4.87,-26,90,640,'conveyor')
sw(141.26,-16,.58);wash(141.47,6.5,-30,120,1770,'port')
sw(148.06,-15);tap(148.21,-15)
wash(150.86,4.29,-25,90,390,'roller');sw(155.41,-14,.47)
for k in range(10):tap(155.53+.19*k,-19,.1,1.1);ping(155.55+.19*k,392*2**(k/12),-26,-.12,False)
bonk(158.66,-15,83)
for k in range(5):scan(163.42+.27*k,-25,(k-2)*.14)
tap(165.24,-15);sw(167.69,-17,.39);tap(168.69,-16)
sw(171.64,-16,.26);bonk(172.16,-10,71)
for v in range(2):tap(172.18+.11*v,-17,0,.7)
wash(174.96,3.61,-29,125,410,'hall');sw(178.84,-16);wash(178.99,3.2,-30,133,1111,'city')
sw(182.9,-17,.49);scan(183.87);tap(187.26,-19)
for s,f in [(189.9,987),(191.57,1175)]:ping(s,f,-17)
wash(193.11,4.16,-26,80,880,'city rush')
for k in range(9):tap(193.18+.258*k,-23,.21*(k%3-1))
sw(196.18,-16);bonk(197.6,-14);tap(198.32,-15)
sw(201.16,-18,.28);pour(201.31);ping(204.99,987,-15,-.1)
sw(206.0,-20,.6);wash(209.85,5.12,-30,98,490,'city')
ping(215.38,1318,-20);ping(218,987,-14,.18);ping(218.18,1318,-18,-.13)
Path('cue_v2.json').write_text(json.dumps(cue,ensure_ascii=False))
vox=voice()
_,song=wavfile.read('score.wav')
# Smooth narration ducking from 20 ms RMS. No time stretch, pitch correction or hard gating.
step=round(MIX['detector_window_ms']*R/1000)
curve=np.sqrt(np.mean(vox.reshape(-1,step)**2,axis=1)+1e-10)
key=ndimage.gaussian_filter1d(ndimage.maximum_filter1d(np.clip(curve/MIX['detector_rms'],0,1),size=MIX['peak_hold_windows']),MIX['smoothing_windows'])
gain=np.interp(np.arange(N)/step,np.arange(len(key)),db(MIX['music_gain_db']-MIX['duck_db']*key)).astype('f')
song*=gain[:,None]
for x,y,amp in [(55,77.4,.74),(167.6,175.8,.82),(183,201,1.08),(202.9,218,1.07)]:
 song[round(x*R):round(y*R)]*=amp
save('foley.wav',fx)
save('bed.wav',song)
master=vox[:,None]+song+fx
# Transparent look-ahead control on occasional summed peaks.
curve=np.max(abs(master.reshape(-1,96,2)),axis=(1,2))
gain=ndimage.gaussian_filter1d(np.minimum(1,.86/np.maximum(.1,ndimage.maximum_filter1d(curve,14,origin=-2))),2.2)
master*=np.interp(np.arange(N)/96,np.arange(len(gain)),gain).astype('f')[:,None]
save('mix.wav',master)
