"""Caption alignment. Use an entirely local CPU recognizer, no audio upload."""
import sys, json
from pathlib import Path
from PIL import Image,ImageDraw,ImageOps
tools=Path(__file__).parent
def contact():
    files=sorted((tools/'commons').glob('*.jpg'))
    out=Image.new("RGB",(1050,((len(files)+4)//5)*157),'black')
    for i,file in enumerate(files):
        x=i%5*210;y=i//5*157
        out.paste(ImageOps.contain(Image.open(file),(206,130)),(x,y))
        ImageDraw.Draw(out).text((x,y+130),file.stem,fill='white',font_size=19)
    out.save(tools/'review.jpg',quality=86)
if __name__=='__main__':
    contact()
    from faster_whisper import WhisperModel
    model=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=3)
    for path in sorted(Path().glob('*/[0L]*/언어/ko-KR/내레이션/*-?.wav')):
        dest=path.with_suffix('.asr.json')
        if dest.exists() or not any(path.stem.startswith(x) for x in ['023','024','025','026','027','L03','L04']): continue
        import numpy as np, wave
        with wave.open(str(path)) as w:
            sig=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype('f')/32768
            samples=np.interp(np.arange(0,len(sig),w.getframerate()/16000),np.arange(len(sig)),sig).astype('f')
        segs,_=model.transcribe(samples,beam_size=2,language='ko',word_timestamps=True,condition_on_previous_text=False)
        raw=[[w.start,w.end,w.word.strip()] for s in segs for w in s.words]
        dest.write_text(json.dumps(raw,ensure_ascii=False))
        print(path.stem,' '.join(t[2] for t in raw),flush=True)