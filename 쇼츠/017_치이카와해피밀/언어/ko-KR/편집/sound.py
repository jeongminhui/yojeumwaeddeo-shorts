"""Build revised Leda narration, captions and mix. Run from this directory with inputs as in README."""
import wave, numpy as np, json, subprocess as sp, sys
from pathlib import Path
fs=48000
folder=Path(__file__).resolve().parent
src=folder/"../../../렌더소스_B안/src"
wav=Path(sys.argv[1]) if len(sys.argv)>1 else src/'voice/narration_leda.wav'
music=Path(sys.argv[2]) if len(sys.argv)>2 else src/'mixkit/audio/m983.mp3'
f=wave.open(str(wav))
assert f.getframerate()==fs and f.getnchannels()==1
s=np.frombuffer(f.readframes(-1),'<i2').astype('f')/32768
# source clip boundaries encompass each word. Brief spaces for inhalations.
segments=[
 (1,.178,4.688,1.085,.114,[(.178,"햄버거 세트 사려고"),(1.717,"비 오는 새벽 4시부터"),(3.457,"줄을 섰대요")]),
 (2,4.966,9.458,1.062,.130,[(4.966,"지난 10일"),(6.015,"한국에 처음 나온"),(7.171,"맥도날드"),(7.831,"치이카와 해피밀이에요")]),
 (3,9.870,12.868,1.055,.112,[(9.870,"4,800원 세트에"),(11.368,"피규어가 하나씩인데")]),
 (4,13.152,15.493,1.00,.212,[(13.152,"문 열자마자"),(14.008,"품절된 매장도 있었어요")]),
 (6,19.598,22.548,1.05,.085,[(19.598,"8종을 두 번에 나눠"),(21.306,"4종씩 파니까")]),
 (7,22.703,25.035,1.00,.210,[(22.703,"모으려는 사람들이"),(23.910,"첫날 몰린 거죠")]),
 (8,25.600,27.662,1.00,.165,[(25.600,"남은 4종은"),(26.710,"17일에 나와요")]),
 (9,28.196,31.51,1.072,.31,[(28.196,"여러분은 한정판이면"),(30.085,"줄 서서라도 사시나요?")])
]
def tempo(samples,rate):
    if rate==1: return samples.copy()
    # High quality pitch-preserving, per-phrase time scaling. Keep level headroom.
    fmt=['-f','f32le','-ar',str(fs),'-ac','1']
    p=sp.run(['ffmpeg','-v','error',*fmt,'-i','pipe:0','-af',f'atempo={rate}',*fmt,'pipe:1'],input=np.r_[samples,np.zeros(3600,dtype='f')].tobytes(),capture_output=True,check=True)
    return np.frombuffer(p.stdout,'<f4')[:round(len(samples)/rate)].copy()
def save(name,a):
    with wave.open(name,'w') as g:
        g.setparams((1,2,fs,len(a),'NONE',''))
        g.writeframes((np.clip(a,-.999,.999)*32767).astype('<i2').tobytes())
def stamp(t):
    m=round(t*1000);return f'00:00:{m//1000:02},{m%1000:03}'
voice=np.array([],dtype='f')
caps=[]; seg=[]
for i,a,b,rate,gap,cc in segments:
    v=tempo(s[round(a*fs):round(b*fs)],rate)
    v[:380]*=np.linspace(0,1,380);v[-480:]*=np.linspace(1,0,480)
    begin=len(voice)/fs
    caps.extend([(round(begin+(t-a)/rate,3),tx) for t,tx in cc])
    seg.append([i,round(begin,3),round(begin+len(v)/fs,3),a,b,rate])
    voice=np.r_[voice,v,np.zeros(round(gap*fs),'f')]
frames=round(len(voice)/1600)
duration=frames/30
voice=voice[:frames*1600]*.83
save('Leda_v8.wav',voice)
meta=dict(frames=frames,duration=duration,segments=seg,captions=caps)
print(meta)
Path('timeline.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
Path('HappyMeal_v8.srt').write_text('\n'.join(f'{i+1}\n{stamp(a)} --> {stamp(b)}\n{t}\n' for i,((a,t),(b,_)) in enumerate(zip(caps,caps[1:]+[(duration,'')]))),encoding='utf-8-sig')
# Sound design: a small order chime, tray tap, toy box clicks, soft window rain
rng=np.random.default_rng(88)
fx=np.zeros(frames*1600)
def note(at,hz,vol,decay):
    p=round(at*fs); t=np.arange(round(decay*6*fs))/fs
    env=(1-np.exp(-t*520))*np.exp(-t/decay)
    m=vol*env*(np.sin(2*np.pi*hz*t)+.14*np.sin(2*np.pi*hz*2.006*t))
    fx[p:p+len(m)]+=m[:len(fx)-p]
def tap(at,vol):
    p=round(at*fs);t=np.arange(5500)/fs
    fx[p:p+len(t)]+=vol*(np.sin(750*t+17*(1-np.exp(-t*82)))+.18*rng.normal(size=len(t)))*np.exp(-42*t)*(1-np.exp(-t*820))
a=lambda i:seg[i][1]
note(.028,1174.66,.084,.129);note(.155,1567.98,.056,.109)
st=round(1.36*fs);en=round((a(1)+.2)*fs)
fx[st:en]+=rng.normal(size=en-st)*.009*np.minimum(1,np.minimum(np.arange(en-st),np.arange(en-st)[::-1])/14000)
for offset in [0,.11,.22,.33]:tap(a(4)+.16+offset,.073)
for et in [a(2)+.06,a(2)+1.45,a(3)+.89,a(6)+.11]:tap(et,.103)
note(a(6)+.17,987.77,.065,.135);note(a(6)+.285,1318.51,.047,.19)
save('foley.wav',fx)
sp.run(['ffmpeg','-v','error','-y','-i','Leda_v8.wav','-ss','0.49','-i',str(music),'-i','foley.wav','-filter_complex',f'[0:a]highpass=f=75,pan=stereo|c0=c0|c1=c0,volume=1.06[v];[1:a]aresample=48000,volume=-12.5dB,afade=t=in:d=0.09,afade=t=out:st={duration-.68}:d=0.65[bg];[2:a]pan=stereo|c0=c0|c1=c0[fx];[v][bg][fx]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.823:attack=5:release=60:level=false:latency=1,volume=-2dB[out]','-map','[out]','-ar','48000','mix.wav'],check=True)

