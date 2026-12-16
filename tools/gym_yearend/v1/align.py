import numpy as np, json, re, difflib, wave, math, subprocess, sys, os, itertools
from pathlib import Path
from bisect import bisect
from PIL import Image
import art
F=os.environ.get("FFMPEG","../ffmpeg.exe")
def read(p):return json.loads(Path(p).read_text(encoding='utf8'))
def save(p,d):Path(p).write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf8')
rec=read("lines.json");cuts=read("cuts.json")
def letters(s):return re.sub("[^가-힣0-9]","",s)
def secfmt(t):
    h,r=divmod(round(t*1000),3600000);m,r=divmod(r,60000);s,ms=divmod(r,1000)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'
def display(s):
    for a,b in [('이 주','2주'),('스물네 번','24번'),('삼십만 원','30만 원'),('이천이십사 년 일월','2024년 1월'),('삼십삼 퍼센트','33%'),('구 센트','9센트')]:s=s.replace(a,b)
    return s.replace('“','').replace('”','').replace('‘','').replace('’','')
def align(n):
    src=rec[n-1]['script']; shorts=n>=7
    with wave.open(f'{n}.wav') as w:
        sr=w.getframerate();audio=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(float)/32768
    length=len(audio)/sr; step=sr//100
    energy=np.sqrt(np.mean(audio[:len(audio)//step*step].reshape(-1,step)**2,axis=1))
    good=np.flatnonzero(energy>max(.007,np.quantile(energy,.95)*.075))
    start=max(0,good[0]*.01-.075);end=min(length,good[-1]*.01+.13)
    rate=1.0
    if shorts:rate=max(1.,min(1.23,(end-start)/28.25))
    def conv(t):return round(max(0,(float(t)-start)/rate),4)
    dur=conv(end);frames=math.ceil((dur+(.94 if n in [6,7,8,9] else .31))*15)
    asr=read(f'{n}.json') if Path(f'{n}.json').exists() else []
    target=letters(src);spoken='';times=[]
    for a,b,s in asr:
        clean=letters(s);spoken+=clean;times+=list(np.linspace(a,b,len(clean),endpoint=False))
    match=difflib.SequenceMatcher(None,target,spoken,autojunk=False)
    xs=[0];ys=[start]
    for i,j,count in match.get_matching_blocks():
        for x in range(count):
            if i+x>0 and times[j+x]>=ys[-1] and times[j+x]<=end:
                xs.append(i+x);ys.append(times[j+x])
    xs.append(len(target));ys.append(end)
    def moment(pos):
        idx=len(letters(src[:pos]))
        return conv(np.interp(idx,xs,ys))
    changes=[];prev=-1
    for key,*data in cuts[str(n)]:
        if key.isdigit():
            i=int(key);pos=len('\n\n'.join(src.split('\n\n')[:i]))+(2 if i else 0)
        else:pos=src.find(key,prev+1)
        assert pos>prev,(n,key,prev,pos)
        changes.append([round(max(0,moment(pos)-.062),3),data]);prev=pos
    parts=[];s=0; mx=16 if shorts else 28
    for line in src.split('\n\n'):
        for m in re.finditer(r'[^.!?…]+(?:[.!?…]+[”]?|$)',line):
            words=list(re.finditer(r'\S+',m.group()));i=0
            while i<len(words):
                j=i+1
                while j<len(words) and words[j].end()-words[i].start()<=mx:j+=1
                if j<len(words):
                    cand=[(abs((words[h-1].end()-words[i].start())-mx*.82)-int(words[h-1].group().endswith(','))*3+int(h==len(words)-1)*4,h) for h in range(i+1,j+1)]
                    j=min(cand)[1]
                st=s+m.start()+words[i].start()
                ed=s+m.start()+words[j-1].end()
                parts.append((st,ed,display(src[st:ed])))
                i=j
        s+=len(line)+2
    subs=[]
    for i,(a,b,title) in enumerate(parts):
        beg=max(0,moment(a)-.025)
        if i==0:beg=0
        if not title.strip():continue
        if subs and (beg-subs[-1][0])<.51 and len(title)+len(subs[-1][1])<(21 if shorts else 34):
            subs[-1][1]+=' '+title
        else:subs.append([beg,title])
    cap=[[round(a,3),round(subs[i+1][0] if i<len(subs)-1 else dur+.22,3),title] for i,(a,title) in enumerate(subs)]
    save(f'plan{n}.json',dict(frames=frames,start=start,end=end,rate=rate,seconds=dur,cap=cap,shots=changes))
    print(n,'voice',length,'speed',round(rate,3),'duration',frames/15,'match',round(match.ratio(),3),'shots',len(changes),'subs',len(cap),'fast',[(b-a,txt)for a,b,txt in cap if b-a<.47])
    print('cut issues',[(round(b[0]-a[0],1),a[1][0]) for a,b in zip(changes,changes[1:]+[[dur]]) if b[0]-a[0]<.66 or b[0]-a[0]>7.8])
    if asr:
        print('diff',[(target[i:j],spoken[x:y]) for op,i,j,x,y in match.get_opcodes() if op!='equal' and max(j-i,y-x)>1])
def srt(caps):
    return '\n\n'.join(f'{i+1}\n{secfmt(a)} --> {secfmt(b)}\n{c}' for i,(a,b,c) in enumerate(caps))+'\n'
def draw(n,plan,t,sz=2):
    shots=plan['shots'];idx=max(0,bisect([a[0]for a in shots],t)-1)
    begin,data=shots[idx];end=shots[idx+1][0] if idx<len(shots)-1 else plan['seconds']
    cap=next((c for a,b,c in plan['cap'] if a<=t<b),'')
    return art.frame(n,data,t,min(1,(t-begin)/max(.1,end-begin)),cap,sz)
def preview(n):
    plan=read(f'plan{n}.json')
    arr=plan['shots'];short=n>6
    W,H,C=(180,320,5) if short else (320,180,4)
    im=Image.new('RGB',(W*C,H*math.ceil(len(arr)/C)), '#eee3cf')
    for i,(t,scene) in enumerate(arr):
        stop=arr[i+1][0] if i+1<len(arr) else plan['seconds']
        f=draw(n,plan,t+.61*(stop-t),1).resize((W,H))
        im.paste(f,(W*(i%C),H*(i//C)))
    im.save(f'grid{n}.jpg',quality=88)
    if n==1:art.frame(n,['donate','','','low','burst',''],1,.2,'',2,True).save('coverL06.jpg',quality=95)
    
if __name__=="__main__":
    for a in sys.argv[1:]:align(int(a));preview(int(a))
