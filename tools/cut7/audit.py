"""Test the encoded files and primary sources across episodes, not filenames."""
import argparse,json,subprocess as sp,hashlib,sys,itertools
from pathlib import Path
import numpy as np
from credits import root,load,save,ver
REPRO='프로젝트 AI 재현'
def orig_id(asset):
 """A master keeps its original_sha256 through cropping and re-encoding."""
 return (asset.get('original_sha256') or asset['sha256'],asset.get('tile'))
def proc_id(asset):
 """The file actually edited, so one master never appears twice either."""
 return (asset['sha256'],asset.get('tile'))
def check_assets(groups):
 seen={};count=0
 for e,g in groups.items():
  for k,v in g.items():
   for kind,key in (('원본',orig_id(v)),('가공본',proc_id(v))):
    if (kind,key) in seen:raise ValueError(f'{seen[kind,key]} and {e}/{k} share a {kind}')
    seen[kind,key]=e+'/'+k
   count+=1
 return count
def composition(assets,timeline):
 """Seconds and share of shot footage, real photographs, AI reproductions and graphics."""
 total=timeline['duration'];secs={'clip':0.,'photo':0.,'repro':0.,'graphic':0.}
 for j in timeline['shots']:
  length=(j['end']-j['start'])/30
  if j['type']=='clip':secs['clip']+=length
  elif j['type']=='photo':secs['repro' if assets[j['src']].get('license')==REPRO else 'photo']+=length
  else:secs['graphic']+=length
 assert abs(sum(secs.values())-total)<.01,(sum(secs.values()),total)
 share={k:round(v/total*100,1) for k,v in secs.items()}
 repro=[dict(shot=j['src'],at=round(j['at'],2),line=j.get('line','')) for j in timeline['shots']
        if j['type']=='photo' and assets[j['src']].get('license')==REPRO]
 return dict(seconds={k:round(v,2) for k,v in secs.items()},share=share,repro=repro,
             real=round(share['clip']+share['photo'],1))
def scan(movie,fps):
 # Full frame decode. Exact holds and low-motion alerts are different tests.
 p=sp.Popen(['ffmpeg','-xerror','-v','error','-nostdin','-threads','3','-filter_threads','1','-i',str(movie),'-vf','scale=320:180:flags=area','-an','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-'],stdout=sp.PIPE)
 n=0;last=b'';repeat=mx=0;delta=[]
 while True:
  b=p.stdout.read(320*180)
  if not b:break
  assert len(b)==320*180
  if last:
   a=np.frombuffer(b,np.uint8);w=np.frombuffer(last,np.uint8)
   delta.append(int(np.count_nonzero(abs(a.astype(np.int16)-w)>3)))
  repeat=repeat+1 if b==last else 0;mx=max(mx,repeat);last=b;n+=1
 assert p.wait()==0 and mx<12,(movie,mx)
 return n,mx,delta
def pathset(e,repo):
 v=ver(e);lang=Path(root[e])/'언어/ko-KR';w=Path('out')/e
 if repo:
  return [lang/'영상'/f'{e}_ko-KR_v{v}.mp4',lang/'편집'/f'timeline_v{v}.json',lang/'편집'/f'검증_v{v}.json',lang/'편집'/f'assets_v{v}.json',lang/'게시'/f'youtube_v{v}.json']
 return [w/f'{e}_ko-KR_v{v}.mp4',w/'timeline.json',w/'qa.json',w/'assets.json',w/'post.json']
def verify(repo):
 groups={};result={}
 for e in root:
  movie,tl,qr,source,mp=pathset(e,repo);a=load(tl);q=load(qr);assets=load(source);meta=load(mp)
  assert q['sha256']==hashlib.sha256(movie.read_bytes()).hexdigest()==meta['sha256']
  assert meta['privacy']=='private' and meta['target']=='private'
  assert meta['channel_id']=='UCj7OIquSSLtTcwTVxcYHyNw'
  assert not meta.get('video_id') or meta.get('visibility')=='private'
  for i,j in enumerate(a['shots']):
   assert j['start']==(a['shots'][i-1]['end'] if i else 0) and j['end']>j['start']
   if j['type']=='clip':
    z=assets[str(j['src'])];assert abs(z['original_out']-z['original_in']-(j['end']-j['start'])*j['speed']/30)<.002
  assert a['shots'][-1]['end']==q['frames']
  assert all(c['end']>c['at'] and c['end']<=q['duration']+.001 for c in a['captions'])
  assert len(assets)==sum(j['type'] in ('photo','clip') for j in a['shots'])
  assert q['true_peak_dbtp']<=-1 and -16<=q['integrated_lufs']<=-13
  groups[e]=assets;n,m,delta=scan(movie,30);assert q['frames']==n
  c=[]
  for k in q['scan']:
   assert 'black_start' not in k and 'silence_start' not in k
   if 'freeze_start' in k:start=round(float(k.split(': ')[1])*30)
   if 'freeze_end' in k:
    end=round(float(k.split(': ')[1])*30)
    shots=[j for j in a['shots'] if j['start']<end and j['end']>start]
    assert all(j['type'] in ['motion','animation'] for j in shots),shots
    c.append(dict(start=start,end=end,shots=[j.get('name',j['src']) for j in shots],changed_frames=sum(i>0 for i in delta[start:end]),total=end-start))
  d=composition(assets,a)
  result[e]=dict(decoded_frames=n,longest_exact_hold_frames=m,low_motion_reviews=c,composition=d)
  print(e,n,m,c[:1],f"실사 {d['real']}% · AI 재현 {d['share']['repro']}% · 그래픽 {d['share']['graphic']}%",flush=True)
 print('unique asset count',check_assets(groups),flush=True)
 if not repo:save('out/audit.json',result)
if __name__=='__main__':verify('--repo' in sys.argv)
