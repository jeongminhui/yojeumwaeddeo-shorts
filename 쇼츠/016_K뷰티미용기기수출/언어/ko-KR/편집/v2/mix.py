"""Build the ko-KR v2 narration track, captions and mix. Python 3 + FFmpeg 7."""
import json, subprocess as sp, wave
from pathlib import Path
from array import array
import sys, math
tl=json.loads(Path('timeline.json').read_text(encoding='utf-8'))
out=Path("build")
out.mkdir(exist_ok=True)
dur=tl["duration"]
def run(args):
    sp.run(["ffmpeg","-y","-v","error",*args],check=True)
def ts(t):
    ms=round(t*1000)
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"
with open('KBeauty_ko-KR_v2.srt','w',encoding='utf-8-sig') as f:
    for i,c in enumerate(tl["captions"],1):
        print(i,file=f)
        print(ts(c['start']), '-->', ts(c['end']),file=f)
        print(c['text'].replace('**',''),file=f)
        print(file=f)
with wave.open(str(Path('src/voice')/tl["voice"]["file"])) as inp:
    rate=inp.getframerate()
    assert rate==24000 and inp.getsampwidth()==2 and inp.getnchannels()==1
    samples=array('h',inp.readframes(inp.getnframes()))
    if sys.byteorder=='big': samples.byteswap()
# Shorten seven pauses only. Preserve consonants, pitch and spoken tempo.
pieces=array('h')
last=0
fade=round(.009*rate)
for start,end in [*tl["voice"]["cuts"],[len(samples)/rate,len(samples)/rate]]:
    piece=samples[last:round(start*rate)]
    assert len(piece)>2*fade
    for i in range(fade):
        if last: piece[i]=int(piece[i]*i/fade)
        piece[-1-i]=int(piece[-1-i]*i/fade)
    pieces.extend(piece)
    last=round(end*rate)
assert 0.12<dur-len(pieces)/rate<.32
pieces.extend([0]*(round(dur*rate)-len(pieces)))
if sys.byteorder=='big': pieces.byteswap()
voice_file='KBeauty_ko-KR_voice_v2.wav'
with wave.open(voice_file,'wb') as w:
    w.setparams((1,2,rate,0,'NONE','not compressed'))
    w.writeframes(pieces.tobytes())
m=tl['music']
aud=Path("src/mixkit/audio")
args=["-i",voice_file,"-ss",str(m['offset']),"-t",str(dur+.5),"-i",str(aud/m["file"])]
fx=[
  "[0:a]aresample=48000,highpass=f=66,volume=-2.3dB,pan=stereo|c0=c0|c1=c0,asplit=2[v][key]",
  f"[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={m['gainDb']}dB,afade=t=in:d=0.05,afade=t=out:st={dur-m['fadeOut']}:d={m['fadeOut']},atrim=0:{dur}[bed]",
  "[bed][key]sidechaincompress=threshold=0.11:ratio=2:attack=20:release=280[bg]"
]
labels=['[v]','[bg]']
for i,s in enumerate(tl['sfx'],2):
    args.extend(['-i',str(aud/s['file'])])
    delay=round(s['t']*1000)
    fx.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={s['gainDb']}dB,adelay={delay}:all=1[s{i}]")
    labels.append(f"[s{i}]")
fx.append("".join(labels)+f"amix=inputs={len(labels)}:normalize=0:duration=first,atrim=0:{dur}[all]")
run([*args,'-filter_complex',';'.join(fx),'-map','[all]','-c:a','pcm_f32le','build/premix.wav'])
def level(file):
    r=sp.run(['ffmpeg','-hide_banner','-i',file,'-af','loudnorm=I=-14:TP=-1.6:LRA=8:print_format=json','-f','null','-'],capture_output=True,text=True,check=True)
    return json.loads(r.stderr[r.stderr.rindex('{'):r.stderr.rindex('}')+1])
p=level("build/premix.wav")
gain=-14-float(p['input_i'])
print('Before master',p)
run(['-i','build/premix.wav','-af',f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.815:attack=4:release=65:level=0:latency=1,aresample=48000','-c:a','pcm_s24le','build/mix.wav'])
print('Master',level('build/mix.wav'))
