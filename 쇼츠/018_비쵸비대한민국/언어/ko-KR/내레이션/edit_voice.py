"""원본을 보존하고 긴 실제 무음을 줄인 뒤 쇼츠용으로 미세 보정한다."""
import hashlib,json,re,subprocess,tempfile,wave
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
SRC=ROOT/'Bichobi_Leda_raw_v1.wav'
OUT=ROOT/'Bichobi_Leda_v1.wav'
CUTS=[(4.17,4.27),(16.99,17.24),(25.834,25.934)]
SPEED=1.03
LEAD=0.06
TAIL=0.10
with wave.open(str(SRC),'rb') as w:
    rate=w.getframerate();channels=w.getnchannels();width=w.getsampwidth()
    assert channels==1 and width==2
    a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16)
segments=[];cursor=0
for start,end in CUTS:
    segments.append(a[cursor:round(start*rate)]);cursor=round(end*rate)
segments.append(a[cursor:])
joined=np.concatenate(segments)
with tempfile.TemporaryDirectory() as tmp:
    raw=Path(tmp)/'breathing.wav'
    with wave.open(str(raw),'wb') as w:
        w.setnchannels(channels);w.setsampwidth(width);w.setframerate(rate);w.writeframes(joined.tobytes())
    base=f'atempo={SPEED},adelay={int(LEAD*1000)}:all=1,apad=pad_dur={TAIL}'
    first=subprocess.run(['ffmpeg','-hide_banner','-i',str(raw),'-af',base+',loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json','-f','null','-'],capture_output=True,text=True,check=True)
    stats=json.loads(first.stderr[first.stderr.rfind('{'):first.stderr.rfind('}')+1])
    loud='loudnorm=I=-16:TP=-1.5:LRA=9:measured_I='+stats['input_i']+':measured_TP='+stats['input_tp']+':measured_LRA='+stats['input_lra']+':measured_thresh='+stats['input_thresh']+':offset='+stats['target_offset']+':linear=true:print_format=json'
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(raw),'-af',base+','+loud,'-ar','24000','-ac','1','-c:a','pcm_s16le',str(OUT)],check=True)
with wave.open(str(OUT)) as w:
    duration=w.getnframes()/w.getframerate()
record={'raw_file':SRC.name,'output_file':OUT.name,'source_duration':len(a)/rate,'duration':duration,'sample_rate':rate,'channels':channels,'removed_silence_intervals':CUTS,'removed_seconds':sum(e-s for s,e in CUTS),'tempo':SPEED,'lead_padding_seconds':LEAD,'tail_padding_seconds':TAIL,'loudness_target_lufs':-16,'true_peak_target_dbtp':-1.5,'source_sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),'output_sha256':hashlib.sha256(OUT.read_bytes()).hexdigest(),'loudnorm_first_pass':stats}
(ROOT/'audio_edit_v1.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(record,ensure_ascii=False,indent=2))

