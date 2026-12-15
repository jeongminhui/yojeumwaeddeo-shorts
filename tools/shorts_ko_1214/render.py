"""요즘왜떠 12월 쇼츠 재편집. Python 3 / numpy scipy Pillow OpenCV / ffmpeg 5+."""
from pathlib import Path
import json,sys,subprocess as sp, math, os
import cv2,numpy as np
from scipy.io import wavfile
from PIL import Image,ImageFont,ImageDraw
cv2.setNumThreads(1)
fps=30
def sound(k,src,tempo,cues):
    sr,w=wavfile.read(src)
    assert sr==24000 and w.ndim==1
    frames=w[:len(w)//240*240].astype(float).reshape(-1,240)
    silence=(np.mean(frames**2,axis=1)**.5 < 210).astype(int)
    spans=np.flatnonzero(np.diff(np.r_[0,silence,0])).reshape(-1,2)
    mask=np.ones(len(w),dtype=bool)
    for a,b in spans:
        if b-a<=26:continue
        keep=21 if a/100<cues[-1]<b/100 else 16
        mid=(a+b)//2
        mask[(a+keep//2)*240:(b-keep//2)*240]=False
    x=w[mask].astype(float)/32768
    stops=[round(sumcount/tempo/sr*fps) for sumcount in (mask[:round(s*sr)].sum() for s in cues)]
    seconds=len(x)/sr/tempo
    N=math.ceil((seconds+.32)*fps)
    x=np.pad(x,(0,round((N/fps*tempo)*sr)-len(x)))
    # 간결한 코드 리듬과 마지막 두 음. 음성보다 약 23dB 낮게 배치.
    bed=np.zeros_like(x); beat=60/121*tempo
    def key(at,midi,level,decay=.115):
        a=round(at*sr);b=min(a+round(sr*decay*6),len(x))
        if a>=b:return
        t=np.arange(b-a)/sr
        ph=t*2*np.pi*440*2**((midi-69)/12)
        bed[a:b]+=level*(np.sin(ph)+.19*np.sin(2*ph))*np.exp(-t/decay)*np.minimum(1,t/.006)
    for i in range(int((seconds-1.3)*tempo/beat)):
        chord=[[41,57,60,64],[43,59,62,65],[40,55,59,62],[45,60,64,67]][i//4%4]
        if i%4 in (0,2):key(i*beat,chord[0],.86,.14)
        if i%4 in (0,1,3):
            for j,n in enumerate(chord[1:]):key((i+.5)*beat+j*.012,n,.25,.1)
    key(seconds*tempo-.12,76,.42,.085);key(seconds*tempo+.02,79,.39,.08)
    bed*=np.clip((len(x)-np.arange(len(x)))/sr/.11,0,1)
    mix=x+bed*(np.std(x)/np.std(bed)*.067)
    tmp='out/'+k+'-temp.wav'
    wavfile.write(tmp,sr,(mix/max(abs(mix)) *30600).astype('int16'))
    sp.run(['ffmpeg','-loglevel','error','-y','-i',tmp,'-af',f'highpass=f=70,atempo={tempo},loudnorm=I=-15:TP=-1.6:LRA=6,aresample=48000,apad','-t',str(N/fps), 'out/'+k+'-mix.wav'],check=True)
    os.remove(tmp)
    return stops+[N]

def overlay(k,text,top):
    tile=Image.new('RGB',(1080,1920-top),'#070808' if k in ('mega','Onnuri','skz') else '#070a10')
    d=ImageDraw.Draw(tile)
    fontpath=os.getenv('FONT_KR','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
    blue=k in ('skz','beauty2','beauty3','device')
    accent='#54caff' if blue else '#ffda20'
    lines=text.split('/')
    for j,line in enumerate(lines):
        size=78
        while True:
            f=ImageFont.truetype(fontpath,size,index=1)
            parts=line.split('*')
            lens=[d.textlength(p,font=f) for p in parts]
            if sum(lens)<916:break
            size-=2
        x=515-sum(lens)/2
        for i,(p,w) in enumerate(zip(parts,lens)):
            color=accent if i%2 else 'white'
            d.text((x,1430-top+(j-(len(lines)-1)/2)*99),p,font=f,anchor='lm',fill=color,stroke_width=1,stroke_fill=color)
            x+=w
    return np.ascontiguousarray(np.asarray(tile)[:,:,::-1])
def stamp(frame):
    ms=round(frame*1000/fps)
    return '00:00:%02d,%03d'%divmod(ms,1000)
def render(k,src,wav,cfg):
    tempo,cues,scenes,words=cfg
    caps=words.split('|')
    ticks=sound(k,wav,tempo,cues)
    print(k,ticks,flush=True)
    assert len(ticks)-1==len(caps)==len(scenes)
    with open('out/'+k+'.srt','w') as s:
        for a,b,word in zip(ticks,ticks[1:],caps):
            print(f'{caps.index(word)+1}\n{stamp(a)} --> {stamp(b)}\n'+word.replace('*','').replace('/','\n')+'\n',file=s)
    v=cv2.VideoCapture(str(src))
    assert v.get(3)==1080 and v.get(4)==1920 and v.get(5)==30
    cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-i','out/'+k+'-mix.wav','-c:v','libx264','-threads','4','-preset','fast','-crf','22','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','out/'+k+'.mp4']
    p=sp.Popen(cmd,stdin=sp.PIPE)
    last=-1
    for a,b,(lo,hi),caption in zip(ticks,ticks[1:],scenes,caps):
        top={'mega':1290,'Onnuri':1290,'skz':1290,'happy':1255,'beauty3':1250}.get(k,1240)
        panel=overlay(k,caption,top)
        for j in range(a,b):
            idx=int(30*(lo+(hi-lo)*(j-a)/(b-a)))
            if idx<last or idx>last+9:
                v.set(1,idx);last=idx-1
            if idx>last:
                for _ in range(idx-last):assert v.grab()
                ok,fr=v.retrieve()
                assert ok
                last=idx
            fr[top:]=panel
            if k in ('mega','Onnuri','skz') and idx>=round(30*{'mega':1.5,'Onnuri':2,'skz':2}[k]):
                fr[345:360,85:970]=(53,52,52)
                fr[345:360,85:85+int(885*j/ticks[-1])]=(250,194,68) if k=='skz' else (18,218,255)
            p.stdin.write(fr.data)
    p.stdin.close();assert p.wait()==0
    v.release()
if __name__=='__main__':
    Path('out').mkdir(exist_ok=True)
    plan=json.load(open('plan.json'))
    for k in sys.argv[1:] or plan:
        render(k,'transfer/'+k+'.mp4','voice/'+k+'.wav',plan[k])
