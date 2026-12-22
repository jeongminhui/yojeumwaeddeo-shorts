#!/usr/bin/env python3
"""편별 업로드 정보(JSON)로 유튜브에 영상을 올린다 — YouTube Data API v3 videos.insert(재개 가능 업로드).

python3 기획/유튜브업로드.py <업로드정보.json> [--privacy private|unlisted|public] [--dry-run]

- 인증: OAuth 액세스 토큰(범위 https://www.googleapis.com/auth/youtube.upload).
  세션 환경에 www.googleapis.com용 네트워크 비밀(Bearer)로 저장해 두면 프록시가 헤더를 넣어 주므로 값이 필요 없다.
  직접 줄 때만 환경 변수 YT_TOKEN을 쓴다. 토큰을 파일·커밋·대화에 남기지 않는다.
- 업로드정보.json: {"file": 영상 경로(이 JSON 기준 상대), "title", "description", "tags": [...],
  "categoryId": "24", "language": "ko", "madeForKids": false, "syntheticMedia": false, "privacy": "private"}
- v2 · 2026-12-16. 세로 영상은 style을 지정한다. 손그림은 handdrawn과 cover, review가 필수다.
  tools/handdrawn_v3/README.md 참조. --dry-run에서도 동일하게 검사한다.
- 기본 공개 상태는 JSON의 privacy(없으면 private). 고정댓글·쇼츠 썸네일은 API로 못 하므로 앱·스튜디오에서 한다.
- 업로드 순서(AGENTS.md): 바로 공개가 아니면 `--privacy unlisted`(일부공개)로 올려 고정댓글을 미리 작성·고정한 뒤
  공개(또는 예약)로 전환한다. 예약·비공개 상태는 공개 전 댓글 작성이 불가하므로 예약은 공개 후 댓글을 단다.
"""
import argparse
import hashlib
from pathlib import Path
import subprocess
import json
import os
import ssl
import sys
import urllib.error
import urllib.request

API = 'https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status'

ap = argparse.ArgumentParser()
ap.add_argument('meta')
ap.add_argument('--privacy', choices=['private', 'unlisted', 'public'],
                help='private 비공개 / unlisted 일부공개(고정댓글 사전 고정용) / public 공개')
ap.add_argument('--dry-run', action='store_true')
a = ap.parse_args()

meta = json.load(open(a.meta, encoding='utf-8'))
path = os.path.join(os.path.dirname(os.path.abspath(a.meta)), meta['file'])
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/handdrawn_v3"))
import gate

payload = None
try:
    if gate.needs_review(meta, Path(path).resolve()):
        expected = gate.approve_check(meta, Path(a.meta).absolute().parent)
        payload = Path(path).read_bytes()
        gate.require(hashlib.sha256(payload).hexdigest() == expected, '검수 후 영상 변경')
    size = len(payload) if payload is not None else os.path.getsize(path)
except (OSError, TypeError, KeyError, ValueError, ImportError, subprocess.SubprocessError) as e:
    ap.error(f'업로드 보류 · {e}')

body = dict(
    snippet=dict(title=meta['title'], description=meta['description'], tags=meta.get('tags', []),
                 categoryId=meta.get('categoryId', '24'), defaultLanguage=meta.get('language', 'ko'),
                 defaultAudioLanguage=meta.get('language', 'ko')),
    status=dict(privacyStatus=a.privacy or meta.get('privacy', 'private'),
                selfDeclaredMadeForKids=meta.get('madeForKids', False),
                containsSyntheticMedia=meta.get('syntheticMedia', False)))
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
if payload is None:
    payload = Path(path).read_bytes()
r = call(urllib.request.Request(loc, data=payload, method='PUT', headers={
        **auth, 'Content-Type': 'video/mp4', 'Content-Length': str(size)}))
v = json.load(r)
print('업로드 완료', v['id'], f'https://youtube.com/shorts/{v["id"]}', v['status'].get('uploadStatus'), v['status'].get('privacyStatus'))
