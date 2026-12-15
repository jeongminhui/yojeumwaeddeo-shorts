import subprocess,json,re
from pathlib import Path
def ff(*args):
    return subprocess.run(['ffmpeg','-hide_banner','-nostats','-y',*args],check=True,stderr=subprocess.PIPE,text=True).stderr
def norm(src,dst,level,rate='48000'):
    a='loudnorm=I=%s:TP=-2:LRA=7'%level
    log=ff('-i',src,'-af',a+':print_format=json','-f','null','-')
    m=json.loads(re.findall(r'{[^{}]+}',log)[-1])
    a+=':measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}:linear=true'.format(**m)
    ff('-i',src,'-af',a,'-ar',rate,dst)
def make_mix(voice,dur,output):
    norm(voice,'v.wav',-14)
    ff('-i','assets/mixkit-m983-cherry-on-top.mp3','-t',str(dur),'-ar','48000','bed.wav')
    norm('bed.wav','m.wav',-24)
    fx=f'[0:a]aformat=channel_layouts=stereo,apad=whole_dur={dur},asplit=2[n][key];[1:a]afade=in:d=0.12,afade=out:st={dur-0.95}:d=0.93[m];[m][key]sidechaincompress=threshold=0.1:ratio=2:attack=12:release=230[duck];[n][duck]amix=inputs=2:normalize=0:duration=first'
    ff('-i','v.wav','-i','m.wav','-filter_complex',fx,'-t',str(dur),'premix.wav')
    norm('premix.wav',output,-14)

if __name__=='__main__':
    dur=json.loads(Path('shots.json').read_text())['frames']/30
    ff('-i','../../내레이션/v4/raw.wav','-af','atempo=1.10','voice.wav')
    make_mix('voice.wav',dur,'mix.wav')
