"""타이밍은 take01 원음 전용. 프로젝트 루트와 분리된 작업 디렉터리에서 실행."""
import subprocess as sp,os,wave,json,math,sys
from pathlib import Path
import numpy as np
FF=os.environ.get('FFMPEG','ffmpeg')
sr=48000
# Keep the ends of each sentence and attenuate incidental inhalations.
cuts=[(0,2.60,1.055),(5.86,10.917,1.085),(11.54,14.31,1.05),(14.70,19.45,1.045),(20.125,22.87,1.065),(23.186,25.48,1.04),(25.595,28.37,1.02),(28.969,31.09,1.045),(31.312,35.19,1.0)]
lines=[
 [(0,'관장님, 태권도 차'),(1.64,'회사로도 와요?')],
 [(5.86,'대구엔 진짜로 어른들도'),(7.89,'노란 차로 집 근처까지'),(9.39,'데려다주는 도장이 있어요.')],
 [(11.54,'다들 어릴 때가 그리운가 했거든요?')],
 [(14.7,'근데 한 도장에선'),(16.103,'성인 수련생 절반 정도가'),(17.92,'태권도를 처음 배운대요.')],
 [(20.125,'서울에서 성인반에 등록한 한 직장인은요.')],
 [(23.186,'어릴 때 자긴 피아노를 배웠는데,')],
 [(25.595,'태권도 다니는 오빠가'),(26.95,'그렇게 부러웠대요.')],
 [(28.969,'어른 돼서 좋은 게 이거네요.')],
 [(31.312,'그때 가고 싶었던 학원에,'),(33.11,'이제 내가 날 보내줄 수 있잖아요.')]]
def heading(sec):
 k=round(sec*1000)
 return f'00:00:{k//1000:02d},{k%1000:03d}'
def run():
 with wave.open('../take01/narration.wav') as f:
  assert f.getnframes()==844560 and f.getframerate()==24000 and f.getnchannels()==1
  x=np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(float)/32768
 a=[];rows=[];seconds=[]
 for j,(lo,hi,tempo) in enumerate(cuts):
  if j==2:
   # The national preregistration statistic is a visual beat with music and sound effects.
   a.append(np.zeros(54*3200))
  v=x[round(lo*24000):round(hi*24000)].copy()
  start=sum(len(k) for k in a)/sr;seconds.append(start)
  v[:120]*=np.linspace(0,1,120);v[-(240 if j==8 else 720):]*=np.linspace(1,0,(240 if j==8 else 720))
  part=sp.check_output([FF,'-v','error','-f','f32le','-ac','1','-ar','24000','-i','-','-af',f'highpass=f=70,atempo={tempo},aresample=48000','-ar','48000','-f','f32le','-'],input=v.astype('<f4').tobytes())
  y=np.frombuffer(part,'<f4').astype(float)
  y*=min(.925/np.max(abs(y)),.167/np.std(y))
  print(j,round(start,3),round(len(y)/sr,3),round(np.std(y),3))
  for ts,sub in lines[j]:
   rows.append([round(15*(start+(ts-lo)/tempo))/15,sub])
  a.append(y)
 end=sum(len(p) for p in a)/sr
 t=math.ceil((end+.84)*15)/15
 print('Speech end',end,'total',t)
 out=np.concatenate(a)
 with wave.open('032_voice_v2.wav','wb') as f:
  f.setparams((1,2,sr,0,'NONE','NONE'));f.writeframes(np.int16(out*32767).tobytes())
 cues=[(r[0],(7.133333333333334 if i==4 else rows[i+1][0] if i+1<len(rows) else t),r[1]) for i,r in enumerate(rows)]
 Path('032_ko_v2.srt').write_text('\n\n'.join(f'{k+1}\n{heading(a)} --> {heading(b)}\n{c}' for k,(a,b,c) in enumerate(cues))+'\n',encoding='utf-8')
 assert ' '.join(r[1] for r in rows)==' '.join(Path('최종낭독문_v2.txt').read_text(encoding='utf8').split())
 Path('timing_v2.json').write_text(json.dumps(dict(cues=cues,bounds=seconds+[end],frames=round(t*15)),ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':run()
