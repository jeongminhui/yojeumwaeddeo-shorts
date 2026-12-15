"""한국어 원음 기준 컷/자막 정렬과 오리지널 배경음."""
import wave, re, json, difflib, math
from pathlib import Path
import numpy as np
R=24000
def wavread(path):
    with wave.open(str(path)) as w:
        assert w.getnchannels()==1 and w.getsampwidth()==2
        y=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype('f')/32768
        if w.getframerate()!=R:
            y=np.interp(np.arange(0,len(y),w.getframerate()/R),np.arange(len(y)),y).astype('f')
    return y

def cv(text):
    for raw,target in [('지에스이십오','GS25'),('씨유','CU'),('십일월','11월'),('이천이십오 년','2025년'),('사십이 퍼센트','42%'),('삼십오 퍼센트','35%'),('백사십일 퍼센트','141%'),('이만 원대','2만 원대'),('삼십만 원','30만 원'),('일곱 배 반','7.5배'),('백 곳','100곳'),('구십사만 장','94만 장'),('구십팔만','98만'),('만 사백 명','10,400명'),('씨디','CD'),('케이팝','K팝'),('스이아츠','SUIATSU'),('천오백 원','1,500원'),('천백 원','1,100원'),('천육백 원','1,600원'),('십만 원이 들고','10만 원이 들고'),('칠십만 원','70만 원'),('오십만 원','50만 원'),('이십만 원','20만 원'),('오천 원','5,000원'),('삼천 원','3,000원'),('이천 원','2,000원'),('천 원','1,000원'),('오백 원','500원'),('육백 원','600원'),('칠백 원','700원'),('삼백 원','300원'),('백 원','100원'),('천 개','1,000개'),('백 개','100개')]:
        text=text.replace(raw,target)
    return text

