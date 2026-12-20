"""Media provenance by original SHA and segment, and exact Korean YouTube metadata."""
from pathlib import Path
import json,re,hashlib,glob,collections
root=json.load(open(Path(__file__).with_name('roots.json')))
def load(p):return json.loads(Path(p).read_text())
def save(p,d):Path(p).write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
def ver(e):return 2 if e in ['L03','027'] else 3
def rec(e):
 p=Path('out')/e;src=Path('source')/e;tl=load(p/'timeline.json');qa=load(p/'qa.json');v=ver(e)
 ref=load(src/f'youtube_v{v-1}.json')
 orig=ref['description'];t=orig.split('사진 자료 · Wikimedia')[0].split('요즘왜떠 제작 ·')[0].strip()
 if e=='L04':t=orig.replace('유리 성형은 독일 게른하임 유리공방의 시연입니다.','유리 성형에는 독일 게른하임 유리공방의 시연과 다른 공방 자료가 포함됩니다.').replace('한국어 AI 내레이션과 AI 재현 썸네일을 사용했습니다.','한국어 AI 내레이션을 사용했습니다.')
 if e.startswith('L'):
  tc='\n'.join(f"{int(x['time'])//60:02d}:{int(x['time'])%60:02d} {x['title']}" for x in tl['chapters'])
  t=re.sub(r'(?:\d\d:\d\d .*?\n)+',tc+'\n',t+'\n').strip()
 ids={'023':['Ninanoday'],'024':['Jan 2024 01'],'025':['hyolee2'],'026':[],'027':['Jmh65890'],'L03':['bfishadow','Arbitrarily0','Ian Muttoo'],'L04':[]}[e]
 if ids:
  parts=orig.splitlines();t+='\n\n사진 자료 · Wikimedia Commons\n사진은 화면에 맞춰 자르고 이동 효과를 적용했으며 각 수정 사진은 원본과 같은 조건으로 제공합니다.'
  for k in ids:
   ix=next(j for j,line in enumerate(parts) if k in line and ' — ' in line)
   t+='\n'+'\n'.join(parts[ix:ix+3])
 if e!='L04':
  t+='\n\n자료 영상 · Pexels\n일부 장면은 설명을 위한 예시 또는 AI 재현입니다. 한국어 AI 내레이션을 사용했습니다.\n음악·편집 · 요즘왜떠'
 title={'023':'한국 편의점에서 직접 만든 바나나 라떼, 왜 여행 코스가 됐을까?', '024':'동묘에서 2만 원대인 패딩, 모스크바에선 30만 원에 올라왔다고?', '025':'친구 한 명 오는데 치즈 다섯 팩? CU 플래터 매출이 약 7.5배로', '026':'카디비가 김에 싸 먹은 고추참치, 우리 집에도 재료가 다 있네', '027':'대만에서 주문한 한국 화장품이 이미 바다를 건넌 이유', 'L03':'앨범 98만 장이 팔리면 산 사람도 98만 명일까? 스트레이 키즈 일본 앨범 이야기', 'L04':ref['title']}[e]
 tags=re.findall(r'#([가-힣A-Za-z0-9]+)',t)
 meta=dict(title=title,description=t,tags=tags,target='private',privacy='private',locale='ko-KR',language='ko',synthetic=False,syntheticMedia=False,madeForKids=False,channel_id='UCj7OIquSSLtTcwTVxcYHyNw',status='비공개 전송 준비',version='v'+str(v),file='../영상/'+qa['file'],sha256=qa['sha256'],duration=qa['duration'],video_id=None,video_url=None,visibility=None)
 if ref.get('comment'):meta['comment']=ref['comment']
 save(p/'post.json',meta)
 if e!='L04':oldnote=sorted(src.glob('라이선스_출처_v*.md'))[-1].read_text()
 assets={};lg=load('source/L04/manifest.json')
 for j in tl['shots']:
  typ=j['type'];m=str(j['src']);path=j['file']
  if typ in ('animation','motion'):continue
  pp=Path('source/L04',path) if e=='L04' else Path(path)
  sha=hashlib.sha256(pp.read_bytes()).hexdigest()
  if path in lg:
   r=lg[path];a=dict(author=r['author'],page=r['page'],url=r['location'],license=r['lic'])
   assert r['sha256']==sha
  elif m.startswith('A'):
   a=dict(author='요즘왜떠',page=root[e]+'/공통/장면재현_v1.png',license='프로젝트 AI 재현',tile=int(m[1:]))
  elif typ=='photo':
   line=next(l for l in oldnote.splitlines() if l.startswith('- '+m+' · '))
   assert '원본 SHA-256 ' in line
   v0=line.split(' · ');a=dict(original_sha256=line.split('원본 SHA-256 ')[-1],author=v0[2],page=v0[3].split('](')[1][:-1],license=v0[4],url='tools/dec15/commons/pc'+m+'.jpg')
  elif re.match('^p[0-9]+$',m):
   i=int(m[1:]);l=load('source/L04/raw/pexels.json')+load('source/L04/raw/pextra.json')
   hit=next(s for s in l if s['id']==i and s.get('sha256')==sha)
   a=dict(author='Pexels '+str(i),page=load('source/L04/urls.json')[str(i)],url=hit['url'],license='https://www.pexels.com/license/')
  else:
   a=load(pp.with_suffix('.json'));assert a['sha256']==sha;a['author']='Pexels '+a['id']
  a.update(file=path,sha256=sha,start=j['at'],end=round(j['end']/30,4),original_in=j['ins'] if typ=='clip' else None,original_out=j['out'] if typ=='clip' else None)
  assert m not in assets
  assets[m]=a
 save(p/'assets.json',assets)
 note=f"# {e} 한국어 v{v} 자료와 편집 근거\n\n"+t+'\n\n## 장면별 사용 구간\n\n표는 완성본 기준이다. 원본 구간, 파일 해시 및 재현 묶음의 위치는 편집 폴더의 자료 목록을 참조한다. 실사는 화면비와 행동 시점에 맞춰 발췌하고 속도와 색을 보정했다. 사진과 삽화는 한 장면에 한 번 사용한다. 계산과 비교는 자체 제작했다. 원본 촬영 장소와 보도 속 현장이 다를 때는 설명용 자료로 표시한다.\n\n|초|원본|사용 근거|\n|---|---|---|\n'
 for k,v in assets.items():
  page=v['page'];who=v['author'];lic=v['license']
  if k.startswith('A'):who+=' AI 재현 '+str(v['tile']+1);page='장면재현_v1.png'
  note+=f"|{v['start']:.2f}–{v['end']:.2f}|[{who}]({page})|{lic}|\n"
 (p/'sources.md').write_text(note+'\n원음은 한국어 Leda 기존 녹음이다. 자체 작곡에 FluidSynth와 Tim Brechbill의 TimGM6mb 음색을 사용했다.\n')
 return assets,meta
if __name__=='__main__':
 d=collections.defaultdict(list)
 for e in root:
  a,m=rec(e)
  print(e,len(a),len(m['description']),m['title'][:11])
  for k,o in a.items():d[o.get('original_sha256') or o['sha256'],o.get('tile')].append(e+'/'+k)
 print('duplicate assets', [g for g in d.values() if len(g)>1])

