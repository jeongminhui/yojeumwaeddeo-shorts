import cv2,glob,numpy as np,sys,re,subprocess,json
from scipy.io import wavfile
for k in sys.argv[1:]:
 f='out/'+k+'.mp4'; c=cv2.VideoCapture(f); caps=[];times=[int(30*(int(s)+int(t)/1000+.08)) for s,t in re.findall('00:00:(..),(...) -->',open('out/'+k+'.srt').read())]
 while len(times):
  i=int(c.get(1))
  if not c.grab(): break
  if i==times[0]:
   times.pop(0);caps.append(cv2.resize(c.retrieve()[1],(180,320),interpolation=cv2.INTER_AREA))
 while len(caps)%5:caps.append(caps[-1])
 cv2.imwrite('shots/qa'+k+'.jpg',np.vstack([np.hstack(caps[i:i+5]) for i in range(0,len(caps),5)]),[1,95])
 data=np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i',f,'-ac','1','-ar','24000','-f','f32le','-']),dtype='f')
 rms=20*np.log10((np.mean(data**2))**.5)
 peak=20*np.log10(abs(data).max())
 y=20*np.log10(1e-9+np.mean(data[:len(data)//240*240].reshape(-1,240)**2,axis=1)**.5)
 z=np.where(y>-31)[0]
 print(k,round(c.get(7)/30,2),round(len(data)/24000,2),round(rms,2),round(peak,1),z[0]/100,z[-1]/100,'gaps',round(max(np.diff(z))/100,2),'syll',round(len(re.findall('[가-힣]',json.load(open('scripts.json'))[k]))/(len(data)/24000),2))
