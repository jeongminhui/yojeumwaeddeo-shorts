"""032. 내 첫 도복 · original plucked pop with a childhood piano motif and Foley."""
from voice import *
sr=48000
L=json.loads(Path('timing_v1.json').read_text(encoding='utf8'))['frames']*3200
M=np.zeros((L,2));F=np.zeros_like(M);rng=np.random.default_rng(29)
freq=lambda n:440*2**((n-69)/12)
def sound(st,d,amp,f,kind='p',pan=0,end=0,fx=False):
    a=int(st*sr);z=min(L-a,int(d*sr))
    if z<2:return
    t=np.arange(z)/sr;u=t/d;phase=2*np.pi*t*(f+.5*u*((end or f)-f))
    env=(1-np.exp(-690*t))*np.exp(-4.6*u)*np.minimum(1,(1-u)*13)
    y=np.sin(phase)+.32*np.sin(phase*2.002)*np.exp(-t*10)+.12*np.sin(phase*3.002)*np.exp(-t*17)
    if kind=='piano':
        y=.53*(np.sin(phase*.998)+np.sin(phase*1.002))+.32*np.sin(phase*2.001)+.19*np.sin(phase*3.013)*np.exp(-t*3)
        env=(1-np.exp(-t*360))*np.exp(-3.8*u)*np.minimum(1,(1-u)*9)
    if kind=='wood':y+=.53*np.sin(phase*1.54)+.26*np.sin(phase*2.93)
    if kind=='bell':y+=.28*np.sin(phase*2.48)+.127*np.sin(phase*5.1)
    if kind in ['sweep','hit']:
        r=rng.normal(0,1,z);y=np.convolve(r,np.ones(int(f))/math.sqrt(f),'same')
        if kind=='sweep':env=np.sin(np.pi*u)**2
    if kind=='soft':
        y+=.6*np.sin(phase*1.002)
        env=np.sin(u*np.pi)**1.36
    (F if fx else M)[a:a+z]+=amp*(y*env)[:,None]*np.array([1-pan,1+pan])
def s(at,f,f2=0,d=.17,v=.07,style='p',pan=0):
    sound(at,d,v,f,style,pan,f2,True)
def ch(at,notes,spacing=.069,amp=.048):
    for j,n in enumerate(notes):s(at+spacing*j,freq(n),d=.53,v=amp,style='bell',pan=.17*(-1)**j)
