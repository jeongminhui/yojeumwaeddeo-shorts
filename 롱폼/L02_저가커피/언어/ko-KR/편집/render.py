"""Render the approved timing, original score, graphics and Korean open captions."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
import hashlib
import json
import math
import subprocess
import tempfile
import wave
from PIL import Image, ImageDraw
import graphics as art
from sound import make_mix

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FPS = 30
OUTPUT = ROOT / '영상/L02_Coffee_ko-KR_v2.mp4'


def srt(seconds):
    ms = round(seconds*1000)
    mins,ms = divmod(ms,60000)
    sec,ms = divmod(ms,1000)
    return f'{mins//60:02}:{mins%60:02}:{sec:02},{ms:03}'


def timeline():
    data = json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
    lines = [s.split('|') for s in (HERE/'story.txt').read_text(encoding='utf-8').splitlines() if s and s[0].isdigit()]
    cues, chapters = [], []
    clock = 0
    for ch, times in data.items():
        number = int(ch[2:])
        raw = ROOT / '내레이션' / f'{ch}.wav'
        with wave.open(str(raw)) as audio:
            duration = audio.getnframes()/audio.getframerate()
        rows = [r for r in lines if int(r[0])//100==number]
        assert len(rows)==len(times) and times[0]==0, (ch,len(rows),len(times))
        chapters.append({'time':round(clock,4),'file':raw.name,'in':0,'out':duration})
        for (key,src,mode,text),elapsed in zip(rows,times):
            frame = round((elapsed+clock)*FPS)
            if src!='_':
                clip,_,offset = src.partition('@')
                origin = frame
                lead = float(offset or 0)
            cues.append({'id':int(key), 'clip':clip,'offset':round(lead+(frame-origin)/FPS,4),
                         'start':frame/FPS,'frame':frame,'mode':mode,'caption':text})
        clock += duration + (.29 if number<6 else 1.2)
    for i,cue in enumerate(cues):
        end = cues[i+1]['frame'] if i+1<len(cues) else round(clock*FPS)
        cue['frames'] = end-cue['frame']
        assert cue['frames']>=18,(cue['id'],cue['frames'])
    return {'duration':round(clock*FPS)/FPS,'cues':cues,'chapters':chapters}


def metadata(tl):
    (HERE/'timeline.json').write_text(json.dumps(tl,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    blocks=[]
    for i,cue in enumerate(tl['cues'],1):
        start=cue['start']
        end=start+cue['frames']/FPS-.03
        if cue['id']==613:
            end-=1.05
        blocks.append(f"{i}\n{srt(start)} --> {srt(end)}\n{cue['caption']}")
    (ROOT/'자막/L02_ko-KR.srt').write_text('\n\n'.join(blocks)+'\n',encoding='utf-8')


def check(cmd):
    return subprocess.run(cmd,check=True,stdout=subprocess.PIPE).stdout


@lru_cache(None)
def clip_duration(path):
    return float(check(['ffprobe','-v','error','-show_entries','format=duration',
                        '-of','csv=p=0',str(path)]))


def source(assets,cue):
    path=assets/(cue['clip']+'.mp4')
    return str(path),str(round(cue['offset'],4))


def preview(assets,tl):
    chosen=[c for c in tl['cues'] if c['mode']!='clean']
    chosen=[c for i,c in enumerate(chosen) if not i or c['mode']!=chosen[i-1]['mode']]
    board=Image.new('RGB',(4*408,math.ceil(len(chosen)/4)*250),'#36393a')
    d=ImageDraw.Draw(board)
    for i,cue in enumerate(chosen):
        layer=art.graphic(cue)
        if cue['clip']!='draw':
            file,offset=source(assets,cue)
            img=check(['ffmpeg','-v','error','-threads','1','-ss',str(float(offset)+.30),'-i',file,
                       '-vf','scale=400:225','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'])
            base=Image.frombytes('RGB',(400,225),img)
            layer=layer.resize(base.size)
            base.paste(layer,mask=layer.getchannel('A'))
        else:
            base=layer.convert('RGB').resize((400,225))
        x,y=i%4*408,i//4*250
        board.paste(base,(x,y))
        d.text((x+8,y+227),str(cue['id']),fill='white')
    board.save(ROOT/'미리보기/storyboard.jpg',quality=89)


def encode(cue,assets,cache):
    dest=cache/(str(cue['id'])+'.mp4')
    stamp=hashlib.sha256(json.dumps(cue).encode()+(HERE/'graphics.py').read_bytes()+(HERE/'render.py').read_bytes()).hexdigest()
    marker=dest.with_suffix('.sha')
    if dest.exists() and marker.exists() and marker.read_text()==stamp:
        return dest
    layer=cache/(str(cue['id'])+'.png')
    draw=cue['clip']=='draw'
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-filter_threads','1','-filter_complex_threads','1','-threads','1']
    if draw:
        if cue['mode']=='card2':
            cmd+=['-f','rawvideo','-pixel_format','rgb24','-video_size','1920x1080',
                  '-framerate',str(FPS),'-i','pipe:0']
        else:
            art.graphic(cue).convert('RGB').save(layer,compress_level=1)
            cmd+=['-loop','1','-framerate',str(FPS),'-i',str(layer)]
    else:
        art.graphic(cue).save(layer,compress_level=1)
        file,offset=source(assets,cue)
        cmd+=['-ss',offset,'-i',file,'-i',str(layer),'-filter_complex',
              f'[0:v]fps={FPS},scale=1920:1080:flags=bicubic,setsar=1,tpad=stop_mode=clone:stop_duration=3[bg];[bg][1:v]overlay=0:0:format=yuv420[out]','-map','[out]']
    cmd+=['-an','-frames:v',str(cue['frames']),'-c:v','libx264','-crf','23','-maxrate','1800k','-bufsize','2200k',
          '-pix_fmt','yuv420p','-threads','3','-preset','fast','-r',str(FPS),'-video_track_timescale','15360',str(dest)]
    if cue['mode']=='card2':
        current=0
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as process:
            for frame in range(cue['frames']):
                count=2+round(18*frame/max(1,cue['frames']-1))
                if count!=current:
                    current=count
                    pixels=art.graphic(cue,count).convert('RGB').tobytes()
                process.stdin.write(pixels)
            process.stdin.close()
            if process.wait():
                raise RuntimeError('stamp animation')
    else:
        check(cmd)
    actual=int(check(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',str(dest)]))
    if actual!=cue['frames']:
        raise ValueError((cue['id'],actual,cue['frames']))
    marker.write_text(stamp)
    return dest


def render(tl,assets,cache):
    cache.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        shots=list(pool.map(lambda c:encode(c,assets,cache),tl['cues']))
    concat=cache/'clips.txt'
    concat.write_text(''.join(f"file '{shot.name}'\n" for shot in shots))
    mix=cache/'mix.wav'
    make_mix(tl,mix)
    check(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',str(concat),'-i',str(mix),
           '-c:v','copy','-c:a','aac','-b:a','144k','-ar','48000','-movflags','+faststart',str(OUTPUT)])


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('assets',type=Path)
    parser.add_argument('--cache',type=Path,default=Path(tempfile.gettempdir())/'coffee-l02')
    parser.add_argument('--preview',action='store_true')
    parser.add_argument('--timing-only',action='store_true')
    args=parser.parse_args()
    art.FONTS=args.assets
    result=timeline()
    print(len(result['cues']),result['duration'],flush=True)
    metadata(result)
    if args.preview:
        preview(args.assets,result)
    elif not args.timing_only:
        render(result,args.assets,args.cache)
