"""Run from the render folder. INK_FONTS holds Jua-Regular and Gaegu-Bold."""
import os,sys,math,subprocess,wave,re,json,hashlib,importlib
from pathlib import Path
import numpy as np
from PIL import Image
import ink
F=os.environ.get('FFMPEG','ffmpeg')
SR=48000
def sec(s):
    h,m,s=map(float,s.replace(',','.').split(':'));return h*3600+m*60+s
def prep(n):
    global script,frames,scene,voice
    script=[(sec(a),sec(b),c.strip()) for a,b,c in re.findall(r'(\d\d:\d\d:\d\d,\d+) --> (\d\d:\d\d:\d\d,\d+)\n([^\n]+)',Path(f'{n}.srt').read_text(encoding='utf-8-sig'))]
    name={23:'latte',24:'parka',25:'cheese',27:'cream'}[n]
    scene=getattr(importlib.import_module(name),name)
    with wave.open(f'{n}.wav') as w:
        assert w.getnchannels()==1 and w.getsampwidth()==2
        rate=w.getframerate();voice=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768
    assert abs(len(voice)/rate-script[-1][1])<.25
    frames=math.ceil((len(voice)/rate+.8)*15)
    print(n,frames,script[-1],flush=True)
def frame(t,s):
    ink.begin(t,s);scene(t)
    ink.caption(next((c for a,b,c in script if a<=t<b),''))
    return ink.img
def sheet(n):
    times=[.25]+[(a+b)/2 for a,b,c in script]+[frames/15-.15]
    canvas=Image.new('RGB',(5*207,math.ceil(len(times)/5)*368),'#242326')
    for i,t in enumerate(times):canvas.paste(frame(t,2).resize((207,368),Image.Resampling.LANCZOS),(i%5*207,i//5*368))
    canvas.save(str(n)+'board.jpg',quality=91)
def mix(n):
    import score
    arr=score.compose(n,frames,script,F)
    def norm(a):
        return subprocess.run([F,'-loglevel','info','-i',f'{n}raw.wav','-af',a,'-ar','48000','-f','null','-'],capture_output=True,check=True).stderr.decode('utf8','ignore')
    with wave.open(f'{n}raw.wav','wb') as w:
        w.setparams((2,2,SR,0,'NONE','NONE'));w.writeframes(np.int16(np.clip(arr,-.998,.998)*32767).tobytes())
    af='loudnorm=I=-14.5:TP=-1.7:LRA=8:print_format=json'
    out=norm(af);info=json.loads(out[out.rindex('{'):out.rindex('}')+1])
    af+=':linear=true:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}'.format(**info)
    subprocess.run([F,'-y','-loglevel','error','-i',f'{n}raw.wav','-af',af,'-ar','48000',f'{n}mix.wav'],check=True)
def render(n):
    mix(n)
    out=f'0{n}_ink_v1.mp4'
    with subprocess.Popen([F,'-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','15','-i','-','-i',f'{n}mix.wav','-vf','fps=30,setsar=1','-threads','3','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',out],stdin=subprocess.PIPE) as p:
        for j in range(frames):
            im=frame(j/15,2)
            if j==4:im.save(f'0{n}_cover.jpg',quality=97,subsampling=0)
            p.stdin.write(im.tobytes())
        p.stdin.close();assert p.wait()==0
    print(out,Path(out).stat().st_size,hashlib.sha256(Path(out).read_bytes()).hexdigest(),flush=True)
if __name__=='__main__':
    for k in sys.argv[2:]:
        n=int(k);prep(n)
        {'sheet':sheet,'render':render,'mix':mix}[sys.argv[1]](n)
