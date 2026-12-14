"""Whisper로 발화 위치를 측정한다. 자막의 최종 문구는 확정 낭독문을 사용한다."""
import json,sys,subprocess
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel

audio_path=Path(sys.argv[1])
model_dir=sys.argv[2] if len(sys.argv)>2 else 'medium'
model=WhisperModel(model_dir,device='cpu',compute_type='int8',cpu_threads=5)
audio=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(audio_path),'-f','f32le','-ac','1','-ar','16000','-']),dtype=np.float32)
segments,info=model.transcribe(audio,language='ko',beam_size=5,word_timestamps=True,vad_filter=False)
data={'language':info.language,'duration':len(audio)/16000,'segments':[]}
for s in segments:
    item={'start':s.start,'end':s.end,'text':s.text,'words':[{'start':w.start,'end':w.end,'word':w.word,'probability':w.probability} for w in s.words]}
    data['segments'].append(item)
    print(f'{s.start:.2f}-{s.end:.2f} {s.text}',flush=True)
out=audio_path.with_name(audio_path.stem+'_asr.json')
out.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
print(out)

