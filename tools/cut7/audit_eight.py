"""Compare the actual delivery files, new metadata and all 8 timelines."""
from pathlib import Path
import hashlib,sys,json
from credits import load,root,ver
from audit import check_assets
def verify(repo):
 groups={};movies=set();totals={'frames':0,'shots':0,'clips':0,'photos':0}
 for e,home in {**root,'L02':'롱폼/L02_저가커피'}.items():
  v=4 if e=='L02' else ver(e);lang=Path(home)/'언어/ko-KR';p=Path('out')/e
  def read(where,filename,local):
   return load(lang/where/(filename+'_v'+str(v)+'.json') if repo else p/(local+'.json'))
  q=read('편집','검증','qa');mm=read('게시','youtube','post');tl=read('편집','timeline','timeline');src=read('편집','assets','assets')
  f=lang/'게시'/mm['file'] if repo else p/q['file']
  assert f.name==q['file'] and f.stat().st_size==q['bytes']
  assert hashlib.sha256(f.read_bytes()).hexdigest()==mm['sha256']==q['sha256']
  assert q['sha256'] not in movies;movies.add(q['sha256'])
  assert mm['target']==mm['privacy']=='private' and mm['channel_id']=='UCj7OIquSSLtTcwTVxcYHyNw'
  assert not any('silence_start' in s or 'black_start' in s for s in q['scan'])
  assert -16<=q['integrated_lufs']<=-13 and q['true_peak_dbtp']<=-1 and q['fps']==30
  assert all(j['start']==(tl['shots'][k-1]['end'] if k else 0) and j['end']>j['start'] for k,j in enumerate(tl['shots']))
  assert tl['shots'][-1]['end']==q['frames'] and len(tl['shots'])==q['shots']
  assert all(0<=j['at']<j['end']<=q['duration']+.002 for j in tl['captions'])
  used=[str(j['src']) for j in tl['shots'] if j['type'] in ['clip','photo']]
  assert len(used)==len(src) and set(used)==set(src),(e,used)
  groups[e]={}
  for k,v0 in src.items():
   g=dict(sha256=('mixkit-'+str(v0['stock_id'])) if 'stock_id' in v0 else v0['sha256'],tile=v0.get('tile'))
   if v0.get('original_sha256'):g['original_sha256']=v0['original_sha256']
   groups[e][k]=g
  totals['frames']+=q['frames'];totals['shots']+=q['shots']
  for ty,flag in [('clip','clips'),('photo','photos')]:totals[flag]+=sum(j['type']==ty for j in tl['shots'])
 assert len(movies)==8
 print('sources',check_assets(groups),'outputs',len(movies),totals)
if __name__=='__main__':verify('--repo' in sys.argv)

