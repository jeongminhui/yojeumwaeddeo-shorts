"""Run in the isolated v3 render directory. Preserve both source recordings."""
from pathlib import Path
import json, wave,subprocess,sys
voice=Path("src/voice")
cuts=[("woni",0,3.18),("woni",3.58,5.46),("woni",5.68,6.82),("woni",7.14,11.81),("woni",12.08,15.79),("woni",16.26,21.28),("woni",21.54,23.58),("end",22.65,27.43)]
clock=0
with wave.open(str(voice/"narration.wav"),"wb") as out:
 for name,a,b in cuts:
  with wave.open(str(voice/(name+".wav")),"rb") as w:
   if clock==0: out.setparams(w.getparams())
   assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(24000,1,2)
   w.setpos(round(24000*a))
   out.writeframes(w.readframes(round((b-a)*24000)))
   print(name,a,round(clock,3),round(clock-a,3))
   clock+=b-a
print(clock)
if Path('timeline.json').exists():
 subprocess.run([sys.executable,'build.py','.','audio'],check=True)
