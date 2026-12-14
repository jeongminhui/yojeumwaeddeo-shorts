"""공식 원자료와 공개 글꼴을 렌더 캐시에 준비한다."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import urllib.request

HERE = Path(__file__).resolve().parent

def get(url, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        with urllib.request.urlopen(url, timeout=60) as response:
            path.write_bytes(response.read())

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--product-file', type=Path, help='롯데마트 대한민국125g 상품 사진')
    parser.add_argument('--packages-file', type=Path, help='오리온2024 코리아에디션 낱개포장 사진')
    parser.add_argument('--font-dir', type=Path)
    args = parser.parse_args()
    manifest = json.loads((HERE / 'sources.json').read_text())
    for key, supplied in [('product', args.product_file), ('packages', args.packages_file)]:
        source = manifest[key]
        dst = HERE / 'work/assets' / source['filename']
        dst.parent.mkdir(parents=True, exist_ok=True)
        if supplied:
            shutil.copyfile(supplied, dst)
        else:
            get(source['url'], dst)
        actual = hashlib.sha256(dst.read_bytes()).hexdigest()
        if actual != source['sha256']:
            raise ValueError('원자료 해시가 달라졌습니다. 실제 이미지를 다시 검수하세요.')
    for weight in ['SemiBold', 'Bold', 'ExtraBold', 'Black']:
        name = f'Pretendard-{weight}.otf'
        target = HERE / 'work/fonts' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if args.font_dir:
            shutil.copyfile(args.font_dir / name, target)
        else:
            get('https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/packages/pretendard/dist/public/static/' + name, target)
    print('Prepared official product asset and Pretendard fonts.')

if __name__ == '__main__':
    main()