def clean(s):return re.sub('[^가-힣0-9a-zA-Z]','',cv(s).lower())
def align(parts,words,y):
    loc=np.cumsum([0]+[len(clean(s)) for s in parts])
    src=''.join(map(clean,parts))
    hyp='';ts=[]
    for a,b,w in words:
        s=clean(w)
        if not s:continue
        hyp+=s
        ts.extend(np.linspace(max(a,b-len(s)*.26),b,len(s),endpoint=False))
    mt=difflib.SequenceMatcher(a=src,b=hyp,autojunk=False)
    xs=[];ys=[]
    for ii,jj,n in mt.get_matching_blocks():
        for k in range(n):
            xs.append(ii+k);ys.append(ts[jj+k])
    dur=len(y)/R
    rms=np.sqrt(np.mean(y[:len(y)//240*240].reshape(-1,240)**2,axis=1)+1e-10)
    voiced=np.where(rms>max(.006,np.quantile(rms,.92)*.12))[0]
    start,end=voiced[0]*.01,(voiced[-1]+1)*.01
    cuts=[0.]
    if len(xs)<len(src)*.52:xs,ys=[],[]
    xp=[-1]+xs+[len(src)];yp=[start]+ys+[end]
    for j,pos in enumerate(loc[1:-1]):
        target=float(np.interp(pos,xp,yp))
        lo=max(cuts[-1]+.48,target-.26)
        hi=min(dur-(len(parts)-j-1)*.50,target+.27)
        if hi<lo: hi=lo+.02
        c=np.arange(int(lo*100),max(int(lo*100)+1,int(hi*100)))
        c=np.clip(c,0,len(rms)-1)
        cost=(c*.01-target)**2+np.minimum(.10,np.convolve(rms,[.2,.4,.4],mode='same')[c]*1.7)
        point=c[np.argmin(cost)]*.01
        cuts.append(round(max(cuts[-1]+.46,point-.025),3))
    print('시점',round(dur,2),'초, 문자 일치',round(mt.ratio(),3),'최단 구간',round(min(np.diff(cuts+[dur])),2),flush=True)
    return cuts,mt.ratio()

def album_edit(y):
    """앨범명 오독을 덜어낸다. 같은 원음의 '장이에요'에서 어미만 가져온다."""
    s=R
    b=y.copy()
    b[round(35.01*s):round(36.15*s)]=0
    end=round(34.965*s)
    seg=y[round(45.025*s):round(45.49*s)].copy()
    seg[:144]*=np.linspace(0,1,144)
    seg[-144:]*=np.linspace(1,0,144)
    b[end:end+len(seg)]=seg*.91
    b[round(32.65*s):round(35.9*s)]=b[round(32.49*s):round(35.74*s)].copy()
    return b

def timeline(folder,jobs,plan):
    captions=[];shots=[];audio=[];chapters=[];offset=0
    for n,(job,section) in enumerate(zip(jobs,plan['s'].split('\n\n'),strict=True)):
        src=folder/'내레이션'/job['name']
        y=wavread(src.with_suffix('.wav'))
        asr=src.with_suffix('.asr.json')
        words=json.loads(asr.read_text()) if asr.exists() else []
        lines=[];entries=[]
        for row in section.splitlines():
            asset,*texts=row.split('|')
            entries.append((asset,len(lines)))
            lines+=texts
        assert ' '.join(lines)==job['script'],('불일치',job['name'],' '.join(lines))
        cuts,match=align(lines,words,y)
        if job['name']=='L03-1':
            # 원음과 원본 TTS 입력 문자열은 변경하지 않고 편집본에만 적용.
            idx=lines.index("스트레이 키즈의 일본 미니 앨범, 스이아츠예요.")
            y=album_edit(y)
            lines[idx]="스트레이 키즈의 일본 미니 앨범이에요."
            cuts[idx]=33.045
        chapters.append(dict(time=round(offset,3),title=plan.get('chapters',[plan['k']])[n],match=round(match,3)))
        for asset,ix in entries:
            image,*info=asset.split('~')
            assert len(info) in (0,3),info
            shots.append(dict(at=round(cuts[ix]+offset,3),photo=image,info=info,chapter=n))
        for j,t in enumerate(lines):captions.append(dict(at=round(cuts[j]+offset,3),text=cv(t)))
        audio.append(y*np.clip(.175/np.sqrt(np.mean(y**2)),.4,4))
        audio.append(np.zeros(6000 if n<len(jobs)-1 else 10800,'f'))
        offset=sum(map(len,audio))/R
    for seq in (shots,captions):
        for j,v in enumerate(seq):v['end']=seq[j+1]['at'] if j<len(seq)-1 else round(offset,3)
    return np.concatenate(audio),shots,captions,chapters

def mix(y,i,shots,filename):
    """가벼운 전자 피아노, 베이스, 브러시와 전환음을 합성한다."""
    beat=60/[112,106,110,114,116,92,96][i]
    root=[55,50,53,52,55,50,53][i]
    chords=[(0,4,7,11),(-3,0,4,7),(-7,-3,0,4),(-5,-1,2,9)]
    rng=np.random.default_rng(710+i)
    bg=np.zeros_like(y)
    def add(at,d,n,v,typ='key'):
        j=int(at*R)
        if j>=len(y) or j<0:return
        t=np.arange(min(len(y)-j,round(d*R)))/R
        w=2*math.pi*440*2**((n-69)/12)*t
        if typ=='hat':
            noise=rng.normal(0,1,len(t)+1)
            tone=np.diff(noise)*np.exp(-67*t)*.55
        elif typ=='kick':tone=np.sin(2*np.pi*(51*t-1.8*np.exp(-40*t)))*np.exp(-22*t)
        elif typ=='bass':tone=(np.sin(w)+.2*np.sin(2*w))*np.exp(-3.3*t)
        elif typ=='cue':tone=(np.sin(w+.6*np.sin(2*w))+.12*np.sin(w*3))*np.exp(-14*t)
        else:tone=(np.sin(w)+.30*np.sin(2*w+.1)+.08*np.sin(3.01*w))*np.exp(-4.6*t)
        bg[j:j+len(t)]+=v*tone*np.minimum(1,t*(400 if typ in ('cue','hat','kick') else 90))*np.minimum(1,(d-t)*30)
    for b in range(math.ceil(len(y)/(R*beat*4))):
        at=b*beat*4
        ch=chords[(b+(i%2))%4]
        for a in ([0,1.75,3.] if i<5 else [0,2.5]):
            add(at+a*beat,.70,root-12+ch[0],.065,'bass')
        for k,x in enumerate(ch):
            add(at+beat*(.03*k),1.25,root+12+x,.022)
            if b%4!=3:add(at+beat*(2.45+.045*k),.8,root+12+x,.017)
        for q in [0,2]:
            add(at+beat*q,.23,0,.051,'kick')
            add(at+beat*(q+1),.13,0,.019,'hat')
        for q in range(4):add(at+beat*(q+.54),.09,0,.009,'hat')
        if b%8 in (0,1,4,6):
            for k,degree in enumerate([2,3,1] if b%2 else [3,1,2]):
                add(at+beat*(.48+k*.5),.32,root+24+ch[degree],.013)
    for j,sh in enumerate(shots):
        if sh['info'] or j==0 or j==len(shots)-1:
            add(sh['at']+.018,.27,root+19,.052,'cue')
            add(sh['at']+.108,.30,root+24,.043,'cue')
        elif j%3==1:add(sh['at'],.12,root+14,.032,'cue')
    n=len(y); env=np.arange(n)
    rms=np.sqrt(np.mean(np.pad(y,(0,(-n)%1200)).reshape(-1,1200)**2,axis=1))
    ctrl=1-np.minimum(.42,np.convolve(rms,np.ones(5)/5,'same')*3.8)
    bg*=np.interp(env,np.arange(len(ctrl))*1200,ctrl)*np.minimum(1,(n-env)/(R*.65))*(.92 if i<5 else .68)
    out=np.tanh(y*.98+bg)
    with wave.open(str(filename),'wb') as w:
        w.setparams((1,2,R,0,'NONE','NONE'))
        w.writeframes(np.int16(out*31200).tobytes())

def tc(t):
    ms=round(t*1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
def srt(seq):
    return '\n'.join(f"{k+1}\n{tc(c['at'])} --> {tc(c['end'])}\n{c['text']}\n" for k,c in enumerate(seq))