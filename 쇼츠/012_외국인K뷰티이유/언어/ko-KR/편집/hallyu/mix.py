from scipy.io import wavfile
import numpy as np,subprocess as sp,re,json
sr,x=wavfile.read('voice.wav')
assert sr==24000
y=np.zeros(654*800,dtype='int16')
for a,b in [(16.77,17.19),(13.04,13.50),(8.72,8.86),(6.90,7.36),(3.01,3.41)]:
 left,right=round(sr*a),round(sr*b)
 x[left-120:left]=(x[left-120:left]*np.linspace(1,0,120)).astype('int16')
 x[right:right+120]=(x[right:right+120]*np.linspace(0,1,120)).astype('int16')
 x=np.r_[x[:left],x[right:]]
y[:len(x)]=x
wavfile.write('cut/narration.wav',sr,y)
args=['ffmpeg','-loglevel','error','-y','-i','cut/narration.wav','-ss','0.49','-i','assets/m983.mp3']
fl=['[0:a]highpass=f=72,aresample=48000,pan=stereo|c0=c0|c1=c0,asplit=2[voice][key]','[1:a]aresample=48000,volume=-9dB,afade=t=in:d=0.08,afade=t=out:st=21.25:d=.53[music]'.replace('d=.53','d=0.53'),'[music][key]sidechaincompress=threshold=0.065:ratio=2.7:attack=12:release=260[duck]']
labels='[voice][duck]'
fx=[(0, 3005, -20), (3.026666666666667, 166, -20), (6.54, 166, -20), (9.283333333333333, 2568, -17), (13.59, 2364, -17), (15.31, 166, -21), (20.383333333333333, 1464, -18)]
for j,(t,n,db) in enumerate(fx,2):
 args+=['-i',f'assets/s{n}.mp3']
 fl.append(f'[{j}:a]aresample=48000,aformat=channel_layouts=stereo,volume={db}dB,adelay={round(t*1000)}:all=1[v{j}]');labels+=f'[v{j}]'
fl.append(labels+f'amix=inputs={2+len(fx)}:duration=first:normalize=0[final]')
sp.run(args+['-filter_complex',';'.join(fl),'-map','[final]','-c:a','pcm_f32le','cut/master.wav'],check=True)
norm='loudnorm=I=-14.5:TP=-1.8:LRA=8'
def run(af,extra):return sp.run(['ffmpeg','-hide_banner','-y','-i','cut/master.wav','-af',af]+extra,capture_output=True,check=True).stderr.decode()
m=json.loads(re.search(r'\{[^{}]+\}',run(norm+':print_format=json',['-f','null','-'])).group())
run(norm+':linear=true:'+':'.join(['measured_'+a+'='+m['input_'+a.lower()] for a in ['I','TP','LRA','thresh']])+':offset='+m['target_offset'],['-ar','48000','cut/mix.wav'])
