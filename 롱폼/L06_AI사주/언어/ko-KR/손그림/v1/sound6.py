"""Original motifs, hand-timed captions and Korean voice master. Run from the episode folder."""
from pathlib import Path
import numpy as np, wave, math, json, subprocess, os, re
F=os.getenv('FFMPEG','ffmpeg')
S=48000
A=[0,16,34,63,100,133,153]
def command(*args):
    return subprocess.check_output([F,'-nostdin','-loglevel','error','-y',*map(str,args)])
def write(path,x):
    with wave.open(path,'wb') as w:
        w.setparams((2,2,S,0,'NONE','NONE'));w.writeframes((np.clip(x,-.998,.998)*32767).astype('<i2').tobytes())
def stamp(t):
    s=round(t*1000)
    return f'{s//3600000:02}:{s//60000%60:02}:{s//1000%60:02},{s%1000:03}'
def build():
    parts=Path('cue.txt').read_text('utf8').strip().split('\n/\n')
    clips=[]; time=0;cue=[];bounds=[];envs=[]
    for idx,block in enumerate(parts,1):
        vv=np.frombuffer(command('-i',f'act{idx}.wav','-af','highpass=f=70,acompressor=threshold=0.12:ratio=2.3:attack=8:release=95:makeup=1.25','-ar',S,'-ac',1,'-f','f32le','-'),'<f4').copy()
        vv*=.122/(np.mean(vv**2)**.5)
        vv[:170]*=np.linspace(0,1,170);vv[-470:]*=np.linspace(1,0,470)
        pad=[.46,.4,.33,.33,.38,.54][idx-1]
        bounds.append(round(time+pad,4))
        pp=[(float(z.split(' ',1)[0]),z.split(' ',1)[1]) for z in block.splitlines()]
        if idx==6:
            gap=1.05;at=round(46.9*S)
            vv=np.concatenate((vv[:at],np.zeros(round(gap*S),'f'),vv[at:]))
            pp[-1]=(pp[-1][0]+gap,pp[-1][1])
        for ii,(s,c) in enumerate(pp):
            end=pp[ii+1][0] if ii+1<len(pp) else len(vv)/S
            if idx==6 and ii==len(pp)-2:end=46.88
            cue.append([round(time+pad+s,3),round(time+pad+end,3),c])
        clips.extend([np.zeros(round(pad*S),'f'),vv])
        time+=pad+len(vv)/S
    assert len(cue)==153
    assert ''.join(''.join(c.split()) for a,b,c in cue)==''.join(Path('narration.txt').read_text('utf8').split())
    frames=math.ceil((time+1.24)*12)
    total=frames*S//12
    bounds.append(total/S)
    v=np.concatenate(clips)
    v=np.pad(v,[0,total-len(v)])
    levels=np.sqrt((v.reshape(-1,2000)**2).mean(axis=1))
    mouth=np.clip((levels-.015)*6,0,1)
    Path('timing.json').write_text(json.dumps(dict(cue=cue,acts=bounds,frames=frames,mouth=mouth.round(2).tolist()),ensure_ascii=False),'utf8')
    Path('L06_ko_v1.srt').write_text(''.join(f'{i+1}\n{stamp(a)} --> {stamp(b)}\n{c}\n\n' for i,(a,b,c) in enumerate(cue)),'utf8')
    print(frames,bounds,flush=True)
    return v,cue,bounds
