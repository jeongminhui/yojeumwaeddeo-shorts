"""Restore the licensed BGM to the ignored render cache and verify its hash."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import urllib.request

HERE = Path(__file__).resolve().parent

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', required=True, type=Path)
    p.add_argument('--output', type=Path, default=HERE/'v2/work/music/mixkit-m983-cherry-on-top.mp3')
    a = p.parse_args()
    info = json.loads(a.source.read_text(encoding='utf-8'))
    expected = info['sha256']
    if a.output.exists() and hashlib.sha256(a.output.read_bytes()).hexdigest() == expected:
        print(a.output)
        return
    a.output.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(info['download_url'], headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected:
        raise ValueError(f'Music source has changed: expected {expected}, received {actual}')
    a.output.write_bytes(data)
    print(a.output)

if __name__ == '__main__':
    main()
