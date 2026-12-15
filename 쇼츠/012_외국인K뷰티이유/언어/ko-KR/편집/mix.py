"""Build both voice edits, music ducking and sidecars. Run in the editing directory."""
from pathlib import Path
import os, json, subprocess as sp, wave, re
from array import array
os.chdir(Path(__file__).parent)
root=Path('..')
for v in ['v2','v3']:
    tl=json.loads(Path(v,'timeline.json').read_text('utf-8'))
    name='KBeauty_'+v
    voice=root/'내레이션'/(name+'_edited.wav')
    dur=tl['duration']
    with wave.open(str(root/'내레이션'/(name+'_Leda.wav')),'rb') as f:
        rate=f.getframerate()
        assert (rate,f.getnchannels(),f.getsampwidth())==(24000,1,2)
        samples=array('h',f.readframes(f.getnframes()))
    for a,b in reversed(tl['edits']):
        s,e=round(rate*a),round(rate*b)
        for j in range(120):
            samples[s-1-j]=round(samples[s-1-j]*j/120)
            samples[e+j]=round(samples[e+j]*j/120)
        del samples[s:e]
    samples.extend([0]*(round(rate*dur)-len(samples)))
    with wave.open(str(voice),'wb') as out:
        out.setparams((1,2,rate,0,'NONE','not compressed'))
        out.writeframes(samples.tobytes())
    stamp=lambda t:'00:00:%02d,%03d'%divmod(round(t*1000),1000)
    srt=''.join(f"{idx}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text'].replace('**','')}\n\n" for idx,c in enumerate(tl['captions'],1))
    (root/'자막'/(name+'.srt')).write_text(srt.rstrip()+'\n',encoding='utf-8-sig')
    mus=tl['music']
    params=['ffmpeg','-loglevel','error','-y','-i',str(voice),'-ss',str(mus['offset']),'-t',str(dur),'-i','assets/'+mus['file']]
    boost='1.0' if v=='v2' else '3.0'
    fc=[f'[0:a]highpass=f=72,aresample=48000,volume={boost}dB,pan=stereo|c0=c0|c1=c0,asplit=2[vo][key]',
        f'[1:a]aresample=48000,volume=-8.3dB,afade=t=in:d=0.045,afade=t=out:st={dur-.46}:d=0.45[bed]',
        '[bed][key]sidechaincompress=threshold=0.085:ratio=2.1:attack=16:release=260[m]']
    labs=['[vo]','[m]']
    for i,s in enumerate(tl['sfx']):
        params+=['-i','assets/'+s['file']]
        delay=round(1000*s['t'])
        fc.append(f"[{i+2}:a]aresample=48000,aformat=channel_layouts=stereo,volume={s['gainDb']-3}dB,adelay={delay}|{delay}[fx{i}]")
        labs.append(f'[fx{i}]')
    fc.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=first,alimiter=limit=0.82:attack=5:release=70:level=false:latency=true[master]')
    work=Path(v,'build')
    work.mkdir(exist_ok=True)
    raw=work/'premix.wav'
    sp.run(params+['-filter_complex',';'.join(fc),'-map','[master]','-c:a','pcm_f32le',str(raw)],check=True)
    def run(*af):
        return sp.run(['ffmpeg','-y','-hide_banner','-i',str(raw),'-af',*af],check=True,capture_output=True).stderr.decode()
    norm='loudnorm=I=-14:TP=-1.8:LRA=8'
    m=json.loads(re.search(r'\{[^{}]+\}',run(norm+':print_format=json','-f','null','-')).group())
    run(norm+':linear=true:'+':'.join(['measured_'+a+'='+m['input_'+a.lower()] for a in ['I','TP','LRA','thresh']])+':offset='+m['target_offset'],'-ar','48000','-t',str(dur),str(work/'mix.wav'))
    print(v,dur,m['input_i'],m['input_tp'])