def score():
    chords=[(50,54,57,61),(47,50,54,57),(43,47,50,54),(45,49,52,59),(42,45,49,52),(47,50,54,57),(43,47,50,54),(45,49,52,55),(50,54,57,61),(45,49,52,59)]
    for i in range(40):
        t=i*.48; chord=chords[i//4]
        if 2.35<t<3.42 or 12.07<t<12.94 or 18.18<t<18.98:continue
        if i%2==0:
            sound(t,.49,.077,freq(chord[0]-12+(7 if i%4 else 0)))
            sound(t,.115,.048,118,end=47)
        else:
            sound(t,.084,.042,470,'wood',.14,299)
            sound(t,.068,.018,4,'hit',-.09)
        for j,k in enumerate(chord[1:]):sound(t+.23+.013*j,.31,.018,freq(k+12),'p',(j-1)*.25)
        if i%8 in [0,3,4,6,7]:
            sound(t+.015,.35,.024,freq(chord[[2,3,2,1,3,2,1,2][i%8]]+12),'wood',.27*(-1)**i)
        sound(t+.354,.042,.012,2,'hit',-.2)
    # The piano is the one heard on screen. Its three notes return at the high five.
    for j,n in enumerate([62,66,69,66,62,66,69,74,73]):
        sound(19.407+.25*j,.71,.043,freq(n),'piano',.16*(-1)**j)
    for j,tri in enumerate([[47,54,62,66],[43,50,59,62],[50,57,61,66],[45,52,59,61],[43,50,59,62],[45,52,57,61],[50,57,62,66]]):
        t=19.44+j*1.76
        for k,n in enumerate(tri):sound(t+.014*k,1.89,.0085,freq(n),'soft',.2*(-1)**k)
        for k,n in enumerate([tri[0]-12,tri[2],tri[1],tri[3],tri[2]+12,tri[3],tri[1],tri[2]]):
            sound(t+.22*k,.77,.056 if not k else .018,freq(n),'piano',.2*(-1)**k)
        if j in (3,4,5):
            for b in (0,.88):sound(t+b,.15,.032,106,end=52)
    ch(.045,[74,81],.068,.049);s(.72,9,d=.28,v=.017,style='sweep')
    s(1.457,390,920,.215,.085);s(2.453,540,936,.27,.065);s(2.93,545,109,.36,.079)
    for j in range(3):s(3.57+.175*j,384+j*45,725,.135,.059)
    s(4.9,34,d=.69,v=.034,style='sweep',pan=-.26)
    for x in [5.35,5.54]:
        s(x,493,445,.194,.057,'wood');s(x,659,623,.163,.025)
    s(7.035,36,d=.75,v=.031,style='sweep',pan=.25)
    s(7.74,440,125,.17,.088,'wood');s(7.806,250,118,.14,.066,'wood')
    ch(8.17,[69,74],.056,.043)
    s(9.58,7,d=.28,v=.034,style='sweep');s(9.64,916,412,.107,.09,'wood')
    s(10.463,350,975,.23,.059);s(12.23,503,132,.35,.07)
    for j in range(3):
        s(12.78+j*.23,530,221,.13,.044,'wood')
        s(13.65+j*.094,464+j*90,733+137*j,.165,.072)
    s(15.52,6,d=.29,v=.041,style='sweep');s(15.728,402,178,.168,.095,'wood');ch(15.84,[78,81])
    s(16.99,382,234,.11,.065,'wood');s(17.21,384,204,.14,.06,'wood');s(17.53,321,882,.18,.067)
    s(18.218,14,d=.236,v=.028,style='sweep');s(18.506,191,67,.32,.124,'wood');s(18.504,8,d=.133,v=.076,style='hit')
    s(21.98,13,d=.39,v=.034,style='sweep');s(22.22,234,75,.219,.101,'wood')
    ch(22.894,[66,73,78],.079,.036)
    s(24.39,17,d=.395,v=.026,style='sweep')
    ch(24.89,[66,69,74],.087,.043)
    s(26.37,26,d=.73,v=.028,style='sweep');ch(27.032,[69,78],.127,.05)
    s(28.555,11,d=.26,v=.032,style='sweep')
    for t in [28.717,28.729,28.745]:s(t,6,d=.106,v=.055,style='hit')
    s(28.708,526,198,.18,.078,'wood')
    ch(28.778,[74,78,81],.075,.04)
    ch(30.229,[62,66,69,74],.084,.062)
    for mat,gain in [(M,.13),(F,.074)]:
        for delay in [.093,.161]:mat[int(sr*delay):]+=gain*mat[:-int(sr*delay),::-1]
    M[-31200:]*=np.linspace(1,0,31200)[:,None]
def mix():
    score()
    raw=sp.check_output([FF,'-v','error','-i','032_voice_v1.wav','-af','acompressor=threshold=0.18:ratio=2.15:attack=6:release=79:makeup=1.25','-f','f32le','-'])
    v=np.frombuffer(raw,dtype='<f4').astype(float)
    v=np.pad(v,(0,L-len(v)));v*=.123/np.std(v)
    power=np.sqrt(np.mean(v.reshape(-1,320)**2,axis=1))
    gain=1-.345*np.clip(np.convolve(power,np.ones(24)/24,'same')/.052,0,1)
    gain=np.interp(np.arange(L),np.arange(len(gain))*320,gain)
    music=M*gain[:,None]*1.38
    print('RMS v/music/fx',*[round(20*np.log10(np.std(a)),2) for a in [v,music,F]])
    x=v[:,None]+music+F
    x=.92*np.tanh(x/.92)
    with wave.open('raw.wav','wb') as w:
        w.setparams((2,2,sr,0,'NONE','NONE'));w.writeframes(np.int16(x*32767).tobytes())
    af='loudnorm=I=-14.5:TP=-1.6:LRA=8:print_format=json'
    def loud(af,dest):
        return sp.run([FF,'-y','-hide_banner','-i','raw.wav','-af',af,'-ar','48000']+dest,capture_output=True,check=True).stderr.decode(errors='ignore')
    o=loud(af,['-f','null','-']); vals=json.loads(o[o.rindex('{'):o.rindex('}')+1])
    ast=af+':linear=true:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}'.format(**vals)
    print(loud(ast,['mix.wav'])[-353:])
if __name__=='__main__':mix()
