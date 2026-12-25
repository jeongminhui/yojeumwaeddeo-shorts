"""Package the four registered stacks for Krita/GIMP. No merged preview is used to verify the layers."""
from io import BytesIO
from pathlib import Path
import json
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_STORED
from PIL import Image

ROOT = Path(__file__).resolve().parent


def export(path, key, layers):
    still = ROOT / 'stills' / (key + '.png')
    root = ET.Element('image', name=key, w='1080', h='1920', version='0.0.3')
    stack = ET.SubElement(root, 'stack')
    with ZipFile(path, 'w', compression=ZIP_STORED) as z:
        z.writestr('mimetype', b'image/openraster')
        for item in reversed(layers):
            name = item['name']
            src = 'data/' + name + '.png'
            x, y = item['xy']
            ET.SubElement(stack, 'layer', name=name, src=src, x=str(x), y=str(y),
                          opacity='1.0', visibility='visible', **{'composite-op': 'svg:src-over'})
            z.write(ROOT / item['file'], src)
        z.writestr('stack.xml', ET.tostring(root, encoding='utf-8', xml_declaration=True))
        z.write(still, 'mergedimage.png')
        with Image.open(still) as preview:
            preview.thumbnail((256, 256), Image.Resampling.LANCZOS)
            buffer = BytesIO()
            preview.save(buffer, 'PNG')
            z.writestr('Thumbnails/thumbnail.png', buffer.getvalue())
    with ZipFile(path) as z:
        assert z.testzip() is None
        nodes = ET.fromstring(z.read('stack.xml')).findall('stack/layer')
        canvas = Image.new('RGBA', (1080, 1920))
        for node in reversed(nodes):
            with Image.open(BytesIO(z.read(node.get('src')))) as im:
                canvas.alpha_composite(im.convert('RGBA'), (int(node.get('x')), int(node.get('y'))))
        with Image.open(still) as original:
            assert canvas.convert('RGB').tobytes() == original.convert('RGB').tobytes()
    print(path.name, len(nodes), 'layers verified')


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    for key, items in json.loads((ROOT / 'layers.json').read_text(encoding='utf-8')).items():
        export(folder / (key + '.ora'), key, items)
