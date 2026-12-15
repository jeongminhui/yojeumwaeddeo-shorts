"""원본 사진·영상·음악·글꼴을 받아 SHA-256으로 확인한다. 저장소에는 원본을 넣지 않는다.

사용: python3 공통/restore.py <받을 폴더>
이어서 내레이션 wav(ch01~07)를 같은 폴더에 두고 편집/render.py <받을 폴더>로 렌더한다.
"""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import time
from urllib.request import Request, urlopen
from urllib.parse import urlparse

HOSTS = ('assets.mixkit.co', 'upload.wikimedia.org', 'live.staticflickr.com', 'raw.githubusercontent.com')
root = Path(__file__).resolve().parent
dest = Path(sys.argv[1])
dest.mkdir(exist_ok=True, parents=True)
for name, info in json.loads((root / 'assets.json').read_text(encoding='utf-8')).items():
    if Path(name).name != name or urlparse(info['src']).hostname not in HOSTS:
        raise ValueError(name)
    target = dest / name
    if target.exists():
        data = target.read_bytes()
    else:
        req = Request(info['src'], headers={'User-Agent': 'L05 source recovery/1.0'})
        with urlopen(req, timeout=60) as stream:
            data = stream.read()
        time.sleep(1)
    if hashlib.sha256(data).hexdigest() != info['sha256']:
        raise RuntimeError('원본 변경 확인 필요 ' + info['url'])
    if not target.exists():
        target.write_bytes(data)
    print(name, 'OK')
voice = root.parent / '언어' / 'ko-KR' / '내레이션'
for wav in sorted(voice.glob('ch0*.wav')):
    if not (dest / wav.name).exists():
        shutil.copy(wav, dest / wav.name)
print('내레이션', len(list(voice.glob('ch0*.wav'))), '개 복사')
