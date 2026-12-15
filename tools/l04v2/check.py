from plan import *
from PIL import Image
from pathlib import Path
import hashlib,subprocess as sp,sys,collections,re
path='L04_ko-KR_v2.mp4'
def grab(s,w=416):
 b=sp.check_output(['ffmpeg','-v','error','-ss',str(s),'-threads','1','-i',path,'-vf',f'scale={w}:{w*9//16}','-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-'])
 return Image.frombytes('RGB',(w,w*9//16),b)
def board(ts,cols,w,fn):
 from concurrent.futures import ThreadPoolExecutor
 h=w*9//16
 p=Image.new('RGB',(cols*w,h*math.ceil(len(ts)/cols)),(19,27,33))
 with ThreadPoolExecutor(4) as e:
  for i,fr in enumerate(e.map(lambda t:grab(t,w),ts)):
   p.paste(fr,(i%cols*w,i//cols*h))
 p.save(fn,quality=91)
if __name__=='__main__':
 assert Path(path).exists()
 ss=json.load(open('timeline_v2.json'))
 assert [x['text'] for x in ss['captions']]==[x['text'] for x in caps]
 assert shots[-1]['end']==D*FPS
 for i,j in enumerate(shots):
  if i:assert j['start']==shots[i-1]['end']
  if j['type']=='photo':assert not any(a['src']==j['src'] for a in shots[:i])
  if j['type']=='clip':
   for a in shots[:i]:
    if a['src']==j['src']:assert j['out']<=a['ins'] or j['ins']>=a['out']
 target=hashlib.sha256(Path(path).read_bytes()).hexdigest()
 meta=json.loads(sp.check_output(['ffprobe','-loglevel','error','-show_entries','stream=codec_name,width,height,r_frame_rate,nb_frames,channels,sample_rate,duration','-of','json',path]))
 assert float(meta['streams'][0]['duration'])==D==float(meta['streams'][1]['duration'])
 assert int(meta['streams'][0]['nb_frames'])==shots[-1]['end']
 sp.run(['ffmpeg','-v','error','-xerror','-i',path,'-f','null','-'],check=True)
 levels=Path('ebur.log').read_text().split('Summary:')[-1]
 res={'sha256':target,'meta':meta,'integrated_lufs':float(re.search(r'I:\s+([-0-9.]+) LUFS',levels)[1]),'true_peak_dbtp':float(re.search(r'Peak:\s+([-0-9.]+)',levels)[1]),'decode_ok':True,'unchanged_captions':len(caps),'overlap':False,'repeated_photo':False,'clips':len(set(j['file'] for j in shots if j['type']=='clip')),'total_shots':len(shots),'times':{t:round(sum(j['duration'] for j in shots if j['type']==t),2) for t in ['clip','photo','animation']}}
 Path('검증_v2.json').write_text(json.dumps(res,indent=2))
 print(res)
 board([0,1,2,3,5,6.9],2,512,'첫7초_v2.jpg')
 board([j['at']+j['duration']*(.79 if j['type']=='animation' else .55) for j in shots],6,320,'storyboard_v2.jpg')
