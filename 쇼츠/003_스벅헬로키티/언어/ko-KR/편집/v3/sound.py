from pathlib import Path
import subprocess,sys,json
source=Path(sys.argv[1])
voice=Path('src/voice/Starbucks_Leda_v3.wav')
voice.parent.mkdir(parents=True,exist_ok=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',str(source),'-af','afade=t=in:st=0:d=0.004,afade=t=out:st=27.378:d=0.012,adelay=100:all=1,apad=pad_dur=0.61','-ar','24000','-ac','1',str(voice)],check=True)
