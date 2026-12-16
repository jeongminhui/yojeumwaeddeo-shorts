"""Render 15 drawings/sec at 30 fps with matching PCM audio and timed captions."""
import sys, json, wave, subprocess, concurrent.futures, time, hashlib, re
from pathlib import Path
import numpy as np
from align import read, srt, draw, F, save
import music
names={1:'L06',7:'029',8:'030',9:'031'}
titles=["헬스장은 우리가 안 갈수록 돈을 벌까?","헬스장 24번, 날짜에 따라 30만 원이 달라진다?","헬스장에 2주 안 갔는데 ‘위험 회원’이라고요?","운동을 빼먹고 돌아온 날, 왜 보너스를 줬을까?"]
def ff(*args,log='error'):
    return subprocess.run([F,'-y','-hide_banner','-loglevel',log,*args],check=True,stderr=subprocess.PIPE,encoding='utf8',errors='replace').stderr
def pcm(fn,samples):
    with wave.open(fn,'wb') as w:
        w.setparams((2,2,48000,0,'NONE','NONE'))
        w.writeframes(np.int16(np.clip(samples,-.998,.998)*32767).tobytes())
def render(n):
    begin=time.time()
    plan=read(f'plan{n}.json')
    flt=f"atrim=start={plan['start']}:end={plan['end']},asetpts=PTS-STARTPTS"
    if plan['rate']!=1:flt+=f",atempo={plan['rate']}"
    ff('-i',f'{n}.wav','-af',flt,'-ar','48000',f'{n}speech.wav')
    music.events[n]=[(max(.04,t+.05),d[3]) for t,d in plan['shots']]
    pcm(f'{n}mix.wav',music.compose(n,plan['frames'],plan['cap'],F))
    width,height=(1080,1920) if n>6 else (1920,1080)
    proc=subprocess.Popen([F,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{width}x{height}','-framerate','15','-i','-','-vf','fps=30,format=yuv420p','-c:v','libx264','-threads','3','-preset','veryfast','-crf','19','-tune','animation','-g','60','-an','-video_track_timescale','90000',f'{n}video.mp4'],stdin=subprocess.PIPE)
    try:
        for i in range(plan['frames']):
            im=draw(n,plan,i/15)
            assert im.size==(width,height) and im.mode=='RGB',(im.size,im.mode)
            proc.stdin.write(im.tobytes())
            if i%150==0:print(n,i,'/',plan['frames'],round(time.time()-begin,1),flush=True)
    finally:
        proc.stdin.close()
        assert proc.wait()==0
    if n>=7:finish([n])
    print('done',n,round(time.time()-begin,1),flush=True)
def measured(fn):
    line=ff('-i',fn,'-af','loudnorm=I=-14.5:TP=-1.5:LRA=8:print_format=json','-f','null','-',log='info')
    return json.loads(line[line.rindex('{'):line.rindex('}')+1])
def finish(nums):
    name=names[nums[0]];title=titles[list(names).index(nums[0])]
    off=0;captions=[];chapters=[]
    with wave.open(name+'pcm.wav','wb') as w:
        w.setparams((2,2,48000,0,'NONE','NONE'))
        for n in nums:
            plan=read(f'plan{n}.json')
            chapters.append(round(off,4))
            captions.extend([[a+off,b+off,s] for a,b,s in plan['cap']])
            with wave.open(f'{n}mix.wav','rb') as f:
                assert f.getnframes()==plan['frames']*3200
                w.writeframes(f.readframes(f.getnframes()))
            off+=plan['frames']/15
    Path(name+'.srt').write_text(srt(captions),encoding='utf8')
    Path(name+'.txt').write_text(''.join(f"file '{i}video.mp4'\n" for i in nums),encoding='utf8')
    m=measured(name+'pcm.wav')
    norm=f"loudnorm=I=-14.5:TP=-1.5:LRA=8:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
    fn=name+'.mp4'
    ff('-f','concat','-safe','0','-i',name+'.txt','-i',name+'pcm.wav','-map','0:v','-map','1:a','-af',norm,'-ar','48000','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart','-metadata','title='+title,fn)
    qa=ff('-i',fn,'-vf','blackdetect=d=0.15:pix_th=.05','-af','loudnorm=I=-14.5:TP=-1.5:LRA=8:print_format=json','-f','null','-',log='info')
    Path(name+'.log').write_text(qa,encoding='utf8')
    stats=json.loads(qa[qa.rindex('{'):qa.rindex('}')+1])
    data=dict(id=name,title=title,seconds=round(off,3),chapters=chapters,captions=len(captions),drawings_per_second=15,encoded_fps=30,streams=[s.strip() for s in qa.splitlines() if ('Stream #' in s and ('Video: h264' in s or 'Audio: aac' in s))],black=[s for s in qa.splitlines()if 'black_start:' in s],LUFS=float(stats['input_i']),peak_dBTP=float(stats['input_tp']),bytes=Path(fn).stat().st_size,sha256=hashlib.sha256(Path(fn).read_bytes()).hexdigest())
    print(data,flush=True);save(name+'.json',data)
if __name__=='__main__':
    args=sys.argv[1:]
    if args==['long']:finish(range(1,7))
    else:
        nums=list(map(int,args)) if args else [7,8,9,1,2,3,4,5,6]
        with concurrent.futures.ProcessPoolExecutor(max_workers=3) as pool:
            list(pool.map(render,nums))
        if set(range(1,7)).issubset(nums):finish(range(1,7))