def music(v,cues,bounds):
    n=len(v); m=np.zeros((n,2),'f');fx=np.zeros_like(m);rng=np.random.default_rng(61231)
    def tone(a,d,h,level,pan=0,style='key',end=None,target=m):
        k=round(a*S);l=min(n-k,round(S*d))
        if k<0 or l<10:return
        t=np.arange(l)/S;r=t/d
        p=2*np.pi*(h*t+.5*((end or h)-h)*t*r)
        env=(1-np.exp(-330*t))*np.exp(-r*4.7)*np.minimum(1,(1-r)*64)
        z=np.sin(p)+.23*np.sin(p*2.005)*np.exp(-t*7)+.12*np.sin(3.01*p)*np.exp(-t*5)
        if style=='felt':z=np.sin(p)+.48*np.sin(p*1.003)+.3*np.sin(p*2)*np.exp(-t*5);env*=(1-np.exp(-115*t))
        if style=='tock':z=np.sin(p)+.6*np.sin(p*1.47)+.24*np.sin(p*3.51)
        if style=='air':
            noise=rng.normal(0,1,l)
            z=np.convolve(noise,np.ones(int(h))/np.sqrt(h),'same');env=np.sin(np.pi*r)**2
        if style=='bell':z+=.3*np.sin(p*2.71)+.08*np.sin(p*5.38)
        if style=='ring':z=np.sin(p)+np.sin(2*np.pi*480*t);env=np.clip(t*70,0,1)*np.clip((d-t)*45,0,1)
        target[k:k+l]+=((z*env*level)[:,None])*np.array([1-pan,1+pan])
    hz=lambda key:440*2**((key-69)/12)
    T=lambda k:cues[k][0]
    def quiet(a,b,db):
        x,y=max(0,int(a*S)),int(b*S)
        up=int(S*.32)
        m[x:y]*=db
        m[x-up:x]*=np.linspace(1,db,up)[:,None]
        m[y:y+up]*=np.linspace(db,1,up)[:,None]
    for j in range(6):
        a=bounds[j];z=(bounds[j+1]-.48 if j<5 else T(147)-.55)
        root=[60,62,57,60,62,60][j]
        pattern=[[0,9,5,7],[5,4,9,2,5,7,0,0],[9,4,5,2],[0,4,5,7,9,2,5,7],[5,7,4,9,2,7,0,0],[5,4,2,0,5,9,7,0]][j]
        beat=60/[116,121,105,124,119,84][j]
        for i in range(math.floor((z-a)/beat)):
            u=a+i*beat;bar=i//4;step=i%4
            if z-u<.33:break
            off=pattern[bar%len(pattern)];h=root+off;third=3 if off in [2,4,9] else 4
            end=j==5
            if step==0 or (step==2 and not end):
                tone(u,1.6 if end else .83,hz(h-24+(7 if step==2 and bar%2 else 0)),.049,style='felt')
                if j in [1,3,4]:tone(u,.15,118,.035,end=48)
            if end:
                for ix,p in enumerate([0,7,third+12,14] if bar%2==0 else [7,12,7,third]):
                    if ix==step:tone(u,1.68,hz(h+p-12),.030,(-1)**ix*.18,'felt')
            else:
                if step%2:
                    tone(u,.13,532,.021,.13,'tock',388)
                    tone(u+.006,.061,7,.010,-.17,'air')
                if (bar%4<3 and step!=3) or step==1:
                    for pos,note in enumerate([0,third,7,14]):
                        tone(u+beat*.54+pos*.015,.40,hz(h-12+note),.014,.11*(pos-2))
                if (bar+j)%4<2 and step in ([0,2,3] if j!=2 else [0,3]):
                    shift=[0,7,third,12,14,7,0,third][(i+j*3)%8]
                    tone(u,.53,hz(h+shift),.023,(-1)**step*.29,'bell' if j==0 else 'key')
                if i%4==3:tone(u+.74*beat,.04,5,.006,.1,'air')
    for i,j,db in [(3,4,.07),(21,22,.08),(39,41,.12),(48,49,0),(62,63,.1),(86,87,.15),(109,113,0),(125,126,.05),(130,131,.12),(136,138,0),(146,147,.04)]:quiet(T(i),T(j),db)
    for j in range(1,6):quiet(bounds[j]-.48,bounds[j]-.05,.08)
    def sound(a,what):
        def play(dt,d,h,q,style='key',end=None,p=0):tone(a+dt,d,h,q,p,style,end,fx)
        if what in ('msg','cash','spark','ding'):
            notes={'msg':[76,81],'cash':[83,88,92],'spark':[72,76,79,84],'ding':[81]}[what]
            for i,x in enumerate(notes):play(i*.092,.53,hz(x),.043 if what!='cash' else .053,'bell',p=.17*(-1)**i)
        if what=='call':play(.03,.63,440,.029,'ring')
        if what=='thud':play(0,.34,189,.072,'tock',68);play(.025,.14,26,.017,'air')
        if what=='tick':play(.0,.11,860,.043,'tock',553)
        if what=='bloop':play(0,.18,320,.067,'key',824)
        if what=='drop':play(0,.42,494,.066,'key',118)
        if what=='swipe':play(0,.33,26,.019,'air')
        if what=='rewind':play(0,.53,373,.044,'key',1256);play(0,.42,19,.014,'air')
        if what=='keys':
            for i in range(5):play(i*.084,.045,760+i*21,.023,'tock',590,p=-.12)
        if what=='clock':
            for i in range(4):play(i*.49,.09,542+i%2*132,.027,'tock',488)
        if what=='heart':
            for i in range(3):
                play(i*.68,.16,114,.060,'key',61);play(i*.68+.19,.15,93,.043,'key',44)
    sound(.035,'msg');sound(T(4)-.50,'cash');sound(T(152)-1.03,'call')
    for kind,ids in {'msg':[1,16,21,60,147],'drop':[15,39,65,110,135],'keys':[22,24,34,66,94,113],'tick':[7,13,31,36,42,46,72,76,80,103,120,124,136],'bloop':[8,19,27,32,37,44,49,61,74,77,82,90,97,108,111,114,117,125,130],'swipe':[25,29,41,53,63,69,79,85,87,88,95,101,122,128],'ding':[10,33,56,71,92,119],'thud':[23,40,50,58,68,86,99,112,133],'rewind':[30],'clock':[51,59,105,123],'heart':[26,89,138,144],'spark':[5,35,62,78,96,109,131]}.items():
        for i in ids:sound(T(i)+.025,kind)
    sound(T(16)-.42,'rewind')
    for k in range(10):sound(T(36)+.12+k*.14,'tick')
    m[int(T(147)*S):]=0
    amp=np.sqrt((v.reshape(-1,2000)**2).mean(axis=1))
    duck=1-.30*np.clip(np.convolve(amp,np.ones(5)/5,'same')/.061,0,1)
    m.reshape(-1,2000,2)[:]*=duck[:,None,None]
    return .91*np.tanh((v[:,None]+m+fx)/.91)
if __name__=='__main__':
    v,c,b=build()
    x=music(v,c,b);write('raw6.wav',x)
    af='loudnorm=I=-14.5:TP=-1.8:LRA=8:print_format=json'
    log=subprocess.run([F,'-i','raw6.wav','-af',af,'-f','null','-'],capture_output=True,check=True).stderr.decode('utf8','replace')
    info=json.loads(log[log.rindex('{'):log.rindex('}')+1])
    af+=':linear=true:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}'.format(**info)
    command('-i','raw6.wav','-af',af,'-ar',S,'mix6.wav')
