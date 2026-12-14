#!/usr/bin/env python3
"""편별 업로드 정보(JSON)로 유튜브에 영상을 올린다 — YouTube Data API v3 videos.insert(재개 가능 업로드).

python3 기획/유튜브업로드.py <업로드정보.json> [--privacy private|unlisted|public] [--dry-run]

- 인증: OAuth 액세스 토큰(범위 https://www.googleapis.com/auth/youtube.upload).
  세션 환경에 www.googleapis.com용 네트워크 비밀(Bearer)로 저장해 두면 프록시가 헤더를 넣어 주므로 값이 필요 없다.
  직접 줄 때만 환경 변수 YT_TOKEN을 쓴다. 토큰을 파일·커밋·대화에 남기지 않는다.
- 업로드정보.json: {"file": 영상 경로(이 JSON 기준 상대), "title", "description", "tags": [...],
  "categoryId": "24", "language": "ko", "madeForKids": false, "syntheticMedia": false, "privacy": "private"}
- 기본 공개 상태는 JSON의 privacy(없으면 private). 고정댓글·쇼츠 썸네일은 API로 못 하므로 앱·스튜디오에서 한다.
"""
import argparse
import json
import os
import ssl
import sys
import urllib.error
import urllib.request

API = 'https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status'
# 업로드정보.json에 "localizations": {"en": {"title", "description"}}가 있으면 번역 제목·설명도 함께 올린다

ap = argparse.ArgumentParser()
ap.add_argument('meta')
ap.add_argument('--privacy', choices=['private', 'unlisted', 'public'])
ap.add_argument('--dry-run', action='store_true')
a = ap.parse_args()

meta = json.load(open(a.meta, encoding='utf-8'))
path = os.path.join(os.path.dirname(os.path.abspath(a.meta)), meta['file'])
size = os.path.getsize(path)
body = dict(
    snippet=dict(title=meta['title'], description=meta['description'], tags=meta.get('tags', []),
                 categoryId=meta.get('categoryId', '24'), defaultLanguage=meta.get('language', 'ko'),
                 defaultAudioLanguage=meta.get('language', 'ko')),
    status=dict(privacyStatus=a.privacy or meta.get('privacy', 'private'),
                selfDeclaredMadeForKids=meta.get('madeForKids', False),
                containsSyntheticMedia=meta.get('syntheticMedia', False)))
if meta.get('localizations'):
    body['localizations'] = meta['localizations']
    API += ',localizations'
    for lang, loc in meta['localizations'].items():
        assert len(loc['title']) <= 100, f'{lang} 제목 100자 초과'
        assert len(loc['description'].encode('utf-8')) <= 5000, f'{lang} 설명 5000바이트 초과'
assert len(meta['title']) <= 100, '제목 100자 초과'
assert len(meta['description'].encode('utf-8')) <= 5000, '설명 5000바이트 초과'
assert sum(len(t) for t in body['snippet']['tags']) + 2 * len(body['snippet']['tags']) <= 500, '태그 500자 초과'
print(f'파일 {path} ({size / 1e6:.1f}MB)\n공개 상태 {body["status"]["privacyStatus"]}\n제목 {meta["title"]}')
if a.dry_run:
    print(json.dumps(body, ensure_ascii=False, indent=1))
    sys.exit(0)

ctx = ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt' if os.path.exists('/root/.ccr/ca-bundle.crt') else None)
auth = {'Authorization': 'Bearer ' + os.environ.get('YT_TOKEN', 'injected-by-proxy')}


def call(req):
    try:
        return urllib.request.urlopen(req, context=ctx, timeout=600)
    except urllib.error.HTTPError as e:
        sys.exit(f'HTTP {e.code}: {e.read().decode("utf-8", "replace")[:800]}')


r = call(urllib.request.Request(API, data=json.dumps(body).encode('utf-8'), method='POST', headers={
    **auth, 'Content-Type': 'application/json; charset=UTF-8',
    'X-Upload-Content-Length': str(size), 'X-Upload-Content-Type': 'video/mp4'}))
loc = r.headers['Location']
with open(path, 'rb') as f:
    r = call(urllib.request.Request(loc, data=f.read(), method='PUT', headers={
        **auth, 'Content-Type': 'video/mp4', 'Content-Length': str(size)}))
v = json.load(r)
print('업로드 완료', v['id'], f'https://youtube.com/shorts/{v["id"]}', v['status'].get('uploadStatus'), v['status'].get('privacyStatus'))
