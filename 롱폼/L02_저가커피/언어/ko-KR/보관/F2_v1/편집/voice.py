"""Recreate the single-speaker review track from the chapter script."""
from pathlib import Path
import sys, json, re
import numpy as np
from scipy.io import wavfile
import onnxruntime as ort
ort.disable_telemetry_events()
from supertonic import TTS

ROOT = Path(__file__).resolve().parents[1]
engine = TTS(model_dir=sys.argv[1],model='supertonic-3',auto_download=False,intra_op_num_threads=5)
style = engine.get_voice_style('F2')
chapters = json.loads((ROOT.parents[1]/'대본/chapters.json').read_text(encoding='utf-8'))
target=ROOT/'내레이션'/'line-starts.json'
timings=json.loads(target.read_text()) if target.exists() else {}
for chapter, item in enumerate(chapters,1):
    if len(sys.argv)>2 and str(chapter) not in sys.argv[2:]:
        continue
    samples=[]
    line_starts=[]
    for i,line in enumerate(item['script'].splitlines()):
        np.random.seed(1215 + 100*chapter + i)
        pace = 1.14 if chapter < 6 else 1.105
        if chapter==6 and i==5: pace=1.045
        if (chapter,i) in [(1,0),(1,2),(6,7)]:
            np.random.seed(2484+i)
            pace=1.01
            line=line.replace('출근길에 천오백','출근길에, 천오백').replace('이틀만 카페','이틀만, 카페').replace('어느새 그','어느새, 그')
        wav, duration=engine.synthesize(line,style,lang='ko',speed=pace,total_steps=12)
        wave=wav.ravel()[:round(float(duration[0])*engine.sample_rate)]
        voice=np.flatnonzero(abs(wave)>.009)
        wave=wave[max(0,voice[0]-2400):voice[-1]+4100]
        wave=wave.copy()
        wave[:400]*=np.linspace(0,1,400)
        wave[-550:]*=np.linspace(1,0,550)
        rms=np.sqrt(np.mean(wave**2))
        wave*=min(.107/rms,.94/np.max(np.abs(wave)))
        line_starts.append(round(sum(map(len,samples))/engine.sample_rate,3))
        pause=.28 if line.endswith('?') else .18
        if chapter==6 and i in [4,5,6]:
            pause=.52
        samples.extend([wave,np.zeros(round(pause*engine.sample_rate))])
    name=f"ch{chapter:02}"
    timings[name]=line_starts
    print(name,line_starts,flush=True)
    pcm=np.int16(np.clip(np.concatenate(samples)*32767,-32767,32767))
    wavfile.write(ROOT/'내레이션'/f'{name}.wav',engine.sample_rate,pcm)
(ROOT/'내레이션'/'line-starts.json').write_text(json.dumps(timings,indent=2),encoding='utf-8')
