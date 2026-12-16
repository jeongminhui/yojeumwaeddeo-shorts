"""Original plucked score, comic action cues and voice side-chain. No sample pack."""
import numpy as np
import subprocess
sr=48000
events={
23:[(.03,'bell'),(1.14,'up'),(2.52,'step'),(4.22,'pop'),(5.87,'ice'),(6.34,'pour'),(7.51,'pour'),(8.65,'up'),(9.65,'tick'),(10.51,'low'),(11.54,'pop'),(14.16,'up'),(16.06,'up'),(17.08,'bell'),(19.22,'step'),(20.42,'wheel'),(21.49,'chime'),(23.31,'pop')],
24:[(.06,'pop'),(1.49,'tick'),(2.36,'up'),(3.18,'bell'),(4.49,'pop'),(5.61,'air'),(7.69,'step'),(8.86,'low'),(10.05,'up'),(11.72,'wind'),(13.29,'step'),(15.12,'bell'),(17.21,'zip'),(19.02,'pop'),(20.06,'low'),(22.27,'chime'),(24.34,'slide'),(25.42,'up'),(26.31,'pop')],
25:[(.05,'tick'),(.86,'bell'),(2.56,'step'),(3.42,'tick'),(4.84,'pop'),(5.11,'pop'),(5.38,'pop'),(5.65,'pop'),(5.92,'pop'),(6.42,'low'),(7.83,'slide'),(9.04,'tick'),(10.0,'pop'),(10.97,'chime'),(12.06,'step'),(14.09,'up'),(15.42,'bell'),(16.79,'low'),(18.17,'wheel'),(19.65,'step'),(20.83,'tick'),(22.12,'slide'),(23.28,'ice'),(24.12,'chime')],
27:[(.05,'pop'),(1.28,'low'),(2.55,'wind'),(3.85,'tick'),(4.61,'wheel'),(6.24,'up'),(8.56,'tick'),(9.65,'air'),(11.91,'step'),(13.62,'slide'),(14.89,'pop'),(16.14,'tick'),(17.66,'up'),(19.41,'bell'),(20.57,'zip'),(22.53,'tick'),(23.67,'pop'),(24.59,'chime')]}
def compose(n,frames,script,ffmpeg):
    length=frames*sr//15;out=np.zeros((length,2));fx=np.zeros_like(out)
    raw=subprocess.check_output([ffmpeg,'-loglevel','error','-i',str(n)+'.wav','-af','highpass=f=68,acompressor=threshold=0.14:ratio=2.2:attack=8:release=85:makeup=1.3','-ar','48000','-ac','1','-f','f32le','-'])
    v=np.frombuffer(raw,'<f4').astype(float)
    v=np.pad(v,(0,length-len(v)));v*=.126/np.sqrt(np.mean(v**2))
    rng=np.random.default_rng(n)
    def play(a,dur,amp,f,end=None,pan=0,where=out,kind='pluck'):
        j=round(a*sr);k=min(length-j,round(sr*dur))
        if j<0 or k<=1:return
        t=np.arange(k)/sr;u=t/dur
        h=2*np.pi*(f*t+((end if end is not None else f)-f)*t*u*.5)
        env=(1-np.exp(-t*540))*np.exp(-5*u)*np.minimum(1,(1-u)*20)
        q=np.sin(h)+.3*np.sin(h*2.003)*np.exp(-12*t)+.18*np.sin(h*3.01)*np.exp(-24*t)
        if kind=='wood':q=np.sin(h)+.62*np.sin(h*1.57)+.22*np.sin(h*3.6)
        if kind=='ring':q=np.sin(h)+.23*np.sin(h*2.7)+.15*np.sin(h*4.11)
        if kind=='noise':
            z=rng.normal(0,1,k);z=np.convolve(z,np.ones(int(f))/np.sqrt(f),'same')
            q=z;env=np.sin(np.pi*u)**1.8
        where[j:j+k]+=((q*env*amp)[:,None])*np.array([1-pan,1+pan])
    root,bpm,order={23:(60,132,[0,5,9,7]),24:(57,124,[0,7,5,3]),25:(62,136,[0,9,5,7]),27:(59,128,[5,7,0,9])}[n]
    beat=60/bpm;freq=lambda m:440*2**((m-69)/12)
    for k in range(int((script[-1][1]-.15)/beat)):
        a=k*beat;deg=order[k//4%4];h=root+deg;third=3 if deg==9 else 4
        if any(b-.2<a<b+.05 and typ in ['low','bell','chime'] for b,typ in events[n]):continue
        if k%2==0:
            play(a,.44,.079,freq(h-24+(7 if k%4 else 0)),pan=-.04);play(a,.13,.037,107,54)
        if k%4 in [1,3]:
            play(a,.075,.024,608,382,.07,kind='wood')
            play(a,.048,.009,2,pan=.1,kind='noise')
        if k%4!=3 or k//4%2:
            for i in [0,third,7]:play(a+.53*beat+i*.001,.24,.017,freq(h-12+i),pan=(i-3)*.075)
        if k%8 in [0,1,3,6,7]:
            note=[7,12,third,7,12,third,0,third][(k+n)%8]
            play(a+.01,.28,.026,freq(h+note),pan=.2*(-1)**k)
        if k%2:play(a+beat*.76,.04,.009,3,pan=-.25,kind='noise')
    for i,(a,typ) in enumerate(events[n]+[(script[-1][1]+.02,'chime')]):
        a-=.012
        def fxnote(dt,dur,amp,f,end=None,pan=0,kind='ring'):play(a+dt,dur,amp,f,end,pan,fx,kind)
        if typ in ('chime','bell','ice'):
            notes={'bell':[7,16],'chime':[0,4,7,12],'ice':[14,21,18,26]}[typ]
            for j,p in enumerate(notes):
                fxnote(j*(.085 if typ=='chime' else .059),.32 if typ=='ice' else .51,.039 if typ=='ice' else .055,freq(root+12+p),pan=.16*(-1)**j)
        if typ in ('tick','pop','step','up','low'):
            pitch={'tick':(1024,713),'pop':(305,810+i%5*61),'step':(390,159),'up':(302,1190),'low':(440,109)}[typ]
            fxnote(0,{'up':.26,'low':.42,'tick':.09}.get(typ,.16),.087,*pitch,.1*(-1)**i,'wood' if typ in ('step','tick') else 'pluck')
            if typ=='step':fxnote(.13,.13,.05,312,150,kind='wood')
        if typ in ('air','wind','slide','wheel','zip','pour'):
            dur={'air':.56,'wind':1.15,'slide':.32,'wheel':.65,'zip':.28,'pour':.68}[typ]
            fxnote(0,dur,.025 if typ!='wind' else .013,20 if typ!='zip' else 6,kind='noise')
            if typ=='pour':
                for j in range(16):
                    p=rng.uniform(320,830);fxnote(.038*j,.09,.03,p,p*1.5,rng.uniform(-.2,.2),'pluck')
            elif typ=='wheel':
                for j in range(7):fxnote(j*.09,.055,.034,490,250,.2,kind='wood')
            elif typ=='zip':fxnote(.02,dur,.043,412,1344,kind='pluck')
    block=480
    power=np.sqrt((v[:len(v)//block*block].reshape(-1,block)**2).mean(axis=1))
    duck=1-.35*np.clip(np.convolve(power,np.ones(16)/16,'same')/.061,0,1)
    env=np.interp(np.arange(length),np.arange(len(duck))*block,duck)
    a=v[:,None]+out*env[:,None]+fx
    return .91*np.tanh(a/.91)
