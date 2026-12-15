"""Long-form edit manifest audit. No changes to media or metadata."""
from collections import defaultdict
from pathlib import Path
import argparse,json

def audit(plan,assets):
 used=defaultdict(list);totals=defaultdict(float);errors=[];last=0
 rate=plan['fps']
 if not plan['shots']:return {},['빈 타임라인']
 for j in plan['shots']:
  label=j.get('name',str(j['start']));typ=j['type']
  if j['start']!=last or j['end']<=j['start']:errors.append(label+' 컷 경계 확인')
  last=j['end'];totals[typ]+=(last-j['start'])/rate
  if typ=='animation':continue
  if typ not in ['photo','clip']:errors.append(label+' 유형 확인');continue
  f=j['file'];a=assets.get(f,{})
  if not all(a.get(k) for k in ['sha256','page','lic']):
   errors.append(label+' 원본 해시·출처·사용 조건 누락')
   continue
  k=a['sha256']
  if typ=='clip' and not (0<=j['ins']<j['out']):errors.append(label+' 소스 구간 오류')
  for old in used[k]:
   if typ=='photo' or old['type']=='photo':errors.append(label+' 사진 재사용 '+old['name'])
   elif min(j['out'],old['out'])-max(j['ins'],old['ins'])>0.0001:errors.append(label+' 구간 중복 '+old['name'])
  used[k].append(j)
 if last!=round(plan['duration']*rate):errors.append('총 프레임 수 불일치')
 return {k:round(t,3) for k,t in totals.items()},errors

if __name__=='__main__':
 p=argparse.ArgumentParser()
 for key in ['timeline','manifest']:p.add_argument(key,type=Path)
 a=p.parse_args()
 total,issues=audit(json.loads(a.timeline.read_text(encoding='utf-8')),json.loads(a.manifest.read_text(encoding='utf-8')))
 print(total)
 if issues:raise SystemExit('\n'.join(issues))
 print('원본별 사진·사용 구간 중복 없음')
